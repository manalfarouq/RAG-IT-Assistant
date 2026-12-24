# RAG IT Assistant

[![CI](https://github.com/manalfarouq/RAG-IT-Assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/manalfarouq/RAG-IT-Assistant/actions/workflows/ci.yml)

> Answers IT support questions with passages and page numbers from "The IT Support Handbook" by Mike Halsey.

## Overview

Ask an IT support question. The API searches the handbook, sends the closest passages to Gemini, and returns an answer that cites its pages.

### Key Features

- **Search measured**: the right chapter is in the first 5 passages for 97 % of 117 test questions, measured with the MiniLM embeddings ([method and limits](docs/evaluation.md))
- **Answers with page numbers**, and the passages themselves when Gemini is unavailable
- **18 question categories**, found by comparing embeddings
- **REST API** with accounts, JWT tokens and admin-only routes
- **History** of questions and answers in PostgreSQL

---

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="The client sends a question and a token to the FastAPI service. The API embeds it with BGE in its own process, takes the ten closest passages from ChromaDB, asks Gemini over HTTPS and stores accounts and history in PostgreSQL.">
</picture>

[All views](docs/architecture/README.md): containers, indexing and retrieval, sequence of one question.

Main decisions are explained in [docs/adr](docs/adr).

### Component Responsibilities

| Component | Purpose | Technology |
|-----------|---------|------------|
| **RAG Pipeline** | Orchestrates retrieval and generation | Custom Python |
| **Vector Store** | Semantic search on documents | ChromaDB + BGE embeddings |
| **Classifier** | Gives each question a category | BGE embeddings |
| **LLM** | Generates contextual answers | Google Gemini 2.5 Flash |
| **Database** | Stores users and query history | PostgreSQL |
| **API** | HTTP interface | FastAPI |

---

## Installation

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- Google Gemini API key ([get one here](https://aistudio.google.com/apikey))

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/manalfarouq/RAG-IT-Assistant.git
cd RAG-IT-Assistant

# 2. Configure environment
cp .env.example .env
# Edit .env: SECRET_KEY, GEMINI_API_KEY and the database password

# Put your copy of the handbook in data/raw/data.pdf (it is not in this repository)

# 3. Index the handbook, before starting the API
docker compose run --rm app python -m app.scripts.init_vector_store

# 4. Start the API and wait until it is ready
docker compose up -d --wait

# 5. Access API documentation
# Open http://localhost:8000/docs
```

Step 3 prints `Indexed 1288 chunks`. To index again while the API is running, use `POST /admin/reindex`: ChromaDB does not support two programs writing to the same folder.

---

## Usage

### 1. Register a User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1...",
  "token_type": "bearer"
}
```

### 3. Ask a Question

```bash
curl -X POST http://localhost:8000/query/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What Windows tool records user actions with annotated screenshots?"
  }'
```

Response:
```json
{
  "id": 1,
  "user_id": 1,
  "question": "What Windows tool records user actions with annotated screenshots?",
  "answer": "The Windows tool that records user actions with annotated screenshots is the **Problem Steps Recorder** (pages 186, 188).",
  "cluster": "User Assistance",
  "latency_ms": 2801.4,
  "created_at": "09/02/2026 00:32:44"
}
```

---

## Project Structure

```
RAG-IT-Assistant/
├── app/
│   ├── auth/                 # Authentication & JWT
│   │   └── token_auth.py
│   ├── core/
│   │   └── config.py         # Settings (env variables)
│   ├── db/
│   │   └── database.py       # SQLAlchemy setup
│   ├── models/               # Database models
│   │   ├── user_model.py
│   │   └── query_model.py
│   ├── rag/
│   │   └── pipeline.py       # Main RAG orchestration
│   ├── routes/               # API endpoints
│   │   ├── register_router.py
│   │   ├── login_router.py
│   │   ├── getAllUsers_router.py  # Admin only
│   │   ├── admin_router.py        # Admin only
│   │   └── query_router.py
│   ├── schemas/              # Pydantic models
│   │   ├── auth_schema.py
│   │   ├── user_schema.py
│   │   └── query_schema.py
│   ├── scripts/
│   │   ├── init_vector_store.py  # Indexing script
│   │   ├── evaluate_retrieval.py # Retrieval score
│   │   ├── evaluate_answers.py   # Checks on Gemini's answers
│   │   └── questions.py          # 117 predefined questions
│   ├── services/             # Core services
│   │   ├── classifier.py     # Question categories
│   │   ├── document_loader.py    # PDF processing
│   │   ├── embeddings.py     # Text → vectors
│   │   ├── llm.py            # Gemini integration
│   │   └── vector_store.py   # ChromaDB wrapper
│   └── main.py               # FastAPI app
├── data/
│   ├── raw/
│   │   └── data.pdf          # Source handbook
│   └── vector_db/
│       └── chroma/           # Persistent embeddings
├── docs/                     # Evaluation and decisions
├── tests/
├── docker-compose.yml
├── Dockerfile
├── requirements.in           # Direct dependencies
├── requirements.txt          # All pinned versions, generated
├── requirements-dev.txt
├── .env
└── README.md
```

---

## Technical Deep Dive

### How RAG Works Here

1. **User asks question** → API receives request
2. **Question encoding** → Converted to vector embedding (BGE model)
3. **Semantic search** → ChromaDB finds the 10 closest passages
4. **Context building** → Joins them with their page numbers
5. **LLM generation** → Gemini generates an answer from this context
6. **Response storage** → Saved to PostgreSQL with metadata

### Key Design Decisions

#### Why BGE Embeddings?

- **BAAI/bge-small-en-v1.5**: Optimized for English retrieval
- Size: 33M parameters (fast inference)

#### Why ChromaDB?

- **Persistent storage**: Kept in the `chroma_data` Docker volume
- **Vector search**: default squared L2 distance (lower is closer)

#### Why Gemini?

- **gemini-2.5-flash**: fast, with a free tier
- One model name to change in `.env` (`LLM_MODEL`)

#### Chunk Size: 300 chars

Three sizes were measured. With 300 characters, the right chapter is most often in the first 5 passages. [Results](docs/evaluation.md)

### Question Categories

The 117 reference questions are labelled with 18 categories:

1. IT Fundamentals
2. IT Systems
3. User Management
4. Troubleshooting & Methodology
5. Diagnosis & Communication
6. Problem Analysis
7. System Architecture
8. Human Factor
9. Hardware & Peripherals
10. Infrastructure & Environment
11. Documentation
12. Guides & Procedures
13. Administrative Management
14. Windows Tools
15. Advanced Diagnostics
16. Remote Support
17. Remote Administration
18. User Assistance

Any other question gets the category whose reference questions are closest on average. It is right for 57 % of the reference questions when each one is hidden in turn. The category is an indication and does not affect the answer.

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key, at least 32 characters | **Required** |
| `ADMIN_EMAILS` | Accounts allowed on `/users/` and `/admin/reindex`, comma-separated | empty |
| `DATABASE_URL` | PostgreSQL connection | **Required** |
| `GEMINI_API_KEY` | Google Gemini API key | **Required** |
| `PDF_PATH` | Path to handbook PDF | `/app/data/raw/data.pdf` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage (Docker Compose uses `/app/chroma`) | `data/vector_db/chroma` |
| `EMBEDDING_MODEL` | HuggingFace model | `BAAI/bge-small-en-v1.5` |
| `CHUNK_SIZE` | PDF chunk size | `300` |
| `CHUNK_OVERLAP` | Chunk overlap | `50` |
| `N_RESULTS` | Passages sent to the LLM | `10` |

See [.env.example](.env.example) for a complete file.

---

## Performance

- **Retrieval**: right chapter in the first 5 passages for 97 % of the test questions, in the first position for 57 %, measured with the MiniLM embeddings. [Method, results and limits](docs/evaluation.md)
- **Latency before Gemini**: median 17 ms, p95 28 ms to embed, classify and search 1,288 passages, over the 117 test questions, on CPU only (4 cores, 2.1 GHz). Measured with an untrained model of the same size as `bge-small-en-v1.5`, which could not be downloaded where the test was run: the computing time is about the same, not the quality of the results.
- **Total latency**: each answer returns its own `latency_ms`, which adds the wait for Gemini. That wait was not measured, and no load test has been run.

---

## Development

### Local Setup (without Docker)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start PostgreSQL locally
# Adjust DATABASE_URL in .env

# 4. Start server (tables are created on startup)
uvicorn app.main:app --reload
```

### Running Tests

```bash
pip install -r requirements-dev.txt
pytest tests --cov=app
```

### Code Quality

```bash
ruff check app tests
```

34 tests cover 94 % of the code. They use a real ChromaDB in a temporary folder, SQLite, and fake embeddings and LLM answers. They need no API key and no network. On every pull request, GitHub Actions runs them, then starts the real Docker stack and asks it a question.

---

## Troubleshooting

### Vector Store Empty After Restart

**Symptom**: `Collection loaded with 0 documents`

**Solution**:
```bash
docker compose stop app
docker compose run --rm app python -m app.scripts.init_vector_store
docker compose up -d --wait
```

### "The answer could not be generated"

Gemini refused the request or could not be reached. The logs give the type of error. Check `GEMINI_API_KEY`, the quota, and that `LLM_MODEL` still exists.

### Poor Answers

Change `N_RESULTS`, `CHUNK_SIZE` or `EMBEDDING_MODEL` in `.env`, index again, and compare the scores:

```bash
docker compose exec app python -m app.scripts.evaluate_retrieval
```

---

## Limits

- The search is measured. The answers written by Gemini only have [automatic checks](docs/evaluation.md#answers), to run with your own key.
- The book is in English, and so are the answers.
- There is no limit on login attempts or on the number of questions per user.
- Changing the embedding model requires indexing again.

---

## Data Sources

### Predefined Questions

Located in `app/scripts/questions.py`:
- 117 questions
- Organized by book chapters
- Categories assigned manually

### PDF Content

- **Title**: The IT Support Handbook
- **Author**: Mike Halsey
- **Publisher**: Apress (2019)
- **Pages**: 199 in the PDF used here
- **Chunks**: 1,288 (300 characters at most)

---

## API Reference

### Authentication Endpoints

#### POST /auth/register
Register new user

**Request**:
```json
{
  "email": "string",
  "password": "string"
}
```

**Response**: `201 Created`

#### POST /auth/login
Get access token

**Request**:
```json
{
  "email": "string",
  "password": "string"
}
```

**Response**:
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

### Query Endpoints

#### POST /query/
Execute RAG query (requires authentication)

**Headers**: `Authorization: Bearer <token>`

**Request**:
```json
{
  "question": "string"
}
```

**Response**:
```json
{
  "id": 1,
  "user_id": 1,
  "question": "string",
  "answer": "string",
  "cluster": "string",
  "latency_ms": 2801.4,
  "created_at": "09/02/2026 00:32:44"
}
```

#### GET /users/
List accounts. Requires a token from an account listed in `ADMIN_EMAILS` (403 otherwise).

#### POST /admin/reindex
Rebuild the vector store from the PDF. Same access rule.

#### GET /health
State of the API, its database and its index. No authentication

---

## License

Code: [MIT](LICENSE).

The handbook is not covered by this licence and is not in this repository: "The IT Support Handbook" © Apress.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md).

---

## Support

For issues or questions:
- Open GitHub issue
- Check logs: `docker compose logs -f app`
- Review API docs: http://localhost:8000/docs

---

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
