"""Question -> closest passages -> answer"""
import logging

from ..core.config import settings
from ..services.classifier import QuestionClassifier
from ..services.llm import generate_answer
from ..services.vector_store import VectorStore

logger = logging.getLogger(__name__)

NOTHING_FOUND = "I couldn't find relevant information. The handbook may not be indexed yet."


def format_context(results: list[dict]) -> str:
    """Passages sent to the LLM, each with its page."""
    return "\n\n---\n\n".join(
        f"[Page {r['metadata'].get('page_number', 'N/A')}]\n{r['document']}" for r in results
    )


class RAGPipeline:
    def __init__(self):
        self.vector_store = VectorStore()
        self.classifier = QuestionClassifier()

    def query(self, question: str) -> tuple[str, str]:
        """Return the answer and the category of the question."""
        category = self.classifier.classify(question)
        results = self.vector_store.search(question, n_results=settings.N_RESULTS)
        if not results:
            logger.warning("No document in the vector store")
            return NOTHING_FOUND, category

        logger.info("best_distance=%.3f passages=%s", results[0]["distance"], len(results))
        return generate_answer(question, format_context(results)), category
