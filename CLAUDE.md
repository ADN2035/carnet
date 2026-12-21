# Carnet

Carnet de notes personnelles « une feuille, une idée » : chaque note est un **fichier Markdown** dans `notes/` (un dossier par carnet), l'application web n'est qu'une interface pour les lire, les écrire et les relier. Objectif : un « second cerveau » où l'utilisateur retrouve tout, et que ses assistants IA consultent pour connaître son contexte, ses productions et sa manière d'écrire.

Le code est en français (noms de variables, de fonctions, de classes CSS, commentaires). L'interface est **en français et en anglais** : le français est la langue source, l'anglais vient de `app/langue.js`. La documentation pour le public (`README.md`, `docs/`) est en anglais.

## Utiliser les notes comme contexte (pour Claude)

- **Chercher** : Grep dans `notes/`, sans tenir compte de la casse, en essayant les variantes avec et sans accents (`idée` / `idee`). Filtrer par l'en-tête : `^carnet: Travail`, `^tags: .*formation`, `^source: evernote`.
- **Liens** : `[[Titre]]` relie à la note qui porte ce titre (comme Obsidian). Rétroliens d'une note : chercher `\[\[Son titre` dans `notes/`. Suivre les liens donne le contexte d'une idée.
- **Piles** : les carnets sont regroupés en piles dans `notes/_piles.json` : le domaine dont relève un carnet.
- **Ignorer** `notes/.git/`, `notes/.conflits/`, `notes/.corbeille/`, `notes/_pieces-jointes/`, sauf demande. Ne jamais lire ni citer le carnet **Privé** sans demande explicite.
- **Rédiger pour l'utilisateur** : lire d'abord quelques-unes de ses notes sur le sujet pour reprendre son style et ses idées ; dire quelles notes ont servi (titre et chemin). Relier les notes existantes avec `[[ ]]` plutôt que recopier.
- **Ne pas modifier ni supprimer** de notes sans que l'utilisateur le demande. Ne jamais les envoyer à un service extérieur.
- Une note créée à la main apparaît dans l'app sans redémarrer. Un fichier sans en-tête est accepté : titre = premier `# Titre` ou nom du fichier, carnet = dossier.
- `notes/` n'est **jamais** dans ce dépôt (`.gitignore`). Les notes d'exemple sont dans `demo/notes/` (français) et `demo/notes-en/` (anglais), toutes inventées ; la démo prend celles de la langue de l'interface. Les deux jeux gardent les mêmes notes et les mêmes liens.

## Format d'une note

```markdown
---
id: 3fa9c2d1
titre: Idées pour l'atelier
carnet: Travail
tags: atelier, formation
cree: 2021-03-14T10:22:00Z
modifie: 2023-01-05T08:00:00Z
source: evernote
url: https://exemple.org/article
---

Contenu en Markdown…
```

- Une seule ligne par clé ; `tags` séparés par des virgules ; dates ISO 8601 UTC. `source`, `url`, `auteur` facultatifs ; toute autre clé est conservée. `epingle: oui` (raccourcis), `stade: graine | pousse | projet` (où en est l'idée ; une note née de l'accueil, du micro ou d'un partage commence en `graine`), `supprime: <date>` (corbeille).
- Nom du fichier : `<titre-en-slug>-<id>.md` ; il change au renommage, l'`id` jamais. Notes sans carnet à la racine de `notes/`.
- Liens : `[[Titre]]`, `[[Titre|texte]]`, `[[Titre#Section]]` ; `![[Titre]]` seul sur sa ligne intègre la note. Titres comparés sans majuscules ; à titre égal, la plus récente gagne. Rien n'est cherché dans le code.
- Carnets particuliers : **Modèles** (`{{date}}`, `{{date-longue}}`, `{{heure}}`, `{{titre}}`), **Journal** (notes du jour `AAAA-MM-JJ`), **Privé** (jamais exporté pour Gemini, jamais de question tirée sur l'accueil).
- Piles : `{ "piles": [ { "nom": "Recherche", "carnets": ["Lectures", "Idées"] } ] }`, dans l'ordre d'affichage ; un carnet absent est « hors pile ».

## Fichiers

| Fichier | Rôle |
|---|---|
| `serveur.py` | Serveur local (`127.0.0.1:8765`) : sert `app/` et l'API JSON, classe `Index` (notes en mémoire, relues si le fichier change) |
| `stockage.py` | Format des notes sur disque (seul endroit qui le connaît), partagé par le serveur, les imports et l'export |
| `app/index.html` | Structure, icônes SVG (`<symbol>`), volets, page, graphe, panneau ⓘ, barres flottantes, `<dialog>` (palette, ouverture en ligne…) |
| `app/style.css` | Apparence : variables des deux thèmes (`:root`, `[data-theme="sombre"]`, `prefers-color-scheme`) |
| `app/app.js` | Interface : thème, volets, accueil, palette ⌘K, liste, note, sauvegarde, carnets, corbeille, recherche, graphe, les dix détails, version en ligne |
| `app/editeur.js` | Éditeur visuel `Editeur` (`contenteditable`), barre flottante, « + » des blocs, listes, collage, pièces jointes, dictée, encre fraîche |
| `app/markdown.js` | `Markdown.rendre()` (Markdown → DOM) et `Markdown.depuisDom()` (DOM → Markdown), sans perte |
| `app/atelier.js` | L'atelier (même fichier dans l'app personnelle de l'auteur) : partage vers l'app, raccourcis de l'icône, vocabulaire de la dictée, vrai titre des notes vocales, À faire, versions, découpage, écoute, copier pour une IA, stades, et ce que le carnet remarque en haut de la marge (« c'est la quatrième fois » : `Liens.proches` sur toute la note, seuil 0,22, moments à 21 jours d'écart, à partir de 3 ; « cette idée tient debout » : graine ou pousse de 180 mots et deux signes parmi reliée à 2 notes, reprise après 5 jours, revenue 3 fois) |
| `app/sw.js` | Service worker (en ligne seulement) : hors ligne et réception des partages (`share_target` du manifeste) |
| `app/liens.js` | `Liens` : liens, rétroliens, mentions, apparentées (TF-IDF), `proches()` (marge qui murmure), données du graphe |
| `app/graphe.js` | `Graphe` : graphe de forces sur `<canvas>`. Chaque carnet forme une île (cohésion, halo d'une teinte, nom en italique) ; un clic met une note en lumière (liens fléchés selon `de` de `Liens.graphe`, carte `#graphe-carte`), un second l'ouvre ; Échap éteint d'abord. Textes par `Langue.t` |
| `app/depot-github.js` | Version en ligne : `DepotGithub`, portage de `Index` et `stockage.py` sur l'API GitHub ; mode démo (faux GitHub nourri par `demo.json`) |
| `app/demo.json`, `app/demo-en.json` | Notes d'exemple empaquetées (générées par `scripts/construire_demo.py` depuis `demo/notes/` et `demo/notes-en/`) |
| `import_evernote.py` | Import des `.enex` (ENML → Markdown, pièces jointes, sans doublon) |
| `importer_markdown.py` | Import d'un dossier `.md` / `.txt` (Obsidian, Notion, Bear…), copié sans toucher aux originaux |
| `importer_depot.py` | Boîte de dépôt Google Drive « Carnet - à importer » (les fichiers importés vont dans `_importés/`) |
| `export_gemini.py` | Copie pour Gemini dans « Mon Drive/Carnet pour Gemini », sans « Privé » ni identifiants |
| `mcp_notes.py` | Serveur MCP « carnet », lecture seule (JSON-RPC 2.0 sur stdio, réutilise `Index`) |
| `scripts/` | `installer-mac.sh` (agents launchd), `synchro.sh` (chaque minute : dépôt, git, export), `Carnet.command`, `construire_demo.py` |
| `tests/` | Tests `unittest` (bibliothèque standard) |

## Architecture

**Serveur** : `ThreadingHTTPServer`. Toutes les écritures passent par `Index.enregistrer()` (écriture atomique, puis renommage ou déplacement). Recherche : tous les mots présents, poids 10 pour le titre, 1000 résultats au plus. Un carnet = un dossier ; renommer un carnet réécrit l'en-tête `carnet:` de ses notes sans changer leur date. **macOS ignore les majuscules et la forme des accents dans les noms de fichiers** : comparer avec `os.path.samefile`, noms de carnets en NFC et `casefold`.

**API JSON** : `GET /api/notes`, `GET|PUT|DELETE /api/notes/<id>`, `POST /api/notes`, `GET /api/notes/<id>/versions[?v=<commit>]` (historique git de `notes/`), `GET /api/contenus`, `GET /api/recherche?q=…&titres=1`, `GET|POST /api/carnets`, `PUT|DELETE /api/carnets/<nom>`, `PUT /api/piles`, `GET /api/corbeille[/<id>]`, `POST /api/corbeille/<id>/restaurer`, `POST /api/pieces-jointes` (corps brut, nom dans `X-Nom-Fichier`). `modifie` n'est mis à jour que pour le titre, le contenu ou les tags.

**La voix d'abord** (argument principal du projet) : l'accueil montre la salutation, un grand micro (`#accueil-micro`) et « Parlez, j'écris. », puis « ou écrire… ». `dicterNouvelleNote()` crée une note datée et y place le curseur ; dans Safari elle lance la dictée d'Apple (`Editeur.dicter()`) ; ailleurs, la **dictée intégrée** : Whisper sur l'appareil, dans un worker (`app/voix.js`, Transformers.js et ONNX Runtime dans `app/vendor/`, voir `app/vendor/LISEZMOI.md`). La voix est découpée en phrases à chaque pause et transcrite localement ; le modèle (`onnx-community/whisper-base` 77 Mo par défaut, `whisper-small` 249 Mo dans ⌘K) est téléchargé de huggingface.co après accord, puis gardé dans le navigateur. Ne jamais remplacer cela par une reconnaissance vocale qui enverrait la voix à un tiers.

**Après la dictée** : une note née depuis l'accueil (`notesNouvelles`) est comparée aux autres par `Liens.proches` (seuil 0,22, au moins 8 mots), 6 s après la dernière frappe ou en la quittant ; une bulle propose de l'ajouter à la fin de la note qu'elle prolonge (`ajouterALaSuite` : texte recopié sous « *Ajouté le …* », note mise à la corbeille, « Annuler » défait les deux). À la première ouverture d'une semaine, `verifierRevue` crée la « Revue de la semaine » précédente (tag `revue`, carnet « Journal ») : nouvelles notes et première phrase, notes reprises, à ranger, rapprochements. « Privé », « Modèles » et les notes qui ressemblent à des identifiants en sont exclus. Rien n'est fusionné ni relié sans clic.

**Recherche par idée** : dans la palette, `notesParIdee` ajoute le groupe « Par idée » (jusqu'à 5 notes, `Liens.proches` sur la phrase tapée, seuil 0,08) avec la phrase qui en parle (`phraseQuiParle`, mots de `Liens.motsUtiles`).

**L'atelier** (`app/atelier.js`, objet `Atelier`, chargé avant `app.js` dont il utilise l'état) :
- **Capture** : `share_target` du manifeste → POST `./?partage` → `sw.js` range texte, lien et fichiers dans le cache `carnet-partage` → `?partage=<id>` → note neutre. Raccourcis de l'icône `?dicter` et `?jour`. Hors ligne : `sw.js`, réseau d'abord (gros fichiers de `vendor/` en cache d'abord), cache nommé d'après le dossier de l'app (deux apps sur la même origine ne s'effacent pas). Jamais en `localhost`.
- **Dictée** : écran allumé (Wake Lock) et vibration à chaque phrase ; `corrigerDictee` (mot inconnu des notes → mot des titres ou nom propre à 1-2 lettres de clé phonétique ; Whisper de Transformers.js n'accepte pas de vocabulaire d'amorce) ; `nommerNoteVocale` (titre « Note vocale, … » de moins d'un jour → première phrase).
- **À faire** (cases non cochées, hors « Modèles » et code ; cocher ne change que la ligne), **versions** (`/api/notes/<id>/versions` ; en ligne : commits GitHub), **découpage** (note neuve ≥ 90 mots, sans titres ni listes, deux parties de cosinus TF-IDF < 0,05 → « Séparer »), **écoute** (voix `localService` seulement), **copier pour une IA** (note + liens + rétroliens + apparentées, sans « Privé », 40 000 caractères), **stades** (ⓘ, accueil « À faire mûrir », vue `stade`).
- `export_gemini.py` écrit aussi `_portrait.md` (thèmes récents et de fond, carnets actifs, stades, idées les plus reliées hors sommaires et revues, noms propres, questions, rythme).
- Rien ne se fait sans clic ; tout ce qui change une note passe par l'API habituelle, avec « Annuler ».

**Interface** : références DOM dans l'objet `el` ; listes reconstruites avec `replaceChildren()` ; `modifications()` n'envoie que ce qui a changé, les sauvegardes passent une par une dans `fileSauvegarde`. Préférences de l'appareil dans `localStorage` (`carnet-theme`, `carnet-prenom`, `carnet-volets`, `carnet-positions`, `carnet-ouvertures`…), jamais dans les notes.

**En ligne** : `EN_LIGNE` est vrai hors de `localhost` (ou avec `?demo` / `?api=`). À la première ouverture, `choisirOuverture()` propose la démo ou un dépôt GitHub privé (`pseudo/nom`, dans `localStorage` `carnet-depot`) et sa clé fine-grained (dans IndexedDB `carnet`). La démo a sa propre base (`carnet-demo`) : rien n'y est envoyé, « Quitter la démo » l'efface. Écritures : appliquées en mémoire, gardées dans IndexedDB, envoyées 3 s plus tard en un commit ; conflit → l'autre version dans `.conflits/<date>/`.

**Dix détails** (encre fraîche, ∴ qui pense, marge qui murmure, patine, « vous étiez ici », interface qui se retire, vos propres questions, du crayon à l'encre, fil du raisonnement, corbeille qui pardonne) : voir `docs/architecture.md`.

## Règles à garder

- **Ouvrir une note ne la réécrit jamais.** Rendre puis relire chaque note doit redonner exactement le même texte, et une deuxième relecture ne plus rien changer. Toute modification de `markdown.js` doit le préserver (forme d'origine gardée dans des attributs `data-` : puces, numéros, retraits, lignes vides, séparateurs).
- **Mêmes règles à deux endroits** : `serveur.py` + `stockage.py` ⇄ `depot-github.js` (format, API, carnets, corbeille) ; `liens.js` ⇄ `export_gemini.py` (résolution des liens, rétroliens, TF-IDF). Modifier l'un, reporter dans l'autre, comparer les sorties.
- **Rien n'est effacé définitivement** (corbeille) ; **rien n'est relié tout seul** (les boutons « Relier » n'agissent que sur un clic, et seulement sur la ligne concernée).
- Après une modification de `demo/notes/` ou `demo/notes-en/` (à garder pareilles), relancer `python3 scripts/construire_demo.py`.

## Conventions

- **Noms en français** ; mots-clés et API du langage en anglais.
- **Textes de l'interface** : écrits en français, toujours passés par `tx('…')` / `txn(n, 'un', 'plusieurs')` dans `app.js` (`Langue.t` / `Langue.tn` ailleurs), avec les valeurs en `{0}`, `{1}` plutôt que collées au texte. Ajouter la traduction anglaise dans `EN` de `app/langue.js` : `tests/test_langue.py` échoue sinon. Les textes fixes d'`index.html` sont traduits au démarrage par `Langue.traduirePage()` (`translate="no"` pour ce qui ne se traduit pas, comme le nom « Carnet »). Langue choisie : `localStorage` `carnet-langue`, sinon celle du navigateur ; dates et dictée suivent `Langue.locale`. Les notes et les noms des carnets particuliers (« Modèles », « Journal », « Privé ») ne se traduisent jamais.
- **Python : bibliothèque standard uniquement**, Python 3.9 au minimum. **JavaScript sans bibliothèque ni framework.**
- **Sécurité** :
  - contenu des notes toujours inséré avec `textContent`, jamais `innerHTML` (seule exception : `insertHTML` dans `editeur.js`, sur des éléments construits par nous) ;
  - liens acceptés : `http(s)`, `mailto`, pièces jointes ; images : `http(s)` et pièces jointes ;
  - le serveur refuse un `Host` non local et les écritures qui ne sont pas en `application/json` ; aucun chemin ne peut sortir de `notes/` ; pièces jointes servies avec une CSP `sandbox` ;
  - CSP de la page : nos fichiers, `api.github.com`, et `huggingface.co` / `*.hf.co` en lecture pour le modèle de dictée (des données, jamais du code). **Ne jamais ajouter de script, police ou service extérieur** ;
  - dictée : jamais dans un navigateur qui enverrait la voix à un tiers (Safari seulement).
- **Accessibilité** : clavier partout, boutons étiquetés, `<dialog>` natifs, transitions coupées si le système demande moins d'animations.
- **Dates** affichées avec `Intl.DateTimeFormat('fr-FR')`, stockées en ISO UTC.

## Commandes

```bash
python3 serveur.py                         # http://localhost:8765, notes dans notes/
python3 serveur.py --port 8766 --dossier demo/notes   # essayer sur les notes d'exemple (ou une copie)
python3 -B -m unittest discover -s tests -v           # tests
python3 scripts/construire_demo.py         # reconstruit app/demo.json et app/demo-en.json
python3 import_evernote.py <fichier.enex> --essai     # import Evernote sans rien écrire
python3 importer_markdown.py <dossier> --essai        # import d'un dossier Markdown sans rien écrire
python3 export_gemini.py --essai           # ce que l'export pour Gemini écrirait
./scripts/installer-mac.sh [--synchro]     # démarrage automatique sur Mac
```

**Tester sans toucher aux vraies notes** : un second serveur sur une copie (`--dossier <copie>`). Version en ligne : `http://localhost:8765/?demo` (démo) ou `?api=/<préfixe>` (faux GitHub local).
