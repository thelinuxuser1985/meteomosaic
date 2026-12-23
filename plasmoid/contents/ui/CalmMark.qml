import QtQuick
import org.kde.kirigami as Kirigami

// Calm wind: a ring with a dot, as on weather maps. Same colour and size as WindArrow.
Item {
    property color fill: Kirigami.Theme.highlightColor
    width: Kirigami.Units.iconSizes.small
    height: width
    Rectangle {
        anchors.centerIn: parent
        width: Math.round(parent.width * 0.75)
        height: width
        radius: width / 2
        color: "transparent"
        border.color: parent.fill
        border.width: Math.max(1, Math.round(width * 0.12))
    }
    Rectangle {
        anchors.centerIn: parent
        width: Math.max(2, Math.round(parent.width * 0.25))
        height: width
        radius: width / 2
        color: parent.fill
    }
}
