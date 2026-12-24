# 2. Classify questions by closest category

- Status: accepted
- Date: 24 December 2026

## Context

Questions were grouped into 5 K-Means clusters, and each cluster was named after its most frequent category. With 18 categories, 13 of them could never be returned.

## Alternatives

Each reference question was classified in turn, using the other 116:

| Method | Correct category |
|---|---|
| 5 K-Means clusters | 15 % |
| Closest reference question | 52 % |
| **Closest category on average** | **57 %** |

Measured with the `all-MiniLM-L6-v2` embeddings.

## Decision

Average the embeddings of the reference questions of each category, and return the closest category.

## Consequences

- All 18 categories can be returned, and scikit-learn is no longer needed.
- 57 % is still modest: a category has only 4 to 11 examples. The label is an indication, and it does not affect the answer.
