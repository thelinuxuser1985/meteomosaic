"""New widget versions: the check reads the number and the checksum from a small file in the project repository; the
installation runs only when the user presses the button."""
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile

from . import __version__
from .common import CACHE_DIR, DATA_HOME, USER_AGENT, read_old, write_atomic
from .net import fetch_raw, is_offline, open_checked, read_body, short_error

REPO = "thelinuxuser1985/meteomosaic"
WIDGET_ID = "io.github.thelinuxuser1985.meteomosaic"
LATEST_URL = "https://raw.githubusercontent.com/%s/main/latest.json" % REPO
PACKAGE_URL = "https://github.com/%s/releases/download/v{v}/meteomosaic-{v}.plasmoid" % REPO
PACKAGE_HOSTS = ("github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com")
MAX_PACKAGE = 8 * 1024 * 1024
MAX_UNPACKED = 32 * 1024 * 1024
VERSION_PATH = os.path.join(CACHE_DIR, "version.json")
VERSION_RE = re.compile(r"\d{1,4}(\.\d{1,4}){1,3}")
WEEK = 7 * 86400
PAUSE_FAILED = 86400  # seconds until the next scheduled check after a failure
PAUSE_OFFLINE = 3600
USER_DIR = os.path.join(DATA_HOME, "plasma", "plasmoids", WIDGET_ID)
THIS_DIR = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def parse_latest(text):
    """(version, sha256 of the package); the checksum is empty if the file has none."""
    data = json.loads(text)
    version = data.get("version") if isinstance(data, dict) else None
    if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
        raise ValueError("no version number in the answer")
    sha = data.get("sha256")
    return version, sha if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha) else ""


def number(version):
    n = [int(x) for x in version.split(".")]
    return n + [0] * (4 - len(n))


def in_user_dir():
    """False for a copy installed by a system package, which is updated by the package manager."""
    return THIS_DIR == os.path.realpath(USER_DIR) and os.access(THIS_DIR, os.W_OK)


def check_version(scheduled):
    """Returns and saves {ok, latest, sha256, installed, next_ts}; installed is the version on disk, which differs from
    the running one until Plasma is restarted. A scheduled check makes no request before next_ts; a failed one keeps
    the version found earlier."""
    old = read_old(VERSION_PATH)
    old = old if isinstance(old, dict) else {}
    now = int(time.time())
    if scheduled and (not in_user_dir() or now < old.get("next_ts", 0) <= now + WEEK):  # further ahead: clock set back
        return old
    try:
        latest, sha = parse_latest(fetch_raw(LATEST_URL))
        res = {"ok": True, "latest": latest, "sha256": sha, "installed": __version__, "next_ts": now + WEEK}
    except Exception as e:
        res = {"ok": False, "latest": old.get("latest", ""), "sha256": old.get("sha256", ""),
               "installed": __version__, "error": short_error(e),
               "next_ts": now + (PAUSE_OFFLINE if is_offline(e) else PAUSE_FAILED)}
    write_atomic(VERSION_PATH, res)
    return res


def package_url_ok(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or (u.hostname or "").lower() not in PACKAGE_HOSTS:
        raise ValueError("package host is not allowed")


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with open_checked(req, package_url_ok) as r:
        return read_body(r, MAX_PACKAGE, MAX_PACKAGE)


def check_package(data, version, sha):
    """Raises an error unless data is the package of this widget in exactly this version."""
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("the checksum of the package is wrong")
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > MAX_UNPACKED:
                raise ValueError("the package is too large")
            if any(n.startswith("/") or "\\" in n or ".." in n.split("/") for n in z.namelist()):
                raise ValueError("wrong file names in the package")
            plugin = json.loads(z.read("metadata.json"))["KPlugin"]
            found = plugin["Id"], plugin["Version"]
    except (zipfile.BadZipFile, KeyError, TypeError):
        raise ValueError("the package is damaged")
    if found != (WIDGET_ID, version):
        raise ValueError("the package holds another widget or version")


def version_on_disk():
    meta = read_old(os.path.join(USER_DIR, "metadata.json"))
    try:
        return meta["KPlugin"]["Version"]
    except (KeyError, TypeError):
        return ""


def replace_package(path, version, tmp):
    """Runs kpackagetool6; puts the previous files back if the new version is not in place afterwards."""
    backup = os.path.join(tmp, "backup")
    shutil.copytree(USER_DIR, backup, symlinks=True)
    try:
        p = subprocess.run(["kpackagetool6", "-t", "Plasma/Applet", "-u", path], stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=90)
        problem = (p.stderr or p.stdout).strip()[-300:] if p.returncode else ""
    except (OSError, subprocess.TimeoutExpired) as e:
        problem = str(e)
    if not problem and version_on_disk() == version:
        return
    shutil.rmtree(USER_DIR, ignore_errors=True)
    shutil.copytree(backup, USER_DIR, symlinks=True, dirs_exist_ok=True)
    raise ValueError("kpackagetool6: " + (problem or "the new version is not in place"))


def install_version():
    """Downloads and installs the newest version. Called only by the button in the widget."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(os.path.join(CACHE_DIR, ".update-lock"), "w") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        try:
            if not in_user_dir():
                raise ValueError("this copy is updated by the system")
            if not shutil.which("kpackagetool6"):
                raise ValueError("kpackagetool6 is not installed")
            version, sha = parse_latest(fetch_raw(LATEST_URL))
            if number(version) > number(version_on_disk() or __version__):
                if not sha:
                    raise ValueError("no checksum for this version")
                data = download(PACKAGE_URL.format(v=version))
                check_package(data, version, sha)
                with tempfile.TemporaryDirectory(prefix="update-", dir=CACHE_DIR) as tmp:
                    path = os.path.join(tmp, "meteomosaic-%s.plasmoid" % version)
                    with open(path, "wb") as f:
                        f.write(data)
                    replace_package(path, version, tmp)
        except Exception as e:
            return {"ok": False, "error": short_error(e)}
        res = {"ok": True, "latest": version, "sha256": sha, "installed": version_on_disk(),
               "next_ts": int(time.time()) + WEEK}
        write_atomic(VERSION_PATH, res)
        return res
