#!/bin/sh
# Установка виджета Truecast в профиль пользователя (sudo не нужен).
# Requires: Plasma 6, python3 (standard library only), systemd (user).
set -e
D="$(cd "$(dirname "$0")" && pwd)"
# Всё необходимое проверяем до установки, чтобы не остановиться на полпути.
missing=""
for c in python3 systemctl kpackagetool6; do
  command -v "$c" >/dev/null 2>&1 || missing="$missing $c"
done
if [ -n "$missing" ]; then
  echo "Missing required commands:$missing (need Plasma 6 and systemd)." >&2
  exit 1
fi
if ! systemctl --user show-environment >/dev/null 2>&1; then
  echo "The systemd user session is not available (are you logged in graphically?)." >&2
  exit 1
fi
LIB="$HOME/.local/lib/truecast"
install -Dm755 "$D/src/bin/truecast" "$HOME/.local/bin/truecast"
mkdir -p "$LIB"
rm -f "$LIB"/*.py "$LIB"/__pycache__/*.pyc  # модули прежней версии
install -m644 "$D"/src/lib/truecast/*.py "$LIB/"
install -Dm644 "$D/systemd/truecast.service" "$HOME/.config/systemd/user/truecast.service"
install -Dm644 "$D/systemd/truecast.timer" "$HOME/.config/systemd/user/truecast.timer"
# Виджет — до первого запуска скрипта: в его папке лежат файлы переводов.
if kpackagetool6 -t Plasma/Applet -s org.iura.truecast >/dev/null 2>&1; then
  kpackagetool6 -t Plasma/Applet -u "$D/plasmoid"
else
  kpackagetool6 -t Plasma/Applet -i "$D/plasmoid"
fi
systemctl --user daemon-reload
systemctl --user enable --now truecast.timer
systemctl --user start truecast.service || echo "First update failed (no network?); the timer will retry."
echo "Done. Add the widget: right-click the panel or desktop -> Add Widgets -> \"Truecast\"."
