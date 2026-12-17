---
name: prototype-continue
description: Pick up an existing or partially complete prototype and carry on building it. Works for prototypes started with /prototype (reads PROTOTYPE.md, the session log and git history to see where things got to) and for prototypes built some other way (drafts a PROTOTYPE.md from the code, then fills the gaps with a short interview). Use for /prototype-continue, or when someone wants to resume, continue, finish, take over or pick up a prototype.
argument-hint: "[prototype name, or path to an existing folder]"
---

# /prototype-continue — pick up a prototype where it was left

You are helping someone resume a prototype — their own or someone else's — without losing the thread of what was agreed and why.

What the user asked to continue (may be empty): $ARGUMENTS

The ground rules in [../prototype/SKILL.md](../prototype/SKILL.md) apply here too: one folder + one branch per prototype, PROTOTYPE.md as the single source of truth, plain language, no real data or secrets, and never push without asking.

## Step 1 — Find the prototype

- If the user named a slug or folder, use it.
- Otherwise, gather the candidates and ask which one:
  - folders with a `prototypes/*/PROTOTYPE.md` — show title, status, `updated` date, and the "Next" line from the latest session log entry;
  - prototype branches, including other people's: run `git fetch` (if there is a remote), then `git branch -a --list "*prototype/*"`. A branch whose folder you cannot see locally is probably someone else's prototype.
- If the user points at a folder **outside** the repo, or at a folder with code but no PROTOTYPE.md, go to Path B in Step 3.

## Step 2 — Get onto the right branch, safely

1. Run `git status`. If there are uncommitted changes, show them and ask what to do (usually: commit them as work in progress on the branch they belong to). Never discard work.
2. Switch to the prototype's branch: `git switch prototype/<slug>`. This also works for a branch that only exists on the remote — git creates a local copy that tracks it.
3. If the branch has a remote, bring it up to date: `git pull`.
4. If there is no branch (for example the prototype was committed straight to main), create one now from where it is: `git switch -c prototype/<slug>`.

## Step 3 — Rebuild the context

### Path A — the prototype has a PROTOTYPE.md

1. Read PROTOTYPE.md in full.
2. Read recent history: `git log --oneline -20 -- prototypes/<slug>`.
3. Skim the code to see what actually exists.
4. Try to run it using *How to run*. Note anything broken or missing.
5. Compare the plan with reality: do the ticked milestones really work? Is an unticked one half done? Has any "Future decision" come due? Note any mismatches.

### Path B — no PROTOTYPE.md (started without this tool)

1. **Bring it into the repo if it is outside.** Offer to *copy* it (not move it) to `prototypes/<slug>/`, leaving the original untouched. Do not copy `.git`, `.venv`/`venv`, `node_modules`, build output, `.env` or anything that looks like a secret or real personal data — list what you skipped. If it contains its own `.git` folder, mention that its history stays in the original folder.
2. **Investigate.** Read the code, any README or notes, and its git history if it has one. Try to run it.
3. **Draft PROTOTYPE.md** from [../prototype/templates/PROTOTYPE.md](../prototype/templates/PROTOTYPE.md). Fill in what you can work out and mark each inferred item with "(inferred — please confirm)". In *Build plan*, tick what already works and add milestones for what is missing. Record the existing technology choices as decisions with whatever rationale you can infer.
4. **Gap interview.** Using [../prototype/interview-guide.md](../prototype/interview-guide.md), ask only about what you could not infer — usually the problem, users, what success looks like, and what is left to do. Same style: 1–3 questions at a time, with suggestions.
5. **Confirm and checkpoint.** Show a short summary, apply corrections, remove the "(inferred…)" marks the user has confirmed, set `status: building`, then:
   ```
   git add prototypes/<slug>
   git commit -m "prototype(<slug>): adopt existing prototype and record scope"
   ```

## Step 4 — Brief the user: where we are

In no more than about eight lines:

- what the prototype is (one line);
- what works now;
- what is half done or broken;
- the next step (from the session log or the first unticked milestone);
- any future decisions or open questions that now need an answer;
- any mismatch between PROTOTYPE.md and the code.

Then ask once: "Has anything changed since last time — scope, priorities, deadline?" Update PROTOTYPE.md (and record a decision) if so.

## Step 5 — Agree the next step and build

Agree what to do in this session (default: the next unticked milestone). Then follow **Phase 3 (build, one milestone at a time)** and **Phase 4 (wrap up)** in [../prototype/SKILL.md](../prototype/SKILL.md) exactly — including updating PROTOTYPE.md, committing each milestone, writing a session log entry before stopping, and asking before any push.
