#!/bin/sh
# Removes the MeteoMosaic widget; settings and cache are kept.
[ -L "$HOME/.local/bin/meteomosaic" ] && rm -f "$HOME/.local/bin/meteomosaic"
kpackagetool6 -t Plasma/Applet -r io.github.thelinuxuser1985.meteomosaic
echo "Removed. Settings: ~/.config/meteomosaic, cache: ~/.cache/meteomosaic, accuracy history and your translations: ~/.local/share/meteomosaic (delete by hand if not needed)."
