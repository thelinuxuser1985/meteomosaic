.pragma library
// Источники погоды для окна и настроек. Сам источник — в contents/code/moldova_weather/sources/ (там же — как добавить новый).
// id, prefix, every, station, chance должны совпадать со скриптом: сверяет tools/check_sources.py, поэтому список — строгий JSON.
//   prefix  — начало ключа места в cityUrl; пусто — источник по умолчанию
//   title   — подпись в окне;  tip, option — ключи текстов: подсказка к подписи, пункт в настройках
//   every   — с: чаще скрипт не запрашивает;  poll — с: когда виджет запускает обновление (таймер — раз в минуту)
//   station — есть замеры станции (проверка точности);  chance — вероятность осадков своя, а не от Open-Meteo
//   picker  — выбор места в настройках: "rp5" (список, ссылка, обзор стран) или "search" (поиск по названию)
var LIST = [
    { "id": "rp5", "prefix": "", "title": "rp5", "site": "https://rp5.md", "tip": "source", "option": "c_src_rp5",
      "every": 600, "poll": 1790, "station": true, "chance": false, "picker": "rp5" },
    { "id": "openmeteo", "prefix": "om:", "title": "Open-Meteo", "site": "https://open-meteo.com/", "tip": "src_om", "option": "c_src_om",
      "every": 3300, "poll": 3360, "station": false, "chance": true, "picker": "search" }
]

function byId(id) {
    for (var i = 0; i < LIST.length; i++)
        if (LIST[i].id === id) return LIST[i]
    return LIST[0]
}

// чей это ключ места (cityUrl)
function byPlace(place) {
    for (var i = 0; i < LIST.length; i++)
        if (LIST[i].prefix !== "" && String(place).indexOf(LIST[i].prefix) === 0) return LIST[i]
    return LIST[0]
}
