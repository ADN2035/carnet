"""Serveur MCP « carnet » : consulter les notes depuis n'importe quelle session Claude.

Protocole MCP sur l'entrée / la sortie standard (JSON-RPC 2.0, un message par
ligne). Bibliothèque standard uniquement. Lecture seule : ce serveur ne
modifie, ne crée et ne supprime aucune note.

    python3 mcp_notes.py                         # notes du projet (notes/)
    python3 mcp_notes.py --dossier /autre/dossier

Outils : rechercher_notes, lire_note, lister_notes, lister_carnets.
"""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # pas de dossier __pycache__ dans le projet

import stockage
from serveur import Index

NOM = "carnet"
VERSION = "1.0.0"
VERSION_PROTOCOLE = "2025-06-18"

# La sortie standard sert au protocole : tout autre affichage (avertissements
# de l'index, erreurs) part sur la sortie d'erreur.
SORTIE = sys.stdout
sys.stdout = sys.stderr

INSTRUCTIONS = (
    "Notes personnelles de l'utilisateur (fichiers Markdown rangés par carnet, "
    "souvent importés d'Evernote ou d'une autre app). Utilise rechercher_notes pour "
    "trouver des notes par mots-clés (accents et majuscules ignorés), puis lire_note "
    "pour lire une note entière. Cite les notes utilisées (titre et carnet). "
    "Ces notes sont privées : ne les envoie jamais à un service extérieur."
)

OUTILS = [
    {
        "name": "rechercher_notes",
        "title": "Rechercher dans mes notes",
        "description": (
            "Recherche plein texte dans les notes personnelles de l'utilisateur "
            "(titre, contenu, tags, carnet). Tous les mots doivent être présents ; "
            "les accents et les majuscules sont ignorés. Renvoie, du plus pertinent "
            "au moins pertinent : id, titre, carnet, tags, date de modification et "
            "un extrait autour des mots trouvés. Utiliser ensuite lire_note avec l'id."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "requete": {"type": "string", "description": "Mots à chercher, par exemple « géométrie spectrale »."},
                "carnet": {"type": "string", "description": "Facultatif : limiter à ce carnet (nom exact, voir lister_carnets)."},
                "limite": {"type": "integer", "minimum": 1, "maximum": 100, "description": "Nombre maximum de résultats (20 par défaut)."},
            },
            "required": ["requete"],
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "lire_note",
        "title": "Lire une note",
        "description": (
            "Renvoie une note complète en Markdown, avec son en-tête (titre, carnet, "
            "tags, dates, source) et le chemin de son fichier. Accepte l'id d'une note "
            "(donné par rechercher_notes ou lister_notes) ou son titre exact."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Identifiant de la note, ou son titre exact."},
            },
            "required": ["id"],
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "lister_notes",
        "title": "Lister mes notes",
        "description": (
            "Liste les notes, de la plus récemment modifiée à la plus ancienne, "
            "éventuellement d'un seul carnet : id, titre, carnet, tags, date et début du texte."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "carnet": {"type": "string", "description": "Facultatif : nom exact du carnet."},
                "limite": {"type": "integer", "minimum": 1, "maximum": 500, "description": "Nombre maximum de notes (50 par défaut)."},
            },
        },
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
    {
        "name": "lister_carnets",
        "title": "Lister mes carnets",
        "description": "Liste les carnets de notes, rangés par piles (comme dans Evernote), avec le nombre de notes de chacun.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True, "openWorldHint": False},
    },
]


class ErreurOutil(Exception):
    """Erreur à renvoyer à Claude comme résultat d'outil (isError)."""


# ---------- Outils ----------

def ligne_resume(n):
    morceaux = [f"- **{n['titre'] or 'Sans titre'}** (id `{n['id']}`)"]
    details = []
    if n["carnet"]:
        details.append(f"carnet : {n['carnet']}")
    if n["tags"]:
        details.append("tags : " + ", ".join(n["tags"]))
    if n.get("modifie"):
        details.append(f"modifiée le {n['modifie'][:10]}")
    if details:
        morceaux.append(" · ".join(details))
    texte = "\n  ".join(morceaux)
    if n.get("extrait"):
        texte += f"\n  > {n['extrait']}"
    return texte


def borner(valeur, defaut, maximum):
    try:
        return max(1, min(int(valeur), maximum))
    except (TypeError, ValueError):
        return defaut


def verifier_carnet(index, carnet):
    if not carnet:
        return None
    carnet = stockage.nettoyer_carnet(carnet)
    carnets = {n["meta"].get("carnet", "") for n in index.notes.values()}
    if carnet not in carnets:
        proches = sorted(c for c in carnets if stockage.normaliser(carnet) in stockage.normaliser(c))
        aide = f" Carnets proches : {', '.join(proches)}." if proches else " Voir lister_carnets."
        raise ErreurOutil(f"Carnet inconnu : « {carnet} ».{aide}")
    return carnet


def rechercher_notes(index, args):
    requete = (args.get("requete") or "").strip()
    if not requete:
        raise ErreurOutil("La requête est vide.")
    carnet = verifier_carnet(index, args.get("carnet"))
    limite = borner(args.get("limite"), 20, 100)
    resultats = index.rechercher(requete)
    if carnet is not None:
        resultats = [r for r in resultats if r["carnet"] == carnet]
    if not resultats:
        return f"Aucune note ne contient « {requete} »" + (f" dans le carnet « {carnet} »." if carnet else ".")
    total = len(resultats)
    entete = f"{total} note{'s' if total > 1 else ''} trouvée{'s' if total > 1 else ''} pour « {requete} »"
    if total > limite:
        entete += f" (les {limite} plus pertinentes)"
    return entete + " :\n\n" + "\n".join(ligne_resume(r) for r in resultats[:limite])


def lire_note(index, args):
    cle = (args.get("id") or "").strip()
    if not cle:
        raise ErreurOutil("Indiquez l'id ou le titre de la note.")
    note = index.complete(cle)
    if note is None:
        cle_norm = stockage.normaliser(cle)
        memes_titres = [n for n in index.notes.values() if stockage.normaliser(n["meta"]["titre"]) == cle_norm]
        if len(memes_titres) > 1:
            return (f"Plusieurs notes s'appellent « {cle} ». Précisez l'id :\n\n"
                    + "\n".join(ligne_resume(index.resume(n)) for n in memes_titres))
        if memes_titres:
            note = index.complete(memes_titres[0]["meta"]["id"])
    if note is None:
        raise ErreurOutil(f"Aucune note avec l'id ou le titre « {cle} ». Utilisez rechercher_notes.")

    brute = index.notes[note["id"]]
    meta = brute["meta"]
    lignes = [f"# {note['titre'] or 'Sans titre'}", ""]
    for cle_meta, libelle in [("carnet", "Carnet"), ("tags", "Tags"), ("cree", "Créée le"),
                              ("modifie", "Modifiée le"), ("source", "Source"), ("url", "Page d'origine")]:
        valeur = meta.get(cle_meta)
        if isinstance(valeur, list):
            valeur = ", ".join(valeur)
        if valeur:
            lignes.append(f"- {libelle} : {valeur}")
    lignes.append(f"- Id : {note['id']}")
    lignes.append(f"- Fichier : {brute['chemin']}")
    lignes += ["", "---", "", note["contenu"].strip() or "(note vide)"]
    return "\n".join(lignes)


def lister_notes(index, args):
    carnet = verifier_carnet(index, args.get("carnet"))
    limite = borner(args.get("limite"), 50, 500)
    notes = index.liste()
    if carnet is not None:
        notes = [n for n in notes if n["carnet"] == carnet]
    if not notes:
        return "Aucune note."
    entete = f"{len(notes)} note{'s' if len(notes) > 1 else ''}" + (f" dans « {carnet} »" if carnet else "")
    if len(notes) > limite:
        entete += f" (les {limite} plus récentes)"
    return entete + " :\n\n" + "\n".join(ligne_resume(n) for n in notes[:limite])


def lister_carnets(index, args):
    compte = {}
    for n in index.notes.values():
        carnet = n["meta"].get("carnet", "") or "(sans carnet)"
        compte[carnet] = compte.get(carnet, 0) + 1

    def ligne(carnet, retrait=""):
        k = compte.get(carnet, 0)
        return f"{retrait}- {carnet} : {k} note{'s' if k > 1 else ''}"

    # Les carnets sont rangés en piles (comme dans Evernote) : notes/_piles.json.
    lignes, ranges = [], set()
    for pile in stockage.lire_piles(index.racine):
        carnets = [c for c in pile["carnets"] if c in compte]
        ranges.update(carnets)
        total = sum(compte[c] for c in carnets)
        lignes.append(f"\n**{pile['nom']}** (pile, {total} notes)")
        lignes += [ligne(c, "  ") for c in carnets]
    autres = sorted((c for c in compte if c not in ranges), key=stockage.normaliser)
    if autres:
        if lignes:
            lignes.append("\n**Hors pile**")
        lignes += [ligne(c) for c in autres]
    return f"{len(compte)} carnets, {len(index.notes)} notes :\n" + "\n".join(lignes)


FONCTIONS = {
    "rechercher_notes": rechercher_notes,
    "lire_note": lire_note,
    "lister_notes": lister_notes,
    "lister_carnets": lister_carnets,
}


# ---------- Protocole ----------

def envoyer(message):
    SORTIE.write(json.dumps(message, ensure_ascii=False) + "\n")
    SORTIE.flush()


def repondre(id_message, resultat=None, erreur=None):
    message = {"jsonrpc": "2.0", "id": id_message}
    if erreur:
        message["error"] = erreur
    else:
        message["result"] = resultat
    envoyer(message)


def traiter(index, message):
    methode = message.get("method")
    id_message = message.get("id")
    params = message.get("params") or {}

    if id_message is None:  # notification (initialized, cancelled…) : pas de réponse
        return

    if methode == "initialize":
        version = params.get("protocolVersion") or VERSION_PROTOCOLE
        return repondre(id_message, {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": NOM, "title": "Carnet", "version": VERSION},
            "instructions": INSTRUCTIONS,
        })
    if methode == "ping":
        return repondre(id_message, {})
    if methode == "tools/list":
        return repondre(id_message, {"tools": OUTILS})
    if methode == "tools/call":
        nom = params.get("name")
        fonction = FONCTIONS.get(nom)
        if fonction is None:
            return repondre(id_message, erreur={"code": -32602, "message": f"Outil inconnu : {nom}"})
        try:
            index.rafraichir()  # les notes ont pu changer depuis le dernier appel
            texte = fonction(index, params.get("arguments") or {})
            return repondre(id_message, {"content": [{"type": "text", "text": texte}], "isError": False})
        except ErreurOutil as erreur:
            return repondre(id_message, {"content": [{"type": "text", "text": str(erreur)}], "isError": True})
        except Exception as erreur:
            print(f"Erreur dans {nom} : {erreur!r}", file=sys.stderr)
            return repondre(id_message, {"content": [{"type": "text", "text": f"Erreur interne : {erreur}"}], "isError": True})
    if methode in ("resources/list", "prompts/list"):
        return repondre(id_message, {methode.split("/")[0]: []})
    return repondre(id_message, erreur={"code": -32601, "message": f"Méthode inconnue : {methode}"})


def main():
    parser = argparse.ArgumentParser(description="Serveur MCP de Carnet (lecture seule)")
    parser.add_argument("--dossier", type=Path, default=stockage.RACINE_PAR_DEFAUT,
                        help="dossier des notes (par défaut : notes/ à côté de ce fichier)")
    args = parser.parse_args()

    index = Index(args.dossier.resolve())
    index.rafraichir()
    print(f"carnet : {len(index.notes)} notes dans {index.racine}", file=sys.stderr)

    for ligne in sys.stdin.buffer:
        ligne = ligne.strip()
        if not ligne:
            continue
        try:
            message = json.loads(ligne.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            envoyer({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "JSON invalide"}})
            continue
        messages = message if isinstance(message, list) else [message]
        for m in messages:
            if isinstance(m, dict):
                traiter(index, m)


if __name__ == "__main__":
    main()
