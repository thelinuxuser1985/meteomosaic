"""Прогноз метеослужбы Молдовы (meteo.md): строка «Метеослужба» и сравнение точности."""
import os
import re
import sys
from datetime import datetime, timedelta

from .common import (
    SLEEP_GAP, VERIFY_DIR, ParseError, append_jsonl, prune_jsonl, read_jsonl, clean_text, haversine, read_old,
    suspended_s, write_atomic)
from .config import OM_SOURCE
from .dom import parse_html
from .net import fetch_raw, is_offline, retry_after, short_error


# Выключено по умолчанию; галочка в настройках видна, только если выбранный город в Молдове. Одна страница два раза в сутки
# (~9 КБ, в ней все районы): утром — для сравнения точности (тогда на сайте ещё вчерашний выпуск), с 16:00 — свежий выпуск для
# окна. О городе и месте ничего не передаётся: район определяется на компьютере, на странице любого района есть все остальные.
# Прогноз только по дням (мин/макс и погода), без часов, поэтому в часовых метриках источника нет.

SRC = "meteo.md"
AMM_URL = "https://www.meteo.md/index.php/ru/weather/current-forecast/%d"
PAGE_URL = "https://www.meteo.md/index.php/%s/weather/current-forecast/%d"  # страница района для человека
AMM_STATE = os.path.join(VERIFY_DIR, "meteomd_state.json")
AMM_LOG = os.path.join(VERIFY_DIR, "meteomd.jsonl")  # все ответы целиком — для окна; метрики его не читают
AMM_DAY_HOUR = 16        # второй запрос — с 16:00
AMM_STALE_DAYS = 2      # выпуск старше — не показываем
AMM_RETRY = 3 * 3600    # после сбоя; дальше 6 → 12 ч


# Молдова в «хлебных крошках» rp5 на языках сайта
MD_NAMES = ("Молдова", "Малдова", "Moldova", "Moldawien", "Moldavia", "Moldavie", "Moldávia", "مولدوفا", "摩尔多瓦")
# номер района на meteo.md → (по-румынски, по-русски, главные города: широта, долгота)
DISTRICTS = {
    1761: ("Anenii Noi", "Новые Анены", (46.88, 29.23)), 1762: ("Bălți", "Бельцы", (47.76, 27.93)),
    1763: ("Basarabeasca", "Бессарабка", (46.33, 28.96)), 1764: ("Bender", "Бендеры", (46.83, 29.48)),
    1765: ("Briceni", "Бричаны", (48.36, 27.08)), 1766: ("Cahul", "Кагул", (45.90, 28.19)),
    1767: ("Călărași", "Калараш", (47.25, 28.31)), 1768: ("Cantemir", "Кантемир", (46.28, 28.20)),
    1769: ("Căușeni", "Каушаны", (46.64, 29.41)), 1770: ("Chișinău", "Кишинёв", (47.01, 28.86)),
    1771: ("Cimișlia", "Чимишлия", (46.52, 28.77)), 1772: ("Criuleni", "Криуляны", (47.21, 29.16)),
    1773: ("Dondușeni", "Дондюшаны", (48.24, 27.59)), 1774: ("Drochia", "Дрокия", (48.03, 27.81)),
    1775: ("Dubăsari", "Дубоссары", (47.26, 29.16)), 1776: ("Edineț", "Единцы", (48.17, 27.31)),
    1777: ("Fălești", "Фалешты", (47.57, 27.71)), 1778: ("Florești", "Флорешты", (47.89, 28.30)),
    1779: ("Găgăuzia", "Гагаузия", (46.30, 28.65), (46.06, 28.83), (45.68, 28.40)), 1780: ("Glodeni", "Глодяны", (47.77, 27.51)),
    1781: ("Hîncești", "Хынчешты", (46.83, 28.59)), 1782: ("Ialoveni", "Яловены", (46.94, 28.78)),
    1783: ("Leova", "Леова", (46.48, 28.26)), 1784: ("Nisporeni", "Ниспорены", (47.08, 28.18)),
    1785: ("Ocnița", "Окница", (48.38, 27.44)), 1786: ("Orhei", "Оргеев", (47.38, 28.82)),
    1787: ("Rezina", "Резина", (47.75, 28.96)), 1788: ("Rîșcani", "Рышканы", (47.95, 27.55)),
    1789: ("Sîngerei", "Сынжерея", (47.64, 28.14)), 1790: ("Șoldănești", "Шолданешты", (47.82, 28.80)),
    1791: ("Soroca", "Сороки", (48.16, 28.29)), 1792: ("Ștefan Vodă", "Штефан-Водэ", (46.51, 29.66)),
    1793: ("Strășeni", "Страшены", (47.14, 28.61)), 1794: ("Taraclia", "Тараклия", (45.90, 28.67)),
    1795: ("Telenești", "Теленешты", (47.50, 28.37)),
    1796: ("Transnistria", "Приднестровье", (46.84, 29.63), (47.77, 29.00), (47.15, 29.30), (48.03, 28.70), (46.62, 29.91)),
    1797: ("Ungheni", "Унгены", (47.21, 27.80)),
}


def district(data, cfg):
    """Номер района meteo.md для выбранного места: в Молдове — ближайший по координатам; другая страна — None."""
    if data.get("source") == OM_SOURCE:
        ours = (cfg.get("om_city") or {}).get("cc") == "MD"
    else:
        ours = data.get("country") in MD_NAMES
    lat, lon = data.get("lat"), data.get("lon")
    if not ours or lat is None or lon is None:
        return None
    return min(DISTRICTS, key=lambda i: min(haversine(lat, lon, *p) for p in DISTRICTS[i][2:]))


def parse_amm(text, pid, now):
    """Страница прогноза → {issued, days: [{d, tmin, tmax, icon, text}]} для района pid. text — погода словами, по-русски."""
    soup = parse_html(text)
    a = soup.find("a", href=re.compile(r"/weather/forecast/%d$" % pid))
    box = a.find_parent("li") if a else None
    if box is None:
        raise ParseError("meteo.md: no such district")

    def to_date(s):  # «20.12» — год ближайший к сегодняшнему дню
        m = re.search(r"(\d{1,2})\.(\d{1,2})\b", s)
        if not m:
            return None
        ds = []
        for y in (now.year - 1, now.year, now.year + 1):
            try:
                ds.append(datetime(y, int(m[2]), int(m[1])).date())
            except ValueError:
                pass
        return min(ds, key=lambda x: abs((x - now.date()).days)) if ds else None

    days = []
    for li in box.select(".forecast-list ul > li"):
        d = to_date(li.select_one(".date").get_text(" ")) if li.select_one(".date") else None
        temp, img = li.select_one(".temp"), li.select_one(".icon img")
        # классы min/max на сайте перепутаны, поэтому просто меньшее и большее
        ts = [int(x.replace("\u2212", "-")) for x in re.findall(r"([-\u2212]?\d+)\s*°", temp.get_text(" "))] if temp else []
        if d and ts and all(-50 <= x <= 55 for x in ts):
            icon = re.sub(r"(_white)?\.\w+$", "", (img.get("src") or "").rsplit("/", 1)[-1]) if img else ""
            word = li.select_one(".icon > span")
            word = re.sub(r"\s+", " ", clean_text(word.get_text(" "), 200))[:60].strip() if word else ""
            days.append({"d": d.isoformat(), "tmax": max(ts), "tmin": min(ts) if len(ts) > 1 else None,
                         "icon": icon[:40], "text": word})
    if not days:
        raise ParseError("meteo.md: no forecast days")
    h = box.find("h2")
    issued = to_date(h.get_text(" ")) if h else None
    return {"issued": issued.isoformat() if issued else None, "days": days}


def record_amm(city, pid, now, history=True):
    """Утром, после снимка rp5, — прогноз на завтра и послезавтра (в тот же forecasts.jsonl, src = amm); с 16:00 — ещё один
    запрос, только для окна. Компьютер включили после 16:00 — хватает одного. history — ведётся ли проверка точности."""
    fpath, today, ts = os.path.join(VERIFY_DIR, "forecasts.jsonl"), now.date().isoformat(), now.timestamp()
    seen = [int(x["got"][11:13]) for x in read_jsonl(AMM_LOG)
            if x.get("city") == city and x.get("place") == pid and x.get("got", "")[:10] == today]
    second = now.hour >= AMM_DAY_HOUR and not any(h >= AMM_DAY_HOUR for h in seen)
    if history:
        have = {x.get("src") for x in read_jsonl(fpath) if x.get("city") == city and x.get("got", "")[:10] == today}
        history = None in have and "amm" not in have  # сравнивать можно только со снимком rp5 за этот же день
    if seen and not (history or second):
        return
    st = read_old(AMM_STATE) or {}
    if ts < (st.get("next_ts") or 0):
        return
    slept = suspended_s()
    try:
        res = parse_amm(fetch_raw(AMM_URL % pid), pid, now)
    except Exception as e:
        if not is_offline(e):  # «нет сети» паузу не включает
            n = int(st.get("errors") or 0) + 1
            write_atomic(AMM_STATE, {"errors": n, "next_ts": int(ts + max(min(AMM_RETRY * 2 ** (n - 1), 12 * 3600), retry_after(e))),
                                     "error": short_error(e)})
        raise
    if st.get("errors"):
        write_atomic(AMM_STATE, {"errors": 0, "next_ts": 0})
    if suspended_s() - slept > SLEEP_GAP:
        return
    rec = {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(ts), "place": pid, "issued": res["issued"]}
    append_jsonl(AMM_LOG, dict(rec, days=res["days"]))
    prune_jsonl(AMM_LOG, now)
    if history:
        want = [(now.date() + timedelta(days=k)).isoformat() for k in (1, 2)]
        append_jsonl(fpath, dict(rec, src="amm", points=[], days=[
            {k: v for k, v in x.items() if k != "text"} for x in res["days"] if x["d"] in want]))


def national_hint(city, pid, now):
    """Строка «Метеослужба» в окне: {day, tmin, tmax, text, lang, src} на завтра из последнего ответа; нет свежего — None."""
    rows = [x for x in read_jsonl(AMM_LOG) if x.get("city") == city and x.get("place") == pid]
    if not rows:
        return None
    last, today = max(rows, key=lambda x: x.get("ts") or 0), now.date()
    issued = last.get("issued") or last["got"][:10]
    if (today - datetime.fromisoformat(issued).date()).days > AMM_STALE_DAYS:
        return None
    day = (today + timedelta(days=1)).isoformat()
    x = next((x for x in last.get("days") or [] if x.get("d") == day and x.get("tmax") is not None), None)
    cur = next((x for x in last.get("days") or [] if x.get("d") == today.isoformat()), None) or {}
    return {"day": day, "tmin": x.get("tmin"), "tmax": x["tmax"], "text": x.get("text") or "", "lang": "ru",
            "today": today.isoformat(), "today_text": cur.get("text") or "", "src": SRC} if x else None


def try_national(data, cfg, now):
    """Новый выпуск для окна и для проверки точности, если пора; сбой не мешает погоде."""
    pid = district(data, cfg) if cfg.get("national") else None
    if pid is None:
        return
    try:
        record_amm(data["city"], pid, now, history=bool(cfg.get("verify")) and data.get("source") != OM_SOURCE)
    except Exception as e:
        print("meteo.md error:", short_error(e), file=sys.stderr)


def national_state(data, cfg, now):
    """Для verify.json: можно ли предложить прогноз метеослужбы этому месту, включён ли он и что обещает на завтра."""
    res, pid = {"national_on": bool(cfg.get("national"))}, district(data, cfg)
    if pid is not None:
        res["national_src"] = {"src": SRC, "place": DISTRICTS[pid][1 if data.get("lang") == "ru" else 0]}
        if cfg.get("national"):
            try:
                hint = res["national"] = national_hint(data["city"], pid, now)
                if hint:
                    lang = data.get("lang")
                    hint["url"] = PAGE_URL % (lang if lang in ("ru", "ro") else "en", pid)
            except Exception as e:
                print("national hint error:", short_error(e), file=sys.stderr)
    return res
