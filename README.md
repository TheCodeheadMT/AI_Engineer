# AI Engineering: Building GPT-2 From First Principles

An undergraduate course for computer science and data science students. Students learn (or review) the math, algorithms, and engineering behind large language models, and use them to build **GPT-2** by hand. The course materials are published as a [TeachBook](https://teachbooks.io).

* **Course plan:** [`COURSE_PLAN.md`](COURSE_PLAN.md) — 41 lessons in four modules, the assessment schedule, and design decisions.
* **Book source:** [`book/`](book/) — chapters (MyST Markdown), companion notebooks, Examples pages, glossary, notation, and `references.bib`.
* **Course codebase:** [`gpt2_from_scratch/`](gpt2_from_scratch/) — grows one lesson at a time; tests are in [`tests/`](tests/).
* **LaTeX:** [`latex/`](latex/) — shared `course.sty` and in-class worksheets. One source builds both the student and solutions versions.

Instructor-only material (homework solutions, quizzes, and GRs) is kept outside this repository.

## Build Locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
teachbooks build book          # HTML output in book/_build/html
python -m pytest tests         # course codebase tests
```

Worksheets (requires a TeX distribution):

```bash
cd latex/worksheets
TEXINPUTS=..: pdflatex L22_worksheet.tex
TEXINPUTS=..: pdflatex L22_worksheet_solutions.tex
cp L22_worksheet*.pdf ../../book/worksheets/
```

## License

Content is licensed under [CC BY 4.0](LICENSE).
