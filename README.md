# PrepLens

## Overview

PrepLens is a small, source-grounded study companion for interview-preparation notes. It searches the notes you actually study from, answers with the relevant sources in view, and keeps a history of what was useful.

## Tech Stack

- **Python 3.12 + FastAPI:** backend API, ingestion, retrieval, evaluation, and CLI workflows
- **React 19 + Vite:** local study-assistant frontend
- **SQLAlchemy Core + SQLite / PostgreSQL:** persistence for notes, chunks, embeddings, history, and feedback
- **OpenAI API:** embeddings, semantic retrieval, and source-grounded answer generation
- **Docker + Docker Compose:** local API and PostgreSQL environment
- **pytest:** deterministic retrieval, service, database, API, and generation testing
- **Standard library:** `argparse`, `json`, `pathlib`, and text-processing utiliti

## Why I Made This

It started from one of my largest grievances, a problem you are likely familiar with: a generic AI answer may sound convincing without being grounded in the material you trust, but its actually hallucinating. PrepLens keeps the retrieval step visible through citations, so an answer can point back to the notes that informed it.

## Core Capabilities

- Reads local Markdown and text notes, then splits them into searchable chunks
- Finds relevant material with keyword, semantic, hybrid, or feedback-aware retrieval
- Produces answers with citations back to the retrieved notes
- Saves source-level feedback along with question and answer history
- Includes a React/Vite frontend and a FastAPI backend
- Uses SQLite locally, or PostgreSQL through `DATABASE_URL`
- Includes Docker Compose for the API and PostgreSQL
- Comes with a hand-authored retrieval benchmark and failure analysis, so retrieval quality is something we can inspect rather than guess at

## Architecture

```text
React frontend
    ↓
FastAPI routes
    ↓
service layer
    ↓
retrieval / generation / feedback services
    ↓
SQLAlchemy Core
    ↓
SQLite or PostgreSQL
```

The app is uncomplicated: the frontend calls a thin API layer, the service layer handles retrieval and answer generation, and SQLAlchemy Core persists the results. OpenAI embeddings power semantic and hybrid retrieval; OpenAI generation writes answers from the retrieved source chunks, whose references are kept alongside the result.

## Quick Start

### Local SQLite

If you want to run it locally, start from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your_api_key"

python3 main.py ingest notes/
python3 main.py embed-chunks
python3 -m uvicorn src.api.app:app --reload
```

`OPENAI_API_KEY` needs to be exported in the same shell. Ingestion and keyword search work without it; embeddings, semantic/hybrid retrieval, and answer generation do not.

Then, in a second shell, start the frontend:

```bash
cd frontend
npm ci
npm run dev
```

The API is at `http://127.0.0.1:8000` (with interactive docs at `/docs`), and the frontend is at `http://localhost:5173`. If your API lives somewhere else, set `VITE_API_BASE_URL` before starting Vite.

Want PostgreSQL without Docker? Set `DATABASE_URL` to a supported SQLAlchemy PostgreSQL URL before ingesting. Otherwise, PrepLens simply uses `data/preplens.db`.

## Docker Compose

```bash
export OPENAI_API_KEY="your_api_key"
docker compose up --build
```

This brings up the FastAPI service and PostgreSQL, with database data stored in the `preplens_postgres_data` volume. The frontend still runs separately. With a fresh Compose database, load and embed the included notes from another terminal:

```bash
docker compose exec api python3 main.py ingest notes/
docker compose exec api python3 main.py embed-chunks
```

## A Few Useful Commands

```bash
# Ingest and inspect the note corpus
python3 main.py ingest notes/
python3 main.py list-docs

# Retrieve from the corpus
python3 main.py search "fast slow pointer"
python3 main.py semantic-search "how do I find a loop?"
python3 main.py hybrid-search "how do I find a loop?" --alpha 0.5

# Generate a cited answer and inspect history
python3 main.py ask "How do fast and slow pointers detect a cycle?"
python3 main.py history

# Run the labeled retrieval benchmark
python3 main.py eval-retrieval eval/retrieval_questions.sample.json \
  --methods keyword --top-k 5 --alpha 0.5 --failure-limit 5
```

Semantic and hybrid commands need stored chunk embeddings, so run `python3 main.py embed-chunks` first.

## Evaluation

Retrieval is the motivator of this project, so it is measured instead of judged. PrepLens includes a 199-question, hand-authored (so there is some bias in a sense) retrieval set spanning the included note categories, plus 27 insufficient-context or clarification examples. It is a project-specific benchmark built around these notes—not a standardized public benchmark.

At depth 5, the final keyword run measured 0.77 top-1 accuracy, 0.87 top-3 recall, 0.91 top-5 recall, 0.83 MRR, and a 0.93 expected-term hit rate. The evaluation also separates documents missing from the top five from documents that were found but ranked below first—a useful distinction when deciding what a failure really means.

See [the retrieval evaluation summary](docs/retrieval-evaluation-summary.md) for the manual failure review, category observations, and the status of the semantic/hybrid comparison.

## Tests

```bash
python3 -m pytest
cd frontend && npm run build
```

At this stopping point, all 53 Python tests pass. See the evaluation summary for the full wrap-up record.

## Current Limitations

- This is a local, developer-focused alpha, not a multi-user product with authentication or workspaces.
- Notes come from local files today; browser uploads and PDF ingestion are unsupported.
- A grounded answer can only be as good as the notes behind it—thin or loosely worded notes limit retrieval and answers alike.
- Semantic and hybrid retrieval, along with their benchmark comparison, need OpenAI credentials and stored embeddings.
- The benchmark is hand-authored for this project.
- The insufficient-context examples are useful evaluation data, but they are not yet connected to a production clarification or abstention flow.

## Future Directions

Things deliberately left for later include a production clarification/abstention gate, document refresh with content hashing, heading-aware chunking experiments, query-normalization and hybrid-alpha experiments, PDF ingestion, authentication and multi-user support, hosted deployment, and pgvector or another production vector store.

## Project Status

I feel I'm at a decent stopping point, to where I can pick up and resume later. It delivers the intended local, full-stack, source-grounded RAG experience. It has persistent notes and history, several retrieval modes, citation-backed answers, testable service boundaries, and a reproducible way to see where retrieval helps and where it falls short.

The missing production concerns are intentional boundaries. Authentication, browser uploads, PDFs, hosted infrastructure, a production vector store, and production abstention behavior remain future work.

The biggest lessons were simple but valuable: hard evaluation examples reveal problems that averages hide; a top-five miss is different from a ranking miss; source quality puts a ceiling on grounded answers; deterministic checks beat vague spot checks; and thin API/CLI entry points make the underlying service logic easier to test and reuse.
