// L22: Self-Attention and Causal Masking. 53-minute lesson, 12 slides.
//   0-5    ORIENT      title, where we are on the map
//   5-9    TOY         the north -> ? problem
//   9-11   TOY         the averaging trick, Example 22.1
//   11-13  CONCEPT     query, key, value
//   13-18  TOY         head 1: q, k, v and scores
//   18-22  CONCEPT     the causal mask
//   22-27  TOY         mask, softmax, mix: 1.731 vs 0.858
//   27-31  FIELD       leakage: the cheating model
//   31-34  FIELD       GPT-2 at scale
//   34-52  YOUR TURN   Operation Watchtower worksheet
//   52-53  close
// Every Watchtower number here is pinned by tests/test_toy.py.
"use strict";
const { makeDeck } = require("../lib/course_deck");

module.exports = function build() {
  const d = makeDeck({ lesson: "L22", title: "Self-Attention and Causal Masking", module: "Module 3: The Transformer" });
  const { pres, C, W, MARGIN, MATH_FONT, CODE_FONT, name } = d;
  const SEC = { open: "Orient", core: "Self-attention", mask: "Causal masking", field: "In the field", turn: "Your turn" };

  // ---------------------------------------------------------------- 1. Title
  pres.addSection({ title: SEC.open });
  let s = pres.addSlide({ masterName: "Title (dark)", sectionTitle: SEC.open });
  s.addText("L22 · MODULE 3 · THE TRANSFORMER", { placeholder: "kicker" });
  s.addText("Self-Attention and Causal Masking", { placeholder: "title" });
  s.addText("How does “north” know how the report began?", { placeholder: "subtitle" });
  d.image(s, "map_full.png", { x: 8.45, y: 1.45, w: 4.28, h: 3.87, objectName: "course map" });
  s.addText("The course map: today we work inside panel C", { x: 8.45, y: 5.42, w: 4.28, h: 0.35, fontSize: 12,
    color: C.background2, margin: 0, isTextBox: true, objectName: "map caption" });
  s.addNotes(
    "[00:00–02:00] Open with the question on the slide and leave it hanging; we answer it at minute 25.\n" +
    "Remind them of the course map. Today's work is all inside panel C, causal self-attention ⑥.");

  // ---------------------------------------------------------------- 2. Where we are
  s = d.contentSlide({ beat: "orient", title: "Today we build the core of attention", badge: "⑥c–⑥f", section: SEC.open,
    notes: "[02:00–05:00] Point at the orange boxes: scores ⑥c, mask ⑥d, softmax ⑥e, weighted sum ⑥f. " +
      "L21 gave us the projections ⑥a. L23 adds heads ⑥b, ⑥g and the output projection ⑥h.\n" +
      "Read the three objectives. Each one has a beat today, and the worksheet checks all three." });
  d.image(s, "map_L22_panel.png", { x: MARGIN, y: 1.5, w: 3.82, h: 5.26, objectName: "map L22 view" });
  const objectives = [
    ["Compute causal self-attention by hand", "scores ⑥c → mask ⑥d → softmax ⑥e → weighted sum ⑥f"],
    ["Explain why the mask goes on the scores", "−∞ before the softmax, never 0 and never after"],
    ["Recognize information leakage", "and test for it by behavior, not by shape"],
  ];
  objectives.forEach(([head, sub], i) => {
    const y = 1.9 + i * 1.5, b = i + 1;
    s.addText(String(i + 1), { shape: pres.shapes.OVAL, x: 5.0, y, w: 0.62, h: 0.62, fill: { color: C.accent1 },
      color: C.background1, fontSize: 20, bold: true, align: "center", valign: "middle", margin: 0, objectName: name(b, "objective number") });
    s.addText([
      { text: head, options: { fontSize: 22, bold: true, color: C.text1, breakLine: true } },
      { text: sub, options: { fontSize: 16, color: C.accent6 } },
    ], { x: 5.85, y: y - 0.08, w: 6.8, h: 1.0, margin: 0, valign: "top", objectName: name(b, "objective text"), isTextBox: true });
  });

  // ---------------------------------------------------------------- 3. The problem (toy)
  pres.addSection({ title: SEC.core });
  s = d.contentSlide({ beat: "toy", title: "One word back is not enough", badge: "①②", section: SEC.core,
    notes: "[05:00–09:00] The Watchtower log is our corpus all semester. Ask: after 'north', what comes next?\n" +
      "Click 1: the bigram model from L11 says armor 3/4, over 1/4, every time.\n" +
      "Click 2: but the log has a rule. A report that starts with contact always continues with armor, and one that starts with clear always ends with over.\n" +
      "Click 3: so 'north' needs to look back at earlier words, and only earlier words. That is today's lesson in one line." });
  d.card(s, { x: MARGIN, y: 1.75, w: 4.6, h: 4.3, head: "The Watchtower log", body: [] });
  const log = [["contact", "north armor over"], ["contact", "south armor over"], ["contact", "north armor over"],
    ["clear", "north over"], ["clear", "south over"], ["contact", "north armor over"]];
  s.addText(log.flatMap(([first, rest], i) => [
    { text: `${i + 1}  `, options: { color: C.accent6 } },
    { text: first, options: { color: first === "contact" ? C.accent1 : C.accent3, bold: true } },
    { text: ` ${rest}`, options: { color: C.text1, breakLine: i < log.length - 1 } },
  ]), { x: MARGIN + 0.25, y: 2.35, w: 4.2, h: 3.4, fontFace: CODE_FONT, fontSize: 17, valign: "top", margin: 0,
    paraSpaceAfter: 8, objectName: "log lines", isTextBox: true });
  s.addText("Bigram model:  P(next word | north)", { x: 5.65, y: 1.75, w: 6.9, h: 0.4, fontSize: 18, bold: true,
    color: C.text1, margin: 0, objectName: name(1, "chart title"), isTextBox: true });
  s.addChart(pres.charts.BAR, [{ name: "P(next | north)", labels: ["armor", "over"], values: [0.75, 0.25] }], {
    x: 5.55, y: 2.15, w: 3.6, h: 2.55, barDir: "bar", catAxisOrientation: "maxMin", chartColors: [d.THEME.colors.accent6], showValue: true,
    dataLabelFormatCode: '0%', dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: d.THEME.colors.dk1,
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 15, catAxisLabelColor: d.THEME.colors.dk1,
    valAxisHidden: true, valAxisMaxVal: 1, valAxisMinVal: 0, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 60, objectName: name(1, "bigram chart"),
  });
  s.addText("same answer whatever came first", { x: 9.3, y: 3.15, w: 3.3, h: 0.6, fontSize: 15, italic: true,
    color: C.accent6, margin: 0, objectName: name(1, "chart note"), isTextBox: true });
  [["contact", " north ___", "armor", "accent1"], ["clear", " north ___", "over", "accent3"]].forEach(([a, b, ans, col], i) => {
    s.addText([
      { text: a, options: { bold: true, color: C[col] } }, { text: b, options: { color: C.text1 } },
      { text: "   →   ", options: { color: C.accent6 } }, { text: ans, options: { bold: true, color: C[col] } },
      { text: "  every time", options: { color: C.accent6, fontFace: d.THEME.bodyFontFace, italic: true } },
    ], { x: 5.65, y: 4.85 + i * 0.48, w: 7.0, h: 0.42, fontFace: CODE_FONT, fontSize: 17, margin: 0, valign: "middle",
      objectName: name(2, "truth line"), isTextBox: true });
  });
  s.addText("“north” must look back at earlier words, and only earlier words.", { x: MARGIN, y: 6.3, w: W - 2 * MARGIN, h: 0.5,
    fontSize: 20, bold: true, color: C.text1, margin: 0, objectName: name(3, "takeaway"), isTextBox: true });

  // ---------------------------------------------------------------- 4. Averaging trick (toy), Example 22.1
  s = d.contentSlide({ beat: "toy", title: "The simplest look-back: average the past", badge: "⑥d ⑥f", section: SEC.core,
    notes: "[09:00–11:30] Example 22.1. The crudest way for 'north' to look back is to average every word so far.\n" +
      "Click 1: the averaging matrix A: row t has t entries of 1/t, zeros in the future. Same triangle as the mask.\n" +
      "Clicks 2–4: Y = AX one row at a time. Have them do row 2 before you reveal it: ½[2,1] + ½[1,2] = [1.5, 1.5].\n" +
      "Click 5: one matrix multiply does every position at once, but every past word gets the same say. Attention keeps the triangle and learns the weights. Worksheet problem 1 is this calculation." });
  const avgToks = ["contact", "north", "armor"];
  d.matrix(s, { x: MARGIN, y: 2.25, cw: 0.8, ch: 0.62, fontSize: 20, label: "A   running average", buildAll: 1, colLabels: ["", "", ""],
    values: [["1", "0", "0"], ["½", "½", "0"], ["⅓", "⅓", "⅓"]],
    style: (r, c) => (c > r ? { color: C.accent6, fill: C.background2 } : {}) });
  s.addText("×", { x: 3.1, y: 2.95, w: 0.45, h: 0.6, fontSize: 30, color: C.text1, align: "center", margin: 0,
    objectName: name(1, "times"), isTextBox: true });
  d.matrix(s, { x: 3.6, y: 2.25, cw: 0.8, ch: 0.62, fontSize: 20, rowLabels: avgToks, colLabels: ["threat", "place"], label: "X   embeddings ②",
    values: [["2", "1"], ["1", "2"], ["2", "−1"]] });
  s.addText("=", { x: 6.3, y: 2.95, w: 0.45, h: 0.6, fontSize: 30, color: C.text1, align: "center", margin: 0,
    objectName: name(2, "equals"), isTextBox: true });
  d.matrix(s, { x: 6.85, y: 2.25, cw: 1.05, ch: 0.62, fontSize: 20, colLabels: ["", ""], label: "Y = AX",
    values: [["2", "1"], ["1.5", "1.5"], ["1.667", "0.667"]], build: (r) => r + 2,
    style: (r) => (r === 1 ? { fill: C.background2, bold: true } : {}) });
  s.addText([
    ...d.math("y_t = (1/t) Σ_{s ≤ t} x_s", { fontFace: MATH_FONT, fontSize: 24, color: C.text1, breakLine: true }),
    { text: "Row 2: ½·[2, 1] + ½·[1, 2] = [1.5, 1.5]. “north” still carries half of “contact”’s threat.", options: { fontSize: 16, color: C.accent6 } },
  ], { x: 9.35, y: 2.2, w: 3.4, h: 2.4, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: name(3, "avg note"), isTextBox: true });
  d.card(s, { x: MARGIN, y: 4.75, w: W - 2 * MARGIN, h: 1.55, build: 5, head: "One multiply does every position, but every past word gets the same say.",
    body: "The triangle is the same as softmax of all-zero scores with −∞ above the diagonal. Attention keeps the triangle and learns the weights." });

  // ---------------------------------------------------------------- 4. Q, K, V (concept)
  s = d.contentSlide({ beat: "concept", title: "Every word asks, advertises, and shares", badge: "⑥a–⑥f", section: SEC.core,
    notes: "[11:30–13:00] The intelligence-cell picture from the chapter. Each analyst holds one report.\n" +
      "Clicks 1–3: the query asks, the key advertises, the value is what gets passed on. All three are learned projections of the same x, which is why it is SELF-attention.\n" +
      "Click 4: the output is a weighted average of values, and the weights come from query–key matches. Nobody is told in advance who is relevant." });
  const qkv = [
    ["Q", "Query: ask", "q_t = x_t W_Q", "“What am I looking for?”", "accent2"],
    ["K", "Key: advertise", "k_s = x_s W_K", "“What do I hold?”", "accent2"],
    ["V", "Value: share", "v_s = x_s W_V", "“What I pass on if asked.”", "accent2"],
  ];
  qkv.forEach(([letter, head, eq, gloss, col], i) => {
    const x = MARGIN + i * 4.1, b = i + 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.8, w: 3.8, h: 2.3, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: name(b, "qkv card") });
    s.addText(letter, { shape: pres.shapes.OVAL, x: x + 0.25, y: 2.05, w: 0.7, h: 0.7, fill: { color: C[col] },
      color: C.background1, fontSize: 24, bold: true, fontFace: MATH_FONT, align: "center", valign: "middle", margin: 0, objectName: name(b, "qkv letter") });
    s.addText(head, { x: x + 1.12, y: 2.05, w: 2.55, h: 0.7, fontSize: 20, bold: true, color: C.text1, valign: "middle",
      margin: 0, objectName: name(b, "qkv head"), isTextBox: true });
    s.addText([
      ...d.math(eq, { fontFace: MATH_FONT, fontSize: 24, color: C.text1, breakLine: true }),
      { text: gloss, options: { fontSize: 16, italic: true, color: C.accent6 } },
    ], { x: x + 0.25, y: 2.95, w: 3.3, h: 1.2, margin: 0, valign: "top", paraSpaceAfter: 6, objectName: name(b, "qkv body"), isTextBox: true });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 4.5, w: W - 2 * MARGIN, h: 1.9, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: name(4, "equation frame") });
  s.addText(d.math("α_{ts} = softmax_s( q_t · k_s / √d_k )          y_t = Σ_s α_{ts} v_s"),
    { x: MARGIN + 0.35, y: 4.75, w: W - 2 * MARGIN - 0.7, h: 0.8, fontFace: MATH_FONT, fontSize: 30, color: C.text1,
    margin: 0, valign: "middle", objectName: name(4, "equation"), isTextBox: true });
  s.addText("Each output is a weighted average of values. The weights come from how well queries match keys.", {
    x: MARGIN + 0.35, y: 5.7, w: W - 2 * MARGIN - 0.7, h: 0.5, fontSize: 18, color: C.accent6, margin: 0,
    objectName: name(4, "equation gloss"), isTextBox: true });

  // ---------------------------------------------------------------- 5. Head 1: q, k, v, scores (toy)
  s = d.contentSlide({ beat: "toy", title: "Head 1 reads “contact north armor”", badge: "⑥a ⑥c", section: SEC.core,
    notes: "[13:00–18:00] WT-GPT head 1 has head size 1, so q, k and v are single numbers and the scale √1 = 1.\n" +
      "Embeddings come from the embedding table (book: The Watchtower Net). Dimension 1 is 'threat', dimension 2 is 'place'.\n" +
      "Click 1: q = half the place coordinate. Click 2: k and v are the threat coordinate.\n" +
      "Click 3: scores S = q kᵀ. Have them compute row 2 before you reveal it: 1×2, 1×1, 1×2.\n" +
      "Click 4: row 2 is 'north' asking. contact and armor both answer loudly, but armor is in the future." });
  s.addText([
    ...d.math("w_Q = [0, ½]     w_K = [1, 0]     w_V = [1, 0]", { fontFace: MATH_FONT, fontSize: 22, breakLine: true }),
    { text: "Head size 1, so each q, k, v is one number and the scale √dₖ = 1.", options: { fontSize: 15, color: C.accent6, italic: true } },
  ], { x: MARGIN, y: 1.62, w: 6.4, h: 0.75, fontSize: 18, color: C.text1, margin: 0, valign: "top", objectName: "head weights", isTextBox: true });
  const toks = ["contact", "north", "armor"], X = [[2, 1], [1, 2], [2, -1]];
  const Q = [0.5, 1, -0.5], K = [2, 1, 2];
  d.matrix(s, {
    x: MARGIN, y: 3.05, cw: 1.12, ch: 0.68, fontSize: 19, rowLabels: toks, colLabels: ["xₜ", "qₜ", "kₜ", "vₜ"], label: "Per word",
    values: toks.map((_, t) => [`[${X[t].join(", ").replace(/-/g, "−")}]`, String(Q[t]).replace("-", "−"), K[t], K[t]]),
    build: (r, c) => (c === 0 ? 0 : c === 1 ? 1 : 2),
    style: (r, c) => (c === 1 ? { color: C.accent2 } : c >= 2 ? { color: C.accent4 } : {}),
  });
  const S = [[1, 0.5, 1], [2, 1, 2], [-1, -0.5, -1]];
  d.matrix(s, {
    x: 6.85, y: 3.05, cw: 1.2, ch: 0.68, fontSize: 19, rowLabels: toks, colLabels: toks, label: "Scores  S = q kᵀ   ⑥c",
    values: S.map((r) => r.map((v) => String(v).replace("-", "−"))), buildAll: 3,
    style: (r) => (r === 1 ? { fill: C.background2 } : {}),
  });
  s.addText("Row 2 is “north” asking. Both “contact” and “armor” answer loudly, but “armor” hasn’t been said yet.", {
    x: 6.85, y: 5.75, w: 5.9, h: 0.9, fontSize: 17, color: C.text1, margin: 0, valign: "top", objectName: name(4, "row2 note"), isTextBox: true });

  // ---------------------------------------------------------------- 6. The mask (concept)
  pres.addSection({ title: SEC.mask });
  s = d.contentSlide({ beat: "concept", title: "Block the future: −∞ before the softmax", badge: "⑥d", section: SEC.mask,
    notes: "[18:00–22:00] Why: position t is trained to predict word t+1. If it can see t+1, it copies the answer.\n" +
      "Clicks 1–3: three tempting fixes. Ask the room to vote on each before revealing the verdict.\n" +
      "Zero scores still give e⁰ = 1. Zeroing weights after the softmax breaks the rows' sum of 1. Only −∞ before the softmax works, because e^−∞ = 0 and the softmax renormalizes over the past.\n" +
      "Note the diagonal is never masked, so no row is all −∞ (no NaN)." });
  const n = 4, cell = 0.5, mx = MARGIN + 0.2, my = 2.0;
  for (let t = 0; t < n; t++) for (let u = 0; u < n; u++) {
    const ok = u <= t;
    s.addText(ok ? "0" : "−∞", { shape: pres.shapes.RECTANGLE, x: mx + u * cell, y: my + t * cell, w: cell, h: cell,
      fill: { color: ok ? C.accent4 : C.background1 }, line: { color: C.accent6, width: 0.75 }, color: ok ? C.background1 : C.text1,
      fontSize: 13, fontFace: MATH_FONT, align: "center", valign: "middle", margin: 0, objectName: "mask cell" });
  }
  s.addText("M: past and present allowed, future blocked", { x: MARGIN, y: my + n * cell + 0.15, w: 4.2, h: 0.6, fontSize: 14,
    color: C.accent6, margin: 0, valign: "top", objectName: "mask caption", isTextBox: true });
  s.addText("Y = softmax( QKᵀ/√dₖ + M ) V", { x: MARGIN, y: 5.1, w: 4.6, h: 0.6, fontFace: MATH_FONT, fontSize: 22,
    color: C.accent4, margin: 0, objectName: "mask equation", isTextBox: true });
  const opts = [
    ["Set future scores to 0", "e⁰ = 1, so the future still gets weight", "✗  leaks", "C00000"],
    ["Zero future weights after the softmax", "rows no longer sum to 1; outputs shrink", "✗  wrong scale", "C00000"],
    ["Set future scores to −∞ before the softmax", "e^−∞ = 0, and the softmax renormalizes over the past", "✓  correct", null],
  ];
  opts.forEach(([what, why, verdict, bad], i) => {
    const y = 1.85 + i * 1.3, b = i + 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.4, y, w: 7.33, h: 1.1, rectRadius: 0.1,
      fill: { color: bad ? C.background2 : C.background1 }, line: { color: bad ? C.background2 : C.accent3, width: 2 }, objectName: name(b, "option card") });
    s.addText([
      { text: what, options: { bold: true, fontSize: 18, color: C.text1, breakLine: true } },
      { text: why, options: { fontSize: 15, color: C.accent6 } },
    ], { x: 5.65, y: y + 0.12, w: 5.0, h: 0.86, margin: 0, valign: "middle", objectName: name(b, "option text"), isTextBox: true });
    s.addText(verdict, { x: 10.7, y: y + 0.12, w: 1.85, h: 0.86, fontSize: 18, bold: true, align: "right", valign: "middle",
      color: bad ? bad : C.accent3, margin: 0, objectName: name(b, "option verdict"), isTextBox: true });
  });
  s.addText("Position t is trained to predict word t+1. If it can see word t+1, it simply copies the answer.", {
    x: 5.4, y: 5.85, w: 7.33, h: 0.7, fontSize: 16, italic: true, color: C.text1, margin: 0, valign: "top", objectName: name(4, "why mask"), isTextBox: true });

  // ---------------------------------------------------------------- 7. Mask, softmax, mix (toy)
  s = d.contentSlide({ beat: "toy", title: "Mask, softmax, mix: “north” sees how it began", badge: "⑥d ⑥e ⑥f", section: SEC.mask,
    notes: "[22:00–27:00] Click 1: mask the scores from slide 5. Click 2: softmax each row. Row 2 is e², e¹ over 10.107 = 0.731, 0.269.\n" +
      "Click 3: y₂ = 0.731·2 + 0.269·1 = 1.731. Have them do it.\n" +
      "Click 4: run the same head on 'clear north over'. Row 2 scores are −2 and 1, weights 0.047 and 0.953, so y₂ = 0.858.\n" +
      "Answer the title-slide question: the same word 'north' now has two different outputs, depending on the first word. The bigram model gave 3/4 both times. Later layers turn 1.731 into 'armor' and 0.858 into 'over'." });
  const NI = "−∞";
  d.matrix(s, {
    x: MARGIN, y: 2.0, cw: 0.92, ch: 0.46, fontSize: 15, rowLabels: toks, colLabels: toks, label: "S + M   ⑥d",
    values: [["1", NI, NI], ["2", "1", NI], ["−1", "−0.5", "−1"]], buildAll: 1,
    style: (r, c) => (c > r ? { fill: C.background2, color: C.accent6 } : {}),
  });
  d.matrix(s, {
    x: MARGIN, y: 4.45, cw: 0.92, ch: 0.46, fontSize: 15, rowLabels: toks, colLabels: toks, label: "A = softmax(rows)   ⑥e",
    values: [["1", "0", "0"], ["0.731", "0.269", "0"], ["0.274", "0.452", "0.274"]], buildAll: 2,
    style: (r) => (r === 1 ? { fill: C.background2 } : {}),
  });
  s.addText([
    { text: "⑥f  y₂ = 0.731 · 2 + 0.269 · 1 = ", options: {} },
    { text: "1.731", options: { bold: true, color: C.accent1 } },
  ], { x: 5.0, y: 1.6, w: 7.7, h: 0.55, fontFace: MATH_FONT, fontSize: 22, color: C.text1, margin: 0,
    objectName: name(3, "y2 calc"), isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.0, y: 2.55, w: 3.65, h: 2.2, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: C.accent1, width: 2 }, objectName: name(3, "contact card") });
  d.stat(s, { x: 5.3, y: 2.7, w: 3.1, value: "1.731", label: "contact north ___\nthe threat is carried forward → “armor”", color: "accent1", build: 3 });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.05, y: 2.55, w: 3.65, h: 2.2, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: C.accent3, width: 2 }, objectName: name(4, "clear card") });
  d.stat(s, { x: 9.35, y: 2.7, w: 3.1, value: "0.858", label: "clear north ___\nweights 0.047, 0.953 → “over”", color: "accent3", build: 4 });
  s.addText("Same word, two different outputs, because attention looked back at the first word. The bigram model said ¾ both times.", {
    x: 5.0, y: 5.05, w: 7.7, h: 0.9, fontSize: 18, bold: true, color: C.text1, margin: 0, valign: "top", objectName: name(4, "answer"), isTextBox: true });

  // ---------------------------------------------------------------- 8. Leakage (field)
  pres.addSection({ title: SEC.field });
  s = d.contentSlide({ beat: "field", title: "Forget the mask and the model cheats", badge: "⑥d", section: SEC.field,
    notes: "[27:00–31:00] Click 1: the same head with no mask. 'north' now spends 42% of its attention on 'armor', the very word it is being trained to predict.\n" +
      "Click 2: the notebook's Mission: The Cheating Model. Same tiny model and data, mask removed: training loss 0.005 against 0.232. Looks like a triumph.\n" +
      "Click 3: at generation time the future does not exist, so the leaky model produces garbage.\n" +
      "Field rule: a validation loss that is too good to be true usually means a missing or transposed mask. Test behavior, not shapes." });
  s.addText("“north” without a mask: where its attention goes", { x: MARGIN, y: 1.7, w: 6.0, h: 0.4, fontSize: 18, bold: true,
    color: C.text1, margin: 0, objectName: name(1, "leak title"), isTextBox: true });
  s.addChart(pres.charts.BAR, [{ name: "weight", labels: ["contact", "north", "armor (future)"], values: [0.422, 0.155, 0.422] }], {
    x: MARGIN - 0.1, y: 2.15, w: 6.0, h: 3.0, barDir: "col", chartColors: [d.THEME.colors.accent6, d.THEME.colors.accent6, "C00000"],
    showValue: true, dataLabelFormatCode: "0.0%", dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: d.THEME.colors.dk1,
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 15, catAxisLabelColor: d.THEME.colors.dk1,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 0.55, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 70, objectName: name(1, "leak chart"),
  });
  s.addText("42% on the word it is supposed to predict", { x: MARGIN, y: 5.25, w: 6.0, h: 0.45, fontSize: 16, italic: true,
    color: "C00000", margin: 0, objectName: name(1, "leak note"), isTextBox: true });
  d.stat(s, { x: 7.1, y: 1.65, w: 2.7, value: "0.005", label: "training loss, mask removed", color: "accent6", build: 2 });
  d.stat(s, { x: 10.0, y: 1.65, w: 2.7, value: "0.232", label: "training loss, masked", color: "accent3", build: 2 });
  s.addText("Notebook: Mission: The Cheating Model", { x: 7.1, y: 3.35, w: 5.6, h: 0.35, fontSize: 13, color: C.accent6,
    margin: 0, objectName: name(2, "nb ref"), isTextBox: true });
  d.card(s, { x: 7.1, y: 3.95, w: 5.63, h: 1.75, build: 3, head: "…and then it writes garbage",
    body: "At generation time the future doesn’t exist yet. A loss that looks too good to be true usually means a missing or transposed mask." });
  s.addText("Test behavior, not shapes: change a future token, and earlier outputs must not move.", { x: MARGIN, y: 6.1, w: W - 2 * MARGIN,
    h: 0.5, fontSize: 18, bold: true, color: C.accent3, margin: 0, objectName: name(3, "field rule"), isTextBox: true });

  // ---------------------------------------------------------------- 9. GPT-2 at scale (field)
  s = d.contentSlide({ beat: "field", title: "In GPT-2: 144 heads, one mask, a lot of memory", badge: "④ ⑥d", section: SEC.field,
    notes: "[31:00–34:00] OpenAI's TensorFlow code uses −1e10 as a finite stand-in for −∞. PyTorch ports store the triangle as the attn.bias buffer of shape (1, 1, 1024, 1024): saved with the model, never trained. We skip it when loading weights in L27.\n" +
      "Clicks 1–3: the size argument from Example 22.4. Half the scores are computed and then thrown away, and storing them all for a batch of 16 is about 9 GiB. That is why FlashAttention exists (L34)." });
  d.code(s, { x: MARGIN, y: 1.75, w: 6.6, h: 1.25, fontSize: 15,
    text: "# OpenAI GPT-2 (TensorFlow), b = lower triangle\nw = w*b - 1e10*(1-b)" });
  d.code(s, { x: MARGIN, y: 3.2, w: 6.6, h: 1.25, fontSize: 15,
    text: "# our head (PyTorch)\nscores = scores.masked_fill(~mask[:, :T, :T],\n                            float(\"-inf\"))" });
  s.addText([
    { text: "attn.bias", options: { fontFace: CODE_FONT, bold: true, color: C.accent4 } },
    { text: "  (1, 1, 1024, 1024): the mask is a buffer, not a weight. Saved with the model, never trained, and skipped when we load OpenAI’s weights in L27.", options: { color: C.text1 } },
  ], { x: MARGIN, y: 4.7, w: 6.6, h: 1.2, fontSize: 16, margin: 0, valign: "top", objectName: "buffer note", isTextBox: true });
  d.stat(s, { x: 7.75, y: 1.6, w: 4.98, value: "1,048,576", label: "scores per head at T = 1024", color: "accent4", build: 1, size: 40 });
  d.stat(s, { x: 7.75, y: 3.15, w: 4.98, value: "50.05%", label: "survive the mask; the rest are computed, then thrown away", color: "accent4", build: 2, size: 40 });
  d.stat(s, { x: 7.75, y: 4.7, w: 4.98, value: "576 MiB", label: "of scores per sequence across 12 layers × 12 heads → FlashAttention, L34", color: "accent1", build: 3, size: 40 });

  // ---------------------------------------------------------------- 10. Worksheet (your turn)
  pres.addSection({ title: SEC.turn });
  s = d.contentSlide({ beat: "turn", title: "Operation Watchtower: 20 minutes", badge: "⑥c–⑥f", section: SEC.turn,
    notes: "[34:00–52:00] Hand out the L22 worksheet. Pairs are fine.\n" +
      "Walk the room during problem 3; it is the full hand calculation. At about 50:00, debrief problem 3(d) (leakage) and problem 5 (which code is correct).\n" +
      "Solutions are in book/worksheets/L22_worksheet_solutions.pdf." });
  const probs = [
    ["1", "The averaging trick", "2 min", "Y = AX"], ["2", "Mask, then softmax", "4 min", "⑥d ⑥e"],
    ["3", "Causal self-attention by hand", "6 min", "⑥c–⑥f + leakage check"], ["4", "Shape tracing", "2 min", "(B, T, T)"],
    ["5", "Debrief the code", "3 min", "which mask is right?"], ["6", "Why it is safe", "3 min", "explain in words"],
  ];
  probs.forEach(([num, head, min, tag], i) => {
    const col = i % 3, row = Math.floor(i / 3), x = MARGIN + col * 4.1, y = 1.85 + row * 2.0;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.85, h: 1.75, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: "problem card" });
    s.addText(num, { shape: pres.shapes.OVAL, x: x + 0.22, y: y + 0.22, w: 0.55, h: 0.55, fill: { color: C.accent4 },
      color: C.background1, fontSize: 18, bold: true, align: "center", valign: "middle", margin: 0, objectName: "problem number" });
    s.addText(min, { x: x + 2.6, y: y + 0.22, w: 1.05, h: 0.55, fontSize: 14, color: C.accent6, align: "right", valign: "middle",
      margin: 0, objectName: "problem time", isTextBox: true });
    s.addText([
      { text: head, options: { fontSize: 19, bold: true, color: C.text1, breakLine: true } },
      { text: tag, options: { fontSize: 15, color: C.accent6 } },
    ], { x: x + 0.22, y: y + 0.9, w: 3.4, h: 0.9, margin: 0, valign: "top", objectName: "problem text", isTextBox: true });
  });
  s.addText("We debrief problems 3(d) and 5 together at 50:00.", { x: MARGIN, y: 5.95, w: W - 2 * MARGIN, h: 0.45, fontSize: 17,
    italic: true, color: C.text1, margin: 0, objectName: "debrief note", isTextBox: true });

  // ---------------------------------------------------------------- 11. Close
  s = pres.addSlide({ masterName: "Close (dark)", sectionTitle: SEC.turn });
  s.addText("What to carry out of the room", { placeholder: "title" });
  const takeaways = [
    ["Self-attention", "every word mixes in earlier words, weighted by query–key match"],
    ["The causal mask", "−∞ on future scores, before the softmax"],
    ["Leakage", "a loss that is too good to be true; test behavior, not shapes"],
  ];
  takeaways.forEach(([h, t], i) => {
    s.addText([
      { text: h, options: { bold: true, color: C.accent1, breakLine: true } },
      { text: t, options: { color: C.background1 } },
    ], { x: MARGIN, y: 1.85 + i * 1.2, w: 8.2, h: 1.0, fontSize: 20, margin: 0, valign: "top", objectName: "takeaway", isTextBox: true });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.2, y: 1.85, w: 3.53, h: 2.55, rectRadius: 0.12, fill: { color: C.background1 },
    line: { color: C.background1 }, objectName: "next card" });
  s.addText([
    { text: "NEXT · L23", options: { bold: true, fontSize: 13, color: C.accent4, charSpacing: 2, breakLine: true } },
    { text: "Multi-Head Attention", options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } },
    { text: "WT-GPT gets head 2, and 2 heads × size 1 = C. GPT-2: 12 × 64 = 768.", options: { fontSize: 16, color: C.text1 } },
  ], { x: 9.45, y: 2.05, w: 3.05, h: 2.2, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: "next text", isTextBox: true });
  s.addText("Before L23: finish the L22 practice problems and the notebook’s Cheating Model mission.", { x: MARGIN, y: 5.9,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 16, italic: true, color: C.background2, margin: 0, objectName: "homework", isTextBox: true });
  s.addNotes("[52:00–53:00] Read the three takeaways. Preview L23: head 2 of WT-GPT.");

  return d;
};
