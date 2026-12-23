"""Registry of weather sources. The rest of the program does not refer to particular sources.

To add a source:
  1. create a module here with a subclass of Source (see base.py);
  2. add it to SOURCES below;
  3. add a new host to FEED_HOSTS in net.py: other addresses are refused;
  4. add an entry to contents/ui/Sources.js and the texts to contents/lang/*.json.
Then run: python3 -I tools/check_sources.py. More details are in CONTRIBUTING.md."""
from .openmeteo import OpenMeteo
from .rp5 import Rp5

SOURCES = (Rp5(), OpenMeteo())  # the first one is the default
_BY_NAME = {s.name: s for s in SOURCES}


def known(name):
    return isinstance(name, str) and name in _BY_NAME


def by_name(name):
    """Source by its name in the settings or data.json; the default one if unknown."""
    return _BY_NAME[name] if known(name) else SOURCES[0]


def by_place(place):
    """Source that owns a place key: "om:618426" → Open-Meteo; without a known prefix, the default source (address or
    number)."""
    return next((s for s in SOURCES if s.prefix and str(place).strip().startswith(s.prefix)), SOURCES[0])


def current(cfg):
    return by_name(cfg.get("source"))


def current_city(cfg):
    """Key of the current place for the selected source, or an empty string."""
    return current(cfg).place(cfg)
