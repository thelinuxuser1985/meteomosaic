import QtQuick
import QtQuick.Effects
import org.kde.kirigami as Kirigami

// Weather icon. The dark grey "overcast" and "storm" icons of Breeze are lightened on dark backgrounds.
Kirigami.Icon {
    id: icon
    readonly property bool dim: Kirigami.Theme.backgroundColor.hslLightness < 0.4 && /^weather-(overcast|many-clouds|storm)/.test(String(source))
    layer.enabled: dim
    layer.effect: MultiEffect { brightness: 0.25 }
}
