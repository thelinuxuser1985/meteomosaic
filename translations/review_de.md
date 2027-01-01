# Translation review: German (de)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Allgemein | settings tab title | |
| `today` | Today | Heute | forecast day name | |
| `tomorrow` | Tomorrow | Morgen | forecast day name | |
| `feels` | feels like | gefühlt | “feels like −5°” | |
| `wind` | Wind | Wind |  | |
| `gusts` | gusts | Böen | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | windstill |  | |
| `dew` | Dew point | Taupunkt |  | |
| `pressure` | Pressure | Luftdruck |  | |
| `humidity` | Humidity | Luftfeuchte |  | |
| `precip` | Precipitation | Niederschlag |  | |
| `none` | none | keiner | no precipitation | |
| `pr_rate` | Intensity | Intensität | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Wahrscheinlichkeit | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Tagessumme | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Bis Tagesende | the same for today: only the hours left | |
| `pr_snow` | snow {v} | Schnee {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | in |  | |
| `u_mmh` | mm/h | mm/h | millimetres per hour | |
| `u_cmh` | cm/h | cm/h | centimetres of snow per hour | |
| `u_inh` | in/h | in/h | inches per hour | |
| `forecast` | 7-day forecast | 7-Tage-Vorhersage | button: expands the 7-day forecast | |
| `collapse` | Collapse | Einklappen | button: collapses the forecast | |
| `source` | Source: rp5 | Quelle: rp5 | link to the data source | |
| `updated` | Updated | Aktualisiert | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | gerade eben | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | vor {n} Min. | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | vor {n} Std. | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | vor {n} Tg. | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | gestern um {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Widget-Einstellungen… |  | |
| `next_at` | Next attempt after {time}. | Nächster Versuch nach {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Keine Internetverbindung. Das Widget aktualisiert sich, sobald sie wieder da ist. |  | |
| `err_timeout` | {site} did not answer in time. | {site} hat nicht rechtzeitig geantwortet. |  | |
| `err_connect` | Could not connect to {site}. | Verbindung zu {site} fehlgeschlagen. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Das Zertifikat von {site} konnte nicht geprüft werden: Prüfen Sie Datum und Uhrzeit des Computers. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} bittet um Geduld: zu viele Anfragen. |  | |
| `err_denied` | {site} denied access ({code}). | {site} hat den Zugriff verweigert ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} hat mit einem Fehler geantwortet ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Die Antwort von {site} konnte nicht gelesen werden: Vielleicht hat sich die Website geändert und das Widget braucht ein Update. |  | |
| `err_script` | Error in the widget itself: {e} | Fehler im Widget selbst: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Daten sind aktuell |  | |
| `refresh` | Refresh now | Jetzt aktualisieren | tooltip of the refresh button | |
| `updating` | Updating… | Aktualisiere… |  | |
| `nodata` | No data yet | Noch keine Daten |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Klicken Sie auf „Jetzt aktualisieren“ oder warten Sie eine Minute |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Aktualisierung fehlgeschlagen, gespeicherte Daten ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Ort nicht geändert | error message | |
| `c_city` | City: | Ort: | settings: dropdown label | |
| `c_checking` | Checking… | Prüfe… |  | |
| `c_found` | Found | Gefunden |  | |
| `c_unsuitable` | Not suitable | Ungeeignet |  | |
| `c_cant` | Could not check | Prüfung nicht möglich |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Stadt oder Land eingeben und Enter drücken. Der Name wird an geocoding-api.open-meteo.com gesendet, um den Ort zu finden; das Wetter kommt von rp5. Nicht gefunden? Öffnen Sie die Stadt auf rp5 im Browser und fügen Sie die Adresse in dasselbe Feld ein. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Stadt oder Land | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Suche auf rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | Diesen Ort gibt es auf rp5 nicht. Versuchen Sie eine größere Stadt in der Nähe oder wählen Sie Open-Meteo als Quelle. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | Diesen Ort gibt es auf rp5 nicht, stattdessen der Hauptort der Region: {p} ({d} km entfernt) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Nach Land wählen… | button | |
| `b_country` | — country — | — Land — |  | |
| `b_region` | — region / district — | — Region / Bezirk — |  | |
| `b_loading` | Loading list… | Liste wird geladen… |  | |
| `b_error` | Could not load the list | Liste konnte nicht geladen werden |  | |
| `c_custom` | Other (by link) | Anderer (per Link) | last item of the city list | |
| `c_language` | Language: | Sprache: |  | |
| `c_auto` | Auto (system) | Automatisch (System) | language/unit choice “follow the system” | |
| `c_units` | Units | Einheiten |  | |
| `c_dim` | Desktop look: | Darstellung auf dem Desktop: |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Immer abgedunkelt |  | |
| `c_p_place` | Place and units | Ort und Einheiten |  | |
| `c_p_look` | Appearance | Aussehen |  | |
| `c_sec_window` | Widget window | Widget-Fenster |  | |
| `c_sec_desktop` | Desktop | Arbeitsfläche |  | |
| `c_p_alv` | Alerts and accuracy | Warnungen und Genauigkeit |  | |
| `c_auto_short` | Auto | Auto |  | |
| `c_sec_panel` | Panel look | Darstellung in der Leiste |  | |
| `c_pshow` | Show: | Anzeigen: |  | |
| `c_pshow_both` | Icon and temperature | Symbol und Temperatur |  | |
| `c_pshow_temp` | Temperature only | Nur Temperatur |  | |
| `c_pshow_icon` | Icon only | Nur Symbol |  | |
| `c_font_manual` | Manual | Manuell |  | |
| `c_font_choose` | Choose font… | Schrift wählen… |  | |
| `c_wfont_sys` | System | System |  | |
| `c_wfont` | Font in the window: | Schrift im Fenster: |  | |
| `c_pfont` | Font in the panel: | Schrift in der Leiste: |  | |
| `dry` | dry | trocken |  | |
| `wet` | wet | nass |  | |
| `c_dim_tr` | Dimmed transparency: | Transparenz im abgedunkelten Modus: |  | |
| `c_dim_sat` | Color fade: | Farbentsättigung: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Abgedunkelt, bis der Zeiger darüber ist |  | |
| `c_hshow` | Show hourly forecast | Stundenvorhersage anzeigen |  | |
| `c_hstep` | Hourly forecast step: | Schritt der Stundenvorhersage: |  | |
| `u_h` | h | Std. |  | |
| `c_temp` | Temperature: | Temperatur: |  | |
| `c_windu` | Wind speed: | Windgeschwindigkeit: |  | |
| `c_pressu` | Pressure: | Luftdruck: |  | |
| `al_official` | Weather warning | Wetterwarnung |  | |
| `al_wind` | Strong wind, up to {v} | Starker Wind, bis {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Extreme Hitze, bis {v} |  | |
| `al_frost` | Severe frost, down to {v} | Strenger Frost, bis {v} |  | |
| `al_up` | Sharp warming by {v} | Plötzliche Erwärmung um {v} |  | |
| `al_down` | Sharp cooling by {v} | Plötzliche Abkühlung um {v} |  | |
| `al_rain` | Heavy rain expected | Starkregen erwartet |  | |
| `al_snow` | Heavy snow expected | Starker Schneefall erwartet |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Erdbeben M{m}, {km} km entfernt |  | |
| `al_details` | Details | Details |  | |
| `ev_wind` | Wind | Wind |  | |
| `ev_snow` | Snow / ice | Schnee / Glätte |  | |
| `ev_thunder` | Thunderstorms | Gewitter |  | |
| `ev_fog` | Fog | Nebel |  | |
| `ev_heat` | Heat | Hitze |  | |
| `ev_cold` | Cold | Kälte |  | |
| `ev_coastal` | Coastal event | Küstenereignis |  | |
| `ev_fire` | Fire danger | Waldbrandgefahr |  | |
| `ev_avalanche` | Avalanches | Lawinen |  | |
| `ev_rain` | Rain | Regen |  | |
| `ev_flood` | Flooding | Hochwasser |  | |
| `ev_rainflood` | Rain and flooding | Regen und Hochwasser |  | |
| `lvl1` | yellow | gelb |  | |
| `lvl2` | orange | orange |  | |
| `lvl3` | red | rot |  | |
| `al_from_to` | from {a} to {b} | von {a} bis {b} |  | |
| `al_from` | from {a} | ab {a} |  | |
| `al_until` | until {b} | bis {b} |  | |
| `al_nolang` | no text in English | kein Text auf Deutsch |  | |
| `al_tomorrow` | tomorrow | morgen |  | |
| `c_source` | Weather source | Wetterquelle |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — Wetterstationen und rp5-Vorhersage |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — Wettermodelle, weltweit |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Mit Open-Meteo werden die Koordinaten des Ortes (auf ~1 km gerundet) und Ihre IP-Adresse etwa einmal pro Stunde an api.open-meteo.com gesendet; bei einer Suche geht der eingegebene Text an geocoding-api.open-meteo.com. Sonst wird nichts gesendet. Wetterdaten: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Ort |  | |
| `c_om_ph` | City name | Ortsname |  | |
| `c_om_find` | Search | Suchen |  | |
| `c_om_pick` | Choose a place ({n} found) | Ort wählen ({n} gefunden) |  | |
| `c_om_none` | Nothing found | Nichts gefunden |  | |
| `c_om_now` | Selected | Ausgewählt |  | |
| `src_om` | Source: Open-Meteo | Quelle: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Open-Meteo-Wetter anzeigen |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Sie können zu Open-Meteo wechseln: Die Koordinaten des Ortes (auf ~1 km gerundet) werden an api.open-meteo.com gesendet. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | Die Genauigkeitsprüfung funktioniert nur mit der Quelle rp5: Open-Meteo hat keine Wetterstation zum Vergleich. |  | |
| `al_src_fc` | rp5 forecast | rp5-Vorhersage |  | |
| `c_alerts` | Alerts | Warnungen | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Offizielle Wetterwarnungen |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Erdbeben in der Nähe (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Plötzliche Änderungen laut rp5-Vorhersage |  | |
| `c_al_notify` | Desktop notifications for new alerts | Desktop-Benachrichtigungen bei neuen Warnungen |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Offizielle US-Warnungen (NWS) können nur angezeigt werden, wenn die Koordinaten Ihres Ortes (auf ~1 km gerundet) an api.weather.gov, einen Server der US-Regierung, gesendet werden. Ohne Ihre Erlaubnis wird nichts gesendet. |  | |
| `al_us_allow` | Allow | Erlauben |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | USA: offizielle NWS-Warnungen nach Ortskoordinaten |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Nur für Orte in den USA. Der Nationale Wetterdienst liefert Warnungen für einen Punkt, daher werden die Koordinaten des Ortes (auf ca. 1 km gerundet) und Ihre IP-Adresse an api.weather.gov gesendet, sonst nichts. Ist die Option aus, werden keine offiziellen Warnungen für US-Orte angezeigt (Erdbeben und Warnungen nach der rp5-Vorhersage funktionieren weiter). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | rp5-Genauigkeit, 30 Tage: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | Niederschlag {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Vorhersagegenauigkeit: sammle Daten, {n} von {m} Tagen | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Vorhersagegenauigkeit | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Vorhersage mit der Wetterstation prüfen |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Einmal am Tag wird die Vorhersage für morgen und übermorgen gespeichert und später mit den Messwerten der rp5-Wetterstation verglichen. Alles bleibt auf diesem Computer. Tage, an denen der Computer aus ist, werden übersprungen; Niederschlag wird nur zu den Beobachtungsterminen geprüft. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Mit Wettermodellen vergleichen (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Zeigt auch die Niederschlagswahrscheinlichkeit. Alle paar Stunden werden die Koordinaten des Ortes (auf ~1 km gerundet) und Ihre IP-Adresse an api.open-meteo.com gesendet. Solange die Option aus ist, wird nichts gesendet. Wetterdaten von Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | für morgen | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | in 2 Tagen | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | Fehler ±{e}, Abweichung {b}, innerhalb {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | Niederschlag richtig: {p} % von {n} T. | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Am genauesten für morgen: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Referenz: die rp5-Wetterstation (sie kann außerhalb des Ortes stehen). Werte erscheinen nach {m} Tagen Daten. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Warnungen | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Ort | settings: side menu item (short) | |
| `c_p_units` | Language and units | Sprache und Einheiten | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Noch kein Ort gewählt | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Ort wählen… | button: opens the settings | |
| `c_travel` | Travel: | Reisen: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Ort automatisch über die IP-Adresse bestimmen |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Beim Netzwechsel (oder alle 6 Stunden) wird Ihre IP-Adresse an free.freeipapi.com gesendet, das den Ort zurückgibt; das Widget sucht ihn dann auf rp5. Der Dienst protokolliert Anfragen. Genauigkeit auf Ortsebene: über mobiles Internet kann der Ort des Anbieters erscheinen. Solange dies aktiv ist, kann kein Ort manuell gewählt werden. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | Per IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | „{n}“ (per IP) auf rp5 nicht gefunden, gewählter Ort wird angezeigt | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/s |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | mph |  | |
| `u_kn` | knots | Knoten |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Morgen {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Morgen {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | kein Niederschlag | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | Niederschlag möglich | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Regen | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Schnee | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Niederschlag | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Die Vorhersagen stimmen überein, darauf ist Verlass | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} unsicher: Vorhersagen weichen voneinander ab | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Niederschlag wahrscheinlich: Die meisten Vorhersagen erwarten ihn | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Niederschlag möglich: Vorhersagen weichen voneinander ab | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Temperatur: Abweichung etwa {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Niederschlag: an {n} von {m} Tagen richtig | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Stationsmessung um {t}: Sichtweite {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | rp5-Vorhersage: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Nationaler Wetterdienst | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Vorhersage für morgen von {s} anzeigen | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Bezirk: {p}. Die Seite wird zweimal täglich geladen; Ihr Ort wird nicht übermittelt. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, Stadt: {p}. Wird zweimal täglich geladen; übermittelt wird nur die Nummer dieser Stadt. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Das Widget benötigt Python 3: Installieren Sie das Paket python3 und starten Sie Plasma neu. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Aktualisierungen | settings: side menu item (short) | |
| `c_ver` | Version: | Version: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Nach Updates suchen | settings: button | |
| `c_ver_ok` | You have the latest version | Sie haben die neueste Version | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Prüfung fehlgeschlagen, bitte später erneut versuchen | settings: result of the check | |
| `c_ver_week` | Check once a week | Einmal pro Woche prüfen | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Einmal pro Woche wird die Nummer der neuesten Version von raw.githubusercontent.com gelesen; diese Seite sieht Ihre IP-Adresse. Eine neue Version wird nur dann von GitHub geladen und installiert, wenn Sie auf die Schaltfläche klicken. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Version {v} ist verfügbar | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | Store-Seite öffnen | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Aktualisieren | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Wird installiert… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Version {v} ist installiert | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Leiste neu starten | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Update konnte nicht installiert werden | the installation failed | |
| `ver_show` | Open | Öffnen | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Aus einem Systempaket installiert und wird mit dem System aktualisiert. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Über neue Versionen informieren? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Einmal pro Woche prüft das Widget die Versionsnummer auf GitHub; diese Seite sieht Ihre IP-Adresse. Ohne Ihre Zustimmung wird nichts installiert. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Ja | button: answer to the question | |
| `upd_no` | No | Nein | button: answer to the question | |
| `weather.clear` | Clear | Klar | weather description | |
| `weather.mainly_clear` | Mostly clear | Überwiegend klar | weather description | |
| `weather.partly` | Partly cloudy | Teilweise bewölkt | weather description | |
| `weather.overcast` | Overcast | Bedeckt | weather description | |
| `weather.fog` | Fog | Nebel | weather description | |
| `weather.rime_fog` | Freezing fog | Gefrierender Nebel | weather description | |
| `weather.drizzle` | Drizzle | Nieselregen | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Starker Nieselregen | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Gefrierender Nieselregen | weather description | |
| `weather.rain_l` | Light rain | Leichter Regen | weather description | |
| `weather.rain` | Rain | Regen | weather description | |
| `weather.rain_h` | Heavy rain | Starker Regen | weather description | |
| `weather.fz_rain` | Freezing rain | Gefrierender Regen | weather description | |
| `weather.snow_l` | Light snow | Leichter Schneefall | weather description | |
| `weather.snow` | Snow | Schneefall | weather description | |
| `weather.snow_h` | Heavy snow | Starker Schneefall | weather description | |
| `weather.grains` | Snow grains | Schneegriesel | weather description | |
| `weather.shower_l` | Light showers | Leichte Schauer | weather description | |
| `weather.shower` | Showers | Schauer | weather description | |
| `weather.shower_h` | Heavy showers | Starke Schauer | weather description | |
| `weather.snowsh_l` | Light snow showers | Leichte Schneeschauer | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Starke Schneeschauer | weather description | |
| `weather.thunder` | Thunderstorm | Gewitter | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Gewitter mit Hagel | weather description | |
| `weather.mixed` | Rain and snow | Schneeregen | weather description | |
| `wind_dirs` | N | N | wind direction | |
| `wind_dirs` | NE | NO | wind direction | |
| `wind_dirs` | E | O | wind direction | |
| `wind_dirs` | SE | SO | wind direction | |
| `wind_dirs` | S | S | wind direction | |
| `wind_dirs` | SW | SW | wind direction | |
| `wind_dirs` | W | W | wind direction | |
| `wind_dirs` | NW | NW | wind direction | |
