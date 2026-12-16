#!/bin/sh
# Установка виджета Truecast в профиль пользователя (sudo не нужен).
# Requires: Plasma 6, python3, python-beautifulsoup4 (python-lxml optional), systemd (user).
set -e
D="$(cd "$(dirname "$0")" && pwd)"
if ! python3 -c "import bs4" 2>/dev/null; then
  echo "Missing dependency: python-beautifulsoup4 (Arch: pacman -S python-beautifulsoup4 python-lxml;"
  echo "Debian/Ubuntu: apt install python3-bs4 python3-lxml; Fedora: dnf install python3-beautifulsoup4 python3-lxml)" >&2
  exit 1
fi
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
install -Dm755 "$D/src/truecast.py" "$HOME/.local/bin/truecast"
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
