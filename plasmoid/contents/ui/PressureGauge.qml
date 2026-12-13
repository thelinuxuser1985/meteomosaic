import QtQuick
import org.kde.kirigami as Kirigami

// Барометр: полукруглая шкала со стрелкой. Диапазон 720–780 мм рт. ст. (нормальное ~760).
Canvas {
    id: g
    property real mmhg: 760
    property color fill: Kirigami.Theme.highlightColor
    property color line: Kirigami.Theme.textColor
    width: Kirigami.Units.iconSizes.smallMedium
    height: width
    antialiasing: true
    onMmhgChanged: requestPaint()
    onFillChanged: requestPaint()
    onLineChanged: requestPaint()
    onWidthChanged: requestPaint()
    onPaint: {
        var c = getContext("2d"), w = width
        c.reset()
        var cx = w * 0.5, cy = w * 0.68, r = w * 0.4
        c.lineCap = "round"
        c.lineWidth = Math.max(1, w * 0.09)
        c.globalAlpha = 0.5
        c.strokeStyle = line
        c.beginPath()
        c.arc(cx, cy, r, Math.PI, 2 * Math.PI, false)
        c.stroke()
        var f = Math.max(0, Math.min(1, (mmhg - 720) / 60))
        var a = Math.PI + f * Math.PI
        c.globalAlpha = 1
        c.strokeStyle = fill
        c.beginPath()
        c.moveTo(cx, cy)
        c.lineTo(cx + Math.cos(a) * r * 0.85, cy + Math.sin(a) * r * 0.85)
        c.stroke()
        c.fillStyle = fill
        c.beginPath()
        c.arc(cx, cy, w * 0.07, 0, 2 * Math.PI)
        c.fill()
    }
}
