---
type: spec
title: Spec — Phase 0 foundations
description: WHAT and WHY for the project foundations — one-command checks, local infrastructure, automatic CI, and the first two decision records.
tags: [sdd, spec]
timestamp: 2026-12-21T12:00:00Z
topic: sdd
slug: phase-0-foundations
status: approved
branch: feat/phase-0-foundations
---

# Spec — Phase 0 foundations

> Slug: `phase-0-foundations` · Status: approved · Created: 2026-12-21
> Inherits: [constitution](../constitution.md) (draft, ratifies nothing; constraints come from `CLAUDE.md`)

## Problem & why
The project has an API skeleton but no shared, repeatable way to check it. Without
one, every later phase (ingestion, retrieval, evaluation) is built on code nobody
can verify the same way twice. The owner also needs to show, in interviews, that
the project is reproducible by a stranger.

## Cost of not building it
Each later phase would re-invent how to run checks and how to start the database.
Mistakes would reach `main` unnoticed, and a reviewer cloning the repo could not
tell whether it works. The schedule has a fixed delivery date (2027-01-15), so
time lost to environment problems is time taken from the evaluation work that
the project is meant to showcase (estimate, not measured: about one session
per phase).

## The cheapest alternative
Do nothing now and run commands by hand as needed. It works for a single person
on a single machine. It is not enough because it leaves no proof that checks pass
on a clean machine, and the first thing a reviewer will look for is a green
automatic check on a pull request.

## Goals
- A newcomer can run the quality checks and the tests with one command each.
- Local infrastructure for the database and the queue starts with one command and reports when it is ready.
- Every pull request is checked automatically with the same commands used locally.
- The two first architecture decisions are written down, with their reasoning in the owner's words.

## Non-goals / out of scope
- Git hooks that run checks before each commit (the automatic check already enforces them).
- Any frontend structure or tooling (belongs to phase 6).
- Containers for the API and the background worker (added when they have code to run: worker in phase 1).
- Deployment, secrets management beyond the example variables file, and cloud infrastructure.
- Retrieval, ingestion or evaluation behaviour of any kind.

## Users & context
The owner, as the only developer, on a Windows machine with limited GPU memory;
and reviewers who clone the repository from GitHub and want it to work.

## What the user can do
Any developer with the repository cloned can: install dependencies, run lint and
type checks, run the tests that make no external calls, start and stop the local
database and queue, and open a pull request that is checked automatically. Direct
work on `main` is not allowed; changes land through pull requests.

## What result they get
Each command ends with a clear pass or fail and a non-zero exit code on failure.
The reference approved by the human is: a green check on the pull request page,
and `ready/healthy` status for both local services after the start command.

## What it must respect
- `CLAUDE.md` and `.claude/rules/backend.md`: strict typing, tests without network calls, config only through environment variables listed in `.env.example`.
- The no-LLM rule: the default test command never calls a model.
- Commit style: gitmoji + conventional commits; `main` is closed.
- Existing behaviour: the health endpoint and its tests keep passing.

## How it proves it
Local runs of each command with their exit status, plus the result of the first
automatic check on the pull request (screenshot or link of the green run). The
pull-request check can only be observed after the first push, so it is recorded
as a review-after item in the decision queue.

## Behaviour
- Main path: the developer runs install, lint, test; each reports pass. The start command brings up the database and queue and waits until both are healthy; the stop command removes them.
- Edge cases: starting twice does not fail or duplicate services; data survives a stop and start; the test command skips anything marked as needing a model or a full browser journey.
- Error paths: a failing lint, type check or test returns a non-zero status and names the failing item; the start command fails visibly if a service never becomes healthy.

## Acceptance criteria
- Given a fresh clone, When the developer runs the install and then the lint command, Then both finish with exit status 0.
- Given the current code, When the developer runs the test command, Then all tests pass and none calls an external model.
- Given the local services are stopped, When the developer runs the start command, Then both the database and the queue report healthy and the vector extension can be created in the database.
- Given the local services are running, When the developer runs the stop command, Then no service of the project remains running.
- Given a pull request from this branch, When it is opened, Then the automatic check runs the install, lint and test steps and ends green.
- Given the decision records folder, When the phase closes, Then two numbered records exist (repository layout, vector storage), each with the owner's stated reasoning.

## Points to clarify
- **suposición tomada** — el alcance es el del backend, Compose y CI más dos ADR; pre-commit y frontend quedan fuera. *Base:* decisión del dueño (respuesta 1) y el recorte pedido por ser un take-home. *Riesgo:* si un revisor espera pre-commit, se añade en minutos sin cambiar el resto.
- **suposición tomada** — el criterio del check automático en verde se verifica después del primer push. *Base:* solo puede observarse en GitHub y el gate bloquea el push hasta aprobar esta spec. *Riesgo:* si falla, se arregla en la misma rama antes del merge.
- **decisión diferida** — herramienta de línea de comandos de GitHub para abrir PRs y leer el CI; se instala cuando haga falta.
- **decisión diferida** — documentar las variables de la base de datos local en el archivo de ejemplo de variables; el dueño lo hará él mismo.
- **área no formulable** — qué cuenta como "listo" cuando se añada el frontend en la fase 6; todavía no sé enunciarlo.

## Revisions
- 2026-12-21 — Objeción registrada y superada por el dueño: la spec es retroactiva (pasos 1 a 4 ya construidos), así que no revisa la intención antes del código. Se mantiene porque documenta alcance y recortes para defender el proyecto. El dueño eligió escribirla en lugar de apagar el gate.
- 2026-12-21 — Aprobada por el dueño, aprobación por fases. Aclaró que "frontend fase 6" es la interfaz React del roadmap y queda fuera de esta fase. Sin `clarify` aparte: los huecos ya están tipados en Points to clarify.
