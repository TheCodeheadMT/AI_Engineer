---
description: End a working session - record where things stand in STATUS.md and push the branch so the other contributor can pick up
argument-hint: "[optional: notes or questions for the other contributor]"
---

Close out this working session so the other contributor (or this person, on another machine) can pick up with `/resume_work`. Extra notes from the person: $ARGUMENTS

1. **Where things stand.** List what was finished this session, what is half-done (file and WORKFLOW.md step), and any decision or question waiting on someone. Check by looking at the files and `git status`, not from memory.
2. **Quick checks.** Run `.venv/bin/python -m pytest -q`. If it fails, say so in the handoff entry; do not hide it.
3. **Update STATUS.md** on the current branch. If they are on `main` with no branch of their own (for example a review-only session), do not commit; post the handoff note as a comment on the relevant PR instead (`gh pr comment`) and skip to step 6:
   - the lesson row: status (🚧, or 👀 if the PR is ready for review) and the PR number;
   - the assessments table if quiz, HW or GR items changed;
   - a new Handoff Log entry at the top: `- **YYYY-MM-DD, <handle>.** <done>. <half-done, with branch and step>. <questions for the other person>.` Keep it to three or four sentences.
4. **Instructor files.** If anything in `../AI Engineer Files/` changed, remind the person that it syncs through the shared drive, not git, and name the files.
5. **Show, then ask.** Show the STATUS.md diff and the list of uncommitted files. Ask before committing and pushing. On a yes: commit on the branch they worked on (never on `main`), push, and if the work is ready for review, mark the draft PR ready (`gh pr ready`) and request review from the course director (`gh pr edit --add-reviewer TheCodeheadMT`).
6. Finish with the one-line state the other person will see first, and the branch's preview link: `https://thecodeheadmt.github.io/AI_Engineer/<branch>/`.
