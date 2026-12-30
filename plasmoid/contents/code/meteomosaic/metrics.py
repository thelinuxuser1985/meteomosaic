"""Accuracy check: forecasts against station observations, metrics and the hint for tomorrow."""
import os
import re
import sys
from datetime import datetime, timedelta

from .common import (
    CACHE_DIR, OUT_PATH, VERIFY_DIR, VERIFY_LEAD, city_now, from_ts, localize, read_jsonl, read_old, write_atomic)
from .history import OBS_COVER, record_archive, record_verify, unique_obs
from .national import national_state
from .models import OM_MODELS, record_evening, record_models
from .net import short_error
from .rp5 import WIND_TAIL
from .sources import current, current_city


def try_verify(extra, data, cfg, now):
    if not cfg.get("verify"):
        return
    try:
        record_verify(extra, data, now)
    except Exception as e:  # the accuracy history must not break the weather update
        print("verify error:", short_error(e), file=sys.stderr)
    try:
        record_archive(extra, data, now)
    except Exception as e:
        print("verify archive error:", short_error(e), file=sys.stderr)
    if cfg.get("verify_models"):
        try:
            record_models(data, now)
            record_evening(extra, data, now)
        except Exception as e:  # an Open-Meteo failure affects neither the weather nor the rp5 history
            print("verify models error:", short_error(e), file=sys.stderr)
AMM_WET = re.compile(r"rain|snow|sleet|shower|drizzle|hail|storm|thunder")
AMM_DRY = re.compile(r"cloud|clear|sun|fog|mist|haze|wind")


# Reference: rp5 station observations (observations.jsonl). A forecast point is compared with an observation within ±30
# min; a lead time of 12-36 h counts as "+24", 36-60 h as "+48". Points without an observation are skipped.
# Precipitation is judged per day: "yes" if any observation reports it; "no" only with at least VERIFY_DAY_OBS dry
# observations that cover the hours for which any source forecast precipitation. This is an approximation: a short
# shower between observation times can be missed.

VERIFY_OUT = os.path.join(CACHE_DIR, "verify.json")
VERIFY_WINDOW = 30  # days used for the metrics
VERIFY_MIN_DAYS = 7  # with fewer days the metrics are not shown
WET_COVER = 0.75  # share of the forecast wet hours that must be covered by observations to say "no precipitation"
VERIFY_DAY_OBS = 4  # dry observations per day needed to say "no precipitation"
VERIFY_HIT = 2.0  # °C: counts as a hit
OM_PRECIP_MM = 0.3  # mm per day: the model forecasts precipitation
# Stems of precipitation words in station reports (12 site languages). Thunderstorm, fog and blowing snow are not
# precipitation.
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
    """Whether an observation reports precipitation; None if there is no text or no dictionary for the language."""
    words = PRECIP_WORDS.get(lang)
    if not words or not text:
        return None
    tail = text
    last = None
    for m in WIND_TAIL.finditer(text):
        last = m
    if last is not None:
        tail = text[last.end():]  # phenomena follow the wind; cloud cover, pressure and humidity come before it
    low = tail.lower()
    if any(n in low for n in PRECIP_NEG):
        return False
    for w in words:
        if lang == "tr" and len(w) <= 4:  # "kar" and "dolu" only as whole words (not "karışık", "dolum")
            if re.search(r"(?<!\w)%s(?!\w)" % w, low):
                return True
        elif w in low:
            return True
    return False


def rec_time(rec):
    """Time a record was saved, in the city's time zone: its dates and hours refer to the same zone."""
    try:
        t = datetime.fromisoformat(rec.get("got") or rec.get("t"))
    except (TypeError, ValueError):
        t = None
    return t if t and t.tzinfo else datetime.fromtimestamp(rec.get("ts") or 0).astimezone()


def point_ts(d, h, now, m=0):
    return localize(datetime.fromisoformat(d).replace(hour=h, minute=m or 0), now).timestamp()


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
    """Day → hours (unix time) for which any source forecast precipitation one or two days ahead."""
    out = {}
    for rec in fc:
        src = rec.get("src") or "rp5"
        saved = rec_time(rec)
        got = saved.date()
        wet = {x["d"] for x in rec.get("days") or [] if x.get("d") and forecast_precip(x, src)
               and (datetime.fromisoformat(x["d"]).date() - got).days in (1, 2)}
        for p in rec.get("points") or []:
            if p.get("d") in wet and (p.get("pr") or (p.get("pt") and p.get("pi"))):
                out.setdefault(p["d"], set()).add(point_ts(p["d"], p["h"], saved, p.get("m")))
    return out


def day_facts(fc, obs):
    """Precipitation by day: day → (True / False / None if there are too few observations, number of observations).
    obs: output of unique_obs()."""
    wet, days, doubt = _wet_hours(fc), {}, set()
    for x in obs:
        d, lang = str(x.get("t", ""))[:10], x.get("lang", "")
        if x.get("src") == "arch":
            if lang not in PRECIP_WORDS:
                continue
            p = bool(obs_precip(x.get("ww", ""), lang))
            if obs_precip(x.get("w1", ""), lang) or obs_precip(x.get("w2", ""), lang):
                # W1/W2 describe the weather since the previous term: 6 h at 00, 06, 12, 18 UTC, otherwise 3 h
                start = x["ts"] - (6 if x["ts"] % 21600 == 0 else 3) * 3600
                first = from_ts(start, rec_time(x)).date().isoformat()
                if first == d:
                    p = True
                else:
                    doubt |= {first, d}  # before or after midnight is unknown, so "no" cannot be claimed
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
    """Day → (min, max) from observations; min needs one at 3-8 h, max one at 12-16 h, otherwise None."""
    days = {}
    for x in obs:
        t = from_ts(x["ts"], rec_time(x))
        days.setdefault(t.date().isoformat(), []).append((t.hour, x["temp"]))
    return {d: (min(v for _, v in xs) if any(3 <= h <= 8 for h, _ in xs) else None,
                max(v for _, v in xs) if any(12 <= h <= 16 for h, _ in xs) else None) for d, xs in days.items()}


def compute_verify(city, now):
    """Compares forecast snapshots with observations: metrics per source for the last VERIFY_WINDOW days."""
    fc = [x for x in read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl")) if x.get("city") == city]
    obs = [x for x in read_jsonl(os.path.join(VERIFY_DIR, "observations.jsonl"))
           if x.get("city") == city and isinstance(x.get("temp"), (int, float)) and x.get("ts")]
    obs = unique_obs(obs)
    edge = now.timestamp() - VERIFY_WINDOW * 86400
    nowts = now.timestamp()
    by_ts = {int(x["ts"]): x for x in obs}
    facts, extremes = day_facts(fc, obs), day_extremes(obs)

    acc = {}  # src → bucket → lists
    seen = set()
    for rec in sorted(fc, key=lambda x: x.get("ts", 0)):
        src = rec.get("src") or "rp5"
        got = rec.get("ts")
        if not got:
            continue
        saved = rec_time(rec)
        b = acc.setdefault(src, {k: {"err": [], "days": set(), "pr": [], "tmin": [], "tmax": []} for k in ("24", "48")})
        for p in rec.get("points") or []:
            try:
                ts = point_ts(p["d"], p["h"], saved, p.get("m"))
            except (KeyError, ValueError, TypeError):
                continue
            if ts < edge or ts > nowts or not isinstance(p.get("temp"), (int, float)):
                continue
            k = _bucket((ts - got) / 3600)
            if k is None or (src, k, ts) in seen:  # one snapshot per point: the earliest
                continue
            o = by_ts.get(int(ts)) or by_ts.get(int(ts) - 1800) or by_ts.get(int(ts) + 1800)
            if o is None:
                continue
            seen.add((src, k, ts))
            b[k]["err"].append(p["temp"] - o["temp"])
            b[k]["days"].add(p["d"])
        got_date = saved.date()
        for day in rec.get("days") or []:
            d = day.get("d")
            try:
                k = {1: "24", 2: "48"}.get((datetime.fromisoformat(d).date() - got_date).days)
            except (TypeError, ValueError):
                continue
            # only past days within the window are compared
            if (k is None or d >= now.date().isoformat() or point_ts(d, 0, saved) < edge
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
            for key in ("tmin", "tmax"):  # errors of the night minimum and the day maximum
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


# Hint for tomorrow: how far to trust the precipitation forecast, judged by agreement with the models. Uses today's
# evening model request, or the morning snapshot before it; makes no requests of its own.

def tomorrow_hint(data, now):
    """{day, tmin, tmax, ptype, precip, yes (models forecasting precipitation), models, ts}; None without data."""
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
        return None  # not enough models to judge agreement
    return {"day": day, "tmin": own["tmin"], "tmax": own["tmax"],
            "ptype": own.get("ptype") if (own.get("pint") or 0) > 0 else None, "precip": own.get("precip") or "",
            "yes": sum(wet.values()), "ts": int(ts),
            "models": [{"src": src, "tmin": models[src].get("tmin"), "tmax": models[src].get("tmax"),
                        "pr": models[src].get("pr")} for _, src in OM_MODELS]}


def verify_report(res):
    """Text table for --verify-report."""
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
        if not r["ready"] and src != "amm":  # meteo.md has no hourly forecast
            lines.append("       collecting data: %d of %d days" % (r["days"], res["min_days"]))
    if not res["sources"]:
        lines.append("no data yet")
    if res.get("best"):
        lines.append("best at +24 h: %s" % names.get(res["best"], res["best"]))
    return "\n".join(lines)


def try_verify_metrics(cfg, now, data=None):
    """Writes verify.json: accuracy, hint for tomorrow and national forecast. The enabled/models/national_on flags
    tell the widget the actual consent state."""
    city = current_city(cfg)
    try:
        data = data or read_old(OUT_PATH) or {}
        data = data if data.get("city") == city else {}
        now = city_now(now, data)
        res = {"city": city}
        if not current(cfg).has_station:
            res["unavailable"] = "source"  # no reference station: the check is unavailable
        elif cfg.get("verify"):
            res = compute_verify(city, now)
            if cfg.get("verify_models") and data:
                try:
                    res["hint"] = tomorrow_hint(data, now)
                except Exception as e:  # the hint must not cancel the metrics
                    print("hint error:", short_error(e), file=sys.stderr)
        res.update(national_state(data, cfg, now), enabled=bool(cfg.get("verify")), models=bool(cfg.get("verify_models")))
        write_atomic(VERIFY_OUT, res)
    except Exception as e:
        print("verify metrics error:", short_error(e), file=sys.stderr)
