// Shared look and tempo for every lesson deck in the course.
//
// Lesson rhythm (53 minutes): short beats that alternate
//   CONCEPT          one idea, stated plainly
//   WATCHTOWER NET   the idea computed by hand on the course toy problem
//   IN THE FIELD     the idea applied: GPT-2, real systems, operational uses
// bracketed by ORIENT (where we are on the course map) and YOUR TURN (worksheet).
// The chip in the top-left corner of every slide names the beat, so students can
// feel the tempo, and the badge in the top-right names the course-map component.
//
// Builds (click-to-reveal): give any object a `build: n` (1, 2, 3, ...) through the
// helpers below, or name it yourself with objectName "b<n> ...". tools/slides/add_builds.py
// turns those names into PowerPoint animations after pptxgenjs writes the file.
"use strict";
const pptxgen = require("pptxgenjs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..", "..", "..");
const ASSETS = path.join(ROOT, "slides", "assets");

// Colours follow the course map's roles, so a slide and the map read the same way.
const THEME = {
  name: "AI Engineering Course",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B2430", // text
    lt1: "FFFFFF",
    dk2: "22303C", // ops-room slate: title and close slides
    lt2: "EEF1F4", // card tint
    accent1: "E8731A", // focus orange: "today's part" on the map
    accent2: "2B6CB0", // learned weights (blue on the map)
    accent3: "2F855A", // residual stream green
    accent4: "6B46C1", // attention purple (map panel C)
    accent5: "B7791F", // LayerNorm amber
    accent6: "718096", // tensors grey
    hlink: "2B6CB0",
    folHlink: "6B46C1",
  },
};
const HEX = THEME.colors;
const W = 13.333, H = 7.5;
const MARGIN = 0.6;
const CODE_FONT = "Courier New";
const MATH_FONT = "Cambria Math";

// The five beats. fill/text are scheme colour keys resolved in chip().
const BEATS = {
  orient: { label: "ORIENT", fill: "accent6" },
  concept: { label: "CONCEPT", fill: "text2" },
  toy: { label: "WATCHTOWER NET", fill: "accent1" },
  field: { label: "IN THE FIELD", fill: "accent3" },
  turn: { label: "YOUR TURN", fill: "accent4" },
};

function makeDeck({ lesson, title, module }) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.author = "AI Engineering: Building GPT-2";
  pres.title = `${lesson}: ${title}`;
  pres.subject = module;
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  const footer = `${lesson} · ${title}`;
  pres.defineSlideMaster({
    title: "Title (dark)",
    background: { color: HEX.dk2 },
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: MARGIN, y: 1.55, w: 7.4, h: 0.45,
        fontSize: 14, bold: true, color: C.accent1, charSpacing: 2, margin: 0, valign: "bottom" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: MARGIN, y: 2.1, w: 7.4, h: 2.1,
        fontSize: 44, bold: true, color: C.background1, fontFace: THEME.headFontFace, margin: 0, valign: "top", align: "left" }, text: "" } },
      { placeholder: { options: { name: "subtitle", type: "body", x: MARGIN, y: 4.35, w: 7.4, h: 1.2,
        fontSize: 22, italic: true, color: C.background2, margin: 0, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "Content",
    background: { color: HEX.lt1 },
    margin: [0.5, MARGIN, 0.6, MARGIN],
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MARGIN, y: 0.78, w: W - 2 * MARGIN - 1.3, h: 0.8,
        fontSize: 32, bold: true, color: C.text1, fontFace: THEME.headFontFace, margin: 0, valign: "top", align: "left" }, text: "" } },
      { text: { text: footer, options: { x: MARGIN, y: H - 0.42, w: 8, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
    ],
    slideNumber: { x: W - MARGIN - 0.6, y: H - 0.42, w: 0.6, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
  });
  pres.defineSlideMaster({
    title: "Close (dark)",
    background: { color: HEX.dk2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MARGIN, y: 0.7, w: W - 2 * MARGIN, h: 0.8,
        fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace, margin: 0, align: "left" }, text: "" } },
    ],
  });

  // ---- helpers bound to this deck -------------------------------------------------
  const name = (build, label) => (build ? `b${build} ${label}` : label);

  function chip(slide, beat) {
    const b = BEATS[beat];
    slide.addText(b.label, {
      shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.16, x: MARGIN, y: 0.32, w: 0.18 + 0.105 * b.label.length, h: 0.32,
      fill: { color: C[b.fill] }, color: C.background1, fontSize: 11, bold: true, charSpacing: 1.5,
      align: "center", valign: "middle", margin: 0, objectName: `beat ${b.label}`,
    });
  }

  // Course-map component badge, e.g. "⑥c–⑥f", in the map's attention purple.
  function badge(slide, text) {
    slide.addText(text, {
      shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.16, x: W - MARGIN - 1.5, y: 0.3, w: 1.5, h: 0.36,
      fill: { color: C.background1 }, line: { color: C.accent4, width: 1.5 }, color: C.accent4,
      fontSize: 14, bold: true, align: "center", valign: "middle", margin: 0, objectName: "map badge",
    });
  }

  function contentSlide({ beat, title, badge: b, notes, section }) {
    const s = pres.addSlide({ masterName: "Content", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    chip(s, beat);
    if (b) badge(s, b);
    if (notes) s.addNotes(notes);
    return s;
  }

  // A labelled matrix drawn as separate cells, so rows or columns can build one at a time.
  //   values: 2-D array of strings or numbers
  //   build(r, c) -> build number or 0;  style(r, c) -> extra cell options
  function matrix(slide, o) {
    const { x, y, values, cw = 0.78, ch = 0.46, rowLabels, colLabels, label, fontSize = 16 } = o;
    const build = o.build || (() => o.buildAll || 0);
    const style = o.style || (() => ({}));
    const lw = rowLabels ? 1.05 : 0;
    const lh = colLabels ? 0.34 : 0;
    const gb = o.buildAll || 0;
    if (label) {
      slide.addText(label, { x, y: y - 0.42, w: lw + cw * values[0].length, h: 0.36, fontSize: 15, bold: true,
        color: C.text1, margin: 0, objectName: name(gb, "matrix label"), isTextBox: true });
    }
    colLabels && colLabels.forEach((t, j) => slide.addText(t, { x: x + lw + j * cw, y, w: cw, h: lh, fontSize: 12,
      color: C.accent6, align: "center", margin: 0, objectName: name(gb, "col label"), isTextBox: true }));
    rowLabels && rowLabels.forEach((t, i) => slide.addText(t, { x, y: y + lh + i * ch, w: lw - 0.08, h: ch, fontSize: 13,
      color: C.accent6, align: "right", valign: "middle", margin: 0, fontFace: CODE_FONT, objectName: name(gb, "row label"), isTextBox: true }));
    values.forEach((row, i) => row.forEach((v, j) => {
      const st = style(i, j);
      slide.addText(String(v), {
        shape: pres.shapes.RECTANGLE, x: x + lw + j * cw, y: y + lh + i * ch, w: cw, h: ch,
        fill: { color: st.fill || C.background1 }, line: { color: C.accent6, width: 0.75 },
        color: st.color || C.text1, bold: !!st.bold, fontSize, fontFace: MATH_FONT,
        align: "center", valign: "middle", margin: 0, objectName: name(build(i, j), `cell ${i},${j}`),
      });
    }));
    return { w: lw + cw * values[0].length, h: lh + ch * values.length };
  }

  // A rounded card with a heading and body; `build` makes the whole card appear together.
  function card(slide, { x, y, w, h, head, body, fill = "background2", headColor = "text1", build = 0, bodySize = 16, headSize = 18 }) {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: C[fill] },
      line: { color: C[fill] }, objectName: name(build, "card") });
    const runs = [];
    if (head) runs.push({ text: head, options: { bold: true, fontSize: headSize, color: C[headColor], breakLine: !!body, paraSpaceAfter: 6 } });
    if (body) (Array.isArray(body) ? body : [body]).forEach((t, i, a) => runs.push(
      typeof t === "string" ? { text: t, options: { fontSize: bodySize, color: C.text1, breakLine: i < a.length - 1, paraSpaceAfter: 4 } } : t));
    slide.addText(runs, { x: x + 0.22, y: y + 0.16, w: w - 0.44, h: h - 0.32, valign: "top", margin: 0,
      objectName: name(build, "card text"), isTextBox: true });
  }

  // Big number with a small label under it.
  function stat(slide, { x, y, w, value, label, color = "accent1", build = 0, size = 48 }) {
    slide.addText(value, { x, y, w, h: 0.9, fontSize: size, bold: true, color: C[color], fontFace: THEME.headFontFace,
      margin: 0, valign: "bottom", objectName: name(build, "stat value"), isTextBox: true });
    slide.addText(label, { x, y: y + 0.95, w, h: 0.62, fontSize: 14, color: C.text1, margin: 0, valign: "top",
      objectName: name(build, "stat label"), isTextBox: true });
  }

  function code(slide, { x, y, w, h, text, build = 0, fontSize = 14 }) {
    slide.addText(text, { shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, x, y, w, h,
      fill: { color: C.text2 }, color: C.background1, fontFace: CODE_FONT, fontSize, valign: "top",
      margin: [10, 14, 10, 14], objectName: name(build, "code") });
  }

  function image(slide, file, opts) {
    slide.addImage({ path: path.join(ASSETS, file), ...opts, objectName: name(opts.build || 0, opts.objectName || "image") });
  }

  // "q_t = x_t W_Q" -> text runs with real subscripts. Use _{..} for longer subscripts.
  function math(str, opts = {}) {
    const runs = [];
    const re = /_\{([^}]*)\}|_(\S)/g;
    let last = 0, m;
    while ((m = re.exec(str))) {
      if (m.index > last) runs.push({ text: str.slice(last, m.index), options: { ...opts } });
      runs.push({ text: m[1] !== undefined ? m[1] : m[2], options: { ...opts, subscript: true } });
      last = re.lastIndex;
    }
    if (last < str.length) runs.push({ text: str.slice(last), options: { ...opts } });
    if (runs.length && opts.breakLine) runs.forEach((r, i) => { r.options.breakLine = i === runs.length - 1; });
    return runs;
  }

  return { math, pres, C, THEME, W, H, MARGIN, CODE_FONT, MATH_FONT, name, chip, badge, contentSlide, matrix, card, stat, code, image };
}

module.exports = { makeDeck, THEME, ROOT };
