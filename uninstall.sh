#!/bin/sh
# Удаление виджета Truecast (настройки и кэш не трогает).
systemctl --user disable --now truecast.timer 2>/dev/null || true
rm -f "$HOME/.config/systemd/user/truecast.service" "$HOME/.config/systemd/user/truecast.timer" "$HOME/.local/bin/truecast"
LIB="$HOME/.local/lib/truecast"
rm -f "$LIB"/*.py "$LIB"/__pycache__/*.pyc
rmdir "$LIB/__pycache__" "$LIB" 2>/dev/null || true
systemctl --user daemon-reload
kpackagetool6 -t Plasma/Applet -r org.iura.truecast
echo "Removed. Settings: ~/.config/truecast, cache: ~/.cache/truecast, accuracy history and your translations: ~/.local/share/truecast (delete by hand if not needed)."
