import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents

// Text, source and link of an alert, unfolded below the element that was clicked.
// The full space, and so the window size, is taken at once and released at the end: the window is resized only once while
// the content inside unfolds smoothly.
Item {
    id: box
    property bool open: false
    property string body: ""
    property string source: ""
    property string url: ""  // only https links are shown
    property string linkLabel: ""
    property int duration: 0
    property real openFrac: open ? 1 : 0
    Behavior on openFrac {
        NumberAnimation { duration: box.duration; easing.type: Easing.InOutSine }
    }
    readonly property real full: open || openFrac > 0 ? 1 : 0
    Layout.preferredHeight: details.implicitHeight * full
    Layout.topMargin: parent ? -parent.spacing * (1 - full) : 0
    visible: full > 0
    Item {
        width: parent.width
        height: details.implicitHeight * box.openFrac
        clip: true
        opacity: box.openFrac
        ColumnLayout {
            id: details
            width: parent.width
            spacing: Kirigami.Units.smallSpacing
            WText {
                textFormat: Text.PlainText
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                opacity: 0.8
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                text: box.body
                visible: text !== ""
            }
            RowLayout {
                Layout.fillWidth: true
                WText {
                    textFormat: Text.PlainText
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    opacity: 0.6
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    text: box.source
                }
                PlasmaComponents.ToolButton {
                    readonly property string safeUrl: /^https:\/\/[^\s"<>]+$/.test(box.url) ? box.url : ""
                    visible: safeUrl !== ""
                    icon.name: "document-open-remote"
                    text: box.linkLabel
                    font.pointSize: Kirigami.Theme.smallFont.pointSize
                    onClicked: Qt.openUrlExternally(safeUrl)
                }
            }
        }
    }
}
