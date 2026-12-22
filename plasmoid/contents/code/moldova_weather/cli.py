"""Командная строка и порядок обновления.

Один запрос к сайту за запуск. Если запрос или разбор не удался, прежний data.json остаётся (с пометкой stale/error),
поэтому виджет показывает последние сохранённые данные. Значения хранятся в метрических единицах (°C, м/с, мм рт. ст.),
пересчёт в другие единицы делает виджет. Настройки (город и язык) лежат в ~/.config/moldova-weather/config.json.

Использование:
  moldova-weather                        обновить данные (не чаще раза в 10 минут)
  moldova-weather --city ССЫЛКА|НОМЕР    проверить страницу, запомнить город, обновить данные
  moldova-weather --check ССЫЛКА|НОМЕР   только проверить страницу, вывести JSON, ничего не менять
  moldova-weather --lang ru_RU           сменить язык данных (код локали или код языка) и обновить
  moldova-weather --check-lang ФАЙЛ      проверить файл перевода (см. translations/README.md)
  moldova-weather --verify-report        точность прогноза за 30 дней (rp5 и модели) по замерам станции
  moldova-weather --auto-location 1|0    определять город по IP (для поездок; запрос к free.freeipapi.com)
  moldova-weather --verify 1|0           вести историю точности прогноза (по умолчанию вкл.)
  moldova-weather --verify-models 1|0    снимки прогнозов моделей Open-Meteo для проверки точности (уходят координаты города)
  moldova-weather --national 1|0         прогноз метеослужбы страны в окне (пока только Молдова, meteo.md)
  --html ФАЙЛ  разобрать локальный файл (отладка);  --force  не ждать 10 минут;  --out ФАЙЛ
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
from .common import MIN_INTERVAL, OUT_PATH, SLEEP_GAP, lock, read_old, suspended_s, write_atomic
from .config import ALERT_SOURCES, OM_SOURCE, current_city, load_config, save_config
from .langs import check_lang, page_lang, ui_lang, user_langs
from .location import LOC_PATH, try_locate
from .meteomd import try_national
from .metrics import compute_verify, try_verify, try_verify_metrics, verify_report
from .net import is_offline, retry_after, retry_time, short_error
from .openmeteo import OM_EVERY, om_city_arg, om_load, om_search
from .rp5 import build, load_and_build

NET_WAIT = 90  # секунд ждать появления сети (после сна Wi-Fi поднимается не сразу)
NET_WAIT_STEP = 5  # секунд между попытками, пока сети нет


def parse_args(argv=None):
    ap = argparse.ArgumentParser(prog="moldova-weather")
    ap.add_argument("--city")
    ap.add_argument("--check")
    ap.add_argument("--browse", nargs="?", const="")
    ap.add_argument("--auto-location")  # 1/0 — определять место по IP (для поездок); по умолчанию выкл.
    ap.add_argument("--locate", action="store_true")  # определить место по IP сейчас (если включено)
    ap.add_argument("--home-country")  # код страны ISO (из локали) → адрес страны для обзора, JSON в stdout
    ap.add_argument("--lang")
    ap.add_argument("--source")  # rp5 | openmeteo — источник погоды (Open-Meteo = согласие на отправку координат)
    ap.add_argument("--search")  # поиск места геокодером Open-Meteo, JSON в stdout
    ap.add_argument("--om-city")  # id места геокодера Open-Meteo: запомнить, переключиться на Open-Meteo, обновить
    ap.add_argument("--out", default=OUT_PATH)
    ap.add_argument("--html")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--retry", action="store_true")  # кнопка «Обновить»: один раз пропустить паузу после сбоя
    ap.add_argument("--alert-sources")  # ma,quake,fc; none — всё выключить
    ap.add_argument("--alert-precise")  # 1 — разрешить запросы с координатами города (США, NWS); 0 — запретить
    ap.add_argument("--verify")  # 1/0 — вести историю и считать точность прогноза (по умолчанию вкл.)
    ap.add_argument("--verify-models")  # 1 — разрешить снимки моделей Open-Meteo (уходят координаты города); 0 — запретить
    ap.add_argument("--national")  # 1/0 — прогноз метеослужбы страны в окне (пока только Молдова, meteo.md)
    ap.add_argument("--verify-report", action="store_true")  # пересчитать точность прогноза и вывести таблицу
    ap.add_argument("--alerts", action="store_true")  # пересчитать предупреждения по текущим данным
    ap.add_argument("--user-langs", action="store_true")  # переводы из папки пользователя — JSON для виджета
    ap.add_argument("--check-lang")  # проверить файл перевода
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
    now = datetime.now().astimezone()
    query = query_command(a, now)
    if query:  # ничего не меняет в настройках, замок не нужен; результат — JSON в stdout
        try:
            res = query(load_config())
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    _lock = lock()  # noqa: F841 — держим до конца процесса; настройки читаем уже под замком
    cfg = load_config()
    if a.verify_report:
        try_verify_metrics(cfg, now)
        print(verify_report(compute_verify(cfg["city"], now)))
        return 0
    code = settings_command(a, cfg, now)
    if code is None:
        code = place_command(a, cfg, now)
    return refresh(a, cfg, now) if code is None else code


def query_command(a, now):
    """Команда-вопрос от страниц настроек → функция(cfg), возвращающая ответ; другая команда — None."""
    def lang(cfg):
        return ui_lang(a.lang) if a.lang else cfg["lang"]

    def check(cfg):
        d, canon = load_and_build(a.check, lang(cfg), now)
        return {"ok": True, "place": d["place"], "region": d["region"], "temp": d["current"]["temp"], "city": canon}

    if a.home_country is not None:
        return lambda cfg: home_country(a.home_country, page_lang(lang(cfg)))
    if a.search is not None:
        return lambda cfg: om_search(a.search, lang(cfg)) if a.search.strip() else {"ok": True, "items": []}
    if a.browse is not None:
        return lambda cfg: browse(a.browse, page_lang(lang(cfg)), now)
    return check if a.check is not None else None


def settings_command(a, cfg, now):
    """Включатели из настроек виджета. Код возврата — команда выполнена; None — дальше обычное обновление."""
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
            os.unlink(LOC_PATH)  # при включении — определить сразу; при выключении — забыть место
        print("auto location: %s" % ("on" if cfg["auto_location"] else "off"))
        return 0
    if a.verify is not None or a.verify_models is not None:
        if a.verify is not None:
            cfg["verify"] = a.verify == "1"
        if a.verify_models is not None:
            cfg["verify_models"] = a.verify_models == "1"
        save_config(cfg)
        try_verify_metrics(cfg, now)  # виджет сразу видит новое состояние
        print("verify: %s, models: %s" % ("on" if cfg["verify"] else "off", "on" if cfg["verify_models"] else "off"))
        return 0
    if a.national is not None:
        cfg["national"] = a.national == "1"
        save_config(cfg)
        old = read_old(a.out) or {}
        if old.get("current") and old.get("city") == current_city(cfg):
            try_national(old, cfg, now)
        try_verify_metrics(cfg, now)  # виджет сразу видит новое состояние
        print("national forecast: %s" % ("on" if cfg["national"] else "off"))
        return 0
    if a.alert_sources is not None:
        cfg["alert_sources"] = [x for x in a.alert_sources.split(",") if x in ALERT_SOURCES]
        save_config(cfg)
        a.alerts = a.alerts or a.city is None  # при смене города предупреждения пересчитает сама смена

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
    """Смена места: сначала проверяем страницу (или место Open-Meteo), и только потом запоминаем."""
    if a.om_city is not None:
        try:
            om = om_city_arg(a.om_city, cfg, read_old(a.out))
            trial = dict(cfg, om_city=om, source=OM_SOURCE)
            data = om_load(trial, cfg["lang"], now)
        except Exception as e:
            error("error", e)
            return 2
        cfg.update(om_city=trial["om_city"], source=OM_SOURCE)
        save_config(cfg)
        finish(data, cfg, a, now)
        return 0

    if a.source is not None:
        if a.source not in ("rp5", OM_SOURCE):
            print("error: unknown source", file=sys.stderr)
            return 2
        if a.source != cfg["source"]:
            cfg["source"] = a.source
            save_config(cfg)
            a.force = True  # данные другого источника — сразу

    if a.city is not None:
        try:
            data, canon = load_and_build(a.city, cfg["lang"], now)
        except Exception as e:
            error("error", e)
            return 2
        cfg.update(city=canon, source="rp5")  # город со страницы rp5 — значит, источник rp5
        save_config(cfg)
        finish(data, cfg, a, now)
        return 0
    return None


def refresh(a, cfg, now):
    """Обычное обновление — по таймеру, кнопке или после смены языка."""
    if getattr(a, "lang_changed", False):
        save_config(cfg)
    if cfg.get("auto_location") and not a.html and locate(a, cfg, now):
        return 0
    old = read_old(a.out)
    city, lang = current_city(cfg), cfg["lang"]
    om_src = cfg["source"] == OM_SOURCE
    if not city and not a.html:
        # город ещё не выбран (новая установка): на сайт не ходим, виджет предложит выбрать город
        if not (old and old.get("no_city") and old.get("lang") == lang and old.get("source") == cfg["source"]):
            write_atomic(a.out, {"ok": False, "stale": False, "error": "", "no_city": True, "source": cfg["source"],
                                 "city": "", "lang": lang, "updated_ts": int(now.timestamp())})
        print("no city chosen, request skipped")
        return 0
    if not old or old.get("city") != city:
        old = {}  # дальше нужны только прежние данные этого же места
    same_lang = old.get("lang") == lang

    if not a.html and not a.force and same_lang and old.get("ok") and not old.get("stale"):
        if time.time() - old.get("updated_ts", 0) < (OM_EVERY if om_src else MIN_INTERVAL):
            print("data is fresh, request skipped")
            return 0

    # После сбоя не бьём по сайту чаще, чем позволяет пауза (растёт при повторных сбоях);
    # `--city` (явный выбор города) и `--force` пропускают паузу. Сбой «нет сети» (например, сразу
    # после сна) паузу не включает: до сайта запрос не дошёл, повторять можно сразу.
    # `--retry` (кнопка в виджете) пропускает паузу один раз; срок, названный самим сайтом, соблюдается всегда.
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
            direct = old.get("source_url") if same_lang and old.get("source") == "rp5" else None
            data, canon, now = load_waiting_net(city, lang, cfg, direct)
            if not om_src and canon != city:  # прежний адрес был в виде названия: запоминаем номер
                cfg["city"] = canon
                save_config(cfg)
    except Exception as e:  # сеть, HTTP, разметка — всё сводится к «оставить старое»
        error("error", e)
        save_failure(a.out, old, e, manual, {"source": cfg["source"], "city": city, "lang": lang}, now)
        return 1
    finish(data, cfg, a, now)
    return 0


def locate(a, cfg, now):
    """Поездки: место по IP (не чаще раза в 6 ч или при смене сети); найденный пункт сразу становится городом.
    True — данные нового места уже записаны."""
    slept = suspended_s()
    try:
        got = try_locate(cfg, now, force=a.locate)
    except Exception as e:
        error("location error", e)
        return False
    if not got:
        return False
    data, canon = got
    if cfg["source"] != OM_SOURCE and canon != cfg["city"]:
        cfg["city"] = canon
        save_config(cfg)
    if suspended_s() - slept > SLEEP_GAP:
        return False  # уснули посреди запроса: данные загружаем заново
    finish(data, cfg, a, now)
    return True


def load_waiting_net(city, lang, cfg, direct=None):
    """Загрузка (rp5 или Open-Meteo), но если сети нет — ждём её до NET_WAIT секунд, повторяя каждые NET_WAIT_STEP.
    Возвращает (данные, город, время загрузки). Если компьютер уснул посреди запроса (проснулся с закрытой крышкой
    и тут же уснул снова), время запуска уже неверно — загружаем ещё раз со свежим временем."""
    end = time.monotonic() + NET_WAIT
    while True:
        now, slept = datetime.now().astimezone(), suspended_s()
        try:
            if cfg.get("source") == OM_SOURCE:
                data, canon = om_load(cfg, lang, now), city
            else:
                data, canon = load_and_build(city, lang, now, direct)
            if suspended_s() - slept > SLEEP_GAP and time.monotonic() < end:
                print("the computer slept during the request, loading again", file=sys.stderr)
                continue
            return data, canon, now
        except Exception as e:
            if not is_offline(e) or time.monotonic() + NET_WAIT_STEP > end:
                raise
            time.sleep(NET_WAIT_STEP)


def save_failure(path, old, e, manual, place, now):
    """Сбой: прежние данные остаются с пометкой stale; если их не было — только сведения о сбое."""
    offline = is_offline(e)
    res = dict(old) if old.get("current") else dict(place, ok=False)
    res.update(stale=True, error=short_error(e), error_ts=int(now.timestamp()),
               error_count=int(old.get("error_count") or 0) + (0 if offline else 1),  # «нет сети» не удлиняет паузу
               error_code=e.code if isinstance(e, urllib.error.HTTPError) else 0,
               offline=offline, retry_after=retry_after(e), manual_used=manual)
    res["retry_ts"] = int(retry_time(res))
    write_atomic(path, res)


def location_note(cfg):
    """Итог определения места для виджета (только если включено)."""
    if not cfg.get("auto_location"):
        return None
    loc = read_old(LOC_PATH) or {}
    if not loc.get("ts"):
        return None
    return {k: loc.get(k) for k in ("name", "cc", "found", "place", "kind", "ts", "error")}


def finish(data, cfg, a, now):
    """Запись удачного обновления: data.json, история точности, предупреждения."""
    extra = data.pop("_verify", None)
    data["location"] = location_note(cfg)
    write_atomic(a.out, data)
    if not a.html:  # разбор сохранённой страницы — не настоящий замер
        if try_chance(data, cfg, now):  # погода уже записана и не ждёт этого запроса
            write_atomic(a.out, data)
        if data.get("source") != OM_SOURCE:  # у Open-Meteo нет станции, сравнивать не с чем
            try_verify(extra, data, cfg, now)
        try_national(data, cfg, now)
        try_verify_metrics(cfg, now, data)
    try_alerts(data, cfg, now)
    print("ok: %s, now %s°C, forecast days: %d" % (data["place"], data["current"]["temp"], len(data["days"])))
