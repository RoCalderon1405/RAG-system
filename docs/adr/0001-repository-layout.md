# 0001. Keep the whole project in one repository

- Status: accepted
- Date: 2026-12-21

## Context
The project has a Python backend, a React frontend (phase 6), evaluation scripts, a versioned golden dataset and docs.
One person builds and maintains it. It is a small portfolio project, not a product with many users or teams.

## Options considered
1. One repository (monorepo): one place for code, tests and docs / CI has to cover every part, and the history mixes them.
2. One repository per part: independent versions and releases / changes that cross parts need coordinated pull requests.

## Decision
We chose one repository because it gives the owner more control and keeps the project simple.
With everything in one place, the tests are easier to keep under control.
Microservices, micro-frontends and multiple databases are not needed now and are not planned, so there are no independent parts that would justify separate repositories.

## Consequences
- Easier: one clone to run everything; a change to code, prompt, golden dataset and tests fits in one pull request.
- Harder: as the frontend and evaluations arrive, CI runs get longer unless jobs are split by folder.
- To know if it was right: a reviewer can clone once and run the checks, and CI time stays reasonable. If a part needs its own team or release cycle, write a new ADR that supersedes this one.
