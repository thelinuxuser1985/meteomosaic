"""Tomorrow's forecast of a national weather service: meteo.md in Moldova, the WMO service in other countries."""
import sys

from . import meteomd, wmo
from .config import OM_SOURCE
from .net import short_error


def _wmo_place(data, cfg):
    return None if meteomd.in_moldova(data, cfg) else wmo.nearest(data)


def try_national(data, cfg, now):
    """Loads a new issue when it is time. A failure does not affect the weather."""
    if not cfg.get("national"):
        return
    try:
        pid = meteomd.district(data, cfg)
        if pid is not None:
            meteomd.record_amm(data["city"], pid, now, history=bool(cfg.get("verify")) and data.get("source") != OM_SOURCE)
            return
        place = _wmo_place(data, cfg)
        if place:
            wmo.load(place, now)
    except Exception as e:
        print("national forecast error:", short_error(e), file=sys.stderr)


def national_state(data, cfg, now):
    """For verify.json: whether the national forecast is available for the place, enabled, and what it says about
    tomorrow."""
    on = bool(cfg.get("national"))
    res = {"national_on": on}
    try:
        pid = meteomd.district(data, cfg)
        if pid is not None:
            res["national_src"] = {"src": meteomd.SRC, "place": meteomd.district_name(pid, data.get("lang"))}
            if on:
                res["national"] = meteomd.national_hint(data["city"], pid, now, data.get("lang"))
            return res
        place = _wmo_place(data, cfg)
        if place:
            res["national_src"] = {"src": wmo.SITE, "place": place["name"], "org": place["org"]}
            if on:
                res["national"] = wmo.hint(place, now)
    except Exception as e:
        print("national hint error:", short_error(e), file=sys.stderr)
    return res
