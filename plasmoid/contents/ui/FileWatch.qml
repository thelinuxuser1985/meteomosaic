// Signals changes of the script's files in ~/.cache/meteomosaic, so no polling is needed.
// Loaded through a Loader: without these Qt modules the widget reads the files once a minute.
import QtQuick
import QtCore
import Qt.labs.folderlistmodel

FolderListModel {
    id: files
    signal changed(string name)
    readonly property bool working: status === FolderListModel.Ready && count > 0
    property var seen: ({})

    folder: StandardPaths.writableLocation(StandardPaths.GenericCacheLocation) + "/meteomosaic"
    nameFilters: ["data.json", "alerts.json", "verify.json", "version.json"]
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
