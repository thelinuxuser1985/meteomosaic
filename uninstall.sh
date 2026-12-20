#!/bin/sh
# Удаление виджета Truecast (настройки и кэш не трогает).
[ -L "$HOME/.local/bin/truecast" ] && rm -f "$HOME/.local/bin/truecast"
kpackagetool6 -t Plasma/Applet -r org.iura.truecast
echo "Removed. Settings: ~/.config/truecast, cache: ~/.cache/truecast, accuracy history and your translations: ~/.local/share/truecast (delete by hand if not needed)."
