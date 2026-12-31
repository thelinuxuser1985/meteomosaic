#!/usr/bin/env python3
"""Creates translations/review_<language>.md: tables for native speakers to check machine translations.
Sources: translations/drafts/<language>.json and plasmoid/contents/lang/en.json (including notes on the strings).
Run: python3 -I tools/gen_review.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)
EN = load("plasmoid/contents/lang/en.json")
CTX = EN["_help"]["strings"]
NAMES = {"ua": "Ukrainian", "be": "Belarusian", "ro": "Romanian", "de": "German", "es": "Spanish",
         "fr": "French", "pt": "Portuguese", "tr": "Turkish", "ar": "Arabic", "cn": "Chinese (Simplified)"}
for lang, name in NAMES.items():
    draft = load(f"translations/drafts/{lang}.json")
    out = [f"# Translation review: {name} ({lang})\n",
           "Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).",
           "The **Current translation** was made by a machine. Please correct it in the last column "
           "(leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. "
           "Short labels must stay short — they appear on buttons and in a small window.\n",
           "| Key | English original | Current translation | Where it appears | Your correction |",
           "|---|---|---|---|---|"]
    for k, en in EN["strings"].items():
        tr = draft["strings"].get(k, "")
        esc = lambda s: s.replace("|", "\\|")
        out.append(f"| `{k}` | {esc(en)} | {esc(tr)} | {CTX.get(k, '')} | |")
    for k, en in EN["weather"].items():
        out.append(f"| `weather.{k}` | {en} | {draft['weather'].get(k, '')} | weather description | |")
    for en, tr in zip(EN["wind_dirs"], draft["wind_dirs"]):
        out.append(f"| `wind_dirs` | {en} | {tr} | wind direction | |")
    open(os.path.join(ROOT, f"translations/review_{lang}.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(lang, len(EN["strings"]), len(draft["strings"]))
