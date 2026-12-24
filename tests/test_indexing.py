"""PDF loading, vector store, classification and retrieval score."""
import runpy

import numpy as np
import pytest

from app.core.config import settings
from app.scripts.evaluate_retrieval import score
from app.scripts.questions import questions_data
from app.services.classifier import QuestionClassifier
from app.services.document_loader import Chunk, load_and_split_pdf
from app.services.vector_store import VectorStore


def chunks(*texts):
    return [Chunk(text, {"source": "test"}) for text in texts]


def test_pdf_is_split_with_its_page_numbers(handbook):
    found = {c.text: c.metadata["page_number"] for c in load_and_split_pdf()}
    assert found == {"Reset a user password": 1, "Map a network drive": 2}


def test_missing_pdf_is_reported():
    with pytest.raises(FileNotFoundError):
        load_and_split_pdf()


def test_documented_command_fills_the_store(handbook):
    """`python -m app.scripts.init_vector_store` must really index, and only the handbook."""
    runpy.run_module("app.scripts.init_vector_store", run_name="__main__")
    assert VectorStore().collection.count() == 2


def test_indexing_twice_creates_no_duplicates():
    store = VectorStore()
    store.replace_documents(chunks("reset a password", "map a network drive"))
    store.replace_documents(chunks("reset a password", "map a network drive"))
    assert store.collection.count() == 2


def test_reindexing_updates_and_removes_old_documents():
    store = VectorStore()
    store.replace_documents(chunks("reset a password", "map a network drive", "old page"))
    store.replace_documents(chunks("reset a password", "configure a printer"))
    assert set(store.collection.get()["documents"]) == {"reset a password", "configure a printer"}


def test_each_embedding_model_has_its_own_collection(monkeypatch):
    """Changing the model must never search the vectors of the previous one."""
    VectorStore().replace_documents(chunks("reset a password"))
    monkeypatch.setattr(settings, "EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    assert VectorStore().collection.count() == 0


def test_search_returns_the_closest_document_first():
    store = VectorStore()
    store.replace_documents(chunks("map a network drive", "reset a user password"))
    results = store.search("how to reset a password", n_results=2)
    assert results[0]["document"] == "reset a user password"
    assert results[0]["distance"] < results[1]["distance"]


def test_question_gets_the_closest_category():
    classifier = QuestionClassifier()
    assert len(classifier.categories) == 18
    assert classifier.classify(questions_data[0]["question"]) == questions_data[0]["category"]
    assert classifier.classify("is documentation really important for training") == "Documentation"


def test_retrieval_score(monkeypatch):
    monkeypatch.setattr(settings, "N_RESULTS", 2)
    similarities = np.array([[0.9, 0.5, 0.1], [0.2, 0.9, 0.8]])  # found 1st, then 3rd
    result = score(similarities, np.array([1, 2, 3]), np.array([1, 1]))
    assert (result["hit@1"], result["hit@3"]) == (0.5, 1.0)
    assert result["mrr"] == round((1 + 1 / 3) / 2, 3)
    assert result["precision@2"] == 0.25
