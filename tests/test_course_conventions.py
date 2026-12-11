"""Course-wide conventions from DECISIONS.md, checked on every lesson at once.

These tests are how a decision applies backward as well as forward: when a rule is
added here, every existing lesson that breaks it fails until it is brought into line.
Each test names the decision it enforces.
"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / "book" / "lessons"
WORKSHEETS = ROOT / "latex" / "worksheets"
DECKS = ROOT / "tools" / "slides" / "decks"
STUB = "Chapter under development"

sys.path.insert(0, str(ROOT / "tools"))
import gpt2_map  # noqa: E402


def chapters() -> dict[int, Path]:
    """Lesson number -> chapter file (the .md in book/lessons/NN/)."""
    out = {}
    for d in sorted(LESSONS.iterdir()):
        md = sorted(d.glob("*.md"))
        assert len(md) == 1, f"{d} should hold exactly one chapter .md, found {md}"
        out[int(d.name)] = md[0]
    return out


CHAPTERS = chapters()
FINISHED = {n: p for n, p in CHAPTERS.items() if STUB not in p.read_text()}


def test_all_41_lessons_exist():
    assert sorted(CHAPTERS) == list(range(1, 42))


# --- D08 chapter pattern ------------------------------------------------------

@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_chapter_has_lesson_label(n):
    """D08: every chapter starts with its (lesson-NN)= label."""
    first = CHAPTERS[n].read_text().splitlines()[0]
    assert first == f"(lesson-{n:02d})=", f"L{n:02d} first line is {first!r}"


FINISHED_SECTIONS = [
    ":::{admonition} Lesson Objectives",
    "## Why This Matters",
    ":::{admonition} GPT-2 Connection",
    "## Summary",
    "## References",
]


@pytest.mark.parametrize("n", sorted(FINISHED))
def test_finished_chapter_follows_pattern(n):
    """D08: a finished chapter has every section of the pattern and 3-5 objectives."""
    text = FINISHED[n].read_text()
    for marker in FINISHED_SECTIONS:
        assert marker in text, f"L{n:02d} is missing {marker!r}"
    block = text.split(":::{admonition} Lesson Objectives", 1)[1].split("\n:::", 1)[0]
    objectives = [ln for ln in block.splitlines() if ln.startswith("* ")]
    assert 3 <= len(objectives) <= 5, f"L{n:02d} has {len(objectives)} objectives"
    assert re.search(rf"Example {n}\.1\b", text), f"L{n:02d} has no numbered worked examples"


@pytest.mark.parametrize("n", sorted(FINISHED))
def test_finished_lesson_has_all_materials(n):
    """D05, D08, D11: a finished lesson has its examples page, worksheet, deck and alignment row."""
    assert (ROOT / "book" / "exercises" / f"L{n:02d}.md").exists(), "Examples page"
    assert (WORKSHEETS / f"L{n:02d}_worksheet.tex").exists(), "worksheet"
    assert (WORKSHEETS / f"L{n:02d}_worksheet_solutions.tex").exists(), "worksheet solutions"
    assert (DECKS / f"L{n:02d}.js").exists(), "slide deck source"
    assert f"### L{n:02d}:" in (ROOT / "ALIGNMENT.md").read_text(), "ALIGNMENT.md row"


# --- D07 citations ------------------------------------------------------------

@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_citations_are_per_chapter_footnotes(n):
    """D07: cite with {footcite}, never {cite}; a chapter that cites ends with {footbibliography}."""
    text = CHAPTERS[n].read_text()
    assert "{cite" not in text, f"L{n:02d} uses a {{cite}} role; use {{footcite:p}}"
    if "{footcite" in text:
        assert "{footbibliography}" in text, f"L{n:02d} cites but has no {{footbibliography}}"


def test_citation_keys_exist_in_bib():
    """D07: every cited key is in references.bib."""
    bib = (ROOT / "book" / "references.bib").read_text()
    keys = set(re.findall(r"@\w+\{([^,]+),", bib))
    pages = list(CHAPTERS.values()) + [ROOT / "book" / "intro.md"]
    for p in pages:
        for group in re.findall(r"\{footcite:[pt]\}`([^`]+)`", p.read_text()):
            for key in group.split(","):
                assert key.strip() in keys, f"{p.name} cites unknown key {key.strip()!r}"


# --- D09 course map -----------------------------------------------------------

def test_every_lesson_has_a_map_view():
    """D09: tools/gpt2_map.py defines a view for every lesson."""
    assert sorted(gpt2_map.LESSONS) == list(range(1, 42))


@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_chapter_shows_its_map_view(n):
    """D09: each chapter shows its zoomed view (L01 the full map) with :class: dark-light."""
    text = CHAPTERS[n].read_text()
    fig = "gpt2_map/gpt2_map.svg" if n == 1 else f"gpt2_map/L{n:02d}.svg"
    m = re.search(r":::\{figure\} [^\n]*" + re.escape(fig) + r"\n((?::[^\n]*\n)*)", text)
    assert m, f"L{n:02d} does not show {fig}"
    assert ":class: dark-light" in m.group(1), f"L{n:02d} map figure lacks :class: dark-light"


def test_map_figures_are_current(tmp_path):
    """D09: the committed SVGs match what tools/gpt2_map.py generates."""
    m = gpt2_map.build()
    out = ROOT / "book" / "figures" / "gpt2_map"
    assert (out / "gpt2_map.svg").read_text() == gpt2_map.render_full(m), "re-run tools/gpt2_map.py"
    for n in gpt2_map.LESSONS:
        assert (out / f"L{n:02d}.svg").read_text() == gpt2_map.render_lesson(m, n), (
            f"L{n:02d}.svg is stale; re-run tools/gpt2_map.py")


# --- D13 blockquote math ------------------------------------------------------

@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_blockquote_display_math_is_padded(n):
    """D13: '> $$' lines inside an example have a bare '>' line before and after."""
    lines = CHAPTERS[n].read_text().splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("> $$") and ln.strip() != "> $$":  # one-line display math
            assert lines[i - 1].strip() == ">", f"L{n:02d} line {i + 1}: add a '>' line before"
            assert lines[i + 1].strip() == ">", f"L{n:02d} line {i + 1}: add a '>' line after"


# --- D02, D04 worksheets ------------------------------------------------------

WORKSHEET_FILES = sorted(WORKSHEETS.glob("L[0-9][0-9]_worksheet.tex"))


@pytest.mark.parametrize("path", WORKSHEET_FILES, ids=lambda p: p.stem)
def test_worksheet_conventions(path):
    """D02, D04: an 'Operation' worksheet on course.sty, about 20 minutes of timed problems."""
    text = path.read_text()
    assert r"\usepackage{course}" in text
    assert re.search(r"\\textbf\{Operation [A-Z]", text), "worksheet needs an 'Operation ...' framing line"
    minutes = [int(x) for x in re.findall(r"\((\d+) min\)", text)]
    assert minutes, "each problem shows its time, e.g. (4 min)"
    assert 15 <= sum(minutes) <= 20, f"problem times sum to {sum(minutes)} min"
    solutions = path.with_name(path.stem + "_solutions.tex").read_text()
    assert r"\def\makesolutions{}" in solutions and path.stem in solutions


# --- D02 decks ----------------------------------------------------------------

DECK_FILES = sorted(DECKS.glob("L[0-9][0-9].js"))


@pytest.mark.parametrize("path", DECK_FILES, ids=lambda p: p.stem)
def test_deck_minute_marks_cover_the_lesson(path):
    """D02: speaker-note minute marks run 00:00 to 53:00 with no gaps or overlaps."""
    marks = re.findall(r"\[(\d\d):(\d\d)–(\d\d):(\d\d)\]", path.read_text())
    assert marks, "speaker notes need [mm:ss–mm:ss] minute marks"
    spans = [(int(a) * 60 + int(b), int(c) * 60 + int(d)) for a, b, c, d in marks]
    assert spans[0][0] == 0 and spans[-1][1] == 53 * 60
    for (_, end), (start, _) in zip(spans, spans[1:]):
        assert end == start, f"minute marks jump from {end // 60}:{end % 60:02d} to {start // 60}:{start % 60:02d}"


# --- D16 GPT-2 Explorer -------------------------------------------------------

import json  # noqa: E402

import export_explorer as explorer  # noqa: E402


@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_explore_box_is_current(n):
    """D16: each chapter's Explore It box is exactly what export_explorer.py generates."""
    text = CHAPTERS[n].read_text()
    m = re.search(re.escape(explorer.BEGIN) + r".*?" + re.escape(explorer.END), text, re.S)
    want = explorer.explore_block(n)
    if want is None:
        assert m is None, f"L{n:02d} has an Explore It box but no explorer step shows its parts"
    else:
        assert m and m.group(0) == want, f"L{n:02d}: re-run tools/export_explorer.py"


def test_explorer_steps_use_course_map_names():
    """D16: every explorer step maps to course-map components that exist."""
    for step, keys in explorer.STEPS.items():
        assert step in explorer.STEP_TITLES
        for k in keys:
            assert k in gpt2_map.LABELS, f"{step}: unknown course-map key {k!r}"


def test_wtgpt_export_matches_example_22_2():
    """D16: WT-GPT in the explorer shows Example 22.2's attention weights."""
    run = next(e for e in explorer.wtgpt_json()["examples"] if e["prompt"] == "contact north armor")
    w = run["outputs"]["block_0_attn_head_0_attn_softmax"]["data"]
    assert w[0] == [1.0, 0.0, 0.0]
    assert [round(x, 3) for x in w[1]] == [0.731, 0.269, 0.0]
    assert [round(x, 3) for x in w[2]] == [0.274, 0.452, 0.274]
    assert run["outputs"]["block_0_attn_head_0_attn_masked"]["data"][0][1] is None  # masked


EXPLORER_DATA = ROOT.parent / "gpt2-explorer" / "src" / "constants" / "course"


@pytest.mark.skipif(not EXPLORER_DATA.exists(), reason="gpt2-explorer is not checked out beside this repo")
def test_explorer_data_is_current():
    """D16: the explorer's copy of the course data matches a fresh export."""
    explorer.check_explorer_tour(EXPLORER_DATA.parents[2])
    for name, data in [("steps.json", explorer.steps_json()), ("wtgpt.json", explorer.wtgpt_json())]:
        on_disk = json.loads((EXPLORER_DATA / name).read_text())
        assert on_disk == json.loads(json.dumps(data)), f"{name} is stale; re-run tools/export_explorer.py"


# --- D17 voice, history and current events --------------------------------------

import voice_check  # noqa: E402

# Applications must cite an event from this year or later. Raise it each course
# year and replace events that fall out of the window (STYLE.md section 5).
CURRENT_SINCE = 2023


@pytest.mark.parametrize("path", voice_check.student_files(), ids=lambda p: p.relative_to(ROOT).as_posix())
def test_no_banned_phrases(path):
    """D17: no student-facing text uses the phrases STYLE.md lists as machine tells."""
    hits = voice_check.check_file(path).banned
    assert not hits, "\n".join(f"'{m}' -> {advice}: {line}" for m, advice, line in hits)


@pytest.mark.parametrize("n", sorted(FINISHED))
def test_finished_chapter_watch_words_and_sentences(n):
    """D17: filler words stay under their rates and sentences stay short on average."""
    r = voice_check.check_file(FINISHED[n])
    assert not r.watch_over(), f"L{n:02d} overuses: {r.watch_over()}"
    assert r.mean_sentence <= voice_check.MAX_MEAN_SENTENCE, f"L{n:02d} mean sentence {r.mean_sentence:.1f} words"


def _admonition(text: str, title: str) -> str:
    m = re.search(r":::\{admonition\} " + re.escape(title) + r".*?\n(.*?)\n:::", text, flags=re.S)
    return m.group(1) if m else ""


def _bib_years() -> dict[str, int]:
    bib = (ROOT / "book" / "references.bib").read_text()
    out = {}
    for key, body in re.findall(r"@\w+\{([^,]+),(.*?)\n\}", bib, flags=re.S):
        y = re.search(r"\byear\s*=\s*\{?(\d{4})", body)
        if y:
            out[key.strip()] = int(y.group(1))
    return out


def _cited(block: str) -> list[str]:
    return [k.strip() for g in re.findall(r"\{footcite:[pt]\}`([^`]+)`", block) for k in g.split(",")]


@pytest.mark.parametrize("n", sorted(FINISHED))
def test_background_tells_dated_history(n):
    """D17: Background is history with dates and sources, written as paragraphs, not a list."""
    bg = _admonition(FINISHED[n].read_text(), "Background")
    assert bg, f"L{n:02d} has no Background admonition"
    assert len(set(re.findall(r"\b(1[6-9]\d\d|20\d\d)\b", bg))) >= 3, f"L{n:02d} Background needs dated episodes"
    assert len(set(_cited(bg))) >= 3, f"L{n:02d} Background needs at least 3 sources"
    paras = [p for p in bg.split("\n\n") if p.strip()]
    assert not any(p.lstrip().startswith(("**", "- ", "* ")) for p in paras), \
        f"L{n:02d} Background should be told as paragraphs, not bold-led entries or bullets"


@pytest.mark.parametrize("n", sorted(FINISHED))
def test_applications_include_a_current_event(n):
    """D17: Applications cites at least one event from CURRENT_SINCE or later."""
    apps = _admonition(FINISHED[n].read_text(), "Applications")
    assert apps, f"L{n:02d} has no Applications admonition"
    years = _bib_years()
    recent = [k for k in _cited(apps) if years.get(k, 0) >= CURRENT_SINCE]
    assert recent, f"L{n:02d} Applications cites nothing from {CURRENT_SINCE} or later"


@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_no_markdown_link_with_query_ampersand(n):
    """D16: MyST 3.0 double-escapes '&' in a Markdown link target, which breaks the
    link's later query parameters. Such links are written as inline HTML instead."""
    bad = re.findall(r"\]\((https?://[^)\s]*&[^)\s]*)\)", CHAPTERS[n].read_text())
    assert not bad, f"L{n:02d} has Markdown links with '&': {bad}"


# --- D18 collaboration: the status board ---------------------------------------

def _status_rows() -> dict[int, list[str]]:
    rows = {}
    for line in (ROOT / "STATUS.md").read_text().splitlines():
        m = re.match(r"\| L(\d\d) \|", line)
        if m:
            rows[int(m.group(1))] = [c.strip() for c in line.strip().strip("|").split("|")]
    return rows


def test_status_board_lists_every_lesson():
    """D18: STATUS.md has one row per lesson."""
    assert sorted(_status_rows()) == sorted(CHAPTERS)


@pytest.mark.parametrize("n", sorted(CHAPTERS))
def test_status_board_matches_chapters(n):
    """D18: a finished chapter is 👀 In review or ✅ Done; ✅ Done needs a finished chapter;
    a claimed lesson (🚧 or 👀) names its owner."""
    _, _, status, owner, _ = _status_rows()[n]
    if n in FINISHED:
        assert status.startswith(("👀", "✅")), f"L{n:02d} chapter is finished but STATUS.md says {status!r}"
    else:
        assert not status.startswith("✅"), f"L{n:02d} is marked Done but its chapter is still a stub"
    if status.startswith(("🚧", "👀")):
        assert owner, f"L{n:02d} is claimed ({status}) but has no Owner in STATUS.md"


def test_status_board_claimed_assessments_have_owner():
    """D18: an assessment row that is claimed (🚧 or 👀) names its owner."""
    text = (ROOT / "STATUS.md").read_text().split("## Assessments", 1)[1].split("## Handoff Log", 1)[0]
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[2].startswith(("🚧", "👀")):
            assert cells[3], f"{cells[0]} is claimed ({cells[2]}) but has no Owner in STATUS.md"
