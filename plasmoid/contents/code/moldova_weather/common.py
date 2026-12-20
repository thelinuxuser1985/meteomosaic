"""Общее: пути, запись файлов, мелкие функции."""
import fcntl
import json
import math
import os
import re
import tempfile
import time
from datetime import datetime

from . import __version__

# Города по умолчанию нет: пока пользователь его не выбрал, скрипт ничего не скачивает.
DEFAULT_LANG = "en"
MIN_INTERVAL = 600  # секунд между сетевыми запросами
USER_AGENT = "moldova-weather/%s (KDE Plasma widget)" % __version__  # честное имя клиента
CACHE_DIR = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "moldova-weather")
OUT_PATH = os.path.join(CACHE_DIR, "data.json")
CONFIG_DIR = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "moldova-weather")
DATA_HOME = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
# проверка точности прогноза: история не в кэше, чтобы переживала очистку ~/.cache
VERIFY_DIR = os.path.join(DATA_HOME, "moldova-weather", "verify")
SLEEP_GAP = 60  # с: сон длиннее этого посреди запроса — время запуска больше не годится
VERIFY_KEEP_DAYS = 90  # записи старше — удаляются
VERIFY_LEAD = (12, 60)  # часов вперёд: какие точки прогноза запоминать (для сравнений +24 и +48 ч)
# Точный список доменов rp5 (проверены 2026-12-06; rp5.co.za указан на страницах сайта, но не отвечал).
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
    """Удаляет записи старше VERIFY_KEEP_DAYS (по полю ts)."""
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
    """Один запуск за раз (таймер и смена города из виджета не должны писать файлы одновременно)."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    f = open(os.path.join(CACHE_DIR, ".lock"), "w")
    fcntl.flock(f, fcntl.LOCK_EX)  # снимется при выходе из процесса
    return f


def suspended_s():
    """Сколько секунд с загрузки компьютер провёл во сне (BOOTTIME считает сон, MONOTONIC — нет)."""
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.clock_gettime(time.CLOCK_MONOTONIC)
GEO_PATH = os.path.join(CACHE_DIR, "geo.json")
SITE_TO_ISO = {"ua": "uk", "cn": "zh"}


def clean_text(s, limit):
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", str(s or ""))
    # символы направления текста (RLO/LRO/изоляты и т. п.) позволяют подменить порядок букв в уведомлении
    s = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", s).strip()
    return s[:limit]


def parse_time(s):
    try:
        return datetime.fromisoformat(str(s)).timestamp()
    except ValueError:
        return None


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))
