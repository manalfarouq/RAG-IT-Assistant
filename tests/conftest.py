"""Test setup: no network, no real key, no model download."""
import hashlib
import os
import re

os.environ.update(
    SECRET_KEY="test-only-key-0123456789abcdef0123456789",
    DATABASE_URL="postgresql://unused:unused@localhost/unused",  # replaced by SQLite below
    GEMINI_API_KEY="test",
    ADMIN_EMAILS="admin@example.com",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import main  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.db import database  # noqa: E402
from app.rag import pipeline  # noqa: E402
from app.routes import query_router  # noqa: E402
from app.services import clustering, vector_store  # noqa: E402

PASSWORD = "SecurePass123!"


def fake_embedding(text: str) -> list[float]:
    """Normalised bag of words: texts sharing words are close to each other."""
    vector = [0.0] * 256
    for word in re.findall(r"\w+", text.lower()):
        vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % 256] += 1.0
    norm = sum(v * v for v in vector) ** 0.5 or 1.0
    return [v / norm for v in vector]


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    """Real ChromaDB in a temporary folder, fake embeddings."""
    monkeypatch.setattr(settings, "CHROMA_PERSIST_DIR", str(tmp_path / "chroma"))
    monkeypatch.setattr(settings, "PDF_PATH", str(tmp_path / "absent.pdf"))
    for module in (vector_store, clustering):
        monkeypatch.setattr(module, "embed_text", fake_embedding)
        monkeypatch.setattr(
            module, "embed_texts", lambda texts: [fake_embedding(t) for t in texts]
        )


@pytest.fixture
def llm_calls(monkeypatch):
    """Replaces Gemini and records what it would have received."""
    calls = []

    def fake_answer(question, context):
        calls.append({"question": question, "context": context})
        return "fake answer"

    monkeypatch.setattr(pipeline, "generate_answer", fake_answer)
    return calls


@pytest.fixture
def client(monkeypatch, llm_calls):
    """Full API on a fresh in-memory SQLite database."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine))
    query_router.get_pipeline.cache_clear()
    with TestClient(main.app) as test_client:
        yield test_client
    query_router.get_pipeline.cache_clear()
    engine.dispose()


@pytest.fixture
def login(client):
    """Creates an account and returns its authorization header."""

    def _login(email: str) -> dict:
        account = {"email": email, "password": PASSWORD}
        assert client.post("/auth/register", json=account).status_code == 201
        token = client.post("/auth/login", json=account).json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _login
