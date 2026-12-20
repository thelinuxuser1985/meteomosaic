"""Проверка точности: второй источник — модели Open-Meteo (ECMWF, ICON, GFS)."""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone

from .common import (
    SLEEP_GAP, VERIFY_DIR, VERIFY_LEAD, append_jsonl, prune_jsonl, read_jsonl, read_old, suspended_s,
    write_atomic)
from .net import fetch_raw, is_offline, retry_after, short_error


# Только с согласия пользователя (verify_models): в api.open-meteo.com уходят координаты города (до сотых, ~1 км) и IP.
# Два запроса в сутки на город (по 1,5 из 10 000 бесплатных в сутки на IP): утром, в момент снимка rp5, и вечером
# для подсказки на завтра (record_evening). Утренний снимок — вместе с rp5, чтобы
# сравнивать прогнозы, выпущенные к одному времени. Данные CC BY 4.0: «Weather data by Open-Meteo.com».

OM_URL = ("https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
          "&hourly=temperature_2m,precipitation&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
          "&models=%s&forecast_days=4&timezone=auto&timeformat=unixtime")
OM_MODELS = (("ecmwf_ifs025", "om:ecmwf"), ("dwd_icon_seamless", "om:icon"), ("ncep_gfs_seamless", "om:gfs"))
OM_STATE = os.path.join(VERIFY_DIR, "openmeteo_state.json")
EVENING_HOUR = 18       # вечерний запрос к моделям — с 18:00 плюс сдвиг установки
EVENING_SPREAD = 120    # мин
EVENING_FRESH = 3 * 3600
OM_RETRY = 3600         # после сбоя: 1 ч → 2 → 4 → 6 ч
OM_RETRY_MAX = 6 * 3600


def _om_round(v):
    return None if v is None else round(float(v), 1)


def parse_models(feed, now):
    """Ответ Open-Meteo → {src: (points, days)}; точки в окне VERIFY_LEAD, дни — завтра и послезавтра.
    Время ответа в unixtime → по часам компьютера (как и у rp5, см. record_verify)."""
    h, dl = feed.get("hourly") or {}, feed.get("daily") or {}
    offset = feed.get("utc_offset_seconds") or 0
    day1 = (now.date() + timedelta(days=1)).isoformat()
    day2 = (now.date() + timedelta(days=2)).isoformat()
    out = {}
    for model, src in OM_MODELS:
        temps, prs = h.get("temperature_2m_" + model) or [], h.get("precipitation_" + model) or []
        pts = []
        for i, ts in enumerate(h.get("time") or []):
            t = datetime.fromtimestamp(ts).astimezone()
            lead = (t - now).total_seconds() / 3600
            if not VERIFY_LEAD[0] <= lead <= VERIFY_LEAD[1] or i >= len(temps) or temps[i] is None:
                continue
            pts.append({"d": t.date().isoformat(), "h": t.hour, "temp": _om_round(temps[i]),
                        "pr": _om_round(prs[i]) if i < len(prs) else None})
        days = []
        tmax, tmin = dl.get("temperature_2m_max_" + model) or [], dl.get("temperature_2m_min_" + model) or []
        psum = dl.get("precipitation_sum_" + model) or []
        for i, ts in enumerate(dl.get("time") or []):
            # дневные значения — по дате города (timezone=auto): полночь города + смещение
            d = datetime.fromtimestamp(ts + offset, timezone.utc).date().isoformat()
            if d in (day1, day2) and i < len(tmax) and tmax[i] is not None:
                days.append({"d": d, "tmax": _om_round(tmax[i]),
                             "tmin": _om_round(tmin[i]) if i < len(tmin) else None,
                             "pr": _om_round(psum[i]) if i < len(psum) else None})
        if pts:
            out[src] = (pts, days)
    return out


def record_models(data, now):
    """Раз в сутки — снимок прогнозов ECMWF/ICON/GFS рядом со снимком rp5 (в тот же forecasts.jsonl, поле src)."""
    city, lat, lon = data.get("city"), data.get("lat"), data.get("lon")
    if lat is None or lon is None:
        return
    fpath = os.path.join(VERIFY_DIR, "forecasts.jsonl")
    today = now.date().isoformat()
    rows = read_jsonl(fpath)
    if not any(x.get("city") == city and not x.get("src") and x.get("got", "")[:10] == today for x in rows):
        return  # снимка rp5 за сегодня нет — ждём его, чтобы сравнивать одновременные прогнозы
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and x.get("got", "")[:10] == today
           for x in rows):
        return
    got = fetch_models(lat, lon, now)
    if got is None:
        return
    for src, (pts, days) in got.items():
        append_jsonl(fpath, {"city": city, "src": src, "got": now.isoformat(timespec="seconds"),
                              "ts": int(now.timestamp()), "lat": round(lat, 2), "lon": round(lon, 2),
                              "points": pts, "days": days})


def fetch_models(lat, lon, now):
    """Запрос к Open-Meteo с паузой после сбоев → {src: (points, days)}; None — пауза или сон посреди запроса."""
    st = read_old(OM_STATE) or {}
    ts = now.timestamp()
    if ts < (st.get("next_ts") or 0):
        return None
    slept = suspended_s()
    try:
        feed = json.loads(fetch_raw(OM_URL % (lat, lon, ",".join(m for m, _ in OM_MODELS))))
    except Exception as e:
        n = int(st.get("errors") or 0) + 1
        pause = max(min(OM_RETRY * 2 ** (n - 1), OM_RETRY_MAX), retry_after(e))
        if not is_offline(e):  # «нет сети» паузу не включает
            write_atomic(OM_STATE, {"errors": n, "next_ts": int(ts + pause), "error": short_error(e)})
        raise
    if st.get("errors"):
        write_atomic(OM_STATE, {"errors": 0, "next_ts": 0})
    if suspended_s() - slept > SLEEP_GAP:
        return None  # время снимка уже неверно, повторим при следующем обновлении
    return parse_models(feed, now)


def evening_start(city, now):
    """Начало вечернего запроса: EVENING_HOUR плюс постоянный для этой установки сдвиг до двух часов, чтобы все
    установки не обращались к сервису разом. Номер компьютера наружу не уходит — только сдвигает время."""
    import uuid  # нужен раз в сутки
    shift = int(hashlib.sha256(("%s %s" % (city, uuid.getnode())).encode()).hexdigest(), 16) % EVENING_SPREAD
    return now.replace(hour=EVENING_HOUR, minute=0, second=0, microsecond=0) + timedelta(minutes=shift)


def record_evening(extra, data, now):
    """Раз в сутки вечером — прогноз rp5 и моделей на завтра к одному времени, для подсказки на завтра.
    Отдельный файл: метрики точности по-прежнему считаются только по утренним снимкам."""
    city, lat, lon = data.get("city"), data.get("lat"), data.get("lon")
    if not extra or lat is None or lon is None or now < evening_start(city, now):
        return
    path = os.path.join(VERIFY_DIR, "evening.jsonl")
    today = now.date().isoformat()
    if any(x.get("city") == city and x.get("got", "")[:10] == today for x in read_jsonl(path)):
        return
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and now.timestamp() - x.get("ts", 0) < EVENING_FRESH
           for x in read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl"))):
        return  # компьютер включили вечером: дневной снимок моделей и так свежий
    got = fetch_models(lat, lon, now)
    if not got:
        return
    day = (now.date() + timedelta(days=1)).isoformat()
    srcs = {src: x for src, (_, days) in got.items() for x in days if x["d"] == day}
    srcs.update({"rp5": x for x in extra["days"] if x["d"] == day})
    append_jsonl(path, {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(now.timestamp()),
                         "day": day, "src": srcs})
    prune_jsonl(path, now)
