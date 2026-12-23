# RAG System: energy market analyst

Question answering over public U.S. Energy Information Administration (EIA) reports, with every answer traced back to its source.

## The problem

The EIA publishes its energy outlooks as long PDF reports, and the Short-Term Energy Outlook gets a new edition every month.
Finding one figure means opening the right edition and the right table. Seeing how a forecast changed means repeating that for each edition.
A general-purpose chatbot does not solve this: it can mix editions, lose units or invent a number.

## What it does

- Answers questions in plain language using only the indexed reports.
- Cites the report, edition, page and table behind each answer.
- Compares forecasts between editions, and uses the newest one when asked for the latest.
- Keeps tables as tables, so every number keeps its unit and year.
- Declines to answer when the reports do not cover the question.
- Measures answer quality against a versioned set of reference questions.

**Status:** foundations are in place: API skeleton, local database and queue, and automated checks. The features above are being built in the order of the [roadmap](docs/roadmap.md).

## Stack

| Part | Technology | State |
|---|---|---|
| API | Python 3.12, FastAPI, Pydantic | Skeleton with health check |
| Data and vectors | PostgreSQL 16 + pgvector | Running locally |
| Background jobs | Redis + arq | Redis running, worker planned |
| Answer pipeline | LangGraph | Planned |
| Evaluation | Ragas, LangSmith | Planned |
| Interface | React, TypeScript | Planned |
| Quality checks | ruff, mypy, pytest, GitHub Actions | Active |

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/), Docker and `make`.

```
git clone https://github.com/RoCalderon1405/RAG-system.git
cd RAG-system
make setup
make up
cd backend
uv run uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

Checks, from the repository root: `make lint` and `make test`. Stop the services with `make down`.

## Design decisions

- [One repository for the whole project](docs/adr/0001-repository-layout.md)
- [Vectors stored in PostgreSQL with pgvector](docs/adr/0002-vector-storage.md)
- [PDF reader chosen by measurement: pdfplumber with column rules](docs/adr/0003-pdf-reader.md)

## Data

Source: U.S. Energy Information Administration. The reports are in the public domain; [data/README.md](data/README.md) lists them.
Forecasts are projections, not investment advice.
