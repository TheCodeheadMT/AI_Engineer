"""Voice check for student-facing prose (D17, STYLE.md).

Flags the phrases and habits that make text read as machine-written. Two
levels:

* BANNED  -- never in student-facing material. The conventions test fails on
  any hit in any chapter, worksheet or deck.
* WATCH   -- fine once, a tell when repeated. Counted per 1000 words and
  checked against a limit on finished chapters only.

It also reports sentence length, so long sentences can be split.

    .venv/bin/python tools/voice_check.py                 # every chapter
    .venv/bin/python tools/voice_check.py book/lessons/22  # one lesson
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Each entry: regex -> what to do instead. Matched case-insensitively on prose
# with code, math and directives stripped.
BANNED: dict[str, str] = {
    r"\bdelv(e|es|ing)\b": "say what you are doing: 'look at', 'work through'",
    r"\btapestry\b": "cut the metaphor",
    r"\btestament to\b": "say what it shows",
    r"\bever[- ]evolving\b": "cut; give the date instead",
    r"\bfast[- ]paced\b": "cut",
    r"\bin today'?s (world|age|landscape|era)\b": "name the year and the event",
    r"\b(ai|technology|tech|research|modern) landscape\b": "name the field",
    r"\bnavigat(e|ing) the (complex|world|landscape)": "cut the metaphor",
    r"\b(unlock|unleash)(s|es|ed|ing)?\b": "say what it allows",
    r"\bharness(es|ing)? the power\b": "say 'use'",
    r"\bgame[- ]chang(er|ing)\b": "say what changed and by how much",
    r"\brevolutioni[sz](e|es|ed|ing)\b": "say what changed and by how much",
    r"\bcutting[- ]edge\b": "give the year",
    r"\bseamless(ly)?\b": "cut",
    r"\bpivotal\b": "say what depended on it",
    r"\bparamount\b": "say 'most important', or show why",
    r"\bit'?s worth noting\b|\bit is worth noting\b": "just state it",
    r"\bit'?s important to (note|remember)\b|\bit is important to (note|remember)\b": "just state it",
    r"\blet'?s dive\b|\bdive (in|into)\b|\bdeep dive\b": "start with the first real sentence",
    r"\bin conclusion\b": "cut; the Summary heading does this",
    r"\bat its core\b": "cut",
    r"\bthe key insight\b": "state the insight",
    r"\bplays? an? (crucial|vital|key|pivotal|important) role\b": "say what it does",
    r"\bembark(s|ed|ing)?\b": "say 'start'",
    r"\bmyriad\b|\bplethora\b": "give the number",
    r"\bmultifaceted\b|\bholistic\b": "cut",
    r"\bshowcas(e|es|ed|ing)\b": "say 'shows'",
    r"\bunderscor(e|es|ed|ing)\b": "say 'shows'",
    r"\bimagine a world\b|\bpicture this\b|\bbuckle up\b": "start with the example itself",
    r"\bin the (world|realm) of\b|\brealm\b": "name the field",
    r"\bwhen it comes to\b": "say 'for' or 'in'",
    r"\bnot (just|only|merely) [^.;:]{1,60}?[,;]? but (also )?": "make one direct claim",
    r"\bisn'?t (just|merely|simply) ": "make one direct claim",
    r"\bgreat question\b": "cut",
    r"\bfoster(s|ed|ing)?\b|\bempower(s|ed|ing)?\b|\belevat(e|es|ed|ing)\b": "say what actually happens",
    r"\bbeacon\b|\bsymphony\b|\bbustling\b": "cut the metaphor",
}

# Each entry: regex -> max hits per 1000 words in a finished chapter.
WATCH: dict[str, float] = {
    r"\bsimply\b": 1.0,
    r"\bjust\b": 2.0,
    r"\bexactly\b": 1.5,
    r"\bclearly\b|\bobviously\b|\bof course\b": 0.5,
    r"\bcrucial(ly)?\b|\bessential(ly)?\b|\bvital\b": 0.5,
    r"\bmoreover\b|\bfurthermore\b|\badditionally\b": 0.5,
    r"\brobust(ly)?\b|\bleverag(e|es|ed|ing)\b|\bcomprehensive\b": 0.5,
    r"\bin other words\b": 0.5,
    r"\bnotice that\b|\bnote that\b": 1.0,
    r"\bpowerful\b|\bremarkabl[ey]\b|\bfascinating\b|\belegant(ly)?\b": 0.5,
    r"—": 3.0,  # em dash
}

MAX_SENTENCE_WORDS = 40  # longer sentences are listed for splitting
MAX_MEAN_SENTENCE = 24.0  # mean words per sentence in a finished chapter


@dataclass
class Report:
    path: Path
    words: int = 0
    banned: list[tuple[str, str, str]] = field(default_factory=list)  # (match, advice, line)
    watch: dict[str, int] = field(default_factory=dict)
    long_sentences: list[str] = field(default_factory=list)
    mean_sentence: float = 0.0

    def watch_over(self) -> dict[str, tuple[int, float]]:
        out = {}
        for pat, limit in WATCH.items():
            n = self.watch.get(pat, 0)
            per_k = 1000 * n / max(self.words, 1)
            if n > 1 and per_k > limit:
                out[pat] = (n, limit)
        return out


def prose(text: str) -> str:
    """Strip what is not prose: code, math, directives' option lines, HTML, roles' targets."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", " X.\n\n", text, flags=re.S)
    text = re.sub(r"\$[^$\n]+\$", " X ", text)
    text = re.sub(r"`[^`\n]*`", " X ", text)
    text = re.sub(r"^\s*>?\s*:[a-z_-]+:.*$", " ", text, flags=re.M)  # :class: tip
    text = re.sub(r"^\s*>?\s*:::.*$", " ", text, flags=re.M)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets
    text = re.sub(r"^\(.*\)=\s*$", " ", text, flags=re.M)  # labels
    text = re.sub(r"^\s*>?\s*\|.*\|\s*$", " ", text, flags=re.M)  # tables
    return text


def sentences(text: str) -> list[str]:
    """Split into sentences. Blank lines, headings and list items end a sentence."""
    blocks: list[list[str]] = [[]]
    for line in text.splitlines():
        line = re.sub(r"^\s*>\s?", "", line)
        if not line.strip():
            blocks.append([])
            continue
        if re.match(r"\s*(#+|[*\-]|\d+\.)\s", line):
            blocks.append([])
            line = re.sub(r"^\s*(#+|[*\-]|\d+\.)\s", "", line)
        blocks[-1].append(line.strip())
    out: list[str] = []
    for b in blocks:
        flat = " ".join(b)
        out += [p.strip() for p in re.split(r"(?<=[.!?:])\s+(?=[A-Z*])", flat) if len(p.split()) >= 3]
    return out


def check_text(path: Path, text: str) -> Report:
    body = prose(text)
    r = Report(path=path, words=len(body.split()))
    lines = body.splitlines()
    for pat, advice in BANNED.items():
        for line in lines:
            for m in re.finditer(pat, line, flags=re.I):
                r.banned.append((m.group(0), advice, line.strip()[:120]))
    for pat in WATCH:
        r.watch[pat] = len(re.findall(pat, body, flags=re.I))
    sents = sentences(body)
    if sents:
        lengths = [len(s.split()) for s in sents]
        r.mean_sentence = sum(lengths) / len(lengths)
        r.long_sentences = [s for s, n in zip(sents, lengths) if n > MAX_SENTENCE_WORDS]
    return r


def check_file(path: Path) -> Report:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".tex":
        text = re.sub(r"%.*", "", text)
        text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", text)
    elif path.suffix == ".js":
        text = "\n".join(re.findall(r"[\"'`]([^\"'`\n]{20,})[\"'`]", text))
    return check_text(path, text)


def student_files() -> list[Path]:
    """Every student-facing source the voice rules cover."""
    files = sorted((ROOT / "book" / "lessons").glob("*/*.md"))
    files += sorted((ROOT / "book" / "exercises").glob("*.md"))
    files += [ROOT / "book" / n for n in ("intro.md", "toy_environment.md") if (ROOT / "book" / n).exists()]
    files += sorted((ROOT / "latex" / "worksheets").glob("*.tex"))
    files += sorted((ROOT / "tools" / "slides" / "decks").glob("*.js"))
    return files


def main(argv: list[str]) -> int:
    targets = [Path(a) for a in argv] or [ROOT / "book" / "lessons"]
    paths: list[Path] = []
    for t in targets:
        paths += sorted(t.rglob("*.md")) if t.is_dir() else [t]
    bad = 0
    for p in paths:
        r = check_file(p)
        over = r.watch_over()
        if not (r.banned or over or r.long_sentences):
            continue
        print(f"\n{p.relative_to(ROOT) if p.is_absolute() else p}  ({r.words} words, mean sentence {r.mean_sentence:.1f})")
        for m, advice, line in r.banned:
            bad += 1
            print(f"  BANNED '{m}': {advice}\n         {line}")
        for pat, (n, limit) in over.items():
            print(f"  WATCH  {pat}: {n} hits (limit {limit}/1000 words)")
        for s in r.long_sentences:
            print(f"  LONG   ({len(s.split())} words) {s[:140]}...")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
