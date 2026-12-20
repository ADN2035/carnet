# Installation

Carnet runs on your own computer. You need **Python 3.9 or later** and nothing else: the server, the imports and the exports only use the Python standard library.

- **macOS**: Python 3 is there once the command line tools are installed (`xcode-select --install`), or from [python.org](https://www.python.org/downloads/).
- **Linux**: `python3` is usually already installed.
- **Windows**: install Python from [python.org](https://www.python.org/downloads/) (tick *Add python.exe to PATH*). Carnet is developed on macOS and tested on macOS and Linux; on Windows it should work, but notebook names with characters Windows forbids in file names (`: * ? " < > |`) will fail.

## 1. Get the code

```bash
git clone https://github.com/ADN2035/carnet.git
cd carnet
```

Or download the ZIP from GitHub (*Code › Download ZIP*) and unzip it where you want to keep it. Your notes will be stored inside it, in `notes/`, so pick a place that is backed up.

## 2. Start it

```bash
python3 serveur.py
```

Open **http://localhost:8765** in your browser. The first letter you type on the blank page creates your first note; its first line becomes the title.

Options:

```bash
python3 serveur.py --port 9000                 # another port
python3 serveur.py --dossier ~/Documents/notes  # keep your notes elsewhere
python3 serveur.py --dossier demo/notes-en      # look around with the sample notes (demo/notes in French)
```

The server only listens on `127.0.0.1`: nothing on your network can reach it.

Set your first name for the greeting with ⌘K › *Mon prénom…*.

## 3. Make it start by itself (macOS)

```bash
./scripts/installer-mac.sh
```

This installs a launchd agent (`io.github.carnet.serveur`) that starts the server at login and restarts it if it stops. Logs go to `~/Library/Logs/carnet.log`.

- Double-click **`scripts/Carnet.command`** to open Carnet in Safari (it restarts the server first if needed).
- In Safari, *File › Add to Dock* turns it into an app with its own icon.
- Double-clicking `app/index.html` also redirects to the running server.
- To remove the agent: `./scripts/installer-mac.sh --desinstaller` (your notes are not touched).

**Why Safari?** Voice dictation (the 🎤 button) is only offered in Safari, which uses Apple's own speech recognition. Other browsers would send your voice to a third-party service, so the button is hidden there. Everything else works in any modern browser.

## Linux: start at login

A systemd user service does the same job as the macOS agent:

```ini
# ~/.config/systemd/user/carnet.service
[Unit]
Description=Carnet

[Service]
ExecStart=/usr/bin/python3 -B /path/to/carnet/serveur.py --port 8765
Restart=on-failure

[Install]
WantedBy=default.target
```

```bash
systemctl --user enable --now carnet
```

On Windows, a shortcut to `pythonw serveur.py` in the *Startup* folder (`Win + R`, `shell:startup`) does the same.

## Updating

```bash
git pull
```

The interface files are read again on each page load. After an update of `serveur.py` or `stockage.py`, restart the server (on macOS: `launchctl kickstart -k gui/$(id -u)/io.github.carnet.serveur`).

Your notes are never touched by an update: they are plain files in `notes/`, ignored by git.

## Where things are

| What | Where |
|---|---|
| Your notes | `notes/<notebook>/<title>-<id>.md` |
| Notebook groups ("piles") | `notes/_piles.json` |
| Attachments | `notes/_pieces-jointes/` |
| Deleted notes | `notes/.corbeille/` (restore them from the app) |
| Sync conflict copies | `notes/.conflits/<date>/` |
| Preferences (theme, panels, positions) | your browser's `localStorage`, never in the notes |

## Next steps

- [Import your notes](import.md) from Evernote, Obsidian, Notion and others.
- [Use it on your phone](telephone.md).
- [Connect Claude and Gemini](ia.md).
