#!/usr/bin/env python3
"""Generates wmo_cities.json: cities of the WMO World Weather Information Service that have an official forecast.
The nearest city is then found on the user's computer, without sending the location anywhere.
Source (1 MB): https://worldweather.wmo.int/en/json/Country_en.xml (JSON despite the name).
Run: python3 -I tools/gen_wmo_cities.py [downloaded file]"""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plasmoid/contents/code/meteomosaic/wmo_cities.json")
URL = "https://worldweather.wmo.int/en/json/Country_en.xml"
UA = "meteomosaic (+https://github.com/thelinuxuser1985/meteomosaic)"

if len(sys.argv) > 1:
    with open(sys.argv[1], encoding="utf-8") as f:
        src = json.load(f)
else:
    with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA}), timeout=60) as r:
        src = json.load(r)

services, cities = [], []
for m in src["member"].values():
    if not isinstance(m, dict):
        continue
    rows = []
    for c in m.get("city") or []:
        lat, lon = float(c["cityLatitude"] or 0), float(c["cityLongitude"] or 0)
        if c.get("forecast") == "Y" and (lat or lon) and abs(lat) <= 90 and abs(lon) <= 180:
            rows.append([int(c["cityId"]), round(lat, 2), round(lon, 2), " ".join(c["cityName"].split()), len(services)])
    if rows:
        services.append(" ".join(m["orgName"].split()) or m["memName"])
        cities += rows
if len(cities) < 1500:
    sys.exit("only %d cities with a forecast: has the format changed?" % len(cities))
cities.sort()
with open(OUT, "w", encoding="utf-8") as f:
    f.write('{"services": %s,\n"cities": [\n' % json.dumps(services, ensure_ascii=False))
    f.write(",\n".join(json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in cities) + "\n]}\n")
print("%d cities, %d services, %d KB" % (len(cities), len(services), os.path.getsize(OUT) // 1024))
