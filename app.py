"""GadgetGuide: a RAG shopping assistant for consumer electronics (Streamlit UI).

The UI shows every answer with its receipts: numbered source listings, a status stamp
(grounded / declined / error), timing, and optional retrieval details. Retrieval and
generation live in rag/pipeline.py and are unchanged by the UI.
"""
import html
import json
import re
import time
from pathlib import Path

import streamlit as st

from rag.pipeline import MIN_SCORE, TOP_K, answer, get_api_key, load_embedder, load_store

ROOT = Path(__file__).parent
st.set_page_config(page_title="GadgetGuide · answers with receipts", page_icon="🧾", layout="wide")

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans+Condensed:wght@500;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--paper:#F1EFE9;--ink:#1d1d1b;--fade:#86837b;--hl:#FFE14D;--pen:#D63A2A;--stamp:#3346B8;--on:#ECEAE4;--mute:#8F8C85}
html, body, [data-testid="stAppViewContainer"], .stMarkdown, p, li {font-family:"IBM Plex Sans",system-ui,sans-serif}
.block-container{max-width:1120px;padding-top:2.2rem}
h1,h2,h3{font-family:"IBM Plex Sans Condensed",sans-serif !important;letter-spacing:-.01em}
.gg-hero h1{font-size:64px;line-height:1;margin:0 0 .35rem;font-weight:700}
.gg-hero p{color:#c9c6bf;font-size:19px;margin:0}
.gg-kick{font:600 13px "IBM Plex Mono",monospace;color:var(--mute);letter-spacing:.06em;text-transform:uppercase}
.gg-stats{display:flex;flex-wrap:wrap;gap:10px;margin:1rem 0 .4rem}
.gg-stats span{font:500 13px "IBM Plex Mono",monospace;color:var(--on);border:1px solid #3a3b3e;border-radius:6px;padding:5px 10px}
.gg-stats b{color:var(--hl);font-weight:600}
.gg-stamp{display:inline-block;font:600 13px "IBM Plex Mono",monospace;letter-spacing:.08em;text-transform:uppercase;border:2px solid currentColor;border-radius:5px;padding:4px 9px 3px;transform:rotate(-2deg);margin:0 10px 8px 0}
.gg-ok{color:#7ee0a8}.gg-no{color:#ff8a76}.gg-err{color:#ffb454}
.gg-meta{font:400 12.5px "IBM Plex Mono",monospace;color:var(--mute)}
.gg-ans{font-size:17px;line-height:1.6}
.gg-cite{font:600 .8em "IBM Plex Mono",monospace;color:#1d1d1b;background:var(--hl);border-radius:3px;padding:0 4px;margin:0 1px}
.gg-src-h{font:600 12.5px "IBM Plex Mono",monospace;color:var(--mute);letter-spacing:.06em;text-transform:uppercase;margin:1.1rem 0 .5rem}
.gg-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px 12px;padding-bottom:12px}
.gg-card{position:relative;background:var(--paper);color:var(--ink);padding:14px 15px 16px;font:400 13.5px/1.45 "IBM Plex Mono",monospace;box-shadow:0 14px 24px -12px rgba(0,0,0,.7)}
.gg-card:after{content:"";position:absolute;left:0;right:0;bottom:-8px;height:8px;background:linear-gradient(135deg,var(--paper) 50%,transparent 50%) 0 0/8px 8px,linear-gradient(225deg,var(--paper) 50%,transparent 50%) 0 0/8px 8px;background-repeat:repeat-x}
.gg-card.unused{opacity:.62}
.gg-card .n{font-weight:600;color:var(--stamp)}
.gg-card .t{font-family:"IBM Plex Sans",sans-serif;font-weight:500;font-size:14px;margin:4px 0 8px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.gg-card .r{display:flex;justify-content:space-between;gap:8px;border-top:1px dashed rgba(0,0,0,.25);padding-top:5px;margin-top:5px}
.gg-card .r b{font-weight:600}
.gg-card .f{color:var(--fade)}
.gg-card a{color:var(--stamp);text-decoration:none;font-weight:600}
.gg-sim{height:5px;background:rgba(0,0,0,.08);margin-top:7px}.gg-sim i{display:block;height:100%;background:#1d1d1b}
div.stButton > button{height:auto;min-height:3.2rem;border-radius:8px;border:1px solid #3a3b3e;background:rgba(255,255,255,.03);text-align:left}
div.stButton > button:hover{border-color:var(--hl);color:var(--hl)}
div.stButton > button p{white-space:normal !important;text-align:left;font-size:15px}
[data-testid="stChatMessage"]{background:transparent}
[data-testid="stSidebar"] .gg-kick{margin-top:.8rem}
</style>
""", unsafe_allow_html=True)

EXAMPLES = [
    "Which wireless earbuds under $50 have the best rating?",
    "Compare Kindle e-readers in the catalogue",
    "I need a dash cam with night vision. What are my options?",
    "Suggest a Bluetooth speaker under $40 for outdoor use",
    "What is the price of the iPhone 17 Pro in India?",
    "What's the weather in Delhi today?",
]


@st.cache_resource(show_spinner="Loading the vector index and embedding model...")
def warm_up():
    load_store()
    load_embedder()
    stats = json.loads((ROOT / "index" / "index_stats.json").read_text())
    data_stats = json.loads((ROOT / "data" / "dataset_stats.json").read_text())
    return stats, data_stats


@st.cache_resource
def answer_cache():
    """Answers already given (same question + top-k) come back instantly and don't spend
    Gemini quota. Errors are never cached."""
    return {}


try:
    idx_stats, data_stats = warm_up()
except Exception as e:  # missing index files etc.
    st.error(f"The vector index could not be loaded: {e}. Run `python scripts/build_index.py`.")
    st.stop()

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### About GadgetGuide")
    st.write("Ask about consumer electronics: product types, features, specs, prices and ratings. "
             "Every answer comes only from retrieved catalogue listings and cites them like [1]. "
             "If the catalogue can't support an answer, it declines instead of guessing.")
    st.markdown("<div class='gg-kick'>Dataset</div>", unsafe_allow_html=True)
    st.caption(f"{idx_stats['products']:,} popular products across "
               f"{len(data_stats['by_category'])} categories, from the public "
               "Amazon Reviews 2023 'Electronics' metadata (McAuley Lab, UC San Diego). "
               "Prices are USD as listed in the dataset.")
    st.markdown("<div class='gg-kick'>Pipeline</div>", unsafe_allow_html=True)
    st.caption(f"Chunk: {idx_stats['chunk_chars']} chars, {idx_stats['chunk_overlap']} overlap, "
               f"product header on each chunk ({idx_stats['chunks']:,} chunks)  \n"
               f"Embed: {idx_stats['embedding_model']} ({idx_stats['dimensions']}-d)  \n"
               f"Store: FAISS, exact cosine  \n"
               f"Gate: decline below similarity {MIN_SCORE}  \n"
               "Generate: Google Gemini, cites [n] or declines")
    top_k = st.slider("Sources per answer (top-k)", 3, 8, TOP_K)
    show_debug = st.toggle("Show retrieval details", value=False)
    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []
        st.rerun()
    if not get_api_key():
        st.warning("GEMINI_API_KEY is not set: answers will fail, retrieval still works.")

# ---------- header ----------
st.markdown(f"""
<div class="gg-hero">
  <div class="gg-kick">Group 2 · Consumer electronics · RAG chatbot</div>
  <h1>GadgetGuide</h1>
  <p>Answers about electronics from real Amazon listings, with the receipts. If the data can't answer, it says so.</p>
  <div class="gg-stats"><span><b>{idx_stats['products']:,}</b> products</span><span><b>{len(data_stats['by_category'])}</b> categories</span>
  <span><b>{idx_stats['chunks']:,}</b> chunks</span><span>every fact cited <b>[n]</b></span><span>declines below <b>{MIN_SCORE}</b> similarity</span></div>
</div>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []


def esc(x):
    return html.escape(str(x if x is not None else ""))


def format_answer(text):
    """Escape the model's text, keep its markdown, and mark citations [n]."""
    t = esc(text).replace("$", "\\$")  # stop Streamlit reading prices as LaTeX
    return re.sub(r"\[(\d+)\]", r"<span class='gg-cite'>[\1]</span>", t)


def render_sources(res):
    hits = res["sources"]
    if not hits:
        st.caption("No catalogue listings matched.")
        return
    cited = set(res.get("debug", {}).get("cited") or [])
    answered = res["status"] == "answered"
    label = "Sources: the listings this answer used" if answered else "Closest listings found (not used)"
    cards = []
    for n, h in enumerate(hits, 1):
        p = h["product"]
        used = answered and (not cited or n in cited)
        sim = max(0.0, min(1.0, h["score"]))
        rating = p.get("average_rating")
        cards.append(
            f"<div class='gg-card{'' if used else ' unused'}'>"
            f"<div class='r' style='border:0;padding:0;margin:0'><span class='n'>[{n}]</span>"
            f"<span class='f'>{esc(p.get('asin'))}</span></div>"
            f"<div class='t'>{esc(p.get('title'))}</div>"
            f"<div class='f'>{esc(p.get('brand') or 'Unknown brand')} · {esc(p.get('category'))}</div>"
            f"<div class='r'><span>LISTED AT</span><b>${p['price_usd']:.2f}</b></div>"
            f"<div class='r'><span>RATING</span><span>{esc(rating)}/5 · {p.get('rating_count', 0):,}</span></div>"
            f"<div class='r'><span class='f'>similarity {h['score']:.2f}</span><a href='{esc(p.get('url'))}' target='_blank'>Amazon ↗</a></div>"
            f"<div class='gg-sim'><i style='width:{sim * 100:.0f}%'></i></div></div>")
    st.markdown(f"<div class='gg-src-h'>{label}</div><div class='gg-grid'>{''.join(cards)}</div>",
                unsafe_allow_html=True)
    with st.expander("Show the retrieved text the model read"):
        for n, h in enumerate(hits, 1):
            st.markdown(f"**[{n}]** {h['product']['title'][:120]}")
            st.text(h["chunk"]["text"][:1500])


def render_result(res, seconds=None, cached=False):
    status = res["status"]
    dbg = res.get("debug", {}) or {}
    bits = []
    if dbg.get("top_score") is not None:
        bits.append(f"top similarity {dbg['top_score']:.2f}")
    if dbg.get("filters"):
        bits.append("filter " + ", ".join(f"{k.replace('_', ' ')} ${v:g}" for k, v in dbg["filters"].items()))
    if seconds is not None:
        bits.append("cached" if cached else f"{seconds:.1f} s")
    meta = f"<span class='gg-meta'>{esc(' · '.join(bits))}</span>"
    if status == "answered":
        n = len(dbg.get("cited") or [])
        st.markdown(f"<span class='gg-stamp gg-ok'>Grounded · {n} cited</span>{meta}", unsafe_allow_html=True)
        st.markdown(f"<div class='gg-ans'>\n\n{format_answer(res['answer'])}\n\n</div>", unsafe_allow_html=True)
    elif status == "declined":
        st.markdown(f"<span class='gg-stamp gg-no'>Not in our data</span>{meta}", unsafe_allow_html=True)
        st.info(res["answer"])
        if dbg.get("decline_reason"):
            st.caption(f"Why: {dbg['decline_reason']}")
    else:
        st.markdown(f"<span class='gg-stamp gg-err'>Error</span>{meta}", unsafe_allow_html=True)
        st.error(res["answer"])
    render_sources(res)
    if show_debug and dbg:
        st.json(dbg, expanded=False)


# ---------- empty state ----------
if not st.session_state.history:
    st.markdown("<div class='gg-src-h'>Try a question · the last two should be declined</div>",
                unsafe_allow_html=True)
    cols = st.columns(3)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 3].button(ex, use_container_width=True, key=f"ex{i}"):
            st.session_state.pending = ex
            st.rerun()

for turn in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(turn["q"])
    with st.chat_message("assistant"):
        render_result(turn["res"], turn.get("s"), turn.get("cached", False))

question = st.chat_input("Ask about earbuds, cameras, chargers, TVs, e-readers...")
question = question or st.session_state.pop("pending", None)

if question is not None:
    if not question.strip():
        st.warning("Please type a question first.")
    else:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            key = (question.strip().lower(), top_k)
            cache = answer_cache()
            t0 = time.time()
            cached = key in cache
            if cached:
                res = cache[key]
            else:
                with st.spinner(f"Searching {idx_stats['chunks']:,} chunks and writing a cited answer..."):
                    try:
                        res = answer(question, top_k=top_k)
                    except Exception as e:
                        res = {"status": "error", "answer": f"Something went wrong: {e}",
                               "sources": [], "debug": {}}
                if res["status"] in ("answered", "declined"):
                    cache[key] = res
            secs = time.time() - t0
            render_result(res, secs, cached)
        st.session_state.history.append({"q": question, "res": res, "s": secs, "cached": cached})
