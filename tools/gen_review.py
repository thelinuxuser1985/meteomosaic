#!/usr/bin/env python3
"""Создаёт translations/review_<язык>.md — таблицы для проверки переводов носителями языка.
Источник: plasmoid/contents/ui/Strings.js. Запуск: python3 -I tools/gen_review.py"""
import re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "plasmoid/contents/ui/Strings.js"), encoding="utf-8").read()
body = src[src.index("var T = {"):]
T, cur = {}, None
for line in body.split("\n"):
    if line.startswith("}"):
        break
    m = re.match(r"    (\w+): \{", line)
    if m:
        cur = m.group(1); T[cur] = {}; continue
    if cur:
        for k, v in re.findall(r'(\w+): "((?:[^"\\]|\\.)*)"', line):
            T[cur][k] = v.replace('\\"', '"')
NAMES = {"ua": "Ukrainian", "be": "Belarusian", "ro": "Romanian", "de": "German", "es": "Spanish",
         "fr": "French", "pt": "Portuguese", "tr": "Turkish", "ar": "Arabic", "cn": "Chinese (Simplified)"}
CTX = {  # где строка видна (для переводчика)
 "c_general": "settings tab title", "today": "forecast day name", "tomorrow": "forecast day name",
 "feels": "“feels like −5°”", "gusts": "wind gusts, e.g. “gusts 9 m/s”", "none": "no precipitation",
 "forecast": "button: expands the 7-day forecast", "collapse": "button: collapses the forecast",
 "source": "link to the data source", "updated": "“Updated 5 min ago”", "now": "“Updated just now”",
 "ago_min": "{n} is replaced by a number — keep it", "ago_h": "{n} is replaced by a number — keep it",
 "ago_d": "{n} is replaced by a number — keep it", "refresh": "tooltip of the refresh button",
 "nodata_hint": "contains a command — do NOT translate the command", "stale": "{age} is replaced by e.g. “5 min ago” — keep it",
 "city_failed": "error message", "c_city": "settings: dropdown label", "c_link": "settings: text field label",
 "c_hint": "settings: help text under the city selector", "b_browse": "button", "c_custom": "last item of the city list",
 "c_auto": "language/unit choice “follow the system”", "u_bft": "wind unit: Beaufort scale",
 "v_tip": "tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it", "v_tip_pr": "{p} = percent — keep it",
 "v_collect": "{n}, {m} = numbers of days — keep them", "c_v_d1": "row label: forecast made for tomorrow",
 "c_v_d2": "row label: forecast made 2 days ahead",
 "c_v_row": "{e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them",
 "c_v_pr": "{p} = percent, {n} = number of days — keep them", "c_v_best": "{s} = source name (rp5, ECMWF, ICON, GFS) — keep it",
 "c_v_note": "{m} = number of days — keep it", "c_p_city": "settings: side menu item (short)",
 "c_p_units": "settings: side menu item (short)", "no_city": "popup/tooltip after installation, before a city is chosen",
 "no_city_btn": "button: opens the settings", "c_travel": "settings: section label", "loc_by_ip": "popup line, {p} = city name — keep it",
 "loc_nf": "popup line, {n} = city name from the IP service — keep it", "c_autoloc_hint": "keep the host name unchanged", "c_p_alerts": "settings: side menu item — at most ~10 letters, one word", "c_alerts": "settings: side menu item (short)",
 "c_verify": "settings: side menu item and section title (short)", "c_v_models_hint": "keep host names and “CC BY 4.0” unchanged",
}
for lang, name in NAMES.items():
    out = [f"# Translation review: {name} ({lang})\n",
           "Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).",
           "The **Current translation** was made by a machine. Please correct it in the last column "
           "(leave it empty if it is fine). Keep `{n}`, `{age}` and commands unchanged. "
           "Short labels must stay short — they appear on buttons and in a small window.\n",
           "| Key | English original | Current translation | Where it appears | Your correction |",
           "|---|---|---|---|---|"]
    for k, en in T["en"].items():
        tr = T[lang].get(k, "")
        esc = lambda s: s.replace("|", "\\|")
        out.append(f"| `{k}` | {esc(en)} | {esc(tr)} | {CTX.get(k, '')} | |")
    open(os.path.join(ROOT, f"translations/review_{lang}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(lang, len(T["en"]), len(T[lang]))
