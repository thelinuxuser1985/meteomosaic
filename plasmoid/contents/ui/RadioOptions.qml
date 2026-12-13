// Варианты настройки точками, чтобы все были видны сразу: в одну строку, если помещаются по ширине,
// иначе в два ряда, а длинные подписи — столбиком.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

GridLayout {
    id: group
    property var items: []          // [{ value, text }]
    property string value
    signal picked(string v)
    property real maxWidth: Kirigami.Units.gridUnit * 24

    columnSpacing: Kirigami.Units.largeSpacing * 2
    rowSpacing: 0
    columns: 1
    // при нескольких рядах подпись настройки — напротив первого, а не посередине
    Kirigami.FormData.labelAlignment: columns < items.length ? Qt.AlignTop : Qt.AlignVCenter

    function fit() {
        var n = 0, sum = 0, widest = 0
        for (var i = 0; i < repeater.count; i++) {
            var b = repeater.itemAt(i)
            if (!b) return
            n++
            sum += b.implicitWidth
            widest = Math.max(widest, b.implicitWidth)
        }
        if (n === 0) return
        var half = Math.ceil(n / 2)
        columns = sum + columnSpacing * (n - 1) <= maxWidth ? n
                : n > 2 && widest * half + columnSpacing * (half - 1) <= maxWidth ? half : 1
    }

    Repeater {
        id: repeater
        model: group.items
        delegate: QQC2.RadioButton {
            id: button
            required property var modelData
            text: modelData.text
            onClicked: group.picked(modelData.value)
            onImplicitWidthChanged: Qt.callLater(group.fit)
            Component.onCompleted: Qt.callLater(group.fit)
            // Binding, а не checked: … — щелчок по соседней точке не должен рвать связь со значением
            Binding {
                target: button
                property: "checked"
                value: group.value === button.modelData.value
            }
        }
    }
}
