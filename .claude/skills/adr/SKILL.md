---
name: adr
description: Write an architecture decision record (ADR) for the FAIR workspace in the lab's house format. Use when a design decision needs recording, when a Per-PR Design Checklist or design-fit "no" needs a captured rationale, or when the user says "write an ADR".
---

# Architecture decision record

ADRs are the audit trail for every conscious deviation from fair_llm's Design Principles and for every load-bearing interface choice.

## Steps

1. Where it goes.
   - Use the ADR location the repo's `CLAUDE.md` names. If it names none, ask the user where ADRs go before writing.
   - Number: the highest four-digit `NNNN-` prefix in that folder plus one, zero-padded. File: `NNNN-<kebab-case-title>.md`.

2. Gather the content from the code, not just the user:
   - Current state, with file:line evidence and real costs (line counts, error counts, measurements).
   - The decision, the interface it lands on, and why now.
   - Each alternative and why it loses.
   - The Design Principles or checklist items it touches, named in a line each, not restated.
   - For a checklist "no": which item, and why the deviation is acceptable. For a design-fit "no" (`${CLAUDE_SKILL_DIR}/../pull-request-review/DESIGN_FIT.md`): which of the thirteen checks, and the simpler alternative rejected and why. "We already wrote it" is not a reason.

3. Write it in this format:

```markdown
# ADR-NNNN: <Title>

| Field | Value |
|---|---|
| Status | Proposed (YYYY-MM-DD) |
| Date | YYYY-MM-DD |
| Branch | `<branch>` (<repo>) |
| Issue | <issue or PR link, or "none"> |
| Author | <name> |

## Context
The concrete problem: file paths, measured costs, and the design principle that names the fix.

## Decision
### 1. <first change>
Exact signatures; code blocks where load-bearing. One subsection per change.

## Consequences
### Positive
### Negative and risks
Each risk with its Mitigation.
### Alternatives considered and rejected
1. <alternative> - <why rejected>

## Acceptance criteria
Numbered, testable, naming test files where possible.

## Implementation plan
Phased, test-first. Only for an ADR written before implementation; for an after-the-fact record write "after the fact" in Status and omit this section.

## Per-PR Design Checklist
One row per item of the checklist in fair_llm's CLAUDE.md (count them now), with a verdict each.

## Sign-off
- [ ] Approved (Status -> Accepted)
- [ ] Implementation complete
- [ ] Merged (Status -> Implemented)
```

4. Rules: ASCII only (` - ` not dashes, `->` not arrows, no smart quotes). Markdown tables and fences are fine. Self-contained: repo-relative paths and exact class and method names, so a reader needs no other document. New ADRs start Proposed; only a person moves them to Accepted, after the team reviews them.

5. Hand off: report the path and its Proposed status. Never tick anything in the workplan or issue docs. The user reviews and commits; stage only if asked, never commit or push.
