"""Проверка точности: сравнение прогнозов с замерами станции, метрики и подсказка на завтра."""
import os
import re
import sys
from datetime import datetime, timedelta

from .common import CACHE_DIR, OUT_PATH, VERIFY_DIR, VERIFY_LEAD, read_jsonl, read_old, write_atomic
from .config import OM_SOURCE, current_city
from .history import OBS_COVER, record_archive, record_verify, unique_obs
from .meteomd import national_hint, record_amm
from .models import OM_MODELS, record_evening, record_models
from .net import short_error
from .rp5 import WIND_TAIL


def try_verify(extra, data, cfg, now):
    if not cfg.get("verify"):
        return
    try:
        record_verify(extra, data, now)
    except Exception as e:  # история точности не должна ломать обновление погоды
        print("verify error:", short_error(e), file=sys.stderr)
    try:
        record_archive(extra, data, now)
    except Exception as e:
        print("verify archive error:", short_error(e), file=sys.stderr)
    if cfg.get("verify_models"):
        try:
            record_models(data, now)
            record_evening(extra, data, now)
        except Exception as e:  # сбой Open-Meteo не мешает ни погоде, ни истории rp5
            print("verify models error:", short_error(e), file=sys.stderr)
    amm = cfg.get("verify_amm")
    if amm and amm["city"] == data["city"]:
        try:
            record_amm(data["city"], amm["id"], now)
        except Exception as e:
            print("verify meteo.md error:", short_error(e), file=sys.stderr)
    try_verify_metrics(data["city"], cfg, now, data)
AMM_WET = re.compile(r"rain|snow|sleet|shower|drizzle|hail|storm|thunder")
AMM_DRY = re.compile(r"cloud|clear|sun|fog|mist|haze|wind")


# Эталон — замер станции rp5 (observations.jsonl). Прогнозная точка сравнивается с замером в пределах ±30 мин;
# заблаговременность 12–36 ч → «+24», 36–60 ч → «+48». Нет замеров (компьютер выключен) — точка пропускается.
# Осадки — по дням (завтра → «+24», послезавтра → «+48»): «были», если хоть один замер дня сообщает об осадках,
# «не было» — только если за день есть не меньше VERIFY_DAY_OBS замеров без осадков и ими проверены часы, на которые
# осадки обещал хоть один источник (иначе ночной снег при выключенном компьютере считался бы ложной тревогой). Это приближение: станция видит
# погоду лишь в сроки наблюдений (явления «в срок или за последний час»), короткий дождь между сроками может не попасть.

VERIFY_OUT = os.path.join(CACHE_DIR, "verify.json")
VERIFY_WINDOW = 30      # дней в метриках
VERIFY_MIN_DAYS = 7     # меньше — метрики не показываем («собираю данные: N из 7 дней»)
WET_COVER = 0.75        # доля часов обещанных осадков, которую надо проверить замерами, чтобы сказать «не было»
VERIFY_DAY_OBS = 4      # замеров за день, чтобы считать «осадков не было»
VERIFY_HIT = 2.0        # °C: «попадание»
OM_PRECIP_MM = 0.3      # мм за сутки: модель обещает осадки
# Корни слов об осадках в описании явлений на станции (12 языков сайта). «Гроза», «туман», «метель» — не осадки.
PRECIP_WORDS = {
    "ru": ("дожд", "снег", "морос", "ливн", "град", "крупа", "осадк"),
    "ua": ("дощ", "сніг", "мряк", "злив", "град", "крупа", "опад"),
    "be": ("дождж", "снег", "імж", "ліўн", "град", "крупа", "ападк"),
    "en": ("rain", "snow", "drizzle", "shower", "hail", "sleet", "precipitation", "pellets", "grains"),
    "de": ("regen", "schnee", "niesel", "schauer", "hagel", "graupel", "niederschl"),
    "es": ("lluvia", "nieve", "llovizna", "chubasco", "granizo", "aguanieve", "precipitaci"),
    "fr": ("pluie", "neige", "bruine", "averse", "grêle", "grésil", "précipitation"),
    "pt": ("chuva", "neve", "nevasca", "chuvisco", "garoa", "aguaceiro", "granizo", "precipita"),
    "ro": ("ploaie", "ploi", "ninsoare", "burniţ", "burniț", "aversă", "averse", "grindin", "lapoviţ", "lapoviț",
           "precipita"),
    "tr": ("yağmur", "çisenti", "sağanak", "dolu", "yağış", "kar"),
    "ar": ("مطر", "أمطار", "ثلج", "ثلوج", "رذاذ", "زخة", "زخات", "هطول"),
    "cn": ("雨", "雪", "冰雹", "霰", "降水", "阵性"),
}
PRECIP_NEG = ("без осадк", "осадками или без", "без опад", "без ападк", "without precipitation", "ohne niederschl", "sin precipitaci",
              "sans précipitation", "sem precipita", "fără precipita", "yağışsız", "无降水")


def obs_precip(text, lang):
    """Сообщает ли замер станции об осадках: True/False; None — язык без словаря или текста нет."""
    words = PRECIP_WORDS.get(lang)
    if not words or not text:
        return None
    tail = text
    last = None
    for m in WIND_TAIL.finditer(text):
        last = m
    if last is not None:
        tail = text[last.end():]  # явления — после ветра; до него облачность, давление, влажность
    low = tail.lower()
    if any(n in low for n in PRECIP_NEG):
        return False
    for w in words:
        if lang == "tr" and len(w) <= 4:  # «kar», «dolu» — только целым словом (не «karışık», «dolum»)
            if re.search(r"(?<!\w)%s(?!\w)" % w, low):
                return True
        elif w in low:
            return True
    return False


def point_ts(d, h):
    return datetime.fromisoformat(d).replace(hour=h).astimezone().timestamp()


def _bucket(lead_h):
    if VERIFY_LEAD[0] <= lead_h < 36:
        return "24"
    if 36 <= lead_h <= VERIFY_LEAD[1]:
        return "48"
    return None


def forecast_precip(day, src):
    if src == "rp5":
        return bool(day.get("pt")) and (day.get("pi") or 0) > 0
    if src == "amm":
        icon = day.get("icon") or ""
        return True if AMM_WET.search(icon) else False if AMM_DRY.search(icon) else None
    pr = day.get("pr")
    return None if pr is None else pr >= OM_PRECIP_MM


def _wet_hours(fc):
    """День → часы (unix), на которые хоть один источник накануне или за два дня обещал осадки."""
    out = {}
    for rec in fc:
        src = rec.get("src") or "rp5"
        got = datetime.fromtimestamp(rec.get("ts") or 0).astimezone().date()
        wet = {x["d"] for x in rec.get("days") or [] if x.get("d") and forecast_precip(x, src)
               and (datetime.fromisoformat(x["d"]).date() - got).days in (1, 2)}
        for p in rec.get("points") or []:
            if p.get("d") in wet and (p.get("pr") or (p.get("pt") and p.get("pi"))):
                out.setdefault(p["d"], set()).add(point_ts(p["d"], p["h"]))
    return out


def day_facts(fc, obs):
    """Осадки по дням: день → (были / не было / None — мало замеров, число замеров). obs — после unique_obs."""
    wet, days, doubt = _wet_hours(fc), {}, set()
    for x in obs:
        d, lang = str(x.get("t", ""))[:10], x.get("lang", "")
        if x.get("src") == "arch":
            if lang not in PRECIP_WORDS:
                continue
            p = bool(obs_precip(x.get("ww", ""), lang))
            if obs_precip(x.get("w1", ""), lang) or obs_precip(x.get("w2", ""), lang):
                # W1/W2 — погода между сроками: за 6 ч в 00, 06, 12, 18 UTC, иначе за 3 ч
                start = x["ts"] - (6 if x["ts"] % 21600 == 0 else 3) * 3600
                first = datetime.fromtimestamp(start).astimezone().date().isoformat()
                if first == d:
                    p = True
                else:
                    doubt |= {first, d}  # до или после полуночи — неизвестно: «не было» сказать нельзя
        else:
            p = obs_precip(x.get("text", ""), lang)
        if p is not None:
            days.setdefault(d, []).append(p)
    out = {}
    for d, ps in days.items():
        if any(ps):
            out[d] = (True, len(ps))
            continue
        hours = wet.get(d, ())
        seen = sum(any(abs(x["ts"] - h) <= OBS_COVER for x in obs) for h in hours)
        enough = d not in doubt and len(ps) >= VERIFY_DAY_OBS and seen >= WET_COVER * len(hours)
        out[d] = (False if enough else None, len(ps))
    return out


def day_extremes(obs):
    """День → (мин, макс) по замерам станции; мин — только если есть замер в 3–8 ч, макс — в 12–16 ч (иначе None)."""
    days = {}
    for x in obs:
        t = datetime.fromtimestamp(x["ts"]).astimezone()
        days.setdefault(t.date().isoformat(), []).append((t.hour, x["temp"]))
    return {d: (min(v for _, v in xs) if any(3 <= h <= 8 for h, _ in xs) else None,
                max(v for _, v in xs) if any(12 <= h <= 16 for h, _ in xs) else None) for d, xs in days.items()}


def compute_verify(city, now):
    """Шаги 3–4: сравнение снимков прогноза с замерами станции и метрики за VERIFY_WINDOW дней по каждому источнику."""
    fc = [x for x in read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl")) if x.get("city") == city]
    obs = [x for x in read_jsonl(os.path.join(VERIFY_DIR, "observations.jsonl"))
           if x.get("city") == city and isinstance(x.get("temp"), (int, float)) and x.get("ts")]
    obs = unique_obs(obs)
    edge = now.timestamp() - VERIFY_WINDOW * 86400
    nowts = now.timestamp()
    by_ts = {int(x["ts"]): x for x in obs}
    facts, extremes = day_facts(fc, obs), day_extremes(obs)

    acc = {}  # src → bucket → списки
    seen = set()
    for rec in sorted(fc, key=lambda x: x.get("ts", 0)):
        src = rec.get("src") or "rp5"
        got = rec.get("ts")
        if not got:
            continue
        b = acc.setdefault(src, {k: {"err": [], "days": set(), "pr": [], "tmin": [], "tmax": []} for k in ("24", "48")})
        for p in rec.get("points") or []:
            try:
                ts = point_ts(p["d"], p["h"])
            except (KeyError, ValueError, TypeError):
                continue
            if ts < edge or ts > nowts or not isinstance(p.get("temp"), (int, float)):
                continue
            k = _bucket((ts - got) / 3600)
            if k is None or (src, k, ts) in seen:  # на одну точку — один (самый ранний) снимок
                continue
            o = by_ts.get(int(ts)) or by_ts.get(int(ts) - 1800) or by_ts.get(int(ts) + 1800)
            if o is None:
                continue
            seen.add((src, k, ts))
            b[k]["err"].append(p["temp"] - o["temp"])
            b[k]["days"].add(p["d"])
        got_date = datetime.fromtimestamp(got).astimezone().date()
        for day in rec.get("days") or []:
            d = day.get("d")
            try:
                k = {1: "24", 2: "48"}.get((datetime.fromisoformat(d).date() - got_date).days)
            except (TypeError, ValueError):
                continue
            # день сравниваем, только когда он прошёл, и не старше окна
            if (k is None or d >= now.date().isoformat() or point_ts(d, 0) < edge
                    or (src, k, "day", d) in seen):
                continue
            if (src, k, "ext", d) not in seen:
                seen.add((src, k, "ext", d))
                for key, o in zip(("tmin", "tmax"), extremes.get(d, (None, None))):
                    if o is not None and isinstance(day.get(key), (int, float)):
                        b[k][key].append(abs(day[key] - o))
            f, o = forecast_precip(day, src), facts.get(d, (None, 0))[0]
            if f is None or o is None:
                continue
            seen.add((src, k, "day", d))
            b[k]["pr"].append(f == o)

    out = {}
    for src, bs in acc.items():
        res = {}
        all_days = set()
        for k, v in bs.items():
            e = v["err"]
            all_days |= v["days"]
            m = {"n": len(e), "days": len(v["days"])}
            if e:
                m.update(mae=round(sum(abs(x) for x in e) / len(e), 2), bias=round(sum(e) / len(e), 2),
                         hit2=round(sum(abs(x) <= VERIFY_HIT for x in e) / len(e), 3))
            if v["pr"]:
                m.update(precip_n=len(v["pr"]), precip_ok=round(sum(v["pr"]) / len(v["pr"]), 3))
            for key in ("tmin", "tmax"):  # ошибка ночного минимума и дневного максимума
                if v[key]:
                    m.update({key + "_n": len(v[key]), key + "_mae": round(sum(v[key]) / len(v[key]), 2)})
            res[k] = m
        res["days"] = len(all_days)
        res["ready"] = len(all_days) >= VERIFY_MIN_DAYS
        out[src] = res
    ready = [s for s in out if out[s]["ready"] and "mae" in out[s]["24"]]
    best = min(ready, key=lambda s: out[s]["24"]["mae"]) if ready else None
    return {"city": city, "updated_ts": int(nowts), "window_days": VERIFY_WINDOW, "min_days": VERIFY_MIN_DAYS,
            "hit_c": VERIFY_HIT, "best": best, "sources": out}


# Подсказка на завтра: насколько верить прогнозу осадков rp5 — по согласию с моделями. Сам прогноз — тот, что сейчас
# в виджете; модели — из сегодняшнего вечернего запроса, до него из утреннего снимка. Отдельных запросов не делает.

def tomorrow_hint(data, now):
    """{day, tmin, tmax, ptype, precip, yes (сколько моделей обещают осадки), models, ts}; нет данных — None."""
    city, day, today = data.get("city"), (now.date() + timedelta(days=1)).isoformat(), now.date().isoformat()
    own = next((x for x in data.get("days") or [] if x.get("date") == day), None)
    if own is None or own.get("tmax") is None or own.get("tmin") is None:
        return None
    models, ts = {}, 0
    for x in read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl")):
        if x.get("city") == city and str(x.get("src", "")).startswith("om:") and x.get("got", "")[:10] == today:
            for d in x.get("days") or []:
                if d.get("d") == day:
                    models[x["src"]], ts = d, x.get("ts") or 0
    for x in read_jsonl(os.path.join(VERIFY_DIR, "evening.jsonl")):
        if x.get("city") == city and x.get("got", "")[:10] == today and x.get("day") == day:
            models.update({k: v for k, v in (x.get("src") or {}).items() if k.startswith("om:")})
            ts = x.get("ts") or 0
    wet = {src: forecast_precip(d, src) for src, d in models.items()}
    if len(wet) < len(OM_MODELS) or None in wet.values():
        return None  # судить о согласии не по чему
    return {"day": day, "tmin": own["tmin"], "tmax": own["tmax"],
            "ptype": own.get("ptype") if (own.get("pint") or 0) > 0 else None, "precip": own.get("precip") or "",
            "yes": sum(wet.values()), "ts": int(ts),
            "models": [{"src": src, "tmin": models[src].get("tmin"), "tmax": models[src].get("tmax"),
                        "pr": models[src].get("pr")} for _, src in OM_MODELS]}


def verify_report(res):
    """Текстовая таблица для `--verify-report`."""
    names = {"rp5": "rp5", "om:ecmwf": "ECMWF", "om:icon": "ICON", "om:gfs": "GFS", "amm": "meteo.md"}
    lines = ["Forecast accuracy, last %d days (reference: rp5 station); MAE/bias °C, hit = |error| <= %g °C"
             % (res["window_days"], VERIFY_HIT),
             "%-8s %-4s %5s %5s %6s %6s %6s %10s %13s %13s" % ("source", "lead", "days", "n", "MAE", "bias", "hit", "precip",
                                                              "day min MAE", "day max MAE")]
    order = sorted(res["sources"], key=lambda s: list(names).index(s) if s in names else 99)
    for src in order:
        r = res["sources"][src]
        for k in ("24", "48"):
            m = r[k]
            pr = "%d%% of %d" % (round(m["precip_ok"] * 100), m["precip_n"]) if "precip_n" in m else "-"
            ext = " %13s %13s" % tuple("%.2f (%d)" % (m[x + "_mae"], m[x + "_n"]) if x + "_n" in m else "-"
                                       for x in ("tmin", "tmax"))
            if "mae" in m:
                lines.append("%-8s +%-3s %5d %5d %6.2f %+6.2f %5d%% %10s" % (names.get(src, src), k, m["days"], m["n"],
                             m["mae"], m["bias"], round(m["hit2"] * 100), pr) + ext)
            else:
                lines.append("%-8s +%-3s %5d %5d %6s %6s %6s %10s" % (names.get(src, src), k, 0, 0, "-", "-", "-", pr) + ext)
        if not r["ready"] and src != "amm":  # у meteo.md нет прогноза по часам
            lines.append("       collecting data: %d of %d days" % (r["days"], res["min_days"]))
    if not res["sources"]:
        lines.append("no data yet")
    if res.get("best"):
        lines.append("best at +24 h: %s" % names.get(res["best"], res["best"]))
    return "\n".join(lines)


def try_verify_metrics(city, cfg, now, data=None):
    """Пишет verify.json; флаги enabled/models — для виджета (он показывает настоящее состояние согласия)."""
    try:
        if cfg.get("source") == OM_SOURCE:  # у Open-Meteo нет станции-эталона — проверка недоступна
            write_atomic(VERIFY_OUT, {"city": current_city(cfg), "enabled": bool(cfg.get("verify")),
                                      "models": bool(cfg.get("verify_models")), "unavailable": "source"})
            return None
        if not cfg.get("verify"):
            write_atomic(VERIFY_OUT, {"city": city, "enabled": False, "models": bool(cfg.get("verify_models"))})
            return None
        res = compute_verify(city, now)
        res.update(enabled=True, models=bool(cfg.get("verify_models")))
        if cfg.get("verify_models"):
            data = data or read_old(OUT_PATH) or {}
            if data.get("city") == city:
                try:
                    res["hint"] = tomorrow_hint(data, now)
                except Exception as e:  # подсказка не должна отменять метрики
                    print("hint error:", short_error(e), file=sys.stderr)
        amm = cfg.get("verify_amm")
        if amm and amm["city"] == city:
            try:
                res["national"] = national_hint(city, amm["id"], now)
            except Exception as e:
                print("national hint error:", short_error(e), file=sys.stderr)
        write_atomic(VERIFY_OUT, res)
        return res
    except Exception as e:
        print("verify metrics error:", short_error(e), file=sys.stderr)
        return None
