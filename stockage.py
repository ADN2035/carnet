"""Format des notes sur disque, partagé par serveur.py et import_evernote.py.

Une note = un fichier Markdown avec un en-tête « clé: valeur » :

    ---
    id: 3fa9c2d1
    titre: Idées pour l'atelier
    carnet: Travail
    tags: atelier, formation
    cree: 2021-03-14T10:22:00Z
    modifie: 2023-01-05T08:00:00Z
    ---

    Contenu…
"""

import hashlib
import json
import os
import re
import secrets
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

RACINE_PAR_DEFAUT = Path(__file__).resolve().parent / "notes"
DOSSIER_CORBEILLE = ".corbeille"
DOSSIER_PIECES_JOINTES = "_pieces-jointes"
DOSSIERS_SPECIAUX = {DOSSIER_CORBEILLE, DOSSIER_PIECES_JOINTES}
FICHIER_PILES = "_piles.json"  # rangement des carnets en piles

# Ordre des clés dans l'en-tête ; les autres clés (source, url…) suivent.
CLES_PRINCIPALES = ["id", "titre", "carnet", "tags", "cree", "modifie"]


def maintenant_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generer_id():
    return secrets.token_hex(4)


def sans_accents(texte):
    decompose = unicodedata.normalize("NFD", texte)
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def normaliser(texte):
    """Forme utilisée pour la recherche : minuscules, sans accents."""
    return sans_accents(texte).lower()


def slugifier(texte, longueur_max=60):
    slug = re.sub(r"[^a-z0-9]+", "-", normaliser(texte)).strip("-")
    slug = slug[:longueur_max].rstrip("-")
    return slug or "sans-titre"


def nettoyer_carnet(nom):
    """Nom de carnet utilisable comme nom de dossier (un seul niveau)."""
    # NFC : les noms de fichiers macOS décomposent les accents (« a » + « ̀ »),
    # ce qui donnerait deux carnets différents qui s'affichent pareil.
    nom = unicodedata.normalize("NFC", nom or "")
    nom = "".join(c for c in nom if unicodedata.category(c)[0] != "C")
    nom = nom.replace("/", "-").replace("\\", "-").strip().lstrip(".").strip()
    if nom in DOSSIERS_SPECIAUX:
        nom = nom.lstrip("_") or "carnet"
    return nom[:80]


def une_ligne(valeur):
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", str(valeur)).strip())


def nettoyer_tags(tags):
    if isinstance(tags, str):
        tags = tags.split(",")
    vus = []
    for tag in tags or []:
        tag = une_ligne(tag).replace(",", " ")
        if tag and tag not in vus:
            vus.append(tag)
    return vus


# ---------- Lecture / écriture ----------

def analyser(texte):
    """Sépare l'en-tête et le contenu. Renvoie (meta, contenu)."""
    texte = texte.replace("\r\n", "\n")
    meta = {}
    if texte.startswith("---\n"):
        fin = texte.find("\n---\n", 4)
        if fin == -1 and texte.endswith("\n---"):
            fin = len(texte) - 4
        if fin != -1:
            for ligne in texte[4:fin].split("\n"):
                if ":" in ligne:
                    cle, valeur = ligne.split(":", 1)
                    meta[cle.strip()] = valeur.strip()
            texte = texte[fin + 5:]
            if texte.startswith("\n"):
                texte = texte[1:]
    meta["tags"] = nettoyer_tags(meta.get("tags", ""))
    return meta, texte


def serialiser(meta, contenu):
    lignes = ["---"]
    cles = CLES_PRINCIPALES + [c for c in meta if c not in CLES_PRINCIPALES]
    for cle in cles:
        valeur = meta.get(cle)
        if cle == "tags":
            valeur = ", ".join(nettoyer_tags(valeur))
        if valeur is None or (valeur == "" and cle not in ("titre", "carnet")):
            continue
        lignes.append(f"{cle}: {une_ligne(valeur)}")
    lignes.append("---")
    contenu = (contenu or "").replace("\r\n", "\n")
    return "\n".join(lignes) + "\n\n" + contenu.rstrip("\n") + "\n"


def lire_note(racine, chemin):
    """Lit un fichier et complète ce qui manque (fichier créé à la main)."""
    meta, contenu = analyser(chemin.read_text(encoding="utf-8"))
    relatif = chemin.relative_to(racine)
    if not meta.get("id"):
        meta["id"] = "f" + hashlib.sha1(str(relatif).encode()).hexdigest()[:7]
    if not meta.get("titre"):
        titre = next((l[2:].strip() for l in contenu.split("\n") if l.startswith("# ")), "")
        # « titre: » présent mais vide (note créée dans l'app) : « Sans titre ».
        meta["titre"] = titre or ("Sans titre" if "titre" in meta else chemin.stem)
    if "carnet" not in meta:
        meta["carnet"] = relatif.parts[0] if len(relatif.parts) > 1 else ""
    date_fichier = datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc)
    meta.setdefault("modifie", date_fichier.strftime("%Y-%m-%dT%H:%M:%SZ"))
    meta.setdefault("cree", meta["modifie"])
    return meta, contenu


def chemin_pour(racine, meta):
    carnet = nettoyer_carnet(meta.get("carnet", ""))
    nom = f"{slugifier(meta.get('titre', ''))}-{meta['id']}.md"
    return racine / carnet / nom if carnet else racine / nom


def ecrire_atomique(chemin, texte):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, temporaire = tempfile.mkstemp(dir=chemin.parent, prefix=".tmp-", suffix=".md")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texte)
        os.replace(temporaire, chemin)
    except BaseException:
        if os.path.exists(temporaire):
            os.unlink(temporaire)
        raise


def parcourir(racine):
    """Tous les fichiers .md de notes (hors corbeille et pièces jointes)."""
    if not racine.exists():
        return
    for dossier, sous_dossiers, fichiers in os.walk(racine):
        sous_dossiers[:] = [
            d for d in sous_dossiers if d not in DOSSIERS_SPECIAUX and not d.startswith(".")
        ]
        for nom in fichiers:
            if nom.endswith(".md") and not nom.startswith("."):
                yield Path(dossier) / nom


# ----- Piles de carnets -----
# Une pile regroupe des carnets, comme dans Evernote. C'est une propriété des
# carnets, pas des notes : elle est enregistrée dans notes/_piles.json.
#   {"piles": [{"nom": "Recherche", "carnets": ["Lectures", "Idées"]}]}
# L'ordre du fichier est l'ordre d'affichage. Un carnet absent est « hors pile ».

def nettoyer_piles(piles):
    """Piles valides : noms non vides et uniques, chaque carnet dans une seule pile."""
    resultat, noms_vus, carnets_vus = [], set(), set()
    for pile in piles if isinstance(piles, list) else []:
        if not isinstance(pile, dict):
            continue
        nom = une_ligne(unicodedata.normalize("NFC", str(pile.get("nom", ""))))[:80]
        if not nom or nom.casefold() in noms_vus:
            continue
        noms_vus.add(nom.casefold())
        carnets = []
        for carnet in pile.get("carnets", []) if isinstance(pile.get("carnets"), list) else []:
            carnet = nettoyer_carnet(str(carnet))
            if carnet and carnet.casefold() not in carnets_vus:
                carnets_vus.add(carnet.casefold())
                carnets.append(carnet)
        resultat.append({"nom": nom, "carnets": carnets})
    return resultat


def lire_piles(racine):
    chemin = Path(racine) / FICHIER_PILES
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return nettoyer_piles(donnees.get("piles") if isinstance(donnees, dict) else [])


def ecrire_piles(racine, piles):
    piles = nettoyer_piles(piles)
    texte = json.dumps({"piles": piles}, ensure_ascii=False, indent=2) + "\n"
    ecrire_atomique(Path(racine) / FICHIER_PILES, texte)
    return piles
