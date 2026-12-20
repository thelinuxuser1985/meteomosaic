"""Настройки (~/.config/truecast/config.json) и ключ текущего места."""
import json
import os
import re
import urllib.parse

from .common import CONFIG_DIR, HOST_RE, RP5_DOMAINS, write_atomic
from .langs import env_lang, ui_lang

CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
OLD_CITY_PATH = os.path.join(CONFIG_DIR, "city.txt")


def normalize_url(text):
    """Приводит ввод (номер или ссылка на rp5) к безопасному https-адресу. Чужие хосты отклоняются."""
    t = (text or "").strip()
    if not t:
        raise ValueError("empty address")
    if re.fullmatch(r"[0-9]+", t):
        return "https://rp5.md/%s" % t
    if "://" not in t:
        t = "https://" + t
    u = urllib.parse.urlsplit(t)
    if u.scheme not in ("http", "https") or not HOST_RE.match(u.hostname or ""):
        raise ValueError("not an rp5 page (expected one of: %s" % ", ".join(RP5_DOMAINS) + ")")
    path = urllib.parse.quote(urllib.parse.unquote(u.path), safe="/:@,-_.~()")
    if path in ("", "/"):
        raise ValueError("no city in the address")
    return "https://%s%s" % (u.hostname, path)


def load_config():
    cfg = {}
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            cfg = json.load(f)
        if not isinstance(cfg, dict):
            cfg = {}
    except (OSError, ValueError):
        # перенос из прежнего формата (city.txt)
        try:
            with open(OLD_CITY_PATH, encoding="utf-8") as f:
                cfg["city"] = f.read().strip()
        except OSError:
            pass
    try:
        city = normalize_url(cfg.get("city", ""))
    except (ValueError, TypeError, AttributeError):
        city = ""  # город не выбран
    lang = ui_lang(cfg["lang"]) if isinstance(cfg.get("lang"), str) and cfg["lang"] else env_lang()
    src = cfg.get("alert_sources")
    src = [x for x in src if x in ALERT_SOURCES] if isinstance(src, list) else list(ALERT_SOURCES)
    area = cfg.get("alert_area")
    area = [x for x in area if isinstance(x, str)][:8] if isinstance(area, list) else []
    om = cfg.get("om_city")
    try:
        om = dict(om, lat=float(om["lat"]), lon=float(om["lon"])) if isinstance(om, dict) else None
    except (KeyError, TypeError, ValueError):
        om = None
    source = cfg.get("source") if cfg.get("source") in ("rp5", "openmeteo") else "rp5"
    return {"city": city, "lang": lang, "source": source, "om_city": om, "alert_sources": src, "alert_area": area,
            "alert_precise": cfg.get("alert_precise") is True,
            "verify": cfg.get("verify") is not False,
            "verify_models": cfg.get("verify_models") is True,
            "verify_amm": amm_cfg(cfg.get("verify_amm")),
            "auto_location": cfg.get("auto_location") is True}


def save_config(cfg):
    write_atomic(CONFIG_PATH, cfg)


def current_city(cfg):
    """Ключ текущего места: адрес rp5 или om:<id> (Open-Meteo) — по выбранному источнику."""
    if cfg.get("source") == "openmeteo":
        return om_city_id(cfg.get("om_city"))
    return cfg.get("city") or ""


def amm_cfg(v):
    ok = isinstance(v, dict) and isinstance(v.get("city"), str) and type(v.get("id")) is int and 0 < v["id"] < 100000
    return {"city": v["city"], "id": v["id"]} if ok else None


# Город ищется геокодером Open-Meteo (`--search`), хранится в config.json (`om_city`: id, координаты, названия
# на языке виджета и по-английски — для лент предупреждений). Прогноз — модель best_match (Open-Meteo сам берёт
# лучшую для региона), время — по часовому поясу города (timezone=auto). Запрос не чаще раза в OM_EVERY.
# Данные CC BY 4.0: «Weather data by Open-Meteo.com». Формат data.json — как у rp5, виджет одинаков для обоих.

OM_SOURCE = "openmeteo"


def om_city_id(om):
    if not om:
        return ""
    return "om:%d" % om["id"] if om.get("id") else "om:%.2f,%.2f" % (om["lat"], om["lon"])


# Ленты скачиваются целиком, отбор по городу делается здесь же: наружу уходит только страна
# (имя ленты MeteoAlarm); координаты города никуда не отправляются.

ALERT_SOURCES = ("ma", "quake", "fc")
