# RAG IT Assistant

[![CI](https://github.com/manalfarouq/RAG-IT-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/manalfarouq/RAG-IT-Assistant/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB)](https://www.python.org/)
[![MIT licence](https://img.shields.io/badge/licence-MIT-4F5B6B)](LICENSE)

**IT support answers are hidden in a 199-page handbook. This API finds them, and cites the pages so that anyone can check.**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg">
  <img src="docs/assets/workflow-light.svg" alt="Animation: a question becomes a vector, the ten closest passages of the handbook are found in ChromaDB, Gemini writes an answer from them and cites the pages.">
</picture>

## Overview

- **Answers with page numbers**, or the passages themselves when Gemini is unavailable.
- **Every part is measured**: the search, the answers and the response time.
- **REST API** with accounts, JWT tokens, admin routes and a history of questions.

The source is "The IT Support Handbook" by Mike Halsey (Apress, 2019). The book is not in this repository: bring your own copy.

## Demo

```bash
curl -X POST http://localhost:8000/query/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"question": "What Windows tool records user actions with annotated screenshots?"}'
```

```json
{
  "answer": "The Windows tool that records user actions with annotated screenshots is the **Problem Steps Recorder** (pages 186, 188).",
  "cluster": "User Assistance",
  "latency_ms": 2801.4
}
```

Shortened. The [usage guide](docs/usage.md) has the whole exchange, from the account to the answer.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="The client sends a question and a token to the FastAPI service. The API embeds it with MiniLM in its own process, takes the ten closest passages from ChromaDB, asks Gemini over HTTPS and stores accounts and history in PostgreSQL.">
</picture>

More views in [docs/architecture](docs/architecture/README.md): indexing, retrieval, and the sequence of one question.

## Quick start

You need Docker, a [Gemini API key](https://aistudio.google.com/apikey) and the handbook as a PDF.

```bash
git clone https://github.com/manalfarouq/RAG-IT-Assistant.git
cd RAG-IT-Assistant
cp .env.example .env     # set SECRET_KEY, GEMINI_API_KEY and the database password
mkdir -p data/raw        # then copy the handbook to data/raw/data.pdf

docker compose run --rm app python -m app.scripts.init_vector_store   # prints: Indexed 1288 chunks
docker compose up -d --wait
```

Then open http://localhost:8000/docs. Index before starting the API: ChromaDB does not support two programs writing to the same folder.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/retrieval-dark.svg">
  <img src="docs/assets/retrieval-light.svg" alt="Share of 117 questions whose chapter is found. First passage: MiniLM 57 %, BGE 37.6 %. First 3: 91 % and 88 %. First 5: 97 % and 92.3 %. First 10: 100 % and 96.6 %.">
</picture>

| Answers by Gemini, 36 questions | Result |
|---|---|
| Answered | 34 |
| Cite a page | 33 |
| Cite only pages they were given | 33 |
| Cite the right chapter | 33 |
| Questions outside the handbook refused | 4 of 5 |

| Response time | Median | p95 |
|---|---|---|
| Before Gemini, on CPU | 17 ms | 28 ms |

[Method, limits and commands to measure again](docs/evaluation.md). The answers were measured with BGE embeddings, before MiniLM became the default.

## Engineering decisions

| Decision | Why |
|---|---|
| [Index only the handbook](docs/adr/0001-index-only-the-handbook.md) | Reference questions ranked high but held no answer |
| [Classify by closest category](docs/adr/0002-classify-by-closest-category.md) | 57 % correct instead of 15 % with K-Means |
| [MiniLM embeddings](docs/adr/0003-minilm-embeddings.md) | The right chapter comes first for 57 % of questions instead of 38 % |

## Tests

```bash
pip install -r requirements-dev.txt
pytest tests --cov=app
ruff check app tests
```

36 tests cover 95 % of the code, with a real ChromaDB and no network or key. On every pull request, GitHub Actions also starts the Docker stack, indexes a small document and asks it a question.

## Limits

- The checks on answers are automatic: they verify the pages, not every sentence.
- The question category is only an indication (57 % correct). It does not change the answer.
- The book is in English, and so are the answers.
- There is no limit on login attempts or on the number of questions per user.

## Documentation

[Usage and configuration](docs/usage.md) · [Architecture](docs/architecture/README.md) · [Evaluation](docs/evaluation.md) · [Data card](docs/data-card.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Licence

Code: [MIT](LICENSE), by Manal Farouqi. The handbook is not covered by it: "The IT Support Handbook" © Apress.
