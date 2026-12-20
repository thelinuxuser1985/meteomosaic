import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

// Значок подробности текущей погоды (ветер, влажность, давление, осадки); данные — в подсказке при наведении.
Item {
    id: tile
    property string tip: ""
    default property alias iconSlot: slot.data
    implicitWidth: slot.width
    implicitHeight: slot.height
    Item {
        id: slot
        anchors.centerIn: parent
        width: Math.round(Kirigami.Units.iconSizes.smallMedium * 1.15)
        height: width
    }
    Accessible.role: Accessible.StaticText
    Accessible.name: tip
    HoverHandler { id: hover }
    QQC2.ToolTip.visible: hover.hovered && tip !== ""
    QQC2.ToolTip.delay: 300
    QQC2.ToolTip.text: tip
}
