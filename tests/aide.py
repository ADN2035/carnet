"""Outils partagés par les tests : un dossier de notes temporaire, un serveur local."""

import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

PROJET = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJET))
sys.dont_write_bytecode = True

import serveur  # noqa: E402


def lancer(script, *arguments):
    """Lance un script du projet ; renvoie (code, sortie, erreurs)."""
    resultat = subprocess.run([sys.executable, "-B", str(PROJET / script), *map(str, arguments)],
                              capture_output=True, text=True, timeout=60)
    return resultat.returncode, resultat.stdout, resultat.stderr


class AvecDossier(unittest.TestCase):
    """Chaque test a son propre dossier temporaire, effacé à la fin."""

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.dossier = Path(self._temp.name)
        self.notes = self.dossier / "notes"
        self.notes.mkdir()

    def tearDown(self):
        self._temp.cleanup()


class AvecServeur(AvecDossier):
    """Un vrai serveur Carnet sur un port libre, avec un dossier de notes vide."""

    def setUp(self):
        super().setUp()
        serveur.Gestionnaire.index = serveur.Index(self.notes)
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), serveur.Gestionnaire)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        super().tearDown()

    def appeler(self, methode, chemin, corps=None, entetes=None, brut=None):
        """(code, réponse JSON ou texte)."""
        donnees = brut if brut is not None else (json.dumps(corps).encode() if corps is not None else None)
        requete = urllib.request.Request(self.base + chemin, data=donnees, method=methode)
        if corps is not None:
            requete.add_header("Content-Type", "application/json")
        for cle, valeur in (entetes or {}).items():
            requete.add_header(cle, valeur)
        try:
            with urllib.request.urlopen(requete, timeout=10) as reponse:
                code, texte = reponse.status, reponse.read().decode()
        except urllib.error.HTTPError as erreur:
            code, texte = erreur.code, erreur.read().decode()
        try:
            return code, json.loads(texte)
        except ValueError:
            return code, texte
