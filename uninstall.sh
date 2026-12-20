#!/bin/sh
# Удаление виджета Moldova Weather (настройки и кэш не трогает).
[ -L "$HOME/.local/bin/moldova-weather" ] && rm -f "$HOME/.local/bin/moldova-weather"
kpackagetool6 -t Plasma/Applet -r org.iura.truecast
echo "Removed. Settings: ~/.config/moldova-weather, cache: ~/.cache/moldova-weather, accuracy history and your translations: ~/.local/share/moldova-weather (delete by hand if not needed)."
