// L03: Linear Algebra II: Matrices, Tensors, and Shapes. 53-minute lesson, 12 slides.
//   0-5    ORIENT      title, the course map, objectives
//   5-9    FIELD       1858 to 2019: Cayley, Strassen, Krizhevsky, GPT-2
//   9-12   CONCEPT     a matrix times a vector, two ways; the shape rule
//   12-15  TOY         Example 3.1, a quarter turn of the table
//   15-19  TOY         Example 3.2, head 1's weights in one matrix; order matters
//   19-22  TOY         Example 3.3, X X^T and q k^T
//   22-25  TOY         Example 3.4, a batch as (B, T, C); broadcasting
//   25-28  TOY         Example 3.5, einsum and the cost of a product
//   28-33  FIELD       Example 3.6, GPT-2's shapes; AlphaEvolve and El Capitan
//   33-51  YOUR TURN   Operation Grid Square worksheet
//   51-53  close
// Every Watchtower number here is pinned by tests/test_toy.py; the GPT-2 numbers come from the run notebook.
"use strict";
const { makeDeck } = require("../lib/course_deck");

module.exports = function build() {
  const d = makeDeck({ lesson: "L03", title: "Linear Algebra II: Matrices, Tensors, and Shapes", module: "Module 1: Math & Machinery" });
  const { pres, C, W, MARGIN, MATH_FONT, CODE_FONT, name } = d;
  const SEC = { open: "Orient", core: "Matrices", shapes: "Shapes", field: "In the field", turn: "Your turn" };

  // ---------------------------------------------------------------- 1. Title
  pres.addSection({ title: SEC.open });
  let s = pres.addSlide({ masterName: "Title (dark)", sectionTitle: SEC.open });
  s.addText("L03 · MODULE 1 · MATH & MACHINERY", { placeholder: "kicker" });
  s.addText("Linear Algebra II: Matrices, Tensors, and Shapes", { placeholder: "title" });
  s.addText("How does GPT-2 do millions of dot products in one step?", { placeholder: "subtitle" });
  d.image(s, "map_full.png", { x: 8.45, y: 1.45, w: 4.28, h: 3.87, objectName: "course map" });
  s.addText("The course map: the machine we build this semester", { x: 8.45, y: 5.42, w: 4.28, h: 0.35, fontSize: 12,
    color: C.background2, margin: 0, isTextBox: true, objectName: "map caption" });
  s.addNotes(
    "[00:00–02:00] Last time: one dot product at a time. GPT-2 never works that way. It stacks a whole batch of token vectors into one block and multiplies by a weight matrix in one step.\n" +
    "Today: the matrix product, the transpose, tensors with three axes, and the shape rules.");

  // ---------------------------------------------------------------- 2. Where we are
  s = d.contentSlide({ beat: "orient", title: "The linear layers are matrix products", badge: "⑥a ⑦a ⑨", section: SEC.open,
    notes: "[02:00–05:00] On the map the blue boxes hold the learned weights. The embeddings ② ③ look up rows; the linear layers apply theirs with a matrix product. Point to ⑥a (Q, K, V), ⑥h (output projection), ⑦a and ⑦c (the MLP), ⑨ (the LM head).\n" +
      "Read the three objectives. The chapter lists five; the worksheet also counts the cost of a product (objective 4) and GPT-2's parameters (objective 5)." });
  d.image(s, "map_L03_panel.png", { x: MARGIN, y: 1.9, w: 4.2, h: 4.0, sizing: { type: "contain", w: 4.2, h: 4.0 }, objectName: "map L03 view" });
  const objectives = [
    ["Matrix products", "by hand, with the shapes checked first"],
    ["The transpose", "a whole table of dot products in one product: XXᵀ, qkᵀ"],
    ["Tensors and shapes", "a batch as (B, T, C), batched products, broadcasting"],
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
  s = d.contentSlide({ beat: "field", title: "1858 to 2019: from shorthand to GPUs", badge: "⑥a ⑦a", section: SEC.core,
    notes: "[05:00–09:00] Click 1: Cayley's memoir was read at the Royal Society on 14 January 1858. A matrix was shorthand for a set of linear equations; the product is doing one set after another. 'The operation is not a commutative one.'\n" +
      "Click 2: Strassen, 1969, a three-page paper. The usual method needs n³ multiplications. Two 2 × 2 matrices with 7 multiplications instead of 8, applied to blocks of blocks: about n^2.81.\n" +
      "Click 3: Krizhevsky, Sutskever and Hinton, Toronto, 2012. Five to six days on two GTX 580 GPUs; GPU memory limited the size of the network. The entries of a product do not depend on each other, so many can be computed at once.\n" +
      "Click 4: GPT-2, February 2019. OpenAI's code applies every linear layer as one product of the batch with a weight matrix." });
  const eras = [
    ["1858", "Cayley", "AB ≠ BA", "a matrix as shorthand for linear equations; the product is one map after another", "accent6"],
    ["1969", "Strassen", "7 not 8", "two 2 × 2 matrices with 7 multiplications; about n^2.81 for large n", "accent4"],
    ["2012", "Krizhevsky", "2 GPUs", "five to six days on two GTX 580s; GPU memory set the network's size", "accent3"],
    ["2019", "GPT-2", "x W + b", "every linear layer is one product of the whole batch with a weight matrix", "accent1"],
  ];
  eras.forEach(([year, who, big, what, col], i) => {
    const x = MARGIN + i * 3.08, b = i + 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.8, w: 2.9, h: 4.1, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: name(b, "era card") });
    s.addText([
      { text: year, options: { fontSize: 15, bold: true, color: C[col], charSpacing: 1.5, breakLine: true } },
      { text: who, options: { fontSize: 24, bold: true, color: C.text1 } },
    ], { x: x + 0.22, y: 2.0, w: 2.5, h: 0.95, margin: 0, valign: "top", objectName: name(b, "era head"), isTextBox: true });
    s.addText(big, { x: x + 0.22, y: 3.05, w: 2.5, h: 0.9, fontSize: 22, bold: true, fontFace: MATH_FONT, color: C[col],
      margin: 0, valign: "middle", objectName: name(b, "era formula"), isTextBox: true });
    s.addText(what, { x: x + 0.22, y: 4.05, w: 2.5, h: 1.7, fontSize: 14, color: C.text1, margin: 0, valign: "top",
      objectName: name(b, "era text"), isTextBox: true });
  });

  // ---------------------------------------------------------------- 4. Matrix-vector (concept)
  s = d.contentSlide({ beat: "concept", title: "A matrix times a vector: a stack of dot products", badge: "⑥a", section: SEC.core,
    notes: "[09:00–12:00] Row view: entry i of Ax is row i dotted with x. Column view: Ax mixes the columns, weighted by the entries of x. Same numbers.\n" +
      "Click 1: the shape rule. (m × n)(n × p) → (m × p). The inner sizes must match and disappear; the outer sizes are the answer.\n" +
      "Click 2: Cayley's warning. AB and BA are usually different, and often only one of them exists." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 1.8, w: W - 2 * MARGIN, h: 1.9, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: "equation frame" });
  s.addText("row view:   (Ax)ᵢ = rowᵢ(A) · x", { x: MARGIN + 0.35, y: 1.95, w: W - 2 * MARGIN - 0.7, h: 0.75,
    fontFace: MATH_FONT, fontSize: 26, color: C.text1, margin: 0, valign: "middle", objectName: "row view", isTextBox: true });
  s.addText("column view:   Ax = x₁ (column 1) + ⋯ + xₙ (column n)", { x: MARGIN + 0.35, y: 2.75, w: W - 2 * MARGIN - 0.7, h: 0.75,
    fontFace: MATH_FONT, fontSize: 26, color: C.text1, margin: 0, valign: "middle", objectName: "column view", isTextBox: true });
  d.card(s, { x: MARGIN, y: 4.0, w: 6.0, h: 2.2, build: 1, head: "The shape rule",
    body: ["(m × n)(n × p) → (m × p)", "Inner sizes must match. Outer sizes give the answer.", "(3 × 2)(2 × 3) → (3 × 3)     (3 × 2)(3 × 2): not defined"] });
  d.card(s, { x: MARGIN + 6.2, y: 4.0, w: 5.93, h: 2.2, build: 2, head: "Order matters",
    body: ["AB and BA are usually different.", "Applying B then A is the single matrix AB: A(Bx) = (AB)x.", "Cayley, 1858: “not a commutative one”."] });

  // ---------------------------------------------------------------- 5. Example 3.1 (toy)
  s = d.contentSlide({ beat: "toy", title: "A quarter turn of the Watchtower table", badge: "②", section: SEC.core,
    notes: "[12:00–15:00] Example 3.1. R = [[0, −1], [1, 0]].\n" +
      "Click 1: R · contact, row by row: [0·2 − 1·1, 1·2 + 0·1] = [−1, 2], which is south. Column view: 2·[0, 1] + 1·[−1, 0], same answer.\n" +
      "Click 2: the whole table. Every arrow turns a quarter turn counter-clockwise and keeps length √5. Only south lands on no word, [−2, −1].\n" +
      "Click 3: E · contact, a 7 × 2 matrix times a 2-vector: the seven dot products of Example 2.2 in one product." });
  d.matrix(s, { x: MARGIN, y: 2.25, cw: 0.8, ch: 0.62, fontSize: 22, label: "R", values: [["0", "−1"], ["1", "0"]], colLabels: ["", ""] });
  d.card(s, { x: 2.7, y: 1.85, w: 4.1, h: 1.9, build: 1, head: "R · contact",
    body: ["rows: [0·2 − 1·1, 1·2 + 0·1] = [−1, 2]", "columns: 2·[0, 1] + 1·[−1, 0] = [−1, 2]", "→ south"] });
  const turns = [["contact", "south"], ["north", "clear"], ["armor", "north"], ["over", "contact"], ["clear", "<eot>"], ["<eot>", "armor"], ["south", "[−2, −1]  no word"]];
  turns.forEach(([a, b], i) => {
    const y = 1.85 + i * 0.6;
    s.addShape(pres.shapes.RECTANGLE, { x: 7.2, y, w: 5.53, h: 0.52, fill: { color: i % 2 ? C.background1 : C.background2 },
      line: { color: C.background2 }, objectName: name(2, "turn bg") });
    s.addText([
      { text: "R · ", options: { fontFace: MATH_FONT, color: C.accent6 } },
      { text: a, options: { fontFace: CODE_FONT, bold: true, color: C.text1 } },
      { text: "   →   ", options: { color: C.accent6 } },
      { text: b, options: { fontFace: CODE_FONT, bold: true, color: i === 6 ? "C00000" : C.accent1 } },
    ], { x: 7.4, y, w: 5.2, h: 0.52, fontSize: 17, valign: "middle", margin: 0, objectName: name(2, "turn text"), isTextBox: true });
  });
  d.card(s, { x: MARGIN, y: 4.05, w: 6.2, h: 2.15, build: 3, head: "A tall matrix: E · contact",
    body: ["(7 × 2)(2) → (7)", "[5, −3, 4, 0, 3, 0, −4]", "Example 2.2's seven dot products, in one product."] });

  // ---------------------------------------------------------------- 6. Example 3.2 (toy)
  s = d.contentSlide({ beat: "toy", title: "Head 1's three weights in one matrix", badge: "⑥a", section: SEC.core,
    notes: "[15:00–19:00] Example 3.2. X is contact north armor, one row per word, 3 × 2. W stands head 1's query, key and value weights side by side as columns, 2 × 3.\n" +
      "Shapes first: (3 × 2)(2 × 3) → (3 × 3).\n" +
      "Click 1: the first entry: row 1 of X with column 1 of W: 2·0 + 1·½ = 0.5, the query of contact. Then the rest of the product.\n" +
      "Click 2: columns of XW: queries, keys, values. GPT-2's c_attn does exactly this for all 12 heads at once.\n" +
      "Click 3: order matters. D doubles the threat coordinate. RD ≠ DR; on contact, stretch-then-turn gives [−1, 4], turn-then-stretch gives [−2, 2]." });
  d.matrix(s, { x: MARGIN, y: 2.25, cw: 0.8, ch: 0.62, fontSize: 20, label: "X  (3 × 2)", rowLabels: ["contact", "north", "armor"],
    colLabels: ["threat", "place"], values: [["2", "1"], ["1", "2"], ["2", "−1"]] });
  d.matrix(s, { x: 3.7, y: 2.25, cw: 0.8, ch: 0.62, fontSize: 20, label: "W  (2 × 3)", colLabels: ["q", "k", "v"],
    values: [["0", "1", "1"], ["½", "0", "0"]] });
  d.matrix(s, { x: 7.0, y: 2.25, cw: 0.95, ch: 0.62, fontSize: 20, label: "XW  (3 × 3)", colLabels: ["query", "key", "value"],
    values: [["0.5", "2", "2"], ["1", "1", "1"], ["−0.5", "2", "2"]], buildAll: 1,
    style: (i, j) => (i === 0 && j === 0 ? { fill: C.background2, bold: true, color: C.accent1 } : {}) });
  d.card(s, { x: MARGIN, y: 4.75, w: 5.9, h: 1.5, build: 2, head: "One product, every word",
    body: "Column 1 holds the queries, column 2 the keys, column 3 the values. GPT-2's c_attn does this for all 12 heads." });
  d.card(s, { x: MARGIN + 6.1, y: 4.75, w: 6.03, h: 1.5, build: 3, head: "D = [[2, 0], [0, 1]]: order matters",
    body: "RD = [[0, −1], [2, 0]]   DR = [[0, −2], [1, 0]]     RD·contact = [−1, 4],  DR·contact = [−2, 2]" });

  // ---------------------------------------------------------------- 7. Example 3.3 (toy)
  s = d.contentSlide({ beat: "toy", title: "The transpose: every dot product at once", badge: "⑥c", section: SEC.core,
    notes: "[19:00–22:00] Example 3.3. Xᵀ turns rows into columns. In XXᵀ, entry (i, j) is row i of X dotted with row j.\n" +
      "Click 1: XXᵀ for contact north armor. Diagonal 5s: squared lengths. The 0: north and armor are orthogonal, as L02's orthogonality section noted. Symmetric.\n" +
      "Click 2: q and k are the first two columns of XW, each 3 × 1. qkᵀ is (3 × 1)(1 × 3) → 3 × 3: head 1's score matrix from L22. Row 2, north, scores contact 2, as in Example 2.5.\n" +
      "(AB)ᵀ = BᵀAᵀ: the order reverses." });
  d.matrix(s, { x: MARGIN, y: 2.25, cw: 0.85, ch: 0.62, fontSize: 20, label: "XXᵀ  (3 × 3)", rowLabels: ["contact", "north", "armor"],
    colLabels: ["contact", "north", "armor"], values: [["5", "4", "3"], ["4", "5", "0"], ["3", "0", "5"]], buildAll: 1,
    style: (i, j) => (i === j ? { fill: C.background2 } : (i + j === 3 && i !== j ? { bold: true, color: C.accent1 } : {})) });
  d.matrix(s, { x: 6.9, y: 2.25, cw: 0.85, ch: 0.62, fontSize: 20, label: "S = q kᵀ  (3 × 3)", rowLabels: ["contact", "north", "armor"],
    colLabels: ["contact", "north", "armor"], values: [["1", "0.5", "1"], ["2", "1", "2"], ["−1", "−0.5", "−1"]], buildAll: 2,
    style: (i) => (i === 1 ? { bold: true, color: C.accent1 } : {}) });
  d.card(s, { x: MARGIN, y: 4.75, w: 5.9, h: 1.5, build: 1, head: "Every pair of words",
    body: "Diagonal: squared lengths, 5. The 0: north ⟂ armor. Symmetric, because a · b = b · a." });
  d.card(s, { x: MARGIN + 6.1, y: 4.75, w: 6.03, h: 1.5, build: 2, head: "q = [0.5, 1, −0.5]ᵀ,  k = [2, 1, 2]ᵀ",
    body: "(3 × 1)(1 × 3) → (3 × 3). L22's score matrix. Attention computes QKᵀ in every head." });

  // ---------------------------------------------------------------- 8. Example 3.4 (toy)
  pres.addSection({ title: SEC.shapes });
  s = d.contentSlide({ beat: "toy", title: "Two transmissions in one (B, T, C) tensor", badge: "⑤ ⑥a", section: SEC.shapes,
    notes: "[22:00–25:00] Example 3.4. A tensor's rank is its number of axes; its shape lists their sizes. Stack contact north armor and clear north over: (2, 3, 2), rank 3, 12 numbers.\n" +
      "Click 1: (2, 3, 2) @ (2, 3) → (2, 3, 3). The same W is applied to all six words. In sequence 2, clear's key is −2.\n" +
      "Click 2: broadcasting. Compare shapes from the right; sizes fit if equal or one is 1. Subtract each word's own mean, shape (2, 3, 1): contact [2, 1] − 1.5 = [0.5, −0.5]. That is the first step of LayerNorm ⑤ in L15.\n" +
      "Click 3: a failure: (2, 3, 2) + (2, 2): 3 against 2 in the middle." });
  s.addText("(B, T, C) = (2, 3, 2)", { x: MARGIN, y: 1.75, w: 6.0, h: 0.55, fontSize: 26, bold: true, fontFace: MATH_FONT,
    color: C.accent1, margin: 0, objectName: "shape", isTextBox: true });
  d.matrix(s, { x: MARGIN, y: 2.85, cw: 0.7, ch: 0.5, fontSize: 18, label: "sequence 1", rowLabels: ["contact", "north", "armor"],
    values: [["2", "1"], ["1", "2"], ["2", "−1"]] });
  d.matrix(s, { x: 3.4, y: 2.85, cw: 0.7, ch: 0.5, fontSize: 18, label: "sequence 2", rowLabels: ["clear", "north", "over"],
    values: [["−2", "1"], ["1", "2"], ["1", "−2"]] });
  d.card(s, { x: 6.5, y: 1.75, w: 6.23, h: 1.45, build: 1, head: "Batched product",
    body: "(2, 3, 2) @ (2, 3) → (2, 3, 3). Sequence 2: [[0.5, −2, −2], [1, 1, 1], [−1, 1, 1]]" });
  d.card(s, { x: 6.5, y: 3.35, w: 6.23, h: 1.65, build: 2, head: "Broadcast: (2, 3, 2) − (2, 3, 1)",
    body: ["Each word's mean over C: 1.5, 1.5, 0.5 | −0.5, 1.5, −0.5", "contact → [0.5, −0.5]   armor → [1.5, −1.5]   clear → [−1.5, 1.5]"] });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 6.5, y: 5.15, w: 6.23, h: 1.1, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: "C00000", width: 2 }, objectName: name(3, "fail card") });
  s.addText([
    { text: "(2, 3, 2) + (2, 2)  ✗", options: { fontSize: 18, bold: true, fontFace: MATH_FONT, color: "C00000", breakLine: true } },
    { text: "From the right: 2 vs 2 fits, then 3 vs 2 does not.", options: { fontSize: 15, color: C.text1 } },
  ], { x: 6.72, y: 5.25, w: 5.8, h: 0.9, margin: 0, valign: "top", objectName: name(3, "fail text"), isTextBox: true });
  s.addText("Rule: compare from the right; sizes fit if equal or one is 1.", { x: MARGIN, y: 5.0, w: 5.7, h: 0.9, fontSize: 16,
    italic: true, color: C.text1, margin: 0, valign: "top", objectName: name(2, "rule"), isTextBox: true });

  // ---------------------------------------------------------------- 9. Example 3.5 (toy)
  s = d.contentSlide({ beat: "toy", title: "Einsum names the axes and the cost", badge: "⑥a ⑥c", section: SEC.shapes,
    notes: "[25:00–28:00] Example 3.5. Every axis gets a letter. A letter in the inputs but not the output is summed.\n" +
      "Click 1: btc,cd->btd: c is summed; cost B·T·C·D = 2·3·2·3 = 36 multiply–adds.\n" +
      "Click 2: tc,sc->ts is XXᵀ with no transpose written. ti,si->ts is qkᵀ: 9 multiply–adds, one per score.\n" +
      "Click 3: GPT-2's c_attn on one sequence: 1024 · 768 · 2304 = 1,811,939,328 multiply–adds, in one layer. A multiply–add is 2 FLOPs." });
  const ein = [
    ['"btc,cd->btd"', "batch @ W, Example 3.4", "2 · 3 · 2 · 3 = 36", 1],
    ['"tc,sc->ts"', "X Xᵀ: every pair of rows", "3 · 3 · 2 = 18", 2],
    ['"ti,si->ts"', "q kᵀ: head 1's scores", "3 · 3 · 1 = 9", 2],
  ];
  ein.forEach(([str, what, cost, b], i) => {
    const y = 1.8 + i * 1.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y, w: W - 2 * MARGIN, h: 0.9, rectRadius: 0.1, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: name(b, "einsum card") });
    s.addText(str, { x: MARGIN + 0.25, y, w: 3.4, h: 0.9, fontSize: 20, bold: true, fontFace: CODE_FONT, color: C.accent4, valign: "middle",
      margin: 0, objectName: name(b, "einsum string"), isTextBox: true });
    s.addText(what, { x: 4.4, y, w: 4.6, h: 0.9, fontSize: 17, color: C.text1, valign: "middle", margin: 0, objectName: name(b, "einsum what"), isTextBox: true });
    s.addText(cost, { x: 9.0, y, w: 3.5, h: 0.9, fontSize: 19, fontFace: MATH_FONT, color: C.text1, align: "right", valign: "middle",
      margin: 0, objectName: name(b, "einsum cost"), isTextBox: true });
  });
  d.stat(s, { x: MARGIN, y: 5.0, w: 6.5, value: "1,811,939,328", label: "multiply–adds: GPT-2's c_attn, one 1024-token sequence, one layer", color: "accent1", build: 3, size: 40 });
  s.addText("cost of (…, n) @ (n, d) = product of every size in the einsum string", { x: 7.4, y: 5.25, w: 5.33, h: 1.0, fontSize: 16,
    italic: true, color: C.text1, margin: 0, valign: "top", objectName: name(3, "cost rule"), isTextBox: true });

  // ---------------------------------------------------------------- 10. GPT-2 (field)
  pres.addSection({ title: SEC.field });
  s = d.contentSlide({ beat: "field", title: "GPT-2: (B, T, 768) in, (B, T, 768) out", badge: "⑥a ⑦a ⑨", section: SEC.field,
    notes: "[28:00–33:00] Example 3.6, from the L03 notebook with B = 2, T = 4. Each linear layer keeps B and T and changes only the last axis: 768 → 2304 → 768 → 3072 → 768. (Attention also reshapes into heads and mixes positions: L22, L23.) The LM head goes to 50,257.\n" +
      "Click 1: parameters. c_attn 1,771,776; one block's four linear layers 7,084,800; twelve blocks 85,017,600, plus wte's 38,597,376 reused by the LM head.\n" +
      "Hugging Face stores weights as (in, out); nn.Linear as (out, in). We will transpose four matrices per block in L27.\n" +
      "Click 2: in the field. May 2025, DeepMind's AlphaEvolve: 4 × 4 complex matrices with 48 multiplications, one fewer than Strassen; a matrix-product kernel in Gemini 23% faster, training time down 1%. November 2024, El Capitan at Livermore: 1.742 exaFLOPS on the Linpack benchmark, which solves a large system of linear equations; it supports nuclear stockpile stewardship." });
  const trace = [["token ids", "(2, 4)"], ["② wte + ③ wpe", "(2, 4, 768)"], ["⑥a c_attn", "(2, 4, 2304)"], ["⑥h attn.c_proj", "(2, 4, 768)"],
    ["⑦a c_fc", "(2, 4, 3072)"], ["⑦c mlp.c_proj", "(2, 4, 768)"], ["⑨ LM head", "(2, 4, 50257)"]];
  trace.forEach(([step, shp], i) => {
    const y = 1.75 + i * 0.6;
    s.addShape(pres.shapes.RECTANGLE, { x: MARGIN, y, w: 5.9, h: 0.52, fill: { color: i % 2 ? C.background1 : C.background2 },
      line: { color: C.background2 }, objectName: "trace bg" });
    s.addText(step, { x: MARGIN + 0.2, y, w: 3.0, h: 0.52, fontSize: 16, color: C.text1, valign: "middle", margin: 0, objectName: "trace step", isTextBox: true });
    s.addText(shp, { x: MARGIN + 3.2, y, w: 2.5, h: 0.52, fontSize: 17, fontFace: CODE_FONT, bold: true, color: C.accent1, align: "right",
      valign: "middle", margin: 0, objectName: "trace shape", isTextBox: true });
  });
  s.addText("GPT-2 (124M), B = 2 sequences of T = 4 tokens (L03 notebook)", { x: MARGIN, y: 6.0, w: 5.9, h: 0.35, fontSize: 12,
    color: C.accent6, margin: 0, objectName: "trace source", isTextBox: true });
  d.stat(s, { x: 7.0, y: 1.55, w: 5.73, value: "85,017,600", label: "parameters in the linear layers of 12 blocks (7,084,800 each)", color: "accent2", build: 1, size: 40 });
  d.card(s, { x: 7.0, y: 3.45, w: 5.73, h: 2.85, build: 2, head: "Now: counting multiplications",
    body: ["May 2025: AlphaEvolve multiplies 4 × 4 complex matrices with 48 multiplications, one fewer than Strassen; a Gemini kernel ran 23% faster.",
      "Nov 2024: El Capitan, 1.742 exaFLOPS solving a large linear system, for nuclear stockpile stewardship."] });

  // ---------------------------------------------------------------- 11. Worksheet (your turn)
  pres.addSection({ title: SEC.turn });
  s = d.contentSlide({ beat: "turn", title: "Operation Grid Square: 18 minutes", badge: "⑥a ⑥c", section: SEC.turn,
    notes: "[33:00–51:00] Hand out the L03 worksheet. Pairs are fine. Insist on writing the shape before every product.\n" +
      "Walk the room during problems 2 and 4. At about 48:00, debrief 4(b): (3, 1) broadcasts against (2, 3, 2), but (2, 3) does not.\n" +
      "Solutions are in book/worksheets/L03_worksheet_solutions.pdf." });
  const probs = [
    ["1", "Hold up a mirror", "3 min", "F · e, rows and columns"], ["2", "Run head 1 in one product", "4 min", "XW, and FR vs RF"],
    ["3", "Every pair at once", "4 min", "XXᵀ and qkᵀ"], ["4", "Stack the traffic", "4 min", "(B, T, C) and broadcasting"],
    ["5", "Count the work", "3 min", "einsum, multiply–adds, parameters"],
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
  s.addText("We debrief problem 4(b) together at 48:00.", { x: MARGIN, y: 5.95, w: W - 2 * MARGIN, h: 0.45, fontSize: 17,
    italic: true, color: C.text1, margin: 0, objectName: "debrief note", isTextBox: true });

  // ---------------------------------------------------------------- 12. Close
  s = pres.addSlide({ masterName: "Close (dark)", sectionTitle: SEC.turn });
  s.addText("What to carry out of the room", { placeholder: "title" });
  const takeaways = [
    ["Shapes first", "(m × n)(n × p) → (m × p); the inner sizes must match, and order matters"],
    ["The transpose", "XXᵀ and qkᵀ are whole tables of dot products"],
    ["(B, T, C)", "one @ applies a weight matrix to every token; broadcasting stretches sizes of 1"],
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
    { text: "NEXT · L04", options: { bold: true, fontSize: 13, color: C.accent4, charSpacing: 2, breakLine: true } },
    { text: "Calculus for Learning", options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } },
    { text: "How does the loss change when one of these 124 million numbers moves?", options: { fontSize: 16, color: C.text1 } },
  ], { x: 9.45, y: 2.05, w: 3.05, h: 2.2, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: "next text", isTextBox: true });
  s.addText("Before L04: run the L03 notebook and finish the L03 practice problems.", { x: MARGIN, y: 5.9,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 16, italic: true, color: C.background2, margin: 0, objectName: "homework", isTextBox: true });
  s.addNotes("[51:00–53:00] Read the three takeaways. Preview L04: training moves every number in these weight matrices; the derivative says which way.");
  return d;
};
