# Connect your AI

The point of a second brain is that it knows your context. Carnet gives it to your assistants in three ways, all optional, all without paying for an API: Claude reads the notes through MCP, Gemini reads a copy in Google Drive, and anything Gemini (or you) drops into a Drive folder becomes a note.

## Claude: the MCP server

`mcp_notes.py` is a small [Model Context Protocol](https://modelcontextprotocol.io) server, **read-only**, with four tools:

| Tool | What it does |
|---|---|
| `rechercher_notes` | keyword search, accents and case ignored, optional notebook filter |
| `lire_note` | read a whole note, by id or exact title |
| `lister_notes` | list notes, most recent first, optionally from one notebook |
| `lister_carnets` | list notebooks, grouped by stack |

It reads the disk on every call, so a note written a second ago is found. It never writes, and it talks only through standard input and output: no port is opened.

**Claude Code** (all your projects):

```bash
claude mcp add --scope user carnet -- python3 /path/to/carnet/mcp_notes.py
```

**Claude desktop app** (Chat tab): in `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS), add, with absolute paths:

```json
{
  "mcpServers": {
    "carnet": {
      "command": "/usr/bin/python3",
      "args": ["/path/to/carnet/mcp_notes.py"]
    }
  }
}
```

Quit and reopen the app. Then ask, for example: *"Search my notes for what I wrote about attention, and draft an introduction in my style."*

Use `--dossier /other/notes` in `args` if your notes are not in `carnet/notes/`.

### Working inside the project

When Claude Code is opened in the `carnet` folder itself, `CLAUDE.md` tells it how to use the notes as context: search them, follow `[[links]]` and backlinks, read a few notes on a topic before writing for you, cite the notes it used, and never modify or delete a note unless you ask.

## Gemini and NotebookLM: a copy in Google Drive

`export_gemini.py` writes a **read-only copy** of your notes into Google Drive, in a form Gemini reads well:

- one Markdown file per notebook (`<Stack> - <Notebook>.md`), plus `_sommaire.md`, a guide to the whole set, and `_portrait.md`, a **portrait of your thinking**: what occupies you lately (30 days), your recurring themes, your active notebooks and the stage of your ideas, your most connected notes, your own words (names, projects, people), your questions of the year and your rhythm. Only counts of words, titles and sentences taken from the exported notes: nothing is interpreted;
- each note with its title, notebook, stack, tags, dates and source page, then its content;
- links spelled out under each note: **Liens vers** (links to), **Cité par** (backlinks) and **Notes apparentées** (related notes), computed with the same rules as the app.

**Never exported**: the notebook named **Privé**, entirely (not even its titles), and any note whose title or content looks like credentials (`password:`, `mot de passe :`, `identifiant :`…). Links and related notes are computed without them, so none of their titles leak. The list of excluded notes stays on your computer (`~/Library/Logs/carnet-export-gemini-exclues.txt`).

### Set it up

1. Install **Google Drive for desktop** and sign in. It mounts *My Drive* (or *Mon Drive*, *Mon disque*) under `~/Library/CloudStorage/`.
2. See what would be written, without writing:

   ```bash
   python3 export_gemini.py --essai
   ```

3. Write it: `python3 export_gemini.py`. The folder **My Drive › Carnet pour Gemini** appears. Only files whose text changed are rewritten; a notebook that disappeared is moved to `_anciens/`.
4. Keep it up to date automatically (macOS): `./scripts/installer-mac.sh --synchro` runs the export every minute, only when the notes changed.

### Use it

- **NotebookLM** ([notebooklm.google.com](https://notebooklm.google.com)): create a notebook, *Add sources › Google Drive*, select the files of *Carnet pour Gemini*, including `_sommaire.md`. Answers cite your notes. A new notebook in Carnet creates a new file: add it as a source by hand.
- **Gemini app**: type `@Google Drive` and ask your question about your notes.

## Without any connection: *Copy for an AI*

In ⓘ (or ⌘K), **Copy for an AI** puts on the clipboard the open note, then the notes it links to, the ones that link to it and the related ones, as Markdown (40,000 characters at most; never the "Privé" notebook nor notes that look like credentials). Paste it into any chat: Claude, Gemini, ChatGPT. Nothing is sent by Carnet itself.

## The drop box: from Gemini (or anywhere) to your notes

Any `.md` or `.txt` file saved into **My Drive › Carnet - à importer** becomes a note (once the every-minute task is installed). That is how a summary written with Gemini, or a text file saved from your phone's Drive app, lands in your notebook. Details in [Import](import.md#the-google-drive-drop-box).
