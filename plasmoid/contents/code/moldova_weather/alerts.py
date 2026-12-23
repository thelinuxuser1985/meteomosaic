"""Сбор всех предупреждений в alerts.json: ленты стран, землетрясения USGS, расчёт по прогнозу.

Ленты скачиваются целиком, отбор по городу делается здесь же: наружу уходит только страна (имя ленты MeteoAlarm).
Координаты города отправляются только в NWS (США) и только с согласия пользователя."""
import os
import re
import sys
import urllib.parse
from datetime import datetime

from .cap import generic_cap_alerts, is_us, nws_alerts
from .common import CACHE_DIR, GEO_PATH, ParseError, clean_text, haversine, read_old, write_atomic
from .dom import parse_html
from .dwd import dwd_alerts, geo_add_kreis, is_germany
from .meteoalarm import meteoalarm_alerts
from .net import fetch, fetch_json, set_deadline, short_error
from .rp5 import crumbs, page_url, parse_coords

ALERTS_DEADLINE = 40  # секунд на всю фазу предупреждений (служба убивается через 150 с)
ALERTS_PATH = os.path.join(CACHE_DIR, "alerts.json")
USGS_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"
# пороги расчёта по прогнозу (м/с, °C)
TH_WIND = 15.0
TH_GUST = 20.0
TH_SWING = 8.0       # разница средней суточной температуры соседних дней
TH_HEAT = 35.0
TH_FROST = -20.0
# землетрясения: (радиус км, магнитуда от)
QUAKE_RULES = ((300, 4.0), (1000, 6.0))
QUAKE_MAX_AGE = 24 * 3600
QUAKE_EVERY = 55 * 60   # лента весит ~10 КБ вместе с соединением, а касается города редко: раз в час


def geo_info(city, data, cfg):
    """Английские названия страны/области/города и координаты (кэш geo.json; на en-странице — один раз)."""
    if city.startswith("om:"):  # Open-Meteo: английские названия взяты у геокодера при выборе места
        om = cfg.get("om_city") or {}
        en = om.get("en") or {}
        if not en.get("country"):
            raise ParseError("can't determine the country of the place")
        names = [x for x in (en.get("country"), en.get("region"), en.get("name")) if x]
        de = om.get("de") or {}
        return {"country": en["country"], "region": en.get("region") or "", "place": en.get("name") or "",
                "names": names, "lat": om["lat"], "lon": om["lon"],
                "place_de": de.get("name") or "", "admin2_de": de.get("admin2") or ""}
    cache = read_old(GEO_PATH) or {}
    g = cache.get(city)
    if g and g.get("country") and g.get("lat") is not None:
        if is_germany(g["country"]) and "admin2_de" not in g:
            geo_add_kreis(g)
            cache[city] = g
            write_atomic(GEO_PATH, cache)
        return g
    text, _ = fetch(page_url(city, "en"), "en")
    links = [x.split(" / ")[0] for x in crumbs(parse_html(text))]
    lat, lon = data.get("lat"), data.get("lon")
    if lat is None:
        lat, lon = parse_coords(text)
    if len(links) < 3 or lat is None:
        raise ParseError("can't determine the country and coordinates of the city")
    g = {"country": links[1], "region": links[-2], "place": links[-1], "names": links[1:], "lat": lat, "lon": lon}
    if is_germany(g["country"]):
        geo_add_kreis(g)
    cache[city] = g
    if len(cache) > 20:  # старые города не копим
        cache = {city: g}
    write_atomic(GEO_PATH, cache)
    return g


def quake_alerts(geo, now):
    feed = fetch_json(USGS_URL)
    out = []
    ts = now.timestamp()
    for f in feed.get("features", []):
        try:
            pr, co = f["properties"], f["geometry"]["coordinates"]
            mag, t = float(pr["mag"]), pr["time"] / 1000.0
            km = haversine(geo["lat"], geo["lon"], co[1], co[0])
        except (KeyError, TypeError, ValueError, IndexError):
            continue
        if ts - t > QUAKE_MAX_AGE or t > ts + 600:
            continue
        if not any(km <= r and mag >= m for r, m in QUAKE_RULES):
            continue
        out.append({
            "id": "q:" + clean_text(f.get("id"), 40), "kind": "quake", "source": "usgs",
            "level": 3 if mag >= 6 else (2 if mag >= 5 else 1), "start": t, "end": t + QUAKE_MAX_AGE,
            "mag": round(mag, 1), "km": int(round(km)), "place": clean_text(pr.get("place"), 100),
            "url": "https://earthquake.usgs.gov/earthquakes/eventpage/%s" % urllib.parse.quote(str(f.get("id", "")), safe="")
                   if re.fullmatch(r"[A-Za-z0-9]+", str(f.get("id", ""))) else "",
        })
    out.sort(key=lambda x: -x["start"])
    return out[:5]


def forecast_alerts(data, now):
    """Резкие явления по прогнозу rp5 на ближайшие трое суток (язык текста выбирает виджет)."""
    out = []
    days = data.get("days") or []
    ts = now.timestamp()

    def day_span(iso):
        try:
            d0 = datetime.fromisoformat(iso).replace(tzinfo=now.tzinfo).timestamp()
        except ValueError:
            return None, None
        return d0, d0 + 86400

    def add(kind, iso, level, **vals):
        st, en = day_span(iso)
        if st is None or en < ts:
            return
        out.append({"id": "fc:%s:%s" % (kind, iso), "kind": kind, "source": "forecast",
                    "level": level, "start": st, "end": en, "date": iso,
                    "url": data.get("source_url") or "", **vals})

    for i, d in enumerate(days[:4]):
        wind = max([x for x in (d.get("wind_max"), d.get("gust_max")) if x is not None] or [0])
        if (d.get("gust_max") or 0) >= TH_GUST or (d.get("wind_max") or 0) >= TH_WIND:
            add("wind", d["date"], 3 if wind >= 25 else 2, v=wind, w=d.get("wind_max"), g=d.get("gust_max"))
        if d.get("tmax") is not None and d["tmax"] >= TH_HEAT:
            add("heat", d["date"], 2 if d["tmax"] >= 38 else 1, v=d["tmax"], hi=d["tmax"], lo=d.get("tmin"))
        if d.get("tmin") is not None and d["tmin"] <= TH_FROST:
            add("frost", d["date"], 2 if d["tmin"] <= -25 else 1, v=d["tmin"], hi=d.get("tmax"), lo=d["tmin"])
        if d.get("pint", 0) >= 3 and d.get("ptype") in ("rain", "snow"):
            add(d["ptype"], d["date"], 1)
        if i > 0 and None not in (d.get("tmax"), d.get("tmin"), days[i - 1].get("tmax"), days[i - 1].get("tmin")):
            m1 = (d["tmax"] + d["tmin"]) / 2.0
            m0 = (days[i - 1]["tmax"] + days[i - 1]["tmin"]) / 2.0
            if abs(m1 - m0) >= TH_SWING:
                add("swing", d["date"], 2 if abs(m1 - m0) >= 12 else 1, v=int(round(m1 - m0)),
                    t0=int(round(m0)), t1=int(round(m1)))
    return out


def update_alerts(data, cfg, now):
    """Обёртка: вся фаза предупреждений укладывается в общий срок ALERTS_DEADLINE секунд."""
    set_deadline(ALERTS_DEADLINE)
    try:
        return _update_alerts(data, cfg, now)
    finally:
        set_deadline(None)


def _update_alerts(data, cfg, now):
    """Собирает alerts.json. Сбой одного источника не мешает остальным: его прежние записи остаются."""
    old = read_old(ALERTS_PATH) or {}
    if old.get("city") != data.get("city"):
        old = {}
    old_items = old.get("items", [])
    quake_ts = old.get("quake_ts") or 0  # когда последний раз удалось спросить USGS об этом городе
    status, items = {}, []
    src = cfg.get("alert_sources", [])
    ts = now.timestamp()

    def keep(source):
        return [i for i in old_items if i.get("source") == source and (i.get("end") or 0) > ts]

    # «Тревожно»: действует предупреждение MeteoAlarm, прогноз обещает опасную погоду в ближайшие 48 ч
    # или станция сообщила туман (видимость меньше 1 км, в прогнозе его нет) —
    # тогда ленту MeteoAlarm проверяем при каждом обновлении, иначе реже (ma_interval). Считается локально.
    fc_items = forecast_alerts(data, now)
    ma_active = (bool(keep("meteoalarm")) or bool((data.get("current") or {}).get("fog"))
                 or any((a.get("start") or 0) < ts + 48 * 3600 for a in fc_items))

    geo = None
    if "ma" in src or "quake" in src:
        try:
            geo = geo_info(data["city"], data, cfg)
        except Exception as e:
            status["geo"] = short_error(e)
    if "ma" in src:
        if geo:
            try:
                if is_us(geo["country"]):
                    # США: без согласия на отправку координат официальных предупреждений нет
                    got, st = nws_alerts(geo, now) if cfg.get("alert_precise") else ([], "needs_coords")
                elif is_germany(geo["country"]):
                    # Германия: лента DWD (21 КБ, 304 без изменений) вместо 4 МБ MeteoAlarm
                    try:
                        got, st = dwd_alerts(geo, cfg, now)
                        st = "dwd:" + st
                    except Exception:
                        items += keep("dwd")
                        raise
                else:
                    got, st = meteoalarm_alerts(geo, cfg, now, ma_active)
                if st == "unsupported" and not is_us(geo["country"]):  # не европейская страна MeteoAlarm: общий каталог Alert Hub
                    got, st = generic_cap_alerts(geo, cfg, now)
                    st = st if st == "unsupported" else "cap:" + st
                items += got
                status["meteoalarm"] = st
            except Exception as e:
                items += keep("meteoalarm") + keep("cap")
                status["meteoalarm"] = "error: " + short_error(e)
        else:
            items += keep("meteoalarm") + keep("cap")
    if "quake" in src:
        if ts - quake_ts < QUAKE_EVERY:
            items += keep("usgs")
            status["usgs"] = "ok"
        elif geo:
            try:
                items += quake_alerts(geo, now)
                status["usgs"] = "ok"
                quake_ts = int(ts)
            except Exception as e:
                items += keep("usgs")
                status["usgs"] = "error: " + short_error(e)
        else:
            items += keep("usgs")
    if "fc" in src:
        items += fc_items
        status["forecast"] = "ok"
    items = [i for i in items if (i.get("end") or ts + 1) > ts]
    items.sort(key=lambda i: (-i["level"], i.get("start") or 0))
    write_atomic(ALERTS_PATH, {"city": data.get("city"), "updated_ts": int(ts), "sources": src,
                               "quake_ts": quake_ts, "precise": bool(cfg.get("alert_precise")), "status": status, "items": items})
    return items


def try_alerts(data, cfg, now):
    """Предупреждения — дополнение: любой их сбой не должен ломать обновление погоды."""
    try:
        update_alerts(data, cfg, now)
    except Exception as e:
        print("alerts error:", short_error(e), file=sys.stderr)
