"""Сеть: загрузка с пределами размера, проверка адресов и переходов, разбор сбоев."""
import errno
import gzip
import io
import json
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

from .common import HOST_RE, MIN_INTERVAL, SITE_TO_ISO, USER_AGENT, ParseError

ERROR_BACKOFF_MAX = 3600  # после сбоя пауза растёт 10 мин → 20 → 40 → 60 мин
MAX_DOWNLOAD = 4 * 1024 * 1024    # предел ответа сайта (обычно ~30 КБ сжатого)
MAX_HTML = 16 * 1024 * 1024       # предел после распаковки


class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Каждый переход по редиректу проходит ту же проверку адреса, что и первый запрос."""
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


# Общий срок фазы предупреждений (в секундах монотонного времени); None — без общего срока.
_deadline = None


def set_deadline(seconds):
    """Срок на все следующие запросы вместе; None — снять."""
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
    """Тело ответа с распаковкой gzip; больше предела (сжатым или распакованным) — ошибка."""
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
        "Accept-Encoding": "gzip",  # 26 КБ вместо 514 КБ: быстрее и легче для сайта
    })
    with open_checked(req, rp5_url_ok) as r:
        return read_body(r, MAX_DOWNLOAD, MAX_HTML).decode("utf-8", "replace"), r.geturl()


def is_offline(e):
    """Сети нет (DNS не отвечает, нет маршрута) — запрос до сайта не дошёл. Ответы сайта сюда не относятся."""
    if isinstance(e, urllib.error.HTTPError):
        return False
    if isinstance(e, urllib.error.URLError):
        e = e.reason
    if isinstance(e, socket.gaierror):
        return True
    return isinstance(e, OSError) and e.errno in (
        errno.ENETUNREACH, errno.ENETDOWN, errno.EHOSTUNREACH, errno.EADDRNOTAVAIL)


def retry_time(old):
    """Когда после сбоя можно снова обращаться к сайту (unix-время); 0 — паузы нет."""
    if not old.get("error_ts") or old.get("offline"):
        return 0
    pause = min(MIN_INTERVAL * 2 ** max(int(old.get("error_count") or 1) - 1, 0), ERROR_BACKOFF_MAX)
    return old["error_ts"] + max(pause, int(old.get("retry_after") or 0))  # сервис сам попросил подождать (429/503)


def retry_after(e):
    """Сколько секунд просит подождать сам сервис (429/503, заголовок Retry-After, не больше суток); иначе 0."""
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
    if isinstance(e, (urllib.error.URLError, OSError)):
        return "no connection to the site"
    return "%s: %s" % (type(e).__name__, e)


FEED_HOSTS = ("feeds.meteoalarm.org", "earthquake.usgs.gov", "severeweather.wmo.int", "api.weather.gov",
              "api.open-meteo.com", "geocoding-api.open-meteo.com", "www.dwd.de", "www.meteo.md",
              "free.freeipapi.com")
MAX_FEED = 8 * 1024 * 1024


def feed_url_ok(url, any_host=False):
    """Только https; свои ленты — с известных хостов; ленты каталога ВМО (any_host) — с любого публичного имени хоста
    (не IP-адрес, не localhost, имя не должно указывать на частный, loopback или служебный адрес)."""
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
    import ipaddress  # нужен только здесь
    try:
        infos = socket.getaddrinfo(host, u.port or 443, proto=socket.IPPROTO_TCP)
    except OSError:
        raise ValueError("feed host does not resolve")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            raise ValueError("feed host is not allowed")


def fetch_raw(url, any_host=False, raw=False):
    """HTTPS-загрузка с пределами размера и проверкой каждого перехода (см. feed_url_ok).
    raw=True — вернуть байты (для XML: кодировку определяет сам разборщик)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*",
                                               "Accept-Encoding": "gzip"})
    with open_checked(req, lambda x: feed_url_ok(x, any_host), net_timeout()) as r:
        data = read_body(r, MAX_FEED, MAX_FEED * 2)
    return data if raw else data.decode("utf-8", "replace")


def fetch_json(url):
    return json.loads(fetch_raw(url))


def head_size(url):
    """Размер ленты по Content-Length (запрос HEAD, тело не скачивается); None — ленты нет или размер неизвестен."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    try:
        with open_checked(req, feed_url_ok, net_timeout()) as r:
            n = (r.headers.get("Content-Length") or "").strip()
            return int(n) if n.isdigit() else None
    except urllib.error.HTTPError:
        return None
