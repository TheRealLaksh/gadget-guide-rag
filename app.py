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
st.set_page_config(page_title="GadgetGuide · answers with receipts", page_icon="📺", layout="wide")

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=STIX+Two+Text:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>
:root{--stage:#202120;--ivory:#ece8d2;--ink:#34362f;--blue:#251a83;--teal:#7daba5;--mauve:#b77e9b;--rust:#bd8063;--gold:#c5ad71;--text:#fcf9f3;--dim:#a9a596}
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], .stMarkdown, p, li, label, input, textarea, button {font-family:"STIX Two Text",Georgia,serif !important}
[data-testid="stAppViewContainer"]{background:linear-gradient(to bottom,#202120 0%,#202120 62%,#251a83 140%) fixed}
[data-testid="stAppViewContainer"]::after{content:"";position:fixed;inset:0;pointer-events:none;opacity:.12;mix-blend-mode:overlay;background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
.block-container{max-width:1080px;padding-top:2.4rem}
h1,h2,h3{font-family:"STIX Two Text",Georgia,serif !important;font-weight:400 !important;letter-spacing:0}
.gg-kick{font-style:italic;color:var(--dim);font-size:16px}
.gg-hero h1{font-size:46px;line-height:1.12;margin:.2rem 0 .4rem;font-weight:400}
.gg-hero p{color:#d9d5c8;font-size:19px;margin:0}
.gg-rib{display:block;width:100%;height:64px;margin:18px 0 6px}
.gg-stats{font-size:15.5px;color:var(--dim);font-style:italic}
.gg-stats b{color:var(--gold);font-style:normal;font-weight:400}
.gg-stamp{font-style:italic;font-size:16px;margin-right:12px}
.gg-stamp:before{content:"";display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px;vertical-align:1px;background:currentColor}
.gg-ok{color:var(--teal)}.gg-no{color:#e09a86}.gg-err{color:var(--gold)}
.gg-meta{font-size:14.5px;color:var(--dim);font-style:italic}
.gg-ans{font-size:18px;line-height:1.6}
.gg-cite{color:var(--gold);font-size:.9em}
.gg-src-h{font-style:italic;color:var(--dim);font-size:16px;margin:1.2rem 0 .55rem}
.gg-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(245px,1fr));gap:0;border-top:1px solid rgba(236,232,210,.25)}
.gg-card{background:var(--ivory);color:var(--ink);padding:14px 16px 15px;font-size:15px;line-height:1.42;border-right:1px solid rgba(52,54,47,.2);border-bottom:1px solid rgba(52,54,47,.2)}
.gg-card.unused{background:#bdb9a4;opacity:.75}
.gg-card .n{color:var(--blue)}
.gg-card .t{font-size:16px;margin:4px 0 8px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.gg-card .r{display:flex;justify-content:space-between;gap:8px;border-top:1px solid rgba(52,54,47,.2);padding-top:5px;margin-top:5px}
.gg-card .f{color:#6f6c5f;font-style:italic}
.gg-card a{color:var(--blue)}
.gg-sim{height:3px;background:rgba(52,54,47,.12);margin-top:8px}.gg-sim i{display:block;height:100%;background:linear-gradient(90deg,var(--teal),var(--mauve),var(--rust),var(--gold))}
div.stButton > button{height:auto;min-height:2.8rem;border:0 !important;background:transparent !important;padding:4px 0 !important;justify-content:flex-start;box-shadow:none !important}
div.stButton > button p{white-space:normal !important;text-align:left;font-size:17px;color:var(--text);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:5px}
div.stButton > button:hover p{color:var(--gold)}
div.stButton > button > div{justify-content:flex-start !important}
[data-testid="stSidebar"] div.stButton > button{border:1px solid rgba(236,232,210,.3) !important;padding:6px 12px !important;justify-content:center}
[data-testid="stSidebar"] div.stButton > button p{text-decoration:none}
[data-testid="stChatMessage"]{background:transparent}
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
  <div class="gg-kick">Group 2 · Consumer electronics · a RAG chatbot</div>
  <h1>GadgetGuide answers questions about electronics from real listings.</h1>
  <p>Every fact is cited like [1]. If the catalogue can't support an answer, it says so instead of guessing.</p>
  <svg class="gg-rib" viewBox="0 0 1000 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 8 C 330 16, 660 16, 1000 8" stroke="#7daba5" stroke-width="6" fill="none"/><path d="M0 16 C 330 24, 660 24, 1000 16" stroke="#b77e9b" stroke-width="6" fill="none"/><path d="M0 24 C 330 32, 660 32, 1000 24" stroke="#bd8063" stroke-width="6" fill="none"/><path d="M0 32 C 330 40, 660 40, 1000 32" stroke="#c5ad71" stroke-width="6" fill="none"/><path d="M0 40 C 330 48, 660 48, 1000 40" stroke="#7daba5" stroke-width="6" fill="none"/><path d="M0 48 C 330 56, 660 56, 1000 48" stroke="#b77e9b" stroke-width="6" fill="none"/><path d="M0 56 C 330 64, 660 64, 1000 56" stroke="#bd8063" stroke-width="6" fill="none"/><path d="M0 64 C 330 72, 660 72, 1000 64" stroke="#c5ad71" stroke-width="6" fill="none"/></svg>
  <div class="gg-stats"><b>{idx_stats['products']:,}</b> products · <b>{len(data_stats['by_category'])}</b> categories · <b>{idx_stats['chunks']:,}</b> chunks · declines below <b>{MIN_SCORE}</b> similarity</div>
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
    label = "The listings this answer used" if answered else "The closest listings it found, and did not use"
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
        st.markdown(f"<span class='gg-stamp gg-ok'>Grounded in the catalogue · {n} cited</span>{meta}", unsafe_allow_html=True)
        st.markdown(f"<div class='gg-ans'>\n\n{format_answer(res['answer'])}\n\n</div>", unsafe_allow_html=True)
    elif status == "declined":
        st.markdown(f"<span class='gg-stamp gg-no'>Not in our data, so it declines</span>{meta}", unsafe_allow_html=True)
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
    st.markdown("<div class='gg-src-h'>Try a question. The last two should be declined.</div>",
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
