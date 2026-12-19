# Import your notes

Every importer has an `--essai` (dry run) option that writes nothing and shows what would happen. Start with it. Running an import twice never creates duplicates.

Imported notes keep their dates, tags and, when there is one, the address of the web page they came from.

## Evernote

1. In the **Evernote desktop app**, right-click a notebook › **Export notebook…** › format **ENEX** (`.enex`). Repeat for each notebook, or select several notes and export them together.
2. Dry run, then the real import:

```bash
python3 import_evernote.py ~/Downloads/Research.enex --essai
python3 import_evernote.py ~/Downloads/Research.enex
```

The notebook takes the name of the file (`Research`), or the one you give with `--carnet "Name"`. A whole folder of `.enex` files works too:

```bash
python3 import_evernote.py ~/Downloads/evernote-export/
```

What is converted: headings, bold, italic, lists, checkboxes (checked or not), links, tables (merged cells included), quotes, code blocks, images and attachments (stored in `notes/_pieces-jointes/`). At the end, the importer lists the notes to check by hand, for example encrypted content, which cannot be read.

`--remplacer` rewrites notes that were already imported (after an Evernote edit, say).

**Notebook stacks**: Evernote does not export them. Recreate them in Carnet: in the notebooks drawer, "+" next to *Carnets* creates a stack ("pile"), and you drag notebooks onto it.

## Obsidian, Notion, Bear, Joplin, or any folder of Markdown files

```bash
python3 importer_markdown.py ~/Documents/MyVault --essai
python3 importer_markdown.py ~/Documents/MyVault
```

- Your files are **copied**, never moved or changed.
- Each first-level sub-folder becomes a notebook; files at the root go to a notebook named after the folder. `--carnet "Name"` puts everything in one notebook.
- The title comes from the YAML header (`title:`), otherwise from the **file name**, so Obsidian's `[[File name]]` links keep working: Carnet uses the same link syntax.
- YAML headers are read: `title`, `tags` (list or comma-separated), `created` / `date`, `updated` / `modified`, `author`, `url`, `carnet` / `notebook`.
- Hidden and technical folders (`.obsidian`, `.trash`, `.git`…) are skipped. Images and other attachments are not copied; the summary counts them.

How to get the folder from each app:

| App | Export |
|---|---|
| **Obsidian** | Nothing to export: the vault is already a folder of Markdown files. |
| **Notion** | *Settings › Export all workspace content* (or *⋯ › Export* on a page), format **Markdown & CSV**, then unzip. The 32-character id Notion adds to file names is removed from titles. |
| **Bear** | Select notes › *File › Export Notes…* › **Markdown**. |
| **Joplin** | *File › Export all › MD - Markdown*. |
| **Simplenote, iA Writer, Typora, plain text** | Any folder of `.md` or `.txt` files. |
| **Apple Notes** | No Markdown export of its own: use a third-party exporter, or copy the notes you care about into new notes. |
| **Google Keep** | Google Takeout produces HTML and JSON, which Carnet does not read directly: convert them to Markdown with a third-party tool first, or copy by hand. |

## Writing directly into `notes/`

A Markdown file put by hand into `notes/<Notebook>/` is a note, even without a header: its title is the first `# Heading` or the file name, its notebook is the folder. It appears in the app without restarting the server.

## The Google Drive drop box

With Google Drive for desktop installed, any `.md` or `.txt` file dropped into **My Drive › Carnet - à importer** (from the Finder, the Drive phone app, or a file saved by Gemini) becomes a note within a minute once the every-minute task is installed (`./scripts/installer-mac.sh --synchro`, see [Connect your AI](ia.md)). It goes to the notebook named in its header, otherwise to *Boîte de réception* (inbox). The original file is moved to `_importés/`, never deleted.

You can also run it by hand on any folder:

```bash
python3 importer_depot.py --depot ~/Desktop/to-import --essai
```

Note that, unlike `importer_markdown.py`, the drop box **moves** the files it has imported into `_importés/`.
