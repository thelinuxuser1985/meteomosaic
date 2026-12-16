.pragma library

// Подписи виджета на языках сайта rp5 и пересчёт единиц измерения.
// Данные скрипт хранит в метрических единицах (°C, м/с, мм рт. ст.).

var SITE_LANGS = ["ru", "ua", "be", "ro", "en", "de", "es", "fr", "pt", "tr", "ar", "cn"]

var LOCALES = { ru: "ru_RU", ua: "uk_UA", be: "be_BY", ro: "ro_RO", en: "en_US", de: "de_DE",
                es: "es_ES", fr: "fr_FR", pt: "pt_PT", tr: "tr_TR", ar: "ar", cn: "zh_CN" }

var LANG_NAMES = { ru: "Русский", ua: "Українська", be: "Беларуская", ro: "Română", en: "English",
                   de: "Deutsch", es: "Español", fr: "Français", pt: "Português", tr: "Türkçe",
                   ar: "العربية", cn: "中文" }

// Код локали Qt (ru_RU, uk_UA, zh_CN, en_US...) -> код языка сайта
function siteLang(localeName) {
    var c = String(localeName || "").toLowerCase().split(/[_.@-]/)[0]
    if (c === "uk") c = "ua"
    if (c === "zh") c = "cn"
    return SITE_LANGS.indexOf(c) >= 0 ? c : "en"
}

// Язык по настройке: "auto" — язык системы
function effectiveLang(setting, localeName) {
    return SITE_LANGS.indexOf(setting) >= 0 ? setting : siteLang(localeName)
}

var T = {
    en: {
        c_general: "General",
        today: "Today", tomorrow: "Tomorrow", feels: "feels like", wind: "Wind", gusts: "gusts", calm: "calm", dew: "Dew point",
        pressure: "Pressure", humidity: "Humidity", precip: "Precipitation", none: "none",
        forecast: "7-day forecast", collapse: "Collapse", source: "Source: rp5", updated: "Updated",
        now: "just now", ago_min: "{n} min ago", ago_h: "{n} h ago", ago_d: "{n} d ago",
        settings: "Widget settings…", retry_at: "{site} is not responding. Next attempt after {time}.", fresh: "Data is up to date",
        refresh: "Refresh now", updating: "Updating…", nodata: "No data yet", nodata_hint: "Run: systemctl --user start truecast.service",
        stale: "Could not refresh, showing saved data ({age})", city_failed: "City not changed",
        c_city: "City:", c_link: "rp5 link:", c_check: "Check", c_checking: "Checking…", c_found: "Found",
        c_unsuitable: "Not suitable", c_cant: "Could not check (is ~/.local/bin/truecast installed?)",
        c_hint: "Any city in the world from rp5 can be used: pick it with “Choose by country…”. Not found? Find the city on rp5 in a browser (their search works only there), open its page and paste the address here. A page number works too.",
        b_browse: "Choose by country…", b_country: "— country —", b_region: "— region / district —", b_loading: "Loading list…", b_error: "Could not load the list",
        c_custom: "Other (by link)", c_language: "Language:", c_auto: "Auto (system)", c_units: "Units",
        c_dim: "Desktop look:", c_dim_off: "Normal", c_dim_always: "Always dimmed",
        c_p_place: "Place and units", c_p_look: "Appearance", c_sec_window: "Widget window", c_sec_desktop: "Desktop", c_p_alv: "Alerts and accuracy",
        c_auto_short: "Auto",
        c_sec_panel: "Panel look", c_pshow: "Show:", c_pshow_both: "Icon and temperature", c_pshow_temp: "Temperature only", c_pshow_icon: "Icon only", c_font: "Font:", c_font_manual: "Manual", c_font_choose: "Choose font…",
        c_dim_tr: "Dimmed transparency:", c_dim_sat: "Color fade:",
        c_dim_hover: "Dimmed unless the pointer is over it",
        c_hshow: "Show hourly forecast",
        c_hstep: "Hourly forecast step:", u_h: "h",
        c_temp: "Temperature:", c_windu: "Wind speed:", c_pressu: "Pressure:",
        al_official: "Weather warning", al_wind: "Strong wind, up to {v}", al_heat: "Extreme heat, up to {v}", al_frost: "Severe frost, down to {v}", al_up: "Sharp warming by {v}",
        al_down: "Sharp cooling by {v}", al_rain: "Heavy rain expected", al_snow: "Heavy snow expected", al_quake: "Earthquake M{m}, {km} km away", al_details: "Details",
        ev_wind: "Wind", ev_snow: "Snow / ice", ev_thunder: "Thunderstorms", ev_fog: "Fog", ev_heat: "Heat", ev_cold: "Cold", ev_coastal: "Coastal event", ev_fire: "Fire danger", ev_avalanche: "Avalanches", ev_rain: "Rain", ev_flood: "Flooding", ev_rainflood: "Rain and flooding", lvl1: "yellow", lvl2: "orange", lvl3: "red", al_from_to: "from {a} to {b}", al_from: "from {a}", al_until: "until {b}", al_nolang: "no text in English", al_tomorrow: "tomorrow",
        c_source: "Weather source", c_src_rp5: "rp5 — weather stations and rp5 forecast", c_src_om: "Open-Meteo — weather models, worldwide", c_om_hint: "With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0).", c_om_place: "Place", c_om_ph: "City name", c_om_find: "Search", c_om_pick: "Choose a place ({n} found)", c_om_none: "Nothing found", c_om_now: "Selected", src_om: "Source: Open-Meteo", om_fb: "Show Open-Meteo weather", om_fb_note: "rp5 does not respond. You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com.", v_om_na: "Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with.",
        al_src_fc: "rp5 forecast", c_alerts: "Alerts", c_al_official: "Official weather warnings", c_al_quake: "Earthquakes nearby (USGS)", c_al_forecast: "Sharp changes by the rp5 forecast", c_al_notify: "Desktop notifications for new alerts",
        al_us_need: "Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it.", al_us_allow: "Allow", c_al_precise: "United States: official NWS alerts by city coordinates", c_al_precise_hint: "US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work).",
        v_tip: "rp5 accuracy, 30 days: ±{e}", v_tip_pr: "precipitation {p} %", v_collect: "Forecast accuracy: collecting data, {n} of {m} days", c_verify: "Forecast accuracy", c_v_on: "Check the forecast against the weather station", c_v_hint: "Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times.", c_v_models: "Compare with weather models (ECMWF, ICON, GFS)", c_v_models_hint: "Twice a day your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0).", c_v_d1: "tomorrow", c_v_d2: "in 2 days", c_v_row: "error ±{e}, bias {b}, within {t}: {h} %", c_v_pr: "precipitation right: {p} % of {n} d", c_v_best: "Most accurate for tomorrow: {s}", c_v_note: "Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data.",
        c_p_alerts: "Alerts", c_p_city: "City", c_p_units: "Language and units",
        no_city: "City not chosen yet", no_city_btn: "Choose city…",
        c_travel: "Travel:", c_autoloc: "Choose the city automatically by IP address", c_autoloc_hint: "When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. A city chosen by hand is replaced while this is on.", loc_by_ip: "By IP: {p}", loc_nf: "“{n}” (by IP) not found on rp5, showing the chosen city",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mph", u_kn: "knots", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    ru: {
        c_general: "Основные",
        today: "Сегодня", tomorrow: "Завтра", feels: "ощущается как", wind: "Ветер", gusts: "порывы", calm: "штиль", dew: "Точка росы",
        pressure: "Давление", humidity: "Влажность", precip: "Осадки", none: "нет",
        forecast: "Прогноз на 7 дней", collapse: "Свернуть", source: "Источник: rp5", updated: "Обновлено",
        now: "только что", ago_min: "{n} мин назад", ago_h: "{n} ч назад", ago_d: "{n} дн назад",
        settings: "Настройки виджета…", retry_at: "{site} не отвечает. Следующая попытка — после {time}.", fresh: "Данные свежие",
        refresh: "Обновить сейчас", updating: "Обновление…", nodata: "Данных пока нет", nodata_hint: "Запустите: systemctl --user start truecast.service",
        stale: "Не удалось обновить данные, показаны сохранённые ({age})", city_failed: "Город не изменён",
        c_city: "Город:", c_link: "Ссылка на rp5:", c_check: "Проверить", c_checking: "Проверяю…", c_found: "Найдено",
        c_unsuitable: "Не подходит", c_cant: "Не удалось проверить (установлен ли ~/.local/bin/truecast?)",
        c_hint: "Подойдёт любой город мира с rp5: выберите его кнопкой «Выбрать по странам…». Не нашли? Найдите город на rp5 в браузере (поиск там работает только в браузере), откройте его страницу и вставьте адрес сюда. Подойдёт и просто номер страницы.",
        b_browse: "Выбрать по странам…", b_country: "— страна —", b_region: "— регион / район —", b_loading: "Загружаю список…", b_error: "Не удалось загрузить список",
        c_custom: "Другой (по ссылке)", c_language: "Язык:", c_auto: "Авто (как в системе)", c_units: "Единицы",
        c_dim: "Вид на рабочем столе:", c_dim_off: "Обычный", c_dim_always: "Всегда приглушён",
        c_p_place: "Место и единицы", c_p_look: "Внешний вид", c_sec_window: "Окно виджета", c_sec_desktop: "Рабочий стол", c_p_alv: "Оповещения и точность",
        c_auto_short: "Авто",
        c_sec_panel: "Вид в панели", c_pshow: "Показывать:", c_pshow_both: "Значок и температуру", c_pshow_temp: "Только температуру", c_pshow_icon: "Только значок", c_font: "Шрифт:", c_font_manual: "Вручную", c_font_choose: "Выбрать шрифт…",
        c_dim_tr: "Прозрачность в приглушённом виде:", c_dim_sat: "Обесцвечивание:",
        c_dim_hover: "Приглушён, пока не наведён курсор",
        c_hshow: "Показывать почасовой прогноз",
        c_hstep: "Шаг почасового прогноза:", u_h: "ч",
        c_temp: "Температура:", c_windu: "Скорость ветра:", c_pressu: "Давление:",
        al_official: "Предупреждение о погоде", al_wind: "Сильный ветер, до {v}", al_heat: "Сильная жара, до {v}", al_frost: "Сильный мороз, до {v}", al_up: "Резкое потепление на {v}",
        al_down: "Резкое похолодание на {v}", al_rain: "Ожидается сильный дождь", al_snow: "Ожидается сильный снег", al_quake: "Землетрясение M{m}, в {km} км", al_details: "Подробнее",
        ev_wind: "Ветер", ev_snow: "Снег / гололёд", ev_thunder: "Грозы", ev_fog: "Туман", ev_heat: "Жара", ev_cold: "Холод", ev_coastal: "Шторм на побережье", ev_fire: "Пожароопасность", ev_avalanche: "Лавины", ev_rain: "Дождь", ev_flood: "Наводнение", ev_rainflood: "Дождь и паводок", lvl1: "жёлтый", lvl2: "оранжевый", lvl3: "красный", al_from_to: "с {a} до {b}", al_from: "с {a}", al_until: "до {b}", al_nolang: "нет текста на русском", al_tomorrow: "завтра",
        c_source: "Источник погоды", c_src_rp5: "rp5 — метеостанции и прогноз rp5", c_src_om: "Open-Meteo — модели погоды, весь мир", c_om_hint: "С Open-Meteo координаты города (с округлением до ~1 км) и ваш IP-адрес уходят на api.open-meteo.com примерно раз в час; при поиске введённый текст уходит на geocoding-api.open-meteo.com. Больше ничего не отправляется. Данные о погоде: Open-Meteo.com (CC BY 4.0).", c_om_place: "Место", c_om_ph: "Название города", c_om_find: "Найти", c_om_pick: "Выберите место (найдено: {n})", c_om_none: "Ничего не найдено", c_om_now: "Выбрано", src_om: "Источник: Open-Meteo", om_fb: "Показать погоду Open-Meteo", om_fb_note: "rp5 не отвечает. Можно переключиться на Open-Meteo: координаты города (с округлением до ~1 км) уйдут на api.open-meteo.com.", v_om_na: "Проверка точности работает только с источником rp5: у Open-Meteo нет метеостанции для сравнения.",
        al_src_fc: "прогноз rp5", c_alerts: "Предупреждения", c_al_official: "Официальные штормовые предупреждения", c_al_quake: "Землетрясения поблизости (USGS)", c_al_forecast: "Резкие изменения по прогнозу rp5", c_al_notify: "Уведомления на рабочем столе о новых предупреждениях",
        al_us_need: "Официальные предупреждения США (NWS) нельзя показать, не отправив координаты вашего города (с округлением до ~1 км) на api.weather.gov — сервер правительства США. Без вашего разрешения ничего не отправляется.", al_us_allow: "Разрешить", c_al_precise: "США: официальные предупреждения NWS по координатам города", c_al_precise_hint: "Только для городов США. Национальная метеослужба выдаёт предупреждения по точке, поэтому на api.weather.gov уходят координаты города (с округлением до ~1 км) и ваш IP-адрес, больше ничего. Если выключено, официальные предупреждения для городов США не показываются (землетрясения и предупреждения по прогнозу rp5 работают).",
        v_tip: "Точность rp5 за 30 дн.: ±{e}", v_tip_pr: "осадки {p} %", v_collect: "Точность прогноза: собираю данные, {n} из {m} дн.", c_verify: "Точность прогноза", c_v_on: "Проверять прогноз по метеостанции", c_v_hint: "Раз в сутки прогноз на завтра и послезавтра сохраняется, а потом сравнивается с тем, что измерила метеостанция rp5. Всё хранится на этом компьютере. Дни, когда компьютер выключен, пропускаются; осадки проверяются только в сроки наблюдений.", c_v_models: "Сравнивать с погодными моделями (ECMWF, ICON, GFS)", c_v_models_hint: "Два раза в сутки координаты города (с округлением до ~1 км) и ваш IP-адрес уходят на api.open-meteo.com. Пока выключено, ничего не отправляется. Данные о погоде: Open-Meteo.com (CC BY 4.0).", c_v_d1: "на завтра", c_v_d2: "на 2 дня", c_v_row: "ошибка ±{e}, сдвиг {b}, в пределах {t}: {h} %", c_v_pr: "осадки верно: {p} % из {n} дн.", c_v_best: "Точнее всех на завтра: {s}", c_v_note: "Эталон — метеостанция rp5 (может стоять за городом). Цифры появятся, когда наберётся {m} дн. данных.",
        c_p_alerts: "Оповещения", c_p_city: "Город", c_p_units: "Язык и единицы",
        no_city: "Город ещё не выбран", no_city_btn: "Выбрать город…",
        c_travel: "Поездки:", c_autoloc: "Определять город автоматически по IP-адресу", c_autoloc_hint: "При смене сети (или раз в 6 ч) ваш IP-адрес уходит на free.freeipapi.com, он возвращает город, а виджет находит его на rp5. Сервис ведёт журнал запросов. Точность — до города: через мобильный интернет может показать город оператора. Пока включено, выбранный вручную город заменяется.", loc_by_ip: "По IP: {p}", loc_nf: "«{n}» (по IP) не найден на rp5, показан выбранный город",
        u_ms: "м/с", u_kmh: "км/ч", u_mph: "миль/ч", u_kn: "узлы", u_bft: "б. Бофорта", u_mmhg: "мм рт. ст.", u_hpa: "гПа", u_inhg: "дюймы рт. ст."
    },
    ua: {
        c_general: "Основні",
        today: "Сьогодні", tomorrow: "Завтра", feels: "відчувається як", wind: "Вітер", gusts: "пориви", calm: "штиль", dew: "Точка роси",
        pressure: "Тиск", humidity: "Вологість", precip: "Опади", none: "немає",
        forecast: "Прогноз на 7 днів", collapse: "Згорнути", source: "Джерело: rp5", updated: "Оновлено",
        now: "щойно", ago_min: "{n} хв тому", ago_h: "{n} год тому", ago_d: "{n} дн тому",
        settings: "Налаштування віджета…", retry_at: "{site} не відповідає. Наступна спроба — після {time}.", fresh: "Дані свіжі",
        refresh: "Оновити зараз", updating: "Оновлення…", nodata: "Даних поки немає", nodata_hint: "Запустіть: systemctl --user start truecast.service",
        stale: "Не вдалося оновити дані, показано збережені ({age})", city_failed: "Місто не змінено",
        c_city: "Місто:", c_link: "Посилання на rp5:", c_check: "Перевірити", c_checking: "Перевіряю…", c_found: "Знайдено",
        c_unsuitable: "Не підходить", c_cant: "Не вдалося перевірити (чи встановлено ~/.local/bin/truecast?)",
        c_hint: "Підійде будь-яке місто світу з rp5: оберіть його кнопкою «Обрати за країнами…». Не знайшли? Знайдіть місто на rp5 у браузері (пошук там працює лише в браузері), відкрийте його сторінку та вставте адресу сюди. Підійде й просто номер сторінки.",
        b_browse: "Обрати за країнами…", b_country: "— країна —", b_region: "— регіон / район —", b_loading: "Завантажую список…", b_error: "Не вдалося завантажити список",
        c_custom: "Інше (за посиланням)", c_language: "Мова:", c_auto: "Авто (як у системі)", c_units: "Одиниці",
        c_dim: "Вигляд на робочому столі:", c_dim_off: "Звичайний", c_dim_always: "Завжди приглушений",
        c_p_place: "Місце й одиниці", c_p_look: "Зовнішній вигляд", c_sec_window: "Вікно віджета", c_sec_desktop: "Робочий стіл", c_p_alv: "Сповіщення й точність",
        c_auto_short: "Авто",
        c_sec_panel: "Вигляд на панелі", c_pshow: "Показувати:", c_pshow_both: "Значок і температуру", c_pshow_temp: "Лише температуру", c_pshow_icon: "Лише значок", c_font: "Шрифт:", c_font_manual: "Вручну", c_font_choose: "Вибрати шрифт…",
        c_dim_tr: "Прозорість у приглушеному вигляді:", c_dim_sat: "Знебарвлення:",
        c_dim_hover: "Приглушений, доки не наведено курсор",
        c_hshow: "Показувати погодинний прогноз",
        c_hstep: "Крок погодинного прогнозу:", u_h: "год",
        c_temp: "Температура:", c_windu: "Швидкість вітру:", c_pressu: "Тиск:",
        al_official: "Попередження про погоду", al_wind: "Сильний вітер, до {v}", al_heat: "Сильна спека, до {v}", al_frost: "Сильний мороз, до {v}", al_up: "Різке потепління на {v}",
        al_down: "Різке похолодання на {v}", al_rain: "Очікується сильний дощ", al_snow: "Очікується сильний сніг", al_quake: "Землетрус M{m}, за {km} км", al_details: "Докладніше",
        ev_wind: "Вітер", ev_snow: "Сніг / ожеледь", ev_thunder: "Грози", ev_fog: "Туман", ev_heat: "Спека", ev_cold: "Холод", ev_coastal: "Шторм на узбережжі", ev_fire: "Пожежна небезпека", ev_avalanche: "Лавини", ev_rain: "Дощ", ev_flood: "Повінь", ev_rainflood: "Дощ і паводок", lvl1: "жовтий", lvl2: "помаранчевий", lvl3: "червоний", al_from_to: "з {a} до {b}", al_from: "з {a}", al_until: "до {b}", al_nolang: "немає тексту українською", al_tomorrow: "завтра",
        c_source: "Джерело погоди", c_src_rp5: "rp5 — метеостанції та прогноз rp5", c_src_om: "Open-Meteo — моделі погоди, весь світ", c_om_hint: "З Open-Meteo координати міста (з округленням до ~1 км) та ваша IP-адреса надсилаються на api.open-meteo.com приблизно раз на годину; під час пошуку введений текст надсилається на geocoding-api.open-meteo.com. Більше нічого не надсилається. Дані про погоду: Open-Meteo.com (CC BY 4.0).", c_om_place: "Місце", c_om_ph: "Назва міста", c_om_find: "Знайти", c_om_pick: "Виберіть місце (знайдено: {n})", c_om_none: "Нічого не знайдено", c_om_now: "Вибрано", src_om: "Джерело: Open-Meteo", om_fb: "Показати погоду Open-Meteo", om_fb_note: "rp5 не відповідає. Можна перейти на Open-Meteo: координати міста (з округленням до ~1 км) буде надіслано на api.open-meteo.com.", v_om_na: "Перевірка точності працює лише з джерелом rp5: у Open-Meteo немає метеостанції для порівняння.",
        al_src_fc: "прогноз rp5", c_alerts: "Попередження", c_al_official: "Офіційні штормові попередження", c_al_quake: "Землетруси поблизу (USGS)", c_al_forecast: "Різкі зміни за прогнозом rp5", c_al_notify: "Сповіщення на робочому столі про нові попередження",
        al_us_need: "Офіційні попередження США (NWS) не можна показати без надсилання координат вашого міста (з округленням до ~1 км) на api.weather.gov — сервер уряду США. Без вашого дозволу нічого не надсилається.", al_us_allow: "Дозволити", c_al_precise: "США: офіційні попередження NWS за координатами міста", c_al_precise_hint: "Лише для міст США. Національна метеослужба видає попередження для точки, тому на api.weather.gov надсилаються координати міста (з округленням до ~1 км) та ваша IP-адреса, більше нічого. Якщо вимкнено, офіційні попередження для міст США не показуються (землетруси й попередження за прогнозом rp5 працюють).",
        v_tip: "Точність rp5 за 30 дн.: ±{e}", v_tip_pr: "опади {p} %", v_collect: "Точність прогнозу: збираю дані, {n} з {m} дн.", c_verify: "Точність прогнозу", c_v_on: "Перевіряти прогноз за метеостанцією", c_v_hint: "Раз на добу прогноз на завтра й післязавтра зберігається, а потім порівнюється з тим, що виміряла метеостанція rp5. Усе зберігається на цьому комп’ютері. Дні, коли комп’ютер вимкнено, пропускаються; опади перевіряються лише в терміни спостережень.", c_v_models: "Порівнювати з погодними моделями (ECMWF, ICON, GFS)", c_v_models_hint: "Двічі на добу координати міста (з округленням до ~1 км) та ваша IP-адреса надсилаються на api.open-meteo.com. Поки вимкнено, нічого не надсилається. Дані про погоду: Open-Meteo.com (CC BY 4.0).", c_v_d1: "на завтра", c_v_d2: "на 2 дні", c_v_row: "похибка ±{e}, зсув {b}, у межах {t}: {h} %", c_v_pr: "опади правильно: {p} % з {n} дн.", c_v_best: "Найточніший на завтра: {s}", c_v_note: "Еталон — метеостанція rp5 (може стояти за містом). Цифри з’являться, коли набереться {m} дн. даних.",
        c_p_alerts: "Сповіщення", c_p_city: "Місто", c_p_units: "Мова та одиниці",
        no_city: "Місто ще не вибрано", no_city_btn: "Вибрати місто…",
        c_travel: "Подорожі:", c_autoloc: "Визначати місто автоматично за IP-адресою", c_autoloc_hint: "Під час зміни мережі (або раз на 6 год) ваша IP-адреса надсилається на free.freeipapi.com, він повертає місто, а віджет знаходить його на rp5. Сервіс веде журнал запитів. Точність — до міста: через мобільний інтернет може показати місто оператора. Поки увімкнено, вибране вручну місто замінюється.", loc_by_ip: "За IP: {p}", loc_nf: "«{n}» (за IP) не знайдено на rp5, показано вибране місто",
        u_ms: "м/с", u_kmh: "км/год", u_mph: "миль/год", u_kn: "вузли", u_bft: "б. Бофорта", u_mmhg: "мм рт. ст.", u_hpa: "гПа", u_inhg: "дюйми рт. ст."
    },
    be: {
        c_general: "Асноўныя",
        today: "Сёння", tomorrow: "Заўтра", feels: "адчуваецца як", wind: "Вецер", gusts: "парывы", calm: "штыль", dew: "Кропка расы",
        pressure: "Ціск", humidity: "Вільготнасць", precip: "Ападкі", none: "няма",
        forecast: "Прагноз на 7 дзён", collapse: "Згарнуць", source: "Крыніца: rp5", updated: "Абноўлена",
        now: "толькі што", ago_min: "{n} хв таму", ago_h: "{n} гадз таму", ago_d: "{n} дн таму",
        settings: "Налады віджэта…", retry_at: "{site} не адказвае. Наступная спроба — пасля {time}.", fresh: "Даныя свежыя",
        refresh: "Абнавіць зараз", updating: "Абнаўленне…", nodata: "Даных пакуль няма", nodata_hint: "Запусціце: systemctl --user start truecast.service",
        stale: "Не ўдалося абнавіць даныя, паказаны захаваныя ({age})", city_failed: "Горад не зменены",
        c_city: "Горад:", c_link: "Спасылка на rp5:", c_check: "Праверыць", c_checking: "Правяраю…", c_found: "Знойдзена",
        c_unsuitable: "Не падыходзіць", c_cant: "Не ўдалося праверыць (ці ўсталяваны ~/.local/bin/truecast?)",
        c_hint: "Падыдзе любы горад свету з rp5: абярыце яго кнопкай «Выбраць па краінах…». Не знайшлі? Знайдзіце горад на rp5 у браўзеры (пошук там працуе толькі ў браўзеры), адкрыйце яго старонку і ўстаўце адрас сюды. Падыдзе і проста нумар старонкі.",
        b_browse: "Выбраць па краінах…", b_country: "— краіна —", b_region: "— рэгіён / раён —", b_loading: "Загружаю спіс…", b_error: "Не ўдалося загрузіць спіс",
        c_custom: "Іншы (па спасылцы)", c_language: "Мова:", c_auto: "Аўто (як у сістэме)", c_units: "Адзінкі",
        c_dim: "Выгляд на працоўным стале:", c_dim_off: "Звычайны", c_dim_always: "Заўсёды прыглушаны",
        c_p_place: "Месца і адзінкі", c_p_look: "Знешні выгляд", c_sec_window: "Акно віджэта", c_sec_desktop: "Працоўны стол", c_p_alv: "Абвесткі і дакладнасць",
        c_auto_short: "Аўта",
        c_sec_panel: "Выгляд на панэлі", c_pshow: "Паказваць:", c_pshow_both: "Значок і тэмпературу", c_pshow_temp: "Толькі тэмпературу", c_pshow_icon: "Толькі значок", c_font: "Шрыфт:", c_font_manual: "Уручную", c_font_choose: "Выбраць шрыфт…",
        c_dim_tr: "Празрыстасць у прыглушаным выглядзе:", c_dim_sat: "Абяскольваванне:",
        c_dim_hover: "Прыглушаны, пакуль не навядзены курсор",
        c_hshow: "Паказваць пагадзінны прагноз",
        c_hstep: "Крок пагадзіннага прагнозу:", u_h: "гадз",
        c_temp: "Тэмпература:", c_windu: "Хуткасць ветру:", c_pressu: "Ціск:",
        al_official: "Папярэджанне пра надвор’е", al_wind: "Моцны вецер, да {v}", al_heat: "Моцная спёка, да {v}", al_frost: "Моцны мароз, да {v}", al_up: "Рэзкае пацяпленне на {v}",
        al_down: "Рэзкае пахаладанне на {v}", al_rain: "Чакаецца моцны дождж", al_snow: "Чакаецца моцны снег", al_quake: "Землятрус M{m}, у {km} км", al_details: "Падрабязней",
        ev_wind: "Вецер", ev_snow: "Снег / галалёд", ev_thunder: "Навальніцы", ev_fog: "Туман", ev_heat: "Спёка", ev_cold: "Холад", ev_coastal: "Шторм на ўзбярэжжы", ev_fire: "Пажарная небяспека", ev_avalanche: "Лавіны", ev_rain: "Дождж", ev_flood: "Паводка", ev_rainflood: "Дождж і паводка", lvl1: "жоўты", lvl2: "аранжавы", lvl3: "чырвоны", al_from_to: "з {a} да {b}", al_from: "з {a}", al_until: "да {b}", al_nolang: "няма тэксту па-беларуску", al_tomorrow: "заўтра",
        c_source: "Крыніца надвор’я", c_src_rp5: "rp5 — метэастанцыі і прагноз rp5", c_src_om: "Open-Meteo — мадэлі надвор’я, увесь свет", c_om_hint: "З Open-Meteo каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас адпраўляюцца на api.open-meteo.com прыкладна раз на гадзіну; пры пошуку ўведзены тэкст ідзе на geocoding-api.open-meteo.com. Болей нічога не адпраўляецца. Даныя пра надвор’е: Open-Meteo.com (CC BY 4.0).", c_om_place: "Месца", c_om_ph: "Назва горада", c_om_find: "Знайсці", c_om_pick: "Выберыце месца (знойдзена: {n})", c_om_none: "Нічога не знойдзена", c_om_now: "Выбрана", src_om: "Крыніца: Open-Meteo", om_fb: "Паказаць надвор’е Open-Meteo", om_fb_note: "rp5 не адказвае. Можна пераключыцца на Open-Meteo: каардынаты горада (з акругленнем да ~1 км) будуць адпраўлены на api.open-meteo.com.", v_om_na: "Праверка дакладнасці працуе толькі з крыніцай rp5: у Open-Meteo няма метэастанцыі для параўнання.",
        al_src_fc: "прагноз rp5", c_alerts: "Папярэджанні", c_al_official: "Афіцыйныя штармавыя папярэджанні", c_al_quake: "Землятрусы побач (USGS)", c_al_forecast: "Рэзкія змены паводле прагнозу rp5", c_al_notify: "Апавяшчэнні на працоўным стале пра новыя папярэджанні",
        al_us_need: "Афіцыйныя папярэджанні ЗША (NWS) нельга паказаць без адпраўкі каардынат вашага горада (з акругленнем да ~1 км) на api.weather.gov — сервер урада ЗША. Без вашага дазволу нічога не адпраўляецца.", al_us_allow: "Дазволіць", c_al_precise: "ЗША: афіцыйныя папярэджанні NWS па каардынатах горада", c_al_precise_hint: "Толькі для гарадоў ЗША. Нацыянальная метэаслужба выдае папярэджанні для кропкі, таму на api.weather.gov ідуць каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас, болей нічога. Калі выключана, афіцыйныя папярэджанні для гарадоў ЗША не паказваюцца (землятрусы і папярэджанні паводле прагнозу rp5 працуюць).",
        v_tip: "Дакладнасць rp5 за 30 дз.: ±{e}", v_tip_pr: "ападкі {p} %", v_collect: "Дакладнасць прагнозу: збіраю даныя, {n} з {m} дз.", c_verify: "Дакладнасць прагнозу", c_v_on: "Правяраць прагноз па метэастанцыі", c_v_hint: "Раз на суткі прагноз на заўтра і паслязаўтра захоўваецца, а потым параўноўваецца з тым, што вымерала метэастанцыя rp5. Усё захоўваецца на гэтым камп’ютары. Дні, калі камп’ютар выключаны, прапускаюцца; ападкі правяраюцца толькі ў тэрміны назіранняў.", c_v_models: "Параўноўваць з надвор’евымі мадэлямі (ECMWF, ICON, GFS)", c_v_models_hint: "Два разы на суткі каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас адпраўляюцца на api.open-meteo.com. Пакуль выключана, нічога не адпраўляецца. Даныя пра надвор’е: Open-Meteo.com (CC BY 4.0).", c_v_d1: "на заўтра", c_v_d2: "на 2 дні", c_v_row: "памылка ±{e}, зрух {b}, у межах {t}: {h} %", c_v_pr: "ападкі правільна: {p} % з {n} дз.", c_v_best: "Найдакладнейшы на заўтра: {s}", c_v_note: "Эталон — метэастанцыя rp5 (можа стаяць за горадам). Лічбы з’явяцца, калі набярэцца {m} дз. даных.",
        c_p_alerts: "Абвесткі", c_p_city: "Горад", c_p_units: "Мова і адзінкі",
        no_city: "Горад яшчэ не выбраны", no_city_btn: "Выбраць горад…",
        c_travel: "Падарожжы:", c_autoloc: "Вызначаць горад аўтаматычна па IP-адрасе", c_autoloc_hint: "Пры змене сеткі (або раз на 6 г) ваш IP-адрас адпраўляецца на free.freeipapi.com, ён вяртае горад, а віджэт знаходзіць яго на rp5. Сэрвіс вядзе журнал запытаў. Дакладнасць — да горада: праз мабільны інтэрнэт можа паказаць горад аператара. Пакуль уключана, выбраны ўручную горад замяняецца.", loc_by_ip: "Па IP: {p}", loc_nf: "«{n}» (па IP) не знойдзены на rp5, паказаны выбраны горад",
        u_ms: "м/с", u_kmh: "км/гадз", u_mph: "міль/гадз", u_kn: "вузлы", u_bft: "б. Бофарта", u_mmhg: "мм рт. сл.", u_hpa: "гПа", u_inhg: "цалі рт. сл."
    },
    ro: {
        c_general: "General",
        today: "Astăzi", tomorrow: "Mâine", feels: "se simte ca", wind: "Vânt", gusts: "rafale", calm: "calm", dew: "Punct de rouă",
        pressure: "Presiune", humidity: "Umiditate", precip: "Precipitații", none: "fără",
        forecast: "Prognoza pe 7 zile", collapse: "Restrânge", source: "Sursa: rp5", updated: "Actualizat",
        now: "chiar acum", ago_min: "acum {n} min", ago_h: "acum {n} h", ago_d: "acum {n} zile",
        settings: "Setările widgetului…", retry_at: "{site} nu răspunde. Următoarea încercare după {time}.", fresh: "Datele sunt actuale",
        refresh: "Actualizează acum", updating: "Se actualizează…", nodata: "Încă nu sunt date", nodata_hint: "Rulați: systemctl --user start truecast.service",
        stale: "Nu s-a putut actualiza, se afișează datele salvate ({age})", city_failed: "Orașul nu a fost schimbat",
        c_city: "Oraș:", c_link: "Link rp5:", c_check: "Verifică", c_checking: "Se verifică…", c_found: "Găsit",
        c_unsuitable: "Nu se potrivește", c_cant: "Nu s-a putut verifica (este instalat ~/.local/bin/truecast?)",
        c_hint: "Merge orice oraș din lume de pe rp5: alegeți-l cu butonul „Alege după țară…”. Nu l-ați găsit? Căutați-l pe rp5 în browser (căutarea lor funcționează doar acolo), deschideți pagina orașului și lipiți aici adresa. Merge și doar numărul paginii.",
        b_browse: "Alege după țară…", b_country: "— țară —", b_region: "— regiune / raion —", b_loading: "Se încarcă lista…", b_error: "Nu s-a putut încărca lista",
        c_custom: "Altul (după link)", c_language: "Limba:", c_auto: "Automat (sistem)", c_units: "Unități",
        c_dim: "Aspect pe desktop:", c_dim_off: "Normal", c_dim_always: "Mereu estompat",
        c_p_place: "Loc și unități", c_p_look: "Aspect", c_sec_window: "Fereastra widgetului", c_sec_desktop: "Desktop", c_p_alv: "Alerte și precizie",
        c_auto_short: "Auto",
        c_sec_panel: "Aspect în panou", c_pshow: "Afișează:", c_pshow_both: "Pictograma și temperatura", c_pshow_temp: "Doar temperatura", c_pshow_icon: "Doar pictograma", c_font: "Font:", c_font_manual: "Manual", c_font_choose: "Alege fontul…",
        c_dim_tr: "Transparență în modul estompat:", c_dim_sat: "Estomparea culorilor:",
        c_dim_hover: "Estompat până treci cu cursorul peste el",
        c_hshow: "Afișează prognoza orară",
        c_hstep: "Pasul prognozei orare:", u_h: "h",
        c_temp: "Temperatura:", c_windu: "Viteza vântului:", c_pressu: "Presiunea:",
        al_official: "Avertizare meteo", al_wind: "Vânt puternic, până la {v}", al_heat: "Caniculă, până la {v}", al_frost: "Ger puternic, până la {v}", al_up: "Încălzire bruscă cu {v}",
        al_down: "Răcire bruscă cu {v}", al_rain: "Ploaie torențială așteptată", al_snow: "Ninsoare abundentă așteptată", al_quake: "Cutremur M{m}, la {km} km", al_details: "Detalii",
        ev_wind: "Vânt", ev_snow: "Ninsoare / polei", ev_thunder: "Furtuni", ev_fog: "Ceață", ev_heat: "Caniculă", ev_cold: "Ger", ev_coastal: "Fenomene costiere", ev_fire: "Pericol de incendiu", ev_avalanche: "Avalanșe", ev_rain: "Ploaie", ev_flood: "Inundații", ev_rainflood: "Ploaie și inundații", lvl1: "galben", lvl2: "portocaliu", lvl3: "roșu", al_from_to: "de la {a} până la {b}", al_from: "de la {a}", al_until: "până la {b}", al_nolang: "nu există text în română", al_tomorrow: "mâine",
        c_source: "Sursa vremii", c_src_rp5: "rp5 — stații meteo și prognoza rp5", c_src_om: "Open-Meteo — modele meteo, în toată lumea", c_om_hint: "Cu Open-Meteo, coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.open-meteo.com aproximativ o dată pe oră; la căutare, textul introdus este trimis către geocoding-api.open-meteo.com. Nimic altceva nu se trimite. Date meteo: Open-Meteo.com (CC BY 4.0).", c_om_place: "Loc", c_om_ph: "Numele orașului", c_om_find: "Caută", c_om_pick: "Alegeți locul (găsite: {n})", c_om_none: "Nu s-a găsit nimic", c_om_now: "Selectat", src_om: "Sursa: Open-Meteo", om_fb: "Arată vremea Open-Meteo", om_fb_note: "rp5 nu răspunde. Puteți trece la Open-Meteo: coordonatele orașului (rotunjite la ~1 km) vor fi trimise către api.open-meteo.com.", v_om_na: "Verificarea preciziei funcționează doar cu sursa rp5: Open-Meteo nu are o stație meteo pentru comparație.",
        al_src_fc: "prognoza rp5", c_alerts: "Alerte", c_al_official: "Avertizări meteo oficiale", c_al_quake: "Cutremure în apropiere (USGS)", c_al_forecast: "Schimbări bruște după prognoza rp5", c_al_notify: "Notificări pe desktop pentru alerte noi",
        al_us_need: "Avertizările oficiale din SUA (NWS) nu pot fi afișate fără trimiterea coordonatelor orașului dvs. (rotunjite la ~1 km) către api.weather.gov, un server al guvernului SUA. Nimic nu se trimite fără acordul dvs.", al_us_allow: "Permite", c_al_precise: "SUA: avertizări oficiale NWS după coordonatele orașului", c_al_precise_hint: "Doar pentru orașe din SUA. Serviciul Național de Meteorologie oferă avertizări pentru un punct, deci coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.weather.gov, nimic altceva. Dacă e dezactivat, avertizările oficiale pentru orașele din SUA nu se afișează (cutremurele și alertele din prognoza rp5 funcționează).",
        v_tip: "Precizia rp5, 30 zile: ±{e}", v_tip_pr: "precipitații {p} %", v_collect: "Precizia prognozei: colectez date, {n} din {m} zile", c_verify: "Precizia prognozei", c_v_on: "Verifică prognoza cu stația meteo", c_v_hint: "O dată pe zi, prognoza pentru mâine și poimâine este salvată și comparată apoi cu ce a măsurat stația meteo rp5. Totul rămâne pe acest computer. Zilele în care computerul e oprit sunt omise; precipitațiile sunt verificate doar la orele de observație.", c_v_models: "Compară cu modelele meteo (ECMWF, ICON, GFS)", c_v_models_hint: "De două ori pe zi, coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.open-meteo.com. Cât timp e dezactivat, nu se trimite nimic. Date meteo: Open-Meteo.com (CC BY 4.0).", c_v_d1: "pentru mâine", c_v_d2: "peste 2 zile", c_v_row: "eroare ±{e}, abatere {b}, în {t}: {h} %", c_v_pr: "precipitații corect: {p} % din {n} zile", c_v_best: "Cel mai precis pentru mâine: {s}", c_v_note: "Referința: stația meteo rp5 (poate fi în afara orașului). Cifrele apar după {m} zile de date.",
        c_p_alerts: "Alerte", c_p_city: "Oraș", c_p_units: "Limbă și unități",
        no_city: "Orașul nu a fost ales încă", no_city_btn: "Alege orașul…",
        c_travel: "Călătorii:", c_autoloc: "Alege orașul automat după adresa IP", c_autoloc_hint: "La schimbarea rețelei (sau o dată la 6 ore) adresa IP este trimisă către free.freeipapi.com, care întoarce orașul; widgetul îl caută apoi pe rp5. Serviciul păstrează jurnale ale cererilor. Precizia este la nivel de oraș: prin internet mobil poate arăta orașul operatorului. Cât timp e activat, orașul ales manual este înlocuit.", loc_by_ip: "După IP: {p}", loc_nf: "„{n}” (după IP) nu a fost găsit pe rp5, se arată orașul ales",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mile/h", u_kn: "noduri", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    de: {
        c_general: "Allgemein",
        today: "Heute", tomorrow: "Morgen", feels: "gefühlt", wind: "Wind", gusts: "Böen", calm: "windstill", dew: "Taupunkt",
        pressure: "Luftdruck", humidity: "Luftfeuchte", precip: "Niederschlag", none: "keiner",
        forecast: "7-Tage-Vorhersage", collapse: "Einklappen", source: "Quelle: rp5", updated: "Aktualisiert",
        now: "gerade eben", ago_min: "vor {n} Min.", ago_h: "vor {n} Std.", ago_d: "vor {n} Tg.",
        settings: "Widget-Einstellungen…", retry_at: "{site} antwortet nicht. Nächster Versuch nach {time}.", fresh: "Daten sind aktuell",
        refresh: "Jetzt aktualisieren", updating: "Aktualisiere…", nodata: "Noch keine Daten", nodata_hint: "Ausführen: systemctl --user start truecast.service",
        stale: "Aktualisierung fehlgeschlagen, gespeicherte Daten ({age})", city_failed: "Ort nicht geändert",
        c_city: "Ort:", c_link: "rp5-Link:", c_check: "Prüfen", c_checking: "Prüfe…", c_found: "Gefunden",
        c_unsuitable: "Ungeeignet", c_cant: "Prüfung nicht möglich (ist ~/.local/bin/truecast installiert?)",
        c_hint: "Jeder Ort der Welt von rp5 ist möglich: Wählen Sie ihn mit „Nach Land wählen…“. Nicht gefunden? Suchen Sie den Ort auf rp5 im Browser (die Suche funktioniert nur dort), öffnen Sie seine Seite und fügen Sie die Adresse hier ein. Die Seitennummer genügt auch.",
        b_browse: "Nach Land wählen…", b_country: "— Land —", b_region: "— Region / Bezirk —", b_loading: "Liste wird geladen…", b_error: "Liste konnte nicht geladen werden",
        c_custom: "Anderer (per Link)", c_language: "Sprache:", c_auto: "Automatisch (System)", c_units: "Einheiten",
        c_dim: "Darstellung auf dem Desktop:", c_dim_off: "Normal", c_dim_always: "Immer abgedunkelt",
        c_p_place: "Ort und Einheiten", c_p_look: "Aussehen", c_sec_window: "Widget-Fenster", c_sec_desktop: "Arbeitsfläche", c_p_alv: "Warnungen und Genauigkeit",
        c_auto_short: "Auto",
        c_sec_panel: "Darstellung in der Leiste", c_pshow: "Anzeigen:", c_pshow_both: "Symbol und Temperatur", c_pshow_temp: "Nur Temperatur", c_pshow_icon: "Nur Symbol", c_font: "Schriftart:", c_font_manual: "Manuell", c_font_choose: "Schrift wählen…",
        c_dim_tr: "Transparenz im abgedunkelten Modus:", c_dim_sat: "Farbentsättigung:",
        c_dim_hover: "Abgedunkelt, bis der Zeiger darüber ist",
        c_hshow: "Stundenvorhersage anzeigen",
        c_hstep: "Schritt der Stundenvorhersage:", u_h: "Std.",
        c_temp: "Temperatur:", c_windu: "Windgeschwindigkeit:", c_pressu: "Luftdruck:",
        al_official: "Wetterwarnung", al_wind: "Starker Wind, bis {v}", al_heat: "Extreme Hitze, bis {v}", al_frost: "Strenger Frost, bis {v}", al_up: "Plötzliche Erwärmung um {v}",
        al_down: "Plötzliche Abkühlung um {v}", al_rain: "Starkregen erwartet", al_snow: "Starker Schneefall erwartet", al_quake: "Erdbeben M{m}, {km} km entfernt", al_details: "Details",
        ev_wind: "Wind", ev_snow: "Schnee / Glätte", ev_thunder: "Gewitter", ev_fog: "Nebel", ev_heat: "Hitze", ev_cold: "Kälte", ev_coastal: "Küstenereignis", ev_fire: "Waldbrandgefahr", ev_avalanche: "Lawinen", ev_rain: "Regen", ev_flood: "Hochwasser", ev_rainflood: "Regen und Hochwasser", lvl1: "gelb", lvl2: "orange", lvl3: "rot", al_from_to: "von {a} bis {b}", al_from: "ab {a}", al_until: "bis {b}", al_nolang: "kein Text auf Deutsch", al_tomorrow: "morgen",
        c_source: "Wetterquelle", c_src_rp5: "rp5 — Wetterstationen und rp5-Vorhersage", c_src_om: "Open-Meteo — Wettermodelle, weltweit", c_om_hint: "Mit Open-Meteo werden die Koordinaten des Ortes (auf ~1 km gerundet) und Ihre IP-Adresse etwa einmal pro Stunde an api.open-meteo.com gesendet; bei einer Suche geht der eingegebene Text an geocoding-api.open-meteo.com. Sonst wird nichts gesendet. Wetterdaten: Open-Meteo.com (CC BY 4.0).", c_om_place: "Ort", c_om_ph: "Ortsname", c_om_find: "Suchen", c_om_pick: "Ort wählen ({n} gefunden)", c_om_none: "Nichts gefunden", c_om_now: "Ausgewählt", src_om: "Quelle: Open-Meteo", om_fb: "Open-Meteo-Wetter anzeigen", om_fb_note: "rp5 antwortet nicht. Sie können zu Open-Meteo wechseln: Die Koordinaten des Ortes (auf ~1 km gerundet) werden an api.open-meteo.com gesendet.", v_om_na: "Die Genauigkeitsprüfung funktioniert nur mit der Quelle rp5: Open-Meteo hat keine Wetterstation zum Vergleich.",
        al_src_fc: "rp5-Vorhersage", c_alerts: "Warnungen", c_al_official: "Offizielle Wetterwarnungen", c_al_quake: "Erdbeben in der Nähe (USGS)", c_al_forecast: "Plötzliche Änderungen laut rp5-Vorhersage", c_al_notify: "Desktop-Benachrichtigungen bei neuen Warnungen",
        al_us_need: "Offizielle US-Warnungen (NWS) können nur angezeigt werden, wenn die Koordinaten Ihres Ortes (auf ~1 km gerundet) an api.weather.gov, einen Server der US-Regierung, gesendet werden. Ohne Ihre Erlaubnis wird nichts gesendet.", al_us_allow: "Erlauben", c_al_precise: "USA: offizielle NWS-Warnungen nach Ortskoordinaten", c_al_precise_hint: "Nur für Orte in den USA. Der Nationale Wetterdienst liefert Warnungen für einen Punkt, daher werden die Koordinaten des Ortes (auf ca. 1 km gerundet) und Ihre IP-Adresse an api.weather.gov gesendet, sonst nichts. Ist die Option aus, werden keine offiziellen Warnungen für US-Orte angezeigt (Erdbeben und Warnungen nach der rp5-Vorhersage funktionieren weiter).",
        v_tip: "rp5-Genauigkeit, 30 Tage: ±{e}", v_tip_pr: "Niederschlag {p} %", v_collect: "Vorhersagegenauigkeit: sammle Daten, {n} von {m} Tagen", c_verify: "Vorhersagegenauigkeit", c_v_on: "Vorhersage mit der Wetterstation prüfen", c_v_hint: "Einmal am Tag wird die Vorhersage für morgen und übermorgen gespeichert und später mit den Messwerten der rp5-Wetterstation verglichen. Alles bleibt auf diesem Computer. Tage, an denen der Computer aus ist, werden übersprungen; Niederschlag wird nur zu den Beobachtungsterminen geprüft.", c_v_models: "Mit Wettermodellen vergleichen (ECMWF, ICON, GFS)", c_v_models_hint: "Zweimal am Tag werden die Koordinaten des Ortes (auf ~1 km gerundet) und Ihre IP-Adresse an api.open-meteo.com gesendet. Solange die Option aus ist, wird nichts gesendet. Wetterdaten von Open-Meteo.com (CC BY 4.0).", c_v_d1: "für morgen", c_v_d2: "in 2 Tagen", c_v_row: "Fehler ±{e}, Abweichung {b}, innerhalb {t}: {h} %", c_v_pr: "Niederschlag richtig: {p} % von {n} T.", c_v_best: "Am genauesten für morgen: {s}", c_v_note: "Referenz: die rp5-Wetterstation (sie kann außerhalb des Ortes stehen). Werte erscheinen nach {m} Tagen Daten.",
        c_p_alerts: "Warnungen", c_p_city: "Ort", c_p_units: "Sprache und Einheiten",
        no_city: "Noch kein Ort gewählt", no_city_btn: "Ort wählen…",
        c_travel: "Reisen:", c_autoloc: "Ort automatisch über die IP-Adresse bestimmen", c_autoloc_hint: "Beim Netzwechsel (oder alle 6 Stunden) wird Ihre IP-Adresse an free.freeipapi.com gesendet, das den Ort zurückgibt; das Widget sucht ihn dann auf rp5. Der Dienst protokolliert Anfragen. Genauigkeit auf Ortsebene: über mobiles Internet kann der Ort des Anbieters erscheinen. Solange aktiv, wird ein manuell gewählter Ort ersetzt.", loc_by_ip: "Per IP: {p}", loc_nf: "„{n}“ (per IP) auf rp5 nicht gefunden, gewählter Ort wird angezeigt",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mph", u_kn: "Knoten", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    es: {
        c_general: "General",
        today: "Hoy", tomorrow: "Mañana", feels: "sensación térmica", wind: "Viento", gusts: "ráfagas", calm: "calma", dew: "Punto de rocío",
        pressure: "Presión", humidity: "Humedad", precip: "Precipitación", none: "ninguna",
        forecast: "Pronóstico a 7 días", collapse: "Contraer", source: "Fuente: rp5", updated: "Actualizado",
        now: "ahora mismo", ago_min: "hace {n} min", ago_h: "hace {n} h", ago_d: "hace {n} d",
        settings: "Ajustes del widget…", retry_at: "{site} no responde. Próximo intento después de las {time}.", fresh: "Datos actualizados",
        refresh: "Actualizar ahora", updating: "Actualizando…", nodata: "Aún no hay datos", nodata_hint: "Ejecute: systemctl --user start truecast.service",
        stale: "No se pudo actualizar, se muestran datos guardados ({age})", city_failed: "Ciudad no cambiada",
        c_city: "Ciudad:", c_link: "Enlace de rp5:", c_check: "Comprobar", c_checking: "Comprobando…", c_found: "Encontrada",
        c_unsuitable: "No válido", c_cant: "No se pudo comprobar (¿está instalado ~/.local/bin/truecast?)",
        c_hint: "Sirve cualquier ciudad del mundo de rp5: elíjala con «Elegir por país…». ¿No la encuentra? Búsquela en rp5 desde el navegador (su buscador solo funciona allí), abra la página de la ciudad y pegue aquí la dirección. También sirve el número de página.",
        b_browse: "Elegir por país…", b_country: "— país —", b_region: "— región / distrito —", b_loading: "Cargando la lista…", b_error: "No se pudo cargar la lista",
        c_custom: "Otra (por enlace)", c_language: "Idioma:", c_auto: "Automático (sistema)", c_units: "Unidades",
        c_dim: "Aspecto en el escritorio:", c_dim_off: "Normal", c_dim_always: "Siempre atenuado",
        c_p_place: "Lugar y unidades", c_p_look: "Apariencia", c_sec_window: "Ventana del widget", c_sec_desktop: "Escritorio", c_p_alv: "Alertas y precisión",
        c_auto_short: "Auto",
        c_sec_panel: "Aspecto en el panel", c_pshow: "Mostrar:", c_pshow_both: "Icono y temperatura", c_pshow_temp: "Solo temperatura", c_pshow_icon: "Solo icono", c_font: "Tipo de letra:", c_font_manual: "Manual", c_font_choose: "Elegir letra…",
        c_dim_tr: "Transparencia atenuada:", c_dim_sat: "Pérdida de color:",
        c_dim_hover: "Atenuado hasta pasar el cursor",
        c_hshow: "Mostrar pronóstico por horas",
        c_hstep: "Paso del pronóstico por horas:", u_h: "h",
        c_temp: "Temperatura:", c_windu: "Velocidad del viento:", c_pressu: "Presión:",
        al_official: "Aviso meteorológico", al_wind: "Viento fuerte, hasta {v}", al_heat: "Calor extremo, hasta {v}", al_frost: "Helada intensa, hasta {v}", al_up: "Calentamiento brusco de {v}",
        al_down: "Enfriamiento brusco de {v}", al_rain: "Se espera lluvia intensa", al_snow: "Se espera nevada intensa", al_quake: "Terremoto M{m}, a {km} km", al_details: "Detalles",
        ev_wind: "Viento", ev_snow: "Nieve / hielo", ev_thunder: "Tormentas", ev_fog: "Niebla", ev_heat: "Calor", ev_cold: "Frío", ev_coastal: "Fenómenos costeros", ev_fire: "Riesgo de incendio", ev_avalanche: "Aludes", ev_rain: "Lluvia", ev_flood: "Inundaciones", ev_rainflood: "Lluvia e inundaciones", lvl1: "amarillo", lvl2: "naranja", lvl3: "rojo", al_from_to: "de {a} a {b}", al_from: "desde {a}", al_until: "hasta {b}", al_nolang: "sin texto en español", al_tomorrow: "mañana",
        c_source: "Fuente del tiempo", c_src_rp5: "rp5 — estaciones meteorológicas y pronóstico de rp5", c_src_om: "Open-Meteo — modelos meteorológicos, todo el mundo", c_om_hint: "Con Open-Meteo, las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP se envían a api.open-meteo.com aproximadamente una vez por hora; al buscar, el texto escrito se envía a geocoding-api.open-meteo.com. No se envía nada más. Datos meteorológicos: Open-Meteo.com (CC BY 4.0).", c_om_place: "Lugar", c_om_ph: "Nombre de la ciudad", c_om_find: "Buscar", c_om_pick: "Elija un lugar ({n} encontrados)", c_om_none: "No se encontró nada", c_om_now: "Seleccionado", src_om: "Fuente: Open-Meteo", om_fb: "Mostrar el tiempo de Open-Meteo", om_fb_note: "rp5 no responde. Puede cambiar a Open-Meteo: las coordenadas de la ciudad (redondeadas a ~1 km) se enviarán a api.open-meteo.com.", v_om_na: "La comprobación de precisión solo funciona con la fuente rp5: Open-Meteo no tiene una estación meteorológica para comparar.",
        al_src_fc: "pronóstico rp5", c_alerts: "Alertas", c_al_official: "Avisos meteorológicos oficiales", c_al_quake: "Terremotos cercanos (USGS)", c_al_forecast: "Cambios bruscos según el pronóstico de rp5", c_al_notify: "Notificaciones de escritorio para alertas nuevas",
        al_us_need: "Los avisos oficiales de EE. UU. (NWS) no pueden mostrarse sin enviar las coordenadas de su ciudad (redondeadas a ~1 km) a api.weather.gov, un servidor del gobierno de EE. UU. No se envía nada sin su permiso.", al_us_allow: "Permitir", c_al_precise: "EE. UU.: avisos oficiales de NWS por coordenadas de la ciudad", c_al_precise_hint: "Solo para ciudades de EE. UU. El Servicio Meteorológico Nacional emite avisos para un punto, por lo que se envían a api.weather.gov las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP, nada más. Si está desactivado, no se muestran avisos oficiales para ciudades de EE. UU. (los terremotos y los avisos por el pronóstico de rp5 siguen funcionando).",
        v_tip: "Precisión de rp5, 30 días: ±{e}", v_tip_pr: "precipitación {p} %", v_collect: "Precisión del pronóstico: recogiendo datos, {n} de {m} días", c_verify: "Precisión del pronóstico", c_v_on: "Comprobar el pronóstico con la estación meteorológica", c_v_hint: "Una vez al día se guarda el pronóstico para mañana y pasado mañana y después se compara con lo que midió la estación de rp5. Todo queda en este ordenador. Los días con el ordenador apagado se omiten; la precipitación solo se comprueba en las horas de observación.", c_v_models: "Comparar con modelos meteorológicos (ECMWF, ICON, GFS)", c_v_models_hint: "Dos veces al día se envían a api.open-meteo.com las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP. Mientras esté desactivado, no se envía nada. Datos meteorológicos de Open-Meteo.com (CC BY 4.0).", c_v_d1: "para mañana", c_v_d2: "a 2 días", c_v_row: "error ±{e}, sesgo {b}, dentro de {t}: {h} %", c_v_pr: "precipitación acertada: {p} % de {n} d", c_v_best: "El más preciso para mañana: {s}", c_v_note: "Referencia: la estación de rp5 (puede estar fuera de la ciudad). Las cifras aparecen tras {m} días de datos.",
        c_p_alerts: "Alertas", c_p_city: "Ciudad", c_p_units: "Idioma y unidades",
        no_city: "Aún no ha elegido ciudad", no_city_btn: "Elegir ciudad…",
        c_travel: "Viajes:", c_autoloc: "Elegir la ciudad automáticamente por la dirección IP", c_autoloc_hint: "Al cambiar de red (o cada 6 horas) su dirección IP se envía a free.freeipapi.com, que devuelve la ciudad; el widget la busca en rp5. El servicio guarda registros de las solicitudes. Precisión a nivel de ciudad: con internet móvil puede mostrar la ciudad del operador. Mientras esté activado, la ciudad elegida a mano se sustituye.", loc_by_ip: "Por IP: {p}", loc_nf: "«{n}» (por IP) no encontrada en rp5; se muestra la ciudad elegida",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mph", u_kn: "nudos", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    fr: {
        c_general: "Général",
        today: "Aujourd’hui", tomorrow: "Demain", feels: "ressenti", wind: "Vent", gusts: "rafales", calm: "calme", dew: "Point de rosée",
        pressure: "Pression", humidity: "Humidité", precip: "Précipitations", none: "aucune",
        forecast: "Prévisions sur 7 jours", collapse: "Réduire", source: "Source : rp5", updated: "Mis à jour",
        now: "à l’instant", ago_min: "il y a {n} min", ago_h: "il y a {n} h", ago_d: "il y a {n} j",
        settings: "Réglages du widget…", retry_at: "{site} ne répond pas. Prochain essai après {time}.", fresh: "Données à jour",
        refresh: "Actualiser maintenant", updating: "Actualisation…", nodata: "Pas encore de données", nodata_hint: "Exécutez : systemctl --user start truecast.service",
        stale: "Actualisation impossible, données enregistrées affichées ({age})", city_failed: "Ville non modifiée",
        c_city: "Ville :", c_link: "Lien rp5 :", c_check: "Vérifier", c_checking: "Vérification…", c_found: "Trouvée",
        c_unsuitable: "Non valide", c_cant: "Vérification impossible (~/.local/bin/truecast est-il installé ?)",
        c_hint: "Toute ville du monde sur rp5 convient : choisissez-la avec « Choisir par pays… ». Introuvable ? Cherchez-la sur rp5 dans le navigateur (leur recherche ne fonctionne que là), ouvrez la page de la ville et collez ici l’adresse. Le numéro de page convient aussi.",
        b_browse: "Choisir par pays…", b_country: "— pays —", b_region: "— région / district —", b_loading: "Chargement de la liste…", b_error: "Impossible de charger la liste",
        c_custom: "Autre (par lien)", c_language: "Langue :", c_auto: "Automatique (système)", c_units: "Unités",
        c_dim: "Aspect sur le bureau :", c_dim_off: "Normal", c_dim_always: "Toujours atténué",
        c_p_place: "Lieu et unités", c_p_look: "Apparence", c_sec_window: "Fenêtre du widget", c_sec_desktop: "Bureau", c_p_alv: "Alertes et précision",
        c_auto_short: "Auto",
        c_sec_panel: "Apparence dans le tableau de bord", c_pshow: "Afficher :", c_pshow_both: "Icône et température", c_pshow_temp: "Température seule", c_pshow_icon: "Icône seule", c_font: "Police :", c_font_manual: "Manuelle", c_font_choose: "Choisir la police…",
        c_dim_tr: "Transparence atténuée :", c_dim_sat: "Désaturation :",
        c_dim_hover: "Atténué tant que le pointeur n'est pas dessus",
        c_hshow: "Afficher les prévisions horaires",
        c_hstep: "Pas des prévisions horaires :", u_h: "h",
        c_temp: "Température :", c_windu: "Vitesse du vent :", c_pressu: "Pression :",
        al_official: "Alerte météo", al_wind: "Vent fort, jusqu’à {v}", al_heat: "Chaleur extrême, jusqu’à {v}", al_frost: "Gel intense, jusqu’à {v}", al_up: "Réchauffement brusque de {v}",
        al_down: "Refroidissement brusque de {v}", al_rain: "Fortes pluies attendues", al_snow: "Fortes chutes de neige attendues", al_quake: "Séisme M{m}, à {km} km", al_details: "Détails",
        ev_wind: "Vent", ev_snow: "Neige / verglas", ev_thunder: "Orages", ev_fog: "Brouillard", ev_heat: "Canicule", ev_cold: "Grand froid", ev_coastal: "Vagues-submersion", ev_fire: "Risque d’incendie", ev_avalanche: "Avalanches", ev_rain: "Pluie", ev_flood: "Inondations", ev_rainflood: "Pluie-inondation", lvl1: "jaune", lvl2: "orange", lvl3: "rouge", al_from_to: "de {a} à {b}", al_from: "à partir de {a}", al_until: "jusqu’à {b}", al_nolang: "pas de texte en français", al_tomorrow: "demain",
        c_source: "Source météo", c_src_rp5: "rp5 — stations météo et prévisions rp5", c_src_om: "Open-Meteo — modèles météo, monde entier", c_om_hint: "Avec Open-Meteo, les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont envoyées à api.open-meteo.com environ une fois par heure ; lors d’une recherche, le texte saisi est envoyé à geocoding-api.open-meteo.com. Rien d’autre n’est envoyé. Données météo : Open-Meteo.com (CC BY 4.0).", c_om_place: "Lieu", c_om_ph: "Nom de la ville", c_om_find: "Rechercher", c_om_pick: "Choisissez un lieu ({n} trouvés)", c_om_none: "Aucun résultat", c_om_now: "Sélectionné", src_om: "Source : Open-Meteo", om_fb: "Afficher la météo Open-Meteo", om_fb_note: "rp5 ne répond pas. Vous pouvez passer à Open-Meteo : les coordonnées de la ville (arrondies à ~1 km) seront envoyées à api.open-meteo.com.", v_om_na: "La vérification de la précision ne fonctionne qu’avec la source rp5 : Open-Meteo n’a pas de station météo pour comparer.",
        al_src_fc: "prévisions rp5", c_alerts: "Alertes", c_al_official: "Alertes météo officielles", c_al_quake: "Séismes à proximité (USGS)", c_al_forecast: "Changements brusques selon les prévisions rp5", c_al_notify: "Notifications de bureau pour les nouvelles alertes",
        al_us_need: "Les alertes officielles américaines (NWS) ne peuvent être affichées sans envoyer les coordonnées de votre ville (arrondies à ~1 km) à api.weather.gov, un serveur du gouvernement américain. Rien n’est envoyé sans votre accord.", al_us_allow: "Autoriser", c_al_precise: "États-Unis : alertes officielles NWS selon les coordonnées de la ville", c_al_precise_hint: "Uniquement pour les villes des États-Unis. Le Service météorologique national émet des alertes pour un point : les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont donc envoyées à api.weather.gov, rien d’autre. Si l’option est désactivée, aucune alerte officielle n’est affichée pour les villes américaines (les séismes et les alertes issues des prévisions rp5 fonctionnent).",
        v_tip: "Précision de rp5, 30 jours : ±{e}", v_tip_pr: "précipitations {p} %", v_collect: "Précision des prévisions : collecte des données, {n} sur {m} jours", c_verify: "Précision des prévisions", c_v_on: "Vérifier la prévision avec la station météo", c_v_hint: "Une fois par jour, la prévision pour demain et après-demain est enregistrée puis comparée aux mesures de la station météo rp5. Tout reste sur cet ordinateur. Les jours où l’ordinateur est éteint sont ignorés ; les précipitations ne sont vérifiées qu’aux heures d’observation.", c_v_models: "Comparer avec les modèles météo (ECMWF, ICON, GFS)", c_v_models_hint: "Deux fois par jour, les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont envoyées à api.open-meteo.com. Tant que l’option est désactivée, rien n’est envoyé. Données météo : Open-Meteo.com (CC BY 4.0).", c_v_d1: "pour demain", c_v_d2: "à 2 jours", c_v_row: "erreur ±{e}, biais {b}, à {t} près : {h} %", c_v_pr: "précipitations justes : {p} % sur {n} j", c_v_best: "Le plus précis pour demain : {s}", c_v_note: "Référence : la station météo rp5 (elle peut être hors de la ville). Les chiffres apparaissent après {m} jours de données.",
        c_p_alerts: "Alertes", c_p_city: "Ville", c_p_units: "Langue et unités",
        no_city: "Aucune ville choisie", no_city_btn: "Choisir la ville…",
        c_travel: "Voyages :", c_autoloc: "Choisir la ville automatiquement d’après l’adresse IP", c_autoloc_hint: "Au changement de réseau (ou toutes les 6 heures), votre adresse IP est envoyée à free.freeipapi.com, qui renvoie la ville ; le widget la cherche ensuite sur rp5. Le service conserve des journaux de requêtes. Précision au niveau de la ville : via l’internet mobile, la ville de l’opérateur peut s’afficher. Tant que l’option est active, la ville choisie à la main est remplacée.", loc_by_ip: "Par IP : {p}", loc_nf: "« {n} » (par IP) introuvable sur rp5, la ville choisie est affichée",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mph", u_kn: "nœuds", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    pt: {
        c_general: "Geral",
        today: "Hoje", tomorrow: "Amanhã", feels: "sensação de", wind: "Vento", gusts: "rajadas", calm: "calmo", dew: "Ponto de orvalho",
        pressure: "Pressão", humidity: "Humidade", precip: "Precipitação", none: "nenhuma",
        forecast: "Previsão a 7 dias", collapse: "Recolher", source: "Fonte: rp5", updated: "Atualizado",
        now: "agora mesmo", ago_min: "há {n} min", ago_h: "há {n} h", ago_d: "há {n} d",
        settings: "Definições do widget…", retry_at: "{site} não responde. Próxima tentativa após as {time}.", fresh: "Dados atualizados",
        refresh: "Atualizar agora", updating: "A atualizar…", nodata: "Ainda sem dados", nodata_hint: "Execute: systemctl --user start truecast.service",
        stale: "Não foi possível atualizar, a mostrar dados guardados ({age})", city_failed: "Cidade não alterada",
        c_city: "Cidade:", c_link: "Ligação rp5:", c_check: "Verificar", c_checking: "A verificar…", c_found: "Encontrada",
        c_unsuitable: "Não serve", c_cant: "Não foi possível verificar (o ~/.local/bin/truecast está instalado?)",
        c_hint: "Serve qualquer cidade do mundo do rp5: escolha-a em «Escolher por país…». Não encontrou? Procure-a no rp5 no navegador (a pesquisa deles só funciona lá), abra a página da cidade e cole aqui o endereço. O número da página também serve.",
        b_browse: "Escolher por país…", b_country: "— país —", b_region: "— região / distrito —", b_loading: "A carregar a lista…", b_error: "Não foi possível carregar a lista",
        c_custom: "Outra (por ligação)", c_language: "Idioma:", c_auto: "Automático (sistema)", c_units: "Unidades",
        c_dim: "Aparência na área de trabalho:", c_dim_off: "Normal", c_dim_always: "Sempre escurecido",
        c_p_place: "Local e unidades", c_p_look: "Aparência", c_sec_window: "Janela do widget", c_sec_desktop: "Área de trabalho", c_p_alv: "Alertas e precisão",
        c_auto_short: "Auto",
        c_sec_panel: "Aparência no painel", c_pshow: "Mostrar:", c_pshow_both: "Ícone e temperatura", c_pshow_temp: "Apenas temperatura", c_pshow_icon: "Apenas ícone", c_font: "Tipo de letra:", c_font_manual: "Manual", c_font_choose: "Escolher letra…",
        c_dim_tr: "Transparência escurecida:", c_dim_sat: "Perda de cor:",
        c_dim_hover: "Escurecido até passar o cursor",
        c_hshow: "Mostrar previsão por hora",
        c_hstep: "Passo da previsão por hora:", u_h: "h",
        c_temp: "Temperatura:", c_windu: "Velocidade do vento:", c_pressu: "Pressão:",
        al_official: "Aviso meteorológico", al_wind: "Vento forte, até {v}", al_heat: "Calor extremo, até {v}", al_frost: "Geada intensa, até {v}", al_up: "Aquecimento brusco de {v}",
        al_down: "Arrefecimento brusco de {v}", al_rain: "Chuva forte prevista", al_snow: "Neve forte prevista", al_quake: "Sismo M{m}, a {km} km", al_details: "Detalhes",
        ev_wind: "Vento", ev_snow: "Neve / gelo", ev_thunder: "Trovoada", ev_fog: "Nevoeiro", ev_heat: "Calor", ev_cold: "Frio", ev_coastal: "Agitação marítima", ev_fire: "Risco de incêndio", ev_avalanche: "Avalanches", ev_rain: "Chuva", ev_flood: "Inundações", ev_rainflood: "Chuva e inundações", lvl1: "amarelo", lvl2: "laranja", lvl3: "vermelho", al_from_to: "de {a} a {b}", al_from: "a partir de {a}", al_until: "até {b}", al_nolang: "sem texto em português", al_tomorrow: "amanhã",
        c_source: "Fonte do tempo", c_src_rp5: "rp5 — estações meteorológicas e previsão rp5", c_src_om: "Open-Meteo — modelos meteorológicos, mundo inteiro", c_om_hint: "Com o Open-Meteo, as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.open-meteo.com cerca de uma vez por hora; numa pesquisa, o texto escrito é enviado para geocoding-api.open-meteo.com. Nada mais é enviado. Dados meteorológicos: Open-Meteo.com (CC BY 4.0).", c_om_place: "Local", c_om_ph: "Nome da cidade", c_om_find: "Pesquisar", c_om_pick: "Escolha um local ({n} encontrados)", c_om_none: "Nada encontrado", c_om_now: "Selecionado", src_om: "Fonte: Open-Meteo", om_fb: "Mostrar o tempo do Open-Meteo", om_fb_note: "O rp5 não responde. Pode mudar para o Open-Meteo: as coordenadas da cidade (arredondadas a ~1 km) serão enviadas para api.open-meteo.com.", v_om_na: "A verificação de precisão só funciona com a fonte rp5: o Open-Meteo não tem uma estação meteorológica para comparar.",
        al_src_fc: "previsão rp5", c_alerts: "Alertas", c_al_official: "Avisos meteorológicos oficiais", c_al_quake: "Sismos nas proximidades (USGS)", c_al_forecast: "Mudanças bruscas segundo a previsão do rp5", c_al_notify: "Notificações no ambiente de trabalho para novos alertas",
        al_us_need: "Os avisos oficiais dos EUA (NWS) não podem ser mostrados sem enviar as coordenadas da sua cidade (arredondadas a ~1 km) para api.weather.gov, um servidor do governo dos EUA. Nada é enviado sem a sua permissão.", al_us_allow: "Permitir", c_al_precise: "EUA: avisos oficiais do NWS pelas coordenadas da cidade", c_al_precise_hint: "Apenas para cidades dos EUA. O Serviço Meteorológico Nacional emite avisos para um ponto, por isso as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.weather.gov, nada mais. Se estiver desativado, os avisos oficiais para cidades dos EUA não são mostrados (sismos e avisos pela previsão do rp5 continuam a funcionar).",
        v_tip: "Precisão do rp5, 30 dias: ±{e}", v_tip_pr: "precipitação {p} %", v_collect: "Precisão da previsão: a recolher dados, {n} de {m} dias", c_verify: "Precisão da previsão", c_v_on: "Verificar a previsão com a estação meteorológica", c_v_hint: "Uma vez por dia, a previsão para amanhã e depois de amanhã é guardada e depois comparada com o que a estação do rp5 mediu. Tudo fica neste computador. Os dias em que o computador está desligado são ignorados; a precipitação só é verificada nas horas de observação.", c_v_models: "Comparar com modelos meteorológicos (ECMWF, ICON, GFS)", c_v_models_hint: "Duas vezes por dia, as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.open-meteo.com. Enquanto estiver desativado, nada é enviado. Dados meteorológicos: Open-Meteo.com (CC BY 4.0).", c_v_d1: "para amanhã", c_v_d2: "a 2 dias", c_v_row: "erro ±{e}, desvio {b}, dentro de {t}: {h} %", c_v_pr: "precipitação certa: {p} % de {n} d", c_v_best: "O mais preciso para amanhã: {s}", c_v_note: "Referência: a estação do rp5 (pode estar fora da cidade). Os números aparecem após {m} dias de dados.",
        c_p_alerts: "Alertas", c_p_city: "Cidade", c_p_units: "Idioma e unidades",
        no_city: "Ainda não escolheu a cidade", no_city_btn: "Escolher cidade…",
        c_travel: "Viagens:", c_autoloc: "Escolher a cidade automaticamente pelo endereço IP", c_autoloc_hint: "Ao mudar de rede (ou a cada 6 horas), o seu endereço IP é enviado para free.freeipapi.com, que devolve a cidade; o widget procura-a depois no rp5. O serviço guarda registos dos pedidos. Precisão ao nível da cidade: pela internet móvel pode mostrar a cidade do operador. Enquanto estiver ativado, a cidade escolhida à mão é substituída.", loc_by_ip: "Por IP: {p}", loc_nf: "«{n}» (por IP) não encontrada no rp5; mostra-se a cidade escolhida",
        u_ms: "m/s", u_kmh: "km/h", u_mph: "mph", u_kn: "nós", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    tr: {
        c_general: "Genel",
        today: "Bugün", tomorrow: "Yarın", feels: "hissedilen", wind: "Rüzgâr", gusts: "hamle", calm: "sakin", dew: "Çiğ noktası",
        pressure: "Basınç", humidity: "Nem", precip: "Yağış", none: "yok",
        forecast: "7 günlük tahmin", collapse: "Daralt", source: "Kaynak: rp5", updated: "Güncellendi",
        now: "az önce", ago_min: "{n} dk önce", ago_h: "{n} sa önce", ago_d: "{n} gün önce",
        settings: "Widget ayarları…", retry_at: "{site} yanıt vermiyor. Sonraki deneme: {time} sonrası.", fresh: "Veriler güncel",
        refresh: "Şimdi güncelle", updating: "Güncelleniyor…", nodata: "Henüz veri yok", nodata_hint: "Çalıştırın: systemctl --user start truecast.service",
        stale: "Güncellenemedi, kayıtlı veriler gösteriliyor ({age})", city_failed: "Şehir değiştirilmedi",
        c_city: "Şehir:", c_link: "rp5 bağlantısı:", c_check: "Denetle", c_checking: "Denetleniyor…", c_found: "Bulundu",
        c_unsuitable: "Uygun değil", c_cant: "Denetlenemedi (~/.local/bin/truecast kurulu mu?)",
        c_hint: "rp5’teki dünyanın herhangi bir şehri olur: “Ülkeye göre seç…” ile seçin. Bulamadınız mı? Şehri tarayıcıda rp5’te arayın (aramaları yalnızca orada çalışır), sayfasını açın ve adresi buraya yapıştırın. Sayfa numarası da olur.",
        b_browse: "Ülkeye göre seç…", b_country: "— ülke —", b_region: "— bölge / ilçe —", b_loading: "Liste yükleniyor…", b_error: "Liste yüklenemedi",
        c_custom: "Diğer (bağlantıyla)", c_language: "Dil:", c_auto: "Otomatik (sistem)", c_units: "Birimler",
        c_dim: "Masaüstü görünümü:", c_dim_off: "Normal", c_dim_always: "Her zaman soluk",
        c_p_place: "Konum ve birimler", c_p_look: "Görünüm", c_sec_window: "Widget penceresi", c_sec_desktop: "Masaüstü", c_p_alv: "Uyarılar ve doğruluk",
        c_auto_short: "Otomatik",
        c_sec_panel: "Panel görünümü", c_pshow: "Göster:", c_pshow_both: "Simge ve sıcaklık", c_pshow_temp: "Yalnızca sıcaklık", c_pshow_icon: "Yalnızca simge", c_font: "Yazı tipi:", c_font_manual: "Elle", c_font_choose: "Yazı tipi seç…",
        c_dim_tr: "Soluk modda saydamlık:", c_dim_sat: "Renk solması:",
        c_dim_hover: "İşaretçi üzerine gelene kadar soluk",
        c_hshow: "Saatlik tahmini göster",
        c_hstep: "Saatlik tahmin aralığı:", u_h: "sa",
        c_temp: "Sıcaklık:", c_windu: "Rüzgâr hızı:", c_pressu: "Basınç:",
        al_official: "Hava durumu uyarısı", al_wind: "Kuvvetli rüzgâr, {v} değerine kadar", al_heat: "Aşırı sıcak, {v} değerine kadar", al_frost: "Sert don, {v} değerine kadar", al_up: "{v} ani ısınma",
        al_down: "{v} ani soğuma", al_rain: "Şiddetli yağmur bekleniyor", al_snow: "Yoğun kar bekleniyor", al_quake: "Deprem M{m}, {km} km uzakta", al_details: "Ayrıntılar",
        ev_wind: "Rüzgâr", ev_snow: "Kar / buzlanma", ev_thunder: "Gök gürültülü sağanak", ev_fog: "Sis", ev_heat: "Sıcak hava", ev_cold: "Soğuk hava", ev_coastal: "Kıyı olayları", ev_fire: "Yangın tehlikesi", ev_avalanche: "Çığ", ev_rain: "Yağmur", ev_flood: "Sel", ev_rainflood: "Yağmur ve sel", lvl1: "sarı", lvl2: "turuncu", lvl3: "kırmızı", al_from_to: "{a} – {b}", al_from: "{a} itibarıyla", al_until: "bitiş: {b}", al_nolang: "Türkçe metin yok", al_tomorrow: "yarın",
        c_source: "Hava durumu kaynağı", c_src_rp5: "rp5 — hava istasyonları ve rp5 tahmini", c_src_om: "Open-Meteo — hava modelleri, tüm dünya", c_om_hint: "Open-Meteo ile şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz yaklaşık saatte bir api.open-meteo.com adresine gönderilir; aramada yazılan metin geocoding-api.open-meteo.com adresine gider. Başka hiçbir şey gönderilmez. Hava verileri: Open-Meteo.com (CC BY 4.0).", c_om_place: "Yer", c_om_ph: "Şehir adı", c_om_find: "Ara", c_om_pick: "Bir yer seçin ({n} bulundu)", c_om_none: "Hiçbir şey bulunamadı", c_om_now: "Seçili", src_om: "Kaynak: Open-Meteo", om_fb: "Open-Meteo hava durumunu göster", om_fb_note: "rp5 yanıt vermiyor. Open-Meteo’ya geçebilirsiniz: şehrin koordinatları (~1 km’ye yuvarlanmış) api.open-meteo.com adresine gönderilir.", v_om_na: "Doğruluk kontrolü yalnızca rp5 kaynağıyla çalışır: Open-Meteo’nun karşılaştırma için hava istasyonu yoktur.",
        al_src_fc: "rp5 tahmini", c_alerts: "Uyarılar", c_al_official: "Resmî hava durumu uyarıları", c_al_quake: "Yakındaki depremler (USGS)", c_al_forecast: "rp5 tahminine göre ani değişimler", c_al_notify: "Yeni uyarılar için masaüstü bildirimleri",
        al_us_need: "ABD resmî uyarıları (NWS), şehrinizin koordinatları (~1 km’ye yuvarlanmış) ABD hükümetine ait api.weather.gov sunucusuna gönderilmeden gösterilemez. İzniniz olmadan hiçbir şey gönderilmez.", al_us_allow: "İzin ver", c_al_precise: "ABD: şehir koordinatlarına göre resmî NWS uyarıları", c_al_precise_hint: "Yalnızca ABD şehirleri için. Ulusal Hava Servisi uyarıları bir nokta için verir; bu yüzden şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz api.weather.gov’a gönderilir, başka bir şey gönderilmez. Kapalıysa ABD şehirleri için resmî uyarılar gösterilmez (depremler ve rp5 tahminine göre uyarılar çalışmaya devam eder).",
        v_tip: "rp5 doğruluğu, 30 gün: ±{e}", v_tip_pr: "yağış %{p}", v_collect: "Tahmin doğruluğu: veri toplanıyor, {n}/{m} gün", c_verify: "Tahmin doğruluğu", c_v_on: "Tahmini meteoroloji istasyonuyla karşılaştır", c_v_hint: "Günde bir kez yarın ve öbür gün için tahmin kaydedilir, sonra rp5 istasyonunun ölçtükleriyle karşılaştırılır. Her şey bu bilgisayarda kalır. Bilgisayarın kapalı olduğu günler atlanır; yağış yalnızca gözlem saatlerinde kontrol edilir.", c_v_models: "Hava modelleriyle karşılaştır (ECMWF, ICON, GFS)", c_v_models_hint: "Günde iki kez şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz api.open-meteo.com’a gönderilir. Kapalıyken hiçbir şey gönderilmez. Hava verileri: Open-Meteo.com (CC BY 4.0).", c_v_d1: "yarın için", c_v_d2: "2 gün sonrası", c_v_row: "hata ±{e}, sapma {b}, {t} içinde: %{h}", c_v_pr: "yağış doğru: %{p} ({n} gün)", c_v_best: "Yarın için en doğru: {s}", c_v_note: "Referans: rp5 meteoroloji istasyonu (şehir dışında olabilir). Rakamlar {m} günlük veriden sonra görünür.",
        c_p_alerts: "Uyarılar", c_p_city: "Şehir", c_p_units: "Dil ve birimler",
        no_city: "Henüz şehir seçilmedi", no_city_btn: "Şehir seç…",
        c_travel: "Seyahat:", c_autoloc: "Şehri IP adresine göre otomatik seç", c_autoloc_hint: "Ağ değiştiğinde (veya 6 saatte bir) IP adresiniz free.freeipapi.com’a gönderilir, o da şehri döndürür; widget şehri rp5’te bulur. Servis istek kayıtları tutar. Doğruluk şehir düzeyindedir: mobil internetle operatörün şehri görünebilir. Açıkken elle seçilen şehir değiştirilir.", loc_by_ip: "IP’ye göre: {p}", loc_nf: "“{n}” (IP’ye göre) rp5’te bulunamadı, seçilen şehir gösteriliyor",
        u_ms: "m/sn", u_kmh: "km/sa", u_mph: "mil/sa", u_kn: "knot", u_bft: "Beaufort", u_mmhg: "mmHg", u_hpa: "hPa", u_inhg: "inHg"
    },
    ar: {
        c_general: "عام",
        today: "اليوم", tomorrow: "غداً", feels: "يبدو كأنه", wind: "الرياح", gusts: "هبات", calm: "سكون", dew: "نقطة الندى",
        pressure: "الضغط", humidity: "الرطوبة", precip: "الهطول", none: "لا يوجد",
        forecast: "توقعات 7 أيام", collapse: "طي", source: "المصدر: rp5", updated: "آخر تحديث",
        now: "الآن", ago_min: "قبل {n} د", ago_h: "قبل {n} س", ago_d: "قبل {n} يوم",
        settings: "إعدادات الأداة…", retry_at: "{site} لا يستجيب. المحاولة التالية بعد {time}.", fresh: "البيانات محدّثة",
        refresh: "تحديث الآن", updating: "جارٍ التحديث…", nodata: "لا توجد بيانات بعد", nodata_hint: "شغّل: systemctl --user start truecast.service",
        stale: "تعذّر التحديث، تُعرض البيانات المحفوظة ({age})", city_failed: "لم تتغير المدينة",
        c_city: "المدينة:", c_link: "رابط rp5:", c_check: "تحقق", c_checking: "جارٍ التحقق…", c_found: "تم العثور",
        c_unsuitable: "غير مناسب", c_cant: "تعذّر التحقق (هل ~/.local/bin/truecast مثبّت؟)",
        c_hint: "يصلح أي مدينة في العالم من rp5: اخترها بزر «اختيار حسب الدولة…». لم تجدها؟ ابحث عنها في rp5 من المتصفح (البحث لديهم يعمل هناك فقط)، افتح صفحة المدينة والصق العنوان هنا. يكفي أيضاً رقم الصفحة.",
        b_browse: "اختيار حسب الدولة…", b_country: "— الدولة —", b_region: "— المنطقة / المحافظة —", b_loading: "جارٍ تحميل القائمة…", b_error: "تعذّر تحميل القائمة",
        c_custom: "أخرى (برابط)", c_language: "اللغة:", c_auto: "تلقائي (النظام)", c_units: "الوحدات",
        c_dim: "المظهر على سطح المكتب:", c_dim_off: "عادي", c_dim_always: "معتم دائمًا",
        c_p_place: "المكان والوحدات", c_p_look: "المظهر", c_sec_window: "نافذة الودجة", c_sec_desktop: "سطح المكتب", c_p_alv: "التنبيهات والدقة",
        c_auto_short: "تلقائي",
        c_sec_panel: "المظهر في اللوحة", c_pshow: "إظهار:", c_pshow_both: "الأيقونة والحرارة", c_pshow_temp: "الحرارة فقط", c_pshow_icon: "الأيقونة فقط", c_font: "الخط:", c_font_manual: "يدوي", c_font_choose: "اختر الخط…",
        c_dim_tr: "الشفافية في وضع التعتيم:", c_dim_sat: "إخفاء الألوان:",
        c_dim_hover: "معتم حتى يمر المؤشر فوقه",
        c_hshow: "إظهار التوقعات بالساعة",
        c_hstep: "خطوة التوقعات بالساعة:", u_h: "س",
        c_temp: "درجة الحرارة:", c_windu: "سرعة الرياح:", c_pressu: "الضغط:",
        al_official: "تحذير جوي", al_wind: "رياح قوية حتى {v}", al_heat: "حرارة شديدة حتى {v}", al_frost: "صقيع شديد حتى {v}", al_up: "ارتفاع مفاجئ في الحرارة بمقدار {v}",
        al_down: "انخفاض مفاجئ في الحرارة بمقدار {v}", al_rain: "يُتوقع هطول أمطار غزيرة", al_snow: "يُتوقع تساقط ثلوج كثيفة", al_quake: "زلزال بقوة {m} على بعد {km} كم", al_details: "التفاصيل",
        ev_wind: "رياح", ev_snow: "ثلوج / جليد", ev_thunder: "عواصف رعدية", ev_fog: "ضباب", ev_heat: "حرارة", ev_cold: "برد", ev_coastal: "ظواهر ساحلية", ev_fire: "خطر حرائق", ev_avalanche: "انهيارات ثلجية", ev_rain: "أمطار", ev_flood: "فيضانات", ev_rainflood: "أمطار وفيضانات", lvl1: "أصفر", lvl2: "برتقالي", lvl3: "أحمر", al_from_to: "من {a} إلى {b}", al_from: "من {a}", al_until: "حتى {b}", al_nolang: "لا يوجد نص بالعربية", al_tomorrow: "غدًا",
        c_source: "مصدر الطقس", c_src_rp5: "rp5 — محطات الأرصاد وتوقعات rp5", c_src_om: "Open-Meteo — نماذج الطقس، العالم كله", c_om_hint: "مع Open-Meteo تُرسل إحداثيات المدينة (مقرّبة إلى ~1 كم) وعنوان IP الخاص بك إلى api.open-meteo.com نحو مرة كل ساعة؛ وعند البحث يُرسل النص المكتوب إلى geocoding-api.open-meteo.com. لا يُرسل أي شيء آخر. بيانات الطقس: Open-Meteo.com (CC BY 4.0).", c_om_place: "المكان", c_om_ph: "اسم المدينة", c_om_find: "بحث", c_om_pick: "اختر مكانًا (عُثر على {n})", c_om_none: "لم يُعثر على شيء", c_om_now: "المحدد", src_om: "المصدر: Open-Meteo", om_fb: "عرض طقس Open-Meteo", om_fb_note: "rp5 لا يستجيب. يمكنك التبديل إلى Open-Meteo: ستُرسل إحداثيات المدينة (مقرّبة إلى ~1 كم) إلى api.open-meteo.com.", v_om_na: "التحقق من الدقة يعمل فقط مع مصدر rp5: لا توجد لدى Open-Meteo محطة أرصاد للمقارنة.",
        al_src_fc: "توقعات rp5", c_alerts: "التنبيهات", c_al_official: "التحذيرات الجوية الرسمية", c_al_quake: "زلازل قريبة (USGS)", c_al_forecast: "تغيّرات مفاجئة وفق توقعات rp5", c_al_notify: "إشعارات سطح المكتب للتنبيهات الجديدة",
        al_us_need: "لا يمكن عرض التحذيرات الرسمية الأمريكية (NWS) دون إرسال إحداثيات مدينتك (مقرّبة إلى نحو 1 كم) إلى api.weather.gov، وهو خادم تابع للحكومة الأمريكية. لا يُرسل شيء دون إذنك.", al_us_allow: "السماح", c_al_precise: "الولايات المتحدة: تحذيرات NWS الرسمية حسب إحداثيات المدينة", c_al_precise_hint: "لمدن الولايات المتحدة فقط. تُصدر دائرة الأرصاد الوطنية التحذيرات لنقطة محددة، لذلك تُرسل إحداثيات المدينة (مقرّبة إلى نحو 1 كم) وعنوان IP الخاص بك إلى api.weather.gov ولا شيء غير ذلك. إذا كان الخيار معطّلاً فلن تُعرض التحذيرات الرسمية لمدن الولايات المتحدة (تعمل الزلازل والتنبيهات المبنية على توقعات rp5).",
        v_tip: "دقة rp5 خلال 30 يومًا: ±{e}", v_tip_pr: "الهطول {p} %", v_collect: "دقة التوقعات: جارٍ جمع البيانات، {n} من {m} أيام", c_verify: "دقة التوقعات", c_v_on: "التحقق من التوقعات بمحطة الرصد", c_v_hint: "مرة يوميًا تُحفظ توقعات الغد وبعد الغد ثم تُقارن بما قاسته محطة الرصد في rp5. تبقى كل البيانات على هذا الحاسوب. تُتجاوز الأيام التي يكون فيها الحاسوب مطفأ؛ ويُتحقق من الهطول في أوقات الرصد فقط.", c_v_models: "المقارنة مع النماذج الجوية (ECMWF وICON وGFS)", c_v_models_hint: "مرتين يوميًا تُرسل إحداثيات المدينة (مقرّبة إلى نحو 1 كم) وعنوان IP الخاص بك إلى api.open-meteo.com. لا يُرسل شيء ما دام الخيار معطّلاً. بيانات الطقس من Open-Meteo.com (CC BY 4.0).", c_v_d1: "للغد", c_v_d2: "بعد يومين", c_v_row: "الخطأ ±{e}، الانحياز {b}، ضمن {t}: {h} %", c_v_pr: "الهطول صحيح: {p} % من {n} يوم", c_v_best: "الأدق للغد: {s}", c_v_note: "المرجع: محطة الرصد في rp5 (قد تكون خارج المدينة). تظهر الأرقام بعد {m} أيام من البيانات.",
        c_p_alerts: "التنبيهات", c_p_city: "المدينة", c_p_units: "اللغة والوحدات",
        no_city: "لم تُختر المدينة بعد", no_city_btn: "اختيار المدينة…",
        c_travel: "السفر:", c_autoloc: "اختيار المدينة تلقائيًا حسب عنوان IP", c_autoloc_hint: "عند تغيّر الشبكة (أو كل 6 ساعات) يُرسل عنوان IP الخاص بك إلى free.freeipapi.com فيعيد اسم المدينة، ثم يبحث عنها الودجت في rp5. تحتفظ الخدمة بسجلات الطلبات. الدقة على مستوى المدينة: عبر الإنترنت المحمول قد تظهر مدينة المشغّل. ما دام الخيار مفعّلاً تُستبدل المدينة المختارة يدويًا.", loc_by_ip: "حسب IP: {p}", loc_nf: "لم يُعثر على «{n}» (حسب IP) في rp5، تُعرض المدينة المختارة",
        u_ms: "م/ث", u_kmh: "كم/س", u_mph: "ميل/س", u_kn: "عقدة", u_bft: "بوفورت", u_mmhg: "مم زئبق", u_hpa: "هكتوباسكال", u_inhg: "بوصة زئبق"
    },
    cn: {
        c_general: "常规",
        today: "今天", tomorrow: "明天", feels: "体感", wind: "风", gusts: "阵风", calm: "静风", dew: "露点",
        pressure: "气压", humidity: "湿度", precip: "降水", none: "无",
        forecast: "7 天预报", collapse: "收起", source: "来源：rp5", updated: "更新于",
        now: "刚刚", ago_min: "{n} 分钟前", ago_h: "{n} 小时前", ago_d: "{n} 天前",
        settings: "小部件设置…", retry_at: "{site} 无响应。将在 {time} 后重试。", fresh: "数据已是最新",
        refresh: "立即刷新", updating: "正在更新…", nodata: "暂无数据", nodata_hint: "请运行：systemctl --user start truecast.service",
        stale: "无法更新，显示已保存的数据（{age}）", city_failed: "城市未更改",
        c_city: "城市：", c_link: "rp5 链接：", c_check: "检查", c_checking: "正在检查…", c_found: "已找到",
        c_unsuitable: "不适用", c_cant: "无法检查（是否已安装 ~/.local/bin/truecast？）",
        c_hint: "rp5 上全球任何城市都可以：点击“按国家选择…”选取。没找到？请在浏览器中到 rp5 查找（该站搜索仅在浏览器中可用），打开城市页面并把网址粘贴到这里。页面编号也可以。",
        b_browse: "按国家选择…", b_country: "— 国家 —", b_region: "— 地区 / 区县 —", b_loading: "正在加载列表…", b_error: "无法加载列表",
        c_custom: "其他（通过链接）", c_language: "语言：", c_auto: "自动（跟随系统）", c_units: "单位",
        c_dim: "桌面外观：", c_dim_off: "正常", c_dim_always: "始终变暗",
        c_p_place: "地点与单位", c_p_look: "外观", c_sec_window: "小组件窗口", c_sec_desktop: "桌面", c_p_alv: "预警与准确度",
        c_auto_short: "自动",
        c_sec_panel: "面板外观", c_pshow: "显示：", c_pshow_both: "图标和温度", c_pshow_temp: "仅温度", c_pshow_icon: "仅图标", c_font: "字体：", c_font_manual: "手动", c_font_choose: "选择字体…",
        c_dim_tr: "变暗时的透明度：", c_dim_sat: "褪色程度：",
        c_dim_hover: "鼠标悬停前保持变暗",
        c_hshow: "显示逐小时预报",
        c_hstep: "逐小时预报间隔：", u_h: "小时",
        c_temp: "温度：", c_windu: "风速：", c_pressu: "气压：",
        al_official: "天气预警", al_wind: "大风，最高 {v}", al_heat: "酷热，最高 {v}", al_frost: "严寒，最低 {v}", al_up: "气温骤升 {v}",
        al_down: "气温骤降 {v}", al_rain: "预计有大雨", al_snow: "预计有大雪", al_quake: "地震 M{m}，距离 {km} 公里", al_details: "详情",
        ev_wind: "大风", ev_snow: "雪 / 冰冻", ev_thunder: "雷暴", ev_fog: "大雾", ev_heat: "高温", ev_cold: "低温", ev_coastal: "沿海灾害", ev_fire: "火险", ev_avalanche: "雪崩", ev_rain: "降雨", ev_flood: "洪水", ev_rainflood: "降雨和洪水", lvl1: "黄色", lvl2: "橙色", lvl3: "红色", al_from_to: "{a} 至 {b}", al_from: "{a} 起", al_until: "至 {b}", al_nolang: "无中文文本", al_tomorrow: "明天",
        c_source: "天气来源", c_src_rp5: "rp5 — 气象站和 rp5 预报", c_src_om: "Open-Meteo — 天气模型，覆盖全球", c_om_hint: "使用 Open-Meteo 时，城市坐标（精确到约 1 公里）和您的 IP 地址大约每小时发送一次到 api.open-meteo.com；搜索时，输入的文字会发送到 geocoding-api.open-meteo.com。不会发送其他任何内容。天气数据：Open-Meteo.com（CC BY 4.0）。", c_om_place: "地点", c_om_ph: "城市名称", c_om_find: "搜索", c_om_pick: "选择地点（找到 {n} 个）", c_om_none: "未找到", c_om_now: "已选择", src_om: "来源：Open-Meteo", om_fb: "显示 Open-Meteo 天气", om_fb_note: "rp5 无响应。可以切换到 Open-Meteo：城市坐标（精确到约 1 公里）将发送到 api.open-meteo.com。", v_om_na: "准确性检查仅适用于 rp5 来源：Open-Meteo 没有可供比较的气象站。",
        al_src_fc: "rp5 预报", c_alerts: "预警", c_al_official: "官方天气预警", c_al_quake: "附近地震（USGS）", c_al_forecast: "按 rp5 预报的急剧变化", c_al_notify: "新预警的桌面通知",
        al_us_need: "不把您所在城市的坐标（精确到约 1 公里）发送到美国政府服务器 api.weather.gov，就无法显示美国官方预警（NWS）。未经您允许不会发送任何内容。", al_us_allow: "允许", c_al_precise: "美国：按城市坐标获取 NWS 官方预警", c_al_precise_hint: "仅适用于美国城市。美国国家气象局按位置发布预警，因此会把城市坐标（精确到约 1 公里）和您的 IP 地址发送到 api.weather.gov，不发送其他内容。关闭时不显示美国城市的官方预警（地震和按 rp5 预报的提醒仍然可用）。",
        v_tip: "rp5 准确度（30 天）：±{e}", v_tip_pr: "降水 {p} %", v_collect: "预报准确度：正在收集数据，{n}/{m} 天", c_verify: "预报准确度", c_v_on: "用气象站核对预报", c_v_hint: "每天保存一次明天和后天的预报，之后与 rp5 气象站的实测值比较。所有数据都保存在这台电脑上。电脑关机的日子会被跳过；降水只在观测时次核对。", c_v_models: "与天气模式比较（ECMWF、ICON、GFS）", c_v_models_hint: "每天两次把城市坐标（精确到约 1 公里）和您的 IP 地址发送到 api.open-meteo.com。关闭时不发送任何内容。天气数据来自 Open-Meteo.com（CC BY 4.0）。", c_v_d1: "明天", c_v_d2: "两天后", c_v_row: "误差 ±{e}，偏差 {b}，{t} 以内：{h} %", c_v_pr: "降水正确：{p} %（{n} 天）", c_v_best: "明天最准：{s}", c_v_note: "参照：rp5 气象站（可能位于城外）。积累 {m} 天数据后显示数字。",
        c_p_alerts: "预警", c_p_city: "城市", c_p_units: "语言和单位",
        no_city: "尚未选择城市", no_city_btn: "选择城市…",
        c_travel: "旅行：", c_autoloc: "按 IP 地址自动选择城市", c_autoloc_hint: "网络变化时（或每 6 小时一次）会把您的 IP 地址发送到 free.freeipapi.com，由它返回城市名，小部件再在 rp5 上查找。该服务会保留请求日志。精度为城市级：使用移动网络时可能显示运营商所在城市。启用期间，手动选择的城市会被替换。", loc_by_ip: "按 IP：{p}", loc_nf: "在 rp5 上未找到“{n}”（按 IP），显示所选城市",
        u_ms: "米/秒", u_kmh: "公里/时", u_mph: "英里/时", u_kn: "节", u_bft: "蒲福风级", u_mmhg: "毫米汞柱", u_hpa: "百帕", u_inhg: "英寸汞柱"
    }
}

function tr(lang, key) {
    var d = T[lang] || T.en
    return d[key] !== undefined ? d[key] : T.en[key]
}

// ---- единицы ----

// Автовыбор по языку и стране локали: США и пр. — °F/mph/inHg, Россия и соседи — м/с и мм рт. ст.
function autoUnits(lang, localeName) {
    var country = String(localeName || "").split(/[_.@-]/)[1] || ""
    country = country.toUpperCase()
    if (["US", "LR", "MM"].indexOf(country) >= 0) return { temp: "f", wind: "mph", press: "inhg" }
    if (country === "GB") return { temp: "c", wind: "mph", press: "hpa" }
    if (["ru", "ua", "be"].indexOf(lang) >= 0) return { temp: "c", wind: "ms", press: "mmhg" }
    return { temp: "c", wind: "kmh", press: "hpa" }
}

function units(cfgTemp, cfgWind, cfgPress, lang, localeName) {
    var a = autoUnits(lang, localeName)
    return {
        temp: cfgTemp && cfgTemp !== "auto" ? cfgTemp : a.temp,
        wind: cfgWind && cfgWind !== "auto" ? cfgWind : a.wind,
        press: cfgPress && cfgPress !== "auto" ? cfgPress : a.press
    }
}

// Точка росы по формуле Магнуса (°C) из температуры и относительной влажности; нет данных — null
function dewPoint(t, rh) {
    if (t === null || t === undefined || rh === null || rh === undefined || rh <= 0) return null
    var a = 17.27, b = 237.7
    var g = Math.log(rh / 100) + a * t / (b + t)
    return Math.round(b * g / (a - g))
}

function beaufort(ms) {
    var lim = [0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7]
    var n = 0
    while (n < lim.length && ms >= lim[n]) n++
    return n
}

function temp(c, unit) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? Math.round(c * 9 / 5 + 32) : c
    return (v > 0 ? "+" : "") + v + "°"
}

function tempBig(c, unit) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? Math.round(c * 9 / 5 + 32) : c
    return v + " °" + (unit === "f" ? "F" : "C")
}

// Разница температур (ошибка прогноза) с одним знаком после запятой; signed — со знаком «+».
var COMMA_LANGS = ["ru", "ua", "be", "ro", "de", "es", "fr", "pt", "tr"]
function tempDelta(c, unit, lang, signed) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? c * 9 / 5 : c
    var s = (signed && v > 0 ? "+" : "") + v.toFixed(1).replace(/\.0$/, "")  // «2°», а не «2,0°»
    if (COMMA_LANGS.indexOf(lang) >= 0) s = s.replace(".", ",")
    return s + "°"
}

// Штиль: скорость 0 или rp5 вместо направления пишет «ШТЛ» (на своём языке) и не даёт скорости.
function isCalm(ms, dir, deg) {
    if (ms === null || ms === undefined) return !!dir && typeof deg !== "number"
    return ms === 0
}

function windValue(ms, unit) {
    if (ms === null || ms === undefined) return null
    switch (unit) {
    case "kmh": return Math.round(ms * 3.6)
    case "mph": return Math.round(ms * 2.23694)
    case "kn": return Math.round(ms * 1.94384)
    case "bft": return beaufort(ms)
    default: return ms
    }
}

// «балл» с правильным склонением после числа (ru, ua, be); остальные языки — обычное название единицы
function bftWord(n, lang) {
    var f = { ru: ["балл", "балла", "баллов", "по Бофорту"], ua: ["бал", "бали", "балів", "за Бофортом"],
              be: ["бал", "балы", "балаў", "па Бофарту"] }[lang === "uk" ? "ua" : lang]
    if (!f) return tr(lang, "u_bft")
    var m10 = n % 10, m100 = n % 100
    var w = (m10 === 1 && m100 !== 11) ? f[0] : (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) ? f[1] : f[2]
    return w + " " + f[3]
}

function wind(ms, unit, lang) {
    var v = windValue(ms, unit)
    if (v === null) return "—"
    if (unit === "bft") return v + " " + bftWord(v, lang)
    return v + " " + tr(lang, "u_" + unit)
}

function pressure(mmhg, unit, lang) {
    if (mmhg === null || mmhg === undefined) return "—"
    switch (unit) {
    case "hpa": return Math.round(mmhg * 1.33322) + " " + tr(lang, "u_hpa")
    case "inhg": return (mmhg * 0.0393701).toFixed(2) + " " + tr(lang, "u_inhg")
    default: return mmhg + " " + tr(lang, "u_mmhg")
    }
}
