"""Предупреждения MeteoAlarm (Европа)."""
import json
import os
import re
import sys
import urllib.error
import xml.etree.ElementTree as ET

from .alert_text import CAP_MAX_FETCH, safe_xml, alert_type, fix_caps, norm_name, xtag, xtext
from .common import CACHE_DIR, SITE_TO_ISO, clean_text, parse_time, read_old, write_atomic
from .net import MAX_FEED, feed_url_ok, fetch_raw, head_size, short_error

MA_ATOM = "https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-%s"
MA_JSON = "https://feeds.meteoalarm.org/api/v1/warnings/feeds-%s"  # тексты на всех языках внутри, CAP-файлы не нужны
MA_STATE = os.path.join(CACHE_DIR, "meteoalarm.json")   # по стране: выбранная лента, размеры, подходящие записи
MA_CAP_CACHE = os.path.join(CACHE_DIR, "meteoalarm_cap.json")  # тексты предупреждений по адресу и языку
# Ленты MeteoAlarm без сжатия и без ETag/Last-Modified: экономим частотой и выбором более лёгкой ленты.
# Частота зависит от обстановки: спокойно — реже; есть предупреждение MeteoAlarm, прогноз опасной погоды или туман
# на станции — при каждом обновлении погоды. Маленькую ленту (пустая — 1 КБ) всегда проверяем при каждом обновлении.
MA_CALM = 55 * 60          # спокойно: раз в час (таймер — каждые 30 мин, 5 мин — запас на разброс запуска)
MA_CALM_MID = 115 * 60     # спокойно и лента ≥ MA_MID: раз в 2 ч
MA_ACTIVE_BIG = 55 * 60    # тревожно и лента ≥ MA_BIG: раз в час (лента меньше — при каждом обновлении)
MA_SMALL = 32 * 1024
MA_MID = 300 * 1024
MA_BIG = 1024 * 1024
MA_PROBE_EVERY = 7 * 86400  # раз в неделю сравнивать размеры Atom и JSON (запросы HEAD, ленты не скачиваются)
MA_NONE_EVERY = 86400       # у страны нет ленты (404) — спрашивать снова через сутки
# слаги лент MeteoAlarm, не совпадающие с английским названием страны на rp5
MA_SLUGS = {"czech-republic": "czechia", "north-macedonia": "republic-of-north-macedonia",
            "macedonia": "republic-of-north-macedonia", "bosnia-and-herzegovina": "bosnia-herzegovina",
            "uk": "united-kingdom", "great-britain": "united-kingdom", "the-netherlands": "netherlands",
            "republic-of-moldova": "moldova"}


def ma_level_type(title, event):
    """Уровень и тип из заголовка записи Atom («Yellow Snow-ice Warning issued for …»)."""
    m = re.match(r"\s*(Green|Yellow|Orange|Red)\s+(.+?)\s+Warning", title or "", re.I)
    if not m:
        return 0, alert_type(event)
    lvl = {"green": 0, "yellow": 1, "orange": 2, "red": 3}[m.group(1).lower()]
    kind = re.sub(r"[^a-z]", "", m.group(2).lower())
    return lvl, MA_TITLE_TYPES.get(kind) or alert_type(event)


MA_TITLE_TYPES = {"wind": "wind", "snowice": "snow", "thunderstorm": "thunder", "thunderstorms": "thunder", "fog": "fog",
                  "hightemperature": "heat", "lowtemperature": "cold", "coastalevent": "coastal", "forestfire": "fire",
                  "avalanches": "avalanche", "avalanche": "avalanche", "rain": "rain", "flooding": "flood",
                  "flood": "flood", "rainflood": "rainflood"}


def ma_interval(size, active):
    """Сколько секунд между запросами ленты: по размеру ленты и обстановке (0 — при каждом обновлении погоды)."""
    if active:
        return MA_ACTIVE_BIG if size >= MA_BIG else 0
    if 0 < size < MA_SMALL:  # 0 — размер неизвестен
        return 0
    return MA_CALM_MID if size >= MA_MID else MA_CALM


def ma_pick_format(slug, s, ts):
    """Какую ленту страны брать: Atom или JSON — что меньше (у разных стран по-разному: Молдова JSON 17 КБ против
    Atom 63 КБ, Швейцария JSON 6,7 МБ против Atom 1,3 МБ). Размеры сверяются раз в неделю запросами HEAD."""
    if s.get("fmt") in ("atom", "json") and ts - (s.get("probe_ts") or 0) < MA_PROBE_EVERY:
        return s["fmt"]
    try:
        a, j = head_size(MA_ATOM % slug), head_size(MA_JSON % slug)
    except Exception as e:  # не удалось сравнить — прежний выбор, сравним в другой раз
        print("meteoalarm probe error:", short_error(e), file=sys.stderr)
        return s.get("fmt") or "atom"
    # Atom — по умолчанию (на нём проверены 404 и отбор районов); JSON — если он точно меньше и в пределах MAX_FEED
    fmt = "json" if a is not None and j is not None and j < a and j <= MAX_FEED else "atom"
    s.update(fmt=fmt, probe_ts=int(ts), sizes={"atom": a, "json": j})
    return fmt


def ma_entries(slug, names, now, active):
    """Подходящие по названию района записи ленты страны (Atom или JSON — см. ma_pick_format). Между запросами
    (ma_interval) берутся сохранённые записи. Возвращает (записи, «unsupported» | None)."""
    st = read_old(MA_STATE) or {}
    s = st.get(slug) or {}
    ts = now.timestamp()
    if s.get("unsupported") and ts - (s.get("ts") or 0) < MA_NONE_EVERY:
        return [], "unsupported"
    if (not s.get("unsupported") and s.get("names") == names and s.get("entries") is not None
            and ts - (s.get("ts") or 0) < ma_interval(s.get("size") or 0, active)):
        return s["entries"], None
    s = dict(s)
    fmt = ma_pick_format(slug, s, ts)
    try:
        try:
            raw = fetch_raw((MA_JSON if fmt == "json" else MA_ATOM) % slug, raw=True)
        except urllib.error.HTTPError as e:
            if e.code != 404 or fmt != "json":
                raise
            fmt = s["fmt"] = "atom"  # JSON-ленты вдруг нет — Atom (и сравнение размеров заново через неделю)
            raw = fetch_raw(MA_ATOM % slug, raw=True)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        out, size, unsupported = [], 0, True  # у страны нет ленты MeteoAlarm
    else:
        out = ma_json_parse(raw, names) if fmt == "json" else ma_atom_parse(raw, names)
        size, unsupported = len(raw), False
    st = {k: v for k, v in st.items() if ts - (v.get("ts") or 0) < MA_PROBE_EVERY}  # другие страны долго не храним
    st[slug] = {"ts": int(ts), "fmt": fmt, "probe_ts": s.get("probe_ts"), "sizes": s.get("sizes"), "size": size,
                "unsupported": unsupported, "names": names, "entries": out}
    write_atomic(MA_STATE, st)
    return out, ("unsupported" if unsupported else None)


def ma_json_level(params, severity):
    """Уровень из awareness_level («2; yellow; Moderate»): жёлтый 1, оранжевый 2, красный 3; зелёный 0."""
    for p in params or []:
        if isinstance(p, dict) and p.get("valueName") == "awareness_level":
            m = re.search(r"green|yellow|orange|red", str(p.get("value", "")), re.I)
            if m:
                return {"green": 0, "yellow": 1, "orange": 2, "red": 3}[m.group(0).lower()]
    return {"Minor": 1, "Moderate": 1, "Severe": 2, "Extreme": 3}.get(severity, 0)


def ma_json_parse(raw, names):
    """JSON-лента: одно предупреждение — со всеми районами и текстами на всех языках сразу (CAP-файлы не нужны)."""
    feed = json.loads(raw.decode("utf-8", "replace"))
    out = []
    warnings = feed.get("warnings") if isinstance(feed, dict) else None
    for w in warnings if isinstance(warnings, list) else []:
        al = (w or {}).get("alert") if isinstance(w, dict) else None
        if not isinstance(al, dict):
            continue
        infos = [i for i in al.get("info") or [] if isinstance(i, dict)]
        hit = next((a.get("areaDesc") for i in infos for a in i.get("area") or []
                    if isinstance(a, dict) and norm_name(a.get("areaDesc") or "") in names), None)
        if not infos or hit is None:
            continue
        i0 = next((i for i in infos if str(i.get("language") or "").lower().startswith("en")), infos[0])
        texts = []
        for i in infos[:12]:
            web = str(i.get("web") or "")
            texts.append({"tlang": clean_text(i.get("language") or "en", 10).lower(),
                          "title": clean_text(i.get("headline") or i.get("event"), 120),
                          "text": fix_caps(clean_text(str(i.get("description") or "") + " "
                                                      + str(i.get("instruction") or ""), 700)),
                          "url": clean_text(web, 200) if web.startswith("https://") else ""})
        out.append({"id": clean_text(al.get("identifier"), 160), "area": clean_text(hit, 120),
                    "event": clean_text(i0.get("event"), 60),
                    "level": ma_json_level(i0.get("parameter"), i0.get("severity")),
                    "etype": alert_type(i0.get("event"), i0.get("parameter")),
                    "onset": str(i0.get("onset") or i0.get("effective") or ""), "expires": str(i0.get("expires") or ""),
                    "status": str(al.get("status") or ""), "type": str(al.get("msgType") or ""),
                    "cap": "", "texts": texts})
    return out


def ma_pick_text(texts, lang):
    """Текст на языке виджета, иначе английский, иначе первый."""
    iso = SITE_TO_ISO.get(lang, lang)
    for want in (iso, "en"):
        t = next((x for x in texts if x.get("tlang", "").startswith(want)), None)
        if t is not None:
            return t
    return texts[0]


def ma_atom_parse(raw, names):
    """Atom-лента: одна запись на пару «предупреждение × район»; текст — в CAP-файле по ссылке записи."""
    root = ET.fromstring(safe_xml(raw))
    out = []
    for en in root:
        if xtag(en) != "entry":
            continue
        area = xtext(en, "areaDesc")
        if norm_name(area) not in names:
            continue
        cap = ""
        for ln in en:
            if xtag(ln) == "link" and ln.get("type") == "application/cap+xml":
                cap = ln.get("href") or ""
        out.append({"id": clean_text(xtext(en, "identifier"), 160), "area": clean_text(area, 120),
                    "event": clean_text(xtext(en, "event"), 60), "title": clean_text(xtext(en, "title"), 200),
                    "onset": xtext(en, "onset") or xtext(en, "effective"), "expires": xtext(en, "expires"),
                    "status": xtext(en, "status"), "type": xtext(en, "message_type"), "cap": cap})
    return out


def ma_cap_text(url, lang, now):
    """Заголовок и текст предупреждения на языке виджета (иначе английский) из CAP-файла записи.
    Кэш по адресу и языку: текст одного выпуска не меняется."""
    cache = read_old(MA_CAP_CACHE) or {}
    key = "%s|%s" % (url, lang)
    if key in cache:
        return cache[key]
    feed_url_ok(url)  # только feeds.meteoalarm.org
    root = ET.fromstring(safe_xml(fetch_raw(url, raw=True)))
    infos = [c for c in root if xtag(c) == "info"]
    iso = SITE_TO_ISO.get(lang, lang)
    info = None
    for want in (iso, "en"):
        info = next((i for i in infos if xtext(i, "language").lower().startswith(want)), None)
        if info is not None:
            break
    info = info if info is not None else (infos[0] if infos else root)
    web = xtext(info, "web")
    res = {"title": clean_text(xtext(info, "headline") or xtext(info, "event"), 120),
           "text": fix_caps(clean_text(xtext(info, "description") + " " + xtext(info, "instruction"), 700)),
           "url": clean_text(web, 200) if web.startswith("https://") else "",
           "tlang": clean_text(xtext(info, "language") or "en", 10).lower(), "ts": int(now.timestamp())}
    cache = {k: v for k, v in cache.items() if now.timestamp() - (v.get("ts") or 0) < 3 * 86400}
    cache[key] = res
    write_atomic(MA_CAP_CACHE, cache)
    return res


def meteoalarm_alerts(geo, cfg, now, active=False):
    """active — есть действующее предупреждение MeteoAlarm или прогноз опасной погоды,
    или станция сообщила туман: ленту проверять чаще."""
    slug = re.sub(r"[^a-z]+", "-", geo["country"].lower()).strip("-")
    slug = MA_SLUGS.get(slug, slug)
    names = [norm_name(n) for n in geo["names"]] + [norm_name(n) for n in cfg.get("alert_area", [])]
    names = sorted({n for n in names if n})
    entries, st = ma_entries(slug, names, now, active)
    if st:
        return [], st
    ts = now.timestamp()
    out, seen, fetched = [], set(), 0
    for e in entries:
        if e["id"] in seen or e["status"] != "Actual" or e["type"] == "Cancel":
            continue
        start, end = parse_time(e["onset"]), parse_time(e["expires"])
        if (end is not None and end < ts) or (start is not None and start > ts + 48 * 3600):
            continue
        if "level" in e:  # запись JSON-ленты: уровень и тип уже разобраны
            lvl, etype = int(e.get("level") or 0), e.get("etype") or ""
        else:
            lvl, etype = ma_level_type(e.get("title", ""), e["event"])
        if lvl < 1:
            continue
        seen.add(e["id"])
        det = {"title": e["event"], "text": "", "url": "", "tlang": "en"}
        if e.get("texts"):
            det = ma_pick_text(e["texts"], cfg["lang"])
        elif e.get("cap") and fetched < CAP_MAX_FETCH:
            try:
                det = ma_cap_text(e["cap"], cfg["lang"], now)
            except Exception as ex:  # без текста — всё равно показываем: тип, уровень и время есть в ленте
                print("meteoalarm cap error:", short_error(ex), file=sys.stderr)
            fetched += 1
        out.append({
            "id": "ma:" + e["id"][:80], "kind": "official", "source": "meteoalarm",
            "level": min(lvl, 3), "start": start, "end": end,
            "event": e["event"], "etype": etype, "tlang": det.get("tlang", "en"),
            "title": det.get("title") or e["event"], "text": det.get("text", ""),
            "url": det.get("url") or "https://meteoalarm.org",
        })
    return out, "ok"
