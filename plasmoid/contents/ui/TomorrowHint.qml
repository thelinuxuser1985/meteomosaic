import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami
import "Strings.js" as S

// Подсказка на завтра: прогноз одной строкой и насколько ему верить — по согласию rp5 и трёх моделей
// (verify.json → hint, считает скрипт: tomorrow_hint).
Rectangle {
    id: card
    property var hint: null
    property string lang
    property string tempUnit
    property var tr: k => k
    property var levelColor: l => Kirigami.Theme.textColor

    readonly property bool wet: !!hint && !!hint.ptype  // осадки обещает rp5
    readonly property int yes: hint ? hint.yes : 0      // сколько моделей из трёх обещают осадки
    readonly property string kind: wet ? (yes >= 2 ? "ok" : "doubt") : (yes > 0 ? "umbrella" : "ok")
    readonly property color accent: kind === "ok" ? Kirigami.Theme.positiveTextColor : levelColor(kind === "doubt" ? 1 : 2)
    function lower(s) { return s.charAt(0).toLowerCase() + s.slice(1) }
    readonly property string headline: {
        if (!hint) return ""
        var a = S.temp(hint.tmin, tempUnit), b = S.temp(hint.tmax, tempUnit)
        var p = wet ? lower(hint.precip || tr("hint_" + hint.ptype)) : tr(yes > 0 ? "hint_maybe" : "hint_dry")
        return tr(a === b ? "hint_t1" : "hint_t").replace("{a}", a).replace("{b}", b).replace("{p}", p)
    }
    readonly property string verdict: {
        if (!hint) return ""
        if (!wet) return tr(yes > 0 ? "hint_wet" + yes : "hint_ok")
        return tr(["hint_only", "hint_half", "hint_most", "hint_ok"][yes]).replace("{p}", tr("hint_" + hint.ptype))
    }
    readonly property string details: {
        if (!hint) return ""
        var names = { "om:ecmwf": "ECMWF", "om:icon": "ICON", "om:gfs": "GFS" }
        var l = hint.models.map(m => names[m.src] + ": " + S.tempOne(m.tmin, tempUnit, lang) + " … " + S.tempOne(m.tmax, tempUnit, lang)
                                     + ", " + S.oneDigit(m.pr, lang) + " " + tr("u_mm"))
        l.push(tr("hint_tip").replace("{t}", new Date(hint.ts * 1000).toLocaleTimeString(Qt.locale(S.localeOf(lang)), "HH:mm")))
        return l.join("\n")
    }

    implicitHeight: row.implicitHeight + Kirigami.Units.largeSpacing * 2
    radius: Kirigami.Units.cornerRadius
    color: Qt.alpha(Kirigami.Theme.textColor, 0.06)
    RowLayout {
        id: row
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.margins: Kirigami.Units.largeSpacing
        spacing: Kirigami.Units.largeSpacing
        Mark {
            kind: card.kind
            color: card.accent
            Layout.preferredWidth: Kirigami.Units.iconSizes.medium * 0.875
            Layout.preferredHeight: Layout.preferredWidth
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            PlasmaComponents.Label {
                Layout.fillWidth: true
                textFormat: Text.PlainText
                wrapMode: Text.WordWrap
                font.bold: true
                text: card.headline
            }
            PlasmaComponents.Label {
                Layout.fillWidth: true
                textFormat: Text.PlainText
                wrapMode: Text.WordWrap
                color: card.accent
                text: card.verdict
            }
        }
    }
    HoverHandler { id: hover }
    QQC2.ToolTip.visible: hover.hovered && details !== ""
    QQC2.ToolTip.delay: 400
    QQC2.ToolTip.text: details
}
