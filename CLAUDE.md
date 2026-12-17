# Prototyper

A shared repo for scoping and building prototypes with Claude Code. Each prototype lives in its own folder with a `PROTOTYPE.md` that records its scope, rationale, assumptions and decisions, and is built on its own git branch.

Many people using this repo are not developers. Explain things in plain language, and say what you are about to do before doing it.

## Commands

| Command | Skill file | What it does |
|---|---|---|
| `/prototype` | `.claude/skills/prototype/SKILL.md` | Interview → scope → milestone-by-milestone build → commit |
| `/prototype-continue` | `.claude/skills/prototype-continue/SKILL.md` | Resume a prototype, including one started without this tool |
| `/prototype-doc` | `.claude/skills/prototype-doc/SKILL.md` | Generate the Word brief from PROTOTYPE.md |

If someone asks to start, resume or document a prototype in other words, use the matching skill.

## Layout

```
.claude/skills/
  prototype/            SKILL.md, interview-guide.md, templates/PROTOTYPE.md
  prototype-continue/   SKILL.md
  prototype-doc/        SKILL.md, scripts/build_doc.py, assets/ (optional template.docx)
prototypes/
  <slug>/               one folder per prototype
    PROTOTYPE.md        single source of truth: scope, rationale, assumptions, decisions, plan, session log
    docs/               generated Word brief
    data/               synthetic sample data
    ...                 the prototype's own code and dependency file
```

## Rules for working on prototypes

- **Stay in your lane.** Change only `prototypes/<slug>/` for the prototype being worked on. Do not edit other prototypes, or the tool itself (`.claude/`, `CLAUDE.md`, `README.md`), unless asked.
- **Keep PROTOTYPE.md current** whenever a prototype changes — even for a quick change made without a skill. Tick milestones, record decisions with their rationale, update assumptions, keep *How to run* accurate, and set `updated`.
- **Self-contained prototypes.** Each has its own dependency file and run instructions. No code shared between prototypes.
- **Simple over production-grade.** A prototype proves an idea. Favour speed and clarity, and record production gaps under *Future decisions* or *Risks* instead of building them.
- **Data and secrets.** Synthetic or public sample data only — never real customer, policyholder, claims, employee or other personal data. Never commit credentials; use a git-ignored `.env` and commit a `.env.example`.

## Git workflow

- One branch per prototype: `prototype/<slug>`. Do not commit prototype work directly to `main`.
- Commit messages: `prototype(<slug>): <what changed>`.
- Stage only the prototype's folder: `git add prototypes/<slug>`.
- Commit locally at checkpoints (scope agreed, each milestone, end of session, new brief).
- Never push, merge into `main`, rebase shared branches, force-push or delete branches without the user explicitly saying yes in this conversation.
- Never discard uncommitted work. If `git status` is not clean, ask first.

## Working on the tool itself

- Skills are plain Markdown in `.claude/skills/`. Keep the three skills consistent: `prototype-continue` and `prototype-doc` reuse the phases and template in `prototype/`.
- `build_doc.py` reads the headings and tables in `templates/PROTOTYPE.md`. If you change the template's structure, regenerate a brief from a filled-in example to check the output still looks right.
- Test the generator with: `python .claude/skills/prototype-doc/scripts/build_doc.py <path-to-a-prototype-folder>` (needs `python-docx`; or use `uv run --system-certs ...`, which installs it — `--system-certs` is needed on the corporate network).
- Keep `README.md` in step with any change to how the commands are used.
