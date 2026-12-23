#!/usr/bin/env python3
"""Сверяет источники погоды в скрипте (moldova_weather/sources) и в виджете (ui/Sources.js): состав, порядок, сроки, приставки,
тексты. Запуск: python3 -I tools/check_sources.py"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENTS = os.path.join(ROOT, "plasmoid", "contents")
sys.dont_write_bytecode = True
sys.path.append(os.path.join(CONTENTS, "code"))
from moldova_weather.sources import SOURCES  # noqa: E402
from moldova_weather.sources.base import Source  # noqa: E402

with open(os.path.join(CONTENTS, "ui", "Sources.js"), encoding="utf-8") as f:
    ui = json.loads(re.search(r"^var LIST = (\[.*?^\])", f.read(), re.S | re.M).group(1))
langs = {}
for code in ("en", "ru"):
    with open(os.path.join(CONTENTS, "lang", code + ".json"), encoding="utf-8") as f:
        langs[code] = f.read()

bad = []
if [s.name for s in SOURCES] != [u["id"] for u in ui]:
    bad.append("different lists: %s / %s" % ([s.name for s in SOURCES], [u["id"] for u in ui]))
if [s.name for s in SOURCES if not s.prefix] != [SOURCES[0].name] or len({s.prefix for s in SOURCES}) != len(SOURCES):
    bad.append("only the first source may have no prefix, prefixes must differ")
for s, u in zip(SOURCES, ui):
    for key, val in (("prefix", s.prefix), ("every", s.every), ("station", s.has_station), ("chance", s.has_chance)):
        if u[key] != val:
            bad.append("%s: %s is %r in the script, %r in Sources.js" % (s.name, key, val, u[key]))
    if u["poll"] <= u["every"]:
        bad.append("%s: poll must be longer than every" % s.name)
    for m in ("place", "load", "choose", "geo"):
        if getattr(type(s), m) is getattr(Source, m):
            bad.append("%s: %s() is missing" % (s.name, m))
    for key in (u["tip"], u["option"]):
        bad += ["%s: no text %s in %s.json" % (s.name, key, c) for c, t in langs.items() if '"%s"' % key not in t]
if bad:
    sys.exit("\n".join(bad))
print("sources ok: %s" % ", ".join(s.name for s in SOURCES))
