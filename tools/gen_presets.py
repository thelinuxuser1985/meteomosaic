#!/usr/bin/env python3
"""Генерирует plasmoid/contents/ui/Presets.js из tools/preset_ids.tsv (результат resolve_presets.sh)."""
import json, os
LAT = {"Бельцы":"Bălți","Бендеры":"Bender","Бессарабка":"Basarabeasca","Бричаны":"Briceni","Вулканешты":"Vulcănești",
 "Глодяны":"Glodeni","Дондюшаны":"Dondușeni","Дрокия":"Drochia","Дубоссары":"Dubăsari","Единцы":"Edineț","Кагул":"Cahul",
 "Калараш":"Călărași","Кантемир":"Cantemir","Каменка":"Camenca","Каушаны":"Căușeni","Комрат":"Comrat","Криуляны":"Criuleni",
 "Кишинёв":"Chișinău","Кишинев":"Chișinău","Леова":"Leova","Окница":"Ocnița","Оргеев":"Orhei","Резина":"Rezina","Рыбница":"Rîbnița",
 "Рышканы":"Rîșcani","Сороки":"Soroca","Страшены":"Strășeni","Сынжерей":"Sîngerei","Тараклия":"Taraclia","Теленешты":"Telenești",
 "Тирасполь":"Tiraspol","Унгены":"Ungheni","Фалешты":"Fălești","Хынчешты":"Hîncești","Чадыр-Лунга":"Ceadîr-Lunga",
 "Чимишлия":"Cimișlia","Яловены":"Ialoveni"}
here = os.path.dirname(os.path.abspath(__file__))
rows = []
for line in open(os.path.join(here, "preset_ids.tsv"), encoding="utf-8"):
    name, js = line.rstrip("\n").split("\t", 1)
    d = json.loads(js)
    if not d.get("ok"):
        print("пропуск:", name, d); continue
    name = "Кишинёв" if name == "Кишинев" else name
    rows.append({"ru": name, "en": LAT[name], "city": d["city"]})
rows.sort(key=lambda r: r["ru"])
out = ".pragma library\n\n// Районные центры Молдовы (номера страниц rp5.md). ru — для русского, украинского и белорусского,\n// en — латиницей для остальных. Любой другой город задаётся ссылкой в настройках.\n// Файл создаёт tools/gen_presets.py.\nvar CITIES = [\n"
out += ",\n".join("    %s" % json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n"
open(os.path.join(here, "../plasmoid/contents/ui/Presets.js"), "w", encoding="utf-8").write(out)
print(len(rows), "городов")
