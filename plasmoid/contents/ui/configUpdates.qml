// Settings page: installed version and the check for a new one.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.kcmutils as KCM
import org.kde.plasma.plasma5support as P5Support
import "Strings.js" as S

KCM.SimpleKCM {
    id: page

    // right-to-left languages: mirror the page according to the widget's language
    LayoutMirroring.enabled: S.isRtl(lang)
    LayoutMirroring.childrenInherit: true

    property string cfg_language
    property string cfg_languageDefault
    property bool cfg_checkUpdates
    property bool cfg_checkUpdatesDefault

    LangLoader { id: userLangs }
    readonly property string lang: {
        userLangs.rev
        return S.effectiveLang(Plasmoid.configuration ? Plasmoid.configuration.language : cfg_language, Qt.locale().name)
    }
    function tr(k) { userLangs.rev; return S.tr(lang, k) }

    readonly property string version: Plasmoid.metaData.version
    property bool checking: false
    property var result: null  // answer of --check-version
    readonly property bool isNew: result !== null && result.ok === true && S.newerVersion(result.latest, version)

    Script { id: runScript }
    P5Support.DataSource {
        id: checker
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source)
            page.checking = false
            try { page.result = JSON.parse(data["stdout"]) } catch (e) { page.result = { ok: false } }
        }
    }
    function check() {
        checking = true
        result = null
        checker.connectSource("timeout 60 " + runScript.cmd + " --check-version now #" + Date.now())
    }

    Kirigami.FormLayout {
        QQC2.Label {
            Kirigami.FormData.label: page.tr("c_ver")
            textFormat: Text.PlainText
            text: page.version
        }
        RowLayout {
            QQC2.Button {
                text: page.tr("c_ver_check")
                icon.name: "view-refresh"
                enabled: !page.checking
                onClicked: page.check()
            }
            QQC2.Label {
                visible: text !== ""
                textFormat: Text.PlainText
                text: page.checking ? page.tr("c_checking")
                    : page.result === null ? ""
                    : page.result.ok !== true ? page.tr("c_ver_fail")
                    : page.isNew ? page.tr("ver_new").replace("{v}", page.result.latest) : page.tr("c_ver_ok")
            }
        }
        QQC2.Button {
            visible: page.isNew
            text: { var t = page.tr("ver_open"); return t.charAt(0).toUpperCase() + t.slice(1) }
            icon.name: "internet-services"
            onClicked: Qt.openUrlExternally(S.STORE_URL)
        }
        QQC2.CheckBox {
            text: page.tr("c_ver_week")
            checked: page.cfg_checkUpdates
            onToggled: page.cfg_checkUpdates = checked
        }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 24
            wrapMode: Text.WordWrap
            textFormat: Text.PlainText
            opacity: 0.7
            font.pointSize: Kirigami.Theme.smallFont.pointSize
            text: page.tr("c_ver_hint")
        }
    }
}
