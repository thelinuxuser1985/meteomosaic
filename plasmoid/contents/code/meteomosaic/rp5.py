"""rp5 city page → widget data. Parsing is language-independent: CSS classes, numbers and breadcrumbs."""
import html as htmllib
import re
import urllib.error
import urllib.parse
from datetime import datetime, timedelta

from .common import HOST_RE, ParseError, city_now, num
from .config import normalize_url
from .dom import parse_html
from .langs import page_lang
from .net import fetch
from .weather import day_amounts, dir_to_deg, icon_for, is_night, translate_cols, wind_dir

SOURCE_NAME = "rp5"
OBS_MAX_AGE = 6 * 60  # minutes: older station observations are not recorded


def page_url(city, lang):
    """Page address: adds the language to a canonical https://host/NUMBER."""
    if re.fullmatch(r"https://[^/]+/\d+", city):
        return "%s/%s" % (city, lang)
    return city


def canonical_city(soup, final_url):
    """https://host/NUMBER if the page contains the number, otherwise the address as is."""
    a = soup.find("a", href=re.compile(r"/rss/\d+/"))
    m = re.search(r"/rss/(\d+)/", a["href"]) if a else None
    host = urllib.parse.urlsplit(final_url).hostname
    if m and host and HOST_RE.match(host):
        return "https://%s/%s" % (host, m.group(1))
    return final_url


def tip_raw(el):
    if el is None:
        return ""
    m = re.search(r"tooltip\(this,\s*'(.*?)'\s*,", el.get("onmouseover", ""), re.S)
    return htmllib.unescape(m.group(1)) if m else ""


def tip_bold(el):
    """Bold part of a tooltip ("Overcast") without the explanation in brackets."""
    t = tip_raw(el)
    m = re.search(r"<b>(.*?)</b>", t, re.S)
    return (m.group(1) if m else re.sub(r"<[^>]+>", " ", t)).strip()


def tip_plain(el):
    t = re.sub(r"<[^>]+>", " ", tip_raw(el))
    return re.sub(r"\s*[(（].*", "", re.sub(r"\s+", " ", t)).strip()


def tip_amount(el):
    """Hourly precipitation from a tooltip: "Light rain (1.2 mm of water per hour …)" → (1.2, "mm"); snow is given in
    centimetres. Not recognized: (None, "")."""
    t = re.sub(r"<[^>]+>", " ", tip_raw(el))
    m = re.search(r"[(（].*?(\d+(?:[.,]\d+)?)\s*(mm|cm|мм|см|ملم|مم|سم|毫米|厘米|公分)", t)
    if not m:
        return None, ""
    return float(m.group(1).replace(",", ".")), "cm" if m.group(2) in ("cm", "см", "سم", "厘米", "公分") else "mm"


def cls(el):
    return " ".join(el.get("class") or []) if el is not None else ""


def parse_precip_class(c):
    """Precipitation icon class (hf-snow-01, rain-snow-02, …) → (type, intensity)."""
    m = re.search(r"(?:hf-)?(rain-snow|snow-rain|rain|snow)-0?(\d)", c)
    if not m:
        return None, 0
    t = m.group(1)
    return ("mixed" if "-" in t else t), int(m.group(2))


def ints_in(text):
    return [int(x) for x in re.findall(r"\d+", text)]


def resolve_dates(date_cells, first_expected):
    """Dates of column groups by the numbers in their text; first_expected lists candidates for the first group."""
    out = []
    prev = None
    for c in date_cells:
        nums = ints_in(c.get_text(" ", strip=True))
        found = None
        if prev is None:
            for d in first_expected:
                if d.day in nums:
                    found = d
                    break
        else:
            for k in range(1, 15):
                d = prev + timedelta(days=k)
                if d.day in nums:
                    found = d
                    break
        if found is None and prev is not None and not nums:
            found = prev + timedelta(days=1)  # a truncated last group ("Sat") has no number
        if found is None:
            raise ParseError("can't resolve the date")
        out.append(found)
        prev = found
    return out


def parse_forecast_table(table, first_expected):
    rows = table.find_all("tr")
    date_row = next((r for r in rows if "forecastDate" in (r.get("class") or [])), None)
    time_row = next((r for r in rows if "forecastTime" in (r.get("class") or [])), None)
    if date_row is None or time_row is None:
        raise ParseError("no date/time rows in the forecast table")
    tcells = time_row.find_all("td", recursive=False)
    ncols = len(tcells)

    dcells = date_row.find_all("td", recursive=False)
    gdates = resolve_dates(dcells, first_expected)
    col_date = [None] * ncols
    pos = 0
    for dc, d in zip(dcells, gdates):
        span = int(dc.get("colspan", 1))
        for i in range(pos, min(pos + span, ncols)):
            col_date[i] = d
        pos += span

    cols = []
    for i in range(1, ncols):
        t = tcells[i].get_text(strip=True)
        m = re.fullmatch(r"(\d{1,2})(?::(\d\d))?", t)  # "01:30" in zones such as UTC+5:30
        if m and col_date[i] is not None:
            cols.append({"_i": i, "date": col_date[i], "hour": int(m.group(1)), "minute": int(m.group(2) or 0)})
    if not cols:
        raise ParseError("empty forecast table")

    seen = {"t": 0, "wv": 0, "brief": 0}
    for tr in rows:
        cells = tr.find_all("td", recursive=False)
        if len(cells) != ncols:
            continue
        data = cells[1:]
        kind = None
        if any(c.find(class_="cc_0") for c in data):
            kind = "cloud"
        elif any(c.find(class_="pr_0") for c in data):
            kind = "precip"
        elif any(c.find(class_="p_0") for c in data):
            kind = "pressure"
        elif any(c.find(class_="wv_0") for c in data):
            seen["wv"] += 1
            kind = "wind" if seen["wv"] == 1 else "gust"
        elif any(c.find(class_="t_0") for c in data):
            seen["t"] += 1
            kind = "temp" if seen["t"] == 1 else ("feels" if seen["t"] == 2 else None)
        elif any(cls(c).startswith("grayLittle") for c in data):
            kind = "dir"
        elif "brief" in (tr.get("class") or []):
            seen["brief"] += 1
            if seen["brief"] == 1:
                kind = "hum"
        if kind is None:
            continue
        for c in cols:
            cell = cells[c["_i"]]
            if kind == "cloud":
                box = cell.find(class_="cc_0")
                inner = box.find("div") if box else None
                m = re.search(r"\bc[dn](\d)\b", cls(inner))  # cd is day, cn is night, same scale
                c["cn"] = int(m.group(1)) if m else None
                c["cloud"] = tip_bold(inner)
            elif kind == "precip":
                box = cell.find(class_="pr_0")
                inner = box.find("div") if box else None
                ptype, pint = parse_precip_class(cls(inner))
                c["ptype"], c["pint"] = ptype, pint
                c["precip"] = tip_plain(box) if ptype else ""
                c["amount"], c["amount_unit"] = tip_amount(box) if ptype else (None, "")
            elif kind in ("temp", "feels"):
                el = cell.find(class_="t_0")
                c[kind] = num(el.get_text(), int) if el else None
            elif kind == "pressure":
                el = cell.find(class_="p_0")
                c["pressure"] = num(el.get_text(), int) if el else None
            elif kind in ("wind", "gust"):
                el = cell.find(class_="wv_0")
                c[kind] = num(el.get_text(), int) if el else None
            elif kind == "dir":
                c["dir"] = cell.get_text(strip=True)
            elif kind == "hum":
                c["hum"] = num(cell.get_text(), int)
    return cols


def rain_by_day(cols):
    """Date → table cells with that day's precipitation. A cell describes the hours since the previous one, so "00:00"
    is still the evening before; a cell spanning midnight belongs to the day containing most of its hours."""
    out, prev = {}, None
    for c in cols:
        t = datetime(c["date"].year, c["date"].month, c["date"].day) + timedelta(hours=c["hour"], minutes=c["minute"])
        span = min(max((t - prev).total_seconds() / 3600, 1), 6) if prev else 1
        out.setdefault((t - timedelta(hours=span / 2)).date(), []).append(c)
        prev = t
    return out


def summarize_day(day, cols, wet_cols=None):
    """Summary of a day. wet_cols: cells used for precipitation (rain_by_day), by default cols."""
    temps = [c["temp"] for c in cols if c.get("temp") is not None]
    if not temps:
        return None
    ref = min(cols, key=lambda c: abs(c["hour"] - 14))
    precips = [(c["ptype"], c["pint"], c["precip"]) for c in wet_cols or cols if c.get("ptype")]
    # the main phenomenon of the day is the strongest one
    pmain = max(precips, key=lambda p: p[1]) if precips else (None, 0, "")
    winds = [c["wind"] for c in cols if c.get("wind") is not None]
    # direction at the hour of the strongest wind, preferring hours near 14:00; "calm" only if there is no wind all day
    wref = max(cols, key=lambda c: (c.get("wind") or 0, -abs(c["hour"] - 14)))
    gusts = [c["gust"] for c in cols if c.get("gust") is not None]
    press = [c["pressure"] for c in cols if c.get("pressure") is not None]
    hums = [c["hum"] for c in cols if c.get("hum") is not None]
    return {
        "date": day.isoformat(),
        "tmax": max(temps), "tmin": min(temps),
        "icon": icon_for(ref.get("cn"), pmain[0], pmain[1], False),
        "cloud": ref.get("cloud", ""),
        "precip": pmain[2],
        "ptype": pmain[0], "pint": pmain[1],
        "wind_max": max(winds) if winds else None,
        "gust_max": max(gusts) if gusts else None,
        "wind_dir": wref.get("dir", ""),
        "pressure": round(sum(press) / len(press)) if press else None,
        "humidity": round(sum(hums) / len(hums)) if hums else None,
    }


def parse_current(soup, hourly):
    arch = soup.find(id="archiveString")
    if arch is None:
        raise ParseError("no current-weather block")
    t = arch.find(id="ArchTemp")
    el = t.find(class_="t_0") if t else None
    temp = num(el.get_text(), int) if el else None
    if temp is None:
        raise ParseError("no current temperature")
    feels_el = arch.select_one(".ArchiveTempFeeling .TempStr .t_0")
    link = arch.find("a", class_="ArchiveStrLink")
    text = re.sub(r"\s+", " ", link.get_text(" ", strip=True)) if link else ""
    st = link.find(class_="t_0") if link else None
    wv = link.find(class_="wv_0") if link else None
    hm = re.search(r"[(（]\s*(\d{1,3})\s*[%٪]", text)

    first = hourly[0] if hourly else {}
    night = is_night(first["hour"]) if first else False
    return {
        "temp": temp,
        "feels": num(feels_el.get_text(), int) if feels_el else None,
        "station_temp": num(st.get_text()) if st else None,
        "humidity": int(hm.group(1)) if hm else first.get("hum"),
        "wind": num(wv.get_text(), int) if wv else first.get("wind"),
        "gust": first.get("gust"),
        "wind_dir": first.get("dir", ""),
        "pressure": first.get("pressure"),
        "description": first.get("cloud", ""),
        "phenomena": first.get("precip", ""),
        "icon": icon_for(first.get("cn"), first.get("ptype"), first.get("pint", 0), night),
    }


def crumbs(soup):
    """Breadcrumb links: world, country, region, …, city."""
    arrow = soup.find("img", src=re.compile("iconArrow"))
    links = [a.get_text(strip=True) for a in arrow.parent.find_all("a")] if arrow else []
    return [x for x in links if x]


def parse_place(soup):
    """City and region from the breadcrumbs (the last link is the city); falls back to h1."""
    links = crumbs(soup)
    if links:
        # Moldovan pages give two names ("Chisinau / Chișinău"): take the first
        return links[-1].split(" / ")[0], (links[-2] if len(links) > 1 else "")
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True), ""
    raise ParseError("can't find the city name")


def parse_coords(html_text):
    """Forecast coordinates from the show_map(latitude, longitude, zoom) call, or (None, None)."""
    m = re.search(r"show_map\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,", html_text)
    if not m:
        return None, None
    lat, lon = float(m.group(1)), float(m.group(2))
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else (None, None)


def parse_utc_offset(html_text):
    """The city's UTC offset in seconds from the page's clock script (gmtAdd, milliseconds), or None."""
    m = re.search(r"\bgmtAdd\s*=\s*(-?\d+)\s*;", html_text)
    off = int(m.group(1)) // 1000 if m else None
    return off if off is not None and abs(off) <= 14 * 3600 and off % 900 == 0 else None


# The observation time is only relative and in the page language: "42 minutes ago", "Vor 1 Stunde", "1小时前". Contains the
# words for minute and hour; unrecognized observations are not recorded.
_MIN_WORDS = ("мин", "хвил", "хвіл", "minut", "minute", "minuto", "dakika", "分钟", "دقيق")
_HOUR_WORDS = ("час", "годин", "гадзін", "hour", "stunde", "heure", "hora", "oră", "ora", "saat", "小时", "ساع")


def _link_prefix(soup):
    """Text of the station link up to the temperature: "1 hour ago at the weather station it was"."""
    link = soup.select_one("#archiveString a.ArchiveStrLink")
    if link is None:
        return None
    parts = []
    for node in link.children:
        if getattr(node, "name", None) == "span":
            break
        parts.append(node.get_text(" ") if hasattr(node, "get_text") else str(node))
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def parse_obs_age(soup):
    """Age of the station observation in minutes; None if not recognized."""
    text = _link_prefix(soup)
    if not text:
        return None
    low = text.lower()
    m = re.match(r"\s*(?:\S+\s+){0,3}?(\d{1,3})\s*(\S+)", low)
    if m:
        n, word = int(m.group(1)), m.group(2)
        if any(word.startswith(w) or w in word for w in _MIN_WORDS):
            age = n
        elif any(word.startswith(w) or w in word for w in _HOUR_WORDS):
            age = n * 60
        else:
            return None
    else:
        head = " ".join(low.split()[:3])  # Arabic without a number: "an hour ago", "two hours ago", "a minute ago"
        if "ساعتين" in head:
            age = 120
        elif "ساعة" in head:
            age = 60
        elif "دقيقتين" in head:
            age = 2
        elif "دقيقة" in head:
            age = 1
        else:
            return None
    return age if 0 <= age <= OBS_MAX_AGE else None


def obs_text(soup):
    """Weather description at the station in the page language; used to detect precipitation."""
    link = soup.select_one("#archiveString a.ArchiveStrLink")
    if link is None:
        return ""
    return re.sub(r"\s+", " ", link.get_text(" ", strip=True))[:600]


# Fog reported by the station: the rp5 description is a forecast and does not mention it.
FOG_WORDS = re.compile(r"туман|\bfog|nebel|niebla|brouillard|nevoeiro|cea[țţ]|\bsis\b|\bsisli|ضباب|雾", re.I)
FOG_VIS = re.compile(r"(\d+(?:[.,]\d+)?)\s*(км|km|公里|千米|كم|كيلو|м|m|米)(?![\w²/])")
FOG_MAX_AGE = 200  # minutes: SYNOP stations report every 3 h


def station_fog(text, age, now):
    """{ts, vis (km)} if the station reports fog and visibility below 1 km, otherwise None. Mist, distant fog and
    cleared fog are excluded by visibility; blowing snow and snowfall by requiring the word for fog after the wind
    part (before it, an obscured sky is always described as "not visible due to fog or other phenomena")."""
    if not text or age is None:
        return None
    m = None
    for m in WIND_TAIL.finditer(text):
        pass
    if m is None:  # no wind in the text (calm): phenomena start with the sentence after the humidity
        m = re.search(r"[(（]\s*[%٪]?\s*\d{1,3}\s*[%٪]?\s*[)）][^.]*\.", text)
    tail = text[m.end():] if m else ""
    if not FOG_WORDS.search(tail):
        return None
    vis = [float(v.replace(",", ".")) / (1000 if u in ("м", "m", "米") else 1) for v, u in FOG_VIS.findall(tail)]
    ts = obs_time(now, age).timestamp()
    if not vis or max(vis) >= 1 or now.timestamp() - ts > FOG_MAX_AGE * 60:
        return None
    return {"ts": int(ts), "vis": max(vis)}


def archive_url(soup):
    """Link to the station archive in the page language, https and percent-encoded."""
    link = soup.select_one("#archiveString a.ArchiveStrLink")
    u = urllib.parse.urlsplit(link.get("href") or "") if link else None
    if u is None or not HOST_RE.match(u.hostname or ""):
        return None
    return "https://%s%s" % (u.hostname, urllib.parse.quote(urllib.parse.unquote(u.path), safe="/(),'"))


def obs_time(now, age_min):
    """Observation time: "N minutes ago" is rounded to half an hour (METAR terms :00/:30), "N hours ago" to an hour,
    because rp5 itself rounds to the nearest hour."""
    t = now - timedelta(minutes=age_min)
    if age_min % 60 or age_min < 60:
        return _round_half_hour(t)
    base = t.replace(minute=0, second=0, microsecond=0)
    return base + timedelta(hours=1) if t.minute >= 30 else base


def _round_half_hour(t):
    base = t.replace(minute=0, second=0, microsecond=0)
    return base + timedelta(minutes=30 * round(t.minute / 30))
WIND_TAIL = re.compile(r"\(\s*\d[^()]*\)")  # last group of wind units: "(3 Bft)" / "(3蒲福风级)"


def build(html_text, now, city, lang, final_url, soup=None):
    soup = soup or parse_html(html_text)
    t13 = soup.find(id="forecastTable_1_3")
    t6 = soup.find(id="forecastTable")
    if t13 is None or t6 is None:
        raise ParseError("forecast tables not found (blocked, wrong page or the site markup changed)")
    offset = parse_utc_offset(html_text)
    city_clock = city_now(now, {"utc_offset": offset})
    sys_today = city_clock.date()
    first_expected = [sys_today + timedelta(days=d) for d in (0, -1, 1, -2, 2)]
    hourly_cols = parse_forecast_table(t13, first_expected)
    today = hourly_cols[0]["date"]
    # the table starts near the city's current hour; an offset that contradicts it is not used
    start = datetime(today.year, today.month, today.day) + timedelta(
        hours=hourly_cols[0]["hour"], minutes=hourly_cols[0]["minute"])
    if abs(start - city_clock.replace(tzinfo=None)) > timedelta(hours=4):
        offset = None
    six_cols = parse_forecast_table(t6, [today + timedelta(days=k) for k in (1, 0, 2)])
    page = page_lang(lang)
    if page != lang:
        translate_cols(hourly_cols, lang)
        translate_cols(six_cols, lang)

    hourly = hourly_cols  # the table starts with the city's current hour
    current = parse_current(soup, hourly)
    current["wind_deg"] = dir_to_deg(current.get("wind_dir"), page)
    place, region = parse_place(soup)
    coords = parse_coords(html_text)

    # daily precipitation from the hourly table: in the 6-hour table the "20-02" cell would belong entirely to the next
    # day
    wet = rain_by_day(hourly_cols)
    by_day = {}
    for c in six_cols:
        by_day.setdefault(c["date"], []).append(c)
    days = []
    today_cols = [c for c in hourly_cols if c["date"] == today]
    s = summarize_day(today, today_cols, wet.get(today))
    if s:
        days.append(s)
    for d in sorted(by_day):
        if d <= today:
            continue
        s = summarize_day(d, by_day[d], wet.get(d))
        if s:
            days.append(s)
    sums = day_amounts(hourly_cols)  # today: remaining hours only, since the table starts now
    for x in days:
        x["wind_deg"] = dir_to_deg(x.get("wind_dir"), page)
        x["amounts"] = sums.get(x["date"], {})
    if len(days) < 3:
        raise ParseError("too few forecast days: %d" % len(days))

    strip = []
    for c in hourly[:24]:
        if c.get("temp") is None:
            continue
        strip.append({
            "date": c["date"].isoformat(), "hour": c["hour"], "minute": c["minute"], "temp": c["temp"],
            "icon": icon_for(c.get("cn"), c.get("ptype"), c.get("pint", 0), is_night(c["hour"])),
            "precip": c.get("precip", ""), "amount": c.get("amount"), "amount_unit": c.get("amount_unit", ""),
            "wind": c.get("wind"),
            "wind_dir": c.get("dir", ""), "wind_deg": dir_to_deg(c.get("dir"), page),
        })

    if page != lang:
        for x in [current] + days + strip:
            if x["wind_deg"] is not None:
                x["wind_dir"] = wind_dir(x["wind_deg"], lang)

    verify = {
        # all points of the hourly/3-hourly table (it covers a week) and daily summaries
        "points": [{"d": c["date"].isoformat(), "h": c["hour"], "m": c["minute"], "temp": c.get("temp"),
                    "pt": c.get("ptype"), "pi": c.get("pint", 0)}
                   for c in hourly_cols if c.get("temp") is not None],
        "days": [{"d": x["date"], "tmax": x["tmax"], "tmin": x["tmin"], "pt": x["ptype"], "pi": x["pint"]}
                 for x in days],
        "obs_age": parse_obs_age(soup),
        "obs_text": obs_text(soup),
        "archive_url": archive_url(soup),
    }
    current["fog"] = station_fog(verify["obs_text"], verify["obs_age"], now)

    return {
        "_verify": verify,  # for the accuracy history; not written to data.json
        "ok": True, "stale": False, "error": "",
        "place": place, "region": region, "country": (crumbs(soup) + ["", ""])[1],
        "city": city, "lang": lang,
        "source": SOURCE_NAME, "source_url": final_url,
        "updated": now.isoformat(timespec="seconds"),
        "updated_ts": int(now.timestamp()),
        "city_date": today.isoformat(), "utc_offset": offset,
        "lat": coords[0], "lon": coords[1],
        "current": current,
        "days": days,
        "hourly": strip,
    }


def _load_direct(url, city, page):
    """Loads the page by its full address from the last answer, which saves the redirect from the numeric address.
    None if the address is no longer valid (404, another city or language)."""
    try:
        text, final = fetch(url, page)
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return None
        raise
    soup = parse_html(text)
    if canonical_city(soup, final) == city and (soup.find("html") or {}).get("lang") == page:
        return text, final, soup
    return None


def load_and_build(city_input, lang, now, direct=None):
    """Loads the page and builds the data. Returns (data, canonical city address).
    direct: full page address for the same city and language, if known."""
    city, page = normalize_url(city_input), page_lang(lang)
    got = _load_direct(direct, city, page) if direct else None
    if got:
        text, final, soup = got
        return build(text, now, city, lang, final, soup), city
    text, final = fetch(page_url(city, page), page)
    soup = parse_html(text)
    canon = canonical_city(soup, final)
    # a name-based address ("Weather_in_…") determines the language itself: request the page again by number in the
    # right language
    got_lang = (soup.find("html") or {}).get("lang") or ""
    if canon != city and got_lang != page and re.fullmatch(r"https://[^/]+/\d+", canon):
        text, final = fetch(page_url(canon, page), page)
        soup = None
    return build(text, now, canon, lang, final, soup), canon
