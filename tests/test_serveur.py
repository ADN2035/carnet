"""L'API JSON du serveur local, et ses garde-fous."""

import unittest

from aide import AvecServeur


class Api(AvecServeur):
    def test_creer_modifier_chercher_supprimer_restaurer(self):
        code, note = self.appeler("POST", "/api/notes", {"titre": "Été à Lisbonne", "contenu": "Une idée", "carnet": "Voyages"})
        self.assertEqual(code, 201, note)
        self.assertTrue((self.notes / "Voyages").is_dir())

        code, note = self.appeler("PUT", f"/api/notes/{note['id']}", {"contenu": "Une idée de géométrie"})
        self.assertEqual(code, 200)
        code, resultats = self.appeler("GET", "/api/recherche?q=geometrie")
        self.assertEqual([r["id"] for r in resultats], [note["id"]], "la recherche ignore les accents")
        code, resultats = self.appeler("GET", "/api/recherche?q=ete&titres=1")
        self.assertEqual(len(resultats), 1)

        code, _ = self.appeler("DELETE", f"/api/notes/{note['id']}")
        self.assertEqual(code, 200)
        self.assertEqual(self.appeler("GET", "/api/notes")[1], [])
        corbeille = self.appeler("GET", "/api/corbeille")[1]
        self.assertEqual(len(corbeille), 1, "rien n'est effacé : la note est dans la corbeille")
        code, restauree = self.appeler("POST", f"/api/corbeille/{corbeille[0]['id']}/restaurer", {})
        self.assertIn(code, (200, 201))
        self.assertEqual(len(self.appeler("GET", "/api/notes")[1]), 1)

    def test_carnets_et_piles(self):
        self.appeler("POST", "/api/carnets", {"nom": "Lectures"})
        code, reponse = self.appeler("PUT", "/api/piles", {"piles": [{"nom": "Recherche", "carnets": ["Lectures"]}]})
        self.assertEqual(code, 200)
        carnets = self.appeler("GET", "/api/carnets")[1]
        self.assertEqual(carnets["piles"][0]["nom"], "Recherche")
        code, _ = self.appeler("PUT", "/api/carnets/Lectures", {"nom": "Livres"})
        self.assertEqual(code, 200)
        self.assertEqual(self.appeler("GET", "/api/carnets")[1]["piles"][0]["carnets"], ["Livres"])

    def test_modifie_inchange_sans_vraie_modification(self):
        _, note = self.appeler("POST", "/api/notes", {"titre": "Stable", "contenu": "x", "modifie": "2020-01-01T00:00:00Z"})
        self.appeler("PUT", f"/api/notes/{note['id']}", {"epingle": True})
        self.assertEqual(self.appeler("GET", f"/api/notes/{note['id']}")[1]["modifie"], "2020-01-01T00:00:00Z")


class GardeFous(AvecServeur):
    def test_hote_non_local_refuse(self):
        code, _ = self.appeler("GET", "/api/notes", entetes={"Host": "exemple.com"})
        self.assertEqual(code, 403)

    def test_ecriture_sans_json_refusee(self):
        code, _ = self.appeler("POST", "/api/notes", brut=b"titre=x", entetes={"Content-Type": "application/x-www-form-urlencoded"})
        self.assertEqual(code, 400)
        self.assertEqual(self.appeler("GET", "/api/notes")[1], [])

    def test_seuls_les_fichiers_de_l_app_sont_servis(self):
        self.assertEqual(self.appeler("GET", "/")[0], 200)
        for chemin in ("/serveur.py", "/notes/", "/../README.md", "/app/app.js", "/stockage.py"):
            self.assertEqual(self.appeler("GET", chemin)[0], 404, chemin)

    def test_piece_jointe_exige_l_entete(self):
        code, _ = self.appeler("POST", "/api/pieces-jointes", brut=b"abc", entetes={"Content-Type": "application/octet-stream"})
        self.assertNotEqual(code, 200)


if __name__ == "__main__":
    unittest.main()
