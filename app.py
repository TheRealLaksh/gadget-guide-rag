"""GadgetGuide: a RAG shopping assistant for consumer electronics (Streamlit UI).

The opening screen is one question: a heading, one line, the input and three example
prompts, all in a single centred column. Once a conversation starts the input moves to
the bottom. Every answer carries inline citations [n] next to the claims they support,
a status (grounded / declined / error) and the source listings. Technical details for
evaluators (dataset, retrieval settings, refusal demos) live in the "How it works"
sidebar. Retrieval and generation live in rag/pipeline.py and are unchanged by the UI.
"""
import html
import json
import re
import time
from pathlib import Path

import streamlit as st

from rag.pipeline import MIN_SCORE, TOP_K, answer, get_api_key, load_embedder, load_store

ROOT = Path(__file__).parent
st.set_page_config(page_title="GadgetGuide", page_icon="🔎", layout="centered",
                   initial_sidebar_state="collapsed")

st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#202120;--panel:#2a2b29;--line:rgba(252,249,243,.12);--text:#fcf9f3;--dim:#a9a596;--gold:#c5ad71;--ok:#8fb8a8;--no:#e3a08a}
html, body, [class*="css"], [data-testid="stAppViewContainer"], [data-testid="stSidebar"], .stMarkdown, p, li, label, input, textarea, button {font-family:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif !important}
.stMarkdown p, .stMarkdown li {font-size:16px;line-height:1.6}
.gg-top, .gg-ans, .gg-status, .gg-decline, .gg-why, .gg-src, .gg-src *, .gg-src-h, .gg-kv, .gg-kv *, .gg-side-h, .gg-brand, [data-testid="stChatMessage"] .stMarkdown *{font-family:"Inter",system-ui,sans-serif !important}
[data-testid="stAppViewContainer"]{background:var(--bg)}
.block-container{max-width:720px !important;padding-top:3rem;padding-bottom:6rem}
h1,h2,h3{font-family:"Inter",sans-serif !important;letter-spacing:-.01em}
/* opening screen */
.gg-brand{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--gold);margin-bottom:10px}
.gg-top h1.gg-h, h1.gg-h{font-size:32px !important;font-weight:600 !important;line-height:1.2 !important;color:var(--text);margin:0 0 8px !important;padding:0 !important}
.gg-sub{font-size:16px;color:var(--dim);margin:0 0 20px}
.gg-top{padding-top:12vh}
/* keyboard focus + send button in the one accent */
[data-testid="stChatInput"] > div{border:1px solid var(--line) !important;border-radius:12px !important;background:var(--panel) !important}
[data-testid="stChatInput"] > div:focus-within{border-color:var(--gold) !important;box-shadow:0 0 0 1px var(--gold) !important}
[data-testid="stChatInput"] textarea{font-size:16px !important}
[data-testid="stChatInputSubmitButton"]{background:var(--gold) !important;color:#202120 !important;border-radius:8px !important}
[data-testid="stChatInputSubmitButton"] svg{fill:#202120 !important;color:#202120 !important}
*:focus-visible{outline:2px solid var(--gold) !important;outline-offset:2px}
[data-testid="stChatInput"] textarea:focus-visible{outline:none !important}
[data-testid="stChatMessageAvatarUser"],[data-testid="stChatMessageAvatarAssistant"],[data-testid="stChatMessage"] [data-testid*="Avatar"]{background:var(--panel) !important;color:var(--dim) !important;border:1px solid var(--line)}
.gg-decline{background:var(--panel);border:1px solid var(--line);border-left:3px solid var(--no);border-radius:8px;padding:12px 14px;font-size:16px;line-height:1.6}
.gg-why{font-size:13px;color:var(--dim);margin-top:6px}
/* example chips */
.st-key-examples div.stButton > button, .st-key-demos div.stButton > button{border:1px solid var(--line) !important;background:transparent !important;border-radius:999px !important;min-height:2.2rem;padding:4px 14px !important;box-shadow:none !important}
.st-key-examples div.stButton > button p, .st-key-demos div.stButton > button p{font-size:14px;color:var(--text);white-space:nowrap}
.st-key-examples div.stButton > button:hover, .st-key-demos div.stButton > button:hover{border-color:var(--gold) !important}
.st-key-examples div.stButton > button:hover p{color:var(--gold)}
.st-key-examples [data-testid="stHorizontalBlock"]{gap:8px;flex-wrap:wrap}
.st-key-examples [data-testid="stColumn"]{width:auto !important;flex:0 0 auto !important;min-width:0 !important}
/* answers */
[data-testid="stChatMessage"]{background:transparent;padding:.4rem 0}
.gg-status{font-size:13px;font-weight:500;margin-bottom:6px;color:var(--dim)}
.gg-status b{font-weight:600}
.gg-ok b{color:var(--ok)}.gg-no b{color:var(--no)}.gg-err b{color:var(--gold)}
.gg-ans{font-size:16px;line-height:1.65}
.gg-cite{display:inline-block;font-size:11.5px;font-weight:600;line-height:1;color:#202120;background:var(--gold);border-radius:4px;padding:3px 5px;margin:0 2px;vertical-align:2px;cursor:help;text-decoration:none}
.gg-src-h{font-size:13px;font-weight:500;color:var(--dim);margin:1rem 0 .4rem}
.gg-src{display:grid;grid-template-columns:28px 1fr auto;gap:2px 10px;padding:10px 0;border-top:1px solid var(--line);font-size:14px;line-height:1.45}
.gg-src.unused{opacity:.5}
.gg-src .n{font-weight:600;color:var(--gold)}
.gg-src .t{color:var(--text);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.gg-src .p{font-weight:600;text-align:right;white-space:nowrap}
.gg-src .m{grid-column:2 / 4;color:var(--dim);font-size:13px}
.gg-src a{color:var(--gold)}
/* sidebar */
[data-testid="stSidebar"]{background:#1b1c1b;border-right:1px solid var(--line)}
[data-testid="stSidebar"] .stMarkdown p, [data-testid="stSidebar"] li{font-size:14px}
.gg-side-h{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--gold);margin:14px 0 4px}
.gg-kv{display:grid;grid-template-columns:auto 1fr;gap:3px 12px;font-size:13.5px;color:var(--dim)}
.gg-kv b{color:var(--text);font-weight:500}

/* mascot buddy */
.gg-buddy{display:flex;align-items:flex-end;gap:12px;margin-bottom:18px}
.gg-bot{width:76px;height:76px;flex:0 0 76px;animation:gg-float 3.2s ease-in-out infinite;filter:drop-shadow(0 0 14px rgba(197,173,113,.55)) drop-shadow(0 0 32px rgba(197,173,113,.25))}
.gg-bot .eye{animation:gg-blink 4.5s infinite;transform-origin:center;transform-box:fill-box}
.gg-bot .ant{animation:gg-glow 1.8s ease-in-out infinite}
.gg-bubble{position:relative;background:var(--panel);border:1px solid rgba(197,173,113,.45);color:var(--text);font-size:15px;font-weight:500;padding:9px 14px;border-radius:14px 14px 14px 4px;margin-bottom:34px;box-shadow:0 0 18px rgba(197,173,113,.15);animation:gg-pop .5s cubic-bezier(.2,1.4,.4,1) both .3s}
.gg-mini{display:inline-flex;align-items:center;gap:8px}
.gg-mini svg{width:26px;height:26px;filter:drop-shadow(0 0 6px rgba(197,173,113,.6))}
@keyframes gg-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@keyframes gg-blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes gg-glow{0%,100%{opacity:.55}50%{opacity:1}}
@keyframes gg-pop{from{opacity:0;transform:scale(.6) translateY(8px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.gg-bot,.gg-bot .eye,.gg-bot .ant,.gg-bubble{animation:none}}
.gg-top{padding-top:8vh !important}
</style>
""", unsafe_allow_html=True)

# Short chip label -> the full question that gets asked
EXAMPLES = {
    "Earbuds under $50": "Which wireless earbuds under $50 have the best rating?",
    "Compare Kindles": "Compare Kindle e-readers in the catalogue",
    "Night-vision dash cams": "I need a dash cam with night vision. What are my options?",
}
# Questions the catalogue cannot support: the bot should decline them
REFUSAL_DEMOS = {
    "iPhone 17 Pro price in India": "What is the price of the iPhone 17 Pro in India?",
    "Weather in Delhi today": "What's the weather in Delhi today?",
}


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

if "history" not in st.session_state:
    st.session_state.history = []

# ---------- sidebar: How it works (for evaluators) ----------
with st.sidebar:
    st.markdown("## How it works")
    st.write("GadgetGuide answers only from retrieved catalogue listings and cites each claim "
             "like [1]. If the listings can't support an answer, it declines instead of guessing.")
    st.markdown("<div class='gg-side-h'>Dataset</div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='gg-kv'><span>Products</span><b>{idx_stats['products']:,}</b>"
        f"<span>Categories</span><b>{len(data_stats['by_category'])}</b>"
        f"<span>Source</span><b>Amazon Reviews 2023, Electronics metadata (McAuley Lab, UCSD)</b>"
        f"<span>Filter</span><b>≥300 ratings, has title, features and price</b>"
        f"<span>Prices</span><b>USD, as listed in the dataset</b></div>",
        unsafe_allow_html=True)
    st.markdown("<div class='gg-side-h'>Pipeline</div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='gg-kv'><span>Chunking</span><b>{idx_stats['chunk_chars']} chars, {idx_stats['chunk_overlap']} overlap, product header on each</b>"
        f"<span>Chunks</span><b>{idx_stats['chunks']:,}</b>"
        f"<span>Embedding</span><b>{idx_stats['embedding_model']} ({idx_stats['dimensions']}-d)</b>"
        f"<span>Vector store</span><b>FAISS, exact cosine</b>"
        f"<span>Decline gate</span><b>top similarity &lt; {MIN_SCORE}</b>"
        f"<span>Generation</span><b>Google Gemini, cites [n] or declines</b></div>",
        unsafe_allow_html=True)
    st.markdown("<div class='gg-side-h'>Test results (26 queries)</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='gg-kv'><span>Retrieval hit@5</span><b>94% (16/17)</b>"
        "<span>Declined when it should</span><b>100% (9/9)</b>"
        "<span>Answered when it should</span><b>82% (14/17)</b>"
        "<span>Citations valid</span><b>100% (14/14)</b>"
        "<span>Prices grounded</span><b>100% (14/14)</b>"
        "<span>Decision accuracy</span><b>88% (23/26)</b></div>",
        unsafe_allow_html=True)
    st.caption("Full test set and failure analysis: eval/report_final.md")
    st.markdown("<div class='gg-side-h'>Retrieval settings</div>", unsafe_allow_html=True)
    top_k = st.slider("Products per answer (top-k)", 3, 8, TOP_K)
    show_debug = st.toggle("Show retrieval details", value=False)
    st.markdown("<div class='gg-side-h'>Refusal demos</div>", unsafe_allow_html=True)
    st.caption("Questions the catalogue can't answer. GadgetGuide should decline both.")
    with st.container(key="demos"):
        for label, q in REFUSAL_DEMOS.items():
            if st.button(label, key=f"demo_{label}", use_container_width=True):
                st.session_state.pending = q
    st.markdown("<div class='gg-side-h'>Session</div>", unsafe_allow_html=True)
    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []
        st.session_state.pop("pending", None)
        st.rerun()
    if not get_api_key():
        st.warning("GEMINI_API_KEY is not set: answers will fail, retrieval still works.")


def esc(x):
    return html.escape(str(x if x is not None else ""))


def format_answer(text, sources):
    """Escape the model's text, keep its markdown, and turn each [n] into a chip that sits
    right beside the claim it supports. Hovering a chip shows the listing it points to."""
    t = esc(text).replace("$", "\\$")  # stop Streamlit reading prices as LaTeX

    def chip(m):
        n = int(m.group(1))
        tip = ""
        if 1 <= n <= len(sources):
            p = sources[n - 1]["product"]
            tip = f"{p.get('title', '')[:90]} · ${p.get('price_usd', 0):.2f}"
        return f"<span class='gg-cite' title='{esc(tip)}'>{n}</span>"

    return re.sub(r"\[(\d+)\]", chip, t)


def render_sources(res):
    hits = res["sources"]
    if not hits:
        st.markdown("<div class='gg-src-h'>No catalogue listings matched this question.</div>",
                    unsafe_allow_html=True)
        return
    cited = set(res.get("debug", {}).get("cited") or [])
    answered = res["status"] == "answered"
    label = "Sources" if answered else "Closest listings found (not used)"
    rows = []
    for n, h in enumerate(hits, 1):
        p = h["product"]
        used = answered and (not cited or n in cited)
        rating = p.get("average_rating")
        rows.append(
            f"<div class='gg-src{'' if used else ' unused'}'>"
            f"<span class='n'>{n}</span>"
            f"<span class='t'>{esc(p.get('title'))}</span>"
            f"<span class='p'>${p['price_usd']:.2f}</span>"
            f"<span class='m'>{esc(p.get('brand') or 'Unknown brand')} · {esc(rating)}★ "
            f"({p.get('rating_count', 0):,} ratings) · similarity {h['score']:.2f} · "
            f"<a href='{esc(p.get('url'))}' target='_blank'>Amazon ↗</a></span></div>")
    st.markdown(f"<div class='gg-src-h'>{label}</div>{''.join(rows)}", unsafe_allow_html=True)
    with st.expander("Retrieved text the model read"):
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
    meta = esc(" · ".join(bits))
    if status == "answered":
        n = len(dbg.get("cited") or [])
        st.markdown(f"<div class='gg-status gg-ok'><b>Grounded · {n} cited</b> · {meta}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='gg-ans'>\n\n{format_answer(res['answer'], res['sources'])}\n\n</div>",
                    unsafe_allow_html=True)
    elif status == "declined":
        st.markdown(f"<div class='gg-status gg-no'><b>Declined: not in our data</b> · {meta}</div>", unsafe_allow_html=True)
        why = f"<div class='gg-why'>Why: {esc(dbg['decline_reason'])}</div>" if dbg.get("decline_reason") else ""
        st.markdown(f"<div class='gg-decline'>{esc(res['answer']).replace('$', '&#36;')}</div>{why}", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='gg-status gg-err'><b>Error</b> · {meta}</div>", unsafe_allow_html=True)
        st.error(res["answer"])
    render_sources(res)
    if show_debug and dbg:
        st.json(dbg, expanded=False)


def run(question):
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(question)
    with st.chat_message("assistant", avatar=":material/smart_toy:"):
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


BOT_SVG = """<svg class='gg-bot' viewBox='0 0 80 80' aria-hidden='true'><defs><radialGradient id='gb' cx='40%' cy='35%' r='70%'><stop offset='0' stop-color='#f3e4b8'/><stop offset='1' stop-color='#c5ad71'/></radialGradient></defs><line x1='40' y1='14' x2='40' y2='6' stroke='#c5ad71' stroke-width='3' stroke-linecap='round'/><circle class='ant' cx='40' cy='5' r='4' fill='#fff3cf'/><rect x='12' y='14' width='56' height='48' rx='20' fill='url(#gb)'/><rect x='19' y='23' width='42' height='28' rx='12' fill='#202120'/><ellipse class='eye' cx='31' cy='36' rx='4' ry='5' fill='#fff3cf'/><ellipse class='eye' cx='49' cy='36' rx='4' ry='5' fill='#fff3cf'/><path d='M34 44 Q40 48 46 44' stroke='#fff3cf' stroke-width='2.4' fill='none' stroke-linecap='round'/><circle cx='24' cy='44' r='2.6' fill='#e3a08a' opacity='.7'/><circle cx='56' cy='44' r='2.6' fill='#e3a08a' opacity='.7'/><rect x='26' y='62' width='28' height='8' rx='4' fill='#c5ad71' opacity='.8'/></svg>"""

PLACEHOLDER = "Ask about earbuds, cameras, chargers, TVs, e-readers..."
pending = st.session_state.pop("pending", None)

if not st.session_state.history and pending is None:
    # ---------- opening screen: heading, one line, the input, three examples ----------
    st.markdown(
        f"<div class='gg-top'><div class='gg-buddy'>{BOT_SVG}<div class='gg-bubble'>Hi! Ask me anything about gadgets 👋</div></div>"
        "<div class='gg-brand'>GadgetGuide</div>"
        "<h1 class='gg-h'>What gadget are you looking for?</h1>"
        f"<p class='gg-sub'>Compare prices, specs, and ratings from {idx_stats['products']:,} catalogued products.</p></div>",
        unsafe_allow_html=True)
    with st.container():  # inside a container the input renders inline, under the heading
        q = st.chat_input(PLACEHOLDER, key="first_q")
    with st.container(key="examples"):
        cols = st.columns(len(EXAMPLES))
        for col, (label, full) in zip(cols, EXAMPLES.items()):
            if col.button(label, key=f"ex_{label}"):
                st.session_state.pending = full
                st.rerun()
    if q is not None:
        if q.strip():
            st.session_state.pending = q
            st.rerun()
        else:
            st.warning("Please type a question first.")
else:
    # ---------- conversation: history, then the input pinned to the bottom ----------
    mini = BOT_SVG.replace("class='gg-bot'", "")
    st.markdown(f"<div class='gg-brand gg-mini'>{mini}GadgetGuide</div>", unsafe_allow_html=True)
    for turn in st.session_state.history:
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(turn["q"])
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            render_result(turn["res"], turn.get("s"), turn.get("cached", False))
    question = st.chat_input(PLACEHOLDER, key="next_q") or pending
    if question is not None:
        if not question.strip():
            st.warning("Please type a question first.")
        else:
            run(question)
