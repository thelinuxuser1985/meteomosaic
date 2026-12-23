// Settings page: source, city, language and units.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S
import "Presets.js" as P
import "Sources.js" as Src

KCM.SimpleKCM {
    id: page

    // right-to-left languages: mirror the page according to the widget's language
    LayoutMirroring.enabled: S.isRtl(lang)
    LayoutMirroring.childrenInherit: true

    property string cfg_cityUrl
    property string cfg_cityUrlDefault
    property bool cfg_autoLocation
    property bool cfg_autoLocationDefault
    property string cfg_language
    property string cfg_languageDefault
    property string cfg_tempUnit
    property string cfg_tempUnitDefault
    property string cfg_windUnit
    property string cfg_windUnitDefault
    property string cfg_pressUnit
    property string cfg_pressUnitDefault
    // the page uses the saved language, which changes after "Apply"
    LangLoader { id: userLangs }
    readonly property string lang: {
        userLangs.rev
        return S.effectiveLang(Plasmoid.configuration ? Plasmoid.configuration.language : cfg_language, Qt.locale().name)
    }
    function tr(k) { userLangs.rev; return S.tr(lang, k) }

    readonly property bool cyrillic: ["ru", "ua", "be"].indexOf(lang) >= 0

    // while a unit is set to "auto", the unit actually in use is marked
    readonly property var autoU: S.autoUnits(lang, Qt.locale().name)
    function auto(now) { return tr("c_auto_short") + " (" + now + ")" }

    // languages sorted by their own names in code point order: Latin, Cyrillic, Arabic, Chinese
    readonly property var sortedLangs: {
        userLangs.rev
        return S.langs().sort(function (a, b) { return S.langName(a) < S.langName(b) ? -1 : 1 })
    }

    property int seq: 0
    function shellQuote(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    function indexOfCity(u) {
        for (var i = 0; i < P.CITIES.length; i++)
            if (P.CITIES[i].city === u) return i
        return -1
    }

    property string checking: ""
    Script { id: script }

    // ---- source (Sources.js); the place is stored in cityUrl with the source's prefix ----
    property string srcId: Src.byPlace(cfg_cityUrl).id
    readonly property bool srcOm: Src.byId(srcId).picker === "search"
    property var omItems: []
    property bool omBusy: false
    property string omChosen: ""  // name of the chosen place
    function omSearch() {
        var q = omField.text.trim()
        if (q === "") return
        omBusy = true
        omStatus.text = ""
        seq++
        omFinder.connectSource("timeout 60 " + script.cmd + " --search=" + shellQuote(q)
                               + " --lang=" + shellQuote(lang) + " #" + seq)
    }
    function omLabel(it) {
        return it.name + [it.region, it.country].filter(function (x) { return x && x !== it.name })
                                                .map(function (x) { return ", " + x }).join("")
    }

    // the user's country from the system locale (de_DE → DE): browsing starts there
    readonly property string homeCountry: (Qt.locale().name.split(/[_.@-]/)[1] || "").toUpperCase()
    // the list of Moldovan district centres is shown only in Moldova or if one of them is already selected
    property bool showPresets: false
    property string homePath: ""
    property bool homeDone: false
    Component.onCompleted: {
        showPresets = homeCountry === "MD" || indexOfCity(cfg_cityUrl) >= 0
        if (srcOm) placeReader.connectSource("cat \"${XDG_CONFIG_HOME:-$HOME/.config}/meteomosaic/config.json\" #" + (++seq))
        else if (cfg_cityUrl === "") startBrowse()  // no city yet: start browsing from the user's country
    }

    function startBrowse() {
        browseStarted = true
        homeDone = homeCountry === ""
        homePath = ""
        loadLevel(0, "")
        if (!homeDone) {
            seq++
            homeFinder.connectSource("timeout 60 " + script.cmd + " --home-country=" + shellQuote(homeCountry)
                                     + " --lang=" + shellQuote(lang) + " #" + seq)
        }
    }
    // once both the country list and the user's country page are known, select it
    function tryHome() {
        if (homeDone || homePath === "" || levels.length < 1 || levels[0].sel !== 0) return
        homeDone = true
        var items = levels[0].items
        for (var i = 1; i < items.length; i++)
            if (items[i].path === homePath) { pick(0, i); return }
    }

    function runCheck() {
        var u = urlField.text.trim()
        if (u === "") return
        checking = u
        status.text = tr("c_checking")
        status.ok = true
        // unique comment: DataSource caches results by command text
        seq++
        checker.connectSource("timeout 120 " + script.cmd + " --check=" + shellQuote(u)
                              + " --lang=" + shellQuote(lang) + " #" + seq)
    }

    // ---- browsing: world → country → region → place (loaded and cached by the script) ----
    property var levels: []          // [{items: [{text, path, city}], sel}]
    property int browseToken: 0  // increases with every choice; outdated answers are ignored
    property bool browseBusy: false
    property bool browseStarted: false
    property var pendingBrowse: ({})

    function loadLevel(k, path) {
        browseBusy = true
        seq++
        var cmd = "timeout 120 " + script.cmd + " --browse" + (path !== "" ? "=" + shellQuote(path) : "")
                  + " --lang=" + shellQuote(lang) + " #" + seq
        pendingBrowse[cmd] = { k: k, token: browseToken }
        browser.connectSource(cmd)
    }

    function pick(k, i) {
        var lv = levels.slice(0, k + 1)
        lv[k] = { items: lv[k].items, sel: i }
        browseToken++
        browseBusy = false
        levels = lv
        if (i === 0) return
        var e = lv[k].items[i]
        if (e.city !== "") {
            urlField.text = e.city
            cfg_cityUrl = e.city
            cityCombo.currentIndex = indexOfCity(e.city)
            runCheck()
        } else {
            status.text = ""
        }
        if (e.path !== "") loadLevel(k + 1, e.path)
    }

    P5Support.DataSource {
        id: browser
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            var p = page.pendingBrowse[source]
            delete page.pendingBrowse[source]
            if (!p || p.token !== page.browseToken) return
            page.browseBusy = false
            var r = null
            try { r = JSON.parse(data["stdout"]) } catch (e) { r = null }
            if (!r || !r.ok) {
                status.ok = false
                status.text = page.tr("b_error") + (r && r.error ? ": " + r.error : "")
                return
            }
            var items = [{ text: page.tr(p.k === 0 ? "b_country" : "b_region"), path: "", city: "" }]
            r.items.forEach(function (it) {
                items.push({ text: it.name + (it.hint ? " — " + it.hint : ""), path: it.path || "", city: it.city || "" })
                it.places.forEach(function (pl) {
                    items.push({ text: "    " + pl.name, path: "", city: pl.city })
                })
            })
            var lv = page.levels.slice(0, p.k)
            lv.push({ items: items, sel: 0 })
            page.levels = lv
            if (p.k === 0) page.tryHome()
        }
    }

    P5Support.DataSource {
        id: homeFinder
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            var r = null
            try { r = JSON.parse(data["stdout"]) } catch (e) { r = null }
            if (r && r.ok && r.path) {
                page.homePath = r.path
                page.tryHome()
            } else {
                page.homeDone = true  // country not found: the user chooses it
            }
        }
    }

    P5Support.DataSource {
        id: checker
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            try {
                var r = JSON.parse(data["stdout"])
                status.ok = r.ok
                // replace a name-based address with the page number unless the field has changed since
                if (r.ok && r.city && r.city !== page.checking && urlField.text.trim() === page.checking) {
                    urlField.text = r.city
                    page.cfg_cityUrl = r.city
                }
                status.text = r.ok ? page.tr("c_found") + ": " + r.place + (r.region ? " (" + r.region + ")" : "") + ", " + r.temp + "°"
                                   : page.tr("c_unsuitable") + ": " + r.error
            } catch (e) {
                status.ok = false
                status.text = page.tr("c_cant")
            }
        }
    }

    P5Support.DataSource {
        id: omFinder
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            page.omBusy = false
            var r = null
            try { r = JSON.parse(data["stdout"]) } catch (e) { r = null }
            if (!r || !r.ok) {
                page.omItems = []
                omStatus.ok = false
                omStatus.text = page.tr("b_error") + (r && r.error ? ": " + r.error : "")
                return
            }
            page.omItems = r.items
            omStatus.ok = r.items.length > 0
            omStatus.text = r.items.length ? "" : page.tr("c_om_none")
        }
    }

    // name of the already chosen Open-Meteo place, from the script's settings
    P5Support.DataSource {
        id: placeReader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            try {
                var c = JSON.parse(data["stdout"]).om_city
                if (c && c.name) page.omChosen = page.omLabel(c)
            } catch (e) {}
        }
    }

    // Drop-down for a setting value. A language change rebuilds the model and resets ComboBox to the first item, so the
    // selection is restored after every model change.
    component ValueCombo: QQC2.ComboBox {
        id: vc
        property var items: []
        property string value
        signal picked(string v)
        textRole: "text"
        model: items
        Layout.preferredWidth: Kirigami.Units.gridUnit * 12
        function sync() { currentIndex = page.indexOfValue(items, value) }
        onModelChanged: Qt.callLater(sync)
        onValueChanged: sync()
        Component.onCompleted: sync()
        onActivated: index => picked(items[index].value)
    }

    function indexOfValue(model, v) {
        for (var i = 0; i < model.length; i++)
            if (model[i].value === v) return i
        return 0
    }

    Kirigami.FormLayout {
        // ---- weather source ----
        RadioOptions {
            Kirigami.FormData.label: page.tr("c_source")
            items: Src.LIST.map(function (s) { return { value: s.id, text: page.tr(s.option) } })
            value: page.srcId
            onPicked: v => {
                page.srcId = v  // the source itself changes once a place is chosen
                if (!page.srcOm && !page.browseStarted && page.cfg_cityUrl === "") page.startBrowse()
            }
        }

        // ---- place search ----
        QQC2.Label {
            visible: page.srcOm
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_om_hint")
        }
        RowLayout {
            visible: page.srcOm
            Kirigami.FormData.label: page.tr("c_om_place")
            QQC2.TextField {
                id: omField
                Layout.preferredWidth: Kirigami.Units.gridUnit * 18
                placeholderText: page.tr("c_om_ph")
                onAccepted: page.omSearch()
            }
            QQC2.Button {
                text: page.tr("c_om_find")
                icon.name: "search"
                enabled: !page.omBusy && omField.text.trim() !== ""
                onClicked: page.omSearch()
            }
        }
        QQC2.ComboBox {
            visible: page.srcOm && page.omItems.length > 0
            Layout.preferredWidth: Kirigami.Units.gridUnit * 18
            model: [page.tr("c_om_pick").replace("{n}", page.omItems.length)]
                   .concat(page.omItems.map(function (it) { return page.omLabel(it) }))
            onModelChanged: currentIndex = 0
            onActivated: index => {
                if (index < 1) return
                var it = page.omItems[index - 1]
                page.cfg_cityUrl = Src.byId(page.srcId).prefix + it.id
                page.omChosen = page.omLabel(it)
            }
        }
        QQC2.Label {
            visible: page.srcOm && page.omBusy
            text: page.tr("b_loading")
            opacity: 0.7
        }
        QQC2.Label {
            id: omStatus
            property bool ok: true
            visible: page.srcOm && text !== ""
            textFormat: Text.PlainText
            color: ok ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.negativeTextColor
        }
        QQC2.Label {
            visible: page.srcOm && Src.byPlace(page.cfg_cityUrl).id === page.srcId && page.omChosen !== ""
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            textFormat: Text.PlainText
            text: page.tr("c_om_now") + ": " + page.omChosen
        }

        // ---- rp5: city ----
        QQC2.ComboBox {
            id: cityCombo
            visible: page.showPresets && !page.srcOm
            Kirigami.FormData.label: page.tr("c_city")
            Layout.preferredWidth: Kirigami.Units.gridUnit * 18
            model: P.CITIES.map(function (c) { return page.cyrillic ? c.ru : c.en })
            function sync() { currentIndex = page.indexOfCity(page.cfg_cityUrl) }
            onModelChanged: Qt.callLater(sync)
            Component.onCompleted: sync()
            Connections {
                target: page
                function onCfg_cityUrlChanged() { cityCombo.sync() }
            }
            displayText: currentIndex >= 0 ? currentText : page.tr("c_custom")
            onActivated: index => {
                page.cfg_cityUrl = P.CITIES[index].city
                urlField.text = P.CITIES[index].city
                status.text = ""
            }
        }

        RowLayout {
            visible: !page.srcOm
            Kirigami.FormData.label: page.tr("c_link")
            QQC2.TextField {
                id: urlField
                Layout.preferredWidth: Kirigami.Units.gridUnit * 18
                text: Src.byPlace(page.cfg_cityUrl).picker === "rp5" ? page.cfg_cityUrl : ""
                placeholderText: "https://rp5.ru/…"
                onTextEdited: {
                    page.cfg_cityUrl = text.trim()
                    cityCombo.currentIndex = page.indexOfCity(text.trim())
                    status.text = ""
                }
            }
            QQC2.Button {
                text: page.tr("c_check")
                onClicked: page.runCheck()
            }
        }

        QQC2.Label {
            id: status
            property bool ok: true
            textFormat: Text.PlainText
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            color: ok ? Kirigami.Theme.positiveTextColor : Kirigami.Theme.negativeTextColor
            visible: text !== "" && !page.srcOm
        }

        QQC2.Button {
            visible: !page.browseStarted && !page.srcOm
            text: page.tr("b_browse")
            onClicked: page.startBrowse()
        }

        ColumnLayout {
            visible: page.browseStarted && !page.srcOm
            Repeater {
                model: page.levels.length
                delegate: QQC2.ComboBox {
                    id: lc
                    required property int index
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 18
                    textRole: "text"
                    model: page.levels[index] ? page.levels[index].items : []
                    function restore() { if (page.levels[index]) currentIndex = page.levels[index].sel }
                    onModelChanged: Qt.callLater(restore)
                    Component.onCompleted: restore()
                    Connections {
                        target: page
                        function onLevelsChanged() { Qt.callLater(lc.restore) }
                    }
                    onActivated: i => page.pick(index, i)
                }
            }
            QQC2.Label {
                visible: page.browseBusy
                text: page.tr("b_loading")
                opacity: 0.7
            }
        }

        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_hint")
            visible: !page.srcOm
        }

        Item { Kirigami.FormData.isSection: true }

        // travel mode: city by IP address
        QQC2.CheckBox {
            Kirigami.FormData.label: page.tr("c_travel")
            text: page.tr("c_autoloc")
            checked: page.cfg_autoLocation
            onToggled: page.cfg_autoLocation = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_autoloc_hint")
        }

        // ---- language and units ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_p_units") }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_language")
            items: [{ value: "auto", text: page.auto(S.langName(S.siteLang(Qt.locale().name))) }].concat(
                page.sortedLangs.map(function (l) { return { value: l, text: S.langName(l) } }))
            // the chosen translation no longer exists: show English, which is in effect
            value: page.cfg_language === "auto" || page.sortedLangs.indexOf(page.cfg_language) >= 0 ? page.cfg_language : "en"
            onPicked: v => page.cfg_language = v
        }
        RadioOptions {
            Kirigami.FormData.label: page.tr("c_temp")
            items: [
                { value: "c", text: "°C" },
                { value: "f", text: "°F" }]
            value: page.cfg_tempUnit === "auto" ? page.autoU.temp : page.cfg_tempUnit
            onPicked: v => page.cfg_tempUnit = v
        }
        RadioOptions {
            Kirigami.FormData.label: page.tr("c_windu")
            items: [
                { value: "ms", text: page.tr("u_ms") },
                { value: "kmh", text: page.tr("u_kmh") },
                { value: "mph", text: page.tr("u_mph") },
                { value: "kn", text: page.tr("u_kn") },
                { value: "bft", text: page.tr("u_bft") }]
            value: page.cfg_windUnit === "auto" ? page.autoU.wind : page.cfg_windUnit
            onPicked: v => page.cfg_windUnit = v
        }
        RadioOptions {
            Kirigami.FormData.label: page.tr("c_pressu")
            items: [
                { value: "mmhg", text: page.tr("u_mmhg") },
                { value: "hpa", text: page.tr("u_hpa") },
                { value: "inhg", text: page.tr("u_inhg") }]
            value: page.cfg_pressUnit === "auto" ? page.autoU.press : page.cfg_pressUnit
            onPicked: v => page.cfg_pressUnit = v
        }
    }
}
