#!/usr/bin/env python3
"""Boîte de dépôt : transforme en notes les fichiers posés dans Google Drive.

Tout fichier .md ou .txt déposé dans « Mon disque/Carnet - à importer/ »
(depuis le Finder, l'app Google Drive du téléphone…) devient une note de notes/.
Le fichier d'origine est ensuite rangé dans « _importés/ » : rien n'est effacé.

- En-tête YAML accepté (title/titre, tags en liste ou séparés par des virgules,
  created/cree, updated/modified/date/modifie, author/auteur, carnet/notebook).
- Sans titre : le premier « # Titre » (retiré du contenu), sinon le nom du fichier.
- Sans carnet : « Boîte de réception », rangé dans la pile « À ouvrir maintenant ».
- Un fichier déjà importé (même titre et même contenu) n'est pas recréé.
- Un fichier modifié il y a moins de 15 s est laissé pour la fois suivante
  (Drive peut être en train de l'écrire).

Lancé par synchro.sh avant chaque synchronisation. Bibliothèque standard uniquement.
Options : --essai (montre ce qui serait fait), --depot <dossier>, --notes <dossier>.
"""

import argparse
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stockage  # noqa: E402

NOM_DEPOT = "Carnet - à importer"
DOSSIER_IMPORTES = "_importés"
CARNET_PAR_DEFAUT = "Boîte de réception"
PILE_PAR_DEFAUT = "À ouvrir maintenant"
EXTENSIONS = {".md", ".markdown", ".txt"}
TAILLE_MAX = 5 * 1024 * 1024
ATTENTE = 15  # secondes sans modification avant d'importer
RACINES_DRIVE = ("Mon disque", "Mon Drive", "My Drive")

CLES = {
    "title": "titre", "titre": "titre",
    "tags": "tags", "tag": "tags",
    "created": "cree", "cree": "cree", "créé": "cree", "date": "cree",
    "updated": "modifie", "modified": "modifie", "modifie": "modifie", "modifié": "modifie",
    "author": "auteur", "auteur": "auteur",
    "carnet": "carnet", "notebook": "carnet",
    "url": "url", "source": "source",
}


def dossier_depot():
    """Le dossier de dépôt dans Google Drive (créé au besoin), ou None sans Drive."""
    for compte in sorted((Path.home() / "Library" / "CloudStorage").glob("GoogleDrive-*")):
        for racine in RACINES_DRIVE:
            try:
                if (compte / racine).is_dir():
                    depot = compte / racine / NOM_DEPOT
                    depot.mkdir(exist_ok=True)
                    return depot
            except OSError:
                continue
    return None


def date_iso(valeur):
    """« 2026-12-12 », « 2026-12-12T08:00:00Z »… → ISO UTC, ou None."""
    valeur = valeur.strip().strip("'\"")
    for format_ in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            d = datetime.strptime(valeur, format_)
        except ValueError:
            continue
        if format_ == "%Y-%m-%d":
            d = d.replace(hour=12)
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def lire_entete(texte):
    """Sépare un en-tête YAML simple du contenu. Renvoie (valeurs, contenu)."""
    texte = texte.replace("\r\n", "\n").lstrip("﻿")
    if not texte.startswith("---\n"):
        return {}, texte
    fin = texte.find("\n---", 4)
    if fin == -1:
        return {}, texte
    valeurs, cle = {}, None
    for ligne in texte[4:fin].split("\n"):
        liste = re.match(r"\s+-\s+(.*)", ligne)
        if liste and cle:                      # tags:\n  - a\n  - b
            valeurs.setdefault(cle, [])
            if isinstance(valeurs[cle], list):
                valeurs[cle].append(liste.group(1).strip().strip("'\""))
            continue
        if ":" in ligne and not ligne.startswith(" "):
            cle, valeur = ligne.split(":", 1)
            cle = cle.strip().lower()
            valeur = valeur.strip()
            if valeur.startswith("[") and valeur.endswith("]"):
                valeurs[cle] = [v.strip().strip("'\"") for v in valeur[1:-1].split(",") if v.strip()]
            elif valeur:
                valeurs[cle] = valeur.strip("'\"")
    contenu = texte[fin + 4:]
    return valeurs, contenu.lstrip("\n")


def preparer(chemin, carnet=CARNET_PAR_DEFAUT, titre=None, source="boite-de-depot"):
    """(meta, contenu) d'une nouvelle note à partir d'un fichier déposé.

    Sans titre dans l'en-tête : « titre » s'il est donné, sinon le premier « # Titre »,
    sinon le nom du fichier. Sans carnet dans l'en-tête : « carnet ».
    """
    valeurs, contenu = lire_entete(chemin.read_text(encoding="utf-8", errors="replace"))
    meta = {}
    for cle, valeur in valeurs.items():
        cible = CLES.get(cle)
        if cible and cible not in meta:
            meta[cible] = valeur
    if isinstance(meta.get("tags"), str):
        meta["tags"] = [t.strip().lstrip("#") for t in re.split(r"[,;]", meta["tags"]) if t.strip()]
    meta["tags"] = stockage.nettoyer_tags([t.lstrip("#") for t in meta.get("tags", [])])
    for cle in ("titre", "auteur", "carnet", "url", "source"):
        if isinstance(meta.get(cle), list):
            meta[cle] = ", ".join(meta[cle])
    if not meta.get("titre") and titre:
        meta["titre"] = titre
    if not meta.get("titre"):
        premiere = re.match(r"# (.+)\n*", contenu)
        if premiere:
            meta["titre"] = premiere.group(1).strip()
        else:
            meta["titre"] = chemin.stem.replace("_", " ").strip()
    # Le « # Titre » du début répète le titre de la note : on le retire.
    premiere = re.match(r"# (.+)\n*", contenu)
    if premiere and stockage.normaliser(premiere.group(1).strip()) == stockage.normaliser(meta["titre"]):
        contenu = contenu[premiere.end():]
    meta["titre"] = stockage.une_ligne(meta["titre"])
    meta["carnet"] = stockage.nettoyer_carnet(meta.get("carnet") or carnet)
    date_fichier = datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    meta["modifie"] = date_iso(str(meta.get("modifie", ""))) or date_fichier
    meta["cree"] = date_iso(str(meta.get("cree", ""))) or meta["modifie"]
    if meta["cree"] > meta["modifie"]:
        meta["cree"] = meta["modifie"]
    for cle in ("auteur", "url", "source"):
        if meta.get(cle):
            meta[cle] = stockage.une_ligne(meta[cle])
        else:
            meta.pop(cle, None)
    meta.setdefault("source", source)
    contenu = contenu.rstrip() + "\n"
    return meta, contenu


def deja_la(racine, meta, contenu):
    """Une note avec le même titre et le même contenu existe déjà ?"""
    titre = stockage.normaliser(meta["titre"]).casefold()
    for chemin in stockage.parcourir(racine):
        try:
            m, c = stockage.lire_note(racine, chemin)
        except (OSError, UnicodeDecodeError):
            continue
        if stockage.normaliser(m.get("titre", "")).casefold() == titre and c.rstrip() == contenu.rstrip():
            return True
    return False


def carnet_existe(racine, carnet):
    """Le carnet a déjà un dossier (macOS ignore majuscules et forme des accents)."""
    cle = stockage.nettoyer_carnet(carnet).casefold()
    return any(d.is_dir() and stockage.nettoyer_carnet(d.name).casefold() == cle for d in racine.iterdir())


def ranger_pile(racine, carnet):
    """Un carnet tout nouveau va dans la pile « À ouvrir maintenant »."""
    piles = stockage.lire_piles(racine)
    cle = carnet.casefold()
    if any(c.casefold() == cle for p in piles for c in p.get("carnets", [])):
        return
    for p in piles:
        if p["nom"] == PILE_PAR_DEFAUT:
            p.setdefault("carnets", []).append(carnet)
            break
    else:
        piles.append({"nom": PILE_PAR_DEFAUT, "carnets": [carnet]})
    stockage.ecrire_piles(racine, piles)


def ranger_source(depot, chemin):
    """Déplace le fichier importé dans _importés/ (sans écraser)."""
    cible_dossier = depot / DOSSIER_IMPORTES
    cible_dossier.mkdir(exist_ok=True)
    cible = cible_dossier / chemin.name
    n = 2
    while cible.exists():
        cible = cible_dossier / f"{chemin.stem} ({n}){chemin.suffix}"
        n += 1
    chemin.rename(cible)


def a_importer(depot):
    maintenant = time.time()
    for chemin in sorted(depot.iterdir()):
        if chemin.name.startswith((".", "_", "~")) or not chemin.is_file():
            continue
        if chemin.suffix.lower() not in EXTENSIONS:
            continue
        taille = chemin.stat()
        if taille.st_size > TAILLE_MAX or maintenant - taille.st_mtime < ATTENTE:
            continue
        yield chemin


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--essai", action="store_true", help="montre ce qui serait importé, n'écrit rien")
    parser.add_argument("--depot", type=Path, help=f"dossier de dépôt (par défaut : Mon disque/{NOM_DEPOT})")
    parser.add_argument("--notes", type=Path, default=stockage.RACINE_PAR_DEFAUT, help="dossier des notes")
    args = parser.parse_args()

    depot = args.depot or dossier_depot()
    if depot is None or not depot.is_dir():
        return 0
    racine = args.notes.resolve()
    for chemin in a_importer(depot):
        try:
            meta, contenu = preparer(chemin)
        except (OSError, UnicodeError) as erreur:
            print(f"{chemin.name} : illisible ({erreur})", file=sys.stderr)
            continue
        doublon = deja_la(racine, meta, contenu)
        if args.essai:
            print(f"{chemin.name} → « {meta['titre']} » dans {meta['carnet']}"
                  + (" (déjà importé)" if doublon else ""))
            continue
        if not doublon:
            nouveau_carnet = not carnet_existe(racine, meta["carnet"])
            meta["id"] = stockage.generer_id()
            while any(racine.rglob(f"*-{meta['id']}.md")):
                meta["id"] = stockage.generer_id()
            stockage.ecrire_atomique(stockage.chemin_pour(racine, meta), stockage.serialiser(meta, contenu))
            if nouveau_carnet:
                ranger_pile(racine, meta["carnet"])
        ranger_source(depot, chemin)
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {chemin.name} → « {meta['titre']} » ({meta['carnet']})"
              + (" : déjà là, seulement rangé" if doublon else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
