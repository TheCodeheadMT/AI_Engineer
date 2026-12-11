# AI Engineering: Building GPT-2 From First Principles

An undergraduate course for computer science and data science students. Students learn (or review) the math, algorithms, and engineering behind large language models, and use them to build **GPT-2** by hand. The course materials are published as a [TeachBook](https://teachbooks.io).

* **Course plan:** [`COURSE_PLAN.md`](COURSE_PLAN.md) — 41 lessons in four modules, the assessment schedule, and design decisions.
* **Decisions and workflow:** [`DECISIONS.md`](DECISIONS.md) — every course-wide decision and where it is enforced; [`WORKFLOW.md`](WORKFLOW.md) — how a lesson is built and when it is done; [`ALIGNMENT.md`](ALIGNMENT.md) — what each lesson teaches and tests; [`STYLE.md`](STYLE.md) — voice, readability, history and current events.
* **Working together:** [`CONTRIBUTING.md`](CONTRIBUTING.md) — setup and the branch/PR flow; [`STATUS.md`](STATUS.md) — who is building what; [`CLAUDE.md`](CLAUDE.md) — project context for Claude Code. Start a Claude Code session with `/resume_work`.
* **Book source:** [`book/`](book/) — chapters (MyST Markdown), companion notebooks, Examples pages, glossary, notation, and `references.bib`.
* **Course codebase:** [`gpt2_from_scratch/`](gpt2_from_scratch/) — grows one lesson at a time; tests are in [`tests/`](tests/).
* **Slides:** [`slides/`](slides/) — PowerPoint lecture decks, generated from [`tools/slides/`](tools/slides/).
* **Interactive explorer:** `../gpt2-explorer` (its own repo) — GPT-2 Explorer, a fork of [Transformer Explainer](https://github.com/poloclub/transformer-explainer) with course-map numbers and a WT-GPT page. Data and chapter links come from [`tools/export_explorer.py`](tools/export_explorer.py).
* **Toy problem:** [`gpt2_from_scratch/toy.py`](gpt2_from_scratch/toy.py) — the Watchtower Net, used in every hand calculation.
* **LaTeX:** [`latex/`](latex/) — shared `course.sty` and in-class worksheets. One source builds both the student and solutions versions.

Instructor-only material (homework solutions, quizzes, and GRs) is kept outside this repository.

## Build Locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt   # exact versions (requirements.txt = direct deps)
teachbooks build book          # HTML output in book/_build/html
python -m pytest tests         # course codebase tests
```

Worksheets (needs [Tectonic](https://tectonic-typesetting.github.io): `brew install tectonic`). Writes the student and solutions PDFs into `book/worksheets/`:

```bash
tools/build_worksheets.sh          # all worksheets, or e.g. tools/build_worksheets.sh L22
```

Lecture slides (needs Node.js and Google Chrome). Writes `slides/LNN_<topic>.pptx`:

```bash
tools/slides/build.sh L22
```

Deck sources are in `tools/slides/decks/`; the shared look and the lesson tempo are in `tools/slides/lib/course_deck.js`.

## License

Content is licensed under [CC BY 4.0](LICENSE).
