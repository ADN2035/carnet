#!/bin/zsh
# Ouvre Carnet dans le navigateur (double-clic dans le Finder).
# Si le serveur ne tourne pas, le relance d'abord (agent installé par installer-mac.sh,
# sinon un serveur simple en arrière-plan).
PROJET="${0:A:h:h}"
URL="http://localhost:${CARNET_PORT:-8765}/"
AGENT="$HOME/Library/LaunchAgents/io.github.carnet.serveur.plist"
if ! curl -s -o /dev/null --max-time 2 "$URL"; then
  if [ -f "$AGENT" ]; then
    launchctl bootstrap gui/$(id -u) "$AGENT" 2>/dev/null || launchctl kickstart -k gui/$(id -u)/io.github.carnet.serveur
  else
    nohup python3 -B "$PROJET/serveur.py" >/dev/null 2>&1 &
  fi
  for i in {1..20}; do curl -s -o /dev/null --max-time 1 "$URL" && break; sleep 0.5; done
fi
# Safari : la dictée y passe par la reconnaissance vocale d'Apple.
open -a Safari "$URL" 2>/dev/null || open "$URL"
osascript -e 'tell application "Terminal" to close (every window whose name contains "Carnet.command")' >/dev/null 2>&1 &
exit 0
