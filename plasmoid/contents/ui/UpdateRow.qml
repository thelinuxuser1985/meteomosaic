// A new version of the widget: "available" with an update button, then "installed" with a button that restarts the
// panel. Used in the widget window and on the settings page. Nothing is downloaded until the button is pressed.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S

RowLayout {
    id: row

    property var info: null  // contents of version.json
    property string current  // running version
    property var tr: k => k
    property bool offer: true  // false: updates are switched off, only the restart is still offered

    property bool stretch: true  // false: the button stands next to the text (settings page)

    property bool busy: false
    property string error: ""
    property string done: ""  // version installed by this row
    readonly property string onDisk: {
        var v = done !== "" ? done : info && info.installed ? info.installed : ""
        return S.newerVersion(v, current) ? v : ""
    }
    readonly property string available: offer && info && info.latest
        && S.newerVersion(info.latest, onDisk !== "" ? onDisk : current) ? info.latest : ""
    readonly property bool canInstall: !!(info && info.sha256)  // without a checksum only the store page is offered

    visible: busy || available !== "" || onDisk !== ""
    spacing: Kirigami.Units.smallSpacing

    Script { id: runScript }
    P5Support.DataSource {
        id: installer
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            row.busy = false
            var res = null
            try { res = JSON.parse(data["stdout"]) } catch (e) { }
            if (res && res.ok === true) row.done = res.installed
            else row.error = res && res.error ? res.error : (data["stderr"] || "?").trim().slice(-300)
        }
    }
    P5Support.DataSource {
        id: restarter
        engine: "executable"
        onNewData: (source, data) => disconnectSource(source)
    }
    function install() {
        if (busy) return
        busy = true
        error = ""
        installer.connectSource("timeout 300 " + runScript.cmd + " --install-version #" + Date.now())
    }
    // The command must outlive plasmashell, which is its parent: systemd does the restart, or a detached process.
    function restart() {
        restarter.connectSource("if systemctl --user -q is-active plasma-plasmashell.service 2>/dev/null; "
            + "then systemctl --user --no-block restart plasma-plasmashell.service; "
            + "else setsid -f plasmashell --replace >/dev/null 2>&1; fi #" + Date.now())
    }

    QQC2.Label {
        Layout.fillWidth: row.stretch
        elide: Text.ElideRight
        textFormat: Text.PlainText
        text: row.busy ? row.tr("ver_busy")
            : row.error !== "" ? row.tr("ver_fail")
            : row.available !== "" ? row.tr("ver_new").replace("{v}", row.available)
            : row.tr("ver_done").replace("{v}", row.onDisk)
        HoverHandler { id: textHover }
        QQC2.ToolTip.visible: textHover.hovered && row.error !== ""
        QQC2.ToolTip.text: row.error
    }
    QQC2.BusyIndicator {
        visible: row.busy
        running: visible
        Layout.preferredWidth: Kirigami.Units.iconSizes.smallMedium
        Layout.preferredHeight: Layout.preferredWidth
    }
    QQC2.Button {
        visible: !row.busy && row.available !== "" && row.canInstall
        text: row.tr("ver_get")
        icon.name: "download"
        onClicked: row.install()
    }
    QQC2.Button {  // also the way out after a failed installation
        visible: !row.busy && row.available !== "" && (!row.canInstall || row.error !== "")
        text: { var t = row.tr("ver_open"); return t.charAt(0).toUpperCase() + t.slice(1) }
        icon.name: "internet-services"
        onClicked: Qt.openUrlExternally(S.STORE_URL)
    }
    QQC2.Button {
        visible: !row.busy && row.available === "" && row.onDisk !== ""
        text: row.tr("ver_restart")
        icon.name: "view-refresh"
        onClicked: row.restart()
    }
}
