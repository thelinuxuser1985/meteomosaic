import QtQuick
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

// Text of the widget window in the system font or the one from the settings (windowFont).
PlasmaComponents.Label {
    readonly property bool customFont: Plasmoid.configuration.windowFont !== ""
    textFormat: Text.PlainText  // texts from the site are not interpreted as HTML
    font.family: customFont ? Plasmoid.configuration.windowFont : Kirigami.Theme.defaultFont.family
}
