"""Network: size-limited downloads, address and redirect checks, error classification."""
import errno
import gzip
import http.client
import io
import json
import re
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

from .common import HOST_RE, MIN_INTERVAL, SITE_TO_ISO, USER_AGENT, ParseError

ERROR_BACKOFF_MAX = 3600  # pause after failures: 10 min → 20 → 40 → 60 min
MAX_DOWNLOAD = 4 * 1024 * 1024  # limit for the received body
MAX_HTML = 16 * 1024 * 1024  # limit after decompression


class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Every redirect passes the same address check as the first request."""
    def __init__(self, check):
        self.check = check

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.check(urllib.parse.urljoin(req.full_url, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_checked(req, check, timeout=25):
    check(req.full_url)
    return urllib.request.build_opener(_CheckedRedirect(check)).open(req, timeout=timeout)


def rp5_url_ok(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https") or not HOST_RE.match(u.hostname or ""):
        raise ValueError("redirect to a non-rp5 address")


# Common deadline of the alert phase (monotonic time); None: no deadline.
_deadline = None


def set_deadline(seconds):
    """Sets a deadline for all following requests together; None clears it."""
    global _deadline
    _deadline = None if seconds is None else time.monotonic() + seconds


def net_timeout():
    if _deadline is None:
        return 25
    left = _deadline - time.monotonic()
    if left <= 0:
        raise TimeoutError("alerts time limit exceeded")
    return min(25, left)


def read_body(r, limit, limit_unpacked):
    """Response body with gzip decompression; raises an error if either size limit is exceeded."""
    data = r.read(limit + 1)
    packed = r.headers.get("Content-Encoding") == "gzip"
    if packed and len(data) <= limit:
        limit = limit_unpacked
        data = gzip.GzipFile(fileobj=io.BytesIO(data)).read(limit + 1)
    if len(data) > limit:
        raise ValueError("the response is too large")
    return data


def fetch(url, lang):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "%s,en;q=0.5" % SITE_TO_ISO.get(lang, lang),
        "Accept-Encoding": "gzip",  # about 20 times less traffic
    })
    with open_checked(req, rp5_url_ok) as r:
        return read_body(r, MAX_DOWNLOAD, MAX_HTML).decode("utf-8", "replace"), r.geturl()


def is_offline(e):
    """True if offline (no DNS or no route), so the request never reached the site. Answers from the site do not
    count."""
    if isinstance(e, urllib.error.HTTPError):
        return False
    if isinstance(e, urllib.error.URLError):
        e = e.reason
    if isinstance(e, socket.gaierror):
        return True
    return isinstance(e, OSError) and e.errno in (
        errno.ENETUNREACH, errno.ENETDOWN, errno.EHOSTUNREACH, errno.EADDRNOTAVAIL)


def retry_time(old):
    """Unix time when the site may be contacted again after a failure; 0: no pause."""
    if not old.get("error_ts") or old.get("offline"):
        return 0
    pause = min(MIN_INTERVAL * 2 ** max(int(old.get("error_count") or 1) - 1, 0), ERROR_BACKOFF_MAX)
    return old["error_ts"] + max(pause, int(old.get("retry_after") or 0))  # the service asked to wait (429/503)


def retry_after(e):
    """Seconds the service asked to wait (429/503 with Retry-After, at most a day), otherwise 0."""
    if not isinstance(e, urllib.error.HTTPError) or e.code not in (429, 503):
        return 0
    try:
        return min(max(int(e.headers.get("Retry-After") or 0), 0), 86400)
    except ValueError:
        return 0


def short_error(e):
    if isinstance(e, (ValueError, ParseError)):
        return str(e)
    if isinstance(e, urllib.error.HTTPError):
        return "the site answered with code %d" % e.code
    if is_offline(e):
        return "no network"
    if isinstance(e, OSError) and e.filename:
        return str(e)  # a local file, not the network
    if isinstance(e, (urllib.error.URLError, OSError)):
        return "no connection to the site"
    return "%s: %s" % (type(e).__name__, e)


def error_kind(e):
    """Reason of a failed update for the widget, which has a text for each kind (err_* in the translations)."""
    if isinstance(e, urllib.error.HTTPError):
        return "busy" if e.code == 429 else "denied" if e.code in (401, 403, 451) else "http"
    if is_offline(e):
        return "offline"
    if isinstance(e, urllib.error.URLError):
        e = e.reason if isinstance(e.reason, Exception) else ConnectionError(e.reason)
    if isinstance(e, TimeoutError):
        return "timeout"
    if isinstance(e, ssl.SSLCertVerificationError):  # also a ValueError
        return "cert"
    if isinstance(e, OSError):
        return "local" if e.filename else "connect"
    if isinstance(e, http.client.HTTPException):
        return "connect"
    return "parse"


FEED_HOSTS = ("feeds.meteoalarm.org", "earthquake.usgs.gov", "severeweather.wmo.int", "api.weather.gov",
              "api.open-meteo.com", "geocoding-api.open-meteo.com", "www.dwd.de", "www.meteo.md",
              "worldweather.wmo.int", "free.freeipapi.com", "raw.githubusercontent.com")
MAX_FEED = 8 * 1024 * 1024


def feed_url_ok(url, any_host=False):
    """Allows https only: known hosts for our own feeds; for WMO catalog feeds (any_host) any public host name, but no
    IP addresses, localhost or names resolving to private, loopback or reserved addresses."""
    u = urllib.parse.urlsplit(url)
    host = (u.hostname or "").lower()
    if u.scheme != "https" or not host:
        raise ValueError("feed host is not allowed")
    if not any_host:
        if host not in FEED_HOSTS:
            raise ValueError("feed host is not allowed")
        return
    if (host == "localhost" or "." not in host or re.fullmatch(r"[0-9.]+|[0-9a-f:]+", host)
            or host.endswith((".local", ".internal", ".lan"))):
        raise ValueError("feed host is not allowed")
    import ipaddress  # needed only here
    try:
        infos = socket.getaddrinfo(host, u.port or 443, proto=socket.IPPROTO_TCP)
    except OSError:
        raise ValueError("feed host does not resolve")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            raise ValueError("feed host is not allowed")


def fetch_raw(url, any_host=False, raw=False):
    """HTTPS download with size limits and a check of every redirect (see feed_url_ok).
    raw=True returns bytes, so that an XML parser can detect the encoding."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*",
                                               "Accept-Encoding": "gzip"})
    with open_checked(req, lambda x: feed_url_ok(x, any_host), net_timeout()) as r:
        data = read_body(r, MAX_FEED, MAX_FEED * 2)
    return data if raw else data.decode("utf-8", "replace")


def fetch_json(url):
    return json.loads(fetch_raw(url))


def head_size(url):
    """Feed size from Content-Length (HEAD request); None if there is no feed or the size is unknown."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with open_checked(req, feed_url_ok, net_timeout()) as r:
            n = (r.headers.get("Content-Length") or "").strip()
            return int(n) if n.isdigit() else None
    except urllib.error.HTTPError:
        return None
