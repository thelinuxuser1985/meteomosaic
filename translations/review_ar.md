# Translation review: Arabic (ar)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | عام | settings tab title | |
| `today` | Today | اليوم | forecast day name | |
| `tomorrow` | Tomorrow | غدًا | forecast day name | |
| `feels` | feels like | يبدو كأنه ‎ | “feels like −5°” | |
| `wind` | Wind | الرياح |  | |
| `gusts` | gusts | هبات | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | سكون |  | |
| `dew` | Dew point | نقطة الندى |  | |
| `pressure` | Pressure | الضغط |  | |
| `humidity` | Humidity | الرطوبة |  | |
| `precip` | Precipitation | الهطول |  | |
| `none` | none | لا يوجد | no precipitation | |
| `pr_rate` | Intensity | الشدة | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | الاحتمال | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | مجموع اليوم | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | حتى نهاية اليوم | the same for today: only the hours left | |
| `pr_snow` | snow {v} | ثلج {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | مم |  | |
| `u_cm` | cm | سم |  | |
| `u_in` | in | بوصة |  | |
| `u_mmh` | mm/h | مم/س | millimetres per hour | |
| `u_cmh` | cm/h | سم/س | centimetres of snow per hour | |
| `u_inh` | in/h | بوصة/س | inches per hour | |
| `forecast` | 7-day forecast | توقعات 7 أيام | button: expands the 7-day forecast | |
| `collapse` | Collapse | طي | button: collapses the forecast | |
| `source` | Source: rp5 | المصدر: rp5 | link to the data source | |
| `updated` | Updated | آخر تحديث | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | الآن | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | قبل {n} د | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | قبل {n} س | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | قبل {n} يوم | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | أمس {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | إعدادات الأداة… |  | |
| `next_at` | Next attempt after {time}. | المحاولة التالية بعد {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | لا يوجد اتصال بالإنترنت. ستُحدَّث الودجة عند عودته. |  | |
| `err_timeout` | {site} did not answer in time. | لم يستجب {site} في الوقت المناسب. |  | |
| `err_connect` | Could not connect to {site}. | تعذّر الاتصال بـ {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | تعذّر التحقق من شهادة {site}: تحقق من التاريخ والوقت على الحاسوب. |  | |
| `err_busy` | {site} asks to wait: too many requests. | يطلب {site} الانتظار: طلبات كثيرة جدًا. |  | |
| `err_denied` | {site} denied access ({code}). | رفض {site} الوصول ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | ردّ {site} بخطأ ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | تعذّرت قراءة رد {site}: ربما تغيّر الموقع وتحتاج الودجة إلى تحديث. |  | |
| `err_script` | Error in the widget itself: {e} | خطأ في الودجة نفسها: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | البيانات محدّثة |  | |
| `refresh` | Refresh now | تحديث الآن | tooltip of the refresh button | |
| `updating` | Updating… | جارٍ التحديث… |  | |
| `nodata` | No data yet | لا توجد بيانات بعد |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | اضغط «تحديث الآن» أو انتظر دقيقة |  | |
| `stale` | Could not refresh, showing saved data ({time}) | تعذّر التحديث، تُعرض البيانات المحفوظة ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | لم تتغير المدينة | error message | |
| `c_city` | City: | المدينة: | settings: dropdown label | |
| `c_checking` | Checking… | جارٍ التحقق… |  | |
| `c_found` | Found | تم العثور |  | |
| `c_unsuitable` | Not suitable | غير مناسب |  | |
| `c_cant` | Could not check | تعذّر التحقق |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | اكتب مدينة أو دولة واضغط Enter. يُرسل الاسم إلى geocoding-api.open-meteo.com للعثور على المكان؛ أما الطقس فمن rp5. لم تجدها؟ افتح المدينة على rp5 في المتصفح والصق عنوانها في الحقل نفسه. | settings: help text under the city selector | |
| `c_f_ph` | City or country | مدينة أو دولة | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | جارٍ البحث في rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | لا يوجد هذا المكان في rp5. جرّب مدينة أكبر قريبة أو اختر Open-Meteo مصدرًا. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | لا يوجد هذا المكان في rp5، واختيرت المدينة الرئيسية في المنطقة: {p} (على بُعد {d} كم) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | اختيار حسب الدولة… | button | |
| `b_country` | — country — | — الدولة — |  | |
| `b_region` | — region / district — | — المنطقة / المحافظة — |  | |
| `b_loading` | Loading list… | جارٍ تحميل القائمة… |  | |
| `b_error` | Could not load the list | تعذّر تحميل القائمة |  | |
| `c_custom` | Other (by link) | أخرى (برابط) | last item of the city list | |
| `c_language` | Language: | اللغة: |  | |
| `c_auto` | Auto (system) | تلقائي (النظام) | language/unit choice “follow the system” | |
| `c_units` | Units | الوحدات |  | |
| `c_dim` | Desktop look: | المظهر على سطح المكتب: |  | |
| `c_dim_off` | Normal | عادي |  | |
| `c_dim_always` | Always dimmed | معتم دائمًا |  | |
| `c_p_place` | Place and units | المكان والوحدات |  | |
| `c_p_look` | Appearance | المظهر |  | |
| `c_sec_window` | Widget window | نافذة الودجة |  | |
| `c_sec_desktop` | Desktop | سطح المكتب |  | |
| `c_p_alv` | Alerts and accuracy | التنبيهات والدقة |  | |
| `c_auto_short` | Auto | تلقائي |  | |
| `c_sec_panel` | Panel look | المظهر في اللوحة |  | |
| `c_pshow` | Show: | إظهار: |  | |
| `c_pshow_both` | Icon and temperature | الأيقونة والحرارة |  | |
| `c_pshow_temp` | Temperature only | الحرارة فقط |  | |
| `c_pshow_icon` | Icon only | الأيقونة فقط |  | |
| `c_font_manual` | Manual | يدوي |  | |
| `c_font_choose` | Choose font… | اختر الخط… |  | |
| `c_wfont_sys` | System | خط النظام |  | |
| `c_wfont` | Font in the window: | الخط في النافذة: |  | |
| `c_pfont` | Font in the panel: | الخط في اللوحة: |  | |
| `dry` | dry | جاف |  | |
| `wet` | wet | هطول |  | |
| `c_dim_tr` | Dimmed transparency: | الشفافية في وضع التعتيم: |  | |
| `c_dim_sat` | Color fade: | إخفاء الألوان: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | معتم حتى يمر المؤشر فوقه |  | |
| `c_hshow` | Show hourly forecast | إظهار التوقعات بالساعة |  | |
| `c_hstep` | Hourly forecast step: | خطوة التوقعات بالساعة: |  | |
| `u_h` | h | س |  | |
| `c_temp` | Temperature: | درجة الحرارة: |  | |
| `c_windu` | Wind speed: | سرعة الرياح: |  | |
| `c_pressu` | Pressure: | الضغط: |  | |
| `al_official` | Weather warning | تحذير جوي |  | |
| `al_wind` | Strong wind, up to {v} | رياح قوية حتى {v} |  | |
| `al_heat` | Extreme heat, up to {v} | حرارة شديدة حتى {v} |  | |
| `al_frost` | Severe frost, down to {v} | صقيع شديد حتى {v} |  | |
| `al_up` | Sharp warming by {v} | ارتفاع مفاجئ في الحرارة بمقدار {v} |  | |
| `al_down` | Sharp cooling by {v} | انخفاض مفاجئ في الحرارة بمقدار {v} |  | |
| `al_rain` | Heavy rain expected | يُتوقع هطول أمطار غزيرة |  | |
| `al_snow` | Heavy snow expected | يُتوقع تساقط ثلوج كثيفة |  | |
| `al_quake` | Earthquake M{m}, {km} km away | زلزال بقوة {m} على بعد {km} كم |  | |
| `al_details` | Details | التفاصيل |  | |
| `ev_wind` | Wind | رياح |  | |
| `ev_snow` | Snow / ice | ثلوج / جليد |  | |
| `ev_thunder` | Thunderstorms | عواصف رعدية |  | |
| `ev_fog` | Fog | ضباب |  | |
| `ev_heat` | Heat | حرارة |  | |
| `ev_cold` | Cold | برد |  | |
| `ev_coastal` | Coastal event | ظواهر ساحلية |  | |
| `ev_fire` | Fire danger | خطر حرائق |  | |
| `ev_avalanche` | Avalanches | انهيارات ثلجية |  | |
| `ev_rain` | Rain | أمطار |  | |
| `ev_flood` | Flooding | فيضانات |  | |
| `ev_rainflood` | Rain and flooding | أمطار وفيضانات |  | |
| `lvl1` | yellow | أصفر |  | |
| `lvl2` | orange | برتقالي |  | |
| `lvl3` | red | أحمر |  | |
| `al_from_to` | from {a} to {b} | من {a} إلى {b} |  | |
| `al_from` | from {a} | من {a} |  | |
| `al_until` | until {b} | حتى {b} |  | |
| `al_nolang` | no text in English | لا يوجد نص بالعربية |  | |
| `al_tomorrow` | tomorrow | غدًا |  | |
| `c_source` | Weather source | مصدر الطقس |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — محطات الأرصاد وتوقعات rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — نماذج الطقس، العالم كله |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | مع Open-Meteo تُرسل إحداثيات المدينة (مقرّبة إلى ~1 كم) وعنوان IP الخاص بك إلى api.open-meteo.com نحو مرة كل ساعة؛ وعند البحث يُرسل النص المكتوب إلى geocoding-api.open-meteo.com. لا يُرسل أي شيء آخر. بيانات الطقس: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | المكان |  | |
| `c_om_ph` | City name | اسم المدينة |  | |
| `c_om_find` | Search | بحث |  | |
| `c_om_pick` | Choose a place ({n} found) | اختر مكانًا (عُثر على {n}) |  | |
| `c_om_none` | Nothing found | لم يُعثر على شيء |  | |
| `c_om_now` | Selected | المحدد |  | |
| `src_om` | Source: Open-Meteo | المصدر: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | عرض طقس Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | يمكنك التبديل إلى Open-Meteo: ستُرسل إحداثيات المدينة (مقرّبة إلى ~1 كم) إلى api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | التحقق من الدقة يعمل فقط مع مصدر rp5: لا توجد لدى Open-Meteo محطة أرصاد للمقارنة. |  | |
| `al_src_fc` | rp5 forecast | توقعات rp5 |  | |
| `c_alerts` | Alerts | التنبيهات | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | التحذيرات الجوية الرسمية |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | زلازل قريبة (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | تغيّرات مفاجئة وفق توقعات rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | إشعارات سطح المكتب للتنبيهات الجديدة |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | لا يمكن عرض التحذيرات الرسمية الأمريكية (NWS) دون إرسال إحداثيات مدينتك (مقرّبة إلى نحو 1 كم) إلى api.weather.gov، وهو خادم تابع للحكومة الأمريكية. لا يُرسل شيء دون إذنك. |  | |
| `al_us_allow` | Allow | السماح |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | الولايات المتحدة: تحذيرات NWS الرسمية حسب إحداثيات المدينة |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | لمدن الولايات المتحدة فقط. تُصدر دائرة الأرصاد الوطنية التحذيرات لنقطة محددة، لذلك تُرسل إحداثيات المدينة (مقرّبة إلى نحو 1 كم) وعنوان IP الخاص بك إلى api.weather.gov ولا شيء غير ذلك. إذا كان الخيار معطّلاً فلن تُعرض التحذيرات الرسمية لمدن الولايات المتحدة (تعمل الزلازل والتنبيهات المبنية على توقعات rp5). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | دقة rp5 خلال 30 يومًا: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | الهطول {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | دقة التوقعات: جارٍ جمع البيانات، {n} من {m} أيام | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | دقة التوقعات | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | التحقق من التوقعات بمحطة الرصد |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | مرة يوميًا تُحفظ توقعات الغد وبعد الغد ثم تُقارن بما قاسته محطة الرصد في rp5. تبقى كل البيانات على هذا الحاسوب. تُتجاوز الأيام التي يكون فيها الحاسوب مطفأ؛ ويُتحقق من الهطول في أوقات الرصد فقط. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | المقارنة مع النماذج الجوية (ECMWF وICON وGFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | يعرض أيضًا احتمال الهطول. كل بضع ساعات تُرسل إحداثيات المدينة (مقرّبة إلى نحو 1 كم) وعنوان IP الخاص بك إلى api.open-meteo.com. لا يُرسل شيء ما دام الخيار معطّلاً. بيانات الطقس من Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | للغد | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | بعد يومين | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | الخطأ ±{e}، الانحياز {b}، ضمن {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | الهطول صحيح: {p} % من {n} يوم | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | الأدق للغد: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | المرجع: محطة الرصد في rp5 (قد تكون خارج المدينة). تظهر الأرقام بعد {m} أيام من البيانات. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | التنبيهات | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | المدينة | settings: side menu item (short) | |
| `c_p_units` | Language and units | اللغة والوحدات | settings: side menu item (short) | |
| `no_city` | City not chosen yet | لم تُختر المدينة بعد | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | اختيار المدينة… | button: opens the settings | |
| `c_travel` | Travel: | السفر: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | اختيار المدينة تلقائيًا حسب عنوان IP |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | عند تغيّر الشبكة (أو كل 6 ساعات) يُرسل عنوان IP الخاص بك إلى free.freeipapi.com فيعيد اسم المدينة، ثم يبحث عنها الودجت في rp5. تحتفظ الخدمة بسجلات الطلبات. الدقة على مستوى المدينة: عبر الإنترنت المحمول قد تظهر مدينة المشغّل. ما دام الخيار مفعّلاً لا يمكن اختيار مدينة يدويًا. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | حسب IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | لم يُعثر على «{n}» (حسب IP) في rp5، تُعرض المدينة المختارة | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | م/ث |  | |
| `u_kmh` | km/h | كم/س |  | |
| `u_mph` | mph | ميل/س |  | |
| `u_kn` | knots | عقدة |  | |
| `u_bft` | Beaufort | بوفورت | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | مم زئبق |  | |
| `u_mmhg_s` | mm | مم |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | بوصة زئبق |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | غدًا ‎{a}…{b}، {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | غدًا ‎{a}، {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | بلا هطول | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | هطول محتمل | inserted into hint_t, lower case | |
| `hint_rain` | Rain | مطر | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | ثلج | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | هطول | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | التوقعات متفقة، يمكن الاعتماد عليها | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} غير مؤكد: التوقعات مختلفة | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | الهطول مرجّح: معظم التوقعات تشير إليه | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | الهطول ممكن: التوقعات مختلفة | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | الحرارة: الخطأ نحو {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | الهطول: توقعات صحيحة في {n} من {m} أيام | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | قياس المحطة عند {t}: مدى الرؤية {v} كم | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | توقعات rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | ‎{a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | خدمة الأرصاد الوطنية | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | إظهار توقعات الغد من {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | المنطقة: {p}. تُحمَّل الصفحة مرتين يوميًا؛ ولا تُرسل مدينتك. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}، المدينة: {p}. يُحمَّل مرتين يوميًا؛ ولا يُرسل سوى رقم هذه المدينة. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | تحتاج الودجة إلى Python 3: ثبّت الحزمة python3 وأعد تشغيل Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | التحديثات | settings: side menu item (short) | |
| `c_ver` | Version: | الإصدار: | settings: label before the version number | |
| `c_ver_check` | Check for updates | التحقق من التحديثات | settings: button | |
| `c_ver_ok` | You have the latest version | لديك أحدث إصدار | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | تعذّر التحقق، حاول لاحقًا | settings: result of the check | |
| `c_ver_week` | Check once a week | التحقق مرة في الأسبوع | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | مرة في الأسبوع يُقرأ رقم أحدث إصدار من raw.githubusercontent.com، ويرى هذا الموقع عنوان IP الخاص بك. لا يُنزَّل الإصدار الجديد من GitHub ولا يُثبَّت إلا عند الضغط على الزر. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | الإصدار {v} متاح | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | فتح صفحة المتجر | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | تحديث | button: download and install the new version (short) | |
| `ver_busy` | Installing… | جارٍ التثبيت… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | تم تثبيت الإصدار {v} | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | إعادة تشغيل اللوحة | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | تعذّر تثبيت التحديث | the installation failed | |
| `ver_show` | Open | فتح | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | مثبّتة من حزمة النظام وتُحدَّث معه. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | هل تريد إشعارك بالإصدارات الجديدة؟ | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | ستتحقق الأداة مرة في الأسبوع من رقم الإصدار على GitHub، وسيرى هذا الموقع عنوان IP الخاص بك. لا يُثبَّت أي شيء دون موافقتك. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | نعم | button: answer to the question | |
| `upd_no` | No | لا | button: answer to the question | |
| `weather.clear` | Clear | صافٍ | weather description | |
| `weather.mainly_clear` | Mostly clear | صافٍ غالبًا | weather description | |
| `weather.partly` | Partly cloudy | غائم جزئيًا | weather description | |
| `weather.overcast` | Overcast | غائم كليًا | weather description | |
| `weather.fog` | Fog | ضباب | weather description | |
| `weather.rime_fog` | Freezing fog | ضباب متجمد | weather description | |
| `weather.drizzle` | Drizzle | رذاذ | weather description | |
| `weather.drizzle_h` | Heavy drizzle | رذاذ كثيف | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | رذاذ متجمد | weather description | |
| `weather.rain_l` | Light rain | مطر خفيف | weather description | |
| `weather.rain` | Rain | مطر | weather description | |
| `weather.rain_h` | Heavy rain | مطر غزير | weather description | |
| `weather.fz_rain` | Freezing rain | مطر متجمد | weather description | |
| `weather.snow_l` | Light snow | ثلج خفيف | weather description | |
| `weather.snow` | Snow | ثلج | weather description | |
| `weather.snow_h` | Heavy snow | ثلج كثيف | weather description | |
| `weather.grains` | Snow grains | حبيبات ثلجية | weather description | |
| `weather.shower_l` | Light showers | زخات خفيفة | weather description | |
| `weather.shower` | Showers | زخات | weather description | |
| `weather.shower_h` | Heavy showers | زخات غزيرة | weather description | |
| `weather.snowsh_l` | Light snow showers | زخات ثلج خفيفة | weather description | |
| `weather.snowsh_h` | Heavy snow showers | زخات ثلج كثيفة | weather description | |
| `weather.thunder` | Thunderstorm | عاصفة رعدية | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | عاصفة رعدية مع بَرَد | weather description | |
| `weather.mixed` | Rain and snow | مطر وثلج | weather description | |
| `wind_dirs` | N | شم | wind direction | |
| `wind_dirs` | NE | شم شر | wind direction | |
| `wind_dirs` | E | شر | wind direction | |
| `wind_dirs` | SE | ج شر | wind direction | |
| `wind_dirs` | S | ج | wind direction | |
| `wind_dirs` | SW | ج غ | wind direction | |
| `wind_dirs` | W | غ | wind direction | |
| `wind_dirs` | NW | شم غ | wind direction | |
