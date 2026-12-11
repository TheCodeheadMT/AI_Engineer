---
name: intent-driven-development
description: Turn an ambiguous or high-impact change into scoped, verifiable acceptance criteria (AC-001, ...) before or alongside implementation. Use when asked to define acceptance criteria, clarify a feature, de-risk a security/data/migration/integration change, or prepare requirements another agent will implement. Not for trivial edits, active debugging, code review, or requests whose acceptance conditions are already clear.
---

# Intent-Driven Development

Produce acceptance criteria that two people would agree were met or not, without turning the spec into ceremony.

## Rules

1. Inspect the repo, docs, issue and tests for technical facts before asking. In fair_llm, open the `core/interfaces/` contracts the change touches first.
2. Never infer product or business constraints (requirements, SLAs, policy, priorities, target users) from code. List them as assumptions to confirm until the user or an authoritative artifact states them.
3. Ask only questions whose answers cannot be inferred and change scope or behavior. Group them.
4. Do not block a clear implementation request: record assumptions and criteria briefly, then proceed. Stop for confirmation only on an open decision that risks security exposure, data loss, an irreversible migration, a broken contract, real cost, or a destructive external action.
5. Write no files, branches or commits unless asked or the active workflow requires it (workplan-task writes criteria into its plan file).
6. Tests are evidence, not truth. Manual, security or operational verification is allowed where automation cannot establish the outcome.
7. No real secrets, credentials or personal data in criteria or fixtures.
8. If a criterion proves unsatisfiable during implementation, do not drop or work around it: mark it `[revised]`, state the constraint, adjust scope or verification, and re-present only the changed criteria.

## Depth

- Quick capture (clear change, low or moderate risk): goal, in scope / out of scope, assumptions, 3-7 criteria, blocking questions.
- Full brief (ambiguous, cross-system, security, data, migration, or a handoff): the template below; confirm blocking decisions before risky work.
- Existing spec: review it for missing scope, unsafe assumptions, contradictions and unverifiable requirements; return corrected or added criteria.

## A criterion

```
AC-001: <observable behavior>
- Scenario: <starting condition>
- Action: <single trigger>
- Expected: <observable result>
- Must not: <prohibited side effect, if any>
- Verification: <test, check, or review, and the evidence it gives>
- Priority: Required | Important | Optional
```

No "correctly", "securely", "fast" or "robust" without observable evidence, or mark it as a human judgment. Criteria and tests need not map one to one.

Include only the boundaries that apply: happy path, input validation, authorization/privacy, persistence/migration, compatibility (public API, wire formats), failure recovery (no partial state, typed degraded result), idempotency/concurrency, performance threshold, usability.

## Full brief template

```markdown
# Acceptance Brief: <change>
Revision: <n>   Approval needed before risky work: Yes | No - <reason>

## Goal
<one observable outcome>

## Scope
In: ...
Out: ...

## Context
Discovered facts (from repo or artifact): ...
Product constraints (supplied, never inferred): ... or "none supplied yet"
Assumptions to confirm: ...

## Risk review
| Area | Applies? | Handling |

## Acceptance criteria
AC-001 ...

## Blocking decisions
- [ ] ...

## Verification plan
| Criterion | Evidence | Status |
```

## Pass check

Return the brief only if every answer is yes:
- Every required criterion has a scenario, an observable result and a named verification.
- Vague terms are replaced by evidence or marked as judgment.
- Product constraints are supplied or listed as assumptions, none inferred from code.
- Scope is explicit, with out-of-scope items named.
- Blocking decisions are limited to safety or correctness.
