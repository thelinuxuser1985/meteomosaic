# Translation review: Belarusian (be)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Асноўныя | settings tab title | |
| `today` | Today | Сёння | forecast day name | |
| `tomorrow` | Tomorrow | Заўтра | forecast day name | |
| `feels` | feels like | адчуваецца як | “feels like −5°” | |
| `wind` | Wind | Вецер |  | |
| `gusts` | gusts | парывы | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | штыль |  | |
| `dew` | Dew point | Кропка расы |  | |
| `pressure` | Pressure | Ціск |  | |
| `humidity` | Humidity | Вільготнасць |  | |
| `precip` | Precipitation | Ападкі |  | |
| `none` | none | няма | no precipitation | |
| `pr_rate` | Intensity | Інтэнсіўнасць | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Імавернасць | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | За дзень | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Да канца дня | the same for today: only the hours left | |
| `pr_snow` | snow {v} | снег {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | мм |  | |
| `u_cm` | cm | см |  | |
| `u_in` | in | цалі |  | |
| `u_mmh` | mm/h | мм/гадз | millimetres per hour | |
| `u_cmh` | cm/h | см/гадз | centimetres of snow per hour | |
| `u_inh` | in/h | цаля/гадз | inches per hour | |
| `forecast` | 7-day forecast | Прагноз на 7 дзён | button: expands the 7-day forecast | |
| `collapse` | Collapse | Згарнуць | button: collapses the forecast | |
| `source` | Source: rp5 | Крыніца: rp5 | link to the data source | |
| `updated` | Updated | Абноўлена | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | толькі што | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | {n} хв таму | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | {n} гадз таму | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | {n} дн таму | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | учора ў {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Налады віджэта… |  | |
| `next_at` | Next attempt after {time}. | Наступная спроба — пасля {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Няма падключэння да інтэрнэту. Віджэт абновіцца сам, калі сетка з’явіцца. |  | |
| `err_timeout` | {site} did not answer in time. | {site} не адказаў своечасова. |  | |
| `err_connect` | Could not connect to {site}. | Не ўдалося злучыцца з {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Не ўдалося праверыць сертыфікат {site}: праверце дату і час на камп’ютары. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} просіць пачакаць: занадта шмат запытаў. |  | |
| `err_denied` | {site} denied access ({code}). | {site} адмовіў у доступе ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} адказаў памылкай ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Не ўдалося разабраць адказ {site}: магчыма, сайт змяніўся і віджэту патрэбна абнаўленне. |  | |
| `err_script` | Error in the widget itself: {e} | Памылка ў самім віджэце: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Даныя свежыя |  | |
| `refresh` | Refresh now | Абнавіць зараз | tooltip of the refresh button | |
| `updating` | Updating… | Абнаўленне… |  | |
| `nodata` | No data yet | Даных пакуль няма |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Націсніце «Абнавіць зараз» або пачакайце хвіліну |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Не ўдалося абнавіць даныя, паказаны захаваныя ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Горад не зменены | error message | |
| `c_city` | City: | Горад: | settings: dropdown label | |
| `c_checking` | Checking… | Правяраю… |  | |
| `c_found` | Found | Знойдзена |  | |
| `c_unsuitable` | Not suitable | Не падыходзіць |  | |
| `c_cant` | Could not check | Не ўдалося праверыць |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Увядзіце горад або краіну і націсніце Enter. Назва адпраўляецца на geocoding-api.open-meteo.com, каб знайсці месца; надвор’е бярэцца з rp5. Не знайшлі? Адкрыйце горад на rp5 у браўзеры і ўстаўце яго адрас у гэта ж поле. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Горад або краіна | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Шукаю на rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | На rp5 такога месца няма. Паспрабуйце большы горад побач або выберыце крыніцу Open-Meteo. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | На rp5 такога месца няма, узяты галоўны горад рэгіёна: {p} ({d} км) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Выбраць па краінах… | button | |
| `b_country` | — country — | — краіна — |  | |
| `b_region` | — region / district — | — рэгіён / раён — |  | |
| `b_loading` | Loading list… | Загружаю спіс… |  | |
| `b_error` | Could not load the list | Не ўдалося загрузіць спіс |  | |
| `c_custom` | Other (by link) | Іншы (па спасылцы) | last item of the city list | |
| `c_language` | Language: | Мова: |  | |
| `c_auto` | Auto (system) | Аўто (як у сістэме) | language/unit choice “follow the system” | |
| `c_units` | Units | Адзінкі |  | |
| `c_dim` | Desktop look: | Выгляд на працоўным стале: |  | |
| `c_dim_off` | Normal | Звычайны |  | |
| `c_dim_always` | Always dimmed | Заўсёды прыглушаны |  | |
| `c_p_place` | Place and units | Месца і адзінкі |  | |
| `c_p_look` | Appearance | Знешні выгляд |  | |
| `c_sec_window` | Widget window | Акно віджэта |  | |
| `c_sec_desktop` | Desktop | Працоўны стол |  | |
| `c_p_alv` | Alerts and accuracy | Абвесткі і дакладнасць |  | |
| `c_auto_short` | Auto | Аўта |  | |
| `c_sec_panel` | Panel look | Выгляд на панэлі |  | |
| `c_pshow` | Show: | Паказваць: |  | |
| `c_pshow_both` | Icon and temperature | Значок і тэмпературу |  | |
| `c_pshow_temp` | Temperature only | Толькі тэмпературу |  | |
| `c_pshow_icon` | Icon only | Толькі значок |  | |
| `c_font_manual` | Manual | Уручную |  | |
| `c_font_choose` | Choose font… | Выбраць шрыфт… |  | |
| `c_wfont_sys` | System | Сістэмны |  | |
| `c_wfont` | Font in the window: | Шрыфт у акне: |  | |
| `c_pfont` | Font in the panel: | Шрыфт на панэлі: |  | |
| `dry` | dry | суха |  | |
| `wet` | wet | ападкі |  | |
| `c_dim_tr` | Dimmed transparency: | Празрыстасць у прыглушаным выглядзе: |  | |
| `c_dim_sat` | Color fade: | Абяскольваванне: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Прыглушаны, пакуль не навядзены курсор |  | |
| `c_hshow` | Show hourly forecast | Паказваць пагадзінны прагноз |  | |
| `c_hstep` | Hourly forecast step: | Крок пагадзіннага прагнозу: |  | |
| `u_h` | h | гадз |  | |
| `c_temp` | Temperature: | Тэмпература: |  | |
| `c_windu` | Wind speed: | Хуткасць ветру: |  | |
| `c_pressu` | Pressure: | Ціск: |  | |
| `al_official` | Weather warning | Папярэджанне пра надвор’е |  | |
| `al_wind` | Strong wind, up to {v} | Моцны вецер, да {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Моцная спёка, да {v} |  | |
| `al_frost` | Severe frost, down to {v} | Моцны мароз, да {v} |  | |
| `al_up` | Sharp warming by {v} | Рэзкае пацяпленне на {v} |  | |
| `al_down` | Sharp cooling by {v} | Рэзкае пахаладанне на {v} |  | |
| `al_rain` | Heavy rain expected | Чакаецца моцны дождж |  | |
| `al_snow` | Heavy snow expected | Чакаецца моцны снег |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Землятрус M{m}, у {km} км |  | |
| `al_details` | Details | Падрабязней |  | |
| `ev_wind` | Wind | Вецер |  | |
| `ev_snow` | Snow / ice | Снег / галалёд |  | |
| `ev_thunder` | Thunderstorms | Навальніцы |  | |
| `ev_fog` | Fog | Туман |  | |
| `ev_heat` | Heat | Спёка |  | |
| `ev_cold` | Cold | Холад |  | |
| `ev_coastal` | Coastal event | Шторм на ўзбярэжжы |  | |
| `ev_fire` | Fire danger | Пажарная небяспека |  | |
| `ev_avalanche` | Avalanches | Лавіны |  | |
| `ev_rain` | Rain | Дождж |  | |
| `ev_flood` | Flooding | Паводка |  | |
| `ev_rainflood` | Rain and flooding | Дождж і паводка |  | |
| `lvl1` | yellow | жоўты |  | |
| `lvl2` | orange | аранжавы |  | |
| `lvl3` | red | чырвоны |  | |
| `al_from_to` | from {a} to {b} | з {a} да {b} |  | |
| `al_from` | from {a} | з {a} |  | |
| `al_until` | until {b} | да {b} |  | |
| `al_nolang` | no text in English | няма тэксту па-беларуску |  | |
| `al_tomorrow` | tomorrow | заўтра |  | |
| `c_source` | Weather source | Крыніца надвор’я |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — метэастанцыі і прагноз rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — мадэлі надвор’я, увесь свет |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | З Open-Meteo каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас адпраўляюцца на api.open-meteo.com прыкладна раз на гадзіну; пры пошуку ўведзены тэкст ідзе на geocoding-api.open-meteo.com. Болей нічога не адпраўляецца. Даныя пра надвор’е: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Месца |  | |
| `c_om_ph` | City name | Назва горада |  | |
| `c_om_find` | Search | Знайсці |  | |
| `c_om_pick` | Choose a place ({n} found) | Выберыце месца (знойдзена: {n}) |  | |
| `c_om_none` | Nothing found | Нічога не знойдзена |  | |
| `c_om_now` | Selected | Выбрана |  | |
| `src_om` | Source: Open-Meteo | Крыніца: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Паказаць надвор’е Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Можна пераключыцца на Open-Meteo: каардынаты горада (з акругленнем да ~1 км) будуць адпраўлены на api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | Праверка дакладнасці працуе толькі з крыніцай rp5: у Open-Meteo няма метэастанцыі для параўнання. |  | |
| `al_src_fc` | rp5 forecast | прагноз rp5 |  | |
| `c_alerts` | Alerts | Папярэджанні | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Афіцыйныя штармавыя папярэджанні |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Землятрусы побач (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Рэзкія змены паводле прагнозу rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Апавяшчэнні на працоўным стале пра новыя папярэджанні |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Афіцыйныя папярэджанні ЗША (NWS) нельга паказаць без адпраўкі каардынат вашага горада (з акругленнем да ~1 км) на api.weather.gov — сервер урада ЗША. Без вашага дазволу нічога не адпраўляецца. |  | |
| `al_us_allow` | Allow | Дазволіць |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | ЗША: афіцыйныя папярэджанні NWS па каардынатах горада |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Толькі для гарадоў ЗША. Нацыянальная метэаслужба выдае папярэджанні для кропкі, таму на api.weather.gov ідуць каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас, болей нічога. Калі выключана, афіцыйныя папярэджанні для гарадоў ЗША не паказваюцца (землятрусы і папярэджанні паводле прагнозу rp5 працуюць). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Дакладнасць rp5 за 30 дз.: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | ападкі {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Дакладнасць прагнозу: збіраю даныя, {n} з {m} дз. | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Дакладнасць прагнозу | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Правяраць прагноз па метэастанцыі |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Раз на суткі прагноз на заўтра і паслязаўтра захоўваецца, а потым параўноўваецца з тым, што вымерала метэастанцыя rp5. Усё захоўваецца на гэтым камп’ютары. Дні, калі камп’ютар выключаны, прапускаюцца; ападкі правяраюцца толькі ў тэрміны назіранняў. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Параўноўваць з надвор’евымі мадэлямі (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Таксама паказваецца імавернасць ападкаў. Раз на некалькі гадзін каардынаты горада (з акругленнем да ~1 км) і ваш IP-адрас адпраўляюцца на api.open-meteo.com. Пакуль выключана, нічога не адпраўляецца. Даныя пра надвор’е: Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | на заўтра | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | на 2 дні | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | памылка ±{e}, зрух {b}, у межах {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | ападкі правільна: {p} % з {n} дз. | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Найдакладнейшы на заўтра: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Эталон — метэастанцыя rp5 (можа стаяць за горадам). Лічбы з’явяцца, калі набярэцца {m} дз. даных. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Абвесткі | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Горад | settings: side menu item (short) | |
| `c_p_units` | Language and units | Мова і адзінкі | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Горад яшчэ не выбраны | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Выбраць горад… | button: opens the settings | |
| `c_travel` | Travel: | Падарожжы: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Вызначаць горад аўтаматычна па IP-адрасе |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Пры змене сеткі (або раз на 6 г) ваш IP-адрас адпраўляецца на free.freeipapi.com, ён вяртае горад, а віджэт знаходзіць яго на rp5. Сэрвіс вядзе журнал запытаў. Дакладнасць — да горада: праз мабільны інтэрнэт можа паказаць горад аператара. Пакуль уключана, выбраць горад уручную нельга. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | Па IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | «{n}» (па IP) не знойдзены на rp5, паказаны выбраны горад | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | м/с |  | |
| `u_kmh` | km/h | км/г |  | |
| `u_mph` | mph | міль/г |  | |
| `u_kn` | knots | вузлы |  | |
| `u_bft` | Beaufort | б. Бофарта | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | мм рт. сл. |  | |
| `u_mmhg_s` | mm | мм |  | |
| `u_hpa` | hPa | гПа |  | |
| `u_inhg` | inHg | цалі рт. сл. |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Заўтра {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Заўтра {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | без ападкаў | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | магчымыя ападкі | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Дождж | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Снег | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Ападкі | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Прагнозы супадаюць, можна давяраць | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} пад пытаннем: прагнозы разыходзяцца | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Ападкі верагодныя: так лічыць большасць прагнозаў | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Ападкі не выключаны: прагнозы разыходзяцца | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Тэмпература: памылка каля {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Ападкі: прагноз спраўдзіўся ў {n} з {m} дзён | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Замер станцыі ў {t}: бачнасць {v} км | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Прагноз rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Прагноз метэаслужбы | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Паказваць прагноз на заўтра з {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Раён: {p}. Старонка загружаецца два разы на суткі; ваш горад не перадаецца. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, горад: {p}. Загружаецца два разы на суткі; адпраўляецца толькі нумар гэтага горада. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Віджэту патрэбны Python 3: усталюйце пакет python3 і перазапусціце Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Абнаўленні | settings: side menu item (short) | |
| `c_ver` | Version: | Версія: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Праверыць абнаўленні | settings: button | |
| `c_ver_ok` | You have the latest version | У вас апошняя версія | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Не ўдалося праверыць, паспрабуйце пазней | settings: result of the check | |
| `c_ver_week` | Check once a week | Правяраць раз на тыдзень | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Раз на тыдзень нумар апошняй версіі чытаецца з raw.githubusercontent.com, гэты сайт бачыць ваш IP-адрас. Новая версія спампоўваецца з GitHub і ўсталёўваецца, толькі калі вы націснеце кнопку. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Выйшла версія {v} | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | адкрыць старонку крамы | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Абнавіць | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Усталёўваю… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Версія {v} усталявана | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Перазапусціць панэль | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Не ўдалося ўсталяваць абнаўленне | the installation failed | |
| `ver_show` | Open | Адкрыць | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Усталяваны з сістэмнага пакета і абнаўляецца разам з сістэмай. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Паведамляць пра новыя версіі? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Раз на тыдзень віджэт будзе правяраць нумар версіі на GitHub, гэты сайт убачыць ваш IP-адрас. Без вашай згоды нічога не ўсталёўваецца. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Так | button: answer to the question | |
| `upd_no` | No | Не | button: answer to the question | |
| `weather.clear` | Clear | Ясна | weather description | |
| `weather.mainly_clear` | Mostly clear | Малавоблачна | weather description | |
| `weather.partly` | Partly cloudy | Пераменная воблачнасць | weather description | |
| `weather.overcast` | Overcast | Пахмурна | weather description | |
| `weather.fog` | Fog | Туман | weather description | |
| `weather.rime_fog` | Freezing fog | Туман з шэранню | weather description | |
| `weather.drizzle` | Drizzle | Імжа | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Моцная імжа | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Ледзяная імжа | weather description | |
| `weather.rain_l` | Light rain | Невялікі дождж | weather description | |
| `weather.rain` | Rain | Дождж | weather description | |
| `weather.rain_h` | Heavy rain | Моцны дождж | weather description | |
| `weather.fz_rain` | Freezing rain | Ледзяны дождж | weather description | |
| `weather.snow_l` | Light snow | Невялікі снег | weather description | |
| `weather.snow` | Snow | Снег | weather description | |
| `weather.snow_h` | Heavy snow | Моцны снег | weather description | |
| `weather.grains` | Snow grains | Снежныя зярняты | weather description | |
| `weather.shower_l` | Light showers | Невялікі лівень | weather description | |
| `weather.shower` | Showers | Лівень | weather description | |
| `weather.shower_h` | Heavy showers | Моцны лівень | weather description | |
| `weather.snowsh_l` | Light snow showers | Невялікі лівневы снег | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Моцны лівневы снег | weather description | |
| `weather.thunder` | Thunderstorm | Навальніца | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Навальніца з градам | weather description | |
| `weather.mixed` | Rain and snow | Дождж са снегам | weather description | |
| `wind_dirs` | N | Пн | wind direction | |
| `wind_dirs` | NE | Пн-У | wind direction | |
| `wind_dirs` | E | У | wind direction | |
| `wind_dirs` | SE | Пд-У | wind direction | |
| `wind_dirs` | S | Пд | wind direction | |
| `wind_dirs` | SW | Пд-З | wind direction | |
| `wind_dirs` | W | З | wind direction | |
| `wind_dirs` | NW | Пн-З | wind direction | |
