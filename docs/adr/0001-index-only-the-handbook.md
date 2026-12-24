# 1. Index only the handbook

- Status: accepted
- Date: 24 December 2026

## Context

The vector store held the 1,288 passages of the handbook and the 117 reference questions. A reference question looks a lot like a user's question, so it ranks high, but it holds no answer.

Searching with each reference question while leaving it out, **5 of the 30 passages** sent to the LLM were other questions, and 1 of the first 5.

The search also returned 30 passages. The right chapter was always found within the first 10.

## Alternatives

- Keep the reference questions and filter them out of the results: same outcome, with one more rule to maintain.
- Keep the distance threshold: its value has to be found again for each embedding model.

## Decision

- Index only the handbook. The reference questions are still used to classify questions and to measure retrieval.
- Send 10 passages to the LLM (`N_RESULTS`), and drop the distance threshold. It kept 21 of 30 passages on average and depended on the embedding model.

## Consequences

- Every passage sent to the LLM comes from the book, with its page number.
- The context is three times shorter, so answers cost less.
- The store must be indexed again after this change. The script removes the old entries.
