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

Two embedding models, with passages of 300 characters:

| Model | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR |
|---|---|---|---|---|---|
| **`all-MiniLM-L6-v2`** (default) | **57 %** | **91 %** | **97 %** | **100 %** | **0.74** |
| `bge-small-en-v1.5` | 37.6 % | 88 % | 92.3 % | 96.6 % | 0.63 |

Three passage sizes, with MiniLM:

| Chunk size | Chunks | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR |
|---|---|---|---|---|---|---|
| **300** (current) | 1,288 | 57 % | **91 %** | **97 %** | 100 % | 0.74 |
| 600 | 705 | 62 % | 86 % | 92 % | 99 % | 0.75 |
| 1,000 | 429 | **65 %** | 86 % | 93 % | 100 % | **0.77** |

Hit@5 = 97 % means that for 97 % of the questions, at least one of the first 5 passages comes from the right chapter. Longer chunks put the right chapter first more often, short chunks find it more often in the first 5.

## Limits

- BGE was used without the instruction its authors recommend before a short question. It could do better with it: not tried.
- The questions are close to the chapter titles, and chapter names appear at the top of the pages. Real questions are harder.
- The right chapter is not always the right passage.
- The right passage does not guarantee a right answer: see below.

## Answers

`python -m app.scripts.evaluate_answers 36` asks Gemini 36 reference questions, then 5 questions that the handbook does not cover. It needs a real `GEMINI_API_KEY` and takes about 5 minutes. It counts:

- answers that cite a page (`cites_a_page`);
- answers whose cited pages were all in the passages sent (`only_real_pages`): a page from nowhere is an invention;
- answers that cite the right chapter (`right_chapter`);
- questions outside the handbook that are refused (`out_of_scope_refused`).

These checks do not read the sentences. Whether an answer is right still needs a person.

Measured on 24 December 2026 with Gemini 2.5 Flash and BGE embeddings, 10 passages per question:

| Check | Result |
|---|---|
| Answered | 34 of 36 |
| Cite a page | 33 |
| Cite only pages they were given | 33 |
| Cite the right chapter | 33 |
| Questions outside the handbook refused | 4 of 5 |

Gemini returned 3 server errors out of 41 requests: they probably explain the 2 questions without an answer and the one that is not counted as refused. The API now tries a failed request three times.

## Response time

Median 17 ms and p95 28 ms to embed, classify and search 1,288 passages, over the 117 questions, on CPU only (4 cores, 2.1 GHz). Measured with an untrained model the size of `bge-small-en-v1.5`: MiniLM has fewer layers and has not been timed. The wait for Gemini was not measured, and no load test has been run. Each answer returns its own `latency_ms`.
