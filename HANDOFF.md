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

## Status (5 Dec 2026, ~15:30)
- Live and working: https://gadgetguide-group2.streamlit.app (answer + decline both checked in the browser).
- Final eval (prompt v4 + gate 0.60): hit@5 94%, decisions 88% (92% after label fix), bad questions declined 9/9,
  citations 100%, prices grounded 100%. No-RAG baseline: plain Gemini 1/10 exact prices vs GadgetGuide 10/10.
- Deck: `docs/GadgetGuide_Group2_Deck.pptx` (+ `.pdf`), 10 slides with speaker notes, built by `deck/build_deck.js`
  from the JSON results (`node deck/build_deck.js` with NODE_PATH=deck/node_modules; render check `deck/render.ps1`).

## Next steps
1. DONE: submitted on Coach LMS (End Term resource) Sat 5 Dec 19:19 IST from Laksh's account (he logged in and
   asked Claude to submit): description with all links, public deck link, PPTX attached. Resubmission allowed until 23:59 5 Dec.
2. Everyone reads `docs/VIVA_PREP.md` (viva = 10-15%, RAG questions, per faculty S18).
3. Mon 7 Dec ~09:00: open https://gadgetguide-group2.streamlit.app once; if Streamlit shows "This app has gone to
   sleep", click "Yes, get this app back up" and wait ~1 minute. Keep the screenshots as the offline backup.
2. Share the deck with the group; agree who presents which slide (suggested split is in the speaker notes).
3. Before Monday: rehearse 5 minutes; keep `docs/app_screenshot.png` / `app_decline.png` as the offline backup.
4. Optional improvements (error analysis): hybrid BM25 + dense retrieval, product-type filter.

## Open questions
- Presenter split is only a suggestion (Aryan, Mark, Saiansh, Laksh, Sachit in slide order); confirm with the group.
- Gemini free tier is ~10 requests/minute per model; the app falls back to flash-lite on 429s. Avoid hammering it live.

## Decisions not to undo
- Real public dataset only (no invented products or numbers).
- Prices stay in USD as listed (dataset is Amazon US); the bot must not convert.
- No Claude attribution in commits.
- Index built with fastembed (same library embeds queries in the app). Do not mix in sentence-transformers vectors.
- Gemini: no forced temperature (0.1 made gemini-3.8-flash stop mid-answer).
- Keep the 0.60 gate: off-topic max 0.578, answerable min 0.668 on the test set.

## Session log
- 2026-12-07 04:20: UI restyle of app.py to the presentation's analog-theatre look (STIX Two Text serif, charcoal stage with blue horizon, ivory source cards, spectrum ribbon, text-link examples). UI only; rag/pipeline.py untouched. Web deck in presentation/ (Vercel project gadgetguide-group2-deck, root dir presentation).
- 2026-12-07 02:40: UI-only restyle of app.py (receipt-style source cards, status stamps, timing, [n] highlighting, dark theme in .streamlit/config.toml) and an in-memory answer cache for repeated questions (errors never cached). rag/pipeline.py untouched, so eval numbers still hold. Presentation web deck lives in a separate repo deployed on Vercel.
- 2026-12-05 22:09: resubmitted on Coach LMS with the final deck (script in speaker notes, 489,659 bytes); text + link unchanged. LMS confirmed.
- 2026-12-05 19:23: presentation script (docs/PRESENTATION_SCRIPT.md + PDF), 2 slides per member, also in deck notes
  (`python deck/script_to_notes.py` then rebuild; `python deck/script_to_pdf.py` for the PDF). LMS copy has the older notes; slides identical.
- 2026-12-05 19:20: live app re-verified (answer + decline), submitted on Coach LMS (confirmed "Submission Received").
- 2026-12-05 19:15: LMS sync (no new changes), faculty expectations mined from S8-S18 transcripts: deck now names
  Amazon as company and uses course terms; viva prep sheet added; files copied to OneDrive Study folder.
- 2026-12-05 15:30: prompt v4, eval v1-v4 + no-RAG baseline, screenshots, deck built and QA'd, README/PROMPTS updated.
- 2026-12-05 15:00: index built (5,619 chunks), gate calibrated, deployed on Streamlit Cloud.
- 2026-12-05 14:10: project created; dataset fetched (whitelisted categories), pipeline, UI and eval written.

### 2026-12-07 07:55 IST: opening-screen redesign (Claude, for Aryan)
- app.py: one centred 720 px column. The opening screen is the brand label "GadgetGuide", the heading "What gadget are you looking for?", one line ("Compare prices, specs, and ratings from 1,882 catalogued products."), the chat input directly under it, then 3 compact example buttons (Earbuds under $50 / Compare Kindles / Night-vision dash cams). After the first question the input moves to the bottom.
- Inter throughout, 32 px semibold heading, 16 px body. Charcoal #202120 with warm white #fcf9f3. The rainbow divider and purple gradient are gone. One muted gold accent (#c5ad71) for the send button, keyboard focus and citation chips.
- Citations: each [n] is a gold chip beside the claim it supports, and hovering shows the listing title and price. Sources are a compact numbered list; uncited ones are dimmed.
- Sidebar collapsed into "How it works": dataset, pipeline, test results, the top-k slider, the retrieval-details toggle, refusal demos (iPhone 17 Pro India price, Delhi weather) and Clear chat.
- rag/pipeline.py is unchanged. .streamlit/config.toml font is now sans-serif.
- 07:50: added a glowing gold robot buddy above the heading. It floats, blinks and says "Hi! Ask me anything about gadgets 👋", and a mini version sits beside the brand during chat (pure SVG/CSS, respects reduced motion).
- 08:05: restyled the whole UI on a light "paper" system: white canvas, Inter, a tight 46 px headline with a lavender word token on "gadget", compact blue actions (#0075de), a line-drawn waving buddy with a soft halo and a speech bubble, mint/peach status tags, citation pills, sources as white sheets on a #f9f9f8 panel, and a warm-gray "How it works" sidebar. config.toml is now base light. The pipeline is unchanged.
- 08:10: answer display and loading states. A skeleton loader with 3 pipeline steps (search, pick, write) replaces the spinner. Citation pills are links to the Amazon listing. A strip of cited-product cards (brand, name, price, rating, "View on Amazon") sits under each answer, and source titles are links. Errors get a friendly card (rate limit → "wait 10 s and ask again") with the raw details underneath.
