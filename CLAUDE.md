# AI Engineering: Building GPT-2 (course repo)

An undergraduate course that builds GPT-2 (124M) by hand over 41 lessons. The book is a TeachBook (Jupyter Book v1, MyST Markdown), published from `main` to https://thecodeheadmt.github.io/AI_Engineer/main/. Two people build it together: the course director (GitHub `TheCodeheadMT`), who reviews and merges, and a second contributor. Start every session with `/resume_work`; end it with `/handoff`.

**First time on this machine?** Do the setup in `CONTRIBUTING.md` §2–3 first: the repo must sit beside `gpt2-explorer/` and `AI Engineer Files/`, and every command below needs `.venv`.

## Read before working

| File | What it holds |
| --- | --- |
| `STATUS.md` | Who is building which lesson, branch and PR, and the handoff log. The shared state. |
| `WORKFLOW.md` | How a lesson is built, step by step, and the Definition of Done. |
| `DECISIONS.md` | Every course-wide decision (D01–D18), its scope and where it is enforced. |
| `STYLE.md` | Voice: the book must not read as machine-written. |
| `ALIGNMENT.md` | What each lesson teaches and where each objective is assessed. |
| `COURSE_PLAN.md` | The 41 lessons, modules, assessment schedule. |
| `CONTRIBUTING.md` | Machine setup, folder layout, branch and PR rules. |

L22 and L01 are finished lessons: when in doubt, do what they do.

## Rules that are easy to break

- **Decisions apply both ways (D15).** A new course-wide decision gets a `DECISIONS.md` row, is encoded once (usually a test in `tests/test_course_conventions.py`), and every existing lesson in scope is brought into line in the same change. Never edit a past decision; supersede it.
- **Materials stay aligned (D11).** The chapter is the reference. Slides, examples page, worksheet, homework, quiz and GR items use its objectives, its example numbers ("Example 1.2"), its notation and its course-map numbers ①–⑫. Update the lesson's row in `ALIGNMENT.md`.
- **Numbers are pinned (D10).** Every hand calculation uses the Watchtower Net (`gpt2_from_scratch/toy.py`). Pin a value in `tests/test_toy.py` before quoting it anywhere. GPT-2 numbers come only from a notebook that was run and saved.
- **Human voice (D17).** Write to `STYLE.md`; run `.venv/bin/python tools/voice_check.py <file or folder>`. Verify every date, name, figure and quote against its source (web search) before writing it. Never invent a quote, number or reference.
- **Cite (D07).** Every definition, algorithm and historical claim gets `{footcite:p}`; keys live in `book/references.bib`.
- **Generated files.** Course-map SVGs come from `tools/gpt2_map.py`, Explore It boxes and explorer data from `tools/export_explorer.py`, decks from `tools/slides/decks/LNN.js`, worksheet PDFs from `latex/`. Edit the source and rebuild; never hand-edit the output.
- **Instructor-only files (D12)** (quiz and GR sources, keys, HW solutions) live in `../AI Engineer Files/`, a shared-drive folder beside this repo. Never copy them into this repo: it is public.
- **Review (D14).** Before handing a lesson over, run the tests and book build, then the `santa-method` skill in `.claude/skills/` (two independent reviewer agents, up to three rounds; Claude Code loads repo skills automatically).

## Collaboration (D18)

- Never commit to `main` directly. One branch per lesson, named `lesson-NN` (no slash: the branch name becomes a URL path). Every push to a branch that touches `book/` publishes a preview at `https://thecodeheadmt.github.io/AI_Engineer/<branch>/`.
- Claim before building: set the lesson to 🚧 with your handle in `STATUS.md`, commit that first on the branch, push, and open a draft PR. A claim lives on its branch until merge, so the live picture is `STATUS.md` on `origin/main` **plus** every `origin/lesson-*` branch and open PR. Check all three before claiming.
- Shared files (`book/terms.md`, `book/notation.md`, `book/references.bib`, `book/_toc.yml`, `ALIGNMENT.md`, `STATUS.md`, `tests/test_toy.py`, `gpt2_from_scratch/toy.py`) get edited by both people. Add to them, keep their order, and rebase on `origin/main` before opening the PR for review.
- A change to a course-wide tool or rule (anything in `tools/`, `latex/course.sty`, `tools/slides/lib/`, the conventions test, a new decision) goes in its own small PR, not buried in a lesson PR.
- When the course director approves a PR, its author sets the row to ✅ Done as the last commit, and the course director merges. The course director reviews and merges PRs, and deploys the explorer (`../gpt2-explorer`). If `export_explorer.py` changed the explorer's data, say so in the PR.
- At the end of a session, run `/handoff`: a dated entry (with your handle) in the Handoff Log in `STATUS.md` on the branch you worked on, pushed even if the work is half-done. With no branch of your own (a review-only session), put the note in a PR comment instead.
- Commit and push only when the person you are working with asks. No AI attribution lines in commits or PRs.

## Commands

```bash
.venv/bin/python -m pytest -q                       # all tests, including course conventions
.venv/bin/teachbooks build book                     # the book -> book/_build/html
.venv/bin/python tools/voice_check.py book/lessons/NN
.venv/bin/python tools/gpt2_map.py                  # course map figures
.venv/bin/python tools/export_explorer.py           # explorer data + Explore It boxes (needs ../gpt2-explorer)
tools/build_worksheets.sh LNN                       # worksheet + solutions PDFs (Tectonic)
tools/slides/build.sh LNN                           # lecture deck (Node + Chrome)
```

Python is 3.10 in `.venv`; transformers 5.x, so use `AutoTokenizer` / `AutoModelForCausalLM`.
