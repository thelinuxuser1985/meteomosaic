.pragma library
// Weather sources for the window and the settings. The sources themselves are in contents/code/meteomosaic/sources/.
// The list must stay strict JSON: tools/check_sources.py compares id, prefix, every, station and chance with the script.
//   prefix  - start of the place key in cityUrl; empty for the default source
//   title   - name in the window;  tip, option - text keys: tooltip of the name, item in the settings
//   every   - minimum seconds between requests;  poll - seconds after which the widget starts an update
//   station - has station observations (accuracy check);  chance - has its own chance of precipitation
//   picker  - place selection in the settings: "rp5" (list, link, browse by country) or "search" (by name)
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

// source that owns a place key (cityUrl)
function byPlace(place) {
    for (var i = 0; i < LIST.length; i++)
        if (LIST[i].prefix !== "" && String(place).indexOf(LIST[i].prefix) === 0) return LIST[i]
    return LIST[0]
}
