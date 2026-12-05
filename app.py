"""GadgetGuide: a RAG shopping assistant for consumer electronics (Streamlit UI)."""
import json
from pathlib import Path

import streamlit as st

from rag.pipeline import MIN_SCORE, TOP_K, answer, get_api_key, load_embedder, load_store

ROOT = Path(__file__).parent
st.set_page_config(page_title="GadgetGuide · Electronics RAG assistant", layout="wide")

st.markdown("""
<style>
.block-container {max-width: 1100px; padding-top: 2rem;}
.src-meta {color:#5b6472; font-size:0.85rem;}
.pill {display:inline-block; padding:2px 10px; border-radius:999px; font-size:0.78rem;
       font-weight:600; margin-right:6px;}
.pill-ok {background:#e6f4ea; color:#1e6b34;}
.pill-no {background:#fdf1e3; color:#8a4b08;}
.pill-err {background:#fde8e8; color:#9b1c1c;}
div.stButton > button {height:auto; min-height:3rem;}
div.stButton > button p, div.stButton > button div {white-space:normal !important;
       overflow:visible !important; text-overflow:clip !important; text-align:left;}
</style>
""", unsafe_allow_html=True)

EXAMPLES = [
    "Which wireless earbuds under $50 have the best rating?",
    "Compare Kindle e-readers in the catalogue",
    "I need a dash cam with night vision. What are my options?",
    "Which portable power bank has the highest capacity?",
    "What's the weather in Delhi today?",
]


@st.cache_resource(show_spinner="Loading the vector index and embedding model...")
def warm_up():
    index, chunks, products = load_store()
    load_embedder()
    stats = json.loads((ROOT / "index" / "index_stats.json").read_text())
    data_stats = json.loads((ROOT / "data" / "dataset_stats.json").read_text())
    return stats, data_stats


try:
    idx_stats, data_stats = warm_up()
except Exception as e:  # missing index files etc.
    st.error(f"The vector index could not be loaded: {e}. Run `python scripts/build_index.py`.")
    st.stop()

# ---------- sidebar ----------
with st.sidebar:
    st.subheader("About GadgetGuide")
    st.write("Ask about consumer electronics: product types, features, specs, prices and ratings. "
             "Every answer is generated only from retrieved catalogue entries and cites them.")
    st.markdown("**Dataset**")
    st.caption(f"{idx_stats['products']:,} popular products across "
               f"{len(data_stats['by_category'])} categories, from the public "
               "Amazon Reviews 2023 'Electronics' metadata (McAuley Lab, UCSD). "
               "Prices are USD as listed in the dataset.")
    st.markdown("**Pipeline**")
    st.caption(f"Chunks: {idx_stats['chunks']:,} ({idx_stats['chunk_chars']} chars, "
               f"{idx_stats['chunk_overlap']} overlap, product header on each chunk)  \n"
               f"Embeddings: {idx_stats['embedding_model']} ({idx_stats['dimensions']}-d)  \n"
               f"Vector store: FAISS, exact cosine  \nGeneration: Google Gemini")
    top_k = st.slider("Sources per answer (top-k)", 3, 8, TOP_K)
    show_debug = st.toggle("Show retrieval details", value=False)
    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []
        st.rerun()
    if not get_api_key():
        st.warning("GEMINI_API_KEY is not set: answers will fail, retrieval still works.")

st.title("GadgetGuide")
st.caption("Grounded answers about consumer electronics, with sources. "
           "Questions the catalogue can't support are declined, not guessed.")

if "history" not in st.session_state:
    st.session_state.history = []


def render_sources(res):
    hits = res["sources"]
    if not hits:
        st.caption("No catalogue entries matched.")
        return
    label = "Sources used" if res["status"] == "answered" else "Closest catalogue matches (not used)"
    st.markdown(f"**{label}**")
    for n, h in enumerate(hits, 1):
        p = h["product"]
        with st.expander(f"[{n}] {p['title'][:110]}"):
            st.markdown(
                f"<span class='src-meta'>{p['brand'] or 'Unknown brand'} · {p['category']} · "
                f"listed at ${p['price_usd']:.2f} · {p['average_rating']}/5 "
                f"({p['rating_count']:,} ratings) · similarity {h['score']:.2f}</span>",
                unsafe_allow_html=True)
            st.text(h["chunk"]["text"][:1500])
            st.markdown(f"[View on Amazon]({p['url']}) · ASIN `{p['asin']}`")


def render_result(res):
    status = res["status"]
    if status == "answered":
        st.markdown("<span class='pill pill-ok'>Grounded answer</span>", unsafe_allow_html=True)
        st.markdown(res["answer"])
    elif status == "declined":
        st.markdown("<span class='pill pill-no'>Declined: not supported by the data</span>",
                    unsafe_allow_html=True)
        st.info(res["answer"])
    else:
        st.markdown("<span class='pill pill-err'>Error</span>", unsafe_allow_html=True)
        st.error(res["answer"])
    render_sources(res)
    if show_debug and res.get("debug"):
        st.json(res["debug"], expanded=False)


# ---------- empty state ----------
if not st.session_state.history:
    st.markdown("#### Try a question")
    cols = st.columns(3)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 3].button(ex, use_container_width=True, key=f"ex{i}"):
            st.session_state.pending = ex
            st.rerun()

for turn in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(turn["q"])
    with st.chat_message("assistant"):
        render_result(turn["res"])

question = st.chat_input("Ask about earbuds, cameras, chargers, TVs, e-readers...")
question = question or st.session_state.pop("pending", None)

if question is not None:
    if not question.strip():
        st.warning("Please type a question first.")
    else:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching the catalogue and writing a grounded answer..."):
                try:
                    res = answer(question, top_k=top_k)
                except Exception as e:
                    res = {"status": "error", "answer": f"Something went wrong: {e}",
                           "sources": [], "debug": {}}
            render_result(res)
        st.session_state.history.append({"q": question, "res": res})
