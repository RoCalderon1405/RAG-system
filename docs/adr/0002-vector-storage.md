# 0002. Store vectors in PostgreSQL with pgvector

- Status: accepted
- Date: 2026-12-21

## Context
The system stores report chunks, their metadata (report, edition, section, page) and one 768-dimension embedding per chunk.
Questions filter by edition and also search by similarity.
One person builds and runs the project, on one laptop, with a fixed delivery date.

## Options considered
1. PostgreSQL + pgvector: one engine for data, metadata and vectors / vector search shares resources with everything else.
2. Dedicated vector database, self-hosted (for example Qdrant): built for vector search / a second engine to configure, run and keep in sync.
3. Managed vector service (for example Pinecone): nothing to operate / external dependency, possible cost, and still a second data store.

## Decision
We chose PostgreSQL with pgvector because it keeps everything in a single database.
Storing and querying vectors happens in the same engine as the rest of the data, so there is no other database engine to configure and no added complexity.

## Consequences
- Easier: one service to start, back up and deploy; metadata filters and similarity search fit in one SQL query.
- Harder: index tuning is our job, and a much larger corpus could need a dedicated engine.
- To know if it was right: measure retrieval quality and query latency on the golden dataset. If they fall short because of the engine, write a new ADR that supersedes this one.
