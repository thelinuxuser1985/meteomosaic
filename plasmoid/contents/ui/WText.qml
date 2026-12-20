import QtQuick
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami

// Надпись окна виджета. Шрифт — системный или выбранный в настройках (windowFont); размер и жирность задаёт место.
PlasmaComponents.Label {
    readonly property bool customFont: Plasmoid.configuration.windowFont !== ""
    textFormat: Text.PlainText  // тексты с сайта не интерпретируем как HTML
    font.family: customFont ? Plasmoid.configuration.windowFont : Kirigami.Theme.defaultFont.family
}
