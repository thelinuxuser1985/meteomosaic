#!/usr/bin/env python3
"""Загружает страницу города на rp5 (rp5.md, rp5.ru и т. п.), разбирает её и пишет JSON
для плазмоида Truecast.

Разбор не зависит от языка страницы: строки таблиц находятся по CSS-классам, даты по числам,
название города по «хлебным крошкам». Тексты (облачность, осадки) показываются так, как их
отдаёт сайт на выбранном языке. Значения хранятся в метрических единицах (°C, м/с, мм рт. ст.),
пересчёт в другие единицы делает виджет.

Один запрос к сайту за запуск. Если запрос или разбор не удался, прежний data.json остаётся
(с пометкой stale/error), поэтому виджет показывает последние сохранённые данные.

Настройки (город и язык) лежат в ~/.config/truecast/config.json.

Использование:
  truecast                        обновить данные (не чаще раза в 10 минут)
  truecast --city ССЫЛКА|НОМЕР    проверить страницу, запомнить город, обновить данные
  truecast --check ССЫЛКА|НОМЕР   только проверить страницу, вывести JSON, ничего не менять
  truecast --lang ru_RU           сменить язык данных (код локали или код языка) и обновить
  truecast --check-lang ФАЙЛ      проверить файл перевода (см. translations/README.md)
  truecast --verify-report       точность прогноза за 30 дней (rp5 и модели) по замерам станции
  truecast --auto-location 1|0   определять город по IP (для поездок; запрос к free.freeipapi.com)
  truecast --verify 1|0          вести историю точности прогноза (по умолчанию вкл.)
  truecast --verify-models 1|0   снимки прогнозов моделей Open-Meteo для проверки точности (уходят координаты города)
  --html ФАЙЛ  разобрать локальный файл (отладка);  --force  не ждать 10 минут;  --out ФАЙЛ
"""
import argparse
import errno
import fcntl
import gzip
import hashlib
import io
import ipaddress
import math
import html as htmllib
import json
import os
import re
import socket
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

# Города по умолчанию нет: пока пользователь его не выбрал, скрипт ничего не скачивает.
DEFAULT_LANG = "en"
SOURCE_NAME = "rp5"
MIN_INTERVAL = 600  # секунд между сетевыми запросами
ALERTS_DEADLINE = 40  # секунд на всю фазу предупреждений (служба убивается через 150 с)
NET_WAIT = 90  # секунд ждать появления сети (после сна Wi-Fi поднимается не сразу)
NET_WAIT_STEP = 5  # секунд между попытками, пока сети нет
ERROR_BACKOFF_MAX = 3600  # после сбоя пауза растёт 10 мин → 20 → 40 → 60 мин
MAX_DOWNLOAD = 4 * 1024 * 1024    # предел ответа сайта (обычно ~30 КБ сжатого)
MAX_HTML = 16 * 1024 * 1024       # предел после распаковки
USER_AGENT = "truecast/1.0 (KDE Plasma widget)"  # честное имя клиента; версия — как в plasmoid/metadata.json
CACHE_DIR = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "truecast")
OUT_PATH = os.path.join(CACHE_DIR, "data.json")
CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "truecast")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
OLD_CITY_PATH = os.path.join(CONFIG_DIR, "city.txt")
# проверка точности прогноза: история не в кэше, чтобы переживала очистку ~/.cache
VERIFY_DIR = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"),
                          "truecast", "verify")
SLEEP_GAP = 60  # с: сон длиннее этого посреди запроса — время запуска больше не годится
# переводы: файлы из пакета виджета и пользовательские (~/.local/share/truecast/lang/<код>.json)
DATA_HOME = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
USER_LANG_DIR = os.path.join(DATA_HOME, "truecast", "lang")
LANG_PKG = os.path.join("plasma", "plasmoids", "org.iura.truecast", "contents", "lang")
LANG_MAX_BYTES = 256 * 1024
LANG_MAX_STR = 1000
VERIFY_KEEP_DAYS = 90  # записи старше — удаляются
OBS_SAME = 2 * 3600  # с: одинаковые замеры ближе этого — один и тот же
VERIFY_LEAD = (12, 60)  # часов вперёд: какие точки прогноза запоминать (для сравнений +24 и +48 ч)
OBS_MAX_AGE = 6 * 60  # минут: замер станции старше — не записываем
# Точный список доменов rp5 (проверены 2026-12-06; rp5.co.za указан на страницах сайта, но не отвечал).
RP5_DOMAINS = ("rp5.ru", "rp5.md", "rp5.ua", "rp5.by", "rp5.kz", "rp5.lv", "rp5.am", "rp5.in", "rp5.co.za")
HOST_RE = re.compile(r"^(www\.)?(%s)$" % "|".join(re.escape(d) for d in RP5_DOMAINS))

# языки сайта (суффикс в адресе /НОМЕР/код); языки самого виджета — файлы переводов, см. ui_lang() и page_lang()
SITE_LANGS = {"ru", "ua", "be", "ro", "en", "de", "es", "fr", "pt", "tr", "ar", "cn"}
LOCALE_TO_SITE = {"uk": "ua", "zh": "cn"}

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


class ParseError(Exception):
    pass


# ---------- разбор HTML ----------
# Только стандартная библиотека Python: сторонний пакет мог пропасть из системы, и виджет переставал обновляться.
# Методы названы и ведут себя как в BeautifulSoup (нужная нам часть), кривая разметка чинится примерно как в libxml2.

VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())
SKIP_TEXT = frozenset(("script", "style", "template"))  # их содержимое — не текст страницы
_P_ENDS = "address blockquote center div dl fieldset form h1 h2 h3 h4 h5 h6 hr ol p pre table ul".split()
# открывающий тег -> какие незакрытые теги он закрывает (если они на вершине)
AUTO_CLOSE = {t: frozenset(("p",)) for t in _P_ENDS}
AUTO_CLOSE.update({
    "a": frozenset(("a",)), "li": frozenset(("li", "p")), "option": frozenset(("option",)),
    "dt": frozenset(("dt", "dd", "p")), "dd": frozenset(("dt", "dd", "p")),
    "td": frozenset(("td", "th", "p")), "th": frozenset(("td", "th", "p")), "tr": frozenset(("td", "th", "tr", "p")),
    "body": frozenset(("head",)),
})
for _t in ("thead", "tbody", "tfoot"):
    AUTO_CLOSE[_t] = frozenset(("td", "th", "tr", "thead", "tbody", "tfoot", "p"))
# закрывающий тег не может закрыть тег «важнее» себя: лишний </b> внутри div не закрывает div
TAG_RANK = {"p": 10, "div": 150, "td": 160, "th": 160, "tr": 170, "thead": 180, "tbody": 180, "tfoot": 180,
            "table": 190, "head": 200, "body": 200, "html": 220}
MAX_DEPTH = 500  # вложенность больше бывает только в испорченной странице


class Node:
    """Тег страницы: name, attrs, parent, children (теги и строки)."""
    __slots__ = ("name", "attrs", "parent", "children")

    def __init__(self, name, attrs, parent):
        self.name, self.attrs, self.parent, self.children = name, attrs, parent, []

    def get(self, key, default=None):
        return self.attrs.get(key, default)

    def __getitem__(self, key):
        return self.attrs[key]

    def _walk(self):
        """Все вложенные теги и строки по порядку."""
        stack = [iter(self.children)]
        while stack:
            for x in stack[-1]:
                yield x
                if isinstance(x, Node):
                    stack.append(iter(x.children))
                    break
            else:
                stack.pop()

    def _is(self, name, attrs):
        if name and self.name != name:
            return False
        for k, want in attrs.items():
            have = self.attrs.get(k)
            if have is None:
                return False
            if want is True:
                continue
            if k == "class":
                if want not in have:
                    return False
            elif not (have == want if isinstance(want, str) else want.search(have)):
                return False
        return True

    def _iter(self, name, recursive, class_, attrs):
        if class_:
            attrs["class"] = class_
        for x in self._walk() if recursive else self.children:
            if isinstance(x, Node) and x._is(name, attrs):
                yield x

    def find_all(self, name=None, recursive=True, class_=None, **attrs):
        """Значение атрибута: строка, регулярное выражение или True (атрибут есть); class_ — один из классов."""
        return list(self._iter(name, recursive, class_, attrs))

    def find(self, name=None, recursive=True, class_=None, **attrs):
        return next(self._iter(name, recursive, class_, attrs), None)

    def find_parent(self, name):
        p = self.parent
        while p is not None and p.name != name:
            p = p.parent
        return p

    def find_next_sibling(self):
        sib = self.parent.children if self.parent else []
        i = next((i for i, x in enumerate(sib) if x is self), len(sib))
        return next((x for x in sib[i + 1:] if isinstance(x, Node)), None)

    def select(self, css):
        """Простые селекторы: тег, #id, .класс, вложенность пробелом и «>»."""
        steps, child = [], False
        for part in css.split():
            if part == ">":
                child = True
                continue
            m = re.fullmatch(r"([a-z]\w*)?(?:#([\w-]+))?(?:\.([\w-]+))?", part)
            attrs = {k: v for k, v in (("id", m[2]), ("class", m[3])) if v}
            steps.append((child, m[1], attrs))
            child = False

        def fits(node, i):
            ch, name, attrs = steps[i]
            if not node._is(name, attrs):
                return False
            if i == 0:
                return True
            p = node.parent
            while p is not None:
                if fits(p, i - 1):
                    return True
                if ch:
                    return False
                p = p.parent
            return False

        return [x for x in self._walk() if isinstance(x, Node) and fits(x, len(steps) - 1)]

    def select_one(self, css):
        return next(iter(self.select(css)), None)

    def get_text(self, sep="", strip=False):
        parts = (x for x in self._walk() if isinstance(x, str))
        return sep.join([y for y in (x.strip() for x in parts) if y] if strip else parts)


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("", {}, None)
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        stack = self.stack
        closes = AUTO_CLOSE.get(tag)
        while closes and stack[-1].name in closes:
            stack.pop()
        d = {}
        for k, v in attrs:
            d.setdefault(k, v or "")
        if "class" in d:
            d["class"] = d["class"].split()
        node = Node(tag, d, stack[-1])
        stack[-1].children.append(node)
        if tag not in VOID_TAGS and len(stack) < MAX_DEPTH:
            stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack[-1].name == tag and tag not in VOID_TAGS:
            self.stack.pop()

    def handle_endtag(self, tag):
        rank = TAG_RANK.get(tag, 100)
        for i in range(len(self.stack) - 1, 0, -1):
            name = self.stack[i].name
            if name == tag:
                del self.stack[i:]
                return
            if TAG_RANK.get(name, 100) > rank:
                return

    def handle_data(self, data):
        top = self.stack[-1]
        if top.name in SKIP_TEXT:
            return
        if top.children and isinstance(top.children[-1], str):
            top.children[-1] += data
        else:
            top.children.append(data)


def parse_html(text):
    """Страница -> корневой Node."""
    b = _TreeBuilder()
    b.feed(text)
    b.close()
    return b.root


# ---------- язык ----------

def norm_lang(code):
    """Код локали (ru_RU, uk_UA.UTF-8, zh-CN, pl) или код языка -> код языка виджета ("" — не похоже на код)."""
    c = re.split(r"[_.@-]", (code or "").strip().lower())[0]
    return LOCALE_TO_SITE.get(c, c) if re.fullmatch(r"[a-z]{2,3}", c) else ""


def package_lang_dir():
    """Папка переводов установленного виджета (или папки проекта, если скрипт запущен из неё)."""
    dev = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plasmoid", "contents", "lang")
    shared = (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":")
    for d in [dev] + [os.path.join(x, LANG_PKG) for x in [DATA_HOME] + shared if x]:
        if os.path.isdir(d):
            return d
    return ""


def lang_files(folder):
    """Код языка → файл перевода в папке (по имени: pl.json, uk.json)."""
    try:
        names = sorted(os.listdir(folder))[:100] if folder else []
    except OSError:
        return {}
    out = {}
    for n in names:
        stem, ext = os.path.splitext(n)
        if ext == ".json" and norm_lang(stem) == LOCALE_TO_SITE.get(stem, stem):
            out[norm_lang(stem)] = os.path.join(folder, n)
    return out


def read_lang(path, ref=None, notes=None):
    """Файл перевода → словарь только из известных полей. Файл могли скачать из интернета, поэтому берём лишь
    простой текст: разметка, чужие ключи и строки с потерянными {подстановками} отбрасываются (notes — почему)."""
    notes = [] if notes is None else notes
    with open(path, "rb") as f:
        raw = f.read(LANG_MAX_BYTES + 1)
    if len(raw) > LANG_MAX_BYTES:
        raise ValueError("the file is too large")
    d = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(d, dict):
        raise ValueError("the file must contain a JSON object")

    def text(where, v, limit=LANG_MAX_STR):
        if not isinstance(v, str) or not v.strip():
            notes.append("%s: empty or not a text" % where)
        elif len(v) > limit:
            notes.append("%s: too long" % where)
        elif "<" in v or any(unicodedata.category(c) == "Cc" for c in v):
            notes.append("%s: markup, line breaks and control characters are not allowed" % where)
        else:
            return v
        return None

    def table(key):
        src, known, res = d.get(key), (ref or {}).get(key) or None, {}  # нет эталона — не сверяем
        if not isinstance(src, dict):
            if src is not None:
                notes.append("%s: must be an object" % key)
            return res
        for k, v in src.items():
            where = "%s.%s" % (key, str(k)[:40])
            if known is not None and k not in known:
                notes.append("%s: unknown key" % where)
                continue
            v = text(where, v)
            if v is None:
                continue
            if known is not None and sorted(re.findall(r"\{\w+\}", v)) != sorted(re.findall(r"\{\w+\}", known[k])):
                notes.append("%s: placeholders differ from English: %s" % (
                    where, " ".join(re.findall(r"\{\w+\}", known[k])) or "none expected"))
                continue
            res[k] = v
        return res

    def row(key, sizes):
        v = d.get(key)
        if v is None or v == []:
            return None
        if isinstance(v, list) and len(v) in sizes and all(text(key, x, 60) for x in v):
            return v
        notes.append("%s: expected %s texts" % (key, "/".join(map(str, sizes))))
        return None

    out = {"strings": table("strings"), "weather": table("weather")}
    for key, val in (("wind_dirs", row("wind_dirs", (8,))), ("beaufort", row("beaufort", (3,)))):
        if val:
            out[key] = val
    if "name" in d and text("name", d["name"], 40):
        out["name"] = d["name"]
    if re.fullmatch(r"[a-z]{2,3}(_[A-Za-z]{2,4})*", str(d.get("locale", ""))):
        out["locale"] = d["locale"]
    elif "locale" in d:
        notes.append("locale: expected something like pl_PL")
    if isinstance(d.get("rtl"), bool):
        out["rtl"] = d["rtl"]
    if d.get("decimal") in (".", ","):
        out["decimal"] = d["decimal"]
    return out


_langs = {}


def lang_data(lang):
    """Перевод языка: файл из пакета, поверх него — файл пользователя."""
    if lang not in _langs:
        res = {"strings": {}, "weather": {}}
        ref = lang_data("en") if lang != "en" else None
        for folder in (package_lang_dir(), USER_LANG_DIR):
            path = lang_files(folder).get(lang)
            if not path:
                continue
            try:
                x = read_lang(path, ref or (res if res["strings"] else None))
            except (OSError, ValueError, RecursionError) as e:
                print("language file %s: %s" % (path, e), file=sys.stderr)
                continue
            for k, v in x.items():
                res[k] = dict(res[k], **v) if isinstance(v, dict) else v
        _langs[lang] = res
    return _langs[lang]


def user_langs():
    """Переводы из папки пользователя — для виджета (сам он файлы JSON читать не может)."""
    out = {}
    for lang in lang_files(USER_LANG_DIR):
        d = lang_data(lang)
        if d["strings"]:
            out[lang] = {k: d[k] for k in d if k not in ("weather", "wind_dirs")}
            out[lang].setdefault("name", lang)
            out[lang].setdefault("locale", lang)
    return out


def check_lang(path):
    """`--check-lang`: что не так с файлом перевода и чего в нём не хватает. Код возврата 0 — замечаний нет."""
    notes, en = [], lang_data("en")
    try:
        d = read_lang(path, en, notes)
    except (OSError, ValueError, RecursionError) as e:
        print("cannot read the file: %s" % e)
        return 1
    stem = os.path.splitext(os.path.basename(path))[0]
    if norm_lang(stem) != LOCALE_TO_SITE.get(stem, stem):
        notes.append("file name: expected a language code, e.g. pl.json")
    for key in ("name", "locale", "wind_dirs"):
        if key not in d and not any(n.startswith(key + ":") for n in notes):
            notes.append("%s: missing" % key)
    for key in ("strings", "weather"):
        miss = [k for k in en[key] if k not in d[key] and not any(n.startswith("%s.%s:" % (key, k)) for n in notes)]
        if miss:
            notes.append("%s: not translated, English will be shown: %s" % (key, ", ".join(miss)))
    print("\n".join(notes + ["%d of %d texts, %d of %d weather descriptions" % (
        len(d["strings"]), len(en["strings"]), len(d["weather"]), len(en["weather"]))]))
    return 1 if notes else 0


def ui_lang(code):
    """Код локали или языка → язык виджета; перевода нет — английский."""
    c = norm_lang(code)
    if c in ("ru", "en") or c in lang_files(package_lang_dir()) or c in lang_files(USER_LANG_DIR):
        return c
    return DEFAULT_LANG


def page_lang(lang):
    """Язык страниц rp5 для языка виджета: если сайта на нём нет, берём английскую страницу."""
    return lang if lang in SITE_LANGS else DEFAULT_LANG


def env_lang():
    for k in ("LC_ALL", "LC_MESSAGES", "LANG"):
        v = os.environ.get(k)
        if v and v not in ("C", "POSIX"):
            return ui_lang(v)
    return DEFAULT_LANG


# ---------- настройки ----------

def normalize_url(text):
    """Приводит ввод (номер или ссылка на rp5) к безопасному https-адресу. Чужие хосты отклоняются."""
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
        # перенос из прежнего формата (city.txt)
        try:
            with open(OLD_CITY_PATH, encoding="utf-8") as f:
                cfg["city"] = f.read().strip()
        except OSError:
            pass
    try:
        city = normalize_url(cfg.get("city", ""))
    except (ValueError, TypeError, AttributeError):
        city = ""  # город не выбран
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
    source = cfg.get("source") if cfg.get("source") in ("rp5", "openmeteo") else "rp5"
    return {"city": city, "lang": lang, "source": source, "om_city": om, "alert_sources": src, "alert_area": area,
            "alert_precise": cfg.get("alert_precise") is True,
            "verify": cfg.get("verify") is not False,
            "verify_models": cfg.get("verify_models") is True,
            "verify_amm": amm_cfg(cfg.get("verify_amm")),
            "auto_location": cfg.get("auto_location") is True}


def save_config(cfg):
    write_atomic(CONFIG_PATH, cfg)


def current_city(cfg):
    """Ключ текущего места: адрес rp5 или om:<id> (Open-Meteo) — по выбранному источнику."""
    if cfg.get("source") == "openmeteo":
        return om_city_id(cfg.get("om_city"))
    return cfg.get("city") or ""


def page_url(city, lang):
    """Адрес страницы: для канонического https://хост/НОМЕР добавляем язык."""
    if re.fullmatch(r"https://[^/]+/\d+", city):
        return "%s/%s" % (city, lang)
    return city


def canonical_city(soup, final_url):
    """https://хост/НОМЕР, если номер удалось найти на странице; иначе адрес как есть."""
    a = soup.find("a", href=re.compile(r"/rss/\d+/"))
    m = re.search(r"/rss/(\d+)/", a["href"]) if a else None
    host = urllib.parse.urlsplit(final_url).hostname
    if m and host and HOST_RE.match(host):
        return "https://%s/%s" % (host, m.group(1))
    return final_url


# ---------- вспомогательное ----------

def num(text, cast=float):
    m = re.search(r"[-+−]?\d+(?:[.,]\d+)?", text or "")
    if not m:
        return None
    return cast(m.group(0).replace("−", "-").replace(",", "."))


def tip_raw(el):
    if el is None:
        return ""
    m = re.search(r"tooltip\(this,\s*'(.*?)'\s*,", el.get("onmouseover", ""), re.S)
    return htmllib.unescape(m.group(1)) if m else ""


def tip_bold(el):
    """Жирная часть подсказки («Облачно»), без пояснений в скобках."""
    t = tip_raw(el)
    m = re.search(r"<b>(.*?)</b>", t, re.S)
    return (m.group(1) if m else re.sub(r"<[^>]+>", " ", t)).strip()


def tip_plain(el):
    t = re.sub(r"<[^>]+>", " ", tip_raw(el))
    return re.sub(r"\s*[(（].*", "", re.sub(r"\s+", " ", t)).strip()


def cls(el):
    return " ".join(el.get("class") or []) if el is not None else ""


# ---------- иконки (тема Breeze) ----------

def cloud_level(cn):
    """Класс облачности cdN/cnN (0 = ясно … 7 = пасмурно; нет класса = ясно) -> уровень 0..3."""
    return 0 if not cn else (1 if cn <= 4 else (2 if cn <= 6 else 3))


def icon_for(cn, ptype, pint, night):
    """cn — номер класса облачности (0..7), ptype — rain/snow/mixed/None, pint — 1..3."""
    sfx = "-night" if night else ""
    if ptype == "snow":
        return "weather-snow-scattered" + sfx if pint <= 1 else "weather-snow"
    if ptype == "mixed":
        return "weather-snow-rain"
    if ptype == "rain":
        return "weather-showers-scattered" + sfx if pint <= 1 else "weather-showers"
    lvl = cloud_level(cn)
    if lvl == 0:
        return "weather-clear" + sfx
    if lvl == 1:
        return "weather-few-clouds" + sfx
    if lvl == 2:
        return "weather-clouds" + sfx
    return "weather-overcast"


def parse_precip_class(c):
    """Класс значка осадков (hf-snow-01, rain-snow-02, ...) -> (тип, сила)."""
    m = re.search(r"(?:hf-)?(rain-snow|snow-rain|rain|snow)-0?(\d)", c)
    if not m:
        return None, 0
    t = m.group(1)
    return ("mixed" if "-" in t else t), int(m.group(2))


def is_night(hour):
    return hour >= 19 or hour < 7


# ---------- разбор таблиц прогноза ----------

def ints_in(text):
    return [int(x) for x in re.findall(r"\d+", text)]


def resolve_dates(date_cells, first_expected):
    """Даты групп по числам в тексте. first_expected — кандидаты для первой группы."""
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
            found = prev + timedelta(days=1)  # в усечённой последней группе («Сб») числа нет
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
        if t.isdigit() and col_date[i] is not None:
            cols.append({"_i": i, "date": col_date[i], "hour": int(t)})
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
                m = re.search(r"\bc[dn](\d)\b", cls(inner))  # cd — день, cn — ночь, шкала одна
                c["cn"] = int(m.group(1)) if m else None
                c["cloud"] = tip_bold(inner)
            elif kind == "precip":
                box = cell.find(class_="pr_0")
                inner = box.find("div") if box else None
                ptype, pint = parse_precip_class(cls(inner))
                c["ptype"], c["pint"] = ptype, pint
                c["precip"] = tip_plain(box) if ptype else ""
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


def summarize_day(day, cols):
    temps = [c["temp"] for c in cols if c.get("temp") is not None]
    if not temps:
        return None
    ref = min(cols, key=lambda c: abs(c["hour"] - 14))
    precips = [(c["ptype"], c["pint"], c["precip"]) for c in cols if c.get("ptype")]
    # главное явление дня — самое сильное
    pmain = max(precips, key=lambda p: p[1]) if precips else (None, 0, "")
    winds = [c["wind"] for c in cols if c.get("wind") is not None]
    # направление — от часа с самым сильным ветром (его скорость и показываем), из равных — ближе к 14 ч;
    # «штиль» остаётся, только если ветра нет весь день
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


# ---------- текущая погода ----------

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


def parse_place(soup):
    """Город и область из «хлебных крошек» (последняя ссылка — город); запасной вариант — h1."""
    arrow = soup.find("img", src=re.compile("iconArrow"))
    links = [a.get_text(strip=True) for a in arrow.parent.find_all("a")] if arrow else []
    links = [x for x in links if x]
    if links:
        # молдавские страницы: «Кишинев / Кишинэу» — берём первую часть
        return links[-1].split(" / ")[0], (links[-2] if len(links) > 1 else "")
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True), ""
    raise ParseError("can't find the city name")


def parse_coords(html_text):
    """Координаты точки прогноза из вызова show_map(широта, долгота, масштаб); нет — (None, None)."""
    m = re.search(r"show_map\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,", html_text)
    if not m:
        return None, None
    lat, lon = float(m.group(1)), float(m.group(2))
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else (None, None)


# ---------- замер станции: время ----------

# «42 минуты назад», «1 hour ago», «Vor 1 Stunde», «1小时前», «منذ ساعة» — время замера дано только относительно
# и на языке страницы. Слова «минута/час» для языков сайта; не распознали — замер не записываем.
_MIN_WORDS = ("мин", "хвил", "хвіл", "minut", "minute", "minuto", "dakika", "分钟", "دقيق")
_HOUR_WORDS = ("час", "годин", "гадзін", "hour", "stunde", "heure", "hora", "oră", "ora", "saat", "小时", "ساع")


def _link_prefix(soup):
    """Текст ссылки станции до температуры: «1 hour ago at the weather station it was»."""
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
    """Сколько минут назад был замер станции; None — не распознано."""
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
        head = " ".join(low.split()[:3])  # арабский без числа: «منذ ساعة», «منذ ساعتين», «منذ دقيقة»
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
    """Описание погоды на станции (на языке страницы): явления понадобятся для проверки осадков."""
    link = soup.select_one("#archiveString a.ArchiveStrLink")
    if link is None:
        return ""
    return re.sub(r"\s+", " ", link.get_text(" ", strip=True))[:600]


# Туман по замеру станции: описание погоды rp5 («Переменная облачность») — прогноз и о тумане молчит.
FOG_WORDS = re.compile(r"туман|\bfog|nebel|niebla|brouillard|nevoeiro|cea[țţ]|\bsis\b|\bsisli|ضباب|雾", re.I)
FOG_VIS = re.compile(r"(\d+(?:[.,]\d+)?)\s*(км|km|公里|千米|كم|كيلو|м|m|米)(?![\w²/])")
FOG_MAX_AGE = 200       # мин: станции SYNOP сообщают раз в 3 ч


def station_fog(text, age, now):
    """{ts, vis (км)} — станция сообщила туман и видимость меньше 1 км; иначе None. Дымка, туман вдали и туман,
    который уже рассеялся, отсекаются видимостью; метель и снегопад — словом «туман» после описания ветра
    (до него при закрытом небе всегда стоит «небо не видно из-за тумана и/или других явлений»)."""
    if not text or age is None:
        return None
    m = None
    for m in _WIND_TAIL.finditer(text):
        pass
    if m is None:  # ветра в тексте нет (штиль): явления — со следующего предложения после влажности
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
    """Ссылка информера на архив станции (на языке страницы), по https и с закодированными буквами."""
    link = soup.select_one("#archiveString a.ArchiveStrLink")
    u = urllib.parse.urlsplit(link.get("href") or "") if link else None
    if u is None or not HOST_RE.match(u.hostname or ""):
        return None
    return "https://%s%s" % (u.hostname, urllib.parse.quote(urllib.parse.unquote(u.path), safe="/(),'"))


def obs_time(now, age_min):
    """Время замера: «N минут назад» — округляем до получаса (сроки METAR :00/:30); «N часов назад» rp5 округляет
    до ближайшего часа (в 19:53 замер 17:00 подписан «3 часа назад»), поэтому и мы — до ближайшего часа."""
    t = now - timedelta(minutes=age_min)
    if age_min % 60 or age_min < 60:
        return _round_half_hour(t)
    base = t.replace(minute=0, second=0, microsecond=0)
    return base + timedelta(hours=1) if t.minute >= 30 else base


def _round_half_hour(t):
    base = t.replace(minute=0, second=0, microsecond=0)
    return base + timedelta(minutes=30 * round(t.minute / 30))


# ---------- проверка точности: запись истории ----------

def _read_jsonl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if isinstance(x, dict):
                    out.append(x)
    except OSError:
        pass
    return out


def _append_jsonl(path, rec):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")


def _prune_jsonl(path, now):
    """Удаляет записи старше VERIFY_KEEP_DAYS (по полю ts)."""
    rows = _read_jsonl(path)
    edge = now.timestamp() - VERIFY_KEEP_DAYS * 86400
    keep = [x for x in rows if x.get("ts", 0) >= edge]
    if len(keep) == len(rows):
        return
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-", suffix=".jsonl")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for x in keep:
                f.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def obs_body(x):
    """Замер без слов «N часов назад»: текст от температуры до конца."""
    text = x.get("text") or ""
    m = re.search(r"[+\-−]?\s?\d+(?:[.,]\d+)?\s*°\s*C", text)
    return text[m.start():] if m else text


def same_obs(a, b):
    """Один и тот же замер, записанный дважды: rp5 округляет «N часов назад», и время съезжает на час-два."""
    return (abs(a["ts"] - b["ts"]) <= OBS_SAME and a.get("temp") == b.get("temp")
            and bool(obs_body(a)) and obs_body(a) == obs_body(b))


def unique_obs(rows):
    """Замеры одного города по времени, без повторов (остаётся первый: его возраст был меньше и точнее).
    Архив станции точнее информера (время известно, а не «N часов назад»): рядом с ним замер информера не нужен."""
    arch = [x["ts"] for x in rows if x.get("src") == "arch"]
    out = []
    for x in sorted(rows, key=lambda x: x["ts"]):
        if x.get("src") != "arch" and any(abs(x["ts"] - t) <= OBS_COVER for t in arch):
            continue
        if x.get("src") == "arch" or not (out and same_obs(out[-1], x)):
            out.append(x)
    return out


# Архив станции: обычная страница rp5 по ссылке из информера — замеры за последние сутки, включая время, когда
# компьютер спал. Один запрос в сутки (~15 КБ) и только при включённой проверке точности.
ARCH_STATE = os.path.join(VERIFY_DIR, "archive_state.json")
ARCH_EVERY = 18 * 3600
ARCH_RETRY = 3 * 3600   # после сбоя; дальше 6 → 12 → 18 ч


def parse_archive(text, city, lang, now):
    """Страница архива → замеры [{t, ts, temp, ww, w1, w2, …}]. Столбцы — по обозначениям T, WW, W1, W2 (на всех языках
    сайта одинаковы), дата — по числу месяца: строки идут от новых к старым."""
    table = parse_html(text).find(id="archiveTable")
    rows = table.find_all("tr") if table else []
    if not rows:
        raise ParseError("no station archive table")
    head = [c.get_text(strip=True) for c in rows[0].find_all("td", recursive=False)][1:]
    idx = {k: head.index(k) for k in ("T", "WW", "W1", "W2")}
    day, out = None, []
    for tr in rows[1:]:
        cells = tr.find_all("td", recursive=False)
        extra = len(cells) - len(head)  # 2 — дата и час, 1 — только час
        if extra not in (1, 2):
            continue
        if extra == 2:
            nums = {int(n) for n in re.findall(r"(?<!\d)\d{1,2}(?!\d)", cells[0].get_text(" "))}
            # город может быть в другом поясе: первая дата — сегодня, вчера или завтра; следующие — раньше
            tries = [now.date() + timedelta(days=k) for k in (0, -1, 1)] if day is None \
                else [day - timedelta(days=k) for k in range(1, 8)]
            day = next((d for d in tries if d.day in nums), None)
            if day is None:
                raise ParseError("station archive date not recognized")
        m = re.match(r"(\d{1,2})(?::(\d\d))?$", cells[extra - 1].get_text(strip=True))
        vals = cells[extra:]
        el = vals[idx["T"]].find(class_="t_0")
        temp = num(el.get_text()) if el else None
        if day is None or not m or temp is None:
            continue
        t = datetime(day.year, day.month, day.day, int(m.group(1)), int(m.group(2) or 0)).astimezone()
        rec = {"city": city, "src": "arch", "t": t.isoformat(timespec="minutes"), "ts": int(t.timestamp()),
               "temp": temp, "lang": lang, "got": now.isoformat(timespec="seconds")}
        for k in ("WW", "W1", "W2"):
            v = re.sub(r"\s+", " ", vals[idx[k]].get_text(" ", strip=True))
            if v:
                rec[k.lower()] = v[:200]
        out.append(rec)
    return out


def record_archive(extra, data, now):
    """Раз в сутки дописывает в observations.jsonl замеры из архива станции."""
    url, city, ts = (extra or {}).get("archive_url"), data["city"], now.timestamp()
    if not url:
        return
    state = read_old(ARCH_STATE) or {}
    st = state.get(city) or {}
    if ts < (st.get("next_ts") or 0):
        return
    time.sleep(2)  # robots.txt сайта просит паузу между запросами
    slept = suspended_s()
    try:
        rows = parse_archive(fetch(url, page_lang(data["lang"]))[0], city, page_lang(data["lang"]), now)
    except Exception as e:
        if not is_offline(e):
            n = int(st.get("errors") or 0) + 1
            pause = min(ARCH_RETRY * 2 ** (n - 1), ARCH_EVERY)
            if isinstance(e, urllib.error.HTTPError) and e.code in (429, 503):
                try:
                    pause = max(pause, min(int(e.headers.get("Retry-After") or 0), 86400))
                except ValueError:
                    pass
            state[city] = {"errors": n, "next_ts": int(ts + pause), "error": short_error(e)}
            write_atomic(ARCH_STATE, state)
        raise
    if suspended_s() - slept > SLEEP_GAP:
        return  # дата «сегодня» уже неверна, повторим при следующем обновлении
    opath = os.path.join(VERIFY_DIR, "observations.jsonl")
    have = {x.get("ts") for x in _read_jsonl(opath) if x.get("city") == city and x.get("src") == "arch"}
    for x in sorted(rows, key=lambda x: x["ts"]):
        if x["ts"] not in have:
            _append_jsonl(opath, x)
    state = {c: v for c, v in state.items() if ts - (v.get("next_ts") or 0) < 7 * 86400}
    state[city] = {"errors": 0, "next_ts": int(ts + ARCH_EVERY)}
    write_atomic(ARCH_STATE, state)


def record_verify(extra, data, now):
    """Шаги 1–2 проверки точности: раз в сутки снимок прогноза, при каждом обновлении — новый замер станции.
    Время — по часам компьютера (часовой пояс города не известен; см. README)."""
    if not extra:
        return
    city = data["city"]
    fpath = os.path.join(VERIFY_DIR, "forecasts.jsonl")
    opath = os.path.join(VERIFY_DIR, "observations.jsonl")
    today = now.date().isoformat()

    # 1. снимок прогноза: первое удачное обновление за день (по городу); записи моделей Open-Meteo (src) не в счёт
    if not any(x.get("city") == city and not x.get("src") and x.get("got", "")[:10] == today
               for x in _read_jsonl(fpath)):
        pts = []
        for p in extra["points"]:
            t = datetime.fromisoformat(p["d"]).replace(hour=p["h"]).astimezone()
            lead = (t - now).total_seconds() / 3600
            if VERIFY_LEAD[0] <= lead <= VERIFY_LEAD[1]:
                pts.append(p)
        day1 = (now.date() + timedelta(days=1)).isoformat()
        day2 = (now.date() + timedelta(days=2)).isoformat()
        days = [x for x in extra["days"] if x["d"] in (day1, day2)]
        if pts:
            _append_jsonl(fpath, {"city": city, "got": now.isoformat(timespec="seconds"),
                                  "ts": int(now.timestamp()), "lang": page_lang(data["lang"]),
                                  "points": pts, "days": days})
            _prune_jsonl(fpath, now)
            _prune_jsonl(opath, now)

    # 2. замер станции: без дублей по времени замера
    temp = data["current"].get("station_temp")
    age = extra.get("obs_age")
    if temp is None or age is None:
        return
    t = obs_time(now, age)
    key = t.isoformat(timespec="minutes")
    rec = {"city": city, "t": key, "ts": int(t.timestamp()), "temp": temp,
           "text": extra.get("obs_text", ""), "lang": page_lang(data["lang"]), "got": now.isoformat(timespec="seconds")}
    if any(x.get("city") == city and (x.get("t") == key or (x.get("ts") and same_obs(x, rec)))
           for x in _read_jsonl(opath)):
        return
    _append_jsonl(opath, rec)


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


# ---------- проверка точности: прогноз метеослужбы Молдовы (meteo.md) ----------
# Выключено по умолчанию, включается только командой `truecast --verify-amm 1779` (номер района на meteo.md; 1779 — Гагаузия)
# и относится к городу, выбранному в этот момент. Одна страница два раза в сутки (~9 КБ, в ней все районы): утром — для
# сравнения точности (тогда на сайте ещё вчерашний выпуск), днём — свежий выпуск для строки «Метеослужба» в окне.
# О городе и месте ничего не передаётся. На сайте «All rights reserved»: перед публикацией виджета нужно разрешение службы.
# Прогноз только по дням (мин/макс и погода), без часов, поэтому в часовых метриках источника нет.

AMM_URL = "https://www.meteo.md/index.php/ru/weather/current-forecast/%d"
AMM_STATE = os.path.join(VERIFY_DIR, "meteomd_state.json")
AMM_LOG = os.path.join(VERIFY_DIR, "meteomd.jsonl")  # все ответы целиком — для окна; метрики его не читают
AMM_DAY_HOUR = 16        # второй запрос — с 16:00
AMM_STALE_DAYS = 2      # выпуск старше — не показываем
AMM_RETRY = 3 * 3600    # после сбоя; дальше 6 → 12 ч
AMM_WET = re.compile(r"rain|snow|sleet|shower|drizzle|hail|storm|thunder")
AMM_DRY = re.compile(r"cloud|clear|sun|fog|mist|haze|wind")


def amm_cfg(v):
    ok = isinstance(v, dict) and isinstance(v.get("city"), str) and type(v.get("id")) is int and 0 < v["id"] < 100000
    return {"city": v["city"], "id": v["id"]} if ok else None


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


def record_amm(city, pid, now):
    """Утром, после снимка rp5, — прогноз на завтра и послезавтра (в тот же forecasts.jsonl, src = amm); с 16:00 — ещё один
    запрос, только для окна. Компьютер включили после 16:00 — хватает одного."""
    fpath, today, ts = os.path.join(VERIFY_DIR, "forecasts.jsonl"), now.date().isoformat(), now.timestamp()
    have = {x.get("src") for x in _read_jsonl(fpath) if x.get("city") == city and x.get("got", "")[:10] == today}
    first = "amm" not in have
    second = now.hour >= AMM_DAY_HOUR and not any(
        x.get("city") == city and x.get("place") == pid and x.get("got", "")[:10] == today
        and int(x["got"][11:13]) >= AMM_DAY_HOUR for x in _read_jsonl(AMM_LOG))
    if None not in have or not (first or second):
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
            write_atomic(AMM_STATE, {"errors": n, "next_ts": int(ts + min(AMM_RETRY * 2 ** (n - 1), 12 * 3600)),
                                     "error": short_error(e)})
        raise
    if st.get("errors"):
        write_atomic(AMM_STATE, {"errors": 0, "next_ts": 0})
    if suspended_s() - slept > SLEEP_GAP:
        return
    rec = {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(ts), "place": pid, "issued": res["issued"]}
    _append_jsonl(AMM_LOG, dict(rec, days=res["days"]))
    _prune_jsonl(AMM_LOG, now)
    if first:
        want = [(now.date() + timedelta(days=k)).isoformat() for k in (1, 2)]
        _append_jsonl(fpath, dict(rec, src="amm", points=[], days=[
            {k: v for k, v in x.items() if k != "text"} for x in res["days"] if x["d"] in want]))


def national_hint(city, pid, now):
    """Строка «Метеослужба» в окне: {day, tmin, tmax, text, lang} на завтра из последнего ответа; нет свежего — None."""
    rows = [x for x in _read_jsonl(AMM_LOG) if x.get("city") == city and x.get("place") == pid]
    if not rows:
        return None
    last, today = max(rows, key=lambda x: x.get("ts") or 0), now.date()
    issued = last.get("issued") or last["got"][:10]
    if (today - datetime.fromisoformat(issued).date()).days > AMM_STALE_DAYS:
        return None
    day = (today + timedelta(days=1)).isoformat()
    x = next((x for x in last.get("days") or [] if x.get("d") == day and x.get("tmax") is not None), None)
    return {"day": day, "tmin": x.get("tmin"), "tmax": x["tmax"], "text": x.get("text") or "", "lang": "ru"} if x else None


# ---------- проверка точности: второй источник — модели Open-Meteo ----------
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
    rows = _read_jsonl(fpath)
    if not any(x.get("city") == city and not x.get("src") and x.get("got", "")[:10] == today for x in rows):
        return  # снимка rp5 за сегодня нет — ждём его, чтобы сравнивать одновременные прогнозы
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and x.get("got", "")[:10] == today
           for x in rows):
        return
    got = fetch_models(lat, lon, now)
    if got is None:
        return
    for src, (pts, days) in got.items():
        _append_jsonl(fpath, {"city": city, "src": src, "got": now.isoformat(timespec="seconds"),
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
        pause = min(OM_RETRY * 2 ** (n - 1), OM_RETRY_MAX)
        if isinstance(e, urllib.error.HTTPError) and e.code in (429, 503):
            try:  # сервис просит подождать — ждём не меньше, чем он сказал
                pause = max(pause, min(int(e.headers.get("Retry-After") or 0), 86400))
            except ValueError:
                pass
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
    if any(x.get("city") == city and x.get("got", "")[:10] == today for x in _read_jsonl(path)):
        return
    if any(x.get("city") == city and str(x.get("src", "")).startswith("om:") and now.timestamp() - x.get("ts", 0) < EVENING_FRESH
           for x in _read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl"))):
        return  # компьютер включили вечером: дневной снимок моделей и так свежий
    got = fetch_models(lat, lon, now)
    if not got:
        return
    day = (now.date() + timedelta(days=1)).isoformat()
    srcs = {src: x for src, (_, days) in got.items() for x in days if x["d"] == day}
    srcs.update({"rp5": x for x in extra["days"] if x["d"] == day})
    _append_jsonl(path, {"city": city, "got": now.isoformat(timespec="seconds"), "ts": int(now.timestamp()),
                         "day": day, "src": srcs})
    _prune_jsonl(path, now)


# ---------- проверка точности: сравнение и метрики (шаги 3–4) ----------
# Эталон — замер станции rp5 (observations.jsonl). Прогнозная точка сравнивается с замером в пределах ±30 мин;
# заблаговременность 12–36 ч → «+24», 36–60 ч → «+48». Нет замеров (компьютер выключен) — точка пропускается.
# Осадки — по дням (завтра → «+24», послезавтра → «+48»): «были», если хоть один замер дня сообщает об осадках,
# «не было» — только если за день есть не меньше VERIFY_DAY_OBS замеров без осадков и ими проверены часы, на которые
# осадки обещал хоть один источник (иначе ночной снег при выключенном компьютере считался бы ложной тревогой). Это приближение: станция видит
# погоду лишь в сроки наблюдений (явления «в срок или за последний час»), короткий дождь между сроками может не попасть.

VERIFY_OUT = os.path.join(CACHE_DIR, "verify.json")
VERIFY_WINDOW = 30      # дней в метриках
VERIFY_MIN_DAYS = 7     # меньше — метрики не показываем («собираю данные: N из 7 дней»)
OBS_COVER = 5400        # с: замер отвечает за часы в пределах ±1,5 ч (станции SYNOP сообщают раз в 3 ч)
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
_WIND_TAIL = re.compile(r"\(\s*\d[^()]*\)")  # последняя группа единиц ветра «(3 Bft)» / «(3蒲福风级)»


def obs_precip(text, lang):
    """Сообщает ли замер станции об осадках: True/False; None — язык без словаря или текста нет."""
    words = PRECIP_WORDS.get(lang)
    if not words or not text:
        return None
    tail = text
    last = None
    for m in _WIND_TAIL.finditer(text):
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


def _point_ts(d, h):
    return datetime.fromisoformat(d).replace(hour=h).astimezone().timestamp()


def _bucket(lead_h):
    if VERIFY_LEAD[0] <= lead_h < 36:
        return "24"
    if 36 <= lead_h <= VERIFY_LEAD[1]:
        return "48"
    return None


def _forecast_precip(day, src):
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
        wet = {x["d"] for x in rec.get("days") or [] if x.get("d") and _forecast_precip(x, src)
               and (datetime.fromisoformat(x["d"]).date() - got).days in (1, 2)}
        for p in rec.get("points") or []:
            if p.get("d") in wet and (p.get("pr") or (p.get("pt") and p.get("pi"))):
                out.setdefault(p["d"], set()).add(_point_ts(p["d"], p["h"]))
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
    fc = [x for x in _read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl")) if x.get("city") == city]
    obs = [x for x in _read_jsonl(os.path.join(VERIFY_DIR, "observations.jsonl"))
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
                ts = _point_ts(p["d"], p["h"])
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
            if (k is None or d >= now.date().isoformat() or _point_ts(d, 0) < edge
                    or (src, k, "day", d) in seen):
                continue
            if (src, k, "ext", d) not in seen:
                seen.add((src, k, "ext", d))
                for key, o in zip(("tmin", "tmax"), extremes.get(d, (None, None))):
                    if o is not None and isinstance(day.get(key), (int, float)):
                        b[k][key].append(abs(day[key] - o))
            f, o = _forecast_precip(day, src), facts.get(d, (None, 0))[0]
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
    for x in _read_jsonl(os.path.join(VERIFY_DIR, "forecasts.jsonl")):
        if x.get("city") == city and str(x.get("src", "")).startswith("om:") and x.get("got", "")[:10] == today:
            for d in x.get("days") or []:
                if d.get("d") == day:
                    models[x["src"]], ts = d, x.get("ts") or 0
    for x in _read_jsonl(os.path.join(VERIFY_DIR, "evening.jsonl")):
        if x.get("city") == city and x.get("got", "")[:10] == today and x.get("day") == day:
            models.update({k: v for k, v in (x.get("src") or {}).items() if k.startswith("om:")})
            ts = x.get("ts") or 0
    wet = {src: _forecast_precip(d, src) for src, d in models.items()}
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


# ---------- сборка результата ----------

def build(html_text, now, city, lang, final_url, soup=None):
    soup = soup or parse_html(html_text)
    t13 = soup.find(id="forecastTable_1_3")
    t6 = soup.find(id="forecastTable")
    if t13 is None or t6 is None:
        raise ParseError("forecast tables not found (blocked, wrong page or the site markup changed)")
    sys_today = now.date()
    first_expected = [sys_today + timedelta(days=d) for d in (0, -1, 1, -2, 2)]
    hourly_cols = parse_forecast_table(t13, first_expected)
    today = hourly_cols[0]["date"]
    six_cols = parse_forecast_table(t6, [today + timedelta(days=k) for k in (1, 0, 2)])
    page = page_lang(lang)
    if page != lang:
        translate_cols(hourly_cols, lang)
        translate_cols(six_cols, lang)

    hourly = hourly_cols  # таблица начинается с текущего часа города
    current = parse_current(soup, hourly)
    current["wind_deg"] = dir_to_deg(current.get("wind_dir"), page)
    place, region = parse_place(soup)
    coords = parse_coords(html_text)

    by_day = {}
    for c in six_cols:
        by_day.setdefault(c["date"], []).append(c)
    days = []
    today_cols = [c for c in hourly_cols if c["date"] == today]
    s = summarize_day(today, today_cols)
    if s:
        days.append(s)
    for d in sorted(by_day):
        if d <= today:
            continue
        s = summarize_day(d, by_day[d])
        if s:
            days.append(s)
    for x in days:
        x["wind_deg"] = dir_to_deg(x.get("wind_dir"), page)
    if len(days) < 3:
        raise ParseError("too few forecast days: %d" % len(days))

    strip = []
    for c in hourly[:24]:
        if c.get("temp") is None:
            continue
        strip.append({
            "date": c["date"].isoformat(), "hour": c["hour"], "temp": c["temp"],
            "icon": icon_for(c.get("cn"), c.get("ptype"), c.get("pint", 0), is_night(c["hour"])),
            "precip": c.get("precip", ""), "wind": c.get("wind"),
            "wind_dir": c.get("dir", ""), "wind_deg": dir_to_deg(c.get("dir"), page),
        })

    if page != lang:
        for x in [current] + days + strip:
            if x["wind_deg"] is not None:
                x["wind_dir"] = wind_dir(x["wind_deg"], lang)

    verify = {
        # все точки почасовой/трёхчасовой таблицы (она идёт на неделю) и итоги дней
        "points": [{"d": c["date"].isoformat(), "h": c["hour"], "temp": c.get("temp"),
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
        "_verify": verify,  # для записи истории; в data.json не попадает
        "ok": True, "stale": False, "error": "",
        "place": place, "region": region,
        "city": city, "lang": lang,
        "source": SOURCE_NAME, "source_url": final_url,
        "updated": now.isoformat(timespec="seconds"),
        "updated_ts": int(now.timestamp()),
        "city_date": today.isoformat(),
        "lat": coords[0], "lon": coords[1],
        "current": current,
        "days": days,
        "hourly": strip,
    }


# ---------- источник погоды Open-Meteo (выбор пользователя; выбор = согласие на отправку координат) ----------
# Город ищется геокодером Open-Meteo (`--search`), хранится в config.json (`om_city`: id, координаты, названия
# на языке виджета и по-английски — для лент предупреждений). Прогноз — модель best_match (Open-Meteo сам берёт
# лучшую для региона), время — по часовому поясу города (timezone=auto). Запрос не чаще раза в OM_EVERY.
# Данные CC BY 4.0: «Weather data by Open-Meteo.com». Формат data.json — как у rp5, виджет одинаков для обоих.

OM_SOURCE = "openmeteo"
OM_EVERY = 55 * 60  # таймер каждые 30 мин → запрос раз в час (55 мин — запас на разброс запуска)
OM_GEO_URL = "https://geocoding-api.open-meteo.com/v1/"
OM_FC_URL = ("https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
             "&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,"
             "surface_pressure,wind_speed_10m,wind_direction_10m,wind_gusts_10m,precipitation"
             "&hourly=temperature_2m,weather_code,wind_speed_10m,wind_direction_10m,is_day,precipitation"
             "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum,"
             "wind_speed_10m_max,wind_gusts_10m_max,wind_direction_10m_dominant,"
             "relative_humidity_2m_mean"
             "&wind_speed_unit=ms&timezone=auto&forecast_days=7&forecast_hours=48")
OM_SITE = "https://open-meteo.com/"
HPA_TO_MMHG = 0.750062

# код погоды WMO → (ключ текста, тип осадков, сила 1..3, уровень облачности 0..3)
WMO = {
    0: ("clear", None, 0, 0), 1: ("mainly_clear", None, 0, 1), 2: ("partly", None, 0, 2), 3: ("overcast", None, 0, 3),
    45: ("fog", None, 0, 3), 48: ("rime_fog", None, 0, 3),
    51: ("drizzle", "rain", 1, 3), 53: ("drizzle", "rain", 1, 3), 55: ("drizzle_h", "rain", 2, 3),
    56: ("fz_drizzle", "rain", 1, 3), 57: ("fz_drizzle", "rain", 2, 3),
    61: ("rain_l", "rain", 1, 3), 63: ("rain", "rain", 2, 3), 65: ("rain_h", "rain", 3, 3),
    66: ("fz_rain", "rain", 1, 3), 67: ("fz_rain", "rain", 2, 3),
    71: ("snow_l", "snow", 1, 3), 73: ("snow", "snow", 2, 3), 75: ("snow_h", "snow", 3, 3), 77: ("grains", "snow", 1, 3),
    80: ("shower_l", "rain", 1, 2), 81: ("shower", "rain", 2, 2), 82: ("shower_h", "rain", 3, 2),
    85: ("snowsh_l", "snow", 1, 2), 86: ("snowsh_h", "snow", 3, 2),
    95: ("thunder", "rain", 2, 3), 96: ("thunder_hail", "rain", 3, 3), 99: ("thunder_hail", "rain", 3, 3),
}
# направления ветра (С, СВ, В, ЮВ, Ю, ЮЗ, З, СЗ), как их пишет rp5 на каждом языке: это слова для разбора страниц,
# а не перевод — в виджете показываются сокращения из файла языка
RP5_DIRS = {
    "ru": ["С", "С-В", "В", "Ю-В", "Ю", "Ю-З", "З", "С-З"],
    "ua": ["Пн", "Пн-С", "С", "Пд-С", "Пд", "Пд-З", "З", "Пн-З"],
    "be": ["Пн", "Пн-У", "У", "Пд-У", "Пд", "Пд-З", "З", "Пн-З"],
    "ro": ["N", "NE", "E", "SE", "S", "SV", "V", "NV"],
    "en": ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
    "de": ["N", "NO", "O", "SO", "S", "SW", "W", "NW"],
    "es": ["N", "N-E", "E", "S-E", "S", "S-O", "O", "N-O"],
    "fr": ["N", "N-E", "E", "S-E", "S", "S-O", "O", "N-O"],
    "pt": ["N", "N-E", "E", "S-E", "S", "S-O", "O", "N-O"],
    "tr": ["K", "KD", "D", "GD", "G", "GB", "B", "KB"],
    "ar": ["شم", "شم شر", "شر", "ج شر", "ج", "ج غ", "غ", "شم غ"],
    "cn": ["北", "东北", "东", "东南", "南", "西南", "西", "西北"],
}
OM_GEO_LANG = {"ua": "uk", "cn": "zh"}  # язык виджета → язык геокодера


def _r(x):
    """Округление до целого «по-школьному» (−0,5 → 0, 0,5 → 1), как целые значения rp5."""
    return None if x is None else int(math.floor(float(x) + 0.5))


def weather_text(key, lang):
    for lg in (lang, DEFAULT_LANG):
        if key in lang_data(lg)["weather"]:
            return lang_data(lg)["weather"][key]
    return key.replace("_", " ").capitalize()  # файлов переводов нет совсем


def wmo_text(code, lang):
    w = WMO.get(code)
    return weather_text(w[0], lang) if w else ""


def wind_dir(deg, lang):
    if deg is None:
        return ""
    names = lang_data(lang).get("wind_dirs") or RP5_DIRS.get(lang) or RP5_DIRS["en"]
    return names[int((float(deg) % 360 + 22.5) // 45) % 8]


def translate_cols(cols, lang):
    """Описания погоды с английской страницы → на язык виджета (когда страницы rp5 на этом языке нет)."""
    rain = {"rain": ("rain_l", "rain", "rain_h"), "snow": ("snow_l", "snow", "snow_h"), "mixed": ("mixed",) * 3}
    for c in cols:
        if c.get("cloud"):
            c["cloud"] = weather_text(("clear", "mainly_clear", "mainly_clear", "partly", "partly", "partly", "overcast",
                                       "overcast")[min(c.get("cn") or 0, 7)], lang)
        if c.get("ptype") in rain:
            c["precip"] = weather_text(rain[c["ptype"]][min(max(c.get("pint") or 1, 1), 3) - 1], lang)


def dir_to_deg(text, lang):
    """Подпись направления ветра (откуда дует) на языке страницы → градусы 0–315; не распознано — None.
    Язык важен: «С» в русском — север, в украинском — восток."""
    key = (text or "").replace(" ", "").replace("-", "").replace("–", "").upper()
    if not key:
        return None
    for i, n in enumerate(RP5_DIRS.get(lang) or RP5_DIRS["en"]):
        if n.replace(" ", "").replace("-", "").upper() == key:
            return i * 45
    return None


def wmo_icon(code, night, ptype=None, pint=None):
    """Значок как у rp5 (icon_for), плюс туман, гроза и ледяные осадки."""
    w = WMO.get(code)
    if not w:
        return "weather-none-available"
    if code in (45, 48):
        return "weather-fog"
    if code >= 95:
        return "weather-storm-night" if night else "weather-storm-day"
    if code in (56, 57, 66, 67):
        return "weather-freezing-rain"
    return icon_for({0: None, 1: 3, 2: 5, 3: 7}[w[3]], ptype or w[1], pint if pint is not None else w[2], night)


def om_place_fields(item):
    """Ответ геокодера → краткие поля места."""
    return {"name": clean_text(item.get("name"), 80), "region": clean_text(item.get("admin1"), 80),
            "admin2": clean_text(item.get("admin2"), 80),
            "country": clean_text(item.get("country"), 80), "cc": clean_text(item.get("country_code"), 3).upper()}


def om_search(text, lang):
    """Поиск места по названию (геокодер Open-Meteo). Уходит только введённый текст."""
    q = urllib.parse.urlencode({"name": text.strip()[:80], "count": 10, "format": "json",
                                "language": OM_GEO_LANG.get(lang, lang)})
    feed = json.loads(fetch_raw(OM_GEO_URL + "search?" + q))
    items = []
    for it in feed.get("results") or []:
        if it.get("id") is None or it.get("latitude") is None:
            continue
        x = om_place_fields(it)
        x.update(id=int(it["id"]), lat=round(float(it["latitude"]), 2), lon=round(float(it["longitude"]), 2))
        items.append(x)
    return {"ok": True, "items": items}


def om_get(pid, lang):
    feed = json.loads(fetch_raw(OM_GEO_URL + "get?" + urllib.parse.urlencode(
        {"id": int(pid), "language": OM_GEO_LANG.get(lang, lang)})))
    if feed.get("latitude") is None:
        raise ValueError("place not found")
    return feed


def om_city_from_id(pid, lang):
    """Место по id геокодера: названия на языке виджета и по-английски (для лент предупреждений)."""
    it = om_get(pid, lang)
    city = om_place_fields(it)
    city.update(id=int(pid), lat=round(float(it["latitude"]), 2), lon=round(float(it["longitude"]), 2), lang=lang)
    en = it if lang == "en" else om_get(pid, "en")
    city["en"] = om_place_fields(en)
    if city["cc"] == "DE":  # для ленты DWD нужны немецкие названия места и района (Kreis)
        de = it if lang == "de" else om_get(pid, "de")
        # в GeoNames для Германии admin2 — округ (Regierungsbezirk), район (Kreis) — admin3
        city["de"] = {"name": clean_text(de.get("name"), 80), "admin2": clean_text(de.get("admin3"), 80)}
    return city


def om_city_arg(arg, cfg, old):
    """`--om-city`: id геокодера («618405», «om:618405») или координаты («om:46.29,28.66») — запасной вариант,
    когда rp5 недоступен: названия берутся из последних данных rp5 и кэша geo.json (английские — для предупреждений)."""
    v = str(arg).strip()
    if v.startswith("om:"):
        v = v[3:]
    if re.fullmatch(r"\d+", v):
        return om_city_from_id(int(v), cfg["lang"])
    m = re.fullmatch(r"(-?\d{1,2}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)", v)
    if not m:
        raise ValueError("bad place: use a geocoder id or lat,lon")
    lat, lon = round(float(m.group(1)), 2), round(float(m.group(2)), 2)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("bad coordinates")
    om = {"id": None, "lat": lat, "lon": lon, "name": "", "region": "", "country": "", "cc": "", "lang": cfg["lang"],
          "en": {"name": "", "region": "", "country": ""}}
    if old and old.get("lat") is not None and haversine(lat, lon, old["lat"], old["lon"]) < 5:
        om.update(name=old.get("place") or "", region=old.get("region") or "")
        g = (read_old(GEO_PATH) or {}).get(old.get("city") or "")
        if g:
            om["en"] = {"name": g.get("place") or "", "region": g.get("region") or "", "country": g.get("country") or ""}
    return om


def om_city_id(om):
    if not om:
        return ""
    return "om:%d" % om["id"] if om.get("id") else "om:%.2f,%.2f" % (om["lat"], om["lon"])


def om_refresh_names(cfg, lang):
    """Язык виджета сменился — названия места на новом языке (лучшая попытка: при сбое остаются прежние)."""
    om = cfg.get("om_city")
    if not om or om.get("lang") == lang or not om.get("id"):
        return
    try:
        it = om_get(om["id"], lang)
    except Exception as e:
        print("place names error:", short_error(e), file=sys.stderr)
        return
    om.update(om_place_fields(it), lang=lang)
    save_config(cfg)


def om_build(feed, now, om, lang):
    """Ответ прогноза Open-Meteo → data.json в формате rp5 (метрика: °C, м/с, мм рт. ст.)."""
    cur, hr, dl = feed.get("current") or {}, feed.get("hourly") or {}, feed.get("daily") or {}
    if cur.get("temperature_2m") is None or not dl.get("time"):
        raise ParseError("Open-Meteo answer has no forecast")
    code = cur.get("weather_code")
    night = cur.get("is_day") == 0
    w = WMO.get(code) or ("", None, 0, 0)
    desc = wmo_text(code, lang)
    precip_now = desc if (w[1] or (cur.get("precipitation") or 0) > 0) else ""
    press = cur.get("surface_pressure")
    current = {
        "temp": _r(cur["temperature_2m"]), "feels": _r(cur.get("apparent_temperature")),
        "station_temp": None,  # у Open-Meteo нет замеров станции
        "humidity": _r(cur.get("relative_humidity_2m")),
        "wind": _r(cur.get("wind_speed_10m")), "gust": _r(cur.get("wind_gusts_10m")),
        "wind_dir": wind_dir(cur.get("wind_direction_10m"), lang),
        "wind_deg": cur.get("wind_direction_10m"),
        "pressure": _r(press * HPA_TO_MMHG) if press is not None else None,
        "description": desc, "phenomena": precip_now,
        "icon": wmo_icon(code, night),
    }

    def col(src, key, i):
        v = src.get(key) or []
        return v[i] if i < len(v) else None

    strip = []
    for i, t in enumerate(hr.get("time") or []):
        temp = col(hr, "temperature_2m", i)
        if temp is None:
            continue
        c = col(hr, "weather_code", i)
        hw = WMO.get(c) or ("", None, 0, 0)
        strip.append({"date": t[:10], "hour": int(t[11:13]), "temp": _r(temp),
                      "icon": wmo_icon(c, col(hr, "is_day", i) == 0),
                      "precip": wmo_text(c, lang) if hw[1] else "", "wind": _r(col(hr, "wind_speed_10m", i)),
                      "wind_dir": wind_dir(col(hr, "wind_direction_10m", i), lang),
                      "wind_deg": col(hr, "wind_direction_10m", i)})
        if len(strip) >= 25:
            break

    days = []
    for i, d in enumerate(dl.get("time") or []):
        tmax, tmin = col(dl, "temperature_2m_max", i), col(dl, "temperature_2m_min", i)
        if tmax is None or tmin is None:
            continue
        c = col(dl, "weather_code", i)
        dw = WMO.get(c) or ("", None, 0, 0)
        ptype, pint = dw[1], 0
        if ptype == "snow":  # сила осадков дня — по сумме за сутки (код дня — самое сильное явление за сутки)
            s = col(dl, "snowfall_sum", i) or 0
            pint = 1 if s < 2 else (2 if s < 7 else 3)
        elif ptype == "rain":
            s = col(dl, "precipitation_sum", i) or 0
            pint = 1 if s < 3 else (2 if s < 15 else 3)
        days.append({
            "date": d, "tmax": _r(tmax), "tmin": _r(tmin),
            "icon": wmo_icon(c, False, ptype, pint),
            "cloud": "" if ptype else wmo_text(c, lang), "precip": wmo_text(c, lang) if ptype else "",
            "ptype": ptype, "pint": pint,
            "wind_max": _r(col(dl, "wind_speed_10m_max", i)), "gust_max": _r(col(dl, "wind_gusts_10m_max", i)),
            "wind_dir": wind_dir(col(dl, "wind_direction_10m_dominant", i), lang),
            "wind_deg": col(dl, "wind_direction_10m_dominant", i),
            "pressure": None, "humidity": _r(col(dl, "relative_humidity_2m_mean", i)),
        })
    if len(days) < 3:
        raise ParseError("too few forecast days: %d" % len(days))
    return {
        "ok": True, "stale": False, "error": "",
        "place": om.get("name") or "", "region": om.get("region") or om.get("country") or "",
        "city": om_city_id(om), "lang": lang,
        "source": OM_SOURCE, "source_url": OM_SITE,
        "updated": now.isoformat(timespec="seconds"), "updated_ts": int(now.timestamp()),
        "city_date": days[0]["date"],
        "lat": om["lat"], "lon": om["lon"],
        "tz": clean_text(feed.get("timezone"), 60), "utc_offset": feed.get("utc_offset_seconds"),
        "current": current, "days": days, "hourly": strip,
    }


def om_load(cfg, lang, now):
    om = cfg.get("om_city")
    if not om:
        raise ValueError("no city chosen")
    om_refresh_names(cfg, lang)
    feed = json.loads(fetch_raw(OM_FC_URL % (om["lat"], om["lon"])))
    return om_build(feed, now, cfg["om_city"], lang)


# ---------- ввод/вывод ----------

class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Каждый переход по редиректу проходит ту же проверку адреса, что и первый запрос."""
    def __init__(self, check):
        self.check = check

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.check(urllib.parse.urljoin(req.full_url, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_checked(req, check, timeout=25):
    check(req.full_url)
    return urllib.request.build_opener(_CheckedRedirect(check)).open(req, timeout=timeout)


def rp5_url_ok(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https") or not HOST_RE.match(u.hostname or ""):
        raise ValueError("redirect to a non-rp5 address")


# Общий срок фазы предупреждений (в секундах монотонного времени); None — без общего срока.
_deadline = None


def net_timeout():
    if _deadline is None:
        return 25
    left = _deadline - time.monotonic()
    if left <= 0:
        raise TimeoutError("alerts time limit exceeded")
    return min(25, left)


def fetch(url, lang):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "%s,en;q=0.5" % SITE_TO_ISO.get(lang, lang),
        "Accept-Encoding": "gzip",  # 26 КБ вместо 514 КБ: быстрее и легче для сайта
    })
    with open_checked(req, rp5_url_ok) as r:
        raw = r.read(MAX_DOWNLOAD + 1)
        if len(raw) > MAX_DOWNLOAD:
            raise ValueError("response from the site is too large")
        if r.headers.get("Content-Encoding") == "gzip":
            d = gzip.GzipFile(fileobj=io.BytesIO(raw))
            raw = d.read(MAX_HTML + 1)
            if len(raw) > MAX_HTML:
                raise ValueError("response from the site is too large")
        return raw.decode("utf-8", "replace"), r.geturl()


def load_and_build(city_input, lang, now):
    """Загружает страницу и собирает данные. Возвращает (данные, канонический адрес города)."""
    city, page = normalize_url(city_input), page_lang(lang)
    text, final = fetch(page_url(city, page), page)
    soup = parse_html(text)
    canon = canonical_city(soup, final)
    # адрес был вида «Погода_в_…» (язык определяется названием): перезапрашиваем по номеру
    # на нужном языке, если номер нашёлся
    got_lang = (soup.find("html") or {}).get("lang") or ""
    if canon != city and got_lang != page and re.fullmatch(r"https://[^/]+/\d+", canon):
        text, final = fetch(page_url(canon, page), page)
        soup = None
    return build(text, now, canon, lang, final, soup), canon


def read_old(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_atomic(path, data):
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def lock():
    """Один запуск за раз (таймер и смена города из виджета не должны писать файлы одновременно)."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    f = open(os.path.join(CACHE_DIR, ".lock"), "w")
    fcntl.flock(f, fcntl.LOCK_EX)  # снимется при выходе из процесса
    return f


def is_offline(e):
    """Сети нет (DNS не отвечает, нет маршрута) — запрос до сайта не дошёл. Ответы сайта сюда не относятся."""
    if isinstance(e, urllib.error.HTTPError):
        return False
    if isinstance(e, urllib.error.URLError):
        e = e.reason
    if isinstance(e, socket.gaierror):
        return True
    return isinstance(e, OSError) and e.errno in (
        errno.ENETUNREACH, errno.ENETDOWN, errno.EHOSTUNREACH, errno.EADDRNOTAVAIL)


def suspended_s():
    """Сколько секунд с загрузки компьютер провёл во сне (BOOTTIME считает сон, MONOTONIC — нет)."""
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.clock_gettime(time.CLOCK_MONOTONIC)


def load_waiting_net(city, lang, cfg=None):
    """Загрузка (rp5 или Open-Meteo), но если сети нет — ждём её до NET_WAIT секунд, повторяя каждые NET_WAIT_STEP.
    Возвращает (данные, город, время загрузки). Если компьютер уснул посреди запроса (проснулся с закрытой крышкой
    и тут же уснул снова), время запуска уже неверно — загружаем ещё раз со свежим временем."""
    end = time.monotonic() + NET_WAIT
    while True:
        now, slept = datetime.now().astimezone(), suspended_s()
        try:
            if cfg is not None and cfg.get("source") == OM_SOURCE:
                data, canon = om_load(cfg, lang, now), city
            else:
                data, canon = load_and_build(city, lang, now)
            if suspended_s() - slept > SLEEP_GAP and time.monotonic() < end:
                print("the computer slept during the request, loading again", file=sys.stderr)
                continue
            return data, canon, now
        except Exception as e:
            if not is_offline(e) or time.monotonic() + NET_WAIT_STEP > end:
                raise
            time.sleep(NET_WAIT_STEP)


def retry_time(old):
    """Когда после сбоя можно снова обращаться к сайту (unix-время); 0 — паузы нет."""
    if not old.get("error_ts") or old.get("offline"):
        return 0
    pause = min(MIN_INTERVAL * 2 ** max(int(old.get("error_count") or 1) - 1, 0), ERROR_BACKOFF_MAX)
    return old["error_ts"] + max(pause, int(old.get("retry_after") or 0))  # сервис сам попросил подождать (429/503)


def short_error(e):
    if isinstance(e, (ValueError, ParseError)):
        return str(e)
    if isinstance(e, urllib.error.HTTPError):
        return "the site answered with code %d" % e.code
    if is_offline(e):
        return "no network"
    if isinstance(e, (urllib.error.URLError, OSError)):
        return "no connection to the site"
    return "%s: %s" % (type(e).__name__, e)


# ---------- обзор: мир -> страна -> регион -> пункт ----------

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


# --- COUNTRY_PATHS begin ---
COUNTRY_PATHS = {  # создаёт tools/gen_countries.py; английский адрес страны на rp5: /<значение>
    "AD": "Weather_in_Andorra", "AE": "Weather_in_the_United_Arab_Emirates", "AF": "Weather_in_Afghanistan",
    "AG": "Weather_in_Antigua_and_Barbuda", "AI": "Weather_in_Anguilla", "AL": "Weather_in_Albania",
    "AM": "Weather_in_Armenia", "AO": "Weather_in_Angola", "AQ": "Weather_in_Antarctica",
    "AR": "Weather_in_Argentina", "AS": "Weather_in_American_Samoa", "AT": "Weather_in_Austria",
    "AU": "Weather_in_Australia", "AW": "Weather_in_Aruba", "AZ": "Weather_in_Azerbaijan",
    "BA": "Weather_in_Bosnia_and_Herzegovina", "BB": "Weather_in_Barbados", "BD": "Weather_in_Bangladesh",
    "BE": "Weather_in_Belgium", "BF": "Weather_in_Burkina_Faso", "BG": "Weather_in_Bulgaria",
    "BH": "Weather_in_Bahrain", "BI": "Weather_in_Burundi", "BJ": "Weather_in_Benin", "BM": "Weather_in_Bermuda",
    "BN": "Weather_in_Brunei", "BO": "Weather_in_Bolivia", "BR": "Weather_in_Brazil", "BS": "Weather_in_the_Bahamas",
    "BT": "Weather_in_Bhutan", "BV": "Weather_on_Bouvet_Island", "BW": "Weather_in_Botswana",
    "BY": "Weather_in_Belarus", "BZ": "Weather_in_Belize", "CA": "Weather_in_Canada",
    "CC": "Weather_in_the_Cocos_Islands", "CD": "Weather_in_Congo,_Democratic_Republic",
    "CF": "Weather_in_the_Central_African_Republic", "CG": "Weather_in_Congo,_Republic",
    "CH": "Weather_in_Switzerland", "CI": "Weather_in_Cote_d'Ivoire", "CK": "Weather_in_the_Cook_Islands",
    "CL": "Weather_in_Chile", "CM": "Weather_in_Cameroon", "CN": "Weather_in_China", "CO": "Weather_in_Colombia",
    "CR": "Weather_in_Costa_Rica", "CU": "Weather_in_Cuba", "CV": "Weather_in_Cape_Verde", "CW": "Weather_in_Curacao",
    "CX": "Weather_on_Christmas_Island", "CY": "Weather_in_Cyprus", "CZ": "Weather_in_the_Czech_Republic",
    "DE": "Weather_in_Germany", "DJ": "Weather_in_Djibouti", "DK": "Weather_in_Denmark", "DM": "Weather_in_Dominica",
    "DO": "Weather_in_the_Dominican_Republic", "DZ": "Weather_in_Algeria", "EC": "Weather_in_Ecuador",
    "EE": "Weather_in_Estonia", "EG": "Weather_in_Egypt", "EH": "Weather_in_Western_Sahara",
    "ER": "Weather_in_Eritrea", "ES": "Weather_in_Spain", "ET": "Weather_in_Ethiopia", "FI": "Weather_in_Finland",
    "FJ": "Weather_in_the_Fiji_Islands", "FK": "Weather_in_the_Falkland_Islands",
    "FM": "Weather_in_Micronesia,_Federated_States", "FO": "Weather_in_the_Faroe_Islands", "FR": "Weather_in_France",
    "GA": "Weather_in_Gabon", "GB": "Weather_in_the_UK", "GD": "Weather_in_Grenada", "GE": "Weather_in_Georgia",
    "GF": "Weather_in_French_Guiana", "GG": "Weather_in_Guernsey", "GH": "Weather_in_Ghana",
    "GI": "Weather_in_Gibraltar", "GL": "Weather_in_Greenland", "GM": "Weather_in_Gambia", "GN": "Weather_in_Guinea",
    "GP": "Weather_in_Guadeloupe", "GQ": "Weather_in_Equatorial_Guinea", "GR": "Weather_in_Greece",
    "GS": "Weather_in_South_Georgia_and_the_South_Sandwich_Islands", "GT": "Weather_in_Guatemala",
    "GU": "Weather_in_Guam", "GW": "Weather_in_Guinea-Bissau", "GY": "Weather_in_Guyana",
    "HK": "Weather_in_Hong_Kong", "HN": "Weather_in_Honduras", "HR": "Weather_in_Croatia", "HT": "Weather_in_Haiti",
    "HU": "Weather_in_Hungary", "ID": "Weather_in_Indonesia", "IE": "Weather_in_Ireland", "IL": "Weather_in_Israel",
    "IN": "Weather_in_India", "IO": "Weather_in_the_British_Indian_Ocean_Territory", "IQ": "Weather_in_Iraq",
    "IR": "Weather_in_Iran", "IS": "Weather_in_Iceland", "IT": "Weather_in_Italy", "JE": "Weather_in_Jersey",
    "JM": "Weather_in_Jamaica", "JO": "Weather_in_Jordan", "JP": "Weather_in_Japan", "KE": "Weather_in_Kenya",
    "KG": "Weather_in_Kyrgyzstan", "KH": "Weather_in_Cambodia", "KI": "Weather_in_Kiribati",
    "KM": "Weather_in_the_Comoros", "KN": "Weather_in_Saint_Kitts_and_Nevis", "KP": "Weather_in_North_Korea",
    "KR": "Weather_in_South_Korea", "KW": "Weather_in_Kuwait", "KY": "Weather_in_the_Cayman_Islands",
    "KZ": "Weather_in_Kazakhstan", "LA": "Weather_in_Laos", "LB": "Weather_in_Lebanon",
    "LC": "Weather_in_Saint_Lucia", "LI": "Weather_in_Liechtenstein", "LK": "Weather_in_Sri_Lanka",
    "LR": "Weather_in_Liberia", "LS": "Weather_in_Lesotho", "LT": "Weather_in_Lithuania",
    "LU": "Weather_in_Luxembourg", "LV": "Weather_in_Latvia", "LY": "Weather_in_Libya", "MA": "Weather_in_Morocco",
    "MC": "Weather_in_Monaco", "MD": "Weather_in_Moldova", "ME": "Weather_in_Montenegro",
    "MG": "Weather_in_Madagascar", "MH": "Weather_in_the_Marshall_Islands", "MK": "Weather_in_Macedonia",
    "ML": "Weather_in_Mali", "MM": "Weather_in_Myanmar", "MN": "Weather_in_Mongolia", "MO": "Weather_in_Macau",
    "MQ": "Weather_in_Martinique", "MR": "Weather_in_Mauritania", "MS": "Weather_in_Montserrat",
    "MT": "Weather_in_Malta", "MU": "Weather_in_Mauritius", "MV": "Weather_in_the_Maldives",
    "MW": "Weather_in_Malawi", "MX": "Weather_in_Mexico", "MY": "Weather_in_Malaysia", "MZ": "Weather_in_Mozambique",
    "NA": "Weather_in_Namibia", "NC": "Weather_in_New_Caledonia", "NE": "Weather_in_Niger",
    "NF": "Weather_on_Norfolk_Island", "NG": "Weather_in_Nigeria", "NI": "Weather_in_Nicaragua",
    "NL": "Weather_in_the_Netherlands", "NO": "Weather_in_Norway", "NP": "Weather_in_Nepal", "NR": "Weather_in_Nauru",
    "NU": "Weather_in_Niue", "NZ": "Weather_in_New_Zealand", "OM": "Weather_in_Oman", "PA": "Weather_in_Panama",
    "PE": "Weather_in_Peru", "PF": "Weather_in_French_Polynesia", "PG": "Weather_in_Papua_New_Guinea",
    "PH": "Weather_in_the_Philippines", "PK": "Weather_in_Pakistan", "PL": "Weather_in_Poland",
    "PM": "Weather_in_Saint_Pierre_and_Miquelon", "PN": "Weather_in_the_Pitcairn_Islands",
    "PR": "Weather_in_Puerto_Rico", "PT": "Weather_in_Portugal", "PW": "Weather_in_Palau",
    "PY": "Weather_in_Paraguay", "QA": "Weather_in_Qatar", "RE": "Weather_in_Reunion", "RO": "Weather_in_Romania",
    "RS": "Weather_in_Serbia", "RU": "Weather_in_Russia", "RW": "Weather_in_Rwanda", "SA": "Weather_in_Saudi_Arabia",
    "SB": "Weather_in_Solomon_Islands", "SC": "Weather_in_Seychelles", "SD": "Weather_in_Sudan",
    "SE": "Weather_in_Sweden", "SG": "Weather_in_Singapore", "SH": "Weather_in_Saint_Helena",
    "SI": "Weather_in_Slovenia", "SJ": "Weather_in_Svalbard", "SK": "Weather_in_Slovakia",
    "SL": "Weather_in_Sierra_Leone", "SM": "Weather_in_San_Marino", "SN": "Weather_in_Senegal",
    "SO": "Weather_in_Somalia", "SR": "Weather_in_Suriname", "SS": "Weather_in_South_Sudan",
    "ST": "Weather_in_Sao_Tome_and_Principe", "SV": "Weather_in_El_Salvador", "SX": "Weather_in_Sint_Maarten",
    "SY": "Weather_in_Syria", "SZ": "Weather_in_eSwatini_(Swaziland)",
    "TC": "Weather_in_the_Turks_and_Caicos_Islands", "TD": "Weather_in_Chad",
    "TF": "Weather_in_the_French_Southern_and_Antarctic_Lands", "TG": "Weather_in_Togo", "TH": "Weather_in_Thailand",
    "TJ": "Weather_in_Tajikistan", "TK": "Weather_in_Tokelau", "TL": "Weather_in_East_Timor",
    "TM": "Weather_in_Turkmenistan", "TN": "Weather_in_Tunisia", "TO": "Weather_in_Tonga", "TR": "Weather_in_Turkey",
    "TT": "Weather_in_Trinidad_and_Tobago", "TV": "Weather_in_Tuvalu", "TW": "Weather_in_Taiwan",
    "TZ": "Weather_in_Tanzania", "UA": "Weather_in_Ukraine", "UG": "Weather_in_Uganda", "US": "Weather_in_the_USA",
    "UY": "Weather_in_Uruguay", "UZ": "Weather_in_Uzbekistan", "VA": "Weather_in_Vatican",
    "VC": "Weather_in_Saint_Vincent_and_the_Grenadines", "VE": "Weather_in_Venezuela",
    "VG": "Weather_in_the_British_Virgin_Islands", "VI": "Weather_in_the_Virgin_Islands", "VN": "Weather_in_Vietnam",
    "VU": "Weather_in_Vanuatu", "WF": "Weather_in_Wallis_and_Futuna", "WS": "Weather_in_Samoa",
    "YE": "Weather_in_Yemen", "YT": "Weather_in_Mayotte", "ZA": "Weather_in_South_Africa", "ZM": "Weather_in_Zambia",
    "ZW": "Weather_in_Zimbabwe",
}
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


# ---------- местоположение по IP (для поездок; только если пользователь включил auto_location) ----------
# Наружу: один запрос к free.freeipapi.com (сервис видит IP и, по своей политике, пишет журнал запросов) — не чаще раза
# в LOC_EVERY или при смене сети (другой шлюз). Город ищется в английских списках rp5 по названию (поиск rp5 закрыт),
# найденный пункт сверяется по расстоянию с координатами из IP. Координаты никуда не отправляются.

LOC_URL = "https://free.freeipapi.com/api/v1/json/"
LOC_PATH = os.path.join(CACHE_DIR, "location.json")
LOC_EVERY = 6 * 3600      # без смены сети — не чаще раза в 6 ч
LOC_RETRY = 3600          # после сбоя сервиса — через час
LOC_BROWSE_MAX = 8        # запросов обзора rp5 на один поиск (с паузой, кэш 7 дней)
LOC_KM_NAME = 60          # найденный по названию пункт должен быть ближе
LOC_KM_REGION = 80        # главный пункт региона (запасной вариант)


def network_fp():
    """Отпечаток сети без запросов наружу: адрес и MAC шлюза по умолчанию (другой роутер — другая сеть)."""
    try:
        with open("/proc/net/route") as f:
            for line in f.readlines()[1:]:
                x = line.split()
                if len(x) > 2 and x[1] == "00000000" and x[2] != "00000000":
                    gw = socket.inet_ntoa(bytes.fromhex(x[2])[::-1])
                    break
            else:
                return ""
        mac = ""
        with open("/proc/net/arp") as f:
            for line in f.readlines()[1:]:
                y = line.split()
                if y and y[0] == gw and len(y) > 3:
                    mac = y[3]
        return gw + "|" + mac
    except (OSError, ValueError):
        return ""


def _loc_norm(name):
    name = re.split(r"\s*[(/,]", name or "")[0]  # «Munich (airport)», «Berlin / Dahlem» → основа названия
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", name)


def rp5_candidates(cc, region, name, now):
    """Пункты rp5 для города из IP: [(адрес, "name"|"region")], сначала совпадения по названию."""
    slug = COUNTRY_PATHS.get((cc or "").upper())
    want, wreg = _loc_norm(name), _loc_norm(region)
    if not slug or not want:
        return []
    budget = [LOC_BROWSE_MAX]
    found, fallback = [], []

    def get(path):
        if budget[0] <= 0:
            return []
        budget[0] -= 1
        return browse(path, "en", now).get("items") or []

    def scan(items):
        for it in items:
            pts = ([{"name": it["name"], "city": it["city"]}] if it.get("city") and not it.get("path") else [])
            for pl in pts + (it.get("places") or []):
                if pl.get("city") and _loc_norm(pl["name"]) == want:
                    # «Munich» раньше, чем «Munich (airport)»
                    found.append((0 if "(" not in pl["name"] else 1, pl["city"]))

    items = get("/" + slug)
    scan(items)
    if not found and wreg:
        regs = [it for it in items if it.get("path") and (_loc_norm(it["name"]) == wreg
                or (len(wreg) > 3 and (wreg in _loc_norm(it["name"]) or _loc_norm(it["name"]) in wreg)))]
        for r in regs[:1]:
            sub = get(r["path"])
            scan(sub)
            for s2 in [x for x in sub if x.get("path")]:
                if found or budget[0] <= 0:
                    break
                scan(get(s2["path"]))
            if r.get("city"):
                fallback.append(r["city"])
    out, seen = [], set()
    for _, u in sorted(found):
        if u not in seen:
            seen.add(u)
            out.append((u, "name"))
    for u in fallback:
        if u not in seen:
            seen.add(u)
            out.append((u, "region"))
    return out


def try_locate(cfg, now, force=False):
    """Определяет место по IP, когда пора. Возвращает (данные, канонический адрес) найденного пункта или None.
    Состояние и итог — в location.json (его показывает виджет)."""
    st = read_old(LOC_PATH) or {}
    fp = network_fp()
    ts = now.timestamp()
    new_net = fp != st.get("fp")
    if not force:
        if st.get("error_ts") and ts - st["error_ts"] < LOC_RETRY and not new_net:
            return None
        if not new_net and ts - (st.get("ts") or 0) < LOC_EVERY:
            return None
    try:
        g = json.loads(fetch_raw(LOC_URL))
        lat, lon = float(g["latitude"]), float(g["longitude"])
        cc, name, region = str(g.get("countryCode") or ""), str(g.get("cityName") or ""), str(g.get("regionName") or "")
    except Exception as e:
        if not is_offline(e):  # «нет сети» (например, сразу после сна) — попробуем при следующем запуске
            write_atomic(LOC_PATH, dict(st, fp=fp, error_ts=int(ts), error=short_error(e)))
        raise
    res = {"fp": fp, "ts": int(ts), "cc": cc, "name": name, "region": region, "lat": round(lat, 2), "lon": round(lon, 2),
           "found": False, "city": ""}
    if cfg.get("source") == OM_SOURCE:
        return locate_om(cfg, st, res, str(g.get("countryName") or ""), now)
    # то же место, что и в прошлый раз, и город уже стоит — ничего не ищем
    if (st.get("found") and st.get("cc") == cc and st.get("name") == name and st.get("city")
            and st["city"] == cfg.get("city")):
        res.update(found=True, city=st["city"], km=st.get("km"), place=st.get("place"))
        write_atomic(LOC_PATH, res)
        return None
    try:
        cands = rp5_candidates(cc, region, name, now)
        for url, kind in cands[:3]:
            data, canon = load_and_build(url, cfg["lang"], now)
            if data.get("lat") is None:
                continue
            km = haversine(lat, lon, data["lat"], data["lon"])
            if km <= (LOC_KM_NAME if kind == "name" else LOC_KM_REGION):
                res.update(found=True, city=canon, km=round(km), place=data.get("place", ""), kind=kind)
                write_atomic(LOC_PATH, res)
                return data, canon
    except Exception as e:
        res.update(error=short_error(e))
    write_atomic(LOC_PATH, res)
    return None


def locate_om(cfg, st, res, country, now):
    """Поездки при источнике Open-Meteo: пункт геокодера с тем же названием рядом с местом по IP,
    иначе — сами координаты по IP с названием от сервиса IP."""
    if (st.get("found") and st.get("cc") == res["cc"] and st.get("name") == res["name"] and st.get("city")
            and st["city"] == current_city(cfg)):
        res.update(found=True, city=st["city"], km=st.get("km"), place=st.get("place"), kind=st.get("kind"))
        write_atomic(LOC_PATH, res)
        return None
    lang, om, kind, km = cfg["lang"], None, "coords", 0
    try:
        if res["name"]:
            best = None
            for it in om_search(res["name"], lang)["items"]:
                d = haversine(res["lat"], res["lon"], it["lat"], it["lon"])
                if (not res["cc"] or it["cc"] == res["cc"].upper()) and d <= LOC_KM_NAME and (best is None or d < best[0]):
                    best = (d, it)
            if best:
                om, kind, km = om_city_from_id(best[1]["id"], lang), "name", round(best[0])
    except Exception as e:
        print("location search error:", short_error(e), file=sys.stderr)
    if om is None:
        om = {"id": None, "lat": res["lat"], "lon": res["lon"], "name": res["name"], "region": res["region"],
              "country": country, "cc": res["cc"].upper(), "lang": lang,
              "en": {"name": res["name"], "region": res["region"], "country": country}}
    cfg["om_city"] = om
    save_config(cfg)
    try:
        data = om_load(cfg, lang, now)
    except Exception as e:
        res.update(error=short_error(e))
        write_atomic(LOC_PATH, res)
        return None
    res.update(found=True, city=data["city"], km=km, place=data["place"], kind=kind)
    write_atomic(LOC_PATH, res)
    return data, data["city"]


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


# ---------- предупреждения: MeteoAlarm, землетрясения USGS, расчёт по прогнозу ----------
# Ленты скачиваются целиком, отбор по городу делается здесь же: наружу уходит только страна
# (имя ленты MeteoAlarm); координаты города никуда не отправляются.

ALERT_SOURCES = ("ma", "quake", "fc")
ALERTS_PATH = os.path.join(CACHE_DIR, "alerts.json")
GEO_PATH = os.path.join(CACHE_DIR, "geo.json")
MA_ATOM = "https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-%s"
MA_JSON = "https://feeds.meteoalarm.org/api/v1/warnings/feeds-%s"  # тексты на всех языках внутри, CAP-файлы не нужны
MA_STATE = os.path.join(CACHE_DIR, "meteoalarm.json")   # по стране: выбранная лента, размеры, подходящие записи
MA_CAP_CACHE = os.path.join(CACHE_DIR, "meteoalarm_cap.json")  # тексты предупреждений по адресу и языку
# Ленты MeteoAlarm без сжатия и без ETag/Last-Modified: экономим частотой и выбором более лёгкой ленты.
# Частота зависит от обстановки: спокойно — реже; есть предупреждение MeteoAlarm или прогноз опасной погоды — как таймер.
MA_CALM = 55 * 60          # спокойно: раз в час (таймер — каждые 30 мин, 5 мин — запас на разброс запуска)
MA_CALM_MID = 115 * 60     # спокойно и лента ≥ MA_MID: раз в 2 ч
MA_ACTIVE_BIG = 55 * 60    # тревожно и лента ≥ MA_BIG: раз в час (лента меньше — при каждом обновлении)
MA_MID = 300 * 1024
MA_BIG = 1024 * 1024
MA_PROBE_EVERY = 7 * 86400  # раз в неделю сравнивать размеры Atom и JSON (запросы HEAD, ленты не скачиваются)
MA_NONE_EVERY = 86400       # у страны нет ленты (404) — спрашивать снова через сутки
USGS_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"
FEED_HOSTS = ("feeds.meteoalarm.org", "earthquake.usgs.gov", "severeweather.wmo.int", "api.weather.gov",
              "api.open-meteo.com", "geocoding-api.open-meteo.com", "www.dwd.de", "www.meteo.md")
MAX_FEED = 8 * 1024 * 1024
# слаги лент MeteoAlarm, не совпадающие с английским названием страны на rp5
MA_SLUGS = {"czech-republic": "czechia", "north-macedonia": "republic-of-north-macedonia",
            "macedonia": "republic-of-north-macedonia", "bosnia-and-herzegovina": "bosnia-herzegovina",
            "uk": "united-kingdom", "great-britain": "united-kingdom", "the-netherlands": "netherlands",
            "republic-of-moldova": "moldova"}
SITE_TO_ISO = {"ua": "uk", "cn": "zh"}
# пороги расчёта по прогнозу (м/с, °C)
TH_WIND = 15.0
TH_GUST = 20.0
TH_SWING = 8.0       # разница средней суточной температуры соседних дней
TH_HEAT = 35.0
TH_FROST = -20.0
# землетрясения: (радиус км, магнитуда от)
QUAKE_RULES = ((300, 4.0), (1000, 6.0))
QUAKE_MAX_AGE = 24 * 3600


def feed_url_ok(url, any_host=False):
    """Только https; свои ленты — с известных хостов; ленты каталога ВМО (any_host) — с любого публичного имени хоста
    (не IP-адрес, не localhost, имя не должно указывать на частный, loopback или служебный адрес)."""
    u = urllib.parse.urlsplit(url)
    host = (u.hostname or "").lower()
    if u.scheme != "https" or not host:
        raise ValueError("feed host is not allowed")
    if not any_host:
        if host not in FEED_HOSTS:
            raise ValueError("feed host is not allowed")
        return
    if (host == "localhost" or "." not in host or re.fullmatch(r"[0-9.]+|[0-9a-f:]+", host)
            or host.endswith((".local", ".internal", ".lan"))):
        raise ValueError("feed host is not allowed")
    try:
        infos = socket.getaddrinfo(host, u.port or 443, proto=socket.IPPROTO_TCP)
    except OSError:
        raise ValueError("feed host does not resolve")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            raise ValueError("feed host is not allowed")


def fetch_raw(url, any_host=False, raw=False):
    """HTTPS-загрузка с пределами размера и проверкой каждого перехода (см. feed_url_ok).
    raw=True — вернуть байты (для XML: кодировку определяет сам разборщик)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*",
                                               "Accept-Encoding": "gzip"})
    with open_checked(req, lambda x: feed_url_ok(x, any_host), net_timeout()) as r:
        data = r.read(MAX_FEED + 1)
        if len(data) > MAX_FEED:
            raise ValueError("feed is too large")
        if r.headers.get("Content-Encoding") == "gzip":
            data = gzip.GzipFile(fileobj=io.BytesIO(data)).read(MAX_FEED * 2 + 1)
            if len(data) > MAX_FEED * 2:
                raise ValueError("feed is too large")
    return data if raw else data.decode("utf-8", "replace")


def fetch_json(url):
    return json.loads(fetch_raw(url))


def norm_name(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(mun|municipality|city|district|region|county|raion|rayon)\b\.?", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def clean_text(s, limit):
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", str(s or ""))
    # символы направления текста (RLO/LRO/изоляты и т. п.) позволяют подменить порядок букв в уведомлении
    s = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", s).strip()
    return s[:limit]


# Тип явления для заголовка на языке виджета: коды awareness_type MeteoAlarm и слова из поля event (CAP/NWS).
MA_TYPES = {1: "wind", 2: "snow", 3: "thunder", 4: "fog", 5: "heat", 6: "cold", 7: "coastal",
            8: "fire", 9: "avalanche", 10: "rain", 12: "flood", 13: "rainflood"}
EVENT_WORDS = [  # порядок важен: первое совпадение
    ("rainflood", r"rain.{0,12}flood"), ("avalanche", r"avalanch|лавин"), ("fire", r"fire|пожар"),
    ("thunder", r"thunder|tornado|гроз|смерч"), ("flood", r"flood|паводок|наводн|половод"),
    ("snow", r"snow|ice|icy|blizzard|winter|freezing rain|снег|метел|гололед|гололёд|налипан"),
    ("fog", r"fog|туман"), ("heat", r"heat|high temp|жар|зной"),
    ("cold", r"cold|frost|freez|low temp|wind chill|мороз|холод|замороз"),
    ("coastal", r"coastal|surf|tide|marine|storm surge|high seas|побереж|волнен"),
    ("rain", r"rain|shower|ливн|дожд|осадк"), ("wind", r"wind|gale|storm|hurricane|ветер|ветр|шторм|ураган"),
]


def alert_type(event, params=None):
    for p in params or []:
        if p.get("valueName") == "awareness_type":
            m = re.match(r"\s*(\d+)", str(p.get("value", "")))
            if m and int(m.group(1)) in MA_TYPES:
                return MA_TYPES[int(m.group(1))]
    ev = str(event or "").lower()
    for key, rx in EVENT_WORDS:
        if re.search(rx, ev):
            return key
    return ""


def fix_caps(s):
    """Отрывки КАПСОМ (2+ слова подряд) — строчными; в начале фразы с заглавной. Одиночные сокращения (NWS) не трогаем."""
    parts = re.split(r"([^\W\d_]+)", s)  # нечётные элементы — слова
    i = 1
    while i < len(parts):
        j = i
        while j + 2 < len(parts) and parts[j].isupper() and len(parts[j]) > 1 \
                and re.fullmatch(r"[\s,;:\-]+", parts[j + 1]) and parts[j + 2].isupper() and len(parts[j + 2]) > 1:
            j += 2
        if j > i:
            before = "".join(parts[:i]).rstrip()
            for k in range(i, j + 1, 2):
                parts[k] = parts[k].lower()
            if not before or before[-1] in ".!?":
                parts[i] = parts[i][:1].upper() + parts[i][1:]
        i = j + 2
    return "".join(parts)


def geo_info(city, data, cfg):
    """Английские названия страны/области/города и координаты (кэш geo.json; на en-странице — один раз)."""
    if city.startswith("om:"):  # Open-Meteo: английские названия взяты у геокодера при выборе места
        om = cfg.get("om_city") or {}
        en = om.get("en") or {}
        if not en.get("country"):
            raise ParseError("can't determine the country of the place")
        names = [x for x in (en.get("country"), en.get("region"), en.get("name")) if x]
        de = om.get("de") or {}
        return {"country": en["country"], "region": en.get("region") or "", "place": en.get("name") or "",
                "names": names, "lat": om["lat"], "lon": om["lon"],
                "place_de": de.get("name") or "", "admin2_de": de.get("admin2") or ""}
    cache = read_old(GEO_PATH) or {}
    g = cache.get(city)
    if g and g.get("country") and g.get("lat") is not None:
        if is_germany(g["country"]) and "admin2_de" not in g:
            geo_add_kreis(g)
            cache[city] = g
            write_atomic(GEO_PATH, cache)
        return g
    text, _ = fetch(page_url(city, "en"), "en")
    soup = parse_html(text)
    arrow = soup.find("img", src=re.compile("iconArrow"))
    links = [a.get_text(strip=True) for a in arrow.parent.find_all("a")] if arrow else []
    links = [x.split(" / ")[0] for x in links if x]
    lat, lon = data.get("lat"), data.get("lon")
    if lat is None:
        lat, lon = parse_coords(text)
    if len(links) < 3 or lat is None:
        raise ParseError("can't determine the country and coordinates of the city")
    g = {"country": links[1], "region": links[-2], "place": links[-1], "names": links[1:], "lat": lat, "lon": lon}
    if is_germany(g["country"]):
        geo_add_kreis(g)
    cache[city] = g
    if len(cache) > 20:  # старые города не копим
        cache = {city: g}
    write_atomic(GEO_PATH, cache)
    return g


def parse_time(s):
    try:
        return datetime.fromisoformat(str(s)).timestamp()
    except ValueError:
        return None


def geo_add_kreis(g):
    """Город rp5 в Германии: немецкие названия места и района (Kreis) для ленты DWD — геокодер Open-Meteo по названию
    города (координаты не уходят), ближайший пункт в 30 км. Сбой — без района (останется совпадение по названию города)."""
    try:
        q = urllib.parse.urlencode({"name": g["place"][:80], "count": 10, "format": "json", "language": "de"})
        best = None
        for it in json.loads(fetch_raw(OM_GEO_URL + "search?" + q)).get("results") or []:
            if str(it.get("country_code", "")).upper() != "DE" or it.get("latitude") is None:
                continue
            d = haversine(g["lat"], g["lon"], float(it["latitude"]), float(it["longitude"]))
            if d <= 30 and (best is None or d < best[0]):
                best = (d, it)
        # ничего не нашлось — запоминаем пустые (не спрашивать снова); при сбое ключей нет — спросим в следующий раз
        g["admin2_de"] = clean_text(best[1].get("admin3"), 80) if best else ""  # Kreis — admin3 (admin2 — округ)
        g["place_de"] = clean_text(best[1].get("name"), 80) if best else ""
    except Exception as e:
        print("kreis lookup error:", short_error(e), file=sys.stderr)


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
    return MA_CALM_MID if size >= MA_MID else MA_CALM


def head_size(url):
    """Размер ленты по Content-Length (запрос HEAD, тело не скачивается); None — ленты нет или размер неизвестен."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with open_checked(req, feed_url_ok, net_timeout()) as r:
            n = (r.headers.get("Content-Length") or "").strip()
            return int(n) if n.isdigit() else None
    except urllib.error.HTTPError:
        return None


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
    root = ET.fromstring(_safe(raw))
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
    root = ET.fromstring(_safe(fetch_raw(url, raw=True)))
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
    """active — есть действующее предупреждение MeteoAlarm или прогноз опасной погоды: ленту проверять чаще."""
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


# ---------- Германия: предупреждения прямо от DWD (вместо MeteoAlarm: 21 КБ сжатого вместо 4 МБ) ----------
# Лента warnapp DWD — все районы (Kreise) Германии одним файлом, с Last-Modified: повторный запрос с If-Modified-Since
# при отсутствии изменений даёт пустой ответ 304. Тексты только на немецком. «Quelle: Deutscher Wetterdienst».
DWD_URL = "https://www.dwd.de/DWD/warnungen/warnapp/json/warnings.json"
DWD_CACHE = os.path.join(CACHE_DIR, "dwd.json")
DWD_SITE = "https://www.dwd.de/DE/wetter/warnungen/warnWetter_node.html"
DWD_WORDS = [  # событие DWD (нем.) → тип; порядок важен
    ("thunder", r"gewitter|hagel|tornado"), ("fog", r"nebel"), ("heat", r"hitze|uv"), ("flood", r"tauwetter"),
    ("snow", r"gl[aä]tte|glatteis|schnee|schneeverweh|frost.*gl"), ("cold", r"frost|k[aä]lte"),
    ("rain", r"regen"), ("wind", r"sturm|orkan|b[oö]en|wind"),
]
KREIS_NOISE = re.compile(r"\b(landkreis|stadtkreis|kreisfreie|kreis|stadt|region|district|und|ohne|the|of)\b")


def dwd_type(event):
    ev = str(event or "").lower()
    for key, rx in DWD_WORDS:
        if re.search(rx, ev):
            return key
    return alert_type(event)


def kreis_tokens(name):
    """Значимые слова названия района: «Landkreis Görlitz» → {goerlitz}; умлауты — как в DWD (ö → o)."""
    n = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    n = KREIS_NOISE.sub(" ", n)
    return {w for w in re.split(r"[^a-z0-9]+", n) if len(w) > 2}


def dwd_feed(now):
    """Лента DWD с кэшем на диске: если с прошлого раза не менялась — ответ 304, берём сохранённую."""
    cache = read_old(DWD_CACHE) or {}
    headers = {"User-Agent": USER_AGENT, "Accept": "*/*", "Accept-Encoding": "gzip"}
    if cache.get("last_modified") and cache.get("data") is not None:
        headers["If-Modified-Since"] = cache["last_modified"]
    req = urllib.request.Request(DWD_URL, headers=headers)
    try:
        with open_checked(req, feed_url_ok, net_timeout()) as r:
            raw = r.read(MAX_FEED + 1)
            if len(raw) > MAX_FEED:
                raise ValueError("feed is too large")
            if r.headers.get("Content-Encoding") == "gzip":
                raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read(MAX_FEED * 2 + 1)
                if len(raw) > MAX_FEED * 2:
                    raise ValueError("feed is too large")
            lm = r.headers.get("Last-Modified") or ""
    except urllib.error.HTTPError as e:
        if e.code == 304 and cache.get("data") is not None:
            return cache["data"]
        raise
    text = raw.decode("utf-8", "replace")
    m = re.search(r"\((\{.*\})\)\s*;?\s*$", text, re.S)  # JSONP: warnWetter.loadWarnings({...});
    feed = json.loads(m.group(1) if m else text)
    data = {"warnings": feed.get("warnings") or {}, "time": feed.get("time")}
    write_atomic(DWD_CACHE, {"last_modified": lm, "ts": int(now.timestamp()), "data": data})
    return data


def dwd_alerts(geo, cfg, now):
    """Районы DWD, к которым относится место: по названию района (Kreis, admin2) и самого места."""
    want = set()
    for n in (geo.get("admin2_de"), geo.get("place_de"), geo.get("place")) + tuple(cfg.get("alert_area", [])):
        want |= kreis_tokens(n)
    if not want:
        return [], "ok"
    feed = dwd_feed(now)
    ts = now.timestamp()
    out, seen = [], set()
    for cell, lst in feed["warnings"].items():
        for w in lst or []:
            if not (kreis_tokens(w.get("regionName")) & want):
                continue
            start = (w.get("start") or 0) / 1000 or None
            end = (w.get("end") or 0) / 1000 or None
            if (end is not None and end < ts) or (start is not None and start > ts + 48 * 3600):
                continue
            lvl = int(w.get("level") or 0)
            lvl = 1 if lvl <= 2 else (2 if lvl == 3 else 3)  # DWD: 2 — желтый, 3 — оранжевый, 4–5 — красный
            key = (w.get("event"), w.get("start"), w.get("end"))
            if key in seen:  # одно и то же предупреждение для соседних районов
                continue
            seen.add(key)
            ident = hashlib.sha1(("%s|%s|%s|%s" % (cell, w.get("event"), w.get("start"), w.get("end"))).encode()).hexdigest()[:16]
            out.append({
                "id": "dwd:" + ident, "kind": "official", "source": "dwd", "level": lvl,
                "start": start, "end": end, "event": clean_text(w.get("event"), 60),
                "etype": dwd_type(w.get("event")), "tlang": "de",
                "title": fix_caps(clean_text(w.get("headline") or w.get("event"), 120)),
                "text": fix_caps(clean_text((w.get("description") or "") + " " + (w.get("instruction") or ""), 700)),
                "url": DWD_SITE, "area": clean_text(w.get("regionName"), 80),
            })
    return out, "ok"


def is_germany(country):
    return norm_name(country) in ("germany", "deutschland", "federalrepublicofgermany")


HUB_URL = "https://severeweather.wmo.int/json/sources.json"
HUB_PATH = os.path.join(CACHE_DIR, "alerthub.json")
HUB_TTL = 7 * 86400
CAP_MAX_FETCH = 6      # сколько CAP-файлов читать за запуск
ENTRY_MAX_AGE = 3 * 86400
# Названия стран rp5 (en) -> названия в каталоге ВМО (после norm_name). Сравнение только точное: подстрока давала
# ложные пары (Niger/Nigeria, Sudan/South Sudan, Guinea/Guinea-Bissau, Romania/Oman, Somalia/Mali, Ireland/United Kingdom…).
COUNTRY_ALIAS = {"russia": "russianfederation", "usa": "unitedstatesofamerica", "unitedstates": "unitedstatesofamerica",
                 "uk": "unitedkingdomofgreatbritainandnorthernireland", "southkorea": "republicofkorea",
                 "northkorea": "democraticpeoplesrepublicofkorea",
                 "moldova": "republicofmoldova", "iran": "iranislamicrepublicof", "vietnam": "vietnam",
                 "czechrepublic": "czechia", "czechia": "czechia", "turkey": "turkiye", "laos": "laopeoplesdemocraticrepublic",
                 "syria": "syrianarabrepublic", "tanzania": "unitedrepublicoftanzania", "bolivia": "boliviaplurinationalstateof",
                 "congodemocraticrepublic": "democraticrepublicofthecongo", "congorepublic": "congo",
                 "gambia": "gambiathe", "libya": "libyastateof", "macedonia": "northmacedonia",
                 "netherlands": "netherlandskingdomofthe", "eswatiniswaziland": "eswatini", "hongkong": "hongkongchina",
                 "macau": "macaochina", "easttimor": "timorleste", "curacao": "curacaoandsintmaarten",
                 "sintmaarten": "curacaoandsintmaarten"}
NAME_NOISE = re.compile(r"\b(region|oblast|krai|kray|district|city|republic|province|municipality|county|area)\b")


def hub_sources():
    """Каталог официальных CAP-лент мира (Alert Hub ВМО), кэш на 7 дней."""
    c = read_old(HUB_PATH)
    if c and time.time() - c.get("ts", 0) < HUB_TTL and c.get("sources"):
        return c["sources"]
    try:
        raw = json.loads(fetch_raw(HUB_URL))
    except Exception:
        if c and c.get("sources"):
            return c["sources"]  # каталог недоступен: пользуемся старым
        raise
    out = []
    for x in raw.get("sources", []):
        x = x.get("source", {})
        feeds = [f.strip() for f in str(x.get("capAlertFeed", "")).split(",") if f.strip().startswith("https://")]
        if not feeds or str(x.get("sourceId", "")).endswith("-marine"):
            continue
        names = x.get("byLanguage") or [{}]
        out.append({"id": x.get("sourceId", ""), "country": x.get("countryName", ""), "feeds": feeds,
                    "name": clean_text(names[0].get("name", ""), 100)})
    write_atomic(HUB_PATH, {"ts": int(time.time()), "sources": out})
    return out


def feed_name(s):
    t = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    t = NAME_NOISE.sub(" ", t)
    return re.sub(r"[^a-z0-9]+", "", t)


def country_matches(rp5_country, hub_country):
    a = COUNTRY_ALIAS.get(norm_name(rp5_country), norm_name(rp5_country))
    b = norm_name(hub_country)
    return bool(a and b) and a == b


def pick_feed(feeds, lang):
    for want in ("/en/", "-en", "/en.", "_en"):  # английский: имена в нём совпадают с английскими названиями rp5
        for f in feeds:
            if want in f:
                return f
    return feeds[0]


SAFE_XML = re.compile(rb"<!(DOCTYPE|ENTITY)", re.I)


def cap_xml(url):
    return ET.fromstring(_safe(fetch_raw(url, any_host=True, raw=True)))


def xtag(e):
    return e.tag.rsplit("}", 1)[-1]


def xfind(e, name):
    for c in e.iter():
        if xtag(c) == name:
            return c
    return None


def xtext(e, name):
    c = xfind(e, name)
    return (c.text or "").strip() if c is not None and c.text else ""


def cap_alert_from(url, lang, org, lang_miss=None):
    """Читает один CAP-файл. Для не-английских языков сначала пробует версию /xx/ той же ленты;
    если у ленты такой версии нет (lang_miss — префиксы, где она уже не нашлась), больше не спрашиваем."""
    root = None
    iso = SITE_TO_ISO.get(lang, lang)
    prefix = url.split("/en/", 1)[0]
    if iso != "en" and "/en/" in url and (lang_miss is None or prefix not in lang_miss):
        try:
            root = cap_xml(url.replace("/en/", "/%s/" % iso, 1))
        except Exception:
            root = None
            if lang_miss is not None:
                lang_miss.add(prefix)
    if root is None:
        root = cap_xml(url)
    if xtext(root, "status") not in ("Actual", ""):
        return None
    if xtext(root, "msgType") == "Cancel":
        return None
    infos = [c for c in root if xtag(c) == "info"]
    info = infos[0] if infos else root
    sev = xtext(info, "severity")
    lvl = {"Minor": 1, "Moderate": 1, "Severe": 2, "Extreme": 3}.get(sev, 1)
    web = xtext(info, "web")
    return {
        "id": "cap:" + clean_text(xtext(root, "identifier") or url, 120), "kind": "official", "source": "cap",
        "org": org.split(": ", 1)[-1][:70], "level": lvl,
        "start": parse_time(xtext(info, "onset") or xtext(info, "effective") or xtext(root, "sent")),
        "end": parse_time(xtext(info, "expires")),
        "event": clean_text(xtext(info, "event"), 60),
        "etype": alert_type(xtext(info, "event")),
        "tlang": clean_text(xtext(info, "language") or "en", 10).lower(),
        "title": clean_text(xtext(info, "headline") or xtext(info, "event"), 120),
        "text": fix_caps(clean_text(xtext(info, "description") + " " + xtext(info, "instruction"), 700)),
        "url": clean_text(web, 200) if web.startswith("https://") else "",
    }


def generic_cap_alerts(geo, cfg, now):
    """Официальные предупреждения страны из ленты Alert Hub ВМО (любая страна мира, лучшая попытка).
    Записи ленты отбираются по названиям города/области в тексте (без координат); читаются только подошедшие."""
    srcs = [x for x in hub_sources() if country_matches(geo["country"], x["country"])]
    if not srcs:
        return [], "unsupported"
    names = {feed_name(n) for n in geo["names"][1:]} | {feed_name(n) for n in cfg.get("alert_area", [])}
    names = {n for n in names if len(n) >= 4}
    if not names:
        return [], "ok"
    out, ts = [], now.timestamp()
    cands = []
    feed_err = None
    feed_ok = 0
    for src in srcs:
        # сломанная или недоступная лента не должна отменять остальные ленты страны
        try:
            feed_url = pick_feed(src["feeds"], cfg["lang"])
            root = ET.fromstring(_safe(fetch_raw(feed_url, any_host=True, raw=True)))
        except Exception as ex:
            feed_err = ex
            continue
        feed_ok += 1
        for e in root.iter():
            if xtag(e) not in ("entry", "item"):
                continue
            blob = feed_name(" ".join((c.text or "") for c in e if xtag(c) in ("title", "summary", "description")))
            if not any(n in blob for n in names):
                continue
            upd = parse_time(xtext(e, "updated") or xtext(e, "published"))
            if upd is not None and ts - upd > ENTRY_MAX_AGE:
                continue
            link = ""
            for c in e:
                if xtag(c) == "link":
                    href = c.get("href", "")
                    if c.get("type") == "application/cap+xml" or (not link and href):
                        link = href
                    if c.get("type") == "application/cap+xml":
                        break
            if not link and xfind(e, "link") is not None:
                link = (xfind(e, "link").text or "").strip()
            if link.startswith("https://"):
                cands.append((upd or 0, link, src["name"]))
    if feed_ok == 0 and feed_err is not None:  # упали все ленты — пусть сработает «оставить прежние предупреждения»
        raise feed_err
    cands.sort(reverse=True)
    lang_miss = set()
    for _, link, org in cands[:CAP_MAX_FETCH]:
        try:
            a = cap_alert_from(link, cfg["lang"], org, lang_miss)
        except Exception:
            continue
        if not a or (a["end"] is not None and a["end"] < ts) or (a["start"] or 0) > ts + 48 * 3600:
            continue
        same = next((o for o in out if o["title"] == a["title"] and o["text"] == a["text"]), None)
        if same is None:
            out.append(a)
        else:  # одно и то же предупреждение по соседним дням/районам — одной карточкой на весь период
            same["start"] = min(x for x in (same["start"], a["start"]) if x is not None) if (same["start"] or a["start"]) else None
            same["end"] = max(x for x in (same["end"], a["end"]) if x is not None) if (same["end"] or a["end"]) else None
    return out, "ok"


def _safe(data):
    """Внешние сущности и «бомбы» не разбираем; XML в UTF-16/32 (в нём байтовая проверка бессильна) отвергаем."""
    if SAFE_XML.search(data) or b"\x00" in data[:8] or data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        raise ValueError("unsafe xml")
    return data


NWS_URL = "https://api.weather.gov/alerts/active?point=%.2f,%.2f"


def is_us(country):
    return country_matches(country, "United States of America")


def nws_alerts(geo, now):
    """США: NWS отдаёт оповещения только по точке. Запрос уходит в api.weather.gov с координатами города,
    округлёнными до сотых градуса (~1 км), — только после явного согласия пользователя (alert_precise)."""
    feed = json.loads(fetch_raw(NWS_URL % (geo["lat"], geo["lon"])))
    ts = now.timestamp()
    out = []
    for f in feed.get("features", [])[:10]:
        pr = f.get("properties", {})
        if pr.get("status") != "Actual" or pr.get("messageType") == "Cancel":
            continue
        start = parse_time(pr.get("onset") or pr.get("effective") or pr.get("sent"))
        end = parse_time(pr.get("ends") or pr.get("expires"))
        if (end is not None and end < ts) or (start or 0) > ts + 48 * 3600:
            continue
        lvl = {"Minor": 1, "Moderate": 1, "Severe": 2, "Extreme": 3}.get(pr.get("severity"), 1)
        out.append({
            "id": "nws:" + clean_text(pr.get("id") or f.get("id"), 120), "kind": "official", "source": "cap",
            "org": clean_text(pr.get("senderName") or "NWS", 70), "level": lvl, "start": start, "end": end,
            "event": clean_text(pr.get("event"), 60),
            "etype": alert_type(pr.get("event")), "tlang": "en",
            "title": clean_text(pr.get("headline") or pr.get("event"), 120),
            "text": fix_caps(clean_text((pr.get("description") or "") + " " + (pr.get("instruction") or ""), 700)),
            "url": "https://forecast.weather.gov/MapClick.php?lat=%.2f&lon=%.2f" % (geo["lat"], geo["lon"]),
        })
    return out, "ok"


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def quake_alerts(geo, now):
    feed = fetch_json(USGS_URL)
    out = []
    ts = now.timestamp()
    for f in feed.get("features", []):
        try:
            pr, co = f["properties"], f["geometry"]["coordinates"]
            mag, t = float(pr["mag"]), pr["time"] / 1000.0
            km = haversine(geo["lat"], geo["lon"], co[1], co[0])
        except (KeyError, TypeError, ValueError, IndexError):
            continue
        if ts - t > QUAKE_MAX_AGE or t > ts + 600:
            continue
        if not any(km <= r and mag >= m for r, m in QUAKE_RULES):
            continue
        out.append({
            "id": "q:" + clean_text(f.get("id"), 40), "kind": "quake", "source": "usgs",
            "level": 3 if mag >= 6 else (2 if mag >= 5 else 1), "start": t, "end": t + QUAKE_MAX_AGE,
            "mag": round(mag, 1), "km": int(round(km)), "place": clean_text(pr.get("place"), 100),
            "url": "https://earthquake.usgs.gov/earthquakes/eventpage/%s" % urllib.parse.quote(str(f.get("id", "")), safe="")
                   if re.fullmatch(r"[A-Za-z0-9]+", str(f.get("id", ""))) else "",
        })
    out.sort(key=lambda x: -x["start"])
    return out[:5]


def forecast_alerts(data, now):
    """Резкие явления по прогнозу rp5 на ближайшие трое суток (язык текста выбирает виджет)."""
    out = []
    days = data.get("days") or []
    ts = now.timestamp()

    def day_span(iso):
        try:
            d0 = datetime.fromisoformat(iso).replace(tzinfo=now.tzinfo).timestamp()
        except ValueError:
            return None, None
        return d0, d0 + 86400

    def add(kind, iso, level, **vals):
        st, en = day_span(iso)
        if st is None or en < ts:
            return
        out.append({"id": "fc:%s:%s" % (kind, iso), "kind": kind, "source": "forecast",
                    "level": level, "start": st, "end": en, "date": iso,
                    "url": data.get("source_url") or "", **vals})

    for i, d in enumerate(days[:4]):
        wind = max([x for x in (d.get("wind_max"), d.get("gust_max")) if x is not None] or [0])
        if (d.get("gust_max") or 0) >= TH_GUST or (d.get("wind_max") or 0) >= TH_WIND:
            add("wind", d["date"], 3 if wind >= 25 else 2, v=wind, w=d.get("wind_max"), g=d.get("gust_max"))
        if d.get("tmax") is not None and d["tmax"] >= TH_HEAT:
            add("heat", d["date"], 2 if d["tmax"] >= 38 else 1, v=d["tmax"], hi=d["tmax"], lo=d.get("tmin"))
        if d.get("tmin") is not None and d["tmin"] <= TH_FROST:
            add("frost", d["date"], 2 if d["tmin"] <= -25 else 1, v=d["tmin"], hi=d.get("tmax"), lo=d["tmin"])
        if d.get("pint", 0) >= 3 and d.get("ptype") in ("rain", "snow"):
            add(d["ptype"], d["date"], 1)
        if i > 0 and None not in (d.get("tmax"), d.get("tmin"), days[i - 1].get("tmax"), days[i - 1].get("tmin")):
            m1 = (d["tmax"] + d["tmin"]) / 2.0
            m0 = (days[i - 1]["tmax"] + days[i - 1]["tmin"]) / 2.0
            if abs(m1 - m0) >= TH_SWING:
                add("swing", d["date"], 2 if abs(m1 - m0) >= 12 else 1, v=int(round(m1 - m0)),
                    t0=int(round(m0)), t1=int(round(m1)))
    return out


def update_alerts(data, cfg, now):
    """Обёртка: вся фаза предупреждений укладывается в общий срок ALERTS_DEADLINE секунд."""
    global _deadline
    _deadline = time.monotonic() + ALERTS_DEADLINE
    try:
        return _update_alerts(data, cfg, now)
    finally:
        _deadline = None


def _update_alerts(data, cfg, now):
    """Собирает alerts.json. Сбой одного источника не мешает остальным: его прежние записи остаются."""
    old = read_old(ALERTS_PATH) or {}
    old_items = old.get("items", []) if old.get("city") == data.get("city") else []
    status, items = {}, []
    src = cfg.get("alert_sources", [])
    ts = now.timestamp()

    def keep(source):
        return [i for i in old_items if i.get("source") == source and (i.get("end") or 0) > ts]

    # «Тревожно»: действует предупреждение MeteoAlarm или прогноз обещает опасную погоду в ближайшие 48 ч —
    # тогда ленту MeteoAlarm проверяем при каждом обновлении, иначе реже (ma_interval). Считается локально.
    fc_items = forecast_alerts(data, now)
    ma_active = bool(keep("meteoalarm")) or any((a.get("start") or 0) < ts + 48 * 3600 for a in fc_items)

    geo = None
    if "ma" in src or "quake" in src:
        try:
            geo = geo_info(data["city"], data, cfg)
        except Exception as e:
            status["geo"] = short_error(e)
    if "ma" in src:
        if geo:
            try:
                if is_us(geo["country"]):
                    # США: без согласия на отправку координат официальных предупреждений нет
                    got, st = nws_alerts(geo, now) if cfg.get("alert_precise") else ([], "needs_coords")
                elif is_germany(geo["country"]):
                    # Германия: лента DWD (21 КБ, 304 без изменений) вместо 4 МБ MeteoAlarm
                    try:
                        got, st = dwd_alerts(geo, cfg, now)
                        st = "dwd:" + st
                    except Exception:
                        items += keep("dwd")
                        raise
                else:
                    got, st = meteoalarm_alerts(geo, cfg, now, ma_active)
                if st == "unsupported" and not is_us(geo["country"]):  # не европейская страна MeteoAlarm: общий каталог Alert Hub
                    got, st = generic_cap_alerts(geo, cfg, now)
                    st = st if st == "unsupported" else "cap:" + st
                items += got
                status["meteoalarm"] = st
            except Exception as e:
                items += keep("meteoalarm") + keep("cap")
                status["meteoalarm"] = "error: " + short_error(e)
        else:
            items += keep("meteoalarm") + keep("cap")
    if "quake" in src:
        if geo:
            try:
                items += quake_alerts(geo, now)
                status["usgs"] = "ok"
            except Exception as e:
                items += keep("usgs")
                status["usgs"] = "error: " + short_error(e)
        else:
            items += keep("usgs")
    if "fc" in src:
        items += fc_items
        status["forecast"] = "ok"
    items = [i for i in items if (i.get("end") or ts + 1) > ts]
    items.sort(key=lambda i: (-i["level"], i.get("start") or 0))
    write_atomic(ALERTS_PATH, {"city": data.get("city"), "updated_ts": int(ts), "sources": src,
                               "precise": bool(cfg.get("alert_precise")), "status": status, "items": items})
    return items


def try_alerts(data, cfg, now):
    """Предупреждения — дополнение: любой их сбой не должен ломать обновление погоды."""
    try:
        update_alerts(data, cfg, now)
    except Exception as e:
        print("alerts error:", short_error(e), file=sys.stderr)


def main():
    ap = argparse.ArgumentParser()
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
    ap.add_argument("--verify-amm", type=int)  # номер района meteo.md — раз в сутки запоминать его прогноз; 0 — нет
    ap.add_argument("--verify-report", action="store_true")  # пересчитать точность прогноза и вывести таблицу
    ap.add_argument("--alerts", action="store_true")  # пересчитать предупреждения по текущим данным
    ap.add_argument("--user-langs", action="store_true")  # переводы из папки пользователя — JSON для виджета
    ap.add_argument("--check-lang")  # проверить файл перевода
    a = ap.parse_args()
    if a.user_langs:
        print(json.dumps(user_langs(), ensure_ascii=False))
        return 0
    if a.check_lang:
        return check_lang(a.check_lang)
    now = datetime.now().astimezone()
    if a.check is None and a.browse is None and a.home_country is None and a.search is None:
        _lock = lock()  # noqa: F841 — держим до конца процесса; настройки читаем уже под замком
    cfg = load_config()

    if a.home_country is not None:
        try:
            res = home_country(a.home_country, page_lang(ui_lang(a.lang) if a.lang else cfg["lang"]))
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if a.search is not None:
        try:
            res = om_search(a.search, ui_lang(a.lang) if a.lang else cfg["lang"]) if a.search.strip() \
                else {"ok": True, "items": []}
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    # обзор списков сайта: ничего не меняет в настройках, результат — JSON в stdout
    if a.browse is not None:
        try:
            res = browse(a.browse, page_lang(ui_lang(a.lang) if a.lang else cfg["lang"]), now)
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    # только проверка страницы: ничего не пишем, результат — JSON в stdout
    if a.check is not None:
        try:
            d, canon = load_and_build(a.check, ui_lang(a.lang) if a.lang else cfg["lang"], now)
            res = {"ok": True, "place": d["place"], "region": d["region"],
                   "temp": d["current"]["temp"], "city": canon}
        except Exception as e:
            res = {"ok": False, "error": short_error(e)}
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if a.verify_report:
        try_verify_metrics(cfg["city"], cfg, now)
        print(verify_report(compute_verify(cfg["city"], now)))
        return 0

    old = read_old(a.out)
    lang_changed = False
    if a.lang:
        new_lang = ui_lang(a.lang)
        lang_changed = new_lang != cfg["lang"]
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
        try_verify_metrics(cfg["city"], cfg, now)  # виджет сразу видит новое состояние
        print("verify: %s, models: %s" % ("on" if cfg["verify"] else "off", "on" if cfg["verify_models"] else "off"))
        return 0
    if a.verify_amm is not None:
        cfg["verify_amm"] = amm_cfg({"city": cfg["city"], "id": a.verify_amm})
        save_config(cfg)
        try_verify_metrics(current_city(cfg), cfg, now)  # виджет сразу видит новое состояние
        print("meteo.md: %s" % (cfg["verify_amm"]["id"] if cfg["verify_amm"] else "off"))
        return 0
    if a.alert_sources is not None:
        cfg["alert_sources"] = [x for x in a.alert_sources.split(",") if x in ALERT_SOURCES]
        save_config(cfg)
        a.alerts = a.alerts or a.city is None  # при смене города предупреждения пересчитает сама смена

    if a.alerts and a.city is None:
        if old and old.get("current") and old.get("city") == current_city(cfg):
            try:
                n = len(update_alerts(old, cfg, now))
            except Exception as e:
                print("alerts error:", short_error(e), file=sys.stderr)
                return 1
            print("alerts: %d" % n)
        return 0

    # место Open-Meteo: сначала названия и прогноз, и только потом запоминаем (как и город rp5)
    if a.om_city is not None:
        try:
            om = om_city_arg(a.om_city, cfg, read_old(a.out))
            trial = dict(cfg, om_city=om, source=OM_SOURCE)
            data = om_load(trial, cfg["lang"], now)
        except Exception as e:
            print("error:", short_error(e), file=sys.stderr)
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

    # смена города: сначала проверяем страницу, и только потом запоминаем город
    if a.city is not None:
        try:
            data, canon = load_and_build(a.city, cfg["lang"], now)
        except Exception as e:
            print("error:", short_error(e), file=sys.stderr)
            return 2
        cfg["city"] = canon
        cfg["source"] = "rp5"  # город со страницы rp5 — значит, источник rp5
        save_config(cfg)
        extra = data.pop("_verify", None)
        write_atomic(a.out, data)
        try_verify(extra, data, cfg, now)
        try_alerts(data, cfg, now)
        print("ok: %s, now %s°C" % (data["place"], data["current"]["temp"]))
        return 0

    if lang_changed:
        save_config(cfg)
    city, lang = current_city(cfg), cfg["lang"]
    om_src = cfg["source"] == OM_SOURCE
    # поездки: место по IP (не чаще раза в 6 ч или при смене сети); найденный пункт сразу становится городом
    if cfg.get("auto_location") and not a.html:
        slept = suspended_s()
        try:
            got = try_locate(cfg, now, force=a.locate)
        except Exception as e:
            got = None
            print("location error:", short_error(e), file=sys.stderr)
        if got:
            data, canon = got
            if not om_src and canon != cfg["city"]:
                cfg["city"] = canon
                save_config(cfg)
            if suspended_s() - slept <= SLEEP_GAP:
                finish(data, cfg, a, now)
                return 0
            city = current_city(cfg)  # уснули посреди запроса: данные загружаем заново
    if not city and not a.html:
        # город ещё не выбран (новая установка): на сайт не ходим, виджет предложит выбрать город
        if not (old and old.get("no_city") and old.get("lang") == lang and old.get("source") == cfg["source"]):
            write_atomic(a.out, {"ok": False, "stale": False, "error": "", "no_city": True, "source": cfg["source"],
                                 "city": "", "lang": lang, "updated_ts": int(now.timestamp())})
        print("no city chosen, request skipped")
        return 0
    same = bool(old) and old.get("city") == city and old.get("lang") == lang

    if not a.html and not a.force and same and old.get("ok") and not old.get("stale"):
        if time.time() - old.get("updated_ts", 0) < (OM_EVERY if om_src else MIN_INTERVAL):
            print("data is fresh, request skipped")
            return 0

    # После сбоя не бьём по сайту чаще, чем позволяет пауза (растёт при повторных сбоях);
    # `--city` (явный выбор города) и `--force` пропускают паузу. Сбой «нет сети» (например, сразу
    # после сна) паузу не включает: до сайта запрос не дошёл, повторять можно сразу.
    # `--retry` (кнопка в виджете) пропускает паузу один раз; срок, названный самим сайтом, соблюдается всегда.
    manual = False
    if not a.html and not a.force and old and old.get("city") == city:
        left = retry_time(old) - time.time()
        if left > 0:
            manual = a.retry and not old.get("manual_used") and not old.get("retry_after")
            if not manual:
                print("previous request failed, retry in %d s, request skipped" % left)
                return 0

    prev_count = int(old.get("error_count") or 0) if old and old.get("city") == city else 0
    try:
        if a.html:
            with open(a.html, encoding="utf-8") as f:
                data = build(f.read(), now, city, lang, city)
        else:
            data, canon, now = load_waiting_net(city, lang, cfg)
            if not om_src and canon != city:  # прежний адрес был в виде названия: запоминаем номер
                cfg["city"] = canon
                save_config(cfg)
    except Exception as e:  # сеть, HTTP, разметка — всё сводится к «оставить старое»
        msg = short_error(e)
        offline = is_offline(e)
        err_count = prev_count if offline else prev_count + 1  # «нет сети» не удлиняет паузу
        code = e.code if isinstance(e, urllib.error.HTTPError) else 0
        retry_after = 0
        if isinstance(e, urllib.error.HTTPError) and e.code in (429, 503):
            try:
                retry_after = min(int(e.headers.get("Retry-After") or 0), 86400)
            except ValueError:
                pass
        print("error:", msg, file=sys.stderr)
        if old and old.get("current") and old.get("city") == city:
            old["stale"] = True
            old["error"] = msg
            old["error_ts"] = int(now.timestamp())
            old["error_count"] = err_count
            old["offline"] = offline
            old["retry_after"] = retry_after
            old["error_code"] = code
            old["manual_used"] = manual
            old["retry_ts"] = int(retry_time(old))
            write_atomic(a.out, old)
        else:
            bad = {"ok": False, "stale": True, "error": msg, "error_code": code, "manual_used": manual,
                   "error_ts": int(now.timestamp()), "error_count": err_count, "offline": offline,
                   "retry_after": retry_after, "source": cfg["source"], "city": city, "lang": lang}
            bad["retry_ts"] = int(retry_time(bad))
            write_atomic(a.out, bad)
        return 1

    finish(data, cfg, a, now)
    return 0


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
    if data.get("source") == OM_SOURCE:
        try_verify_metrics(data["city"], cfg, now)  # эталона нет: пометка «недоступно» для виджета
    elif not a.html:  # разбор сохранённой страницы — не настоящий замер
        try_verify(extra, data, cfg, now)
    try_alerts(data, cfg, now)
    c = data["current"]
    print("ok: %s, now %s°C, forecast days: %d" % (data["place"], c["temp"], len(data["days"])))


if __name__ == "__main__":
    sys.exit(main())
