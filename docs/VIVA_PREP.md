# GadgetGuide: viva prep (every member reads this)

**Monday 09:00:** open the live link once. If Streamlit says the app is asleep, click "Yes, get this app back up"
and wait about a minute, so the demo is warm at 10:00. Backup: `docs/app_screenshot.png`, `docs/app_decline.png`.

Viva is 10-15% of the end-term and is about RAG (faculty, S18). Each answer below is true for our build.
Live app: https://gadgetguide-group2.streamlit.app · Code: https://github.com/TheRealLaksh/gadget-guide-rag

## The 30-second pitch
GadgetGuide is a RAG chatbot for Amazon's electronics store (industry: Consumer Electronics). It answers
spec, price and rating questions only from 1,882 real Amazon listings (Amazon Reviews 2023, McAuley Lab,
UCSD), cites the products it used, and declines anything the data can't support. Plain Gemini got 1 of 10
listed prices right; GadgetGuide got 10 of 10.

## Data
- **Where from?** Amazon Reviews 2023 `meta_Electronics.jsonl` on Hugging Face, a public research dataset.
- **Preprocessing?** Streamed the first ~900 MB (264,097 listings), kept products with title, features,
  price and 300+ ratings (21,174), whitelisted 16 real categories (dropped promo buckets like
  `samsung_tradein` and warranty plans), kept the 130 most-rated per category = 1,882 products.
- **Why popular products?** They have complete listings and are what shoppers actually ask about.
- **Prices?** USD as listed in the dataset; the bot says "listed at" and never converts.

## Chunking
- **Strategy?** Record-aware (one product per document) + fixed size: 800 characters (~230 tokens),
  120 overlap (~15%). The product header (title, brand, category, price, rating) is repeated on every chunk.
- **Why the header?** A chunk saying "40-hour battery" is useless if you can't tell which product it is;
  the header makes every chunk attributable and citable.
- **Why overlap?** So a fact that falls on a chunk boundary still appears whole in one chunk.
- **Purpose of chunking at all?** Embeddings work best on focused passages; it fits the model's 512-token
  limit and the LLM context window, and lets retrieval return only the relevant part.
- **Result:** 5,619 chunks, about 3 per product.

## Embeddings and vector store
- **Model?** BAAI/bge-small-en-v1.5, 384 dimensions, run locally (fastembed, ONNX). Same model the class
  used in the LlamaIndex demo. Free, no API quota, strong on the MTEB retrieval benchmark for its size.
- **Vector store?** FAISS `IndexFlatIP` on L2-normalised vectors = exact cosine similarity
  (cosine = dot product / (|a| x |b|); after normalising, it is just the dot product).
- **Why not Chroma/Pinecone?** 5,619 vectors: exact search takes milliseconds, no server needed, the
  index is two files in the repo, so Streamlit Cloud loads it instantly.
- **Same model for queries?** Yes, bge query embedding. Mixing embedding models breaks the similarity.

## Retrieval
- **Top-k?** Retrieve wide, then narrow: 40 nearest chunks -> keep the best chunk per product -> top 5
  products. Without dedup, 3 chunks of one listing could fill the top 5.
- **Metadata filter?** Prices in the question ("under $50", "over $100") are parsed and used to filter.
- **Hit@5?** 94% (16/17 answerable questions had a relevant product in the top 5).

## Guardrails / declining
- **Layer 1, similarity gate:** if the best cosine score is below 0.60 we decline without calling the LLM.
  Calibrated on the test set: off-topic questions scored at most 0.578, answerable ones at least 0.668.
  Same job as the question-classifier node in Dify, but deterministic and free.
- **Layer 2, prompt:** the model must cite [n] for every fact or reply exactly `NOT_IN_DATA`, which the
  app turns into a clear decline message. This catches in-domain questions the data can't answer
  (iPhone 17 price in India, PS6 release date, Kindle repair cost).
- **Result:** 9 of 9 out-of-scope and bait questions declined.

## Generation and prompt iteration
- **LLM?** Gemini `gemini-flash-latest` (gemini-3.8-flash), falls back to flash-lite when rate-limited.
- **v1** naive "use the context": never declined (0/9), 31% cited, 65% correct decisions.
- **v2** grounded + NOT_IN_DATA: 81%, but refused 5 answerable questions.
- **v3** strict rules: 77%, over-refusal got worse ("can't see the whole catalogue" = no answer).
- **v4** final: answer the part the sources cover, decline only if nothing is relevant: 88%, 100% citations,
  100% grounded prices.
- **Temperature?** Default. Forcing 0.1 made Gemini 3 stop mid-answer (an AI error we caught).

## Testing and error analysis
- **Test set:** 26 queries: spec lookups, budget recommendations, comparisons, casual paraphrases,
  out-of-scope, in-domain-not-in-data, hallucination bait.
- **Metrics:** retrieval hit@5; decision accuracy (answer vs decline matches the label); faithfulness checked
  by rules (every [n] is a shown source, every $ figure appears in the sources). We did not run an LLM judge
  (RAGAS) - that is a next step.
- **Failures:** AA batteries and power banks (dense search ranked chargers/adapters higher; only 4 power
  banks exist), JBL Tune 510BT on-ear listed as "earbuds", and one wrong test label (no Ring doorbell in
  the data, so the decline was right: true accuracy 24/26 = 92%).
- **Fixes / next steps:** hybrid BM25 + dense (or MMR) and product-type filters; conversation memory
  (resend last turns); reviews for "is it durable?"; RAGAS faithfulness; INR prices.
- "90% of bad answers are bad retrieval" (RAG session): our two real failures are both retrieval.

## Run-to-run variation (be honest if asked)
LLM outputs vary between runs. A second full run (files `eval/*_run2.*`) gave the same conclusions:
plain Gemini again got 1/10 prices right (8 refusals, 1 wrong guess vs 6 and 3 the first time), GadgetGuide
10/10; prompt v1 again 65% decisions, 35% cited (vs 31%). The deck quotes the first run.

## Likely curveballs
- **Is this naive RAG?** Yes, naive RAG plus a guardrail and metadata filter; faculty said naive is fine.
- **Does it remember the chat?** No. Each question is independent (API calls are stateless); memory is a
  next step.
- **Why Streamlit?** Required by the guidelines; it shows answer, sources, loading, decline and error states.
- **What if the API key fails?** The app shows an error state and still lists the retrieved sources.
- **Hallucination risk left?** The LLM could misread a source; citations let the user check each claim.
- **Prompt injection?** Sources come from a fixed catalogue, not user uploads, so injected instructions can
  only come from the question; the system prompt and NOT_IN_DATA rule limit what it can do.
