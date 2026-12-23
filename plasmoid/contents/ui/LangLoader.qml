// The user's translations (~/.local/share/meteomosaic/lang), read and validated by the script because QML cannot read
// JSON files itself.
import QtQuick
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S

P5Support.DataSource {
    readonly property Script script: Script {}
    property bool noPython: false  // python3 not found: the widget cannot work
    property int rev: 0  // increases after loading so that bindings are re-evaluated
    property bool ready: false  // an answer was received, even if there are no translations
    engine: "executable"
    onNewData: (source, data) => {
        disconnectSource(source)
        noPython = data["exit code"] === 127
        try { S.addLangs(JSON.parse(data["stdout"])) } catch (e) { /* the script did not start: only the bundled languages are available */ }
        rev++
        ready = true
    }
    Component.onCompleted: connectSource("timeout 20 " + script.cmd + " --user-langs #" + Date.now())
}
