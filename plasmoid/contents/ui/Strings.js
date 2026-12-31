.pragma library
.import "LangData.js" as L

// Widget texts and unit conversion. Translations are in contents/lang/*.json (see tools/build_langs.py) and in the
// user's folder (LangLoader.qml). The script stores metric values (°C, m/s, mmHg).

var T = Object.assign({}, L.data)

// user translations {code: {name, locale, rtl, decimal, beaufort, strings}} override the bundled ones
function addLangs(o) {
    for (var k in o) {
        var d = Object.assign({}, L.data[k] || {}, o[k])
        d.strings = Object.assign({}, L.data[k] ? L.data[k].strings : {}, o[k].strings)
        T[k] = d
    }
}

function langs() { return Object.keys(T) }
function langName(lang) { return T[lang] ? T[lang].name : lang }
function localeOf(lang) { return (T[lang] || T.en).locale }
function isRtl(lang) { return !!T[lang] && T[lang].rtl === true }

// Qt locale (ru_RU, uk_UA, zh_CN, en_US, …) → widget language, English if there is no translation
function siteLang(localeName) {
    var c = String(localeName || "").toLowerCase().split(/[_.@-]/)[0]
    if (c === "uk") c = "ua"
    if (c === "zh") c = "cn"
    return T[c] ? c : "en"
}

// language from the settings: "auto" is the system language; English if the chosen translation no longer exists
function effectiveLang(setting, localeName) {
    return !setting || setting === "auto" ? siteLang(localeName) : siteLang(setting)
}

function tr(lang, key) {
    var d = (T[lang] || T.en).strings
    return d[key] !== undefined ? d[key] : T.en.strings[key]
}

// ---- units ----

// automatic units by locale: USA etc. °F/mph/inHg, Russia and its neighbours m/s and mmHg
function autoUnits(lang, localeName) {
    var country = String(localeName || "").split(/[_.@-]/)[1] || ""
    country = country.toUpperCase()
    if (["US", "LR", "MM"].indexOf(country) >= 0) return { temp: "f", wind: "mph", press: "inhg" }
    if (country === "GB") return { temp: "c", wind: "mph", press: "hpa" }
    if (["ru", "ua", "be"].indexOf(lang) >= 0) return { temp: "c", wind: "ms", press: "mmhg" }
    return { temp: "c", wind: "kmh", press: "hpa" }
}

function units(cfgTemp, cfgWind, cfgPress, lang, localeName) {
    var a = autoUnits(lang, localeName)
    return {
        temp: cfgTemp && cfgTemp !== "auto" ? cfgTemp : a.temp,
        wind: cfgWind && cfgWind !== "auto" ? cfgWind : a.wind,
        press: cfgPress && cfgPress !== "auto" ? cfgPress : a.press
    }
}

// dew point (°C) by the Magnus formula from temperature and relative humidity, or null
function dewPoint(t, rh) {
    if (t === null || t === undefined || rh === null || rh === undefined || rh <= 0) return null
    var a = 17.27, b = 237.7
    var g = Math.log(rh / 100) + a * t / (b + t)
    return Math.round(b * g / (a - g))
}

function beaufort(ms) {
    var lim = [0.3, 1.6, 3.4, 5.5, 8.0, 10.8, 13.9, 17.2, 20.8, 24.5, 28.5, 32.7]
    var n = 0
    while (n < lim.length && ms >= lim[n]) n++
    return n
}

function temp(c, unit) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? Math.round(c * 9 / 5 + 32) : c
    return (v > 0 ? "+" : "") + v + "°"
}

function tempBig(c, unit) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? Math.round(c * 9 / 5 + 32) : c
    return v + " °" + (unit === "f" ? "F" : "C")
}

// temperature difference with one decimal; signed adds "+"
function tempDelta(c, unit, lang, signed) {
    if (c === null || c === undefined) return "—"
    var v = unit === "f" ? c * 9 / 5 : c
    var s = (signed && v > 0 ? "+" : "") + v.toFixed(1).replace(/\.0$/, "")  // "2°" rather than "2.0°"
    if ((T[lang] || T.en).decimal === ",") s = s.replace(".", ",")
    return s + "°"
}

// exactly one decimal ("2.0"), for columns and tooltips
function oneDigit(v, lang) {
    if (v === null || v === undefined) return "—"
    var s = v.toFixed(1)
    if (s === "-0.0") s = "0.0"
    return (T[lang] || T.en).decimal === "," ? s.replace(".", ",") : s
}
function tempOne(c, unit, lang) {
    return c === null || c === undefined ? "—" : oneDigit(unit === "f" ? c * 9 / 5 + 32 : c, lang) + "°"
}
function tempDeltaOne(c, unit, lang) { return oneDigit(unit === "f" ? c * 9 / 5 : c, lang) + "°" }

// Calm: speed 0, or rp5 writes "calm" in its language instead of a direction, with no speed or 1 m/s.
function isCalm(ms, dir, deg) {
    if (ms === 0) return true
    return (ms === null || ms === undefined || ms <= 1) && !!dir && typeof deg !== "number"
}

// Hourly precipitation without a unit: mm (snow in cm), or inches where the temperature is in °F. Empty string without data.
function precipNumber(amount, unit, tempUnit, lang) {
    if (typeof amount !== "number") return ""
    var inch = tempUnit === "f", v = inch ? amount / (unit === "cm" ? 2.54 : 25.4) : amount
    var digits = inch ? 2 : v >= 10 ? 0 : 1, min = inch ? 0.01 : 0.1
    var s = v > 0 && v < min ? "< " + min : v.toFixed(digits).replace(/\.0$/, "")
    if ((T[lang] || T.en).decimal === ",") s = s.replace(".", ",")
    return s
}
function precipRate(amount, unit, tempUnit, lang) {
    var s = precipNumber(amount, unit, tempUnit, lang)
    return s && s + " " + tr(lang, tempUnit === "f" ? "u_inh" : unit === "cm" ? "u_cmh" : "u_mmh")
}
// the same with a plain length unit, for places too narrow for "per hour"
function precipShort(amount, unit, tempUnit, lang) {
    var s = precipNumber(amount, unit, tempUnit, lang)
    return s && s + " " + tr(lang, tempUnit === "f" ? "u_in" : unit === "cm" ? "u_cm" : "u_mm")
}

// 1 cm of snow is about 1 mm of water, so rain in mm and snow in cm share the scales below.
// Bar height, 0-1: a square root keeps light rain visible next to a downpour; full height from 10 per hour.
function precipBar(amount) {
    return amount > 0 ? Math.max(0.1, Math.min(1, Math.sqrt(amount / 10))) : 0
}
// 1 light, 2 moderate, 3 heavy; 0 without data
function precipLevel(amount) {
    return !(amount > 0) ? 0 : amount < 2.5 ? 1 : amount < 7.6 ? 2 : 3
}

// precipitation tooltip: type, amount and chance (chanceSrc names its origin if it is not the weather source)
function precipTip(name, x, tempUnit, lang, chanceSrc) {
    var out = [tr(lang, "precip") + ": " + (name ? name.charAt(0).toLowerCase() + name.slice(1) : tr(lang, "none"))]
    var rate = name && x ? precipRate(x.amount, x.amount_unit, tempUnit, lang) : ""
    if (rate) out.push(tr(lang, "pr_rate") + ": " + rate)
    if (x && typeof x.chance === "number")
        out.push(tr(lang, "pr_chance") + ": " + x.chance + " %" + (chanceSrc ? " (" + chanceSrc + ")" : ""))
    return out.join("\n")
}

// day tooltip: sky, precipitation, total amount (today: remaining hours) and chance
function dayTip(d, today, tempUnit, lang, chanceSrc) {
    var inch = tempUnit === "f", sums = d.amounts || {}, parts = []
    function sum(v, unit) {
        var x = inch ? v / (unit === "cm" ? 2.54 : 25.4) : v
        var s = x.toFixed(inch ? 2 : x >= 10 ? 0 : 1).replace(/\.0$/, "")
        if ((T[lang] || T.en).decimal === ",") s = s.replace(".", ",")
        return s + " " + tr(lang, inch ? "u_in" : "u_" + unit)
    }
    if (d.precip && sums.mm > 0) parts.push(sum(sums.mm, "mm"))
    if (d.precip && sums.cm > 0) parts.push(tr(lang, "pr_snow").replace("{v}", sum(sums.cm, "cm")))
    var lines = precipTip(d.precip, { chance: d.chance }, tempUnit, lang, chanceSrc).split("\n")
    if (parts.length) lines.splice(1, 0, tr(lang, today ? "pr_rest" : "pr_sum") + ": " + parts.join(", "))
    return (d.cloud ? [d.cloud] : []).concat(lines).join("\n")
}

function windValue(ms, unit) {
    if (ms === null || ms === undefined) return null
    switch (unit) {
    case "kmh": return Math.round(ms * 3.6)
    case "mph": return Math.round(ms * 2.23694)
    case "kn": return Math.round(ms * 1.94384)
    case "bft": return beaufort(ms)
    default: return ms
    }
}

// Beaufort number with the correct plural form (0-12) from the language file, or the plain unit name if it has none
function bftWord(n, lang) {
    var f = (T[lang] || T.en).beaufort
    if (!f || f.length !== 3) return tr(lang, "u_bft")
    return n === 1 ? f[0] : n >= 2 && n <= 4 ? f[1] : f[2]
}

function wind(ms, unit, lang) {
    var v = windValue(ms, unit)
    if (v === null) return "—"
    if (unit === "bft") return v + " " + bftWord(v, lang)
    return v + " " + tr(lang, "u_" + unit)
}

function pressure(mmhg, unit, lang) {
    if (mmhg === null || mmhg === undefined) return "—"
    switch (unit) {
    case "hpa": return Math.round(mmhg * 1.33322) + " " + tr(lang, "u_hpa")
    case "inhg": return (mmhg * 0.0393701).toFixed(2) + " " + tr(lang, "u_inhg")
    default: return mmhg + " " + tr(lang, "u_mmhg")
    }
}

// short form for the current weather card: "749 mm" instead of "749 mmHg"
function pressureShort(mmhg, unit, lang) {
    if (mmhg === null || mmhg === undefined) return "—"
    if (unit === "inhg") return (mmhg * 0.0393701).toFixed(2) + "″"
    return unit === "hpa" ? pressure(mmhg, unit, lang) : mmhg + " " + tr(lang, "u_mmhg_s")
}

// page of the widget in the KDE store
var STORE_URL = "https://www.opendesktop.org/p/2385299/"

// true if version a ("1.10") is newer than b ("1.9")
function newerVersion(a, b) {
    var x = String(a || "").split("."), y = String(b || "").split(".")
    for (var i = 0; i < Math.max(x.length, y.length); i++) {
        var d = (parseInt(x[i]) || 0) - (parseInt(y[i]) || 0)
        if (d !== 0) return d > 0
    }
    return false
}
