# Changelog

## 1.1.0 (unreleased)

### Changed

- Only the handbook is indexed, and 10 passages are sent to the LLM instead of 30. See [the decision](docs/adr/0001-index-only-the-handbook.md). **Run the indexing command again after updating.**
- Questions are classified by closest category instead of K-Means: 57 % correct instead of 15 %.
- `latency_ms` is now a number of milliseconds, not a text such as "2.80s".
- `google-genai`, PyJWT and bcrypt replace libraries that are no longer maintained.
- `SECRET_KEY` needs at least 32 characters, passwords between 8 characters and 72 bytes.
- `requirements.txt` pins every dependency. Edit `requirements.in`, then regenerate it.

### Added

- Retrieval evaluation: `python -m app.scripts.evaluate_retrieval`.
- `/health`, and one log line per request with its duration.

### Fixed

- Questions and search texts were written to the logs.
- A disabled account kept its access until its token expired.
- The embedding model was allowed to run code downloaded with it.

## 1.0.0 (2026-02-09)

- RAG pipeline with Gemini, ChromaDB and PostgreSQL.
- JWT authentication, 117 reference questions, Docker.
