"""Location by IP address for travel mode; only if the user enabled auto_location."""
import json
import os
import re
import socket
import unicodedata

from .browse import browse
from .common import CACHE_DIR, read_old, write_atomic
from .countries import COUNTRY_PATHS
from .net import fetch_raw, is_offline, short_error


# One request to free.freeipapi.com, at most every LOC_EVERY seconds or when the network (gateway) changes. The source
# then looks for a place near the returned point.

LOC_URL = "https://free.freeipapi.com/api/v1/json/"
LOC_PATH = os.path.join(CACHE_DIR, "location.json")
LOC_EVERY = 6 * 3600  # same network: at most every 6 h
LOC_RETRY = 3600  # after a service failure
LOC_BROWSE_MAX = 8  # max rp5 browse requests per search (cached for 7 days)
LOC_KM_NAME = 60  # max distance for a place found by name
LOC_KM_REGION = 80  # max distance for the region's main place (fallback)


def network_fp():
    """Network fingerprint without any requests: IP and MAC address of the default gateway."""
    try:
        with open("/proc/net/route") as f:
            for line in f.readlines()[1:]:
                x = line.split()
                if len(x) > 2 and x[1] == "00000000" and x[2] != "00000000":
                    gw = socket.inet_ntoa(bytes.fromhex(x[2])[::-1])
                    break
            else:
                return ""
        mac = ""
        with open("/proc/net/arp") as f:
            for line in f.readlines()[1:]:
                y = line.split()
                if y and y[0] == gw and len(y) > 3:
                    mac = y[3]
        return gw + "|" + mac
    except (OSError, ValueError):
        return ""


def _loc_norm(name):
    name = re.split(r"\s*[(/,]", name or "")[0]  # "Munich (airport)", "Berlin / Dahlem" → base name
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", name)


def rp5_candidates(cc, region, name, now):
    """rp5 places for a city: [(address, "name" | "region")], name matches first."""
    slug = COUNTRY_PATHS.get((cc or "").upper())
    want, wreg = _loc_norm(name), _loc_norm(region)
    if not slug or not want:
        return []
    budget = [LOC_BROWSE_MAX]
    found, fallback = [], []

    def get(path):
        if budget[0] <= 0:
            return []
        budget[0] -= 1
        return browse(path, "en", now).get("items") or []

    def scan(items):
        for it in items:
            own = [{"name": it["name"], "city": it["city"], "main": bool(it.get("path"))}] if it.get("city") else []
            for pl in own + (it.get("places") or []):
                if pl.get("city") and _loc_norm(pl["name"]) == want:
                    # "Munich", then the main place of a district with the same name (it may be another town), then
                    # "Munich (airport)"
                    found.append((2 if "(" in pl["name"] else 1 if pl.get("main") else 0, pl["city"]))

    items = get("/" + slug)
    scan(items)
    if not any(rank == 0 for rank, _ in found) and wreg:
        regs = [it for it in items if it.get("path") and (_loc_norm(it["name"]) == wreg
                or (len(wreg) > 3 and (wreg in _loc_norm(it["name"]) or _loc_norm(it["name"]) in wreg)))]
        for r in regs[:1]:
            sub = get(r["path"])
            scan(sub)
            for s2 in [x for x in sub if x.get("path")]:
                if found or budget[0] <= 0:
                    break
                scan(get(s2["path"]))
            if r.get("city"):
                fallback.append(r["city"])
    out, seen = [], set()
    for _, u in sorted(found):
        if u not in seen:
            seen.add(u)
            out.append((u, "name"))
    for u in fallback:
        if u not in seen:
            seen.add(u)
            out.append((u, "region"))
    return out


def try_locate(cfg, src, now, force=False):
    """Detects the place by IP address when it is time; src finds a nearby place. Returns (data, place key) or None.
    State and result are stored in location.json."""
    st = read_old(LOC_PATH) or {}
    fp = network_fp()
    ts = now.timestamp()
    new_net = fp != st.get("fp")
    if not force:
        if st.get("error_ts") and ts - st["error_ts"] < LOC_RETRY and not new_net:
            return None
        # a city set by hand while the mode is on is replaced at once
        moved = st.get("found") and st.get("city") != src.place(cfg)
        if not new_net and not moved and ts - (st.get("ts") or 0) < LOC_EVERY:
            return None
    try:
        g = json.loads(fetch_raw(LOC_URL))
        lat, lon = float(g["latitude"]), float(g["longitude"])
        cc, name, region = str(g.get("countryCode") or ""), str(g.get("cityName") or ""), str(g.get("regionName") or "")
    except Exception as e:
        if not is_offline(e):  # offline: retry on the next run
            write_atomic(LOC_PATH, dict(st, fp=fp, error_ts=int(ts), error=short_error(e)))
        raise
    res = {"fp": fp, "ts": int(ts), "cc": cc, "name": name, "region": region, "lat": round(lat, 2), "lon": round(lon, 2),
           "found": False, "city": ""}
    # same place as last time and already selected: nothing to do
    if (st.get("found") and st.get("cc") == cc and st.get("name") == name and st.get("city")
            and st["city"] == src.place(cfg)):
        res.update({k: st.get(k) for k in ("city", "km", "place", "kind")}, found=True)
        write_atomic(LOC_PATH, res)
        return None
    try:
        got = src.near({"lat": lat, "lon": lon, "cc": cc, "name": name, "region": region,
                        "country": str(g.get("countryName") or "")}, cfg, now)
    except Exception as e:
        got = None
        res.update(error=short_error(e))
    if got:
        data, canon, kind, km = got
        res.update(found=True, city=canon, km=km, place=data.get("place", ""), kind=kind)
    write_atomic(LOC_PATH, res)
    return (data, canon) if got else None
