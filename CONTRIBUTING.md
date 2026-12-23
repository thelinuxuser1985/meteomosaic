# Contributing

[English](#english) · [По-русски](#по-русски)

## English

Your country's weather service or the station in your town shows the weather better? It can become one more source in this widget.
You can **ask for it** or **write it yourself**.

### Ask for a source

Open an issue and tell us:

* the address of the site and the place you look at;
* what it shows: current weather, hourly forecast, daily forecast, warnings;
* whether it has an API or a data file (JSON, XML, CSV), and a link to its terms of use, if you know them.

There is no promise that every site will be added: it depends on its terms, on the data and on who can maintain it.

### Which sources are accepted

* **The site allows it.** The terms of use, an open licence or a written permission must allow a free program to use the data.
  The licence of our code gives no rights to other people's data. Name the source and its licence in the pull request.
* **Little traffic.** No more requests than the data changes, never more often than every 10 minutes; pause after errors.
* **Privacy.** Only what the source needs is sent. If coordinates are sent, round them to about 1 km and say so in the settings text.
  No analytics, no extra addresses. No secret keys in the code.
* **Honest data.** What the source does not have stays empty: nothing is guessed, and the source is always named in the window.
* **No new dependencies.** Python standard library only.
* **Somebody looks after it.** Sites change. If a source breaks and nobody can repair it, it will be removed.

A local station usually gives only the current weather. At the moment one source must supply both the current weather and the daily
forecast; combining a station with a forecast from another source is not supported yet. Please open an issue before writing such a module.

### Write a source

The code is in `plasmoid/contents/code/meteomosaic/`. Please write comments in English.

1. **Module.** Create `sources/yoursource.py` with a subclass of `Source` (`sources/base.py`). The best example is Open-Meteo:
   `sources/openmeteo.py` and `om_build()` in `openmeteo.py`, which shows the exact format of the data.

   | Member | Meaning |
   |---|---|
   | `name` | permanent id; it is stored in users' settings, so it can't be changed later |
   | `prefix` | beginning of the place key, for example `"xx:"`; required and unique |
   | `every` | seconds; the script never asks more often |
   | `has_station` | leave `False`: the accuracy check currently works with rp5 only |
   | `has_chance` | `True` if the forecast includes the chance of precipitation |
   | `place(cfg)` | key of the chosen place, or an empty string |
   | `choose(arg, cfg, now, old)` | checks a new place → `(data, {settings to save})`; raises an exception if it is not suitable |
   | `load(cfg, now, old)` | weather for the chosen place → `(data, place key)` |
   | `geo(city, data, cfg)` | country, region and place in English, for the alerts |
   | `near(spot, cfg, now)` | optional: the nearest place, for the travel mode |

   Units are always °C, m/s and mmHg; the widget converts them. Missing values are `None` or an empty list.
2. **Settings.** If your place needs its own field in `config.json`, add it to `load_config()` in `config.py`.
3. **List.** Add the source to `SOURCES` in `sources/__init__.py`, after the existing ones.
4. **Address.** Add the host to `FEED_HOSTS` in `net.py` and load data with `fetch_raw()` or `fetch_json()`. Other hosts are refused on
   purpose. Only HTTPS is accepted.
5. **Window and settings page.** Add the same source to `plasmoid/contents/ui/Sources.js`, in the same order. The `"search"` place
   picker uses the Open-Meteo geocoder and returns its numeric ids; if that doesn't suit your source, `configCity.qml` needs a picker of its own.
6. **Texts.** Add the texts to `plasmoid/contents/lang/en.json` and `ru.json` (if you don't speak Russian, copy the English text and say so),
   then run `python3 -I tools/build_langs.py`.

### Check it

    python3 -I tools/build_langs.py --check
    python3 -I tools/check_sources.py

A trial run in a temporary folder, without touching your own settings (replace `om:618426` with a place of your source):

    T=$(mktemp -d)
    XDG_CONFIG_HOME=$T XDG_CACHE_HOME=$T XDG_DATA_HOME=$T python3 -I plasmoid/contents/code/run.py --lang=en --city=om:618426
    cat $T/meteomosaic/data.json

Then install the widget with `./install.sh`, restart Plasma (`systemctl --user restart plasma-plasmashell`) and look at the window and
the settings page. Try it without a network, too: the last saved weather must stay in the window.

### Pull request

One source per pull request. Please write where the data comes from, what the terms allow, what is sent and how often, which places you
tested and whether you are ready to repair the module when the site changes. Add the source to "Weather sources" and "Privacy" in `README.md`.
Every module is read and tried before it is accepted.

### Other help

Translations: [translations/README.md](translations/README.md). Bug reports: write your Plasma version, the city, the source and what
you expected to see.

### Licence and forks

The project is licensed under **GPL-3.0-or-later**. By sending a contribution you agree to publish it under the same licence and confirm
that you have the right to do so. You remain its author and will be credited.

You may develop your own version. If you distribute it, the GPL requires you to provide the source code under the same licence, keep the
copyright notices and mark your changes. Please also give it a different name and widget id, so that people don't confuse the two.

---

## По-русски

Метеослужба Вашей страны или станция в Вашем городке показывает погоду точнее? Она может стать ещё одним источником в этом виджете.
Источник можно **попросить** или **написать самому**.

### Попросить источник

Откройте issue и напишите:

* адрес сайта и место, которое Вы там смотрите;
* что там есть: текущая погода, прогноз по часам, прогноз по дням, предупреждения;
* есть ли у сайта API или файл с данными (JSON, XML, CSV), и ссылку на условия использования, если знаете.

Мы не обещаем добавить любой сайт: это зависит от его условий, от данных и от того, кто сможет поддерживать модуль.

### Какие источники принимаются

* **Сайт это разрешает.** Условия использования, открытая лицензия или письменное разрешение должны позволять бесплатной программе брать
  данные. Лицензия нашего кода не даёт прав на чужие данные. Укажите источник и его лицензию в pull request.
* **Малая нагрузка.** Запрашивать не чаще, чем данные меняются, и никогда — чаще раза в 10 минут; после ошибок делать паузу.
* **Личные данные.** Отправляется только то, без чего источник не работает. Координаты округляются примерно до 1 км, и об этом сказано
  в настройках. Никакой аналитики и лишних адресов. Никаких секретных ключей в коде.
* **Честные данные.** Чего у источника нет, остаётся пустым: ничего не додумываем, источник всегда подписан в окне.
* **Без новых зависимостей.** Только стандартная библиотека Python.
* **За модулем кто-то следит.** Сайты меняются. Если источник сломался и починить его некому, он будет удалён.

Местная станция обычно даёт только текущую погоду. Сейчас один источник должен отдавать и текущую погоду, и прогноз по дням; совмещать
станцию с прогнозом из другого источника виджет пока не умеет. Прежде чем писать такой модуль, откройте issue.

### Написать источник

Код лежит в `plasmoid/contents/code/meteomosaic/`. Комментарии в коде — на английском.

1. **Модуль.** Создайте `sources/yoursource.py` с классом-наследником `Source` (`sources/base.py`). Лучший образец — Open-Meteo:
   `sources/openmeteo.py` и `om_build()` в `openmeteo.py`, там виден точный формат данных.

   | Что | Значение |
   |---|---|
   | `name` | постоянное имя; хранится в настройках пользователей, поэтому потом его менять нельзя |
   | `prefix` | начало ключа места, например `"xx:"`; обязательно и не повторяется |
   | `every` | секунды; чаще скрипт не запрашивает |
   | `has_station` | оставьте `False`: проверка точности пока работает только с rp5 |
   | `has_chance` | `True`, если в прогнозе есть вероятность осадков |
   | `place(cfg)` | ключ выбранного места или пустая строка |
   | `choose(arg, cfg, now, old)` | проверка нового места → `(данные, {что сохранить в настройках})`; не подошло — исключение |
   | `load(cfg, now, old)` | погода для выбранного места → `(данные, ключ места)` |
   | `geo(city, data, cfg)` | страна, область и место по-английски — для предупреждений |
   | `near(spot, cfg, now)` | необязательно: ближайшее место для режима поездок |

   Единицы всегда °C, м/с и мм рт. ст., пересчитывает их виджет. Чего нет — `None` или пустой список.
2. **Настройки.** Если месту нужно своё поле в `config.json`, добавьте его в `load_config()` в `config.py`.
3. **Список.** Добавьте источник в `SOURCES` в `sources/__init__.py`, после имеющихся.
4. **Адрес.** Добавьте имя сайта в `FEED_HOSTS` в `net.py` и загружайте данные через `fetch_raw()` или `fetch_json()`. Другие адреса
   намеренно запрещены. Принимается только HTTPS.
5. **Окно и настройки.** Добавьте тот же источник в `plasmoid/contents/ui/Sources.js`, в том же порядке. Выбор места `"search"` ищет
   геокодером Open-Meteo и возвращает его номера; если источнику это не подходит, нужен свой выбор места в `configCity.qml`.
6. **Тексты.** Добавьте их в `plasmoid/contents/lang/en.json` и `ru.json`, затем запустите `python3 -I tools/build_langs.py`.

### Проверить

    python3 -I tools/build_langs.py --check
    python3 -I tools/check_sources.py

Пробный запуск во временной папке, Ваши настройки не затрагиваются (вместо `om:618426` — место Вашего источника):

    T=$(mktemp -d)
    XDG_CONFIG_HOME=$T XDG_CACHE_HOME=$T XDG_DATA_HOME=$T python3 -I plasmoid/contents/code/run.py --lang=ru --city=om:618426
    cat $T/meteomosaic/data.json

Затем установите виджет через `./install.sh`, перезапустите Plasma (`systemctl --user restart plasma-plasmashell`) и посмотрите окно и
страницу настроек. Проверьте и без сети: в окне должна остаться последняя сохранённая погода.

### Pull request

Один источник — один pull request. Напишите, откуда данные и что разрешают условия, что и как часто отправляется, какие места Вы проверили
и готовы ли чинить модуль, когда сайт изменится. Добавьте источник в разделы «Weather sources» и «Privacy» в `README.md`.
Каждый модуль перед принятием читается и проверяется в работе.

### Чем ещё можно помочь

Переводы: [translations/README.md](translations/README.md). Сообщения об ошибках: укажите версию Plasma, город, источник и что Вы
ожидали увидеть.

### Лицензия и форки

Проект распространяется под **GPL-3.0-or-later**. Отправляя свой код, Вы соглашаетесь опубликовать его под той же лицензией и
подтверждаете, что имеете на это право. Вы остаётесь его автором и будете указаны.

Можно развивать и свою версию. Если Вы её распространяете, GPL требует давать исходный код под той же лицензией, сохранять указания
авторства и отмечать свои изменения. Просим также дать ей другое название и другой id виджета, чтобы их не путали.
