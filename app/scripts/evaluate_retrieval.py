"""Measure retrieval: python -m app.scripts.evaluate_retrieval

Each reference question belongs to a chapter of the handbook. Retrieval is right when it
finds passages of that chapter. The bookmarks of the PDF give the pages of each chapter.
"""
import json
import re
from bisect import bisect_right

import numpy as np
from pypdf import PdfReader

from app.core.config import settings
from app.scripts.questions import questions_data
from app.services.document_loader import load_and_split_pdf
from app.services.embeddings import embed_texts

CUTS = (1, 3, 5, 10)


def chapter_starts(reader: PdfReader) -> list[tuple[int, int]]:
    """(first page, chapter number); 0 for pages outside a chapter."""
    starts = [(1, 0)]

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
            elif match := re.match(r"Chapter (\d+)|Part |Index", item.title):
                starts.append((reader.get_destination_page_number(item) + 1, int(match[1] or 0)))

    walk(reader.outline)
    return sorted(starts)


def score(similarities: np.ndarray, chunk_chapters: np.ndarray, expected: np.ndarray) -> dict:
    ranking = np.argsort(-similarities, axis=1)
    hits = chunk_chapters[ranking] == expected[:, None]
    first = np.where(hits.any(axis=1), hits.argmax(axis=1) + 1, np.inf)
    return {
        **{f"hit@{k}": round(float((first <= k).mean()), 3) for k in CUTS},
        "mrr": round(float((1 / first).mean()), 3),
        f"precision@{settings.N_RESULTS}": round(float(hits[:, : settings.N_RESULTS].mean()), 3),
    }


def main() -> dict:
    starts = chapter_starts(PdfReader(settings.PDF_PATH))
    first_pages = [page for page, _ in starts]
    chunks = load_and_split_pdf()
    chapters = np.array(
        [starts[bisect_right(first_pages, c.metadata["page_number"]) - 1][1] for c in chunks]
    )
    # The 18 categories are listed in the order of the 18 chapters
    categories = list(dict.fromkeys(q["category"] for q in questions_data))
    expected = np.array([categories.index(q["category"]) + 1 for q in questions_data])

    questions = np.array(embed_texts([q["question"] for q in questions_data]))
    passages = np.array(embed_texts([c.text for c in chunks]))
    questions /= np.linalg.norm(questions, axis=1, keepdims=True)
    passages /= np.linalg.norm(passages, axis=1, keepdims=True)
    return {
        "embedding_model": settings.EMBEDDING_MODEL,
        "questions": len(expected),
        "chunks": len(chunks),
        "chunk_size": settings.CHUNK_SIZE,
        **score(questions @ passages.T, chapters, expected),
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
