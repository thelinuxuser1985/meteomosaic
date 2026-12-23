// Command that starts the bundled script (contents/code).
import QtQuick

QtObject {
    readonly property string path: decodeURIComponent(String(Qt.resolvedUrl("../code/run.py")).replace(/^file:\/\//, ""))
    readonly property string cmd: "python3 -I '" + path.replace(/'/g, "'\\''") + "'"
}
