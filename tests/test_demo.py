"""Les notes d'exemple de la démo : à jour, lisibles, et leurs liens mènent quelque part."""

import json
import re
import unittest

from aide import PROJET, lancer
import stockage

DEMOS = [PROJET / "demo" / "notes", PROJET / "demo" / "notes-en"]


class Demo(unittest.TestCase):
    def test_demo_json_a_jour(self):
        code, _, erreurs = lancer("scripts/construire_demo.py", "--verifier")
        self.assertEqual(code, 0, erreurs)

    def test_liens_valables(self):
        for demo in DEMOS:
            with self.subTest(demo=demo.name):
                self.verifier_liens(demo)

    def verifier_liens(self, DEMO):
        titres = {}
        for chemin in stockage.parcourir(DEMO):
            meta, contenu = stockage.lire_note(DEMO, chemin)
            titres[meta["titre"].casefold()] = contenu
        self.assertGreaterEqual(len(titres), 15)
        for contenu in titres.values():
            # Comme dans l'app, rien n'est cherché dans le code (`…` et blocs ```).
            texte = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", contenu, flags=re.S))
            for cible in re.findall(r"!?\[\[([^\]|#]+)", texte):
                self.assertIn(cible.strip().casefold(), titres, f"lien vers une note absente : {cible}")

    def test_piles_connues(self):
        for DEMO in DEMOS:
            self.verifier_piles(DEMO)

    def test_memes_notes_dans_les_deux_langues(self):
        nombres = [len(list(stockage.parcourir(d))) for d in DEMOS]
        self.assertEqual(nombres[0], nombres[1])

    def verifier_piles(self, DEMO):
        piles = json.loads((DEMO / "_piles.json").read_text(encoding="utf-8"))["piles"]
        carnets = {d.name for d in DEMO.iterdir() if d.is_dir()}
        for pile in piles:
            for carnet in pile["carnets"]:
                self.assertIn(carnet, carnets)


if __name__ == "__main__":
    unittest.main()
