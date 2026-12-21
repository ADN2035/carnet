"""Export « Carnet pour Gemini » : une copie des notes, en lecture seule, dans Google Drive.

Gemini (NotebookLM, ou l'app Gemini avec @Google Drive) lit cette copie pour connaître
le contexte de l'utilisateur. Les vraies notes restent dans notes/ : rien n'y est écrit.

- Un fichier Markdown par carnet (« <Pile> - <Carnet>.md ») et un _sommaire.md.
- Chaque note garde son contenu et ses [[liens]], avec en clair : carnet, pile, tags, dates,
  liens vers d'autres notes, rétroliens et notes apparentées (mêmes règles que liens.js).
- Exclus : le carnet « Privé » et toute note qui ressemble à des identifiants.
  Leur liste reste sur l'ordinateur (~/Library/Logs), jamais dans le Drive.
- Un fichier n'est réécrit que si son texte change ; un carnet disparu va dans _anciens/.

    python3 export_gemini.py --essai          # montre ce qui serait écrit, n'écrit rien
    python3 export_gemini.py                  # écrit dans Google Drive (s'il est installé)
    python3 export_gemini.py --dossier <dir>  # autre destination (tests)
"""

import argparse
import math
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import stockage  # noqa: E402
from serveur import Index  # noqa: E402

NOM_DOSSIER = "Carnet pour Gemini"
CARNETS_EXCLUS = {"privé", "prive"}  # jamais exportés, pas même leurs titres
CARNET_MODELES = "modèles"
JOURNAL = Path.home() / "Library" / "Logs" / "carnet-export-gemini.log"
LISTE_EXCLUES = Path.home() / "Library" / "Logs" / "carnet-export-gemini-exclues.txt"

# Notes d'identifiants : par le titre ou par le contenu (comparés sans accents ni majuscules).
RE_TITRE_SENSIBLE = re.compile(r"credential|mot de passe|password|code de confirmation|identifiants?\b")
# Un mot de passe mentionné (« changer le mot de passe ») ne compte pas : il faut « mot de passe : … ».
RE_CONTENU_SENSIBLE = re.compile(r"(mot de passe|password|passwd|\bmdp|identifiant|\blogin|\bpwd|nom d.utilisateur|username)\s*[:=]")

# ---------- Règles de liens.js (à garder identiques) ----------

RE_LIEN = re.compile(r"(!?)\[\[([^\[\]|\n]+?)(?:\|([^\[\]\n]*))?\]\]")
MAX_APPARENTEES = 5
SEUIL_APPARENTEES = 0.12
MOTS_VIDES = set("""
    alors au aucun aussi autre autres avant avec avoir bon car ce cela ces cet cette ceux chaque ci comme comment dans
    de des du dedans dehors depuis devrait doit donc dos debut elle elles en encore est et etaient etait etant etc ete
    etre eu fait faire fais faut fois font hors ici il ils je juste la le les leur leurs lui ma mais me meme mes moi
    moins mon mot ne ni nos notre nous on ont ou par parce pas peu peut plupart plus pour pourquoi quand que quel quelle
    quelles quels qui quoi sa sans se ses seulement si sien son sont sous soit sur ta tandis tellement tels tes ton tous
    tout toute toutes tres trop tu un une unes uns vos votre vous vu ca ici la-bas lors leur avoir ayant aux celle celles
    celui chez dont elle-meme entre jusqu jusque lorsque malgre memes nul parmi pendant puis quoique selon sera seront
    serait sauf toi vers voici voila y a ai as avons avez aura auront aurait sont suis es sommes etes etait
    fait faire faites peut peuvent pouvoir veux veut vouloir dois doivent bien tres beaucoup chose choses
    the and for with that this from are was you your not but have has can will what when how
    an of to in at by is it its be been being or if then than so we our they them their he she his her my do does did
    into about over after before more most some any all also only very there here which who whom why were would could should
    https http www com org html note notes jpg png pdf pieces jointes
""".split())


def sans_accents(texte):
    return re.sub(r"[̀-ͯ]", "", unicodedata.normalize("NFD", texte or "")).lower()


def cle(titre):
    return unicodedata.normalize("NFC", (titre or "").split("#")[0]).strip().lower()


def sans_code(texte):
    texte = re.sub(r"```[\s\S]*?(```|$)", lambda m: " " * len(m.group(0)), texte)
    return re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), texte)


def extraire(texte):
    return [m.group(2).strip() for m in RE_LIEN.finditer(sans_code(texte or ""))]


def mots(texte):
    propre = re.sub(r"https?://\S+", " ", sans_accents(texte))
    propre = re.sub(r"_pieces-jointes/\S+", " ", propre)
    return re.findall(r"[a-z][a-z0-9]{2,}", propre)


def calculer_apparentees(notes):
    """TF-IDF + cosinus, comme calculerApparentees() dans liens.js."""
    vecteurs, df = {}, {}
    for n in notes.values():
        if cle(n["carnet"]) == CARNET_MODELES:
            continue
        tf = {}

        def ajouter(m, poids):
            if m in MOTS_VIDES or m.isdigit():
                return
            tf[m] = tf.get(m, 0) + poids

        for m in mots(n["titre"]):
            ajouter(m, 3)
        for t in n["tags"]:
            for m in mots(t):
                ajouter(m, 3)
        for m in mots(n["contenu"]):
            ajouter(m, 1)
        if len(tf) < 3:
            continue
        vecteurs[n["id"]] = tf
        for m in tf:
            df[m] = df.get(m, 0) + 1

    total = len(vecteurs)
    max_df = max(3, total * 0.25)
    index, ponderes = {}, {}
    for id_note, tf in vecteurs.items():
        v, norme = {}, 0.0
        for m, f in tf.items():
            d = df[m]
            if d < 2 or d > max_df:
                continue
            poids = (1 + math.log(f)) * math.log(total / d)
            v[m] = poids
            norme += poids * poids
        norme = math.sqrt(norme)
        if not norme:
            continue
        for m in v:
            v[m] /= norme
            index.setdefault(m, []).append((id_note, v[m]))
        ponderes[id_note] = v

    resultat = {}
    for id_note, v in ponderes.items():
        scores = {}
        for m, w in v.items():
            for autre, w2 in index[m]:
                if autre != id_note:
                    scores[autre] = scores.get(autre, 0) + w * w2
        meilleurs = sorted(((a, s) for a, s in scores.items() if s >= SEUIL_APPARENTEES), key=lambda x: -x[1])
        resultat[id_note] = [a for a, _ in meilleurs[:MAX_APPARENTEES]]
    return resultat


# ---------- Préparation ----------

def est_sensible(note):
    if RE_TITRE_SENSIBLE.search(sans_accents(note["titre"])):
        return True
    return bool(RE_CONTENU_SENSIBLE.search(sans_accents(note["contenu"])))


def charger(racine):
    """Les notes à exporter (dans l'ordre de /api/notes) et les titres exclus."""
    index = Index(racine)
    index.rafraichir()
    notes, exclues = {}, []
    for r in index.liste():
        n = {"id": r["id"], "titre": r["titre"] or "Sans titre", "carnet": r["carnet"] or "",
             "tags": r["tags"] or [], "cree": r["cree"] or "", "modifie": r["modifie"] or "",
             "url": r["url"] or "", "stade": r.get("stade") or "", "contenu": index.notes[r["id"]]["contenu"]}
        if cle(n["carnet"]) in CARNETS_EXCLUS:
            continue  # carnet entier exclu : rien n'en sort, pas même les titres
        if est_sensible(n):
            exclues.append(f"{n['carnet'] or 'Sans carnet'} › {n['titre']}")
            continue
        notes[n["id"]] = n
    return notes, sorted(exclues), stockage.lire_piles(racine)


def relier(notes):
    """Liens sortants, rétroliens et apparentées, calculés sur les seules notes exportées."""
    par_titre = {}
    for n in sorted(notes.values(), key=lambda n: n["modifie"]):
        par_titre[cle(n["titre"])] = n["id"]
    sortants, entrants = {}, {}
    for n in notes.values():
        cibles = []
        for c in extraire(n["contenu"]):
            cible = par_titre.get(cle(c))
            if cible and cible != n["id"] and cible not in cibles:
                cibles.append(cible)
        sortants[n["id"]] = cibles
        for c in cibles:
            entrants.setdefault(c, [])
            if n["id"] not in entrants[c]:
                entrants[c].append(n["id"])
    brutes = calculer_apparentees(notes)
    apparentees = {}
    for id_note, liste in brutes.items():
        relies = set(sortants.get(id_note, [])) | set(entrants.get(id_note, []))
        apparentees[id_note] = [a for a in liste if a not in relies]
    return sortants, entrants, apparentees


def pile_de(carnet, piles):
    k = unicodedata.normalize("NFC", carnet).casefold()
    for p in piles:
        if any(unicodedata.normalize("NFC", c).casefold() == k for c in p["carnets"]):
            return p["nom"]
    return ""


def nom_fichier(pile, carnet):
    nom = f"{pile or 'Hors pile'} - {carnet or 'Sans carnet'}"
    nom = re.sub(r'[/\\:*?"<>|]', "-", unicodedata.normalize("NFC", nom)).strip(" .")
    return nom + ".md"


def contenu_exporte(texte):
    """Le contenu tel quel, sauf : titres décalés de deux niveaux (la note est un ## du fichier),
    images remplacées par leur texte, liens vers des pièces jointes réduits à leur texte."""
    lignes, dans_code = [], False
    for ligne in texte.split("\n"):
        if ligne.lstrip().startswith("```"):
            dans_code = not dans_code
        elif not dans_code:
            m = re.match(r"^(#{1,6})(\s+.*)$", ligne)
            if m:
                ligne = "#" * min(6, len(m.group(1)) + 2) + m.group(2)
            ligne = re.sub(r"!\[([^\]]*)\]\([^)]*\)", lambda m: f"[image : {m.group(1)}]" if m.group(1).strip() else "[image]", ligne)
            ligne = re.sub(r"\[([^\]]*)\]\((?:\.\./)?(?:notes/)?_pieces-jointes/[^)]*\)", lambda m: f"[pièce jointe : {m.group(1)}]", ligne)
        lignes.append(ligne)
    return "\n".join(lignes).strip()


def lien(titre):
    """[[Titre]], ou « Titre » si le titre contient des caractères qui casseraient le lien."""
    return f"« {titre} »" if re.search(r"[\[\]|#]", titre) else f"[[{titre}]]"


def liste_liens(ids, notes):
    return ", ".join(lien(notes[i]["titre"]) for i in ids)


def bloc_note(n, pile, notes, sortants, entrants, apparentees):
    infos = [f"Carnet : {n['carnet'] or 'Sans carnet'}", f"Pile : {pile or 'hors pile'}"]
    if n["tags"]:
        infos.append("Tags : " + ", ".join(n["tags"]))
    if n["cree"]:
        infos.append("Créée le " + n["cree"][:10])
    if n["modifie"]:
        infos.append("modifiée le " + n["modifie"][:10])
    if n["url"]:
        infos.append("Page d'origine : " + n["url"])
    infos.append("id " + n["id"])
    parties = [f"## {n['titre']}", "*" + " · ".join(infos) + "*", ""]
    corps = contenu_exporte(n["contenu"])
    parties.append(corps if corps else "*(note vide : seulement un titre)*")
    liens = []
    if sortants.get(n["id"]):
        liens.append("Liens vers : " + liste_liens(sortants[n["id"]], notes))
    if entrants.get(n["id"]):
        liens.append("Cité par : " + liste_liens(sorted(entrants[n["id"]], key=lambda i: notes[i]["titre"]), notes))
    if apparentees.get(n["id"]):
        liens.append("Notes apparentées : " + liste_liens(apparentees[n["id"]], notes))
    if liens:
        parties += ["", "> " + "  \n> ".join(liens)]
    return "\n".join(parties)


# ---------- Le portrait : qui écrit ces notes, ce qui l'occupe, ses mots ----------

MOIS_COURTS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")
RE_NOM_PROPRE = re.compile(r"(^|[.!?…:\n]\s*|\s)([A-ZÀ-ÖØ-Ý][A-Za-zÀ-ÖØ-öø-ÿ’'-]{3,})", re.M)
RE_QUESTION = re.compile(r"[^.!?|\n]{22,160}\?")
# Mots trop courants pour dire quelque chose d'une personne (en plus des mots vides des liens).
MOTS_COURANTS = set(sans_accents(m) for m in """
    temps gens monde voir apres toujours dire faire partie vraiment jour jours deux trois premiere premier
    savoir besoin chose choses fois peut peux veux veut dois doit faut aussi encore autre autres chaque
    quand comment pourquoi alors donc ainsi bien mieux tout tous toute toutes rien moins plus tres trop
    personne personnes exemple niveau maniere facon point points idee idees note notes faire fait faits
    janvier fevrier mars avril juin juillet aout septembre octobre novembre decembre
    lundi mardi mercredi jeudi vendredi samedi dimanche resume focus saint business termine
    deja aujourd lorsqu jamais grand grande titre deuxieme passe aide donner prendre mettre aller venir
    time people world thing things make made want need also still even really first second one two
""".split())


def _date(iso):
    try:
        return datetime.fromisoformat((iso or "").replace("Z", "+00:00"))
    except ValueError:
        return None


def portrait(notes, sortants, entrants, maintenant=None):
    """_portrait.md : un résumé, calculé sur les notes exportées, de ce qui occupe l'utilisateur et de ses mots.
    Rien n'est inventé : des comptes de mots, des titres et des phrases tirées des notes."""
    maintenant = maintenant or datetime.now(timezone.utc)
    liste = [n for n in notes.values() if cle(n["carnet"]) != CARNET_MODELES]
    total = len(liste) or 1
    formes = {}                 # mot sans accents → { forme d'origine : nombre }
    df = {}
    mots_par_note = {}
    for n in liste:
        texte = f"{n['titre']} {n['contenu']}"
        for brut in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ][A-Za-zÀ-ÖØ-öø-ÿ0-9]{2,}", texte):
            m = sans_accents(brut)
            formes.setdefault(m, {})
            forme = brut.lower()
            formes[m][forme] = formes[m].get(forme, 0) + 1
        vus = {m for m in mots(texte) if len(m) >= 4 and m not in MOTS_VIDES and m not in MOTS_COURANTS and not m.isdigit()}
        mots_par_note[n["id"]] = vus
        for m in vus:
            df[m] = df.get(m, 0) + 1
    lisible = lambda m: max(formes.get(m, {m: 1}).items(), key=lambda x: x[1])[0]
    idf = lambda m: math.log(total / df[m])
    plafond = max(3, total * 0.25)

    def recentes(jours):
        return [n for n in liste if (_date(n["modifie"]) or _date(n["cree"]) or maintenant) >= maintenant - timedelta(days=jours)]

    lignes = [
        "# Portrait de ma pensée",
        "",
        f"*Calculé automatiquement à partir des notes le {maintenant.day} {MOIS_COURTS[maintenant.month - 1]} {maintenant.year}. "
        "À lire en premier : ce qui occupe l'auteur de ces notes, ses thèmes de fond, ses projets et ses mots à lui. "
        "Ce ne sont que des comptes de mots, des titres et des phrases tirés des notes : rien n'est interprété.*",
    ]

    # Ce qui m'occupe en ce moment
    r30 = recentes(30)
    lignes += ["", "## Ce qui m'occupe en ce moment (30 derniers jours)", ""]
    if r30:
        compte = {}
        for n in r30:
            for m in mots_par_note[n["id"]]:
                compte[m] = compte.get(m, 0) + 1
        termes = sorted((m for m, c in compte.items() if c >= 2 and df[m] <= plafond), key=lambda m: -compte[m] * idf(m))[:15]
        lignes.append(f"- {len(r30)} note{'s' if len(r30) > 1 else ''} créée{'s' if len(r30) > 1 else ''} ou reprise{'s' if len(r30) > 1 else ''}.")
        if termes:
            lignes.append("- Les mots qui reviennent : " + ", ".join(lisible(m) for m in termes) + ".")
        dernieres = sorted(r30, key=lambda n: n["modifie"], reverse=True)[:12]
        lignes.append("- Les dernières : " + ", ".join(lien(n["titre"]) for n in dernieres) + ".")
    else:
        lignes.append("- Aucune note ces 30 derniers jours.")

    # Thèmes de fond
    fond = sorted((m for m in df if 3 <= df[m] <= plafond), key=lambda m: -df[m] * idf(m))[:20]
    if fond:
        lignes += ["", "## Mes thèmes de fond", "",
                   "Les mots qui traversent le plus de notes (sans les mots courants) : " + ", ".join(lisible(m) for m in fond) + "."]

    # Projets et chantiers
    lignes += ["", "## Mes projets et mes chantiers", ""]
    actifs = {}
    for n in recentes(90):
        actifs[n["carnet"] or "Sans carnet"] = actifs.get(n["carnet"] or "Sans carnet", 0) + 1
    if actifs:
        lignes.append("- Les carnets les plus actifs (90 jours) : " + ", ".join(
            f"{c} ({k})" for c, k in sorted(actifs.items(), key=lambda x: -x[1])[:8]) + ".")
    for stade, nom in (("projet", "Projets"), ("pousse", "Idées qui poussent"), ("graine", "Graines (idées récentes à faire mûrir)")):
        avec = sorted((n for n in liste if n.get("stade") == stade), key=lambda n: n["modifie"], reverse=True)[:12]
        if avec:
            lignes.append(f"- {nom} : " + ", ".join(lien(n["titre"]) for n in avec) + ".")

    # Idées centrales
    # (sans les sommaires ni les revues, qui relient par construction)
    degre = {n["id"]: len(set(sortants.get(n["id"], [])) | set(entrants.get(n["id"], []))) for n in liste}
    idees = [n for n in liste if cle(n["carnet"]) != "sommaires" and "revue" not in n["tags"]]
    centrales = [n for n in sorted(idees, key=lambda n: -degre[n["id"]]) if degre[n["id"]] >= 2][:12]
    if centrales:
        lignes += ["", "## Mes idées centrales (les notes les plus reliées)", ""]
        lignes += [f"- {lien(n['titre'])} : {degre[n['id']]} liens" for n in centrales]

    # Mots à moi : noms écrits avec une majuscule au milieu d'une phrase
    majuscule, notes_du_nom = {}, {}
    for n in liste:
        for m in RE_NOM_PROPRE.finditer(n["contenu"]):
            if not m.group(1).strip(" \t") == "" or not m.group(1):
                continue
            nom = m.group(2).rstrip("'’-")
            k = sans_accents(nom)
            if k in MOTS_VIDES or k in MOTS_COURANTS or len(k) < 4:
                continue
            majuscule.setdefault(k, {})
            majuscule[k][nom] = majuscule[k].get(nom, 0) + 1
            notes_du_nom.setdefault(k, set()).add(n["id"])
    minuscules = {}
    for n in liste:
        for brut in re.findall(r"(?<![A-Za-zÀ-ÿ])([a-zà-öø-ÿ][a-zà-öø-ÿ'-]{3,})", n["contenu"]):
            k = sans_accents(brut)
            if k in majuscule:
                minuscules[k] = minuscules.get(k, 0) + 1
    noms = [k for k in majuscule if len(notes_du_nom[k]) >= 3 and sum(majuscule[k].values()) >= 2 * minuscules.get(k, 0)]
    noms.sort(key=lambda k: -len(notes_du_nom[k]))
    if noms:
        lignes += ["", "## Mes mots à moi (noms propres, projets, personnes)", "",
                   ", ".join(max(majuscule[k].items(), key=lambda x: x[1])[0] for k in noms[:25]) + "."]

    # Questions
    questions, vues = [], set()
    for n in sorted(recentes(365), key=lambda n: n["modifie"], reverse=True):
        for q in RE_QUESTION.findall(sans_code(n["contenu"])):
            q = re.sub(r"\s+", " ", re.sub(r"[*_`>#\[\]]", "", q)).strip(" -•\t")
            if len(q) < 22 or q.count("(") != q.count(")") or q.count("«") != q.count("»") or q.count('"') % 2:
                continue
            k = sans_accents(q)
            if k in vues:
                continue
            vues.add(k)
            questions.append(f"- {q} ({lien(n['titre'])})")
            if len(questions) >= 10:
                break
        if len(questions) >= 10:
            break
    if questions:
        lignes += ["", "## Les questions que je me pose (dernière année)", ""] + questions

    # Rythme
    par_mois = {}
    for n in liste:
        d = _date(n["cree"])
        if d:
            par_mois[(d.year, d.month)] = par_mois.get((d.year, d.month), 0) + 1
    mois = []
    a, m = maintenant.year, maintenant.month
    for _ in range(6):
        mois.append((a, m))
        a, m = (a, m - 1) if m > 1 else (a - 1, 12)
    par_annee = {}
    for (a, _), k in par_mois.items():
        par_annee[a] = par_annee.get(a, 0) + k
    lignes += ["", "## Mon rythme (notes créées)", "",
               "- Par année : " + " · ".join(f"{a} : {k}" for a, k in sorted(par_annee.items())) + ".",
               "- Ces six derniers mois : " + " · ".join(f"{MOIS_COURTS[m - 1]} {a} : {par_mois.get((a, m), 0)}" for a, m in reversed(mois)) + "."]
    return "\n".join(lignes) + "\n"


def construire(notes, piles):
    """{ nom de fichier : texte } pour tout l'export."""
    sortants, entrants, apparentees = relier(notes)
    par_carnet = {}
    for n in notes.values():
        par_carnet.setdefault(n["carnet"], []).append(n)

    fichiers = {}
    resume_carnets = []
    for carnet, liste in par_carnet.items():
        pile = pile_de(carnet, piles) if carnet else ""
        nom = nom_fichier(pile, carnet)
        liste.sort(key=lambda n: (sans_accents(n["titre"]), n["cree"]))
        entete = [f"# {carnet or 'Notes sans carnet'}",
                  f"*Carnet de notes de l'utilisateur · Pile : {pile or 'hors pile'} · {len(liste)} note{'s' if len(liste) > 1 else ''}. "
                  "Chaque note commence par un titre de niveau 2. Un lien [[Titre]] renvoie à la note qui porte ce titre, "
                  "dans ce fichier ou dans un autre fichier de ce dossier.*", ""]
        fichiers[nom] = "\n".join(entete) + "\n" + "\n\n".join(
            bloc_note(n, pile, notes, sortants, entrants, apparentees) for n in liste) + "\n"
        resume_carnets.append((pile, carnet, len(liste), nom))

    fichiers["_portrait.md"] = portrait(notes, sortants, entrants)
    ordre_piles = [p["nom"] for p in piles]
    resume_carnets.sort(key=lambda r: (ordre_piles.index(r[0]) if r[0] in ordre_piles else len(ordre_piles), sans_accents(r[1])))
    lignes = [
        "# Carnet : sommaire",
        "",
        "Ce dossier est une copie, en lecture seule, de la base de notes personnelles de l'utilisateur "
        "(importées d'Evernote ou d'une autre app, et écrites depuis). Elle est mise à jour automatiquement depuis son ordinateur.",
        "",
        "Comment lire ces fichiers :",
        "- Un fichier par **carnet** ; les carnets sont regroupés en **piles** (domaines de sa vie).",
        "- Dans un fichier, chaque note commence par `## Titre`, suivi de ses informations (carnet, pile, tags, dates).",
        "- `[[Titre]]` est un lien vers la note qui porte ce titre. Sous une note : **Liens vers** (notes qu'elle cite), "
        "**Cité par** (notes qui la citent) et **Notes apparentées** (vocabulaire proche).",
        "- **_portrait.md** résume l'auteur : ce qui l'occupe ces temps-ci, ses thèmes de fond, ses projets, ses mots et ses questions. À lire en premier.",
        "- Les notes qui en relient beaucoup d'autres (sommaires, index) sont le meilleur point de départ.",
        "",
        "## Piles et carnets",
    ]
    pile_courante = None
    for pile, carnet, nombre, nom in resume_carnets:
        if pile != pile_courante:
            lignes += ["", f"### {pile or 'Hors pile'}"]
            pile_courante = pile
        lignes.append(f"- {carnet or 'Sans carnet'} : {nombre} note{'s' if nombre > 1 else ''} (fichier « {nom} »)")
    sommaires = sorted((n["titre"] for n in notes.values() if cle(n["carnet"]) == "sommaires"), key=sans_accents)
    if sommaires:
        lignes += ["", "## Sommaires thématiques", ""] + [f"- {lien(t)}" for t in sommaires]
    lignes += ["", f"## Fichiers de ce dossier ({len(fichiers) + 1})", "",
               "Pour NotebookLM : ajouter chacun de ces fichiers comme source.", ""]
    lignes += [f"- {nom}" for nom in sorted(fichiers)]
    fichiers["_sommaire.md"] = "\n".join(lignes) + "\n"
    return fichiers


# ---------- Écriture ----------

RACINES_DRIVE = ("Mon disque", "Mon Drive", "My Drive")


def dossier_drive():
    """(dossier, compte_present) : « Mon disque / Carnet pour Gemini » si Google Drive
    pour ordinateur est installé. Le nom de « Mon disque » dépend de la langue du Mac.
    Pendant le démarrage de Drive, lire le dossier peut échouer (OSError) : on réessaiera."""
    base = Path.home() / "Library" / "CloudStorage"
    comptes = sorted(base.glob("GoogleDrive-*"))
    for compte in comptes:
        for racine in RACINES_DRIVE:
            try:
                if (compte / racine).is_dir():
                    return compte / racine / NOM_DOSSIER, True
            except OSError:
                continue
    return None, bool(comptes)


def journal(message):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}\n")


def ecrire(dossier, fichiers):
    """Écrit les fichiers changés ; range dans _anciens/ ceux qui ne sont plus produits."""
    dossier.mkdir(parents=True, exist_ok=True)
    ecrits = []
    for nom, texte in fichiers.items():
        chemin = dossier / nom
        if chemin.exists() and chemin.read_text(encoding="utf-8") == texte:
            continue
        stockage.ecrire_atomique(chemin, texte)
        ecrits.append(nom)
    ranges = []
    attendus = {unicodedata.normalize("NFC", n) for n in fichiers}
    for chemin in dossier.glob("*.md"):
        if unicodedata.normalize("NFC", chemin.name) not in attendus:
            (dossier / "_anciens").mkdir(exist_ok=True)
            chemin.replace(dossier / "_anciens" / chemin.name)
            ranges.append(chemin.name)
    return ecrits, ranges


def main():
    parser = argparse.ArgumentParser(description="Export des notes pour Gemini (Google Drive)")
    parser.add_argument("--essai", action="store_true", help="montre ce qui serait écrit, n'écrit rien")
    parser.add_argument("--dossier", type=Path, help="destination (par défaut : Mon disque/Carnet pour Gemini)")
    parser.add_argument("--notes", type=Path, default=stockage.RACINE_PAR_DEFAUT, help="dossier des notes")
    args = parser.parse_args()

    notes, exclues, piles = charger(args.notes.resolve())
    fichiers = construire(notes, piles)

    if args.essai:
        print(f"{len(notes)} notes exportées en {len(fichiers)} fichiers :")
        for nom in sorted(fichiers):
            print(f"  {nom}  ({len(fichiers[nom].split())} mots)")
        print(f"Exclues (en plus du carnet Privé) : {len(exclues)}")
        for t in exclues:
            print("  -", t)
        return

    if args.dossier:
        dossier = args.dossier
    else:
        dossier, compte = dossier_drive()
        if dossier is None:
            if compte:
                # Drive est là mais pas encore prêt : code d'erreur, pour que synchro.sh réessaie.
                print("Google Drive n'est pas encore prêt : nouvel essai à la prochaine synchronisation.", file=sys.stderr)
                return 2
            print("Google Drive pour ordinateur n'est pas installé : rien à faire.", file=sys.stderr)
            return 0
    ecrits, ranges = ecrire(dossier, fichiers)
    texte_exclues = "\n".join(exclues) + "\n"
    if not LISTE_EXCLUES.exists() or LISTE_EXCLUES.read_text(encoding="utf-8") != texte_exclues:
        LISTE_EXCLUES.parent.mkdir(parents=True, exist_ok=True)
        LISTE_EXCLUES.write_text(texte_exclues, encoding="utf-8")
    if ecrits or ranges:
        journal(f"{len(notes)} notes ; {len(ecrits)} fichiers mis à jour"
                + (f" ; {len(ranges)} rangés dans _anciens/" if ranges else "") + f" ({dossier})")


if __name__ == "__main__":
    sys.exit(main())
