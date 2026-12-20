// Переводы из папки пользователя (~/.local/share/moldova-weather/lang): их читает и проверяет скрипт, сам QML файлы JSON не читает.
import QtQuick
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S

P5Support.DataSource {
    readonly property Script script: Script {}
    property bool noPython: false  // команда python3 не найдена: виджет работать не сможет
    property int rev: 0        // растёт после загрузки: подписи пересчитываются
    property bool ready: false // ответ получен (даже если переводов нет)
    engine: "executable"
    onNewData: (source, data) => {
        disconnectSource(source)
        noPython = data["exit code"] === 127
        try { S.addLangs(JSON.parse(data["stdout"])) } catch (e) { /* скрипт не запустился: остаются встроенные языки */ }
        rev++
        ready = true
    }
    Component.onCompleted: connectSource("timeout 20 " + script.cmd + " --user-langs #" + Date.now())
}
