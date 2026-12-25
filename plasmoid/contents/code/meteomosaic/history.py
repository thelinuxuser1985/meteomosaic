"""Accuracy check: storing forecasts and station observations."""
import os
import re
import time
from datetime import datetime, timedelta

from .common import (
    SLEEP_GAP, VERIFY_DIR, VERIFY_LEAD, ParseError, append_jsonl, localize, prune_jsonl, read_jsonl, num, read_old,
    suspended_s, write_atomic)
from .dom import parse_html
from .langs import page_lang
from .net import fetch, is_offline, retry_after, short_error
from .rp5 import obs_time

OBS_SAME = 2 * 3600  # seconds: identical observations closer than this are the same one


def obs_body(x):
    """Observation text without the "N hours ago" part: from the temperature on."""
    text = x.get("text") or ""
    m = re.search(r"[+\-−]?\s?\d+(?:[.,]\d+)?\s*°\s*C", text)
    return text[m.start():] if m else text


def same_obs(a, b):
    """True if one observation was recorded twice: rp5 rounds "N hours ago", so its time may shift by an hour or two."""
    return (abs(a["ts"] - b["ts"]) <= OBS_SAME and a.get("temp") == b.get("temp")
            and bool(obs_body(a)) and obs_body(a) == obs_body(b))


def unique_obs(rows):
    """Observations of one city in time order without duplicates; the earliest record wins because its age was rounded
    least.
    Archive records have exact times and replace nearby observations from the city page."""
    arch = [x["ts"] for x in rows if x.get("src") == "arch"]
    out = []
    for x in sorted(rows, key=lambda x: x["ts"]):
        if x.get("src") != "arch" and any(abs(x["ts"] - t) <= OBS_COVER for t in arch):
            continue
        if x.get("src") == "arch" or not (out and same_obs(out[-1], x)):
            out.append(x)
    return out


# Station archive: an ordinary rp5 page with the last 24 hours of observations, including the time the computer was
# asleep. Requested once a day and only while the accuracy check is on.
ARCH_STATE = os.path.join(VERIFY_DIR, "archive_state.json")
ARCH_EVERY = 18 * 3600
ARCH_RETRY = 3 * 3600  # after a failure; then 6 → 12 → 18 h


def parse_archive(text, city, lang, now):
    """Archive page → observations [{t, ts, temp, ww, w1, w2, …}]. Columns are found by T, WW, W1, W2, which are the
    same in all site languages; dates by the day of the month, rows running from new to old."""
    table = parse_html(text).find(id="archiveTable")
    rows = table.find_all("tr") if table else []
    if not rows:
        raise ParseError("no station archive table")
    head = [c.get_text(strip=True) for c in rows[0].find_all("td", recursive=False)][1:]
    idx = {k: head.index(k) for k in ("T", "WW", "W1", "W2")}
    day, out = None, []
    for tr in rows[1:]:
        cells = tr.find_all("td", recursive=False)
        extra = len(cells) - len(head)  # 2: date and hour cells, 1: hour only
        if extra not in (1, 2):
            continue
        if extra == 2:
            nums = {int(n) for n in re.findall(r"(?<!\d)\d{1,2}(?!\d)", cells[0].get_text(" "))}
            # the first date is today, or a day off if the city's time zone is unknown; the following ones are earlier
            tries = [now.date() + timedelta(days=k) for k in (0, -1, 1)] if day is None \
                else [day - timedelta(days=k) for k in range(1, 8)]
            day = next((d for d in tries if d.day in nums), None)
            if day is None:
                raise ParseError("station archive date not recognized")
        m = re.match(r"(\d{1,2})(?::(\d\d))?$", cells[extra - 1].get_text(strip=True))
        vals = cells[extra:]
        el = vals[idx["T"]].find(class_="t_0")
        temp = num(el.get_text()) if el else None
        if day is None or not m or temp is None:
            continue
        t = datetime(day.year, day.month, day.day, int(m.group(1)), int(m.group(2) or 0))
        t = localize(t, now)
        rec = {"city": city, "src": "arch", "t": t.isoformat(timespec="minutes"), "ts": int(t.timestamp()),
               "temp": temp, "lang": lang, "got": now.isoformat(timespec="seconds")}
        for k in ("WW", "W1", "W2"):
            v = re.sub(r"\s+", " ", vals[idx[k]].get_text(" ", strip=True))
            if v:
                rec[k.lower()] = v[:200]
        out.append(rec)
    return out


def record_archive(extra, data, now):
    """Appends station archive observations to observations.jsonl once a day."""
    url, city, ts = (extra or {}).get("archive_url"), data["city"], now.timestamp()
    if not url:
        return
    state = read_old(ARCH_STATE) or {}
    st = state.get(city) or {}
    if ts < (st.get("next_ts") or 0):
        return
    time.sleep(2)  # the site's robots.txt asks for a pause between requests
    slept = suspended_s()
    try:
        rows = parse_archive(fetch(url, page_lang(data["lang"]))[0], city, page_lang(data["lang"]), now)
    except Exception as e:
        if not is_offline(e):
            n = int(st.get("errors") or 0) + 1
            pause = max(min(ARCH_RETRY * 2 ** (n - 1), ARCH_EVERY), retry_after(e))
            state[city] = {"errors": n, "next_ts": int(ts + pause), "error": short_error(e)}
            write_atomic(ARCH_STATE, state)
        raise
    if suspended_s() - slept > SLEEP_GAP:
        return  # "today" is no longer valid; retry on the next update
    opath = os.path.join(VERIFY_DIR, "observations.jsonl")
    have = {x.get("ts") for x in read_jsonl(opath) if x.get("city") == city and x.get("src") == "arch"}
    for x in sorted(rows, key=lambda x: x["ts"]):
        if x["ts"] not in have:
            append_jsonl(opath, x)
    state = {c: v for c, v in state.items() if ts - (v.get("next_ts") or 0) < 7 * 86400}
    state[city] = {"errors": 0, "next_ts": int(ts + ARCH_EVERY)}
    write_atomic(ARCH_STATE, state)


def record_verify(extra, data, now):
    """Saves one forecast snapshot a day and every new station observation.
    now is in the city's time zone (city_now), so dates and hours are the city's; "got" keeps the offset."""
    if not extra:
        return
    city = data["city"]
    fpath = os.path.join(VERIFY_DIR, "forecasts.jsonl")
    opath = os.path.join(VERIFY_DIR, "observations.jsonl")
    today = now.date().isoformat()

    # 1. forecast snapshot: first successful update of the day; Open-Meteo model records (src) do not count
    if not any(x.get("city") == city and not x.get("src") and x.get("got", "")[:10] == today
               for x in read_jsonl(fpath)):
        pts = []
        for p in extra["points"]:
            t = localize(datetime.fromisoformat(p["d"]).replace(hour=p["h"], minute=p.get("m") or 0), now)
            lead = (t - now).total_seconds() / 3600
            if VERIFY_LEAD[0] <= lead <= VERIFY_LEAD[1]:
                pts.append(p)
        day1 = (now.date() + timedelta(days=1)).isoformat()
        day2 = (now.date() + timedelta(days=2)).isoformat()
        days = [x for x in extra["days"] if x["d"] in (day1, day2)]
        if pts:
            append_jsonl(fpath, {"city": city, "got": now.isoformat(timespec="seconds"),
                                  "ts": int(now.timestamp()), "lang": page_lang(data["lang"]),
                                  "points": pts, "days": days})
            prune_jsonl(fpath, now)
            prune_jsonl(opath, now)

    # 2. station observation, without duplicates
    temp = data["current"].get("station_temp")
    age = extra.get("obs_age")
    if temp is None or age is None:
        return
    t = obs_time(now, age)
    key = t.isoformat(timespec="minutes")
    rec = {"city": city, "t": key, "ts": int(t.timestamp()), "temp": temp,
           "text": extra.get("obs_text", ""), "lang": page_lang(data["lang"]), "got": now.isoformat(timespec="seconds")}
    if any(x.get("city") == city and (x.get("t") == key or (x.get("ts") and same_obs(x, rec)))
           for x in read_jsonl(opath)):
        return
    append_jsonl(opath, rec)
OBS_COVER = 5400  # seconds: an observation covers ±1.5 h (SYNOP stations report every 3 h)
