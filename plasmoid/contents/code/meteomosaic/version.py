"""Check for a new widget version: reads its number from a small file in the project repository. Nothing is downloaded
or installed; the widget only shows the number and a link to the store."""
import json
import os
import re
import time

from .common import CACHE_DIR, read_old, write_atomic
from .net import fetch_raw, is_offline, short_error

LATEST_URL = "https://raw.githubusercontent.com/thelinuxuser1985/meteomosaic/main/latest.json"
VERSION_PATH = os.path.join(CACHE_DIR, "version.json")
VERSION_RE = re.compile(r"\d{1,4}(\.\d{1,4}){1,3}")
WEEK = 7 * 86400
PAUSE_FAILED = 86400  # seconds until the next scheduled check after a failure
PAUSE_OFFLINE = 3600


def parse_latest(text):
    data = json.loads(text)
    version = data.get("version") if isinstance(data, dict) else None
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        raise ValueError("no version number in the answer")
    return version


def check_version(scheduled):
    """Returns and saves {ok, latest, next_ts}. A scheduled check makes no request before next_ts; a failed one keeps
    the version found earlier."""
    old = read_old(VERSION_PATH)
    old = old if isinstance(old, dict) else {}
    now = int(time.time())
    if scheduled and now < old.get("next_ts", 0) <= now + WEEK:  # further ahead: the clock was set back
        return old
    try:
        res = {"ok": True, "latest": parse_latest(fetch_raw(LATEST_URL)), "next_ts": now + WEEK}
    except Exception as e:
        res = {"ok": False, "latest": old.get("latest", ""), "error": short_error(e),
               "next_ts": now + (PAUSE_OFFLINE if is_offline(e) else PAUSE_FAILED)}
    write_atomic(VERSION_PATH, res)
    return res
