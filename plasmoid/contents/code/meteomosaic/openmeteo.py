"""Open-Meteo weather source: place search and forecast in the same format as rp5.

Places come from the Open-Meteo geocoder (--search) and are stored in config.json (om_city: id, coordinates, names
in the widget's language and in English for alert feeds). The forecast uses the best_match model and the city's
time zone.
Choosing this source means consent to send coordinates. Data CC BY 4.0: "Weather data by Open-Meteo.com"."""
import json
import math
import re
import sys
import urllib.parse

from .common import GEO_PATH, OM_GEO_URL, ParseError, clean_text, haversine, read_old
from .config import OM_SOURCE, om_city_id, save_config
from .net import fetch_raw, short_error
from .weather import day_amounts, icon_for, rest_chance, weather_text, wind_dir

OM_EVERY = 55 * 60  # one request an hour, with 5 min of slack for the schedule
OM_FC_URL = ("https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
             "&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,"
             "surface_pressure,wind_speed_10m,wind_direction_10m,wind_gusts_10m,precipitation"
             "&hourly=temperature_2m,weather_code,wind_speed_10m,wind_direction_10m,is_day,precipitation,"
             "snowfall,precipitation_probability"
             "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum,"
             "wind_speed_10m_max,wind_gusts_10m_max,wind_direction_10m_dominant,"
             "relative_humidity_2m_mean,precipitation_probability_max"
             "&wind_speed_unit=ms&timezone=auto&forecast_days=7&forecast_hours=48")
OM_SITE = "https://open-meteo.com/"
HPA_TO_MMHG = 0.750062

# WMO weather code → (text key, precipitation type, intensity 1..3, cloud level 0..3)
WMO = {
    0: ("clear", None, 0, 0), 1: ("mainly_clear", None, 0, 1), 2: ("partly", None, 0, 2), 3: ("overcast", None, 0, 3),
    45: ("fog", None, 0, 3), 48: ("rime_fog", None, 0, 3),
    51: ("drizzle", "rain", 1, 3), 53: ("drizzle", "rain", 1, 3), 55: ("drizzle_h", "rain", 2, 3),
    56: ("fz_drizzle", "rain", 1, 3), 57: ("fz_drizzle", "rain", 2, 3),
    61: ("rain_l", "rain", 1, 3), 63: ("rain", "rain", 2, 3), 65: ("rain_h", "rain", 3, 3),
    66: ("fz_rain", "rain", 1, 3), 67: ("fz_rain", "rain", 2, 3),
    71: ("snow_l", "snow", 1, 3), 73: ("snow", "snow", 2, 3), 75: ("snow_h", "snow", 3, 3), 77: ("grains", "snow", 1, 3),
    80: ("shower_l", "rain", 1, 2), 81: ("shower", "rain", 2, 2), 82: ("shower_h", "rain", 3, 2),
    85: ("snowsh_l", "snow", 1, 2), 86: ("snowsh_h", "snow", 3, 2),
    95: ("thunder", "rain", 2, 3), 96: ("thunder_hail", "rain", 3, 3), 99: ("thunder_hail", "rain", 3, 3),
}
OM_GEO_LANG = {"ua": "uk", "cn": "zh"}  # widget language → geocoder language


def _r(x):
    """Rounds half up (−0.5 → 0, 0.5 → 1), like the integer values on rp5."""
    return None if x is None else int(math.floor(float(x) + 0.5))


def wmo_text(code, lang):
    w = WMO.get(code)
    return weather_text(w[0], lang) if w else ""


def wmo_icon(code, night, ptype=None, pint=None):
    """Same icons as for rp5 (icon_for), plus fog, thunderstorm and freezing precipitation."""
    w = WMO.get(code)
    if not w:
        return "weather-none-available"
    if code in (45, 48):
        return "weather-fog"
    if code >= 95:
        return "weather-storm-night" if night else "weather-storm-day"
    if code in (56, 57, 66, 67):
        return "weather-freezing-rain"
    return icon_for({0: None, 1: 3, 2: 5, 3: 7}[w[3]], ptype or w[1], pint if pint is not None else w[2], night)


OM_TWIN_KM = 15  # entries with the same label this close are one town


def om_place_fields(item):
    """Geocoder answer → short place fields."""
    return {"name": clean_text(item.get("name"), 80), "region": clean_text(item.get("admin1"), 80),
            "admin2": clean_text(item.get("admin2"), 80),
            "country": clean_text(item.get("country"), 80), "cc": clean_text(item.get("country_code"), 3).upper()}


def om_distinct(items):
    """Makes places with the same label distinguishable. The geocoder often lists one town twice a few kilometres apart:
    only the larger entry is kept. Real namesakes in one region get a detail: the district or, without it, coordinates."""
    out = []
    for x in items:
        twin = next((y for y in out if (x["name"], x["region"], x["country"]) == (y["name"], y["region"], y["country"])
                     and haversine(x["lat"], x["lon"], y["lat"], y["lon"]) <= OM_TWIN_KM
                     and not (x["district"] and y["district"] and x["district"] != y["district"])), None)
        if twin is None:
            out.append(x)
        elif x["population"] > twin["population"]:
            out[out.index(twin)] = x
    for x in out:
        same = [y for y in out if (x["name"], x["region"], x["country"]) == (y["name"], y["region"], y["country"])]
        x["detail"] = ""
        if len(same) > 1:
            unique = x["district"] and sum(y["district"] == x["district"] for y in same) == 1
            x["detail"] = x["district"] if unique else "%.2f, %.2f" % (x["lat"], x["lon"])
    return out


def om_search(text, lang):
    """Searches a place by name with the Open-Meteo geocoder. Only the typed text is sent."""
    q = urllib.parse.urlencode({"name": text.strip()[:80], "count": 10, "format": "json",
                                "language": OM_GEO_LANG.get(lang, lang)})
    feed = json.loads(fetch_raw(OM_GEO_URL + "search?" + q))
    items = []
    for it in feed.get("results") or []:
        if it.get("id") is None or it.get("latitude") is None:
            continue
        x = om_place_fields(it)
        x["is_country"] = str(it.get("feature_code") or "").startswith("PCL")
        x.update(id=int(it["id"]), lat=round(float(it["latitude"]), 2), lon=round(float(it["longitude"]), 2),
                 district=x["admin2"] or clean_text(it.get("admin3"), 80), population=int(it.get("population") or 0))
        items.append(x)
    return {"ok": True, "items": om_distinct(items)}


def om_get(pid, lang):
    feed = json.loads(fetch_raw(OM_GEO_URL + "get?" + urllib.parse.urlencode(
        {"id": int(pid), "language": OM_GEO_LANG.get(lang, lang)})))
    if feed.get("latitude") is None:
        raise ValueError("place not found")
    return feed


def om_city_from_id(pid, lang):
    """Place by geocoder id, with names in the widget's language and in English (for alert feeds)."""
    it = om_get(pid, lang)
    city = om_place_fields(it)
    city.update(id=int(pid), lat=round(float(it["latitude"]), 2), lon=round(float(it["longitude"]), 2), lang=lang)
    en = it if lang == "en" else om_get(pid, "en")
    city["en"] = om_place_fields(en)
    if city["cc"] == "DE":  # the DWD feed needs German names of the place and district (Kreis)
        de = it if lang == "de" else om_get(pid, "de")
        # for Germany, GeoNames admin2 is Regierungsbezirk and admin3 is Kreis
        city["de"] = {"name": clean_text(de.get("name"), 80), "admin2": clean_text(de.get("admin3"), 80)}
    return city


def om_city_arg(arg, cfg, old):
    """Place key: a geocoder id ("618405", "om:618405") or coordinates ("om:46.29,28.66"). Coordinates are the
    fallback when rp5 is unavailable; names then come from the last rp5 data and the geo.json cache."""
    v = str(arg).strip()
    if v.startswith("om:"):
        v = v[3:]
    if re.fullmatch(r"\d+", v):
        return om_city_from_id(int(v), cfg["lang"])
    m = re.fullmatch(r"(-?\d{1,2}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)", v)
    if not m:
        raise ValueError("bad place: use a geocoder id or lat,lon")
    lat, lon = round(float(m.group(1)), 2), round(float(m.group(2)), 2)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("bad coordinates")
    om = {"id": None, "lat": lat, "lon": lon, "name": "", "region": "", "country": "", "cc": "", "lang": cfg["lang"],
          "en": {"name": "", "region": "", "country": ""}}
    if old and old.get("lat") is not None and haversine(lat, lon, old["lat"], old["lon"]) < 5:
        om.update(name=old.get("place") or "", region=old.get("region") or "")
        g = (read_old(GEO_PATH) or {}).get(old.get("city") or "")
        if g:
            om["en"] = {"name": g.get("place") or "", "region": g.get("region") or "", "country": g.get("country") or ""}
    return om


def om_refresh_names(cfg, lang):
    """Updates the place names after a language change; on failure the old ones stay."""
    om = cfg.get("om_city")
    if not om or om.get("lang") == lang or not om.get("id"):
        return
    try:
        it = om_get(om["id"], lang)
    except Exception as e:
        print("place names error:", short_error(e), file=sys.stderr)
        return
    om.update(om_place_fields(it), lang=lang)
    save_config(cfg)


def om_build(feed, now, om, lang):
    """Open-Meteo forecast → data.json format (°C, m/s, mmHg)."""
    cur, hr, dl = feed.get("current") or {}, feed.get("hourly") or {}, feed.get("daily") or {}
    if cur.get("temperature_2m") is None or not dl.get("time"):
        raise ParseError("Open-Meteo answer has no forecast")
    code = cur.get("weather_code")
    night = cur.get("is_day") == 0
    w = WMO.get(code) or ("", None, 0, 0)
    desc = wmo_text(code, lang)
    precip_now = desc if (w[1] or (cur.get("precipitation") or 0) > 0) else ""
    press = cur.get("surface_pressure")
    current = {
        "temp": _r(cur["temperature_2m"]), "feels": _r(cur.get("apparent_temperature")),
        "station_temp": None,  # Open-Meteo has no station observations
        "humidity": _r(cur.get("relative_humidity_2m")),
        "wind": _r(cur.get("wind_speed_10m")), "gust": _r(cur.get("wind_gusts_10m")),
        "wind_dir": wind_dir(cur.get("wind_direction_10m"), lang),
        "wind_deg": cur.get("wind_direction_10m"),
        "pressure": _r(press * HPA_TO_MMHG) if press is not None else None,
        "description": desc, "phenomena": precip_now,
        "icon": wmo_icon(code, night),
    }

    def col(src, key, i):
        v = src.get(key) or []
        return v[i] if i < len(v) else None

    strip = []
    for i, t in enumerate(hr.get("time") or []):
        temp = col(hr, "temperature_2m", i)
        if temp is None:
            continue
        c = col(hr, "weather_code", i)
        hw = WMO.get(c) or ("", None, 0, 0)
        snow = hw[1] == "snow"  # snow is in centimetres, as on rp5
        amount = col(hr, "snowfall" if snow else "precipitation", i) if hw[1] else None
        strip.append({"date": t[:10], "hour": int(t[11:13]), "temp": _r(temp),
                      "icon": wmo_icon(c, col(hr, "is_day", i) == 0),
                      "precip": wmo_text(c, lang) if hw[1] else "", "amount": amount,
                      "amount_unit": "" if amount is None else "cm" if snow else "mm",
                      "chance": col(hr, "precipitation_probability", i), "wind": _r(col(hr, "wind_speed_10m", i)),
                      "wind_dir": wind_dir(col(hr, "wind_direction_10m", i), lang),
                      "wind_deg": col(hr, "wind_direction_10m", i)})
        if len(strip) >= 25:
            break

    days = []
    for i, d in enumerate(dl.get("time") or []):
        tmax, tmin = col(dl, "temperature_2m_max", i), col(dl, "temperature_2m_min", i)
        if tmax is None or tmin is None:
            continue
        c = col(dl, "weather_code", i)
        dw = WMO.get(c) or ("", None, 0, 0)
        ptype, pint = dw[1], 0
        if ptype == "snow":  # daily intensity from the daily sum: the daily code is only the strongest phenomenon
            s = col(dl, "snowfall_sum", i) or 0
            pint = 1 if s < 2 else (2 if s < 7 else 3)
        elif ptype == "rain":
            s = col(dl, "precipitation_sum", i) or 0
            pint = 1 if s < 3 else (2 if s < 15 else 3)
        days.append({
            "date": d, "tmax": _r(tmax), "tmin": _r(tmin),
            "icon": wmo_icon(c, False, ptype, pint),
            "cloud": "" if ptype else wmo_text(c, lang), "precip": wmo_text(c, lang) if ptype else "",
            "ptype": ptype, "pint": pint,
            "wind_max": _r(col(dl, "wind_speed_10m_max", i)), "gust_max": _r(col(dl, "wind_gusts_10m_max", i)),
            "wind_dir": wind_dir(col(dl, "wind_direction_10m_dominant", i), lang),
            "wind_deg": col(dl, "wind_direction_10m_dominant", i),
            "pressure": None, "humidity": _r(col(dl, "relative_humidity_2m_mean", i)),
        })
        s = col(dl, "snowfall_sum" if ptype == "snow" else "precipitation_sum", i) if ptype else None
        days[-1].update(amounts={"cm" if ptype == "snow" else "mm": s} if s else {},
                        chance=col(dl, "precipitation_probability_max", i))
    # today: remaining hours only, as on rp5 (the first cell is the past hour)
    if days and strip[1:]:
        left = rest_chance({"%sT%02d" % (x["date"], x["hour"]): x["chance"] for x in strip[1:] if x["chance"] is not None},
                           days[0]["date"])
        days[0].update(amounts=day_amounts(strip[1:]).get(days[0]["date"], {}), chance=left)
    if len(days) < 3:
        raise ParseError("too few forecast days: %d" % len(days))
    return {
        "ok": True, "stale": False, "error": "",
        "place": om.get("name") or "", "region": om.get("region") or om.get("country") or "",
        "city": om_city_id(om), "lang": lang,
        "source": OM_SOURCE, "source_url": OM_SITE,
        "updated": now.isoformat(timespec="seconds"), "updated_ts": int(now.timestamp()),
        "city_date": days[0]["date"],
        "lat": om["lat"], "lon": om["lon"],
        "tz": clean_text(feed.get("timezone"), 60), "utc_offset": feed.get("utc_offset_seconds"),
        "current": current, "days": days, "hourly": strip,
    }


def om_load(cfg, lang, now):
    om = cfg.get("om_city")
    if not om:
        raise ValueError("no city chosen")
    om_refresh_names(cfg, lang)
    feed = json.loads(fetch_raw(OM_FC_URL % (om["lat"], om["lon"])))
    return om_build(feed, now, cfg["om_city"], lang)
