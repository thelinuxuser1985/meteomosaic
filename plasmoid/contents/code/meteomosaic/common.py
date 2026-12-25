"""Shared paths, file writing and small helpers."""
import fcntl
import json
import math
import os
import re
import tempfile
import time
from datetime import datetime, timedelta, timezone

from . import __version__

# There is no default city: nothing is downloaded until the user chooses one.
DEFAULT_LANG = "en"
MIN_INTERVAL = 600  # seconds between network requests
USER_AGENT = "meteomosaic/%s (KDE Plasma widget; +https://github.com/thelinuxuser1985/meteomosaic)" % __version__
CACHE_DIR = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "meteomosaic")
OUT_PATH = os.path.join(CACHE_DIR, "data.json")
CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "meteomosaic")
DATA_HOME = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
# the accuracy history is kept outside ~/.cache so that clearing the cache does not remove it
VERIFY_DIR = os.path.join(DATA_HOME, "meteomosaic", "verify")
SLEEP_GAP = 60  # seconds: after a longer sleep during a request the start time is no longer valid
VERIFY_KEEP_DAYS = 90  # days: older records are deleted
VERIFY_LEAD = (12, 60)  # hours ahead: forecast points kept for the +24 h and +48 h comparison
# Exact list of rp5 domains.
RP5_DOMAINS = ("rp5.ru", "rp5.md", "rp5.ua", "rp5.by", "rp5.kz", "rp5.lv", "rp5.am", "rp5.in", "rp5.co.za")
HOST_RE = re.compile(r"^(www\.)?(%s)$" % "|".join(re.escape(d) for d in RP5_DOMAINS))


class ParseError(Exception):
    pass


def num(text, cast=float):
    m = re.search(r"[-+−]?\d+(?:[.,]\d+)?", text or "")
    if not m:
        return None
    return cast(m.group(0).replace("−", "-").replace(",", "."))


def read_jsonl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if isinstance(x, dict):
                    out.append(x)
    except OSError:
        pass
    return out


def append_jsonl(path, rec):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")


def prune_jsonl(path, now):
    """Deletes records older than VERIFY_KEEP_DAYS (by the ts field)."""
    rows = read_jsonl(path)
    edge = now.timestamp() - VERIFY_KEEP_DAYS * 86400
    keep = [x for x in rows if x.get("ts", 0) >= edge]
    if len(keep) == len(rows):
        return
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-", suffix=".jsonl")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for x in keep:
                f.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
OM_GEO_URL = "https://geocoding-api.open-meteo.com/v1/"


def read_old(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def write_atomic(path, data):
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def lock():
    """Allows one run at a time, so that scheduled updates and city changes do not write the same files."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    f = open(os.path.join(CACHE_DIR, ".lock"), "w")
    fcntl.flock(f, fcntl.LOCK_EX)  # released when the process exits
    return f


def suspended_s():
    """Seconds the computer has slept since boot (BOOTTIME includes sleep, MONOTONIC does not)."""
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.clock_gettime(time.CLOCK_MONOTONIC)
GEO_PATH = os.path.join(CACHE_DIR, "geo.json")
SITE_TO_ISO = {"ua": "uk", "cn": "zh"}


def clean_text(s, limit):
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", str(s or ""))
    # text direction characters (RLO, LRO, isolates) could be used to spoof text in a notification
    s = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", s).strip()
    return s[:limit]


def parse_time(s):
    try:
        return datetime.fromisoformat(str(s)).timestamp()
    except ValueError:
        return None


def city_now(now, data):
    """now in the city's time zone (utc_offset of the weather data); unchanged if it is unknown or the same."""
    off = (data or {}).get("utc_offset")
    if not isinstance(off, (int, float)) or now.utcoffset() == timedelta(seconds=off):
        return now
    return now.astimezone(timezone(timedelta(seconds=off)))


def _computer_clock(now):
    return datetime.fromtimestamp(now.timestamp()).astimezone().utcoffset() == now.utcoffset()


def localize(naive, now):
    """City time without a zone → aware time, now being in the city's zone (city_now). If the computer has the same
    offset, its zone is used because it knows about daylight saving changes."""
    return naive.astimezone() if _computer_clock(now) else naive.replace(tzinfo=now.tzinfo)


def from_ts(ts, now):
    """Unix time → city time, by the same rule."""
    return datetime.fromtimestamp(ts).astimezone() if _computer_clock(now) else datetime.fromtimestamp(ts, now.tzinfo)


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))
