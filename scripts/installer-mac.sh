#!/bin/bash
# Installe Carnet sur un Mac : le serveur démarre tout seul à l'ouverture de session
# (agent launchd), et peut synchroniser notes/ avec son dépôt git privé chaque minute.
#
#   ./scripts/installer-mac.sh                 # serveur seulement
#   ./scripts/installer-mac.sh --synchro       # + chaque minute : boîte de dépôt, export Gemini,
#                                              #   et synchronisation git de notes/ (docs/telephone.md)
#   ./scripts/installer-mac.sh --desinstaller  # retire les agents (les notes ne bougent pas)
#
# Port : CARNET_PORT (8765 par défaut). Journaux : ~/Library/Logs/carnet-*.log
set -euo pipefail

PROJET="$(cd "$(dirname "$0")/.." && pwd)"
AGENTS="$HOME/Library/LaunchAgents"
LOGS="$HOME/Library/Logs"
SERVEUR=io.github.carnet.serveur
SYNCHRO=io.github.carnet.synchro
PORT="${CARNET_PORT:-8765}"
DOMAINE="gui/$(id -u)"

retirer() {
  for agent in "$SERVEUR" "$SYNCHRO"; do
    launchctl bootout "$DOMAINE/$agent" 2>/dev/null || true
    rm -f "$AGENTS/$agent.plist"
  done
}

if [ "${1:-}" = "--desinstaller" ]; then
  retirer
  echo "Agents retirés. Vos notes sont toujours dans $PROJET/notes."
  exit 0
fi

PYTHON="$(command -v python3 || true)"
if [ -z "$PYTHON" ]; then
  echo "python3 est introuvable. Installez-le (xcode-select --install, ou python.org), puis relancez." >&2
  exit 1
fi
"$PYTHON" -c 'import sys; sys.exit(sys.version_info < (3, 9))' || { echo "Python 3.9 ou plus récent est nécessaire." >&2; exit 1; }

xml() { sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g' <<<"$1"; }

mkdir -p "$AGENTS" "$LOGS" "$PROJET/notes"
retirer

cat > "$AGENTS/$SERVEUR.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$SERVEUR</string>
  <key>ProgramArguments</key>
  <array>
    <string>$(xml "$PYTHON")</string>
    <string>-B</string>
    <string>$(xml "$PROJET/serveur.py")</string>
    <string>--port</string>
    <string>$PORT</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$(xml "$LOGS/carnet.log")</string>
  <key>StandardErrorPath</key><string>$(xml "$LOGS/carnet.log")</string>
</dict>
</plist>
PLIST
launchctl bootstrap "$DOMAINE" "$AGENTS/$SERVEUR.plist"
echo "Serveur installé : http://localhost:$PORT (il démarrera aussi à chaque ouverture de session)."

if [ "${1:-}" = "--synchro" ]; then
  if ! git -C "$PROJET/notes" remote get-url origin >/dev/null 2>&1; then
    echo "notes/ n'a pas de dépôt git « origin » : seules la boîte de dépôt et l'export pour Gemini"
    echo "tourneront chaque minute. Pour le téléphone, voir docs/telephone.md, étape 2."
  fi
  cat > "$AGENTS/$SYNCHRO.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$SYNCHRO</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$(xml "$PROJET/scripts/synchro.sh")</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PYTHON</key><string>$(xml "$PYTHON")</string>
    <key>PATH</key><string>/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin</string>
  </dict>
  <key>StartInterval</key><integer>60</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$(xml "$LOGS/carnet-synchro.log")</string>
  <key>StandardErrorPath</key><string>$(xml "$LOGS/carnet-synchro.log")</string>
</dict>
</plist>
PLIST
  launchctl bootstrap "$DOMAINE" "$AGENTS/$SYNCHRO.plist"
  echo "Tâche de chaque minute installée (journal : ~/Library/Logs/carnet-synchro.log)."
fi
