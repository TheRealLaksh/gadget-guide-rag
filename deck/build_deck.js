// Builds docs/GadgetGuide_Group2_Deck.pptx from the project's real numbers.
// Numbers come from data/dataset_stats.json, index/index_stats.json, eval/results_final.json,
// eval/baseline_no_rag.json; narrative from deck/content.json.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const pi = require("react-icons/pi");

const SKILL = "C:/Users/laksh/AppData/Roaming/Claude/local-agent-mode-sessions/skills-plugin/ea61d923-9f4b-4a81-bbf4-66f19992838a/5556a539-ee46-466a-a3f7-23565461e52c/skills/pptx";
const { applyTheme } = require(SKILL + "/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const J = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const data = J("data/dataset_stats.json");
const idx = J("index/index_stats.json");
const ev = J("eval/results_final.json");
const content = J("deck/content.json");
const base = fs.existsSync(path.join(ROOT, "eval/baseline_no_rag.json")) ? J("eval/baseline_no_rag.json") : null;

const THEME = {
  name: "GadgetGuide",
  headFontFace: "Arial",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B1F24", lt1: "FFFFFF", dk2: "12312D", lt2: "EEF6F4",
    accent1: "0F8B7A", accent2: "F2994A", accent3: "5B6472", accent4: "CFE9E4",
    accent5: "FDEBD9", accent6: "B42318", hlink: "0F8B7A", folHlink: "5B6472",
  },
};
const HEX = { teal: "0F8B7A", ink: "1B1F24", grey: "5B6472", grid: "E3E8EA", orange: "F2994A", deep: "12312D" };

async function icon(Comp, color = "#0F8B7A", size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color, size }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

const pct = (s) => (s || "").split(" ")[0];

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9"; // 10 x 5.625
  pres.title = "GadgetGuide - Group 2 - Consumer Electronics RAG chatbot";
  pres.author = "Group 2, UG DSAI";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "DARK",
    background: { color: C.text2 },
    objects: [],
    slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, color: C.accent4, fontSize: 10 },
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.7,
        fontSize: 26, bold: true, color: C.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
      { text: { text: "GadgetGuide · Group 2 · Consumer Electronics",
        options: { x: 0.5, y: 5.2, w: 6, h: 0.3, fontSize: 10, color: C.accent3, margin: 0 } } },
    ],
    slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, color: C.accent3, fontSize: 10 },
  });

  const card = (s, x, y, w, h, fill = C.background2) =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill },
      line: { color: fill } });
  const T = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, fontSize: 14, color: C.text1, ...o });

  // ---------- 1. Title ----------
  pres.addSection({ title: "Intro" });
  let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Intro" });
  s.addImage({ data: await icon(pi.PiCpuDuotone, "#CFE9E4"), x: 0.6, y: 0.6, w: 0.7, h: 0.7 });
  T(s, "GadgetGuide", { x: 0.6, y: 1.5, w: 8.8, h: 0.9, fontSize: 48, bold: true, color: C.background1, fontFace: "Arial" });
  T(s, "A RAG assistant that answers consumer-electronics questions only from real product data, cites its sources, and declines what the data can't support",
    { x: 0.6, y: 2.45, w: 8.2, h: 0.9, fontSize: 18, color: C.accent4 });
  T(s, content.members.join("  ·  "), { x: 0.6, y: 3.85, w: 8.8, h: 0.35, fontSize: 14, color: C.background1 });
  T(s, "Group 2, Section A  ·  Origins of AI and Chatbot Making  ·  End-term, 7 Dec 2026",
    { x: 0.6, y: 4.25, w: 8.8, h: 0.35, fontSize: 12, color: C.accent4 });
  s.addNotes(content.notes.title);

  // ---------- 2. Problem ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Intro" });
  s.addText("Shoppers can't trust a chatbot's prices", { placeholder: "title", align: "left" });
  T(s, "Problem", { x: 0.5, y: 1.15, w: 4.3, h: 0.3, bold: true, color: C.accent1, fontSize: 14 });
  T(s, content.problem, { x: 0.5, y: 1.45, w: 4.3, h: 1.4, fontSize: 14, valign: "top" });
  T(s, "Target users", { x: 0.5, y: 2.95, w: 4.3, h: 0.3, bold: true, color: C.accent1, fontSize: 14 });
  T(s, content.users, { x: 0.5, y: 3.25, w: 4.3, h: 1.2, fontSize: 14, valign: "top" });
  card(s, 5.2, 1.15, 4.3, 3.6);
  T(s, "Evidence: plain LLM vs GadgetGuide", { x: 5.45, y: 1.3, w: 3.9, h: 0.3, bold: true, fontSize: 14 });
  if (base) {
    const [pc, n] = base.summary.plain_llm_price_correct.split("/");
    const [rc] = base.summary.rag_price_correct.split("/");
    T(s, `${pc}/${n}`, { x: 5.45, y: 1.75, w: 1.9, h: 0.8, fontSize: 40, bold: true, color: C.accent2 });
    T(s, "exact prices from a plain LLM (no retrieval)", { x: 5.45, y: 2.55, w: 1.9, h: 0.7, fontSize: 11, color: C.accent3, valign: "top" });
    T(s, `${rc}/${n}`, { x: 7.45, y: 1.75, w: 1.9, h: 0.8, fontSize: 40, bold: true, color: C.accent1 });
    T(s, "exact prices from GadgetGuide (RAG)", { x: 7.45, y: 2.55, w: 1.9, h: 0.7, fontSize: 11, color: C.accent3, valign: "top" });
  }
  T(s, content.evidence_note, { x: 5.45, y: 3.35, w: 3.9, h: 1.3, fontSize: 12, color: C.text1, valign: "top" });
  s.addNotes(content.notes.problem);

  // ---------- 3. Dataset ----------
  pres.addSection({ title: "Data and pipeline" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Data and pipeline" });
  s.addText("A real catalogue of 1,882 popular products", { placeholder: "title", align: "left" });
  const funnel = [
    [data.rows_scanned.toLocaleString("en-US"), "listings streamed from Amazon Reviews 2023 (Electronics)"],
    [data.candidates_after_filter.toLocaleString("en-US"), "have title, features, price and 300+ ratings"],
    [data.products_kept.toLocaleString("en-US"), "kept: top-rated per category, 16 categories"],
    [idx.chunks.toLocaleString("en-US"), "chunks embedded in the vector store"],
  ];
  funnel.forEach(([n, l], i) => {
    const y = 1.15 + i * 0.95;
    card(s, 0.5, y, 3.6, 0.8);
    T(s, n, { x: 0.65, y: y + 0.1, w: 1.45, h: 0.6, fontSize: 24, bold: true, color: C.accent1, valign: "middle" });
    T(s, l, { x: 2.1, y: y + 0.08, w: 1.9, h: 0.64, fontSize: 11, color: C.text1, valign: "middle" });
  });
  const cats = Object.entries(data.by_category).sort((a, b) => a[1] - b[1]);
  s.addChart(pres.charts.BAR, [{ name: "Products", labels: cats.map((c) => c[0].replace("Household ", "").replace(", Chargers & Accessories", "")), values: cats.map((c) => c[1]) }], {
    x: 4.4, y: 1.05, w: 5.2, h: 4.05, barDir: "bar", chartColors: [HEX.teal],
    showTitle: true, title: "Products per category", titleFontSize: 12, titleColor: HEX.ink, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 8, dataLabelColor: HEX.grey, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 8, catAxisLabelColor: HEX.grey, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
  });
  s.addNotes(content.notes.dataset);

  // ---------- 4. Pipeline ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Data and pipeline" });
  s.addText("The RAG pipeline, end to end", { placeholder: "title" });
  const steps = [
    [pi.PiScissorsDuotone, "Chunk", `record-aware: one product, ${idx.chunk_chars} chars, ${idx.chunk_overlap} overlap, header on every chunk`],
    [pi.PiVectorThreeDuotone, "Embed", `bge-small-en-v1.5, ${idx.dimensions}-d, local ONNX`],
    [pi.PiDatabaseDuotone, "Store", "FAISS flat index, cosine similarity"],
    [pi.PiMagnifyingGlassDuotone, "Retrieve", "wide then narrow: 40 chunks to 5 products; price metadata filter"],
    [pi.PiShieldCheckDuotone, "Gate", "guardrail: similarity < 0.60 = decline, no LLM call"],
    [pi.PiChatCircleTextDuotone, "Generate", "Gemini flash, prompt v4: cite [n] or NOT_IN_DATA"],
  ];
  for (let i = 0; i < steps.length; i++) {
    const [Ic, h, d] = steps[i];
    const x = 0.5 + i * 1.53;
    card(s, x, 1.3, 1.35, 2.35);
    s.addShape(pres.shapes.OVAL, { x: x + 0.375, y: 1.45, w: 0.6, h: 0.6, fill: { color: C.background1 }, line: { color: C.background1 } });
    s.addImage({ data: await icon(Ic), x: x + 0.495, y: 1.57, w: 0.36, h: 0.36 });
    T(s, h, { x: x + 0.08, y: 2.15, w: 1.19, h: 0.35, fontSize: 14, bold: true, align: "center" });
    T(s, d, { x: x + 0.08, y: 2.5, w: 1.19, h: 1.1, fontSize: 10.5, color: C.accent3, align: "center", valign: "top" });
  }
  T(s, content.pipeline_takeaway, { x: 0.5, y: 3.95, w: 9, h: 0.8, fontSize: 14, italic: true, color: C.text1 });
  s.addNotes(content.notes.pipeline);

  // ---------- 5. Why these choices ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Data and pipeline" });
  s.addText("Why we chose each component", { placeholder: "title" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.ink, fill: { color: "EEF6F4" } } });
  const rows = [[hdr("Decision"), hdr("Alternative we considered"), hdr("Why ours")]].concat(
    content.choices.map((r) => r.map((t) => ({ text: t }))));
  s.addTable(rows, { x: 0.5, y: 1.15, w: 9, colW: [1.9, 2.6, 4.5], fontSize: 11, fontFace: "Calibri",
    color: HEX.ink, border: { type: "solid", pt: 0.5, color: HEX.grid }, valign: "middle", margin: 0.06 });
  s.addNotes(content.notes.choices);

  // ---------- 6. Prompt iteration ----------
  pres.addSection({ title: "Results" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText(`Prompt iteration: v1 to v${content.prompts.length}`, { placeholder: "title" });
  const np = content.prompts.length, pw = (9 - 0.2 * (np - 1)) / np;
  content.prompts.forEach((p, i) => {
    const x = 0.5 + i * (pw + 0.2), last = i === np - 1;
    card(s, x, 1.1, pw, 3.95, last ? "CFE9E4" : C.background2);
    T(s, p.label, { x: x + 0.15, y: 1.22, w: pw - 0.3, h: 0.35, fontSize: 14, bold: true, color: last ? C.text2 : C.text1 });
    T(s, p.prompt, { x: x + 0.15, y: 1.6, w: pw - 0.3, h: 1.2, fontSize: 10, italic: true, color: C.accent3, valign: "top" });
    T(s, p.metric, { x: x + 0.15, y: 2.85, w: pw - 0.3, h: 0.45, fontSize: 18, bold: true, color: last ? C.accent1 : C.accent2 });
    T(s, p.metric_label, { x: x + 0.15, y: 3.28, w: pw - 0.3, h: 0.3, fontSize: 10, color: C.accent3 });
    T(s, p.finding, { x: x + 0.15, y: 3.6, w: pw - 0.3, h: 1.4, fontSize: 10.5, valign: "top" });
  });
  s.addNotes(content.notes.prompts);

  // ---------- 7. Demo ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Live demo", { placeholder: "title" });
  const shot = path.join(ROOT, "docs", "app_screenshot.png");
  if (fs.existsSync(shot)) {
    s.addImage({ path: shot, x: 0.5, y: 1.1, w: 5.6, h: 3.85, sizing: { type: "contain", w: 5.6, h: 3.85 } });
  }
  T(s, "We will ask, live:", { x: 6.4, y: 1.15, w: 3.1, h: 0.35, bold: true, color: C.accent1 });
  T(s, content.demo_queries.map((q, i) => ({ text: q, options: { bullet: { type: "number" }, breakLine: i < content.demo_queries.length - 1 } })),
    { x: 6.4, y: 1.55, w: 3.1, h: 2.4, fontSize: 13, valign: "top", paraSpaceAfter: 8 });
  T(s, content.demo_link, { x: 6.4, y: 4.1, w: 3.2, h: 0.7, fontSize: 10, color: C.accent3, valign: "top" });
  s.addNotes(content.notes.demo);

  // ---------- 8. Testing ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText(`Testing on ${ev.rows.length} varied queries`, { placeholder: "title" });
  const sm = ev.summary;
  const hitKey = Object.keys(sm).find((k) => k.startsWith("retrieval_hit"));
  const stats = [
    [pct(sm[hitKey]), "retrieval hit@5 on answerable questions"],
    [pct(sm.overall_decision_accuracy), "correct answer-or-decline decisions"],
    [pct(sm.declined_when_should), "out-of-scope and bait questions declined"],
    [pct(sm.citations_valid), "answers with valid [n] citations"],
  ];
  stats.forEach(([n, l], i) => {
    const x = 0.5 + i * 2.3;
    card(s, x, 1.15, 2.1, 1.5);
    T(s, n, { x: x + 0.15, y: 1.25, w: 1.8, h: 0.75, fontSize: 34, bold: true, color: C.accent1 });
    T(s, l, { x: x + 0.15, y: 1.98, w: 1.8, h: 0.6, fontSize: 11, color: C.accent3, valign: "top" });
  });
  const types = {};
  ev.rows.forEach((r) => { const t = r.type.split(" ")[0] === "recommendation" ? "recommendation" : r.type;
    types[t] = types[t] || [0, 0]; types[t][0] += r.decision_ok ? 1 : 0; types[t][1] += 1; });
  const tl = Object.keys(types);
  s.addChart(pres.charts.BAR, [{ name: "Correct", labels: tl.map((t) => `${t} (n=${types[t][1]})`), values: tl.map((t) => Math.round(100 * types[t][0] / types[t][1])) }], {
    x: 0.5, y: 2.85, w: 5.6, h: 2.25, barDir: "bar", chartColors: [HEX.teal], showTitle: true,
    title: "Correct decision rate by query type (%)", titleFontSize: 11, titleColor: HEX.ink, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: HEX.grey, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 9, catAxisLabelColor: HEX.grey, catAxisLabelFontFace: "+mn-lt", valAxisHidden: true, valAxisMaxVal: 115, valAxisMinVal: 0,
    valGridLine: { style: "none" }, catGridLine: { style: "none" }, showLegend: false,
  });
  T(s, "Metrics", { x: 6.4, y: 2.9, w: 3.1, h: 0.3, bold: true, color: C.accent1 });
  T(s, content.metric_notes, { x: 6.4, y: 3.2, w: 3.1, h: 1.85, fontSize: 11, valign: "top" });
  s.addNotes(content.notes.testing);

  // ---------- 9. Error analysis ----------
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Error analysis: what failed and what we changed", { placeholder: "title" });
  const erows = [[hdr("Failure"), hdr("Cause"), hdr("Fix / next step")]].concat(
    content.failures.map((r) => r.map((t) => ({ text: t }))));
  s.addTable(erows, { x: 0.5, y: 1.15, w: 9, colW: [3.0, 2.8, 3.2], fontSize: 11, fontFace: "Calibri",
    color: HEX.ink, border: { type: "solid", pt: 0.5, color: HEX.grid }, valign: "middle", margin: 0.06 });
  s.addNotes(content.notes.errors);

  // ---------- 10. Close ----------
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Close" });
  T(s, "Recommendation", { x: 0.6, y: 0.4, w: 8.8, h: 0.6, fontSize: 30, bold: true, color: C.background1 });
  T(s, content.recommendation, { x: 0.6, y: 1.05, w: 8.6, h: 1.1, fontSize: 15, color: C.accent4, valign: "top" });
  T(s, "AI errors we caught while building", { x: 0.6, y: 2.4, w: 4.2, h: 0.35, bold: true, fontSize: 14, color: C.background1 });
  T(s, content.ai_errors.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < content.ai_errors.length - 1 } })),
    { x: 0.6, y: 2.8, w: 4.3, h: 2.2, fontSize: 11, color: C.accent4, valign: "top", paraSpaceAfter: 4 });
  T(s, "Next steps", { x: 5.2, y: 2.4, w: 4.2, h: 0.35, bold: true, fontSize: 14, color: C.background1 });
  T(s, content.next_steps.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < content.next_steps.length - 1 } })),
    { x: 5.2, y: 2.8, w: 4.2, h: 2.2, fontSize: 12, color: C.accent4, valign: "top", paraSpaceAfter: 6 });
  s.addNotes(content.notes.close);

  const out = path.join(ROOT, "docs", "GadgetGuide_Group2_Deck.pptx");
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
