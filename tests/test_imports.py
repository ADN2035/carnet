"""Imports : Evernote (.enex), dossier Markdown (Obsidian, Notion), boîte de dépôt."""

import unittest

from aide import AvecDossier, lancer
import stockage

ENEX = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE en-export SYSTEM "http://xml.evernote.com/pub/evernote-export4.dtd">
<en-export export-date="20260101T000000Z" application="Evernote" version="10">
<note><title>Liste de courses</title><created>20250301T101500Z</created><updated>20250302T080000Z</updated>
<tag>maison</tag>
<content><![CDATA[<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE en-note SYSTEM "http://xml.evernote.com/pub/enml2.dtd">
<en-note><div><b>Pour samedi</b></div><ul><li>Pain</li><li>Café</li></ul><div><en-todo checked="true"/>Appeler Marc</div></en-note>]]></content>
</note>
</en-export>
"""


def toutes(racine):
    return {stockage.lire_note(racine, c)[0]["titre"]: stockage.lire_note(racine, c) for c in stockage.parcourir(racine)}


class Evernote(AvecDossier):
    def test_import_puis_reimport_sans_doublon(self):
        fichier = self.dossier / "Maison.enex"
        fichier.write_text(ENEX, encoding="utf-8")
        code, sortie, erreurs = lancer("import_evernote.py", fichier, "--dossier", self.notes)
        self.assertEqual(code, 0, erreurs)
        notes = toutes(self.notes)
        meta, contenu = notes["Liste de courses"]
        self.assertEqual(meta["carnet"], "Maison")
        self.assertEqual(meta["tags"], ["maison"])
        self.assertEqual(meta["cree"], "2025-03-01T10:15:00Z")
        self.assertIn("**Pour samedi**", contenu)
        self.assertIn("- Café", contenu)
        self.assertIn("- [x] Appeler Marc", contenu)
        lancer("import_evernote.py", fichier, "--dossier", self.notes)
        self.assertEqual(len(list(stockage.parcourir(self.notes))), 1)


class DossierMarkdown(AvecDossier):
    def test_obsidian_et_notion(self):
        source = self.dossier / "Coffre"
        (source / "Lectures").mkdir(parents=True)
        (source / ".obsidian").mkdir()
        (source / ".obsidian" / "app.json").write_text("{}")
        (source / "Lectures" / "Un livre.md").write_text("# Un livre\n\nVoir [[Une idée]].\n", encoding="utf-8")
        (source / "Une idée.md").write_text("---\ntags: [projet, essai]\n---\nTexte de l'idée.\n", encoding="utf-8")
        (source / "Page Notion 0123456789abcdef0123456789abcdef.md").write_text("Contenu Notion\n", encoding="utf-8")
        (source / "image.png").write_bytes(b"\x89PNG")

        code, sortie, erreurs = lancer("importer_markdown.py", source, "--notes", self.notes)
        self.assertEqual(code, 0, erreurs)
        notes = toutes(self.notes)
        self.assertEqual(set(notes), {"Un livre", "Une idée", "Page Notion"})
        self.assertEqual(notes["Un livre"][0]["carnet"], "Lectures")
        self.assertEqual(notes["Un livre"][1].strip(), "Voir [[Une idée]].", "le # Titre répété est retiré")
        self.assertEqual(notes["Une idée"][0]["carnet"], "Coffre")
        self.assertEqual(notes["Une idée"][0]["tags"], ["projet", "essai"])
        self.assertIn("1 .png", sortie)
        self.assertTrue((source / "Une idée.md").exists(), "les originaux restent en place")

        lancer("importer_markdown.py", source, "--notes", self.notes)
        self.assertEqual(len(list(stockage.parcourir(self.notes))), 3, "pas de doublon au deuxième import")

    def test_essai_n_ecrit_rien(self):
        source = self.dossier / "Export"
        source.mkdir()
        (source / "a.md").write_text("A\n")
        code, sortie, _ = lancer("importer_markdown.py", source, "--notes", self.notes, "--essai")
        self.assertEqual(code, 0)
        self.assertIn("1 notes seraient importées", sortie)
        self.assertEqual(list(stockage.parcourir(self.notes)), [])


class BoiteDeDepot(AvecDossier):
    def test_fichier_depose(self):
        depot = self.dossier / "depot"
        depot.mkdir()
        fichier = depot / "idee.txt"
        fichier.write_text("---\ntitle: Idée du soir\ncarnet: Idées\n---\nUne phrase.\n", encoding="utf-8")
        import os, time
        ancien = time.time() - 60
        os.utime(fichier, (ancien, ancien))
        code, _, erreurs = lancer("importer_depot.py", "--depot", depot, "--notes", self.notes)
        self.assertEqual(code, 0, erreurs)
        notes = toutes(self.notes)
        self.assertEqual(notes["Idée du soir"][0]["carnet"], "Idées")
        self.assertFalse(fichier.exists())
        self.assertTrue((depot / "_importés" / "idee.txt").exists(), "le fichier d'origine est rangé, pas effacé")


if __name__ == "__main__":
    unittest.main()
