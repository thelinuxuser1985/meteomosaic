"""Accuracy check: Open-Meteo models (ECMWF, ICON, GFS) as additional sources."""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone

from .common import (
    SLEEP_GAP, VERIFY_DIR, VERIFY_LEAD, append_jsonl, prune_jsonl, read_jsonl, read_old, suspended_s,
    write_atomic)
from .net import fetch_raw, is_offline, retry_after, short_error


# Requires consent (verify_models): coordinates (0.01°, about 1 km) and the IP address are sent. Two requests a day per
# city: in the morning together with the rp5 snapshot, so that the forecasts are of the same age, and in the evening for
# the hint. Data CC BY 4.0: "Weather data by Open-Meteo.com".

OM_URL = ("https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
          "&hourly=temperature_2m,precipitation&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
          "&models=%s&forecast_days=4&timezone=auto&timeformat=unixtime")
OM_MODELS = (("ecmwf_ifs025", "om:ecmwf"), ("dwd_icon_seamless", "om:icon"), ("ncep_gfs_seamless", "om:gfs"))
OM_STATE = os.path.join(VERIFY_DIR, "openmeteo_state.json")
EVENING_HOUR = 18  # evening model request: from 18:00 plus the installation's offset
EVENING_SPREAD = 120  # minutes
EVENING_FRESH = 3 * 3600
OM_RETRY = 3600  # after a failure: 1 h → 2 → 4 → 6 h
OM_RETRY_MAX = 6 * 3600


def _om_round(v):
    return None if v is None else round(float(v), 1)


def parse_models(feed, now):
    """Open-Meteo answer → {src: (points, days)}; points within VERIFY_LEAD, days: tomorrow and the day after.
    Unix times are converted to the computer's clock, as for rp5 (see record_verify)."""
    h, dl = feed.get("hourly") or {}, feed.get("daily") or {}
    offset = feed.get("utc_offset_seconds") or 0
    day1 = (now.date() + timedelta(days=1)).isoformat()
    day2 = (now.date() + timedelta(days=2)).isoformat()
    out = {}
    for model, src in OM_MODELS:
        temps, prs = h.get("temperature_2m_" + model) or [], h.get("precipitation_" + model) or []
        pts = []
        for i, ts in enumerate(h.get("time") or []):
            t = datetime.fromtimestamp(ts).astimezone()
            lead = (t - now).total_seconds() / 3600
            if not VERIFY_LEAD[0] <= lead <= VERIFY_LEAD[1] or i >= len(temps) or temps[i] is None:
                continue
            pts.append({"d": t.date().isoformat(), "h": t.hour, "temp": _om_round(temps[i]),
                        "pr": _om_round(prs[i]) if i < len(prs) else None})
        days = []
        tmax, tmin = dl.get("temperature_2m_max_" + model) or [], dl.get("temperature_2m_min_" + model) or []
        psum = dl.get("precipitation_sum_" + model) or []
        for i, ts in enumerate(dl.get("time") or []):
            # daily values follow the city's date (timezone=auto): city midnight plus offset
            d = datetime.fromtimestamp(ts + offset, timezone.utc).date().isoformat()
            if d in (day1, day2) and i < len(tmax) and tmax[i] is not None:
                days.append({"d": d, "tmax": _om_round(tmax[i]),
                             "tmin": _om_round(tmin[i]) if i < len(tmin) else None,
                             "pr": _om_round(psum[i]) if i < len(psum) else None})
        if pts:
            out[src] = (pts, days)
    return out


def record_models(data, now):
    """Once a day saves ECMWF, ICON and GFS forecasts next to the rp5 snapshot (same forecasts.jsonl, src field)."""
    city, lat, lon = data.get("city"), data.get("lat"), data.get("lon")
    if lat is None or lon is None:
        return
    fpath = os.path.join(VERIFY_DIR, "forecasts.jsonl")
    today = now.date().isoformat()
    rows = read_jsonl(fpath)
    if not any(x.get("city") == city and not x.get("src") and x.get("got", "")[:10] == today for x in rows):
        return  # no rp5 snapshot today yet: wait for it so that the forecasts are of the same age
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and x.get("got", "")[:10] == today
           for x in rows):
        return
    got = fetch_models(lat, lon, now)
    if got is None:
        return
    for src, (pts, days) in got.items():
        append_jsonl(fpath, {"city": city, "src": src, "got": now.isoformat(timespec="seconds"),
                              "ts": int(now.timestamp()), "lat": round(lat, 2), "lon": round(lon, 2),
                              "points": pts, "days": days})


def fetch_models(lat, lon, now):
    """Open-Meteo request with a pause after failures → {src: (points, days)}; None during a pause or if the computer
    slept."""
    st = read_old(OM_STATE) or {}
    ts = now.timestamp()
    if ts < (st.get("next_ts") or 0):
        return None
    slept = suspended_s()
    try:
        feed = json.loads(fetch_raw(OM_URL % (lat, lon, ",".join(m for m, _ in OM_MODELS))))
    except Exception as e:
        n = int(st.get("errors") or 0) + 1
        pause = max(min(OM_RETRY * 2 ** (n - 1), OM_RETRY_MAX), retry_after(e))
        if not is_offline(e):  # being offline does not start a pause
            write_atomic(OM_STATE, {"errors": n, "next_ts": int(ts + pause), "error": short_error(e)})
        raise
    if st.get("errors"):
        write_atomic(OM_STATE, {"errors": 0, "next_ts": 0})
    if suspended_s() - slept > SLEEP_GAP:
        return None  # the snapshot time is no longer valid; retry on the next update
    return parse_models(feed, now)


def evening_start(city, now):
    """Start of the evening request: EVENING_HOUR plus a fixed offset of up to two hours per installation, to spread
    the load.
    The machine id only determines the offset and is never sent."""
    import uuid  # needed once a day
    shift = int(hashlib.sha256(("%s %s" % (city, uuid.getnode())).encode()).hexdigest(), 16) % EVENING_SPREAD
    return now.replace(hour=EVENING_HOUR, minute=0, second=0, microsecond=0) + timedelta(minutes=shift)


def record_evening(extra, data, now):
    """Once every evening saves rp5 and model forecasts for tomorrow, for the hint.
    A separate file: the accuracy metrics use morning snapshots only."""
    city, lat, lon = data.get("city"), data.get("lat"), data.get("lon")
    if not extra or lat is None or lon is None or now < evening_start(city, now):
        return
    path = os.path.join(VERIFY_DIR, "evening.jsonl")
    today = now.date().isoformat()
    if any(x.get("city") == city and x.get("got", "")[:10] == today for x in read_jsonl(path)):
        return
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and now.timestamp() - x.get("ts", 0) < EVENING_FRESH
           for x in read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl"))):
        return  # the computer was turned on in the evening: the daily snapshot is recent enough
    got = fetch_models(lat, lon, now)
    if not got:
        return
    day = (now.date() + timedelta(days=1)).isoformat()
    srcs = {src: x for src, (_, days) in got.items() for x in days if x["d"] == day}
    srcs.update({"rp5": x for x in extra["days"] if x["d"] == day})
    append_jsonl(path, {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(now.timestamp()),
                         "day": day, "src": srcs})
    prune_jsonl(path, now)
