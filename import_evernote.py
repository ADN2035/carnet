"""Importe des exports Evernote (.enex) dans le dossier notes/.

    python3 import_evernote.py Travail.enex               # carnet « Travail »
    python3 import_evernote.py export.enex --carnet Perso
    python3 import_evernote.py ~/Exports-Evernote/        # tous les .enex du dossier
    python3 import_evernote.py Travail.enex --essai       # n'écrit rien

Le nom du carnet vient du nom du fichier (l'export .enex ne le contient pas).
Une note déjà importée (même titre, même date de création) est ignorée,
sauf avec --remplacer. Bibliothèque standard uniquement.
"""

import argparse
import base64
import hashlib
import mimetypes
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import stockage

EXTENSIONS = {
    "image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif", "image/webp": ".webp",
    "image/svg+xml": ".svg", "application/pdf": ".pdf", "audio/mpeg": ".mp3", "audio/wav": ".wav",
    "audio/x-m4a": ".m4a", "text/plain": ".txt", "text/html": ".html",
}

BLOCS = {"div", "p", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "table", "tr",
         "blockquote", "pre", "hr", "en-note", "body", "section", "article", "header", "footer",
         "center", "dl", "dt", "dd"}
VIDES = {"br", "hr", "img", "en-media", "en-todo", "input", "meta", "link", "col", "area", "wbr"}
IGNORES = {"style", "script", "head", "title", "object"}


# ---------- Arbre HTML minimal ----------

class Noeud:
    def __init__(self, balise, attributs=None, parent=None):
        self.balise = balise
        self.attributs = dict(attributs or [])
        self.parent = parent
        self.enfants = []  # Noeud ou str


class Lecteur(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = Noeud("racine")
        self.courant = self.racine

    def handle_starttag(self, balise, attributs):
        noeud = Noeud(balise, attributs, self.courant)
        self.courant.enfants.append(noeud)
        if balise not in VIDES:
            self.courant = noeud

    def handle_startendtag(self, balise, attributs):
        self.courant.enfants.append(Noeud(balise, attributs, self.courant))

    def handle_endtag(self, balise):
        noeud = self.courant
        while noeud is not self.racine and noeud.balise != balise:
            noeud = noeud.parent
        if noeud is not self.racine:  # balise fermante orpheline : ignorée
            self.courant = noeud.parent

    def handle_data(self, texte):
        self.courant.enfants.append(texte)


# ---------- Conversion ENML → Markdown ----------

class Convertisseur:
    def __init__(self, ressources, lien_ressource):
        self.ressources = ressources          # md5 -> infos de la pièce jointe
        self.lien_ressource = lien_ressource  # fonction(md5) -> texte Markdown
        self.utilisees = set()
        self.avertissements = []

    def convertir(self, enml):
        lecteur = Lecteur()
        lecteur.feed(enml)
        lecteur.close()
        markdown = self.blocs(lecteur.racine.enfants)
        return nettoyer(markdown)

    # --- blocs ---

    def blocs(self, enfants, profondeur_liste=0):
        """Rend une suite d'enfants où se mélangent texte et blocs."""
        morceaux, ligne = [], []

        def vider():
            texte = "".join(ligne).strip(" ")
            if texte.strip():
                morceaux.append(texte + "\n")
            ligne.clear()

        for enfant in enfants:
            if isinstance(enfant, Noeud) and (enfant.balise in BLOCS or est_bloc_code(enfant)):
                vider()
                morceaux.append(self.bloc(enfant, profondeur_liste))
            else:
                ligne.append(self.en_ligne(enfant))
        vider()
        return "".join(morceaux)

    def bloc(self, noeud, profondeur_liste):
        b = noeud.balise
        if b in IGNORES:
            return ""
        if est_bloc_code(noeud) or b == "pre":
            code = texte_brut(noeud).strip("\n")
            return f"\n```\n{code}\n```\n\n"
        if b in ("h1", "h2", "h3", "h4", "h5", "h6"):
            titre = self.en_ligne_enfants(noeud).strip()
            return f"\n{'#' * int(b[1])} {titre}\n\n" if titre else ""
        if b == "hr":
            return "\n---\n\n"
        if b in ("ul", "ol"):
            liste = self.liste(noeud, profondeur_liste)
            return "\n" + liste + "\n" if profondeur_liste == 0 else liste
        if b == "table":
            return self.tableau(noeud)
        if b == "blockquote":
            interieur = nettoyer(self.blocs(noeud.enfants)).strip("\n")
            return "\n" + "\n".join("> " + l if l else ">" for l in interieur.split("\n")) + "\n\n"
        interieur = self.blocs(noeud.enfants, profondeur_liste)
        if b == "p":
            return interieur.rstrip("\n") + "\n\n" if interieur.strip() else ""
        if b == "div" and not interieur.strip():
            # <div><br/></div> : ligne vide voulue par l'auteur
            return "\n" if any(isinstance(e, Noeud) and e.balise == "br" for e in noeud.enfants) else ""
        return interieur

    def liste(self, noeud, profondeur):
        style = noeud.attributs.get("style", "") or ""
        cases = "--en-todo:true" in style.replace(" ", "")
        numero = 1
        lignes = []
        for enfant in noeud.enfants:
            if not isinstance(enfant, Noeud):
                continue
            if enfant.balise in ("ul", "ol"):  # liste imbriquée hors d'un <li>
                lignes.append(self.liste(enfant, profondeur + 1))
                continue
            if enfant.balise != "li":
                continue
            if noeud.balise == "ol":
                puce = f"{numero}. "
                numero += 1
            else:
                puce = "- "
            if cases:
                coche = "--en-checked:true" in (enfant.attributs.get("style", "") or "").replace(" ", "")
                puce += "[x] " if coche else "[ ] "
            interieur = nettoyer(self.blocs(enfant.enfants, profondeur + 1)).strip("\n")
            retrait = "  " * profondeur
            sous_lignes = interieur.split("\n") if interieur else [""]
            premiere = retrait + puce + sous_lignes[0].lstrip()
            suite = []
            for l in sous_lignes[1:]:
                if not l.strip():
                    continue
                # les sous-listes ont déjà leur retrait ; le reste du texte est aligné sous la puce
                suite.append(l if re.match(r"\s*([-*]|\d+\.) ", l) else retrait + "  " + l.strip())
            lignes.append("\n".join([premiere] + suite) + "\n")
        return "".join(lignes)

    def tableau(self, noeud):
        rangees = []
        occupees = {}  # colonne -> nombre de rangées encore prises par un rowspan
        for tr in iterer(noeud, "tr"):
            cellules = [c for c in tr.enfants if isinstance(c, Noeud) and c.balise in ("td", "th")]
            rangee, colonne = [], 0
            for c in cellules:
                while occupees.get(colonne, 0) > 0:  # place prise par une cellule du dessus
                    rangee.append("")
                    occupees[colonne] -= 1
                    colonne += 1
                texte = re.sub(r"\s*\n\s*", " <br> ", nettoyer(self.blocs(c.enfants)).strip()).replace("|", "\\|")
                largeur_cellule = entier(c.attributs.get("colspan"))
                hauteur = entier(c.attributs.get("rowspan"))
                for k in range(largeur_cellule):
                    rangee.append(texte if k == 0 else "")
                    if hauteur > 1:
                        occupees[colonne] = hauteur - 1
                    colonne += 1
            while any(n > 0 for col, n in occupees.items() if col >= colonne):
                if occupees.get(colonne, 0) > 0:
                    occupees[colonne] -= 1
                rangee.append("")
                colonne += 1
            rangees.append(rangee)
        rangees = [r for r in rangees if any(c for c in r)]
        if not rangees:
            return ""
        largeur = max(len(r) for r in rangees)
        rangees = [r + [""] * (largeur - len(r)) for r in rangees]
        # Les colonnes vides (espacements de mise en page) sont retirées.
        pleines = [i for i in range(largeur) if any(r[i] for r in rangees)]
        rangees = [[r[i] for i in pleines] for r in rangees]
        largeur = len(pleines)
        lignes = ["| " + " | ".join(rangees[0]) + " |", "|" + " --- |" * largeur]
        lignes += ["| " + " | ".join(r) + " |" for r in rangees[1:]]
        return "\n" + "\n".join(lignes) + "\n\n"

    # --- en ligne ---

    def en_ligne_enfants(self, noeud):
        return "".join(self.en_ligne(e) for e in noeud.enfants)

    def en_ligne(self, noeud):
        if isinstance(noeud, str):
            return re.sub(r"[ \t\r\n\f\xa0]+", " ", noeud.replace("\xa0", " "))
        b = noeud.balise
        a = noeud.attributs
        if b in IGNORES:
            return ""
        if b == "br":
            return "\n"
        if b == "en-todo":
            return "- [x] " if (a.get("checked") or "").lower() == "true" else "- [ ] "
        if b == "en-media":
            return self.media(a.get("hash", ""))
        if b == "en-crypt":
            self.avertissements.append("contenu chiffré non importé")
            return "[contenu chiffré dans Evernote, non importé]"
        if b == "img":
            src = a.get("src") or ""
            if src.startswith("http"):
                return f"![{a.get('alt') or ''}]({src})"
            return ""
        if b in BLOCS or est_bloc_code(noeud):  # bloc dans un contexte en ligne
            return nettoyer(self.bloc(noeud, 0)).strip("\n") + "\n"

        texte = self.en_ligne_enfants(noeud)
        if not texte.strip():
            return texte
        if b in ("b", "strong"):
            return entourer(texte, "**")
        if b in ("i", "em"):
            return entourer(texte, "*")
        if b in ("s", "strike", "del"):
            return entourer(texte, "~~")
        if b == "code":
            return f"`{texte.strip()}`"
        if b == "a":
            href = (a.get("href") or "").strip()
            if not href or href.startswith(("javascript:", "evernote:")):
                return texte
            if texte.strip() == href:
                return f"<{href}>"
            return f"[{texte.strip()}]({href.replace(' ', '%20').replace(')', '%29')})"
        return texte  # span, font, u, sup, etc. : on garde le texte

    def media(self, md5):
        if md5 not in self.ressources:
            self.avertissements.append(f"pièce jointe introuvable ({md5[:8]})")
            return ""
        self.utilisees.add(md5)
        return self.lien_ressource(md5)


def entier(valeur, defaut=1):
    try:
        return max(1, min(int(valeur), 1000))
    except (TypeError, ValueError):
        return defaut


def est_bloc_code(noeud):
    style = (noeud.attributs.get("style") or "").replace(" ", "")
    return noeud.balise == "div" and "-en-codeblock:true" in style


def iterer(noeud, balise):
    for enfant in noeud.enfants:
        if isinstance(enfant, Noeud):
            if enfant.balise == balise:
                yield enfant
            elif enfant.balise != "table":  # ne pas descendre dans un tableau imbriqué
                yield from iterer(enfant, balise)


def texte_brut(noeud):
    morceaux = []
    for enfant in noeud.enfants:
        if isinstance(enfant, str):
            morceaux.append(enfant.replace("\xa0", " "))
        elif enfant.balise == "br":
            morceaux.append("\n")
        else:
            interieur = texte_brut(enfant)
            morceaux.append(interieur + ("\n" if enfant.balise in BLOCS and not interieur.endswith("\n") else ""))
    return "".join(morceaux)


def entourer(texte, marque):
    debut = texte[: len(texte) - len(texte.lstrip())]
    fin = texte[len(texte.rstrip()):]
    return f"{debut}{marque}{texte.strip()}{marque}{fin}"


def nettoyer(markdown):
    """Retire les espaces en trop, sans toucher aux blocs de code."""
    sortie, dans_code = [], False
    for ligne in markdown.split("\n"):
        if ligne.startswith("```"):
            dans_code = not dans_code
            sortie.append(ligne)
            continue
        if dans_code:
            sortie.append(ligne)
            continue
        ligne = ligne.rstrip()
        # un seul espace en début de ligne vient du HTML, pas d'un retrait voulu
        if re.match(r"^ \S", ligne):
            ligne = ligne[1:]
        sortie.append(ligne)
    texte = "\n".join(sortie)
    return re.sub(r"\n{3,}", "\n\n", texte)


# ---------- Lecture du fichier .enex ----------

def date_evernote(valeur):
    """20230105T080000Z -> 2023-01-05T08:00:00Z"""
    m = re.fullmatch(r"(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z?", (valeur or "").strip())
    if not m:
        return None
    a, mo, j, h, mi, s = m.groups()
    return f"{a}-{mo}-{j}T{h}:{mi}:{s}Z"


def texte_de(element, chemin):
    trouve = element.find(chemin)
    return (trouve.text or "").strip() if trouve is not None and trouve.text else ""


def lire_ressources(note):
    ressources = {}
    for res in note.findall("resource"):
        donnees_el = res.find("data")
        if donnees_el is None or not donnees_el.text:
            continue
        try:
            donnees = base64.b64decode(re.sub(r"\s+", "", donnees_el.text))
        except ValueError:
            continue
        md5 = hashlib.md5(donnees).hexdigest()
        mime = texte_de(res, "mime") or "application/octet-stream"
        nom = texte_de(res, "resource-attributes/file-name")
        extension = Path(nom).suffix.lower() if nom else ""
        # Un nom comme « .com.google.Chrome.0SAJjV » (fichier temporaire) n'a pas
        # de vraie extension : on la déduit alors du type du fichier.
        if extension not in EXTENSIONS.values() and extension not in mimetypes.types_map:
            extension = EXTENSIONS.get(mime) or mimetypes.guess_extension(mime) or ""
        if nom and nom.startswith("."):
            nom = ""
        ressources[md5] = {"donnees": donnees, "mime": mime, "nom": nom, "extension": extension}
    return ressources


def notes_enex(fichier):
    """Lit les notes une par une, sans charger tout le fichier en mémoire."""
    for _, element in ET.iterparse(fichier, events=("end",)):
        if element.tag == "note":
            yield element
            element.clear()


# ---------- Import ----------

class Importeur:
    def __init__(self, racine, essai=False, remplacer=False):
        self.racine = racine
        self.essai = essai
        self.remplacer = remplacer
        self.existantes = {}  # id -> chemin
        for chemin in stockage.parcourir(racine):
            try:
                meta, _ = stockage.lire_note(racine, chemin)
                self.existantes[meta["id"]] = chemin
            except (OSError, UnicodeDecodeError):
                pass
        self.ids_de_cet_import = set()
        self.stats = {"importees": 0, "remplacees": 0, "ignorees": 0, "pieces_jointes": 0, "erreurs": 0}
        self.problemes = []  # (titre, message)

    def importer_fichier(self, fichier, carnet):
        print(f"\n{fichier.name} → carnet « {carnet or 'sans carnet'} »")
        nombre = 0
        try:
            for note in notes_enex(fichier):
                nombre += 1
                try:
                    self.importer_note(note, carnet)
                except Exception as erreur:
                    titre = texte_de(note, "title") or "Sans titre"
                    self.stats["erreurs"] += 1
                    self.problemes.append((titre, f"non importée : {erreur!r}"))
        except ET.ParseError as erreur:
            self.stats["erreurs"] += 1
            self.problemes.append((fichier.name, f"fichier illisible : {erreur}"))
        print(f"  {nombre} notes lues")

    def importer_note(self, note, carnet):
        titre = stockage.une_ligne(texte_de(note, "title")) or "Sans titre"
        cree = date_evernote(texte_de(note, "created")) or stockage.maintenant_iso()
        modifie = date_evernote(texte_de(note, "updated")) or cree

        # Identifiant stable : réimporter le même export ne crée pas de doublon.
        graine, n = f"{titre}|{cree}", 1
        id_note = hashlib.sha1(graine.encode()).hexdigest()[:8]
        while id_note in self.ids_de_cet_import:
            n += 1
            id_note = hashlib.sha1(f"{graine}|{n}".encode()).hexdigest()[:8]
        self.ids_de_cet_import.add(id_note)

        deja = self.existantes.get(id_note)
        if deja and not self.remplacer:
            self.stats["ignorees"] += 1
            return

        meta = {
            "id": id_note,
            "titre": titre,
            "carnet": stockage.nettoyer_carnet(carnet),
            "tags": [t.text.strip() for t in note.findall("tag") if t.text and t.text.strip()],
            "cree": cree,
            "modifie": modifie,
            "source": "evernote",
        }
        url = texte_de(note, "note-attributes/source-url")
        if url:
            meta["url"] = url
        auteur = texte_de(note, "note-attributes/author")
        if auteur:
            meta["auteur"] = auteur

        chemin = stockage.chemin_pour(self.racine, meta)
        ressources = lire_ressources(note)
        dossier_pj = self.racine / stockage.DOSSIER_PIECES_JOINTES
        relatif_pj = Path("..") / stockage.DOSSIER_PIECES_JOINTES if meta["carnet"] else Path(stockage.DOSSIER_PIECES_JOINTES)

        def lien(md5):
            r = ressources[md5]
            chemin_pj = (relatif_pj / f"{md5}{r['extension']}").as_posix()
            nom = r["nom"] or f"pièce jointe{r['extension']}"
            prefixe = "!" if r["mime"].startswith("image/") else ""
            return f"{prefixe}[{nom}]({chemin_pj})"

        convertisseur = Convertisseur(ressources, lien)
        element_contenu = note.find("content")
        enml = element_contenu.text or "" if element_contenu is not None else ""
        try:
            contenu = convertisseur.convertir(enml)
        except Exception as erreur:  # conversion ratée : on garde au moins le texte
            texte = re.sub(r"<[^>]+>", " ", enml)
            contenu = re.sub(r"[ \t]+", " ", texte).strip()
            convertisseur.avertissements.append(f"mise en forme perdue ({erreur!r})")

        oubliees = [md5 for md5 in ressources if md5 not in convertisseur.utilisees]
        if oubliees:
            contenu = contenu.rstrip("\n") + "\n\n**Pièces jointes :**\n\n" + "".join(f"- {lien(m)}\n" for m in oubliees)

        for message in dict.fromkeys(convertisseur.avertissements):
            self.problemes.append((titre, message))

        if deja:
            self.stats["remplacees"] += 1
        else:
            self.stats["importees"] += 1
        self.stats["pieces_jointes"] += len(ressources)
        if self.essai:
            return

        for md5, r in ressources.items():
            destination = dossier_pj / f"{md5}{r['extension']}"
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(r["donnees"])
        stockage.ecrire_atomique(chemin, stockage.serialiser(meta, contenu.strip("\n")))
        if deja and deja != chemin and deja.exists():
            deja.unlink()
        self.existantes[id_note] = chemin

    def rapport(self):
        s = self.stats
        print("\n" + ("Essai : rien n'a été écrit.\n" if self.essai else ""))
        verbe = "seraient" if self.essai else "ont été"
        print(f"  {s['importees']} notes {verbe} importées")
        if s["remplacees"]:
            print(f"  {s['remplacees']} notes déjà présentes {verbe} remplacées")
        if s["ignorees"]:
            print(f"  {s['ignorees']} notes déjà présentes ignorées (utilisez --remplacer pour les réécrire)")
        print(f"  {s['pieces_jointes']} pièces jointes")
        if s["erreurs"]:
            print(f"  {s['erreurs']} erreurs")
        if self.problemes:
            print(f"\nÀ vérifier ({len(self.problemes)}) :")
            for titre, message in self.problemes[:100]:
                print(f"  - {titre} : {message}")
            if len(self.problemes) > 100:
                print(f"  … et {len(self.problemes) - 100} autres")


def main():
    parser = argparse.ArgumentParser(description="Importe des exports Evernote (.enex) dans Carnet.")
    parser.add_argument("chemins", nargs="+", type=Path, help="fichiers .enex ou dossiers qui en contiennent")
    parser.add_argument("--carnet", help="nom du carnet (par défaut : nom du fichier .enex)")
    parser.add_argument("--essai", action="store_true", help="ne rien écrire, seulement afficher le bilan")
    parser.add_argument("--remplacer", action="store_true", help="réécrire les notes déjà importées")
    parser.add_argument("--dossier", type=Path, default=stockage.RACINE_PAR_DEFAUT,
                        help="dossier des notes (par défaut : notes/)")
    args = parser.parse_args()

    fichiers = []
    for chemin in args.chemins:
        if chemin.is_dir():
            fichiers += sorted(chemin.glob("*.enex"))
        elif chemin.is_file():
            fichiers.append(chemin)
        else:
            print(f"Introuvable : {chemin}", file=sys.stderr)
    if not fichiers:
        sys.exit("Aucun fichier .enex à importer.")

    importeur = Importeur(args.dossier.resolve(), essai=args.essai, remplacer=args.remplacer)
    for fichier in fichiers:
        importeur.importer_fichier(fichier, args.carnet if args.carnet is not None else fichier.stem)
    importeur.rapport()


if __name__ == "__main__":
    main()
