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
        self.assertNotIn("Cité par", tout.split("Code du coffre")[-1] if "Code du coffre" in tout else "")


if __name__ == "__main__":
    unittest.main()
