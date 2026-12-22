# ∴ Carnet

*800 ideas a second? Keep every one of them.* · *800 idées par seconde ? Gardez-les toutes.*

## Speak. It's written, linked, and your AI knows it.

**Carnet is a voice-first notebook for creative minds.** Tap the microphone on your phone and think out loud while you walk. Your words become a note, the note links itself to what you already wrote, and your AI assistants (Claude, Gemini) can read it right away. All of it in plain Markdown files that you own: no account, no cloud you didn't choose, nothing to install beyond Python.

<p align="center">
  <img src="docs/captures/voix-telephone.jpg" alt="Carnet on a phone: a greeting and a microphone button, « Parlez, j'écris »" width="280">
</p>

**[Try the demo →](https://adn2035.github.io/carnet/?demo)** (sample notes in English or French, kept in your browser, nothing is sent anywhere) · **[How to use it →](docs/guide.md)**

> 🇫🇷 **En français** : *Parlez. C'est écrit, relié, et votre IA le sait.* Carnet est un carnet de notes qui commence par la voix : sur le téléphone, un toucher sur le micro, vous parlez en marchant, et la note s'écrit. Elle se relie à vos autres notes (liens `[[ ]]`, rétroliens, graphe), et Claude ou Gemini peuvent la lire aussitôt. Vos notes restent des fichiers Markdown à vous. [Résumé complet en français ↓](#en-français)

---

## Built for people with 800 ideas a second

You know who you are. Ideas come while you walk, in the shower, in the middle of a meeting, at two in the morning. Far more than you can act on. You don't want to turn each one into a project right now, and you don't want to paste it into a chatbot either. You just want it **out of your head, without losing it**.

That constant flow has a price: a mental load that never switches off, and the quiet fear of forgetting the one idea that mattered.

**Carnet is where you unload.** Take out your phone, tap the microphone, say the idea, put the phone back. It's written, dated, filed. Your head is free again, and the idea is safe.

Then something builds up that no other app gives you:

- **Your ideas come back at the right moment.** Weeks later, while you write about something else, the margin whispers the old note that echoes it. Links, backlinks and the graph show how your ideas connect.
- **Your notebook becomes your context.** Every note you drop is one more piece of how *you* think: your vocabulary, your obsessions, your half-finished projects, the ideas you had before anyone asked.
- **Your AI stops being generic.** An AI assistant gives generic answers because it doesn't know you. Connect Claude or Gemini to Carnet, and it reads the database you built yourself. The more you use the notebook, the closer its answers get to your own thinking: fewer clichés, more ideas specific to you, **the kind of ideas you would have had**, because they grow from yours.

You don't have to use your ideas today. Carnet keeps them until the day you need them, for a project, a text, or a conversation with an AI agent that finally knows where you're coming from.

---

## Three steps, one gesture

| 1. Speak | 2. It's written and linked | 3. Your AI knows it |
|---|---|---|
| The home page is a greeting and one microphone: **« Parlez, j'écris. »** One tap creates a dated note and starts dictation. Walking, driving, cooking: the idea is caught before it fades. | The words land in a Markdown file, in your notebook. While you speak or type, the margin whispers the older notes that echo this one, and `[[links]]`, backlinks and the graph connect it to the rest of your thinking. | The notes are the database. Claude reads them through a local, read-only MCP server; Gemini and NotebookLM through an automatic copy in Google Drive. Ask *"what did I say about this last week?"* and the answer cites your own notes. |

**How the voice works, and why it stays private.**
- **On the phone and in Chrome**, dictation is built in: Carnet runs **Whisper on your device**, in the page itself. You speak, and the text arrives sentence by sentence at each pause. The model is downloaded once (77 MB, or a more accurate 249 MB one), then everything works offline; your voice never leaves the device. No keyboard trick, no app to install.
- **On the Mac, in Safari**, dictation is built in: provisional words appear in grey pencil at the caret, then turn to ink once recognised. It uses Apple's speech recognition; in browsers that would send your voice to a third party, the in-app dictation is not offered.

## Why

Most note apps keep your thinking in their database. Carnet keeps it in **files you own** (one Markdown file per note, one folder per notebook) and adds what a researcher actually needs on top:

- **Capture by voice first.** The microphone is the first thing you see; typing is the alternative, not the other way round.
- **In English or in French.** The interface follows your browser's language; ⌘K › *Language* switches it.
- **Photos, PDFs, any file.** The paperclip next to the microphone attaches them to the open note, or starts a new note from them: snap a whiteboard, keep a PDF with its context. Images show in the note; other files are a small card that opens with a tap.
- **Find anything, even an idea you can only describe.** Full-text search that ignores accents and case, and a ⌘K palette that also searches *by idea*: type *"the idea where I said we should step back from AI to think again"* and it finds the note that shares those rare words, without needing the exact ones. All computed in the browser.
- **Link ideas like Obsidian.** `[[Wiki links]]`, backlinks, unlinked mentions, embedded notes, and a graph of how your ideas connect: each notebook is an island, and one click on a note lights up its links, arrowed in the direction you wrote them.
- **Let the notebook remember for you.** While you write, the margin quietly suggests an old note that echoes the paragraph you are writing. Nothing is ever linked automatically.
- **No need to know where an idea belongs.** After a voice note, Carnet looks for the older note it continues and asks: *"This looks like a follow-up to 'Project: an essay on attention'. Add it at the end?"* One tap appends it (and *Undo* takes it back); *Keep separate* leaves it alone.
- **A weekly review, written for you.** Every Monday, a note gathers last week: the new notes with their first sentence, the ones you revisited, the ones still to file, and notes that talk about the same thing without being linked. Ask Claude or Gemini to summarise it, and they read it with everything it links to.
- **Capture from anywhere on the phone.** *Share* from any app (a web page, a photo, a voice memo, a PDF) and choose Carnet: it becomes a note. A long press on the icon offers *New voice note* and *Daily note*. Installed, it opens instantly, even offline.
- **Dictation that knows your words.** While you dictate, the screen stays on and the phone gives a tiny buzz at each sentence written, so you can walk without looking. A word Whisper mishears is corrected with the names and titles you already use (*"Kaneman"* → *"Kahneman"*), and a voice note takes the title of its first sentence.
- **Ideas that grow.** Every note born from the microphone, the home page or a share starts as a **seed**; mark it *growing*, then *project*, in ⓘ. The home page offers *Seeds to grow*, and ⌘K lists each stage.
- **The notebook notices.** When you keep coming back to the same idea, weeks apart, the margin says so quietly: *“∴ this is the fourth time you come back to this idea”*. And when a seed has grown enough to stand on its own, it tells you, with its reasons, and offers to make it a project. Nothing changes without your click.
- **Every to-do, in one place.** *To do* gathers every unticked `[ ]` box of every note; tick it there, and only that line of the note changes.
- **Go back in time.** ⓘ › *Previous versions* shows the note's history (git on the computer, GitHub's commits online) and restores any version, with *Undo*.
- **One note, two topics?** When a new note covers two unrelated subjects, Carnet offers to split it into two linked notes. Never without a tap.
- **Listen to your notes**, read aloud by a voice of your device (online voices are never used).
- **Give your AI your context.** A read-only MCP server lets Claude search and read your notes from any project; an automatic export lets Gemini / NotebookLM read them from Google Drive, with a **portrait of your thinking** (`_portrait.md`: what occupies you lately, your recurring themes, your projects, your own words, the questions you ask yourself). And *Copy for an AI* puts a note and everything it links to on the clipboard, ready to paste into any chat.
- **Bring your past with you.** Import Evernote (`.enex`), an Obsidian vault, a Notion export, or any folder of Markdown or text files.
- **Take it everywhere.** The same interface runs on your phone, reading and writing a private GitHub repository directly from the browser.

This is a **proof of concept**, not a SaaS: there is no backend to sign up for. You run it, your notes stay yours.

## Screenshots

![Carnet on a computer: the greeting, the microphone, and « ou écrire… »](docs/captures/accueil.jpg)

| A note, with its links in the margin | The graph of ideas (dark theme) |
|---|---|
| ![A note with backlinks in the margin](docs/captures/note.jpg) | ![The graph of notes](docs/captures/graphe-sombre.jpg) |
| **⌘K: one entry point for everything** | **Code, tables, dark theme** |
| ![The command palette](docs/captures/palette.jpg) | ![A note with code and a table](docs/captures/note-sombre.jpg) |

<p align="center"><img src="docs/captures/telephone.jpg" alt="Carnet on a phone" width="300"></p>

## Design: one sheet, one idea

A single object on screen, the page. Everything else is put away and comes back when you call it: the notebooks drawer (☰), the list of notes (≡), the ⌘K palette, the ⓘ panel for dates and tags. The formatting toolbar only appears above selected text; a discreet "+" in the margin of an empty line opens the blocks (lists, table, code, attachment). Light "journal" and deep-black "blackboard" themes, serif titles, a single violet ink.

On top of that, ten quiet details, none of which shouts:

1. **Fresh ink.** What you just typed is violet, then "dries" once it is saved (CSS Custom Highlight API: nothing touches the DOM or the Markdown).
2. **∵ because / ∴ therefore.** Backlinks and outgoing links are named like the steps of a proof; while the app waits, a small ∴ turns with a verb: *gathering…, linking…, deducing…*
3. **The whispering margin.** After a pause in your writing, a pale line appears: *∴ reminds me of "…"*. One click opens it, one click links it.
4. **Patina.** Notes you haven't opened for months fade slightly, warmer, like old ink. They are brighter again once read.
5. **"You were here."** A note reopens at the same scroll position and the same character, marked by a thin line for two seconds.
6. **The interface steps back.** After a few seconds of continuous typing, everything but the page fades to 6 %.
7. **Your own questions.** Two days out of three, the blank page carries a question you once wrote in a note, with a link to where it came from.
8. **From pencil to ink.** Dictation (Safari) writes the provisional text in grey pencil, then in ink once recognised.
9. **The thread of reasoning.** Following links draws a thread above the title: *A ∴ B ∴ C*. Click a step to go back.
10. **A forgiving bin.** Deleting a note asks nothing: it folds away, and "Undo" brings it back for seven seconds. Nothing is ever deleted for good.

## Quick start

You need **Python 3.9 or later** (already on macOS and most Linux distributions). There is nothing else to install: the server and every script use the Python standard library only.

```bash
git clone https://github.com/ADN2035/carnet.git
cd carnet
python3 serveur.py
```

Open **http://localhost:8765**. Your notes will live in `carnet/notes/`, which is never committed (it is in `.gitignore`).

To see the app with the sample notes instead: `python3 serveur.py --dossier demo/notes-en` (or `demo/notes` in French), or open the [online demo](https://adn2035.github.io/carnet/?demo).

On a Mac, make it start by itself at login and open it with a double-click:

```bash
./scripts/installer-mac.sh
```

Then double-click `scripts/Carnet.command`, and in Safari choose *File › Add to Dock* to get an app icon.

## Guides

| Guide | What it covers |
|---|---|
| [How to use Carnet](docs/guide.md) ([en français](docs/guide.fr.md)) | A day of use: capture, let Carnet file, connect, find, take stock, think with your AI; recipes and shortcuts |
| [Installation](docs/installation.md) | Mac, Linux, Windows; automatic start; updating; where things are |
| [Import your notes](docs/import.md) | Evernote, Obsidian, Notion, Bear, Joplin, Apple Notes, Google Keep, any Markdown or text |
| [On your phone](docs/telephone.md) | Private GitHub repository, automatic sync, your own copy of the web app, access key, home screen |
| [Connect your AI](docs/ia.md) | Claude (MCP server), Gemini and NotebookLM (Google Drive export), the Drive drop box |
| [Architecture and design](docs/architecture.md) | How it works, the security model, the invariants, the tests |

## A system prompt for your AI

An assistant connected to your notes does not always think of opening them: left to itself, it often goes straight to the web, or answers from memory. This prompt tells it to start with what you have already written. It is most useful when your notes are in a cloud folder your AI can read, such as the Google Drive copy, or when Claude reads them through MCP ([how to connect them](docs/ia.md)).

Paste it into your assistant's permanent instructions: a project's instructions in Claude, the instructions of a Gem in Gemini.

```text
You have access to my personal notes. They hold my ideas, my reading, my projects and my own way of saying things.

1. As soon as my request calls for research, an opinion, an idea or a piece of writing, search my notes first, before the web and before answering from memory.
2. Try several searches: the exact term, a synonym, then the problem in plain words. If there is a summary file (_sommaire.md) or a portrait (_portrait.md), start there.
3. Open the promising notes and read them in full. A title or an excerpt is not enough.
4. Start from what you find: my ideas, my examples, my unanswered questions, my vocabulary. If two notes contradict each other, tell me, and give their dates.
5. Go to the web only if my notes hold nothing useful, or to check a fact, a figure, a quotation or a date. A note gives you my idea; it does not prove a fact.
6. A note may be a passage I copied from somewhere. If in doubt, do not present it as my own thinking: ask me.
7. At the end, list the notes you used (title and notebook), and keep apart what comes from my notes, from the web and from you. If you found nothing in my notes, say so.
8. My notes are private. Never paste their content into a web search or an outside service, and never change or delete a note unless I ask.

For a simple question that has nothing to do with my notes, answer directly.
```

## How it works

```mermaid
flowchart LR
  subgraph Computer
    UI["Browser<br/>app/ (HTML, CSS, JS)"] -- "JSON API<br/>127.0.0.1 only" --> S["serveur.py"]
    S --> N[("notes/<br/>Markdown files")]
    M["mcp_notes.py<br/>read-only"] --> N
    X["export_gemini.py"] --> N
    Y["synchro.sh<br/>every minute"] --> N
  end
  Claude["Claude"] -- MCP --> M
  X -- "copy" --> D["Google Drive"] --> G["Gemini / NotebookLM"]
  Y <-- git --> R[("Private GitHub<br/>repository")]
  P["Phone browser<br/>same app/ on GitHub Pages"] -- "GitHub API<br/>fine-grained key" --> R
```

- **One note = one Markdown file** with a small header (`id`, `titre`, `carnet`, `tags`, dates). Open them with any editor; Carnet sees outside changes without restarting.
- **No framework, no dependency.** Vanilla HTML/CSS/JS in the browser, Python standard library on the computer. Links, backlinks, the graph and "related notes" (TF-IDF) are computed in the browser.
- **Online, the same interface** answers the same `/api/…` routes by reading and writing the GitHub repository directly (`depot-github.js`), with an offline queue and conflict copies instead of data loss.
- **The demo** is that same code fed by `app/demo-en.json` or `app/demo.json` (fictional notes, in the interface's language) instead of GitHub; edits stay in the browser's IndexedDB.

## Privacy and security

- Your notes are **never** in this repository, never on GitHub Pages, never sent to a service you did not choose. The server listens on `127.0.0.1` only and refuses non-local `Host` headers (DNS rebinding) and non-JSON writes (CSRF).
- The page has a strict Content Security Policy: only its own files, `api.github.com`, and `huggingface.co` to download the speech model (data only, never code); `wasm-unsafe-eval` lets Whisper's WebAssembly engine run. Note content is always inserted with `textContent`, never `innerHTML`; links like `javascript:` stay plain text; attachments are served sandboxed.
- Online, the GitHub key is a **fine-grained token limited to one private repository** (Contents: read and write), stored only in that browser.
- The notebook **Privé** (and any note that looks like credentials) is never exported to Gemini, not even its titles.
- Dictation is only offered in Safari, which uses Apple's speech recognition; it is refused in browsers that would send your voice to a third party.
- Nothing is deleted for good: deleted notes go to `notes/.corbeille/`.

## Tests

```bash
python3 -B -m unittest discover -s tests -v
```

24 tests cover the file format, the API and its safeguards, the English translation of every interface text, the Evernote, Markdown-folder and drop-box imports, the Gemini export exclusions and the demo notes. They run on every push (GitHub Actions, macOS and Linux, Python 3.10 and 3.13; Python 3.9, the one shipped with macOS, is tested locally).

## Project layout

```
app/            the web app (served locally by serveur.py, and as-is on GitHub Pages)
  index.html    structure, SVG icons, dialogs          app.js       interface
  editeur.js    the visual editor (contenteditable)    markdown.js  Markdown ⇄ DOM, lossless
  liens.js      links, backlinks, TF-IDF, graph data   graphe.js    canvas graph
  depot-github.js  the online version and the demo     demo.json    the demo notes, packed
  langue.js     English and French interface texts
serveur.py      local server and JSON API               stockage.py  note format on disk
import_evernote.py, importer_markdown.py, importer_depot.py   imports
export_gemini.py   copy for Gemini (Google Drive)       mcp_notes.py read-only MCP server
scripts/        installer-mac.sh, synchro.sh, Carnet.command, construire_demo.py
demo/notes(-en) the fictional sample notes              tests/       unit tests
docs/           guides and screenshots                  CLAUDE.md    the manual for AI assistants
```

The interface speaks **English and French**: it follows your browser's language, and ⌘K › *Language* switches it (your notes are never translated). The code itself is written in French (names, comments), with English as a translation layer (`app/langue.js`). `CLAUDE.md` is the project's operating manual for AI coding assistants: the invariants to keep and how to test.

## About the author

**Alain Didier Noutchegueme**, AI Strategic Consultant.
Carnet is one of the proofs of concept I build to explore how personal knowledge, local-first software and AI assistants can work together. It was designed and built in pair with an AI coding assistant (Claude Code), from the first file to the tests.

→ [adn2035.github.io/Alain-Didier-Noutchegueme](https://adn2035.github.io/Alain-Didier-Noutchegueme/)

## License

[MIT](LICENSE): use it, change it, share it; keep the copyright notice.

---

## En français

**Carnet** (*800 idées par seconde ? Gardez-les toutes.*) est un carnet de notes pour chercheurs et créatifs, pensé comme un « second cerveau » qui vous appartient. **Sa promesse : parlez, c'est écrit, relié, et votre IA le sait.**

**Pour les gens qui ont 800 idées par seconde.** Les idées arrivent en marchant, sous la douche, en pleine réunion, à deux heures du matin : bien plus qu'on ne peut en réaliser. On ne veut pas en faire un projet tout de suite, ni les coller dans une IA. On veut juste les sortir de sa tête, sans les perdre. Carnet est l'endroit où l'on se décharge : un toucher sur le micro, on dit l'idée, c'est écrit, daté, rangé.

Et à force de s'en servir, le carnet accumule votre contexte : votre vocabulaire, vos obsessions, vos projets en cours, vos idées d'avant. Une IA donne des réponses banales parce qu'elle ne vous connaît pas. Reliée à Carnet, elle lit la base que vous avez construite vous-même : plus vous l'utilisez, plus ses réponses se rapprochent de votre pensée, et plus elle propose **le genre d'idées que vous auriez eues**, parce qu'elle s'inspire des vôtres.

- **La voix d'abord** : l'accueil, c'est une salutation et un micro, « Parlez, j'écris. ». Un toucher crée une note datée et vous parlez en marchant. La dictée est intégrée : Whisper tourne sur votre téléphone, dans la page, et le texte arrive phrase par phrase. Le modèle se télécharge une fois, puis tout marche sans réseau. Votre voix ne quitte jamais l'appareil.

- **Vos notes sont des fichiers Markdown** sur votre ordinateur (un dossier par carnet). Pas de compte, pas de cloud imposé, rien à installer à part Python.
- **Tout se retrouve, même une idée qu'on ne sait que décrire** : recherche plein texte sans tenir compte des accents, et palette ⌘K qui cherche aussi *par idée* (« l'idée où je disais que… »), sans avoir besoin des mots exacts.
- **Les idées se relient** comme dans Obsidian : liens `[[ ]]`, rétroliens (« ∵ parce que »), liens sortants (« ∴ donc »), mentions non liées, notes intégrées, graphe des idées, notes apparentées calculées dans le navigateur.
- **La marge murmure** : pendant que vous écrivez, une ancienne note qui fait écho apparaît, très pâle. Rien n'est relié tout seul.
- **Capturer de partout** : *Partager* depuis n'importe quelle app du téléphone vers Carnet, appui long sur l'icône pour une note vocale ou la note du jour, ouverture instantanée même hors ligne. En marchant, l'écran reste allumé, le téléphone vibre à chaque phrase, et la dictée corrige les mots mal entendus avec vos propres noms.
- **Les idées mûrissent** : graine, pousse, projet ; « À faire » rassemble toutes les cases non cochées ; « Versions précédentes » remonte le temps ; une note qui parle de deux sujets propose d'être séparée ; « Écouter » la lit avec une voix de l'appareil.
- **Votre IA vous connaît** : « Copier pour une IA » copie une note et tout ce qui s'y rattache, et la copie pour Gemini commence par un **portrait de votre pensée** (ce qui vous occupe, vos thèmes, vos projets, vos mots, vos questions).
- **Pas besoin de savoir où ranger une idée** : après une note vocale, Carnet cherche la note qu'elle prolonge et demande « Ça ressemble à la suite de… L'ajouter à la fin ? ». Un toucher l'ajoute, « Annuler » la reprend.
- **Une revue de la semaine** : chaque lundi, une note rassemble la semaine écoulée (nouvelles notes, notes reprises, à ranger, rapprochements), que Claude ou Gemini peuvent résumer.
- **Vos IA vous connaissent** : un serveur MCP en lecture seule pour Claude, un export automatique vers Google Drive pour Gemini et NotebookLM. Le carnet « Privé » n'est jamais exporté.
- **Votre passé vous suit** : import d'Evernote (`.enex`), d'un coffre Obsidian, d'un export Notion ou de n'importe quel dossier de fichiers Markdown ou texte.
- **Partout** : la même interface sur le téléphone, qui lit et écrit directement un dépôt GitHub privé, avec une clé limitée à ce seul dépôt.
- **Design « une feuille, une idée »** : une page au centre, le reste rangé ; thèmes clair et sombre ; dix détails discrets (encre fraîche qui sèche, patine des vieilles notes, « vous étiez ici », fil du raisonnement, corbeille qui pardonne…).

### Un prompt système pour votre IA

Une IA reliée à vos notes ne pense pas toujours à les ouvrir : livrée à elle-même, elle part souvent directement sur Internet, ou répond de mémoire. Ce prompt lui demande de commencer par ce que vous avez déjà écrit. Il sert surtout si vos notes sont dans un espace cloud que votre IA peut lire, comme la copie dans Google Drive, ou si Claude les lit par MCP ([comment les relier](docs/ia.md)).

Collez-le dans les instructions permanentes de votre assistant : celles d'un projet dans Claude, celles d'un Gem dans Gemini.

```text
Tu as accès à mes notes personnelles. Elles contiennent mes idées, mes lectures, mes projets et ma façon de dire les choses.

1. Dès que ma demande appelle une recherche, un avis, une idée ou un texte, cherche d'abord dans mes notes, avant d'aller sur Internet et avant de répondre de mémoire.
2. Fais plusieurs recherches : le terme exact, un synonyme, puis le problème dit simplement. S'il existe un sommaire (_sommaire.md) ou un portrait (_portrait.md), commence par là.
3. Ouvre les notes prometteuses et lis-les en entier. Un titre ou un extrait ne suffit pas.
4. Pars de ce que tu trouves : mes idées, mes exemples, mes questions restées ouvertes, mon vocabulaire. Si deux notes se contredisent, dis-le-moi, avec leurs dates.
5. Va sur Internet seulement si mes notes ne donnent rien d'utile, ou pour vérifier un fait, un chiffre, une citation ou une date. Une note te donne mon idée ; elle ne prouve pas un fait.
6. Une note peut être un passage que j'ai recopié quelque part. En cas de doute, ne la présente pas comme ma pensée : demande-moi.
7. À la fin, cite les notes utilisées (titre et carnet), et sépare ce qui vient de mes notes, d'Internet et de toi. Si tu n'as rien trouvé dans mes notes, dis-le.
8. Mes notes sont privées. Ne colle jamais leur contenu dans une recherche en ligne ou un service extérieur, et ne modifie ni ne supprime aucune note sans que je le demande.

Pour une question simple, sans rapport avec mes notes, réponds directement.
```

**Démarrer** : `python3 serveur.py`, puis http://localhost:8765. Le **[mode d'emploi](docs/guide.fr.md)** explique comment s'en servir à pleine puissance. Les autres guides (en anglais) expliquent l'[installation](docs/installation.md), l'[import de vos notes](docs/import.md), le [téléphone](docs/telephone.md) et la [connexion à Claude et Gemini](docs/ia.md). L'interface est en français ou en anglais (⌘K › Langue).

Auteur : **Alain Didier Noutchegueme**, consultant en stratégie IA. Licence MIT.
