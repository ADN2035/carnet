# Mode d'emploi : se servir de Carnet à pleine puissance

*[English version](guide.md)*

Carnet est fait pour une seule chose : **sortir les idées de votre tête sans les perdre**, puis vous les rendre au bon moment, à vous ou à votre IA. Ce guide suit une journée d'usage plutôt que la liste des boutons. Chaque partie répond à « je veux faire ça : comment ? ».

L'installation est décrite ailleurs : [ordinateur](installation.md), [téléphone](telephone.md), [import de vos anciennes notes](import.md), [Claude et Gemini](ia.md).

> **Une règle à retenir** : tout est rangé, rien n'est caché. Une seule chose est à l'écran, la page. Le reste vient quand on l'appelle, et presque tout s'appelle avec **⌘K** (Ctrl + K sur Windows et Linux).

---

## 1. Capturer : une idée ne doit jamais attendre

### Dicter en marchant (le geste principal)

1. Sur le téléphone, ouvrez Carnet depuis l'écran d'accueil (voir [le guide du téléphone](telephone.md) pour l'y ajouter).
2. Touchez le **micro violet**. Une note datée se crée, par exemple « Note vocale, 20 déc. à 8h12 ».
3. Parlez. À chaque pause, la phrase s'écrit dans la note : Whisper la transcrit sur le téléphone, votre voix ne le quitte pas. La première fois, Carnet demande l'accord pour télécharger son modèle (77 Mo, à faire en Wi-Fi) ; ⌘K › « Dictée : modèle précis » en propose un plus juste (249 Mo), plus lent.
4. Touchez de nouveau le micro pour finir. La note est enregistrée, et envoyée dès que le réseau revient.

Sur le Mac, dans Safari, le micro lance directement la dictée : le texte provisoire s'écrit en gris, au crayon, puis passe à l'encre une fois reconnu. Dites « virgule », « point », « point d'interrogation », « à la ligne » pour la ponctuation. Échap ou 🎤 pour finir.

**Astuce** : dites d'abord un ou deux mots-clés précis (« Projet essai », « Ricci », le nom d'une personne). C'est ce qui permet ensuite à Carnet de retrouver la note et de la relier.

**En marchant**, l'écran reste allumé et le téléphone vibre brièvement à chaque phrase écrite : vous pouvez le garder en poche. La note vocale prend le titre de sa première phrase (sans les « alors », « euh »…), et un mot mal entendu par Whisper est remplacé par celui que vous écrivez d'habitude, pris dans vos titres et les noms de vos notes (« Kaneman » devient « Kahneman »).

### Depuis l'icône, ou depuis n'importe quelle app

- **Appui long sur l'icône de Carnet** (installée sur le téléphone) : *Nouvelle note vocale* ouvre directement la dictée, *Note du jour* ouvre la note d'aujourd'hui.
- **Partager vers Carnet** : dans n'importe quelle app (une page web, une photo, un PDF, un mémo vocal), touchez *Partager* et choisissez Carnet. Le texte, le lien et les fichiers deviennent une nouvelle note. Voir [le guide du téléphone](telephone.md).
- **Hors ligne** : une fois installé, Carnet s'ouvre même sans réseau ; les changements partent au retour de la connexion.

### Supprimer, et retrouver la corbeille

La **poubelle** de la barre du haut, à côté du trombone, met la note ouverte à la corbeille tout de suite, sans question : la note se replie et une bulle propose « Annuler » (elle revient) et « Voir la corbeille » pendant 7 secondes. Sans note ouverte, la même poubelle ouvre la corbeille. La corbeille est aussi en haut du volet des carnets, et dans ⌘K. Rien n'est jamais effacé pour de bon : ouvrez une note de la corbeille pour la restaurer.

### Photos, PDF et autres fichiers

Touchez le **trombone** de la barre du haut, à côté du micro (ou ⌘K › « Joindre une photo ou un fichier… »). Dans une note ouverte, les fichiers vont à l'endroit du curseur, chacun sur sa ligne. Depuis l'accueil, choisir un fichier crée une note à son nom (« Photo, 21 déc. à 10h52 » pour une photo du téléphone). Sur le téléphone, le trombone propose l'appareil photo, la galerie et vos fichiers. On peut aussi coller une image, ou glisser un fichier dans la note. Les images s'affichent dans la note ; un PDF ou un autre fichier est un petit cadre qui s'ouvre d'un clic.

### Écrire vite, sans réfléchir où

Sur l'accueil, tapez directement dans « ou écrire… ». La première ligne devient le titre, Entrée passe au texte. La note n'a pas de carnet : c'est voulu, vous la rangerez plus tard (ou Carnet vous proposera où la mettre, voir la partie 2).

### La note du jour

**⌘⇧J**, ou « Note du jour » sur l'accueil : une note `AAAA-MM-JJ` dans le carnet « Journal ». Si vous avez un modèle « Note du jour » (carnet « Modèles »), il sert de départ. Bon endroit pour les pensées en vrac de la journée.

### Partir d'un modèle

Toute note du carnet **« Modèles »** est un modèle. Menu ▾ de « Nouvelle note » › « Nouvelle note depuis un modèle… ». `{{date}}`, `{{date-longue}}`, `{{heure}}` et `{{titre}}` sont remplacés à la création. Idéal pour une fiche de lecture, un compte rendu de réunion, une revue de projet.

---

## 2. Laisser Carnet ranger (sans jamais rien faire à votre place)

### « Ça ressemble à la suite de… »

Quand vous avez dicté ou écrit une note depuis l'accueil, Carnet la compare à vos autres notes, 6 secondes après votre dernier mot ou quand vous la quittez. Si une ancienne note en parle déjà, une bulle demande :

> Ça ressemble à la suite de « Projet : un essai sur l'attention ». L'ajouter à la fin ?

- **Ajouter** : votre texte est recopié à la fin de cette note, sous « *Ajouté le 20 décembre 2026* », et la petite note part à la corbeille. **Annuler** défait tout pendant 7 secondes.
- **Garder à part** : rien ne change.

C'est ce qui évite les cent notes éparpillées sur le même sujet. La question n'est posée qu'une fois par note.

### « Cette note parle de deux sujets »

Quand une note neuve ne prolonge aucune note plus ancienne et qu'elle parle clairement de deux choses sans rapport (le plan d'une vidéo, puis une fuite d'eau), Carnet propose de la **séparer** : chaque partie devient une note, reliée à l'autre par une ligne « Voir aussi : ». « Annuler » remet tout comme avant. Rien ne se fait sans clic.

### Graines, idées qui poussent, projets

Toute note née du micro, de l'accueil ou d'un partage est une **graine**. Dans ⓘ, « Stade » la fait passer à « Pousse », puis à « Projet » (ou à aucun stade). L'accueil propose « À faire mûrir (N) » ; ⌘K liste « Graines à faire mûrir », « Idées qui poussent » et « Projets ». Une fois par semaine, ouvrez les graines : supprimez, reliez, ou laissez-en une pousser.

Carnet remarque aussi deux choses, en haut de la marge, sans rien changer tout seul :

- **« ∴ c'est la quatrième fois que vous revenez à cette idée »** : la note ressemble à d'autres, écrites à des semaines d'écart. « les voir » les montre dans l'ordre. Une idée qui revient sans qu'on la cherche, c'est souvent celle qui compte.
- **« ∴ cette idée tient debout »** : une graine ou une pousse assez longue, reliée, reprise ou revenue plusieurs fois. Les raisons sont écrites ; « En faire un projet » change son stade, « pas encore » ne le propose plus.

### Carnets, piles et tags

- **Carnets** (☰ ou **⌘1**) : un carnet est un dossier. Créez-en avec +, renommez ou supprimez avec ⋯. Pour ranger une note, glissez-la depuis la liste sur un carnet, ou choisissez son carnet dans **ⓘ**.
- **Piles** : des groupes de carnets (« Recherche », « Atelier »…). Glissez un carnet sur une pile pour l'y ranger. Un clic sur une pile montre toutes ses notes.
- **Tags** : dans ⓘ. Les tags s'imbriquent : `projet/essai` est rangé sous `projet`.
- **Raccourcis** : ☆ dans ⓘ, pour les notes que vous rouvrez tout le temps.

**Une habitude qui paie** : une fois par semaine, ouvrez la vue « Sans carnet » (ou la « Boîte de réception ») et rangez ce qui traîne. La revue de la semaine (partie 5) vous en donne la liste.

---

## 3. Relier : là où les idées prennent de la valeur

### Les liens `[[ ]]`

Tapez `[[` dans une note : Carnet propose vos titres, Entrée choisit. Un clic sur le lien ouvre la note, ou propose de la créer si elle n'existe pas encore. `[[Titre|texte affiché]]` change le texte du lien ; `![[Titre]]` seul sur une ligne affiche l'autre note à l'intérieur de celle-ci.

Ne recopiez pas une idée d'une note à l'autre : **reliez-la**.

### La marge : ∵ parce que, ∴ donc

À droite de la note (ou dessous, sur petit écran) :

- **∵ parce que** : les notes qui mènent à celle-ci, avec la phrase où elles la citent ;
- **∴ donc** : les notes vers lesquelles elle mène ;
- **Mentions non liées** : les notes qui citent son titre sans lien. « Relier » en fait un vrai lien ;
- **Notes apparentées** : les notes qui partagent ses mots rares. « Relier » ajoute un lien en fin de note, sur une ligne « Voir aussi : ».

### La marge qui murmure

Pendant que vous écrivez, après une courte pause, une ligne très pâle peut apparaître en haut de la marge : « ∴ ça rappelle *…* ». C'est une ancienne note qui fait écho au paragraphe en cours. Ignorez-la, ouvrez-la, ou « relier ». Rien n'est jamais relié tout seul.

### Le graphe

Palette › « Graphe des idées » : toutes vos notes en points, colorés par pile, les liens en traits. Filtrez par pile, carnet ou tag ; cochez « notes apparentées » pour voir les parentés en pointillés. Dans une note, ⓘ › « Graphe de cette note » montre seulement son voisinage. Cherchez les **points isolés** : ce sont des idées qui attendent d'être reliées.

### Le fil du raisonnement

Quand vous passez de note en note par les liens, le chemin s'écrit au-dessus du titre : *A ∴ B ∴ C*. Un clic sur une étape y revient. Pratique pour suivre une idée sans se perdre.

---

## 4. Retrouver : même ce dont vous ne vous souvenez qu'à moitié

Tout passe par **⌘K** (ou la pilule « Chercher ou aller à… » en haut) :

- **Par titre** : quelques lettres, accents et majuscules ignorés. Entrée ouvre.
- **Dans le texte** : les notes qui contiennent tous vos mots, avec un extrait.
- **Par idée** : décrivez l'idée en une phrase, comme vous la raconteriez. Par exemple : *« l'idée où je disais qu'il faut arrêter un peu l'IA pour retrouver le goût de penser »*. Carnet trouve les notes qui partagent les mots rares de votre phrase, sans avoir besoin des mots exacts, et montre la phrase qui en parle.
- **Des commandes** : tapez « sombre », « graphe », « revue », « corbeille », « langue »…
- **Rien ne correspond ?** « Créer la note … » est en bas de la liste.

Pour une recherche approfondie, avec tri et filtres : **⌘⇧F** ouvre la liste et son champ « Filtrer ces notes… ».

**À faire** : dans le volet des carnets (ou ⌘K), « À faire » rassemble toutes les cases `[ ]` non cochées de toutes vos notes, groupées par note. Cochez-en une : seule cette ligne de la note change, et « Annuler » est proposé.

**Quand la recherche par idée ne suffit pas** : elle compare des mots, pas le sens. Si vous avez décrit l'idée avec des mots très différents, demandez à votre IA (partie 6), qui comprend le sens.

---

## 5. Faire le point : laisser les idées remonter

### La revue de la semaine

À la première ouverture de chaque semaine, Carnet prépare une note **« Revue de la semaine du … »** dans le Journal :

- les **nouvelles notes**, par pile et carnet, avec leur première phrase ;
- les **notes reprises** ;
- les notes **à ranger** ;
- des **rapprochements** : des notes qui parlent de la même chose sans être reliées.

Prenez dix minutes pour la lire : rangez, reliez les rapprochements qui ont du sens, et ajoutez en bas ce que la semaine vous a appris. ⌘K › « Revue de la semaine » la rouvre à tout moment.

### Les signaux discrets

- **La patine** : une note que vous n'avez pas ouverte depuis des mois a un titre plus pâle dans la liste. C'est peut-être le moment de la relire.
- **Vos propres questions** : certains jours, la page d'accueil affiche une question que vous avez écrite un jour dans une note, avec le lien vers elle. Une invitation à y répondre.
- **« Vous étiez ici »** : une note se rouvre à l'endroit exact où vous l'aviez laissée.

### Remonter le temps, et écouter

- **Versions précédentes** (ⓘ ou ⌘K) : l'historique de la note, une ligne par version enregistrée. Relisez-en une, puis « Restaurer cette version » si vous la voulez ; la version actuelle reste dans l'historique, et « Annuler » est proposé.
- **Écouter cette note** (ⓘ ou ⌘K) : lecture à voix haute par une voix installée sur votre appareil. Les voix en ligne ne sont jamais utilisées : le texte ne quitte pas l'appareil.

---

## 6. Penser avec votre IA

C'est là que Carnet devient un second cerveau : plus vous y déposez d'idées, plus votre IA vous connaît. Installez d'abord le lien (voir [Claude et Gemini](ia.md)) :

- **Claude** lit vos notes par un serveur MCP local, en lecture seule, depuis n'importe quel projet ;
- **Gemini et NotebookLM** lisent une copie automatique dans Google Drive (le carnet « Privé » n'y va jamais).

### Ce qu'on peut leur demander

- *« Retrouve l'idée où je parlais de… et dis-moi dans quelle note elle est. »*
- *« Résume ma revue de la semaine et dis-moi quelles idées reviennent le plus. »*
- *« Quelles notes parlent de mon projet d'essai ? Fais-en un plan, en citant les notes. »*
- *« À partir de mes notes, propose cinq idées d'articles qui me ressemblent, pas des idées génériques. »*
- *« Écris ce mail avec mon style : lis d'abord deux ou trois de mes notes sur le sujet. »*
- *« Quelles idées ai-je eues il y a plus de six mois et jamais reprises ? »*

Demandez toujours à l'IA de **citer les notes** qu'elle utilise : vous pourrez vérifier, et ouvrir la note dans Carnet.

### Copier pour une IA, et votre portrait

- **Copier pour une IA** (ⓘ ou ⌘K) : la note ouverte, puis les notes vers lesquelles elle mène, celles qui mènent à elle et ses notes apparentées, copiées en Markdown (40 000 caractères au plus, jamais le carnet « Privé »). Collez-le dans Claude, Gemini ou ChatGPT, même sans aucune connexion installée.
- **Votre portrait** : la copie dans le Drive commence par `_portrait.md`, calculé à partir de vos notes : ce qui vous occupe ces 30 derniers jours, vos thèmes de fond, vos carnets et projets actifs, vos idées les plus reliées, vos mots à vous (noms, projets, personnes), les questions que vous vous êtes posées cette année et votre rythme. Demandez à NotebookLM « lis d'abord mon portrait » : ses réponses seront moins banales.

### Du Drive vers vos notes

Un texte préparé avec Gemini, ou un fichier `.md` / `.txt` enregistré depuis l'app Drive du téléphone : posez-le dans **Mon Drive › Carnet - à importer**, il devient une note dans la minute (voir [l'import](import.md)).

---

## 7. Recettes : l'outil à pleine puissance

**D'une idée dictée en marchant à un article**
1. Dictez l'idée, avec ses mots-clés. Acceptez « la suite de… » si Carnet la rattache à un projet.
2. Le soir, ouvrez la note et reliez-la avec `[[ ]]` aux concepts qu'elle utilise.
3. Ouvrez le graphe de la note : ses voisins sont votre matière.
4. Demandez à Claude : *« À partir de cette note et des notes reliées, propose un plan d'article, avec mon style. »*

**Préparer un projet avec six mois de notes**
1. ⌘K › « Par idée » : décrivez le projet en une phrase et ouvrez les notes trouvées.
2. Créez une note-sommaire du projet qui les relie toutes avec `[[ ]]`.
3. Donnez ce sommaire à votre IA : elle lira les notes liées et partira de *vos* idées.

**Une revue du dimanche en dix minutes**
1. Ouvrez la revue de la semaine.
2. Rangez les notes « à ranger », reliez les rapprochements justes.
3. Écrivez en bas une phrase : ce que la semaine vous a appris.

**Vider sa tête avant de dormir**
Micro, trois idées à la suite, téléphone posé. Demain, la revue ou « la suite de… » les remettra à leur place.

---

## 8. Raccourcis

| Raccourci | Action |
|---|---|
| ⌘K (ou ⌘O) | Palette : chercher, aller à une note, lancer une commande |
| ⌘K sur un texte sélectionné | Faire un lien |
| ⌘⇧J | Note du jour |
| ⌘⇧F | Ouvrir la liste et son champ de recherche |
| ⌘\ | Ouvrir ou ranger les deux volets |
| ⌘1 / ⌘2 | Volet des carnets / liste des notes |
| ⌘B / ⌘I | Gras / italique |
| ⌘E | Voir le Markdown brut |
| ⌘S | Enregistrer tout de suite (l'enregistrement est de toute façon automatique) |
| Tab / ⇧Tab | Retrait dans une liste |
| `[[` | Lien vers une note |
| Échap | Ranger ce qui est ouvert, du plus proche au plus lointain |

Sur Windows et Linux, ⌘ est Ctrl.

**Réglages, tous dans ⌘K** : « Thème » (automatique, clair, sombre), « Langue » (français, anglais), « Mon prénom… » (pour la salutation).

**Rien ne se perd** : une note supprimée va à la corbeille, d'où on la ramène. Vos notes sont des fichiers Markdown dans un dossier à vous : vous pouvez les ouvrir avec n'importe quel éditeur, et arrêter Carnet quand vous voulez.
