#!/usr/bin/env python3
"""Таблица «код страны ISO 3166-1 → английский адрес страны на rp5» для выбора страны пользователя по системной локали.
Источники: /usr/share/iso-codes/json/iso_3166-1.json (пакет iso-codes) и английский список стран rp5
(кэш скрипта: moldova-weather --browse --lang=en). Результат вписывается в plasmoid/contents/code/moldova_weather/countries.py между метками COUNTRY_PATHS.
Запуск: python3 -I tools/gen_countries.py"""
import glob
import json
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISO = "/usr/share/iso-codes/json/iso_3166-1.json"
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "moldova-weather", "browse")
PREFIX = "/Weather_"
# названия rp5, не совпадающие с ISO
MANUAL = {
    "BN": "Brunei", "CV": "Cape_Verde", "CC": "the_Cocos_Islands", "CD": "Congo,_Democratic_Republic",
    "CG": "Congo,_Republic", "TL": "East_Timor", "FK": "the_Falkland_Islands", "FJ": "the_Fiji_Islands",
    "TF": "the_French_Southern_and_Antarctic_Lands", "MO": "Macau", "MK": "Macedonia",
    "FM": "Micronesia,_Federated_States", "PN": "the_Pitcairn_Islands", "RU": "Russia", "SH": "Saint_Helena",
    "SX": "Sint_Maarten", "SJ": "Svalbard", "BS": "the_Bahamas", "TR": "Turkey", "GB": "the_UK", "US": "the_USA",
    "VA": "Vatican", "VI": "the_Virgin_Islands", "SZ": "eSwatini_(Swaziland)",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def english_world():
    for f in glob.glob(os.path.join(CACHE, "*.json")):
        items = (json.load(open(f, encoding="utf-8")).get("items") or [])
        if len(items) > 200 and all(i.get("path", "").startswith(PREFIX) for i in items):
            return items
    raise SystemExit("English country list not cached: run  moldova-weather --browse --lang=en")


iso = json.load(open(ISO, encoding="utf-8"))["3166-1"]
world = english_world()
paths = {i["path"][1:] for i in world}
idx = {}
for c in iso:
    for k in ("name", "common_name", "official_name"):
        if c.get(k):
            idx.setdefault(norm(c[k]), c["alpha_2"])
table = {}
for it in world:
    cc = idx.get(norm(it["name"]))
    if cc:
        table[cc] = it["path"][1:]
for cc, slug in MANUAL.items():
    slug = "Weather_in_" + slug
    assert slug in paths, slug
    table[cc] = slug
table = dict(sorted(table.items()))

lines = ["COUNTRY_PATHS = {  # создаёт tools/gen_countries.py; английский адрес страны на rp5: /<значение>"]
row = "   "
for cc, slug in table.items():
    item = " %s: %s," % (json.dumps(cc), json.dumps(slug, ensure_ascii=False))
    if len(row) + len(item) > 118:
        lines.append(row)
        row = "   "
    row += item
lines.append(row)
lines.append("}")
block = "\n".join(lines)

p = os.path.join(ROOT, "plasmoid/contents/code/moldova_weather/countries.py")
src = open(p, encoding="utf-8").read()
a, b = "# --- COUNTRY_PATHS begin ---\n", "\n# --- COUNTRY_PATHS end ---"
i, j = src.index(a) + len(a), src.index(b)
open(p, "w", encoding="utf-8").write(src[:i] + block + src[j:])
print("countries:", len(table))
