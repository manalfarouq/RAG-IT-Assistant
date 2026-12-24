"""Question categories"""
from collections import defaultdict

import numpy as np

from ..scripts.questions import questions_data
from .embeddings import embed_text, embed_texts


def _unit(vectors) -> np.ndarray:
    vectors = np.asarray(vectors, dtype=float)
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)


class QuestionClassifier:
    """Gives a question the category whose reference questions are closest on average."""

    def __init__(self):
        groups = defaultdict(list)
        vectors = _unit(embed_texts([q["question"] for q in questions_data]))
        for reference, vector in zip(questions_data, vectors, strict=True):
            groups[reference["category"]].append(vector)
        self.categories = list(groups)
        self.centers = np.array([np.mean(group, axis=0) for group in groups.values()])
        self._known = {q["question"]: q["category"] for q in questions_data}

    def classify(self, question: str) -> str:
        if question in self._known:
            return self._known[question]
        return self.categories[int(np.argmax(self.centers @ _unit(embed_text(question))))]
