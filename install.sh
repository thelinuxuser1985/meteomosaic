#!/bin/sh
# Установка виджета Moldova Weather из папки проекта в профиль пользователя (sudo не нужен).
# Нужны: Plasma 6 и python3 (только стандартная библиотека). Повторный запуск — обновление.
set -e
D="$(cd "$(dirname "$0")" && pwd)"
missing=""
for c in python3 kpackagetool6; do
  command -v "$c" >/dev/null 2>&1 || missing="$missing $c"
done
if [ -n "$missing" ]; then
  echo "Missing required commands:$missing (need Plasma 6 and Python 3)." >&2
  exit 1
fi
PKG="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids/org.iura.truecast"
if [ -d "$PKG" ]; then
  kpackagetool6 -t Plasma/Applet -u "$D/plasmoid"
else
  kpackagetool6 -t Plasma/Applet -i "$D/plasmoid"
fi

# Прежние версии ставили скрипт и таймер systemd отдельно; теперь всё внутри виджета.
UNITS="$HOME/.config/systemd/user"
if [ -e "$UNITS/truecast.timer" ]; then
  systemctl --user disable --now truecast.timer || true
  rm -f "$UNITS/truecast.timer" "$UNITS/truecast.service"
  systemctl --user daemon-reload || true
fi
LIB="$HOME/.local/lib/truecast"
if [ -d "$LIB" ]; then
  rm -f "$LIB"/*.py "$LIB"/__pycache__/*.pyc
  rmdir "$LIB/__pycache__" "$LIB" 2>/dev/null || true
fi

# До 2026-12-20 виджет назывался Truecast: настройки, кэш и история точности переезжают в папки с новым именем.
for base in "${XDG_CONFIG_HOME:-$HOME/.config}" "${XDG_CACHE_HOME:-$HOME/.cache}" "${XDG_DATA_HOME:-$HOME/.local/share}"; do
  if [ -d "$base/truecast" ] && [ ! -e "$base/moldova-weather" ]; then
    mv -n "$base/truecast" "$base/moldova-weather"
  fi
done
[ -L "$HOME/.local/bin/truecast" ] && rm -f "$HOME/.local/bin/truecast"

# Команда moldova-weather для консоли (например, moldova-weather --verify-report); виджету она не нужна.
mkdir -p "$HOME/.local/bin"
ln -sf "$PKG/contents/code/run.py" "$HOME/.local/bin/moldova-weather"
echo "Done. Add the widget: right-click the panel or desktop -> Add Widgets -> \"Moldova Weather\"."
echo "After an update restart Plasma: systemctl --user restart plasma-plasmashell"
