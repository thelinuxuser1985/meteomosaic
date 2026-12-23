// Настройки: оповещения и точность прогноза (страница бокового меню).
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S
import "Sources.js" as Src

KCM.SimpleKCM {
    id: page

    // письмо справа налево: страница настроек зеркалится по выбранному языку виджета
    LayoutMirroring.enabled: S.isRtl(lang)
    LayoutMirroring.childrenInherit: true

    property string cfg_language
    property string cfg_languageDefault
    property string cfg_tempUnit
    property string cfg_tempUnitDefault
    property string cfg_windUnit
    property string cfg_windUnitDefault
    property string cfg_pressUnit
    property string cfg_pressUnitDefault
    property bool cfg_verifyEnabled
    property bool cfg_verifyEnabledDefault
    property bool cfg_verifyModels
    property bool cfg_verifyModelsDefault
    property bool cfg_national
    property bool cfg_nationalDefault
    property bool cfg_alertOfficial
    property bool cfg_alertOfficialDefault
    property bool cfg_alertQuake
    property bool cfg_alertQuakeDefault
    property bool cfg_alertForecast
    property bool cfg_alertForecastDefault
    property bool cfg_alertNotify
    property bool cfg_alertNotifyDefault
    property bool cfg_alertPrecise
    property bool cfg_alertPreciseDefault
    property string cfg_cityUrl
    property string cfg_cityUrlDefault

    // язык самой страницы настроек — сохранённый: меняется после «Применить», как и виджет
    LangLoader { id: userLangs }
    readonly property string lang: {
        userLangs.rev
        return S.effectiveLang(Plasmoid.configuration ? Plasmoid.configuration.language : cfg_language, Qt.locale().name)
    }
    function tr(k) { userLangs.rev; return S.tr(lang, k) }

    property int seq: 0
    // ---- точность прогноза: verify.json пишет скрипт при каждом обновлении ----
    property var verify: null
    readonly property var vUnits: S.units(cfg_tempUnit, cfg_windUnit, cfg_pressUnit, lang, Qt.locale().name)
    readonly property var vNames: ({ "rp5": "rp5", "om:ecmwf": "ECMWF", "om:icon": "ICON", "om:gfs": "GFS" })
    function vRow(m) {
        if (!m || m.mae === undefined) return ""
        var hit = S.tempDelta(verify.hit_c || 2, vUnits.temp, lang, false)
        var s = tr("c_v_row").replace("{e}", S.tempDelta(m.mae, vUnits.temp, lang, false))
                             .replace("{b}", S.tempDelta(m.bias, vUnits.temp, lang, true))
                             .replace("{t}", hit).replace("{h}", Math.round(m.hit2 * 100))
        if (m.precip_n) s += "; " + tr("c_v_pr").replace("{p}", Math.round(m.precip_ok * 100)).replace("{n}", m.precip_n)
        return s
    }
    // строки блока: [{text, bold}] — по источнику заголовок и две строки (завтра / через 2 дня)
    readonly property var vLines: {
        var v = verify, out = []
        if (!v || !v.enabled || !v.sources) return out
        var keys = ["rp5", "om:ecmwf", "om:icon", "om:gfs"]  // не начинать строку с «[»: после return без «;» склеится
        keys.forEach(function (k) {
            var r = v.sources[k]
            if (!r || (k !== "rp5" && !cfg_verifyModels)) return
            out.push({ text: vNames[k], bold: true })
            if (!r.ready) {
                out.push({ text: tr("v_collect").replace("{n}", r.days || 0).replace("{m}", v.min_days || 7), bold: false })
                return
            }
            out.push({ text: tr("c_v_d1") + ": " + vRow(r["24"]), bold: false })
            out.push({ text: tr("c_v_d2") + ": " + vRow(r["48"]), bold: false })
        })
        if (v.best && cfg_verifyModels) out.push({ text: tr("c_v_best").replace("{s}", vNames[v.best] || v.best), bold: true })
        return out
    }
    P5Support.DataSource {
        id: verifyReader
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            try { page.verify = JSON.parse(data["stdout"] || "null") } catch (e) { page.verify = null }
        }
    }
    Component.onCompleted: {
        seq++
        verifyReader.connectSource("cat \"${XDG_CACHE_HOME:-$HOME/.cache}/moldova-weather/verify.json\" 2>/dev/null #" + seq)
    }

    // прогноз метеослужбы предлагаем, только если она есть для выбранного города (определяет скрипт, см. meteomd.py)
    readonly property var natSrc: verify && verify.national_src ? verify.national_src : null

    Kirigami.FormLayout {
        // ---- прогноз метеослужбы ----
        Item { visible: page.natSrc !== null; Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_nat") }
        QQC2.CheckBox {
            visible: page.natSrc !== null
            text: page.natSrc ? page.tr("c_nat_on").replace("{s}", page.natSrc.src) : ""
            checked: page.cfg_national
            onToggled: page.cfg_national = checked
        }
        QQC2.Label {
            visible: page.natSrc !== null
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            textFormat: Text.PlainText
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.natSrc ? page.tr("c_nat_hint").replace("{p}", page.natSrc.place) : ""
        }

        // ---- оповещения ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_alerts") }
        QQC2.CheckBox {
            text: page.tr("c_al_official")
            checked: page.cfg_alertOfficial
            onToggled: page.cfg_alertOfficial = checked
        }
        QQC2.CheckBox {
            text: page.tr("c_al_quake")
            checked: page.cfg_alertQuake
            onToggled: page.cfg_alertQuake = checked
        }
        QQC2.CheckBox {
            text: page.tr("c_al_forecast")
            checked: page.cfg_alertForecast
            onToggled: page.cfg_alertForecast = checked
        }
        QQC2.CheckBox {
            text: page.tr("c_al_precise")
            checked: page.cfg_alertPrecise
            onToggled: page.cfg_alertPrecise = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_al_precise_hint")
        }
        QQC2.CheckBox {
            text: page.tr("c_al_notify")
            checked: page.cfg_alertNotify
            onToggled: page.cfg_alertNotify = checked
        }

        // ---- точность прогноза ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_verify") }
        // у источника нет станции-эталона, проверка не ведётся
        Kirigami.InlineMessage {
            Layout.fillWidth: true
            visible: !Src.byPlace(page.cfg_cityUrl).station
            type: Kirigami.MessageType.Information
            text: page.tr("v_om_na")
        }
        // ---- точность прогноза ----
        QQC2.CheckBox {
            text: page.tr("c_v_on")
            checked: page.cfg_verifyEnabled
            onToggled: page.cfg_verifyEnabled = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_v_hint")
        }
        QQC2.CheckBox {
            text: page.tr("c_v_models")
            enabled: page.cfg_verifyEnabled
            checked: page.cfg_verifyModels
            onToggled: page.cfg_verifyModels = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_v_models_hint")
        }
        ColumnLayout {
            visible: page.cfg_verifyEnabled && page.vLines.length > 0
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            spacing: 2
            Repeater {
                model: page.vLines
                delegate: QQC2.Label {
                    required property var modelData
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    textFormat: Text.PlainText
                    font.bold: modelData.bold
                    text: modelData.text
                }
            }
            QQC2.Label {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                opacity: 0.7
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                text: page.tr("c_v_note").replace("{m}", page.verify && page.verify.min_days ? page.verify.min_days : 7)
            }
        }
    }
}
