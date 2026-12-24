# 3. MiniLM embeddings instead of BGE

- Status: accepted
- Date: 24 December 2026

## Context

`BAAI/bge-small-en-v1.5` was the default because it is optimised for English search. It had never been measured on this handbook.

## Alternatives

Same 117 questions, same 1,288 passages:

| Model | Right chapter first | In the first 5 | MRR |
|---|---|---|---|
| `bge-small-en-v1.5` | 37.6 % | 92.3 % | 0.63 |
| **`all-MiniLM-L6-v2`** | **57 %** | **97 %** | **0.74** |

BGE with the instruction its authors recommend for short questions was not tried.

## Decision

- `all-MiniLM-L6-v2` becomes the default. BGE stays available with `EMBEDDING_MODEL`.
- Each model has its own ChromaDB collection. Both models produce 384 numbers, so mixing them would raise no error and return wrong passages.

## Consequences

- The handbook must be indexed again after updating.
- The checks on Gemini's answers were made with BGE. They have to be run again.
