"""Значки, описания погоды и направления ветра: общее для всех источников."""
from datetime import datetime, timedelta

from .common import DEFAULT_LANG
from .langs import lang_data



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


def is_night(hour):
    return hour >= 19 or hour < 7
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


def weather_text(key, lang):
    for lg in (lang, DEFAULT_LANG):
        if key in lang_data(lg)["weather"]:
            return lang_data(lg)["weather"][key]
    return key.replace("_", " ").capitalize()  # файлов переводов нет совсем


def wind_dir(deg, lang):
    if deg is None:
        return ""
    names = lang_data(lang).get("wind_dirs") or RP5_DIRS.get(lang) or RP5_DIRS["en"]
    return names[int((float(deg) % 360 + 22.5) // 45) % 8]


def day_amounts(cols):
    """Осадки по дням из ленты часов: дата → {"mm": …, "cm": …} (снег — в см). amount — среднее за час, ячейка относится
    к часам до указанного времени (после предыдущей ячейки); часы до и после полуночи идут в свои дни."""
    out, prev = {}, None
    for c in cols:
        t = datetime.fromisoformat(str(c["date"])) + timedelta(hours=c["hour"])
        n = min(int((t - prev).total_seconds() // 3600), 6) if prev else 1
        for k in range(n if c.get("amount") else 0):
            day = out.setdefault((t - timedelta(hours=k + 1)).date().isoformat(), {})
            day[c["amount_unit"]] = day.get(c["amount_unit"], 0) + c["amount"]
        prev = t
    return {d: {u: round(v, 1) for u, v in x.items()} for d, x in out.items()}


def rest_chance(hours, day):
    """Наибольшая вероятность осадков в часы дня day; hours: «2026-12-22T16» (конец часа) → %. Нет данных — None."""
    ps = [p for h, p in hours.items() if (datetime.fromisoformat(h[:10]) + timedelta(hours=int(h[11:13]) - 1)).date().isoformat() == day]
    return max(ps) if ps else None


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
