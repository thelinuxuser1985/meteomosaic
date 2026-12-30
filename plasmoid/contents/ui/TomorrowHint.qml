import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami
import "Strings.js" as S

// Hint for tomorrow: the forecast in one line, with an icon showing how far to trust it, judged by agreement between rp5
// and three models (verify.json → hint, computed by tomorrow_hint in the script).
Rectangle {
    id: card
    property var hint: null
    property var accuracy: null   // verify.json → sources.rp5["24"]: mae, precip_ok, precip_n
    property var national: null   // verify.json → national: {day, lang, tmin, tmax, text, src, url, org, place}
    property string lang
    property string tempUnit
    property var tr: k => k
    property bool foldable: false  // arrow for the 7-day forecast
    property real foldFrac: 0  // how far the day list is open (0-1): rotates the arrow
    signal toggled()
    property var levelColor: l => Kirigami.Theme.textColor

    readonly property bool wet: !!hint && !!hint.ptype  // rp5 forecasts precipitation
    readonly property int yes: hint ? hint.yes : 0  // models out of three that forecast precipitation; -1: no comparison
    readonly property bool judged: yes >= 0
    readonly property string kind: wet ? (yes >= 2 ? "ok" : "doubt") : (yes > 0 ? "umbrella" : "ok")
    readonly property color accent: kind === "ok" ? Kirigami.Theme.positiveTextColor : levelColor(kind === "doubt" ? 1 : 2)
    function lower(s) { return s.charAt(0).toLowerCase() + s.slice(1) }
    // hint.ptype rather than wet: wet may be updated after these lines when the forecast changes
    readonly property string headline: {
        if (!hint) return ""
        var a = S.temp(hint.tmin, tempUnit), b = S.temp(hint.tmax, tempUnit)
        var p = hint.ptype ? lower(hint.precip || tr("hint_" + hint.ptype)) : tr(yes > 0 ? "hint_maybe" : "hint_dry")
        return tr(a === b ? "hint_t1" : "hint_t").replace("{a}", a === b ? a : a.replace("°", ""))  // «+2…+10°»
            .replace("{b}", b).replace("{p}", p)
    }
    readonly property string verdict: {  // plain wording for the tooltip
        if (!hint || !judged) return ""
        var k = hint.ptype ? ["doubt", "doubt", "most", "ok"][yes] : ["ok", "wet", "wet", "most"][yes]
        return tr("hint_" + k).replace("{p}", tr("hint_" + hint.ptype))
    }

    // usual accuracy: temperature error and share of correct precipitation forecasts
    readonly property string usual: {
        if (!accuracy) return ""
        var s = tr("hint_acc").replace("{e}", S.tempDeltaOne(accuracy.mae, tempUnit, lang))
        if (accuracy.precip_n) s += "\n" + tr("hint_acc_pr").replace("{n}", Math.round(accuracy.precip_ok * accuracy.precip_n)).replace("{m}", accuracy.precip_n)
        return s
    }

    // national forecast labelled with its site; its wording is shown only in the same language
    readonly property string natLine: natText ? national.src + ": " + natText : ""
    readonly property string natUrl: national && /^https:\/\/[^\s"<>]+$/.test(national.url || "") ? national.url : ""
    readonly property string natText: {
        if (!national || !national.src) return ""
        var d = national, a = S.temp(d.tmin, tempUnit), b = S.temp(d.tmax, tempUnit)
        var t = d.tmin === null || d.tmin === undefined || a === b ? b : tr("nat_range").replace("{a}", a.replace("°", "")).replace("{b}", b)
        return t + (d.text && d.lang === lang ? ", " + lower(d.text) : "")
    }
    // whose forecast it is; the WMO terms require naming their service in full
    readonly property string natFrom: natText && national.org
        ? national.src + ": " + national.org + ", " + national.place + "\nWMO World Weather Information Service" : ""
    // did not fit in one line: show the full text in the tooltip
    readonly property string cut: (head.truncated ? headline + "\n" : "") + (nat.truncated ? natLine + "\n" : "")
    readonly property string tip: [cut.trim(), verdict, usual, natFrom].filter(function (x) { return x !== "" }).join("\n\n")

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
            visible: card.judged
            kind: card.kind
            color: card.accent
            Layout.preferredWidth: Kirigami.Units.iconSizes.medium * 0.875
            Layout.preferredHeight: Layout.preferredWidth
        }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 0
            WText {
                Layout.fillWidth: true
                textFormat: Text.PlainText
                id: head
                elide: Text.ElideRight
                font.bold: true
                text: card.headline
            }
            RowLayout {
                Layout.fillWidth: true
                visible: card.natText !== ""
                spacing: 0
                // the site name links to the district page
                WText {
                    text: card.national ? card.national.src : ""
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    font.underline: card.natUrl !== ""
                    color: natHover.hovered ? Kirigami.Theme.linkColor : Kirigami.Theme.textColor
                    opacity: natHover.hovered ? 1 : 0.8
                    HoverHandler { id: natHover; enabled: card.natUrl !== ""; cursorShape: Qt.PointingHandCursor }
                    TapHandler { enabled: card.natUrl !== ""; onTapped: Qt.openUrlExternally(card.natUrl) }
                    Accessible.role: Accessible.Link
                    Accessible.name: text
                }
                WText {
                    id: nat
                    Layout.fillWidth: true
                    elide: Text.ElideRight
                    opacity: 0.8
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    text: ": " + card.natText
                }
            }
        }
        PlasmaComponents.ToolButton {
            id: fold
            visible: card.foldable
            text: card.tr(card.foldFrac > 0.5 ? "collapse" : "forecast")
            display: QQC2.AbstractButton.IconOnly
            Layout.preferredWidth: Kirigami.Units.iconSizes.medium
            Layout.preferredHeight: Layout.preferredWidth
            contentItem: Item {
                Kirigami.Icon {
                    anchors.centerIn: parent
                    width: Kirigami.Units.iconSizes.small
                    height: width
                    source: "arrow-down"
                    opacity: fold.hovered ? 1 : 0.7
                    rotation: 180 * card.foldFrac
                }
            }
            onClicked: card.toggled()
            QQC2.ToolTip.visible: hovered
            QQC2.ToolTip.delay: 400
            QQC2.ToolTip.text: text
        }
    }
    Accessible.role: Accessible.StaticText
    Accessible.name: headline + (natLine ? ". " + natLine : "")
    Accessible.description: tip
    HoverHandler { id: hover }
    // custom tooltip: the standard one is at most 14 gridUnit wide and wraps the last word
    QQC2.ToolTip {
        id: bubble
        visible: hover.hovered && !fold.hovered && card.tip !== ""
        delay: 400
        text: card.tip
        contentWidth: Math.min(Math.ceil(tipLabel.implicitWidth), Kirigami.Units.gridUnit * 24)
        contentItem: QQC2.Label {
            id: tipLabel
            text: bubble.text
            textFormat: Text.PlainText
            wrapMode: Text.WordWrap
            font: bubble.font
        }
    }
}
