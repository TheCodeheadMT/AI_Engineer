---
description: Pick up course work where the team left off - sync, read the shared state, check the setup, and propose what to do next
argument-hint: "[optional: a lesson such as L03, or what you want to work on]"
---

You are starting a working session on the AI Engineering course repo. Two people build it together (D18), so first find out what is true now, then propose a next step. Do not change, commit, push, claim or open anything in this command until the person agrees. The person may have asked for: $ARGUMENTS

## 1. Who and where

- Who is working: `gh api user --jq .login` if `gh` is logged in, else `git config user.name`. If neither answers, ask the person for their GitHub handle; do not guess. A handle with no Handoff Log entry yet means a first session: everything in DECISIONS.md is new to them, so point them to CONTRIBUTING.md first.
- `git fetch origin --prune`, then report the current branch, uncommitted changes, and how far it is ahead of or behind `origin/main` and its own upstream.
- If on `main` with no local changes and behind, fast-forward it (`git pull --ff-only`). Otherwise do not pull, rebase or switch branches; say what you would do and ask.

## 2. Read the shared state

Read these from `origin/main` (with `git show origin/main:<file>`; if a file is not on `origin/main` yet, say so and fall back to the working copy). Claims live on their branches until merge, so also read `STATUS.md` from every `origin/lesson-*` branch (`git branch -r --list 'origin/lesson-*'`, then `git show <branch>:STATUS.md`), and from the working copy:

1. `STATUS.md`: lessons in progress or in review and who owns them, the next ⬜ Open lesson in course order, the assessments table, and the newest 3 Handoff Log entries.
2. `DECISIONS.md`: note any decision dated after the newest Handoff Log entry with this person's handle. Those are new to them.
3. `WORKFLOW.md` and `STYLE.md` (you will follow both), and the `CLAUDE.md` rules already in context.
4. Open PRs: `gh pr list --state open --json number,title,headRefName,author,isDraft,reviewDecision`. If `gh` is not logged in, use `git branch -r` for `origin/lesson-*` branches and say that PR details need `gh auth login`.

## 3. If this person has work in progress

For a lesson they own (their branch `lesson-NN`, or a 🚧/👀 row with their handle), check it against the WORKFLOW.md steps and Definition of Done by looking at the files, not by guessing:

- Chapter finished (no "Chapter under development"), objectives, Background and Applications, examples.
- Values pinned in `tests/test_toy.py`; notebook present with saved outputs.
- `book/exercises/LNN.md`; `latex/worksheets/LNN_worksheet.tex` and its PDFs in `book/worksheets/`; `tools/slides/decks/LNN.js` and `slides/LNN*.pptx`.
- Quiz items in `../AI Engineer Files/` tagged `% LNN-On`; the lesson's row in `ALIGNMENT.md`.
- Review comments on its PR (`gh pr view <n> --comments`), which come first.

Name the first unfinished step.

## 4. Check the machine

Run each check quickly and report only failures, each with the fix from CONTRIBUTING.md §2–3. If `.venv` is missing, this is a first-time setup: make finishing CONTRIBUTING.md §3 the recommended next step, ahead of any lesson work.

- `.venv/bin/python -m pytest -q` (this also checks that STATUS.md matches the chapters)
- `tectonic --version`; `node --version`; `tools/slides/node_modules` exists
- `../gpt2-explorer` exists (needed for explorer changes; without it the conventions test skips the explorer checks); `../AI Engineer Files` exists (needed only for quiz and GR items). If neither sibling exists, the repo may have been cloned outside the layout in CONTRIBUTING.md §2: say so.
- Before any claim: `gh auth status`, and `gh repo view TheCodeheadMT/AI_Engineer --json viewerPermission` shows WRITE, MAINTAIN or ADMIN. Without them, the person must ask the course director for access.

Do not build the book here; it is slow. Build it when there are book changes to check.

## 5. Report and propose

Give a short briefing, then let the person choose:

- **Team:** who is on what (lesson, branch, PR state), and anything waiting on this person (a review requested, PR comments, a question in the handoff log). CI only deploys the book; it runs no tests, so a green deploy says nothing about the tests.
- **Yours:** where their own work stands and the next step.
- **New since last time:** merged PRs, new decisions, changes to shared tools that they should pull.
- **Setup:** only problems.
- **Next:** one recommendation. Continue their lesson; or, with nothing in progress, claim the lowest ⬜ Open lesson that has no branch or PR. Name it and its COURSE_PLAN.md entry.

## 6. When they agree to claim a lesson

1. From an up-to-date `main`: `git switch -c lesson-NN`.
2. In `STATUS.md` set the row to `🚧 In progress`, Owner = their handle, Branch / PR = `lesson-NN`. Commit only that change (`Claim LNN`), push with `-u`, and open a draft PR: `gh pr create --draft --title "LNN: <title>" --body "Claimed per STATUS.md. Preview: https://thecodeheadmt.github.io/AI_Engineer/lesson-NN/"`. Put the PR number in the row in the next commit.
3. Then begin WORKFLOW.md step 0a (Orient) and keep the task list to its steps.

## Throughout the session

- Follow WORKFLOW.md, STYLE.md and every decision in DECISIONS.md. A new course-wide decision gets its own row and its own small PR (D15, D18).
- Commit and push only when the person asks. No AI attribution lines.
- Before the session ends, offer `/handoff`.
