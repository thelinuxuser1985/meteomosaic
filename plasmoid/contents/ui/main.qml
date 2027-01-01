import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.notification
import QtQuick.Effects
import "Strings.js" as S
import "Sources.js" as Src

PlasmoidItem {
    id: root

    // last successfully read data; kept if reading fails
    property var weather: null
    readonly property var src: Src.byId(weather ? weather.source : "")  // source of the displayed data
    property string readError: ""
    property string cityError: ""
    // the daily forecast is collapsed each time the window opens
    property bool showForecast: false
    // duration of the expand animation (7-day forecast, alert details)
    readonly property int foldMs: Kirigami.Units.longDuration * 2.5
    property int busyCount: 0
    property double lastKick: 0
    property double lastLangKick: 0
    onExpandedChanged: expanded => {
        if (expanded) alertsTick = Date.now()  // the minute timer stands still during sleep and lags after resume
        else showForecast = false
    }

    // language and units from the settings; "auto" follows the system
    readonly property string localeName: Qt.locale().name
    LangLoader { id: userLangs }
    readonly property string lang: { userLangs.rev; return S.effectiveLang(Plasmoid.configuration.language, localeName) }
    readonly property var units: S.units(Plasmoid.configuration.tempUnit, Plasmoid.configuration.windUnit,
                                         Plasmoid.configuration.pressUnit, lang, localeName)
    function tr(key) { userLangs.rev; return S.tr(lang, key) }

    Script { id: runScript }
    readonly property string script: "timeout 120 " + runScript.cmd
    readonly property string readCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/meteomosaic/data.json\""
    readonly property string alertsCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/meteomosaic/alerts.json\" 2>/dev/null"
    readonly property string verifyCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/meteomosaic/verify.json\" 2>/dev/null"
    readonly property string versionCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/meteomosaic/version.json\" 2>/dev/null"
    // forecast accuracy (verify.json): metrics and the actual state of the script's switches
    property var verifyRaw: null
    property bool verifyAdopted: false
    // tooltip line: 30-day accuracy of rp5 for tomorrow, or "collecting data"
    readonly property string verifyLine: {
        var v = verifyRaw
        if (!Plasmoid.configuration.verifyEnabled || !v || !v.enabled || !weather || v.city !== weather.city
            || !v.sources || !v.sources.rp5) return ""
        var r = v.sources.rp5, d = r["24"] || {}
        if (!r.ready || d.mae === undefined)
            return tr("v_collect").replace("{n}", r.days || 0).replace("{m}", v.min_days || 7)
        var s = tr("v_tip").replace("{e}", S.tempDelta(d.mae, units.temp, lang, false))
        if (d.precip_ok !== undefined) s += ", " + tr("v_tip_pr").replace("{p}", Math.round(d.precip_ok * 100))
        return s
    }
    // hint for tomorrow from verify.json, only for the current city
    readonly property bool verifyOwn: hasData && !!verifyRaw && verifyRaw.enabled === true && verifyRaw.city === weather.city
    readonly property var tomorrowHint: {
        var t = cityDate(slowTick)
        t.setDate(t.getDate() + 1)
        var h = verifyOwn && Plasmoid.configuration.verifyModels ? verifyRaw.hint : null
        return h && h.day === isoDate(t) ? h : null  // after midnight yesterday's hint is not shown
    }
    // national weather service forecast for tomorrow (meteo.md or WMO, see national.py)
    readonly property var tomorrowNational: {
        var n = hasData && verifyRaw && verifyRaw.city === weather.city ? verifyRaw.national : null
        var t = cityDate(slowTick)
        t.setDate(t.getDate() + 1)
        return n && n.day === isoDate(t) ? n : null
    }
    // today's weather in the words of the national service, for the cloud tooltip; only if it is in the same language
    readonly property string nationalToday: {
        var n = hasData && verifyRaw && verifyRaw.city === weather.city ? verifyRaw.national : null
        return n && n.lang === lang && n.today_text && n.today === isoDate(cityDate(slowTick)) ? n.src + ", " + tr("today").toLowerCase() + ": " + n.today_text.toLowerCase() : ""
    }
    // the "Tomorrow" card is shown with the forecast rating or, without the model comparison, for the national forecast
    // alone
    readonly property var tomorrowCard: {
        if (tomorrowHint || !tomorrowNational) return tomorrowHint
        var d = weather.days.filter(function (x) { return x.date === tomorrowNational.day })[0]
        return d ? { day: d.date, tmin: d.tmin, tmax: d.tmax, ptype: d.pint > 0 ? d.ptype : null, precip: d.precip, yes: -1 } : null
    }
    // 30-day accuracy of rp5 for tomorrow, for the same tooltip; null while there is too little data
    readonly property var tomorrowAccuracy: {
        var r = verifyOwn && Plasmoid.configuration.verifyEnabled && verifyRaw.sources ? verifyRaw.sources.rp5 : null
        return r && r.ready && r["24"] && r["24"].mae !== undefined ? r["24"] : null
    }
    // alerts (alerts.json) for the current city that have not expired
    property var alertsRaw: null
    property double alertsTick: Date.now()
    // clock with a 5-minute step: hours, days and alerts depend on it and are not rebuilt every minute
    readonly property double slowTick: Math.floor(alertsTick / 300000) * 300000
    // difference between the city's clock and the computer's in ms: Date objects shifted by it show the city's time;
    // 0 if the time zone is the same or unknown
    readonly property double cityShift: weather && typeof weather.utc_offset === "number"
        ? (weather.utc_offset + new Date(slowTick).getTimezoneOffset() * 60) * 1000 : 0
    function cityDate(ms) { return new Date(ms + cityShift) }
    readonly property var alerts: {
        var t = slowTick / 1000
        if (!alertsRaw || !weather || alertsRaw.city !== weather.city || !alertsRaw.items) return []
        return alertsRaw.items.filter(function (a) { return !a.end || a.end > t }).slice(0, 6)
    }
    readonly property bool hasData: weather !== null && weather.current !== undefined
    readonly property bool stale: weather !== null && weather.stale === true
    readonly property bool busy: busyCount > 0

    // Fog reported by the station (current.fog), which the rp5 description omits. Valid until the next observation (3 h
    // 20 min).
    readonly property var fog: {
        var f = hasData ? weather.current.fog : null
        return f && f.ts && slowTick / 1000 - f.ts < 12000 ? f : null
    }
    readonly property string skyText: !hasData ? "" : fog ? tr("ev_fog") : weather.current.description
    readonly property string skyIcon: !hasData ? "" : fog && !weather.current.phenomena ? "weather-fog" : weather.current.icon
    readonly property string fogTip: fog ? tr("fog_tip").replace("{v}", S.oneDigit(fog.vis, lang))
        .replace("{t}", cityDate(fog.ts * 1000).toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm"))
        + (weather.current.description ? "\n" + tr("fog_fc").replace("{d}", weather.current.description) : "") : ""

    Plasmoid.icon: hasData ? skyIcon : "weather-none-available"
    toolTipTextFormat: Text.PlainText
    // no city chosen yet (new installation): the script downloads nothing and the widget offers to choose one
    readonly property bool noCity: !hasData && weather !== null && weather.no_city === true
    toolTipMainText: hasData ? (weather.place ? weather.place + ": " : "") + S.temp(weather.current.temp, units.temp)
                             : tr(noCity ? "no_city" : "nodata")
    // alert in the tooltip, as in the window: "Wind · yellow · until tomorrow 20:00" (+N: how many more)
    toolTipSubText: hasData ? skyText
                              + (alerts.length ? "\n⚠ " + alertLine(alerts[0], true)
                                                 + (alerts.length > 1 ? " (+" + (alerts.length - 1) + ")" : "") : "")
                              + (verifyLine ? "\n" + verifyLine : "") : ""

    // texts from external feeds must not become markup (links, images) in a KDE notification
    function esc(s) { return String(s === undefined || s === null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
    function shellQuote(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    function isoDate(d) { return Qt.formatDate(d, "yyyy-MM-dd") }
    // "Today" and "tomorrow" depend on slowTick rather than new Date(): without this dependency the labels would not
    // change at midnight while the data stays the same.
    function dayLabel(iso) {
        var t = cityDate(slowTick)
        if (iso === isoDate(t)) return tr("today")
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("tomorrow")
        var d = new Date(iso + "T12:00:00")
        return d.toLocaleDateString(Qt.locale(S.localeOf(lang)), "ddd, d MMM")
    }

    // day heading: "Today" / "Tomorrow" / weekday, with the date below
    function dayTitle(iso) {
        var t = cityDate(slowTick)
        if (iso === isoDate(t)) return tr("today")
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("tomorrow")
        var w = new Date(iso + "T12:00:00").toLocaleDateString(Qt.locale(S.localeOf(lang)), "dddd")  // full name
        return w.charAt(0).toUpperCase() + w.slice(1)
    }
    function dayDate(iso) {
        return new Date(iso + "T12:00:00").toLocaleDateString(Qt.locale(S.localeOf(lang)), "d MMM")
    }

    // How long ago an earthquake happened
    function ageText(ts) {
        if (!ts) return ""
        var m = Math.round((alertsTick / 1000 - ts) / 60)  // alertsTick: refreshes the label every minute
        if (m < 1) return tr("now")
        if (m < 60) return tr("ago_min").replace("{n}", m)
        var h = Math.floor(m / 60)
        if (h < 48) return tr("ago_h").replace("{n}", h)
        return tr("ago_d").replace("{n}", Math.floor(h / 24))
    }

    // When the data was loaded, by the computer's clock: "18:25", "yesterday at 18:25" or "29 Dec 18:25"
    function updateTime(ts) {
        if (!ts) return ""
        var loc = Qt.locale(S.localeOf(lang)), d = new Date(ts * 1000), t = new Date(alertsTick)
        var hm = d.toLocaleTimeString(loc, "HH:mm")
        if (isoDate(d) === isoDate(t)) return hm
        t.setDate(t.getDate() - 1)
        if (isoDate(d) === isoDate(t)) return tr("yesterday_at").replace("{time}", hm)
        return d.toLocaleDateString(loc, "d MMM") + " " + hm
    }

    // DataSource (engine "executable") caches results by command text, so running the same command again would return
    // the old output. A unique comment is added to every command, and the source is disconnected once the data arrives.
    property int seq: 0
    function unique(cmd) { seq++; return cmd + " #" + seq }

    function read(source, cmd) { source.connectSource(unique(cmd)) }
    function reload() {
        read(reader, readCmd)
        read(alertsReader, alertsCmd)
        read(verifyReader, verifyCmd)
        read(versionReader, versionCmd)
    }

    function run(cmd) {
        busyCount++
        runner.connectSource(unique(cmd))
    }

    // Files are read again only when the script changes them (FileWatch). Once a minute the time labels are refreshed
    // and the schedule is checked; if watching is unavailable, the files are read here as well.
    Loader { id: watch; source: "FileWatch.qml" }
    Connections {
        target: watch.item
        function onChanged(name) {
            if (name === "data.json") root.read(reader, root.readCmd)
            else if (name === "alerts.json") root.read(alertsReader, root.alertsCmd)
            else if (name === "verify.json") root.read(verifyReader, root.verifyCmd)
            else if (name === "version.json") root.read(versionReader, root.versionCmd)
        }
    }
    Timer {
        interval: 60000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            root.alertsTick = Date.now()
            root.checkVersion()
            if (watch.item && watch.item.working && root.weather !== null) {
                root.notifyNew()
                root.maintain()
            } else {
                root.reload()
            }
        }
    }

    // scheduled update (see maintain): in the background, without a busy indicator
    property bool updating: false
    function update() {
        if (updating) return
        updating = true
        lastKick = Date.now()
        updater.connectSource(unique("timeout 150 nice -n 10 " + runScript.cmd))
    }
    P5Support.DataSource {
        id: updater
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            root.updating = false
            root.checkScript(data)
            if (!watch.item || !watch.item.working) root.reload()
        }
    }

    // all script commands (update, change city, change language) go through one runner
    P5Support.DataSource {
        id: runner
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            root.busyCount = Math.max(0, root.busyCount - 1)
            if (source.indexOf("--city") >= 0 || source.indexOf("--om-city") >= 0) {
                root.cityError = data["exit code"] !== 0
                    ? root.tr("city_failed") + ": " + (data["stderr"] || "").replace(/^error:\s*/, "").trim()
                    : ""
            } else {
                root.checkScript(data)
            }
            root.reload()
        }
    }

    P5Support.DataSource {
        id: reader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            var out = data["stdout"] || ""
            if (out.length === 0) {
                root.readError = root.tr("nodata")
                // new installation: the file does not exist until the script's first run
                if (root.weather === null && Date.now() - root.lastKick > 600000) root.update()
                return
            }
            root.alertsTick = Date.now()
            try {
                var obj = JSON.parse(out)
                if (obj.current !== undefined || root.weather === null || obj.no_city) {
                    root.weather = obj
                } else {
                    // parsing failed and there is no fresh data: keep the old data and mark it stale
                    root.weather = Object.assign({}, root.weather, { stale: true, error: obj.error || "",
                        error_kind: obj.error_kind, error_code: obj.error_code, retry_ts: obj.retry_ts })
                }
                root.readError = ""
                // Take the city from the script if the widget has none, or if travel mode changed it.
                // Assigned after weather, so that onCityUrlChanged sees the same city and does not change it again.
                if (obj.city && (Plasmoid.configuration.cityUrl === ""
                                 || (Plasmoid.configuration.autoLocation && obj.city !== Plasmoid.configuration.cityUrl)))
                    Plasmoid.configuration.cityUrl = obj.city
                root.maintain()
            } catch (e) {
                root.readError = root.tr("nodata")
            }
        }
    }

    P5Support.DataSource {
        id: alertsReader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            var out = data["stdout"] || ""
            try {
                root.alertsRaw = out.length > 0 ? JSON.parse(out) : null
            } catch (e) {
                root.alertsRaw = null
            }
            root.alertsTick = Date.now()
            root.notifyNew()
        }
    }

    P5Support.DataSource {
        id: verifyReader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            var out = data["stdout"] || ""
            var v = null
            try { v = out.length > 0 ? JSON.parse(out) : null } catch (e) { v = null }
            root.verifyRaw = v
            // On the first read the widget takes the state of the switches from the script, since consent may have been
            // given on the command line. After that the widget passes its settings to the script.
            if (!root.verifyAdopted && v && v.enabled !== undefined) {
                root.verifyAdopted = true
                if (Plasmoid.configuration.verifyEnabled !== v.enabled) Plasmoid.configuration.verifyEnabled = v.enabled
                if (Plasmoid.configuration.verifyModels !== v.models) Plasmoid.configuration.verifyModels = v.models
                if (v.national_on !== undefined) Plasmoid.configuration.national = v.national_on
            }
        }
    }

    // ---- new widget version (version.json): a notification, then the button in the window (UpdateRow.qml) ----
    property var versionRaw: null
    readonly property bool offerUpdates: Plasmoid.configuration.checkUpdates && runScript.inHome
    readonly property string newVersion: offerUpdates && versionRaw && !S.newerVersion(versionRaw.installed, Plasmoid.metaData.version)
        && S.newerVersion(versionRaw.latest, Plasmoid.metaData.version)
        ? versionRaw.latest : ""
    property double lastVersionKick: 0
    // Weekly check, only if enabled. The script decides whether it is due; it is asked once an hour at most.
    function checkVersion() {
        var now = Date.now()
        if (!offerUpdates || Math.abs(now - lastVersionKick) < 3600000) return
        lastVersionKick = now
        if (versionRaw && now / 1000 < versionRaw.next_ts && versionRaw.next_ts <= now / 1000 + 7 * 86400) return
        versionChecker.connectSource(unique("timeout 60 nice -n 10 " + runScript.cmd + " --check-version scheduled"))
    }
    // The weekly check is off until the user agrees. The question comes once as a notification, after the first weather
    // data; if it is missed, it stays in the widget window until answered.
    readonly property bool askUpdates: runScript.inHome && !Plasmoid.configuration.checkUpdates
        && Plasmoid.configuration.updatesAsk < 2 && weather !== null && !weather.no_city
    function answerUpdates(yes) {
        Plasmoid.configuration.updatesAsk = 2
        Plasmoid.configuration.checkUpdates = yes
    }
    onAskUpdatesChanged: Qt.callLater(notifyAsk)  // later: it changes a setting that askUpdates depends on
    function notifyAsk() {
        if (!askUpdates || Plasmoid.configuration.updatesAsk !== 0) return
        Plasmoid.configuration.updatesAsk = 1
        var n = askNotif.createObject(root, { text: esc(tr("upd_ask_text")) })
        if (n) n.sendEvent()
    }
    Component {
        id: askNotif
        Notification {
            componentName: "plasma_workspace"
            eventId: "notification"
            title: root.tr("upd_ask")
            iconName: "system-software-update"
            autoDelete: true
            defaultAction: NotificationAction { label: root.tr("ver_show"); onActivated: root.expanded = true }
            actions: [
                NotificationAction { label: root.tr("upd_yes"); onActivated: root.answerUpdates(true) },
                NotificationAction { label: root.tr("upd_no"); onActivated: root.answerUpdates(false) }
            ]
        }
    }
    // one notification per version; installing is always up to the user
    function notifyVersion() {
        if (newVersion === "" || Plasmoid.configuration.versionSeen === newVersion) return
        Plasmoid.configuration.versionSeen = newVersion
        var n = versionNotif.createObject(root, { text: esc(tr("ver_new").replace("{v}", newVersion)) })
        if (n) n.sendEvent()
    }
    Component {
        id: versionNotif
        Notification {
            componentName: "plasma_workspace"
            eventId: "notification"
            title: "MeteoMosaic"
            iconName: "system-software-update"
            autoDelete: true
            defaultAction: NotificationAction { label: root.tr("ver_show"); onActivated: root.expanded = true }
            actions: [NotificationAction { label: root.tr("ver_show"); onActivated: root.expanded = true }]
        }
    }
    Connections {
        target: Plasmoid.configuration
        function onCheckUpdatesChanged() {
            Plasmoid.configuration.updatesAsk = 2  // the checkbox in the settings is an answer too
            root.lastVersionKick = 0
            root.checkVersion()
            root.notifyVersion()
        }
    }
    P5Support.DataSource {
        id: versionChecker
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            root.read(versionReader, root.versionCmd)
        }
    }
    P5Support.DataSource {
        id: versionReader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            try { root.versionRaw = JSON.parse(data["stdout"] || "null") } catch (e) { root.versionRaw = null }
            root.notifyVersion()
        }
    }

    // ---- alert texts (in the widget's language) ----
    function alertTitle(a) {
        switch (a.kind) {
        case "official": return a.title || tr("al_official")
        case "quake": return tr("al_quake").replace("{m}", a.mag).replace("{km}", a.km)
        case "wind": return tr("al_wind").replace("{v}", S.wind(a.v, units.wind, lang))
        case "heat": return tr("al_heat").replace("{v}", S.temp(a.v, units.temp))
        case "frost": return tr("al_frost").replace("{v}", S.temp(a.v, units.temp))
        case "swing": return tr(a.v >= 0 ? "al_up" : "al_down")
                         .replace("{v}", Math.round(Math.abs(a.v) * (units.temp === "f" ? 1.8 : 1)) + "°")
        case "rain": return tr("al_rain")
        case "snow": return tr("al_snow")
        }
        return tr("al_official")
    }
    function alertBody(a) {
        if (a.kind === "official") return a.text || ""
        if (a.kind === "quake") return a.place || ""
        var d = dayLabel(a.date)
        function t(x) { return S.temp(x, units.temp) }
        switch (a.kind) {
        case "swing": return d + ": " + t(a.t0) + " → " + t(a.t1)
        case "wind": return d + ": " + tr("wind").toLowerCase() + " " + S.wind(a.w, units.wind, lang)
                            + (a.g ? ", " + tr("gusts") + " " + S.wind(a.g, units.wind, lang) : "")
        case "heat":
        case "frost": return d + ": " + t(a.hi) + " / " + t(a.lo)
        }
        return d
    }
    function alertSource(a) {
        if (a.source === "cap") return a.org || tr("al_official")
        if (a.source === "dwd") return "Deutscher Wetterdienst"
        return a.source === "meteoalarm" ? "MeteoAlarm" : (a.source === "usgs" ? "USGS" : tr("al_src_fc"))
    }
    // short title: event type in the widget's language if known, otherwise the source's title
    function alertHead(a) {
        if (a.kind === "official" && a.etype) {
            var t = tr("ev_" + a.etype)
            if (t && t !== "ev_" + a.etype) return t
        }
        return alertTitle(a)
    }
    // level colour from the theme: 1 yellow, 2 orange, 3 red
    function levelColor(l) {
        if (l >= 3) return Kirigami.Theme.negativeTextColor
        if (l === 2) return Qt.tint(Kirigami.Theme.neutralTextColor, Qt.alpha(Kirigami.Theme.negativeTextColor, 0.45))
        return Kirigami.Theme.neutralTextColor
    }
    function alertIcon(a) {
        var m = { wind: "weather-clouds-wind", snow: "weather-snow", thunder: "weather-storm", fog: "weather-fog",
                  heat: "weather-clear", cold: "weather-freezing-rain", coastal: "weather-many-clouds-wind",
                  fire: "weather-clear", avalanche: "weather-snow", rain: "weather-showers", flood: "weather-showers",
                  rainflood: "weather-showers", frost: "weather-snow-scattered", swing: "temperature-normal",
                  quake: "globe" }
        var k = a.kind === "official" ? a.etype : a.kind
        return m[k] ? m[k] + "-symbolic" : "dialog-warning"
    }
    // moment for "from … until …": time only for today, "tomorrow HH:MM", otherwise with the date
    function alertTime(ts) {
        var d = cityDate(ts * 1000)
        var hm = d.toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm")
        var iso = isoDate(d), t = cityDate(slowTick)
        if (iso === isoDate(t)) return hm
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("al_tomorrow") + " " + hm
        return d.toLocaleDateString(Qt.locale(S.localeOf(lang)), "d MMM") + " " + hm
    }
    function alertWhen(a) {
        if (a.kind === "quake") return a.start ? ageText(a.start) : ""
        if (a.date) return dayLabel(a.date)
        var now = slowTick / 1000
        if (a.start && a.start > now)
            return a.end ? tr("al_from_to").replace("{a}", alertTime(a.start)).replace("{b}", alertTime(a.end))
                         : tr("al_from").replace("{a}", alertTime(a.start))
        return a.end ? tr("al_until").replace("{b}", alertTime(a.end)) : ""
    }
    // start of the hour in the city's time zone; the computer's own zone also covers daylight saving changes
    function hourTs(date, hour, minute) {
        var p = date.split("-")
        if (cityShift !== 0)
            return Date.UTC(+p[0], +p[1] - 1, +p[2], hour, minute || 0) / 1000 - weather.utc_offset
        return new Date(+p[0], +p[1] - 1, +p[2], hour, minute || 0).getTime() / 1000
    }
    // alert in one line, as in the window: event type · level (· when)
    function alertLine(a, withTime) {
        var s = alertHead(a) + " · " + tr("lvl" + Math.max(1, Math.min(3, a.level || 1)))
        var w = withTime ? alertWhen(a) : ""
        return w ? s + " · " + w : s
    }
    // text not in the widget's language: noted next to the source
    function alertLangNote(a) {
        if (!a.tlang || a.kind !== "official") return ""
        var want = ({ ua: "uk", cn: "zh" })[lang] || lang
        return a.tlang.indexOf(want) === 0 ? "" : tr("al_nolang")
    }
    // details of an official alert: the source's title if it differs from the short one, then the text
    function alertDetailText(a) {
        var t = alertBody(a)
        return a.kind === "official" && a.title && a.title !== alertHead(a) ? a.title + (t ? "\n" + t : "") : t
    }
    function alertSourceText(a) {
        var n = alertLangNote(a)
        return alertSource(a) + (n ? " · " + n : "")
    }
    // alerts with a time span, for the ribbons under the hourly strip (earthquakes excluded)
    readonly property var stripAlerts: alerts.filter(function (a) {
        return a.kind !== "quake" && a.start && a.end
    }).slice(0, 3)

    // KDE notification about new alerts, once per alert (ids are stored in the settings)
    Component {
        id: notifComp
        Notification {
            componentName: "plasma_workspace"
            eventId: "notification"
            autoDelete: true
        }
    }
    function notifyNew() {
        if (!Plasmoid.configuration.alertNotify || alerts.length === 0) return
        var seen
        try { seen = JSON.parse(Plasmoid.configuration.alertsSeen || "[]") } catch (e) { seen = [] }
        if (!Array.isArray(seen)) seen = []
        var fresh = alerts.filter(function (a) { return seen.indexOf(a.id) < 0 })
        if (fresh.length === 0) return
        fresh.slice(0, 3).forEach(function (a) {
            var n = notifComp.createObject(root, {
                title: esc(alertLine(a, true)),
                text: esc((a.kind === "official" ? (alertBody(a).slice(0, 200)) : alertBody(a)) + " · " + alertSource(a)),
                iconName: a.kind === "quake" ? "globe" : "dialog-warning",
                urgency: a.level >= 3 ? Notification.CriticalUrgency : Notification.NormalUrgency
            })
            if (n) n.sendEvent()
        })
        fresh.forEach(function (a) { seen.push(a.id) })
        Plasmoid.configuration.alertsSeen = JSON.stringify(seen.slice(-100))
    }

    // alert sources from the settings → script (stored in config.json, alerts recalculated)
    readonly property string alertSources: {
        var l = []
        if (Plasmoid.configuration.alertOfficial) l.push("ma")
        if (Plasmoid.configuration.alertQuake) l.push("quake")
        if (Plasmoid.configuration.alertForecast) l.push("fc")
        return l.length ? l.join(",") : "none"
    }
    // consent to send coordinates to NWS (USA only), passed to the script at once
    readonly property bool alertPrecise: Plasmoid.configuration.alertPrecise
    onAlertPreciseChanged: {
        if (!ready) return
        run(script + " --alert-precise=" + (alertPrecise ? "1" : "0"))
    }
    // travel mode: when enabled, detect the place at once and update
    readonly property bool autoLocation: Plasmoid.configuration.autoLocation
    onAutoLocationChanged: {
        if (!ready) return
        if (autoLocation) Qt.callLater(applyPlace)
        else run(script + " --auto-location=0")
    }
    // line under the title: where the place was detected, or that nothing was found
    readonly property string locationLine: {
        var l = hasData && autoLocation ? weather.location : null
        if (!l) return ""
        // another city is open: it was not detected by IP, so the line would be wrong
        if (l.found) return l.city !== weather.city ? "" : "📍 " + tr("loc_by_ip").replace("{p}", l.place || weather.place || "")
        return "📍 " + tr("loc_nf").replace("{n}", l.name || "?")
    }

    // accuracy check and consent to Open-Meteo requests, passed to the script at once
    readonly property string verifyArgs: " --verify=" + (Plasmoid.configuration.verifyEnabled ? "1" : "0")
                                         + " --verify-models=" + (Plasmoid.configuration.verifyModels ? "1" : "0")
    onVerifyArgsChanged: {
        if (!ready) return  // the first read of verify.json also triggers this with the script's own values, which is harmless
        run(script + verifyArgs)
    }
    readonly property bool national: Plasmoid.configuration.national
    onNationalChanged: {
        if (!ready || (verifyRaw && verifyRaw.national_on === national)) return
        run(script + " --national=" + (national ? "1" : "0"))
    }
    // US city without consent: explain why there are no official alerts and offer to enable them
    readonly property bool needsConsent: alertsRaw !== null && weather !== null && alertsRaw.city === weather.city
        && alertsRaw.status !== undefined && alertsRaw.status.meteoalarm === "needs_coords"
        && !Plasmoid.configuration.alertPrecise && Plasmoid.configuration.alertOfficial
    onAlertSourcesChanged: {
        if (!ready) return
        run(script + " --alert-sources=" + shellQuote(alertSources))
    }

    // Schedule: checks every minute, and when data is read, whether an update is due. Outdated data is updated right
    // after resume or startup. Each installation has its own countdown, which spreads the load on the sites.
    function maintain() {
        if (!weather || busy || updating || !userLangs.ready) return  // the language is not final until the translations are read
        var now = Date.now()
        // language mismatch: retry at most every 10 minutes and not right after an error
        var recentError = weather.error_ts !== undefined && now / 1000 - weather.error_ts < 600
        if (weather.lang !== undefined && weather.lang !== lang && !recentError && now - lastLangKick > 600000) {
            lastLangKick = now
            run(script + " --lang=" + shellQuote(lang))
            return
        }
        if (weather.no_city) return  // nothing to update without a city
        var age = now / 1000 - (weather.updated_ts || 0)
        // the last failure was "offline", usually after resume: retry more often, this does not load the site
        var retry = weather.offline === true ? 120000 : 600000
        // travel mode is on but another city is open (e.g. saved by an earlier version): switch without waiting
        var l = autoLocation ? weather.location : null
        if (l && l.found && l.city !== weather.city && now - lastKick > retry) { update(); return }
        if (paused) return  // after a site failure wait until the time set by the script
        if ((age >= src.poll || age < -60) && now - lastKick > retry) update()
    }
    // A language change is applied at once. Script runs are queued by its lock, so with quick changes the last one wins.
    onLangChanged: {
        if (!ready || !userLangs.ready) return  // the user's language appears slightly after startup: this is not a change
        lastLangKick = Date.now()
        run(script + " --lang=" + shellQuote(lang))
    }

    // a city change in the settings: the script checks the page, stores the city and updates the data
    property bool ready: false
    Component.onCompleted: ready = true
    readonly property string cityUrl: Plasmoid.configuration.cityUrl
    onCityUrlChanged: {
        if (!ready || cityUrl === "" || (weather && cityUrl === weather.city)) return  // already selected in the script
        Qt.callLater(applyPlace)
    }
    // Called once after all the settings are saved, because the city and travel mode may change together. While travel
    // mode is on, the city always comes from the IP address, and one chosen by hand is not loaded.
    function applyPlace() {
        if (autoLocation) run(script + " --auto-location=1 && " + script)
        // the script recognizes the source by the key prefix ("om:…" for Open-Meteo, none for an rp5 page)
        else if (cityUrl !== "" && !(weather && cityUrl === weather.city))
            run(script + " --lang=" + shellQuote(lang) + " --city=" + shellQuote(cityUrl))
    }
    // "Refresh" button. The script would not reload fresh data (see "every" in Sources.js), so a note is shown instead
    // of an empty run.
    property bool freshNote: false
    Timer { id: freshTimer; interval: 4000; onTriggered: root.freshNote = false }
    function refreshNow() {
        if (hasData && !stale && weather.lang === lang && Date.now() / 1000 - weather.updated_ts < src.every) {
            freshNote = true
            freshTimer.restart()
            return
        }
        freshNote = false
        run(script + " --retry")
    }
    // pause after a failure: the script does not contact the site until retryTs; the button skips it once (--retry)
    readonly property real retryTs: stale && weather.retry_ts ? weather.retry_ts : 0
    readonly property bool paused: retryTs > 0 && retryTs * 1000 > alertsTick
    readonly property bool refreshBlocked: paused && (weather.manual_used === true || (weather.retry_after || 0) > 0)
    // why the last update failed: "rp5 answered with an error (503). Next attempt after 18:40."
    readonly property string failText: {
        if (scriptError !== "") return tr("err_script").replace("{e}", () => scriptError)
        if (!weather || !weather.stale) return ""
        var kind = weather.error_kind || "", out = []
        if (kind === "local") out.push(tr("err_script").replace("{e}", () => plain(weather.error || "")))
        else if (["offline", "timeout", "connect", "cert", "busy", "denied", "http", "parse"].indexOf(kind) >= 0)
            out.push(tr("err_" + kind).replace("{site}", src.title).replace("{code}", weather.error_code || ""))
        if (paused) out.push(tr("next_at").replace("{time}",
            new Date(retryTs * 1000).toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm")))
        return out.join(" ")
    }
    // The script crashed or was stopped, so it could not write the reason to data.json: last line of its output.
    property string scriptError: ""
    function plain(s) { return s.replace(/[<>&]/g, " ").slice(0, 200) }
    function checkScript(data) {
        var code = data["exit code"], err = (data["stderr"] || "").trim()
        if (code === 0 || code === 127 || /^error:/m.test(err)) scriptError = ""  // 127: see noPython
        else scriptError = plain(code === 124 ? "timeout" : err.split("\n").pop() || "exit code " + code)
    }
    // repeated failures of the source while online: offer Open-Meteo weather for the same place
    readonly property bool offerOpenMeteo: weather !== null && src.id !== "openmeteo" && weather.stale === true
        && weather.offline !== true && (weather.error_count || 0) >= 2
        && weather.lat !== undefined && weather.lat !== null

    compactRepresentation: MouseArea {
        id: compact
        // vertical panel: temperature under the icon; horizontal panel: to the right of it
        readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        readonly property real thickness: vertical ? width : height
        readonly property real iconSize: Math.max(Kirigami.Units.iconSizes.small,
                                                  Kirigami.Units.iconSizes.roundedIconSize(thickness * 0.85))
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded

        // what to show in the panel and in which font
        readonly property bool showIcon: Plasmoid.configuration.panelShow !== "temp"
        readonly property bool showTemp: Plasmoid.configuration.panelShow !== "icon"
        readonly property bool customFont: !Plasmoid.configuration.panelFontAuto
        // points → pixels; in a horizontal panel the font size is limited by the height, as for the clock
        readonly property int customPx: {
            var px = Math.round(Plasmoid.configuration.panelFontSize * 96 / 72)
            return Math.max(8, vertical || thickness <= 0 ? px : Math.min(px, Math.round(thickness * 0.8)))
        }

        Layout.minimumWidth: vertical ? 0 : (showIcon ? iconSize : 0) + (showTemp ? tempLabel.implicitWidth : 0)
                                            + Kirigami.Units.smallSpacing * (showIcon && showTemp ? 3 : 2)
        Layout.minimumHeight: vertical ? (showIcon ? iconSize : 0) + (showTemp ? tempLabel.implicitHeight : 0)
                                         + Kirigami.Units.smallSpacing : 0
        Layout.preferredWidth: Layout.minimumWidth
        Layout.preferredHeight: Layout.minimumHeight

        // alert mark: a small dot in the colour of the highest level (the list is sorted by level)
        Rectangle {
            visible: root.alerts.length > 0
            width: Math.max(6, Math.round(compact.iconSize * 0.22))
            height: width
            radius: width / 2
            color: root.alerts.length > 0 ? root.levelColor(root.alerts[0].level) : "transparent"
            border.width: 1
            border.color: Kirigami.Theme.backgroundColor
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.margins: 1
            z: 2
        }
        GridLayout {
            anchors.fill: parent
            columns: compact.vertical ? 1 : 2
            rowSpacing: 0
            columnSpacing: Kirigami.Units.smallSpacing
            WeatherIcon {
                visible: compact.showIcon
                source: root.hasData ? root.skyIcon : "weather-none-available"
                opacity: !compact.showTemp && root.stale ? 0.6 : 1
                Layout.preferredWidth: compact.iconSize
                Layout.preferredHeight: compact.iconSize
                Layout.alignment: !compact.showTemp ? Qt.AlignCenter
                    : compact.vertical ? Qt.AlignHCenter | Qt.AlignBottom : Qt.AlignVCenter | Qt.AlignRight
            }
            PlasmaComponents.Label {
                textFormat: Text.PlainText  // texts from the site are not interpreted as HTML
                id: tempLabel
                visible: compact.showTemp
                text: root.hasData ? S.temp(root.weather.current.temp, root.units.temp) : "—"
                font: compact.customFont
                    ? Qt.font({ family: Plasmoid.configuration.panelFontFamily || Kirigami.Theme.defaultFont.family,
                                weight: Plasmoid.configuration.panelFontWeight,
                                italic: Plasmoid.configuration.panelFontItalic,
                                pixelSize: compact.customPx })
                    : Qt.font({ family: Kirigami.Theme.defaultFont.family, bold: true,
                                pointSize: Kirigami.Theme.defaultFont.pointSize })
                opacity: root.stale ? 0.6 : 1
                // in a narrow vertical panel shrink the font so that the temperature fits
                fontSizeMode: compact.vertical ? Text.HorizontalFit : Text.FixedSize
                minimumPixelSize: 8
                horizontalAlignment: Text.AlignHCenter
                Layout.fillWidth: compact.vertical
                Layout.alignment: !compact.showIcon ? Qt.AlignCenter
                    : compact.vertical ? Qt.AlignHCenter | Qt.AlignTop : Qt.AlignVCenter | Qt.AlignLeft
            }
        }
    }

    fullRepresentation: ColumnLayout {
        // mirror the window according to the widget's language, not the system language
        LayoutMirroring.enabled: S.isRtl(root.lang)
        LayoutMirroring.childrenInherit: true
        // The window always has the size of its content and changes when the forecast is expanded.
        // On the desktop (adaptive) the user chooses the size: wider shows more hours, taller shows more days; the
        // maximum is the full content, so that no empty space remains.
        readonly property bool adaptive: Plasmoid.formFactor === PlasmaCore.Types.Planar
        readonly property real hourCellW: Kirigami.Units.gridUnit * 3
        readonly property real dayRowH: Kirigami.Units.gridUnit * 2.2
        readonly property real daysBaseH: dayRowH * 3  // height of the day list in the preferred size
        // wide enough for the longest labels in one line, even in a monospace font
        readonly property real baseW: Kirigami.Units.gridUnit * 23
        Layout.minimumWidth: baseW
        Layout.preferredWidth: baseW
        // without the hourly strip there is nothing to stretch: the maximum equals the minimum
        Layout.maximumWidth: adaptive && Plasmoid.configuration.showHourly
            ? baseW + Math.max(0, hourlyView.count - 8) * hourCellW
            : baseW
        Layout.minimumHeight: adaptive ? implicitHeight - daysBaseH : implicitHeight
        Layout.preferredHeight: implicitHeight
        Layout.maximumHeight: adaptive ? implicitHeight - daysBaseH + dayRowH * 7 : implicitHeight
        spacing: Kirigami.Units.smallSpacing

        id: fullRep

        // desktop look as on macOS: dimmed and desaturated, always or until hovered
        readonly property bool dimmedNow: adaptive
            && (Plasmoid.configuration.dimMode === "always"
                || (Plasmoid.configuration.dimMode === "hover"
                    && !deskHover.hovered))
        property real dimFrac: dimmedNow ? 1 : 0
        Behavior on dimFrac { NumberAnimation { duration: Kirigami.Units.longDuration * 2; easing.type: Easing.InOutSine } }
        // opacity applies to the background (the Plasma container frame), so the text stays sharp
        Binding {
            target: fullRep.deskContainer ? fullRep.deskContainer.background : null
            property: "opacity"
            value: 1 - Plasmoid.configuration.dimTransp / 100 * fullRep.dimFrac
            when: fullRep.deskContainer !== null && fullRep.adaptive
        }
        // the blurred backdrop is a separate element of the container and is faded in the same way
        Binding {
            target: fullRep.deskContainer && fullRep.deskContainer.background ? fullRep.deskContainer.background.maskItem : null
            property: "opacity"
            value: 1 - Plasmoid.configuration.dimTransp / 100 * fullRep.dimFrac
            when: fullRep.deskContainer !== null && fullRep.adaptive
        }
        layer.enabled: dimFrac > 0
        layer.effect: MultiEffect {
            saturation: -Plasmoid.configuration.dimDesat / 100 * fullRep.dimFrac
            brightness: -0.1 * fullRep.dimFrac
        }
        HoverHandler { id: deskHover }

        // The Plasma desktop container ignores Layout.maximum*, so the frame could be stretched beyond the content. Its
        // size is therefore clamped here.
        property var deskContainer: null
        function findContainer() {
            if (deskContainer || Plasmoid.formFactor !== PlasmaCore.Types.Planar) return
            let c = fullRep.parent
            while (c && c.editModeCondition === undefined) c = c.parent
            deskContainer = c
        }
        // the parent appears after creation, so the container is looked up with a delay
        Component.onCompleted: clampTimer.restart()
        Connections {
            target: fullRep.deskContainer
            ignoreUnknownSignals: true
            function onWidthChanged() { clampTimer.restart() }
            function onHeightChanged() { clampTimer.restart() }
        }
        onImplicitHeightChanged: if (adaptive) clampTimer.restart()
        Layout.onMaximumWidthChanged: if (adaptive) clampTimer.restart()
        Layout.onMaximumHeightChanged: if (adaptive) clampTimer.restart()
        Timer {
            id: clampTimer
            interval: 300  // waits until resizing ends instead of correcting the frame at every pixel
            onTriggered: {
                fullRep.findContainer()
                const c = fullRep.deskContainer
                if (!c) return
                const maxW = Math.ceil(fullRep.Layout.maximumWidth + (c.leftPadding || 0) + (c.rightPadding || 0))
                const maxH = Math.ceil(fullRep.Layout.maximumHeight + (c.topPadding || 0) + (c.bottomPadding || 0))
                if (c.width > maxW + 1) c.width = maxW
                if (c.height > maxH + 1) c.height = maxH
            }
        }

        // title
        RowLayout {
            Layout.fillWidth: true
            WText {
                textFormat: Text.PlainText  // texts from the site are not interpreted as HTML
                id: placeLabel
                readonly property string place: root.hasData && root.weather.place ? root.weather.place : "MeteoMosaic"
                // the region is shown only if it fits: the city name matters more
                text: placeFull.advanceWidth <= width ? placeFull.text : place
                TextMetrics {
                    id: placeFull
                    font: placeLabel.font
                    text: placeLabel.place + (root.hasData && root.weather.place && root.weather.region ? ", " + root.weather.region : "")
                }
                font.bold: true
                font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.2
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            WText {
                textFormat: Text.PlainText
                visible: root.freshNote
                text: root.tr("fresh")
                opacity: 0.7
                font.pointSize: Kirigami.Theme.smallFont.pointSize
            }
            PlasmaComponents.BusyIndicator {
                running: root.busy
                visible: root.busy
                Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
                Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
            }
            PlasmaComponents.ToolButton {
                icon.name: "view-refresh"
                enabled: !root.busy && !root.refreshBlocked
                onClicked: root.refreshNow()
                QQC2.ToolTip.text: root.tr("refresh")
                QQC2.ToolTip.visible: hovered
            }
            // opens the settings directly from the window, as in the Plasma calendar
            PlasmaComponents.ToolButton {
                icon.name: "configure"
                Accessible.name: root.tr("settings")
                onClicked: Plasmoid.internalAction("configure").trigger()
                QQC2.ToolTip.text: root.tr("settings")
                QQC2.ToolTip.visible: hovered
            }
        }

        WText {
            textFormat: Text.PlainText
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            visible: root.locationLine !== ""
            text: root.locationLine
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
        }

        // messages
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: !root.noCity && (root.stale || root.scriptError !== "" || root.readError !== "" || root.cityError !== "" || !root.hasData)
            type: Kirigami.MessageType.Warning
            text: root.cityError !== "" ? root.cityError
                  : !root.hasData ? root.tr("nodata") + ". " + (root.failText !== "" ? root.failText : root.tr("nodata_hint"))
                  : root.stale || root.scriptError !== "" ? root.tr("stale").replace("{time}", root.updateTime(root.weather.updated_ts))
                                 + (root.failText !== "" ? ". " + root.failText : "")
                                 + (root.offerOpenMeteo ? " " + root.tr("om_fb_note") : "")
                  : root.readError
            actions: [
                Kirigami.Action {
                    visible: root.offerOpenMeteo
                    text: root.tr("om_fb")
                    icon.name: "weather-few-clouds"
                    onTriggered: Plasmoid.configuration.cityUrl = "om:" + root.weather.lat.toFixed(2)
                                                                  + "," + root.weather.lon.toFixed(2)
                }
            ]
        }

        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: userLangs.noPython
            type: Kirigami.MessageType.Error
            text: root.tr("no_python")
        }

        // no city chosen: offer to open the settings
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: root.noCity
            type: Kirigami.MessageType.Information
            text: root.tr("no_city")
            actions: [
                Kirigami.Action {
                    text: root.tr("no_city_btn")
                    icon.name: "configure"
                    onTriggered: Plasmoid.internalAction("configure").trigger()
                }
            ]
        }

        // USA: official alerts need consent to send coordinates
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: root.needsConsent
            type: Kirigami.MessageType.Information
            text: root.tr("al_us_need")
            actions: [
                Kirigami.Action {
                    text: root.tr("al_us_allow")
                    icon.name: "dialog-ok"
                    onTriggered: Plasmoid.configuration.alertPrecise = true
                }
            ]
        }

        // alerts (official, earthquakes, sharp changes in the forecast)
        Repeater {
            // alerts without a ribbon under the hourly strip; red ones are always shown here as well
            model: root.alerts.filter(function (a) {
                return a.level >= 3 || hourlyView.ribbonAlerts.indexOf(a) < 0
            }).slice(0, 3)
            delegate: ColumnLayout {
                id: card
                required property var modelData
                required property int index
                property bool open: false
                readonly property color accent: root.levelColor(modelData.level)
                Layout.fillWidth: true
                spacing: Kirigami.Units.smallSpacing
                Kirigami.Separator { Layout.fillWidth: true; visible: card.index === 0; opacity: 0.6 }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.smallSpacing
                    Kirigami.Icon {
                        source: root.alertIcon(card.modelData)
                        color: card.accent
                        isMask: true
                        fallback: "dialog-warning"
                        Layout.preferredWidth: Kirigami.Units.iconSizes.medium * 0.875
                        Layout.preferredHeight: Kirigami.Units.iconSizes.medium * 0.875
                    }
                    WText {
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        // "Wind · yellow": event type in bold, level in its colour; elided only if there is not enough
                        // space
                        text: root.alertHead(card.modelData)
                        font.bold: true
                        Layout.preferredWidth: implicitWidth
                        Layout.minimumWidth: Math.min(implicitWidth, Kirigami.Units.gridUnit * 4)
                    }
                    WText {
                        textFormat: Text.PlainText
                        text: "· " + root.tr("lvl" + Math.max(1, Math.min(3, card.modelData.level)))
                        color: card.accent
                    }
                    Item { Layout.fillWidth: true; Layout.minimumWidth: 0 }
                    WText {
                        textFormat: Text.PlainText
                        text: root.alertWhen(card.modelData)
                        elide: Text.ElideRight
                        Layout.preferredWidth: implicitWidth
                        Layout.minimumWidth: Math.min(implicitWidth, Kirigami.Units.gridUnit * 4)
                        opacity: 0.7
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                    }
                    Kirigami.Icon {
                        source: "arrow-down"
                        Layout.preferredWidth: Kirigami.Units.iconSizes.small * 0.75
                        Layout.preferredHeight: Kirigami.Units.iconSizes.small * 0.75
                        opacity: 0.6
                        rotation: 180 * cardDetails.openFrac
                    }
                    TapHandler { onTapped: card.open = !card.open }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                }
                AlertDetails {
                    id: cardDetails
                                    open: card.open
                                    Layout.leftMargin: Kirigami.Units.iconSizes.medium * 0.875 + Kirigami.Units.smallSpacing
                    Layout.fillWidth: true
                    body: root.alertDetailText(card.modelData)
                    source: root.alertSourceText(card.modelData)
                    url: card.modelData.url || ""
                    linkLabel: root.tr("al_details")
                    duration: root.foldMs
                }
                Kirigami.Separator { Layout.fillWidth: true; opacity: 0.6 }
            }
        }

        // current weather
        CurrentCard {
            Layout.fillWidth: true
            visible: root.hasData
            cur: root.hasData ? root.weather.current : ({})
            units: root.units
            lang: root.lang
            skyText: root.skyText
            skyIcon: root.skyIcon
            fogTip: root.fogTip
            updated: root.hasData ? root.updateTime(root.weather.updated_ts) : ""
            src: root.src
            hour: hourlyView.next
            nationalToday: root.nationalToday
            sourceUrl: root.hasData && /^https:\/\/[^\s"<>]+$/.test(root.weather.source_url || "") ? root.weather.source_url : root.src.site
            tr: root.tr
        }

        // hourly forecast for the next 24 hours; the mouse wheel scrolls it horizontally
        ListView {
            id: hourlyView
            Layout.fillWidth: true
            Layout.preferredWidth: Kirigami.Units.gridUnit * 20
            Layout.preferredHeight: Kirigami.Units.gridUnit * 5.2 + rainHeight + ribbonsHeight
            visible: root.hasData && count > 0 && Plasmoid.configuration.showHourly
            orientation: ListView.Horizontal
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            spacing: 0
            property string openAlert: ""  // id of the alert whose details are open below the strip
            property bool openShort: false  // its ribbon had no room for the level and time: the details repeat them
            readonly property real cellW: width / (fullRep.adaptive
                ? Math.max(1, Math.min(count, Math.floor(width / fullRep.hourCellW))) : 8)
            readonly property real ribbonH: Math.ceil(ribbonMetrics.height) + 4
            // precipitation bars with numbers; the row is hidden when no hour of the strip has any
            readonly property bool rainy: model.some(function (x) { return !!x.precip && x.amount > 0 })
            readonly property real barH: Math.round(Kirigami.Units.gridUnit * 1.5)
            readonly property real rainHeight: rainy ? barH + Math.ceil(ribbonMetrics.height) + 4 : 0
            readonly property real ribbonsHeight: ribbonAlerts.length * (ribbonH + 3)
            // first and last hour cells covered by an alert, -1 if it is outside the strip
            function spanOf(alert) {
                var cells = model, a = -1, b = -1
                var len = 3600 * Math.max(1, Plasmoid.configuration.hourStep || 1)
                for (var i = 0; i < cells.length; i++) {
                    var t0 = root.hourTs(cells[i].date, cells[i].hour, cells[i].minute)
                    if (alert.start < t0 + len && alert.end > t0) {
                        if (a < 0) a = i
                        b = i
                    }
                }
                return [a, b]
            }
            readonly property var ribbonAlerts: Plasmoid.configuration.showHourly
                ? root.stripAlerts.filter(function (a) { return spanOf(a)[0] >= 0 }) : []
            FontMetrics { id: ribbonMetrics; font: Kirigami.Theme.smallFont }
            // hours from now on; next is the current one, since the 16:00 cell contains precipitation from 15 to 16
            readonly property var next: {
                if (!root.hasData || !root.weather.hourly) return null
                var c = root.cityDate(root.slowTick), t = root.isoDate(c), m = c.getHours() * 60 + c.getMinutes()
                return root.weather.hourly.filter(function (x) { return x.date > t || (x.date === t && x.hour * 60 + (x.minute || 0) > m) })[0] || null
            }
            model: {
                if (!root.hasData || !root.weather.hourly) return []
                var now = root.cityDate(root.slowTick)
                var today = root.isoDate(now), h = now.getHours()
                var step = Math.max(1, Plasmoid.configuration.hourStep || 1), prev = ""
                return root.weather.hourly.filter(function (x) {
                    return x.date > today || (x.date === today && x.hour >= h)
                }).filter(function (x, i) { return i % step === 0 })
                  .map(function (x) {  // newDay: first cell or a new date, labelled with the day
                      var r = { date: x.date, hour: x.hour, minute: x.minute || 0, temp: x.temp, icon: x.icon, precip: x.precip,
                                amount: x.amount, amount_unit: x.amount_unit, chance: x.chance,
                                wind: x.wind, wind_dir: x.wind_dir, wind_deg: x.wind_deg, newDay: x.date !== prev }
                      prev = x.date
                      return r
                  })
            }
            WheelHandler {
                acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
                onWheel: event => {
                    var d = event.angleDelta.y !== 0 ? event.angleDelta.y : event.angleDelta.x
                    // when mirrored, the strip starts on the right: bounds from originX, reversed direction
                    var sign = hourlyView.effectiveLayoutDirection === Qt.RightToLeft ? -1 : 1
                    hourlyView.contentX = Math.max(hourlyView.originX,
                                          Math.min(hourlyView.originX + hourlyView.contentWidth - hourlyView.width,
                                                   hourlyView.contentX - sign * d / 2))
                }
            }
            delegate: ColumnLayout {
                id: hourCell
                required property var modelData
                required property int index
                // the precipitation tooltip covers the whole cell except the wind, which has its own
                HoverHandler { id: hourHover }
                QQC2.ToolTip.visible: hourHover.hovered && !windHover.hovered
                QQC2.ToolTip.delay: 300
                QQC2.ToolTip.text: S.precipTip(modelData.precip || "", modelData, root.units.temp, root.lang,
                                               root.src.chance ? "" : "Open-Meteo")
                // exactly 8 hours in the panel window, scroll for the rest
                width: hourlyView.cellW
                height: hourlyView.height - hourlyView.ribbonsHeight
                spacing: 2
                WText {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignLeft
                    // the first cell of a new day shows the day, the others the hour
                    text: modelData.newDay
                          ? root.dayLabel(modelData.date) : ""
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    font.bold: true
                    opacity: 0.8
                }
                WText {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignHCenter
                    text: (modelData.hour < 10 ? "0" : "") + modelData.hour + (modelData.minute ? ":" + modelData.minute : ":00")
                    opacity: 0.7
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                }
                WeatherIcon {
                    source: modelData.icon
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
                    Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
                }
                WText {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignHCenter
                    text: S.temp(modelData.temp, root.units.temp)
                    font.bold: true
                }
                // precipitation per hour: a bar and the number, a dash when dry; nothing if the amount is unknown
                Item {
                    visible: hourlyView.rainy
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: Math.round(hourlyView.cellW * 0.5)
                    Layout.preferredHeight: hourlyView.barH
                    Rectangle {
                        anchors.bottom: parent.bottom
                        width: parent.width
                        height: 1
                        color: Kirigami.Theme.textColor
                        opacity: 0.15
                    }
                    Rectangle {
                        anchors.bottom: parent.bottom
                        width: parent.width
                        height: Math.round(parent.height * S.precipBar(modelData.precip ? modelData.amount : 0))
                        topLeftRadius: Math.min(3, height)
                        topRightRadius: topLeftRadius
                        color: Kirigami.Theme.highlightColor
                    }
                }
                WText {
                    visible: hourlyView.rainy
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredHeight: Math.ceil(ribbonMetrics.height)
                    text: modelData.precip ? S.precipNumber(modelData.amount, modelData.amount_unit, root.units.temp, root.lang) : "–"
                    opacity: modelData.precip ? 0.85 : 0.35
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                }
                // wind: direction arrow (calm: ring with a dot, no direction: "≋"), details in the tooltip
                Item {
                    id: windMark
                    readonly property bool calm: S.isCalm(modelData.wind, modelData.wind_dir, modelData.wind_deg)
                    readonly property bool known: calm || (modelData.wind !== null && modelData.wind !== undefined)
                    readonly property bool hasDeg: typeof modelData.wind_deg === "number"
                    Layout.alignment: Qt.AlignHCenter
                    visible: known
                    Layout.preferredWidth: Kirigami.Units.iconSizes.small
                    Layout.preferredHeight: Kirigami.Units.iconSizes.small
                    opacity: windHover.hovered ? 1 : 0.8
                    WindArrow {
                        anchors.centerIn: parent
                        visible: windMark.hasDeg && !windMark.calm
                        deg: windMark.hasDeg ? modelData.wind_deg : 0
                    }
                    CalmMark { anchors.centerIn: parent; visible: windMark.calm }
                    WText {
                        anchors.centerIn: parent
                        visible: !windMark.hasDeg && !windMark.calm
                        textFormat: Text.PlainText
                        text: "≋"
                    }
                    HoverHandler { id: windHover; cursorShape: Qt.PointingHandCursor }
                    QQC2.ToolTip.visible: windHover.hovered && windMark.known
                    QQC2.ToolTip.delay: 200
                    QQC2.ToolTip.text: !windMark.known ? "" : windMark.calm ? root.tr("wind") + ": " + root.tr("calm") :
                        root.tr("wind") + ": " + (modelData.wind_dir ? modelData.wind_dir + ", " : "")
                        + S.wind(modelData.wind, root.units.wind, root.lang)
                        + (root.units.wind === "ms" ? "" : " (" + S.wind(modelData.wind, "ms", root.lang) + ")")
                }
            }

            // Alert ribbons under the hours an alert covers, labelled with its icon and type. They lie above the
            // scrolled content, so the label stays visible while the strip is scrolled; a click opens the alert's details
            // below the strip, so the ribbon stays under the pointer.
            Repeater {
                model: hourlyView.ribbonAlerts
                delegate: Item {
                    id: ribbon
                    required property var modelData
                    required property int index
                    readonly property bool rtl: hourlyView.effectiveLayoutDirection === Qt.RightToLeft
                    readonly property var span: hourlyView.spanOf(modelData)
                    readonly property real scrolled: rtl ? -hourlyView.contentX - hourlyView.width
                                                         : hourlyView.contentX - hourlyView.originX
                    // visible part, measured from the side the strip starts on
                    readonly property real rawFrom: span[0] * hourlyView.cellW - scrolled + 1
                    readonly property real rawTo: (span[1] + 1) * hourlyView.cellW - scrolled - 1
                    // covered hours are scrolled out of view: only a label at the edge they are behind
                    readonly property bool later: rawFrom > hourlyView.width - 20
                    readonly property bool earlier: rawTo < 20
                    readonly property real labelW: Math.min(hourlyView.width, hourlyView.ribbonH + Kirigami.Units.smallSpacing * 3
                                                            + ribbonMetrics.advanceWidth(label) + 4)
                    readonly property real from: later ? hourlyView.width - labelW : earlier ? 0 : Math.max(0, rawFrom)
                    readonly property real to: later ? hourlyView.width : earlier ? labelW : Math.min(hourlyView.width, rawTo)
                    // the longest label that fits
                    readonly property string label: {
                        var a = modelData, head = root.alertHead(a), w = root.alertWhen(a)
                        if (later) return head + " · " + w + " ›"
                        if (earlier) return "‹ " + head
                        var room = Math.min(hourlyView.width, rawTo) - Math.max(0, rawFrom) - hourlyView.ribbonH - 16
                        var all = [root.alertLine(a, true), head + " · " + w, head]
                        for (var i = 0; i < 2; i++) if (ribbonMetrics.advanceWidth(all[i]) <= room) return all[i]
                        return head
                    }
                    readonly property color accent: root.levelColor(modelData.level)
                    readonly property bool open: hourlyView.openAlert === modelData.id
                    parent: hourlyView
                    visible: span[0] >= 0
                    x: rtl ? hourlyView.width - to : from
                    y: hourlyView.height - hourlyView.ribbonsHeight + 3 + index * (hourlyView.ribbonH + 3)
                    width: Math.max(0, to - from)
                    height: hourlyView.ribbonH
                    clip: true
                    Rectangle {
                        // square edge where the alert continues beyond the visible hours
                        readonly property bool cutStart: ribbon.span[0] * hourlyView.cellW < ribbon.scrolled - 1
                        readonly property bool cutEnd: (ribbon.span[1] + 1) * hourlyView.cellW - ribbon.scrolled > hourlyView.width + 1
                        anchors.fill: parent
                        anchors.leftMargin: (ribbon.rtl ? cutEnd : cutStart) ? -radius : 0
                        anchors.rightMargin: (ribbon.rtl ? cutStart : cutEnd) ? -radius : 0
                        radius: Kirigami.Units.cornerRadius
                        opacity: ribbon.later || ribbon.earlier ? 0.6 : 1
                        color: Qt.alpha(ribbon.accent, ribbonHover.hovered || ribbon.open ? 0.28 : 0.16)
                    }
                    RowLayout {
                        anchors.centerIn: parent
                        width: Math.min(implicitWidth, parent.width - 4)
                        spacing: Kirigami.Units.smallSpacing
                        Kirigami.Icon {
                            source: root.alertIcon(ribbon.modelData)
                            color: ribbon.accent
                            isMask: true
                            fallback: "dialog-warning"
                            Layout.preferredWidth: ribbon.height - 4
                            Layout.preferredHeight: ribbon.height - 4
                        }
                        WText {
                            textFormat: Text.PlainText
                            Layout.fillWidth: true
                            text: ribbon.label
                            elide: Text.ElideRight
                            color: ribbon.accent
                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                        }
                    }
                    HoverHandler { id: ribbonHover; cursorShape: Qt.PointingHandCursor }
                    TapHandler {
                        onTapped: {
                            if (!ribbon.open) hourlyView.openShort = ribbon.label !== root.alertLine(ribbon.modelData, true)
                            hourlyView.openAlert = ribbon.open ? "" : ribbon.modelData.id
                        }
                    }
                    QQC2.ToolTip.visible: ribbonHover.hovered && !ribbon.open
                    QQC2.ToolTip.delay: 300
                    QQC2.ToolTip.text: root.alertLine(modelData, true)
                }
            }
        }

        Repeater {
            model: hourlyView.ribbonAlerts
            delegate: AlertDetails {
                required property var modelData
                open: hourlyView.openAlert === modelData.id
                Layout.fillWidth: true
                Layout.leftMargin: Kirigami.Units.smallSpacing
                body: (hourlyView.openShort ? root.alertLine(modelData, true) + "\n" : "") + root.alertDetailText(modelData)
                source: root.alertSourceText(modelData)
                url: modelData.url || ""
                linkLabel: root.tr("al_details")
                duration: root.foldMs
            }
        }

        // tomorrow; the arrow expands the 7-day forecast below the card
        TomorrowHint {
            Layout.fillWidth: true
            Layout.topMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
            visible: root.tomorrowCard !== null
            hint: root.tomorrowCard
            accuracy: root.tomorrowAccuracy
            national: root.tomorrowNational
            lang: root.lang
            tempUnit: root.units.temp
            tr: root.tr
            levelColor: root.levelColor
            foldable: !fullRep.adaptive
            foldFrac: daysBox.openFrac
            onToggled: root.showForecast = !root.showForecast
        }

        // without the "Tomorrow" card an ordinary button opens the day list
        PlasmaComponents.Button {
            Layout.fillWidth: true
            visible: root.hasData && !fullRep.adaptive && root.tomorrowCard === null
            flat: true
            icon.name: root.showForecast ? "arrow-up" : "arrow-down"
            text: root.showForecast ? root.tr("collapse") : root.tr("forecast")
            onClicked: root.showForecast = !root.showForecast
        }

        // Daily forecast. The window takes the full height of the list at once and is resized only once; the content
        // inside unfolds smoothly.
        Item {
            id: daysBox
            property real openFrac: fullRep.adaptive || root.showForecast ? 1 : 0
            Behavior on openFrac {
                NumberAnimation { duration: root.foldMs; easing.type: Easing.InOutSine }
            }
            readonly property real full: fullRep.adaptive || root.showForecast || openFrac > 0 ? 1 : 0
            Layout.fillWidth: true
            Layout.fillHeight: fullRep.adaptive
            Layout.minimumHeight: fullRep.adaptive ? 0 : -1
            Layout.preferredHeight: fullRep.adaptive ? fullRep.daysBaseH : daysView.contentHeight * full
            Layout.maximumHeight: fullRep.adaptive ? fullRep.dayRowH * 7 : Number.POSITIVE_INFINITY
            // the ColumnLayout spacing is removed together with the space
            Layout.topMargin: -fullRep.spacing * (1 - full)
            visible: root.hasData && (fullRep.adaptive || full > 0)
            Item {
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                height: fullRep.adaptive ? parent.height : daysView.contentHeight * daysBox.openFrac
                clip: true
                opacity: daysBox.openFrac
        ListView {
            id: daysView
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: fullRep.adaptive ? daysBox.height : contentHeight
            readonly property int rows: fullRep.adaptive ? Math.max(0, Math.floor(height / fullRep.dayRowH + 0.001)) : 7
            clip: true
            interactive: false
            // displayed days; they share one temperature range so that the bars are comparable between rows
            readonly property var shown: root.hasData
                   ? root.weather.days.filter(function (d) { return d.date >= root.isoDate(root.cityDate(root.slowTick)) }).slice(0, rows)
                   : []
            readonly property real tLo: shown.length ? Math.min.apply(null, shown.map(function (d) { return d.tmin })) : 0
            readonly property real tHi: shown.length ? Math.max.apply(null, shown.map(function (d) { return d.tmax })) : 1
            // wind column: fits a two-digit speed with the translated unit ("88 km/h"); Beaufort names are too long and get elided
            readonly property real windW: Math.max(Kirigami.Units.gridUnit * 4, root.units.wind === "bft" ? 0
                : Kirigami.Units.iconSizes.small + Kirigami.Units.smallSpacing + Math.ceil(windMetrics.advanceWidth("88 " + root.tr("u_" + root.units.wind))) + 2)
            WText { id: windFont; visible: false; font.pointSize: Kirigami.Theme.defaultFont.pointSize }
            FontMetrics { id: windMetrics; font: windFont.font }
            // colour by temperature (°C): frost blue, near zero light blue, warm green/yellow, heat orange/red
            function tempColor(t) {
                var st = [[-15, 0.62], [0, 0.56], [8, 0.40], [15, 0.17], [25, 0.08], [35, 0.0]]
                var h = st[0][1]
                if (t >= st[st.length - 1][0]) h = st[st.length - 1][1]
                else for (var i = 1; i < st.length; i++) {
                    if (t < st[i][0]) {
                        if (t > st[i - 1][0]) h = st[i - 1][1] + (st[i][1] - st[i - 1][1]) * (t - st[i - 1][0]) / (st[i][0] - st[i - 1][0])
                        else h = st[i - 1][1]
                        break
                    }
                }
                return Qt.hsla(h, 0.72, 0.55, 1)
            }
            model: shown
            delegate: RowLayout {
                id: dayRow
                width: ListView.view.width
                // day description in a tooltip, worded as by the source
                HoverHandler { id: dayHover }
                // tooltip at the cursor rather than at the centre of a wide row
                QQC2.ToolTip {
                    visible: dayHover.hovered && text !== ""
                    delay: 400
                    x: dayHover.point.position.x + Kirigami.Units.largeSpacing
                    y: dayHover.point.position.y + Kirigami.Units.gridUnit
                    text: S.dayTip(modelData, modelData.date === root.weather.city_date, root.units.temp, root.lang,
                                   root.src.chance ? "" : "Open-Meteo")
                }
                // on the desktop the rows stretch to fill the height
                height: fullRep.adaptive && ListView.view.rows > 0 ? ListView.view.height / ListView.view.rows : fullRep.dayRowH
                spacing: Kirigami.Units.smallSpacing * 2  // equal gaps between all columns
                WeatherIcon {
                    source: modelData.icon
                    Layout.preferredWidth: Kirigami.Units.iconSizes.medium
                    Layout.preferredHeight: Kirigami.Units.iconSizes.medium
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 6.5
                    Layout.minimumWidth: Kirigami.Units.gridUnit * 4
                    spacing: 0
                    WText {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        text: root.dayTitle(modelData.date)
                        font.bold: index === 0
                    }
                    WText {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        opacity: 0.7
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                        text: root.dayDate(modelData.date)
                    }
                }
                // wind: fixed column width keeps the arrow and speed aligned in all rows
                RowLayout {
                    id: dayWind
                    readonly property bool calm: S.isCalm(modelData.wind_max, modelData.wind_dir, modelData.wind_deg)
                    Layout.preferredWidth: daysView.windW
                    Layout.minimumWidth: Layout.preferredWidth
                    Layout.maximumWidth: Layout.preferredWidth
                    spacing: Kirigami.Units.smallSpacing
                    Item {
                        Layout.preferredWidth: Kirigami.Units.iconSizes.small
                        Layout.preferredHeight: Kirigami.Units.iconSizes.small
                        WindArrow {
                            anchors.centerIn: parent
                            visible: !dayWind.calm && modelData.wind_max !== null && typeof modelData.wind_deg === "number"
                            deg: typeof modelData.wind_deg === "number" ? modelData.wind_deg : 0
                            opacity: 0.9
                        }
                        CalmMark { anchors.centerIn: parent; visible: dayWind.calm; opacity: 0.9 }
                    }
                    WText {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                        Layout.minimumWidth: 0
                        elide: Text.ElideRight
                        opacity: 0.8
                        font.pointSize: Kirigami.Theme.defaultFont.pointSize
                        visible: dayWind.calm || modelData.wind_max !== null
                        text: dayWind.calm ? S.wind(0, root.units.wind, root.lang) : (typeof modelData.wind_deg === "number" || !modelData.wind_dir ? "" : modelData.wind_dir + " ")
                              + S.wind(modelData.wind_max, root.units.wind, root.lang)
                    }
                }
                // humidity: drop and percentage, fixed width that fits the minimum window size
                RowLayout {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 3.5
                    Layout.minimumWidth: Layout.preferredWidth
                    Layout.maximumWidth: Layout.preferredWidth
                    spacing: Kirigami.Units.smallSpacing
                    Item {
                        Layout.preferredWidth: Kirigami.Units.iconSizes.small
                        Layout.preferredHeight: Kirigami.Units.iconSizes.small
                        HumidityDrop {
                            anchors.fill: parent
                            visible: typeof modelData.humidity === "number"
                            percent: typeof modelData.humidity === "number" ? modelData.humidity : 0
                        }
                    }
                    WText {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        Layout.preferredWidth: 1
                        Layout.minimumWidth: 0
                        visible: typeof modelData.humidity === "number"
                        text: modelData.humidity + " %"
                        opacity: 0.8
                        font.pointSize: Kirigami.Theme.defaultFont.pointSize
                    }
                }
                // temperature: minimum, bar on the common weekly scale, maximum
                WText {
                    textFormat: Text.PlainText  // texts from the site are not interpreted as HTML
                    text: S.temp(modelData.tmin, root.units.temp)
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize
                    opacity: 0.6
                    horizontalAlignment: Text.AlignRight
                    font.features: { "tnum": 1 }
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 2.2
                    Layout.minimumWidth: Layout.preferredWidth
                    Layout.alignment: Qt.AlignVCenter
                }
                Item {
                    id: rangeBar
                    readonly property real span: Math.max(1, daysView.tHi - daysView.tLo)
                    readonly property real x0: (modelData.tmin - daysView.tLo) / span
                    readonly property real x1: (modelData.tmax - daysView.tLo) / span
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 2
                    Layout.minimumWidth: Kirigami.Units.gridUnit * 1.2
                    Layout.fillWidth: true
                    Layout.maximumWidth: Kirigami.Units.gridUnit * 4
                    Layout.preferredHeight: Kirigami.Units.gridUnit
                    Rectangle {  // track
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width; height: 4; radius: 2
                        color: Kirigami.Theme.textColor; opacity: 0.12
                    }
                    Rectangle {  // range of the day, coloured from cold to warm
                        anchors.verticalCenter: parent.verticalCenter
                        x: Math.min(rangeBar.x0 * parent.width, parent.width - width)
                        width: Math.max(8, (rangeBar.x1 - rangeBar.x0) * parent.width)
                        height: 4; radius: 2
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0; color: daysView.tempColor(modelData.tmin) }
                            GradientStop { position: 1; color: daysView.tempColor(modelData.tmax) }
                        }
                    }
                }
                WText {
                    textFormat: Text.PlainText  // texts from the site are not interpreted as HTML
                    text: S.temp(modelData.tmax, root.units.temp)
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize
                    font.bold: true
                    horizontalAlignment: Text.AlignRight
                    font.features: { "tnum": 1 }  // digits of equal width keep the column straight
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 2.2
                    Layout.minimumWidth: Layout.preferredWidth
                    Layout.alignment: Qt.AlignVCenter
                }
            }
        }
            }
        }

        RowLayout {
            visible: root.askUpdates
            Layout.fillWidth: true
            spacing: Kirigami.Units.smallSpacing
            QQC2.Label {
                Layout.fillWidth: true
                elide: Text.ElideRight
                textFormat: Text.PlainText
                text: root.tr("upd_ask")
                HoverHandler { id: askHover }
                QQC2.ToolTip.visible: askHover.hovered
                QQC2.ToolTip.text: root.tr("upd_ask_text")
            }
            QQC2.Button { text: root.tr("upd_yes"); onClicked: root.answerUpdates(true) }
            QQC2.Button { text: root.tr("upd_no"); onClicked: root.answerUpdates(false) }
        }

        UpdateRow {
            Layout.fillWidth: true
            info: root.versionRaw
            current: Plasmoid.metaData.version
            offer: root.offerUpdates
            tr: root.tr
        }

        // takes the extra height while the container is taller than the content, so that the blocks stay together
        Item { Layout.fillHeight: true; Layout.preferredHeight: 0 }
    }
}
