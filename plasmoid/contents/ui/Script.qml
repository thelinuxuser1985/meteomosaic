// Command that starts the bundled script (contents/code).
import QtQuick
import QtCore

QtObject {
    readonly property string path: decodeURIComponent(String(Qt.resolvedUrl("../code/run.py")).replace(/^file:\/\//, ""))
    // false for a copy from a system package: the package manager updates it
    readonly property bool inHome: path.indexOf(decodeURIComponent(String(StandardPaths.writableLocation(
        StandardPaths.GenericDataLocation)).replace(/^file:\/\//, "")) + "/plasma/plasmoids/") === 0
    readonly property string cmd: "python3 -I '" + path.replace(/'/g, "'\\''") + "'"
}
