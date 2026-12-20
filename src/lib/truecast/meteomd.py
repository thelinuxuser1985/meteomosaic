"""Прогноз метеослужбы Молдовы (meteo.md): строка «Метеослужба» и сравнение точности."""
import os
import re
from datetime import datetime, timedelta

from .common import (
    SLEEP_GAP, VERIFY_DIR, ParseError, append_jsonl, prune_jsonl, read_jsonl, clean_text, read_old,
    suspended_s, write_atomic)
from .dom import parse_html
from .net import fetch_raw, is_offline, retry_after, short_error


# Выключено по умолчанию, включается только командой `truecast --verify-amm 1779` (номер района на meteo.md; 1779 — Гагаузия)
# и относится к городу, выбранному в этот момент. Одна страница два раза в сутки (~9 КБ, в ней все районы): утром — для
# сравнения точности (тогда на сайте ещё вчерашний выпуск), днём — свежий выпуск для строки «Метеослужба» в окне.
# О городе и месте ничего не передаётся. На сайте «All rights reserved»: перед публикацией виджета нужно разрешение службы.
# Прогноз только по дням (мин/макс и погода), без часов, поэтому в часовых метриках источника нет.

AMM_URL = "https://www.meteo.md/index.php/ru/weather/current-forecast/%d"
AMM_STATE = os.path.join(VERIFY_DIR, "meteomd_state.json")
AMM_LOG = os.path.join(VERIFY_DIR, "meteomd.jsonl")  # все ответы целиком — для окна; метрики его не читают
AMM_DAY_HOUR = 16        # второй запрос — с 16:00
AMM_STALE_DAYS = 2      # выпуск старше — не показываем
AMM_RETRY = 3 * 3600    # после сбоя; дальше 6 → 12 ч


def parse_amm(text, pid, now):
    """Страница прогноза → {issued, days: [{d, tmin, tmax, icon, text}]} для района pid. text — погода словами, по-русски."""
    soup = parse_html(text)
    a = soup.find("a", href=re.compile(r"/weather/forecast/%d$" % pid))
    box = a.find_parent("li") if a else None
    if box is None:
        raise ParseError("meteo.md: no such district")

    def to_date(s):  # «20.12» — год ближайший к сегодняшнему дню
        m = re.search(r"(\d{1,2})\.(\d{1,2})\b", s)
        if not m:
            return None
        ds = []
        for y in (now.year - 1, now.year, now.year + 1):
            try:
                ds.append(datetime(y, int(m[2]), int(m[1])).date())
            except ValueError:
                pass
        return min(ds, key=lambda x: abs((x - now.date()).days)) if ds else None

    days = []
    for li in box.select(".forecast-list ul > li"):
        d = to_date(li.select_one(".date").get_text(" ")) if li.select_one(".date") else None
        temp, img = li.select_one(".temp"), li.select_one(".icon img")
        # классы min/max на сайте перепутаны, поэтому просто меньшее и большее
        ts = [int(x.replace("\u2212", "-")) for x in re.findall(r"([-\u2212]?\d+)\s*°", temp.get_text(" "))] if temp else []
        if d and ts and all(-50 <= x <= 55 for x in ts):
            icon = re.sub(r"(_white)?\.\w+$", "", (img.get("src") or "").rsplit("/", 1)[-1]) if img else ""
            word = li.select_one(".icon > span")
            word = re.sub(r"\s+", " ", clean_text(word.get_text(" "), 200))[:60].strip() if word else ""
            days.append({"d": d.isoformat(), "tmax": max(ts), "tmin": min(ts) if len(ts) > 1 else None,
                         "icon": icon[:40], "text": word})
    if not days:
        raise ParseError("meteo.md: no forecast days")
    h = box.find("h2")
    issued = to_date(h.get_text(" ")) if h else None
    return {"issued": issued.isoformat() if issued else None, "days": days}


def record_amm(city, pid, now):
    """Утром, после снимка rp5, — прогноз на завтра и послезавтра (в тот же forecasts.jsonl, src = amm); с 16:00 — ещё один
    запрос, только для окна. Компьютер включили после 16:00 — хватает одного."""
    fpath, today, ts = os.path.join(VERIFY_DIR, "forecasts.jsonl"), now.date().isoformat(), now.timestamp()
    have = {x.get("src") for x in read_jsonl(fpath) if x.get("city") == city and x.get("got", "")[:10] == today}
    first = "amm" not in have
    second = now.hour >= AMM_DAY_HOUR and not any(
        x.get("city") == city and x.get("place") == pid and x.get("got", "")[:10] == today
        and int(x["got"][11:13]) >= AMM_DAY_HOUR for x in read_jsonl(AMM_LOG))
    if None not in have or not (first or second):
        return
    st = read_old(AMM_STATE) or {}
    if ts < (st.get("next_ts") or 0):
        return
    slept = suspended_s()
    try:
        res = parse_amm(fetch_raw(AMM_URL % pid), pid, now)
    except Exception as e:
        if not is_offline(e):  # «нет сети» паузу не включает
            n = int(st.get("errors") or 0) + 1
            write_atomic(AMM_STATE, {"errors": n, "next_ts": int(ts + max(min(AMM_RETRY * 2 ** (n - 1), 12 * 3600), retry_after(e))),
                                     "error": short_error(e)})
        raise
    if st.get("errors"):
        write_atomic(AMM_STATE, {"errors": 0, "next_ts": 0})
    if suspended_s() - slept > SLEEP_GAP:
        return
    rec = {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(ts), "place": pid, "issued": res["issued"]}
    append_jsonl(AMM_LOG, dict(rec, days=res["days"]))
    prune_jsonl(AMM_LOG, now)
    if first:
        want = [(now.date() + timedelta(days=k)).isoformat() for k in (1, 2)]
        append_jsonl(fpath, dict(rec, src="amm", points=[], days=[
            {k: v for k, v in x.items() if k != "text"} for x in res["days"] if x["d"] in want]))


def national_hint(city, pid, now):
    """Строка «Метеослужба» в окне: {day, tmin, tmax, text, lang, src} на завтра из последнего ответа; нет свежего — None."""
    rows = [x for x in read_jsonl(AMM_LOG) if x.get("city") == city and x.get("place") == pid]
    if not rows:
        return None
    last, today = max(rows, key=lambda x: x.get("ts") or 0), now.date()
    issued = last.get("issued") or last["got"][:10]
    if (today - datetime.fromisoformat(issued).date()).days > AMM_STALE_DAYS:
        return None
    day = (today + timedelta(days=1)).isoformat()
    x = next((x for x in last.get("days") or [] if x.get("d") == day and x.get("tmax") is not None), None)
    return {"day": day, "tmin": x.get("tmin"), "tmax": x["tmax"], "text": x.get("text") or "", "lang": "ru",
            "src": "meteo.md"} if x else None
