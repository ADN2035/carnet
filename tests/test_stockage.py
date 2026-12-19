"""Le format des notes sur disque : en-tête, noms de fichiers, carnets, piles."""

import unittest

from aide import AvecDossier
import stockage


class Format(unittest.TestCase):
    def test_aller_retour(self):
        meta = {"id": "3fa9c2d1", "titre": "Idées pour l'atelier", "carnet": "Travail",
                "tags": ["atelier", "formation"], "cree": "2021-03-14T10:22:00Z",
                "modifie": "2023-01-05T08:00:00Z", "url": "https://exemple.org/article"}
        texte = stockage.serialiser(meta, "Contenu en **Markdown**.\n")
        relu, contenu = stockage.analyser(texte)
        self.assertEqual(contenu, "Contenu en **Markdown**.\n")
        for cle in ("id", "titre", "carnet", "cree", "modifie", "url"):
            self.assertEqual(relu[cle], meta[cle])
        self.assertEqual(relu["tags"], ["atelier", "formation"])

    def test_titre_sur_une_ligne(self):
        texte = stockage.serialiser({"id": "1", "titre": "Deux\nlignes", "tags": []}, "")
        self.assertIn("titre: Deux lignes\n", texte)

    def test_slug_et_accents(self):
        self.assertEqual(stockage.slugifier("Idées : l'été !"), "idees-l-ete")
        self.assertEqual(stockage.normaliser("ÉTÉ"), stockage.normaliser("ete"))

    def test_carnet_sans_chemin(self):
        # Un nom de carnet ne peut pas sortir de notes/.
        self.assertNotIn("/", stockage.nettoyer_carnet("../../etc"))
        self.assertNotIn("..", stockage.nettoyer_carnet("../../etc").split("/"))


class Disque(AvecDossier):
    def test_chemin_et_lecture(self):
        meta = {"id": "abcd1234", "titre": "Une note", "carnet": "Lectures", "tags": [],
                "cree": "2026-01-01T00:00:00Z", "modifie": "2026-01-01T00:00:00Z"}
        chemin = stockage.chemin_pour(self.notes, meta)
        self.assertEqual(chemin.relative_to(self.notes).as_posix(), "Lectures/une-note-abcd1234.md")
        stockage.ecrire_atomique(chemin, stockage.serialiser(meta, "Bonjour\n"))
        relu, contenu = stockage.lire_note(self.notes, chemin)
        self.assertEqual((relu["titre"], contenu), ("Une note", "Bonjour\n"))

    def test_fichier_sans_entete(self):
        (self.notes / "Idées").mkdir()
        chemin = self.notes / "Idées" / "brouillon.md"
        chemin.write_text("# Mon brouillon\n\nDu texte.\n", encoding="utf-8")
        meta, _ = stockage.lire_note(self.notes, chemin)
        self.assertEqual(meta["titre"], "Mon brouillon")
        self.assertEqual(meta["carnet"], "Idées")

    def test_piles(self):
        stockage.ecrire_piles(self.notes, [{"nom": "Recherche", "carnets": ["Lectures", "lectures", "Idées"]},
                                          {"nom": "recherche", "carnets": ["Autre"]}])
        piles = stockage.lire_piles(self.notes)
        self.assertEqual(len(piles), 1)
        self.assertEqual(piles[0]["carnets"], ["Lectures", "Idées"])


if __name__ == "__main__":
    unittest.main()
