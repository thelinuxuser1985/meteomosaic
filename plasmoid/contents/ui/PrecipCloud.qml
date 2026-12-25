import QtQuick
import org.kde.kirigami as Kirigami

// A cloud in the style of HumidityDrop: with drops during precipitation, empty otherwise.
Canvas {
    id: cloud
    property bool wet: false
    property int drops: 3  // 1-3, by intensity
    property color fill: Kirigami.Theme.highlightColor
    property color line: Kirigami.Theme.textColor
    width: Kirigami.Units.iconSizes.smallMedium
    height: width
    antialiasing: true
    onWetChanged: requestPaint()
    onDropsChanged: requestPaint()
    onFillChanged: requestPaint()
    onLineChanged: requestPaint()
    onWidthChanged: requestPaint()
    onPaint: {
        var c = getContext("2d"), w = width, y = wet ? 0 : w * 0.12
        c.reset()
        c.beginPath()
        c.moveTo(w * 0.25, w * 0.66 + y)
        c.arc(w * 0.25, w * 0.48 + y, w * 0.18, Math.PI * 0.5, Math.PI * 1.42, false)
        c.arc(w * 0.47, w * 0.32 + y, w * 0.24, Math.PI * 1.05, Math.PI * 1.85, false)
        c.arc(w * 0.75, w * 0.46 + y, w * 0.2, Math.PI * 1.5, Math.PI * 0.5, false)
        c.closePath()
        c.lineJoin = "round"
        c.lineCap = "round"
        c.globalAlpha = wet ? 0.85 : 0.35
        c.fillStyle = fill
        c.fill()
        c.lineWidth = Math.max(1, w * 0.07)
        c.globalAlpha = 0.55
        c.strokeStyle = line
        c.stroke()
        if (!wet) return
        c.globalAlpha = 1
        c.strokeStyle = fill
        c.lineWidth = Math.max(1.5, w * 0.09)
        for (var i = 0; i < drops; i++) {
            var x = 0.52 + (i - (drops - 1) / 2) * 0.22
            c.beginPath()
            c.moveTo(w * x, w * 0.79)
            c.lineTo(w * (x - 0.05), w * 0.94)
            c.stroke()
        }
    }
}
