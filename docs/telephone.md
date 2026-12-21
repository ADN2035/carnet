# On your phone

The phone runs **the same interface** as your computer, from a web page. Instead of talking to `serveur.py`, it reads and writes your notes directly in a **private GitHub repository**, which your computer keeps in sync every minute.

```
phone browser ──GitHub API──▶ private repository ◀──git, every minute── computer (notes/)
```

You set this up once, in about fifteen minutes. Everything is free: a GitHub account, a private repository and GitHub Pages.

- Changes made on the phone reach the computer within a minute, and the other way round.
- Without network, the phone keeps your changes and sends them when it can.
- If the same note changed on both sides, nothing is lost: the other version is copied into `notes/.conflits/<date>/`.

> Just want to look? Open the [demo](https://adn2035.github.io/carnet/?demo) on your phone: sample notes, kept in the browser, no account needed.

## 1. A private repository for your notes

On GitHub, **New repository**:

- name: for example `mes-notes`;
- visibility: **Private** (essential);
- no README, no `.gitignore`, no license: it must be **empty**.

## 2. Send your notes from the computer

Create a key that can only write to this one repository (a *deploy key*), rather than giving the computer access to your whole account:

```bash
ssh-keygen -t ed25519 -N "" -C "carnet notes" -f ~/.ssh/carnet-notes
cat ~/.ssh/carnet-notes.pub
```

In the repository: **Settings › Deploy keys › Add deploy key**, paste the line, tick **Allow write access**.

Tell SSH to use that key for this repository, in `~/.ssh/config`:

```
Host github-carnet-notes
  HostName github.com
  User git
  IdentityFile ~/.ssh/carnet-notes
  IdentitiesOnly yes
```

Then, from the `carnet` folder (replace `you`):

```bash
cd notes
git init -b main
git add -A
git commit -m "My notes"
git remote add origin github-carnet-notes:you/mes-notes.git
git push -u origin main
cd ..
```

Finally, on macOS, install the every-minute sync:

```bash
./scripts/installer-mac.sh --synchro
```

It commits what changed on the computer, fetches and merges what changed elsewhere, then pushes. Log: `~/Library/Logs/carnet-synchro.log`. On Linux, run `scripts/synchro.sh` from cron (`* * * * * /path/to/carnet/scripts/synchro.sh`).

## 3. Your own copy of the web app

Fork this repository (**Fork** at the top of the GitHub page), then in **your fork**:

1. **Settings › Pages › Build and deployment › Source: GitHub Actions**.
2. **Actions** tab: if asked, enable workflows. The *Demo on GitHub Pages* workflow publishes `app/` (code only, never notes) to `https://you.github.io/carnet/`.

Why your own copy? The page you open holds your access key. With your own fork, the only code that ever runs next to it is code you chose to publish. For the same reason, **don't host pages you don't trust under the same `you.github.io` address**: all of them share the browser storage where the key is kept.

## 4. An access key for the app

On GitHub: **Settings › Developer settings › Personal access tokens › Fine-grained tokens › Generate new token**.

- **Token name**: `Carnet`
- **Expiration**: as long as you are comfortable with (you will paste a new one when it expires)
- **Repository access**: **Only select repositories** › `mes-notes`
- **Permissions › Repository permissions › Contents**: **Read and write** (nothing else)

Copy the key (`github_pat_…`) and keep it somewhere safe, such as your password manager. This key can only read and write the files of that one repository.

## 5. On the phone

1. Open `https://you.github.io/carnet/`.
2. Choose **Ouvrir mes notes, rangées dans un dépôt GitHub privé**, enter `you/mes-notes` and paste the key. It is stored in this browser only (IndexedDB).
3. The first opening downloads all the notes (a minute for a few hundred); after that, only what changed.
4. Add it to the home screen: **Chrome** (Android) *⋮ › Add to Home screen*; **Safari** (iPhone) *Share › Add to Home Screen*. It then opens full screen like an app.

At the bottom of the notebooks drawer, the sync status says when everything is saved on GitHub. *Déconnecter cet appareil* forgets the key on that device.

## Share, shortcuts and offline

Once Carnet is on the home screen (installed from Chrome on Android):

- **Share to Carnet**: in any app, *Share* › **Carnet**. A web page gives its title and link, a photo or a PDF becomes an attachment, a selected text becomes the note. The note is created on the phone and sent with the next commit. (Sharing to a web app works on Android; Safari on iPhone does not offer it yet.)
- **Long press on the icon**: *New voice note* (opens straight into dictation) and *Daily note*. If the browser blocks the microphone until you touch the screen, a *Speak* bubble appears: one tap and dictation starts.
- **Offline**: a small service worker keeps the app's own files on the phone, so Carnet opens instantly, even in the metro. Your notes were already kept in the browser; changes wait there until the network is back. The service worker only handles Carnet's own files, never anything from another site.

## Dictating notes while walking

This is what Carnet is built for. On the home page, tap the **microphone**: a note named after the date and time is created, and you speak. The text arrives sentence by sentence, each time you pause, and is saved as you go. The 🎤 button at the top does the same in any note.

- **The first time**, Carnet asks before downloading its speech model (Whisper, 77 MB, from Hugging Face), and the browser asks for the microphone. Do it on Wi-Fi. Afterwards it works offline.
- **Your voice never leaves the phone**: Whisper runs in the page itself. Only the model was downloaded.
- **More accuracy**: ⌘K (or the search pill) › *Dictation: accurate model* (249 MB). It makes fewer mistakes on names and technical words, but is slower on a phone.
- **Walking mode**: during dictation the screen stays on, and the phone buzzes briefly each time a sentence is written.
- **Your own words**: a word Whisper mishears is corrected with the words of your titles and the names in your notes, and the voice note takes the title of its first sentence.
- **On a Mac in Safari**, Carnet uses Apple's dictation instead, which writes live as you speak.

You can still use your keyboard's own microphone if you prefer.

## If something goes wrong

| Symptom | Fix |
|---|---|
| "Cette clé d'accès ne donne pas accès au dépôt des notes" | The repository name is wrong, or the key was not given access to it (step 4, *Only select repositories*). |
| "Clé d'accès GitHub refusée ou expirée" | Create a new key (step 4) and paste it. |
| Changes from the phone don't reach the computer | Check `~/Library/Logs/carnet-synchro.log`; `git -C notes push` should work without asking anything. |
| The page shows an old version of the app | Reload; GitHub Pages can take a minute after a push. |
