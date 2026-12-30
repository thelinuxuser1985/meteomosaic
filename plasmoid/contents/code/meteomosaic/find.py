"""Search for an rp5 place by typed text: a country gives the list of its cities, any other text is a place name.

The search on the rp5 site is closed to programs, so it is not used. Countries are matched on this computer against the
rp5 country list; place names go to the Open-Meteo geocoder, and the chosen place is then looked up in the rp5 lists."""
import re
import unicodedata

from .browse import browse, home_country
from .countries import COUNTRY_PATHS
from .langs import page_lang
from .openmeteo import om_get, om_place_fields, om_search

MIN_PREFIX = 3  # letters: a shorter beginning of a country name is not matched


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").casefold()
    return re.sub(r"[\W_]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def _base(name):
    return _norm(re.split(r"\s*[(]", name)[0])  # "Монако (Княжество)" → "монако"


# common names that differ from those on rp5
ALIASES = {
    "GB": ("Great Britain", "Britain", "United Kingdom", "England", "Англия", "Соединённое Королевство"),
    "US": ("United States", "United States of America", "America", "Америка", "Соединённые Штаты"),
    "NL": ("Holland", "Nederland", "Голландия"), "DE": ("Deutschland",), "AT": ("Österreich",), "CH": ("Schweiz", "Suisse"),
    "ES": ("España",), "FR": ("La France",), "IT": ("Italia",), "PL": ("Polska",), "RO": ("România",), "TR": ("Türkiye",),
    "CZ": ("Czechia", "Česko"), "BY": ("Белоруссия",), "MD": ("Молдавия", "Republic of Moldova"), "AE": ("UAE", "Эмираты"),
    "KR": ("Korea", "Корея"), "MK": ("North Macedonia", "Северная Македония"), "KG": ("Кыргызстан",),
}


def country_code(q):
    """ISO code for a country name in English or one of ALIASES (normalized), None if unknown."""
    for cc, slug in COUNTRY_PATHS.items():
        name = _norm(re.sub(r"^Weather_(in|on)_", "", slug).replace("_", " "))
        if q in (name, name.removeprefix("the ")):
            return cc
    return next((cc for cc, names in ALIASES.items() if q in map(_norm, names)), None)


def country_cities(path, country, lang, now):
    """Cities from the country page: [{name, region, country, city}], sorted by name."""
    out, seen = [], set()

    def add(name, region, city):
        if city and (name, city) not in seen:
            seen.add((name, city))
            out.append({"name": name, "region": region if region != name else "", "country": country, "city": city})

    for it in browse(path, page_lang(lang), now)["items"]:
        # in Russia the node is a region and the hint is its main city
        add(it.get("hint") or it["name"], it["name"], it.get("city"))
        for pl in it.get("places") or []:
            add(pl["name"], it["name"], pl.get("city"))
    return sorted(out, key=lambda x: _norm(x["name"]))


def find(text, lang, now):
    """{ok, items}: an item has city (rp5 address), id (geocoder id, see resolve) or path (country, see find_country)."""
    head, _, tail = (x.strip() for x in text.partition(","))  # "Berlin, Germany"
    q, rest = _norm(head), _norm(tail)
    if not q:
        return {"ok": True, "items": []}
    countries = []
    if not rest:
        world = browse("", page_lang(lang), now)["items"]
        exact = next((x for x in world if q in (_norm(x["name"]), _base(x["name"]))), None)
        cc = None if exact else country_code(q)
        if cc:  # typed in English while the list is in another language
            page = home_country(cc, page_lang(lang))
            exact = next((x for x in world if x["path"] == page.get("path")), None) or (
                {"name": head, "path": page["path"]} if page["ok"] else None)
        items = country_cities(exact["path"], exact["name"], lang, now) if exact else []
        if items:
            return {"ok": True, "items": items}
        if len(q) >= MIN_PREFIX:
            countries = [{"name": x["name"], "region": "", "country": "", "path": x["path"]}
                         for x in world if _norm(x["name"]).startswith(q) and x is not exact]
    places = om_search(head, lang)["items"]
    if places and places[0]["is_country"] and not rest:  # another name of a country: "Holland", "USA"
        page = home_country(places[0]["cc"], page_lang(lang))
        items = country_cities(page["path"], places[0]["country"], lang, now) if page["ok"] else []
        if items:
            return {"ok": True, "items": items}
    if rest:
        cc = country_code(rest)
        places = [x for x in places if any(_norm(x[k]).startswith(rest) for k in ("country", "region", "admin2"))
                  or x["cc"].casefold() == rest or x["cc"] == cc]
    return {"ok": True, "items": countries + [
        {"name": x["name"], "region": x["region"] or x["admin2"], "country": x["country"], "id": x["id"],
         "detail": x["detail"]} for x in places]}


def find_country(path, lang, now):
    return {"ok": True, "items": country_cities(path, "", lang, now)}


def resolve(pid, src, cfg, now):
    """Geocoder id → rp5 page near that place, checked by loading its weather. Same answer as --check, plus kind: "name"
    or "region" (the main place of the region instead, km away); none: rp5 has nothing suitable."""
    it = om_get(int(pid), "en")
    en = om_place_fields(it)
    got = src.near({"lat": float(it["latitude"]), "lon": float(it["longitude"]), "cc": en["cc"], "name": en["name"],
                    "region": en["region"], "country": en["country"]}, cfg, now)
    if not got:
        return {"ok": False, "none": True, "error": "not found on rp5"}
    data, canon, kind, km = got
    return {"ok": True, "place": data["place"], "region": data["region"], "temp": data["current"]["temp"], "city": canon,
            "kind": kind, "km": km}
