"""Official forecasts of national weather services from the WMO World Weather Information Service (worldweather.wmo.int)."""
import json
import os
from datetime import datetime, timedelta

from .common import CACHE_DIR, ParseError, clean_text, haversine, read_old, write_atomic
from .net import fetch_json, is_offline, retry_after, short_error

# Off by default. The nearest city comes from a bundled table (tools/gen_wmo_cities.py), so WMO sees only the number of
# that city. The terms require naming the service as the source and reproducing the forecast accurately: values are
# shown as received, and the wording, which exists in English only, is not translated.

SRC = "WMO"
SITE = "worldweather.wmo.int"
JSON_URL = "https://worldweather.wmo.int/en/json/%d_en.json"
PAGE_URL = "https://worldweather.wmo.int/en/city.html?cityId=%d"
CITIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wmo_cities.json")
STATE = os.path.join(CACHE_DIR, "wmo.json")
MAX_KM = 40  # a more distant city says little about the place
EVERY = 12 * 3600  # seconds between requests
RETRY = 3 * 3600  # after a failure; then 6 → 12 h
STALE_DAYS = 2  # older issues are not shown


def nearest(data):
    """{id, name, org}: the nearest city with an official forecast, None if there is none within MAX_KM."""
    lat, lon = data.get("lat"), data.get("lon")
    if lat is None or lon is None:
        return None
    with open(CITIES, encoding="utf-8") as f:
        table = json.load(f)
    near = [x for x in table["cities"] if abs(x[1] - lat) < 1]  # a degree of latitude is 111 km
    if not near:
        return None
    x = min(near, key=lambda c: haversine(lat, lon, c[1], c[2]))
    km = haversine(lat, lon, x[1], x[2])
    return {"id": x[0], "name": x[3], "org": table["services"][x[4]]} if km <= MAX_KM else None


def _temp(s):
    """Temperature as an integer; None if it is missing: some services leave the minimum of the first day empty."""
    try:
        v = round(float(s))
    except (TypeError, ValueError):
        return None
    return v if -90 <= v <= 60 else None


def parse(res, city_id):
    """City answer → {issued, days: [{d, tmin, tmax, text}]}."""
    try:
        city = res["city"]
        fc = city["forecast"]
        if int(city["cityId"]) != city_id:
            raise ParseError("WMO: another city in the answer")
        days = []
        for x in fc["forecastDay"]:
            days.append({"d": datetime.strptime(x["forecastDate"], "%Y-%m-%d").date().isoformat(),
                         "tmin": _temp(x.get("minTemp")), "tmax": _temp(x.get("maxTemp")),
                         "text": clean_text(x.get("wxdesc") or x.get("weather"), 60)})
        issued = datetime.strptime(fc["issueDate"][:10], "%Y-%m-%d").date().isoformat() if days else None
    except (KeyError, TypeError, ValueError) as e:
        raise ParseError("WMO: unexpected answer (%s)" % type(e).__name__)
    return {"issued": issued, "days": days}


def load(place, now):
    """Requests the forecast when it is time and keeps it in the cache."""
    st, ts = read_old(STATE) or {}, now.timestamp()
    if st.get("id") != place["id"]:
        st = {"id": place["id"]}
    if ts < (st.get("next_ts") or 0) <= ts + EVERY:  # a later time means that the clock was changed
        return
    try:
        res = parse(fetch_json(JSON_URL % place["id"]), place["id"])
    except Exception as e:
        if not is_offline(e):  # being offline does not start a pause
            n = int(st.get("errors") or 0) + 1
            pause = min(EVERY, max(min(RETRY * 2 ** (n - 1), EVERY), retry_after(e)))
            write_atomic(STATE, dict(st, errors=n, next_ts=int(ts + pause), error=short_error(e)))
        raise
    write_atomic(STATE, dict(res, id=place["id"], ts=int(ts), next_ts=int(ts + EVERY)))


def hint(place, now):
    """Tomorrow's forecast for the window; None if there is no fresh issue. now is in the city's time zone."""
    st, today = read_old(STATE) or {}, now.date()
    if st.get("id") != place["id"] or not st.get("issued"):
        return None
    if (today - datetime.fromisoformat(st["issued"]).date()).days > STALE_DAYS:
        return None
    days = {x["d"]: x for x in st.get("days") or []}
    x, cur = days.get((today + timedelta(days=1)).isoformat()), days.get(today.isoformat()) or {}
    if not x or x["tmax"] is None:
        return None
    return {"day": x["d"], "tmin": x["tmin"], "tmax": x["tmax"], "text": x["text"], "lang": "en",
            "today": today.isoformat(), "today_text": cur.get("text") or "", "src": SRC, "url": PAGE_URL % place["id"],
            "org": place["org"], "place": place["name"]}
