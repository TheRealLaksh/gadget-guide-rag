# Prompt iterations

All three versions run on the same retrieval (top-5 products) and the same 26-query test set
(`eval/test_set.json`). Results are in `eval/report_v1.md`, `eval/report_v2.md`, `eval/report_final.md`.

## v1: naive
```
You are a helpful assistant. Use the context below to answer the user's question.
```
Run with the retrieval gate off (`--min-score 0`) to see what the LLM does on its own.

## v2: grounded
```
You are GadgetGuide, a shopping assistant for consumer electronics.
Answer using only the SOURCES. Cite sources like [1]. If the answer is not in the sources,
reply with exactly NOT_IN_DATA.
```

## v3: final (in `rag/pipeline.py`, `SYSTEM_PROMPT`)
Adds explicit rules: no outside knowledge or guessed specs/prices/dates; cite every fact;
prices in USD as "listed at" with no conversion; 2-4 options for recommendations; decline
unrelated questions, products not in the sources and facts the sources don't state; under 150 words.
Used together with the similarity gate (`MIN_SCORE`).

## Results
(filled in from the evaluation runs below)
