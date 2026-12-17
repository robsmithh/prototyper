# Prototyper

A simple, repeatable way to go from **"I have an idea"** to **a working prototype** — with Claude doing the heavy lifting, and a clear record of why it was built the way it was.

You don't need to be a developer. You talk to Claude, it asks you questions, writes the plan, builds the prototype in small steps, and saves your progress as it goes.

---

## What's in the box

There are three commands. You type them into Claude Code.

| Type this | What happens |
|---|---|
| `/prototype` | Start something new. Claude interviews you about your idea, writes a one-page scope, then builds the prototype step by step, saving as it goes. |
| `/prototype-continue` | Pick up where you — or someone else — left off. Also works on a prototype that was started *without* this tool. |
| `/prototype-doc` | Create a Word document about the prototype: what it's for, the reasoning behind it, the assumptions it relies on, decisions made, and decisions still to make. |

---

## Before you start

You need three things on your computer:

1. **Claude Code** — either the **Code** tab in the Claude desktop app, or `claude` in a terminal.
2. **Git** — to save and share your work. Check by running `git --version`.
3. **Python 3.9 or newer** — only needed for the Word document. Check with `python --version`.
   (If you have [uv](https://docs.astral.sh/uv/) installed, Claude will use it and sort out the rest automatically.)

---

## Get the tool

Copy the repository to your computer (you only do this once):

```bash
git clone https://github.com/robsmithh/prototyper.git
cd prototyper
```

> **Want to push your prototypes back here?** Ask the repository owner to add your GitHub account as a collaborator. Without that you can still use the tool and commit locally — you just can't push.

Then open the `prototyper` folder in Claude Code:

- **Desktop app:** go to the **Code** tab and choose the `prototyper` folder.
- **Terminal:** run `claude` from inside the `prototyper` folder.

The commands only work when Claude Code is opened in this folder (the one with this README in it).

---

## Start a new prototype

Type `/prototype`, optionally followed by a sentence about your idea:

```
/prototype a tool that reads broker emails and pulls out the key policy details
```

Here's what happens next:

1. **Interview.** Claude asks a few questions at a time: what problem you're solving, who it's for, what success looks like, what's in and out of scope, and any constraints. It suggests answers so you can just pick one. Not sure about something? Say so — it gets written down as an assumption to check later. In a hurry? Say *"make reasonable assumptions"*.
2. **Scope.** Claude writes everything into a file called `PROTOTYPE.md` in a new folder, `prototypes/<your-prototype>/`, and shows you a short summary to approve.
3. **Build.** Claude builds the prototype in small steps (milestones). After each one it shows you how to try it, updates the plan, and saves a checkpoint.
4. **Wrap up.** When you stop — finished or not — Claude writes a short note of where things got to and what's next, so anyone can pick it up later.

You can stop at any time. Just say *"let's wrap up for today"*.

---

## Carry on with a prototype

Type `/prototype-continue`. Claude lists the prototypes it can find and asks which one, or you can name it:

```
/prototype-continue broker-email-triage
```

Claude reads the plan and the notes from last time, checks what actually works, tells you where things stand, and suggests the next step.

**Someone else's prototype?** Run `git fetch` first (see below) so your computer knows about it, then use `/prototype-continue`.

**A prototype built without this tool?** Point Claude at the folder:

```
/prototype-continue C:\Users\me\Documents\my-old-prototype
```

Claude copies it into `prototypes/` (your original is left alone), works out what it does, asks you a few questions to fill the gaps, and writes the `PROTOTYPE.md` for you.

---

## Create the Word document

Type `/prototype-doc` (optionally with the prototype's name). Claude:

1. checks the plan is complete — especially the reasoning, assumptions and decisions — and asks you about any gaps;
2. creates `prototypes/<your-prototype>/docs/<your-prototype>-brief.docx`.

The document covers: summary, problem, users, what success looks like, scope, constraints, approach and rationale, assumptions, decisions made, future decisions, risks, build plan, how to run it, and the session notes.

Run it again whenever things change — it's regenerated each time, and the version number goes up.

> **Want it in your company's style?** Save a Word file with your preferred fonts, colours and header/logo as `.claude/skills/prototype-doc/assets/template.docx`. It will be used automatically.

---

## Saving and sharing your work (git)

A few words you'll see:

- **Commit** — a save point. You can always go back to it.
- **Branch** — your own lane. Each prototype gets its own branch (called `prototype/<name>`) so people don't trip over each other.
- **Push** — upload your commits so others can see them.
- **Pull / fetch** — download other people's changes.

**Claude commits for you** at sensible points (when the scope is agreed, after each milestone, at the end of a session). **It always asks before pushing.** If you'd rather do it yourself, here are the commands. Replace `my-idea` with your prototype's name.

See what has changed:

```bash
git status
```

Save a checkpoint (commit):

```bash
git add prototypes/my-idea
git commit -m "prototype(my-idea): describe what you did"
```

Share it — the first time you push a prototype:

```bash
git push -u origin prototype/my-idea
```

Share it — every time after that:

```bash
git push
```

See which prototype branch you're on:

```bash
git branch --show-current
```

Get someone else's prototype:

```bash
git fetch
git switch prototype/their-idea
```

Get the latest version of the tool itself:

```bash
git switch main
git pull
```

**Getting a prototype into `main`:** when a prototype is ready to keep, open a *pull request* from its branch into `main` on [GitHub](https://github.com/robsmithh/prototyper/pulls), and ask someone to review it.

---

## Where everything lives

```
prototyper/
├── README.md                 ← you are here
├── CLAUDE.md                 ← instructions Claude follows in this repo
├── .claude/skills/           ← the three commands
│   ├── prototype/
│   ├── prototype-continue/
│   └── prototype-doc/
└── prototypes/
    └── my-idea/              ← one folder per prototype
        ├── PROTOTYPE.md      ← the plan, reasoning, decisions and notes
        ├── docs/             ← the Word document
        ├── data/             ← sample (made-up) data
        └── ...               ← the prototype itself
```

`PROTOTYPE.md` is the heart of each prototype. It's plain text — you can read and edit it yourself at any time.

---

## Good habits

- **Never use real customer, policyholder, claims or personal data.** Prototypes use made-up sample data. Claude will create some for you.
- **Never put passwords or keys in the files.** Claude keeps them in a `.env` file that is never committed.
- **Small steps.** If a milestone feels big, ask Claude to split it.
- **Wrap up properly.** The session note is what lets you (or a colleague) pick up quickly next time.
- **Push regularly** so your work is backed up and visible.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Claude doesn't recognise `/prototype` | Make sure Claude Code is opened in the `prototyper` folder — the one containing this README. |
| I can't see someone's prototype | Run `git fetch`, then `/prototype-continue` — their prototype is on its own branch. |
| The Word document won't generate | Run `python -m pip install python-docx`, then try again. If it says the file can't be written, close it in Word first. |
| `git push` says "Permission denied" or "403" | Either you haven't been added as a collaborator yet, or git is signed in to a different GitHub account (for example a work one). Ask to be added; if you have been, see "Signed in as the wrong GitHub account" below. Your work is safe locally in the meantime. |
| Strange git errors in a OneDrive folder | OneDrive syncing can interfere with git. If possible, keep the repository in a folder that OneDrive doesn't sync (e.g. `C:\dev\prototyper`). |

---

### Signed in as the wrong GitHub account

If you have more than one GitHub account on this computer, tell git which one to use for this repository by putting your GitHub username in the address (replace `your-username`):

```bash
git remote set-url origin https://your-username@github.com/robsmithh/prototyper.git
git push
```

A browser window opens the first time: sign in with that account. Your other GitHub logins are left alone.

---

## For maintainers

The tool lives at https://github.com/robsmithh/prototyper. To let someone push their prototypes, add them under **Settings → Collaborators** on GitHub.

To change how the tool behaves, edit the Markdown files in `.claude/skills/`. See `CLAUDE.md` for details.
