#!/bin/sh
# Installs the MeteoMosaic widget from the project folder into the user profile (no sudo). Run again to update.
# Requires Plasma 6 and python3 (standard library only).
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
PKG="${XDG_DATA_HOME:-$HOME/.local/share}/plasma/plasmoids/io.github.thelinuxuser1985.meteomosaic"
if [ -d "$PKG" ]; then
  kpackagetool6 -t Plasma/Applet -u "$D/plasmoid"
else
  kpackagetool6 -t Plasma/Applet -i "$D/plasmoid"
fi

# Console command, e.g. meteomosaic --verify-report. The widget itself does not need it.
mkdir -p "$HOME/.local/bin"
ln -sf "$PKG/contents/code/run.py" "$HOME/.local/bin/meteomosaic"
echo "Done. Add the widget: right-click the panel or desktop -> Add Widgets -> \"MeteoMosaic\"."
echo "After an update restart Plasma: systemctl --user restart plasma-plasmashell"
