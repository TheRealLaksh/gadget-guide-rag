"""Retrieval + generation for GadgetGuide.

Query flow:
  1. Embed the question with BAAI/bge-small-en-v1.5 (same model as the index).
  2. Search the FAISS index (exact cosine similarity) for the top CANDIDATES chunks.
  3. Apply simple filters parsed from the question (e.g. "under $50").
  4. Keep the best chunk per product, then the top TOP_K products.
  5. Gate: if the best similarity is below MIN_SCORE, decline without calling the LLM.
  6. Otherwise ask Gemini to answer ONLY from those numbered sources, citing [n].
     If the model says the sources do not cover the question, we decline.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
INDEX_DIR = ROOT / "index"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"

CANDIDATES = 40     # chunks pulled from FAISS before filtering
TOP_K = 5           # products passed to the LLM as sources
MIN_SCORE = 0.60    # retrieval gate: off-topic queries scored <= 0.578, answerable >= 0.668 (eval/report_retrieval.md)

DECLINE_TOKEN = "NOT_IN_DATA"
DECLINE_MESSAGE = ("I can't answer that from GadgetGuide's product catalogue. "
                   "I only know the 1,882 Amazon electronics products in my dataset "
                   "(their specs, features, prices and ratings). Try asking about a product "
                   "type, brand, feature or budget.")

GEMINI_MODELS = ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]

# Prompt iterations (documented in docs/PROMPTS.md; evaluated with eval/evaluate.py --prompt vN)
PROMPT_V1 = "You are a helpful assistant. Use the context below to answer the user's question."

PROMPT_V2 = f"""You are GadgetGuide, a shopping assistant for consumer electronics.
Answer using only the SOURCES. Cite sources like [1]. If the answer is not in the sources,
reply with exactly {DECLINE_TOKEN}."""

SYSTEM_PROMPT = f"""You are GadgetGuide, a shopping assistant for consumer electronics.
You answer ONLY from the numbered SOURCES below, which come from an Amazon product catalogue
(Amazon Reviews 2023 dataset). Rules:
1. Use only facts written in the sources. Never use outside knowledge, never guess specs,
   prices, release dates or availability.
2. Cite every product fact with its source number like [1] or [2][3].
3. Prices are in US dollars as listed in the dataset; say "listed at" and do not convert currency.
4. When recommending, give 2-4 options with one line each on why (price, rating, key feature).
5. If the sources do not contain the information needed to answer, reply with exactly
   {DECLINE_TOKEN} and nothing else. Do this for questions unrelated to consumer electronics
   products, for products not in the sources, and for opinions or facts the sources do not state.
6. Be concise: under 150 words, plain sentences or short bullets."""


# ---------- loading ----------

@lru_cache(maxsize=1)
def load_store():
    index = faiss.read_index(str(INDEX_DIR / "products.faiss"))
    chunks = [json.loads(l) for l in (INDEX_DIR / "chunks.jsonl").open(encoding="utf-8")]
    products = {}
    for l in (ROOT / "data" / "products.jsonl").open(encoding="utf-8"):
        p = json.loads(l)
        products[p["asin"]] = p
    return index, chunks, products


@lru_cache(maxsize=1)
def load_embedder():
    from fastembed import TextEmbedding
    return TextEmbedding(EMBED_MODEL)


def embed_query(q):
    v = np.array(list(load_embedder().query_embed([q]))[0], dtype="float32")
    return v / np.linalg.norm(v)


# ---------- filters ----------

PRICE_MAX = re.compile(r"(?:under|below|less than|cheaper than|within|max(?:imum)?|upto|up to)\s*\$?\s*(\d+(?:\.\d+)?)", re.I)
PRICE_MIN = re.compile(r"(?:over|above|more than|at least)\s*\$?\s*(\d+(?:\.\d+)?)", re.I)


def parse_filters(q):
    f = {}
    if m := PRICE_MAX.search(q):
        f["max_price"] = float(m.group(1))
    if m := PRICE_MIN.search(q):
        f["min_price"] = float(m.group(1))
    return f


# ---------- retrieval ----------

def retrieve(question, top_k=TOP_K):
    index, chunks, products = load_store()
    qv = embed_query(question)
    scores, ids = index.search(qv.reshape(1, -1), CANDIDATES)
    filters = parse_filters(question)
    best = {}
    for s, i in zip(scores[0], ids[0]):
        if i < 0:
            continue
        c = chunks[i]
        p = products[c["asin"]]
        if "max_price" in filters and p["price_usd"] > filters["max_price"]:
            continue
        if "min_price" in filters and p["price_usd"] < filters["min_price"]:
            continue
        if c["asin"] not in best or s > best[c["asin"]]["score"]:
            best[c["asin"]] = {"score": float(s), "chunk": c, "product": p}
    hits = sorted(best.values(), key=lambda h: h["score"], reverse=True)[:top_k]
    top_raw = float(scores[0][0]) if len(scores[0]) else 0.0
    return hits, filters, top_raw


# ---------- generation ----------

def build_prompt(question, hits):
    blocks = []
    for n, h in enumerate(hits, 1):
        blocks.append(f"[{n}] {h['chunk']['text']}")
    return f"SOURCES:\n\n" + "\n\n".join(blocks) + f"\n\nQUESTION: {question}\n\nANSWER:"


PROMPTS = {"v1": PROMPT_V1, "v2": PROMPT_V2, "v3": SYSTEM_PROMPT}


def call_gemini(prompt, api_key, model=None, temperature=0.1, system=None):
    models = [model] if model else [os.environ.get("GEMINI_MODEL")] + GEMINI_MODELS
    models = [m for m in models if m]
    system = system or PROMPTS[os.environ.get("PROMPT_VERSION", "v3")]
    last_err = None
    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": 1024},
        }
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json",
                                              "x-goog-api-key": api_key})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.loads(r.read())
                parts = data["candidates"][0]["content"].get("parts", [])
                return "".join(p.get("text", "") for p in parts).strip(), m
            except urllib.error.HTTPError as e:
                last_err = f"{m}: HTTP {e.code} {e.read()[:200]!r}"
                if e.code == 429 or e.code >= 500:
                    time.sleep(5 * (attempt + 1))  # free tier: ~10 requests/minute
                    continue
                break  # 404 (model gone) / 400: try next model
            except Exception as e:  # network
                last_err = f"{m}: {e}"
                time.sleep(1)
    raise RuntimeError(f"Gemini call failed ({last_err})")


def get_api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        key = st.secrets.get("GEMINI_API_KEY")
        if key:
            return key
    except Exception:
        pass
    try:  # scripts run outside Streamlit
        import tomllib
        with (ROOT / ".streamlit" / "secrets.toml").open("rb") as f:
            return tomllib.load(f).get("GEMINI_API_KEY")
    except Exception:
        return None


def answer(question, api_key=None, top_k=TOP_K, min_score=None):
    min_score = MIN_SCORE if min_score is None else min_score
    """Returns dict: status (answered | declined | error), answer, sources, debug."""
    question = (question or "").strip()
    if not question:
        return {"status": "empty", "answer": "", "sources": [], "debug": {}}
    t0 = time.time()
    hits, filters, top_raw = retrieve(question, top_k)
    debug = {"filters": filters, "top_score": round(top_raw, 3),
             "retrieval_ms": round((time.time() - t0) * 1000)}
    if not hits or hits[0]["score"] < min_score:
        reason = "no products match the filters" if not hits else \
            f"best match similarity {hits[0]['score']:.2f} is below the {min_score} threshold"
        return {"status": "declined", "answer": DECLINE_MESSAGE, "sources": hits,
                "debug": {**debug, "decline_reason": f"retrieval gate: {reason}"}}
    api_key = api_key or get_api_key()
    if not api_key:
        return {"status": "error", "answer": "The answer model is not configured (missing GEMINI_API_KEY). "
                "The retrieved sources are shown below.", "sources": hits, "debug": debug}
    try:
        text, model = call_gemini(build_prompt(question, hits), api_key)
    except Exception as e:
        return {"status": "error", "answer": f"The answer model could not be reached: {e}. "
                "The retrieved sources are shown below.", "sources": hits, "debug": debug}
    debug.update({"model": model, "total_ms": round((time.time() - t0) * 1000)})
    if DECLINE_TOKEN in text or not text:
        return {"status": "declined", "answer": DECLINE_MESSAGE, "sources": hits,
                "debug": {**debug, "decline_reason": "LLM: sources do not cover the question"}}
    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text) if 0 < int(n) <= len(hits)})
    debug["cited"] = cited
    return {"status": "answered", "answer": text, "sources": hits, "debug": debug}
