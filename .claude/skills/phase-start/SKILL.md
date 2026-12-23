---
name: phase-start
description: Start a roadmap phase in teaching mode. Use when the owner types /phase-start <number> or says they are starting a new phase.
disable-model-invocation: true
---

Start phase $ARGUMENTS of `docs/roadmap.md`.

1. Read `docs/roadmap.md`, `CLAUDE.md` and the last entry of `docs/learning-log.md`.
2. Explain the phase in plain English: the goal, the 3-6 concepts it needs (each in 2-4 sentences, with a small example), and how it fits the architecture.
3. For each real design decision, give 2-3 options with trade-offs and a recommendation. Ask the owner to choose and to say why in one sentence.
4. List which parts are core logic and which are boilerplate, following CLAUDE.md. Claude writes both; for core logic, explain the design and wait for the owner's go first, and have the owner explain it back before the commit.
5. If the phase uses a web tool for the first time, say which one and offer `/tool-tour <tool>`.
6. Propose a step-by-step plan (each step < ~150 diff lines, each with its test and a commit message).
7. Stop and wait for approval. Do not edit files in this skill.
