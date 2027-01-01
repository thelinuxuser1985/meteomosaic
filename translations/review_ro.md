# Translation review: Romanian (ro)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | General | settings tab title | |
| `today` | Today | Astăzi | forecast day name | |
| `tomorrow` | Tomorrow | Mâine | forecast day name | |
| `feels` | feels like | se simte ca | “feels like −5°” | |
| `wind` | Wind | Vânt |  | |
| `gusts` | gusts | rafale | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | calm |  | |
| `dew` | Dew point | Punct de rouă |  | |
| `pressure` | Pressure | Presiune |  | |
| `humidity` | Humidity | Umiditate |  | |
| `precip` | Precipitation | Precipitații |  | |
| `none` | none | fără | no precipitation | |
| `pr_rate` | Intensity | Intensitate | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Probabilitate | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Total pe zi | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Până la sfârșitul zilei | the same for today: only the hours left | |
| `pr_snow` | snow {v} | zăpadă {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | in |  | |
| `u_mmh` | mm/h | mm/h | millimetres per hour | |
| `u_cmh` | cm/h | cm/h | centimetres of snow per hour | |
| `u_inh` | in/h | in/h | inches per hour | |
| `forecast` | 7-day forecast | Prognoza pe 7 zile | button: expands the 7-day forecast | |
| `collapse` | Collapse | Restrânge | button: collapses the forecast | |
| `source` | Source: rp5 | Sursa: rp5 | link to the data source | |
| `updated` | Updated | Actualizat | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | chiar acum | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | acum {n} min | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | acum {n} h | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | acum {n} zile | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | ieri la {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Setările widgetului… |  | |
| `next_at` | Next attempt after {time}. | Următoarea încercare după {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Nu există conexiune la internet. Widgetul se va actualiza când aceasta revine. |  | |
| `err_timeout` | {site} did not answer in time. | {site} nu a răspuns la timp. |  | |
| `err_connect` | Could not connect to {site}. | Nu s-a putut stabili conexiunea cu {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Nu s-a putut verifica certificatul {site}: verificați data și ora calculatorului. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} cere să așteptați: prea multe cereri. |  | |
| `err_denied` | {site} denied access ({code}). | {site} a refuzat accesul ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} a răspuns cu o eroare ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Nu s-a putut citi răspunsul de la {site}: poate că site-ul s-a schimbat și widgetul are nevoie de o actualizare. |  | |
| `err_script` | Error in the widget itself: {e} | Eroare în widget: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Datele sunt actuale |  | |
| `refresh` | Refresh now | Actualizează acum | tooltip of the refresh button | |
| `updating` | Updating… | Se actualizează… |  | |
| `nodata` | No data yet | Încă nu sunt date |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Apăsați „Actualizează acum” sau așteptați un minut |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Nu s-a putut actualiza, se afișează datele salvate ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Orașul nu a fost schimbat | error message | |
| `c_city` | City: | Oraș: | settings: dropdown label | |
| `c_checking` | Checking… | Se verifică… |  | |
| `c_found` | Found | Găsit |  | |
| `c_unsuitable` | Not suitable | Nu se potrivește |  | |
| `c_cant` | Could not check | Nu s-a putut verifica |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Scrieți un oraș sau o țară și apăsați Enter. Numele este trimis la geocoding-api.open-meteo.com pentru a găsi locul; vremea vine de la rp5. Nu l-ați găsit? Deschideți orașul pe rp5 în browser și lipiți adresa în același câmp. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Oraș sau țară | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Caut pe rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | rp5 nu are acest loc. Încercați un oraș mai mare din apropiere sau alegeți sursa Open-Meteo. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | rp5 nu are acest loc; s-a luat orașul principal al regiunii: {p} (la {d} km) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Alege după țară… | button | |
| `b_country` | — country — | — țară — |  | |
| `b_region` | — region / district — | — regiune / raion — |  | |
| `b_loading` | Loading list… | Se încarcă lista… |  | |
| `b_error` | Could not load the list | Nu s-a putut încărca lista |  | |
| `c_custom` | Other (by link) | Altul (după link) | last item of the city list | |
| `c_language` | Language: | Limba: |  | |
| `c_auto` | Auto (system) | Automat (sistem) | language/unit choice “follow the system” | |
| `c_units` | Units | Unități |  | |
| `c_dim` | Desktop look: | Aspect pe desktop: |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Mereu estompat |  | |
| `c_p_place` | Place and units | Loc și unități |  | |
| `c_p_look` | Appearance | Aspect |  | |
| `c_sec_window` | Widget window | Fereastra widgetului |  | |
| `c_sec_desktop` | Desktop | Desktop |  | |
| `c_p_alv` | Alerts and accuracy | Alerte și precizie |  | |
| `c_auto_short` | Auto | Auto |  | |
| `c_sec_panel` | Panel look | Aspect în panou |  | |
| `c_pshow` | Show: | Afișează: |  | |
| `c_pshow_both` | Icon and temperature | Pictograma și temperatura |  | |
| `c_pshow_temp` | Temperature only | Doar temperatura |  | |
| `c_pshow_icon` | Icon only | Doar pictograma |  | |
| `c_font_manual` | Manual | Manual |  | |
| `c_font_choose` | Choose font… | Alege fontul… |  | |
| `c_wfont_sys` | System | De sistem |  | |
| `c_wfont` | Font in the window: | Font în fereastră: |  | |
| `c_pfont` | Font in the panel: | Font în panou: |  | |
| `dry` | dry | uscat |  | |
| `wet` | wet | precip. |  | |
| `c_dim_tr` | Dimmed transparency: | Transparență în modul estompat: |  | |
| `c_dim_sat` | Color fade: | Estomparea culorilor: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Estompat până treci cu cursorul peste el |  | |
| `c_hshow` | Show hourly forecast | Afișează prognoza orară |  | |
| `c_hstep` | Hourly forecast step: | Pasul prognozei orare: |  | |
| `u_h` | h | h |  | |
| `c_temp` | Temperature: | Temperatura: |  | |
| `c_windu` | Wind speed: | Viteza vântului: |  | |
| `c_pressu` | Pressure: | Presiunea: |  | |
| `al_official` | Weather warning | Avertizare meteo |  | |
| `al_wind` | Strong wind, up to {v} | Vânt puternic, până la {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Caniculă, până la {v} |  | |
| `al_frost` | Severe frost, down to {v} | Ger puternic, până la {v} |  | |
| `al_up` | Sharp warming by {v} | Încălzire bruscă cu {v} |  | |
| `al_down` | Sharp cooling by {v} | Răcire bruscă cu {v} |  | |
| `al_rain` | Heavy rain expected | Ploaie torențială așteptată |  | |
| `al_snow` | Heavy snow expected | Ninsoare abundentă așteptată |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Cutremur M{m}, la {km} km |  | |
| `al_details` | Details | Detalii |  | |
| `ev_wind` | Wind | Vânt |  | |
| `ev_snow` | Snow / ice | Ninsoare / polei |  | |
| `ev_thunder` | Thunderstorms | Furtuni |  | |
| `ev_fog` | Fog | Ceață |  | |
| `ev_heat` | Heat | Caniculă |  | |
| `ev_cold` | Cold | Ger |  | |
| `ev_coastal` | Coastal event | Fenomene costiere |  | |
| `ev_fire` | Fire danger | Pericol de incendiu |  | |
| `ev_avalanche` | Avalanches | Avalanșe |  | |
| `ev_rain` | Rain | Ploaie |  | |
| `ev_flood` | Flooding | Inundații |  | |
| `ev_rainflood` | Rain and flooding | Ploaie și inundații |  | |
| `lvl1` | yellow | galben |  | |
| `lvl2` | orange | portocaliu |  | |
| `lvl3` | red | roșu |  | |
| `al_from_to` | from {a} to {b} | de la {a} până la {b} |  | |
| `al_from` | from {a} | de la {a} |  | |
| `al_until` | until {b} | până la {b} |  | |
| `al_nolang` | no text in English | nu există text în română |  | |
| `al_tomorrow` | tomorrow | mâine |  | |
| `c_source` | Weather source | Sursa vremii |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — stații meteo și prognoza rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — modele meteo, în toată lumea |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Cu Open-Meteo, coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.open-meteo.com aproximativ o dată pe oră; la căutare, textul introdus este trimis către geocoding-api.open-meteo.com. Nimic altceva nu se trimite. Date meteo: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Loc |  | |
| `c_om_ph` | City name | Numele orașului |  | |
| `c_om_find` | Search | Caută |  | |
| `c_om_pick` | Choose a place ({n} found) | Alegeți locul (găsite: {n}) |  | |
| `c_om_none` | Nothing found | Nu s-a găsit nimic |  | |
| `c_om_now` | Selected | Selectat |  | |
| `src_om` | Source: Open-Meteo | Sursa: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Arată vremea Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Puteți trece la Open-Meteo: coordonatele orașului (rotunjite la ~1 km) vor fi trimise către api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | Verificarea preciziei funcționează doar cu sursa rp5: Open-Meteo nu are o stație meteo pentru comparație. |  | |
| `al_src_fc` | rp5 forecast | prognoza rp5 |  | |
| `c_alerts` | Alerts | Alerte | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Avertizări meteo oficiale |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Cutremure în apropiere (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Schimbări bruște după prognoza rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Notificări pe desktop pentru alerte noi |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Avertizările oficiale din SUA (NWS) nu pot fi afișate fără trimiterea coordonatelor orașului dvs. (rotunjite la ~1 km) către api.weather.gov, un server al guvernului SUA. Nimic nu se trimite fără acordul dvs. |  | |
| `al_us_allow` | Allow | Permite |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | SUA: avertizări oficiale NWS după coordonatele orașului |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Doar pentru orașe din SUA. Serviciul Național de Meteorologie oferă avertizări pentru un punct, deci coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.weather.gov, nimic altceva. Dacă e dezactivat, avertizările oficiale pentru orașele din SUA nu se afișează (cutremurele și alertele din prognoza rp5 funcționează). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Precizia rp5, 30 zile: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | precipitații {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Precizia prognozei: colectez date, {n} din {m} zile | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Precizia prognozei | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Verifică prognoza cu stația meteo |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | O dată pe zi, prognoza pentru mâine și poimâine este salvată și comparată apoi cu ce a măsurat stația meteo rp5. Totul rămâne pe acest computer. Zilele în care computerul e oprit sunt omise; precipitațiile sunt verificate doar la orele de observație. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Compară cu modelele meteo (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Se afișează și probabilitatea precipitațiilor. La fiecare câteva ore, coordonatele orașului (rotunjite la ~1 km) și adresa IP sunt trimise către api.open-meteo.com. Cât timp e dezactivat, nu se trimite nimic. Date meteo: Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | pentru mâine | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | peste 2 zile | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | eroare ±{e}, abatere {b}, în {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | precipitații corect: {p} % din {n} zile | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Cel mai precis pentru mâine: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Referința: stația meteo rp5 (poate fi în afara orașului). Cifrele apar după {m} zile de date. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Alerte | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Oraș | settings: side menu item (short) | |
| `c_p_units` | Language and units | Limbă și unități | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Orașul nu a fost ales încă | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Alege orașul… | button: opens the settings | |
| `c_travel` | Travel: | Călătorii: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Alege orașul automat după adresa IP |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | La schimbarea rețelei (sau o dată la 6 ore) adresa IP este trimisă către free.freeipapi.com, care întoarce orașul; widgetul îl caută apoi pe rp5. Serviciul păstrează jurnale ale cererilor. Precizia este la nivel de oraș: prin internet mobil poate arăta orașul operatorului. Cât timp e activat, orașul nu poate fi ales manual. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | După IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | „{n}” (după IP) nu a fost găsit pe rp5, se arată orașul ales | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/s |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | mile/h |  | |
| `u_kn` | knots | noduri |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Mâine {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Mâine {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | fără precipitații | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | precipitații posibile | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Ploaie | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Ninsoare | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Precipitații | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Prognozele coincid, vă puteți baza pe ele | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} – incert: prognozele diferă | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Precipitații probabile: așa indică majoritatea prognozelor | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Precipitații posibile: prognozele diferă | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Temperatură: eroare de circa {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Precipitații: prognoză corectă în {n} din {m} zile | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Măsurătoarea stației la {t}: vizibilitate {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Prognoza rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Serviciul meteorologic național | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Afișează prognoza pentru mâine de la {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Raionul: {p}. Pagina se încarcă de două ori pe zi; orașul dvs. nu este transmis. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, orașul: {p}. Se încarcă de două ori pe zi; se transmite doar numărul acestui oraș. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Widgetul are nevoie de Python 3: instalați pachetul python3 și reporniți Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Actualizări | settings: side menu item (short) | |
| `c_ver` | Version: | Versiune: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Caută actualizări | settings: button | |
| `c_ver_ok` | You have the latest version | Aveți cea mai recentă versiune | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Verificarea nu a reușit, încercați mai târziu | settings: result of the check | |
| `c_ver_week` | Check once a week | Verifică o dată pe săptămână | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | O dată pe săptămână, numărul ultimei versiuni este citit de pe raw.githubusercontent.com, care vede adresa dvs. IP. Versiunea nouă este descărcată de pe GitHub și instalată numai când apăsați butonul. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Este disponibilă versiunea {v} | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | deschide pagina magazinului | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Actualizează | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Se instalează… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Versiunea {v} este instalată | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Repornește panoul | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Actualizarea nu a putut fi instalată | the installation failed | |
| `ver_show` | Open | Deschide | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Instalat dintr-un pachet de sistem și actualizat odată cu sistemul. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Să vă anunțăm despre versiunile noi? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | O dată pe săptămână, widgetul va verifica numărul versiunii pe GitHub, care va vedea adresa dvs. IP. Nimic nu se instalează fără acordul dvs. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Da | button: answer to the question | |
| `upd_no` | No | Nu | button: answer to the question | |
| `weather.clear` | Clear | Senin | weather description | |
| `weather.mainly_clear` | Mostly clear | Predominant senin | weather description | |
| `weather.partly` | Partly cloudy | Parțial noros | weather description | |
| `weather.overcast` | Overcast | Cer acoperit | weather description | |
| `weather.fog` | Fog | Ceață | weather description | |
| `weather.rime_fog` | Freezing fog | Ceață cu chiciură | weather description | |
| `weather.drizzle` | Drizzle | Burniță | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Burniță puternică | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Burniță înghețată | weather description | |
| `weather.rain_l` | Light rain | Ploaie slabă | weather description | |
| `weather.rain` | Rain | Ploaie | weather description | |
| `weather.rain_h` | Heavy rain | Ploaie puternică | weather description | |
| `weather.fz_rain` | Freezing rain | Ploaie înghețată | weather description | |
| `weather.snow_l` | Light snow | Ninsoare slabă | weather description | |
| `weather.snow` | Snow | Ninsoare | weather description | |
| `weather.snow_h` | Heavy snow | Ninsoare puternică | weather description | |
| `weather.grains` | Snow grains | Grăunțe de zăpadă | weather description | |
| `weather.shower_l` | Light showers | Averse slabe | weather description | |
| `weather.shower` | Showers | Averse | weather description | |
| `weather.shower_h` | Heavy showers | Averse puternice | weather description | |
| `weather.snowsh_l` | Light snow showers | Averse slabe de ninsoare | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Averse puternice de ninsoare | weather description | |
| `weather.thunder` | Thunderstorm | Oraj | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Oraj cu grindină | weather description | |
| `weather.mixed` | Rain and snow | Lapoviță | weather description | |
| `wind_dirs` | N | N | wind direction | |
| `wind_dirs` | NE | NE | wind direction | |
| `wind_dirs` | E | E | wind direction | |
| `wind_dirs` | SE | SE | wind direction | |
| `wind_dirs` | S | S | wind direction | |
| `wind_dirs` | SW | SV | wind direction | |
| `wind_dirs` | W | V | wind direction | |
| `wind_dirs` | NW | NV | wind direction | |
