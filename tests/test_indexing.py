"""Vector store, indexing script and clustering."""
import runpy

import numpy as np
from langchain_core.documents import Document

from app.scripts.questions import questions_data
from app.services.clustering import ClusteringService
from app.services.vector_store import VectorStore


def docs(*texts):
    return [Document(page_content=t, metadata={"source": "test"}) for t in texts]


def test_documented_command_fills_the_store():
    """`python -m app.scripts.init_vector_store` must really index."""
    runpy.run_module("app.scripts.init_vector_store", run_name="__main__")
    assert VectorStore().collection.count() == len(questions_data) == 117


def test_indexing_twice_creates_no_duplicates():
    store = VectorStore()
    store.replace_documents(docs("reset a password", "map a network drive"))
    store.replace_documents(docs("reset a password", "map a network drive"))
    assert store.collection.count() == 2


def test_reindexing_updates_and_removes_old_documents():
    store = VectorStore()
    store.replace_documents(docs("reset a password", "map a network drive", "old page"))
    store.replace_documents(docs("reset a password", "configure a printer"))
    assert set(store.collection.get()["documents"]) == {
        "reset a password",
        "configure a printer",
    }


def test_search_returns_the_closest_document_first():
    store = VectorStore()
    store.replace_documents(docs("map a network drive", "reset a user password"))
    results = store.search("how to reset a password", n_results=2)
    assert results[0]["document"] == "reset a user password"
    assert results[0]["distance"] < results[1]["distance"]


def test_questions_do_not_change_the_clustering_model():
    service = ClusteringService()
    before = service.kmeans.cluster_centers_.copy()
    first = service.assign_cluster("my printer is broken")
    for _ in range(20):
        service.assign_cluster("a completely unrelated question")
    assert np.array_equal(before, service.kmeans.cluster_centers_)
    assert service.assign_cluster("my printer is broken") == first
