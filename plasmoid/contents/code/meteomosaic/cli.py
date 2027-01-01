"""Command line and update sequence.

If a request or parsing fails, the previous data.json is kept and marked stale, so the widget shows the last saved
data.
Values are stored in metric units (°C, m/s, mmHg); the widget converts them. Settings:
~/.config/meteomosaic/config.json.

Usage:
  meteomosaic                        update the data (at most every 10 minutes)
  meteomosaic --city URL|NUMBER      check an rp5 page, remember the city and update
  meteomosaic --city om:ID           same for an Open-Meteo place (ID from --search); the source is switched automatically
  meteomosaic --check URL|NUMBER     only check an rp5 page and print JSON
  meteomosaic --lang en_US           change the data language (locale or language code) and update
  meteomosaic --check-lang FILE      check a translation file (see translations/README.md)
  meteomosaic --verify-report        30-day forecast accuracy against station observations
  meteomosaic --auto-location 1|0    detect the city by IP address (request to free.freeipapi.com)
  meteomosaic --verify 1|0           keep the forecast accuracy history (on by default)
  meteomosaic --verify-models 1|0    compare with Open-Meteo models (sends the city's coordinates)
  meteomosaic --national 1|0         national weather service forecast (Moldova: meteo.md, elsewhere: WMO)
  meteomosaic --check-version now    look for a new widget version (request to raw.githubusercontent.com)
  meteomosaic --install-version      download it from GitHub and install it
  --html FILE  parse a local file (debugging);  --force  ignore the 10-minute limit;  --out FILE
"""
import argparse
import json
import os
import sys
import time
import urllib.error
from datetime import datetime

from .alerts import try_alerts, update_alerts
from .browse import browse, home_country
from .chance import try_chance
from .common import OUT_PATH, SLEEP_GAP, city_now, lock, read_old, suspended_s, write_atomic
from .config import ALERT_SOURCES, load_config, save_config
from .find import find, find_country, resolve
from .langs import check_lang, page_lang, ui_lang, user_langs
from .location import LOC_PATH, try_locate
from .national import try_national
from .metrics import compute_verify, try_verify, try_verify_metrics, verify_report
from .net import error_kind, is_offline, retry_after, retry_time, short_error
from .openmeteo import om_search
from .rp5 import build, load_and_build
from .version import check_version, install_version
from .sources import by_name, by_place, current, current_city, known

NET_WAIT = 90  # seconds to wait for the network: Wi-Fi takes a while after resume
NET_WAIT_STEP = 5  # seconds between attempts while offline


def parse_args(argv=None):
    ap = argparse.ArgumentParser(prog="meteomosaic")
    ap.add_argument("--city")
    ap.add_argument("--check")
    ap.add_argument("--browse", nargs="?", const="")
    ap.add_argument("--auto-location")  # 1/0: detect the place by IP address
    ap.add_argument("--locate", action="store_true")  # detect the place now, if enabled
    ap.add_argument("--home-country")  # ISO country code → country page for browsing, prints JSON
    ap.add_argument("--lang")
    ap.add_argument("--source")  # weather source name; choosing openmeteo means consent to send coordinates
    ap.add_argument("--search")  # search a place with the Open-Meteo geocoder, prints JSON
    ap.add_argument("--om-city")  # same as --city om:ID
    ap.add_argument("--out", default=OUT_PATH)
    ap.add_argument("--html")
    ap.add_argument("--find")  # rp5 place or country by typed text (JSON)
    ap.add_argument("--find-country")  # cities of a country found by --find
    ap.add_argument("--find-id")  # rp5 page for a place found by --find
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--retry", action="store_true")  # "Refresh" button: skip the pause after a failure once
    ap.add_argument("--alert-sources")  # ma,quake,fc; none disables all
    ap.add_argument("--alert-precise")  # 1/0: allow requests with the city's coordinates (USA, NWS)
    ap.add_argument("--verify")  # 1/0: keep the accuracy history
    ap.add_argument("--verify-models")  # 1/0: allow Open-Meteo model requests (sends coordinates)
    ap.add_argument("--national")  # 1/0: national weather service forecast
    ap.add_argument("--verify-report", action="store_true")  # recalculate the accuracy and print a table
    ap.add_argument("--alerts", action="store_true")  # recalculate alerts from the current data
    ap.add_argument("--user-langs", action="store_true")  # print the user's translations as JSON
    ap.add_argument("--check-version", choices=("now", "scheduled"))  # number of the newest version (JSON)
    ap.add_argument("--install-version", action="store_true")  # download and install the newest version (JSON)
    ap.add_argument("--check-lang")  # check a translation file
    return ap.parse_args(argv)


def error(prefix, e):
    print("%s: %s" % (prefix, short_error(e)), file=sys.stderr)


def main(argv=None):
    a = parse_args(argv)
    if a.user_langs:
        print(json.dumps(user_langs(), ensure_ascii=False))
        return 0
    if a.check_lang:
        return check_lang(a.check_lang)
    if a.check_version:
        print(json.dumps(check_version(a.check_version == "scheduled")))
        return 0
    if a.install_version:
        print(json.dumps(install_version()))
        return 0
    now = datetime.now().astimezone()
    query = query_command(a, now)
    if query:  # read-only, so no lock is needed; prints JSON
        try:
            res = query(load_config())
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    _lock = lock()  # noqa: F841 - held until the process exits; settings are read under the lock
    cfg = load_config()
    if a.verify_report:
        try_verify_metrics(cfg, now)
        old = read_old(a.out) or {}
        print(verify_report(compute_verify(cfg["city"], city_now(now, old if old.get("city") == cfg["city"] else {}))))
        return 0
    code = settings_command(a, cfg, now)
    if code is None:
        code = place_command(a, cfg, now)
    return refresh(a, cfg, now) if code is None else code


def query_command(a, now):
    """Read-only query from the settings pages → function(cfg) returning the answer; None for other commands."""
    def lang(cfg):
        return ui_lang(a.lang) if a.lang else cfg["lang"]

    def check(cfg):
        d, canon = load_and_build(a.check, lang(cfg), now)
        return {"ok": True, "place": d["place"], "region": d["region"], "temp": d["current"]["temp"], "city": canon}

    if a.home_country is not None:
        return lambda cfg: home_country(a.home_country, page_lang(lang(cfg)))
    if a.search is not None:
        return lambda cfg: om_search(a.search, lang(cfg)) if a.search.strip() else {"ok": True, "items": []}
    if a.find is not None:
        return lambda cfg: find(a.find, lang(cfg), now)
    if a.find_country is not None:
        return lambda cfg: find_country(a.find_country, lang(cfg), now)
    if a.find_id is not None:
        return lambda cfg: resolve(a.find_id, by_name("rp5"), dict(cfg, lang=lang(cfg)), now)
    if a.browse is not None:
        return lambda cfg: browse(a.browse, page_lang(lang(cfg)), now)
    return check if a.check is not None else None


def settings_command(a, cfg, now):
    """Switches from the widget settings. Returns an exit code, or None to continue with a regular update."""
    if a.lang:
        new_lang = ui_lang(a.lang)
        a.lang_changed = new_lang != cfg["lang"]
        cfg["lang"] = new_lang
    if a.alert_precise is not None:
        cfg["alert_precise"] = a.alert_precise == "1"
        save_config(cfg)
        a.alerts = True
    if a.auto_location is not None:
        cfg["auto_location"] = a.auto_location == "1"
        save_config(cfg)
        if os.path.exists(LOC_PATH):
            os.unlink(LOC_PATH)  # when enabled, detect at once; when disabled, forget the place
        print("auto location: %s" % ("on" if cfg["auto_location"] else "off"))
        return 0
    if a.verify is not None or a.verify_models is not None:
        if a.verify is not None:
            cfg["verify"] = a.verify == "1"
        if a.verify_models is not None:
            cfg["verify_models"] = a.verify_models == "1"
        save_config(cfg)
        try_verify_metrics(cfg, now)  # lets the widget see the new state at once
        print("verify: %s, models: %s" % ("on" if cfg["verify"] else "off", "on" if cfg["verify_models"] else "off"))
        return 0
    if a.national is not None:
        cfg["national"] = a.national == "1"
        save_config(cfg)
        old = read_old(a.out) or {}
        if old.get("current") and old.get("city") == current_city(cfg):
            try_national(old, cfg, city_now(now, old))
        try_verify_metrics(cfg, now)
        print("national forecast: %s" % ("on" if cfg["national"] else "off"))
        return 0
    if a.alert_sources is not None:
        cfg["alert_sources"] = [x for x in a.alert_sources.split(",") if x in ALERT_SOURCES]
        save_config(cfg)
        a.alerts = a.alerts or a.city is None  # a city change recalculates the alerts anyway

    if a.alerts and a.city is None:
        old = read_old(a.out)
        if old and old.get("current") and old.get("city") == current_city(cfg):
            try:
                n = len(update_alerts(old, cfg, now))
            except Exception as e:
                error("alerts error", e)
                return 1
            print("alerts: %d" % n)
        return 0
    return None


def place_command(a, cfg, now):
    """Changes the place: the source checks it first, and only then is it saved."""
    if a.om_city is not None:  # the "om:" prefix is optional here
        a.city = "om:" + a.om_city.strip().removeprefix("om:")

    if a.source is not None:
        if not known(a.source):
            print("error: unknown source", file=sys.stderr)
            return 2
        if a.source != cfg["source"]:
            cfg["source"] = a.source
            save_config(cfg)
            a.force = True  # load the other source's data at once

    if a.city is not None:
        src = by_place(a.city)  # the source is determined by the place key
        try:
            data, fields = src.choose(a.city, cfg, now, read_old(a.out))
        except Exception as e:
            error("error", e)
            return 2
        cfg.update(fields, source=src.name)
        save_config(cfg)
        finish(data, cfg, a, now)
        return 0
    return None


def refresh(a, cfg, now):
    """Regular update: scheduled, by button or after a language change."""
    if getattr(a, "lang_changed", False):
        save_config(cfg)
    if cfg.get("auto_location") and not a.html and locate(a, cfg, now):
        return 0
    old = read_old(a.out)
    src, lang = current(cfg), cfg["lang"]
    city = src.place(cfg)
    if not city and not a.html:
        # no city chosen yet (new installation): make no requests, the widget will offer to choose one
        if not (old and old.get("no_city") and old.get("lang") == lang and old.get("source") == cfg["source"]):
            write_atomic(a.out, {"ok": False, "stale": False, "error": "", "no_city": True, "source": cfg["source"],
                                 "city": "", "lang": lang, "updated_ts": int(now.timestamp())})
        print("no city chosen, request skipped")
        return 0
    if not old or old.get("city") != city:
        old = {}  # only previous data of the same place is of use
    same_lang = old.get("lang") == lang

    if not a.html and not a.force and same_lang and old.get("ok") and not old.get("stale"):
        if time.time() - old.get("updated_ts", 0) < src.every:
            print("data is fresh, request skipped")
            return 0

    # After a failure the site is not contacted until the growing pause ends. `--city` and `--force` ignore the pause.
    # Being offline does not start it, because the request never reached the site. `--retry` skips it once, but a delay
    # requested by the site itself (Retry-After) is always respected.
    manual = False
    left = retry_time(old) - time.time()
    if not a.html and not a.force and left > 0:
        manual = a.retry and not old.get("manual_used") and not old.get("retry_after")
        if not manual:
            print("previous request failed, retry in %d s, request skipped" % left)
            return 0

    try:
        if a.html:
            with open(a.html, encoding="utf-8") as f:
                data = build(f.read(), now, city, lang, city)
        else:
            data, canon, now = load_waiting_net(src, cfg, old if same_lang else {})
            if src.remember(cfg, canon):
                save_config(cfg)
    except Exception as e:  # network, HTTP or markup errors all mean "keep the previous data"
        error("error", e)
        save_failure(a.out, old, e, manual, {"source": cfg["source"], "city": city, "lang": lang}, now)
        return 1
    finish(data, cfg, a, now)
    return 0


def locate(a, cfg, now):
    """Travel mode: place by IP address, at most every 6 h or when the network changes. Returns True if the new
    place's data is saved."""
    slept = suspended_s()
    try:
        got = try_locate(cfg, current(cfg), now, force=a.locate)
    except Exception as e:
        error("location error", e)
        return False
    if not got:
        return False
    data, canon = got
    if current(cfg).remember(cfg, canon):
        save_config(cfg)
    if suspended_s() - slept > SLEEP_GAP:
        return False  # the computer slept during the request: load the data again
    finish(data, cfg, a, now)
    return True


def load_waiting_net(src, cfg, old):
    """Loads weather from src; if offline, retries every NET_WAIT_STEP seconds for up to NET_WAIT seconds.
    Returns (data, place key, load time). If the computer slept during the request, the start time is wrong, so it
    loads again."""
    end = time.monotonic() + NET_WAIT
    while True:
        now, slept = datetime.now().astimezone(), suspended_s()
        try:
            data, canon = src.load(cfg, now, old)
            if suspended_s() - slept > SLEEP_GAP and time.monotonic() < end:
                print("the computer slept during the request, loading again", file=sys.stderr)
                continue
            return data, canon, now
        except Exception as e:
            if not is_offline(e) or time.monotonic() + NET_WAIT_STEP > end:
                raise
            time.sleep(NET_WAIT_STEP)


def save_failure(path, old, e, manual, place, now):
    """Failure: keeps the previous data marked stale, or writes only the error details if there is none."""
    offline = is_offline(e)
    res = dict(old) if old.get("current") else dict(place, ok=False)
    res.update(stale=True, error=short_error(e), error_kind=error_kind(e), error_ts=int(now.timestamp()),
               error_count=int(old.get("error_count") or 0) + (0 if offline else 1),  # being offline does not extend the pause
               error_code=e.code if isinstance(e, urllib.error.HTTPError) else 0,
               offline=offline, retry_after=retry_after(e), manual_used=manual)
    res["retry_ts"] = int(retry_time(res))
    write_atomic(path, res)


def location_note(cfg):
    """Result of the location detection for the widget, if enabled."""
    if not cfg.get("auto_location"):
        return None
    loc = read_old(LOC_PATH) or {}
    if not loc.get("ts"):
        return None
    return {k: loc.get(k) for k in ("name", "cc", "found", "place", "kind", "ts", "error", "city")}


def finish(data, cfg, a, now):
    """Saves a successful update: data.json, accuracy history, alerts."""
    extra = data.pop("_verify", None)
    data["location"] = location_note(cfg)
    write_atomic(a.out, data)
    now = city_now(now, data)
    if not a.html:  # a parsed local file is not a real observation
        if try_chance(data, cfg, now):  # the weather is already saved and does not wait for this request
            write_atomic(a.out, data)
        if by_name(data.get("source")).has_station:  # without a station there is nothing to compare with
            try_verify(extra, data, cfg, now)
        try_national(data, cfg, now)
        try_verify_metrics(cfg, now, data)
    try_alerts(data, cfg, now)
    print("ok: %s, now %s°C, forecast days: %d" % (data["place"], data["current"]["temp"], len(data["days"])))
