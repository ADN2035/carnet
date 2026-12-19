#!/usr/bin/env python3
"""Rassemble les notes d'exemple (demo/notes/) dans app/demo.json, que lit la démo en ligne.

    python3 scripts/construire_demo.py           # écrit app/demo.json
    python3 scripts/construire_demo.py --verifier  # erreur si app/demo.json n'est pas à jour

Bibliothèque standard uniquement.
"""

import argparse
import json
import sys
import unicodedata
from pathlib import Path

PROJET = Path(__file__).resolve().parent.parent
SOURCE = PROJET / "demo" / "notes"
CIBLE = PROJET / "app" / "demo.json"


def contenu_demo():
    fichiers = {}
    for chemin in sorted(SOURCE.rglob("*")):
        relatif = chemin.relative_to(SOURCE).as_posix()
        if not chemin.is_file() or any(p.startswith(".") for p in relatif.split("/")):
            continue
        if chemin.suffix == ".md" or relatif == "_piles.json":
            fichiers[unicodedata.normalize("NFC", relatif)] = chemin.read_text(encoding="utf-8")
    return json.dumps(fichiers, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--verifier", action="store_true", help="vérifie sans écrire")
    args = parser.parse_args()
    texte = contenu_demo()
    if args.verifier:
        if not CIBLE.exists() or CIBLE.read_text(encoding="utf-8") != texte:
            print("app/demo.json n'est pas à jour : lancez python3 scripts/construire_demo.py", file=sys.stderr)
            return 1
        return 0
    CIBLE.write_text(texte, encoding="utf-8")
    print(f"{CIBLE.relative_to(PROJET)} : {len(json.loads(texte))} fichiers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
