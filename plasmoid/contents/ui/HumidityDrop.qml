import QtQuick
import org.kde.kirigami as Kirigami

// A drop filled from the bottom in proportion to the humidity (0-100 %).
Canvas {
    id: drop
    property real percent: 0
    property color fill: Kirigami.Theme.highlightColor
    property color line: Kirigami.Theme.textColor
    width: Kirigami.Units.iconSizes.smallMedium
    height: width
    antialiasing: true
    onPercentChanged: requestPaint()
    onFillChanged: requestPaint()
    onLineChanged: requestPaint()
    onWidthChanged: requestPaint()
    onPaint: {
        var c = getContext("2d"), w = width
        c.reset()
        function path() {
            c.beginPath()
            c.moveTo(w * 0.5, w * 0.05)
            c.bezierCurveTo(w * 0.5, w * 0.05, w * 0.86, w * 0.45, w * 0.86, w * 0.64)
            c.arc(w * 0.5, w * 0.64, w * 0.36, 0, Math.PI, false)
            c.bezierCurveTo(w * 0.14, w * 0.45, w * 0.5, w * 0.05, w * 0.5, w * 0.05)
            c.closePath()
        }
        var f = Math.max(0, Math.min(100, percent)) / 100
        c.save()
        path()
        c.clip()
        c.globalAlpha = 0.85
        c.fillStyle = fill
        c.fillRect(0, w * (1 - f * 0.95), w, w)  // "water" level
        c.restore()
        path()
        c.lineJoin = "round"
        c.lineWidth = Math.max(1, w * 0.07)
        c.globalAlpha = 0.55
        c.strokeStyle = line
        c.stroke()
    }
}
