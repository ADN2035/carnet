# Architecture and design

## Principles

1. **Your notes are files.** One Markdown file per note, one folder per notebook. They outlive the app, open in any editor, diff in git, and can be read by any tool, including AI assistants.
2. **No dependency.** Vanilla HTML, CSS and JavaScript in the browser; the Python standard library on the computer. Nothing to install, nothing to update, nothing to break.
3. **Local first, cloud optional.** The computer is the source of truth. GitHub, Google Drive and the phone are optional layers you add yourself.
4. **Nothing is lost.** Deleting moves to a bin; sync conflicts keep both versions; opening a note never rewrites it.
5. **Calm technology.** The interface is one page. Suggestions whisper; nothing is linked, moved or merged automatically.

## The note format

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

- One `key: value` per line; `tags` comma-separated; dates ISO 8601 UTC. Unknown keys are kept.
- File name: `<title-slug>-<id>.md`. It changes when the note is renamed; the `id` never does.
- Links: `[[Title]]`, `[[Title|shown text]]`, `![[Title]]` on its own line embeds the note. Titles compare case-insensitively; with two notes of the same title, the most recent wins.
- Stacks of notebooks ("piles") live in `notes/_piles.json`.
- Special notebooks: **Modèles** (templates, with `{{date}}`, `{{titre}}`…), **Journal** (daily notes, `YYYY-MM-DD`), **Privé** (never exported to Gemini, never quoted on the home page).

## Components

| Part | Role |
|---|---|
| `serveur.py` | `ThreadingHTTPServer` on `127.0.0.1`. Class `Index` keeps notes in memory and checks file modification times on every read, so outside edits appear at once. All writes go through `Index.enregistrer()` (atomic write, then rename or move). Search: every word must be present, title weighs 10. |
| `stockage.py` | The only place that knows the file format: parsing, serialising, file names, notebooks, stacks. macOS ignores case and accent forms in file names, so paths are compared with `os.path.samefile`, names in NFC and `casefold`. |
| `app/app.js` | The interface: panels, palette, list, note, autosave (600 ms after the last keystroke, one save at a time), notebooks, bin, search, graph, the ten details. DOM references live in one `el` object. |
| `app/editeur.js` | The visual editor: `contenteditable`, floating toolbar, "+" blocks, lists built by hand, safe paste (`DOMParser`, rebuilt with our own elements), `[[` completion, dictation, fresh ink. |
| `app/markdown.js` | Markdown → DOM (`rendre`) and DOM → Markdown (`depuisDom`), **lossless**: the original form (bullet sign, numbering, indentation, blank lines, rule style) is kept on `data-` attributes so that opening and re-saving a note changes nothing. |
| `app/liens.js` | Links, backlinks, unlinked mentions, related notes (TF-IDF on accent-free words, French stop words removed, title and tags weighted ×3) and graph data, computed in the browser (≈ 40 ms for 400 notes). |
| `app/graphe.js` | Force-directed graph on a `<canvas>`: repulsion, springs, gravity; zoom, drag, hover, click. |
| `app/depot-github.js` | The online version: a port of `Index` and `stockage.py` that answers the same `/api/…` routes by reading and writing a GitHub repository (tree in one call, blobs cached in IndexedDB by git hash, one commit per batch of changes, offline queue, conflict copies). In demo mode, a fake read-only GitHub fed by `demo.json`. |
| `mcp_notes.py` | Read-only MCP server (JSON-RPC 2.0 over stdio), reusing `Index`. |
| `export_gemini.py` | Copy for Gemini in Google Drive, with links spelled out; same link rules as `liens.js`. |
| `import_evernote.py`, `importer_markdown.py`, `importer_depot.py` | Imports: ENEX streamed note by note (`iterparse`), Markdown folders, the Drive drop box. |

## API

| Method | Route | Role |
|---|---|---|
| GET | `/api/notes` | List (without full content), most recent first |
| GET / POST / PUT / DELETE | `/api/notes[/<id>]` | Read, create, update the fields sent, move to the bin |
| GET | `/api/contenus` | `{ id: content }` of every note (links, graph, related notes) |
| GET | `/api/recherche?q=…&titres=1` | Full-text search |
| GET / POST / PUT / DELETE | `/api/carnets[/<name>]` | Notebooks with their counts and stacks; create, rename, delete |
| PUT | `/api/piles` | Replace the stack organisation |
| GET / POST | `/api/corbeille[/<id>[/restaurer]]` | The bin, and restoring |
| POST | `/api/pieces-jointes` | Upload an attachment (raw body, name in `X-Nom-Fichier`) |

## Security model

| Threat | Answer |
|---|---|
| A web page talks to the local server | Server bound to `127.0.0.1`; non-local `Host` refused (DNS rebinding); writes require `application/json` and attachments a custom header, which forces a CORS preflight that is never granted (CSRF). |
| A note contains HTML or a script | Content is always inserted with `textContent`, elements are built one by one; `javascript:`, `file:` and other schemes stay text; pasted HTML is parsed inertly and rebuilt. |
| A malicious attachment (SVG, HTML) | Served with a `sandbox` CSP; online, downloaded rather than opened. |
| A third-party script | Strict page CSP: only our own files and `api.github.com`. No external script, font or analytics. |
| The online key leaks too much | Fine-grained token, one private repository, Contents only; stored in that browser's IndexedDB. |
| Private notes reach an AI | Notebook *Privé* and credential-looking notes are excluded from the Gemini export, titles included; the MCP server is read-only and local. |
| Voice sent to a third party | Dictation only in Safari (Apple's recognition). |
| Path traversal | No path built from a request can leave `notes/`. |

## Invariants (what must stay true)

- **Opening a note never rewrites it.** Rendering then re-reading every note must give exactly the same text, and a second pass must change nothing. Checked on hundreds of real Evernote notes; any change to `markdown.js` must keep it.
- **Same rules in two places.** `serveur.py` + `stockage.py` and `depot-github.js` implement the same format and API; `liens.js` and `export_gemini.py` the same link rules. Change one, change the other, and compare their outputs.
- **Nothing is deleted for good**, and nothing is linked automatically: "Relier" buttons and link renaming only act on an explicit click, and only on the line concerned.

## Tests

`python3 -B -m unittest discover -s tests -v`: file format, API and safeguards (Host, JSON, served files), imports (Evernote, Markdown folder, drop box), Gemini export exclusions, demo notes (packed file up to date, every `[[link]]` resolves). GitHub Actions runs them on macOS and Linux with Python 3.10 and 3.13, and checks the JavaScript syntax.

The Markdown round trip is checked in the browser: open the app on a copy of your notes and run, in the console, a loop over `/api/contenus` comparing `Markdown.depuisDom(Markdown.rendre(text))` with `text`.

## The ten details, technically

| Detail | How |
|---|---|
| Fresh ink | `deposerEncre` keeps live `Range`s of inserted text, shown through `::highlight(encre-fraiche)`; dried in two steps after the save (online: after the commit). |
| ∴ thinking | `penser(verb)` shows three orbiting dots and a verb if a wait lasts more than 350 ms. |
| Whispering margin | 1.2 s after a pause, `Liens.proches(text)` compares the current paragraphs to all notes (TF-IDF, at least two rare words in common, score ≥ 0.16). |
| Patina | Days since last opening (`localStorage`), three levels at 45 days, 6 and 18 months. |
| You were here | Scroll and caret offset per note in `localStorage` (400 notes max). |
| Interface steps back | Class `ecriture` on `.app` after 4 s of continuous typing, removed on pause, mouse move or Escape. |
| Your own questions | Sentences ending in "?" from your notes, filtered (private notebooks, web clippings, credentials, fragments, questions copied in several notes), one per day by hash of the date. |
| Pencil to ink | Provisional dictation drawn in an overlay at the caret, outside the note's DOM. |
| Thread of reasoning | A stack of notes opened through links, shown above the title. |
| Forgiving bin | Fold animation, then a toast with "Annuler" that restores from the bin. |
