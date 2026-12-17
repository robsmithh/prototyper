---
name: prototype-doc
description: Generate a structured Word document (.docx) brief for a prototype — summary, problem, users, scope, approach and rationale, assumptions, decisions made, future decisions, risks and build status — from its PROTOTYPE.md. Use for /prototype-doc, or when someone asks for a Word document, brief, write-up, summary document or report about a prototype.
argument-hint: "[prototype name]"
---

# /prototype-doc — produce the Word brief for a prototype

The brief is generated from `prototypes/<slug>/PROTOTYPE.md` by a script, so the document is only as good as that file. Most of your job is making PROTOTYPE.md complete and clear; the script does the formatting.

Which prototype (may be empty): $ARGUMENTS

## Step 1 — Find the prototype

- If the user named one, use `prototypes/<slug>/`.
- If you are already working on a prototype in this conversation, use that one.
- Otherwise list `prototypes/*/PROTOTYPE.md` (title, status, updated) and ask which.
- If it has no PROTOTYPE.md, explain that `/prototype-continue` can create one from the existing code first.

Make sure you are on its branch (`git switch prototype/<slug>`) so the document is committed in the right place.

## Step 2 — Quality pass on PROTOTYPE.md

Read the whole file, plus the code and `git log --oneline -- prototypes/<slug>` if you have not already. Check:

- **Summary** — 2–4 sentences someone senior could skim. It should say what it is, who it is for, and why.
- **Approach and rationale** — explains *why* this approach over the alternatives, not just what was built.
- **Assumptions** — each has a confidence level and a way to check it. Ones that were confirmed or disproved while building are marked "Confirmed:" or "Wrong:".
- **Decisions made** — every significant choice is there (technology, data, scope changes), each with a rationale and the alternatives considered. Compare with the code and git history: add any decision that was made but never recorded.
- **Future decisions** — what must be decided, why it matters, the options, and by when. Include what it would take to move beyond a prototype (real data, security review, integration, hosting, support, cost).
- **Risks**, **Build plan** (ticks match reality) and **How to run** are current.
- No `<placeholders>` left.

Fill gaps from what you know. Ask the user only for things you cannot work out — in one short batch, not one at a time. Never invent facts; write "TBC" for genuine unknowns. Show the user a short list of what you added or changed.

## Step 3 — Bump the version

In the front matter, add 1 to `doc_version` and set `updated` to today's date.

## Step 4 — Generate

From the repo root, run (if `python` is not found, try `py`, then `python3`):

```
python .claude/skills/prototype-doc/scripts/build_doc.py prototypes/<slug>
```

If it says "python-docx is not installed", either:

- run it with `uv`, which installs python-docx by itself:
  ```
  uv run .claude/skills/prototype-doc/scripts/build_doc.py prototypes/<slug>
  ```
  On a corporate network, if uv reports a certificate error (`invalid peer certificate` / `UnknownIssuer`), add `--system-certs` after `uv run` (older uv versions call it `--native-tls`); or
- tell the user, run `python -m pip install python-docx`, and try again.

Options, only if the user asks: `--no-log` leaves the session log out; `--out <path>` writes somewhere else; `--template <file.docx>` uses a company template's styles. A template saved as `.claude/skills/prototype-doc/assets/template.docx` is used automatically.

## Step 5 — Check the output

- The script prints `Wrote <path>` and then any `WARNING:` lines. For each warning about an empty section or leftover placeholder, fix PROTOTYPE.md (asking the user if needed) and run the script again.
- If it says the file could not be written, the document is probably open in Word — ask the user to close it.

## Step 6 — Hand over and commit

1. Tell the user where the document is (`prototypes/<slug>/docs/<slug>-brief.docx`) and summarise in a few lines what it covers, including how many assumptions, decisions and future decisions it lists.
2. Commit both files:
   ```
   git add prototypes/<slug>
   git commit -m "prototype(<slug>): brief v<doc_version>"
   ```
3. Offer to push the branch so others can read it (`git push -u origin prototype/<slug>`) — only run it if they say yes.
