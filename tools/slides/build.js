// Build one lesson deck:  node tools/slides/build.js L22
// Prefer tools/slides/build.sh, which also prepares figures and adds builds.
"use strict";
const fs = require("fs");
const path = require("path");
const { THEME, ROOT } = require("./lib/course_deck");

const SLUGS = { L22: "L22_self_attention_causal_masking" };

async function main() {
  const lesson = process.argv[2] || "L22";
  const d = require(`./decks/${lesson}.js`)();
  const out = path.join(ROOT, "slides", `${SLUGS[lesson] || lesson}.pptx`);
  await d.pres.writeFile({ fileName: out });
  fs.writeFileSync(path.join(ROOT, "slides", "assets", "theme.json"), JSON.stringify(THEME));
  console.log(out);
}
main().catch((e) => { console.error(e); process.exit(1); });
