// L01: From Shannon to GPT-2: What Is a Language Model? 53-minute lesson, 12 slides.
//   0-5    ORIENT      title, the course map, objectives
//   5-9    FIELD       1913 to 2019: Markov, Shannon, GPT-2
//   9-11   CONCEPT     a language model: predict, choose, append
//   11-15  TOY         Example 1.1, counting the log
//   15-17  CONCEPT     the chain rule
//   17-21  TOY         Example 1.2, P = 1/2
//   21-25  TOY         Example 1.3, one word back
//   25-29  TOY         Example 1.4, same draws, two reports
//   29-33  FIELD       GPT-2 as a black box
//   33-52  YOUR TURN   Operation First Light worksheet
//   52-53  close
// Every Watchtower number here is pinned by tests/test_toy.py; the GPT-2 numbers come from the run notebook.
"use strict";
const { makeDeck } = require("../lib/course_deck");

module.exports = function build() {
  const d = makeDeck({ lesson: "L01", title: "From Shannon to GPT-2: What Is a Language Model?", module: "Module 1: Math & Machinery" });
  const { pres, C, W, MARGIN, MATH_FONT, CODE_FONT, name } = d;
  const SEC = { open: "Orient", core: "Language models", count: "Counting the log", field: "In the field", turn: "Your turn" };

  // ---------------------------------------------------------------- 1. Title
  pres.addSection({ title: SEC.open });
  let s = pres.addSlide({ masterName: "Title (dark)", sectionTitle: SEC.open });
  s.addText("L01 · MODULE 1 · MATH & MACHINERY", { placeholder: "kicker" });
  s.addText("From Shannon to GPT-2: What Is a Language Model?", { placeholder: "title" });
  s.addText("What does GPT-2 actually do?", { placeholder: "subtitle" });
  d.image(s, "map_full.png", { x: 8.45, y: 1.45, w: 4.28, h: 3.87, objectName: "course map" });
  s.addText("The course map: the machine we build this semester", { x: 8.45, y: 5.42, w: 4.28, h: 0.35, fontSize: 12,
    color: C.background2, margin: 0, isTextBox: true, objectName: "map caption" });
  s.addNotes(
    "[00:00–02:00] Ask the question on the slide and take two or three answers. Most will say 'it answers questions' or 'it writes text'.\n" +
    "Tell them the real answer is smaller than that, and that they will be able to compute it by hand within 25 minutes.");

  // ---------------------------------------------------------------- 2. Where we are
  s = d.contentSlide({ beat: "orient", title: "One machine, one job: the next token", badge: "⑩ ⑪", section: SEC.open,
    notes: "[02:00–05:00] This map is the whole course. Every lesson builds or explains one box, and every slide badge names the box.\n" +
      "Today's boxes are at the very top: the softmax ⑩ gives a probability for every possible next token, and ⑪ picks one.\n" +
      "Read the three objectives on the slide. The chapter lists five; the worksheet also checks the GPT-2 shapes (objective 5)." });
  d.image(s, "map_L01_panel.png", { x: MARGIN, y: 2.0, w: 4.2, h: 3.8, objectName: "map L01 view" });
  const objectives = [
    ["Count a next-token distribution", "from the Watchtower log, with more or less context"],
    ["Score a whole report with the chain rule", "and see what one word of context costs"],
    ["Generate a report by sampling", "and tell sampling from greedy decoding"],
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
  s = d.contentSlide({ beat: "field", title: "1913 to 2019: the same question, three answers", badge: "⑩", section: SEC.core,
    notes: "[05:00–09:00] Click 1: Markov, 23 January 1913. He counted 20,000 letters of Eugene Onegin by hand. Independent letters would give about 3,731 vowel–vowel pairs; he found 1,104. The next letter depends on this one.\n" +
      "Click 2: Shannon, 1948 and 1951. Chains of letters and words that sound more like English as the context grows. In his guessing game a person got 69% of letters right on the first try.\n" +
      "Click 3: GPT-2, February 2019. Same question: given what came before, what comes next? Trained on about 40 GB of web text, 124M parameters in the version we build.\n" +
      "The story is in the chapter's Background box; they do not need the details today, only the question." });
  const eras = [
    ["1913", "Markov", "1,104", "vowel–vowel pairs in 20,000 letters of Eugene Onegin, where independent letters give about 3,731", "accent6"],
    ["1948–51", "Shannon", "69%", "of letters guessed right on the first try in one test; more context, more predictable text", "accent4"],
    ["2019", "GPT-2", "124M", "parameters in the smallest model; trained to predict the next token of web text", "accent1"],
  ];
  eras.forEach(([year, who, num, what, col], i) => {
    const x = MARGIN + i * 4.1, b = i + 1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.8, w: 3.85, h: 3.6, rectRadius: 0.12, fill: { color: C.background2 },
      line: { color: C.background2 }, objectName: name(b, "era card") });
    s.addText([
      { text: year, options: { fontSize: 15, bold: true, color: C[col], charSpacing: 1.5, breakLine: true } },
      { text: who, options: { fontSize: 24, bold: true, color: C.text1 } },
    ], { x: x + 0.25, y: 2.0, w: 3.35, h: 0.95, margin: 0, valign: "top", objectName: name(b, "era head"), isTextBox: true });
    d.stat(s, { x: x + 0.25, y: 2.85, w: 3.35, value: num, label: what, color: col, build: b, size: 40 });
  });
  s.addText("Given what came before, what comes next?", { x: MARGIN, y: 5.85, w: W - 2 * MARGIN, h: 0.5,
    fontSize: 22, bold: true, color: C.text1, margin: 0, objectName: name(3, "question"), isTextBox: true });

  // ---------------------------------------------------------------- 4. Definition (concept)
  s = d.contentSlide({ beat: "concept", title: "A language model predicts the next token", badge: "⑩ ⑪", section: SEC.core,
    notes: "[09:00–11:00] Definition: a language model gives a probability to every sequence. It does that by answering one smaller question again and again: what is the distribution over the next token, given the context?\n" +
      "Click 1: the output is a list of V numbers that add up to 1. Seven for WT-GPT, 50,257 for GPT-2.\n" +
      "Click 2: generation is a loop. Predict, choose, append, repeat until <eot>. Everything GPT-2 writes is made this way." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 1.8, w: W - 2 * MARGIN, h: 1.5, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: "definition frame" });
  s.addText(d.math("P(x_t = w | x_1, …, x_{t−1})    for every token w in the vocabulary"),
    { x: MARGIN + 0.35, y: 1.95, w: W - 2 * MARGIN - 0.7, h: 0.7, fontFace: MATH_FONT, fontSize: 28, color: C.text1,
    margin: 0, valign: "middle", objectName: "definition", isTextBox: true });
  s.addText("The context so far → a probability for each possible next token.", { x: MARGIN + 0.35, y: 2.7, w: W - 2 * MARGIN - 0.7,
    h: 0.45, fontSize: 17, color: C.accent6, margin: 0, objectName: "definition gloss", isTextBox: true });
  d.stat(s, { x: MARGIN, y: 3.6, w: 3.2, value: "V = 7", label: "numbers per prediction in WT-GPT", color: "accent1", build: 1 });
  d.stat(s, { x: MARGIN + 3.4, y: 3.6, w: 3.2, value: "50,257", label: "numbers per prediction in GPT-2; all add up to 1", color: "accent4", build: 1 });
  const loop = ["predict", "choose", "append", "repeat"];
  loop.forEach((t, i) => {
    s.addText(t, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.12, x: 7.3 + (i % 2) * 2.75, y: 3.75 + Math.floor(i / 2) * 1.25,
      w: 2.4, h: 0.9, fill: { color: i === 1 ? C.accent1 : C.background2 }, color: i === 1 ? C.background1 : C.text1,
      fontSize: 20, bold: true, align: "center", valign: "middle", margin: 0, objectName: name(2, "loop step") });
  });
  s.addText("until <eot>", { x: 7.3, y: 6.3, w: 5.15, h: 0.4, fontSize: 15, italic: true, color: C.accent6, align: "center",
    margin: 0, fontFace: CODE_FONT, objectName: name(2, "loop end"), isTextBox: true });

  // ---------------------------------------------------------------- 5. Counting (toy), Example 1.1
  pres.addSection({ title: SEC.count });
  s = d.contentSlide({ beat: "toy", title: "Count the log: what comes next?", badge: "⑩", section: SEC.count,
    notes: "[11:00–15:00] Example 1.1. The Watchtower log is our corpus all semester. Count which word follows each context.\n" +
      "Click 1: start of a transmission: contact 4 of 6, clear 2 of 6. Have them count before you reveal.\n" +
      "Click 2: after 'contact north', armor every time: probability 1.\n" +
      "Click 3: after 'north' alone, armor 3 of 4 and over 1 of 4. Transmission 4 is the 'over'.\n" +
      "The answer depends on how much context you count. Keep that in mind; it is the whole story of the course." });
  d.card(s, { x: MARGIN, y: 1.75, w: 4.6, h: 4.3, head: "The Watchtower log", body: [] });
  const log = [["contact", "north armor over"], ["contact", "south armor over"], ["contact", "north armor over"],
    ["clear", "north over"], ["clear", "south over"], ["contact", "north armor over"]];
  s.addText(log.flatMap(([first, rest], i) => [
    { text: `${i + 1}  `, options: { color: C.accent6 } },
    { text: first, options: { color: first === "contact" ? C.accent1 : C.accent3, bold: true } },
    { text: ` ${rest}`, options: { color: C.text1, breakLine: i < log.length - 1 } },
  ]), { x: MARGIN + 0.25, y: 2.35, w: 4.2, h: 3.4, fontFace: CODE_FONT, fontSize: 17, valign: "top", margin: 0,
    paraSpaceAfter: 8, objectName: "log lines", isTextBox: true });
  const dists = [
    ["start", [["contact", "4/6 = 0.667"], ["clear", "2/6 = 0.333"]], 1],
    ["contact north", [["armor", "3/3 = 1"]], 2],
    ["north  (one word back)", [["armor", "3/4 = 0.75"], ["over", "1/4 = 0.25"]], 3],
  ];
  dists.forEach(([ctx, rows, b], i) => {
    const y = 1.75 + i * 1.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.6, y, w: 7.13, h: 1.25, rectRadius: 0.1, fill: { color: C.background2 },
      line: { color: b === 3 ? C.accent1 : C.background2, width: 2 }, objectName: name(b, "dist card") });
    s.addText([
      { text: "after  ", options: { color: C.accent6, fontFace: d.THEME.bodyFontFace } },
      { text: ctx, options: { bold: true, color: C.text1 } },
    ], { x: 5.85, y: y + 0.12, w: 6.7, h: 0.4, fontFace: CODE_FONT, fontSize: 17, margin: 0, objectName: name(b, "dist ctx"), isTextBox: true });
    s.addText(rows.map(([w, p], j) => ({ text: `${w}  ${p}${j < rows.length - 1 ? "      " : ""}`, options: { color: C.text1 } })),
      { x: 5.85, y: y + 0.6, w: 6.7, h: 0.45, fontFace: CODE_FONT, fontSize: 18, margin: 0, objectName: name(b, "dist values"), isTextBox: true });
  });
  s.addText("More context, a sharper answer. One word back, “over” gets a 25% chance it does not deserve.", { x: MARGIN, y: 6.3,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 18, bold: true, color: C.text1, margin: 0, objectName: name(3, "takeaway"), isTextBox: true });

  // ---------------------------------------------------------------- 6. Chain rule (concept)
  s = d.contentSlide({ beat: "concept", title: "The chain rule turns next tokens into whole reports", badge: "⑪", section: SEC.count,
    notes: "[15:00–17:00] The chain rule is an identity, not an assumption: any joint probability is the product of the conditionals.\n" +
      "Click 1: so a model that gets every next-token distribution right gets every sequence right.\n" +
      "Click 2: we include the closing <eot> as the last token, so the model also predicts where a report ends.\n" +
      "In training GPT-2 we will take the negative log of this product, averaged over positions (L05): that is the cross-entropy loss ⑪." });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y: 1.85, w: W - 2 * MARGIN, h: 1.9, rectRadius: 0.12,
    fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, objectName: "equation frame" });
  s.addText(d.math("P(x_1, …, x_T) = P(x_1) · P(x_2 | x_1) · P(x_3 | x_1, x_2) ⋯ = ∏_t P(x_t | x_{<t})"),
    { x: MARGIN + 0.35, y: 2.1, w: W - 2 * MARGIN - 0.7, h: 0.8, fontFace: MATH_FONT, fontSize: 28, color: C.text1,
    margin: 0, valign: "middle", objectName: "equation", isTextBox: true });
  s.addText("The probability of the whole report is the product of the next-token probabilities, one per word.", {
    x: MARGIN + 0.35, y: 2.95, w: W - 2 * MARGIN - 0.7, h: 0.5, fontSize: 18, color: C.accent6, margin: 0,
    objectName: "equation gloss", isTextBox: true });
  d.card(s, { x: MARGIN, y: 4.15, w: 5.9, h: 1.5, build: 1, head: "No assumption",
    body: "It is an identity of probability. Get every next-token distribution right and every sequence comes out right." });
  d.card(s, { x: 6.83, y: 4.15, w: 5.9, h: 1.5, build: 2, head: "End with <eot>",
    body: "The last factor is P(<eot> | the whole report), so the model also predicts where a report stops." });

  // ---------------------------------------------------------------- 7. Example 1.2 (toy)
  s = d.contentSlide({ beat: "toy", title: "“contact north armor over”: P = ½", badge: "⑪", section: SEC.count,
    notes: "[17:00–21:00] Example 1.2. Build the table one row at a time and have them call out each probability from slide 5.\n" +
      "Clicks 1–5: 4/6, 3/4, 1, 1, 1.\n" +
      "Click 6: the product is 1/2. Three of the six transmissions in the log are this report, so with full context the chain rule gives back the frequency in the log.\n" +
      "Ask: what are the other three reports worth? 1/6 each. All four add up to 1." });
  const rows = [
    ["(start)", "contact", "4/6"], ["contact", "north", "3/4"], ["contact north", "armor", "1"],
    ["contact north armor", "over", "1"], ["contact north armor over", "<eot>", "1"],
  ];
  s.addText([{ text: "t", options: { bold: true } }], { x: MARGIN, y: 1.75, w: 0.5, h: 0.4, fontSize: 14, color: C.accent6, margin: 0, objectName: "hdr t", isTextBox: true });
  s.addText("context (words so far)", { x: MARGIN + 0.55, y: 1.75, w: 4.4, h: 0.4, fontSize: 14, color: C.accent6, margin: 0, objectName: "hdr ctx", isTextBox: true });
  s.addText("next word", { x: 5.6, y: 1.75, w: 1.7, h: 0.4, fontSize: 14, color: C.accent6, margin: 0, objectName: "hdr next", isTextBox: true });
  s.addText("P(next | context)", { x: 7.4, y: 1.75, w: 1.8, h: 0.4, fontSize: 14, color: C.accent6, margin: 0, objectName: "hdr p", isTextBox: true });
  rows.forEach(([ctx, nxt, p], i) => {
    const y = 2.2 + i * 0.62, b = i + 1;
    s.addShape(pres.shapes.RECTANGLE, { x: MARGIN, y, w: 8.7, h: 0.54, fill: { color: i % 2 ? C.background1 : C.background2 },
      line: { color: C.background2 }, objectName: name(b, "row bg") });
    s.addText(String(i + 1), { x: MARGIN + 0.1, y, w: 0.4, h: 0.54, fontSize: 16, color: C.accent6, valign: "middle", margin: 0, objectName: name(b, "row t"), isTextBox: true });
    s.addText(ctx, { x: MARGIN + 0.55, y, w: 4.4, h: 0.54, fontSize: 16, fontFace: CODE_FONT, color: C.text1, valign: "middle", margin: 0, objectName: name(b, "row ctx"), isTextBox: true });
    s.addText(nxt, { x: 5.6, y, w: 1.7, h: 0.54, fontSize: 16, fontFace: CODE_FONT, bold: true, color: C.accent1, valign: "middle", margin: 0, objectName: name(b, "row next"), isTextBox: true });
    s.addText(p, { x: 7.4, y, w: 1.8, h: 0.54, fontSize: 18, fontFace: MATH_FONT, color: C.text1, valign: "middle", margin: 0, objectName: name(b, "row p"), isTextBox: true });
  });
  s.addText("4/6 · 3/4 · 1 · 1 · 1 = ½", { x: MARGIN, y: 5.5, w: 5.5, h: 0.7, fontSize: 26, fontFace: MATH_FONT, color: C.text1,
    margin: 0, valign: "middle", objectName: name(6, "product"), isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.65, y: 2.2, w: 3.08, h: 3.0, rectRadius: 0.12, fill: { color: C.background2 },
    line: { color: C.accent1, width: 2 }, objectName: name(6, "result card") });
  d.stat(s, { x: 9.9, y: 2.4, w: 2.6, value: "½", label: "3 of the 6 transmissions in the log are this report", color: "accent1", build: 6, size: 60 });
  s.addText("Full context gives back the log: the other three reports are ⅙ each, and the four add up to 1.", { x: MARGIN, y: 6.3,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 17, italic: true, color: C.text1, margin: 0, objectName: name(6, "takeaway"), isTextBox: true });

  // ---------------------------------------------------------------- 8. Example 1.3 (toy)
  s = d.contentSlide({ beat: "toy", title: "One word back writes false reports", badge: "⑪", section: SEC.count,
    notes: "[21:00–25:00] Example 1.3. The Markov assumption: keep only the last k tokens. k = 1 is the bigram model Markov and Shannon used.\n" +
      "Click 1: the same report under the bigram model. The armor factor is now P(armor | north) = 3/4, so P drops from 1/2 to 3/8.\n" +
      "Click 2: 'clear north armor over' never happens in the log. Full context: 0. Bigram: 1/3 · 1/2 · 3/4 = 1/8.\n" +
      "Click 3: across the four reports the log never contains, the bigram model puts 5/12 of its probability, about 42%.\n" +
      "This flaw is built into the log on purpose. L11 fits this bigram model; L22 gives WT-GPT attention, which looks back to the first word and fixes it." });
  s.addText(d.math("P(x_t | x_{<t}) ≈ P(x_t | x_{t−1})"), { x: MARGIN, y: 1.7, w: 7.0, h: 0.6, fontFace: MATH_FONT, fontSize: 26,
    color: C.text1, margin: 0, valign: "middle", objectName: "markov", isTextBox: true });
  s.addText("Markov assumption with k = 1: the bigram model", { x: 7.8, y: 1.75, w: 4.9, h: 0.5, fontSize: 16, color: C.accent6,
    margin: 0, valign: "middle", objectName: "markov gloss", isTextBox: true });
  const compare = [
    ["contact north armor over", "real", "1/2 = 0.500", "3/8 = 0.375", 1],
    ["clear north armor over", "never in the log", "0", "1/8 = 0.125", 2],
  ];
  s.addText("full context", { x: 7.4, y: 2.55, w: 2.5, h: 0.35, fontSize: 14, color: C.accent6, margin: 0, align: "center", objectName: "hdr full", isTextBox: true });
  s.addText("bigram", { x: 10.1, y: 2.55, w: 2.5, h: 0.35, fontSize: 14, color: C.accent6, margin: 0, align: "center", objectName: "hdr bigram", isTextBox: true });
  compare.forEach(([rep, tag, full, big, b], i) => {
    const y = 2.95 + i * 1.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MARGIN, y, w: W - 2 * MARGIN, h: 0.9, rectRadius: 0.1, fill: { color: C.background2 },
      line: { color: i === 1 ? "C00000" : C.background2, width: 2 }, objectName: name(b, "cmp card") });
    s.addText([
      { text: rep, options: { fontFace: CODE_FONT, bold: true, color: C.text1, breakLine: true } },
      { text: tag, options: { fontSize: 14, italic: true, color: i === 1 ? "C00000" : C.accent3 } },
    ], { x: MARGIN + 0.25, y: y + 0.08, w: 6.4, h: 0.75, fontSize: 18, margin: 0, valign: "middle", objectName: name(b, "cmp report"), isTextBox: true });
    s.addText(full, { x: 7.4, y, w: 2.5, h: 0.9, fontSize: 20, fontFace: MATH_FONT, color: C.text1, align: "center", valign: "middle", margin: 0, objectName: name(b, "cmp full"), isTextBox: true });
    s.addText(big, { x: 10.1, y, w: 2.5, h: 0.9, fontSize: 20, fontFace: MATH_FONT, bold: true, color: i === 1 ? "C00000" : C.text1, align: "center", valign: "middle", margin: 0, objectName: name(b, "cmp bigram"), isTextBox: true });
  });
  d.stat(s, { x: MARGIN, y: 5.0, w: 3.0, value: "5/12", label: "of the bigram model's probability is on reports the log never contains", color: "accent1", build: 3, size: 44 });
  d.card(s, { x: 4.0, y: 5.05, w: 8.73, h: 1.45, build: 3, head: "Why: the rule lives in the first word",
    body: "After a sector word, the next word depends on how the report began. One word back cannot see it. Attention can (L22)." });

  // ---------------------------------------------------------------- 9. Example 1.4 (toy)
  s = d.contentSlide({ beat: "toy", title: "Same random numbers, two different reports", badge: "⑪", section: SEC.count,
    notes: "[25:00–29:00] Example 1.4. Sampling by the inverse CDF: walk the vocabulary in id order, add up probabilities, stop at the first running total above u.\n" +
      "Click 1: full context. 0.80 ≥ 0.667 gives clear; 0.30 < 0.5 gives north; after 'clear north' over is certain. Report: clear north over.\n" +
      "Click 2: bigram, same draws. Same first two words. After 'north' alone, armor runs to 0.75, so 0.50 gives armor. Report: clear north armor over. Armor reported in a sector just called clear.\n" +
      "Click 3: greedy decoding takes the most likely word every time and writes contact north armor over, for both models, every time.\n" +
      "Same randomness, different context, one false report. That is a seven-word version of a problem large models still have." });
  s.addText("u = 0.80, 0.30, 0.50, 0.50, 0.50   (one draw per word)", { x: MARGIN, y: 1.7, w: W - 2 * MARGIN, h: 0.45, fontSize: 18,
    fontFace: CODE_FONT, color: C.text1, margin: 0, objectName: "draws", isTextBox: true });
  const runs = [
    ["Full context", ["clear", "north", "over"], "a real report", C.accent3, 1],
    ["Bigram", ["clear", "north", "armor", "over"], "armor in a sector just called clear", "C00000", 2],
    ["Greedy (both)", ["contact", "north", "armor", "over"], "the most common report, every time", C.accent6, 3],
  ];
  runs.forEach(([label, words, note, col, b], i) => {
    const y = 2.35 + i * 1.35;
    s.addText(label, { x: MARGIN, y, w: 2.4, h: 0.75, fontSize: 18, bold: true, color: C.text1, valign: "middle", margin: 0,
      objectName: name(b, "run label"), isTextBox: true });
    words.forEach((w, j) => {
      const bad = col === "C00000" && w === "armor";
      s.addText(w, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.1, x: 3.1 + j * 1.75, y, w: 1.6, h: 0.75,
        fill: { color: bad ? "C00000" : C.background2 }, color: bad ? C.background1 : C.text1, fontFace: CODE_FONT,
        fontSize: 17, bold: true, align: "center", valign: "middle", margin: 0, objectName: name(b, "run word") });
    });
    s.addText(note, { x: 3.1, y: y + 0.8, w: 9.6, h: 0.4, fontSize: 15, italic: true, color: col, margin: 0,
      objectName: name(b, "run note"), isTextBox: true });
  });

  // ---------------------------------------------------------------- 10. GPT-2 black box (field)
  pres.addSection({ title: SEC.field });
  s = d.contentSlide({ beat: "field", title: "GPT-2 does the same thing with 50,257 tokens", badge: "⑨ ⑩ ⑪", section: SEC.field,
    notes: "[29:00–33:00] From the notebook: GPT-2 (124M) on 'The patrol reported contact to the'. Its top guess is ' police' at 0.068. Its training text is web pages (links up to December 2017), where a patrol is usually police, so that is how it reads the word. Context decides. Context decides.\n" +
      "Click 1: why not count? 50,257^1024 is about 10^4814 contexts. No corpus comes close, so GPT-2 learns a function of 124 million numbers instead of a table.\n" +
      "Click 2: in the field now. GenAI.mil went live on 9 December 2025 for the whole department. Every reply it writes comes from the loop on slide 4.\n" +
      "Run the notebook before L02." });
  s.addText("“The patrol reported contact to the …”", { x: MARGIN, y: 1.7, w: 6.4, h: 0.45, fontSize: 18, bold: true, color: C.text1,
    margin: 0, objectName: "prompt", isTextBox: true });
  s.addChart(pres.charts.BAR, [{ name: "P(next)", labels: ["police", "FBI", "sheriff", "city", "Department"], values: [0.068, 0.018, 0.013, 0.011, 0.011] }], {
    x: MARGIN - 0.1, y: 2.15, w: 6.3, h: 3.2, barDir: "bar", catAxisOrientation: "maxMin", chartColors: [d.THEME.colors.accent4], showValue: true,
    dataLabelFormatCode: "0.000", dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelColor: d.THEME.colors.dk1,
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 15, catAxisLabelColor: d.THEME.colors.dk1,
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 0.09, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 50, objectName: "gpt2 chart",
  });
  s.addText("GPT-2 (124M), top 5 of 50,257 next tokens (L01 notebook)", { x: MARGIN, y: 5.4, w: 6.3, h: 0.4, fontSize: 13,
    color: C.accent6, margin: 0, objectName: "chart source", isTextBox: true });
  d.stat(s, { x: 7.3, y: 1.6, w: 5.43, value: "≈ 10⁴⁸¹⁴", label: "possible 1024-token contexts: too many to count, so GPT-2 learns a function of 124M numbers", color: "accent1", build: 1, size: 44 });
  d.card(s, { x: 7.3, y: 3.6, w: 5.43, h: 1.6, build: 2, head: "9 Dec 2025: GenAI.mil goes live",
    body: "A generative AI platform for the whole department. Every reply it writes is built by predict, choose, append." });

  // ---------------------------------------------------------------- 11. Worksheet (your turn)
  pres.addSection({ title: SEC.turn });
  s = d.contentSlide({ beat: "turn", title: "Operation First Light: 19 minutes", badge: "⑩ ⑪", section: SEC.turn,
    notes: "[33:00–52:00] Hand out the L01 worksheet. Pairs are fine.\n" +
      "Walk the room during problems 2 and 3; they are the chain rule and sampling by hand. At about 49:00, debrief 2(d) and 3(c): the bigram model writes a false report because it cannot see the first word.\n" +
      "Solutions are in book/worksheets/L01_worksheet_solutions.pdf." });
  const probs = [
    ["1", "Count the traffic", "3 min", "next-word distributions"], ["2", "Score the reports", "5 min", "chain rule, full vs. bigram"],
    ["3", "Generate a report", "5 min", "sampling by hand"], ["4", "Greedy or sampled?", "3 min", "which one, and when"],
    ["5", "From WT-GPT to GPT-2", "3 min", "logits (B, T, V)"],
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
  s.addText("We debrief problems 2(d) and 3(c) together at 49:00.", { x: MARGIN, y: 5.95, w: W - 2 * MARGIN, h: 0.45, fontSize: 17,
    italic: true, color: C.text1, margin: 0, objectName: "debrief note", isTextBox: true });

  // ---------------------------------------------------------------- 12. Close
  s = pres.addSlide({ masterName: "Close (dark)", sectionTitle: SEC.turn });
  s.addText("What to carry out of the room", { placeholder: "title" });
  const takeaways = [
    ["A language model", "predicts a distribution over the next token, given the context"],
    ["The chain rule", "multiplies next-token probabilities into the probability of a whole report"],
    ["Context matters", "one word back loses the rule and writes false reports; GPT-2 looks back 1,024 tokens"],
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
    { text: "NEXT · L02", options: { bold: true, fontSize: 13, color: C.accent4, charSpacing: 2, breakLine: true } },
    { text: "Linear Algebra I: Vectors, Dot Products, and Similarity", options: { bold: true, fontSize: 22, color: C.text1, breakLine: true } },
    { text: "Each Watchtower word becomes a vector of 2 numbers; GPT-2 uses 768.", options: { fontSize: 16, color: C.text1 } },
  ], { x: 9.45, y: 2.05, w: 3.05, h: 2.2, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: "next text", isTextBox: true });
  s.addText("Before L02: run the L01 notebook (it downloads GPT-2) and finish the L01 practice problems.", { x: MARGIN, y: 5.9,
    w: W - 2 * MARGIN, h: 0.5, fontSize: 16, italic: true, color: C.background2, margin: 0, objectName: "homework", isTextBox: true });
  s.addNotes("[52:00–53:00] Read the three takeaways. Preview L02: the embedding table of the Watchtower Net.");
  return d;
};
