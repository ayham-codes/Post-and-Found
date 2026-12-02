// Builds docs/deliverables/11_Pitch_Deck.pptx (11 slides).
// Run: NODE_PATH=<dir with pptxgenjs> node scripts/make_pitch_deck.js [path/to/apply_theme.js]
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const D = (p) => path.join(ROOT, "docs", p);
const OUT = D("deliverables/11_Pitch_Deck.pptx");

const THEME = {
  name: "MarketMind",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2A41", lt1: "FFFFFF", dk2: "33415C", lt2: "F1F4F8",
    accent1: "E07A2F", accent2: "1F7A6D", accent3: "C8553D", accent4: "7A8CA5",
    accent5: "F2B880", accent6: "2E5E8C", hlink: "1F7A6D", folHlink: "7A8CA5",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "MarketMind — AI Marketing Agency for Egyptian SMEs";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.text1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.6, fontSize: 48, bold: true, color: C.background1, fontFace: THEME.headFontFace, valign: "bottom" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 11.7, h: 1.4, fontSize: 20, color: C.accent5, valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 32, bold: true, color: C.text1, fontFace: THEME.headFontFace, valign: "middle" }, text: "" } },
    { text: { text: "MarketMind · GRAD 1 · December 2026", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent4 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});

const T = (slide, text, o) => slide.addText(text, { isTextBox: true, fontSize: 15, color: C.text2, valign: "top", margin: 0.05, ...o });
const circle = (slide, x, y, d, label, fill, name) => {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name });
  slide.addText(label, { isTextBox: true, x, y, w: d, h: d, align: "center", valign: "middle", fontSize: d > 0.7 ? 20 : 15, bold: true, color: C.background1, margin: 0 });
};
const card = (slide, x, y, w, h, name) => slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
  x, y, w, h, rectRadius: 0.12, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: name });
const stat = (slide, x, y, w, big, label, color) => {
  T(slide, big, { x, y, w, h: 0.95, fontSize: 48, bold: true, color, fontFace: THEME.headFontFace, valign: "bottom" });
  T(slide, label, { x, y: y + 1.0, w, h: 0.7, fontSize: 14, color: C.text2 });
};

// 1 — Title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Opening" });
s.addText("MarketMind", { placeholder: "title" });
s.addText("An AI-powered virtual marketing agency for Egyptian small and medium enterprises\n[Team names] · Supervisor: [Supervisor Name] · [University Name]", { placeholder: "body" });
circle(s, 0.8, 1.2, 0.8, "AI", HEX.accent1, "logo-circle");
s.addNotes("Good morning. We are [team]. MarketMind gives small Egyptian businesses the core services of a marketing agency — content, timing, planning and safety — using AI, in Arabic and English.");

// 2 — Problem
pres.addSection({ title: "Problem" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem" });
s.addText("Egyptian SMEs need an agency they can't afford", { placeholder: "title" });
stat(s, 0.6, 1.5, 3.6, "45M", "social media user identities in Egypt, early 2024 [DataReportal]", C.accent1);
stat(s, 4.6, 1.5, 3.6, "1 person", "usually the owner writes, times and boosts every post — at night, by intuition", C.accent2);
stat(s, 8.6, 1.5, 4.1, "0 checks", "on exaggerated claims like “guaranteed” or “best in Egypt” before posting", C.accent3);
card(s, 0.6, 4.1, 12.1, 2.1, "pain-card");
T(s, [
  { text: "What owners told us they lack", options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } },
  { text: "Good Arabic and English captions written in the brand's voice", options: { bullet: true, breakLine: true } },
  { text: "Evidence about which posts deserve a paid boost, and when to post", options: { bullet: true, breakLine: true } },
  { text: "A plan: what to post over the next weeks, not one post at a time", options: { bullet: true, breakLine: true } },
  { text: "Protection from misleading claims that damage trust or get ads rejected", options: { bullet: true } },
], { x: 0.9, y: 4.3, w: 11.5, h: 2.2, fontSize: 16, paraSpaceAfter: 4 });
s.addNotes("Egypt has tens of millions of social media users; small businesses compete for them without marketing staff. Existing AI tools are English-first and stop at text.");

// 3 — Personas
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Problem" });
s.addText("Who we build for", { placeholder: "title" });
const personas = [
  ["M", "Mona Hassan, 38", "Owner, Sweet Corner Bakery, Nasr City", "Posts 2–3 times a week from her phone; spends ~1,000 EGP/month boosting posts without knowing which deserve it.", HEX.accent1],
  ["K", "Karim Adel, 27", "Freelance social media manager", "Manages six clients; needs bilingual drafts and monthly plans faster, without risky claims.", HEX.accent2],
  ["A", "Platform admin", "Operates MarketMind", "Needs usage statistics, account control, an audit trail and a visible AI model card.", HEX.accent6],
];
personas.forEach(([ini, name, role, need, col], i) => {
  const x = 0.6 + i * 4.1;
  card(s, x, 1.5, 3.8, 5.1, `persona-${i}`);
  circle(s, x + 0.3, 1.8, 0.9, ini, col, `persona-icon-${i}`);
  T(s, name, { x: x + 0.3, y: 2.9, w: 3.3, h: 0.5, fontSize: 20, bold: true, color: C.text1 });
  T(s, role, { x: x + 0.3, y: 3.4, w: 3.3, h: 0.7, fontSize: 14, italic: true, color: C.accent4 });
  T(s, need, { x: x + 0.3, y: 4.2, w: 3.3, h: 2.2, fontSize: 15 });
});
s.addNotes("Our primary persona is Mona, a bakery owner. Secondary: freelancers like Karim. And an administrator who runs the platform.");

// 4 — Solution
pres.addSection({ title: "Solution" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Solution" });
s.addText("One workflow from brief to measured result", { placeholder: "title" });
const steps = [
  ["1", "Brand profile", "Describe the business once"],
  ["2", "Content Studio", "Bilingual post from a brief (LLM)"],
  ["3", "Guardrails", "Flag risky claims in AR + EN"],
  ["4", "Predictor", "Chance of high engagement + tips"],
  ["5", "Planner", "Multi-week calendar + boost budget"],
  ["6", "Dashboard", "Predicted vs. actual results"],
];
steps.forEach(([n, h, d], i) => {
  const x = 0.6 + i * 2.05;
  circle(s, x + 0.55, 1.7, 0.85, n, i === 2 ? HEX.accent3 : (i % 2 ? HEX.accent2 : HEX.accent1), `step-${n}`);
  if (i < steps.length - 1) s.addShape(pres.shapes.LINE, { x: x + 1.5, y: 2.12, w: 1.1, h: 0, line: { color: HEX.accent4, width: 1.5, endArrowType: "triangle" } });
  T(s, h, { x, y: 2.75, w: 1.95, h: 0.45, fontSize: 16, bold: true, color: C.text1, align: "center" });
  T(s, d, { x, y: 3.2, w: 1.95, h: 0.9, fontSize: 14, align: "center" });
});
card(s, 0.6, 4.5, 12.1, 2.1, "principle-card");
T(s, [
  { text: "Design principle: ", options: { bold: true, color: C.text1 } },
  { text: "use generative AI where language is needed, a small measurable model where a number is needed, rules where predictability is needed — and the owner approves everything. Nothing is ever published automatically.", options: {} },
], { x: 0.9, y: 4.75, w: 11.5, h: 1.7, fontSize: 18 });
s.addNotes("Two kinds of AI on purpose: an LLM writes; a gradient-boosting model predicts; guardrails are rules; a human approves.");

// 5 — Content Studio
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Solution" });
s.addText("Bilingual posts in seconds — with guardrails", { placeholder: "title" });
s.addImage({ path: D("screenshots/03_content_studio.png"), x: 0.6, y: 1.45, w: 7.6, h: 4.75, objectName: "studio-screenshot", altText: "Content Studio screenshot" });
T(s, [
  { text: "Claude writes Arabic + English captions, hashtags, a CTA and a visual idea", options: { bullet: true, breakLine: true } },
  { text: "JSON-schema output: the UI never breaks on malformed text", options: { bullet: true, breakLine: true } },
  { text: "Offline bilingual template fallback — works without internet", options: { bullet: true, breakLine: true } },
  { text: "Guardrails block approval of “guaranteed”, “best in Egypt”, “نتائج مضمونة”…", options: { bullet: true } },
], { x: 8.6, y: 1.5, w: 4.1, h: 4.7, fontSize: 16, paraSpaceAfter: 10 });
T(s, "Screenshot: generated product post for “our new mango cheesecake” (offline template mode)", { x: 0.6, y: 6.3, w: 7.6, h: 0.4, fontSize: 11, italic: true, color: C.accent4 });
s.addNotes("Every draft is labelled with its source — Claude or template — and checked by guardrails in both languages.");

// 6 — Model results
pres.addSection({ title: "AI results" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "AI results" });
s.addText("Engagement rate is predictable — raw counts are not", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "CV ROC-AUC", labels: ["Interactions (count)", "Engaged / reach", "Reach (count)", "Engaged users (count)", "Interactions / reach (chosen)"], values: [0.659, 0.729, 0.742, 0.789, 0.864] }], {
  x: 0.6, y: 1.45, w: 7.4, h: 5.2, barDir: "bar", objectName: "target-study-chart",
  chartColors: [HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent1], invertedColors: [HEX.accent4],
  showTitle: true, title: "Target study: Gradient Boosting, 5×3 CV ROC-AUC", titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", dataLabelFontSize: 12, dataLabelColor: HEX.dk2, dataLabelFontFace: "+mn-lt",
  valAxisMinVal: 0.5, valAxisMaxVal: 0.9, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
  catAxisLabelColor: HEX.dk2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", showLegend: false,
});
stat(s, 8.5, 1.5, 4.2, "0.86", "test ROC-AUC (baseline 0.50) on 100 held-out posts", C.accent1);
stat(s, 8.5, 3.3, 4.2, "0.75", "test F1 · accuracy 0.76 · CV 0.864 ± 0.033", C.accent2);
T(s, "Data: 499 real brand posts (UCI Facebook Metrics, CC BY 4.0). Four models compared; Gradient Boosting selected.", { x: 8.5, y: 5.2, w: 4.2, h: 1.3, fontSize: 14, italic: true, color: C.accent4 });
s.addNotes("Our first model predicted the raw number of interactions and was barely better than chance. Counts depend on reach and budget; the rate per person reached depends on the post. Switching the target took ROC-AUC from 0.66 to 0.86.");

// 7 — Feature importance
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "AI results" });
s.addText("What you post matters more than when you post", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "AUC drop", labels: ["Content category", "Post type", "Month", "Weekday", "Paid", "Hour"], values: [0.266, 0.117, 0.043, 0.008, 0.005, -0.013] }], {
  x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "bar", objectName: "importance-chart",
  chartColors: [HEX.accent2], invertedColors: [HEX.accent3],
  showTitle: true, title: "Permutation importance (drop in test ROC-AUC)", titleFontSize: 14, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 12, dataLabelColor: HEX.dk2, dataLabelFontFace: "+mn-lt",
  valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin", catAxisLabelPos: "low",
  catAxisLabelColor: HEX.dk2, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", showLegend: false,
});
card(s, 7.6, 1.5, 5.1, 1.8, "tip-card");
T(s, [
  { text: "Actionable tip, not a black box", options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } },
  { text: "Link post, Wednesday 09:00 → 31% (Low)", options: { breakLine: true } },
  { text: "“Publish as a Photo post” → 97%", options: { bold: true, color: C.accent1 } },
], { x: 7.9, y: 1.7, w: 4.6, h: 1.5, fontSize: 16 });
T(s, [
  { text: "Offers and contests engage ~3× less per person reached than product and brand-story posts", options: { bullet: true, breakLine: true } },
  { text: "Hour adds nothing measurable — so tips focus on format and message", options: { bullet: true } },
], { x: 7.6, y: 3.7, w: 5.1, h: 2.4, fontSize: 16, paraSpaceAfter: 10 });
s.addNotes("Category and format dominate. Removing posting hour does not hurt the model. We changed the product to reflect this: the tips focus on format.");

// 8 — Architecture & responsible AI
pres.addSection({ title: "System" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "System" });
s.addText("Simple architecture, responsible by design", { placeholder: "title" });
s.addImage({ path: D("diagrams/figD_1_deployment.png"), x: 0.6, y: 1.5, w: 12.1, h: 2.73, objectName: "deployment-diagram", altText: "Deployment diagram" });
const safe = [
  ["✓", "Human approval", "Nothing is published automatically"],
  ["!", "Guardrails", "High-severity flags block approval"],
  ["i", "Transparency", "Source label, disclaimer, model card"],
  ["S", "Privacy & security", "No customer data; PBKDF2; owner isolation"],
];
safe.forEach(([ic, h, d], i) => {
  const x = 0.6 + i * 3.08;
  circle(s, x, 4.75, 0.65, ic, i === 1 ? HEX.accent3 : HEX.accent2, `safe-icon-${i}`);
  T(s, h, { x: x + 0.8, y: 4.7, w: 2.15, h: 0.45, fontSize: 16, bold: true, color: C.text1 });
  T(s, d, { x: x + 0.8, y: 5.15, w: 2.15, h: 1.2, fontSize: 14 });
});
s.addNotes("FastAPI, SQLite and the AI run in one process on a laptop; Claude is the only optional external dependency.");

// 9 — Testing
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "System" });
s.addText("Tested and fast", { placeholder: "title" });
stat(s, 0.6, 1.5, 3.0, "19/19", "automated tests pass (TC-01 – TC-15 + AI unit tests)", C.accent2);
stat(s, 3.8, 1.5, 3.0, "8 ms", "median prediction latency (p95 12 ms)", C.accent1);
stat(s, 7.0, 1.5, 3.0, "81 ms", "to plan a 12-post campaign offline (p95)", C.accent1);
stat(s, 10.2, 1.5, 2.5, "15/15", "functional requirements met", C.accent2);
s.addTable([
  [{ text: "Requirement", options: { bold: true, fill: { color: HEX.lt2 } } }, { text: "Target", options: { bold: true, fill: { color: HEX.lt2 } } }, { text: "Result", options: { bold: true, fill: { color: HEX.lt2 } } }],
  ["NFR-01 prediction p95", "< 200 ms", "11.7 ms"],
  ["NFR-02 campaign offline", "< 2 s", "0.08 s"],
  ["NFR-03 LLM unavailable", "Fallback, no failure", "All tests run offline"],
  ["NFR-04 model quality", "Baseline + 0.20 AUC", "+0.36"],
], { x: 0.6, y: 3.9, w: 12.1, colW: [4.6, 3.75, 3.75], fontSize: 14, color: HEX.dk2, border: { type: "solid", color: "D5DCE6", pt: 1 }, rowH: 0.48, objectName: "nfr-table" });
s.addNotes("Every functional requirement has an automated test. Performance is an order of magnitude below targets. Still to do: SUS usability study and human rating of Claude's Arabic.");

// 10 — Competition
pres.addSection({ title: "Closing" });
s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Closing" });
s.addText("Why MarketMind is different", { placeholder: "title" });
const Y = "●", N = "—", P = "◐";
const hdr = (t) => ({ text: t, options: { bold: true, fill: { color: HEX.lt2 }, align: "center" } });
const row = (name, vals, hi) => [{ text: name, options: { bold: hi, color: hi ? HEX.accent1 : HEX.dk2 } }, ...vals.map((v) => ({ text: v, options: { align: "center", color: v === Y ? (hi ? HEX.accent1 : HEX.accent2) : HEX.accent4, bold: hi } }))];
s.addTable([
  [{ text: "Product", options: { bold: true, fill: { color: HEX.lt2 } } }, hdr("Arabic + English"), hdr("Engagement prediction"), hdr("Campaign planning"), hdr("Claim guardrails"), hdr("Works offline")],
  row("Jasper / Copy.ai", [P, N, N, N, N]),
  row("Canva Magic Studio", [P, N, N, N, N]),
  row("Hootsuite / Buffer AI", [P, N, N, N, N]),
  row("HubSpot AI", [P, N, P, N, N]),
  row("Meta Advantage+ (paid ads)", [P, N, P, P, N]),
  row("Local freelancer", [Y, N, Y, P, Y]),
  row("MarketMind", [Y, Y, Y, Y, Y], true),
], { x: 0.6, y: 1.5, w: 12.1, colW: [3.1, 1.8, 1.8, 1.8, 1.8, 1.8], fontSize: 15, color: HEX.dk2, border: { type: "solid", color: "D5DCE6", pt: 1 }, rowH: 0.55, objectName: "comparison-table" });
T(s, "● full   ◐ partial   — none. Based on public product information, Nov. 2026 — see thesis Table 2.2.", { x: 0.6, y: 6.35, w: 12.1, h: 0.4, fontSize: 12, italic: true, color: C.accent4 });
s.addNotes("Competitors are strong at English copy or scheduling; none combines Arabic-first content, prediction, planning and guardrails for small Egyptian businesses.");

// 11 — Closing
s = pres.addSlide({ masterName: "DARK", sectionTitle: "Closing" });
s.addText("Next: real users, real Egyptian data", { placeholder: "title" });
s.addText("Measure Claude's Arabic with human raters · SUS study with 5–8 SME owners · retrain on logged local results · Meta API publishing\nThank you — live demo next", { placeholder: "body" });
T(s, "Honest limits: model trained on one brand's 2014 Facebook data · guardrails are rule-based · no user study yet", { x: 0.8, y: 6.1, w: 11.7, h: 0.6, fontSize: 14, italic: true, color: C.accent4 });
s.addNotes("We are open about limits. The tools to close them — rating sheet, SUS protocol and predicted-vs-actual dashboard — are already built. Now, the demo.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  const themePath = process.argv[2];
  if (themePath) await require(themePath).applyTheme(OUT, THEME);
  console.log(OUT);
})();
