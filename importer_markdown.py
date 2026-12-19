#!/usr/bin/env python3
"""Importe un dossier de fichiers Markdown ou texte dans notes/ (Obsidian, Notion, Bear, Joplin…).

Les fichiers d'origine ne sont ni déplacés ni modifiés : c'est une copie.

- Chaque sous-dossier de premier niveau devient un carnet ; les fichiers posés à la
  racine vont dans un carnet qui porte le nom du dossier. --carnet "Nom" met tout
  dans un seul carnet.
- Le titre vient de l'en-tête YAML (title/titre), sinon du nom du fichier : les liens
  [[Nom du fichier]] d'Obsidian restent donc valables. Un « # Titre » qui répète le
  titre en tête du texte est retiré.
- Notion : l'identifiant ajouté au nom des fichiers (« Titre 1a2b…, 32 caractères ») est retiré.
- En-tête YAML accepté comme pour la boîte de dépôt : tags, dates, auteur, url, carnet.
- Une note déjà là (même titre, même contenu) n'est pas recréée : relancer l'import est sans risque.
- Les images et autres pièces jointes ne sont pas copiées ; elles sont comptées dans le bilan.

    python3 importer_markdown.py ~/Documents/MonCoffreObsidian --essai
    python3 importer_markdown.py ~/Downloads/Export-Notion --carnet "Notion"

Bibliothèque standard uniquement.
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stockage  # noqa: E402
from importer_depot import EXTENSIONS, TAILLE_MAX, preparer  # noqa: E402

DOSSIERS_IGNORES = {".obsidian", ".trash", ".git", "node_modules", "_resources", "@eaDir"}
RE_ID_NOTION = re.compile(r"\s+[0-9a-f]{32}$")


def titre_du_nom(nom):
    """« Mon idée 1a2b…(32) » → « Mon idée » ; les « _ » deviennent des espaces."""
    return RE_ID_NOTION.sub("", nom).replace("_", " ").strip() or "Sans titre"


def fichiers(source):
    """(chemin, ignoré ?) pour chaque fichier, sans les dossiers cachés ou techniques."""
    for chemin in sorted(source.rglob("*")):
        parties = chemin.relative_to(source).parts
        if any(p.startswith(".") or p in DOSSIERS_IGNORES for p in parties) or not chemin.is_file():
            continue
        yield chemin


def notes_existantes(racine):
    """Ensemble (titre normalisé, contenu) des notes déjà là, et les identifiants pris."""
    deja, ids = set(), set()
    for chemin in stockage.parcourir(racine):
        try:
            meta, contenu = stockage.lire_note(racine, chemin)
        except (OSError, UnicodeDecodeError):
            continue
        deja.add((stockage.normaliser(meta.get("titre", "")).casefold(), contenu.rstrip()))
        ids.add(meta.get("id"))
    return deja, ids


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("source", type=Path, help="dossier à importer (un coffre Obsidian, un export Notion…)")
    parser.add_argument("--carnet", help="tout ranger dans ce carnet")
    parser.add_argument("--essai", action="store_true", help="montre ce qui serait importé, n'écrit rien")
    parser.add_argument("--notes", type=Path, default=stockage.RACINE_PAR_DEFAUT, help="dossier des notes")
    args = parser.parse_args()

    source = args.source.expanduser().resolve()
    if not source.is_dir():
        parser.error(f"{source} n'est pas un dossier")
    racine = args.notes.resolve()
    racine.mkdir(parents=True, exist_ok=True)
    deja, ids = notes_existantes(racine)

    par_carnet, doublons, autres, trop_gros = Counter(), 0, Counter(), []
    for chemin in fichiers(source):
        if chemin.suffix.lower() not in EXTENSIONS:
            autres[chemin.suffix.lower() or "(sans extension)"] += 1
            continue
        if chemin.stat().st_size > TAILLE_MAX:
            trop_gros.append(chemin.relative_to(source).as_posix())
            continue
        parties = chemin.relative_to(source).parts
        carnet = args.carnet or (parties[0] if len(parties) > 1 else source.name)
        try:
            meta, contenu = preparer(chemin, carnet=carnet, titre=titre_du_nom(chemin.stem), source="import")
        except (OSError, UnicodeError) as erreur:
            print(f"{chemin.name} : illisible ({erreur})", file=sys.stderr)
            continue
        if args.carnet:
            meta["carnet"] = stockage.nettoyer_carnet(args.carnet)
        cle = (stockage.normaliser(meta["titre"]).casefold(), contenu.rstrip())
        if cle in deja:
            doublons += 1
            continue
        deja.add(cle)
        par_carnet[meta["carnet"]] += 1
        if args.essai:
            continue
        meta["id"] = stockage.generer_id()
        while meta["id"] in ids:
            meta["id"] = stockage.generer_id()
        ids.add(meta["id"])
        stockage.ecrire_atomique(stockage.chemin_pour(racine, meta), stockage.serialiser(meta, contenu))

    verbe = "seraient importées" if args.essai else "importées"
    print(f"{sum(par_carnet.values())} notes {verbe} dans {len(par_carnet)} carnet(s) :")
    for carnet, nombre in sorted(par_carnet.items()):
        print(f"  {carnet} : {nombre}")
    if doublons:
        print(f"{doublons} déjà présentes, laissées de côté.")
    if autres:
        print("Non importés (pièces jointes, autres formats) : " + ", ".join(f"{n} {ext}" for ext, n in autres.most_common()))
    if trop_gros:
        print(f"Trop gros (plus de {TAILLE_MAX // (1024 * 1024)} Mo) : " + ", ".join(trop_gros))
    return 0


if __name__ == "__main__":
    sys.exit(main())
