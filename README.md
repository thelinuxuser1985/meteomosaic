# MeteoMosaic — your weather, your sources (KDE Plasma 6 widget)

Weather on your Plasma panel: now, hourly and for the week ahead, based on real weather stations
(data from [rp5](https://rp5.md)). What sets it apart: **MeteoMosaic checks itself** — every day it compares its 1- and
2-day forecasts with what the station actually measured and shows how accurate it has been over the last 30 days.
Optionally it adds the ECMWF, ICON and GFS models to the check, so you can see which one works best where you live.

MeteoMosaic — Ваша погода из Ваших источников. Погодный виджет для KDE Plasma 6, который сам проверяет точность своего прогноза (русское описание ниже).

<p align="center">
  <img src="docs/screenshots/light.png" width="32%" alt="Widget window, light theme: current weather, hourly strip and 7-day forecast">
  <img src="docs/screenshots/dark.png" width="32%" alt="Widget window, dark theme">
  <img src="docs/screenshots/rain-alert.png" width="32%" alt="Precipitation bars during heavy rain with a yellow rain alert under the hours">
</p>

*Chisinau, 25 December 2026. The heavy rain and the alert in the third picture are sample data.*

MeteoMosaic is an independent project. It is not an official app of any weather service and is not affiliated with
rp5, Open-Meteo or meteo.md. It works for places all over the world; it can also show the official forecast of the national weather service (about 95 countries).

* Panel: icon + temperature (under the icon on a vertical panel).
* Click: current weather; one button expands a 7-day forecast. The popup always fits its content.
* **Languages:** English and Russian are built in; others are single JSON files — see
  [translations/README.md](translations/README.md). Machine-made drafts for 10 more languages are waiting for a check by
  native speakers. Follows the system language, or choose one in the settings. On rp5's 12 languages, texts such as
  "Overcast" come from rp5 itself; for other languages they come from the translation file.
* Units: °C/°F, m/s · km/h · mph · knots · Beaufort, mmHg · hPa · inHg. "Auto" picks by your locale.
* City: there is no default city — after installation the widget asks you to choose one, and nothing is downloaded until
  you do. **Search**: type a city ("Berlin", "Berlin, Germany") or a country, which lists its cities, and press Enter. The address
  of **any rp5 city page** or its number can be pasted into the same field (rp5's own search only works in a browser, so it can't
  be used from a widget). **Choose by country** starts from your country (taken from the system locale, no IP lookup) →
  region → city. With a Moldovan locale there is also a quick list of district centres.
* **Second weather source — Open-Meteo** (settings → City → Weather source): for places where rp5 has no station or
  forecast, or if rp5 is unreachable. Search any place in the world by name (Open-Meteo geocoder, in the widget's language);
  the forecast comes from the best weather model for the region (`best_match`), in the city's own time zone, refreshed once
  an hour. Pressure is shown at station level, as on rp5. The accuracy check needs a station, so it works with rp5 only.
  If rp5 keeps failing, the popup offers a button to show Open-Meteo weather for the same place.
* **Tomorrow at a glance**: one line with tomorrow's forecast and how far to trust it — whether rp5 and three weather models
  (ECMWF, ICON, GFS) agree about precipitation; hover it for the usual accuracy at your place. Needs "Compare with weather models" in the settings; makes no extra requests.
* **Travel mode** (off by default): the city is chosen automatically by your IP address — when the network changes or
  every 6 hours — and looked up in rp5's lists (by name; the nearest main place of the region if the town is not listed).
* **Several sources in one window**: what one site doesn't show is filled in from another, and the source is named. The forecast and the
  amount of precipitation come from rp5, the chance of precipitation from Open-Meteo, and in Moldova tomorrow's official forecast from
  meteo.md. Hover an hour, a day or the cloud in the top card to see it. Everything beyond rp5 is optional and off by default.
* Hourly strip for the next 24 hours with precipitation bars (mm, snow in cm; hidden when dry; scroll with the mouse wheel); Arabic is shown right-to-left.
* **Alerts** (each source can be switched off in the settings): official weather warnings of your country
  (MeteoAlarm in Europe, other countries via the WMO Alert Hub catalog), earthquakes near you (USGS: M4.0+ within 300 km,
  M6.0+ within 1000 km), and sharp changes found in the rp5 forecast (strong wind, big temperature swing, heat, frost,
  heavy rain/snow). Shown as compact lines in the popup (type, level colour, time; click for the full text), a coloured
  bar under the hours they cover, a small dot on the panel icon and, optionally, a KDE notification (once per alert).
* If rp5 is unreachable or the page layout changes, the widget keeps showing the last saved data with a warning.

## Weather sources

Choose the source that suits your place; the window always says where the data comes from.

| Source | What it gives | Where |
|---|---|---|
| **rp5** (default) | weather stations, hourly and daily forecast, accuracy check | cities listed on rp5 |
| **Open-Meteo** | weather models, hourly and daily forecast, chance of precipitation | worldwide |
| **meteo.md** (extra line, not a main source yet) | official forecast for tomorrow | Moldova |
| **WMO** (extra line, not a main source) | official forecast for tomorrow from the national weather service, via [World Weather Information Service](https://worldweather.wmo.int) | places within 40 km of one of ~2200 cities in ~95 countries |

**Your national service or a local station is missing?** Each main source is a separate module, so new ones can be added, provided the
site's terms allow it. [Ask for a source](https://github.com/thelinuxuser1985/meteomosaic/issues) or write one: [CONTRIBUTING.md](CONTRIBUTING.md). There is no field in the settings for
an arbitrary site: every source needs its own small module.

## How it works

Everything is inside the widget package: the QML part and a Python script (`contents/code`, standard library only, one module
per source). The widget starts the script every 30 minutes (Open-Meteo: once an hour) and right after sleep or login if the
data is old; there are no background services. The script makes one gzip request for the city page, plus the station archive
page once a day for the accuracy check, and writes `~/.cache/meteomosaic/data.json`; the widget reads the file only when it
changes. Settings of the script: `~/.config/meteomosaic/config.json`.
Parsing is language-independent (CSS classes, not words).

## Privacy: what is sent where

* **rp5** (the domains in `RP5_DOMAINS`): the city page, every 30 minutes. For alerts, once per city, the English page of the same city.
* **City search in the settings** (only when you press Enter or "Search"): the typed text is sent to `geocoding-api.open-meteo.com`,
  unless it is a country from the rp5 list, which is matched on your computer. The chosen place is then looked up in the public
  city lists of rp5; the closed search of rp5 is not used.
* **Alerts** (only when the source is enabled): public feeds are downloaded whole and filtered **on your computer**;
  your city's coordinates are not sent. Hosts: `feeds.meteoalarm.org` (the feed is named after your country),
  `earthquake.usgs.gov` (once an hour), `severeweather.wmo.int` (feed catalog) and the alert feed of your country's weather service.
  MeteoAlarm: the smaller of your country's two feeds (Atom or JSON; sizes are compared once a week with HEAD requests)
  and, for Atom, the full text of the warnings that match your area. While the weather is calm the feed is checked
  once an hour (feeds over 300 KB every 2 hours); while a MeteoAlarm warning is active or the forecast shows dangerous
  weather in the next 48 hours, with every update (feeds over 1 MB once an hour). A country without a MeteoAlarm feed
  is asked again once a day.
  Germany: the warning feed of Deutscher Wetterdienst (`www.dwd.de`, ~20 KB, nothing when unchanged; texts in German).
  For a German rp5 city the town name (not coordinates) is looked up once at `geocoding-api.open-meteo.com` to find its district.
* **United States only, and only if you allow it** (settings checkbox or the button in the popup): official NWS alerts are
  available per point, so the city's coordinates (rounded to ~1 km) and your IP address are sent to `api.weather.gov`.
  Without the permission nothing is sent and official US alerts are not shown.
* **Forecast accuracy check with weather models, only if you allow it** (off by default; settings → Forecast accuracy, or `meteomosaic --verify-models 1`):
  every few hours the city's coordinates (rounded to ~1 km) and your IP address are sent to `api.open-meteo.com`: twice a day to save
  the ECMWF, ICON and GFS forecasts next to the rp5 forecast and compare them with the station, and every 3 hours for the chance
  of precipitation shown in tooltips. Weather data by
  [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0).
* **Open-Meteo as the weather source, only if you choose it** (settings → City → Weather source, or the button shown when
  rp5 does not respond): about once an hour the city's coordinates (rounded to ~1 km) and your IP address are sent to
  `api.open-meteo.com`; when you search for a place, the typed text is sent to `geocoding-api.open-meteo.com`.
  Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0), free for non-commercial use.
* **Moldova only, and only if you turn it on** (settings → the page with alerts and accuracy): tomorrow's forecast of the national weather
  service. One page of `www.meteo.md` is loaded twice a day; it contains all districts, yours is picked on your computer.
* **Other countries, the same checkbox, only if you turn it on**: tomorrow's official forecast from the WMO
  [World Weather Information Service](https://worldweather.wmo.int). The nearest city is picked on your computer from a bundled list; `worldweather.wmo.int`
  sees your IP address and the number of that city, twice a day.
* **Travel mode, only if you turn it on** (settings → City): your IP address is sent to `free.freeipapi.com`, which
  returns the city (the service keeps request logs). At most every 6 hours or after a network change; coordinates are
  not sent anywhere. While it is on, the city search in the settings is disabled.
* **Check for a new widget version, only if you agree** (the widget asks once after installation; settings → Updates): once a week a file with the number of the latest
  version is read from `raw.githubusercontent.com` (GitHub), which sees your IP address and the installed version. You get one notification per version.
  Only when you press *Update* is the package downloaded from the GitHub release, compared with its SHA-256 checksum and installed with
  `kpackagetool6`. A copy installed by a system package makes no such requests: the package manager updates it.
* Nothing else leaves your machine; there are no accounts, keys or analytics.

## Install

Needs Plasma 6 and `python3` (no extra Python packages). Any of these, no sudo:

    kpackagetool6 -t Plasma/Applet -i meteomosaic-1.4.plasmoid   # a ready package
    ./install.sh                                              # from this folder; also adds the `meteomosaic` console command

Then: right-click panel → *Add Widgets* → "MeteoMosaic". Updates: press *Update* in the widget window when a new version is out, then
*Restart the panel*. By hand, use `-u` instead of `-i` (or run `./install.sh` again) and
restart the shell: `systemctl --user restart plasma-plasmashell`. To remove: `./uninstall.sh`.
To build the package: `python3 -I tools/build_package.py` (the file appears in `dist/`).

## Notes

* This is a scraper of a public web page, not an official API; it may break when rp5 changes its markup.
  Please keep the request rate low (the default is 2 requests per hour) and respect rp5's terms of use.
* Alerts for the forecast-based source use fixed thresholds (wind ≥ 15 m/s or gusts ≥ 20 m/s, day-to-day change of the
  mean temperature ≥ 8 °C, ≥ 35 °C, ≤ −20 °C, heavy rain/snow). Official alerts are matched to your city by names, so they
  are best-effort outside MeteoAlarm countries; this is not a replacement for official emergency channels.
* **Time zone.** Hours, "today", alert times and the accuracy check use the city's local time, not the clock of your computer.
* **Forecast accuracy** (tooltip line and settings → Forecast accuracy; `meteomosaic --verify-report`; `~/.cache/meteomosaic/verify.json`): the forecasts for +24 and
  +48 h are compared with the rp5 weather station (which may stand outside the city) over the last 30 days; figures appear
  after 7 days of data. Days when the computer was off are skipped. Precipitation is judged from the station's reports at
  observation times only, so a short shower between them can be missed. History: `~/.local/share/meteomosaic/verify/`.
* After a failed request the script waits 10, 20, 40, then 60 minutes before asking rp5 again, so a broken page or a
  block does not turn into a flood of requests.
* **Translations.** To add or correct a language, see [translations/README.md](translations/README.md); translators are
  credited in the project.
* License: GPL-3.0-or-later. How to take part: [CONTRIBUTING.md](CONTRIBUTING.md).

## По-русски

MeteoMosaic показывает погоду на панели Plasma: сейчас, по часам и на неделю, по данным метеостанций (rp5).
Главное отличие — виджет каждый день сравнивает свой прогноз на завтра и послезавтра с замером станции и показывает
точность за 30 дней; по желанию — и моделей ECMWF, ICON, GFS. Проект независимый: это не официальное приложение
какой-либо метеослужбы, с rp5, Open-Meteo и meteo.md он не связан. Показывает погоду по всему миру, а также официальный прогноз национальной метеослужбы (около 95 стран).

**Несколько источников в одном окне:** чего нет на одном сайте, виджет берёт с другого и подписывает, откуда. Прогноз и количество
осадков — rp5, вероятность осадков — Open-Meteo, официальный прогноз на завтра — meteo.md (Молдова) или служба ВМО worldweather.wmo.int (другие страны). Подробности — при
наведении на час, на день или на облачко в верхней карточке. Всё, кроме rp5, включается по желанию.

Установка: `./install.sh` (без sudo), затем ПКМ по панели → «Добавить виджеты» → MeteoMosaic. Настройки: ПКМ по виджету →
«Настроить»: город (список, выбор по странам или ссылка на страницу rp5 / номер страницы), язык, единицы, предупреждения.
Нужны Plasma 6 и python3. Данные раз в 30 минут обновляет сам виджет; при сбое показываются последние сохранённые.

Новая версия: раз в неделю виджет читает её номер с `raw.githubusercontent.com` (GitHub), который видит ваш IP-адрес и установленную версию
(только с вашего согласия: виджет один раз спросит после установки; изменить можно в настройках → «Обновления»). О новой версии приходит одно уведомление. Скачивание с GitHub, сверка контрольной
суммы и установка — только по кнопке «Обновить» в окне виджета, затем «Перезапустить панель». Если виджет стоит из системного пакета, проверки нет.

Предупреждения: официальные (MeteoAlarm в Европе, для других стран каталог Alert Hub ВМО), землетрясения (USGS) и резкие
изменения по прогнозу rp5; каждый источник отключается в настройках. Ленты скачиваются целиком и отбираются на вашем
компьютере, координаты города не отправляются. Единственное исключение — США, только с вашего согласия (запрос в NWS с
координатами города, округлёнными до ~1 км). Подробности — в разделе Privacy выше.

Второй источник погоды — Open-Meteo (настройки → Город → Источник погоды): для мест, где у rp5 нет станции или прогноза,
и на случай недоступности rp5. Место ищется по названию (геокодер Open-Meteo), прогноз — лучшая модель для региона, по
времени города, раз в час. Выбор этого источника — согласие на отправку координат города (~1 км) и IP-адреса на
api.open-meteo.com. Проверка точности работает только с rp5 (у Open-Meteo нет станции).

**Свой источник.** Сейчас основным источником можно выбрать rp5 или Open-Meteo, дополнительно показывается прогноз национальной метеослужбы (meteo.md или ВМО). Каждый
основной источник — отдельный модуль, поэтому можно добавить и национальную метеослужбу, и сайт местной станции, если его условия
это разрешают. Попросить источник или написать модуль самому: [CONTRIBUTING.md](CONTRIBUTING.md#по-русски). Вставить любой сайт прямо в настройках нельзя.

Переводы на языки кроме русского и английского сделаны машиной. Если что-то звучит неправильно, сообщите (issue или правка):
исправление будет внесено с указанием автора перевода.
