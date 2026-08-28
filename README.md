# PrepLens

**Stack:** Python, FastAPI, React, PostgreSQL, OpenAI API, Docker

PrepLens is a source-grounded study assistant for interview-preparation notes. It searches the material I am actually studying, retrieves the most relevant passages, and generates answers with citations back to those sources.

I built it because a plausible AI answer is not necessarily useful if it cannot show where the information came from. PrepLens keeps retrieval visible and measurable rather than treating the language model as the source of truth.

The project is a small full-stack retrieval-augmented generation (RAG) system with persistent notes, several retrieval strategies, question history, feedback, and a hand-labeled retrieval benchmark.

## Architecture
```
              React
                |
                v
             FastAPI
                |
                v
          Service layer
         /      |       \
 ingestion   retrieval   answers
                |
      ---------------------
      |                   |
 keyword search       embeddings
      |                   |
      ------- hybrid ------
                |
                v
      SQLite / PostgreSQL
```
Notes are ingested from Markdown or text files and split into searchable chunks. There are three retrieval methods:
- Keyword retrieval matches query terms against note text
- Semantic retrieval compares vector embeddings of the question and note chunks
- Hybrid retrieval combines keyword and semantic scores

## Retrieval evaluation
Retrieval quality is measured rather than judged only from generated answers.

I created a project-specific benchmark with 199 authored questions across the included note categories, plus 27 insufficient-context or clarification examples. Each retrieval question identifies the source material that should be found.

On the final keyword-retrieval run at depth 5:
| Metric | Result |
| --- | ---: |
| Top-1 accuracy | **0.77** |
| Recall@3 | **0.87** |
| Recall@5 | **0.91** |
| MRR | **0.83** |
| Expected-term hit rate | **0.93** |

## Source-grounded answers
PrepLens generates answers from retrieved note chunks rather than asking the model to answer from an unrestricted prompt.

Each answer retains references to the chunks used during generation so the user can inspect the underlying notes.

The application also stores question history and source-level feedback, allowing retrieval results and previous answers to be reviewed rather than disappearing after one interaction.

This does not eliminate hallucination, though. If retrieval returns weak material or the notes themselves are incomplete, the generated answer can still be wrong. Citations make that failure easier to inspect.

## Run PrepLens
Create Python environment:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your_api_key"
```
Ingest and embed included notes:
```
python3 main.py ingest notes/
python3 main.py embed-chunks
```
Start API:
```
python3 -m uvicorn src.api.app:app --reload
```
Start the frontend (in another shell):
```
cd frontend
npm ci
npm run dev
```
Or start with Docker:
```
export OPENAI_API_KEY="your_api_key"
docker compose up --build
```
Run retrieval benchmark:
```
python3 main.py eval-retrieval \
  eval/retrieval_questions.sample.json \
  --methods keyword \
  --top-k 5
```

## Limitations
- it is local, single user tool
- does not support PDFs or browser uploads
- retrieval and generated answers are limited by quality and coverage of notes
- no complete clarification or abstention flow
- authentication, hosted deployment, and production vector database are outside of current scope



