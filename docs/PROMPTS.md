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

## v4: final
v3, plus: treat the sources as the available products, recommend the 2-4 that fit and ignore
off-type or over-budget ones, answer the part the sources cover and say what's missing, and use
NOT_IN_DATA only when no source is relevant (or for future prices, release dates, repair costs).

## Results (same 26 queries; v2-v4 with the 0.60 similarity gate)
| Version | Correct decisions | Bad questions declined | Valid citations | What we learned |
|---|---|---|---|---|
| v1 naive, no gate | 65% (17/26) | 0/9 | 31% | Never declines: replies "the sources don't mention the weather in Delhi" instead |
| v2 grounded | 81% (21/26) | 9/9 | 92% | Declines work; 5 answerable questions refused, 1 answer uncited |
| v3 strict rules | 77% (20/26) | 9/9 | 100% | Over-refusal got worse (6/17): "can't see the whole catalogue" read as "no answer" |
| v4 final | 88% (23/26) | 9/9 | 100% | Partial answers fix over-refusal; prices 100% grounded |

v4 run with a corrected label (no Ring doorbell exists in the data, so its decline was right): 24/26 = 92%.
Detailed per-query results: `eval/report_v1.md`, `report_v2.md`, `report_v3.md`, `report_final.md`.
