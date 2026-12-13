// Настройки: основные — город, язык и единицы, вид виджета (страница бокового меню).
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Dialogs
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S
import "Presets.js" as P

KCM.SimpleKCM {
    id: page

    // арабский: страница настроек зеркалится по выбранному языку виджета
    LayoutMirroring.enabled: lang === "ar"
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
    property string cfg_panelShow
    property string cfg_panelShowDefault
    property bool cfg_panelFontAuto
    property bool cfg_panelFontAutoDefault
    property string cfg_panelFontFamily
    property string cfg_panelFontFamilyDefault
    property int cfg_panelFontSize
    property int cfg_panelFontSizeDefault
    property int cfg_panelFontWeight
    property int cfg_panelFontWeightDefault
    property bool cfg_panelFontItalic
    property bool cfg_panelFontItalicDefault
    property string cfg_dimMode
    property string cfg_dimModeDefault
    property int cfg_dimTransp
    property int cfg_dimTranspDefault
    property int cfg_dimDesat
    property int cfg_dimDesatDefault
    property bool cfg_showHourly
    property bool cfg_showHourlyDefault
    property int cfg_hourStep
    property int cfg_hourStepDefault

    // язык самой страницы настроек: по выбору в разделе «Язык и единицы»
    readonly property string lang: S.effectiveLang(cfg_language, Qt.locale().name)
    function tr(k) { return S.tr(lang, k) }

    readonly property bool cyrillic: ["ru", "ua", "be"].indexOf(lang) >= 0

    property int seq: 0
    function shellQuote(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }

    function indexOfCity(u) {
        for (var i = 0; i < P.CITIES.length; i++)
            if (P.CITIES[i].city === u) return i
        return -1
    }

    property string checking: ""

    // ---- источник: rp5 или Open-Meteo (место Open-Meteo хранится в cityUrl как «om:<id>») ----
    property bool srcOm: cfg_cityUrl.indexOf("om:") === 0
    property var omItems: []
    property bool omBusy: false
    property string omChosen: ""     // название выбранного места (для строки «Выбрано»)
    function omSearch() {
        var q = omField.text.trim()
        if (q === "") return
        omBusy = true
        omStatus.text = ""
        seq++
        omFinder.connectSource("timeout 60 python3 -I \"$HOME/.local/bin/truecast\" --search=" + shellQuote(q)
                               + " --lang=" + shellQuote(S.LOCALES[lang]) + " #" + seq)
    }
    function omLabel(it) {
        return it.name + [it.region, it.country].filter(function (x) { return x && x !== it.name })
                                                .map(function (x) { return ", " + x }).join("")
    }

    // Страна пользователя по системной локали (de_DE → DE): с неё начинается выбор по странам.
    readonly property string homeCountry: (Qt.locale().name.split(/[_.@-]/)[1] || "").toUpperCase()
    // Список районных центров Молдовы — только для Молдовы или если уже выбран один из них (решается при открытии).
    property bool showPresets: false
    property string homePath: ""
    property bool homeDone: false
    Component.onCompleted: {
        showPresets = homeCountry === "MD" || indexOfCity(cfg_cityUrl) >= 0
        if (srcOm) placeReader.connectSource("cat \"${XDG_CONFIG_HOME:-$HOME/.config}/truecast/config.json\" #" + (++seq))
        else if (cfg_cityUrl === "") startBrowse()  // город ещё не выбран: сразу открываем выбор со страны пользователя
    }

    function startBrowse() {
        browseStarted = true
        homeDone = homeCountry === ""
        homePath = ""
        loadLevel(0, "")
        if (!homeDone) {
            seq++
            homeFinder.connectSource("timeout 60 python3 -I \"$HOME/.local/bin/truecast\" --home-country=" + shellQuote(homeCountry)
                                     + " --lang=" + shellQuote(S.LOCALES[lang]) + " #" + seq)
        }
    }
    // Когда готовы и список стран, и адрес страны пользователя — выбираем её (дальше грузятся её регионы).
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
        // уникальный комментарий: DataSource кэширует результат по тексту команды
        seq++
        checker.connectSource("timeout 120 python3 -I \"$HOME/.local/bin/truecast\" --check=" + shellQuote(u)
                              + " --lang=" + shellQuote(S.LOCALES[lang]) + " #" + seq)
    }

    // ---- обзор: мир -> страна -> регион -> пункт (списки берёт скрипт, он же кэширует) ----
    property var levels: []          // [{items: [{text, path, city}], sel}]
    property int browseToken: 0      // растёт при каждом выборе: устаревшие ответы отбрасываются
    property bool browseBusy: false
    property bool browseStarted: false
    property var pendingBrowse: ({})

    function loadLevel(k, path) {
        browseBusy = true
        seq++
        var cmd = "timeout 120 python3 -I \"$HOME/.local/bin/truecast\" --browse" + (path !== "" ? "=" + shellQuote(path) : "")
                  + " --lang=" + shellQuote(S.LOCALES[lang]) + " #" + seq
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
                page.homeDone = true  // страна не найдена — пользователь выберет сам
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
                // адрес вида «Погода_в_…» заменяем номером страницы, если поле с тех пор не менялось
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

    // название уже выбранного места Open-Meteo — из настроек скрипта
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

    // Выпадающий список значения настройки. При смене языка модель пересоздаётся, и ComboBox
    // сбрасывает выбор на первый пункт; поэтому выбор восстанавливается после каждой смены модели.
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

    FontDialog {
        id: fontDialog
        onAccepted: {
            page.cfg_panelFontFamily = selectedFont.family
            if (selectedFont.pointSize > 0) page.cfg_panelFontSize = Math.round(selectedFont.pointSize)
            page.cfg_panelFontWeight = selectedFont.weight
            page.cfg_panelFontItalic = selectedFont.italic
        }
    }
    readonly property font panelFont: Qt.font({ family: cfg_panelFontFamily || Kirigami.Theme.defaultFont.family,
                                                pointSize: Math.max(1, cfg_panelFontSize),
                                                weight: cfg_panelFontWeight, italic: cfg_panelFontItalic })

    Kirigami.FormLayout {
        // ---- источник погоды ----
        QQC2.ComboBox {
            id: srcCombo
            Kirigami.FormData.label: page.tr("c_source")
            Layout.preferredWidth: Kirigami.Units.gridUnit * 18
            model: [page.tr("c_src_rp5"), page.tr("c_src_om")]
            currentIndex: page.srcOm ? 1 : 0
            onActivated: index => {
                page.srcOm = index === 1  // сам источник меняется, когда выбрано место
                if (!page.srcOm && !page.browseStarted && page.cfg_cityUrl === "") page.startBrowse()
            }
        }

        // ---- Open-Meteo: поиск места ----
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
                page.cfg_cityUrl = "om:" + it.id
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
            visible: page.srcOm && page.cfg_cityUrl.indexOf("om:") === 0 && page.omChosen !== ""
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            textFormat: Text.PlainText
            text: page.tr("c_om_now") + ": " + page.omChosen
        }

        // ---- rp5: город ----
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
                text: page.cfg_cityUrl.indexOf("om:") === 0 ? "" : page.cfg_cityUrl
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

        // поездки: город по IP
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

        // ---- язык и единицы ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_p_units") }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_language")
            items: [{ value: "auto", text: page.tr("c_auto") }].concat(
                S.SITE_LANGS.map(function (l) { return { value: l, text: S.LANG_NAMES[l] } }))
            value: page.cfg_language
            onPicked: v => page.cfg_language = v
        }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_temp")
            items: [
                { value: "auto", text: page.tr("c_auto") },
                { value: "c", text: "°C" },
                { value: "f", text: "°F" }]
            value: page.cfg_tempUnit
            onPicked: v => page.cfg_tempUnit = v
        }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_windu")
            items: [
                { value: "auto", text: page.tr("c_auto") },
                { value: "ms", text: page.tr("u_ms") },
                { value: "kmh", text: page.tr("u_kmh") },
                { value: "mph", text: page.tr("u_mph") },
                { value: "kn", text: page.tr("u_kn") },
                { value: "bft", text: page.tr("u_bft") }]
            value: page.cfg_windUnit
            onPicked: v => page.cfg_windUnit = v
        }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_pressu")
            items: [
                { value: "auto", text: page.tr("c_auto") },
                { value: "mmhg", text: page.tr("u_mmhg") },
                { value: "hpa", text: page.tr("u_hpa") },
                { value: "inhg", text: page.tr("u_inhg") }]
            value: page.cfg_pressUnit
            onPicked: v => page.cfg_pressUnit = v
        }

        // ---- вид в панели ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_sec_panel") }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_pshow")
            items: [
                { value: "both", text: page.tr("c_pshow_both") },
                { value: "temp", text: page.tr("c_pshow_temp") },
                { value: "icon", text: page.tr("c_pshow_icon") }]
            value: page.cfg_panelShow
            onPicked: v => page.cfg_panelShow = v
        }
        QQC2.RadioButton {
            Kirigami.FormData.label: page.tr("c_font")
            enabled: page.cfg_panelShow !== "icon"
            text: page.tr("c_auto")
            checked: page.cfg_panelFontAuto
            onToggled: if (checked) page.cfg_panelFontAuto = true
        }
        RowLayout {
            enabled: page.cfg_panelShow !== "icon"
            QQC2.RadioButton {
                text: page.tr("c_font_manual")
                checked: !page.cfg_panelFontAuto
                onToggled: if (checked) page.cfg_panelFontAuto = false
            }
            QQC2.Button {
                text: page.tr("c_font_choose")
                icon.name: "document-edit"
                enabled: !page.cfg_panelFontAuto
                onClicked: {
                    fontDialog.selectedFont = page.panelFont
                    fontDialog.open()
                }
            }
        }
        QQC2.Label {
            visible: !page.cfg_panelFontAuto && page.cfg_panelShow !== "icon"
            textFormat: Text.PlainText
            font: page.panelFont
            text: page.panelFont.family + ", " + page.cfg_panelFontSize + " pt"
        }

        // ---- вид виджета ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_sec_look") }
        ValueCombo {
            Kirigami.FormData.label: page.tr("c_dim")
            items: [
                { value: "off", text: page.tr("c_dim_off") },
                { value: "hover", text: page.tr("c_dim_hover") },
                { value: "always", text: page.tr("c_dim_always") }]
            value: page.cfg_dimMode
            onPicked: v => page.cfg_dimMode = v
        }
        RowLayout {
            enabled: page.cfg_dimMode !== "off"
            Kirigami.FormData.label: page.tr("c_dim_tr")
            QQC2.Slider {
                id: dimTranspSl
                Layout.preferredWidth: Kirigami.Units.gridUnit * 9
                from: 0; to: 80; stepSize: 5
                value: page.cfg_dimTransp
                onMoved: page.cfg_dimTransp = Math.round(value)
            }
            QQC2.Label { text: page.cfg_dimTransp + " %"; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.5 }
        }
        RowLayout {
            enabled: page.cfg_dimMode !== "off"
            Kirigami.FormData.label: page.tr("c_dim_sat")
            QQC2.Slider {
                id: dimDesatSl
                Layout.preferredWidth: Kirigami.Units.gridUnit * 9
                from: 0; to: 100; stepSize: 5
                value: page.cfg_dimDesat
                onMoved: page.cfg_dimDesat = Math.round(value)
            }
            QQC2.Label { text: page.cfg_dimDesat + " %"; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.5 }
        }
        QQC2.CheckBox {
            text: page.tr("c_hshow")
            checked: page.cfg_showHourly
            onToggled: page.cfg_showHourly = checked
        }
        ValueCombo {
            enabled: page.cfg_showHourly
            Kirigami.FormData.label: page.tr("c_hstep")
            items: [1, 2, 3, 6].map(function (n) { return { value: String(n), text: n + " " + page.tr("u_h") } })
            value: String(page.cfg_hourStep)
            onPicked: v => page.cfg_hourStep = parseInt(v)
        }
    }
}
