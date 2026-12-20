"""Языки: файлы переводов и их проверка."""
import json
import os
import re
import sys
import unicodedata

from .common import DATA_HOME, DEFAULT_LANG

USER_LANG_DIR = os.path.join(DATA_HOME, "truecast", "lang")
LANG_PKG = os.path.join("plasma", "plasmoids", "org.iura.truecast", "contents", "lang")
LANG_MAX_BYTES = 256 * 1024
LANG_MAX_STR = 1000

# языки сайта (суффикс в адресе /НОМЕР/код); языки самого виджета — файлы переводов, см. ui_lang() и page_lang()
SITE_LANGS = {"ru", "ua", "be", "ro", "en", "de", "es", "fr", "pt", "tr", "ar", "cn"}
LOCALE_TO_SITE = {"uk": "ua", "zh": "cn"}


def norm_lang(code):
    """Код локали (ru_RU, uk_UA.UTF-8, zh-CN, pl) или код языка -> код языка виджета ("" — не похоже на код)."""
    c = re.split(r"[_.@-]", (code or "").strip().lower())[0]
    return LOCALE_TO_SITE.get(c, c) if re.fullmatch(r"[a-z]{2,3}", c) else ""


def package_lang_dir():
    """Папка переводов установленного виджета (или папки проекта, если скрипт запущен из неё)."""
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    dev = os.path.join(root, "plasmoid", "contents", "lang")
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
