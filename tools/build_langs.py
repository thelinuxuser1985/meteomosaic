#!/usr/bin/env python3
"""Собирает plasmoid/contents/ui/LangData.js из plasmoid/contents/lang/*.json: сам виджет (QML) файлы JSON читать
не может. Запускать после правки переводов: python3 -I tools/build_langs.py (с --check — только сверить)."""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plasmoid/contents/ui/LangData.js")
data, bad = {}, []
for path in sorted(glob.glob(os.path.join(ROOT, "plasmoid/contents/lang/*.json"))):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    for k in ("_help", "weather", "wind_dirs", "code"):  # это нужно переводчику и скрипту, а не виджету
        d.pop(k, None)
    data[os.path.splitext(os.path.basename(path))[0]] = d
en = data["en"]["strings"]
marks = lambda s: sorted(re.findall(r"\{\w+\}", s))
for lang, d in data.items():
    s = d["strings"]
    bad += ["%s: no %s" % (lang, k) for k in en if k not in s] + ["%s: unknown %s" % (lang, k) for k in s if k not in en]
    bad += ["%s: placeholders in %s" % (lang, k) for k in s if k in en and marks(s[k]) != marks(en[k])]
if bad:
    sys.exit("\n".join(bad))
text = ("// Создано tools/build_langs.py из contents/lang/*.json — руками не править.\n.pragma library\n\nvar data = "
        + json.dumps(data, ensure_ascii=False, indent=1) + "\n")
if "--check" in sys.argv:
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    sys.exit(0 if old == text else "LangData.js is out of date: run tools/build_langs.py")
with open(OUT, "w", encoding="utf-8") as f:
    f.write(text)
print("LangData.js:", ", ".join("%s %d" % (k, len(v["strings"])) for k, v in data.items()))
