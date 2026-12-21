# How to use Carnet, at full power

*[Version française](guide.fr.md)*

Carnet is built for one thing: **getting ideas out of your head without losing them**, then giving them back at the right moment, to you or to your AI. This guide follows a day of use rather than a list of buttons. Each part answers "I want to do this: how?".

Setup is covered elsewhere: [computer](installation.md), [phone](telephone.md), [importing your old notes](import.md), [Claude and Gemini](ia.md).

> **One rule to remember**: everything is put away, nothing is hidden. There is one thing on screen, the page. The rest comes when you call it, and almost everything is called with **⌘K** (Ctrl + K on Windows and Linux).

---

## 1. Capture: an idea should never have to wait

### Dictate while walking (the main gesture)

1. On your phone, open Carnet from the home screen (see [the phone guide](telephone.md) to add it there).
2. Tap the **violet microphone**. A dated note is created, for example "Voice note, Dec 20 at 8:12 a.m.".
3. Speak. At each pause, the sentence is written into the note: Whisper transcribes it on the phone, and your voice never leaves it. The first time, Carnet asks before downloading its model (77 MB, best on Wi-Fi); ⌘K › "Dictation: accurate model" offers a more precise one (249 MB), slower.
4. Tap the microphone again to finish. The note is saved, and sent as soon as the network is back.

On a Mac, in Safari, the microphone starts dictation directly: provisional words appear in grey pencil, then turn to ink once recognised. In French, spoken punctuation words are understood ("virgule", "point", "à la ligne"). Escape or 🎤 to stop.

**Tip**: start with one or two precise keywords ("essay project", "Ricci", someone's name). That is what later lets Carnet find the note and connect it.

**While you walk**, the screen stays on and the phone gives a tiny buzz each time a sentence is written: you can keep it in your pocket. The voice note takes the title of its first sentence (without the "so", "um"…), and a word Whisper misheard is replaced by the one you usually write, taken from your titles and the names in your notes ("Kaneman" becomes "Kahneman").

### From the icon, or from any app

- **Long press on Carnet's icon** (installed on the phone): *New voice note* opens straight into dictation, *Daily note* opens today's note.
- **Share to Carnet**: in any app (a web page, a photo, a PDF, a voice memo), tap *Share* and choose Carnet. The text, the link and the files become a new note. See [the phone guide](telephone.md).
- **Offline**: once installed, Carnet opens even without network; changes are sent when it is back.

### Deleting, and finding the bin

The **bin icon** in the top bar, next to the paperclip, moves the open note to the bin at once, with no question: the note folds away and a bubble offers "Cancel" (it comes back) and "See the bin" for 7 seconds. With no note open, the same icon opens the bin. The bin is also near the top of the notebooks drawer, and in ⌘K. Nothing is ever deleted for good: open a note in the bin to restore it.

### Photos, PDFs and other files

Tap the **paperclip** in the top bar, next to the microphone (or ⌘K › "Attach a photo or a file…"). In an open note, the files go where the cursor is, each on its own line. From the home page, choosing a file creates a new note named after it ("Photo, Dec 21 at 10:52 a.m." for a phone photo). On a phone, the paperclip offers the camera, the gallery and your files. You can also paste an image, or drag a file into the note. Images show in the note; a PDF or any other file is a small card that opens with a click.

### Write fast, without deciding where

On the home page, type straight into "or write…". The first line becomes the title, Enter moves to the text. The note has no notebook: that's on purpose, you'll file it later (or Carnet will suggest where it belongs, see part 2).

### The daily note

**⌘⇧J**, or "Daily note" on the home page: a `YYYY-MM-DD` note in the "Journal" notebook. If you have a "Daily note" template (notebook "Modèles"), it is used as the starting point. A good place for the day's loose thoughts.

### Start from a template

Every note in the **"Modèles"** notebook is a template. "New note" ▾ menu › "New note from a template…". `{{date}}`, `{{date-longue}}`, `{{heure}}` and `{{titre}}` are replaced when the note is created. Ideal for reading notes, meeting notes, project reviews.

---

## 2. Let Carnet file things (without ever doing anything behind your back)

### "This looks like a follow-up to…"

When you have dictated or written a note from the home page, Carnet compares it with your other notes, 6 seconds after your last word or when you leave it. If an older note already talks about it, a bubble asks:

> This looks like a follow-up to "Project: an essay on attention". Add it at the end?

- **Add**: your text is copied to the end of that note, under "*Added on December 20, 2026*", and the small note goes to the bin. **Undo** reverses everything for 7 seconds.
- **Keep separate**: nothing changes.

That is what prevents a hundred scattered notes on the same subject. The question is asked only once per note.

### "This note covers two topics"

When a new note finds no older note it continues, and it clearly talks about two unrelated things (a video plan, then a leaking tap), Carnet offers to **split** it: each part becomes its own note, linked to the other by a "See also:" line. *Undo* puts everything back. It only happens on a tap.

### Seeds, growing ideas, projects

Every note born from the microphone, the home page or a share is a **seed**. In ⓘ, *Stage* lets you mark it *Growing*, then *Project* (or no stage at all). The home page shows *Seeds to grow (N)*; ⌘K lists *Seeds to grow*, *Growing ideas* and *Projects*. Once a week, open the seeds: delete, link, or let one grow.

Carnet also notices two things, at the top of the margin, without changing anything on its own:

- **“∴ this is the fourth time you come back to this idea”**: the note resembles others written weeks apart. *see them* lists them in order. An idea that keeps coming back unasked is often the one that matters.
- **“∴ this idea stands on its own”**: a seed or growing idea long enough, linked, reworked or returned to several times. Its reasons are written out; *Make it a project* changes its stage, *not yet* stops suggesting it.

### Notebooks, stacks and tags

- **Notebooks** (☰ or **⌘1**): a notebook is a folder. Create one with +, rename or delete it with ⋯. To file a note, drag it from the list onto a notebook, or choose its notebook in **ⓘ**.
- **Stacks**: groups of notebooks ("Research", "Workshop"…). Drag a notebook onto a stack to put it there. Clicking a stack shows all its notes.
- **Tags**: in ⓘ. Tags nest: `project/essay` is filed under `project`.
- **Shortcuts**: ☆ in ⓘ, for the notes you reopen all the time.

**A habit that pays off**: once a week, open the "No notebook" view (or the "Inbox") and file what's lying around. The weekly review (part 5) gives you the list.

---

## 3. Connect: where ideas gain value

### `[[ ]]` links

Type `[[` in a note: Carnet suggests your titles, Enter picks one. Clicking the link opens the note, or offers to create it if it doesn't exist yet. `[[Title|shown text]]` changes the link's text; `![[Title]]` alone on a line shows the other note inside this one.

Don't copy an idea from one note to another: **link it**.

### The margin: ∵ because, ∴ therefore

To the right of the note (or below it, on a small screen):

- **∵ because**: the notes that lead to this one, with the sentence where they mention it;
- **∴ therefore**: the notes this one leads to;
- **Unlinked mentions**: notes that quote its title without a link. "Link" turns it into a real link;
- **Related notes**: notes that share its rare words. "Link" adds a link at the end of the note, on a "See also:" line.

### The whispering margin

While you write, after a short pause, a very pale line may appear at the top of the margin: "∴ reminds me of *…*". It is an older note that echoes the paragraph you are writing. Ignore it, open it, or "link". Nothing is ever linked on its own.

### The graph

Palette › "Graph of ideas": all your notes as dots, coloured by stack, links as lines. Filter by stack, notebook or tag; tick "related notes" to see the kinships as dotted lines. In a note, ⓘ › "Graph of this note" shows only its neighbourhood. Look for the **lonely dots**: they are ideas waiting to be connected.

### The thread of reasoning

When you move from note to note through links, the path is written above the title: *A ∴ B ∴ C*. Click a step to go back to it. Handy to follow an idea without getting lost.

---

## 4. Find: even what you only half remember

Everything goes through **⌘K** (or the "Search or go to…" pill at the top):

- **By title**: a few letters, accents and case ignored. Enter opens.
- **In the text**: notes that contain all your words, with an excerpt.
- **By idea**: describe the idea in a sentence, the way you would tell it. For example: *"the idea where I said we should step back from AI to get the taste for thinking back"*. Carnet finds the notes that share the rare words of your sentence, without needing the exact ones, and shows the sentence that talks about it.
- **Commands**: type "dark", "graph", "review", "bin", "language"…
- **Nothing matches?** "Create the note …" is at the bottom of the list.

For a deeper search, with sorting and filters: **⌘⇧F** opens the list and its "Filter these notes…" field.

**To do**: in the notebooks drawer (or ⌘K), *To do* gathers every unticked `[ ]` box of all your notes, grouped by note. Tick one there: only that line of the note changes, and *Undo* is offered.

**When search by idea is not enough**: it compares words, not meaning. If you described the idea with very different words, ask your AI (part 6), which understands meaning.

---

## 5. Take stock: let ideas resurface

### The weekly review

The first time you open Carnet each week, it prepares a **"Weekly review, week of …"** note in the Journal:

- the **new notes**, by stack and notebook, with their first sentence;
- the **notes revisited**;
- the notes **to file**;
- **connections**: notes that talk about the same thing without being linked.

Take ten minutes to read it: file, link the connections that make sense, and add at the bottom what the week taught you. ⌘K › "Weekly review" reopens it at any time.

### The quiet signals

- **Patina**: a note you haven't opened for months has a paler title in the list. Maybe it's time to reread it.
- **Your own questions**: some days, the home page shows a question you once wrote in a note, with a link to it. An invitation to answer it.
- **"You were here"**: a note reopens exactly where you left it.

### Going back in time, and listening

- **Previous versions** (ⓘ or ⌘K): the history of the note, one entry per saved version. Read one, then *Restore this version* if you want it back; the current version stays in the history, and *Undo* is offered.
- **Listen to this note** (ⓘ or ⌘K): read aloud by a voice installed on your device. Online voices are never used, so the text does not leave the device.

---

## 6. Think with your AI

This is where Carnet becomes a second brain: the more ideas you drop into it, the better your AI knows you. First set up the connection (see [Claude and Gemini](ia.md)):

- **Claude** reads your notes through a local, read-only MCP server, from any project;
- **Gemini and NotebookLM** read an automatic copy in Google Drive (the "Privé" notebook never goes there).

### What to ask them

- *"Find the idea where I talked about… and tell me which note it's in."*
- *"Summarise my weekly review and tell me which ideas keep coming back."*
- *"Which notes are about my essay project? Turn them into an outline, citing the notes."*
- *"From my notes, suggest five article ideas that sound like me, not generic ones."*
- *"Write this email in my style: read two or three of my notes on the subject first."*
- *"Which ideas did I have more than six months ago and never come back to?"*

Always ask the AI to **cite the notes** it uses: you can check, and open the note in Carnet.

### Copy for an AI, and your portrait

- **Copy for an AI** (ⓘ or ⌘K): the open note, then the notes it links to, the ones that link to it and the related ones, copied as Markdown (40,000 characters at most, never the "Privé" notebook). Paste it into Claude, Gemini or ChatGPT, even without any connection set up.
- **Your portrait**: the Drive copy starts with `_portrait.md`, computed from your notes: what occupies you these last 30 days, your recurring themes, your active notebooks and projects, your most connected ideas, your own words (names, projects, people), the questions you asked yourself this year, and your rhythm. Ask NotebookLM *"read my portrait first"*: its answers will sound less generic.

### From Drive to your notes

A text prepared with Gemini, or a `.md` / `.txt` file saved from your phone's Drive app: drop it into **My Drive › Carnet - à importer**, and it becomes a note within a minute (see [import](import.md)).

---

## 7. Recipes: the tool at full power

**From an idea dictated while walking to an article**
1. Dictate the idea, with its keywords. Accept "follow-up to…" if Carnet attaches it to a project.
2. In the evening, open the note and link it with `[[ ]]` to the concepts it uses.
3. Open the note's graph: its neighbours are your material.
4. Ask Claude: *"From this note and the linked notes, suggest an article outline, in my style."*

**Preparing a project with six months of notes**
1. ⌘K › "By idea": describe the project in a sentence and open the notes it finds.
2. Create a summary note for the project that links them all with `[[ ]]`.
3. Give that summary to your AI: it will read the linked notes and start from *your* ideas.

**A ten-minute Sunday review**
1. Open the weekly review.
2. File the notes "to file", link the right connections.
3. Write one sentence at the bottom: what the week taught you.

**Emptying your head before sleep**
Microphone, three ideas in a row, phone down. Tomorrow, the review or "follow-up to…" will put them back in their place.

---

## 8. Shortcuts

| Shortcut | Action |
|---|---|
| ⌘K (or ⌘O) | Palette: search, go to a note, run a command |
| ⌘K on selected text | Make a link |
| ⌘⇧J | Daily note |
| ⌘⇧F | Open the list and its search field |
| ⌘\ | Open or put away both panels |
| ⌘1 / ⌘2 | Notebooks panel / list of notes |
| ⌘B / ⌘I | Bold / italic |
| ⌘E | See the raw Markdown |
| ⌘S | Save now (saving is automatic anyway) |
| Tab / ⇧Tab | Indent in a list |
| `[[` | Link to a note |
| Escape | Put away what's open, nearest first |

On Windows and Linux, ⌘ is Ctrl.

**Settings, all in ⌘K**: "Theme" (automatic, light, dark), "Language" (English, French), "My first name…" (for the greeting).

**Nothing gets lost**: a deleted note goes to the bin, from where you can bring it back. Your notes are Markdown files in a folder of your own: open them with any editor, and stop using Carnet whenever you like.
