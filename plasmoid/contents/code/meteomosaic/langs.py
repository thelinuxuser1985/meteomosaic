"""Languages: translation files and their validation."""
import json
import os
import re
import sys
import unicodedata

from .common import DATA_HOME, DEFAULT_LANG

USER_LANG_DIR = os.path.join(DATA_HOME, "meteomosaic", "lang")
LANG_MAX_BYTES = 256 * 1024
LANG_MAX_STR = 1000

# rp5 site languages (suffix in /NUMBER/code). The widget's own languages are translation files, see ui_lang() and
# page_lang().
SITE_LANGS = {"ru", "ua", "be", "ro", "en", "de", "es", "fr", "pt", "tr", "ar", "cn"}
LOCALE_TO_SITE = {"uk": "ua", "zh": "cn"}


def norm_lang(code):
    """Locale (ru_RU, uk_UA.UTF-8, zh-CN, pl) or language code → widget language code; "" if it does not look like
    one."""
    c = re.split(r"[_.@-]", (code or "").strip().lower())[0]
    return LOCALE_TO_SITE.get(c, c) if re.fullmatch(r"[a-z]{2,3}", c) else ""


def package_lang_dir():
    """Bundled translations: contents/lang next to contents/code."""
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "lang"))


def lang_files(folder):
    """Language code → translation file in a folder, by file name (pl.json, uk.json)."""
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
    """Translation file → dict with known fields only. The file may come from the internet, so only plain text is
    accepted: markup, unknown keys and strings with missing {placeholders} are dropped, and notes lists the
    reasons."""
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
        src, known, res = d.get(key), (ref or {}).get(key) or None, {}  # no reference to compare with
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
    """Translation for a language: the bundled file overridden by the user's file."""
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
    """The user's translations for the widget, which cannot read JSON files itself."""
    out = {}
    for lang in lang_files(USER_LANG_DIR):
        d = lang_data(lang)
        if d["strings"]:
            out[lang] = {k: d[k] for k in d if k not in ("weather", "wind_dirs")}
            out[lang].setdefault("name", lang)
            out[lang].setdefault("locale", lang)
    return out


def check_lang(path):
    """--check-lang: problems and missing strings of a translation file. Exit code 0 means none."""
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
    """Locale or language code → widget language, English if there is no translation."""
    c = norm_lang(code)
    if c in ("ru", "en") or c in lang_files(package_lang_dir()) or c in lang_files(USER_LANG_DIR):
        return c
    return DEFAULT_LANG


def page_lang(lang):
    """rp5 page language for a widget language, English if the site does not have it."""
    return lang if lang in SITE_LANGS else DEFAULT_LANG


def env_lang():
    for k in ("LC_ALL", "LC_MESSAGES", "LANG"):
        v = os.environ.get(k)
        if v and v not in ("C", "POSIX"):
            return ui_lang(v)
    return DEFAULT_LANG
