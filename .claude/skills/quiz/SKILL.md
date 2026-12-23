---
name: quiz
description: Quiz the owner with interview-style questions about today's work. Use on /quiz.
disable-model-invocation: true
---

1. Look at today's commits (`git log --since=midnight -p`) and the last learning-log entry.
2. Ask 3 questions an AI Engineer interviewer would ask about this work: one concept, one design trade-off, one debugging scenario.
3. Ask one question at a time. Wait for the answer, then give a short model answer and what was missing.
4. Also correct the owner's English briefly when it would matter in an interview (one or two fixes, not every detail).
5. Add the questions and model answers to today's `docs/learning-log.md` entry.
