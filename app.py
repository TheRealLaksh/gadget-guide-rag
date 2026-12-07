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
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:ital@0;1&display=swap" rel="stylesheet">
<style>
:root{--paper:#ffffff;--panel:#f9f9f8;--warm:#f6f5f4;--rule:rgba(0,0,0,.1);--ink:#0d0d0d;--text:#1a1a1a;--muted:#757575;--blue:#0075de;--blue-d:#005bab;--blue-p:#e6f3fe;--lav:#eadbfa;--mint:#ddfcfa;--teal:#03c1ba;--peach:#ffe9d3;--orange:#ff6522;
--shadow:0px 0.2px 1px 0px rgba(0,0,0,0.01),0px 0.8px 2.9px 0px rgba(0,0,0,0.02),0px 2px 7.8px 0px rgba(0,0,0,0.027),0px 4px 18px 0px rgba(0,0,0,0.04)}
html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"], .stMarkdown, p, li, label, input, textarea, button {font-family:"Inter",-apple-system,system-ui,"Segoe UI",Helvetica,Arial,sans-serif !important;font-feature-settings:"lnum"}
.gg-top, .gg-ans, .gg-status, .gg-decline, .gg-why, .gg-src, .gg-src *, .gg-src-h, .gg-kv, .gg-kv *, .gg-side-h, .gg-brand, .gg-mini, .gg-pick *, .gg-load *, .gg-hint, [data-testid="stChatMessage"] .stMarkdown *{font-family:"Inter",system-ui,sans-serif !important}
.stMarkdown p, .stMarkdown li {font-size:16px;line-height:1.5;color:var(--text)}
[data-testid="stAppViewContainer"], [data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"]{background:var(--paper) !important}
[data-testid="stHeader"]{background:rgba(255,255,255,.85);backdrop-filter:blur(6px)}
.block-container{max-width:720px !important;padding-top:2.2rem;padding-bottom:6rem}
/* opening */
.gg-top{padding-top:5vh;text-align:center}
.gg-buddy{display:flex;flex-direction:column;align-items:center;gap:6px;margin-bottom:22px}
.gg-bot{width:92px;height:92px;animation:gg-float 3.4s ease-in-out infinite;filter:drop-shadow(0 0 18px rgba(234,219,250,.95)) drop-shadow(0 0 36px rgba(230,243,254,.9))}
.gg-bot .eye{animation:gg-blink 4.6s infinite;transform-origin:center;transform-box:fill-box}
.gg-bot .arm{animation:gg-wave 2.4s ease-in-out infinite;transform-origin:62px 50px}
.gg-bubble{background:var(--paper);border:1px solid var(--rule);box-shadow:var(--shadow);color:var(--text);font-size:15px;font-weight:500;padding:8px 14px;border-radius:12px;position:relative;animation:gg-pop .5s cubic-bezier(.16,1,.3,1) both .25s}
.gg-bubble:before{content:"";position:absolute;top:-6px;left:50%;width:10px;height:10px;background:var(--paper);border-left:1px solid var(--rule);border-top:1px solid var(--rule);transform:translateX(-50%) rotate(45deg)}
.gg-brand{font-size:14px;font-weight:500;color:var(--muted);margin-bottom:10px}
.gg-h{font-size:clamp(32px,5.4vw,46px) !important;font-weight:700 !important;line-height:1.08 !important;letter-spacing:-0.04em !important;color:var(--ink) !important;margin:0 0 12px !important;padding:0 !important;text-align:center}
.gg-tok{display:inline-flex;align-items:center;gap:10px;background:var(--lav);border-radius:9999px;padding:0 20px 2px;font-weight:600}
.gg-tok i{width:12px;height:12px;border-radius:50%;background:#a361ff;display:inline-block}
.gg-sub{font-size:20px;line-height:1.4;letter-spacing:-0.006em;color:var(--muted);margin:0 0 24px}
/* input */
[data-testid="stChatInput"] > div{border:1px solid var(--rule) !important;border-radius:12px !important;background:var(--paper) !important;box-shadow:var(--shadow)}
[data-testid="stChatInput"] > div:focus-within{border-color:var(--blue) !important;box-shadow:0 0 0 3px rgba(0,117,222,.15) !important}
[data-testid="stChatInput"] textarea{font-size:16px !important;color:var(--text) !important}
[data-testid="stChatInput"] textarea::placeholder{color:#9b9a97 !important}
[data-testid="stChatInputSubmitButton"]{background:var(--blue) !important;border-radius:8px !important;transition:background-color .2s cubic-bezier(.42,0,1,1)}
[data-testid="stChatInputSubmitButton"]:hover{background:var(--blue-d) !important}
[data-testid="stChatInputSubmitButton"] svg{fill:#fff !important;color:#fff !important}
*:focus-visible{outline:2px solid var(--blue) !important;outline-offset:2px}
[data-testid="stChatInput"] textarea:focus-visible{outline:none !important}
/* example actions: compact rectangles */
.st-key-examples{margin-top:4px}
.st-key-examples [data-testid="stHorizontalBlock"]{gap:8px;flex-wrap:wrap;justify-content:center}
.st-key-examples [data-testid="stColumn"]{width:auto !important;flex:0 0 auto !important;min-width:0 !important}
.st-key-examples div.stButton > button, .st-key-demos div.stButton > button{background:var(--blue-p) !important;border:1px solid transparent !important;border-radius:8px !important;min-height:36px;padding:6px 14px !important;box-shadow:none !important;transition:background-color .2s cubic-bezier(.42,0,1,1)}
.st-key-examples div.stButton > button p, .st-key-demos div.stButton > button p{font-size:15px;font-weight:500;color:var(--blue-d);white-space:nowrap}
.st-key-examples div.stButton > button:hover, .st-key-demos div.stButton > button:hover{background:#d3e9fd !important}
.gg-hint{font-size:14px;color:var(--muted);text-align:center;margin-top:22px}
.gg-hint b{font-weight:500;color:var(--text)}
/* chat */
[data-testid="stChatMessage"]{background:transparent;padding:.5rem 0;gap:12px}
[data-testid="stChatMessage"] [data-testid*="Avatar"]{background:var(--warm) !important;color:var(--text) !important;border-radius:8px !important}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) .stMarkdown p{font-weight:600;font-size:17px;color:var(--ink)}
.gg-status{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:13px;color:var(--muted);margin-bottom:10px}
.gg-tag{display:inline-flex;align-items:center;gap:6px;border-radius:9999px;padding:2px 10px;font-weight:600;font-size:13px}
.gg-tag:before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.gg-ok .gg-tag{background:var(--mint);color:#028a85}.gg-no .gg-tag{background:var(--peach);color:#c2410c}.gg-err .gg-tag{background:#fde2e2;color:#b91c1c}
.gg-ans{font-size:16px;line-height:1.6;color:var(--text)}
.gg-ans li{margin-bottom:6px}
.gg-cite{display:inline-flex;align-items:center;justify-content:center;min-width:19px;height:19px;font-size:11.5px;font-weight:600;color:var(--blue-d);background:var(--blue-p);border-radius:9999px;padding:0 5px;margin:0 2px;vertical-align:2px;cursor:help}
.gg-decline{background:var(--warm);border-radius:12px;padding:14px 16px;font-size:16px;line-height:1.55;color:var(--text)}
.gg-why{font-size:13px;color:var(--muted);margin-top:8px}
.gg-src-h{font-size:14px;font-weight:600;color:var(--ink);margin:18px 0 8px}
.gg-srcs{background:var(--panel);border-radius:12px;padding:6px}
.gg-src{display:grid;grid-template-columns:26px 1fr auto;gap:2px 10px;padding:10px 12px;background:var(--paper);border-radius:8px;box-shadow:var(--shadow);margin:6px 0;font-size:14px;line-height:1.45}
.gg-src.unused{opacity:.5;box-shadow:none;background:transparent}
.gg-src .n{display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;border-radius:50%;background:var(--blue-p);color:var(--blue-d);font-weight:600;font-size:12px}
.gg-src .t{color:var(--text);font-weight:500;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.gg-src .p{font-weight:700;color:var(--ink);text-align:right;white-space:nowrap}
.gg-src .m{grid-column:2 / 4;color:var(--muted);font-size:13px}
.gg-src a{color:var(--blue);text-decoration:none}.gg-src a:hover{text-decoration:underline}
[data-testid="stExpander"] details{border:1px solid var(--rule) !important;border-radius:12px !important;background:var(--paper)}
.gg-mini{display:flex;align-items:center;justify-content:center;gap:8px;font-size:14px;font-weight:600;color:var(--ink);margin-bottom:8px}
.gg-mini svg{width:28px;height:28px}
/* sidebar */
[data-testid="stSidebar"]{background:var(--warm);border-right:1px solid var(--rule)}
[data-testid="stSidebar"] h2{font-size:22px !important;font-weight:700 !important;letter-spacing:-0.01em}
[data-testid="stSidebar"] .stMarkdown p, [data-testid="stSidebar"] li{font-size:14px}
.gg-side-h{font-size:12px;font-weight:500;color:var(--muted);margin:18px 0 6px}
.gg-kv{display:grid;grid-template-columns:auto 1fr;gap:4px 12px;font-size:13.5px;color:var(--muted);background:var(--paper);border-radius:12px;padding:12px 14px;box-shadow:var(--shadow)}
.gg-kv b{color:var(--text);font-weight:500}
@keyframes gg-float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
@keyframes gg-blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
@keyframes gg-wave{0%,60%,100%{transform:rotate(0)}70%{transform:rotate(-18deg)}80%{transform:rotate(8deg)}90%{transform:rotate(-12deg)}}
@keyframes gg-pop{from{opacity:0;transform:translateY(6px) scale(.96)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.gg-bot,.gg-bot .eye,.gg-bot .arm,.gg-bubble{animation:none}}

.gg-h{font-family:"Inter",sans-serif !important}
.gg-src a.t{color:var(--text);text-decoration:none}.gg-src a.t:hover{color:var(--blue);text-decoration:underline}
a.gg-cite{text-decoration:none !important}a.gg-cite:hover{background:var(--blue) !important;color:#fff !important}
.gg-picks{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px;margin:14px 0 4px}
.gg-pick{display:flex;flex-direction:column;gap:4px;background:var(--paper);border:1px solid var(--rule);border-radius:12px;padding:12px;text-decoration:none !important;color:var(--text) !important;box-shadow:var(--shadow);transition:box-shadow .2s cubic-bezier(.645,.045,.355,1),transform .2s}
.gg-pick:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(0,0,0,.08);border-color:rgba(0,117,222,.35)}
.gg-pick .k{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted)}
.gg-pick .nm{font-size:14px;font-weight:600;line-height:1.3;color:var(--ink);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.gg-pick .pr{font-size:17px;font-weight:700;color:var(--ink)}.gg-pick .pr em{font-style:normal;font-size:12px;font-weight:500;color:var(--muted);margin-left:6px}
.gg-pick .go{font-size:12.5px;font-weight:500;color:var(--blue)}
.gg-errbox{background:#fff4f2}
.gg-load{background:var(--panel);border-radius:12px;padding:16px}
.gg-steps{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;font-weight:500;margin-bottom:14px}
.gg-steps span{display:inline-flex;align-items:center;gap:7px;color:#b4b4b0;animation:gg-step 3.6s infinite}
.gg-steps span:before{content:"";width:8px;height:8px;border-radius:50%;background:currentColor}
.gg-steps .s1{animation-delay:0s}.gg-steps .s2{animation-delay:1.2s}.gg-steps .s3{animation-delay:2.4s}
@keyframes gg-step{0%,33%{color:var(--blue)}34%,100%{color:#b4b4b0}}
.gg-load i{display:block;height:12px;border-radius:6px;margin:9px 0;background:linear-gradient(90deg,#ececea 0%,#f7f7f5 40%,#ececea 80%);background-size:300% 100%;animation:gg-shim 1.4s linear infinite}
.gg-load .w90{width:90%}.gg-load .w75{width:75%}.gg-load .w60{width:60%}
.gg-sk{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:14px}
.gg-sk b{height:64px;border-radius:10px;background:linear-gradient(90deg,#ececea 0%,#f7f7f5 40%,#ececea 80%);background-size:300% 100%;animation:gg-shim 1.4s linear infinite}
@keyframes gg-shim{from{background-position:100% 0}to{background-position:-200% 0}}
@media (prefers-reduced-motion:reduce){.gg-load i,.gg-sk b,.gg-steps span{animation:none}}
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
        if 1 <= n <= len(sources):
            p = sources[n - 1]["product"]
            tip = f"{p.get('title', '')[:90]} · ${p.get('price_usd', 0):.2f}"
            return (f"<a class='gg-cite' href='{esc(p.get('url'))}' target='_blank' "
                    f"title='{esc(tip)}'>{n}</a>")
        return f"<span class='gg-cite'>{n}</span>"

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
            f"<a class='t' href='{esc(p.get('url'))}' target='_blank'>{esc(p.get('title'))}</a>"
            f"<span class='p'>${p['price_usd']:.2f}</span>"
            f"<span class='m'>{esc(p.get('brand') or 'Unknown brand')} · {esc(rating)}★ "
            f"({p.get('rating_count', 0):,} ratings) · similarity {h['score']:.2f} · "
            f"<a href='{esc(p.get('url'))}' target='_blank'>Amazon ↗</a></span></div>")
    st.markdown(f"<div class='gg-src-h'>{label}</div><div class='gg-srcs'>{''.join(rows)}</div>", unsafe_allow_html=True)
    with st.expander("Retrieved text the model read"):
        for n, h in enumerate(hits, 1):
            st.markdown(f"**[{n}]** {h['product']['title'][:120]}")
            st.text(h["chunk"]["text"][:1500])


def render_picks(res):
    """A quick strip of the products the answer actually cited: price, rating, a link."""
    cited = res.get("debug", {}).get("cited") or []
    cards = []
    for n in cited[:4]:
        if not 1 <= n <= len(res["sources"]):
            continue
        p = res["sources"][n - 1]["product"]
        name = " ".join(str(p.get("title", "")).split()[:6])
        cards.append(
            f"<a class='gg-pick' href='{esc(p.get('url'))}' target='_blank'>"
            f"<span class='k'><span class='gg-cite'>{n}</span>{esc(p.get('brand') or '')}</span>"
            f"<span class='nm'>{esc(name)}</span>"
            f"<span class='pr'>${p['price_usd']:.2f}<em>{esc(p.get('average_rating'))}★</em></span>"
            f"<span class='go'>View on Amazon ↗</span></a>")
    if cards:
        st.markdown(f"<div class='gg-picks'>{''.join(cards)}</div>", unsafe_allow_html=True)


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
        st.markdown(f"<div class='gg-status gg-ok'><span class='gg-tag'>Grounded · {n} cited</span>{meta}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='gg-ans'>\n\n{format_answer(res['answer'], res['sources'])}\n\n</div>",
                    unsafe_allow_html=True)
        render_picks(res)
    elif status == "declined":
        st.markdown(f"<div class='gg-status gg-no'><span class='gg-tag'>Not in our data, so it declined</span>{meta}</div>", unsafe_allow_html=True)
        why = f"<div class='gg-why'>Why: {esc(dbg['decline_reason'])}</div>" if dbg.get("decline_reason") else ""
        st.markdown(f"<div class='gg-decline'>{esc(res['answer']).replace('$', '&#36;')}</div>{why}", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='gg-status gg-err'><span class='gg-tag'>Something went wrong</span>{meta}</div>", unsafe_allow_html=True)
        raw = str(res.get("answer", ""))
        busy = any(k in raw for k in ("429", "RESOURCE_EXHAUSTED", "quota", "rate"))
        msg = ("The answer model is busy right now (free-tier rate limit). Wait about 10 seconds and ask again."
               if busy else "We couldn't finish this answer. Please try again in a moment.")
        st.markdown(f"<div class='gg-decline gg-errbox'>{esc(msg)}<div class='gg-why'>Details: {esc(raw[:200])}</div></div>",
                    unsafe_allow_html=True)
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
            loader = st.empty()
            loader.markdown(
                "<div class='gg-load'><div class='gg-steps'>"
                f"<span class='s1'>Searching {idx_stats['chunks']:,} chunks</span>"
                "<span class='s2'>Picking the 5 best products</span>"
                "<span class='s3'>Writing a cited answer</span></div>"
                "<i class='w90'></i><i class='w75'></i><i class='w60'></i>"
                "<div class='gg-sk'><b></b><b></b><b></b></div></div>", unsafe_allow_html=True)
            try:
                res = answer(question, top_k=top_k)
            except Exception as e:
                res = {"status": "error", "answer": f"{e}", "sources": [], "debug": {}}
            loader.empty()
            if res["status"] in ("answered", "declined"):
                cache[key] = res
        secs = time.time() - t0
        render_result(res, secs, cached)
    st.session_state.history.append({"q": question, "res": res, "s": secs, "cached": cached})


BOT_SVG = """<svg class='gg-bot' viewBox='0 0 80 80' aria-hidden='true' fill='none' stroke='#000' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><line x1='40' y1='16' x2='40' y2='9'/><circle cx='40' cy='7' r='3' fill='#000'/><rect x='18' y='16' width='44' height='36' rx='14' fill='#fff'/><rect x='24' y='23' width='32' height='20' rx='9' fill='#000'/><ellipse class='eye' cx='33' cy='33' rx='2.6' ry='3.4' fill='#fff' stroke='none'/><ellipse class='eye' cx='47' cy='33' rx='2.6' ry='3.4' fill='#fff' stroke='none'/><path d='M36 38.5 Q40 41 44 38.5' stroke='#fff' stroke-width='1.8'/><circle cx='22' cy='38' r='2.4' fill='#ffb3c1' stroke='none'/><circle cx='58' cy='38' r='2.4' fill='#ffb3c1' stroke='none'/><path d='M30 52 L30 64 Q30 68 34 68 L46 68 Q50 68 50 64 L50 52' fill='#fff'/><path d='M18 44 Q11 50 14 58'/><g class='arm'><path d='M62 50 Q70 42 68 32'/><circle cx='68' cy='30' r='2.4' fill='#fff'/></g><line x1='35' y1='68' x2='35' y2='74'/><line x1='45' y1='68' x2='45' y2='74'/><line x1='31' y1='74' x2='37' y2='74'/><line x1='43' y1='74' x2='49' y2='74'/></svg>"""

PLACEHOLDER = "Ask about earbuds, cameras, chargers, TVs, e-readers..."
pending = st.session_state.pop("pending", None)

if not st.session_state.history and pending is None:
    # ---------- opening screen: heading, one line, the input, three examples ----------
    st.markdown(
        f"<div class='gg-top'><div class='gg-buddy'>{BOT_SVG}<div class='gg-bubble'>Hi, I'm your GadgetGuide! Ask me a question 👋</div></div>"
        "<h1 class='gg-h'>What <span class='gg-tok'><i></i>gadget</span> are you looking for?</h1>"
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
    st.markdown("<div class='gg-hint'>Every answer cites the listing it came from, like <span class='gg-cite'>1</span>. "
                "If our catalogue can't answer, <b>it says so instead of guessing.</b></div>", unsafe_allow_html=True)
    if q is not None:
        if q.strip():
            st.session_state.pending = q
            st.rerun()
        else:
            st.warning("Please type a question first.")
else:
    # ---------- conversation: history, then the input pinned to the bottom ----------
    mini = BOT_SVG.replace("class='gg-bot'", "")
    st.markdown(f"<div class='gg-mini'>{mini}GadgetGuide</div>", unsafe_allow_html=True)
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
