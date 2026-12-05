# HANDOFF: GadgetGuide (Origins of AI end-term chatbot)

## Project
GadgetGuide is a RAG chatbot for the **Consumer Electronics** industry, built for the Masters' Union UG DSAI
course *Origins of Artificial Intelligence and Chatbot Making* end-term assessment (40%, 100 marks).
Group 2, Section A: Aryan Rao, Mark Patel, Saiansh Kathuria, Laksh Pradhwani, Sachit Chopra.
Target users: online shoppers comparing electronics who want spec/price/rating answers they can verify.

## Links
- Local path: `C:\dev\gadget-guide-rag`
- Repo: GitHub `TheRealLaksh/gadget-guide-rag` (public, so Streamlit Cloud can deploy it)
- Live app: https://gadgetguide-group2.streamlit.app (Streamlit Community Cloud, account thereallaksh, redeploys on every push to main)
- Dataset: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 (meta_Electronics.jsonl)
- Assessment guidelines (vault): `03 Study/LMS/Linked Docs/Guidelines and Blueprint End Term Examination Sem 1 UGDSAI 30.md`

## Deadlines
- Submit on Coach LMS (End Term resource): deck + working chatbot link, **Sat 5 Dec 2026, 17:00**.
- On-campus presentation: **Mon 7 Dec 2026, 10:00** (report 09:30), 5 minutes, every member must explain the work.

## Stack and how to run
- Python 3.11, Streamlit, fastembed (BAAI/bge-small-en-v1.5), FAISS, Gemini REST API.
- `pip install -r requirements.txt`
- Key: `.streamlit/secrets.toml` with `GEMINI_API_KEY = "..."` (gitignored; Streamlit Cloud: app Settings > Secrets).
- Rebuild data: `python scripts/fetch_data.py` (streams ~900 MB, ~2 min) then `python scripts/build_index.py`.
- Run: `streamlit run app.py`
- Evaluate: `python eval/evaluate.py --tag final` (or `--retrieval-only`).

## Code map
- `scripts/fetch_data.py`: stream + filter + balance the Amazon Electronics metadata -> `data/products.jsonl`.
- `rag/chunking.py`: product-aware chunking (800 chars, 120 overlap, product header on every chunk).
- `scripts/build_index.py`: embed chunks, write `index/products.faiss` + `index/chunks.jsonl`.
- `rag/pipeline.py`: retrieval (FAISS top-40, price filters, best chunk per product, top-5), similarity gate, Gemini prompt, decline handling.
- `app.py`: Streamlit UI (answer, sources, decline/error/empty/loading states).
- `eval/`: test set (26 queries incl. out-of-scope and hallucination bait), evaluator, reports.
- `docs/`: prompt iterations and the presentation deck.

## Status
- Data, chunking, index, pipeline, UI and evaluator written. Deploy and deck in progress.

## Next steps
1. Laksh: put the Gemini key in `.streamlit/secrets.toml`.
2. Run eval, tune `MIN_SCORE`, record prompt iterations.
3. Push repo, deploy on Streamlit Cloud, add key in Secrets.
4. Build deck, submit deck + link on Coach LMS before 17:00.

## Open questions
- Teammates: who presents which part (5 minutes, 5 people).

## Decisions not to undo
- Real public dataset only (no invented products or numbers).
- Prices stay in USD as listed (dataset is Amazon US); the bot must not convert.
- No Claude attribution in commits.

## Session log
- 2026-12-05: project created; dataset fetched (whitelisted categories), pipeline, UI and eval written.
