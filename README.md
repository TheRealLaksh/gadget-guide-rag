# GadgetGuide: a RAG assistant for consumer electronics

Group 2 (Section A), *Origins of Artificial Intelligence and Chatbot Making*, Masters' Union UG DSAI.
Industry: **Consumer Electronics**.

**Problem.** Shoppers comparing electronics face hundreds of near-identical listings. General chatbots
answer confidently but invent specs and prices. GadgetGuide answers only from a real product catalogue,
shows the products it used, and says "I can't answer that" when the catalogue doesn't cover a question.

**Users.** Online shoppers (students, first-time buyers) choosing earbuds, chargers, cameras, e-readers,
TVs, projectors, wearables and similar devices.

## Dataset
- Source: [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023), `meta_Electronics.jsonl`
  (Hou et al., McAuley Lab, UCSD), a public research dataset of real Amazon listings.
- Preprocessing (`scripts/fetch_data.py`): stream the first ~900 MB (264k listings), keep products with a title,
  features and a price and at least 300 ratings, whitelist 16 real product categories (drops promo buckets
  and warranty plans), keep the most-rated products per category, clean whitespace and noisy spec fields.
- Result: see `data/dataset_stats.json`.

## Pipeline
| Stage | Choice | Why |
|---|---|---|
| Chunking | Product-aware, 800 chars (~180 tokens), 120 overlap, product header (title, brand, category, price, rating) repeated on every chunk | A feature chunk without its product name can't be attributed or cited |
| Embeddings | `BAAI/bge-small-en-v1.5` (384-d) via fastembed (ONNX, CPU) | Strong retrieval quality for its size, runs free on Streamlit Cloud |
| Vector store | FAISS `IndexFlatIP` on normalised vectors | Exact cosine search; a few thousand chunks need no approximate index |
| Retrieval | top-40 chunks, price filters parsed from the question ("under $50"), best chunk per product, top-5 products | Diverse products instead of 5 chunks of one listing |
| Gate | Decline if best similarity < `MIN_SCORE` | Stops off-topic questions before the LLM |
| Generation | Gemini (`gemini-flash-latest`, falls back to `gemini-flash-lite-latest` on rate limits), default temperature, grounded prompt v4 with [n] citations and a `NOT_IN_DATA` escape | Second line of defence against hallucination; temperature 0.1 made Gemini 3 stop mid-answer |

## Results (26-query test set, `eval/report_final.md`)
- Retrieval hit@5: 94% (16/17 answerable questions)
- Correct answer-or-decline decisions: 88% (23/26); 92% after correcting one wrong test label
- Out-of-scope and hallucination-bait questions declined: 100% (9/9)
- Valid citations and grounded prices in answers: 100%
- Prompt iterations v1 to v4: `docs/PROMPTS.md`

## Run
```
pip install -r requirements.txt
# put GEMINI_API_KEY = "..." in .streamlit/secrets.toml
streamlit run app.py
```
Rebuild: `python scripts/fetch_data.py && python scripts/build_index.py`.
Evaluate: `python eval/evaluate.py --tag final`.
