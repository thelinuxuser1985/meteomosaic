import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.plasma.components as PlasmaComponents
import org.kde.kirigami as Kirigami

// Подробность текущей погоды (ветер, влажность, давление, осадки): значок и короткое значение; полностью — в подсказке при наведении.
RowLayout {
    id: tile
    property string tip: ""
    property string value: ""
    default property alias iconSlot: slot.data
    spacing: Kirigami.Units.smallSpacing * 1.5
    Item {
        id: slot
        Layout.preferredWidth: Math.round(Kirigami.Units.iconSizes.small * 1.15)
        Layout.preferredHeight: Layout.preferredWidth
    }
    PlasmaComponents.Label {
        Layout.fillWidth: true
        Layout.maximumWidth: Kirigami.Units.gridUnit * 5.5  // длинные единицы («баллов по Бофорту») обрезаются, полностью — в подсказке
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
