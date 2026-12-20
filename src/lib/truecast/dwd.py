"""Предупреждения Германии прямо от DWD (21 КБ сжатого вместо 4 МБ у MeteoAlarm)."""
import hashlib
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from .alert_text import alert_type, fix_caps, norm_name
from .common import CACHE_DIR, OM_GEO_URL, USER_AGENT, clean_text, haversine, read_old, write_atomic
from .net import MAX_FEED, feed_url_ok, fetch_raw, net_timeout, open_checked, read_body, short_error


def geo_add_kreis(g):
    """Город rp5 в Германии: немецкие названия места и района (Kreis) для ленты DWD — геокодер Open-Meteo по названию
    города (координаты не уходят), ближайший пункт в 30 км. Сбой — без района (останется совпадение по названию города)."""
    try:
        q = urllib.parse.urlencode({"name": g["place"][:80], "count": 10, "format": "json", "language": "de"})
        best = None
        for it in json.loads(fetch_raw(OM_GEO_URL + "search?" + q)).get("results") or []:
            if str(it.get("country_code", "")).upper() != "DE" or it.get("latitude") is None:
                continue
            d = haversine(g["lat"], g["lon"], float(it["latitude"]), float(it["longitude"]))
            if d <= 30 and (best is None or d < best[0]):
                best = (d, it)
        # ничего не нашлось — запоминаем пустые (не спрашивать снова); при сбое ключей нет — спросим в следующий раз
        g["admin2_de"] = clean_text(best[1].get("admin3"), 80) if best else ""  # Kreis — admin3 (admin2 — округ)
        g["place_de"] = clean_text(best[1].get("name"), 80) if best else ""
    except Exception as e:
        print("kreis lookup error:", short_error(e), file=sys.stderr)


# Лента warnapp DWD — все районы (Kreise) Германии одним файлом, с Last-Modified: повторный запрос с If-Modified-Since
# при отсутствии изменений даёт пустой ответ 304. Тексты только на немецком. «Quelle: Deutscher Wetterdienst».
DWD_URL = "https://www.dwd.de/DWD/warnungen/warnapp/json/warnings.json"
DWD_CACHE = os.path.join(CACHE_DIR, "dwd.json")
DWD_SITE = "https://www.dwd.de/DE/wetter/warnungen/warnWetter_node.html"
DWD_WORDS = [  # событие DWD (нем.) → тип; порядок важен
    ("thunder", r"gewitter|hagel|tornado"), ("fog", r"nebel"), ("heat", r"hitze|uv"), ("flood", r"tauwetter"),
    ("snow", r"gl[aä]tte|glatteis|schnee|schneeverweh|frost.*gl"), ("cold", r"frost|k[aä]lte"),
    ("rain", r"regen"), ("wind", r"sturm|orkan|b[oö]en|wind"),
]
KREIS_NOISE = re.compile(r"\b(landkreis|stadtkreis|kreisfreie|kreis|stadt|region|district|und|ohne|the|of)\b")


def dwd_type(event):
    ev = str(event or "").lower()
    for key, rx in DWD_WORDS:
        if re.search(rx, ev):
            return key
    return alert_type(event)


def kreis_tokens(name):
    """Значимые слова названия района: «Landkreis Görlitz» → {goerlitz}; умлауты — как в DWD (ö → o)."""
    n = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    n = KREIS_NOISE.sub(" ", n)
    return {w for w in re.split(r"[^a-z0-9]+", n) if len(w) > 2}


def dwd_feed(now):
    """Лента DWD с кэшем на диске: если с прошлого раза не менялась — ответ 304, берём сохранённую."""
    cache = read_old(DWD_CACHE) or {}
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Encoding": "gzip"}
    if cache.get("last_modified") and cache.get("data") is not None:
        headers["If-Modified-Since"] = cache["last_modified"]
    req = urllib.request.Request(DWD_URL, headers=headers)
    try:
        with open_checked(req, feed_url_ok, net_timeout()) as r:
            raw = read_body(r, MAX_FEED, MAX_FEED * 2)
            lm = r.headers.get("Last-Modified") or ""
    except urllib.error.HTTPError as e:
        if e.code == 304 and cache.get("data") is not None:
            return cache["data"]
        raise
    text = raw.decode("utf-8", "replace")
    m = re.search(r"\((\{.*\})\)\s*;?\s*$", text, re.S)  # JSONP: warnWetter.loadWarnings({...});
    feed = json.loads(m.group(1) if m else text)
    data = {"warnings": feed.get("warnings") or {}, "time": feed.get("time")}
    write_atomic(DWD_CACHE, {"last_modified": lm, "ts": int(now.timestamp()), "data": data})
    return data


def dwd_alerts(geo, cfg, now):
    """Районы DWD, к которым относится место: по названию района (Kreis, admin2) и самого места."""
    want = set()
    for n in (geo.get("admin2_de"), geo.get("place_de"), geo.get("place")) + tuple(cfg.get("alert_area", [])):
        want |= kreis_tokens(n)
    if not want:
        return [], "ok"
    feed = dwd_feed(now)
    ts = now.timestamp()
    out, seen = [], set()
    for cell, lst in feed["warnings"].items():
        for w in lst or []:
            if not (kreis_tokens(w.get("regionName")) & want):
                continue
            start = (w.get("start") or 0) / 1000 or None
            end = (w.get("end") or 0) / 1000 or None
            if (end is not None and end < ts) or (start is not None and start > ts + 48 * 3600):
                continue
            lvl = int(w.get("level") or 0)
            lvl = 1 if lvl <= 2 else (2 if lvl == 3 else 3)  # DWD: 2 — желтый, 3 — оранжевый, 4–5 — красный
            key = (w.get("event"), w.get("start"), w.get("end"))
            if key in seen:  # одно и то же предупреждение для соседних районов
                continue
            seen.add(key)
            ident = hashlib.sha1(("%s|%s|%s|%s" % (cell, w.get("event"), w.get("start"), w.get("end"))).encode()).hexdigest()[:16]
            out.append({
                "id": "dwd:" + ident, "kind": "official", "source": "dwd", "level": lvl,
                "start": start, "end": end, "event": clean_text(w.get("event"), 60),
                "etype": dwd_type(w.get("event")), "tlang": "de",
                "title": fix_caps(clean_text(w.get("headline") or w.get("event"), 120)),
                "text": fix_caps(clean_text((w.get("description") or "") + " " + (w.get("instruction") or ""), 700)),
                "url": DWD_SITE, "area": clean_text(w.get("regionName"), 80),
            })
    return out, "ok"


def is_germany(country):
    return norm_name(country) in ("germany", "deutschland", "federalrepublicofgermany")
