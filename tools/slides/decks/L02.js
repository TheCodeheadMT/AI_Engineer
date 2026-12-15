// L02: Linear Algebra I: Vectors, Dot Products, and Similarity. 53-minute lesson, 12 slides.
//   0-5    ORIENT      title, the course map, objectives
//   5-9    FIELD       1843 to 2013: Hamilton, Gibbs, Salton, Mikolov
//   9-12   TOY         Example 2.1, the embedding table as arrows
//   12-15  CONCEPT     the dot product, two ways
//   15-18  TOY         Example 2.2, contact against every word
//   18-22  TOY         Example 2.3, cosine similarity and the divide-by-5 trap
//   22-25  TOY         Example 2.4, projection
//   25-28  TOY         Example 2.5, an attention score is a dot product
//   28-33  FIELD       GPT-2's embedding table; embeddings and retrieval now
//   33-51  YOUR TURN   Operation True Bearing worksheet
//   51-53  close
// Every Watchtower number here is pinned by tests/test_toy.py; the GPT-2 numbers come from the run notebook.
"use strict";
const { makeDeck } = require("../lib/course_deck");

module.exports = function build() {
  const d = makeDeck({ lesson: "L02", title: "Linear Algebra I: Vectors, Dot Products, and Similarity", module: "Module 1: Math & Machinery" });
  const { pres, C, W, MARGIN, MATH_FONT, CODE_FONT, name } = d;
  const SEC = { open: "Orient", core: "Vectors", sim: "Similarity", field: "In the field", turn: "Your turn" };

  // ---------------------------------------------------------------- 1. Title
  pres.addSection({ title: SEC.open });
  let s = pres.addSlide({ masterName: "Title (dark)", sectionTitle: SEC.open });
  s.addText("L02 · MODULE 1 · MATH & MACHINERY", { placeholder: "kicker" });
  s.addText("Linear Algebra I: Vectors, Dot Products, and Similarity", { placeholder: "title" });
  s.addText("How does a model tell that two words are alike?", { placeholder: "subtitle" });
  d.image(s, "map_full.png", { x: 8.45, y: 1.45, w: 4.28, h: 3.87, objectName: "course map" });
  s.addText("The course map: the machine we build this semester", { x: 8.45, y: 5.42, w: 4.28, h: 0.35, fontSize: 12,
    color: C.background2, margin: 0, isTextBox: true, objectName: "map caption" });
  s.addNotes(
    "[00:00–02:00] Ask the question on the slide. GPT-2 never sees a word: it swaps each token for 768 numbers before the first layer.\n" +
    "Today we work with the Watchtower Net's version: 2 numbers per word, small enough to draw on the board.");

  // ---------------------------------------------------------------- 2. Where we are
  s = d.contentSlide({ beat: "orient", title: "Every token becomes a vector", badge: "② ③ ⑥c", section: SEC.open,
    notes: "[02:00–05:00] On the map: the token embedding ② turns each token into a vector, the position embedding ③ adds a vector for its position, and the attention scores ⑥c compare vectors with dot products.\n" +
      "Read the three objectives. The chapter lists five; the worksheet also covers projection (objective 4) and the GPT-2 sizes (objective 5)." });
  d.image(s, "map_L02_panel.png", { x: MARGIN, y: 2.0, w: 4.2, h: 3.8, objectName: "map L02 view" });
  const objectives = [
    ["Lengths, sums and averages", "of word vectors from the Watchtower table"],
    ["The dot product", "from coordinates, or from lengths and an angle"],
    ["Cosine similarity", "rank words by direction, and know when dividing by 5 is wrong"],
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

  // ---------------------------------------------------------------- 3. History (field)
  pres.addSection({ title: SEC.core });
  s = d.contentSlide({ beat: "field", title: "1843 to 2013: from a bridge to word vectors", badge: "②", section: SEC.core,
    notes: "[05:00–09:00] Click 1: Hamilton, 16 October 1843, walking to the Royal Irish Academy along the Royal Canal. His sons had been asking 'Well, Papa, can you multiply triplets?' He cut i² = j² = k² = ijk = −1 into the stone of the bridge.\n" +
      "Click 2: Gibbs at Yale had a pamphlet printed for his students, 1881–84, marked 'not published'. His 'direct product' is today's dot product, in both forms.\n" +
      "Click 3: Salton at Cornell, November 1975. Every document is a vector of term weights; compare by angle to find the documents that match a request.\n" +
      "Click 4: Mikolov's group at Google, 2013. The vectors are learned from text; king − man + woman lands nearest queen. GPT-2 starts from the same kind of learned table." });
  const eras = [
    ["1843", "Hamilton", "i² = j² = k² = ijk = −1", "cut into a Dublin bridge: multiplying in 3-D needs four numbers", "accent6"],
    ["1881–84", "Gibbs", "α . β", "the direct product: lengths times the cosine of the angle, or xx′ + yy′ + zz′", "accent4"],
    ["1975", "Salton", "angle", "documents as vectors of term weights; similar documents point the same way", "accent3"],
    ["2013", "Mikolov", "king − man + woman", "lands nearest queen: vectors learned from text", "accent1"],
  ];
  eras.forEach(([year, who, big, what, col], i) => {
    const x = MARGIN + i * 3.08, b = i + 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.8, w: 2.9, h: 4.1, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: name(b, "era card") });
    s.addText([
      { text: year, options: { fontSize: 15, bold: true, color: C[col], charSpacing: 1.5, breakLine: true } },
      { text: who, options: { fontSize: 24, bold: true, color: C.text1 } },
    ], { x: x + 0.22, y: 2.0, w: 2.5, h: 0.95, margin: 0, valign: "top", objectName: name(b, "era head"), isTextBox: true });
    s.addText(big, { x: x + 0.22, y: 3.05, w: 2.5, h: 0.9, fontSize: 19, bold: true, fontFace: MATH_FONT, color: C[col],
      margin: 0, valign: "middle", objectName: name(b, "era formula"), isTextBox: true });
    s.addText(what, { x: x + 0.22, y: 4.05, w: 2.5, h: 1.7, fontSize: 14, color: C.text1, margin: 0, valign: "top",
      objectName: name(b, "era text"), isTextBox: true });
  });

  // ---------------------------------------------------------------- 4. Example 2.1 (toy)
  s = d.contentSlide({ beat: "toy", title: "Seven words, seven arrows", badge: "②", section: SEC.core,
    notes: "[09:00–12:00] Example 2.1. Dimension 1 is roughly threat, dimension 2 roughly place.\n" +
      "Click 1: length of contact: √(4 + 1) = √5. Every row has one 2 and one 1, so all seven sit on a circle of radius √5.\n" +
      "Click 2: contact + north = [3, 3], length 3√2 ≈ 4.243, off the circle. 2·contact = [4, 2]: same direction, twice as long.\n" +
      "Click 3: the average [1.5, 1.5]. This is the first attempt at attention in L22: average the vectors of the words so far." });
  d.image(s, "embeddings.png", { x: MARGIN, y: 1.7, w: 4.9, h: 4.9, objectName: "embedding figure" });
  d.card(s, { x: 5.85, y: 1.75, w: 6.88, h: 1.35, build: 1, head: "Length (norm)",
    body: "‖contact‖ = √(2² + 1²) = √5 ≈ 2.236. All seven words have length √5." });
  d.card(s, { x: 5.85, y: 3.25, w: 6.88, h: 1.35, build: 2, head: "Sum and scalar multiple",
    body: "contact + north = [3, 3], length 3√2 ≈ 4.243.   2 · contact = [4, 2]." });
  d.card(s, { x: 5.85, y: 4.75, w: 6.88, h: 1.35, build: 3, head: "Average",
    body: "½ (contact + north) = [1.5, 1.5]: off the circle. L22 starts attention from this average." });

  // ---------------------------------------------------------------- 5. Dot product (concept)
  s = d.contentSlide({ beat: "concept", title: "The dot product: one number from two vectors", badge: "⑥c", section: SEC.core,
    notes: "[12:00–15:00] Two formulas, one number. Multiply matching entries and add; or lengths times the cosine of the angle. Gibbs wrote both in his 1881–84 pamphlet.\n" +
      "Click 1: the sign tells the angle. Positive: same general way. Zero: right angles. Negative: away.\n" +
      "Click 2: a vector with itself gives its squared length: contact · contact = 5." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 1.8, w: W - 2 * MARGIN, h: 1.9, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: "equation frame" });
  s.addText(d.math("a · b = a_1 b_1 + a_2 b_2 + ⋯ + a_C b_C"), { x: MARGIN + 0.35, y: 1.95, w: W - 2 * MARGIN - 0.7, h: 0.75,
    fontFace: MATH_FONT, fontSize: 28, color: C.text1, margin: 0, valign: "middle", objectName: "algebraic", isTextBox: true });
  s.addText("= ‖a‖ ‖b‖ cos θ", { x: MARGIN + 0.35, y: 2.75, w: W - 2 * MARGIN - 0.7, h: 0.75,
    fontFace: MATH_FONT, fontSize: 28, color: C.text1, margin: 0, valign: "middle", objectName: "geometric", isTextBox: true });
  const signs = [["> 0", "same general way", "θ < 90°", C.accent3], ["= 0", "at right angles (orthogonal)", "θ = 90°", C.accent6], ["< 0", "pointing away", "θ > 90°", "C00000"]];
  signs.forEach(([v, t, ang, col], i) => {
    const x = MARGIN + i * 4.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.0, w: 3.85, h: 1.5, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: col, width: 2 }, objectName: name(1, "sign card") });
    s.addText([
      { text: `a · b ${v}`, options: { fontSize: 22, bold: true, fontFace: MATH_FONT, color: col, breakLine: true } },
      { text: `${t}, ${ang}`, options: { fontSize: 15, color: C.text1 } },
    ], { x: x + 0.22, y: 4.15, w: 3.4, h: 1.2, margin: 0, valign: "top", objectName: name(1, "sign text"), isTextBox: true });
  });
  s.addText("a · a = ‖a‖²:   contact · contact = 4 + 1 = 5", { x: MARGIN, y: 5.85, w: W - 2 * MARGIN, h: 0.5, fontSize: 20,
    fontFace: MATH_FONT, bold: true, color: C.text1, margin: 0, objectName: name(2, "self dot"), isTextBox: true });

  // ---------------------------------------------------------------- 6. Example 2.2 (toy)
  pres.addSection({ title: SEC.sim });
  s = d.contentSlide({ beat: "toy", title: "contact against every word", badge: "⑥c", section: SEC.sim,
    notes: "[15:00–18:00] Example 2.2. contact = [2, 1], so each dot product is 2·(first) + 1·(second). Have them call out each one before the click.\n" +
      "Clicks 1–7 reveal the row: 5, −3, 4, 0, 3, 0, −4.\n" +
      "Click 8: north and armor point with contact; south and over are at right angles; clear and <eot> point away." });
  const words = ["contact", "clear", "north", "south", "armor", "over", "<eot>"];
  const vecs = ["[2, 1]", "[−2, 1]", "[1, 2]", "[−1, 2]", "[2, −1]", "[1, −2]", "[−1, −2]"];
  const dots = [5, -3, 4, 0, 3, 0, -4];
  words.forEach((w, i) => {
    const x = MARGIN + i * 1.76, b = i + 1, v = dots[i];
    const col = v > 0 ? C.accent3 : v < 0 ? "C00000" : C.accent6;
    s.addText(w, { x, y: 1.8, w: 1.66, h: 0.45, fontSize: 17, bold: true, fontFace: CODE_FONT, color: C.text1, align: "center",
      margin: 0, objectName: "word", isTextBox: true });
    s.addText(vecs[i], { x, y: 2.3, w: 1.66, h: 0.45, fontSize: 17, fontFace: MATH_FONT, color: C.accent6, align: "center",
      margin: 0, objectName: "vector", isTextBox: true });
    s.addText(String(v).replace("-", "−"), { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x, y: 2.95, w: 1.66, h: 1.0,
      fill: { color: C.background2 }, line: { color: col, width: 2 }, color: col, fontSize: 32, bold: true, fontFace: MATH_FONT,
      align: "center", valign: "middle", margin: 0, objectName: name(b, "dot value") });
  });
  s.addText("contact · w = 2 · w₁ + 1 · w₂", { x: MARGIN, y: 4.25, w: W - 2 * MARGIN, h: 0.5, fontSize: 20, fontFace: MATH_FONT,
    color: C.text1, margin: 0, objectName: "rule", isTextBox: true });
  d.card(s, { x: MARGIN, y: 4.95, w: W - 2 * MARGIN, h: 1.35, build: 8, head: "Read the signs",
    body: "north and armor point with contact. south and over are at right angles to it. clear and <eot> point away. contact with itself: 5 = (√5)²." });

  // ---------------------------------------------------------------- 7. Example 2.3 (toy)
  s = d.contentSlide({ beat: "toy", title: "Cosine similarity: divide by both lengths", badge: "⑥c", section: SEC.sim,
    notes: "[18:00–22:00] Example 2.3. cos = a·b / (‖a‖‖b‖). Every Watchtower word has length √5, so the denominator is always 5.\n" +
      "Click 1: the ranking for contact: north 0.8, armor 0.6, south 0, over 0, clear −0.6, <eot> −0.8. Nearest neighbor: north.\n" +
      "Click 2: north and <eot> give −5/5 = −1: exact opposites.\n" +
      "Click 3: the trap. s = [3, 3] is not length √5. s · armor = 3, and 3/5 = 0.6 is wrong. The real cosine is 3 / (3√2 · √5) = 1/√10 ≈ 0.316.\n" +
      "OpenAI's current embeddings come back at length 1, so their docs say you can use the dot product as the cosine." });
  s.addText(d.math("cos(a, b) = a · b / (‖a‖ ‖b‖)"), { x: MARGIN, y: 1.7, w: 7.0, h: 0.6, fontFace: MATH_FONT, fontSize: 26,
    color: C.text1, margin: 0, valign: "middle", objectName: "cosine", isTextBox: true });
  s.addText("Watchtower: ‖a‖ ‖b‖ = √5 · √5 = 5", { x: 7.8, y: 1.75, w: 4.9, h: 0.5, fontSize: 16, color: C.accent6,
    margin: 0, valign: "middle", objectName: "shortcut", isTextBox: true });
  const ranks = [["north", "0.8"], ["armor", "0.6"], ["south", "0"], ["over", "0"], ["clear", "−0.6"], ["<eot>", "−0.8"]];
  s.addText("nearest to contact", { x: MARGIN, y: 2.5, w: 5.5, h: 0.4, fontSize: 15, bold: true, color: C.text1, margin: 0,
    objectName: name(1, "rank head"), isTextBox: true });
  ranks.forEach(([w, c], i) => {
    const y = 2.95 + i * 0.55;
    s.addShape(pres.shapes.RECTANGLE, { x: MARGIN, y, w: 5.5, h: 0.48, fill: { color: i % 2 ? C.background1 : C.background2 },
      line: { color: C.background2 }, objectName: name(1, "rank bg") });
    s.addText(w, { x: MARGIN + 0.2, y, w: 3.0, h: 0.48, fontSize: 17, fontFace: CODE_FONT, bold: i === 0, color: i === 0 ? C.accent1 : C.text1,
      valign: "middle", margin: 0, objectName: name(1, "rank word"), isTextBox: true });
    s.addText(c, { x: MARGIN + 3.6, y, w: 1.7, h: 0.48, fontSize: 18, fontFace: MATH_FONT, color: C.text1, align: "right",
      valign: "middle", margin: 0, objectName: name(1, "rank value"), isTextBox: true });
  });
  d.card(s, { x: 6.6, y: 2.5, w: 6.13, h: 1.35, build: 2, head: "An exact opposite",
    body: "north · <eot> = −1 − 4 = −5, so cos = −5 / 5 = −1." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.6, y: 4.05, w: 6.13, h: 2.2, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: "C00000", width: 2 }, objectName: name(3, "trap card") });
  s.addText([
    { text: "The divide-by-5 trap", options: { fontSize: 18, bold: true, color: "C00000", breakLine: true } },
    { text: "s = [3, 3] has length 3√2, not √5.  s · armor = 3.", options: { fontSize: 16, color: C.text1, breakLine: true } },
    { text: "3 / 5 = 0.6  ✗", options: { fontSize: 18, fontFace: MATH_FONT, color: "C00000", breakLine: true } },
    { text: "3 / (3√2 · √5) = 1/√10 ≈ 0.316  ✓", options: { fontSize: 18, fontFace: MATH_FONT, bold: true, color: C.text1 } },
  ], { x: 6.82, y: 4.2, w: 5.7, h: 1.95, margin: 0, valign: "top", paraSpaceAfter: 4, objectName: name(3, "trap text"), isTextBox: true });

  // ---------------------------------------------------------------- 8. Example 2.4 (toy)
  s = d.contentSlide({ beat: "toy", title: "Projection: the part that points along", badge: "⑥c", section: SEC.sim,
    notes: "[22:00–25:00] Example 2.4. Draw it on the board: north, contact, and the shadow north casts on contact's line.\n" +
      "Click 1: proj = (north · contact / contact · contact) · contact = 4/5 · [2, 1] = [1.6, 0.8].\n" +
      "Click 2: remainder [−0.6, 1.2]; its dot with contact is −1.2 + 1.2 = 0. Orthogonal.\n" +
      "Click 3: onto the unit vector [1, 0], the threat axis: north · [1, 0] = 1. A dot product with a unit vector reads off one coordinate. That is the key attention head 1 computes in L22." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 1.8, w: W - 2 * MARGIN, h: 1.1, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: "equation frame" });
  s.addText(d.math("proj_u a = (a · u / u · u) u        remainder a − proj_u a is orthogonal to u"), { x: MARGIN + 0.35, y: 1.95,
    w: W - 2 * MARGIN - 0.7, h: 0.8, fontFace: MATH_FONT, fontSize: 24, color: C.text1, margin: 0, valign: "middle",
    objectName: "projection formula", isTextBox: true });
  d.card(s, { x: MARGIN, y: 3.2, w: 3.95, h: 2.4, build: 1, head: "1. Project north onto contact",
    body: ["north · contact = 4,  contact · contact = 5", "⅘ · [2, 1] = [1.6, 0.8]"] });
  d.card(s, { x: MARGIN + 4.12, y: 3.2, w: 3.95, h: 2.4, build: 2, head: "2. Check the remainder",
    body: ["[1, 2] − [1.6, 0.8] = [−0.6, 1.2]", "[−0.6, 1.2] · [2, 1] = 0  ✓"] });
  d.card(s, { x: MARGIN + 8.24, y: 3.2, w: 3.95, h: 2.4, build: 3, head: "3. Onto the threat axis",
    body: ["north · [1, 0] = 1", "One dot product with a unit vector reads off one coordinate: head 1's key (L22)."] });
  s.addText("north = [1.6, 0.8] + [−0.6, 1.2]: along contact, plus at right angles to it.", { x: MARGIN, y: 5.95,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 18, bold: true, color: C.text1, margin: 0, objectName: name(2, "takeaway"), isTextBox: true });

  // ---------------------------------------------------------------- 9. Example 2.5 (toy)
  s = d.contentSlide({ beat: "toy", title: "An attention score is a dot product", badge: "⑥c", section: SEC.sim,
    notes: "[25:00–28:00] Example 2.5. WT-GPT's head 1: query = e · [0, ½], key = e · [1, 0]. Both are dot products.\n" +
      "Click 1: query of north = [1, 2] · [0, ½] = 1.\n" +
      "Click 2: keys are threat coordinates: contact 2, clear −2.\n" +
      "Click 3: scores q·k: 2 after contact, −2 after clear. That is how north 'looks back' and tells a threat report from an all-clear. L22 finishes the job.\n" +
      "Click 4: GPT-2 heads use 64 numbers per query and key; 12 heads × 1024² = 12,582,912 scores per layer." });
  const steps = [
    ["Query of north", "[1, 2] · [0, ½] = 1", 1],
    ["Keys (threat coordinate)", "contact: [2, 1] · [1, 0] = 2      clear: [−2, 1] · [1, 0] = −2", 2],
    ["Scores q · k", "after contact: 1 · 2 = 2      after clear: 1 · (−2) = −2", 3],
  ];
  steps.forEach(([head, body, b], i) => {
    const y = 1.8 + i * 1.15;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y, w: W - 2 * MARGIN, h: 1.0, rectRadius: 0.1, fill: { color: C.background2 },
      line: { color: b === 3 ? C.accent1 : C.background2, width: 2 }, objectName: name(b, "step card") });
    s.addText(head, { x: MARGIN + 0.25, y, w: 3.6, h: 1.0, fontSize: 18, bold: true, color: C.text1, valign: "middle", margin: 0,
      objectName: name(b, "step head"), isTextBox: true });
    s.addText(body, { x: 4.4, y, w: 8.2, h: 1.0, fontSize: 19, fontFace: MATH_FONT, color: C.text1, valign: "middle", margin: 0,
      objectName: name(b, "step body"), isTextBox: true });
  });
  d.stat(s, { x: MARGIN, y: 5.25, w: 3.4, value: "64", label: "numbers in each GPT-2 query and key", color: "accent4", build: 4, size: 40 });
  d.stat(s, { x: MARGIN + 3.8, y: 5.25, w: 4.4, value: "12,582,912", label: "dot products per layer: 12 heads × 1024²", color: "accent1", build: 4, size: 40 });

  // ---------------------------------------------------------------- 10. GPT-2 (field)
  pres.addSection({ title: SEC.field });
  s = d.contentSlide({ beat: "field", title: "GPT-2's table: 50,257 rows of 768", badge: "② ③", section: SEC.field,
    notes: "[28:00–33:00] From the notebook: wte is (50257, 768), 38,597,376 numbers. Nobody told GPT-2 that north and south are related; next-token training put them at cosine 0.893. The nearest neighbors of ' north' are south, east and west.\n" +
      "Click 1: row lengths run from 2.45 to 6.32, so in GPT-2 the dot product mixes length and direction. Use the cosine.\n" +
      "Click 2: in the field. OpenAI's January 2024 embedding models return unit-length vectors, so cosine = dot product, the same condition as our √5 table. GenAI.mil (December 2025) lists retrieval-augmented generation. The release does not say how it retrieves; in the original RAG method (Lewis et al., 2020), the passages with the largest dot product with the question go to the model with it.\n" +
      "Run the notebook before L03." });
  s.addText("Nearest neighbors by cosine (L02 notebook)", { x: MARGIN, y: 1.7, w: 6.4, h: 0.4, fontSize: 16, bold: true,
    color: C.text1, margin: 0, objectName: "nn head", isTextBox: true });
  s.addChart(pres.charts.BAR, [{ name: "cos with ' north'", labels: ["south", "east", "west", "northwest", "northeast"], values: [0.893, 0.81, 0.782, 0.762, 0.754] }], {
    x: MARGIN - 0.1, y: 2.1, w: 6.3, h: 3.2, barDir: "bar", catAxisOrientation: "maxMin", chartColors: [d.THEME.colors.accent4], showValue: true,
    dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: d.THEME.colors.dk1,
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 15, catAxisLabelColor: d.THEME.colors.dk1,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1.05, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 50, objectName: "gpt2 chart",
  });
  s.addText("GPT-2 (124M) token embeddings wte, cosine with “ north”", { x: MARGIN, y: 5.4, w: 6.3, h: 0.4, fontSize: 13,
    color: C.accent6, margin: 0, objectName: "chart source", isTextBox: true });
  d.stat(s, { x: 7.3, y: 1.6, w: 5.43, value: "2.45 – 6.32", label: "row lengths in wte: not equal, so rank by cosine, not by dot product", color: "accent1", build: 1, size: 40 });
  d.card(s, { x: 7.3, y: 3.6, w: 5.43, h: 2.2, build: 2, head: "Now: embeddings and retrieval",
    body: ["Jan 2024: OpenAI embeddings come back at length 1, so cosine = dot product.",
      "Dec 2025: GenAI.mil lists retrieval-augmented generation. In the original RAG method, passages are fetched by dot product with the question."] });

  // ---------------------------------------------------------------- 11. Worksheet (your turn)
  pres.addSection({ title: SEC.turn });
  s = d.contentSlide({ beat: "turn", title: "Operation True Bearing: 18 minutes", badge: "② ⑥c", section: SEC.turn,
    notes: "[33:00–51:00] Hand out the L02 worksheet. Pairs are fine.\n" +
      "Walk the room during problems 3 and 4. At about 48:00, debrief 3(c): the sum [3, −3] is not length √5, so dividing by 5 is wrong.\n" +
      "Solutions are in book/worksheets/L02_worksheet_solutions.pdf." });
  const probs = [
    ["1", "Plot and add", "3 min", "sum, average, length"], ["2", "Take bearings from over", "4 min", "dot products"],
    ["3", "Find the nearest word", "4 min", "cosine, and the trap"], ["4", "Split over along armor", "4 min", "projection"],
    ["5", "From WT-GPT to GPT-2", "3 min", "a score, and wte's shape"],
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
  s.addText("We debrief problem 3(c) together at 48:00.", { x: MARGIN, y: 5.95, w: W - 2 * MARGIN, h: 0.45, fontSize: 17,
    italic: true, color: C.text1, margin: 0, objectName: "debrief note", isTextBox: true });

  // ---------------------------------------------------------------- 12. Close
  s = pres.addSlide({ masterName: "Close (dark)", sectionTitle: SEC.turn });
  s.addText("What to carry out of the room", { placeholder: "title" });
  const takeaways = [
    ["A token is a vector", "2 numbers in WT-GPT, 768 in GPT-2; vectors add, scale and have a length"],
    ["The dot product", "multiply and add, or lengths times cos θ; its sign gives the angle"],
    ["Cosine similarity", "divide by both lengths; every attention score in GPT-2 is a dot product"],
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
    { text: "NEXT · L03", options: { bold: true, fontSize: 13, color: C.accent4, charSpacing: 2, breakLine: true } },
    { text: "Linear Algebra II: Matrices, Tensors, and Shapes", options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } },
    { text: "Stack the seven vectors into a matrix and do every dot product at once.", options: { fontSize: 16, color: C.text1 } },
  ], { x: 9.45, y: 2.05, w: 3.05, h: 2.2, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: "next text", isTextBox: true });
  s.addText("Before L03: run the L02 notebook and finish the L02 practice problems.", { x: MARGIN, y: 5.9,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 16, italic: true, color: C.background2, margin: 0, objectName: "homework", isTextBox: true });
  s.addNotes("[51:00–53:00] Read the three takeaways. Preview L03: E @ contact and X @ X.T, many dot products in one matrix product.");
  return d;
};
