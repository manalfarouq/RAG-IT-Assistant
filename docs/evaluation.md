# Retrieval evaluation

## Question

When a user asks something, does the search find passages from the right part of the book?

## Method

- **117 reference questions**, each written for one of the 18 chapters.
- The bookmarks of the PDF give the pages of each chapter.
- A result is right when the passage comes from the expected chapter.

```bash
python -m app.scripts.evaluate_retrieval
```

## Results (24 December 2026)

| Chunk size | Chunks | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR |
|---|---|---|---|---|---|---|
| **300** (current) | 1,288 | 57 % | **91 %** | **97 %** | 100 % | 0.74 |
| 600 | 705 | 62 % | 86 % | 92 % | 99 % | 0.75 |
| 1,000 | 429 | **65 %** | 86 % | 93 % | 100 % | **0.77** |

Hit@5 = 97 % means that for 97 % of the questions, at least one of the first 5 passages comes from the right chapter. Longer chunks put the right chapter first more often, short chunks find it more often in the first 5.

## Limits

- **Measured with `all-MiniLM-L6-v2`**, not with the default `BAAI/bge-small-en-v1.5`, which could not be downloaded where the test was run. Run the command above to measure the default model.
- The questions are close to the chapter titles, and chapter names appear at the top of the pages. Real questions are harder.
- The right chapter is not always the right passage.
- The answers written by Gemini have not been evaluated.
