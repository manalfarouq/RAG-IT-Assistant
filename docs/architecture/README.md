# Architecture

| View | Question |
|---|---|
| [Containers](#containers) | What is the system made of? |
| [Indexing and retrieval](#indexing-and-retrieval) | How does the PDF become an answer? |
| [Sequence](#sequence) | What happens during one question? |

Purple outline: models and LLM. Blue: services. Green: data. Dashed: external.

## Containers

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="container-dark.svg">
  <img src="container-light.svg" alt="The client sends a question and a token to the FastAPI service. The API embeds it with MiniLM in its own process, takes the ten closest passages from ChromaDB, asks Gemini over HTTPS and stores accounts and history in PostgreSQL.">
</picture>

Embeddings are a component of the API, not a container: they run in its process. Only the question and the passages found leave for Gemini.

## Indexing and retrieval

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pipeline-dark.svg">
  <img src="pipeline-light.svg" alt="Indexing: the PDF is split into passages, embedded with MiniLM and stored in ChromaDB. Query: the question is embedded and classified, ten passages are found, Gemini answers and the history is saved in PostgreSQL.">
</picture>

Index before starting the API.

## Sequence

```mermaid
sequenceDiagram
    actor C as Client
    participant A as API
    participant B as MiniLM (in process)
    participant V as ChromaDB
    participant G as Gemini
    participant D as PostgreSQL
    C->>A: POST /query/ (JWT, question)
    A->>D: find the account
    alt invalid token or disabled account
        A-->>C: 401
    end
    A->>B: embed the question
    B-->>A: closest category
    A->>V: 10 closest passages
    V-->>A: passages with page numbers
    alt nothing indexed
        A->>A: "I couldn't find relevant information"
    else passages found
        A->>G: question and passages
        alt Gemini answers
            G-->>A: answer
        else error or empty answer
            A->>A: answer with the passages themselves
        end
    end
    A->>D: save question, answer, category, latency
    A-->>C: answer, category, latency_ms
```

## Decisions

- [Index only the handbook](../adr/0001-index-only-the-handbook.md)
- [Classify questions by closest category](../adr/0002-classify-by-closest-category.md)
- [MiniLM embeddings instead of BGE](../adr/0003-minilm-embeddings.md)

## Editing a diagram

The sources are the `.d2` files. After a change, run `./render.sh` ([D2](https://d2lang.com) 0.7). Icons: [Lucide](https://lucide.dev) (ISC) and [Simple Icons](https://simpleicons.org) (CC0).
