"""Hourly chance of precipitation from Open-Meteo, for sources that do not provide it."""
import json
import os
import sys
from datetime import datetime, timedelta

from .common import CACHE_DIR, read_old, write_atomic
from .net import fetch_raw, is_offline, retry_after, short_error
from .sources import by_name
from .weather import rest_chance

# Requires the same consent as the model comparison (verify_models): coordinates (about 1 km) and the IP address are
# sent. Hours are in the city's local time; a value refers to the hour ending at the given time, like the rp5 amounts.
CHANCE_URL = ("https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
              "&hourly=precipitation_probability&daily=precipitation_probability_max"
              "&forecast_hours=48&forecast_days=8&timezone=auto")
CHANCE_PATH = os.path.join(CACHE_DIR, "chance.json")
CHANCE_EVERY = 3 * 3600
CHANCE_KEEP = 12 * 3600  # older data is not shown
CHANCE_RETRY = 3600  # after a failure: 1 h → 2 → 4 → 6 h
CHANCE_RETRY_MAX = 6 * 3600


def fetch_chance(data, old, now):
    """Fresh probabilities → contents of chance.json. On failure stores the pause and re-raises."""
    ts = int(now.timestamp())
    try:
        feed = json.loads(fetch_raw(CHANCE_URL % (data["lat"], data["lon"])))
        h, dl = feed.get("hourly") or {}, feed.get("daily") or {}
        hours = {t[:13]: int(p) for t, p in zip(h.get("time") or [], h.get("precipitation_probability") or [])
                 if p is not None and 0 <= p <= 100}
        days = {d: int(p) for d, p in zip(dl.get("time") or [], dl.get("precipitation_probability_max") or [])
                if p is not None and 0 <= p <= 100}
        if not hours:
            raise ValueError("no precipitation probability in the answer")
    except Exception as e:
        if not is_offline(e):  # being offline does not start a pause
            n = int(old.get("errors") or 0) + 1
            pause = max(min(CHANCE_RETRY * 2 ** (n - 1), CHANCE_RETRY_MAX), retry_after(e))
            write_atomic(CHANCE_PATH, dict(old, city=data["city"], errors=n, next_ts=int(ts + pause)))
        raise
    res = {"city": data["city"], "ts": ts, "next_ts": ts + CHANCE_EVERY, "errors": 0, "hours": hours, "days": days}
    write_atomic(CHANCE_PATH, res)
    return res


def apply_chance(data, hours, days):
    """Adds chance (%) to hours and days (today: remaining hours only). A multi-hour cell gets the maximum over its
    hours."""
    prev = None
    for x in data.get("hourly") or []:
        t = datetime.fromisoformat(x["date"]) + timedelta(hours=x["hour"])
        n = int((t - prev).total_seconds() // 3600) if prev else 1
        ps = [hours.get((t - timedelta(hours=k)).strftime("%Y-%m-%dT%H")) for k in range(max(1, min(n, 6)))]
        ps = [p for p in ps if p is not None]
        if ps:
            x["chance"] = max(ps)
        prev = t
    strip, today = data.get("hourly") or [], data.get("city_date")
    first = "%sT%02d" % (strip[0]["date"], strip[0]["hour"]) if strip else ""
    for x in data.get("days") or []:
        p = rest_chance({h: v for h, v in hours.items() if h >= first}, today) if x["date"] == today else days.get(x["date"])
        if p is not None:
            x["chance"] = p


def try_chance(data, cfg, now):
    """Adds the chance of precipitation unless the source already has it. A failure does not affect the weather.
    Returns True if the data was changed."""
    if by_name(data.get("source")).has_chance or not cfg.get("verify_models") or data.get("lat") is None or data.get("lon") is None:
        return False
    st, ts = read_old(CHANCE_PATH) or {}, now.timestamp()
    if st.get("city") != data["city"] or (st.get("hours") and "days" not in st):
        st = {}
    if ts >= (st.get("next_ts") or 0):
        try:
            st = fetch_chance(data, st, now)
        except Exception as e:
            print("precipitation chance error:", short_error(e), file=sys.stderr)
    if not st.get("hours") or ts - (st.get("ts") or 0) > CHANCE_KEEP:
        return False
    apply_chance(data, st["hours"], st["days"])
    return True
