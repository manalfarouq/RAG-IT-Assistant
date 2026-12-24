# Changelog

## 1.3.0 (2026-12-24)

### Changed

- `all-MiniLM-L6-v2` replaces `bge-small-en-v1.5`: the right chapter comes first for 57 % of the test questions instead of 38 %. See [the decision](docs/adr/0003-minilm-embeddings.md). **Set `EMBEDDING_MODEL` in `.env`, then index again.**
- Each embedding model has its own index, so two models can't be mixed.
- Shorter README, with an animated diagram and charts. Details moved to `docs/usage.md`.

### Added

- A request that Gemini refuses for a moment is tried three times.
- Measured results for Gemini's answers, in `docs/evaluation.md`.
- Data card, issue and pull request templates, monthly update of GitHub actions.

## 1.2.0 (2026-12-24)

### Added

- MIT licence, contributing and security guides.
- Checks on Gemini's answers: `python -m app.scripts.evaluate_answers`.
- Architecture diagrams (D2 and Mermaid) and measured latency.
- CI starts the real Docker stack, indexes a document and asks a question.

### Fixed

- The container could not download the embedding model: its cache folder belonged to root.

- Indexing while the API was running could make every question fail (error 500). The documentation now indexes before starting the API.

## 1.1.0 (2026-12-24)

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
