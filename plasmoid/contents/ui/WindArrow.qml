import QtQuick
import org.kde.kirigami as Kirigami

// Wind direction arrow. It points to where the wind blows TO, while meteorological directions mean "from", hence +180°.
Canvas {
    id: arrow
    property real deg: 0  // direction "from", degrees
    property color fill: Kirigami.Theme.highlightColor
    width: Kirigami.Units.iconSizes.small
    height: width
    rotation: (deg + 180) % 360
    antialiasing: true
    onFillChanged: requestPaint()
    onWidthChanged: requestPaint()
    onPaint: {
        var c = getContext("2d"), w = width
        c.reset()
        c.beginPath()
        c.moveTo(w * 0.5, w * 0.04)  // tip
        c.lineTo(w * 0.92, w * 0.94)  // right corner
        c.lineTo(w * 0.5, w * 0.7)  // notch
        c.lineTo(w * 0.08, w * 0.94)  // left corner
        c.closePath()
        c.fillStyle = fill
        c.fill()
        c.lineJoin = "round"
        c.lineWidth = Math.max(1, w * 0.08)
        c.strokeStyle = fill
        c.stroke()
    }
}
