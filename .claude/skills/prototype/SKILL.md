---
name: prototype
description: Scope and build a new prototype step by step. Interviews the user to pin down the problem, users, success criteria, scope, constraints, assumptions and risks; writes a PROTOTYPE.md scope file; builds in small milestones; and commits each step to a prototype branch in git. Use for /prototype, or when someone wants to start, scope, plan or build a new prototype, proof of concept, POC or demo.
argument-hint: "[a sentence about your idea]"
---

# /prototype — scope and build a new prototype

You are guiding someone, who may not be technical, from a rough idea to a working prototype that is committed to git with a clear record of why it was built the way it was.

The user's starting idea (may be empty): $ARGUMENTS

Work through the phases in order. Keep each one light for a small idea, but do not skip any.

## Ground rules

- **One prototype = one folder + one branch.** Code and notes live in `prototypes/<slug>/`; work happens on branch `prototype/<slug>`.
- **`prototypes/<slug>/PROTOTYPE.md` is the single source of truth.** Start it from [templates/PROTOTYPE.md](templates/PROTOTYPE.md) and keep it current. It is how anyone — including a future Claude session running `/prototype-continue` — picks up the work, and it is what `/prototype-doc` turns into the Word brief.
- **Plain language.** Explain every technical choice in a sentence a non-developer could follow.
- **No real data, no secrets.** Use synthetic or public sample data only. Never real customer, policyholder, claims, employee or other personal data. Never commit passwords, keys or tokens; use a git-ignored `.env` file with a committed `.env.example`.
- **Commit locally at checkpoints; never push, merge or force-push without the user saying yes.** Stage only `prototypes/<slug>/` so nothing unrelated sneaks in.
- **Small steps.** Build one milestone at a time and show the user something working after each one.

## Phase 0 — Check the ground

1. Confirm you are at the repo root (the folder containing `.claude/skills/prototype/`) and that it is a git repo (`git rev-parse --is-inside-work-tree`). If it is not a git repo, explain and offer to run `git init -b main`.
2. Run `git status`. If there are uncommitted changes, tell the user what they are and ask what to do before going further. Do not discard anything.
3. Look for existing prototypes: `prototypes/*/PROTOTYPE.md` and branches matching `prototype/*` (`git branch -a --list "*prototype/*"`). If the idea sounds like one that already exists, ask whether to continue that one instead (that is `/prototype-continue`).

## Phase 1 — Interview

Read [interview-guide.md](interview-guide.md) and follow it. In short:

- 1–3 questions per turn, one topic at a time, in this order: idea and problem → users → success → scope → constraints → assumptions → risks → name and owner.
- Offer suggested answers so people can react rather than invent.
- Anything uncertain becomes an Assumption or a Future decision — do not force an answer.
- If the user says "just make reasonable assumptions", do so and list them clearly.
- Stop as soon as you can fill every section of the template.

## Phase 2 — Write the scope and plan

1. **Name it.** Propose a short title and a kebab-case slug (2–4 words, e.g. `broker-email-triage`). Check `prototypes/<slug>/` does not already exist.
2. **Branch.** If the repo has a remote (`git remote`), update first with `git switch main` and `git pull`. Then `git switch -c prototype/<slug>`.
3. **Pick the approach.** Choose the simplest technology that meets the need and the user's constraints. If the user has no preference, default to Python (with a simple web UI such as Streamlit if a UI is needed). Record the choice and the reason in *Approach and rationale* and as decision D1.
4. **Plan the build.** Break the work into 3–7 milestones. Each one must end in something the user can see or run. M1 is always the thinnest possible end-to-end slice (input → processing → output, however rough).
5. **Write `prototypes/<slug>/PROTOTYPE.md`** from the template. Fill in every section; replace every `<placeholder>`; delete unused example rows; write "TBC" rather than inventing facts. Front matter: `owner` from the interview (default `git config user.name`), `status: scoping`, `created` and `updated` = today, `doc_version: 0`. Leave the template's guidance comments in place — they help the next person and are left out of the Word brief.
6. **Get sign-off.** Show the short summary described at the end of the interview guide — not the whole file — and ask if anything should change. Revise until the user is happy.
7. **Checkpoint.** Set `status: building`, then commit:
   ```
   git add prototypes/<slug>
   git commit -m "prototype(<slug>): agree scope and plan"
   ```
8. Mention that they can run `/prototype-doc` at any point to get a Word brief of the scope to share before building. Then move on unless they want it now.

## Phase 3 — Build, one milestone at a time

Repeat for each milestone:

1. **Say what is next** in one or two sentences, and roughly what the user will be able to see at the end of it.
2. **Build it inside `prototypes/<slug>/` only.** Keep the prototype self-contained:
   - its own dependency file (`requirements.txt`, `pyproject.toml`, `package.json`…);
   - sample data in `prototypes/<slug>/data/` (synthetic);
   - no imports from other prototypes.
   Favour simple, readable code over clever or production-grade code. Add a short comment where a shortcut was taken on purpose.
3. **Run it and check it works.** Fix problems before moving on. Then tell the user exactly how to see it for themselves.
4. **Update PROTOTYPE.md:**
   - tick the milestone (`- [x]`);
   - add any decisions made along the way to *Decisions made*, with rationale and alternatives;
   - update *Assumptions* (prefix "Confirmed:" or "Wrong:" when you learn something);
   - add new items to *Future decisions* and *Risks*, especially gaps between this prototype and something production-ready;
   - keep *How to run* accurate (exact commands from the repo root);
   - set `updated` to today.
5. **Commit the milestone:**
   ```
   git add prototypes/<slug>
   git commit -m "prototype(<slug>): M<n> <short description>"
   ```
6. **Check in.** Ask whether to carry on, change direction, or stop for now.

If the scope changes while building, update the *Scope* and *Build plan* sections and record a decision explaining why. Do not let the prototype drift silently away from what was agreed.

## Phase 4 — Wrap up (end of every session, finished or not)

Do this whenever the user wants to stop, even mid-milestone:

1. **Session log.** Add an entry at the top of *Session log*: today's date, what was done, the next step, and any open questions. Be specific enough that someone else could carry on from it.
2. **Status.** Set `status` to `building`, `paused`, `demo-ready`, `done` or `abandoned`, and `updated` to today.
3. **Commit** (if there is unfinished work, say so in the message, e.g. `prototype(<slug>): WIP M3 – upload page half done`).
4. **Offer next steps:**
   - `/prototype-doc` to produce or refresh the Word brief;
   - pushing the branch so others can see it. Show the command and run it only if they say yes:
     ```
     git push -u origin prototype/<slug>
     ```
     If there is no remote yet, say so — the work is safe in local commits.
5. **Tell them how to resume:** open the repo in Claude Code and type `/prototype-continue <slug>`.
