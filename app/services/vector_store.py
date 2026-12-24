"""
Vector store avec ChromaDB
"""
from pathlib import Path
import logging

import chromadb
from chromadb.config import Settings as ChromaSettings

from ..core.config import settings
from ..services.embeddings import embed_text, embed_texts

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self):
        self.persist_dir = Path(settings.CHROMA_PERSIST_DIR)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False)
        )

        self.collection = self.client.get_or_create_collection(
            name="it_support_docs"
        )
        
        logger.info(f"📊 Collection chargée avec {self.collection.count()} documents")

    def replace_documents(self, documents):
        """
        Indexe les documents et retire ceux d'une indexation précédente.

        Les identifiants dépendent de la position : relancer l'indexation met
        la collection à jour au lieu d'ajouter des doublons.
        """
        ids = [f"doc_{i}" for i in range(len(documents))]
        texts = [doc.page_content for doc in documents]

        self.collection.upsert(
            ids=ids,
            embeddings=embed_texts(texts),
            documents=texts,
            metadatas=[doc.metadata for doc in documents]
        )

        stale_ids = sorted(set(self.collection.get(include=[])["ids"]) - set(ids))
        if stale_ids:
            self.collection.delete(ids=stale_ids)

        logger.info(f"✅ Collection : {self.collection.count()} documents")

    def search(self, query, n_results=3):
        logger.info(f"🔍 Searching for: {query}")
        logger.info(f"📊 Collection size: {self.collection.count()}")
        
        query_embedding = embed_text(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

        logger.info(f"📦 Found {len(results['ids'][0])} results")
        
        if results['ids'][0]:
            logger.info(f"📏 Best distance: {results['distances'][0][0]:.3f}")

        return [
            {
                "id": results["ids"][0][i],
                "document": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            }
            for i in range(len(results["ids"][0]))
        ]
