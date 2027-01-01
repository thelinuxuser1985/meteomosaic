# Translation review: French (fr)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Général | settings tab title | |
| `today` | Today | Aujourd’hui | forecast day name | |
| `tomorrow` | Tomorrow | Demain | forecast day name | |
| `feels` | feels like | ressenti | “feels like −5°” | |
| `wind` | Wind | Vent |  | |
| `gusts` | gusts | rafales | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | calme |  | |
| `dew` | Dew point | Point de rosée |  | |
| `pressure` | Pressure | Pression |  | |
| `humidity` | Humidity | Humidité |  | |
| `precip` | Precipitation | Précipitations |  | |
| `none` | none | aucune | no precipitation | |
| `pr_rate` | Intensity | Intensité | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Probabilité | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Total du jour | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | D’ici la fin du jour | the same for today: only the hours left | |
| `pr_snow` | snow {v} | neige {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | po |  | |
| `u_mmh` | mm/h | mm/h | millimetres per hour | |
| `u_cmh` | cm/h | cm/h | centimetres of snow per hour | |
| `u_inh` | in/h | po/h | inches per hour | |
| `forecast` | 7-day forecast | Prévisions sur 7 jours | button: expands the 7-day forecast | |
| `collapse` | Collapse | Réduire | button: collapses the forecast | |
| `source` | Source: rp5 | Source : rp5 | link to the data source | |
| `updated` | Updated | Mis à jour | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | à l’instant | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | il y a {n} min | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | il y a {n} h | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | il y a {n} j | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | hier à {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Réglages du widget… |  | |
| `next_at` | Next attempt after {time}. | Prochain essai après {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Pas de connexion Internet. Le widget s’actualisera dès son retour. |  | |
| `err_timeout` | {site} did not answer in time. | {site} n’a pas répondu à temps. |  | |
| `err_connect` | Could not connect to {site}. | Connexion à {site} impossible. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Impossible de vérifier le certificat de {site} : vérifiez la date et l’heure de l’ordinateur. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} demande de patienter : trop de requêtes. |  | |
| `err_denied` | {site} denied access ({code}). | {site} a refusé l’accès ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} a répondu par une erreur ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Impossible de lire la réponse de {site} : le site a peut-être changé et le widget doit être mis à jour. |  | |
| `err_script` | Error in the widget itself: {e} | Erreur dans le widget lui-même : {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Données à jour |  | |
| `refresh` | Refresh now | Actualiser maintenant | tooltip of the refresh button | |
| `updating` | Updating… | Actualisation… |  | |
| `nodata` | No data yet | Pas encore de données |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Cliquez sur « Actualiser maintenant » ou patientez une minute |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Actualisation impossible, données enregistrées affichées ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Ville non modifiée | error message | |
| `c_city` | City: | Ville : | settings: dropdown label | |
| `c_checking` | Checking… | Vérification… |  | |
| `c_found` | Found | Trouvée |  | |
| `c_unsuitable` | Not suitable | Non valide |  | |
| `c_cant` | Could not check | Vérification impossible |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Saisissez une ville ou un pays et appuyez sur Entrée. Le nom est envoyé à geocoding-api.open-meteo.com pour trouver le lieu ; la météo vient de rp5. Introuvable ? Ouvrez la ville sur rp5 dans un navigateur et collez son adresse dans ce même champ. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Ville ou pays | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | Recherche sur rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | Ce lieu n’existe pas sur rp5. Essayez une plus grande ville proche ou choisissez la source Open-Meteo. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | Ce lieu n’existe pas sur rp5, la ville principale de la région a été prise : {p} (à {d} km) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Choisir par pays… | button | |
| `b_country` | — country — | — pays — |  | |
| `b_region` | — region / district — | — région / district — |  | |
| `b_loading` | Loading list… | Chargement de la liste… |  | |
| `b_error` | Could not load the list | Impossible de charger la liste |  | |
| `c_custom` | Other (by link) | Autre (par lien) | last item of the city list | |
| `c_language` | Language: | Langue : |  | |
| `c_auto` | Auto (system) | Automatique (système) | language/unit choice “follow the system” | |
| `c_units` | Units | Unités |  | |
| `c_dim` | Desktop look: | Aspect sur le bureau : |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Toujours atténué |  | |
| `c_p_place` | Place and units | Lieu et unités |  | |
| `c_p_look` | Appearance | Apparence |  | |
| `c_sec_window` | Widget window | Fenêtre du widget |  | |
| `c_sec_desktop` | Desktop | Bureau |  | |
| `c_p_alv` | Alerts and accuracy | Alertes et précision |  | |
| `c_auto_short` | Auto | Auto |  | |
| `c_sec_panel` | Panel look | Apparence dans le tableau de bord |  | |
| `c_pshow` | Show: | Afficher : |  | |
| `c_pshow_both` | Icon and temperature | Icône et température |  | |
| `c_pshow_temp` | Temperature only | Température seule |  | |
| `c_pshow_icon` | Icon only | Icône seule |  | |
| `c_font_manual` | Manual | Manuelle |  | |
| `c_font_choose` | Choose font… | Choisir la police… |  | |
| `c_wfont_sys` | System | Système |  | |
| `c_wfont` | Font in the window: | Police de la fenêtre : |  | |
| `c_pfont` | Font in the panel: | Police du tableau de bord : |  | |
| `dry` | dry | sec |  | |
| `wet` | wet | précip. |  | |
| `c_dim_tr` | Dimmed transparency: | Transparence atténuée : |  | |
| `c_dim_sat` | Color fade: | Désaturation : |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Atténué tant que le pointeur n'est pas dessus |  | |
| `c_hshow` | Show hourly forecast | Afficher les prévisions horaires |  | |
| `c_hstep` | Hourly forecast step: | Pas des prévisions horaires : |  | |
| `u_h` | h | h |  | |
| `c_temp` | Temperature: | Température : |  | |
| `c_windu` | Wind speed: | Vitesse du vent : |  | |
| `c_pressu` | Pressure: | Pression : |  | |
| `al_official` | Weather warning | Alerte météo |  | |
| `al_wind` | Strong wind, up to {v} | Vent fort, jusqu’à {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Chaleur extrême, jusqu’à {v} |  | |
| `al_frost` | Severe frost, down to {v} | Gel intense, jusqu’à {v} |  | |
| `al_up` | Sharp warming by {v} | Réchauffement brusque de {v} |  | |
| `al_down` | Sharp cooling by {v} | Refroidissement brusque de {v} |  | |
| `al_rain` | Heavy rain expected | Fortes pluies attendues |  | |
| `al_snow` | Heavy snow expected | Fortes chutes de neige attendues |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Séisme M{m}, à {km} km |  | |
| `al_details` | Details | Détails |  | |
| `ev_wind` | Wind | Vent |  | |
| `ev_snow` | Snow / ice | Neige / verglas |  | |
| `ev_thunder` | Thunderstorms | Orages |  | |
| `ev_fog` | Fog | Brouillard |  | |
| `ev_heat` | Heat | Canicule |  | |
| `ev_cold` | Cold | Grand froid |  | |
| `ev_coastal` | Coastal event | Vagues-submersion |  | |
| `ev_fire` | Fire danger | Risque d’incendie |  | |
| `ev_avalanche` | Avalanches | Avalanches |  | |
| `ev_rain` | Rain | Pluie |  | |
| `ev_flood` | Flooding | Inondations |  | |
| `ev_rainflood` | Rain and flooding | Pluie-inondation |  | |
| `lvl1` | yellow | jaune |  | |
| `lvl2` | orange | orange |  | |
| `lvl3` | red | rouge |  | |
| `al_from_to` | from {a} to {b} | de {a} à {b} |  | |
| `al_from` | from {a} | à partir de {a} |  | |
| `al_until` | until {b} | jusqu’à {b} |  | |
| `al_nolang` | no text in English | pas de texte en français |  | |
| `al_tomorrow` | tomorrow | demain |  | |
| `c_source` | Weather source | Source météo |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — stations météo et prévisions rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — modèles météo, monde entier |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Avec Open-Meteo, les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont envoyées à api.open-meteo.com environ une fois par heure ; lors d’une recherche, le texte saisi est envoyé à geocoding-api.open-meteo.com. Rien d’autre n’est envoyé. Données météo : Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Lieu |  | |
| `c_om_ph` | City name | Nom de la ville |  | |
| `c_om_find` | Search | Rechercher |  | |
| `c_om_pick` | Choose a place ({n} found) | Choisissez un lieu ({n} trouvés) |  | |
| `c_om_none` | Nothing found | Aucun résultat |  | |
| `c_om_now` | Selected | Sélectionné |  | |
| `src_om` | Source: Open-Meteo | Source : Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Afficher la météo Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Vous pouvez passer à Open-Meteo : les coordonnées de la ville (arrondies à ~1 km) seront envoyées à api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | La vérification de la précision ne fonctionne qu’avec la source rp5 : Open-Meteo n’a pas de station météo pour comparer. |  | |
| `al_src_fc` | rp5 forecast | prévisions rp5 |  | |
| `c_alerts` | Alerts | Alertes | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Alertes météo officielles |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Séismes à proximité (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Changements brusques selon les prévisions rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Notifications de bureau pour les nouvelles alertes |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Les alertes officielles américaines (NWS) ne peuvent être affichées sans envoyer les coordonnées de votre ville (arrondies à ~1 km) à api.weather.gov, un serveur du gouvernement américain. Rien n’est envoyé sans votre accord. |  | |
| `al_us_allow` | Allow | Autoriser |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | États-Unis : alertes officielles NWS selon les coordonnées de la ville |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Uniquement pour les villes des États-Unis. Le Service météorologique national émet des alertes pour un point : les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont donc envoyées à api.weather.gov, rien d’autre. Si l’option est désactivée, aucune alerte officielle n’est affichée pour les villes américaines (les séismes et les alertes issues des prévisions rp5 fonctionnent). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Précision de rp5, 30 jours : ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | précipitations {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Précision des prévisions : collecte des données, {n} sur {m} jours | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Précision des prévisions | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Vérifier la prévision avec la station météo |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Une fois par jour, la prévision pour demain et après-demain est enregistrée puis comparée aux mesures de la station météo rp5. Tout reste sur cet ordinateur. Les jours où l’ordinateur est éteint sont ignorés ; les précipitations ne sont vérifiées qu’aux heures d’observation. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Comparer avec les modèles météo (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Affiche aussi la probabilité de précipitations. Toutes les quelques heures, les coordonnées de la ville (arrondies à ~1 km) et votre adresse IP sont envoyées à api.open-meteo.com. Tant que l’option est désactivée, rien n’est envoyé. Données météo : Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | pour demain | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | à 2 jours | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | erreur ±{e}, biais {b}, à {t} près : {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | précipitations justes : {p} % sur {n} j | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Le plus précis pour demain : {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Référence : la station météo rp5 (elle peut être hors de la ville). Les chiffres apparaissent après {m} jours de données. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Alertes | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Ville | settings: side menu item (short) | |
| `c_p_units` | Language and units | Langue et unités | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Aucune ville choisie | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Choisir la ville… | button: opens the settings | |
| `c_travel` | Travel: | Voyages : | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Choisir la ville automatiquement d’après l’adresse IP |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Au changement de réseau (ou toutes les 6 heures), votre adresse IP est envoyée à free.freeipapi.com, qui renvoie la ville ; le widget la cherche ensuite sur rp5. Le service conserve des journaux de requêtes. Précision au niveau de la ville : via l’internet mobile, la ville de l’opérateur peut s’afficher. Tant que l’option est active, une ville ne peut pas être choisie à la main. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | Par IP : {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | « {n} » (par IP) introuvable sur rp5, la ville choisie est affichée | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/s |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | mph |  | |
| `u_kn` | knots | nœuds |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Demain {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Demain {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | sans précipitations | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | précipitations possibles | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Pluie | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Neige | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Précipitations | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Les prévisions concordent, vous pouvez vous y fier | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} : incertain, les prévisions divergent | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Précipitations probables : la plupart des prévisions en annoncent | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Précipitations possibles : les prévisions divergent | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Température : erreur d’environ {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Précipitations : prévision juste {n} jours sur {m} | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Mesure de la station à {t} : visibilité {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Prévision rp5 : {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Service météorologique national | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Afficher la prévision pour demain de {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | District : {p}. La page est chargée deux fois par jour ; votre ville n’est pas transmise. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, ville : {p}. Chargé deux fois par jour ; seul le numéro de cette ville est transmis. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Le widget a besoin de Python 3 : installez le paquet python3 et redémarrez Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Mises à jour | settings: side menu item (short) | |
| `c_ver` | Version: | Version : | settings: label before the version number | |
| `c_ver_check` | Check for updates | Rechercher des mises à jour | settings: button | |
| `c_ver_ok` | You have the latest version | Vous avez la dernière version | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Vérification impossible, réessayez plus tard | settings: result of the check | |
| `c_ver_week` | Check once a week | Vérifier une fois par semaine | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Une fois par semaine, le numéro de la dernière version est lu sur raw.githubusercontent.com, qui voit votre adresse IP. La nouvelle version n’est téléchargée depuis GitHub et installée que lorsque vous appuyez sur le bouton. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Version {v} disponible | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | ouvrir la page du magasin | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Mettre à jour | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Installation… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Version {v} installée | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Redémarrer le panneau | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Impossible d’installer la mise à jour | the installation failed | |
| `ver_show` | Open | Ouvrir | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Installé depuis un paquet système et mis à jour avec le système. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Signaler les nouvelles versions ? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Une fois par semaine, le widget vérifiera le numéro de version sur GitHub, qui verra votre adresse IP. Rien n’est installé sans votre accord. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Oui | button: answer to the question | |
| `upd_no` | No | Non | button: answer to the question | |
| `weather.clear` | Clear | Ciel dégagé | weather description | |
| `weather.mainly_clear` | Mostly clear | Plutôt dégagé | weather description | |
| `weather.partly` | Partly cloudy | Partiellement nuageux | weather description | |
| `weather.overcast` | Overcast | Couvert | weather description | |
| `weather.fog` | Fog | Brouillard | weather description | |
| `weather.rime_fog` | Freezing fog | Brouillard givrant | weather description | |
| `weather.drizzle` | Drizzle | Bruine | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Forte bruine | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Bruine verglaçante | weather description | |
| `weather.rain_l` | Light rain | Pluie faible | weather description | |
| `weather.rain` | Rain | Pluie | weather description | |
| `weather.rain_h` | Heavy rain | Forte pluie | weather description | |
| `weather.fz_rain` | Freezing rain | Pluie verglaçante | weather description | |
| `weather.snow_l` | Light snow | Neige faible | weather description | |
| `weather.snow` | Snow | Neige | weather description | |
| `weather.snow_h` | Heavy snow | Forte neige | weather description | |
| `weather.grains` | Snow grains | Neige en grains | weather description | |
| `weather.shower_l` | Light showers | Averses faibles | weather description | |
| `weather.shower` | Showers | Averses | weather description | |
| `weather.shower_h` | Heavy showers | Fortes averses | weather description | |
| `weather.snowsh_l` | Light snow showers | Averses de neige faibles | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Fortes averses de neige | weather description | |
| `weather.thunder` | Thunderstorm | Orage | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Orage avec grêle | weather description | |
| `weather.mixed` | Rain and snow | Pluie et neige mêlées | weather description | |
| `wind_dirs` | N | N | wind direction | |
| `wind_dirs` | NE | N-E | wind direction | |
| `wind_dirs` | E | E | wind direction | |
| `wind_dirs` | SE | S-E | wind direction | |
| `wind_dirs` | S | S | wind direction | |
| `wind_dirs` | SW | S-O | wind direction | |
| `wind_dirs` | W | O | wind direction | |
| `wind_dirs` | NW | N-O | wind direction | |
