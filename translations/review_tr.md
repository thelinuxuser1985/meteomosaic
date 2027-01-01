# Translation review: Turkish (tr)

Thank you for helping! This is the interface of a KDE Plasma weather widget (data from rp5).
The **Current translation** was made by a machine. Please correct it in the last column (leave it empty if it is fine). Keep `{n}`, `{time}` and commands unchanged. Short labels must stay short — they appear on buttons and in a small window.

| Key | English original | Current translation | Where it appears | Your correction |
|---|---|---|---|---|
| `c_general` | General | Genel | settings tab title | |
| `today` | Today | Bugün | forecast day name | |
| `tomorrow` | Tomorrow | Yarın | forecast day name | |
| `feels` | feels like | hissedilen | “feels like −5°” | |
| `wind` | Wind | Rüzgâr |  | |
| `gusts` | gusts | hamle | wind gusts, e.g. “gusts 9 m/s” | |
| `calm` | calm | sakin |  | |
| `dew` | Dew point | Çiğ noktası |  | |
| `pressure` | Pressure | Basınç |  | |
| `humidity` | Humidity | Nem |  | |
| `precip` | Precipitation | Yağış |  | |
| `none` | none | yok | no precipitation | |
| `pr_rate` | Intensity | Yoğunluk | tooltip: precipitation per hour, e.g. “Intensity: 1.2 mm/h” | |
| `pr_chance` | Chance | Olasılık | tooltip: chance of precipitation, e.g. “Chance: 75 %” | |
| `pr_sum` | Total for the day | Gün toplamı | tooltip of a day: “Total for the day: 8 mm, snow 2 cm” | |
| `pr_rest` | Rest of the day | Gün sonuna kadar | the same for today: only the hours left | |
| `pr_snow` | snow {v} | kar {v} | {v} = depth with the unit, e.g. “2 cm” — keep it | |
| `u_mm` | mm | mm |  | |
| `u_cm` | cm | cm |  | |
| `u_in` | in | inç |  | |
| `u_mmh` | mm/h | mm/sa | millimetres per hour | |
| `u_cmh` | cm/h | cm/sa | centimetres of snow per hour | |
| `u_inh` | in/h | inç/sa | inches per hour | |
| `forecast` | 7-day forecast | 7 günlük tahmin | button: expands the 7-day forecast | |
| `collapse` | Collapse | Daralt | button: collapses the forecast | |
| `source` | Source: rp5 | Kaynak: rp5 | link to the data source | |
| `updated` | Updated | Güncellendi | “Updated 18:25”, “Updated yesterday at 18:25” | |
| `now` | just now | az önce | age of an earthquake: “just now” | |
| `ago_min` | {n} min ago | {n} dk önce | {n} is replaced by a number — keep it | |
| `ago_h` | {n} h ago | {n} sa önce | {n} is replaced by a number — keep it | |
| `ago_d` | {n} d ago | {n} gün önce | {n} is replaced by a number — keep it | |
| `yesterday_at` | yesterday at {time} | dün {time} | “Updated yesterday at 18:25”; {time} is replaced by the time — keep it | |
| `settings` | Widget settings… | Widget ayarları… |  | |
| `next_at` | Next attempt after {time}. | Sonraki deneme: {time} sonrası. | {time} is replaced by e.g. 18:40 — keep it; shown after one of the err_… texts | |
| `err_offline` | No internet connection. The widget will refresh when it is back. | İnternet bağlantısı yok. Bağlantı gelince widget kendisi güncellenecek. |  | |
| `err_timeout` | {site} did not answer in time. | {site} zamanında yanıt vermedi. |  | |
| `err_connect` | Could not connect to {site}. | {site} ile bağlantı kurulamadı. |  | |
| `err_cert` | Could not verify the certificate of {site}: check the date and time on this computer. | {site} sertifikası doğrulanamadı: bilgisayarın tarih ve saatini denetleyin. |  | |
| `err_busy` | {site} asks to wait: too many requests. | {site} beklemenizi istiyor: çok fazla istek. |  | |
| `err_denied` | {site} denied access ({code}). | {site} erişimi reddetti ({code}). |  | |
| `err_http` | {site} answered with an error ({code}). | {site} hata döndürdü ({code}). | {site} is e.g. rp5, {code} is e.g. 503 — keep them | |
| `err_parse` | Could not read the answer from {site}: the site may have changed and the widget may need an update. | {site} yanıtı okunamadı: site değişmiş ve widget’ın güncellenmesi gerekiyor olabilir. |  | |
| `err_script` | Error in the widget itself: {e} | Widget’ın kendisinde hata: {e} | {e} is replaced by a technical message in English — keep it | |
| `fresh` | Data is up to date | Veriler güncel |  | |
| `refresh` | Refresh now | Şimdi güncelle | tooltip of the refresh button | |
| `updating` | Updating… | Güncelleniyor… |  | |
| `nodata` | No data yet | Henüz veri yok |  | |
| `nodata_hint` | Press “Refresh” or wait a minute | “Şimdi güncelle” düğmesine basın veya bir dakika bekleyin |  | |
| `stale` | Could not refresh, showing saved data ({time}) | Güncellenemedi, kayıtlı veriler gösteriliyor ({time}) | {time} is replaced by e.g. “18:25” or “yesterday at 18:25” — keep it | |
| `city_failed` | City not changed | Şehir değiştirilmedi | error message | |
| `c_city` | City: | Şehir: | settings: dropdown label | |
| `c_checking` | Checking… | Denetleniyor… |  | |
| `c_found` | Found | Bulundu |  | |
| `c_unsuitable` | Not suitable | Uygun değil |  | |
| `c_cant` | Could not check | Denetlenemedi |  | |
| `c_hint` | Type a city or a country and press Enter. The name is sent to geocoding-api.open-meteo.com to find the place; the weather comes from rp5. Not found? Open the city on rp5 in a browser and paste its address here. | Bir şehir veya ülke yazıp Enter’a basın. Yeri bulmak için ad geocoding-api.open-meteo.com adresine gönderilir; hava durumu rp5’ten gelir. Bulamadınız mı? Şehri tarayıcıda rp5’te açıp adresini aynı alana yapıştırın. | settings: help text under the city selector | |
| `c_f_ph` | City or country | Şehir veya ülke | settings: placeholder of the search field | |
| `c_f_wait` | Looking it up on rp5… | rp5’te aranıyor… | settings: a chosen place is being looked up on rp5 | |
| `c_f_none` | rp5 has no such place. Try a larger city nearby or choose Open-Meteo as the source. | rp5’te böyle bir yer yok. Yakındaki daha büyük bir şehri deneyin veya kaynak olarak Open-Meteo’yu seçin. | settings: rp5 has no such place | |
| `c_f_near` | rp5 has no such place, the main city of the region was taken: {p} ({d} km away) | rp5’te böyle bir yer yok, bölgenin ana şehri alındı: {p} ({d} km uzakta) | settings: rp5 has another place nearby; {p} = its name, {d} = distance | |
| `b_browse` | Choose by country… | Ülkeye göre seç… | button | |
| `b_country` | — country — | — ülke — |  | |
| `b_region` | — region / district — | — bölge / ilçe — |  | |
| `b_loading` | Loading list… | Liste yükleniyor… |  | |
| `b_error` | Could not load the list | Liste yüklenemedi |  | |
| `c_custom` | Other (by link) | Diğer (bağlantıyla) | last item of the city list | |
| `c_language` | Language: | Dil: |  | |
| `c_auto` | Auto (system) | Otomatik (sistem) | language/unit choice “follow the system” | |
| `c_units` | Units | Birimler |  | |
| `c_dim` | Desktop look: | Masaüstü görünümü: |  | |
| `c_dim_off` | Normal | Normal |  | |
| `c_dim_always` | Always dimmed | Her zaman soluk |  | |
| `c_p_place` | Place and units | Konum ve birimler |  | |
| `c_p_look` | Appearance | Görünüm |  | |
| `c_sec_window` | Widget window | Widget penceresi |  | |
| `c_sec_desktop` | Desktop | Masaüstü |  | |
| `c_p_alv` | Alerts and accuracy | Uyarılar ve doğruluk |  | |
| `c_auto_short` | Auto | Otomatik |  | |
| `c_sec_panel` | Panel look | Panel görünümü |  | |
| `c_pshow` | Show: | Göster: |  | |
| `c_pshow_both` | Icon and temperature | Simge ve sıcaklık |  | |
| `c_pshow_temp` | Temperature only | Yalnızca sıcaklık |  | |
| `c_pshow_icon` | Icon only | Yalnızca simge |  | |
| `c_font_manual` | Manual | Elle |  | |
| `c_font_choose` | Choose font… | Yazı tipi seç… |  | |
| `c_wfont_sys` | System | Sistem |  | |
| `c_wfont` | Font in the window: | Penceredeki yazı tipi: |  | |
| `c_pfont` | Font in the panel: | Paneldeki yazı tipi: |  | |
| `dry` | dry | kuru |  | |
| `wet` | wet | yağışlı |  | |
| `c_dim_tr` | Dimmed transparency: | Soluk modda saydamlık: |  | |
| `c_dim_sat` | Color fade: | Renk solması: |  | |
| `c_dim_hover` | Dimmed unless the pointer is over it | İşaretçi üzerine gelene kadar soluk |  | |
| `c_hshow` | Show hourly forecast | Saatlik tahmini göster |  | |
| `c_hstep` | Hourly forecast step: | Saatlik tahmin aralığı: |  | |
| `u_h` | h | sa |  | |
| `c_temp` | Temperature: | Sıcaklık: |  | |
| `c_windu` | Wind speed: | Rüzgâr hızı: |  | |
| `c_pressu` | Pressure: | Basınç: |  | |
| `al_official` | Weather warning | Hava durumu uyarısı |  | |
| `al_wind` | Strong wind, up to {v} | Kuvvetli rüzgâr, {v} değerine kadar |  | |
| `al_heat` | Extreme heat, up to {v} | Aşırı sıcak, {v} değerine kadar |  | |
| `al_frost` | Severe frost, down to {v} | Sert don, {v} değerine kadar |  | |
| `al_up` | Sharp warming by {v} | {v} ani ısınma |  | |
| `al_down` | Sharp cooling by {v} | {v} ani soğuma |  | |
| `al_rain` | Heavy rain expected | Şiddetli yağmur bekleniyor |  | |
| `al_snow` | Heavy snow expected | Yoğun kar bekleniyor |  | |
| `al_quake` | Earthquake M{m}, {km} km away | Deprem M{m}, {km} km uzakta |  | |
| `al_details` | Details | Ayrıntılar |  | |
| `ev_wind` | Wind | Rüzgâr |  | |
| `ev_snow` | Snow / ice | Kar / buzlanma |  | |
| `ev_thunder` | Thunderstorms | Gök gürültülü sağanak |  | |
| `ev_fog` | Fog | Sis |  | |
| `ev_heat` | Heat | Sıcak hava |  | |
| `ev_cold` | Cold | Soğuk hava |  | |
| `ev_coastal` | Coastal event | Kıyı olayları |  | |
| `ev_fire` | Fire danger | Yangın tehlikesi |  | |
| `ev_avalanche` | Avalanches | Çığ |  | |
| `ev_rain` | Rain | Yağmur |  | |
| `ev_flood` | Flooding | Sel |  | |
| `ev_rainflood` | Rain and flooding | Yağmur ve sel |  | |
| `lvl1` | yellow | sarı |  | |
| `lvl2` | orange | turuncu |  | |
| `lvl3` | red | kırmızı |  | |
| `al_from_to` | from {a} to {b} | {a} – {b} |  | |
| `al_from` | from {a} | {a} itibarıyla |  | |
| `al_until` | until {b} | bitiş: {b} |  | |
| `al_nolang` | no text in English | Türkçe metin yok |  | |
| `al_tomorrow` | tomorrow | yarın |  | |
| `c_source` | Weather source | Hava durumu kaynağı |  | |
| `c_src_rp5` | rp5 — weather stations and rp5 forecast | rp5 — hava istasyonları ve rp5 tahmini |  | |
| `c_src_om` | Open-Meteo — weather models, worldwide | Open-Meteo — hava modelleri, tüm dünya |  | |
| `c_om_hint` | With Open-Meteo, your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com about once an hour; a search sends the typed text to geocoding-api.open-meteo.com. Nothing else is sent. Weather data by Open-Meteo.com (CC BY 4.0). | Open-Meteo ile şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz yaklaşık saatte bir api.open-meteo.com adresine gönderilir; aramada yazılan metin geocoding-api.open-meteo.com adresine gider. Başka hiçbir şey gönderilmez. Hava verileri: Open-Meteo.com (CC BY 4.0). |  | |
| `c_om_place` | Place | Yer |  | |
| `c_om_ph` | City name | Şehir adı |  | |
| `c_om_find` | Search | Ara |  | |
| `c_om_pick` | Choose a place ({n} found) | Bir yer seçin ({n} bulundu) |  | |
| `c_om_none` | Nothing found | Hiçbir şey bulunamadı |  | |
| `c_om_now` | Selected | Seçili |  | |
| `src_om` | Source: Open-Meteo | Kaynak: Open-Meteo |  | |
| `om_fb` | Show Open-Meteo weather | Open-Meteo hava durumunu göster |  | |
| `om_fb_note` | You can switch to Open-Meteo: your city’s coordinates (rounded to ~1 km) will be sent to api.open-meteo.com. | Open-Meteo’ya geçebilirsiniz: şehrin koordinatları (~1 km’ye yuvarlanmış) api.open-meteo.com adresine gönderilir. |  | |
| `v_om_na` | Accuracy check works only with the rp5 source: Open-Meteo has no weather station to compare with. | Doğruluk kontrolü yalnızca rp5 kaynağıyla çalışır: Open-Meteo’nun karşılaştırma için hava istasyonu yoktur. |  | |
| `al_src_fc` | rp5 forecast | rp5 tahmini |  | |
| `c_alerts` | Alerts | Uyarılar | settings: side menu item (short) | |
| `c_al_official` | Official weather warnings | Resmî hava durumu uyarıları |  | |
| `c_al_quake` | Earthquakes nearby (USGS) | Yakındaki depremler (USGS) |  | |
| `c_al_forecast` | Sharp changes by the rp5 forecast | rp5 tahminine göre ani değişimler |  | |
| `c_al_notify` | Desktop notifications for new alerts | Yeni uyarılar için masaüstü bildirimleri |  | |
| `al_us_need` | Official US alerts (NWS) cannot be shown without sending your city’s coordinates (rounded to ~1 km) to api.weather.gov, a US government server. Nothing is sent unless you allow it. | ABD resmî uyarıları (NWS), şehrinizin koordinatları (~1 km’ye yuvarlanmış) ABD hükümetine ait api.weather.gov sunucusuna gönderilmeden gösterilemez. İzniniz olmadan hiçbir şey gönderilmez. |  | |
| `al_us_allow` | Allow | İzin ver |  | |
| `c_al_precise` | United States: official NWS alerts by city coordinates | ABD: şehir koordinatlarına göre resmî NWS uyarıları |  | |
| `c_al_precise_hint` | US cities only. The National Weather Service gives alerts for a point, so your city’s coordinates (rounded to about 1 km) and your IP address are sent to api.weather.gov. Nothing else is sent. If this is off, official alerts for US cities are not shown (earthquakes and rp5-forecast alerts still work). | Yalnızca ABD şehirleri için. Ulusal Hava Servisi uyarıları bir nokta için verir; bu yüzden şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz api.weather.gov’a gönderilir, başka bir şey gönderilmez. Kapalıysa ABD şehirleri için resmî uyarılar gösterilmez (depremler ve rp5 tahminine göre uyarılar çalışmaya devam eder). |  | |
| `v_tip` | rp5 accuracy, 30 days: ±{e} | rp5 doğruluğu, 30 gün: ±{e} | tooltip line; {e} = average forecast error, e.g. “1.4°” — keep it | |
| `v_tip_pr` | precipitation {p} % | yağış %{p} | {p} = percent — keep it | |
| `v_collect` | Forecast accuracy: collecting data, {n} of {m} days | Tahmin doğruluğu: veri toplanıyor, {n}/{m} gün | {n}, {m} = numbers of days — keep them | |
| `c_verify` | Forecast accuracy | Tahmin doğruluğu | settings: side menu item and section title (short) | |
| `c_v_on` | Check the forecast against the weather station | Tahmini meteoroloji istasyonuyla karşılaştır |  | |
| `c_v_hint` | Once a day the forecast for tomorrow and the day after is saved and later compared with what the rp5 weather station measured. Everything stays on this computer. Days when the computer is off are skipped; precipitation is checked only at observation times. | Günde bir kez yarın ve öbür gün için tahmin kaydedilir, sonra rp5 istasyonunun ölçtükleriyle karşılaştırılır. Her şey bu bilgisayarda kalır. Bilgisayarın kapalı olduğu günler atlanır; yağış yalnızca gözlem saatlerinde kontrol edilir. |  | |
| `c_v_models` | Compare with weather models (ECMWF, ICON, GFS) | Hava modelleriyle karşılaştır (ECMWF, ICON, GFS) |  | |
| `c_v_models_hint` | Also shows the chance of precipitation. Every few hours your city’s coordinates (rounded to ~1 km) and your IP address are sent to api.open-meteo.com. Nothing is sent while this is off. Weather data by Open-Meteo.com (CC BY 4.0). | Yağış olasılığını da gösterir. Birkaç saatte bir şehrin koordinatları (~1 km’ye yuvarlanmış) ve IP adresiniz api.open-meteo.com’a gönderilir. Kapalıyken hiçbir şey gönderilmez. Hava verileri: Open-Meteo.com (CC BY 4.0). | keep host names and “CC BY 4.0” unchanged | |
| `c_v_d1` | tomorrow | yarın için | row label: forecast made for tomorrow | |
| `c_v_d2` | in 2 days | 2 gün sonrası | row label: forecast made 2 days ahead | |
| `c_v_row` | error ±{e}, bias {b}, within {t}: {h} % | hata ±{e}, sapma {b}, {t} içinde: %{h} | {e} = mean error, {b} = bias (+ = forecast too warm), {t} = threshold e.g. “2.0°”, {h} = percent — keep them | |
| `c_v_pr` | precipitation right: {p} % of {n} d | yağış doğru: %{p} ({n} gün) | {p} = percent, {n} = number of days — keep them | |
| `c_v_best` | Most accurate for tomorrow: {s} | Yarın için en doğru: {s} | {s} = source name (rp5, ECMWF, ICON, GFS) — keep it | |
| `c_v_note` | Reference: the rp5 weather station (it may stand outside the city). Figures appear after {m} days of data. | Referans: rp5 meteoroloji istasyonu (şehir dışında olabilir). Rakamlar {m} günlük veriden sonra görünür. | {m} = number of days — keep it | |
| `c_p_alerts` | Alerts | Uyarılar | settings: side menu item — at most ~10 letters, one word | |
| `c_p_city` | City | Şehir | settings: side menu item (short) | |
| `c_p_units` | Language and units | Dil ve birimler | settings: side menu item (short) | |
| `no_city` | City not chosen yet | Henüz şehir seçilmedi | popup/tooltip after installation, before a city is chosen | |
| `no_city_btn` | Choose city… | Şehir seç… | button: opens the settings | |
| `c_travel` | Travel: | Seyahat: | settings: section label | |
| `c_autoloc` | Choose the city automatically by IP address | Şehri IP adresine göre otomatik seç |  | |
| `c_autoloc_hint` | When the network changes (or every 6 hours) your IP address is sent to free.freeipapi.com, which returns the city; the widget then finds it on rp5. The service keeps request logs. Accuracy is city-level: through mobile internet it may show the operator’s city. While this is on, a city cannot be chosen by hand. | Ağ değiştiğinde (veya 6 saatte bir) IP adresiniz free.freeipapi.com’a gönderilir, o da şehri döndürür; widget şehri rp5’te bulur. Servis istek kayıtları tutar. Doğruluk şehir düzeyindedir: mobil internetle operatörün şehri görünebilir. Açıkken elle şehir seçilemez. | keep the host name unchanged | |
| `loc_by_ip` | By IP: {p} | IP’ye göre: {p} | popup line, {p} = city name — keep it | |
| `loc_nf` | “{n}” (by IP) not found on rp5, showing the chosen city | “{n}” (IP’ye göre) rp5’te bulunamadı, seçilen şehir gösteriliyor | popup line, {n} = city name from the IP service — keep it | |
| `u_ms` | m/s | m/sn |  | |
| `u_kmh` | km/h | km/sa |  | |
| `u_mph` | mph | mil/sa |  | |
| `u_kn` | knots | knot |  | |
| `u_bft` | Beaufort | Beaufort | wind unit: Beaufort scale | |
| `u_mmhg` | mmHg | mmHg |  | |
| `u_mmhg_s` | mm | mm |  | |
| `u_hpa` | hPa | hPa |  | |
| `u_inhg` | inHg | inHg |  | |
| `hint_t` | Tomorrow {a}…{b}, {p} | Yarın {a}…{b}, {p} | forecast card: {a}, {b} = temperatures, {p} = precipitation, e.g. “light rain” or hint_dry | |
| `hint_t1` | Tomorrow {a}, {p} | Yarın {a}, {p} | the same when the lowest and highest temperature are equal | |
| `hint_dry` | no precipitation | yağış yok | inserted into hint_t, lower case | |
| `hint_maybe` | precipitation possible | yağış olabilir | inserted into hint_t, lower case | |
| `hint_rain` | Rain | Yağmur | inserted as {p} into hint_doubt | |
| `hint_snow` | Snow | Kar | inserted as {p} into hint_doubt | |
| `hint_mixed` | Precipitation | Yağış | rain and snow; inserted as {p} into hint_doubt | |
| `hint_ok` | Forecasts agree, you can rely on this | Tahminler uyuşuyor, güvenebilirsiniz | tooltip of the forecast card | |
| `hint_doubt` | {p} uncertain: forecasts differ | {p} belirsiz: tahminler farklı | tooltip; {p} = hint_rain, hint_snow or hint_mixed | |
| `hint_most` | Precipitation likely: most forecasts expect it | Yağış olası: tahminlerin çoğu bunu bekliyor | tooltip of the forecast card | |
| `hint_wet` | Precipitation possible: forecasts differ | Yağış olabilir: tahminler farklı | tooltip of the forecast card | |
| `hint_acc` | Temperature: off by about {e} | Sıcaklık: hata yaklaşık {e} | tooltip of the forecast card: rp5 accuracy over the last 30 days | |
| `hint_acc_pr` | Precipitation: right on {n} of {m} days | Yağış: {m} günün {n} gününde doğru | tooltip, next line; {n} of {m} = numbers of days | |
| `fog_tip` | Station reading at {t}: visibility {v} km | İstasyon ölçümü, {t}: görüş mesafesi {v} km | tooltip of “Fog” (current weather) | |
| `fog_fc` | rp5 forecast: {d} | rp5 tahmini: {d} | tooltip, next line; {d} = sky description from the forecast | |
| `nat_range` | {a}…{b} | {a}…{b} | forecast card, second line: temperatures for tomorrow from the national weather service, after the name of its site | |
| `c_nat` | National weather service | Ulusal meteoroloji servisi | settings, section title | |
| `c_nat_on` | Show tomorrow’s forecast from {s} | Yarının tahminini {s} sitesinden göster | settings checkbox; {s} = name of the site, e.g. meteo.md | |
| `c_nat_hint` | District: {p}. The page is loaded twice a day; your city is not sent. | İlçe: {p}. Sayfa günde iki kez yüklenir; şehriniz gönderilmez. | settings; {p} = name of the district | |
| `c_nat_hint_wmo` | {o}, city: {p}. Loaded twice a day; only the number of this city is sent. | {o}, şehir: {p}. Günde iki kez yüklenir; yalnızca bu şehrin numarası gönderilir. | settings, for a WMO city; {o} = weather service, {p} = city | |
| `no_python` | The widget needs Python 3: install the python3 package and restart Plasma. | Widget için Python 3 gerekli: python3 paketini kurun ve Plasma’yı yeniden başlatın. | shown in the window when python3 is missing; keep “python3” unchanged | |
| `c_p_upd` | Updates | Güncellemeler | settings: side menu item (short) | |
| `c_ver` | Version: | Sürüm: | settings: label before the version number | |
| `c_ver_check` | Check for updates | Güncellemeleri denetle | settings: button | |
| `c_ver_ok` | You have the latest version | En son sürümü kullanıyorsunuz | settings: result of the check | |
| `c_ver_fail` | Could not check, try again later | Denetlenemedi, daha sonra yeniden deneyin | settings: result of the check | |
| `c_ver_week` | Check once a week | Haftada bir denetle | settings: checkbox | |
| `c_ver_hint` | Once a week the number of the latest version is read from raw.githubusercontent.com, which sees your IP address. A new version is downloaded from GitHub and installed only when you press the button. | Haftada bir son sürümün numarası raw.githubusercontent.com adresinden okunur; bu site IP adresinizi görür. Yeni sürüm yalnızca düğmeye bastığınızda GitHub’dan indirilir ve kurulur. | keep raw.githubusercontent.com unchanged | |
| `ver_new` | Version {v} is available | Sürüm {v} çıktı | {v} is replaced by e.g. 1.3 — keep it | |
| `ver_open` | open the store page | mağaza sayfasını aç | link to the widget page in the KDE store (short) | |
| `ver_get` | Update | Güncelle | button: download and install the new version (short) | |
| `ver_busy` | Installing… | Kuruluyor… | shown while the new version is being installed | |
| `ver_done` | Version {v} is installed | Sürüm {v} kuruldu | {v} is replaced by e.g. 1.4 — keep it | |
| `ver_restart` | Restart the panel | Paneli yeniden başlat | button: restarts the Plasma panel so that the new version starts working | |
| `ver_fail` | Could not install the update | Güncelleme kurulamadı | the installation failed | |
| `ver_show` | Open | Aç | button of the notification: opens the widget window (short) | |
| `c_ver_system` | Installed from a system package and updated together with the system. | Sistem paketinden kuruldu ve sistemle birlikte güncellenir. | settings: shown instead of the update check if the widget came with a system package | |
| `upd_ask` | Tell you about new versions? | Yeni sürümler bildirilsin mi? | question after installation: title of a notification and a line in the small window (short) | |
| `upd_ask_text` | Once a week the widget will check its version number on GitHub, which sees your IP address. Nothing is installed without your permission. | Araç takımı haftada bir GitHub’da sürüm numarasını denetler; bu site IP adresinizi görür. İzniniz olmadan hiçbir şey kurulmaz. | explanation of the question; keep GitHub unchanged | |
| `upd_yes` | Yes | Evet | button: answer to the question | |
| `upd_no` | No | Hayır | button: answer to the question | |
| `weather.clear` | Clear | Açık | weather description | |
| `weather.mainly_clear` | Mostly clear | Çoğunlukla açık | weather description | |
| `weather.partly` | Partly cloudy | Parçalı bulutlu | weather description | |
| `weather.overcast` | Overcast | Kapalı | weather description | |
| `weather.fog` | Fog | Sis | weather description | |
| `weather.rime_fog` | Freezing fog | Kırağılı sis | weather description | |
| `weather.drizzle` | Drizzle | Çisenti | weather description | |
| `weather.drizzle_h` | Heavy drizzle | Yoğun çisenti | weather description | |
| `weather.fz_drizzle` | Freezing drizzle | Donan çisenti | weather description | |
| `weather.rain_l` | Light rain | Hafif yağmur | weather description | |
| `weather.rain` | Rain | Yağmur | weather description | |
| `weather.rain_h` | Heavy rain | Kuvvetli yağmur | weather description | |
| `weather.fz_rain` | Freezing rain | Donan yağmur | weather description | |
| `weather.snow_l` | Light snow | Hafif kar | weather description | |
| `weather.snow` | Snow | Kar | weather description | |
| `weather.snow_h` | Heavy snow | Yoğun kar | weather description | |
| `weather.grains` | Snow grains | Kar taneleri | weather description | |
| `weather.shower_l` | Light showers | Hafif sağanak | weather description | |
| `weather.shower` | Showers | Sağanak | weather description | |
| `weather.shower_h` | Heavy showers | Kuvvetli sağanak | weather description | |
| `weather.snowsh_l` | Light snow showers | Hafif kar sağanağı | weather description | |
| `weather.snowsh_h` | Heavy snow showers | Yoğun kar sağanağı | weather description | |
| `weather.thunder` | Thunderstorm | Gök gürültülü fırtına | weather description | |
| `weather.thunder_hail` | Thunderstorm with hail | Dolulu gök gürültülü fırtına | weather description | |
| `weather.mixed` | Rain and snow | Karla karışık yağmur | weather description | |
| `wind_dirs` | N | K | wind direction | |
| `wind_dirs` | NE | KD | wind direction | |
| `wind_dirs` | E | D | wind direction | |
| `wind_dirs` | SE | GD | wind direction | |
| `wind_dirs` | S | G | wind direction | |
| `wind_dirs` | SW | GB | wind direction | |
| `wind_dirs` | W | B | wind direction | |
| `wind_dirs` | NW | KB | wind direction | |
