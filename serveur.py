"""Serveur local de Carnet.

Sert l'interface et une API JSON qui lit et écrit les notes en fichiers
Markdown dans le dossier notes/ (l'interface est dans app/). Bibliothèque standard uniquement.

    python3 serveur.py                    # http://localhost:8765
    python3 serveur.py --port 9000 --dossier /autre/dossier
"""

import argparse
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import threading
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import stockage

mimetypes.add_type("application/manifest+json", ".webmanifest")
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("text/javascript", ".mjs")

RACINE_APP = Path(__file__).resolve().parent / "app"
FICHIERS_STATIQUES = {
    "/": "index.html", "/index.html": "index.html", "/style.css": "style.css",
    "/app.js": "app.js", "/markdown.js": "markdown.js", "/editeur.js": "editeur.js",
    "/icone.png": "icone.png", "/icone-192.png": "icone-192.png", "/manifest.webmanifest": "manifest.webmanifest",
    "/depot-github.js": "depot-github.js", "/liens.js": "liens.js", "/graphe.js": "graphe.js",
    "/demo.json": "demo.json", "/demo-en.json": "demo-en.json", "/langue.js": "langue.js",
    "/voix.js": "voix.js", "/atelier.js": "atelier.js",
}
# Built-in dictation (Whisper): the library and its runtime, kept in app/vendor/.
FICHIERS_VOIX = ("transformers.js", "ort-wasm-simd-threaded.asyncify.mjs", "ort-wasm-simd-threaded.asyncify.wasm")
FICHIERS_STATIQUES.update({f"/vendor/{nom}": f"vendor/{nom}" for nom in FICHIERS_VOIX})
HOTES_AUTORISES = {"localhost", "127.0.0.1", "[::1]"}
LONGUEUR_EXTRAIT = 160
STADES = ("graine", "pousse", "projet")  # l'idée qui mûrit (clé « stade » de l'en-tête)
MAX_RESULTATS = 1000
TAILLE_MAX_PIECE_JOINTE = 50 * 1024 * 1024


def texte_simple(ligne):
    """Une ligne de Markdown sans sa syntaxe, pour les extraits de la liste."""
    ligne = re.sub(r"!?\[\[([^\[\]|\n]+?)(?:\|([^\[\]\n]*))?\]\]",
                   lambda m: (m.group(2) or "").strip() or m.group(1), ligne)   # liens vers des notes
    ligne = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", ligne)              # images
    ligne = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", ligne)               # liens
    ligne = re.sub(r"<((?:https?://|mailto:)[^>\s]+)>", r"\1", ligne)    # liens entre chevrons
    ligne = re.sub(r"^\s*(#{1,6}\s+|>\s?|[-*+]\s+(\[[ xX]\]\s+)?|\d+[.)]\s+)", "", ligne)
    ligne = re.sub(r"\*\*|~~|`|<br\s*/?>", " ", ligne)
    ligne = re.sub(r"\\([\\`*_\[\]()#+\-.!|~<>])", r"\1", ligne)       # caractères échappés
    if re.fullmatch(r"[\s|:\-*_]*", ligne):                             # séparateurs, lignes de tableau vides
        return ""
    ligne = ligne.strip().strip("|").replace(" | ", " · ")
    return re.sub(r"\s+", " ", ligne).strip()


class ErreurApi(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


class Index:
    """Les notes en mémoire, resynchronisées avec le disque à chaque lecture."""

    def __init__(self, racine):
        self.racine = racine
        self.verrou = threading.Lock()
        self.notes = {}       # id -> {"meta", "contenu", "chemin", "mtime", ...}
        self.par_chemin = {}  # chemin -> id

    @property
    def corbeille(self):
        return self.racine / stockage.DOSSIER_CORBEILLE

    # ----- synchronisation avec le disque -----

    def rafraichir(self):
        """Prend en compte les fichiers ajoutés, modifiés ou supprimés hors de l'app."""
        with self.verrou:
            vus = set()
            for chemin in stockage.parcourir(self.racine):
                vus.add(chemin)
                try:
                    mtime = chemin.stat().st_mtime
                except FileNotFoundError:
                    continue
                id_connu = self.par_chemin.get(chemin)
                if id_connu and self.notes[id_connu]["mtime"] == mtime:
                    continue
                self._charger(chemin, mtime)
            for chemin in list(self.par_chemin):
                if chemin not in vus:
                    self._oublier(self.par_chemin[chemin])

    def _charger(self, chemin, mtime):
        try:
            meta, contenu = stockage.lire_note(self.racine, chemin)
        except (OSError, UnicodeDecodeError) as erreur:
            print(f"Note illisible ignorée : {chemin} ({erreur})")
            return
        ancien = self.par_chemin.get(chemin)
        if ancien and ancien != meta["id"]:
            self._oublier(ancien)
        existant = self.notes.get(meta["id"])
        if (existant and existant["chemin"] != chemin and existant["chemin"].exists()
                and not os.path.samefile(existant["chemin"], chemin)):  # macOS : même fichier, autre écriture
            print(f"Identifiant en double ignoré : {chemin} (déjà utilisé par {existant['chemin']})")
            return
        if existant:
            self.par_chemin.pop(existant["chemin"], None)
        self._indexer(meta, contenu, chemin, mtime)

    def _indexer(self, meta, contenu, chemin, mtime):
        texte = " ".join([meta["titre"], " ".join(meta["tags"]), meta.get("carnet", ""), contenu])
        self.notes[meta["id"]] = {
            "meta": meta,
            "contenu": contenu,
            "chemin": chemin,
            "mtime": mtime,
            "titre_norm": stockage.normaliser(meta["titre"]),
            "texte_norm": stockage.normaliser(texte),
        }
        self.par_chemin[chemin] = meta["id"]

    def _oublier(self, id_note):
        note = self.notes.pop(id_note, None)
        if note:
            self.par_chemin.pop(note["chemin"], None)

    # ----- lecture -----

    @staticmethod
    def resume_meta(meta, contenu, extrait=None):
        if extrait is None:
            lignes = (texte_simple(l) for l in contenu.split("\n"))
            premiere = next((l for l in lignes if re.search(r"\w", l)), "")
            extrait = premiere[:LONGUEUR_EXTRAIT]
        return {
            "id": meta["id"],
            "titre": meta["titre"],
            "carnet": meta.get("carnet", ""),
            "tags": meta["tags"],
            "cree": meta.get("cree"),
            "modifie": meta.get("modifie"),
            "epingle": meta.get("epingle") == "oui",
            "stade": meta.get("stade", "") if meta.get("stade") in STADES else "",
            "url": meta.get("url", ""),
            "source": meta.get("source", ""),
            "extrait": extrait,
        }

    def resume(self, note, extrait=None):
        return self.resume_meta(note["meta"], note["contenu"], extrait)

    def complete(self, id_note):
        note = self.notes.get(id_note)
        if not note:
            return None
        donnees = self.resume(note)
        donnees["contenu"] = note["contenu"]
        return donnees

    def liste(self):
        notes = sorted(self.notes.values(), key=lambda n: n["meta"].get("modifie", ""), reverse=True)
        return [self.resume(n) for n in notes]

    def versions(self, id_note, version=None):
        """Les versions précédentes d'une note, tirées de l'historique git du dossier des notes.

        Sans `version` : la liste [{version, date, titre, extrait}], de la plus récente à la plus ancienne,
        sans les versions identiques à la suivante ni à l'actuelle. Avec `version` : cette version complète.
        Pas de git (ou pas de dépôt) : liste vide."""
        note = self.notes.get(id_note)
        if not note:
            return None
        if not (self.racine / ".git").exists() or not shutil.which("git"):
            return [] if version is None else None
        try:
            relatif = Path(note["chemin"]).resolve().relative_to(self.racine.resolve()).as_posix()
            sortie = subprocess.run(
                ["git", "-c", "core.quotepath=off", "-C", str(self.racine), "log", "--follow", "-n", "60",
                 "--format=%x1e%H%x09%aI", "--name-only", "--", relatif],
                capture_output=True, text=True, timeout=15, check=True).stdout
        except (ValueError, OSError, subprocess.SubprocessError):
            return [] if version is None else None
        commits = []
        for bloc in sortie.split("\x1e")[1:]:
            lignes = [l for l in bloc.split("\n") if l.strip()]
            if len(lignes) < 2 or "\t" not in lignes[0]:
                continue
            empreinte, date = lignes[0].split("\t", 1)
            commits.append((empreinte, date, lignes[1]))

        def lire(empreinte, chemin):
            try:
                texte = subprocess.run(["git", "-C", str(self.racine), "show", f"{empreinte}:{chemin}"],
                                       capture_output=True, text=True, timeout=10, check=True).stdout
            except (OSError, subprocess.SubprocessError):
                return None
            return stockage.analyser(texte)

        if version is not None:
            if not re.fullmatch(r"[0-9a-f]{40}", version or ""):
                return None
            for empreinte, date, chemin in commits:
                if empreinte == version:
                    lu = lire(empreinte, chemin)
                    if not lu:
                        return None
                    meta, contenu = lu
                    return {"version": empreinte, "date": date, "titre": meta.get("titre", ""), "contenu": contenu}
            return None
        resultat = []
        precedente = (note["meta"].get("titre", ""), note["contenu"].strip())
        for empreinte, date, chemin in commits:
            lu = lire(empreinte, chemin)
            if not lu:
                continue
            meta, contenu = lu
            cle = (meta.get("titre", ""), contenu.strip())
            if cle == precedente:
                continue
            precedente = cle
            premiere = next((texte_simple(l) for l in contenu.split("\n") if re.search(r"\w", texte_simple(l))), "")
            resultat.append({"version": empreinte, "date": date, "titre": meta.get("titre", ""),
                             "extrait": premiere[:LONGUEUR_EXTRAIT], "taille": len(contenu)})
            if len(resultat) >= 30:
                break
        return resultat

    def contenus(self):
        """Le texte de toutes les notes (hors corbeille), pour les liens et le graphe."""
        return {id_note: note["contenu"] for id_note, note in self.notes.items()}

    def rechercher(self, requete, titres_seulement=False):
        termes = stockage.normaliser(requete).split()
        if not termes:
            return []
        champ = "titre_norm" if titres_seulement else "texte_norm"
        resultats = []
        for note in self.notes.values():
            if not all(t in note[champ] for t in termes):
                continue
            score = sum(10 * note["titre_norm"].count(t) + note["texte_norm"].count(t) for t in termes)
            resultats.append((score, note["meta"].get("modifie", ""), note))
        resultats.sort(key=lambda r: (r[0], r[1]), reverse=True)
        return [self.resume(n, self._extrait(n, termes)) for _, _, n in resultats[:MAX_RESULTATS]]

    @staticmethod
    def _extrait(note, termes):
        contenu = note["contenu"]
        contenu_norm = stockage.normaliser(contenu)
        # La normalisation garde la longueur pour presque tous les caractères ;
        # si ce n'est pas le cas, on retombe sur le début du texte.
        meme_longueur = len(contenu_norm) == len(contenu)
        position = min((p for p in (contenu_norm.find(t) for t in termes) if p >= 0), default=-1)
        if position < 0 or not meme_longueur:
            debut = 0
        else:
            debut = max(0, position - LONGUEUR_EXTRAIT // 3)
        morceau = contenu[debut:debut + LONGUEUR_EXTRAIT].split("\n")
        extrait = " ".join(filter(None, (texte_simple(l) for l in morceau)))
        return ("…" if debut > 0 else "") + extrait

    # ----- écriture des notes -----

    def enregistrer(self, meta, contenu, ancien_chemin=None):
        with self.verrou:
            chemin = stockage.chemin_pour(self.racine, meta)
            stockage.ecrire_atomique(chemin, stockage.serialiser(meta, contenu))
            if ancien_chemin and ancien_chemin != chemin:
                self.par_chemin.pop(ancien_chemin, None)
                # macOS ignore les majuscules et la forme des accents dans les noms :
                # deux chemins écrits différemment peuvent être le même fichier.
                if ancien_chemin.exists() and not os.path.samefile(ancien_chemin, chemin):
                    ancien_chemin.unlink()
            meta, contenu = stockage.lire_note(self.racine, chemin)
            self._indexer(meta, contenu, chemin, chemin.stat().st_mtime)
            return self.complete(meta["id"])

    def nouvel_id(self):
        id_note = stockage.generer_id()
        while id_note in self.notes:
            id_note = stockage.generer_id()
        return id_note

    def creer(self, donnees):
        maintenant = stockage.maintenant_iso()
        meta = {
            "id": self.nouvel_id(),
            "titre": stockage.une_ligne(donnees.get("titre", "")),
            "carnet": stockage.nettoyer_carnet(donnees.get("carnet", "")),
            "tags": stockage.nettoyer_tags(donnees.get("tags", [])),
            "cree": donnees.get("cree") or maintenant,
            "modifie": donnees.get("modifie") or maintenant,
        }
        if donnees.get("stade") in STADES:
            meta["stade"] = donnees["stade"]
        return self.enregistrer(meta, donnees.get("contenu", ""))

    def modifier(self, id_note, donnees):
        note = self.notes.get(id_note)
        if not note:
            return None
        meta = dict(note["meta"])
        if "titre" in donnees:
            meta["titre"] = stockage.une_ligne(donnees["titre"])
        if "carnet" in donnees:
            meta["carnet"] = stockage.nettoyer_carnet(donnees["carnet"])
        if "tags" in donnees:
            meta["tags"] = stockage.nettoyer_tags(donnees["tags"])
        if "epingle" in donnees:
            if donnees["epingle"]:
                meta["epingle"] = "oui"
            else:
                meta.pop("epingle", None)
        if "stade" in donnees:
            if donnees["stade"] in STADES:
                meta["stade"] = donnees["stade"]
            else:
                meta.pop("stade", None)
        contenu = donnees.get("contenu", note["contenu"])
        # Épingler ou déplacer seulement ne compte pas comme une modification du texte.
        if any(k in donnees for k in ("titre", "contenu", "tags")):
            meta["modifie"] = stockage.maintenant_iso()
        return self.enregistrer(meta, contenu, note["chemin"])

    def supprimer(self, id_note):
        """Déplace la note dans notes/.corbeille/ (rien n'est effacé), avec sa date de suppression."""
        with self.verrou:
            note = self.notes.get(id_note)
            if not note:
                return False
            relatif = note["chemin"].relative_to(self.racine)
            destination = self.corbeille / relatif
            numero = 1
            while destination.exists():
                destination = destination.with_name(f"{note['chemin'].stem}-{numero}.md")
                numero += 1
            meta = dict(note["meta"])
            meta["supprime"] = stockage.maintenant_iso()
            stockage.ecrire_atomique(destination, stockage.serialiser(meta, note["contenu"]))
            note["chemin"].unlink()
            self._oublier(id_note)
            return True

    # ----- carnets -----

    def carnets(self):
        """Tous les carnets, y compris les dossiers vides, avec leur nombre de notes."""
        compte = {}
        for note in self.notes.values():
            nom = note["meta"].get("carnet", "")
            if nom:
                compte[nom] = compte.get(nom, 0) + 1
        if self.racine.exists():
            for dossier in self.racine.iterdir():
                if dossier.is_dir() and not dossier.name.startswith(".") and dossier.name not in stockage.DOSSIERS_SPECIAUX:
                    nom = stockage.nettoyer_carnet(dossier.name)
                    compte.setdefault(nom, 0)
        sans = sum(1 for n in self.notes.values() if not n["meta"].get("carnet"))
        liste = [{"nom": nom, "nombre": nombre} for nom, nombre in compte.items()]
        liste.sort(key=lambda c: stockage.normaliser(c["nom"]))
        return {"carnets": liste, "sansCarnet": sans, "piles": stockage.lire_piles(self.racine)}

    def _dossier_carnet(self, nom):
        """Le dossier existant d'un carnet (les accents peuvent être écrits autrement sur le disque)."""
        if self.racine.exists():
            for dossier in self.racine.iterdir():
                # Comparaison sans les majuscules, comme le système de fichiers de macOS.
                if dossier.is_dir() and stockage.nettoyer_carnet(dossier.name).casefold() == nom.casefold():
                    return dossier
        return None

    def creer_carnet(self, nom, pile=None):
        nom = stockage.nettoyer_carnet(nom)
        if not nom:
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Nom de carnet vide.")
        if self._dossier_carnet(nom):
            raise ErreurApi(HTTPStatus.CONFLICT, f"Le carnet « {nom} » existe déjà.")
        try:
            (self.racine / nom).mkdir(parents=True)
            # git ne garde pas les dossiers vides : ce fichier caché garde le carnet.
            (self.racine / nom / ".gitkeep").touch()
        except FileExistsError:
            raise ErreurApi(HTTPStatus.CONFLICT, f"Le carnet « {nom} » existe déjà.")
        if pile:
            piles = stockage.lire_piles(self.racine)
            for p in piles:
                if p["nom"].casefold() == str(pile).casefold():
                    p["carnets"].append(nom)
                    stockage.ecrire_piles(self.racine, piles)
                    break
        return {"nom": nom, "nombre": 0}

    # ----- piles -----

    def _changer_carnet_dans_piles(self, ancien, nouveau):
        """Renomme (ou retire, si nouveau est None) un carnet dans les piles."""
        with self.verrou:
            piles = stockage.lire_piles(self.racine)
            change = False
            for pile in piles:
                carnets = []
                for c in pile["carnets"]:
                    if c.casefold() == ancien.casefold():
                        change = True
                        if nouveau and nouveau.casefold() not in (x.casefold() for x in carnets):
                            carnets.append(nouveau)
                    else:
                        carnets.append(c)
                pile["carnets"] = carnets
            if change:
                stockage.ecrire_piles(self.racine, piles)

    def remplacer_piles(self, piles):
        if not isinstance(piles, list):
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Liste de piles attendue.")
        with self.verrou:
            return {"piles": stockage.ecrire_piles(self.racine, piles)}

    def renommer_carnet(self, ancien, nouveau):
        ancien = stockage.nettoyer_carnet(ancien)
        nouveau = stockage.nettoyer_carnet(nouveau)
        if not nouveau:
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Nom de carnet vide.")
        if not ancien:
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Carnet inconnu.")
        a_deplacer = [n for n in self.notes.values() if n["meta"].get("carnet") == ancien]
        dossier = self._dossier_carnet(ancien)
        if not a_deplacer and not dossier:
            raise ErreurApi(HTTPStatus.NOT_FOUND, f"Carnet inconnu : « {ancien} ».")
        cible = self._dossier_carnet(nouveau)
        if dossier and (cible is None or os.path.samefile(cible, dossier)):
            # Renommer le dossier d'abord (en deux temps, pour les changements
            # de majuscules seules), puis corriger l'en-tête de chaque note.
            temporaire = dossier.with_name(f".renommage-{stockage.generer_id()}")
            dossier.rename(temporaire)
            temporaire.rename(self.racine / nouveau)
            dossier = None
            self.rafraichir()
            a_deplacer = [n for n in self.notes.values() if n["meta"].get("carnet") == ancien]
        for note in a_deplacer:
            meta = dict(note["meta"])
            meta["carnet"] = nouveau  # la date de modification des notes ne change pas
            self.enregistrer(meta, note["contenu"], note["chemin"])
        if dossier and dossier.exists():
            restes = [f for f in dossier.iterdir() if not f.name.startswith(".")]
            if not restes:
                shutil.rmtree(dossier)
        (self.racine / nouveau).mkdir(parents=True, exist_ok=True)
        if not a_deplacer:
            (self.racine / nouveau / ".gitkeep").touch()  # carnet vide gardé par git
        self._changer_carnet_dans_piles(ancien, nouveau)
        return {"nom": nouveau, "nombre": len(a_deplacer)}

    def supprimer_carnet(self, nom):
        """Met toutes les notes du carnet à la corbeille, puis retire le dossier vide."""
        nom = stockage.nettoyer_carnet(nom)
        ids = [i for i, n in self.notes.items() if n["meta"].get("carnet") == nom]
        dossier = self._dossier_carnet(nom)
        if not ids and not dossier:
            raise ErreurApi(HTTPStatus.NOT_FOUND, f"Carnet inconnu : « {nom} ».")
        for id_note in ids:
            self.supprimer(id_note)
        if dossier and dossier.exists():
            restes = [f for f in dossier.iterdir() if not f.name.startswith(".")]
            if not restes:
                shutil.rmtree(dossier)
        self._changer_carnet_dans_piles(nom, None)
        return {"ok": True, "notes": len(ids)}

    # ----- corbeille -----

    def _notes_corbeille(self):
        notes = {}
        if not self.corbeille.exists():
            return notes
        for chemin in sorted(self.corbeille.rglob("*.md")):
            if chemin.name.startswith("."):
                continue
            try:
                meta, contenu = stockage.lire_note(self.corbeille, chemin)
            except (OSError, UnicodeDecodeError):
                continue
            if "supprime" not in meta:
                date = datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc)
                meta["supprime"] = date.strftime("%Y-%m-%dT%H:%M:%SZ")
            id_note = meta["id"]
            numero = 1
            while id_note in notes:  # la même note supprimée plusieurs fois
                id_note = f"{meta['id']}~{numero}"
                numero += 1
            notes[id_note] = (meta, contenu, chemin)
        return notes

    def liste_corbeille(self):
        resultat = []
        for id_corbeille, (meta, contenu, _) in self._notes_corbeille().items():
            resume = self.resume_meta(meta, contenu)
            resume["id"] = id_corbeille
            resume["supprime"] = meta["supprime"]
            resultat.append(resume)
        resultat.sort(key=lambda n: n["supprime"], reverse=True)
        return resultat

    def note_corbeille(self, id_corbeille):
        trouve = self._notes_corbeille().get(id_corbeille)
        if not trouve:
            return None
        meta, contenu, _ = trouve
        donnees = self.resume_meta(meta, contenu)
        donnees["id"] = id_corbeille
        donnees["supprime"] = meta["supprime"]
        donnees["contenu"] = contenu
        return donnees

    def restaurer(self, id_corbeille):
        trouve = self._notes_corbeille().get(id_corbeille)
        if not trouve:
            return None
        meta, contenu, chemin = trouve
        meta = dict(meta)
        meta.pop("supprime", None)
        if meta["id"] in self.notes:  # une note porte déjà cet id : on en donne un nouveau
            meta["id"] = self.nouvel_id()
        note = self.enregistrer(meta, contenu)
        chemin.unlink()
        return note

    # ----- pièces jointes -----

    def ajouter_piece_jointe(self, donnees, nom, type_mime):
        md5 = hashlib.md5(donnees).hexdigest()
        extension = Path(nom).suffix.lower() if nom else ""
        if extension not in mimetypes.types_map:
            extension = mimetypes.guess_extension(type_mime or "") or ""
        if extension == ".jpe":
            extension = ".jpg"
        dossier = self.racine / stockage.DOSSIER_PIECES_JOINTES
        dossier.mkdir(parents=True, exist_ok=True)
        fichier = dossier / f"{md5}{extension}"
        if not fichier.exists():
            fichier.write_bytes(donnees)
        type_reel = type_mime or mimetypes.guess_type(fichier.name)[0] or ""
        return {
            "chemin": f"{stockage.DOSSIER_PIECES_JOINTES}/{fichier.name}",
            "nom": nom or fichier.name,
            "image": type_reel.startswith("image/"),
        }


class Gestionnaire(SimpleHTTPRequestHandler):
    index = None  # défini au démarrage

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(RACINE_APP), **kwargs)

    def log_message(self, format, *args):
        pass  # pas de journal à chaque requête

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    # ----- garde-fous -----

    def hote_autorise(self):
        # Refuse les requêtes dont l'en-tête Host n'est pas local (attaque par
        # « DNS rebinding » depuis un site web).
        hote = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return hote in HOTES_AUTORISES

    def envoyer_json(self, code, donnees):
        corps = json.dumps(donnees, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def erreur(self, code, message):
        self.envoyer_json(code, {"erreur": message})

    def lire_json(self):
        # Exiger du JSON oblige le navigateur à faire une vérification CORS,
        # qu'on ne valide jamais : un autre site ne peut donc pas écrire ici.
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Corps JSON attendu.")
        longueur = int(self.headers.get("Content-Length") or 0)
        try:
            donnees = json.loads(self.rfile.read(longueur) or b"{}")
        except (ValueError, UnicodeDecodeError):
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Corps JSON invalide.")
        if not isinstance(donnees, dict):
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Corps JSON attendu.")
        return donnees

    # ----- routage -----

    def traiter(self, methode):
        if not self.hote_autorise():
            return self.erreur(HTTPStatus.FORBIDDEN, "Hôte non autorisé.")
        url = urlparse(self.path)
        chemin = url.path

        if chemin.startswith("/api/"):
            try:
                return self.api(methode, chemin, parse_qs(url.query))
            except ErreurApi as erreur:
                return self.erreur(erreur.code, erreur.message)
            except Exception as erreur:  # on renvoie toujours une réponse JSON
                print(f"Erreur sur {methode} {chemin} : {erreur!r}")
                return self.erreur(HTTPStatus.INTERNAL_SERVER_ERROR, "Erreur interne du serveur.")

        if methode != "GET":
            return self.erreur(HTTPStatus.METHOD_NOT_ALLOWED, "Méthode non autorisée.")
        if chemin in FICHIERS_STATIQUES:
            self.path = "/" + FICHIERS_STATIQUES[chemin]
            return super().do_GET()
        prefixe = f"/notes/{stockage.DOSSIER_PIECES_JOINTES}/"
        if chemin.startswith(prefixe):
            return self.piece_jointe(unquote(chemin[len(prefixe):]))
        return self.erreur(HTTPStatus.NOT_FOUND, "Introuvable.")

    def piece_jointe(self, nom):
        dossier = (self.index.racine / stockage.DOSSIER_PIECES_JOINTES).resolve()
        fichier = (dossier / nom).resolve()
        if fichier.parent != dossier or not fichier.is_file():
            return self.erreur(HTTPStatus.NOT_FOUND, "Pièce jointe introuvable.")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", self.guess_type(str(fichier)))
        self.send_header("Content-Length", str(fichier.stat().st_size))
        self.send_header("X-Content-Type-Options", "nosniff")
        # Un fichier joint (SVG, HTML…) ne doit jamais pouvoir exécuter de script ici.
        self.send_header("Content-Security-Policy", "sandbox; default-src 'none'; img-src data:; style-src 'unsafe-inline'; media-src 'self'")
        self.end_headers()
        with open(fichier, "rb") as f:
            shutil.copyfileobj(f, self.wfile)

    def recevoir_piece_jointe(self):
        # L'en-tête X-Nom-Fichier oblige, lui aussi, le navigateur à une
        # vérification CORS : un autre site ne peut pas déposer de fichier ici.
        nom_brut = self.headers.get("X-Nom-Fichier")
        if nom_brut is None:
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "En-tête X-Nom-Fichier attendu.")
        longueur = int(self.headers.get("Content-Length") or 0)
        if longueur <= 0:
            raise ErreurApi(HTTPStatus.BAD_REQUEST, "Fichier vide.")
        if longueur > TAILLE_MAX_PIECE_JOINTE:
            raise ErreurApi(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "Fichier trop gros (50 Mo au maximum).")
        nom = Path(unquote(nom_brut)).name.strip()
        type_mime = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        donnees = self.rfile.read(longueur)
        return self.index.ajouter_piece_jointe(donnees, nom, type_mime)

    def api(self, methode, chemin, requete):
        index = self.index
        morceaux = [unquote(m) for m in chemin.strip("/").split("/")]  # ["api", ...]
        route = morceaux[1] if len(morceaux) > 1 else ""
        cible = morceaux[2] if len(morceaux) > 2 else None
        action = morceaux[3] if len(morceaux) > 3 else None
        if len(morceaux) > 4:
            raise ErreurApi(HTTPStatus.NOT_FOUND, "Route inconnue.")

        if methode in ("GET", "PUT", "DELETE") or route == "corbeille":
            index.rafraichir()

        # --- recherche ---
        if route == "recherche" and methode == "GET" and cible is None:
            titres = requete.get("titres", ["0"])[0] == "1"
            return self.envoyer_json(HTTPStatus.OK, index.rechercher(requete.get("q", [""])[0], titres))

        # --- contenus (liens, graphe, notes apparentées : calculés dans le navigateur) ---
        if route == "contenus" and methode == "GET" and cible is None:
            return self.envoyer_json(HTTPStatus.OK, index.contenus())

        # --- notes ---
        if route == "notes" and action is None:
            if methode == "GET" and cible is None:
                return self.envoyer_json(HTTPStatus.OK, index.liste())
            if methode == "GET":
                note = index.complete(cible)
                if not note:
                    raise ErreurApi(HTTPStatus.NOT_FOUND, "Note introuvable.")
                return self.envoyer_json(HTTPStatus.OK, note)
            if methode == "POST" and cible is None:
                return self.envoyer_json(HTTPStatus.CREATED, index.creer(self.lire_json()))
            if methode == "PUT" and cible:
                note = index.modifier(cible, self.lire_json())
                if not note:
                    raise ErreurApi(HTTPStatus.NOT_FOUND, "Note introuvable.")
                return self.envoyer_json(HTTPStatus.OK, note)
            if methode == "DELETE" and cible:
                if not index.supprimer(cible):
                    raise ErreurApi(HTTPStatus.NOT_FOUND, "Note introuvable.")
                return self.envoyer_json(HTTPStatus.OK, {"ok": True})

        # --- versions précédentes d'une note (historique git) ---
        if route == "notes" and action == "versions" and methode == "GET" and cible:
            version = requete.get("v", [None])[0]
            resultat = index.versions(cible, version)
            if resultat is None:
                raise ErreurApi(HTTPStatus.NOT_FOUND, "Version introuvable.")
            return self.envoyer_json(HTTPStatus.OK, resultat)

        # --- carnets ---
        if route == "carnets" and action is None:
            if methode == "GET" and cible is None:
                return self.envoyer_json(HTTPStatus.OK, index.carnets())
            if methode == "POST" and cible is None:
                donnees = self.lire_json()
                return self.envoyer_json(HTTPStatus.CREATED, index.creer_carnet(donnees.get("nom", ""), donnees.get("pile")))
            if methode == "PUT" and cible:
                return self.envoyer_json(HTTPStatus.OK, index.renommer_carnet(cible, self.lire_json().get("nom", "")))
            if methode == "DELETE" and cible:
                return self.envoyer_json(HTTPStatus.OK, index.supprimer_carnet(cible))

        # --- piles ---
        if route == "piles" and cible is None and methode == "PUT":
            return self.envoyer_json(HTTPStatus.OK, index.remplacer_piles(self.lire_json().get("piles")))

        # --- corbeille ---
        if route == "corbeille":
            if methode == "GET" and cible is None:
                return self.envoyer_json(HTTPStatus.OK, index.liste_corbeille())
            if methode == "GET" and cible and action is None:
                note = index.note_corbeille(cible)
                if not note:
                    raise ErreurApi(HTTPStatus.NOT_FOUND, "Note introuvable dans la corbeille.")
                return self.envoyer_json(HTTPStatus.OK, note)
            if methode == "POST" and cible and action == "restaurer":
                self.lire_json()
                note = index.restaurer(cible)
                if not note:
                    raise ErreurApi(HTTPStatus.NOT_FOUND, "Note introuvable dans la corbeille.")
                return self.envoyer_json(HTTPStatus.OK, note)

        # --- pièces jointes ---
        if route == "pieces-jointes" and methode == "POST" and cible is None:
            return self.envoyer_json(HTTPStatus.CREATED, self.recevoir_piece_jointe())

        raise ErreurApi(HTTPStatus.NOT_FOUND, "Route inconnue.")

    def do_GET(self):
        self.traiter("GET")

    def do_HEAD(self):
        self.erreur(HTTPStatus.METHOD_NOT_ALLOWED, "Méthode non autorisée.")

    def do_POST(self):
        self.traiter("POST")

    def do_PUT(self):
        self.traiter("PUT")

    def do_DELETE(self):
        self.traiter("DELETE")


def main():
    parser = argparse.ArgumentParser(description="Serveur local de Carnet")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dossier", type=Path, default=stockage.RACINE_PAR_DEFAUT,
                        help="dossier des notes (par défaut : notes/)")
    args = parser.parse_args()

    racine = args.dossier.resolve()
    racine.mkdir(parents=True, exist_ok=True)
    Gestionnaire.index = Index(racine)
    Gestionnaire.index.rafraichir()

    serveur = ThreadingHTTPServer(("127.0.0.1", args.port), Gestionnaire)
    print(f"Carnet : http://localhost:{args.port}  ({len(Gestionnaire.index.notes)} notes dans {racine})", flush=True)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt.")


if __name__ == "__main__":
    main()
