#!/usr/bin/env python3
"""Rassemble les notes d'exemple dans app/demo.json (demo/notes/, en français) et app/demo-en.json
(demo/notes-en/, en anglais), que lit la démo en ligne selon la langue de l'interface.

    python3 scripts/construire_demo.py           # écrit les deux fichiers
    python3 scripts/construire_demo.py --verifier  # erreur si l'un n'est pas à jour

Bibliothèque standard uniquement.
"""

import argparse
import json
import sys
import unicodedata
from pathlib import Path

PROJET = Path(__file__).resolve().parent.parent
DEMOS = [
    (PROJET / "demo" / "notes", PROJET / "app" / "demo.json"),
    (PROJET / "demo" / "notes-en", PROJET / "app" / "demo-en.json"),
]


def contenu_demo(SOURCE):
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
    for source, cible in DEMOS:
        texte = contenu_demo(source)
        if args.verifier:
            if not cible.exists() or cible.read_text(encoding="utf-8") != texte:
                print(f"{cible.relative_to(PROJET)} n'est pas à jour : lancez python3 scripts/construire_demo.py", file=sys.stderr)
                return 1
            continue
        cible.write_text(texte, encoding="utf-8")
        print(f"{cible.relative_to(PROJET)} : {len(json.loads(texte))} fichiers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
