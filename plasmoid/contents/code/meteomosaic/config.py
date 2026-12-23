"""Settings (~/.config/meteomosaic/config.json)."""
import json
import os
import re
import urllib.parse

from .common import CONFIG_DIR, HOST_RE, RP5_DOMAINS, write_atomic
from .langs import env_lang, ui_lang

CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
OM_SOURCE = "openmeteo"
ALERT_SOURCES = ("ma", "quake", "fc")


def normalize_url(text):
    """Converts input (a number or an rp5 link) to a safe https address. Other hosts are rejected."""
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
        pass
    try:
        city = normalize_url(cfg.get("city", ""))
    except (ValueError, TypeError, AttributeError):
        city = ""  # no city chosen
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
    from .sources import by_name  # imported here because the sources themselves import this module
    source = by_name(cfg.get("source")).name
    return {"city": city, "lang": lang, "source": source, "om_city": om, "alert_sources": src, "alert_area": area,
            "alert_precise": cfg.get("alert_precise") is True,
            "verify": cfg.get("verify") is not False,
            "verify_models": cfg.get("verify_models") is True,
            "national": cfg.get("national") is True,
            "auto_location": cfg.get("auto_location") is True}


def save_config(cfg):
    write_atomic(CONFIG_PATH, cfg)


def om_city_id(om):
    if not om:
        return ""
    return "om:%d" % om["id"] if om.get("id") else "om:%.2f,%.2f" % (om["lat"], om["lon"])
