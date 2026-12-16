import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

// Линейные значки подсказки на завтра (ok, doubt, umbrella) и таблицы «Прогноз и факт» (yes, no, na).
Item {
    id: mark
    property string kind: "ok"
    property color color: Kirigami.Theme.textColor
    readonly property var paths: ({
        ok: "M 2.5 12 a 9.5 9.5 0 1 1 19 0 a 9.5 9.5 0 1 1 -19 0 M 7.8 12.3 l 2.8 2.8 l 5.6 -6",
        doubt: "M 2.5 12 a 9.5 9.5 0 1 1 19 0 a 9.5 9.5 0 1 1 -19 0 M 9.3 9.4 a 2.8 2.8 0 1 1 4 2.5 c -0.9 0.5 -1.3 1 -1.3 2 M 12 17 v 0.1",
        umbrella: "M 12 3 v 1.5 M 3 13 a 9 9 0 0 1 18 0 z M 12 13 v 5.5 a 2 2 0 0 0 4 0",
        yes: "M 5 13 l 4.5 4.5 L 19 7",
        no: "M 6 6 l 12 12 M 18 6 L 6 18",
        na: "M 7 12 h 10"
    })
    implicitWidth: Kirigami.Units.iconSizes.small
    implicitHeight: implicitWidth
    Shape {
        width: 24
        height: 24
        anchors.centerIn: parent
        scale: Math.min(mark.width, mark.height) / 24
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: mark.color
            strokeWidth: ["yes", "no", "na"].indexOf(mark.kind) >= 0 ? 2.6 : 1.8
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            joinStyle: ShapePath.RoundJoin
            PathSvg { path: mark.paths[mark.kind] || "" }
        }
    }
}
