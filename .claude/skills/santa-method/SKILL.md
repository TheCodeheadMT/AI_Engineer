---
name: santa-method
description: "Adversarial verification by two independent reviewers who must both pass the output, with a fix-and-re-review loop. Use when a plan, design or document must clear two independent reviewers before it goes to the user (workplan-task runs it on every plan)."
metadata:
  origin: "Ronald Skelton - Founder, RapportScore.ai"
---

# Santa Method

Make a list, check it twice. One agent reviewing its own output shares the biases that produced it; two reviewers with no shared context break that. Passing Santa means the output is ready for the user's review, never that it is approved.

Run deterministic checks first (in AI_Engineer: `.venv/bin/python -m pytest -q`, `.venv/bin/teachbooks build book`, and the lesson's row in `ALIGNMENT.md`). Santa covers what they cannot: accuracy, invented facts, completeness, consistency. Do not use it for drafts or for anything a test can decide.

## The loop

1. **Generate** the output as usual.
2. **Review twice, in parallel.** Spawn two fresh reviewer agents (the Agent tool, read-only) with the same inputs: the task spec, the output, the rubric. Neither sees the other's review.
3. **Verdict.** Both PASS: done. Otherwise merge and dedupe both lists of critical issues. An issue only one reviewer found is still real.
4. **Fix** only the flagged issues; no unrequested changes. Then go to step 2 with two new reviewers, never the old ones (they anchor on their last round).
5. **Cap:** three rounds. Still failing: stop and bring the open issues to the user.

## Reviewer prompt

```
You are an independent reviewer. You have not seen any other review of this output.
Your job is to find problems, not to approve.

Task specification: <spec>
Output under review: <output>
Rubric: <rubric>

For each rubric criterion give PASS, or FAIL with the exact problem and where it is.
Return JSON: {"verdict": "PASS" | "FAIL",
  "checks": [{"criterion": "...", "result": "PASS" | "FAIL", "detail": "..."}],
  "critical_issues": ["..."], "suggestions": ["..."]}
Only critical issues fail the verdict; suggestions never do.
```

## Rubric

The rubric decides the quality of the review: every criterion needs an objective pass condition.

| Criterion | Passes when | Fails on |
|---|---|---|
| Factual accuracy | Every claim checks out against the code, docs or sources named | Invented APIs, wrong names or versions, file:line that does not hold |
| No invention | No fabricated entities, quotes, links or references | A cited file, test or issue row that does not exist |
| Completeness | Every requirement of the spec is addressed | A skipped row, edge case or acceptance criterion |
| Project rules | The repo's `CLAUDE.md` and the stated rulings hold | A rule or ruling contradicted |
| Consistency | No contradictions inside the output | Section A says X, section B says not-X |
| Technical soundness | The design or code would work as written | A logic error, an impossible step, a wrong complexity claim |

Add task-specific rows. For course material: every objective in the chapter is taught and assessed; every number matches `tests/test_toy.py`; example, notation and course-map numbers match across chapter, slides, worksheet and assessments (see `ALIGNMENT.md`).

## Failure modes

| Symptom | Fix |
|---|---|
| Reviewers find new issues every round | The three-round cap, then the user |
| Both pass everything | Keep "find problems, not approve" in the prompt; tighten the rubric |
| Style preferences reported as failures | Objective pass conditions only |
| A fix breaks something else | Fresh reviewers each round catch it |
| Both miss the same thing | Independence reduces this, it does not remove it; the user's review stays the final check |
