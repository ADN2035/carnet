"""Chaque texte de l'interface qui passe par la traduction a sa version anglaise dans app/langue.js."""

import re
import unittest
from html.parser import HTMLParser

from aide import PROJET

APP = PROJET / "app"
# Valeurs de code comparées dans un ternaire (theme === 'auto'…), ou valeur par défaut : pas des textes à traduire.
VALEURS_DE_CODE = {"auto", "modele", "toutes", "Image"}
# Une chaîne JavaScript entre '…' ou "…", avec ses échappements.
CHAINE = r"""'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)\""""


def dictionnaire():
    texte = (APP / "langue.js").read_text(encoding="utf-8")
    corps = texte[texte.index("const EN = {"):texte.index("\n  };")]
    cles = set()
    for ligne in corps.splitlines():
        m = re.match(r"\s*(?:" + CHAINE + r")\s*:", ligne)
        if m:
            cles.add(decoder(m.group(1) if m.group(1) is not None else m.group(2)))
    return cles


def decoder(chaine):
    return re.sub(r"\\(.)", r"\1", chaine)


def appels():
    """Les textes littéraux passés à tx(), txn() ou Langue.t(), avec leur fichier."""
    trouves = []
    for nom in ["app.js", "editeur.js", "markdown.js", "depot-github.js", "atelier.js"]:
        texte = (APP / nom).read_text(encoding="utf-8")
        # Recherche en avant (largeur nulle) : chaque appel est trouvé, même s'il suit un autre appel dans la même instruction.
        for m in re.finditer(r"(?=\b(tx|txn|Langue\.t|Langue\.tn)\(([^;]*))", texte):
            debut = m.group(2)
            if m.group(1) in ("txn", "Langue.tn"):
                debut = debut.split(",", 1)[1] if "," in debut else ""
            # Tous les littéraux directement passés (y compris dans un ternaire), jusqu'à la fin de l'appel.
            profondeur, fin = 1, len(debut)
            for i, c in enumerate(debut):
                profondeur += {"(": 1, ")": -1}.get(c, 0)
                if profondeur == 0:
                    fin = i
                    break
            for c in re.finditer(CHAINE, debut[:fin]):
                valeur = decoder(c.group(1) if c.group(1) is not None else c.group(2))
                if re.search(r"[A-Za-zÀ-ÿ]", valeur):
                    trouves.append((nom, valeur))
    return trouves


class Traductions(unittest.TestCase):
    def test_textes_du_code(self):
        cles = dictionnaire()
        manquants = sorted({f"{nom} : {v}" for nom, v in appels() if v not in cles and v not in VALEURS_DE_CODE})
        self.assertEqual(manquants, [], "textes sans traduction anglaise")

    def test_textes_de_la_page(self):
        cles = dictionnaire()
        vus = []

        class Lecteur(HTMLParser):
            def __init__(self):
                super().__init__()
                self.pile = []

            def handle_starttag(self, balise, attributs):
                attributs = dict(attributs)
                self.pile.append(attributs.get("translate") == "no" or balise in ("script", "style", "title", "kbd", "symbol"))
                for cle in ("title", "aria-label", "placeholder"):
                    valeur = attributs.get(cle)
                    if valeur and re.search(r"[a-zé]", valeur) and not valeur.startswith("github_pat"):
                        vus.append(valeur)

            def handle_endtag(self, balise):
                if self.pile:
                    self.pile.pop()

            def handle_data(self, donnees):
                texte = donnees.strip()
                if texte and not any(self.pile) and re.search(r"[A-Za-zÀ-ÿ]{2}", texte):
                    vus.append(texte)

        Lecteur().feed((APP / "index.html").read_text(encoding="utf-8"))
        manquants = sorted({v for v in vus if v not in cles})
        self.assertEqual(manquants, [], "textes de index.html sans traduction anglaise")


if __name__ == "__main__":
    unittest.main()
