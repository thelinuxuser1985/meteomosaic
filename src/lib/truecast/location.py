"""Местоположение по IP — для поездок, только если пользователь включил auto_location."""
import json
import os
import re
import socket
import sys
import unicodedata

from .browse import browse
from .common import CACHE_DIR, haversine, read_old, write_atomic
from .config import OM_SOURCE, current_city, save_config
from .countries import COUNTRY_PATHS
from .net import fetch_raw, is_offline, short_error
from .openmeteo import om_city_from_id, om_load, om_search
from .rp5 import load_and_build


# Наружу: один запрос к free.freeipapi.com (сервис видит IP и, по своей политике, пишет журнал запросов) — не чаще раза
# в LOC_EVERY или при смене сети (другой шлюз). Город ищется в английских списках rp5 по названию (поиск rp5 закрыт),
# найденный пункт сверяется по расстоянию с координатами из IP. Координаты никуда не отправляются.

LOC_URL = "https://free.freeipapi.com/api/v1/json/"
LOC_PATH = os.path.join(CACHE_DIR, "location.json")
LOC_EVERY = 6 * 3600      # без смены сети — не чаще раза в 6 ч
LOC_RETRY = 3600          # после сбоя сервиса — через час
LOC_BROWSE_MAX = 8        # запросов обзора rp5 на один поиск (с паузой, кэш 7 дней)
LOC_KM_NAME = 60          # найденный по названию пункт должен быть ближе
LOC_KM_REGION = 80        # главный пункт региона (запасной вариант)


def network_fp():
    """Отпечаток сети без запросов наружу: адрес и MAC шлюза по умолчанию (другой роутер — другая сеть)."""
    try:
        with open("/proc/net/route") as f:
            for line in f.readlines()[1:]:
                x = line.split()
                if len(x) > 2 and x[1] == "00000000" and x[2] != "00000000":
                    gw = socket.inet_ntoa(bytes.fromhex(x[2])[::-1])
                    break
            else:
                return ""
        mac = ""
        with open("/proc/net/arp") as f:
            for line in f.readlines()[1:]:
                y = line.split()
                if y and y[0] == gw and len(y) > 3:
                    mac = y[3]
        return gw + "|" + mac
    except (OSError, ValueError):
        return ""


def _loc_norm(name):
    name = re.split(r"\s*[(/,]", name or "")[0]  # «Munich (airport)», «Berlin / Dahlem» → основа названия
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", name)


def rp5_candidates(cc, region, name, now):
    """Пункты rp5 для города из IP: [(адрес, "name"|"region")], сначала совпадения по названию."""
    slug = COUNTRY_PATHS.get((cc or "").upper())
    want, wreg = _loc_norm(name), _loc_norm(region)
    if not slug or not want:
        return []
    budget = [LOC_BROWSE_MAX]
    found, fallback = [], []

    def get(path):
        if budget[0] <= 0:
            return []
        budget[0] -= 1
        return browse(path, "en", now).get("items") or []

    def scan(items):
        for it in items:
            pts = ([{"name": it["name"], "city": it["city"]}] if it.get("city") and not it.get("path") else [])
            for pl in pts + (it.get("places") or []):
                if pl.get("city") and _loc_norm(pl["name"]) == want:
                    # «Munich» раньше, чем «Munich (airport)»
                    found.append((0 if "(" not in pl["name"] else 1, pl["city"]))

    items = get("/" + slug)
    scan(items)
    if not found and wreg:
        regs = [it for it in items if it.get("path") and (_loc_norm(it["name"]) == wreg
                or (len(wreg) > 3 and (wreg in _loc_norm(it["name"]) or _loc_norm(it["name"]) in wreg)))]
        for r in regs[:1]:
            sub = get(r["path"])
            scan(sub)
            for s2 in [x for x in sub if x.get("path")]:
                if found or budget[0] <= 0:
                    break
                scan(get(s2["path"]))
            if r.get("city"):
                fallback.append(r["city"])
    out, seen = [], set()
    for _, u in sorted(found):
        if u not in seen:
            seen.add(u)
            out.append((u, "name"))
    for u in fallback:
        if u not in seen:
            seen.add(u)
            out.append((u, "region"))
    return out


def try_locate(cfg, now, force=False):
    """Определяет место по IP, когда пора. Возвращает (данные, канонический адрес) найденного пункта или None.
    Состояние и итог — в location.json (его показывает виджет)."""
    st = read_old(LOC_PATH) or {}
    fp = network_fp()
    ts = now.timestamp()
    new_net = fp != st.get("fp")
    if not force:
        if st.get("error_ts") and ts - st["error_ts"] < LOC_RETRY and not new_net:
            return None
        if not new_net and ts - (st.get("ts") or 0) < LOC_EVERY:
            return None
    try:
        g = json.loads(fetch_raw(LOC_URL))
        lat, lon = float(g["latitude"]), float(g["longitude"])
        cc, name, region = str(g.get("countryCode") or ""), str(g.get("cityName") or ""), str(g.get("regionName") or "")
    except Exception as e:
        if not is_offline(e):  # «нет сети» (например, сразу после сна) — попробуем при следующем запуске
            write_atomic(LOC_PATH, dict(st, fp=fp, error_ts=int(ts), error=short_error(e)))
        raise
    res = {"fp": fp, "ts": int(ts), "cc": cc, "name": name, "region": region, "lat": round(lat, 2), "lon": round(lon, 2),
           "found": False, "city": ""}
    if cfg.get("source") == OM_SOURCE:
        return locate_om(cfg, st, res, str(g.get("countryName") or ""), now)
    # то же место, что и в прошлый раз, и город уже стоит — ничего не ищем
    if (st.get("found") and st.get("cc") == cc and st.get("name") == name and st.get("city")
            and st["city"] == cfg.get("city")):
        res.update(found=True, city=st["city"], km=st.get("km"), place=st.get("place"))
        write_atomic(LOC_PATH, res)
        return None
    try:
        cands = rp5_candidates(cc, region, name, now)
        for url, kind in cands[:3]:
            data, canon = load_and_build(url, cfg["lang"], now)
            if data.get("lat") is None:
                continue
            km = haversine(lat, lon, data["lat"], data["lon"])
            if km <= (LOC_KM_NAME if kind == "name" else LOC_KM_REGION):
                res.update(found=True, city=canon, km=round(km), place=data.get("place", ""), kind=kind)
                write_atomic(LOC_PATH, res)
                return data, canon
    except Exception as e:
        res.update(error=short_error(e))
    write_atomic(LOC_PATH, res)
    return None


def locate_om(cfg, st, res, country, now):
    """Поездки при источнике Open-Meteo: пункт геокодера с тем же названием рядом с местом по IP,
    иначе — сами координаты по IP с названием от сервиса IP."""
    if (st.get("found") and st.get("cc") == res["cc"] and st.get("name") == res["name"] and st.get("city")
            and st["city"] == current_city(cfg)):
        res.update(found=True, city=st["city"], km=st.get("km"), place=st.get("place"), kind=st.get("kind"))
        write_atomic(LOC_PATH, res)
        return None
    lang, om, kind, km = cfg["lang"], None, "coords", 0
    try:
        if res["name"]:
            best = None
            for it in om_search(res["name"], lang)["items"]:
                d = haversine(res["lat"], res["lon"], it["lat"], it["lon"])
                if (not res["cc"] or it["cc"] == res["cc"].upper()) and d <= LOC_KM_NAME and (best is None or d < best[0]):
                    best = (d, it)
            if best:
                om, kind, km = om_city_from_id(best[1]["id"], lang), "name", round(best[0])
    except Exception as e:
        print("location search error:", short_error(e), file=sys.stderr)
    if om is None:
        om = {"id": None, "lat": res["lat"], "lon": res["lon"], "name": res["name"], "region": res["region"],
              "country": country, "cc": res["cc"].upper(), "lang": lang,
              "en": {"name": res["name"], "region": res["region"], "country": country}}
    cfg["om_city"] = om
    save_config(cfg)
    try:
        data = om_load(cfg, lang, now)
    except Exception as e:
        res.update(error=short_error(e))
        write_atomic(LOC_PATH, res)
        return None
    res.update(found=True, city=data["city"], km=km, place=data["place"], kind=kind)
    write_atomic(LOC_PATH, res)
    return data, data["city"]
