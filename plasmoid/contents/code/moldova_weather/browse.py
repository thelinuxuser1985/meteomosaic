"""Обзор списков rp5: мир → страна → регион → пункт."""
import fcntl
import hashlib
import os
import re
import time
import urllib.parse

from .common import CACHE_DIR, HOST_RE, read_old, write_atomic
from .countries import COUNTRY_PATHS
from .dom import parse_html
from .net import fetch

# обзор мира: адрес страницы «Погода в мире» на каждом языке (из переключателя языков сайта)
BROWSE_HOST = "rp5.ru"
WORLD_PARTIAL = {"ro", "be", "ar"}  # на этих языках сайт показывает лишь часть стран (48–164 из 243): берём английский список
WORLD_SLUGS = {
    "ru": "Погода_в_мире", "ua": "Погода_в_світі", "tr": "Dünya'da_Hava_Durumu",
    "de": "Weltwetter_", "en": "Weather_in_the_world", "es": "El_Tiempo_en_el_mundo",
    "fr": "Météo_Monde", "pt": "Tempo_no_mundo", "ro": "Vremea_în_lume",
    "be": "Надвор'е_ў_свеце", "ar": "الطقس_العالمي", "cn": "世界天气_",
}
RU_NODE_RE = re.compile(r'<span class="Ajax-PointID" id="?(\d+)"?>(?:(?!Ajax-PointID).)*?<div class="RuLinks">(.*?)</div>', re.S)
BROWSE_DIR = os.path.join(CACHE_DIR, "browse")
BROWSE_TTL_WORLD = 30 * 86400   # список стран почти не меняется
BROWSE_TTL = 7 * 86400
BROWSE_PAUSE = 1.5              # секунд между запросами обзора


def browse_path(arg, lang):
    """Аргумент --browse (пусто/world или путь страницы) -> путь на сайте, начиная с «/»."""
    t = (arg or "").strip()
    if t in ("", "world"):
        return "/" + WORLD_SLUGS[lang]
    if "://" in t:
        u = urllib.parse.urlsplit(t)
        if not HOST_RE.match(u.hostname or ""):
            raise ValueError("not an rp5 page")
        t = u.path
    t = urllib.parse.unquote(t)
    if not t.startswith("/"):
        t = "/" + t
    if ".." in t or "?" in t or "#" in t or t.startswith(("/docs", "/rss", "/api")) or len(t) > 300:
        raise ValueError("bad path")
    return t


def site_url(path):
    return "https://%s%s" % (BROWSE_HOST, urllib.parse.quote(path, safe="/:@,-_.~()"))


def link_path(href, base_path):
    """Относительная или абсолютная ссылка со страницы -> читаемый путь («/…») на нашем сайте."""
    u = urllib.parse.urlsplit(urllib.parse.urljoin(site_url(base_path), href))
    if not HOST_RE.match(u.hostname or ""):
        return None
    return urllib.parse.unquote(u.path)


def parse_world(soup, path):
    items = []
    for d in soup.find_all("div", class_="country_map_links"):
        b = d.find("b")
        a = b.find("a", href=True) if b else None
        if not a:
            continue
        cap = [x for x in d.find_all("a", href=True) if x.parent is d and not x.find("span")]
        items.append({"name": a.get_text(strip=True), "hint": cap[0].get_text(strip=True) if cap else "",
                      "path": link_path(a["href"], path), "city": None, "places": []})
    return items


def point_id(el):
    p = el.find(class_="Ajax-PointID") if el else None
    return p["id"] if p is not None and p.get("id", "").isdigit() else None


def parse_level(soup, path, text):
    """Страница страны/региона/района: узлы с номером пункта, ссылкой на следующий уровень и ближайшими пунктами."""
    items = []
    # Молдова, США, районы: заголовок h3, затем блок ближайших пунктов
    for h in soup.select(".countryMap-cell h3"):
        a = h.find("a", class_="href20") or h.find("a", href=True)
        if a is None or not a.get_text(strip=True):
            continue
        pid = point_id(h)
        nxt = h.find_next_sibling()
        tail = nxt if nxt is not None and nxt.name == "div" and "popular_links" in " ".join(nxt.get("class") or []) else None
        down, places = None, []
        if tail is not None:
            for x in tail.find_all("a", href=True):
                if x.find(class_="ToWeather") or "href12" in (x.get("class") or []):
                    down = down or link_path(x["href"], path)
                else:
                    pth = link_path(x["href"], path)
                    if pth:
                        places.append({"name": x.get_text(strip=True), "city": site_url(pth)})
        items.append({"name": a.get_text(strip=True), "hint": "", "path": down or link_path(a["href"], path),
                      "city": "https://%s/%s" % (BROWSE_HOST, pid) if pid else None, "places": places})
    # Россия: «регион, столица >>>» в div.RuLinks. Разметка кривая (</b> внутри div, номер без кавычек),
    # поэтому режем сырой текст регулярным выражением, а не доверяем дереву парсера
    for m in RU_NODE_RE.finditer(text):
        pid, frag = m.group(1), parse_html(m.group(2))
        links = frag.find_all("a", href=True)
        arrow = next((x for x in links if x.find(class_="ToWeather")), None)
        plain = [x for x in links if x is not arrow]
        down = link_path(arrow["href"], path) if arrow is not None else None
        first = plain[0] if plain else None
        if first is not None and down is not None and link_path(first["href"], path) == down:
            name, rest = first.get_text(strip=True), plain[1:]      # первая ссылка и есть регион
        elif arrow is not None and arrow.get("title"):
            name, rest = arrow["title"].strip(), plain               # первая ссылка — город региона
        elif first is not None:
            name, rest = first.get_text(strip=True), plain[1:]
        else:
            continue
        items.append({"name": name, "hint": rest[0].get_text(strip=True) if rest else "",
                      "path": down or (link_path(first["href"], path) if first else None),
                      "city": "https://%s/%s" % (BROWSE_HOST, pid), "places": []})
    return items


def browse_fetch(path, lang):
    """Один запрос обзора за раз и пауза между запросами к сайту."""
    os.makedirs(BROWSE_DIR, exist_ok=True)
    with open(os.path.join(BROWSE_DIR, ".lock"), "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        stamp = os.path.join(BROWSE_DIR, ".last")
        try:
            wait = BROWSE_PAUSE - (time.time() - os.path.getmtime(stamp))
        except OSError:
            wait = 0
        if wait > 0:
            time.sleep(wait)
        try:
            return fetch(site_url(path), lang)
        finally:
            with open(stamp, "w"):
                pass
# --- COUNTRY_PATHS end ---
LANG_MENU_RE = re.compile(r'top\.location\.href="\\?(/[^"]+)">\s*<div class="langMenu-li"><div class="(\w+) imgflag">')


def home_country(code, lang):
    """Страна пользователя (код ISO из системной локали) → адрес страницы страны на языке обзора.
    Английский адрес берётся из таблицы, адрес на другом языке — из меню языков английской страницы (кэш 30 дней).
    Наружу уходит только обычный запрос страницы страны на rp5."""
    code = (code or "").strip().upper()
    slug = COUNTRY_PATHS.get(code)
    if not slug:
        return {"ok": False, "error": "unknown country"}
    en_path = "/" + slug
    if lang == "en" or lang in WORLD_PARTIAL:  # для этих языков список стран — английский (см. browse)
        return {"ok": True, "path": en_path}
    cache = os.path.join(BROWSE_DIR, "home_%s_%s.json" % (lang, code))
    old = read_old(cache)
    if old and old.get("path") and time.time() - old.get("ts", 0) < BROWSE_TTL_WORLD:
        return {"ok": True, "path": old["path"], "cached": True}
    text, _ = browse_fetch(en_path, "en")
    found = {lg: urllib.parse.unquote(pth.replace("\\/", "/")) for pth, lg in LANG_MENU_RE.findall(text)}
    path = found.get(lang)
    if not path:
        return {"ok": True, "path": en_path}
    path = browse_path(path, lang)  # те же проверки адреса, что и для обзора
    write_atomic(cache, {"ts": int(time.time()), "path": path})
    return {"ok": True, "path": path}


def browse(arg, lang, now):
    """Список узлов одного уровня обзора с кэшем на диске. Возвращает словарь для JSON."""
    if not (arg or "").strip() or arg == "world":
        lang = "en" if lang in WORLD_PARTIAL else lang
    path = browse_path(arg, lang)
    world = path == "/" + WORLD_SLUGS[lang]
    key = hashlib.sha1(("%s|%s" % (lang, path)).encode("utf-8")).hexdigest()[:20]
    os.makedirs(BROWSE_DIR, exist_ok=True)
    cache = os.path.join(BROWSE_DIR, key + ".json")
    old = read_old(cache)
    ttl = BROWSE_TTL_WORLD if world else BROWSE_TTL
    if old and old.get("items") is not None and time.time() - old.get("ts", 0) < ttl:
        return {"ok": True, "path": path, "title": old.get("title", ""), "items": old["items"], "cached": True}
    text, final = browse_fetch(path, lang)
    soup = parse_html(text)
    fu = urllib.parse.urlsplit(final)
    if not HOST_RE.match(fu.hostname or ""):
        raise ValueError("unexpected redirect")
    title = soup.find("title")
    title = title.get_text(strip=True) if title else ""
    items = parse_world(soup, path) if world else parse_level(soup, path, text)
    if not items and not world and not soup.find(class_="countryMap-cell"):
        # конечная страница (сам пункт) или чужая разметка
        items = []
    write_atomic(cache, {"ts": int(time.time()), "title": title, "items": items})
    return {"ok": True, "path": path, "title": title, "items": items, "cached": False}
