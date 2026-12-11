# How a Lesson Is Built

Lessons are built in order, Module 1 → 4, each with its share of homework, quiz items and GR items. L22 and L01 are the exemplars: when in doubt, do what they do. Every step below follows [DECISIONS.md](DECISIONS.md), the rules in [ALIGNMENT.md](ALIGNMENT.md), and the voice guide in [STYLE.md](STYLE.md).

## Steps

0. **Claim** ([CONTRIBUTING.md](CONTRIBUTING.md)). Branch `lesson-NN` from an up-to-date `main`, mark the lesson 🚧 with your handle in `STATUS.md`, push, and open a draft PR.
0a. **Orient.** Read the lesson's entry in `COURSE_PLAN.md`, the decision log, and the two neighbouring lessons. Note what the previous lesson leaves students able to do and what the next one needs.
1. **Objectives and numbers first.** Write the 3–5 objectives. Plan every hand calculation on the Watchtower Net: add any new toy pieces to `gpt2_from_scratch/toy.py` (and `TOY_LESSONS`), and pin each value in `tests/test_toy.py` before it is quoted anywhere.
2. **Chapter** (`book/lessons/NN/`). The reference for everything else. Follow the chapter pattern (D08), cite every claim (D07), and replace the stub's "On the Course Map" section with the zoomed view in the GPT-2 Connection section. Add terms to `book/terms.md` and a notation table to `book/notation.md`.
2a. **Explorer.** If the lesson builds a new piece of WT-GPT, add it to `toy.py` and to `WT_BUILT` (and the lesson's example to `LESSON_EXAMPLE`) in `tools/export_explorer.py`, then run the script. It refreshes the explorer's data and every chapter's Explore It box.
2b. **Voice pass** ([STYLE.md](STYLE.md)). Run `tools/voice_check.py book/lessons/NN` and fix what it flags. Check that the Background box tells the history as a story and that Applications has a cited event from the last three years, with its link to the lesson named. Verify every date, name and figure against its source, then read the opening and one example aloud.
3. **Code.** The companion notebook, and any module added to `gpt2_from_scratch/` with its tests. Run the notebook so its outputs show in the book.
4. **Examples page** (`book/exercises/LNN.md`). Practice problems with hidden solutions, each tagged with its objective and the chapter example it mirrors.
5. **Worksheet** (`latex/worksheets/LNN_worksheet.tex`). "Operation …", 20 minutes in total, problem times shown, mirroring the chapter examples on different Watchtower inputs. Build with `tools/build_worksheets.sh LNN`.
6. **Slides** (`tools/slides/decks/LNN.js`). 10–12 slides in the beat tempo, citing chapter examples by number, with speaker-note minute marks that add up to 53. Build with `tools/slides/build.sh LNN`.
7. **Assessments** (in `../AI Engineer Files/`). Quiz items tagged `% LNN-On`. Homework and GR items are written when their last lesson is finished.
8. **Alignment row.** Add the lesson's row to `ALIGNMENT.md`. Every objective is taught and assessed somewhere.
9. **Check.** Run the tests and the book build (below), then the `santa-method` review.
10. **Hand over.** Rebase on `origin/main`, set the lesson to 👀 In review in `STATUS.md`, add a Handoff Log line, and mark the PR ready for review with the preview link and the review verdicts.

## Definition of Done

A lesson is done when all of these hold:

- [ ] `.venv/bin/python -m pytest -q` passes, including `tests/test_course_conventions.py`.
- [ ] `.venv/bin/teachbooks build book` succeeds with no new warnings.
- [ ] The chapter no longer says "Chapter under development".
- [ ] Every number quoted in any material is pinned in `tests/test_toy.py` or produced by a run notebook.
- [ ] The lesson's `ALIGNMENT.md` row has no ⚠️.
- [ ] The worksheet and solutions PDFs are rebuilt, and the deck is rebuilt and rendered once to check layout.
- [ ] Quiz items are tagged and compile; nothing instructor-only is in this repo.
- [ ] The voice pass is done: `tools/voice_check.py` is clean, history and current events are checked against their sources, and the chapter has been read aloud.
- [ ] Two independent `santa-method` reviewers pass it against the rubric (objectives, numbers, alignment, decisions, and voice: "would a student guess a machine wrote any paragraph?").
- [ ] Any new decision made while building it is in `DECISIONS.md`, encoded, and backfilled.

## Useful commands

```bash
.venv/bin/python -m pytest -q                 # all tests, including course conventions
.venv/bin/teachbooks build book               # the book
.venv/bin/python tools/gpt2_map.py            # course map and per-lesson views
.venv/bin/python tools/export_explorer.py     # explorer data + chapter Explore It boxes
.venv/bin/python tools/voice_check.py book/lessons/NN   # voice and readability (STYLE.md)
tools/build_worksheets.sh LNN                 # worksheet PDFs
tools/slides/build.sh LNN                     # lecture deck
```
