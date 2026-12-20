// Сообщает, что скрипт изменил свои файлы в ~/.cache/moldova-weather: система сама присылает событие, опрашивать не нужно.
// Отдельным файлом через Loader: если этих модулей Qt в системе нет, виджет читает файлы раз в минуту.
import QtQuick
import QtCore
import Qt.labs.folderlistmodel

FolderListModel {
    id: files
    signal changed(string name)
    readonly property bool working: status === FolderListModel.Ready && count > 0
    property var seen: ({})

    folder: StandardPaths.writableLocation(StandardPaths.GenericCacheLocation) + "/moldova-weather"
    nameFilters: ["data.json", "alerts.json", "verify.json"]
    showDirs: false
    onStatusChanged: check()
    onDataChanged: check()
    onModelReset: check()
    onRowsInserted: check()

    function check() {
        if (status !== FolderListModel.Ready) return
        for (var i = 0; i < count; i++) {
            var name = get(i, "fileName"), mark = +get(i, "fileModified") + "/" + get(i, "fileSize")
            if (seen[name] === mark) continue
            seen[name] = mark
            changed(name)
        }
    }
}
