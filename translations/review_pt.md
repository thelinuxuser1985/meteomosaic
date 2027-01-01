# Translation review: Portuguese (pt)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Geral | settings tab title | |
| `today` | Today | Hoje | forecast day name | |
| `tomorrow` | Tomorrow | Amanhã | forecast day name | |
| `feels` | feels like | sensação de | “feels like −5°” | |
| `wind` | Wind | Vento |  | |
| `gusts` | gusts | rajadas | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | calmo |  | |
| `dew` | Dew point | Ponto de orvalho |  | |
| `pressure` | Pressure | Pressão |  | |
| `humidity` | Humidity | Humidade |  | |
| `precip` | Precipitation | Precipitação |  | |
| `none` | none | nenhuma | no precipitation | |
| `pr_rate` | Intensity | Intensidade | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Probabilidade | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Total do dia | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Resto do dia | the same for today: only the hours left | |
| `pr_snow` | snow {v} | neve {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | in |  | |
| `u_mmh` | mm/h | mm/h | millimetres per hour | |
| `u_cmh` | cm/h | cm/h | centimetres of snow per hour | |
| `u_inh` | in/h | in/h | inches per hour | |
| `forecast` | 7-day forecast | Previsão a 7 dias | button: expands the 7-day forecast | |
| `collapse` | Collapse | Recolher | button: collapses the forecast | |
| `source` | Source: rp5 | Fonte: rp5 | link to the data source | |
| `updated` | Updated | Atualizado | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | agora mesmo | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | há {n} min | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | há {n} h | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | há {n} d | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | ontem às {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Definições do widget… |  | |
| `next_at` | Next attempt after {time}. | Próxima tentativa após as {time}. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | Sem ligação à internet. O widget será atualizado quando a ligação voltar. |  | |
| `err_timeout` | {site} did not answer in time. | {site} não respondeu a tempo. |  | |
| `err_connect` | Could not connect to {site}. | Não foi possível ligar a {site}. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | Não foi possível verificar o certificado de {site}: verifique a data e a hora do computador. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} pede para aguardar: demasiados pedidos. |  | |
| `err_denied` | {site} denied access ({code}). | {site} recusou o acesso ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} respondeu com um erro ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | Não foi possível ler a resposta de {site}: o site pode ter mudado e o widget pode precisar de uma atualização. |  | |
| `err_script` | Error in the widget itself: {e} | Erro no próprio widget: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Dados atualizados |  | |
| `refresh` | Refresh now | Atualizar agora | tooltip of the refresh button | |
| `updating` | Updating… | A atualizar… |  | |
| `nodata` | No data yet | Ainda sem dados |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | Clique em «Atualizar agora» ou aguarde um minuto |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Não foi possível atualizar, a mostrar dados guardados ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Cidade não alterada | error message | |
| `c_city` | City: | Cidade: | settings: dropdown label | |
| `c_checking` | Checking… | A verificar… |  | |
| `c_found` | Found | Encontrada |  | |
| `c_unsuitable` | Not suitable | Não serve |  | |
| `c_cant` | Could not check | Não foi possível verificar |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Escreva uma cidade ou um país e prima Enter. O nome é enviado a geocoding-api.open-meteo.com para encontrar o local; a meteorologia vem do rp5. Não encontrou? Abra a cidade no rp5 num navegador e cole o endereço neste mesmo campo. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Cidade ou país | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | A procurar no rp5… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | O rp5 não tem este local. Tente uma cidade maior próxima ou escolha o Open-Meteo como fonte. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | O rp5 não tem este local; foi usada a cidade principal da região: {p} (a {d} km) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Escolher por país… | button | |
| `b_country` | — country — | — país — |  | |
| `b_region` | — region / district — | — região / distrito — |  | |
| `b_loading` | Loading list… | A carregar a lista… |  | |
| `b_error` | Could not load the list | Não foi possível carregar a lista |  | |
| `c_custom` | Other (by link) | Outra (por ligação) | last item of the city list | |
| `c_language` | Language: | Idioma: |  | |
| `c_auto` | Auto (system) | Automático (sistema) | language/unit choice “follow the system” | |
| `c_units` | Units | Unidades |  | |
| `c_dim` | Desktop look: | Aparência na área de trabalho: |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Sempre escurecido |  | |
| `c_p_place` | Place and units | Local e unidades |  | |
| `c_p_look` | Appearance | Aparência |  | |
| `c_sec_window` | Widget window | Janela do widget |  | |
| `c_sec_desktop` | Desktop | Área de trabalho |  | |
| `c_p_alv` | Alerts and accuracy | Alertas e precisão |  | |
| `c_auto_short` | Auto | Auto |  | |
| `c_sec_panel` | Panel look | Aparência no painel |  | |
| `c_pshow` | Show: | Mostrar: |  | |
| `c_pshow_both` | Icon and temperature | Ícone e temperatura |  | |
| `c_pshow_temp` | Temperature only | Apenas temperatura |  | |
| `c_pshow_icon` | Icon only | Apenas ícone |  | |
| `c_font_manual` | Manual | Manual |  | |
| `c_font_choose` | Choose font… | Escolher letra… |  | |
| `c_wfont_sys` | System | Do sistema |  | |
| `c_wfont` | Font in the window: | Letra na janela: |  | |
| `c_pfont` | Font in the panel: | Letra no painel: |  | |
| `dry` | dry | seco |  | |
| `wet` | wet | precip. |  | |
| `c_dim_tr` | Dimmed transparency: | Transparência escurecida: |  | |
| `c_dim_sat` | Color fade: | Perda de cor: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | Escurecido até passar o cursor |  | |
| `c_hshow` | Show hourly forecast | Mostrar previsão por hora |  | |
| `c_hstep` | Hourly forecast step: | Passo da previsão por hora: |  | |
| `u_h` | h | h |  | |
| `c_temp` | Temperature: | Temperatura: |  | |
| `c_windu` | Wind speed: | Velocidade do vento: |  | |
| `c_pressu` | Pressure: | Pressão: |  | |
| `al_official` | Weather warning | Aviso meteorológico |  | |
| `al_wind` | Strong wind, up to {v} | Vento forte, até {v} |  | |
| `al_heat` | Extreme heat, up to {v} | Calor extremo, até {v} |  | |
| `al_frost` | Severe frost, down to {v} | Geada intensa, até {v} |  | |
| `al_up` | Sharp warming by {v} | Aquecimento brusco de {v} |  | |
| `al_down` | Sharp cooling by {v} | Arrefecimento brusco de {v} |  | |
| `al_rain` | Heavy rain expected | Chuva forte prevista |  | |
| `al_snow` | Heavy snow expected | Neve forte prevista |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Sismo M{m}, a {km} km |  | |
| `al_details` | Details | Detalhes |  | |
| `ev_wind` | Wind | Vento |  | |
| `ev_snow` | Snow / ice | Neve / gelo |  | |
| `ev_thunder` | Thunderstorms | Trovoada |  | |
| `ev_fog` | Fog | Nevoeiro |  | |
| `ev_heat` | Heat | Calor |  | |
| `ev_cold` | Cold | Frio |  | |
| `ev_coastal` | Coastal event | Agitação marítima |  | |
| `ev_fire` | Fire danger | Risco de incêndio |  | |
| `ev_avalanche` | Avalanches | Avalanches |  | |
| `ev_rain` | Rain | Chuva |  | |
| `ev_flood` | Flooding | Inundações |  | |
| `ev_rainflood` | Rain and flooding | Chuva e inundações |  | |
| `lvl1` | yellow | amarelo |  | |
| `lvl2` | orange | laranja |  | |
| `lvl3` | red | vermelho |  | |
| `al_from_to` | from {a} to {b} | de {a} a {b} |  | |
| `al_from` | from {a} | a partir de {a} |  | |
| `al_until` | until {b} | até {b} |  | |
| `al_nolang` | no text in English | sem texto em português |  | |
| `al_tomorrow` | tomorrow | amanhã |  | |
| `c_source` | Weather source | Fonte do tempo |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — estações meteorológicas e previsão rp5 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — modelos meteorológicos, mundo inteiro |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Com o Open-Meteo, as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.open-meteo.com cerca de uma vez por hora; numa pesquisa, o texto escrito é enviado para geocoding-api.open-meteo.com. Nada mais é enviado. Dados meteorológicos: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Local |  | |
| `c_om_ph` | City name | Nome da cidade |  | |
| `c_om_find` | Search | Pesquisar |  | |
| `c_om_pick` | Choose a place ({n} found) | Escolha um local ({n} encontrados) |  | |
| `c_om_none` | Nothing found | Nada encontrado |  | |
| `c_om_now` | Selected | Selecionado |  | |
| `src_om` | Source: Open-Meteo | Fonte: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Mostrar o tempo do Open-Meteo |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Pode mudar para o Open-Meteo: as coordenadas da cidade (arredondadas a ~1 km) serão enviadas para api.open-meteo.com. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | A verificação de precisão só funciona com a fonte rp5: o Open-Meteo não tem uma estação meteorológica para comparar. |  | |
| `al_src_fc` | rp5 forecast | previsão rp5 |  | |
| `c_alerts` | Alerts | Alertas | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Avisos meteorológicos oficiais |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Sismos nas proximidades (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | Mudanças bruscas segundo a previsão do rp5 |  | |
| `c_al_notify` | Desktop notifications for new alerts | Notificações no ambiente de trabalho para novos alertas |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | Os avisos oficiais dos EUA (NWS) não podem ser mostrados sem enviar as coordenadas da sua cidade (arredondadas a ~1 km) para api.weather.gov, um servidor do governo dos EUA. Nada é enviado sem a sua permissão. |  | |
| `al_us_allow` | Allow | Permitir |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | EUA: avisos oficiais do NWS pelas coordenadas da cidade |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Apenas para cidades dos EUA. O Serviço Meteorológico Nacional emite avisos para um ponto, por isso as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.weather.gov, nada mais. Se estiver desativado, os avisos oficiais para cidades dos EUA não são mostrados (sismos e avisos pela previsão do rp5 continuam a funcionar). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | Precisão do rp5, 30 dias: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | precipitação {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Precisão da previsão: a recolher dados, {n} de {m} dias | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Precisão da previsão | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Verificar a previsão com a estação meteorológica |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Uma vez por dia, a previsão para amanhã e depois de amanhã é guardada e depois comparada com o que a estação do rp5 mediu. Tudo fica neste computador. Os dias em que o computador está desligado são ignorados; a precipitação só é verificada nas horas de observação. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Comparar com modelos meteorológicos (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Mostra também a probabilidade de precipitação. A cada poucas horas, as coordenadas da cidade (arredondadas a ~1 km) e o seu endereço IP são enviados para api.open-meteo.com. Enquanto estiver desativado, nada é enviado. Dados meteorológicos: Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | para amanhã | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | a 2 dias | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | erro ±{e}, desvio {b}, dentro de {t}: {h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | precipitação certa: {p} % de {n} d | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | O mais preciso para amanhã: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Referência: a estação do rp5 (pode estar fora da cidade). Os números aparecem após {m} dias de dados. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Alertas | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Cidade | settings: side menu item (short) | |
| `c_p_units` | Language and units | Idioma e unidades | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Ainda não escolheu a cidade | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Escolher cidade… | button: opens the settings | |
| `c_travel` | Travel: | Viagens: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Escolher a cidade automaticamente pelo endereço IP |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Ao mudar de rede (ou a cada 6 horas), o seu endereço IP é enviado para free.freeipapi.com, que devolve a cidade; o widget procura-a depois no rp5. O serviço guarda registos dos pedidos. Precisão ao nível da cidade: pela internet móvel pode mostrar a cidade do operador. Enquanto estiver ativado, não é possível escolher uma cidade à mão. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | Por IP: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | «{n}» (por IP) não encontrada no rp5; mostra-se a cidade escolhida | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/s |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | mph |  | |
| `u_kn` | knots | nós |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Amanhã {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Amanhã {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | sem precipitação | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | precipitação possível | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Chuva | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Neve | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Precipitação | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | As previsões coincidem, pode confiar nelas | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p}: incerta, as previsões divergem | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Precipitação provável: a maioria das previsões aponta para isso | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Precipitação possível: as previsões divergem | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Temperatura: erro de cerca de {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Precipitação: previsão certa em {n} de {m} dias | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | Medição da estação às {t}: visibilidade {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | Previsão do rp5: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Serviço meteorológico nacional | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Mostrar a previsão para amanhã de {s} | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | Distrito: {p}. A página é carregada duas vezes por dia; a sua cidade não é enviada. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, cidade: {p}. Carregado duas vezes por dia; só é enviado o número desta cidade. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | O widget precisa do Python 3: instale o pacote python3 e reinicie o Plasma. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Atualizações | settings: side menu item (short) | |
| `c_ver` | Version: | Versão: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Procurar atualizações | settings: button | |
| `c_ver_ok` | You have the latest version | Tem a versão mais recente | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Não foi possível verificar, tente mais tarde | settings: result of the check | |
| `c_ver_week` | Check once a week | Verificar uma vez por semana | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Uma vez por semana, o número da versão mais recente é lido de raw.githubusercontent.com, que vê o seu endereço IP. A nova versão só é descarregada do GitHub e instalada quando carrega no botão. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Versão {v} disponível | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | abrir a página da loja | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Atualizar | button: download and install the new version (short) | |
| `ver_busy` | Installing… | A instalar… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Versão {v} instalada | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Reiniciar o painel | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Não foi possível instalar a atualização | the installation failed | |
| `ver_show` | Open | Abrir | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Instalado a partir de um pacote do sistema e atualizado com o sistema. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Avisar sobre novas versões? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Uma vez por semana, o widget verificará o número da versão no GitHub, que verá o seu endereço IP. Nada é instalado sem a sua autorização. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Sim | button: answer to the question | |
| `upd_no` | No | Não | button: answer to the question | |
| `weather.clear` | Clear | Céu limpo | weather description | |
| `weather.mainly_clear` | Mostly clear | Predominantemente limpo | weather description | |
| `weather.partly` | Partly cloudy | Parcialmente nublado | weather description | |
| `weather.overcast` | Overcast | Encoberto | weather description | |
| `weather.fog` | Fog | Nevoeiro | weather description | |
| `weather.rime_fog` | Freezing fog | Nevoeiro gelado | weather description | |
| `weather.drizzle` | Drizzle | Chuvisco | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Chuvisco forte | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Chuvisco gelado | weather description | |
| `weather.rain_l` | Light rain | Chuva fraca | weather description | |
| `weather.rain` | Rain | Chuva | weather description | |
| `weather.rain_h` | Heavy rain | Chuva forte | weather description | |
| `weather.fz_rain` | Freezing rain | Chuva gelada | weather description | |
| `weather.snow_l` | Light snow | Neve fraca | weather description | |
| `weather.snow` | Snow | Neve | weather description | |
| `weather.snow_h` | Heavy snow | Neve forte | weather description | |
| `weather.grains` | Snow grains | Grãos de neve | weather description | |
| `weather.shower_l` | Light showers | Aguaceiros fracos | weather description | |
| `weather.shower` | Showers | Aguaceiros | weather description | |
| `weather.shower_h` | Heavy showers | Aguaceiros fortes | weather description | |
| `weather.snowsh_l` | Light snow showers | Aguaceiros de neve fracos | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Aguaceiros de neve fortes | weather description | |
| `weather.thunder` | Thunderstorm | Trovoada | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Trovoada com granizo | weather description | |
| `weather.mixed` | Rain and snow | Chuva e neve | weather description | |
| `wind_dirs` | N | N | wind direction | |
| `wind_dirs` | NE | N-E | wind direction | |
| `wind_dirs` | E | E | wind direction | |
| `wind_dirs` | SE | S-E | wind direction | |
| `wind_dirs` | S | S | wind direction | |
| `wind_dirs` | SW | S-O | wind direction | |
| `wind_dirs` | W | O | wind direction | |
| `wind_dirs` | NW | N-O | wind direction | |
