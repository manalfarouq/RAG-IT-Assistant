# Contributing

1. Open an issue first for anything larger than a small fix.
2. Create a branch from `main`: `feat/...`, `fix/...` or `docs/...`.
3. Run the checks below, then open a pull request that says what changes and why.

```bash
pip install -r requirements-dev.txt
ruff check app tests
pytest tests --cov=app --cov-fail-under=85
```

## Rules

- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org): `fix(auth): ...`.
- A bug fix comes with a test that fails without it.
- Tests use no network and no API key.
- A change to chunking, embeddings or search comes with the scores of `evaluate_retrieval`, before and after.
- Edit `requirements.in`, then regenerate `requirements.txt`.
- Never commit `.env`, the handbook, or a user's question.
