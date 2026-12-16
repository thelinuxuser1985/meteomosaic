import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami
import "Strings.js" as S

// «Прогноз и факт»: прогноз rp5 накануне и замеры станции за 7 дней (verify.json → days, считает скрипт: verify_days).
ColumnLayout {
    id: table
    property var days: []
    property bool open: false      // меняет окно виджета в ответ на toggled()
    signal toggled()
    property string openDay: ""   // раскрытый по часам день
    property int foldMs: 200
    property string lang
    property string tempUnit
    property var tr: k => k
    property var levelColor: l => Kirigami.Theme.textColor

    readonly property real colW: Kirigami.Units.gridUnit * 4.2
    readonly property real rowH: Kirigami.Units.gridUnit * 1.7
    // средняя ошибка по всем часам таблицы
    readonly property real avg: {
        var n = 0, s = 0
        days.forEach(d => d.hours.forEach(h => { n++; s += Math.abs(h.f - h.o) }))
        return n ? s / n : 0
    }
    function errColor(e) { return e <= 1 ? Kirigami.Theme.positiveTextColor : levelColor(e <= 2 ? 1 : 2) }
    onOpenChanged: if (!open) openDay = ""
    spacing: 0

    component Num: PlasmaComponents.Label {
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignRight
        elide: Text.ElideRight
        font.features: { "tnum": 1 }   // цифры одной ширины — столбцы ровные
        Layout.preferredWidth: table.colW
        Layout.minimumWidth: table.colW
        Layout.maximumWidth: table.colW
    }

    Item {
        Layout.fillWidth: true
        implicitHeight: button.implicitHeight
        PlasmaComponents.ToolButton {
            id: button
            anchors.left: parent.left
            flat: true
            icon.name: table.open ? "arrow-up" : "arrow-down"
            text: table.tr("fv_title")
            onClicked: table.toggled()
        }
        PlasmaComponents.Label {
            anchors.right: parent.right
            anchors.left: button.right
            anchors.verticalCenter: parent.verticalCenter
            horizontalAlignment: Text.AlignRight
            elide: Text.ElideRight
            textFormat: Text.PlainText
            opacity: 0.7
            text: table.tr("fv_avg").replace("{e}", S.tempDeltaOne(table.avg, table.tempUnit, table.lang))
        }
    }

    // место занимается сразу целиком, плавно раскрывается содержимое (как прогноз по дням)
    Item {
        id: box
        property real openFrac: table.open ? 1 : 0
        Behavior on openFrac { NumberAnimation { duration: table.foldMs; easing.type: Easing.InOutSine } }
        readonly property bool full: table.open || openFrac > 0
        Layout.fillWidth: true
        Layout.preferredHeight: full ? body.implicitHeight : 0
        visible: full
        Item {
            width: parent.width
            height: body.implicitHeight * box.openFrac
            clip: true
            opacity: box.openFrac
            ColumnLayout {
                id: body
                width: parent.width
                spacing: 0
                RowLayout {
                    id: head
                    Layout.preferredHeight: table.rowH
                    spacing: 0
                    opacity: 0.7
                    PlasmaComponents.Label { text: table.tr("fv_day"); textFormat: Text.PlainText; Layout.fillWidth: true; elide: Text.ElideRight
                                             font.pointSize: Kirigami.Theme.smallFont.pointSize }
                    Num { text: table.tr("fv_fc"); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                    Num { text: table.tr("fv_fact"); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                    Num { text: table.tr("fv_err"); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                    Num { text: table.tr("fv_pr"); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                    HoverHandler { id: headHover }
                    QQC2.ToolTip {
                        visible: headHover.hovered
                        delay: 400
                        width: Math.min(implicitWidth, Kirigami.Units.gridUnit * 18)
                        text: table.tr("fv_tip")
                    }
                }
                Repeater {
                    model: table.days
                    delegate: ColumnLayout {
                        id: day
                        required property var modelData
                        readonly property bool open: table.openDay === modelData.d
                        Layout.fillWidth: true
                        spacing: 0
                        Kirigami.Separator { Layout.fillWidth: true; opacity: 0.4 }
                        RowLayout {
                            Layout.preferredHeight: table.rowH
                            spacing: 0
                            PlasmaComponents.Label {
                                Layout.fillWidth: true
                                textFormat: Text.PlainText
                                elide: Text.ElideRight
                                text: new Date(day.modelData.d + "T12:00:00").toLocaleDateString(Qt.locale(S.localeOf(table.lang)), "ddd d")
                            }
                            Num { text: S.tempOne(day.modelData.f, table.tempUnit, table.lang); opacity: 0.7 }
                            Num { text: S.tempOne(day.modelData.o, table.tempUnit, table.lang) }
                            Num { text: S.tempDeltaOne(day.modelData.e, table.tempUnit, table.lang); font.bold: true
                                  color: table.errColor(day.modelData.e) }
                            Item {
                                Layout.preferredWidth: table.colW
                                Layout.fillHeight: true
                                Mark {
                                    id: pr
                                    anchors.right: parent.right
                                    anchors.rightMargin: Kirigami.Units.gridUnit
                                    anchors.verticalCenter: parent.verticalCenter
                                    kind: day.modelData.pr === true ? "yes" : day.modelData.pr === false ? "no" : "na"
                                    color: kind === "yes" ? Kirigami.Theme.positiveTextColor : kind === "no" ? table.levelColor(2)
                                                                                             : Kirigami.Theme.disabledTextColor
                                }
                                HoverHandler { id: prHover }
                                QQC2.ToolTip.visible: prHover.hovered
                                QQC2.ToolTip.delay: 400
                                QQC2.ToolTip.text: table.tr("fv_" + pr.kind)
                            }
                            TapHandler { onTapped: table.openDay = day.open ? "" : day.modelData.d }
                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                        }
                        Repeater {
                            model: day.open ? day.modelData.hours : []
                            delegate: RowLayout {
                                id: hour
                                required property var modelData
                                Layout.preferredHeight: Kirigami.Units.gridUnit * 1.25
                                spacing: 0
                                opacity: 0.75
                                PlasmaComponents.Label {
                                    Layout.fillWidth: true
                                    Layout.leftMargin: Kirigami.Units.largeSpacing
                                    textFormat: Text.PlainText
                                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                                    text: (hour.modelData.h < 10 ? "0" : "") + hour.modelData.h + ":00"
                                }
                                Num { text: S.tempOne(hour.modelData.f, table.tempUnit, table.lang); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                                Num { text: S.tempOne(hour.modelData.o, table.tempUnit, table.lang); font.pointSize: Kirigami.Theme.smallFont.pointSize }
                                Num { text: S.tempDeltaOne(Math.abs(hour.modelData.f - hour.modelData.o), table.tempUnit, table.lang)
                                      font.pointSize: Kirigami.Theme.smallFont.pointSize }
                                Item { Layout.preferredWidth: table.colW }
                            }
                        }
                    }
                }
            }
        }
    }
}
