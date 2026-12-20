/* Carnet : langue de l'interface (français ou anglais).
 *
 * Le français est la langue source : chaque texte de l'interface est écrit en français dans le code
 * et passe par Langue.t(), qui renvoie la traduction anglaise si l'interface est en anglais.
 * Les valeurs se placent avec {0}, {1}… : Langue.t('Le carnet « {0} » existe déjà.', nom).
 * Les notes elles-mêmes ne sont jamais traduites.
 *
 * Choix de la langue : celui de l'utilisateur (localStorage « carnet-langue »), sinon celle du navigateur.
 */
const Langue = (() => {
  const CLE = 'carnet-langue';
  const choisie = (() => { try { return localStorage.getItem(CLE); } catch { return null; } })();
  const code = choisie === 'fr' || choisie === 'en' ? choisie
    : (navigator.languages?.[0] || navigator.language || 'fr').toLowerCase().startsWith('fr') ? 'fr' : 'en';
  const navigateur = navigator.languages?.find((l) => l.toLowerCase().startsWith(code)) || '';
  const locale = code === 'fr' ? 'fr-FR' : (navigateur.includes('-') ? navigateur : 'en-US');

  // Clé : le texte français, tel qu'il est écrit dans le code ou dans index.html.
  const EN = {
    // --- index.html ---
    'Carnets et vues': 'Notebooks and views',
    "Page d'accueil": 'Home',
    'Garder ce volet ouvert': 'Keep this panel open',
    'Ne plus garder ce volet ouvert': 'Stop keeping this panel open',
    'Fermer': 'Close',
    'Fermer le volet des carnets': 'Close the notebooks panel',
    'Nouvelle note': 'New note',
    'Nouvelle note depuis un modèle, note du jour': 'New note from a template, daily note',
    'Autres façons de créer une note': 'Other ways to create a note',
    'Toutes les notes': 'All notes',
    "Ouvrir ou créer la note d'aujourd'hui (Cmd + Maj + J)": "Open or create today's note (Cmd + Shift + J)",
    'Note du jour': 'Daily note',
    'Voir les notes et leurs liens': 'See the notes and their links',
    'Graphe des idées': 'Graph of ideas',
    'Raccourcis': 'Shortcuts',
    'Carnets': 'Notebooks',
    'Nouveau carnet ou nouvelle pile': 'New notebook or new stack',
    'Tags': 'Tags',
    'Corbeille': 'Bin',
    'Déconnecter cet appareil': 'Disconnect this device',
    'Liste des notes': 'List of notes',
    'Fermer la liste des notes': 'Close the list of notes',
    'Filtrer ces notes…': 'Filter these notes…',
    'Rechercher dans les notes': 'Search the notes',
    'Trier et filtrer': 'Sort and filter',
    'Trier les notes': 'Sort the notes',
    'Modifiées récemment': 'Recently modified',
    'Modifiées il y a longtemps': 'Modified long ago',
    'Créées récemment': 'Recently created',
    'Créées il y a longtemps': 'Created long ago',
    'Titre (A → Z)': 'Title (A → Z)',
    'Titre (Z → A)': 'Title (Z → A)',
    'Filtrer par tag': 'Filter by tag',
    'Chercher dans les titres seulement': 'Search titles only',
    'Carnets (Cmd + 1)': 'Notebooks (Cmd + 1)',
    'Liste des notes (Cmd + 2)': 'List of notes (Cmd + 2)',
    'Chercher une note ou une commande (Cmd + K)': 'Find a note or a command (Cmd + K)',
    'Chercher ou aller à…': 'Search or go to…',
    'Chercher ou aller à': 'Search or go to',
    'Carnet, tags et dates de la note': 'Notebook, tags and dates of the note',
    'Informations sur la note': 'About this note',
    'Thème : automatique': 'Theme: automatic',
    "Dicter : parlez, le texte s'écrit dans la note (Safari)": 'Dictate: speak, the text is written into the note (Safari)',
    'Dicter': 'Dictate',
    'Je vous écoute…': 'Listening…',
    'Bonjour.': 'Hello.',
    'Dicter une nouvelle note': 'Dictate a new note',
    "Parlez, j'écris.": "Speak, I'll write.",
    'ou écrire…': 'or write…',
    'Commencer une nouvelle note : la première ligne devient son titre': 'Start a new note: the first line becomes its title',
    'Récemment': 'Recently',
    'Chemin suivi de lien en lien': 'Path followed from link to link',
    'Cette note est dans la corbeille.': 'This note is in the bin.',
    'Restaurer': 'Restore',
    'Titre': 'Title',
    'Titre de la note': 'Title of the note',
    'Contenu de la note': 'Content of the note',
    'Contenu de la note en Markdown': 'Content of the note in Markdown',
    'Liens de la note': 'Links of the note',
    'Graphe': 'Graph',
    'Notes à montrer': 'Notes to show',
    'Notes apparentées': 'Related notes',
    'Masquer les notes seules': 'Hide unlinked notes',
    'Modèles': 'Templates',
    'Dézoomer': 'Zoom out',
    'Zoomer': 'Zoom in',
    'Tout voir': 'Fit',
    'Fermer le graphe (Échap)': 'Close the graph (Esc)',
    'Fermer le graphe': 'Close the graph',
    "Graphe des notes : survolez une note pour lire son titre, cliquez pour l'ouvrir": 'Graph of notes: hover a note to read its title, click to open it',
    'Carnet de la note': 'Notebook of the note',
    'Carnet': 'Notebook',
    'séparés par des virgules': 'separated by commas',
    'Ajouter aux raccourcis': 'Add to shortcuts',
    'Graphe de cette note': 'Graph of this note',
    'Voir le Markdown': 'View Markdown',
    'Mettre à la corbeille': 'Move to bin',
    'Mise en forme': 'Formatting',
    'Sous-titre': 'Subheading',
    'Citation': 'Quote',
    'Gras (Cmd + B)': 'Bold (Cmd + B)',
    'Gras': 'Bold',
    'Italique (Cmd + I)': 'Italic (Cmd + I)',
    'Italique': 'Italic',
    'Barré': 'Strikethrough',
    'Code': 'Code',
    'Code dans le texte': 'Inline code',
    'Lien (Cmd + K)': 'Link (Cmd + K)',
    'Insérer un lien': 'Insert a link',
    'Liste à puces': 'Bulleted list',
    'Liste numérotée': 'Numbered list',
    'Liste de cases à cocher': 'Checklist',
    'Insérer : liste, cases, tableau, pièce jointe…': 'Insert: list, checkboxes, table, attachment…',
    'Insérer un bloc': 'Insert a block',
    'Cases à cocher': 'Checkboxes',
    'Bloc de code': 'Code block',
    'Tableau': 'Table',
    'Insérer un tableau': 'Insert a table',
    'Ligne de séparation': 'Divider',
    'Joindre une image ou un fichier': 'Attach an image or a file',
    'Joindre un fichier': 'Attach a file',
    'Annuler': 'Cancel',
    'Valider': 'OK',
    'Pile': 'Stack',
    'Nom de la nouvelle pile': 'Name of the new stack',
    'Ranger': 'Move',
    "Un carnet de notes qui relie vos idées. Essayez-le avec des notes d'exemple : elles restent dans ce navigateur, rien n'est envoyé.":
      'A notebook that links your ideas. Try it with sample notes: they stay in this browser, nothing is sent.',
    'Essayer la démo': 'Try the demo',
    'Ouvrir mes notes, rangées dans un dépôt GitHub privé': 'Open my notes, kept in a private GitHub repository',
    "Le dépôt et la clé d'accès « fine-grained » (Contents : lecture et écriture, sur ce seul dépôt) se préparent en quelques minutes : voir le guide « Téléphone » du projet. La clé reste sur cet appareil.":
      'The repository and the fine-grained access key (Contents: read and write, on that repository only) take a few minutes to set up: see the "On your phone" guide of the project. The key stays on this device.',
    'Dépôt des notes': 'Notes repository',
    'pseudo/mes-notes': 'you/my-notes',
    "Clé d'accès": 'Access key',
    'Ouvrir': 'Open',
    'Chercher une note ou une commande…': 'Find a note or a command…',
    'Chercher une note ou une commande': 'Find a note or a command',
    'Résultats': 'Results',
    '↑ ↓ pour choisir · Entrée pour ouvrir · Échap pour fermer': '↑ ↓ to choose · Enter to open · Esc to close',

    // --- app.js ---
    'Erreur {0}': 'Error {0}',
    'je rassemble…': 'gathering…',
    'je cherche…': 'searching…',
    'je relie…': 'linking…',
    'je déduis…': 'deducing…',
    "j'envoie…": 'sending…',
    'Déplier le tag « {0} »': 'Expand tag “{0}”',
    'Replier le tag « {0} »': 'Collapse tag “{0}”',
    'Options du carnet « {0} »': 'Options for notebook “{0}”',
    'Déplier la pile « {0} »': 'Expand stack “{0}”',
    'Replier la pile « {0} »': 'Collapse stack “{0}”',
    'Options de la pile « {0} »': 'Options for stack “{0}”',
    'Pile vide : glissez un carnet ici': 'Empty stack: drag a notebook here',
    'Aucun tag pour le moment': 'No tags yet',
    'Tous les tags': 'All tags',
    'Dans les raccourcis': 'In shortcuts',
    'Supprimée le {0}': 'Deleted on {0}',
    'Créée le {0}': 'Created on {0}',
    'Modifiée le {0}': 'Modified on {0}',
    '{0} note': '{0} note',
    '{0} notes': '{0} notes',
    'Aucune note ne contient « {0} ».': 'No note contains “{0}”.',
    'Aucune note ne contient « {0} » dans cette vue.': 'No note in this view contains “{0}”.',
    'La corbeille est vide.': 'The bin is empty.',
    "Aucun raccourci. Cliquez sur ☆ dans une note pour l'ajouter ici.": 'No shortcuts. Click ☆ in a note to add it here.',
    'Aucune note avec ce tag ici.': 'No note with this tag here.',
    'Aucune note ici. Cliquez sur « Nouvelle note » pour commencer.': 'No notes here. Click “New note” to start.',
    ' (titres)': ' (titles)',
    'Effacer la recherche': 'Clear the search',
    'Retirer le filtre de tag': 'Remove the tag filter',
    ' · Source : ': ' · Source: ',
    'Retirer des raccourcis': 'Remove from shortcuts',
    "Impossible d'ouvrir la note : {0}": 'Could not open the note: {0}',
    'Modifications en cours…': 'Saving changes…',
    'Enregistré à {0}': 'Saved at {0}',
    'Non enregistré : {0}': 'Not saved: {0}',
    "La note n'a pas pu être enregistrée : {0}": 'The note could not be saved: {0}',
    'Impossible de créer la note : {0}': 'Could not create the note: {0}',
    'Déplacée dans « {0} »': 'Moved to “{0}”',
    'Retirée de son carnet': 'Removed from its notebook',
    'Impossible de déplacer la note : {0}': 'Could not move the note: {0}',
    '« {0} » est dans la corbeille.': '“{0}” is in the bin.',
    'Impossible de supprimer la note : {0}': 'Could not delete the note: {0}',
    'Impossible de remettre la note : {0}': 'Could not bring the note back: {0}',
    '« {0} » est restaurée.': '“{0}” is restored.',
    '« {0} » est restaurée dans « {1} ».': '“{0}” is restored to “{1}”.',
    'Impossible de restaurer la note : {0}': 'Could not restore the note: {0}',
    'Nouveau carnet': 'New notebook',
    'Nom du carnet': 'Name of the notebook',
    'Créer': 'Create',
    'Renommer le carnet': 'Rename the notebook',
    'Nouveau nom': 'New name',
    'Renommer': 'Rename',
    'Carnet renommé en « {0} ».': 'Notebook renamed to “{0}”.',
    'Supprimer le carnet « {0} » ?': 'Delete notebook “{0}”?',
    "Sa note ira dans la corbeille, d'où vous pourrez la restaurer.": 'Its note will go to the bin, where you can restore it.',
    "Ses {0} notes iront dans la corbeille, d'où vous pourrez les restaurer.": 'Its {0} notes will go to the bin, where you can restore them.',
    'Ce carnet est vide.': 'This notebook is empty.',
    'Supprimer le carnet': 'Delete the notebook',
    'Carnet « {0} » supprimé.': 'Notebook “{0}” deleted.',
    'Carnet « {0} » supprimé : ses notes sont dans la corbeille.': 'Notebook “{0}” deleted: its notes are in the bin.',
    "Impossible d'enregistrer les piles : {0}": 'Could not save the stacks: {0}',
    'Ranger le carnet « {0} »': 'Move notebook “{0}”',
    'Nouvelle pile': 'New stack',
    'Nom de la pile (elle regroupe des carnets)': 'Name of the stack (it groups notebooks)',
    'La pile « {0} » existe déjà.': 'The stack “{0}” already exists.',
    "Pile « {0} » créée. Glissez-y des carnets, ou utilisez le menu ⋯ d'un carnet.": 'Stack “{0}” created. Drag notebooks onto it, or use a notebook’s ⋯ menu.',
    'Renommer la pile': 'Rename the stack',
    'Supprimer la pile « {0} » ?': 'Delete stack “{0}”?',
    'Son carnet et ses notes restent : il passe simplement hors pile.': 'Its notebook and notes stay: it simply leaves the stack.',
    'Ses {0} carnets et leurs notes restent : ils passent simplement hors pile.': 'Its {0} notebooks and their notes stay: they simply leave the stack.',
    'Cette pile est vide.': 'This stack is empty.',
    'Supprimer la pile': 'Delete the stack',
    'Nouvelle pile…': 'New stack…',
    'Renommer…': 'Rename…',
    'Ranger dans une pile…': 'Move to a stack…',
    'Supprimer le carnet…': 'Delete notebook…',
    'Renommer la pile…': 'Rename stack…',
    'Supprimer la pile…': 'Delete stack…',
    'Nouveau carnet…': 'New notebook…',
    'Nouvelle note depuis un modèle…': 'New note from a template…',
    'La recherche a échoué : {0}': 'The search failed: {0}',
    "Cette note n'existe pas encore": 'This note does not exist yet',
    "Aucune note ne s'appelle « {0} ». La créer maintenant ?": 'No note is called “{0}”. Create it now?',
    'Créer la note': 'Create the note',
    'Relier': 'Link',
    'Transformer la mention en lien [[ ]] dans « {0} »': 'Turn the mention into a [[ ]] link in “{0}”',
    'Ajouter un lien vers « {0} » à la fin de cette note': 'Add a link to “{0}” at the end of this note',
    'Recherche des liens…': 'Looking for links…',
    '∵ parce que': '∵ because',
    'Aucune note ne mène à celle-ci. Tapez [[ dans une autre note pour en créer.': 'No note leads here. Type [[ in another note to create one.',
    'Les notes qui mènent à celle-ci (rétroliens)': 'The notes that lead here (backlinks)',
    '∴ donc': '∴ therefore',
    'Cette note ne mène encore à aucune autre. Tapez [[ pour relier une idée.': 'This note does not lead anywhere yet. Type [[ to link an idea.',
    'Les notes vers lesquelles celle-ci mène (ses liens [[ ]])': 'The notes this one leads to (its [[ ]] links)',
    'Mentions non liées': 'Unlinked mentions',
    'Aucune autre note ne cite ce titre.': 'No other note mentions this title.',
    "Aucune note proche trouvée (calculé sur cet appareil, d'après les mots en commun).": 'No related note found (computed on this device, from the words in common).',
    "La mention n'a pas été retrouvée dans « {0} ».": 'The mention was not found in “{0}”.',
    '« {0} » pointe maintenant vers cette note.': '“{0}” now links to this note.',
    'Impossible de relier les notes : {0}': 'Could not link the notes: {0}',
    'Ouvrir cette note': 'Open this note',
    '∴ ça rappelle ': '∴ reminds me of ',
    'Mettre à jour les liens ?': 'Update the links?',
    '{0} note pointe vers « {1} ». La faire pointer vers « {2} » ?': '{0} note links to “{1}”. Point it to “{2}”?',
    '{0} notes pointent vers « {1} ». Les faire pointer vers « {2} » ?': '{0} notes link to “{1}”. Point them to “{2}”?',
    'Mettre à jour': 'Update',
    "Un lien n'a pas pu être mis à jour : {0}": 'A link could not be updated: {0}',
    '{0} note mise à jour.': '{0} note updated.',
    '{0} notes mises à jour.': '{0} notes updated.',
    'Impossible de créer la note du jour : {0}': 'Could not create the daily note: {0}',
    'Aucun modèle pour le moment': 'No templates yet',
    'Les modèles sont les notes du carnet « {0} ». Créer ce carnet avec un premier modèle, « Note du jour » (utilisé aussi par le bouton Note du jour) ?':
      'Templates are the notes of the “{0}” notebook. Create that notebook with a first template, “Note du jour” (also used by the Daily note button)?',
    'Créer le modèle': 'Create the template',
    'Modèle créé : modifiez-le à votre goût. {{date}}, {{date-longue}}, {{heure}} et {{titre}} sont remplacés à la création.':
      'Template created: change it as you like. {{date}}, {{date-longue}}, {{heure}} and {{titre}} are replaced when a note is created.',
    'Impossible de créer le modèle : {0}': 'Could not create the template: {0}',
    "Impossible d'utiliser ce modèle : {0}": 'Could not use this template: {0}',
    'Nouvelle note depuis un modèle': 'New note from a template',
    'Nom du modèle…': 'Template name…',
    'Ranger les carnets': 'Hide the notebooks',
    'Afficher les carnets': 'Show the notebooks',
    'Ranger la liste des notes': 'Hide the list of notes',
    'Afficher la liste des notes': 'Show the list of notes',
    'Retirer cette note des raccourcis': 'Remove this note from shortcuts',
    'Ajouter cette note aux raccourcis': 'Add this note to shortcuts',
    'Carnet, tags et dates de cette note': 'Notebook, tags and dates of this note',
    'Revenir à la note mise en forme': 'Back to the formatted note',
    'Voir le Markdown de cette note': "View this note's Markdown",
    'Thème : passer en {0}': 'Theme: switch to {0}',
    'automatique': 'automatic',
    'clair': 'light',
    'sombre': 'dark',
    'Mon prénom…': 'My first name…',
    'Mettre cette note à la corbeille': 'Move this note to the bin',
    'Langue : English': 'Language: English',
    'Langue : français': 'Language: French',
    'Dans le texte': 'In the text',
    'Commandes': 'Commands',
    // Suite d'une note, revue de la semaine
    "Ça ressemble à la suite de « {0} ». L'ajouter à la fin ?": 'This looks like a follow-up to “{0}”. Add it at the end?',
    'Ajouter': 'Add',
    'Garder à part': 'Keep separate',
    'Ajouté le {0}': 'Added on {0}',
    'Ajouté à la suite de « {0} ».': 'Added at the end of “{0}”.',
    "Impossible d'ajouter la note à la suite : {0}": 'Could not add the note: {0}',
    "Impossible d'annuler : {0}": 'Could not undo: {0}',
    'Revue de la semaine du {0}': 'Weekly review, week of {0}',
    'Revue de la semaine': 'Weekly review',
    'Par idée': 'By idea',
    '{0} nouvelle note': '{0} new note',
    '{0} nouvelles notes': '{0} new notes',
    '{0} note reprise': '{0} note revisited',
    '{0} notes reprises': '{0} notes revisited',
    'Du lundi {0} au dimanche {1} : {2}.': 'From Monday, {0} to Sunday, {1}: {2}.',
    'Nouvelles notes': 'New notes',
    'Notes reprises': 'Notes revisited',
    'À ranger': 'To file',
    'Rapprochements': 'Connections',
    'Ces notes ont des mots rares en commun, mais aucun lien entre elles :': 'These notes share rare words, but no link yet:',
    '{0} et {1}': '{0} and {1}',
    'Votre revue de la semaine du {0} est prête.': 'Your weekly review for the week of {0} is ready.',
    'Aucune note ajoutée ni reprise la semaine du {0}.': 'No note added or revisited in the week of {0}.',
    'Impossible de préparer la revue : {0}': 'Could not prepare the review: {0}',
    'Hors pile': 'No stack',
    'Sans carnet': 'No notebook',
    'Voir aussi : ': 'See also: ',
    'Aller plus loin': 'Go further',
    'Aucun modèle ne correspond.': 'No template matches.',
    'Rien ne correspond.': 'Nothing matches.',
    'Créer la note « {0} »': 'Create the note “{0}”',
    'Chercher « {0} » dans toutes les notes': 'Search all notes for “{0}”',
    'Votre prénom': 'Your first name',
    "Pour la salutation de la page d'accueil": 'For the greeting on the home page',
    'Enregistrer': 'Save',
    'Chargement des notes…': 'Loading notes…',
    'Chargement des notes… {0}': 'Loading notes… {0}',
    'Impossible de charger les notes : {0}': 'Could not load the notes: {0}',
    'Graphe de « {0} »': 'Graph of “{0}”',
    'Graphe des notes': 'Graph of notes',
    '{0} lien [[ ]]': '{0} [[ ]] link',
    '{0} liens [[ ]]': '{0} [[ ]] links',
    '{0} rapprochement (pointillés)': '{0} similarity (dotted)',
    '{0} rapprochements (pointillés)': '{0} similarities (dotted)',
    'Adresse du lien': 'Link address',
    'Insérer': 'Insert',
    'Thème : {0}': 'Theme: {0}',
    'Thème : {0} (comme le système)': 'Theme: {0} (like the system)',
    '{0}. Cliquer pour changer.': '{0}. Click to change.',
    'Note vocale, {0} à {1}': 'Voice note, {0} at {1}',
    'Touchez le micro de votre clavier et parlez : le texte s’écrit dans la note.': 'Tap the microphone on your keyboard and speak: the text is written into the note.',
    'Lancez la dictée du système (deux fois Fn sur Mac, Windows + H sur Windows) et parlez.': 'Start your system’s dictation (Fn twice on a Mac, Windows + H on Windows) and speak.',
    'Bonjour': 'Good morning',
    'Bonsoir': 'Good evening',
    'Ouvrir la note d’où vient cette question': 'Open the note this question comes from',
    'Modifications à envoyer…': 'Changes to send…',
    'Envoi sur GitHub…': 'Sending to GitHub…',
    'Tout est enregistré sur GitHub ✓': 'Everything is saved on GitHub ✓',
    'Hors ligne : vos changements sont gardés et partiront au retour du réseau.': 'Offline: your changes are kept and will be sent when the network is back.',
    'Envoi impossible : {0}. Nouvel essai dans 30 s.': 'Could not send: {0}. Trying again in 30 s.',
    'erreur': 'error',
    "Indiquez le dépôt et la clé d'accès.": 'Enter the repository and the access key.',
    '{0} (indisponible)': '{0} (unavailable)',
    'Pièce jointe indisponible : {0}': 'Attachment unavailable: {0}',
    'Quitter la démo ?': 'Leave the demo?',
    "Les notes d'exemple et ce que vous y avez écrit seront effacés de ce navigateur.": 'The sample notes and what you wrote in them will be erased from this browser.',
    'Quitter la démo': 'Leave the demo',
    'Déconnecter cet appareil ?': 'Disconnect this device?',
    "La clé d'accès sera oubliée sur cet appareil. Vos notes restent sur GitHub.": 'The access key will be forgotten on this device. Your notes stay on GitHub.',
    'Déconnecter': 'Disconnect',
    'Démo : vos changements restent dans ce navigateur.': 'Demo: your changes stay in this browser.',
    "{0} note de l'ancienne version a été transférée dans vos fichiers.": '{0} note from the old version was moved into your files.',
    "{0} notes de l'ancienne version ont été transférées dans vos fichiers.": '{0} notes from the old version were moved into your files.',
    "Impossible d'ouvrir vos notes : {0}": 'Could not open your notes: {0}',
    'Le serveur de Carnet ne tourne pas. Double-cliquez sur « scripts/Carnet.command » dans le dossier du projet, puis rechargez la page.':
      'The Carnet server is not running. Double-click “scripts/Carnet.command” in the project folder (or run python3 serveur.py), then reload the page.',
    'Sans titre': 'Untitled',

    // --- editeur.js ---
    'Marquer comme fait': 'Mark as done',
    "« {0} » n'a pas pu être joint : {1}": '“{0}” could not be attached: {1}',
    'Notes à relier': 'Notes to link',
    'Lien vers « {0} » (nouvelle note)': 'Link to “{0}” (new note)',
    'La dictée ne marche que dans Safari : ce navigateur enverrait votre voix aux serveurs de Google. Ouvrez http://localhost:8765 dans Safari.':
      'Dictation only works in Safari: this browser would send your voice to Google’s servers. Open http://localhost:8765 in Safari.',
    'Ce navigateur ne sait pas transcrire la voix. Ouvrez http://localhost:8765 dans Safari.': 'This browser cannot transcribe speech. Open http://localhost:8765 in Safari.',
    'j’écoute…': 'listening…',
    'Arrêter la dictée (Échap)': 'Stop dictation (Esc)',
    'Impossible de lancer la dictée : {0}': 'Could not start dictation: {0}',
    "Safari n'a pas accès au micro. Autorisez-le pour ce site (Safari › Réglages pour localhost › Micro), puis recommencez.":
      'Safari has no access to the microphone. Allow it for this site (Safari › Settings for localhost › Microphone), then try again.',
    'La reconnaissance vocale est désactivée. Activez la dictée dans Réglages Système › Clavier › Dictée, puis recommencez.':
      'Speech recognition is turned off. Turn on dictation in System Settings › Keyboard › Dictation, then try again.',
    'Aucun micro trouvé.': 'No microphone found.',
    "La reconnaissance vocale d'Apple ne répond pas. Vérifiez la connexion internet.": "Apple's speech recognition does not answer. Check the internet connection.",
    "Cette langue n'est pas disponible pour la dictée sur ce Mac.": 'This language is not available for dictation on this Mac.',
    "La dictée s'est arrêtée ({0}).": 'Dictation stopped ({0}).',

    // --- markdown.js ---
    "Cette note n'existe pas.": 'This note does not exist.',
    'Chargement…': 'Loading…',

    // --- depot-github.js et serveur.py (messages d'erreur) ---
    'Pas de connexion à GitHub.': 'No connection to GitHub.',
    "Clé d'accès GitHub refusée ou expirée.": 'GitHub access key refused or expired.',
    "Cette clé d'accès ne donne pas accès au dépôt des notes.": 'This access key does not give access to the notes repository.',
    'Erreur GitHub {0}': 'GitHub error {0}',
    'Notes de démonstration introuvables.': 'Demo notes not found.',
    "Démo : rien n'est envoyé.": 'Demo: nothing is sent.',
    'Introuvable dans la démo.': 'Not found in the demo.',
    'Dépôt trop grand pour être lu en une fois.': 'Repository too large to be read at once.',
    'Nom de carnet vide.': 'Empty notebook name.',
    'Le carnet « {0} » existe déjà.': 'The notebook “{0}” already exists.',
    'Carnet inconnu : « {0} ».': 'Unknown notebook: “{0}”.',
    'Carnet inconnu.': 'Unknown notebook.',
    'Fichier trop gros (50 Mo au maximum).': 'File too large (50 MB at most).',
    'Fichier vide.': 'Empty file.',
    'Liste de piles attendue.': 'A list of stacks was expected.',
    'Note introuvable dans la corbeille.': 'Note not found in the bin.',
    'Note introuvable.': 'Note not found.',
    'Introuvable.': 'Not found.',
    'Route inconnue.': 'Unknown route.',
    'Erreur interne du serveur.': 'Internal server error.',
    'Écrivez le dépôt sous la forme « pseudo/nom-du-depot ».': 'Write the repository as “username/repository-name”.',
  };

  // Les messages d'erreur avec une valeur, venus du serveur ou de GitHub, déjà remplis.
  const MOTIFS = [
    [/^Le carnet « (.+) » existe déjà\.$/, 'Le carnet « {0} » existe déjà.'],
    [/^Carnet inconnu : « (.+) »\.$/, 'Carnet inconnu : « {0} ».'],
  ];

  function remplir(modele, valeurs) {
    return modele.replace(/\{(\d+)\}/g, (m, i) => (valeurs[i] !== undefined ? String(valeurs[i]) : m));
  }

  /** Le texte dans la langue de l'interface, avec ses valeurs à la place de {0}, {1}… */
  function t(texte, ...valeurs) {
    if (texte == null) return texte;
    let modele = code === 'en' ? EN[texte] : undefined;
    if (modele === undefined && code === 'en') {
      for (const [motif, cle] of MOTIFS) {
        const m = motif.exec(texte);
        if (m) return remplir(EN[cle], m.slice(1));
      }
    }
    return remplir(modele ?? texte, valeurs);
  }

  /** Singulier ou pluriel selon n (en français, 0 et 1 sont au singulier). {0} est n. */
  function tn(n, singulier, pluriel, ...valeurs) {
    const un = code === 'fr' ? n <= 1 : n === 1;
    return t(un ? singulier : pluriel, n, ...valeurs);
  }

  /** Traduit les textes fixes de la page (index.html), une fois au démarrage. */
  function traduirePage(racine = document.body) {
    document.documentElement.lang = code;
    if (code === 'fr') return;
    const marcheur = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT);
    for (let noeud = marcheur.nextNode(); noeud; noeud = marcheur.nextNode()) {
      if (noeud.parentElement?.closest('[translate="no"]')) continue; // le nom de l'app
      const brut = noeud.nodeValue;
      const texte = brut.trim();
      if (texte && EN[texte] !== undefined) noeud.nodeValue = brut.replace(texte, EN[texte]);
    }
    for (const element of racine.querySelectorAll('[title], [aria-label], [placeholder], [alt]')) {
      for (const attribut of ['title', 'aria-label', 'placeholder', 'alt']) {
        const valeur = element.getAttribute(attribut);
        if (valeur && EN[valeur] !== undefined) element.setAttribute(attribut, EN[valeur]);
      }
    }
  }

  function changer(nouveau) {
    try { localStorage.setItem(CLE, nouveau); } catch { /* navigation privée */ }
    location.reload();
  }

  return { code, locale, t, tn, traduirePage, changer };
})();
