# Translation review: Spanish (es)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | General | settings tab title | |
| `today` | Today | Hoy | forecast day name | |
| `tomorrow` | Tomorrow | Mañana | forecast day name | |
| `feels` | feels like | sensación térmica | “feels like −5°” | |
| `wind` | Wind | Viento |  | |
| `gusts` | gusts | ráfagas | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | calma |  | |
| `dew` | Dew point | Punto de rocío |  | |
| `pressure` | Pressure | Presión |  | |
| `humidity` | Humidity | Humedad |  | |
| `precip` | Precipitation | Precipitación |  | |
| `none` | none | ninguna | no precipitation | |
| `pr_rate` | Intensity | Intensidad | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Probabilidad | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Total del día | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Resto del día | the same for today: only the hours left | |
| `pr_snow` | snow {v} | nieve {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | in |  | |
| `u_mmh` | mm/h | mm/h | millimetres per hour | |
| `u_cmh` | cm/h | cm/h | centimetres of snow per hour | |
| `u_inh` | in/h | in/h | inches per hour | |
| `forecast` | 7-day forecast | Pronóstico a 7 días | button: expands the 7-day forecast | |
| `collapse` | Collapse | Contraer | button: collapses the forecast | |
| `source` | Source: rp5 | Fuente: rp5 | link to the data source | |
| `updated` | Updated | Actualizado | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | ahora mismo | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | hace {n} min | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | hace {n} h | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | hace {n} d | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | ayer a las {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Ajustes del widget… |  | |
| `next_at` | Next attempt after {time}. | Próximo intento después de las {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Sin conexión a internet. El widget se actualizará cuando vuelva. |  | |
| `err_timeout` | {site} did not answer in time. | {site} no respondió a tiempo. |  | |
| `err_connect` | Could not connect to {site}. | No se pudo conectar con {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | No se pudo verificar el certificado de {site}: compruebe la fecha y la hora del equipo. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} pide esperar: demasiadas solicitudes. |  | |
| `err_denied` | {site} denied access ({code}). | {site} denegó el acceso ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} respondió con un error ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | No se pudo leer la respuesta de {site}: puede que el sitio haya cambiado y el widget necesite una actualización. |  | |
| `err_script` | Error in the widget itself: {e} | Error en el propio widget: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Datos actualizados |  | |
| `refresh` | Refresh now | Actualizar ahora | tooltip of the refresh button | |
| `updating` | Updating… | Actualizando… |  | |
| `nodata` | No data yet | Aún no hay datos |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Pulse «Actualizar ahora» o espere un minuto |  | |
| `stale` | Could not refresh, showing saved data ({time}) | No se pudo actualizar, se muestran datos guardados ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Ciudad no cambiada | error message | |
| `c_city` | City: | Ciudad: | settings: dropdown label | |
| `c_checking` | Checking… | Comprobando… |  | |
| `c_found` | Found | Encontrada |  | |
| `c_unsuitable` | Not suitable | No válido |  | |
| `c_cant` | Could not check | No se pudo comprobar |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Escriba una ciudad o un país y pulse Intro. El nombre se envía a geocoding-api.open-meteo.com para encontrar el lugar; el tiempo procede de rp5. ¿No aparece? Abra la ciudad en rp5 en un navegador y pegue su dirección en este mismo campo. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Ciudad o país | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Buscando en rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | rp5 no tiene ese lugar. Pruebe con una ciudad más grande cercana o elija Open-Meteo como fuente. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | rp5 no tiene ese lugar; se ha tomado la ciudad principal de la región: {p} (a {d} km) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Elegir por país… | button | |
| `b_country` | — country — | — país — |  | |
| `b_region` | — region / district — | — región / distrito — |  | |
| `b_loading` | Loading list… | Cargando la lista… |  | |
| `b_error` | Could not load the list | No se pudo cargar la lista |  | |
| `c_custom` | Other (by link) | Otra (por enlace) | last item of the city list | |
| `c_language` | Language: | Idioma: |  | |
| `c_auto` | Auto (system) | Automático (sistema) | language/unit choice “follow the system” | |
| `c_units` | Units | Unidades |  | |
| `c_dim` | Desktop look: | Aspecto en el escritorio: |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Siempre atenuado |  | |
| `c_p_place` | Place and units | Lugar y unidades |  | |
| `c_p_look` | Appearance | Apariencia |  | |
| `c_sec_window` | Widget window | Ventana del widget |  | |
| `c_sec_desktop` | Desktop | Escritorio |  | |
| `c_p_alv` | Alerts and accuracy | Alertas y precisión |  | |
| `c_auto_short` | Auto | Auto |  | |
| `c_sec_panel` | Panel look | Aspecto en el panel |  | |
| `c_pshow` | Show: | Mostrar: |  | |
| `c_pshow_both` | Icon and temperature | Icono y temperatura |  | |
| `c_pshow_temp` | Temperature only | Solo temperatura |  | |
| `c_pshow_icon` | Icon only | Solo icono |  | |
| `c_font_manual` | Manual | Manual |  | |
| `c_font_choose` | Choose font… | Elegir letra… |  | |
| `c_wfont_sys` | System | Del sistema |  | |
| `c_wfont` | Font in the window: | Letra en la ventana: |  | |
| `c_pfont` | Font in the panel: | Letra en el panel: |  | |
| `dry` | dry | seco |  | |
| `wet` | wet | precip. |  | |
| `c_dim_tr` | Dimmed transparency: | Transparencia atenuada: |  | |
| `c_dim_sat` | Color fade: | Pérdida de color: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Atenuado hasta pasar el cursor |  | |
| `c_hshow` | Show hourly forecast | Mostrar pronóstico por horas |  | |
| `c_hstep` | Hourly forecast step: | Paso del pronóstico por horas: |  | |
| `u_h` | h | h |  | |
| `c_temp` | Temperature: | Temperatura: |  | |
| `c_windu` | Wind speed: | Velocidad del viento: |  | |
| `c_pressu` | Pressure: | Presión: |  | |
| `al_official` | Weather warning | Aviso meteorológico |  | |
| `al_wind` | Strong wind, up to {v} | Viento fuerte, hasta {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Calor extremo, hasta {v} |  | |
| `al_frost` | Severe frost, down to {v} | Helada intensa, hasta {v} |  | |
| `al_up` | Sharp warming by {v} | Calentamiento brusco de {v} |  | |
| `al_down` | Sharp cooling by {v} | Enfriamiento brusco de {v} |  | |
| `al_rain` | Heavy rain expected | Se espera lluvia intensa |  | |
| `al_snow` | Heavy snow expected | Se espera nevada intensa |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Terremoto M{m}, a {km} km |  | |
| `al_details` | Details | Detalles |  | |
| `ev_wind` | Wind | Viento |  | |
| `ev_snow` | Snow / ice | Nieve / hielo |  | |
| `ev_thunder` | Thunderstorms | Tormentas |  | |
| `ev_fog` | Fog | Niebla |  | |
| `ev_heat` | Heat | Calor |  | |
| `ev_cold` | Cold | Frío |  | |
| `ev_coastal` | Coastal event | Fenómenos costeros |  | |
| `ev_fire` | Fire danger | Riesgo de incendio |  | |
| `ev_avalanche` | Avalanches | Aludes |  | |
| `ev_rain` | Rain | Lluvia |  | |
| `ev_flood` | Flooding | Inundaciones |  | |
| `ev_rainflood` | Rain and flooding | Lluvia e inundaciones |  | |
| `lvl1` | yellow | amarillo |  | |
| `lvl2` | orange | naranja |  | |
| `lvl3` | red | rojo |  | |
| `al_from_to` | from {a} to {b} | de {a} a {b} |  | |
| `al_from` | from {a} | desde {a} |  | |
| `al_until` | until {b} | hasta {b} |  | |
| `al_nolang` | no text in English | sin texto en español |  | |
| `al_tomorrow` | tomorrow | mañana |  | |
| `c_source` | Weather source | Fuente del tiempo |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — estaciones meteorológicas y pronóstico de rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — modelos meteorológicos, todo el mundo |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Con Open-Meteo, las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP se envían a api.open-meteo.com aproximadamente una vez por hora; al buscar, el texto escrito se envía a geocoding-api.open-meteo.com. No se envía nada más. Datos meteorológicos: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Lugar |  | |
| `c_om_ph` | City name | Nombre de la ciudad |  | |
| `c_om_find` | Search | Buscar |  | |
| `c_om_pick` | Choose a place ({n} found) | Elija un lugar ({n} encontrados) |  | |
| `c_om_none` | Nothing found | No se encontró nada |  | |
| `c_om_now` | Selected | Seleccionado |  | |
| `src_om` | Source: Open-Meteo | Fuente: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Mostrar el tiempo de Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Puede cambiar a Open-Meteo: las coordenadas de la ciudad (redondeadas a ~1 km) se enviarán a api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | La comprobación de precisión solo funciona con la fuente rp5: Open-Meteo no tiene una estación meteorológica para comparar. |  | |
| `al_src_fc` | rp5 forecast | pronóstico rp5 |  | |
| `c_alerts` | Alerts | Alertas | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Avisos meteorológicos oficiales |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Terremotos cercanos (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Cambios bruscos según el pronóstico de rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Notificaciones de escritorio para alertas nuevas |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Los avisos oficiales de EE. UU. (NWS) no pueden mostrarse sin enviar las coordenadas de su ciudad (redondeadas a ~1 km) a api.weather.gov, un servidor del gobierno de EE. UU. No se envía nada sin su permiso. |  | |
| `al_us_allow` | Allow | Permitir |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | EE. UU.: avisos oficiales de NWS por coordenadas de la ciudad |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Solo para ciudades de EE. UU. El Servicio Meteorológico Nacional emite avisos para un punto, por lo que se envían a api.weather.gov las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP, nada más. Si está desactivado, no se muestran avisos oficiales para ciudades de EE. UU. (los terremotos y los avisos por el pronóstico de rp5 siguen funcionando). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Precisión de rp5, 30 días: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | precipitación {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Precisión del pronóstico: recogiendo datos, {n} de {m} días | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Precisión del pronóstico | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Comprobar el pronóstico con la estación meteorológica |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Una vez al día se guarda el pronóstico para mañana y pasado mañana y después se compara con lo que midió la estación de rp5. Todo queda en este ordenador. Los días con el ordenador apagado se omiten; la precipitación solo se comprueba en las horas de observación. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Comparar con modelos meteorológicos (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | También muestra la probabilidad de precipitación. Cada pocas horas se envían a api.open-meteo.com las coordenadas de la ciudad (redondeadas a ~1 km) y su dirección IP. Mientras esté desactivado, no se envía nada. Datos meteorológicos de Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | para mañana | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | a 2 días | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | error ±{e}, sesgo {b}, dentro de {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | precipitación acertada: {p} % de {n} d | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | El más preciso para mañana: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Referencia: la estación de rp5 (puede estar fuera de la ciudad). Las cifras aparecen tras {m} días de datos. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Alertas | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Ciudad | settings: side menu item (short) | |
| `c_p_units` | Language and units | Idioma y unidades | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Aún no ha elegido ciudad | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Elegir ciudad… | button: opens the settings | |
| `c_travel` | Travel: | Viajes: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Elegir la ciudad automáticamente por la dirección IP |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Al cambiar de red (o cada 6 horas) su dirección IP se envía a free.freeipapi.com, que devuelve la ciudad; el widget la busca en rp5. El servicio guarda registros de las solicitudes. Precisión a nivel de ciudad: con internet móvil puede mostrar la ciudad del operador. Mientras esté activado, no se puede elegir una ciudad a mano. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | Por IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | «{n}» (por IP) no encontrada en rp5; se muestra la ciudad elegida | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/s |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | mph |  | |
| `u_kn` | knots | nudos |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Mañana {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Mañana {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | sin precipitaciones | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | posibles precipitaciones | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Lluvia | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Nieve | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Precipitación | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Los pronósticos coinciden, puede confiar en ellos | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p}: dudosa, los pronósticos difieren | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Precipitación probable: la espera la mayoría de los pronósticos | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Precipitación posible: los pronósticos difieren | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Temperatura: error de unos {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Precipitación: acierto en {n} de {m} días | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Medición de la estación a las {t}: visibilidad {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Pronóstico de rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Servicio meteorológico nacional | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Mostrar el pronóstico para mañana de {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Distrito: {p}. La página se carga dos veces al día; su ciudad no se envía. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, ciudad: {p}. Se carga dos veces al día; solo se envía el número de esta ciudad. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | El widget necesita Python 3: instale el paquete python3 y reinicie Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Actualizaciones | settings: side menu item (short) | |
| `c_ver` | Version: | Versión: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Buscar actualizaciones | settings: button | |
| `c_ver_ok` | You have the latest version | Tiene la última versión | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | No se pudo comprobar, inténtelo más tarde | settings: result of the check | |
| `c_ver_week` | Check once a week | Comprobar una vez por semana | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Una vez por semana se lee el número de la última versión de raw.githubusercontent.com, que ve su dirección IP. La nueva versión se descarga de GitHub y se instala solo cuando pulsa el botón. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Versión {v} disponible | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | abrir la página de la tienda | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Actualizar | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Instalando… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Versión {v} instalada | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Reiniciar el panel | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | No se pudo instalar la actualización | the installation failed | |
| `ver_show` | Open | Abrir | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Instalado desde un paquete del sistema y se actualiza junto con él. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | ¿Avisar de nuevas versiones? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Una vez por semana el widget comprobará el número de versión en GitHub, que verá su dirección IP. No se instala nada sin su permiso. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Sí | button: answer to the question | |
| `upd_no` | No | No | button: answer to the question | |
| `weather.clear` | Clear | Despejado | weather description | |
| `weather.mainly_clear` | Mostly clear | Mayormente despejado | weather description | |
| `weather.partly` | Partly cloudy | Parcialmente nublado | weather description | |
| `weather.overcast` | Overcast | Cubierto | weather description | |
| `weather.fog` | Fog | Niebla | weather description | |
| `weather.rime_fog` | Freezing fog | Niebla helada | weather description | |
| `weather.drizzle` | Drizzle | Llovizna | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Llovizna intensa | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Llovizna helada | weather description | |
| `weather.rain_l` | Light rain | Lluvia ligera | weather description | |
| `weather.rain` | Rain | Lluvia | weather description | |
| `weather.rain_h` | Heavy rain | Lluvia intensa | weather description | |
| `weather.fz_rain` | Freezing rain | Lluvia helada | weather description | |
| `weather.snow_l` | Light snow | Nevada ligera | weather description | |
| `weather.snow` | Snow | Nieve | weather description | |
| `weather.snow_h` | Heavy snow | Nevada intensa | weather description | |
| `weather.grains` | Snow grains | Cinarra | weather description | |
| `weather.shower_l` | Light showers | Chubascos ligeros | weather description | |
| `weather.shower` | Showers | Chubascos | weather description | |
| `weather.shower_h` | Heavy showers | Chubascos intensos | weather description | |
| `weather.snowsh_l` | Light snow showers | Chubascos de nieve ligeros | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Chubascos de nieve intensos | weather description | |
| `weather.thunder` | Thunderstorm | Tormenta | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Tormenta con granizo | weather description | |
| `weather.mixed` | Rain and snow | Aguanieve | weather description | |
| `wind_dirs` | N | N | wind direction | |
| `wind_dirs` | NE | N-E | wind direction | |
| `wind_dirs` | E | E | wind direction | |
| `wind_dirs` | SE | S-E | wind direction | |
| `wind_dirs` | S | S | wind direction | |
| `wind_dirs` | SW | S-O | wind direction | |
| `wind_dirs` | W | O | wind direction | |
| `wind_dirs` | NW | N-O | wind direction | |
