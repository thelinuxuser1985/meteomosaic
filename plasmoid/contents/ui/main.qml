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

PlasmoidItem {
    id: root

    // Последние успешно прочитанные данные; при ошибке чтения остаются прежними.
    property var weather: null
    property string readError: ""
    property string cityError: ""
    // Прогноз по дням: не запоминаем, при каждом открытии окна он свёрнут.
    property bool showForecast: false
    // плавность разворачивания (прогноз на 7 дней, подробности предупреждений)
    readonly property int foldMs: Kirigami.Units.longDuration * 2.5
    property int busyCount: 0
    property double lastKick: 0
    property double lastLangKick: 0
    onExpandedChanged: if (!expanded) showForecast = false

    // Язык и единицы: из настроек, «авто» — по системе.
    readonly property string localeName: Qt.locale().name
    LangLoader { id: userLangs }
    readonly property string lang: { userLangs.rev; return S.effectiveLang(Plasmoid.configuration.language, localeName) }
    readonly property var units: S.units(Plasmoid.configuration.tempUnit, Plasmoid.configuration.windUnit,
                                         Plasmoid.configuration.pressUnit, lang, localeName)
    function tr(key) { userLangs.rev; return S.tr(lang, key) }

    readonly property string script: "timeout 120 python3 -I \"$HOME/.local/bin/truecast\""
    readonly property string readCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/truecast/data.json\""
    readonly property string alertsCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/truecast/alerts.json\" 2>/dev/null"
    readonly property string verifyCmd: "cat \"${XDG_CACHE_HOME:-$HOME/.cache}/truecast/verify.json\" 2>/dev/null"
    // Точность прогноза (verify.json): метрики и настоящее состояние включателей в скрипте.
    property var verifyRaw: null
    property bool verifyAdopted: false
    // Строка для подсказки: точность rp5 на завтра за 30 дней или «собираю данные».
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
    // Подсказка на завтра — из того же verify.json, только для текущего города.
    readonly property bool verifyOwn: hasData && !!verifyRaw && verifyRaw.enabled === true && verifyRaw.city === weather.city
    readonly property var tomorrowHint: {
        var t = new Date(alertsTick)
        t.setDate(t.getDate() + 1)
        var h = verifyOwn && Plasmoid.configuration.verifyModels ? verifyRaw.hint : null
        return h && h.day === isoDate(t) ? h : null  // вчерашний вывод после полуночи не показываем
    }
    // прогноз национальной метеослужбы на завтра (пока только meteo.md, включается из консоли)
    readonly property var tomorrowNational: {
        var n = verifyOwn ? verifyRaw.national : null
        return tomorrowHint && n && n.day === tomorrowHint.day ? n : null
    }
    // обычная точность rp5 на завтра за 30 дней — для той же подсказки; null, пока данных мало
    readonly property var tomorrowAccuracy: {
        var r = verifyOwn && Plasmoid.configuration.verifyEnabled && verifyRaw.sources ? verifyRaw.sources.rp5 : null
        return r && r.ready && r["24"] && r["24"].mae !== undefined ? r["24"] : null
    }
    // Предупреждения (alerts.json); относятся только к текущему городу и ещё не истекли.
    property var alertsRaw: null
    property double alertsTick: Date.now()
    readonly property var alerts: {
        var t = alertsTick / 1000
        if (!alertsRaw || !weather || alertsRaw.city !== weather.city || !alertsRaw.items) return []
        return alertsRaw.items.filter(function (a) { return !a.end || a.end > t }).slice(0, 6)
    }
    readonly property bool hasData: weather !== null && weather.current !== undefined
    readonly property bool stale: weather !== null && weather.stale === true
    readonly property bool busy: busyCount > 0

    // Туман по замеру станции (current.fog): rp5 в описании о нём не пишет. Замер живёт до следующего срока (3 ч 20 мин).
    readonly property var fog: {
        var f = hasData ? weather.current.fog : null
        return f && f.ts && alertsTick / 1000 - f.ts < 12000 ? f : null
    }
    readonly property string skyText: !hasData ? "" : fog ? tr("ev_fog") : weather.current.description
    readonly property string skyIcon: !hasData ? "" : fog && !weather.current.phenomena ? "weather-fog" : weather.current.icon
    readonly property string fogTip: fog ? tr("fog_tip").replace("{v}", S.oneDigit(fog.vis, lang))
        .replace("{t}", new Date(fog.ts * 1000).toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm"))
        + (weather.current.description ? "\n" + tr("fog_fc").replace("{d}", weather.current.description) : "") : ""

    Plasmoid.icon: hasData ? skyIcon : "weather-none-available"
    toolTipTextFormat: Text.PlainText
    // Город ещё не выбран (новая установка): скрипт ничего не скачивает, виджет предлагает выбрать город.
    readonly property bool noCity: !hasData && weather !== null && weather.no_city === true
    toolTipMainText: hasData ? (weather.place ? weather.place + ": " : "") + S.temp(weather.current.temp, units.temp)
                             : tr(noCity ? "no_city" : "nodata")
    // предупреждение в подсказке — как строка в окне: «Ветер · жёлтый · до завтра 20:00» (+N — сколько ещё)
    toolTipSubText: hasData ? skyText
                              + (alerts.length ? "\n⚠ " + alertLine(alerts[0], true)
                                                 + (alerts.length > 1 ? " (+" + (alerts.length - 1) + ")" : "") : "")
                              + (verifyLine ? "\n" + verifyLine : "") : ""

    // Тексты из чужих лент не должны превращаться в разметку (ссылки, картинки) в уведомлении KDE.
    function esc(s) { return String(s === undefined || s === null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
    function shellQuote(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    function isoDate(d) { return Qt.formatDate(d, "yyyy-MM-dd") }
    // «Сегодня/завтра» считаются от alertsTick (обновляется раз в минуту), а не от new Date(): пока данные те же, Repeater
    // не пересоздаёт строки, и без этой зависимости подпись «завтра» переживала полночь.
    function dayLabel(iso) {
        var t = new Date(alertsTick)
        if (iso === isoDate(t)) return tr("today")
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("tomorrow")
        var d = new Date(iso + "T12:00:00")
        return d.toLocaleDateString(Qt.locale(S.localeOf(lang)), "ddd, d MMM")
    }

    // заголовок строки дня: «Сегодня» / «Завтра» / день недели; ниже — дата (всегда две короткие строки, ничего не обрезается)
    function dayTitle(iso) {
        var t = new Date(alertsTick)
        if (iso === isoDate(t)) return tr("today")
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("tomorrow")
        var w = new Date(iso + "T12:00:00").toLocaleDateString(Qt.locale(S.localeOf(lang)), "dddd")  // полное название
        return w.charAt(0).toUpperCase() + w.slice(1)
    }
    function dayDate(iso) {
        return new Date(iso + "T12:00:00").toLocaleDateString(Qt.locale(S.localeOf(lang)), "d MMM")
    }

    function ageText(ts) {
        if (!ts) return ""
        var m = Math.round((Date.now() / 1000 - ts) / 60)
        if (m < 1) return tr("now")
        if (m < 60) return tr("ago_min").replace("{n}", m)
        var h = Math.floor(m / 60)
        if (h < 48) return tr("ago_h").replace("{n}", h)
        return tr("ago_d").replace("{n}", Math.floor(h / 24))
    }

    // DataSource (engine "executable") кэширует результат по тексту команды: повторное подключение
    // той же команды отдаёт старый вывод и ничего не запускает. Поэтому к каждой команде
    // добавляется уникальный комментарий, а источник отключается сразу после получения данных.
    property int seq: 0
    function unique(cmd) { seq++; return cmd + " #" + seq }

    function reload() {
        reader.connectSource(unique(readCmd))
        alertsReader.connectSource(unique(alertsCmd))
        verifyReader.connectSource(unique(verifyCmd))
    }

    function run(cmd) {
        busyCount++
        runner.connectSource(unique(cmd))
    }

    Timer {
        interval: 60000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: root.reload()
    }

    // Все команды к скрипту (обновить, сменить город, сменить язык) идут через один исполнитель.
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
                return
            }
            try {
                var obj = JSON.parse(out)
                if (obj.current !== undefined || root.weather === null || obj.no_city) {
                    root.weather = obj
                } else {
                    // разбор сломался, а свежих данных нет: оставляем прежние, пометим как устаревшие
                    root.weather = Object.assign({}, root.weather, { stale: true, error: obj.error || "" })
                }
                root.readError = ""
                // Город в настройках виджета пуст (умолчания нет), а скрипт его знает (выбран раньше) — берём у скрипта.
                // После записи weather: onCityUrlChanged увидит, что город уже тот же, и не станет его менять.
                // То же при поездках: город сменил сам скрипт (место по IP) — настройки показывают текущий город.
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
            // Первое чтение после запуска: включатели виджета берут состояние скрипта (согласие могло быть
            // дано из консоли: truecast --verify-models 1). Дальше — наоборот, виджет передаёт выбор скрипту.
            if (!root.verifyAdopted && v && v.enabled !== undefined) {
                root.verifyAdopted = true
                if (Plasmoid.configuration.verifyEnabled !== v.enabled) Plasmoid.configuration.verifyEnabled = v.enabled
                if (Plasmoid.configuration.verifyModels !== v.models) Plasmoid.configuration.verifyModels = v.models
            }
        }
    }

    // ---- тексты предупреждений (язык виджета) ----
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
    // Короткий заголовок строки: тип явления на языке виджета (если известен), иначе заголовок источника.
    function alertHead(a) {
        if (a.kind === "official" && a.etype) {
            var t = tr("ev_" + a.etype)
            if (t && t !== "ev_" + a.etype) return t
        }
        return alertTitle(a)
    }
    // Цвет уровня: 1 — жёлтый, 2 — оранжевый, 3 — красный (из цветов темы).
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
    // Момент времени для строки «с … до …»: сегодня — только время, завтра — «завтра ЧЧ:ММ», дальше — дата.
    function alertTime(ts) {
        var d = new Date(ts * 1000)
        var hm = d.toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm")
        var iso = isoDate(d), t = new Date(alertsTick)
        if (iso === isoDate(t)) return hm
        t.setDate(t.getDate() + 1)
        if (iso === isoDate(t)) return tr("al_tomorrow") + " " + hm
        return d.toLocaleDateString(Qt.locale(S.localeOf(lang)), "d MMM") + " " + hm
    }
    function alertWhen(a) {
        if (a.kind === "quake") return a.start ? ageText(a.start) : ""
        if (a.date) return dayLabel(a.date)
        var now = alertsTick / 1000
        if (a.start && a.start > now)
            return a.end ? tr("al_from_to").replace("{a}", alertTime(a.start)).replace("{b}", alertTime(a.end))
                         : tr("al_from").replace("{a}", alertTime(a.start))
        return a.end ? tr("al_until").replace("{b}", alertTime(a.end)) : ""
    }
    // Начало часа ленты (дата и час — по времени города, если его пояс известен; иначе по часам компьютера).
    function hourTs(date, hour) {
        var p = date.split("-")
        if (weather && typeof weather.utc_offset === "number")
            return Date.UTC(+p[0], +p[1] - 1, +p[2], hour) / 1000 - weather.utc_offset
        return new Date(+p[0], +p[1] - 1, +p[2], hour).getTime() / 1000
    }
    // Одна строка предупреждения, как в окне: тип явления · уровень (· когда).
    function alertLine(a, withTime) {
        var s = alertHead(a) + " · " + tr("lvl" + Math.max(1, Math.min(3, a.level || 1)))
        var w = withTime ? alertWhen(a) : ""
        return w ? s + " · " + w : s
    }
    // Текст не на языке виджета — пометка в строке источника.
    function alertLangNote(a) {
        if (!a.tlang || a.kind !== "official") return ""
        var want = ({ ua: "uk", cn: "zh" })[lang] || lang
        return a.tlang.indexOf(want) === 0 ? "" : tr("al_nolang")
    }
    // Предупреждения с отрезком времени — для полосок под лентой часов (землетрясения не отмечаем).
    readonly property var stripAlerts: alerts.filter(function (a) {
        return a.kind !== "quake" && a.start && a.end
    }).slice(0, 3)

    // Уведомление KDE о новых предупреждениях: каждое — один раз (идентификаторы хранятся в настройках).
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

    // Выбор источников предупреждений в настройках -> скрипт (запоминает в config.json и пересчитывает).
    readonly property string alertSources: {
        var l = []
        if (Plasmoid.configuration.alertOfficial) l.push("ma")
        if (Plasmoid.configuration.alertQuake) l.push("quake")
        if (Plasmoid.configuration.alertForecast) l.push("fc")
        return l.length ? l.join(",") : "none"
    }
    // Согласие на отправку координат в NWS (только США): значение сразу уходит в скрипт.
    readonly property bool alertPrecise: Plasmoid.configuration.alertPrecise
    onAlertPreciseChanged: {
        if (!ready) return
        run(script + " --alert-precise=" + (alertPrecise ? "1" : "0"))
    }
    // Поездки: город по IP. Включение — сразу определить место (скрипт, затем обновление).
    readonly property bool autoLocation: Plasmoid.configuration.autoLocation
    onAutoLocationChanged: {
        if (!ready) return
        run(script + " --auto-location=" + (autoLocation ? "1" : "0")
            + (autoLocation ? " && systemctl --user start --no-block truecast.service" : ""))
    }
    // Строка под заголовком: где определено место (или что найти не удалось).
    readonly property string locationLine: {
        var l = hasData && autoLocation ? weather.location : null
        if (!l) return ""
        if (l.found) return "📍 " + tr("loc_by_ip").replace("{p}", weather.place || l.place || "")
        return "📍 " + tr("loc_nf").replace("{n}", l.name || "?")
    }

    // Проверка точности и согласие на запросы к Open-Meteo: выбор сразу уходит в скрипт.
    readonly property string verifyArgs: " --verify=" + (Plasmoid.configuration.verifyEnabled ? "1" : "0")
                                         + " --verify-models=" + (Plasmoid.configuration.verifyModels ? "1" : "0")
    onVerifyArgsChanged: {
        if (!ready) return  // при первом чтении verify.json сюда приходят значения самого скрипта — повтор безвреден
        run(script + verifyArgs)
    }
    // Для города США без согласия официальных предупреждений нет — объясняем и предлагаем включить.
    readonly property bool needsConsent: alertsRaw !== null && weather !== null && alertsRaw.city === weather.city
        && alertsRaw.status !== undefined && alertsRaw.status.meteoalarm === "needs_coords"
        && !Plasmoid.configuration.alertPrecise && Plasmoid.configuration.alertOfficial
    onAlertSourcesChanged: {
        if (!ready) return
        run(script + " --alert-sources=" + shellQuote(alertSources))
    }

    // Самообслуживание: данные на другом языке или устарели (например, после сна) — просим скрипт обновить.
    function maintain() {
        if (!weather || busy || !userLangs.ready) return  // пока переводы не прочитаны, язык ещё не окончательный
        var now = Date.now()
        // автоповтор при несовпадении языка — не чаще раза в 10 минут и не при свежей ошибке (сеть, защита rp5)
        var recentError = weather.error_ts !== undefined && now / 1000 - weather.error_ts < 600
        if (weather.lang !== undefined && weather.lang !== lang && !recentError && now - lastLangKick > 600000) {
            lastLangKick = now
            run(script + " --lang=" + shellQuote(lang))
            return
        }
        if (weather.no_city) return  // без города обновлять нечего
        var age = now / 1000 - (weather.updated_ts || 0)
        // последний сбой — «нет сети» (обычно сразу после сна): повторяем чаще, сайт при этом не нагружается
        var retry = weather.offline === true ? 120000 : 600000
        // Open-Meteo скрипт запрашивает раз в час (rp5 — раз в 30 мин): устаревшими данные считаются позже
        var stale = weather.source === "openmeteo" ? 4000 : 2400
        if (age > stale && now - lastKick > retry) {
            lastKick = now
            run("systemctl --user start --no-block truecast.service")
        }
    }
    // Смена языка в настройках — сразу, без ограничения по времени. Запуски скрипта идут по очереди
    // (блокировка в скрипте), поэтому при быстром переключении туда-обратно побеждает последний.
    onLangChanged: {
        if (!ready || !userLangs.ready) return  // при запуске язык пользователя появляется чуть позже — это не смена
        lastLangKick = Date.now()
        run(script + " --lang=" + shellQuote(lang))
    }

    // Смена города в настройках: скрипт проверяет страницу, запоминает город и обновляет данные.
    property bool ready: false
    Component.onCompleted: ready = true
    readonly property string cityUrl: Plasmoid.configuration.cityUrl
    onCityUrlChanged: {
        if (!ready || cityUrl === "" || (weather && cityUrl === weather.city)) return  // этот город уже выбран в скрипте
        // «om:…» — место Open-Meteo (id геокодера или координаты), иначе страница rp5
        var om = cityUrl.indexOf("om:") === 0
        run(script + " --lang=" + shellQuote(lang)
            + (om ? " --om-city=" + shellQuote(cityUrl.slice(3)) : " --city=" + shellQuote(cityUrl)))
    }
    // Кнопка «Обновить». Свежие данные скрипт не перезапрашивает (те же сроки, что MIN_INTERVAL и OM_EVERY) —
    // вместо пустого запуска на несколько секунд показываем подпись рядом с кнопкой.
    property bool freshNote: false
    Timer { id: freshTimer; interval: 4000; onTriggered: root.freshNote = false }
    function refreshNow() {
        var limit = hasData && weather.source === "openmeteo" ? 3300 : 600
        if (hasData && !stale && weather.lang === lang && Date.now() / 1000 - weather.updated_ts < limit) {
            freshNote = true
            freshTimer.restart()
            return
        }
        freshNote = false
        run(script + " --retry")
    }
    // Пауза после сбоя: до retryTs скрипт сайт не трогает. Кнопка пропускает её один раз (--retry).
    readonly property real retryTs: stale && weather.retry_ts ? weather.retry_ts : 0
    readonly property bool paused: retryTs > 0 && retryTs * 1000 > Date.now()
    readonly property bool refreshBlocked: paused && (weather.manual_used === true || (weather.retry_after || 0) > 0)
    // «rp5 не отвечает (503). Следующая попытка — после 18:40.»
    readonly property string pauseText: {
        if (!paused) return ""
        var time = new Date(retryTs * 1000).toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm")
        var site = (weather.source === "openmeteo" ? "Open-Meteo" : "rp5") + (weather.error_code ? " (" + weather.error_code + ")" : "")
        return tr("retry_at").replace("{site}", site).replace("{time}", time)
    }
    // rp5 не отвечает (не «нет сети») уже не первый раз — предлагаем погоду Open-Meteo для того же места
    readonly property bool offerOpenMeteo: weather !== null && weather.source === "rp5" && weather.stale === true
        && weather.offline !== true && (weather.error_count || 0) >= 2
        && weather.lat !== undefined && weather.lat !== null

    compactRepresentation: MouseArea {
        id: compact
        // Вертикальная панель: температура под значком; горизонтальная: справа от значка.
        readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        readonly property real thickness: vertical ? width : height
        readonly property real iconSize: Math.max(Kirigami.Units.iconSizes.small,
                                                  Kirigami.Units.iconSizes.roundedIconSize(thickness * 0.85))
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded

        // что показывать в панели и каким шрифтом (настройки «Вид в панели»)
        readonly property bool showIcon: Plasmoid.configuration.panelShow !== "temp"
        readonly property bool showTemp: Plasmoid.configuration.panelShow !== "icon"
        readonly property bool customFont: !Plasmoid.configuration.panelFontAuto
        // пункты → пиксели; в горизонтальной панели крупный шрифт ограничен её высотой (как у часов)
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

        // отметка о предупреждении: небольшая точка цвета высшего уровня (список отсортирован по уровню)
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
            Kirigami.Icon {
                visible: compact.showIcon
                source: root.hasData ? root.skyIcon : "weather-none-available"
                opacity: !compact.showTemp && root.stale ? 0.6 : 1
                Layout.preferredWidth: compact.iconSize
                Layout.preferredHeight: compact.iconSize
                Layout.alignment: !compact.showTemp ? Qt.AlignCenter
                    : compact.vertical ? Qt.AlignHCenter | Qt.AlignBottom : Qt.AlignVCenter | Qt.AlignRight
            }
            PlasmaComponents.Label {
                textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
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
                // в узкой вертикальной панели ужимаем шрифт, чтобы температура помещалась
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
        // арабский: окно зеркалится справа налево по языку виджета, а не по языку системы
        LayoutMirroring.enabled: S.isRtl(root.lang)
        LayoutMirroring.childrenInherit: true
        // Размер окна всегда равен размеру содержимого и меняется при разворачивании прогноза.
        // На рабочем столе (adaptive) размер выбирает пользователь: шире — больше ячеек ленты по часам,
        // выше — больше дней прогноза; верхняя граница — всё содержимое, чтобы не оставалось пустого места.
        // В панели и всплывающем окне размер равен содержимому, прогноз по дням — по кнопке.
        readonly property bool adaptive: Plasmoid.formFactor === PlasmaCore.Types.Planar
        readonly property real hourCellW: Kirigami.Units.gridUnit * 3
        readonly property real dayRowH: Kirigami.Units.gridUnit * 2.2
        readonly property real daysBaseH: dayRowH * 3   // высота списка дней в предпочтительном размере
        Layout.minimumWidth: Kirigami.Units.gridUnit * 22
        Layout.preferredWidth: Kirigami.Units.gridUnit * 22
        // без почасовой ленты шире минимума растягивать нечем: максимум равен минимуму
        Layout.maximumWidth: adaptive && Plasmoid.configuration.showHourly
            ? Kirigami.Units.gridUnit * 22 + Math.max(0, hourlyView.count - 7) * hourCellW
            : Kirigami.Units.gridUnit * 22
        Layout.minimumHeight: adaptive ? implicitHeight - daysBaseH : implicitHeight
        Layout.preferredHeight: implicitHeight
        Layout.maximumHeight: adaptive ? implicitHeight - daysBaseH + dayRowH * 7 : implicitHeight
        spacing: Kirigami.Units.smallSpacing

        id: fullRep

        // Вид на рабочем столе, как у виджетов macOS: приглушённый и без насыщенных цветов — всегда или
        // пока не наведён курсор (при наведении — обычный вид).
        readonly property bool dimmedNow: adaptive
            && (Plasmoid.configuration.dimMode === "always"
                || ((Plasmoid.configuration.dimMode === "hover" || Plasmoid.configuration.dimMode === "auto")  // «auto» — прежнее имя режима
                    && !deskHover.hovered))
        property real dimFrac: dimmedNow ? 1 : 0
        Behavior on dimFrac { NumberAnimation { duration: Kirigami.Units.longDuration * 2; easing.type: Easing.InOutSine } }
        // прозрачность относится к фону виджета (рамка контейнера Plasma), а не к тексту: текст остаётся чётким
        Binding {
            target: fullRep.deskContainer ? fullRep.deskContainer.background : null
            property: "opacity"
            value: 1 - Plasmoid.configuration.dimTransp / 100 * fullRep.dimFrac
            when: fullRep.deskContainer !== null && fullRep.adaptive
        }
        // размытая подложка (frosted-эффект) — отдельный элемент контейнера, он и осветлял фон; гасим его так же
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

        // Контейнер рабочего стола Plasma не соблюдает Layout.maximum*: рамку можно растянуть больше содержимого,
        // и остаётся пустое место. Поэтому сами возвращаем размер контейнера к границам содержимого.
        property var deskContainer: null
        function findContainer() {
            if (deskContainer || Plasmoid.formFactor !== PlasmaCore.Types.Planar) return
            let c = fullRep.parent
            while (c && c.editModeCondition === undefined) c = c.parent
            deskContainer = c
        }
        // родитель появляется уже после создания, поэтому контейнер ищем с задержкой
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
            interval: 300  // даём закончиться перетаскиванию рамки, не дёргая её на каждый пиксель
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

        // заголовок
        RowLayout {
            Layout.fillWidth: true
            PlasmaComponents.Label {
                textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                text: root.hasData && root.weather.place
                      ? root.weather.place + (root.weather.region ? ", " + root.weather.region : "")
                      : "Truecast"
                font.bold: true
                font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.2
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            PlasmaComponents.Label {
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
            // как в календаре Plasma: настройки прямо из окна виджета
            PlasmaComponents.ToolButton {
                icon.name: "configure"
                Accessible.name: root.tr("settings")
                onClicked: Plasmoid.internalAction("configure").trigger()
                QQC2.ToolTip.text: root.tr("settings")
                QQC2.ToolTip.visible: hovered
            }
        }

        PlasmaComponents.Label {
            textFormat: Text.PlainText
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            visible: root.locationLine !== ""
            text: root.locationLine
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
        }

        // предупреждения
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: !root.noCity && (root.stale || root.readError !== "" || root.cityError !== "" || !root.hasData)
            type: Kirigami.MessageType.Warning
            text: root.cityError !== "" ? root.cityError
                  : !root.hasData ? root.tr("nodata") + ". " + (root.pauseText !== "" ? root.pauseText : root.tr("nodata_hint"))
                  : root.stale ? root.tr("stale").replace("{age}", root.ageText(root.weather.updated_ts))
                                 + (root.pauseText !== "" ? ". " + root.pauseText : "")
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

        // город не выбран: предлагаем открыть настройки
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

        // США: официальные предупреждения требуют согласия на отправку координат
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

        // предупреждения (официальные, землетрясения, резкая смена погоды по прогнозу)
        Repeater {
            model: root.alerts.slice(0, 3)
            delegate: ColumnLayout {
                id: card
                required property var modelData
                required property int index
                property bool open: false
                property real openFrac: open ? 1 : 0
                Behavior on openFrac {
                    NumberAnimation { duration: root.foldMs; easing.type: Easing.InOutSine }
                }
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
                    PlasmaComponents.Label {
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        // «Ветер · жёлтый»: тип явления жирным, уровень — цветом уровня;
                        // сжимается (с многоточием) только если не хватает места
                        text: root.alertHead(card.modelData)
                        font.bold: true
                        Layout.preferredWidth: implicitWidth
                        Layout.minimumWidth: Math.min(implicitWidth, Kirigami.Units.gridUnit * 4)
                    }
                    PlasmaComponents.Label {
                        textFormat: Text.PlainText
                        text: "· " + root.tr("lvl" + Math.max(1, Math.min(3, card.modelData.level)))
                        color: card.accent
                    }
                    Item { Layout.fillWidth: true; Layout.minimumWidth: 0 }
                    PlasmaComponents.Label {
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
                        rotation: 180 * card.openFrac
                    }
                    TapHandler { onTapped: card.open = !card.open }
                    HoverHandler { cursorShape: Qt.PointingHandCursor }
                }
                // подробности: обёртка с обрезкой, высота плавно идёт за card.openFrac
                // Место под подробности (и размер окна) занимается сразу целиком и освобождается в конце:
                // окно меняет размер один раз, а плавно раскрывается только содержимое внутри.
                Item {
                    readonly property real full: card.open || card.openFrac > 0 ? 1 : 0
                    Layout.fillWidth: true
                    Layout.leftMargin: Kirigami.Units.iconSizes.medium * 0.875 + Kirigami.Units.smallSpacing
                    Layout.preferredHeight: details.implicitHeight * full
                    Layout.topMargin: -card.spacing * (1 - full)
                    visible: full > 0
                Item {
                    width: parent.width
                    height: details.implicitHeight * card.openFrac
                    clip: true
                    opacity: card.openFrac
                ColumnLayout {
                    id: details
                    width: parent.width
                    spacing: Kirigami.Units.smallSpacing
                    PlasmaComponents.Label {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        opacity: 0.8
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                        // для официальных: заголовок источника, если он отличается от короткого, затем текст
                        text: {
                            var a = card.modelData, t = root.alertBody(a)
                            if (a.kind === "official" && a.title && a.title !== root.alertHead(a)) t = a.title + (t ? "\n" + t : "")
                            return t
                        }
                        visible: text !== ""
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        PlasmaComponents.Label {
                            textFormat: Text.PlainText
                            Layout.fillWidth: true
                            wrapMode: Text.WordWrap
                            opacity: 0.6
                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                            text: {
                                var n = root.alertLangNote(card.modelData)
                                return root.alertSource(card.modelData) + (n ? " · " + n : "")
                            }
                        }
                        PlasmaComponents.ToolButton {
                            readonly property string url: /^https:\/\/[^\s"<>]+$/.test(card.modelData.url || "") ? card.modelData.url : ""
                            visible: url !== ""
                            icon.name: "document-open-remote"
                            text: root.tr("al_details")
                            font.pointSize: Kirigami.Theme.smallFont.pointSize
                            onClicked: Qt.openUrlExternally(url)
                        }
                    }
                }
                }
                }
                Kirigami.Separator { Layout.fillWidth: true; opacity: 0.6 }
            }
        }

        // текущая погода
        RowLayout {
            Layout.fillWidth: true
            visible: root.hasData
            spacing: Kirigami.Units.largeSpacing
            Kirigami.Icon {
                source: root.skyIcon
                Layout.preferredWidth: Kirigami.Units.iconSizes.huge
                Layout.preferredHeight: Kirigami.Units.iconSizes.huge
            }
            ColumnLayout {
                spacing: 0
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    text: root.hasData ? S.tempBig(root.weather.current.temp, root.units.temp) : ""
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2.6
                    font.bold: true
                }
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    // rp5 показывает «ощущается как» не всегда: без значения строки нет
                    visible: root.hasData && typeof root.weather.current.feels === "number"
                    text: visible ? root.tr("feels") + " " + S.temp(root.weather.current.feels, root.units.temp) : ""
                    opacity: 0.75
                }
            }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.minimumWidth: details.implicitWidth
                spacing: 0
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                    horizontalAlignment: Text.AlignRight
                    text: root.skyText
                    HoverHandler { id: skyHover }
                    QQC2.ToolTip.visible: skyHover.hovered && root.fogTip !== ""
                    QQC2.ToolTip.delay: 300
                    QQC2.ToolTip.text: root.fogTip
                }
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignRight
                    opacity: 0.75
                    text: root.hasData ? root.weather.current.phenomena : ""
                    visible: text !== ""
                }
                // подробности: ряд значков (ветер, влажность, давление, осадки); данные — в подсказках при наведении
                RowLayout {
                    id: details
                    Layout.alignment: Qt.AlignRight
                    Layout.topMargin: Kirigami.Units.smallSpacing * 2
                    spacing: Kirigami.Units.largeSpacing * 1.5
                    readonly property var cur: root.hasData ? root.weather.current : ({})
                    readonly property bool hasDeg: typeof cur.wind_deg === "number"
                    readonly property bool calm: S.isCalm(cur.wind, cur.wind_dir, cur.wind_deg)
                    readonly property var dew: S.dewPoint(cur.temp, cur.humidity)
                    function line(key, value) {
                        var k = root.tr(key)
                        return k.charAt(0).toUpperCase() + k.slice(1) + ": " + value
                    }

                    // ветер: стрелка направления
                    DetailTile {
                        tip: details.line("wind", details.calm ? root.tr("calm") : (details.cur.wind_dir ? details.cur.wind_dir + ", " : "")
                                          + S.wind(details.cur.wind, root.units.wind, root.lang))
                             + (details.cur.gust ? "\n" + details.line("gusts", S.wind(details.cur.gust, root.units.wind, root.lang)) : "")
                        WindArrow { anchors.centerIn: parent; width: parent.width * 0.8; visible: details.hasDeg && !details.calm
                                    deg: details.hasDeg ? details.cur.wind_deg : 0 }
                        CalmMark { anchors.centerIn: parent; width: parent.width * 0.8; visible: details.calm }
                        PlasmaComponents.Label { anchors.centerIn: parent; visible: !details.hasDeg && !details.calm; text: "≋"; textFormat: Text.PlainText
                                                 font.pixelSize: parent.height * 0.8 }
                    }
                    // влажность: капля, заполненная по проценту; в подсказке — и точка росы
                    DetailTile {
                        tip: details.line("humidity", typeof details.cur.humidity === "number" ? details.cur.humidity + " %" : "—")
                             + (details.dew !== null ? "\n" + details.line("dew", S.temp(details.dew, root.units.temp)) : "")
                        HumidityDrop {
                            anchors.fill: parent
                            percent: typeof details.cur.humidity === "number" ? details.cur.humidity : 0
                        }
                    }
                    // давление: барометр со стрелкой
                    DetailTile {
                        tip: details.line("pressure", S.pressure(details.cur.pressure, root.units.press, root.lang))
                        PressureGauge {
                            anchors.fill: parent
                            mmhg: typeof details.cur.pressure === "number" ? details.cur.pressure : 760
                        }
                    }
                    // осадки и явления
                    DetailTile {
                        tip: details.line("precip", details.cur.phenomena ? details.cur.phenomena : root.tr("none"))
                        PrecipCloud {
                            anchors.fill: parent
                            wet: !!details.cur.phenomena
                        }
                    }
                }
            }
        }

        TomorrowHint {
            Layout.fillWidth: true
            Layout.topMargin: Kirigami.Units.smallSpacing
            Layout.bottomMargin: Kirigami.Units.smallSpacing
            visible: root.tomorrowHint !== null
            hint: root.tomorrowHint
            accuracy: root.tomorrowAccuracy
            national: root.tomorrowNational
            lang: root.lang
            tempUnit: root.units.temp
            tr: root.tr
            levelColor: root.levelColor
        }

        // почасовой прогноз: лента на ближайшие сутки, колесо мыши листает по горизонтали
        ListView {
            id: hourlyView
            Layout.fillWidth: true
            Layout.preferredWidth: Kirigami.Units.gridUnit * 20
            Layout.preferredHeight: Kirigami.Units.gridUnit * 5.2 + root.stripAlerts.length * 5
            visible: root.hasData && count > 0 && Plasmoid.configuration.showHourly
            orientation: ListView.Horizontal
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            spacing: 0
            model: {
                if (!root.hasData || !root.weather.hourly) return []
                var now = new Date(root.alertsTick)
                if (typeof root.weather.utc_offset === "number")  // время города: часы ленты идут по его поясу
                    now = new Date(now.getTime() + (root.weather.utc_offset + now.getTimezoneOffset() * 60) * 1000)
                var today = root.isoDate(now), h = now.getHours()
                var step = Math.max(1, Plasmoid.configuration.hourStep || 1), prev = ""
                return root.weather.hourly.filter(function (x) {
                    return x.date > today || (x.date === today && x.hour >= h)
                }).filter(function (x, i) { return i % step === 0 })
                  .map(function (x) {  // newDay: первая ячейка или смена даты — подписываем днём
                      var r = { date: x.date, hour: x.hour, temp: x.temp, icon: x.icon, precip: x.precip,
                                wind: x.wind, wind_dir: x.wind_dir, wind_deg: x.wind_deg, newDay: x.date !== prev }
                      prev = x.date
                      return r
                  })
            }
            WheelHandler {
                acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
                onWheel: event => {
                    var d = event.angleDelta.y !== 0 ? event.angleDelta.y : event.angleDelta.x
                    // при зеркалировании лента начинается справа: границы от originX, направление обратное
                    var sign = hourlyView.effectiveLayoutDirection === Qt.RightToLeft ? -1 : 1
                    hourlyView.contentX = Math.max(hourlyView.originX,
                                          Math.min(hourlyView.originX + hourlyView.contentWidth - hourlyView.width,
                                                   hourlyView.contentX - sign * d / 2))
                }
            }
            delegate: ColumnLayout {
                required property var modelData
                required property int index
                width: fullRep.adaptive ? ListView.view.width / Math.max(1, Math.min(ListView.view.count, Math.floor(ListView.view.width / fullRep.hourCellW))) : ListView.view.width / 7  // в панели ровно 7 часов, остальные — прокруткой
                height: ListView.view.height
                spacing: 2
                PlasmaComponents.Label {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignLeft
                    // первая ячейка нового дня подписана днём, остальные — часом
                    text: modelData.newDay
                          ? root.dayLabel(modelData.date) : ""
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    font.bold: true
                    opacity: 0.8
                }
                PlasmaComponents.Label {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignHCenter
                    text: (modelData.hour < 10 ? "0" : "") + modelData.hour + ":00"
                    opacity: 0.7
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                }
                Kirigami.Icon {
                    source: modelData.icon
                    Layout.alignment: Qt.AlignHCenter
                    Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
                    Layout.preferredHeight: Kirigami.Units.iconSizes.smallMedium
                }
                PlasmaComponents.Label {
                    textFormat: Text.PlainText
                    Layout.alignment: Qt.AlignHCenter
                    text: S.temp(modelData.temp, root.units.temp)
                    font.bold: true
                }
                // ветер в ленте: стрелка направления (штиль — кольцо с точкой, нет направления — «≋»); подробности — в подсказке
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
                    PlasmaComponents.Label {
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
                // полоски предупреждений: час закрашен, если предупреждение действует в этот час
                Repeater {
                    model: root.stripAlerts
                    delegate: Item {
                        id: bar
                        required property var modelData
                        readonly property var cell: parent ? parent : null
                        readonly property int hs: Math.max(1, Plasmoid.configuration.hourStep || 1)
                        readonly property double t0: root.hourTs(cell.modelData.date, cell.modelData.hour)
                        readonly property bool on: modelData.start < t0 + 3600 * hs && modelData.end > t0
                        readonly property bool first: on && modelData.start >= t0
                        readonly property bool last: on && modelData.end <= t0 + 3600 * hs
                        Layout.fillWidth: true
                        Layout.preferredHeight: 3
                        Rectangle {
                            visible: bar.on
                            anchors.fill: parent
                            anchors.leftMargin: bar.first ? 3 : 0
                            anchors.rightMargin: bar.last ? 3 : 0
                            radius: bar.first || bar.last ? 1.5 : 0
                            color: root.levelColor(bar.modelData.level)
                            // полоска чуть приглушена, чтобы не спорить с текстом и цветами темы
                            opacity: 0.75
                        }
                    }
                }
            }
        }

        PlasmaComponents.Button {
            Layout.fillWidth: true
            visible: root.hasData && !fullRep.adaptive
            flat: true
            icon.name: root.showForecast ? "arrow-up" : "arrow-down"
            text: root.showForecast ? root.tr("collapse") : root.tr("forecast")
            onClicked: root.showForecast = !root.showForecast
        }

        // прогноз по дням. Окно сразу занимает полную высоту списка (в панели) и меняет размер один раз;
        // плавно раскрывается только содержимое внутри, как шторка вниз при неподвижном окне.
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
            // отступ ColumnLayout тоже убирается вместе с местом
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
            // показываемые дни; общий диапазон температур нужен, чтобы полоски дней были сопоставимы между строками
            readonly property var shown: root.hasData
                   ? root.weather.days.filter(function (d) { return d.date >= root.isoDate(new Date(root.alertsTick)) }).slice(0, rows)
                   : []
            readonly property real tLo: shown.length ? Math.min.apply(null, shown.map(function (d) { return d.tmin })) : 0
            readonly property real tHi: shown.length ? Math.max.apply(null, shown.map(function (d) { return d.tmax })) : 1
            // цвет по температуре (°C): мороз — синий, около нуля — голубой, тепло — зелёный/жёлтый, жара — оранжевый/красный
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
                // описание дня — во всплывающей подсказке, формулировки дословно как у источника
                HoverHandler { id: dayHover }
                // подсказка у курсора (а не по центру широкой строки)
                QQC2.ToolTip {
                    visible: dayHover.hovered && text !== ""
                    delay: 400
                    x: dayHover.point.position.x + Kirigami.Units.largeSpacing
                    y: dayHover.point.position.y + Kirigami.Units.gridUnit
                    text: modelData.precip !== "" ? modelData.precip : modelData.cloud
                }
                // на рабочем столе строки чуть растягиваются, чтобы список заполнял всю высоту
                height: fullRep.adaptive && ListView.view.rows > 0 ? ListView.view.height / ListView.view.rows : fullRep.dayRowH
                spacing: Kirigami.Units.smallSpacing * 2   // одинаковые промежутки между всеми столбцами
                Kirigami.Icon {
                    source: modelData.icon
                    Layout.preferredWidth: Kirigami.Units.iconSizes.medium
                    Layout.preferredHeight: Kirigami.Units.iconSizes.medium
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 6.5
                    Layout.minimumWidth: Kirigami.Units.gridUnit * 4
                    spacing: 0
                    PlasmaComponents.Label {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        text: root.dayTitle(modelData.date)
                        font.bold: index === 0
                    }
                    PlasmaComponents.Label {
                        textFormat: Text.PlainText
                        Layout.fillWidth: true
                        elide: Text.ElideRight
                        opacity: 0.7
                        font.pointSize: Kirigami.Theme.smallFont.pointSize
                        text: root.dayDate(modelData.date)
                    }
                }
                // ветер дня: столбец фиксированной ширины — стрелка и скорость стоят на одних и тех же местах во всех строках
                RowLayout {
                    id: dayWind
                    readonly property bool calm: S.isCalm(modelData.wind_max, modelData.wind_dir, modelData.wind_deg)
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 3.4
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
                    PlasmaComponents.Label {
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
                // влажность дня: капля и процент, фиксированные места (помещается и в окне минимальной ширины)
                RowLayout {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 2.9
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
                    PlasmaComponents.Label {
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
                // температура дня: минимум — полоска диапазона на общей шкале недели — максимум
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    text: S.temp(modelData.tmin, root.units.temp)
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize
                    opacity: 0.6
                    horizontalAlignment: Text.AlignRight
                    font.features: { "tnum": 1 }
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 1.9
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
                    Rectangle {   // дорожка
                        anchors.verticalCenter: parent.verticalCenter
                        width: parent.width; height: 4; radius: 2
                        color: Kirigami.Theme.textColor; opacity: 0.12
                    }
                    Rectangle {   // диапазон дня, цвет от холодного к тёплому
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
                PlasmaComponents.Label {
                    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                    text: S.temp(modelData.tmax, root.units.temp)
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize
                    font.bold: true
                    horizontalAlignment: Text.AlignRight
                    font.features: { "tnum": 1 }   // цифры одной ширины — столбец ровный
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 1.9
                    Layout.minimumWidth: Layout.preferredWidth
                    Layout.alignment: Qt.AlignVCenter
                }
            }
        }
            }
        }

        // подвал: источник
        RowLayout {
            Layout.fillWidth: true
            PlasmaComponents.Label {
                textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
                text: root.hasData ? root.tr("updated") + " " + root.ageText(root.weather.updated_ts) : ""
                opacity: 0.6
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                Layout.fillWidth: true
            }
            // ссылка на источник в стиле подвала: приглушённый текст, при наведении — цвет ссылок темы и подчёркивание
            PlasmaComponents.Label {
                id: srcLink
                readonly property string url: root.hasData && /^https:\/\/[^\s"<>]+$/.test(root.weather.source_url || "")
                                              ? root.weather.source_url : "https://rp5.md"
                textFormat: Text.PlainText
                text: root.tr(root.hasData && root.weather.source === "openmeteo" ? "src_om" : "source")
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                font.underline: srcHover.hovered
                color: srcHover.hovered ? Kirigami.Theme.linkColor : Kirigami.Theme.textColor
                opacity: srcHover.hovered ? 1 : 0.6
                Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
                Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
                HoverHandler { id: srcHover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: Qt.openUrlExternally(srcLink.url) }
            }
        }

        // забирает лишнюю высоту, если контейнер на миг выше содержимого: блоки не разъезжаются
        Item { Layout.fillHeight: true; Layout.preferredHeight: 0 }
    }
}
