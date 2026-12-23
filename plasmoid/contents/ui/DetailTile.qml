import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

// One detail of the current weather: an icon and a short value, with the full text in the tooltip.
RowLayout {
    id: tile
    property string tip: ""
    property string value: ""
    property real colW: 6  // column width in gridUnit: fixed, so that the card does not shift with the text
    Layout.preferredWidth: Kirigami.Units.gridUnit * colW
    Layout.maximumWidth: Layout.preferredWidth
    default property alias iconSlot: slot.data
    spacing: Kirigami.Units.smallSpacing * 1.5
    Item {
        id: slot
        Layout.preferredWidth: Math.round(Kirigami.Units.iconSizes.small * 1.15)
        Layout.preferredHeight: Layout.preferredWidth
    }
    WText {
        Layout.fillWidth: true
        textFormat: Text.PlainText
        elide: Text.ElideRight
        opacity: 0.85
        text: tile.value
    }
    Accessible.role: Accessible.StaticText
    Accessible.name: tip
    HoverHandler { id: hover }
    QQC2.ToolTip.visible: hover.hovered && tip !== ""
    QQC2.ToolTip.delay: 300
    QQC2.ToolTip.text: tip
}
