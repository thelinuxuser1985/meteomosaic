"""Interface of a weather source."""
from ..common import MIN_INTERVAL


class Source:
    """A weather source. name, place, load, choose and geo are required; the rest is optional.

    load and choose return weather in one format (see om_build in openmeteo.py): place, region, city (place key),
    lang, source (= name), source_url, updated, updated_ts, city_date, lat, lon, current, days, hourly. Units: °C,
    m/s, mmHg.
    Missing values are None or an empty list."""

    name = ""  # stored in users' config.json and data.json, so it must never change
    prefix = ""  # start of the place key ("om:"); empty for the default source only
    every = MIN_INTERVAL  # minimum seconds between requests
    has_station = False  # has station observations, so the accuracy check can run
    has_chance = False  # the forecast includes the chance of precipitation

    def place(self, cfg):
        """Key of the chosen place or an empty string."""
        raise NotImplementedError

    def load(self, cfg, now, old):
        """Weather for the chosen place → (data, place key). old: previous data for the same place and language, or
        {}."""
        raise NotImplementedError

    def choose(self, arg, cfg, now, old):
        """Checks a new place → (data, {config.json fields that store it}). Raises an exception if it is not suitable."""
        raise NotImplementedError

    def remember(self, cfg, canon):
        """Stores a more precise place key found by the source. Returns True if cfg was changed and must be saved."""
        return False

    def near(self, spot, cfg, now):
        """Travel mode: place near spot {lat, lon, cc, name, region, country} → (data, key, kind, km) or None."""
        return None

    def geo(self, city, data, cfg):
        """For alerts: {country, region, place, names, lat, lon} with English names."""
        raise NotImplementedError
