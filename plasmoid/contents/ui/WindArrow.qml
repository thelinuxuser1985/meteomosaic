import QtQuick
import org.kde.kirigami as Kirigami

// Стрелка направления ветра: остроконечный треугольник с выемкой в основании (как значок навигации).
// Указывает, КУДА дует ветер: метеорологическое направление — «откуда», поэтому поворот +180°.
Canvas {
    id: arrow
    property real deg: 0                                   // направление «откуда», градусы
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
        c.moveTo(w * 0.5, w * 0.04)        // остриё
        c.lineTo(w * 0.92, w * 0.94)       // правый угол
        c.lineTo(w * 0.5, w * 0.7)         // выемка
        c.lineTo(w * 0.08, w * 0.94)       // левый угол
        c.closePath()
        c.fillStyle = fill
        c.fill()
        c.lineJoin = "round"
        c.lineWidth = Math.max(1, w * 0.08)
        c.strokeStyle = fill
        c.stroke()
    }
}
