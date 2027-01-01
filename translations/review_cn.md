# Translation review: Chinese (Simplified) (cn)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | 常规 | settings tab title | |
| `today` | Today | 今天 | forecast day name | |
| `tomorrow` | Tomorrow | 明天 | forecast day name | |
| `feels` | feels like | 体感 | “feels like −5°” | |
| `wind` | Wind | 风 |  | |
| `gusts` | gusts | 阵风 | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | 静风 |  | |
| `dew` | Dew point | 露点 |  | |
| `pressure` | Pressure | 气压 |  | |
| `humidity` | Humidity | 湿度 |  | |
| `precip` | Precipitation | 降水 |  | |
| `none` | none | 无 | no precipitation | |
| `pr_rate` | Intensity | 强度 | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | 概率 | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | 全天总量 | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | 今天剩余时间 | the same for today: only the hours left | |
| `pr_snow` | snow {v} | 雪 {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | 毫米 |  | |
| `u_cm` | cm | 厘米 |  | |
| `u_in` | in | 英寸 |  | |
| `u_mmh` | mm/h | 毫米/时 | millimetres per hour | |
| `u_cmh` | cm/h | 厘米/时 | centimetres of snow per hour | |
| `u_inh` | in/h | 英寸/时 | inches per hour | |
| `forecast` | 7-day forecast | 7 天预报 | button: expands the 7-day forecast | |
| `collapse` | Collapse | 收起 | button: collapses the forecast | |
| `source` | Source: rp5 | 来源：rp5 | link to the data source | |
| `updated` | Updated | 更新于 | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | 刚刚 | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | {n} 分钟前 | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | {n} 小时前 | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | {n} 天前 | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | 昨天 {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | 小部件设置… |  | |
| `next_at` | Next attempt after {time}. | 将在 {time} 后重试。 | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | 没有网络连接。恢复连接后小组件会自动刷新。 |  | |
| `err_timeout` | {site} did not answer in time. | {site} 未及时响应。 |  | |
| `err_connect` | Could not connect to {site}. | 无法连接到 {site}。 |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | 无法验证 {site} 的证书：请检查此电脑的日期和时间。 |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} 要求等待：请求过多。 |  | |
| `err_denied` | {site} denied access ({code}). | {site} 拒绝访问（{code}）。 |  | |
| `err_http` | {site} answered with an error ({code}). | {site} 返回错误（{code}）。 | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | 无法解析 {site} 的响应：网站可能已更改，小组件可能需要更新。 |  | |
| `err_script` | Error in the widget itself: {e} | 小组件自身出错：{e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | 数据已是最新 |  | |
| `refresh` | Refresh now | 立即刷新 | tooltip of the refresh button | |
| `updating` | Updating… | 正在更新… |  | |
| `nodata` | No data yet | 暂无数据 |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | 请点击“立即刷新”或稍等一分钟 |  | |
| `stale` | Could not refresh, showing saved data ({time}) | 无法更新，显示已保存的数据（{time}） | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | 城市未更改 | error message | |
| `c_city` | City: | 城市： | settings: dropdown label | |
| `c_checking` | Checking… | 正在检查… |  | |
| `c_found` | Found | 已找到 |  | |
| `c_unsuitable` | Not suitable | 不适用 |  | |
| `c_cant` | Could not check | 无法检查 |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | 输入城市或国家并按 Enter。名称会发送到 geocoding-api.open-meteo.com 以查找地点；天气来自 rp5。没找到？请在浏览器中打开 rp5 上的城市页面，并将地址粘贴到同一栏。 | settings: help text under the city selector | |
| `c_f_ph` | City or country | 城市或国家 | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | 正在 rp5 上查找… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | rp5 上没有这个地点。请尝试附近较大的城市，或选择 Open-Meteo 作为来源。 | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | rp5 上没有这个地点，已改用该地区的主要城市：{p}（距离 {d} 公里） | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | 按国家选择… | button | |
| `b_country` | — country — | — 国家 — |  | |
| `b_region` | — region / district — | — 地区 / 区县 — |  | |
| `b_loading` | Loading list… | 正在加载列表… |  | |
| `b_error` | Could not load the list | 无法加载列表 |  | |
| `c_custom` | Other (by link) | 其他（通过链接） | last item of the city list | |
| `c_language` | Language: | 语言： |  | |
| `c_auto` | Auto (system) | 自动（跟随系统） | language/unit choice “follow the system” | |
| `c_units` | Units | 单位 |  | |
| `c_dim` | Desktop look: | 桌面外观： |  | |
| `c_dim_off` | Normal | 正常 |  | |
| `c_dim_always` | Always dimmed | 始终变暗 |  | |
| `c_p_place` | Place and units | 地点与单位 |  | |
| `c_p_look` | Appearance | 外观 |  | |
| `c_sec_window` | Widget window | 小组件窗口 |  | |
| `c_sec_desktop` | Desktop | 桌面 |  | |
| `c_p_alv` | Alerts and accuracy | 预警与准确度 |  | |
| `c_auto_short` | Auto | 自动 |  | |
| `c_sec_panel` | Panel look | 面板外观 |  | |
| `c_pshow` | Show: | 显示： |  | |
| `c_pshow_both` | Icon and temperature | 图标和温度 |  | |
| `c_pshow_temp` | Temperature only | 仅温度 |  | |
| `c_pshow_icon` | Icon only | 仅图标 |  | |
| `c_font_manual` | Manual | 手动 |  | |
| `c_font_choose` | Choose font… | 选择字体… |  | |
| `c_wfont_sys` | System | 系统 |  | |
| `c_wfont` | Font in the window: | 窗口字体： |  | |
| `c_pfont` | Font in the panel: | 面板字体： |  | |
| `dry` | dry | 无降水 |  | |
| `wet` | wet | 有降水 |  | |
| `c_dim_tr` | Dimmed transparency: | 变暗时的透明度： |  | |
| `c_dim_sat` | Color fade: | 褪色程度： |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | 鼠标悬停前保持变暗 |  | |
| `c_hshow` | Show hourly forecast | 显示逐小时预报 |  | |
| `c_hstep` | Hourly forecast step: | 逐小时预报间隔： |  | |
| `u_h` | h | 小时 |  | |
| `c_temp` | Temperature: | 温度： |  | |
| `c_windu` | Wind speed: | 风速： |  | |
| `c_pressu` | Pressure: | 气压： |  | |
| `al_official` | Weather warning | 天气预警 |  | |
| `al_wind` | Strong wind, up to {v} | 大风，最高 {v} |  | |
| `al_heat` | Extreme heat, up to {v} | 酷热，最高 {v} |  | |
| `al_frost` | Severe frost, down to {v} | 严寒，最低 {v} |  | |
| `al_up` | Sharp warming by {v} | 气温骤升 {v} |  | |
| `al_down` | Sharp cooling by {v} | 气温骤降 {v} |  | |
| `al_rain` | Heavy rain expected | 预计有大雨 |  | |
| `al_snow` | Heavy snow expected | 预计有大雪 |  | |
| `al_quake` | Earthquake M{m}, {km} km away | 地震 M{m}，距离 {km} 公里 |  | |
| `al_details` | Details | 详情 |  | |
| `ev_wind` | Wind | 大风 |  | |
| `ev_snow` | Snow / ice | 雪 / 冰冻 |  | |
| `ev_thunder` | Thunderstorms | 雷暴 |  | |
| `ev_fog` | Fog | 大雾 |  | |
| `ev_heat` | Heat | 高温 |  | |
| `ev_cold` | Cold | 低温 |  | |
| `ev_coastal` | Coastal event | 沿海灾害 |  | |
| `ev_fire` | Fire danger | 火险 |  | |
| `ev_avalanche` | Avalanches | 雪崩 |  | |
| `ev_rain` | Rain | 降雨 |  | |
| `ev_flood` | Flooding | 洪水 |  | |
| `ev_rainflood` | Rain and flooding | 降雨和洪水 |  | |
| `lvl1` | yellow | 黄色 |  | |
| `lvl2` | orange | 橙色 |  | |
| `lvl3` | red | 红色 |  | |
| `al_from_to` | from {a} to {b} | {a} 至 {b} |  | |
| `al_from` | from {a} | {a} 起 |  | |
| `al_until` | until {b} | 至 {b} |  | |
| `al_nolang` | no text in English | 无中文文本 |  | |
| `al_tomorrow` | tomorrow | 明天 |  | |
| `c_source` | Weather source | 天气来源 |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — 气象站和 rp5 预报 |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — 天气模型，覆盖全球 |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | 使用 Open-Meteo 时，城市坐标（精确到约 1 公里）和您的 IP 地址大约每小时发送一次到 api.open-meteo.com；搜索时，输入的文字会发送到 geocoding-api.open-meteo.com。不会发送其他任何内容。天气数据：Open-Meteo.com（CC BY 4.0）。 |  | |
| `c_om_place` | Place | 地点 |  | |
| `c_om_ph` | City name | 城市名称 |  | |
| `c_om_find` | Search | 搜索 |  | |
| `c_om_pick` | Choose a place ({n} found) | 选择地点（找到 {n} 个） |  | |
| `c_om_none` | Nothing found | 未找到 |  | |
| `c_om_now` | Selected | 已选择 |  | |
| `src_om` | Source: Open-Meteo | 来源：Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | 显示 Open-Meteo 天气 |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | 可以切换到 Open-Meteo：城市坐标（精确到约 1 公里）将发送到 api.open-meteo.com。 |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | 准确性检查仅适用于 rp5 来源：Open-Meteo 没有可供比较的气象站。 |  | |
| `al_src_fc` | rp5 forecast | rp5 预报 |  | |
| `c_alerts` | Alerts | 预警 | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | 官方天气预警 |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | 附近地震（USGS） |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | 按 rp5 预报的急剧变化 |  | |
| `c_al_notify` | Desktop notifications for new alerts | 新预警的桌面通知 |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | 不把您所在城市的坐标（精确到约 1 公里）发送到美国政府服务器 api.weather.gov，就无法显示美国官方预警（NWS）。未经您允许不会发送任何内容。 |  | |
| `al_us_allow` | Allow | 允许 |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | 美国：按城市坐标获取 NWS 官方预警 |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | 仅适用于美国城市。美国国家气象局按位置发布预警，因此会把城市坐标（精确到约 1 公里）和您的 IP 地址发送到 api.weather.gov，不发送其他内容。关闭时不显示美国城市的官方预警（地震和按 rp5 预报的提醒仍然可用）。 |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | rp5 准确度（30 天）：±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | 降水 {p} % | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | 预报准确度：正在收集数据，{n}/{m} 天 | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | 预报准确度 | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | 用气象站核对预报 |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | 每天保存一次明天和后天的预报，之后与 rp5 气象站的实测值比较。所有数据都保存在这台电脑上。电脑关机的日子会被跳过；降水只在观测时次核对。 |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | 与天气模式比较（ECMWF、ICON、GFS） |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | 同时显示降水概率。每隔几小时把城市坐标（精确到约 1 公里）和您的 IP 地址发送到 api.open-meteo.com。关闭时不发送任何内容。天气数据来自 Open-Meteo.com（CC BY 4.0）。 | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | 明天 | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | 两天后 | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | 误差 ±{e}，偏差 {b}，{t} 以内：{h} % | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | 降水正确：{p} %（{n} 天） | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | 明天最准：{s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | 参照：rp5 气象站（可能位于城外）。积累 {m} 天数据后显示数字。 | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | 预警 | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | 城市 | settings: side menu item (short) | |
| `c_p_units` | Language and units | 语言和单位 | settings: side menu item (short) | |
| `no_city` | City not chosen yet | 尚未选择城市 | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | 选择城市… | button: opens the settings | |
| `c_travel` | Travel: | 旅行： | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | 按 IP 地址自动选择城市 |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | 网络变化时（或每 6 小时一次）会把您的 IP 地址发送到 free.freeipapi.com，由它返回城市名，小部件再在 rp5 上查找。该服务会保留请求日志。精度为城市级：使用移动网络时可能显示运营商所在城市。启用期间无法手动选择城市。 | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | 按 IP：{p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | 在 rp5 上未找到“{n}”（按 IP），显示所选城市 | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | 米/秒 |  | |
| `u_kmh` | km/h | km/h |  | |
| `u_mph` | mph | 英里/时 |  | |
| `u_kn` | knots | 节 |  | |
| `u_bft` | Beaufort | 蒲福风级 | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | 毫米汞柱 |  | |
| `u_mmhg_s` | mm | 毫米 |  | |
| `u_hpa` | hPa | 百帕 |  | |
| `u_inhg` | inHg | 英寸汞柱 |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | 明天 {a}…{b}，{p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | 明天 {a}，{p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | 无降水 | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | 可能有降水 | inserted into hint_t, lower case | |
| `hint_rain` | Rain | 雨 | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | 雪 | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | 降水 | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | 各预报一致，可以信赖 | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p}不确定：各预报不一致 | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | 很可能有降水：多数预报如此 | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | 可能有降水：各预报不一致 | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | 气温：误差约 {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | 降水：{m} 天中有 {n} 天预报正确 | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | 气象站 {t} 观测：能见度 {v} 公里 | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | rp5 预报：{d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | 国家气象部门 | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | 显示 {s} 的明天预报 | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | 地区：{p}。页面每天加载两次；不会发送您的城市。 | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}，城市：{p}。每天加载两次；只发送该城市的编号。 | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | 小组件需要 Python 3：请安装 python3 软件包并重启 Plasma。 | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | 更新 | settings: side menu item (short) | |
| `c_ver` | Version: | 版本： | settings: label before the version number | |
| `c_ver_check` | Check for updates | 检查更新 | settings: button | |
| `c_ver_ok` | You have the latest version | 已是最新版本 | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | 无法检查，请稍后再试 | settings: result of the check | |
| `c_ver_week` | Check once a week | 每周检查一次 | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | 每周从 raw.githubusercontent.com 读取一次最新版本号，该网站会看到您的 IP 地址。只有在您按下按钮后，才会从 GitHub 下载并安装新版本。 | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | 版本 {v} 已发布 | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | 打开商店页面 | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | 更新 | button: download and install the new version (short) | |
| `ver_busy` | Installing… | 正在安装… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | 版本 {v} 已安装 | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | 重启面板 | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | 无法安装更新 | the installation failed | |
| `ver_show` | Open | 打开 | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | 通过系统软件包安装，随系统一起更新。 | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | 有新版本时通知您吗？ | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | 小部件每周会在 GitHub 上检查一次版本号，该网站会看到您的 IP 地址。未经您同意，不会安装任何内容。 | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | 是 | button: answer to the question | |
| `upd_no` | No | 否 | button: answer to the question | |
| `weather.clear` | Clear | 晴 | weather description | |
| `weather.mainly_clear` | Mostly clear | 大部晴朗 | weather description | |
| `weather.partly` | Partly cloudy | 局部多云 | weather description | |
| `weather.overcast` | Overcast | 阴 | weather description | |
| `weather.fog` | Fog | 雾 | weather description | |
| `weather.rime_fog` | Freezing fog | 冻雾 | weather description | |
| `weather.drizzle` | Drizzle | 毛毛雨 | weather description | |
| `weather.drizzle_h` | Heavy drizzle | 强毛毛雨 | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | 冻毛毛雨 | weather description | |
| `weather.rain_l` | Light rain | 小雨 | weather description | |
| `weather.rain` | Rain | 中雨 | weather description | |
| `weather.rain_h` | Heavy rain | 大雨 | weather description | |
| `weather.fz_rain` | Freezing rain | 冻雨 | weather description | |
| `weather.snow_l` | Light snow | 小雪 | weather description | |
| `weather.snow` | Snow | 中雪 | weather description | |
| `weather.snow_h` | Heavy snow | 大雪 | weather description | |
| `weather.grains` | Snow grains | 米雪 | weather description | |
| `weather.shower_l` | Light showers | 小阵雨 | weather description | |
| `weather.shower` | Showers | 阵雨 | weather description | |
| `weather.shower_h` | Heavy showers | 强阵雨 | weather description | |
| `weather.snowsh_l` | Light snow showers | 小阵雪 | weather description | |
| `weather.snowsh_h` | Heavy snow showers | 强阵雪 | weather description | |
| `weather.thunder` | Thunderstorm | 雷暴 | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | 雷暴伴有冰雹 | weather description | |
| `weather.mixed` | Rain and snow | 雨夹雪 | weather description | |
| `wind_dirs` | N | 北 | wind direction | |
| `wind_dirs` | NE | 东北 | wind direction | |
| `wind_dirs` | E | 东 | wind direction | |
| `wind_dirs` | SE | 东南 | wind direction | |
| `wind_dirs` | S | 南 | wind direction | |
| `wind_dirs` | SW | 西南 | wind direction | |
| `wind_dirs` | W | 西 | wind direction | |
| `wind_dirs` | NW | 西北 | wind direction | |
