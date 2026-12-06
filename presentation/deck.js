{
const $ = (q, r = document) => r.querySelector(q);
const $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const G = window.gsap;
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
if (reduce && G) G.globalTimeline.timeScale(20);

// ---------- generated artwork ----------
function rng(seed) { let s = seed % 2147483647 || 7; return () => (s = s * 16807 % 2147483647) / 2147483647; }
function barcode(svg) {
  const w = +svg.getAttribute("width"), h = +svg.getAttribute("height"), r = rng(+svg.dataset.seed);
  let x = 0, out = "";
  while (x < w - 4) { const bw = [1.5, 1.5, 3, 4.5][Math.floor(r() * 4)]; if (r() > .38) out += `<rect x="${x.toFixed(1)}" y="0" width="${bw}" height="${h}" fill="#1d1d1b"/>`; x += bw + 1.5; }
  svg.innerHTML = out;
}
$$("svg.barcode").forEach(barcode);

const INK = 'stroke="#1d1d1b" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"';
const lines = (x, y, n, w, gap = 9) => Array.from({ length: n }, (_, i) => `<line x1="${x}" y1="${y + i * gap}" x2="${x + w * (i % 3 === 2 ? .6 : 1)}" y2="${y + i * gap}" ${INK} stroke-width="1.6"/>`).join("");
function miniBars(x, y, w, h, seed) { const r = rng(seed); let o = "", xx = x; while (xx < x + w) { const bw = r() > .5 ? 2 : 4; if (r() > .35) o += `<rect x="${xx}" y="${y}" width="${bw}" height="${h}" fill="#1d1d1b"/>`; xx += bw + 2; } return o; }
const ILL = [
  // chunk: one listing cut into 3, header highlighted on every piece
  `<rect x="50" y="6" width="80" height="138" fill="#fff" ${INK}/>` +
  [10, 55, 100].map(y => `<rect x="56" y="${y}" width="56" height="9" fill="#FFE14D"/>` + lines(56, y + 18, 2, 60)).join("") +
  `<line x1="38" y1="49" x2="142" y2="49" stroke="#D63A2A" stroke-width="2" stroke-dasharray="6 5"/><line x1="38" y1="94" x2="142" y2="94" stroke="#D63A2A" stroke-width="2" stroke-dasharray="6 5"/>` +
  `<text x="14" y="55" font-family="Mono" font-size="18" fill="#D63A2A">✂</text><text x="14" y="100" font-family="Mono" font-size="18" fill="#D63A2A">✂</text>`,
  // embed: chunk becomes a barcode of 384 numbers
  `<rect x="18" y="14" width="144" height="88" fill="#fff" ${INK}/>` + miniBars(28, 24, 124, 56, 384) + `<text x="90" y="96" text-anchor="middle" font-family="Mono" font-size="11" fill="#1d1d1b">0.031 −0.118 0.072 …</text><text x="90" y="128" text-anchor="middle" font-family="Mono" font-size="13" fill="#86837b">384 numbers</text>`,
  // store: a filing drawer of barcodes
  `<rect x="34" y="10" width="112" height="128" rx="4" fill="#fff" ${INK}/>` + [16, 58, 100].map((y, i) => `<rect x="42" y="${y}" width="96" height="34" rx="2" ${INK}/>` + miniBars(50, y + 7, 58, 20, 11 + i) + `<line x1="116" y1="${y + 17}" x2="130" y2="${y + 17}" ${INK} stroke-width="3"/>`).join("") + `<text x="90" y="148" text-anchor="middle" font-family="Mono" font-size="12" fill="#86837b">FAISS · 5,619</text>`,
  // retrieve: 40 candidates narrowed to 5 products
  Array.from({ length: 40 }, (_, i) => `<rect x="${12 + (i % 5) * 12}" y="${14 + Math.floor(i / 5) * 14}" width="8" height="8" fill="${i % 9 === 0 ? "#1d1d1b" : "#c9c6bd"}"/>`).join("") +
  `<path d="M78 66 L104 66" ${INK}/><path d="M98 60 L105 66 L98 72" ${INK}/>` +
  Array.from({ length: 5 }, (_, i) => `<rect x="116" y="${18 + i * 24}" width="50" height="16" fill="${i === 0 ? "#FFE14D" : "#fff"}" ${INK} stroke-width="1.6"/>`).join("") + `<text x="40" y="140" text-anchor="middle" font-family="Mono" font-size="11" fill="#86837b">40</text><text x="141" y="140" text-anchor="middle" font-family="Mono" font-size="11" fill="#86837b">5</text>`,
  // gate: similarity gauge, red zone below 0.60
  `<path d="M24 112 A66 66 0 0 1 156 112" ${INK} stroke-width="10" stroke="#e7e4dc"/>` +
  `<path d="M24 112 A66 66 0 0 1 110 49" fill="none" stroke="#D63A2A" stroke-width="10" opacity=".8"/>` +
  `<line x1="90" y1="112" x2="129" y2="62" stroke="#1d1d1b" stroke-width="3" stroke-linecap="round"/><circle cx="90" cy="112" r="6" fill="#1d1d1b"/>` +
  `<text x="112" y="38" font-family="Mono" font-size="12" fill="#D63A2A">0.60</text><text x="90" y="140" text-anchor="middle" font-family="Mono" font-size="12" fill="#86837b">below = decline</text>`,
  // generate: answer lines with citations
  `<rect x="14" y="16" width="152" height="112" rx="10" fill="#fff" ${INK}/>` +
  [34, 60, 86].map((y, i) => `<line x1="28" y1="${y}" x2="${112 - i * 14}" y2="${y}" ${INK} stroke-width="1.8"/><rect x="${120 - i * 14}" y="${y - 9}" width="26" height="17" fill="#FFE14D"/><text x="${133 - i * 14}" y="${y + 4}" text-anchor="middle" font-family="Mono" font-size="12" font-weight="600" fill="#3346B8">[${i + 1}]</text>`).join("") +
  `<text x="90" y="116" text-anchor="middle" font-family="Mono" font-size="11" fill="#86837b">or NOT_IN_DATA</text>`,
];
const ill = (i, cls = "ill") => `<svg class="${cls}" data-share="st${i}" viewBox="0 0 180 150" aria-hidden="true">${ILL[i]}</svg>`;

const STEPS = [["Chunk", "800 chars, 120 overlap. Product header on every chunk."], ["Embed", "bge-small-en-v1.5 turns each chunk into 384 numbers, locally."], ["Store", "FAISS index. Cosine similarity, exact search."], ["Retrieve", "Top 40 chunks → best 5 products. Price filter from the question."], ["Gate", "Best match below 0.60 → decline. No LLM call."], ["Generate", "Gemini answers only from the 5 sources and cites [n]."]];
$("#tks").innerHTML = STEPS.map(([h, p], i) => `<div class="paper tk" style="left:${96 + i * 238.4}px;transform:rotate(${[-1.2, .8, -.6, 1.1, -.9, .7][i]}deg)"><div class="n">0${i + 1}</div>${ill(i)}<h3 style="${i === 4 ? "color:#D63A2A" : ""}">${h}</h3><p>${esc(p)}</p></div>`).join("");

const CH = [["Header on every chunk", "fixed 256-token chunks", "Every chunk knows its product, so every answer traces back to a listing."], ["bge-small-en-v1.5", "MiniLM · OpenAI", "Free, runs on our machine, stronger than MiniLM on the MTEB retrieval benchmark."], ["FAISS exact search", "Chroma · HNSW", "5,619 vectors: exact search in milliseconds, no database server."], ["5 different products", "top-5 raw chunks", "Dedupe the top 40 by product, so you get five real options."], ["Gate + NOT_IN_DATA", "prompt-only refusal", "The gate is free and predictable; the prompt catches the tricky ones."], ["Gemini flash + fallback", "one paid model", "Free tier; flash-lite on rate limits keeps the demo up. Default temperature."]];
$("#rows").innerHTML = CH.map(([o, a, w], i) => `<div class="r">${ill(i, "")}<span class="ours"><span class="hl">${esc(o)}</span></span><span class="alt">${esc(a)}</span><span class="why">${esc(w)}</span></div>`).join("");

const CATS = [["Wearable Technology", 130], ["Computers & Accessories", 130], ["Portable Audio & Video", 130], ["Headphones & Earbuds", 130], ["Accessories & Supplies", 130], ["eBook Readers", 130], ["Camera & Photo", 130], ["Television & Video", 130], ["Car & Vehicle Electronics", 130], ["Security & Surveillance", 130], ["GPS & Finders", 130], ["Home Audio", 130], ["Power Accessories", 130], ["Batteries & Chargers", 78], ["Video Projectors", 72], ["Vehicle Electronics Acc.", 42]];
$("#cats").innerHTML = `<div class="row f" style="font-size:12px;margin-bottom:6px"><span>BY CATEGORY · 16</span><span>PRODUCTS</span></div>` + CATS.map(([c, n]) => `<div class="row cat"><span>${esc(c)}</span><span><span class="blk" style="letter-spacing:-1px">${"█".repeat(Math.round(n / 13))}</span> ${n}</span></div>`).join("");

const SH = [["v1", "naive", "You are a helpful assistant. Use the context below to answer the user's question.", "65%", "Never refused.<br>Chatted about Delhi weather!", "BAD Qs DECLINED  0/9<br>ANSWERS CITED    31%"],
  ["v2", "grounded", "Answer using only the SOURCES. Cite sources like [1]. If the answer is not in the sources, reply NOT_IN_DATA.", "81%", "Declines work, but 5 answerable Qs refused", "BAD Qs DECLINED  9/9<br>GOOD Qs REFUSED  5/17"],
  ["v3", "strict rules", "v2 + six rules: no outside knowledge, cite every fact, “listed at”, 2–4 options, decline unstated facts, under 150 words.", "77%", "Too strict: refused 6 of 17 it could answer", "CITATIONS       100%<br>GOOD Qs REFUSED  6/17"],
  ["v4", "final", "v3 + answer the part the sources cover and say what's missing. Decline only when NO source is relevant.", "88%", "Answers what it can. Still says no. ✓", "BAD Qs DECLINED  9/9<br>CITATIONS       100%<br>PRICES GROUNDED 100%"]];
$("#sheets").innerHTML = SH.map(([v, t, q, g, c, x], i) => `<div class="paper sheet" data-k="${i}" style="left:${96 + i * 357}px;transform:rotate(${[-2.2, 1.4, -1.1, 1.8][i]}deg)"><div class="v">${v}</div><div class="t">${t.toUpperCase()}</div><q>“${esc(q)}”</q><div class="stat" style="white-space:pre">${x}</div><div class="grade">${g}</div><div class="cm">${c}</div>${i === 3 ? `<div class="stamp blue" style="right:24px;bottom:96px;transform:rotate(-6deg)">Final</div>` : ""}</div>`).join("");

const TY = [["spec lookup (5)", 80], ["recommendation (7)", 86], ["comparison (3)", 100], ["casual paraphrase (2)", 50], ["out of scope (4)", 100], ["in-domain, not in data (3)", 100], ["hallucination bait (2)", 100]];
$("#types").insertAdjacentHTML("beforeend", TY.map(([t, v]) => `<div class="tr ${v < 70 ? "low" : ""}"><span class="t">${t}</span><span class="b"><i style="width:${v}%"></i></span><span>${v}%</span></div>`).join(""));

const IT = [["Prompt v3 refused 6 of 17 answerable questions", "v4: answer what the sources cover (77% → 88%)"],
  ["“Cheap AA batteries”, “power banks” declined", "search pulled chargers + adapters → hybrid BM25 + vectors"],
  ["On-ear JBL Tune 510BT listed as “earbuds”", "add a product-type filter"],
  ["“Ring doorbell resolution” marked as a failure", "our label was wrong: no Ring in the data, so declining was right"]];
$("#items").innerHTML = IT.map(([w, f], i) => `<div class="it"><span class="w">${esc(w)}<svg class="pen" width="10" height="30"><path pathLength="1" d=""/></svg></span><div class="fx" style="${i === 3 ? "color:#3346B8" : ""}">→ ${esc(f)}</div></div>`).join("");

// ---------- stage + state ----------
const S = $$(".s"), stage = $("#stage");
let k = 1, cur = -1, step = 0, busy = null;
function fit() { k = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.translate = `${-800 * k}px ${-450 * k}px`; stage.style.transform = `scale(${k})`; }
addEventListener("resize", fit); fit();

// pen strikes sized to their text (needs layout, so after fonts)
function sizeStrikes() {
  $$("#items .w").forEach((w) => {
    const svg = $("svg", w), W = w.offsetWidth + 8;
    svg.setAttribute("width", W); svg.setAttribute("height", 30); svg.style.top = "2px";
    $("path", svg).setAttribute("d", `M2 17 C ${W * .3} 11, ${W * .6} 21, ${W - 2} 13`);
  });
}

// ---------- per-slide choreography ----------
const rise = (s, d = 0) => G.fromTo($$("[data-a=rise]", s), { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: .8, stagger: .08, ease: "power3.out", delay: d });
const sweep = (el, d = 0, dur = .55) => G.fromTo(el, { "--h": 0 }, { "--h": 1, duration: dur, ease: "power2.inOut", delay: d });
const write = (el, d = 0, dur = .7) => G.fromTo(el, { clipPath: "inset(-20% 100% -20% 0)", opacity: 1 }, { clipPath: "inset(-20% 0% -20% 0)", duration: dur, ease: "power1.inOut", delay: d });
const draw = (paths, d = 0, dur = .45) => G.fromTo(paths, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: dur, stagger: .18, ease: "power2.in", delay: d });
const thud = (el, d = 0) => G.fromTo(el, { scale: 1.9, opacity: 0 }, { scale: 1, opacity: .9, duration: .32, ease: "back.out(2.2)", delay: d });
const printOut = (el, d = 0, dur = 2.4) => G.fromTo(el, { y: () => -el.offsetHeight - 10 }, { y: 0, duration: dur, delay: d, ease: "steps(26)" });

const ENTER = {
  s1(s) { rise(s, .1); G.from("#s1 h1", { opacity: 0, y: 40, duration: 1, ease: "power3.out" }); printOut($("#r1"), .5, 2.8); sweep($("#s1 .hl"), 1.4, .7); },
  s2(s, st) {
    const cutDone = st >= 2;
    G.set(["#listing", "#rprice"], { opacity: cutDone ? 1 : 0 }); G.set(["#chat", "#gprice"], { opacity: cutDone ? 0 : 1 });
    G.set("#strike", { opacity: cutDone ? 0 : 1 }); G.set("#guess", { opacity: 0 }); G.set($$("#strike path"), { strokeDasharray: 1, strokeDashoffset: st >= 1 ? 0 : 1 });
    G.set($$("#score > div"), { opacity: cutDone ? 1 : 0 }); G.set("#rprice .hl", { "--h": cutDone ? 1 : 0 }); G.set("#listing .stamp", { opacity: cutDone ? .9 : 0 });
    if (st === 0) { G.fromTo(["#chat", "#gprice"], { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .8, ease: "power3.out", stagger: .1 }); G.from("#s2 .hd, #s2 .body, #s2 .lbl", { opacity: 0, y: 20, duration: .7, stagger: .06 }); }
    if (st === 1) G.set("#guess", { opacity: 1, clipPath: "inset(0 0 0 0)" });
  },
  s3(s) { G.fromTo("#r3", { clipPath: "inset(0 0 100% 0)" }, { clipPath: "inset(0 0 -10% 0)", duration: 1.4, ease: "steps(18)" }); G.from($$("#r3 .ln"), { opacity: 0, duration: .01, stagger: .12, delay: .1 }); sweep($("#r3 .hl"), 1.5);
    G.from("#cats", { x: 40, opacity: 0, duration: .8, delay: .3, ease: "power3.out" }); G.fromTo($$("#cats .blk"), { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: .6, stagger: .05, delay: .6 }); },
  s4(s) { G.fromTo("#conv", { scaleX: 0, transformOrigin: "left" }, { scaleX: 1, duration: 1.2, ease: "power2.inOut" }); G.from($$("#s4 .tk"), { y: 60, opacity: 0, duration: .7, stagger: .22, ease: "power3.out", delay: .15 }); rise(s, 1.6); },
  s5(s) { G.from($$("#ledger .r"), { opacity: 0, x: -16, duration: .5, stagger: .1, delay: .2 }); $$("#ledger .hl").forEach((h, i) => sweep(h, .6 + i * .12, .4)); G.from("#ledger", { opacity: 0, duration: .4 }); },
  s6(s, st) { $$(".sheet").forEach((el, i) => { G.set(el, { opacity: i <= st ? 1 : 0 }); }); const el = $$(".sheet")[st]; if (el) sheetIn(el); },
  s7(s) { printOut($("#r7"), .2, 2.6); G.set("#c3", { backgroundColor: "rgba(255,225,77,0)" }); G.to("#c3", { backgroundColor: "rgba(255,225,77,1)", duration: .3, delay: 3.1 });
    G.fromTo("#src3", { scaleY: 0, opacity: 0, rotate: -2 }, { scaleY: 1, opacity: 1, rotate: -1.5, duration: .7, ease: "power3.out", delay: 3.4 }); rise(s, .4); },
  s8(s) { G.from("#card", { y: 40, opacity: 0, duration: .8, ease: "power3.out" });
    $$("#card .num").forEach((n, i) => { const t = n.textContent, v = parseInt(t), o = { v: 0 }, tgt = n.querySelector(".hl") || n; G.to(o, { v, duration: 1.1, delay: .3 + i * .12, ease: "power2.out", onUpdate: () => { tgt.textContent = Math.round(o.v) + "%"; } }); });
    $$("#card .hl").forEach((h, i) => sweep(h, 1.4 + i * .15, .4));
    G.fromTo($$(".tr .b i"), { scaleX: 0 }, { scaleX: 1, duration: .9, stagger: .08, ease: "power3.out", delay: .5 });
    G.set("#fix88", { opacity: 0 }); write($("#fix88"), 2.2, .9); },
  s9(s) { const its = $$(".it"); G.from(its, { opacity: 0, y: 14, stagger: .15, duration: .45, delay: .2 });
    its.forEach((it, i) => { draw($$(".w path", it), .7 + i * .55, .35); G.set($(".fx", it), { opacity: 0 }); write($(".fx", it), .95 + i * .55, .55); });
    thud($("#retst"), 3.2); },
  s10(s) { G.from("#s10 h2, #s10 .body, #s10 .lbl, #s10 .k", { y: 24, opacity: 0, duration: .8, stagger: .07, ease: "power3.out" }); sweep($("#r10 .hl"), 1.2); },
  s11(s) { const ig = $("#ig"); if (!ig.firstChild) ig.innerHTML = `<iframe src="${ig.dataset.src}" title="Thank-you clip on Instagram" loading="lazy" allowfullscreen></iframe>`;
    G.from("#s11 h1", { y: 50, opacity: 0, duration: 1, ease: "power3.out" }); G.from("#ig", { y: 60, rotate: 2, opacity: 0, duration: 1, ease: "power3.out", delay: .2 }); },
  s12(s) { G.from($$("img", s), { opacity: 0, y: 20, duration: .6 }); }, s13(s) { G.from($$("img", s), { opacity: 0, y: 20, duration: .6 }); },
};
function sheetIn(el) { G.fromTo(el, { y: 90, opacity: 0 }, { y: 0, opacity: 1, duration: .7, ease: "power3.out" }); G.set([$(".grade", el), $(".cm", el)], { opacity: 0 }); write($(".grade", el), .55, .5); write($(".cm", el), .9, .8); const st = $(".stamp", el); if (st) thud(st, 1.7); }

// steps inside a slide (no slide change)
const STEP = {
  s2(st) {
    if (st === 1) { G.set("#guess", { opacity: 0 }); draw($$("#strike path"), 0, .32); write($("#guess"), .5, .5); }
    if (st === 2) { // match cut: no dissolve, the price lands on the same coordinates
      G.set(["#chat", "#gprice", "#strike", "#guess"], { opacity: 0 }); G.set(["#listing", "#rprice"], { opacity: 1 });
      sweep($("#rprice .hl"), .35, .5); thud($("#listing .stamp"), 1.0); G.fromTo($$("#score > div"), { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .6, stagger: .2, delay: 1.3, ease: "power3.out" });
    }
  },
  s6(st) { const el = $$(".sheet")[st]; G.set(el, { opacity: 1 }); sheetIn(el); },
};

function go(i, st = 0, opts = {}) {
  i = Math.max(0, Math.min(S.length - 1, i));
  const old = S[cur], next = S[i];
  if (i === cur) return;
  // FLIP: remember shared elements on the outgoing slide
  const shared = {};
  if (old && !opts.instant) $$("[data-share]", old).forEach((el) => { shared[el.dataset.share] = el.getBoundingClientRect(); });
  if (old) { G.killTweensOf($$("*", old)); G.to(old, { opacity: 0, duration: .35, onComplete: () => { old.classList.remove("on"); G.set(old, { opacity: 1 }); } }); }
  cur = i; step = st;
  next.classList.add("on"); G.set(next, { opacity: 1 });
  $$("*", next).forEach((e) => { e.style.removeProperty("opacity"); });
  G.set($$("[data-a=rise]", next), { clearProps: "transform,opacity" });
  const tl = ENTER[next.id]; if (tl) tl(next, st);
  if (opts.instant) G.globalTimeline.getChildren(true, true, false).forEach((t) => { const tg = t.targets ? t.targets() : []; if (tg.some((x) => next.contains(x) || x === next)) t.progress(1); });
  $$("[data-share]", next).forEach((el) => {
    const a = shared[el.dataset.share]; if (!a) return;
    const b = el.getBoundingClientRect(); if (!b.width) return;
    G.fromTo(el, { x: (a.left - b.left) / k, y: (a.top - b.top) / k, scaleX: a.width / b.width, scaleY: a.height / b.height, transformOrigin: "0 0" }, { x: 0, y: 0, scaleX: 1, scaleY: 1, duration: 1.05, ease: "power3.inOut", overwrite: "auto" });
  });
  const who = next.dataset.who; $("#cash").textContent = who; $("#cash").style.display = who ? "" : "none";
  $("#pg").textContent = i < 10 ? `${i + 1} / 10` : i === 10 ? "" : "backup";
  $("#prog").style.width = Math.min(i, 9) / 9 * 100 + "%";
  $("#notes").textContent = (window.NOTES || [])[i] || "";
  try { history.replaceState(null, "", "#s" + (i + 1)); } catch (e) {}
}
function next() { const s = S[cur], n = +(s.dataset.steps || 0); if (step < n) { step++; STEP[s.id](step); } else if (cur < S.length - 1) go(cur + 1); }
function prev() { const s = S[cur]; if (cur > 0) { const p = S[cur - 1]; go(cur - 1, +(p.dataset.steps || 0), { instant: true }); } }

let typed = "";
addEventListener("keydown", (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const key = e.key;
  if (["ArrowRight", "PageDown", " ", "ArrowDown"].includes(key)) { e.preventDefault(); next(); }
  else if (["ArrowLeft", "PageUp", "ArrowUp", "Backspace"].includes(key)) { e.preventDefault(); prev(); }
  else if (key === "Enter") { if (typed) { go(+typed - 1); typed = ""; } else next(); }
  else if (/^[0-9]$/.test(key)) typed = (typed + key).slice(-2);
  else if (key === "n" || key === "N") $("#notes").classList.toggle("show");
  else if (key === "Escape") $("#notes").classList.remove("show");
  else if (key === "f" || key === "F") fs();
  else if (key === "b" || key === "B") go(11);
  else if (key === "t" || key === "T") go(10);
  else if (key === "Home") go(0); else if (key === "End") go(9);
});
function fs() { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {}); } catch (e) {} }
$("#bn").onclick = next; $("#bp").onclick = prev; $("#bfs").onclick = fs; $("#bnt").onclick = () => $("#notes").classList.toggle("show");
stage.addEventListener("click", (e) => { if (e.target.closest("a,button,iframe,#ig")) return; next(); });
let tx = 0; addEventListener("touchstart", (e) => { tx = e.touches[0].clientX; }, { passive: true });
addEventListener("touchend", (e) => { const d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 50) d < 0 ? next() : prev(); });
let mvT; addEventListener("pointermove", () => { document.body.classList.add("mv"); clearTimeout(mvT); mvT = setTimeout(() => document.body.classList.remove("mv"), 2000); });

const start = () => { sizeStrikes(); const h = parseInt((location.hash || "").replace("#s", "")); go(h > 0 ? h - 1 : 0); };
(document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(start);
}
