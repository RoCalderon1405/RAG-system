---
type: decisions
title: SDD decisions log
description: Append-only log of scoping decisions in the SDD chain.
tags: [sdd, decisions]
topic: sdd
---

# SDD decisions log (append-only)

| Date | Decision | Why |
|------|----------|-----|
| 2026-12-21 | Spec `phase-0-foundations` created retroactively, approval by phases. | The push gate (risk tier 2: CI) requires a spec linked to the branch; the owner chose to write it instead of disabling the gate. |
| 2026-12-21 | Out of scope: pre-commit hooks, frontend, API/worker containers. | Take-home schedule; CI already enforces lint; services are added when they have code. |
