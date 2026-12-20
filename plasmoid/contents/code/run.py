#!/usr/bin/env python3
"""Запуск Moldova Weather: код лежит пакетом рядом, поэтому Python хранит его скомпилированным, а не собирает при каждом запуске."""
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))  # realpath — запуск и по ссылке
sys.path.append(HERE)  # в конец: файлы рядом со скриптом не должны подменять модули Python

if not os.access(os.path.join(HERE, "moldova_weather"), os.W_OK):  # виджет стоит в системной папке: скомпилированное — в кэш
    sys.pycache_prefix = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "moldova-weather", "pycache")

from moldova_weather.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
