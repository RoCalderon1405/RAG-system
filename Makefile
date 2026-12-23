.PHONY: setup up down download-corpus check-corpus compare-readers lint format test

# Targets are added when there is something real to run
# (ingest in phase 1, eval in phase 3).

setup:
	cd backend && uv sync

up:
	docker compose up -d --wait

down:
	docker compose down

# Downloads the EIA reports to data/corpus/ and records them in data/manifest.json.
download-corpus:
	cd backend && uv run python -m app.cli.download_corpus

# Reports each file as valid, missing, different or not in the manifest.
check-corpus:
	cd backend && uv run python -m app.cli.check_corpus

# Scores the PDF readers against data/reference_tables.json. Docling takes about 10 minutes.
READER_ENV = uv run --no-project --python 3.12 --with psutil==7.2.2
compare-readers: export PYTHONPATH = backend
compare-readers:
	$(READER_ENV) --with pdfplumber==0.11.11 python evals/pdf_readers/compare.py pdfplumber-default
	$(READER_ENV) --with pdfplumber==0.11.11 python evals/pdf_readers/compare.py pdfplumber-aligned
	$(READER_ENV) --with docling==2.159.1 python evals/pdf_readers/compare.py docling

lint:
	cd backend && uv run ruff check . ../evals
	cd backend && uv run ruff format --check . ../evals
	cd backend && uv run mypy app tests

format:
	cd backend && uv run ruff check --fix .
	cd backend && uv run ruff format .

# No LLM calls: the llm and e2e markers are excluded.
test:
	cd backend && uv run pytest -m "not llm and not e2e"
	cd backend && uv run pytest ../evals/pdf_readers
