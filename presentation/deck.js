{
const $ = (q, r = document) => r.querySelector(q);
const $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const G = window.gsap;
if (matchMedia("(prefers-reduced-motion: reduce)").matches && G) G.globalTimeline.timeScale(20);
const RIB = ["#7daba5", "#b77e9b", "#bd8063", "#c5ad71"];

// ---------- spectrum ribbon: 8 bowed bands, ~70px tall ----------
function ribbon(svg, sag = 9, w = 1600) {
  let out = "";
  for (let i = 0; i < 8; i++) {
    const y = 8 + i * 9;
    out += `<path d="M-10 ${y} C ${w * .33} ${y + sag}, ${w * .66} ${y + sag}, ${w + 10} ${y}" stroke="${RIB[i % 4]}" stroke-width="7" fill="none" pathLength="1"/>`;
  }
  svg.innerHTML = out;
}
$$("svg.ribbon").forEach((s) => ribbon(s));

// ---------- optical curtain: warped ivory/charcoal stripes over blue ----------
const curEl = $("#curtain"); let curT = 0, curOn = false;
function curtain(t) {
  const W = 1600, n = 120, dx = W / n, ys = [];
  for (let y = -10; y <= 560; y += 14) ys.push(y);
  const edge = (k, y) => k * dx + 26 * Math.sin(y / 120 + k * .11 + t) + 14 * Math.sin(y / 47 - k * .045 + t * 1.6) * (0.4 + .6 * Math.sin(k * .07));
  const bottom = (x) => 455 + 34 * Math.sin(x / 170 + t * .5) + 18 * Math.sin(x / 61);
  let out = "";
  for (let k = -2; k < n + 2; k += 2) {
    const L = ys.map((y) => [edge(k, y), y]), R = ys.map((y) => [edge(k + 1, y), y]).reverse();
    const pts = L.concat(R).map(([x, y]) => [x, Math.min(y, bottom(x))]);
    out += `<polygon points="${pts.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="#ece8d2"/>`;
  }
  curEl.innerHTML = `<rect width="1600" height="560" fill="#34362f" clip-path="url(#cb)"/><clipPath id="cb"><path d="${Array.from({ length: 81 }, (_, i) => { const x = i * 20; return (i ? "L" : "M") + x + " " + bottom(x).toFixed(1); }).join(" ")} L1600 -20 L0 -20 Z"/></clipPath>` + out;
}
curtain(0);
(function loop() { if (curOn) { curT += 0.004; curtain(curT); } requestAnimationFrame(loop); })();

// ---------- content ----------
$("#funnel").innerHTML = [["264,097", "listings streamed from the Amazon Reviews 2023 electronics file"], ["21,174", "had a title, features, a price and at least 300 ratings"], ["1,882", "kept: the most-rated 130 in each of 16 categories"], ["5,619", "chunks embedded for search, about three per product"]]
  .map(([n, l], i) => `<div data-a style="display:grid;grid-template-columns:200px minmax(0,1fr);gap:22px;align-items:baseline;padding:12px 0;border-top:1px solid rgba(236,232,210,.18)"><span style="font-size:${i === 2 ? 60 : 46}px;line-height:1;color:${i === 2 ? "var(--gold)" : "var(--text)"}">${n}</span><span style="font-size:21px;color:#d9d5c8">${esc(l)}</span></div>`).join("");

const ST = [["Chunk", "800 characters, 120 overlap, the product's header on every chunk."], ["Embed", "bge-small-en-v1.5 turns each chunk into 384 numbers, on our machine."], ["Store", "A FAISS index, searched by cosine similarity."], ["Retrieve", "Top 40 chunks, narrowed to the best 5 products; price filters from the question."], ["Gate", "If the best match is below 0.60, decline. The LLM is never called."], ["Generate", "Gemini answers only from those 5 sources and cites [n]."]];
const PR = ["chunk", "embed", "store", "retrieve", "gate", "generate"];
$("#stations").innerHTML = ST.map(([h, p], i) => `<div class="st"><img class="prop" src="a/p_${PR[i]}.webp" alt=""><div style="font-size:19px;font-style:italic;color:#6f6c5f">${["one", "two", "three", "four", "five", "six"][i]}</div><div style="font-size:38px;line-height:1.1;margin:2px 0 0;${i === 4 ? "color:#8a3b2c" : ""}">${h}</div><div class="dot" style="width:16px;height:16px;border-radius:50%;background:var(--ink);margin:42px 0 0 2px;box-shadow:0 0 0 5px var(--ivory)"></div><p style="margin:44px 0 0;font-size:21px;line-height:1.42">${esc(p)}</p></div>`).join("");

const CH = [["A header on every chunk", "fixed 256-token chunks", "every chunk knows its product, so every answer traces back to a listing"], ["bge-small-en-v1.5", "MiniLM, OpenAI embeddings", "free, runs on our machine, stronger than MiniLM on the MTEB retrieval benchmark"], ["FAISS exact search", "Chroma, an HNSW index", "5,619 vectors: milliseconds, and no database server"], ["Five different products", "the top five raw chunks", "we dedupe the top 40 by product, so you get real options"], ["A gate, then NOT_IN_DATA", "refusal by prompt alone", "the gate is free and predictable; the prompt catches the tricky ones"], ["Gemini flash, with a fallback", "one paid model", "free tier; flash-lite on rate limits keeps the demo up; default temperature"]];
$("#ledger").innerHTML = `<div style="display:grid;grid-template-columns:420px 360px minmax(0,1fr);gap:30px;font-size:18px;font-style:italic;color:#6f6c5f;padding-bottom:10px;border-bottom:1.5px solid var(--ink)"><span>We chose</span><span>instead of</span><span>because</span></div>` +
  CH.map(([a, b, c]) => `<div data-a style="display:grid;grid-template-columns:420px 360px minmax(0,1fr);gap:30px;align-items:baseline;padding:13px 0;border-bottom:1px solid rgba(52,54,47,.25)"><span style="font-size:27px">${esc(a)}</span><span style="font-size:21px;color:#7a776a;font-style:italic">${esc(b)}</span><span style="font-size:21px;line-height:1.4">${esc(c)}</span></div>`).join("");

const VS = [["v1", "naive", "65%", "“Use the context below.” Never refused; it chatted about Delhi weather."], ["v2", "grounded", "81%", "Only the sources, cite them, else NOT_IN_DATA. Declines work; 5 good questions refused."], ["v3", "strict rules", "77%", "Six rules on top. Too strict: refused 6 of 17 it could answer."], ["v4", "final", "88%", "Answer the part you can; refuse only when nothing is relevant. 9 of 9 bad questions still declined."]];
$("#vers").innerHTML = VS.map(([v, t, p, d], i) => `<div class="ver"><div style="font-size:20px;font-style:italic;color:#c9c3ea">${v} · ${t}</div><div class="num" style="font-size:84px;margin:8px 0 12px;color:${i === 3 ? "var(--gold)" : i === 0 ? "#e09a86" : "var(--text)"}">${p}</div><p style="margin:0;font-size:20px;line-height:1.42;color:#e4e0f4">${esc(d)}</p></div>`).join("");

const QS = [["Which wireless earbuds under $50 have the best rating?", "a budget filter and a cited answer"], ["Compare Kindle e-readers in the catalogue.", "a comparison, cited the same way"], ["What is the price of the iPhone 17 Pro in India?", "not in our data, so it should decline"]];
$("#qs").innerHTML = QS.map(([q, h], i) => `<li data-a style="display:grid;grid-template-columns:44px minmax(0,1fr);margin-bottom:22px"><span style="font-size:30px;line-height:1.1;color:${i === 2 ? "#e09a86" : "var(--gold)"}">${i + 1}</span><span><span style="font-size:26px;line-height:1.3">${esc(q)}</span><br><i class="small" style="${i === 2 ? "color:#e09a86" : ""}">${esc(h)}</i></span></li>`).join("");

const SS = [["94%", "found the right product type in the top 5 (hit@5)"], ["88%", "made the right call, answer or decline", "92% after fixing one wrong test label"], ["100%", "of off-topic and trick questions declined"], ["100%", "of answers carried valid [n] citations"]];
$("#stats").innerHTML = SS.map(([n, l, x], i) => `<div data-a><div class="num count" data-v="${parseInt(n)}" style="font-size:92px;color:${i > 1 ? "var(--gold)" : "var(--text)"}">${n}</div><p style="margin:10px 0 0;font-size:21px;color:#d9d5c8">${esc(l)}</p>${x ? `<p style="margin:4px 0 0;font-size:18px;font-style:italic;color:var(--teal)">${esc(x)}</p>` : ""}</div>`).join("");

const ER = [["Prompt v3 refused 6 of 17 answerable questions.", "Prompt v4 answers the part the sources cover: 77% → 88%."], ["“Cheap AA batteries” and “power banks” were declined.", "Search pulled chargers and adapters. Fix: hybrid BM25 + vector search."], ["The on-ear JBL Tune 510BT was listed as “earbuds”.", "Fix: a product-type filter on retrieval."], ["“Ring doorbell resolution” was marked a failure.", "Our label was wrong: there's no Ring in the data, so declining was right."]];
$("#errs").innerHTML = ER.map(([f, x], i) => `<div class="er" style="padding:14px 0 16px;border-bottom:1px solid rgba(52,54,47,.25)"><div style="position:relative;display:inline-block;font-size:28px;line-height:1.3">${esc(f)}<i class="strike" style="position:absolute;left:-4px;right:-4px;top:54%;height:2.5px;background:${i === 3 ? "#7a776a" : "var(--red)"};transform-origin:left"></i></div><div class="fx" style="font-size:24px;font-style:italic;color:var(--blue);margin-top:4px">${esc(x)}</div></div>`).join("") +
  `<p data-a style="margin:22px 0 0;font-size:24px;font-style:italic">Both real failures were retrieval, not the LLM.</p>`;

// ---------- stage + choreography ----------
const S = $$(".s"), stage = $("#stage");
let k = 1, cur = -1, step = 0;
function fit() { k = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.translate = `${-800 * k}px ${-450 * k}px`; stage.style.transform = `scale(${k})`; }
addEventListener("resize", fit); fit();

const textIn = (s, d = .25) => G.fromTo($$("[data-a]", s), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 1.1, stagger: .09, ease: "power2.out", delay: d });
const settle = (el, from = 1.06, dur = 2.2) => G.fromTo(el, { scale: from }, { scale: 1, duration: dur, ease: "power2.out", transformOrigin: "60% 70%" });
const objIn = (el, d = 0) => G.fromTo(el, { opacity: 0, y: 30, filter: "brightness(.2) blur(6px)" }, { opacity: 1, y: 0, filter: "brightness(1) blur(0px)", duration: 1.6, ease: "power2.out", delay: d, clearProps: "filter" });
const drawRib = (svg, d = 0) => G.fromTo($$("path", svg), { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.6, stagger: .05, ease: "power2.inOut", delay: d });

const ENTER = {
  s1(s) { const o = $(".obj", s); objIn(o, .1); G.fromTo($(".pool", s), { opacity: 0 }, { opacity: 1, duration: 2.4, delay: .4 }); textIn(s, .9); },
  s2(s, st, shared) {
    G.set("#scr-struck", { opacity: st === 1 ? 1 : 0 }); G.set("#scr-proof", { opacity: st >= 2 ? 1 : 0 });
    G.set($$("#tally > *"), { opacity: st >= 2 ? 1 : 0 });
    if (!shared) objIn($(".obj", s)); textIn($(".copy", s), .5);
  },
  s3(s) { settle($("#world"), 1.14, 3.2); textIn(s, .5); },
  s4(s, st, shared) { textIn(s, .2); if (!shared) drawRib($("#rib4"), .3); G.from($$("#stations .st"), { opacity: 0, y: 20, duration: .9, stagger: .18, delay: .7, ease: "power2.out" }); G.from($$("#stations .dot"), { scale: 0, duration: .5, stagger: .18, delay: 1.0, ease: "back.out(3)" }); },
  s5(s, st, shared) { textIn(s, .2); if (!shared) drawRib($("#rib5")); },
  s6(s, st) { curOn = true; G.fromTo("#curtain", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 1.8, ease: "power2.out" }); textIn($(".copy", s), .3);
    $$(".ver").forEach((v, i) => G.set(v, { opacity: i <= st ? 1 : 0 })); const v = $$(".ver")[st]; if (v) verIn(v, 1.0); },
  s7(s) { objIn($(".obj", s), .1); textIn(s, .6); },
  s8(s) { settle($("#aisle"), 1.12, 3.4); textIn(s, .5); countUp(s, 1.4); },
  s9(s) { textIn(s, .2); G.from($$(".er", s), { opacity: 0, y: 16, duration: .7, stagger: .25, delay: .5 });
    $$(".er", s).forEach((e, i) => { G.fromTo($(".strike", e), { scaleX: 0 }, { scaleX: 1, duration: .45, ease: "power2.in", delay: 1.1 + i * .5 }); G.fromTo($(".fx", e), { opacity: 0, x: -10 }, { opacity: 1, x: 0, duration: .6, delay: 1.45 + i * .5 }); });
    drawRib($("#rib9"), .6); },
  s10(s) { objIn($(".obj", s), .2); G.fromTo($(".pool", s), { opacity: 0 }, { opacity: 1, duration: 2.4, delay: .5 }); textIn(s, .7); },
  s11(s) { const ig = $("#ig"); if (!ig.firstChild) ig.innerHTML = `<iframe src="${ig.dataset.src}" title="Thank-you clip on Instagram" loading="lazy" allowfullscreen></iframe>`;
    textIn(s, .2); drawRib($("#rib11"), .4); G.from("#ig", { opacity: 0, y: 30, duration: 1.4, delay: .5, ease: "power2.out" }); },
  s12(s) { G.from($$("img", s), { opacity: 0, duration: .6 }); }, s13(s) { G.from($$("img", s), { opacity: 0, duration: .6 }); },
};
function verIn(v, d = 0) { G.fromTo(v, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 1, ease: "power2.out", delay: d }); }
function countUp(s, d) { $$(".count", s).forEach((n, i) => { const v = +n.dataset.v, o = { v: 0 }; G.to(o, { v, duration: 1.4, delay: d + i * .15, ease: "power2.out", onUpdate: () => { n.textContent = Math.round(o.v) + "%"; } }); }); }

const STEP = {
  s2(st) {
    if (st === 1) G.set("#scr-struck", { opacity: 1 }); // the guess gets crossed out on screen
    if (st === 2) { // match cut: same object, same coordinates, the price changes
      G.set("#scr-struck", { opacity: 0 }); G.set("#scr-proof", { opacity: 1 });
      G.fromTo($$("#tally > *"), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: .9, stagger: .15, delay: .5, ease: "power2.out" });
    }
  },
  s6(st) { const v = $$(".ver")[st]; verIn(v); },
};

function go(i, st = 0, opts = {}) {
  i = Math.max(0, Math.min(S.length - 1, i));
  if (i === cur) return;
  const old = S[cur], next = S[i], shared = {};
  if (old && !opts.instant) $$("[data-share]", old).forEach((el) => { shared[el.dataset.share] = el.getBoundingClientRect(); });
  if (old) { G.killTweensOf($$("*", old)); G.to(old, { opacity: 0, duration: .6, ease: "power1.in", onComplete: () => { old.classList.remove("on"); G.set(old, { opacity: 1 }); } }); }
  curOn = next.id === "s6";
  cur = i; step = st;
  next.classList.add("on"); G.set(next, { opacity: 1, zIndex: 2 }); if (old) G.set(old, { zIndex: 1 });
  let hasShared = false;
  $$("[data-share]", next).forEach((el) => {
    const a = shared[el.dataset.share]; if (!a) return; hasShared = true;
    const b = el.getBoundingClientRect(); if (!b.width) return;
    G.fromTo(el, { x: (a.left - b.left) / k, y: (a.top - b.top) / k, scaleX: a.width / b.width, scaleY: a.height / b.height, transformOrigin: "0 0", opacity: 1 }, { x: 0, y: 0, scaleX: 1, scaleY: 1, duration: 1.5, ease: "power3.inOut" });
  });
  (ENTER[next.id] || (() => {}))(next, st, hasShared);
  if (opts.instant) G.globalTimeline.getChildren(true, true, false).forEach((t) => { const tg = t.targets ? t.targets() : []; if (tg.some((x) => x.nodeType === 1 && (next.contains(x) || x === next))) t.progress(1); });
  const who = next.dataset.who; const w = $("#who"); w.textContent = who; w.classList.toggle("ink", next.querySelector(".ivoryf") !== null); $("#vig").classList.toggle("soft", next.querySelector(".ivoryf") !== null);
  $("#pg").textContent = i < 10 ? `${i + 1} of 10` : i === 10 ? "" : "backup";
  $("#prog").style.width = Math.min(i, 9) / 9 * 100 + "%";
  $("#notes").textContent = (window.NOTES || [])[i] || "";
  try { history.replaceState(null, "", "#s" + (i + 1)); } catch (e) {}
}
function next() { const s = S[cur], n = +(s.dataset.steps || 0); if (step < n) { step++; STEP[s.id](step); } else if (cur < S.length - 1) go(cur + 1); }
function prev() { if (cur > 0) { const p = S[cur - 1]; go(cur - 1, +(p.dataset.steps || 0), { instant: true }); } }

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
const start = () => { const h = parseInt((location.hash || "").replace("#s", "")); go(h > 0 ? h - 1 : 0); };
// preload every scene so no slide fades in half-loaded
const ASSETS = ["crt_title", "crt_guess", "crt_struck", "crt_proof", "crt_demo", "crt_errors", "ensemble", "world", "aisle", "p_chunk", "p_embed", "p_store", "p_retrieve", "p_gate", "p_generate"].map((n) => `a/${n}.webp`).concat(["img/app_screenshot.webp", "img/app_decline.webp"]);
let done = 0;
const load = (src) => new Promise((res) => { const im = new Image(); im.onload = im.onerror = () => { done++; $("#bootbar").style.width = (done / ASSETS.length * 100) + "%"; (im.decode ? im.decode().catch(() => {}) : Promise.resolve()).then(res); }; im.src = src; });
Promise.race([Promise.all([...ASSETS.map(load), document.fonts ? document.fonts.ready : 0]), new Promise((r) => setTimeout(r, 9000))]).then(() => {
  start(); const b = $("#boot"); b.style.opacity = 0; setTimeout(() => b.remove(), 1100);
});
}
