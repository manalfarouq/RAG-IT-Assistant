"""Vector store on ChromaDB"""
import logging
import re
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings

from ..core.config import settings
from .document_loader import Chunk
from .embeddings import embed_text, embed_texts

logger = logging.getLogger(__name__)


def collection_name() -> str:
    """One collection per embedding model: vectors of two models can't be compared."""
    model = settings.EMBEDDING_MODEL.rstrip("/").split("/")[-1]
    return "it_support_docs_" + re.sub(r"[^a-zA-Z0-9_-]", "-", model)


class VectorStore:
    def __init__(self):
        path = Path(settings.CHROMA_PERSIST_DIR)
        path.mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(
            path=str(path), settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = client.get_or_create_collection(name=collection_name())
        logger.info("Collection loaded with %s documents", self.collection.count())

    def replace_documents(self, chunks: list[Chunk]) -> None:
        """
        Index the chunks and remove those of a previous run.

        Ids depend on the position: indexing again updates the collection
        instead of adding duplicates.
        """
        ids = [f"doc_{i}" for i in range(len(chunks))]
        texts = [chunk.text for chunk in chunks]
        self.collection.upsert(
            ids=ids,
            embeddings=embed_texts(texts),
            documents=texts,
            metadatas=[chunk.metadata for chunk in chunks],
        )
        stale_ids = sorted(set(self.collection.get(include=[])["ids"]) - set(ids))
        if stale_ids:
            self.collection.delete(ids=stale_ids)
        logger.info("Collection holds %s documents", self.collection.count())

    def search(self, query: str, n_results: int) -> list[dict]:
        """Closest chunks first."""
        found = self.collection.query(query_embeddings=[embed_text(query)], n_results=n_results)
        columns = (found["documents"][0], found["metadatas"][0], found["distances"][0])
        return [
            {"document": document, "metadata": metadata or {}, "distance": distance}
            for document, metadata, distance in zip(*columns, strict=True)
        ]
