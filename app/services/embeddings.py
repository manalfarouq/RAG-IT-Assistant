"""Text embeddings"""
from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING

from ..core.config import settings

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


@lru_cache
def get_model() -> SentenceTransformer:
    # Imported here: loading torch takes several seconds
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.EMBEDDING_MODEL, token=settings.HF_TOKEN or None)


def embed_texts(texts: list[str]) -> list[list[float]]:
    return get_model().encode(texts).tolist()


def embed_text(text: str) -> list[float]:
    return embed_texts([text])[0]
