# ∴ Carnet

**A creative research notebook that links your ideas.** Local-first, plain Markdown files, readable by your AI assistants, with no account, no server in the cloud and nothing to install beyond Python.

![Carnet: the home page, a greeting and a blank page](docs/captures/accueil.jpg)

**[Try the demo →](https://adn2035.github.io/carnet/?demo)** (sample notes, kept in your browser, nothing is sent anywhere)

> 🇫🇷 **En français** : Carnet est un carnet de notes pour chercheurs et créatifs. Vos notes sont des fichiers Markdown sur votre ordinateur ; l'app les relie entre elles (liens `[[ ]]`, rétroliens, graphe, notes apparentées), les retrouve en un instant, et les rend lisibles par Claude et Gemini. On y importe son Evernote, son coffre Obsidian ou son export Notion ; on l'ouvre aussi sur son téléphone. L'interface est en français. [Résumé complet en français ↓](#en-français)

---

## Why

Most note apps keep your thinking in their database. Carnet keeps it in **files you own** (one Markdown file per note, one folder per notebook) and adds what a researcher actually needs on top:

- **Find anything, instantly.** Full-text search that ignores accents and case, a ⌘K palette to open a note or run a command.
- **Link ideas like Obsidian.** `[[Wiki links]]`, backlinks, unlinked mentions, embedded notes, and a graph of how your ideas connect.
- **Let the notebook remember for you.** While you write, the margin quietly suggests an old note that echoes the paragraph you are writing. Nothing is ever linked automatically.
- **Give your AI your context.** A read-only MCP server lets Claude search and read your notes from any project; an automatic export lets Gemini / NotebookLM read them from Google Drive.
- **Bring your past with you.** Import Evernote (`.enex`), an Obsidian vault, a Notion export, or any folder of Markdown or text files.
- **Take it everywhere.** The same interface runs on your phone, reading and writing a private GitHub repository directly from the browser.

This is a **proof of concept**, not a SaaS: there is no backend to sign up for. You run it, your notes stay yours.

## Screenshots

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

To see the app with the sample notes instead: `python3 serveur.py --dossier demo/notes`, or open the [online demo](https://adn2035.github.io/carnet/?demo).

On a Mac, make it start by itself at login and open it with a double-click:

```bash
./scripts/installer-mac.sh
```

Then double-click `scripts/Carnet.command`, and in Safari choose *File › Add to Dock* to get an app icon.

## Guides

| Guide | What it covers |
|---|---|
| [Installation](docs/installation.md) | Mac, Linux, Windows; automatic start; updating; where things are |
| [Import your notes](docs/import.md) | Evernote, Obsidian, Notion, Bear, Joplin, Apple Notes, Google Keep, any Markdown or text |
| [On your phone](docs/telephone.md) | Private GitHub repository, automatic sync, your own copy of the web app, access key, home screen |
| [Connect your AI](docs/ia.md) | Claude (MCP server), Gemini and NotebookLM (Google Drive export), the Drive drop box |
| [Architecture and design](docs/architecture.md) | How it works, the security model, the invariants, the tests |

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
- **The demo** is that same code fed by `app/demo.json` (fictional notes) instead of GitHub; edits stay in the browser's IndexedDB.

## Privacy and security

- Your notes are **never** in this repository, never on GitHub Pages, never sent to a service you did not choose. The server listens on `127.0.0.1` only and refuses non-local `Host` headers (DNS rebinding) and non-JSON writes (CSRF).
- The page has a strict Content Security Policy: only its own files and `api.github.com`. Note content is always inserted with `textContent`, never `innerHTML`; links like `javascript:` stay plain text; attachments are served sandboxed.
- Online, the GitHub key is a **fine-grained token limited to one private repository** (Contents: read and write), stored only in that browser.
- The notebook **Privé** (and any note that looks like credentials) is never exported to Gemini, not even its titles.
- Dictation is only offered in Safari, which uses Apple's speech recognition; it is refused in browsers that would send your voice to a third party.
- Nothing is deleted for good: deleted notes go to `notes/.corbeille/`.

## Tests

```bash
python3 -B -m unittest discover -s tests -v
```

22 tests cover the file format, the API and its safeguards, the Evernote, Markdown-folder and drop-box imports, the Gemini export exclusions and the demo notes. They run on every push (GitHub Actions, macOS and Linux, Python 3.10 and 3.13; Python 3.9, the one shipped with macOS, is tested locally).

## Project layout

```
app/            the web app (served locally by serveur.py, and as-is on GitHub Pages)
  index.html    structure, SVG icons, dialogs          app.js       interface
  editeur.js    the visual editor (contenteditable)    markdown.js  Markdown ⇄ DOM, lossless
  liens.js      links, backlinks, TF-IDF, graph data   graphe.js    canvas graph
  depot-github.js  the online version and the demo     demo.json    the demo notes, packed
serveur.py      local server and JSON API               stockage.py  note format on disk
import_evernote.py, importer_markdown.py, importer_depot.py   imports
export_gemini.py   copy for Gemini (Google Drive)       mcp_notes.py read-only MCP server
scripts/        installer-mac.sh, synchro.sh, Carnet.command, construire_demo.py
demo/notes/     the fictional sample notes              tests/       unit tests
docs/           guides and screenshots                  CLAUDE.md    the manual for AI assistants
```

The code is written in French (names, comments), like the interface. `CLAUDE.md` is the project's operating manual for AI coding assistants: the invariants to keep and how to test.

## About the author

**Alain Didier Noutchegueme**, AI Strategic Consultant.
Carnet is one of the proofs of concept I build to explore how personal knowledge, local-first software and AI assistants can work together. It was designed and built in pair with an AI coding assistant (Claude Code), from the first file to the tests.

→ [adn2035.github.io/Alain-Didier-Noutchegueme](https://adn2035.github.io/Alain-Didier-Noutchegueme/)

## License

[MIT](LICENSE): use it, change it, share it; keep the copyright notice.

---

## En français

**Carnet** est un carnet de notes pour chercheurs et créatifs, pensé comme un « second cerveau » qui vous appartient.

- **Vos notes sont des fichiers Markdown** sur votre ordinateur (un dossier par carnet). Pas de compte, pas de cloud imposé, rien à installer à part Python.
- **Tout se retrouve** : recherche plein texte sans tenir compte des accents, palette ⌘K pour ouvrir une note ou lancer une commande.
- **Les idées se relient** comme dans Obsidian : liens `[[ ]]`, rétroliens (« ∵ parce que »), liens sortants (« ∴ donc »), mentions non liées, notes intégrées, graphe des idées, notes apparentées calculées dans le navigateur.
- **La marge murmure** : pendant que vous écrivez, une ancienne note qui fait écho apparaît, très pâle. Rien n'est relié tout seul.
- **Vos IA vous connaissent** : un serveur MCP en lecture seule pour Claude, un export automatique vers Google Drive pour Gemini et NotebookLM. Le carnet « Privé » n'est jamais exporté.
- **Votre passé vous suit** : import d'Evernote (`.enex`), d'un coffre Obsidian, d'un export Notion ou de n'importe quel dossier de fichiers Markdown ou texte.
- **Partout** : la même interface sur le téléphone, qui lit et écrit directement un dépôt GitHub privé, avec une clé limitée à ce seul dépôt.
- **Design « une feuille, une idée »** : une page au centre, le reste rangé ; thèmes clair et sombre ; dix détails discrets (encre fraîche qui sèche, patine des vieilles notes, « vous étiez ici », fil du raisonnement, corbeille qui pardonne…).

**Démarrer** : `python3 serveur.py`, puis http://localhost:8765. Les guides (en anglais) expliquent l'[installation](docs/installation.md), l'[import de vos notes](docs/import.md), le [téléphone](docs/telephone.md) et la [connexion à Claude et Gemini](docs/ia.md). L'interface de l'app est en français.

Auteur : **Alain Didier Noutchegueme**, consultant en stratégie IA. Licence MIT.
