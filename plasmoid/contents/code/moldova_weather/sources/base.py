"""Общие правила для источника погоды."""
from ..common import MIN_INTERVAL


class Source:
    """Один источник погоды. Обязательны name, place, load и choose, остальное можно не менять.

    load и choose отдают погоду в одном виде (образец — om_build в openmeteo.py): place, region, city (ключ места), lang,
    source (= name), source_url, updated, updated_ts, city_date, lat, lon, current, days, hourly. Единицы — °C, м/с, мм рт. ст.
    Чего у источника нет — None или пустой список."""

    name = ""               # в config.json и data.json; менять нельзя — записано у пользователей
    prefix = ""             # начало ключа места («om:»); пусто — только у источника по умолчанию
    every = MIN_INTERVAL    # с: чаще не запрашиваем
    has_station = False     # есть замеры станции: ведётся проверка точности
    has_chance = False      # вероятность осадков приходит вместе с прогнозом

    def place(self, cfg):
        """Ключ выбранного места или пустая строка."""
        raise NotImplementedError

    def load(self, cfg, now, old):
        """Погода для выбранного места → (данные, ключ места). old — прежние данные этого места на этом же языке или {}."""
        raise NotImplementedError

    def choose(self, arg, cfg, now, old):
        """Проверка нового места → (данные, {поля config.json, которые его запоминают}). Место не подошло — исключение."""
        raise NotImplementedError

    def remember(self, cfg, canon):
        """Источник уточнил ключ места. True — cfg изменён, его надо сохранить."""
        return False

    def near(self, spot, cfg, now):
        """Поездки: место рядом с точкой spot {lat, lon, cc, name, region, country} → (данные, ключ, вид, км) или None."""
        return None

    def geo(self, city, data, cfg):
        """Для предупреждений: {country, region, place, names, lat, lon} — названия по-английски."""
        raise NotImplementedError
