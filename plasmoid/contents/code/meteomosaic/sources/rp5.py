"""rp5 source: weather stations and forecast. Page parsing is in ../rp5.py."""
from ..common import GEO_PATH, ParseError, haversine, read_old, write_atomic
from ..dom import parse_html
from ..dwd import geo_add_kreis, is_germany
from ..location import LOC_KM_NAME, LOC_KM_REGION, rp5_candidates
from ..net import fetch
from ..rp5 import SOURCE_NAME, crumbs, load_and_build, page_url, parse_coords
from .base import Source


class Rp5(Source):
    name = SOURCE_NAME
    has_station = True

    def place(self, cfg):
        return cfg.get("city") or ""

    def load(self, cfg, now, old):
        direct = old.get("source_url") if old.get("source") == self.name else None
        return load_and_build(cfg["city"], cfg["lang"], now, direct)

    def choose(self, arg, cfg, now, old):
        data, canon = load_and_build(arg, cfg["lang"], now)
        return data, {"city": canon}

    def remember(self, cfg, canon):
        if canon == cfg["city"]:
            return False
        cfg["city"] = canon  # a name-based address is replaced by the numeric one
        return True

    def near(self, spot, cfg, now):
        for url, kind in rp5_candidates(spot["cc"], spot["region"], spot["name"], now)[:3]:
            data, canon = load_and_build(url, cfg["lang"], now)
            if data.get("lat") is None:
                continue
            km = haversine(spot["lat"], spot["lon"], data["lat"], data["lon"])
            if km <= (LOC_KM_NAME if kind == "name" else LOC_KM_REGION):
                return data, canon, kind, round(km)
        return None

    def geo(self, city, data, cfg):
        """Names from the English city page, loaded once (geo.json cache)."""
        cache = read_old(GEO_PATH) or {}
        g = cache.get(city)
        if g and g.get("country") and g.get("lat") is not None:
            if is_germany(g["country"]) and "admin2_de" not in g:
                geo_add_kreis(g)
                cache[city] = g
                write_atomic(GEO_PATH, cache)
            return g
        text, _ = fetch(page_url(city, "en"), "en")
        links = [x.split(" / ")[0] for x in crumbs(parse_html(text))]
        lat, lon = data.get("lat"), data.get("lon")
        if lat is None:
            lat, lon = parse_coords(text)
        if len(links) < 3 or lat is None:
            raise ParseError("can't determine the country and coordinates of the city")
        g = {"country": links[1], "region": links[-2], "place": links[-1], "names": links[1:], "lat": lat, "lon": lon}
        if is_germany(g["country"]):
            geo_add_kreis(g)
        cache[city] = g
        if len(cache) > 20:  # do not accumulate old cities
            cache = {city: g}
        write_atomic(GEO_PATH, cache)
        return g
