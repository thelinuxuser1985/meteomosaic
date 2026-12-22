import QtQuick
import QtQuick.Effects
import org.kde.kirigami as Kirigami

// Значок погоды. «Пасмурно» и «гроза» в Breeze тёмно-серые и на тёмном фоне теряются — там они чуть светлее.
Kirigami.Icon {
    id: icon
    readonly property bool dim: Kirigami.Theme.backgroundColor.hslLightness < 0.4 && /^weather-(overcast|many-clouds|storm)/.test(String(source))
    layer.enabled: dim
    layer.effect: MultiEffect { brightness: 0.25 }
}
