#!/bin/bash
# Usage: snap_window.sh <font or "" for the system font> <file.png> [python code that edits d (data.json) and v
# (verify.json)]
# Renders the widget window in a separate plasmashell on a virtual KWin; the real panel and settings are not touched.
# Exit code 124 means it ran until the timeout, which is the expected result.
D="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$(realpath -m "$2")"; N=$(mktemp -d); trap 'rm -rf "$N"' EXIT
P=$N/data/plasma/plasmoids/io.github.thelinuxuser1985.meteomosaic
mkdir -p $N/config $N/cache/meteomosaic $N/state
cat > $N/session.sh <<R
#!/bin/bash
dbus-update-activation-environment --all 2>/dev/null
/usr/lib/kactivitymanagerd > $N/kam.log 2>&1 &
KAM=\$!
sleep 4
PLASMA_PRELOAD_POLICY=aggressive QT_FORCE_STDERR_LOGGING=1 timeout 30 plasmashell --no-respawn > $N/shell.log 2>&1
echo \$? > $N/rc
kill \$KAM
R
chmod +x $N/session.sh
mkdir -p $P; cp -r "$D"/plasmoid/. $P/; find $P -name __pycache__ -prune -exec rm -r {} +; cp ~/.cache/meteomosaic/*.json $N/cache/meteomosaic/
cp ~/.config/kdeglobals $N/config/
mkdir -p $N/config/meteomosaic; cp ~/.config/meteomosaic/config.json $N/config/meteomosaic/
python3 - "$OUT" "${3:-pass}" <<X
import sys,json
p='$P/contents/ui/main.qml'; s=open(p).read()
a='        Component.onCompleted: clampTimer.restart()\n'; assert s.count(a)==1
s=s.replace(a,a+'''        Timer { interval: 5000; running: true; onTriggered: { root.expanded = true; root.showForecast = true } }
        Timer { interval: 12000; running: true; onTriggered: { console.log("SNAP", fullRep.width, fullRep.height); fullRep.grabToImage(function(r) { r.saveToFile("%s") }) } }
'''%sys.argv[1]); open(p,'w').write(s)
p='$N/cache/meteomosaic/data.json'; d=json.load(open(p)); v=json.load(open('$N/cache/meteomosaic/verify.json'))
exec(sys.argv[2]); json.dump(d,open(p,'w')); json.dump(v,open('$N/cache/meteomosaic/verify.json','w'))
X
cat > $N/config/plasma-org.kde.plasma.desktop-appletsrc <<C
[Containments][1]
formfactor=2
location=4
lastScreen=0
plugin=org.kde.panel

[Containments][1][Applets][2]
plugin=io.github.thelinuxuser1985.meteomosaic

[Containments][1][Applets][2][Configuration][General]
cityUrl=https://rp5.ru/9855
language=ru
verifyModels=true
panelFontAuto=false
panelFontFamily=JetBrainsMono Nerd Font
panelFontSize=20
windowFont=$1

[Containments][1][General]
AppletOrder=2
C
XDG_DATA_HOME=$N/data XDG_CONFIG_HOME=$N/config XDG_CACHE_HOME=$N/cache XDG_STATE_HOME=$N/state XDG_CURRENT_DESKTOP=KDE KDE_SESSION_VERSION=6 KDE_FULL_SESSION=true env -u WAYLAND_DISPLAY -u DISPLAY timeout 60 dbus-run-session kwin_wayland --virtual --no-lockscreen --socket wayland-snap-$$ --exit-with-session $N/session.sh > $N/kwin.log 2>&1
echo "$2 exit code $(cat $N/rc)"; grep -iE "meteomosaic|SNAP" $N/shell.log | grep -v '"expanded"' | head
