"""Предупреждения остального мира: каталог Alert Hub ВМО (CAP) и NWS (США)."""
import json
import os
import re
import time
import unicodedata
import xml.etree.ElementTree as ET

from .alert_text import CAP_MAX_FETCH, safe_xml, alert_type, fix_caps, norm_name, xfind, xtag, xtext
from .common import CACHE_DIR, SITE_TO_ISO, clean_text, parse_time, read_old, write_atomic
from .net import fetch_raw


HUB_URL = "https://severeweather.wmo.int/json/sources.json"
HUB_PATH = os.path.join(CACHE_DIR, "alerthub.json")
HUB_TTL = 7 * 86400
ENTRY_MAX_AGE = 3 * 86400
# Названия стран rp5 (en) -> названия в каталоге ВМО (после norm_name). Сравнение только точное: подстрока давала
# ложные пары (Niger/Nigeria, Sudan/South Sudan, Guinea/Guinea-Bissau, Romania/Oman, Somalia/Mali, Ireland/United Kingdom…).
COUNTRY_ALIAS = {"russia": "russianfederation", "usa": "unitedstatesofamerica", "unitedstates": "unitedstatesofamerica",
                 "uk": "unitedkingdomofgreatbritainandnorthernireland", "southkorea": "republicofkorea",
                 "northkorea": "democraticpeoplesrepublicofkorea",
                 "moldova": "republicofmoldova", "iran": "iranislamicrepublicof", "vietnam": "vietnam",
                 "czechrepublic": "czechia", "czechia": "czechia", "turkey": "turkiye", "laos": "laopeoplesdemocraticrepublic",
                 "syria": "syrianarabrepublic", "tanzania": "unitedrepublicoftanzania", "bolivia": "boliviaplurinationalstateof",
                 "congodemocraticrepublic": "democraticrepublicofthecongo", "congorepublic": "congo",
                 "gambia": "gambiathe", "libya": "libyastateof", "macedonia": "northmacedonia",
                 "netherlands": "netherlandskingdomofthe", "eswatiniswaziland": "eswatini", "hongkong": "hongkongchina",
                 "macau": "macaochina", "easttimor": "timorleste", "curacao": "curacaoandsintmaarten",
                 "sintmaarten": "curacaoandsintmaarten"}
NAME_NOISE = re.compile(r"\b(region|oblast|krai|kray|district|city|republic|province|municipality|county|area)\b")


def hub_sources():
    """Каталог официальных CAP-лент мира (Alert Hub ВМО), кэш на 7 дней."""
    c = read_old(HUB_PATH)
    if c and time.time() - c.get("ts", 0) < HUB_TTL and c.get("sources"):
        return c["sources"]
    try:
        raw = json.loads(fetch_raw(HUB_URL))
    except Exception:
        if c and c.get("sources"):
            return c["sources"]  # каталог недоступен: пользуемся старым
        raise
    out = []
    for x in raw.get("sources", []):
        x = x.get("source", {})
        feeds = [f.strip() for f in str(x.get("capAlertFeed", "")).split(",") if f.strip().startswith("https://")]
        if not feeds or str(x.get("sourceId", "")).endswith("-marine"):
            continue
        names = x.get("byLanguage") or [{}]
        out.append({"id": x.get("sourceId", ""), "country": x.get("countryName", ""), "feeds": feeds,
                    "name": clean_text(names[0].get("name", ""), 100)})
    write_atomic(HUB_PATH, {"ts": int(time.time()), "sources": out})
    return out


def feed_name(s):
    t = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    t = NAME_NOISE.sub(" ", t)
    return re.sub(r"[^a-z0-9]+", "", t)


def country_matches(rp5_country, hub_country):
    a = COUNTRY_ALIAS.get(norm_name(rp5_country), norm_name(rp5_country))
    b = norm_name(hub_country)
    return bool(a and b) and a == b


def pick_feed(feeds, lang):
    for want in ("/en/", "-en", "/en.", "_en"):  # английский: имена в нём совпадают с английскими названиями rp5
        for f in feeds:
            if want in f:
                return f
    return feeds[0]


def cap_xml(url):
    return ET.fromstring(safe_xml(fetch_raw(url, any_host=True, raw=True)))


def cap_alert_from(url, lang, org, lang_miss=None):
    """Читает один CAP-файл. Для не-английских языков сначала пробует версию /xx/ той же ленты;
    если у ленты такой версии нет (lang_miss — префиксы, где она уже не нашлась), больше не спрашиваем."""
    root = None
    iso = SITE_TO_ISO.get(lang, lang)
    prefix = url.split("/en/", 1)[0]
    if iso != "en" and "/en/" in url and (lang_miss is None or prefix not in lang_miss):
        try:
            root = cap_xml(url.replace("/en/", "/%s/" % iso, 1))
        except Exception:
            root = None
            if lang_miss is not None:
                lang_miss.add(prefix)
    if root is None:
        root = cap_xml(url)
    if xtext(root, "status") not in ("Actual", ""):
        return None
    if xtext(root, "msgType") == "Cancel":
        return None
    infos = [c for c in root if xtag(c) == "info"]
    info = infos[0] if infos else root
    sev = xtext(info, "severity")
    lvl = {"Minor": 1, "Moderate": 1, "Severe": 2, "Extreme": 3}.get(sev, 1)
    web = xtext(info, "web")
    return {
        "id": "cap:" + clean_text(xtext(root, "identifier") or url, 120), "kind": "official", "source": "cap",
        "org": org.split(": ", 1)[-1][:70], "level": lvl,
        "start": parse_time(xtext(info, "onset") or xtext(info, "effective") or xtext(root, "sent")),
        "end": parse_time(xtext(info, "expires")),
        "event": clean_text(xtext(info, "event"), 60),
        "etype": alert_type(xtext(info, "event")),
        "tlang": clean_text(xtext(info, "language") or "en", 10).lower(),
        "title": clean_text(xtext(info, "headline") or xtext(info, "event"), 120),
        "text": fix_caps(clean_text(xtext(info, "description") + " " + xtext(info, "instruction"), 700)),
        "url": clean_text(web, 200) if web.startswith("https://") else "",
    }


def generic_cap_alerts(geo, cfg, now):
    """Официальные предупреждения страны из ленты Alert Hub ВМО (любая страна мира, лучшая попытка).
    Записи ленты отбираются по названиям города/области в тексте (без координат); читаются только подошедшие."""
    srcs = [x for x in hub_sources() if country_matches(geo["country"], x["country"])]
    if not srcs:
        return [], "unsupported"
    names = {feed_name(n) for n in geo["names"][1:]} | {feed_name(n) for n in cfg.get("alert_area", [])}
    names = {n for n in names if len(n) >= 4}
    if not names:
        return [], "ok"
    out, ts = [], now.timestamp()
    cands = []
    feed_err = None
    feed_ok = 0
    for src in srcs:
        # сломанная или недоступная лента не должна отменять остальные ленты страны
        try:
            feed_url = pick_feed(src["feeds"], cfg["lang"])
            root = ET.fromstring(safe_xml(fetch_raw(feed_url, any_host=True, raw=True)))
        except Exception as ex:
            feed_err = ex
            continue
        feed_ok += 1
        for e in root.iter():
            if xtag(e) not in ("entry", "item"):
                continue
            blob = feed_name(" ".join((c.text or "") for c in e if xtag(c) in ("title", "summary", "description")))
            if not any(n in blob for n in names):
                continue
            upd = parse_time(xtext(e, "updated") or xtext(e, "published"))
            if upd is not None and ts - upd > ENTRY_MAX_AGE:
                continue
            link = ""
            for c in e:
                if xtag(c) == "link":
                    href = c.get("href", "")
                    if c.get("type") == "application/cap+xml" or (not link and href):
                        link = href
                    if c.get("type") == "application/cap+xml":
                        break
            if not link and xfind(e, "link") is not None:
                link = (xfind(e, "link").text or "").strip()
            if link.startswith("https://"):
                cands.append((upd or 0, link, src["name"]))
    if feed_ok == 0 and feed_err is not None:  # упали все ленты — пусть сработает «оставить прежние предупреждения»
        raise feed_err
    cands.sort(reverse=True)
    lang_miss = set()
    for _, link, org in cands[:CAP_MAX_FETCH]:
        try:
            a = cap_alert_from(link, cfg["lang"], org, lang_miss)
        except Exception:
            continue
        if not a or (a["end"] is not None and a["end"] < ts) or (a["start"] or 0) > ts + 48 * 3600:
            continue
        same = next((o for o in out if o["title"] == a["title"] and o["text"] == a["text"]), None)
        if same is None:
            out.append(a)
        else:  # одно и то же предупреждение по соседним дням/районам — одной карточкой на весь период
            same["start"] = min(x for x in (same["start"], a["start"]) if x is not None) if (same["start"] or a["start"]) else None
            same["end"] = max(x for x in (same["end"], a["end"]) if x is not None) if (same["end"] or a["end"]) else None
    return out, "ok"


NWS_URL = "https://api.weather.gov/alerts/active?point=%.2f,%.2f"


def is_us(country):
    return country_matches(country, "United States of America")


def nws_alerts(geo, now):
    """США: NWS отдаёт оповещения только по точке. Запрос уходит в api.weather.gov с координатами города,
    округлёнными до сотых градуса (~1 км), — только после явного согласия пользователя (alert_precise)."""
    feed = json.loads(fetch_raw(NWS_URL % (geo["lat"], geo["lon"])))
    ts = now.timestamp()
    out = []
    for f in feed.get("features", [])[:10]:
        pr = f.get("properties", {})
        if pr.get("status") != "Actual" or pr.get("messageType") == "Cancel":
            continue
        start = parse_time(pr.get("onset") or pr.get("effective") or pr.get("sent"))
        end = parse_time(pr.get("ends") or pr.get("expires"))
        if (end is not None and end < ts) or (start or 0) > ts + 48 * 3600:
            continue
        lvl = {"Minor": 1, "Moderate": 1, "Severe": 2, "Extreme": 3}.get(pr.get("severity"), 1)
        out.append({
            "id": "nws:" + clean_text(pr.get("id") or f.get("id"), 120), "kind": "official", "source": "cap",
            "org": clean_text(pr.get("senderName") or "NWS", 70), "level": lvl, "start": start, "end": end,
            "event": clean_text(pr.get("event"), 60),
            "etype": alert_type(pr.get("event")), "tlang": "en",
            "title": clean_text(pr.get("headline") or pr.get("event"), 120),
            "text": fix_caps(clean_text((pr.get("description") or "") + " " + (pr.get("instruction") or ""), 700)),
            "url": "https://forecast.weather.gov/MapClick.php?lat=%.2f&lon=%.2f" % (geo["lat"], geo["lon"]),
        })
    return out, "ok"
