# Usage guide

- [Full example](#full-example)
- [API reference](#api-reference)
- [Configuration](#configuration)
- [Run without Docker](#run-without-docker)
- [Troubleshooting](#troubleshooting)

## Full example

### 1. Create an account

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### 2. Get a token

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

### 3. Ask a question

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

## API reference

The interactive documentation is on http://localhost:8000/docs once the API runs.

| Method | Route | Purpose | Access |
|---|---|---|---|
| `POST` | `/auth/register` | Create an account (201) | open |
| `POST` | `/auth/login` | Get a token | open |
| `POST` | `/query/` | Ask a question | token |
| `GET` | `/users/` | List accounts | accounts of `ADMIN_EMAILS`, 403 otherwise |
| `POST` | `/admin/reindex` | Rebuild the vector store from the PDF | accounts of `ADMIN_EMAILS`, 403 otherwise |
| `GET` | `/health` | State of the API, its database and its index | open |

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT signing key, at least 32 characters | **Required** |
| `ADMIN_EMAILS` | Accounts allowed on `/users/` and `/admin/reindex`, comma-separated | empty |
| `DATABASE_URL` | PostgreSQL connection | **Required** |
| `GEMINI_API_KEY` | Google Gemini API key | **Required** |
| `PDF_PATH` | Path to handbook PDF | `/app/data/raw/data.pdf` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage (Docker Compose uses `/app/chroma`) | `data/vector_db/chroma` |
| `EMBEDDING_MODEL` | HuggingFace model | `sentence-transformers/all-MiniLM-L6-v2` |
| `CHUNK_SIZE` | PDF chunk size | `300` |
| `CHUNK_OVERLAP` | Chunk overlap | `50` |
| `N_RESULTS` | Passages sent to the LLM | `10` |

See [.env.example](../.env.example) for a complete file.

## Run without Docker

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

## Troubleshooting

### Empty vector store

**Symptom**: `Collection loaded with 0 documents`. It also happens after a change of `EMBEDDING_MODEL`: each model has its own index.

**Solution**:
```bash
docker compose stop app
docker compose run --rm app python -m app.scripts.init_vector_store
docker compose up -d --wait
```

### "The answer could not be generated"

Gemini refused the request or could not be reached. The logs give the type of error. Check `GEMINI_API_KEY`, the quota, and that `LLM_MODEL` still exists.

### Poor answers

Change `N_RESULTS`, `CHUNK_SIZE` or `EMBEDDING_MODEL` in `.env`, index again, and compare the scores:

```bash
docker compose exec app python -m app.scripts.evaluate_retrieval
```
