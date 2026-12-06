{
const $ = (q, r = document) => r.querySelector(q);
const $$ = (q, r = document) => [...r.querySelectorAll(q)];
const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const G = window.gsap, RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
if (window.SplitText) G.registerPlugin(SplitText);
const stage = $("#stage");

// ---------- odometer: digits roll in columns ----------
function odo(el, text) {
  el.classList.add("odo"); el.innerHTML = "";
  [...text].forEach((ch) => {
    if (/\d/.test(ch)) {
      const c = document.createElement("span"); c.className = "col";
      c.innerHTML = "0123456789".split("").map((d) => `<span>${d}</span>`).join("");
      c.dataset.d = ch; el.appendChild(c);
    } else { const s = document.createElement("span"); s.textContent = ch; el.appendChild(s); }
  });
  return el;
}
function roll(el, text, { dur = 1.4, delay = 0, from } = {}) {
  if (from !== undefined || !el.classList.contains("odo")) odo(el, from ?? text);
  const cols = $$(".col", el), digits = [...text].filter((c) => /\d/.test(c));
  cols.forEach((c, i) => G.to($$("span", c), { yPercent: -100 * (+digits[i] || 0), duration: RM ? 0 : dur, delay: delay + i * .06, ease: "power4.out" }));
}
function zero(el, text) { odo(el, text); $$(".col", el).forEach((c) => G.set($$("span", c), { yPercent: 0 })); }
function settle(el, text) { odo(el, text); $$(".col", el).forEach((c) => G.set($$("span", c), { yPercent: -100 * +c.dataset.d })); }

// ---------- content ----------
const FN = [["264,097", "listings streamed from the Amazon Reviews 2023 electronics file", "card", ""], ["21,174", "have a title, features, a price and at least 300 ratings", "card", "−92%"], ["1,882", "kept: the 130 most-rated in each of 16 categories", "acid", "−91%"], ["5,619", "chunks embedded for search, about three per product", "stone", "×3"]];
$("#funnel").innerHTML = FN.map(([n, l, c, d], i) => `<div class="fr ${c}" style="top:${266 + i * 138}px;${c === "card" ? "border:1px solid var(--line)" : ""}"><div class="n" data-odo="${n}">${n}</div><div style="font-size:19px;font-weight:500;${c === "card" ? "color:#c9c9c5" : ""}">${esc(l)}</div>${d ? `<span class="m delta" style="${c === "card" ? "" : "color:#000"}">${d}</span>` : ""}</div>`).join("");
const CATS = [["Wearables", 130], ["Computers", 130], ["Portable audio", 130], ["Headphones", 130], ["Accessories", 130], ["E-readers", 130], ["Cameras", 130], ["TV & video", 130], ["Car electronics", 130], ["Security", 130], ["GPS & finders", 130], ["Home audio", 130], ["Power", 130], ["Batteries", 78], ["Projectors", 72], ["Vehicle acc.", 42]];
$("#cats").innerHTML = CATS.map(([c, n]) => `<div class="c"><i style="height:${n / 130 * 100}%"></i><span>${esc(c)}</span><b>${n}</b></div>`).join("");

const ST = [["Chunk", "800 chars, 120 overlap, the product's header on every chunk.", ""], ["Embed", "bge-small-en-v1.5: each chunk becomes 384 numbers, locally.", "384-d vector"], ["Store", "FAISS index, cosine similarity, exact search.", "5,619 vectors"], ["Retrieve", "Top 40 chunks → best 5 products; price filter from the question.", "filter < $50"], ["Gate", "Best match below 0.60 → decline, no LLM call.", "0.73 ≥ 0.60 · pass"], ["Generate", "Gemini answers only from the 5 sources and cites [n].", "[3] [4] [1] [5]"]];
const NX = (i) => 64 + i * 249;
$("#nodes").innerHTML = ST.map(([h, p, pop], i) => `<div class="node" style="left:${NX(i)}px"><div class="k">0${i + 1}</div><h3 data-share="st${i}">${h}</h3><p>${esc(p)}</p></div><div class="dot" style="left:${NX(i) + 106}px"></div>${pop ? `<div class="pop" style="left:${NX(i) + 8}px">${esc(pop)}</div>` : ""}`).join("");

const CH = [["Chunk", "Product header on every chunk", "fixed 256-token chunks", "Every chunk knows its product, so every answer traces back to a listing."], ["Embed", "bge-small-en-v1.5", "MiniLM · OpenAI", "Free, runs on our machine, stronger than MiniLM on the MTEB retrieval benchmark."], ["Store", "FAISS exact search", "Chroma · HNSW", "5,619 vectors: exact search in milliseconds, no database server."], ["Retrieve", "5 different products", "top-5 raw chunks", "Dedupe the top 40 by product, so you get five real options."], ["Gate", "Gate + NOT_IN_DATA", "prompt-only refusal", "The gate is free and predictable; the prompt catches the tricky ones."], ["Generate", "Gemini flash + fallback", "one paid model", "Free tier; flash-lite on rate limits keeps the demo up. Default temperature."]];
$("#rows").innerHTML = CH.map(([s, a, b, c], i) => `<div class="r" style="top:${300 + i * 84}px"><span class="nm" data-share="st${i}">${s}</span><span class="ch">${esc(a)}</span><span class="alt">${esc(b)}</span><span class="why">${esc(c)}</span></div>`).join("");

const VS = [["v1 · naive", 65, "red", "Never refused. Chatted about Delhi weather."], ["v2 · grounded", 81, "card", "Only the sources, cite, else NOT_IN_DATA. 5 good questions refused."], ["v3 · strict rules", 77, "card", "Too strict: refused 6 of 17 it could answer."], ["v4 · final", 88, "acid", "Answer what you can; refuse only when nothing is relevant. 9/9 bad questions declined."]];
$("#vers").innerHTML = VS.map(([v, p, c, n], i) => `<div class="vc" style="left:${64 + i * 372}px"><div class="bar ${c}" style="height:${p * 5.4}px;${c === "card" ? "border:1px solid var(--line)" : ""}"><div class="pct" data-odo="${p}%">${p}%</div><div class="nt" style="${c === "card" ? "color:#c9c9c5" : "color:#000;font-weight:500"}">${esc(n)}</div></div><div class="v">${v}</div></div>`).join("");

const SS = [["94%", "Right product type in the top 5 (hit@5)", "stone", ""], ["88%", "Right call: answer or decline", "mint", "92% after fixing one wrong test label"], ["100%", "Off-topic and trick questions declined", "acid", ""], ["100%", "Answers with valid [n] citations", "ink", ""]];
$("#stats").innerHTML = SS.map(([n, l, c, x], i) => `<div class="tile st8 ${c}" style="left:${64 + i * 373}px;${c === "ink" ? "border:1px solid var(--line)" : ""}"><div class="n" data-odo="${n}" style="${c === "ink" ? "color:var(--acid)" : ""}">${n}</div>${x ? `<div class="m" style="color:#000;margin-top:10px">${esc(x)}</div>` : ""}<div class="l">${esc(l)}</div></div>`).join("");
const TY = [["Spec lookup (5)", 80], ["Recommendation (7)", 86], ["Comparison (3)", 100], ["Casual paraphrase (2)", 50], ["Out of scope (4)", 100], ["In-domain, not in data (3)", 100], ["Hallucination bait (2)", 100]];
$("#types").innerHTML = `<div class="m" style="margin-bottom:8px">Correct calls by question type</div>` + TY.map(([t, v]) => `<div class="tr ${v < 70 ? "low" : ""}"><span>${t}</span><span class="b"><i style="width:${v}%"></i></span><span style="text-align:right;color:var(--fg)">${v}%</span></div>`).join("");

const ER = [["Prompt v3 refused 6 of 17 answerable questions.", "v4 answers the part the sources cover: 77% → 88%.", "Fixed"], ["“Cheap AA batteries” and “power banks” were declined.", "Search pulled chargers and adapters. Next: hybrid BM25 + vectors.", "Retrieval"], ["The on-ear JBL Tune 510BT was listed as “earbuds”.", "Next: a product-type filter on retrieval.", "Retrieval"], ["“Ring doorbell resolution” was marked a failure.", "Our label was wrong: no Ring in the data, so declining was right.", "Our mistake"]];
$("#fcs").innerHTML = ER.map(([f, x, tag], i) => `<div class="fc" style="left:${64 + (i % 2) * 748}px;top:${290 + Math.floor(i / 2) * 224}px"><div class="in"><div class="fa card" style="border:1px solid var(--line)"><span class="chip red">Failed</span><div class="t">${esc(f)}</div></div><div class="fa bk ${i === 3 ? "stone" : "mint"}"><span class="chip ink">${tag}</span><div class="t" style="color:#000">${esc(x)}</div></div></div></div>`).join("");

$("#bar").innerHTML = Array.from({ length: 10 }, (_, i) => `<button aria-label="Go to slide ${i + 1}" data-i="${i}"></button>`).join("");

// demo data
const SRC = { 1: ["iLuv myBuds Wireless Earbuds, Bluetooth 5.3, 20H Playtime", "B08J83TR22", "19.99", "4.3", "73,389"], 3: ["ZIUTY Wireless Earbuds, Bluetooth 5.3, 50H Playtime, LED Display Case", "B0BZ6XH3LC", "19.99", "4.6", "11,237"], 4: ["JBL Tune 510BT Wireless On-Ear Headphones, Purebass Sound", "B095J3HLGN", "49.95", "4.6", "32,038"], 5: ["Wireless Earbuds Bluetooth 5.3, 4-Mic Clear Calls (OYIB)", "B0B76VZ5QR", "29.99", "4.3", "12,297"] };
const ANS = [["ZIUTY Wireless Earbuds", 3, "4.6/5, Bluetooth 5.3, 50-hour playtime, listed at $19.99."], ["JBL Tune 510BT", 4, "4.6/5, Pure Bass, 40-hour playtime, listed at $49.95."], ["iLuv myBuds", 1, "4.3/5, Bluetooth 5.3, 20-hour playtime, listed at $19.99."], ["OYIB Wireless Earbuds", 5, "4.3/5, 4-mic calls, 25-hour playtime, listed at $29.99."]];
function showSrc(n, anchor) {
  const s = SRC[n], card = $("#scard");
  card.innerHTML = `<div class="m" style="color:#555">Source [${n}] · the listing it used</div><div style="font-size:18px;font-weight:600;line-height:1.3;margin:6px 0 10px">${esc(s[0])}</div><div style="display:flex;gap:8px;flex-wrap:wrap"><span class="chip ink">$${s[2]}</span><span class="chip" style="border:1px solid rgba(0,0,0,.25)">${s[3]}★ · ${s[4]}</span><span class="chip" style="border:1px solid rgba(0,0,0,.25)">${s[1]}</span></div>`;
  G.fromTo(card, { autoAlpha: 0, scale: .9, y: 24, rotate: -2 }, { autoAlpha: 1, scale: 1, y: 0, rotate: -1, duration: .55, ease: "back.out(1.8)" });
  $$(".cbtn").forEach((b) => { b.style.background = +b.dataset.c === n ? "#fff" : ""; });
}

// ---------- stage ----------
const S = $$(".s");
let k = 1, cur = -1, step = 0, last = { x: 1200, y: 450 };
function fit() { k = Math.min(innerWidth / 1600, innerHeight / 900); stage.style.translate = `${-800 * k}px ${-450 * k}px`; stage.style.transform = `scale(${k})`; }
addEventListener("resize", fit); fit();
const local = (e) => { const r = stage.getBoundingClientRect(); return { x: (e.clientX - r.left) / k, y: (e.clientY - r.top) / k }; };
stage.addEventListener("pointermove", (e) => { const p = local(e); stage.style.setProperty("--x", p.x + "px"); stage.style.setProperty("--y", p.y + "px");
  const c = $("#cite"); if (c && S[cur] && S[cur].id === "s1") G.to(c, { rotateY: (p.x / 1600 - .5) * 24, rotateX: -(p.y / 900 - .5) * 18, x: (p.x / 1600 - .5) * 30, duration: .8, ease: "power3.out", transformPerspective: 900 }); });
$("#spot").style.cssText += ""; stage.style.setProperty("--x", "1200px");

// split headings once fonts are ready
const splits = new Map();
function prepSplits() { $$(".split, .split2").forEach((h) => { if (window.SplitText) splits.set(h, SplitText.create(h, { type: "lines", mask: "lines", linesClass: "ln" })); }); }
const lines = (h) => (splits.get(h) ? splits.get(h).lines : [h]);
function textIn(s, d = .15) {
  $$(".split, .split2", s).forEach((h, j) => G.fromTo(lines(h), { yPercent: 110 }, { yPercent: 0, duration: 1.05, ease: "expo.out", stagger: .08, delay: d + j * .12 }));
  G.fromTo($$("[data-rise]", s), { y: 26, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: .9, ease: "expo.out", stagger: .06, delay: d + .2 });
}

// ---------- scenes ----------
const ENTER = {
  s1(s) { textIn(s, .1); G.fromTo("#cite", { yPercent: 30, autoAlpha: 0, rotate: -10, scale: .9 }, { yPercent: 0, autoAlpha: 1, rotate: 0, scale: 1, duration: 1.6, ease: "expo.out", delay: .2 });
    G.to("#cite img", { y: -14, duration: 2.6, ease: "sine.inOut", yoyo: true, repeat: -1 }); },
  s2(s, st) {
    textIn(s, .1);
    const done = st >= 2;
    $("#ptlab").textContent = done ? "GadgetGuide · from the listing" : "Plain Gemini · no retrieval";
    $("#pt").style.background = done ? "var(--acid)" : ""; $("#pt").style.borderColor = done ? "transparent" : "";
    G.set("#ptq", { color: done ? "#000" : "" }); G.set("#rate", { color: done ? "#000" : "" }); $("#rate").textContent = done ? "4.0 out of 5 · 3,231 ratings" : "and 4.4 out of 5 stars";
    settle($("#price"), done ? "$54.99" : "$29.99"); G.set("#price", { color: done ? "#000" : st === 1 ? "var(--red)" : "var(--fg)" });
    G.set("#guess", { autoAlpha: st === 1 ? 1 : 0, scale: 1 }); G.set("#c1", { autoAlpha: done ? 1 : 0 });
    G.set(["#src1", "#tally", "#src2"], { autoAlpha: done ? 1 : 0 });
    if (done) { $$("#tally [data-odo]").forEach((n) => settle(n, n.dataset.odo)); }
    if (st === 0) G.fromTo("#pt", { y: 60, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1, ease: "expo.out", delay: .25 });
  },
  s3(s) { textIn(s, .1); $$(".fr", s).forEach((r, i) => { G.fromTo(r, { x: -40, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: .9, ease: "expo.out", delay: .35 + i * .14 }); const n = $("[data-odo]", r); zero(n, n.dataset.odo); roll(n, n.dataset.odo, { delay: .5 + i * .14 }); });
    G.fromTo($$("#cats .c"), { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .6, stagger: .03, delay: .6, ease: "expo.out" }); G.fromTo($$("#cats .c i"), { scaleY: 0 }, { scaleY: 1, duration: 1, stagger: .03, delay: .9, ease: "expo.out" }); },
  s4(s, st, shared) {
    textIn(s, .1);
    const nodes = $$(".node", s), dots = $$(".dot", s), pops = $$(".pop", s);
    nodes.forEach((n) => n.classList.remove("hit")); dots.forEach((n) => n.classList.remove("hit")); G.set(pops, { autoAlpha: 0, y: 6 });
    G.fromTo(nodes, { y: 40, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: .8, stagger: .07, ease: "expo.out", delay: .25 });
    const tl = G.timeline({ delay: 1.1 });
    tl.set("#track i", { scaleX: 0 }).set("#packet", { x: 0, autoAlpha: 1 });
    ST.forEach((_, i) => {
      const x = NX(i) + 114 - 40 - 70;
      tl.to("#packet", { x, duration: .55, ease: "power3.inOut" }).to("#track i", { scaleX: (NX(i) + 114 - 64) / 1472, duration: .55, ease: "power3.inOut" }, "<")
        .add(() => { nodes[i].classList.add("hit"); dots[i].classList.add("hit"); }).to(pops.filter((p) => parseInt(p.style.left) === NX(i) + 8), { autoAlpha: 1, y: 0, duration: .3 }, "<").to({}, { duration: .15 });
    });
    tl.to("#track i", { scaleX: 1, duration: .5, ease: "power2.out" }).to("#packet", { x: 1520 - 40, autoAlpha: 0, duration: .5, ease: "power2.in" }, "<");
  },
  s5(s) { textIn(s, .1); G.fromTo($$("#rows .r", s), { autoAlpha: 0, x: 30 }, { autoAlpha: 1, x: 0, duration: .8, stagger: .07, ease: "expo.out", delay: .35 });
    G.set($$("#rows .nm", s), { autoAlpha: 1 }); },
  s6(s, st) { textIn(s, .1); $$(".vc", s).forEach((v, i) => { G.set(v, { autoAlpha: i <= st ? 1 : 0 }); if (i < st) settle($(".pct", v), $(".pct", v).dataset.odo); }); verIn($$(".vc", s)[st], .5); },
  s7(s) {
    textIn(s, .1); G.set("#scard", { autoAlpha: 0 }); $("#q").textContent = ""; $("#ans").innerHTML = "";
    G.fromTo("#chat", { y: 50, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1, ease: "expo.out", delay: .2 });
    const qtext = "Which wireless earbuds under $50 have the best rating?", tl = G.timeline({ delay: .8 }), o = { n: 0 };
    tl.to(o, { n: qtext.length, duration: 1.3, ease: "none", onUpdate: () => { $("#q").textContent = qtext.slice(0, Math.round(o.n)); } });
    tl.add(() => { $("#ans").innerHTML = `<span class="chip acid st">Grounded · 4 cited · 4.6 s</span><ul style="padding-left:20px;margin:6px 0">${ANS.map(([n, c, t]) => `<li style="opacity:0"><b>${esc(n)}</b> <button class="cbtn" data-c="${c}" aria-label="Open source ${c}">[${c}]</button> ${esc(t)}</li>`).join("")}</ul><div class="m" style="opacity:0" id="ansf">Catalogue prices in USD as listed · 5 sources</div>`;
      $$(".cbtn").forEach((b) => b.addEventListener("click", (e) => { e.stopPropagation(); showSrc(+b.dataset.c, b); }));
      G.fromTo("#ans .st", { scale: .6, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: .5, ease: "back.out(2)" });
      G.to($$("#ans li"), { opacity: 1, duration: .45, stagger: .35, delay: .3 }); G.to("#ansf", { opacity: 1, delay: 1.9 });
    }).add(() => showSrc(3, $(".cbtn[data-c='3']")), "+=2.4");
  },
  s8(s) { textIn(s, .1); $$(".st8", s).forEach((t, i) => { G.fromTo(t, { y: 60, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: .9, ease: "expo.out", delay: .3 + i * .1 }); const n = $(".n", t); zero(n, n.dataset.odo); roll(n, n.dataset.odo, { delay: .5 + i * .1 }); });
    G.fromTo($$(".tr .b i", s), { scaleX: 0 }, { scaleX: 1, duration: 1.1, stagger: .07, ease: "expo.out", delay: .9 }); },
  s9(s) { textIn(s, .1); $$(".fc", s).forEach((f, i) => { G.set($(".in", f), { rotateX: 0 }); G.fromTo(f, { y: 40, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: .8, ease: "expo.out", delay: .3 + i * .08 });
    G.to($(".in", f), { rotateX: 180, duration: 1, ease: "expo.inOut", delay: 1.8 + i * .6 }); }); },
  s10(s) { textIn(s, .1); G.fromTo($$("#v10 .tile"), { y: 50, autoAlpha: 0, rotate: (i) => [-3, 2, -2][i] }, { y: 0, autoAlpha: 1, rotate: 0, duration: 1, stagger: .1, ease: "expo.out", delay: .7 });
    $$("#v10 [data-odo]").forEach((n, i) => { zero(n, n.dataset.odo); roll(n, n.dataset.odo, { delay: .9 + i * .1 }); }); },
  s11(s) { const ig = $("#ig"); if (!ig.firstChild) ig.innerHTML = `<iframe src="${ig.dataset.src}" title="Thank-you clip on Instagram" loading="lazy" allowfullscreen></iframe>`;
    G.fromTo("#ig", { y: 60, autoAlpha: 0 }, { y: 0, autoAlpha: 1, duration: 1.1, ease: "expo.out", delay: .3 }); physics(); },
  s12(s) { G.fromTo($$("img", s), { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .6 }); }, s13(s) { G.fromTo($$("img", s), { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: .6 }); },
};
function verIn(v, d = 0) { if (!v) return; const p = $(".pct", v); G.fromTo($(".bar", v), { scaleY: 0 }, { scaleY: 1, duration: 1.1, ease: "expo.out", delay: d }); G.fromTo(v, { autoAlpha: 0 }, { autoAlpha: 1, duration: .3, delay: d }); zero(p, p.dataset.odo); roll(p, p.dataset.odo, { delay: d + .3 }); }

const STEP = {
  s2(st) {
    if (st === 1) { G.to("#price", { color: "#fe432a", duration: .2 }); G.fromTo("#guess", { scale: 2.4, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: .35, ease: "power4.in" }); G.fromTo("#pt", { x: -8 }, { x: 0, duration: .5, ease: "elastic.out(1,.25)", delay: .35 }); }
    if (st === 2) {
      G.killTweensOf(["#price", "#guess", "#pt"]); G.set("#pt", { x: 0 });
      G.to("#guess", { autoAlpha: 0, scale: .8, duration: .25, overwrite: true });
      const pt = $("#pt"); pt.style.background = "var(--acid)"; pt.style.borderColor = "transparent";
      G.fromTo(pt, { clipPath: "circle(0% at 80% 50%)" }, { clipPath: "circle(150% at 80% 50%)", duration: .9, ease: "expo.inOut" });
      $("#ptlab").textContent = "GadgetGuide · from the listing"; G.set(["#ptq", "#rate", "#price"], { color: "#000" }); $("#rate").textContent = "4.0 out of 5 · 3,231 ratings";
      roll($("#price"), "$54.99", { dur: 1.6, delay: .2 });
      G.fromTo("#c1", { autoAlpha: 0, scale: .4, rotate: -20 }, { autoAlpha: 1, scale: 1, rotate: 0, duration: .6, ease: "back.out(2.2)", delay: 1.2 });
      G.fromTo("#src1", { autoAlpha: 0, y: -40 }, { autoAlpha: 1, y: 0, duration: .8, ease: "expo.out", delay: 1.5 });
      G.fromTo(["#tally", "#src2"], { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: .8, ease: "expo.out", delay: 1.9 });
      $$("#tally [data-odo]").forEach((n, i) => { zero(n, n.dataset.odo); roll(n, n.dataset.odo, { delay: 2.0 + i * .2 }); });
    }
  },
  s6(st) { verIn($$(".vc")[st]); },
};

// ---------- physics thank-you (Matter.js, loaded only here) ----------
let eng = null, runner = null;
function physics() {
  const box = $("#phys");
  const run = () => {
    if (eng) { Matter.Runner.stop(runner); Matter.Engine.clear(eng); }
    const { Engine, Runner, Bodies, Composite, Mouse, MouseConstraint, Body } = Matter;
    box.innerHTML = ""; eng = Engine.create(); eng.gravity.y = 1.1;
    const W = 920, H = 900, words = [["Thank", "acid"], ["you", "mint"], ["for", "stone"], ["listening", "red"], ["[1]", "stone"], ["Questions?", "acid"]];
    const els = words.map(([w, c]) => { const d = document.createElement("div"); d.className = "w " + c; d.textContent = w; box.appendChild(d); return d; });
    const bodies = els.map((d, i) => { const w = d.offsetWidth, h = d.offsetHeight; d._w = w; d._h = h;
      return Bodies.rectangle(120 + (i * 137) % 600 + w / 2, -200 - i * 190, w, h, { chamfer: { radius: h / 2 }, restitution: .35, friction: .3, angle: (Math.random() - .5) * .6 }); });
    const walls = [Bodies.rectangle(W / 2, H + 40, W * 2, 80, { isStatic: true }), Bodies.rectangle(-40, H / 2, 80, H * 3, { isStatic: true }), Bodies.rectangle(W + 40, H / 2, 80, H * 3, { isStatic: true })];
    Composite.add(eng.world, [...bodies, ...walls]);
    const mouse = Mouse.create(box); mouse.pixelRatio = 1;
    const fix = () => { const r = box.getBoundingClientRect(); mouse.scale = { x: 1 / k, y: 1 / k }; mouse.offset = { x: 0, y: 0 }; mouse.element = box; mouse._r = r; };
    // Matter reads clientX relative to element; correct for the stage scale
    Mouse.setScale(mouse, { x: 1 / k, y: 1 / k }); fix();
    const mc = MouseConstraint.create(eng, { mouse, constraint: { stiffness: .2, render: { visible: false } } });
    Composite.add(eng.world, mc);
    box.addEventListener("pointerdown", (e) => e.stopPropagation());
    runner = Runner.create(); Runner.run(runner, eng);
    (function draw() { if (!eng || S[cur].id !== "s11") return; bodies.forEach((b, i) => { const d = els[i]; d.style.transform = `translate(${b.position.x - d._w / 2}px,${b.position.y - d._h / 2}px) rotate(${b.angle}rad)`; }); requestAnimationFrame(draw); })();
  };
  if (window.Matter) run(); else { const sc = document.createElement("script"); sc.src = "vendor/matter.min.js"; sc.onload = run; document.body.appendChild(sc); }
}

// ---------- navigation: each slide opens as a circle from where you clicked ----------
function go(i, st = 0, opts = {}) {
  i = Math.max(0, Math.min(S.length - 1, i)); if (i === cur) return;
  const old = S[cur], next = S[i], shared = {};
  if (old && !opts.instant) $$("[data-share]", old).forEach((el) => { shared[el.dataset.share] = el.getBoundingClientRect(); });
  if (eng && next.id !== "s11") { Matter.Runner.stop(runner); eng = null; }
  cur = i; step = st;
  S.forEach((s) => G.set(s, { zIndex: s === next ? 3 : s === old ? 2 : 1 }));
  next.classList.add("on");
  const back = opts.instant;
  if (old && !RM) G.fromTo(next, { clipPath: `circle(0px at ${last.x}px ${last.y}px)` }, { clipPath: `circle(2000px at ${last.x}px ${last.y}px)`, duration: back ? .5 : 1.0, ease: "expo.inOut", onComplete: () => { old.classList.remove("on"); G.set(next, { clearProps: "clipPath" }); } });
  else if (old) old.classList.remove("on");
  if (old && !RM) G.to(old, { scale: .96, duration: 1, ease: "expo.inOut", onComplete: () => G.set(old, { scale: 1 }) });
  let hasShared = false;
  $$("[data-share]", next).forEach((el) => { const a = shared[el.dataset.share]; if (!a) return; hasShared = true; const b = el.getBoundingClientRect(); if (!b.width) return;
    G.fromTo(el, { x: (a.left - b.left) / k, y: (a.top - b.top) / k, scale: a.height / b.height, transformOrigin: "0 0" }, { x: 0, y: 0, scale: 1, duration: 1.1, ease: "expo.inOut" }); });
  G.killTweensOf($$("*", next));
  (ENTER[next.id] || (() => {}))(next, st, hasShared);
  if (back || RM) G.globalTimeline.getChildren(true, true, false).forEach((t) => { const tg = t.targets ? t.targets() : []; if (tg.some((x) => x && x.nodeType === 1 && next.contains(x))) t.progress(1); });
  const who = next.dataset.who; $("#who").textContent = who ? "Presenting · " + who : "";
  $("#pg").textContent = i < 10 ? String(i + 1).padStart(2, "0") + " / 10" : i === 10 ? "Thank you" : "Backup";
  $$("#bar button").forEach((b, j) => { b.classList.toggle("on", j === Math.min(i, 9)); b.classList.toggle("past", j < i); });
  $("#notes").textContent = (window.NOTES || [])[i] || "";
  try { history.replaceState(null, "", "#s" + (i + 1)); } catch (e) {}
}
function next() { const s = S[cur], n = +(s.dataset.steps || 0); if (step < n) { step++; STEP[s.id](step); } else if (cur < S.length - 1) go(cur + 1); }
function prev() { if (cur > 0) { last = { x: 200, y: 450 }; const p = S[cur - 1]; go(cur - 1, +(p.dataset.steps || 0), { instant: true }); } }

let typed = "";
addEventListener("keydown", (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return; const key = e.key;
  if (["ArrowRight", "PageDown", " ", "ArrowDown"].includes(key)) { e.preventDefault(); last = { x: 1400, y: 450 }; next(); }
  else if (["ArrowLeft", "PageUp", "ArrowUp", "Backspace"].includes(key)) { e.preventDefault(); prev(); }
  else if (key === "Enter") { if (typed) { go(+typed - 1); typed = ""; } else next(); }
  else if (/^[0-9]$/.test(key)) typed = (typed + key).slice(-2);
  else if (key === "n" || key === "N") $("#notes").classList.toggle("show");
  else if (key === "Escape") $("#notes").classList.remove("show");
  else if (key === "f" || key === "F") fs();
  else if (key === "b" || key === "B") go(11); else if (key === "t" || key === "T") go(10);
  else if (key === "Home") go(0); else if (key === "End") go(9);
});
function fs() { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {}); } catch (e) {} }
$("#bn").onclick = next; $("#bp").onclick = prev; $("#bfs").onclick = fs; $("#bnt").onclick = () => $("#notes").classList.toggle("show");
$$("#bar button").forEach((b) => b.addEventListener("click", (e) => { e.stopPropagation(); last = local(e); go(+b.dataset.i); }));
stage.addEventListener("click", (e) => { if (e.target.closest("a,button,iframe,#ig,#phys")) return; last = local(e); next(); });
let tx = 0; addEventListener("touchstart", (e) => { tx = e.touches[0].clientX; }, { passive: true });
addEventListener("touchend", (e) => { const d = e.changedTouches[0].clientX - tx; if (Math.abs(d) > 60 && !e.target.closest("#phys")) d < 0 ? next() : prev(); });
let mvT; addEventListener("pointermove", () => { document.body.classList.add("mv"); clearTimeout(mvT); mvT = setTimeout(() => document.body.classList.remove("mv"), 2000); });

const IMGS = ["a/cite_a.webp", "a/app_screenshot.webp", "a/app_decline.webp"];
Promise.all([document.fonts ? document.fonts.ready : 0, ...IMGS.map((s) => new Promise((r) => { const i = new Image(); i.onload = i.onerror = r; i.src = s; }))]).then(() => {
  prepSplits(); const h = parseInt((location.hash || "").replace("#s", "")); go(h > 0 ? h - 1 : 0);
});
}
