# Interview guide

Use this to run the scoping interview in Phase 1 of `/prototype` (and the gap interview in `/prototype-continue`).

## How to interview

- **Ask 1–3 questions per turn**, all on the same topic. Never send a wall of questions.
- **Offer starting points.** Suggest 2–4 likely answers or an example so people can react rather than invent. Use the AskUserQuestion tool when the options are clear-cut; ask in plain text when the answer needs their own words.
- **Reflect back.** After each topic, restate what you heard in one or two lines before moving on. It catches misunderstandings early.
- **Make vague answers concrete, once.** "Faster" → "Faster than what, and by roughly how much?" If it is still vague after one follow-up, move on and record it as an assumption.
- **Do not force certainty.** "Not sure" is a valid answer. Record it as an assumption (if we are guessing) or a future decision (if someone has to choose later).
- **Push back on scope creep, kindly.** "Could the prototype prove the idea without that? We can list it as a future decision."
- **Respect "just make reasonable assumptions".** If the user says this, stop asking, make sensible choices, and list each one clearly in the Assumptions table for them to check.
- **Skip what you already know.** If the opening description answered a question, do not ask it again — confirm it in your reflection instead.
- **Stop when you can fill every section of the template.** A small idea might need three or four rounds; a big one maybe eight.

## Topics, in order

### 1. The idea and the problem → *Summary, Problem*

- In a sentence or two, what is the idea?
- What happens today without it? What is painful, slow, risky or expensive about that?
- Why now — what has changed, or what triggered this?

Good looks like: a specific situation with a specific cost ("Underwriters re-key broker submissions by hand, about 20 minutes each").

### 2. Users → *Users*

- Who would use this day to day?
- Who else needs to see it or be convinced (a manager, a sponsor, another team)?
- How comfortable are the users with technology? (This shapes the interface.)

### 3. Success → *What success looks like*

- Picture the demo. What does someone see the prototype do that makes them say "yes, that's it"?
- After the demo, what would make you call this a success? (Time saved, accuracy, a decision made, a sponsor agreeing to fund the next step…)
- What would make it a failure, or tell you to stop?

Good looks like: one demo moment plus 2–4 signals you could actually check.

### 4. Scope → *Scope*

- What must the prototype do to prove the idea? (Aim for the smallest set.)
- What would be nice, but can wait?
- What should it definitely **not** do? (Common: no real logins, no production integrations, no real customer data.)

Put "nice but can wait" items in Out of scope or Future decisions, not In scope.

### 5. Constraints → *Constraints*

- How much time is there? (A day, a week, a few weeks?)
- Any technology preferences or requirements? (Language, must run in a browser, Excel in / Excel out, etc.) If none, propose the simplest option and say why.
- What data will it use? It must be synthetic or publicly available sample data — never real customer, policyholder, claims, employee or other personal data.
- Does it need to talk to other systems? For a prototype, prefer files or fake (mock) versions over live connections.
- Anyone who has to approve or review it?

### 6. Assumptions and unknowns → *Assumptions, Future decisions*

- What are we taking for granted that, if wrong, would sink the idea?
- What do we not know yet that someone will need to decide later?

Also collect assumptions you noticed during the earlier topics and play them back for confirmation.

### 7. Risks → *Risks*

- What could stop this prototype being built or being useful?
- Anything sensitive about it (data, reputation, regulation)?

### 8. Name and owner → *front matter*

- What should we call it? (Suggest a short name and slug.)
- Who owns it? (Default to `git config user.name`; confirm.)

## After the interview

Draft the full PROTOTYPE.md, then show a **short** summary for sign-off (not the whole file):

- One-line pitch
- In scope / out of scope (bullets)
- Success: the demo moment and signals
- Top 3 assumptions
- The milestones
- The suggested approach and the main reason for it

Ask: "Does this look right? Anything to change before I start building?"
