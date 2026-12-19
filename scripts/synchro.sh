#!/bin/bash
# Synchronise notes/ avec son dépôt git privé (le « origin » de notes/).
# Lancé chaque minute par l'agent macOS installé par scripts/installer-mac.sh --synchro
# (ou par cron / systemd ailleurs).
#
# 1. Enregistre (commit) ce qui a changé sur le Mac : app, Claude, import…
# 2. Récupère ce qui a changé ailleurs (téléphone, app en ligne) et le fusionne.
# 3. Envoie le tout.
#
# Si une même note a changé des deux côtés, la version du Mac est gardée en place
# et l'autre est copiée dans notes/.conflits/<date>/ : rien n'est perdu.

set -u
PROJET="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="${PYTHON:-python3}"
cd "${CARNET_NOTES:-$PROJET/notes}" || exit 1
journal() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*"; }

# En fin de synchronisation (quelle que soit la sortie) : copie des notes pour Gemini
# dans Google Drive, seulement si les notes ont changé depuis la dernière copie.
# Une erreur ici ne touche jamais aux notes. Voir export_gemini.py.
# Désactivée si CARNET_EXPORT_GEMINI=non.
export_gemini() {
  [ "${CARNET_EXPORT_GEMINI:-oui}" = non ] && return 0
  local etat="$HOME/Library/Application Support/Carnet/export-gemini.etat"
  local version
  version="$(git rev-parse HEAD 2>/dev/null) $(ls -d "$HOME"/Library/CloudStorage/GoogleDrive-* 2>/dev/null | head -1)"
  [ -f "$etat" ] && [ "$(cat "$etat")" = "$version" ] && return 0
  if "$PYTHON" -B "$PROJET/export_gemini.py" --notes "$PWD" 2>>"$HOME/Library/Logs/carnet-export-gemini.log"; then
    mkdir -p "$(dirname "$etat")" && printf '%s' "$version" > "$etat"
  fi
}
trap export_gemini EXIT

# Un ancien verrou laissé par une synchronisation interrompue (plus de 10 min).
if [ -f .git/index.lock ] && [ -n "$(find .git/index.lock -mmin +10)" ]; then
  rm -f .git/index.lock
fi

# Boîte de dépôt : les fichiers posés dans « Mon disque/Carnet - à importer »
# deviennent des notes (voir importer_depot.py). Une erreur ici n'arrête pas la synchro.
"$PYTHON" -B "$PROJET/importer_depot.py" --notes "$PWD" 2>&1 || true

# Sans dépôt git, il n'y a rien à synchroniser (la boîte de dépôt et l'export ont tourné).
[ -d .git ] || exit 0

git add -A
if ! git diff --cached --quiet; then
  git commit -q -m "Modifié sur $(hostname -s)" && journal "Changements locaux enregistrés"
fi

git fetch -q origin main 2>/dev/null || exit 0   # Hors ligne : on réessaiera.

LOCAL=$(git rev-parse HEAD)
DISTANT=$(git rev-parse origin/main)
[ "$LOCAL" = "$DISTANT" ] && exit 0
BASE=$(git merge-base HEAD origin/main)

if [ "$LOCAL" = "$BASE" ]; then
  # Seulement des changements venus d'ailleurs.
  git merge -q --ff-only origin/main && journal "Changements reçus"
  exit 0
fi

if [ "$DISTANT" != "$BASE" ]; then
  # Changements des deux côtés : on met de côté la version distante des
  # fichiers touchés des deux côtés, puis on fusionne en gardant celle du Mac.
  STAMP=$(date '+%Y-%m-%d_%H%M%S')
  comm -12 <(git diff --name-only "$BASE" "$LOCAL" | sort) \
           <(git diff --name-only "$BASE" "$DISTANT" | sort) |
  while IFS= read -r f; do
    if git cat-file -e "$DISTANT:$f" 2>/dev/null; then
      mkdir -p ".conflits/$STAMP/$(dirname "$f")"
      git show "$DISTANT:$f" > ".conflits/$STAMP/$f"
      journal "Conflit sur $f : version distante copiée dans .conflits/$STAMP/"
    fi
  done
  if ! git merge -q -X ours --no-edit -m "Synchronisation" origin/main; then
    git diff --name-only --diff-filter=U | while IFS= read -r f; do
      if git cat-file -e ":2:$f" 2>/dev/null; then git checkout -q --ours -- "$f" && git add -- "$f"
      else git rm -q -- "$f"; fi
    done
    git commit -q --no-edit || { journal "Fusion impossible"; git merge --abort; exit 1; }
  fi
  git add -A
  git diff --cached --quiet || git commit -q -m "Copie des conflits"
  journal "Fusion faite"
fi

git push -q origin main 2>/dev/null && journal "Envoyé" || journal "Envoi impossible, nouvel essai dans une minute"
