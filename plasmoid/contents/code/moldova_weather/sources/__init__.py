"""Источники погоды: общий список. Остальная программа не знает, какие они бывают, и спрашивает только этот пакет.

Как добавить источник:
  1. файл здесь же с классом-наследником Source (см. base.py: что обязательно, что можно оставить как есть);
  2. строка в SOURCES ниже;
  3. если сайт новый — его имя в FEED_HOSTS (net.py): на другие адреса программа не ходит;
  4. запись в contents/ui/Sources.js (подписи в окне и настройках) и тексты в contents/lang/*.json.
Сверка обеих сторон: python3 -I tools/check_sources.py."""
from .openmeteo import OpenMeteo
from .rp5 import Rp5

SOURCES = (Rp5(), OpenMeteo())  # первый — по умолчанию
_BY_NAME = {s.name: s for s in SOURCES}


def known(name):
    return isinstance(name, str) and name in _BY_NAME


def by_name(name):
    """Источник по имени из настроек или data.json; неизвестный — по умолчанию."""
    return _BY_NAME[name] if known(name) else SOURCES[0]


def by_place(place):
    """Чей это ключ места: «om:618426» → Open-Meteo; без известной приставки — источник по умолчанию (адрес или номер)."""
    return next((s for s in SOURCES if s.prefix and str(place).strip().startswith(s.prefix)), SOURCES[0])


def current(cfg):
    return by_name(cfg.get("source"))


def current_city(cfg):
    """Ключ текущего места по выбранному источнику; место не выбрано — пустая строка."""
    return current(cfg).place(cfg)
