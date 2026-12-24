"""Check Gemini's answers: python -m app.scripts.evaluate_answers [number of questions]

Automatic checks only. They show whether the answers rely on the passages, not whether every
sentence is right. Uses the real Gemini key: one request per question.
"""
import json
import re
import sys
import time
from bisect import bisect_right

from pypdf import PdfReader

from app.core.config import settings
from app.rag.pipeline import format_context
from app.scripts.evaluate_retrieval import chapter_starts
from app.scripts.questions import questions_data
from app.services.llm import UNAVAILABLE, generate_answer
from app.services.vector_store import VectorStore

SECONDS_BETWEEN_REQUESTS = 7  # stays under 10 requests per minute

# The handbook says nothing about these: the right answer is to say so
OUT_OF_SCOPE = [
    "What is the capital of Australia?",
    "How do I bake sourdough bread?",
    "Who won the 2022 Formula 1 championship?",
    "How do I configure a Kubernetes ingress controller?",
    "What is the boiling point of ethanol?",
]
REFUSAL = re.compile(
    r"insufficient|not (?:contain|provide|mention|include|cover|available|enough|possible)"
    r"|does ?n[o']t|do not|cannot|no information|unable",
    re.IGNORECASE,
)


def cited_pages(answer: str) -> set[int]:
    """Pages cited as "page 12", "pages 12, 14" or "p. 12-13"."""
    pages = set()
    groups = r"\bp(?:ages?|\.|p\.)\s*((?:\d+(?:\s*(?:,|and|&|-|–)\s*)?)+)"
    for group in re.findall(groups, answer, re.IGNORECASE):
        for first, last in re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", group):
            pages.update(range(int(first), int(last or first) + 1))
    return pages


def ask(store: VectorStore, question: str) -> tuple[str, set[int]]:
    """The answer, and the pages of the passages it was written from."""
    results = store.search(question, n_results=settings.N_RESULTS)
    answer = generate_answer(question, format_context(results))
    time.sleep(SECONDS_BETWEEN_REQUESTS)
    return answer, {int(r["metadata"]["page_number"]) for r in results}


def main(limit: int = 36) -> dict:
    starts = chapter_starts(PdfReader(settings.PDF_PATH))
    first_pages = [page for page, _ in starts]
    categories = list(dict.fromkeys(q["category"] for q in questions_data))
    store = VectorStore()

    # Evenly spread over the 18 chapters
    step = max(1, len(questions_data) // limit)
    selected = questions_data[::step][:limit]
    counts = dict.fromkeys(("answered", "cites_a_page", "only_real_pages", "right_chapter"), 0)
    for item in selected:
        answer, given = ask(store, item["question"])
        if answer.startswith(UNAVAILABLE):
            continue
        counts["answered"] += 1
        pages = cited_pages(answer)
        chapters = {starts[bisect_right(first_pages, p) - 1][1] for p in pages}
        counts["cites_a_page"] += bool(pages)
        counts["only_real_pages"] += bool(pages) and pages <= given
        counts["right_chapter"] += categories.index(item["category"]) + 1 in chapters

    replies = [ask(store, question)[0] for question in OUT_OF_SCOPE]
    refused = sum(bool(REFUSAL.search(r)) for r in replies if not r.startswith(UNAVAILABLE))
    return {
        "llm": settings.LLM_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
        "questions": len(selected),
        **counts,
        "out_of_scope_refused": f"{refused}/{len(OUT_OF_SCOPE)}",
    }


if __name__ == "__main__":
    print(json.dumps(main(*map(int, sys.argv[1:2])), indent=2))
