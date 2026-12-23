"""Open-Meteo source: weather models, worldwide. Requests and parsing are in ../openmeteo.py."""
import sys

from ..common import ParseError, haversine
from ..config import OM_SOURCE, om_city_id, save_config
from ..location import LOC_KM_NAME
from ..net import short_error
from ..openmeteo import OM_EVERY, om_city_arg, om_city_from_id, om_load, om_search
from .base import Source


class OpenMeteo(Source):
    name = OM_SOURCE
    prefix = "om:"
    every = OM_EVERY
    has_chance = True

    def place(self, cfg):
        return om_city_id(cfg.get("om_city"))

    def load(self, cfg, now, old):
        return om_load(cfg, cfg["lang"], now), self.place(cfg)

    def choose(self, arg, cfg, now, old):
        trial = dict(cfg, om_city=om_city_arg(arg, cfg, old), source=self.name)
        data = om_load(trial, cfg["lang"], now)
        return data, {"om_city": trial["om_city"]}

    def near(self, spot, cfg, now):
        """Geocoder place of the same name near the spot, otherwise the spot itself with the name from the IP service."""
        lang, om, kind, km = cfg["lang"], None, "coords", 0
        try:
            if spot["name"]:
                best = None
                for it in om_search(spot["name"], lang)["items"]:
                    d = haversine(spot["lat"], spot["lon"], it["lat"], it["lon"])
                    if (not spot["cc"] or it["cc"] == spot["cc"].upper()) and d <= LOC_KM_NAME and (best is None or d < best[0]):
                        best = (d, it)
                if best:
                    om, kind, km = om_city_from_id(best[1]["id"], lang), "name", round(best[0])
        except Exception as e:
            print("location search error:", short_error(e), file=sys.stderr)
        if om is None:
            names = {k: spot[k] for k in ("name", "region", "country")}
            om = dict(names, id=None, lat=round(spot["lat"], 2), lon=round(spot["lon"], 2), cc=spot["cc"].upper(), lang=lang, en=names)
        cfg["om_city"] = om
        save_config(cfg)
        data = om_load(cfg, lang, now)
        return data, data["city"], kind, km

    def geo(self, city, data, cfg):
        om = cfg.get("om_city") or {}  # English names were stored when the place was chosen
        en = om.get("en") or {}
        if not en.get("country"):
            raise ParseError("can't determine the country of the place")
        names = [x for x in (en.get("country"), en.get("region"), en.get("name")) if x]
        de = om.get("de") or {}
        return {"country": en["country"], "region": en.get("region") or "", "place": en.get("name") or "",
                "names": names, "lat": om["lat"], "lon": om["lon"],
                "place_de": de.get("name") or "", "admin2_de": de.get("admin2") or ""}
