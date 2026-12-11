# Contributing

Two people build this course together. This page sets up a new machine and explains how work moves from a branch to the live book. The rules behind it are in [CLAUDE.md](CLAUDE.md) and [DECISIONS.md](DECISIONS.md) (D18).

## 1. Access

- Ask the course director (GitHub `TheCodeheadMT`) to add your GitHub account as a collaborator on `TheCodeheadMT/AI_Engineer` (write access) and, if you will touch the explorer, on `TheCodeheadMT/gpt2-explorer`.
- Ask for access to the shared-drive folder **AI Engineer Files** (quiz and GR sources, answer keys). It never goes into git.

## 2. Folder layout

Put three folders side by side. Tools find each other by these relative paths, so keep the names exactly:

```text
AI Engineering Course/
├── AI_Engineer/          git clone https://github.com/TheCodeheadMT/AI_Engineer.git
├── gpt2-explorer/        git clone -b course https://github.com/TheCodeheadMT/gpt2-explorer.git
└── AI Engineer Files/    synced or copied from the shared drive (instructor-only)
```

`gpt2-explorer` is needed only when a lesson changes the explorer's data (`tools/export_explorer.py`). `AI Engineer Files` is needed for quiz and GR items.

## 3. Tools

| Tool | Used for | Install (macOS) |
| --- | --- | --- |
| Python 3.10 | book, tests, notebooks | `python3 -m venv .venv && .venv/bin/pip install -r requirements-lock.txt` (the exact versions the saved notebooks used; `requirements.txt` lists the direct dependencies) |
| Tectonic | worksheets, quizzes | `brew install tectonic` |
| Node.js 18+ and Google Chrome | slide decks, map renders | `brew install node`, then `cd tools/slides && npm install` |
| LibreOffice (optional) | rendering a deck to PDF to check layout | `brew install --cask libreoffice` |
| GitHub CLI | branches and PRs from Claude Code | `brew install gh && gh auth login` |
| git identity | your name on commits and in STATUS.md | `git config --global user.name "Your Name"` |
| Claude Code | working with Claude in this repo | https://claude.com/claude-code |

Check the setup from `AI_Engineer/`:

```bash
.venv/bin/python -m pytest -q
.venv/bin/teachbooks build book
```

Both should pass before you change anything. Without `../gpt2-explorer`, the explorer checks in the conventions test are skipped, not passed. The first notebook run downloads GPT-2 (about 500 MB).

## 4. Starting a session

Open Claude Code in `AI_Engineer/` and type:

```text
/resume_work
```

It fetches the latest `main`, reads the status board, the handoff log, the decisions and the workflow, checks your setup, and tells you what is in progress and what is free to claim. You can also run it by hand: read `STATUS.md`, then `WORKFLOW.md`.

## 5. How work flows

1. **Claim.** Pick the lowest ⬜ Open lesson in [STATUS.md](STATUS.md) that nobody has a PR for. Create the branch `lesson-NN` from an up-to-date `main`, set the row to 🚧 with your GitHub handle, commit, push, and open a **draft** PR titled `LNN: <title>`. The draft PR is the claim.
2. **Build.** Follow [WORKFLOW.md](WORKFLOW.md). Push often. Each push publishes a preview of the book at `https://thecodeheadmt.github.io/AI_Engineer/lesson-NN/`.
3. **Hand over.** When the Definition of Done holds, rebase on `origin/main`, set the row to 👀 In review, mark the PR ready, and request review from the course director. Put the preview link, the santa-method verdicts and anything left open in the PR description.
4. **Merge.** The course director reviews. On approval, set the row to ✅ Done as the last commit on the branch; the course director then merges. Nobody commits to `main` directly.
5. **End of session.** Run `/handoff`: it adds a dated line with your handle to the Handoff Log in `STATUS.md` on your branch and pushes it, even if the work is half-done. In a session with no branch of your own (reviewing only), leave the note as a PR comment.

Changes to shared tools or rules (`tools/`, `latex/course.sty`, `tools/slides/lib/`, `tests/test_course_conventions.py`, a new decision) go in their own small PR, so the other person can review and pull them before continuing.

## 6. Conflicts

Both people edit `book/terms.md`, `book/notation.md`, `book/references.bib`, `book/_toc.yml`, `ALIGNMENT.md`, `STATUS.md`, `gpt2_from_scratch/toy.py` and `tests/test_toy.py`. Add entries rather than reorganizing these files, rebase on `origin/main` before asking for review, and keep both sides when a conflict is just two additions. Generated files (map SVGs, Explore It boxes, worksheet PDFs, decks) are resolved by rebuilding them after the rebase, never by hand.
