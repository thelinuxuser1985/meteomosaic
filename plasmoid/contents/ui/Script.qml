// Команда запуска скрипта: он лежит в этом же пакете (contents/code), отдельно ничего ставить не нужно.
import QtQuick

QtObject {
    readonly property string path: decodeURIComponent(String(Qt.resolvedUrl("../code/run.py")).replace(/^file:\/\//, ""))
    readonly property string cmd: "python3 -I '" + path.replace(/'/g, "'\\''") + "'"
}
