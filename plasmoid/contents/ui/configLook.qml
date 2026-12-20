// Настройки: внешний вид — панель, окно виджета, рабочий стол (страница бокового меню).
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Dialogs
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.kcmutils as KCM
import "Strings.js" as S

KCM.SimpleKCM {
    id: page

    // письмо справа налево: страница настроек зеркалится по выбранному языку виджета
    LayoutMirroring.enabled: S.isRtl(lang)
    LayoutMirroring.childrenInherit: true

    property string cfg_language
    property string cfg_languageDefault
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
    property string cfg_windowFont
    property string cfg_windowFontDefault
    property bool cfg_showHourly
    property bool cfg_showHourlyDefault
    property int cfg_hourStep
    property int cfg_hourStepDefault
    property string cfg_dimMode
    property string cfg_dimModeDefault
    property int cfg_dimTransp
    property int cfg_dimTranspDefault
    property int cfg_dimDesat
    property int cfg_dimDesatDefault

    LangLoader { id: userLangs }
    readonly property string lang: {
        userLangs.rev
        return S.effectiveLang(Plasmoid.configuration ? Plasmoid.configuration.language : cfg_language, Qt.locale().name)
    }
    function tr(k) { userLangs.rev; return S.tr(lang, k) }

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
        // ---- панель ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_sec_panel") }
        RadioOptions {
            Kirigami.FormData.label: page.tr("c_pshow")
            items: [
                { value: "both", text: page.tr("c_pshow_both") },
                { value: "temp", text: page.tr("c_pshow_temp") },
                { value: "icon", text: page.tr("c_pshow_icon") }]
            value: page.cfg_panelShow
            onPicked: v => page.cfg_panelShow = v
        }
        RadioOptions {
            enabled: page.cfg_panelShow !== "icon"
            Kirigami.FormData.label: page.tr("c_pfont")
            items: [
                { value: "auto", text: page.tr("c_auto") },
                { value: "manual", text: page.tr("c_font_manual") }]
            value: page.cfg_panelFontAuto ? "auto" : "manual"
            onPicked: v => page.cfg_panelFontAuto = v === "auto"
        }
        RowLayout {
            enabled: !page.cfg_panelFontAuto && page.cfg_panelShow !== "icon"
            QQC2.Button {
                text: page.tr("c_font_choose")
                icon.name: "document-edit"
                onClicked: {
                    fontDialog.selectedFont = page.panelFont
                    fontDialog.open()
                }
            }
            QQC2.Label {
                textFormat: Text.PlainText
                Layout.maximumWidth: Kirigami.Units.gridUnit * 16
                elide: Text.ElideRight
                text: page.panelFont.family + ", " + page.cfg_panelFontSize + " pt"
            }
        }

        // ---- окно виджета ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_sec_window") }
        QQC2.CheckBox {
            text: page.tr("c_hshow")
            checked: page.cfg_showHourly
            onToggled: page.cfg_showHourly = checked
        }
        RadioOptions {
            enabled: page.cfg_showHourly
            Kirigami.FormData.label: page.tr("c_hstep")
            items: [1, 2, 3, 6].map(function (n) { return { value: String(n), text: n + " " + page.tr("u_h") } })
            value: String(page.cfg_hourStep)
            onPicked: v => page.cfg_hourStep = parseInt(v)
        }

        QQC2.ComboBox {
            // только гарнитура: размеры и жирность в окне свои
            Kirigami.FormData.label: page.tr("c_wfont")
            Layout.preferredWidth: Kirigami.Units.gridUnit * 14
            readonly property var families: Qt.fontFamilies()
            model: [page.tr("c_wfont_sys")].concat(families)
            currentIndex: page.cfg_windowFont === "" ? 0 : families.indexOf(page.cfg_windowFont) + 1
            onActivated: i => page.cfg_windowFont = i === 0 ? "" : families[i - 1]
        }

        // ---- рабочий стол ----
        Item { Kirigami.FormData.isSection: true; Kirigami.FormData.label: page.tr("c_sec_desktop") }
        RadioOptions {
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
                Layout.preferredWidth: Kirigami.Units.gridUnit * 9
                from: 0; to: 100; stepSize: 5
                value: page.cfg_dimDesat
                onMoved: page.cfg_dimDesat = Math.round(value)
            }
            QQC2.Label { text: page.cfg_dimDesat + " %"; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.5 }
        }
    }
}
