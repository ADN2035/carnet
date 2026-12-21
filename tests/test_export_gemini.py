"""L'export pour Gemini : le carnet « Privé » et les identifiants ne sortent jamais."""

import unittest

from aide import AvecDossier, lancer
import stockage


def ecrire(racine, titre, carnet, contenu):
    meta = {"id": stockage.generer_id(), "titre": titre, "carnet": carnet, "tags": [],
            "cree": "2026-01-01T00:00:00Z", "modifie": "2026-01-01T00:00:00Z"}
    stockage.ecrire_atomique(stockage.chemin_pour(racine, meta), stockage.serialiser(meta, contenu))


class Export(AvecDossier):
    def test_exclusions(self):
        ecrire(self.notes, "Idée publique", "Idées", "Voir [[Code du coffre]] et [[Accès banque]].\n")
        ecrire(self.notes, "Code du coffre", "Privé", "1234\n")
        ecrire(self.notes, "Accès banque", "Idées", "identifiant : moi\nmot de passe : secret\n")
        sortie_dossier = self.dossier / "drive"
        code, _, erreurs = lancer("export_gemini.py", "--notes", self.notes, "--dossier", sortie_dossier)
        self.assertEqual(code, 0, erreurs)
        tout = "\n".join(f.read_text(encoding="utf-8") for f in sortie_dossier.rglob("*.md"))
        self.assertIn("Idée publique", tout)
        for interdit in ("1234", "secret", "Privé"):
            self.assertNotIn(interdit, tout)
        # Les notes exclues n'apparaissent dans aucune liste de liens calculée par l'export.
        for ligne in tout.splitlines():
            if ligne.lstrip("*- ").startswith(("Liens vers", "Cité par", "Notes apparentées")):
                self.assertNotIn("Code du coffre", ligne)
                self.assertNotIn("Accès banque", ligne)
        self.assertNotIn("## Code du coffre", tout)
        self.assertNotIn("## Accès banque", tout)

    def test_portrait(self):
        ecrire(self.notes, "Marcher pour penser", "Idées", "Les meilleures idées viennent en marchant. Faut-il marcher chaque matin ?\n")
        ecrire(self.notes, "Code du coffre", "Privé", "1234\n")
        sortie_dossier = self.dossier / "drive"
        code, _, erreurs = lancer("export_gemini.py", "--notes", self.notes, "--dossier", sortie_dossier)
        self.assertEqual(code, 0, erreurs)
        portrait = (sortie_dossier / "_portrait.md").read_text(encoding="utf-8")
        self.assertIn("# Portrait de ma pensée", portrait)
        self.assertIn("Faut-il marcher chaque matin ?", portrait)
        self.assertNotIn("coffre", portrait)
        self.assertIn("_portrait.md", (sortie_dossier / "_sommaire.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
