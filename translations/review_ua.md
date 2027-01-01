# Translation review: Ukrainian (ua)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Основні | settings tab title | |
| `today` | Today | Сьогодні | forecast day name | |
| `tomorrow` | Tomorrow | Завтра | forecast day name | |
| `feels` | feels like | відчувається як | “feels like −5°” | |
| `wind` | Wind | Вітер |  | |
| `gusts` | gusts | пориви | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | штиль |  | |
| `dew` | Dew point | Точка роси |  | |
| `pressure` | Pressure | Тиск |  | |
| `humidity` | Humidity | Вологість |  | |
| `precip` | Precipitation | Опади |  | |
| `none` | none | немає | no precipitation | |
| `pr_rate` | Intensity | Інтенсивність | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Імовірність | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | За день | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | До кінця дня | the same for today: only the hours left | |
| `pr_snow` | snow {v} | сніг {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | мм |  | |
| `u_cm` | cm | см |  | |
| `u_in` | in | дюйма |  | |
| `u_mmh` | mm/h | мм/год | millimetres per hour | |
| `u_cmh` | cm/h | см/год | centimetres of snow per hour | |
| `u_inh` | in/h | дюйм/год | inches per hour | |
| `forecast` | 7-day forecast | Прогноз на 7 днів | button: expands the 7-day forecast | |
| `collapse` | Collapse | Згорнути | button: collapses the forecast | |
| `source` | Source: rp5 | Джерело: rp5 | link to the data source | |
| `updated` | Updated | Оновлено | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | щойно | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | {n} хв тому | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | {n} год тому | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | {n} дн тому | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | вчора о {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Налаштування віджета… |  | |
| `next_at` | Next attempt after {time}. | Наступна спроба — після {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Немає підключення до інтернету. Віджет оновиться сам, коли мережа з’явиться. |  | |
| `err_timeout` | {site} did not answer in time. | {site} не відповів вчасно. |  | |
| `err_connect` | Could not connect to {site}. | Не вдалося з’єднатися з {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Не вдалося перевірити сертифікат {site}: перевірте дату й час на комп’ютері. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} просить зачекати: забагато запитів. |  | |
| `err_denied` | {site} denied access ({code}). | {site} відмовив у доступі ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} відповів помилкою ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Не вдалося розібрати відповідь {site}: можливо, сайт змінився і віджет потребує оновлення. |  | |
| `err_script` | Error in the widget itself: {e} | Помилка в самому віджеті: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Дані свіжі |  | |
| `refresh` | Refresh now | Оновити зараз | tooltip of the refresh button | |
| `updating` | Updating… | Оновлення… |  | |
| `nodata` | No data yet | Даних поки немає |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Натисніть «Оновити зараз» або зачекайте хвилину |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Не вдалося оновити дані, показано збережені ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Місто не змінено | error message | |
| `c_city` | City: | Місто: | settings: dropdown label | |
| `c_checking` | Checking… | Перевіряю… |  | |
| `c_found` | Found | Знайдено |  | |
| `c_unsuitable` | Not suitable | Не підходить |  | |
| `c_cant` | Could not check | Не вдалося перевірити |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Введіть місто або країну й натисніть Enter. Назва надсилається на geocoding-api.open-meteo.com, щоб знайти місце; погода береться з rp5. Не знайшли? Відкрийте місто на rp5 у браузері та вставте його адресу в це саме поле. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Місто або країна | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Шукаю на rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | На rp5 такого місця немає. Спробуйте більше місто поруч або виберіть джерело Open-Meteo. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | На rp5 такого місця немає, взято головне місто регіону: {p} ({d} км) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Обрати за країнами… | button | |
| `b_country` | — country — | — країна — |  | |
| `b_region` | — region / district — | — регіон / район — |  | |
| `b_loading` | Loading list… | Завантажую список… |  | |
| `b_error` | Could not load the list | Не вдалося завантажити список |  | |
| `c_custom` | Other (by link) | Інше (за посиланням) | last item of the city list | |
| `c_language` | Language: | Мова: |  | |
| `c_auto` | Auto (system) | Авто (як у системі) | language/unit choice “follow the system” | |
| `c_units` | Units | Одиниці |  | |
| `c_dim` | Desktop look: | Вигляд на робочому столі: |  | |
| `c_dim_off` | Normal | Звичайний |  | |
| `c_dim_always` | Always dimmed | Завжди приглушений |  | |
| `c_p_place` | Place and units | Місце й одиниці |  | |
| `c_p_look` | Appearance | Зовнішній вигляд |  | |
| `c_sec_window` | Widget window | Вікно віджета |  | |
| `c_sec_desktop` | Desktop | Робочий стіл |  | |
| `c_p_alv` | Alerts and accuracy | Сповіщення й точність |  | |
| `c_auto_short` | Auto | Авто |  | |
| `c_sec_panel` | Panel look | Вигляд на панелі |  | |
| `c_pshow` | Show: | Показувати: |  | |
| `c_pshow_both` | Icon and temperature | Значок і температуру |  | |
| `c_pshow_temp` | Temperature only | Лише температуру |  | |
| `c_pshow_icon` | Icon only | Лише значок |  | |
| `c_font_manual` | Manual | Вручну |  | |
| `c_font_choose` | Choose font… | Вибрати шрифт… |  | |
| `c_wfont_sys` | System | Системний |  | |
| `c_wfont` | Font in the window: | Шрифт у вікні: |  | |
| `c_pfont` | Font in the panel: | Шрифт на панелі: |  | |
| `dry` | dry | сухо |  | |
| `wet` | wet | опади |  | |
| `c_dim_tr` | Dimmed transparency: | Прозорість у приглушеному вигляді: |  | |
| `c_dim_sat` | Color fade: | Знебарвлення: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Приглушений, доки не наведено курсор |  | |
| `c_hshow` | Show hourly forecast | Показувати погодинний прогноз |  | |
| `c_hstep` | Hourly forecast step: | Крок погодинного прогнозу: |  | |
| `u_h` | h | год |  | |
| `c_temp` | Temperature: | Температура: |  | |
| `c_windu` | Wind speed: | Швидкість вітру: |  | |
| `c_pressu` | Pressure: | Тиск: |  | |
| `al_official` | Weather warning | Попередження про погоду |  | |
| `al_wind` | Strong wind, up to {v} | Сильний вітер, до {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Сильна спека, до {v} |  | |
| `al_frost` | Severe frost, down to {v} | Сильний мороз, до {v} |  | |
| `al_up` | Sharp warming by {v} | Різке потепління на {v} |  | |
| `al_down` | Sharp cooling by {v} | Різке похолодання на {v} |  | |
| `al_rain` | Heavy rain expected | Очікується сильний дощ |  | |
| `al_snow` | Heavy snow expected | Очікується сильний сніг |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Землетрус M{m}, за {km} км |  | |
| `al_details` | Details | Докладніше |  | |
| `ev_wind` | Wind | Вітер |  | |
| `ev_snow` | Snow / ice | Сніг / ожеледь |  | |
| `ev_thunder` | Thunderstorms | Грози |  | |
| `ev_fog` | Fog | Туман |  | |
| `ev_heat` | Heat | Спека |  | |
| `ev_cold` | Cold | Холод |  | |
| `ev_coastal` | Coastal event | Шторм на узбережжі |  | |
| `ev_fire` | Fire danger | Пожежна небезпека |  | |
| `ev_avalanche` | Avalanches | Лавини |  | |
| `ev_rain` | Rain | Дощ |  | |
| `ev_flood` | Flooding | Повінь |  | |
| `ev_rainflood` | Rain and flooding | Дощ і паводок |  | |
| `lvl1` | yellow | жовтий |  | |
| `lvl2` | orange | помаранчевий |  | |
| `lvl3` | red | червоний |  | |
| `al_from_to` | from {a} to {b} | з {a} до {b} |  | |
| `al_from` | from {a} | з {a} |  | |
| `al_until` | until {b} | до {b} |  | |
| `al_nolang` | no text in English | немає тексту українською |  | |
| `al_tomorrow` | tomorrow | завтра |  | |
| `c_source` | Weather source | Джерело погоди |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — метеостанції та прогноз rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — моделі погоди, весь світ |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | З Open-Meteo координати міста (з округленням до ~1 км) та ваша IP-адреса надсилаються на api.open-meteo.com приблизно раз на годину; під час пошуку введений текст надсилається на geocoding-api.open-meteo.com. Більше нічого не надсилається. Дані про погоду: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Місце |  | |
| `c_om_ph` | City name | Назва міста |  | |
| `c_om_find` | Search | Знайти |  | |
| `c_om_pick` | Choose a place ({n} found) | Виберіть місце (знайдено: {n}) |  | |
| `c_om_none` | Nothing found | Нічого не знайдено |  | |
| `c_om_now` | Selected | Вибрано |  | |
| `src_om` | Source: Open-Meteo | Джерело: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Показати погоду Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Можна перейти на Open-Meteo: координати міста (з округленням до ~1 км) буде надіслано на api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | Перевірка точності працює лише з джерелом rp5: у Open-Meteo немає метеостанції для порівняння. |  | |
| `al_src_fc` | rp5 forecast | прогноз rp5 |  | |
| `c_alerts` | Alerts | Попередження | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Офіційні штормові попередження |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Землетруси поблизу (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Різкі зміни за прогнозом rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Сповіщення на робочому столі про нові попередження |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Офіційні попередження США (NWS) не можна показати без надсилання координат вашого міста (з округленням до ~1 км) на api.weather.gov — сервер уряду США. Без вашого дозволу нічого не надсилається. |  | |
| `al_us_allow` | Allow | Дозволити |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | США: офіційні попередження NWS за координатами міста |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Лише для міст США. Національна метеослужба видає попередження для точки, тому на api.weather.gov надсилаються координати міста (з округленням до ~1 км) та ваша IP-адреса, більше нічого. Якщо вимкнено, офіційні попередження для міст США не показуються (землетруси й попередження за прогнозом rp5 працюють). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Точність rp5 за 30 дн.: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | опади {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Точність прогнозу: збираю дані, {n} з {m} дн. | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Точність прогнозу | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Перевіряти прогноз за метеостанцією |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Раз на добу прогноз на завтра й післязавтра зберігається, а потім порівнюється з тим, що виміряла метеостанція rp5. Усе зберігається на цьому комп’ютері. Дні, коли комп’ютер вимкнено, пропускаються; опади перевіряються лише в терміни спостережень. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Порівнювати з погодними моделями (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Також показується ймовірність опадів. Раз на кілька годин координати міста (з округленням до ~1 км) та ваша IP-адреса надсилаються на api.open-meteo.com. Поки вимкнено, нічого не надсилається. Дані про погоду: Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | на завтра | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | на 2 дні | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | похибка ±{e}, зсув {b}, у межах {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | опади правильно: {p} % з {n} дн. | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Найточніший на завтра: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Еталон — метеостанція rp5 (може стояти за містом). Цифри з’являться, коли набереться {m} дн. даних. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Сповіщення | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Місто | settings: side menu item (short) | |
| `c_p_units` | Language and units | Мова та одиниці | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Місто ще не вибрано | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Вибрати місто… | button: opens the settings | |
| `c_travel` | Travel: | Подорожі: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Визначати місто автоматично за IP-адресою |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Під час зміни мережі (або раз на 6 год) ваша IP-адреса надсилається на free.freeipapi.com, він повертає місто, а віджет знаходить його на rp5. Сервіс веде журнал запитів. Точність — до міста: через мобільний інтернет може показати місто оператора. Поки увімкнено, вибрати місто вручну не можна. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | За IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | «{n}» (за IP) не знайдено на rp5, показано вибране місто | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | м/с |  | |
| `u_kmh` | km/h | км/год |  | |
| `u_mph` | mph | миль/год |  | |
| `u_kn` | knots | вузли |  | |
| `u_bft` | Beaufort | б. Бофорта | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | мм рт. ст. |  | |
| `u_mmhg_s` | mm | мм |  | |
| `u_hpa` | hPa | гПа |  | |
| `u_inhg` | inHg | дюйми рт. ст. |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Завтра {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Завтра {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | без опадів | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | можливі опади | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Дощ | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Сніг | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Опади | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Прогнози збігаються, можна довіряти | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} під питанням: прогнози розходяться | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Опади ймовірні: так вважає більшість прогнозів | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Опади не виключені: прогнози розходяться | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Температура: похибка близько {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Опади: прогноз справдився в {n} з {m} днів | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Замір станції о {t}: видимість {v} км | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Прогноз rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Прогноз метеослужби | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Показувати прогноз на завтра з {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Район: {p}. Сторінка завантажується двічі на добу; ваше місто не передається. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, місто: {p}. Завантажується двічі на добу; надсилається лише номер цього міста. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Віджету потрібен Python 3: встановіть пакет python3 і перезапустіть Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Оновлення | settings: side menu item (short) | |
| `c_ver` | Version: | Версія: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Перевірити оновлення | settings: button | |
| `c_ver_ok` | You have the latest version | У вас остання версія | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Не вдалося перевірити, спробуйте пізніше | settings: result of the check | |
| `c_ver_week` | Check once a week | Перевіряти раз на тиждень | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Раз на тиждень номер останньої версії читається з raw.githubusercontent.com, цей сайт бачить вашу IP-адресу. Нова версія завантажується з GitHub і встановлюється, лише коли ви натиснете кнопку. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Вийшла версія {v} | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | відкрити сторінку магазину | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Оновити | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Встановлюю… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Версію {v} встановлено | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Перезапустити панель | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Не вдалося встановити оновлення | the installation failed | |
| `ver_show` | Open | Відкрити | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Встановлено із системного пакета й оновлюється разом із системою. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Повідомляти про нові версії? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Раз на тиждень віджет перевірятиме номер версії на GitHub, цей сайт побачить вашу IP-адресу. Без вашої згоди нічого не встановлюється. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Так | button: answer to the question | |
| `upd_no` | No | Ні | button: answer to the question | |
| `weather.clear` | Clear | Ясно | weather description | |
| `weather.mainly_clear` | Mostly clear | Малохмарно | weather description | |
| `weather.partly` | Partly cloudy | Мінлива хмарність | weather description | |
| `weather.overcast` | Overcast | Похмуро | weather description | |
| `weather.fog` | Fog | Туман | weather description | |
| `weather.rime_fog` | Freezing fog | Туман з памороззю | weather description | |
| `weather.drizzle` | Drizzle | Мряка | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Сильна мряка | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Крижана мряка | weather description | |
| `weather.rain_l` | Light rain | Невеликий дощ | weather description | |
| `weather.rain` | Rain | Дощ | weather description | |
| `weather.rain_h` | Heavy rain | Сильний дощ | weather description | |
| `weather.fz_rain` | Freezing rain | Крижаний дощ | weather description | |
| `weather.snow_l` | Light snow | Невеликий сніг | weather description | |
| `weather.snow` | Snow | Сніг | weather description | |
| `weather.snow_h` | Heavy snow | Сильний сніг | weather description | |
| `weather.grains` | Snow grains | Снігові зерна | weather description | |
| `weather.shower_l` | Light showers | Невелика злива | weather description | |
| `weather.shower` | Showers | Злива | weather description | |
| `weather.shower_h` | Heavy showers | Сильна злива | weather description | |
| `weather.snowsh_l` | Light snow showers | Невеликий зливовий сніг | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Сильний зливовий сніг | weather description | |
| `weather.thunder` | Thunderstorm | Гроза | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Гроза з градом | weather description | |
| `weather.mixed` | Rain and snow | Дощ зі снігом | weather description | |
| `wind_dirs` | N | Пн | wind direction | |
| `wind_dirs` | NE | Пн-С | wind direction | |
| `wind_dirs` | E | С | wind direction | |
| `wind_dirs` | SE | Пд-С | wind direction | |
| `wind_dirs` | S | Пд | wind direction | |
| `wind_dirs` | SW | Пд-З | wind direction | |
| `wind_dirs` | W | З | wind direction | |
| `wind_dirs` | NW | Пн-З | wind direction | |
