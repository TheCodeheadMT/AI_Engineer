---
name: deep-explain
description: Make the user a subject matter expert on a piece of software - the task just finished, the code just written, a diff, a commit range, a PR, a module or a whole feature. Gathers the evidence first (diff, plan, interfaces, tests, events, errors, history), then teaches it in layers - why it exists, the mental model, where it sits, how it runs, the decisions and rejected alternatives, the contracts, failure modes, how it is proven, how to change it safely - and ends with the questions an expert can answer. Use when the user says "explain this deeply", "make me an expert on", "walk me through what we just did", "teach me this code", "I need to own this", "deep explain", or wants to defend or present work they did not write line by line.
---

# Deep explain: make the user the expert

The goal is not a summary. The goal is that after reading, the user can explain the target to a reviewer, a teammate or a cadet, defend its design, predict its behavior, and change it safely, without opening the code. Every claim is backed by something read in this session.

## Step 1: fix the target and the audience

1. Name the target in one line. Default when none is given: the work of this conversation (the task just finished, the code just written). Otherwise a path, a symbol, a diff, a commit range (`A..B`), a PR number, or a feature name.
2. Fix the boundary: which files, which commits, which runtime path. For "what we just did", that is the diff against the starting point (`git diff <base>`, `git log <base>..HEAD`, plus the uncommitted tree) and the plan or brief that drove it.
3. Ask at most one question, only if the target is truly ambiguous. Assume the user knows the codebase broadly, wants the depth of the person who wrote this change. Do not explain Python or the language basics.

## Step 2: gather the evidence before writing a word

Read, do not recall. Collect what applies; skip what does not exist.

- **The change itself:** `git diff --stat` and the full diff of the boundary, the commit messages, the CHANGELOG entry.
- **The intent:** the issue, plan, brief, spec or ADR that asked for it; the rulings the user made along the way (conversation, logs, memory).
- **The contracts it touches:** for fair_llm, every `fairlib/core/interfaces/` ABC on the path, its docstring and its conformance suite; the value types in `core/`; the settings keys in `config/settings.yml` and `core/config_schemas.py`.
- **The runtime path:** the entry point an adopter calls, then each hop down to the leaf, with file:line. Trace it in the code, do not guess it from names.
- **Observability and errors:** the events it emits (`core/events.py`), the typed errors it raises (`core/errors.py`), who subscribes or catches.
- **The proof:** the tests that cover it (names, what each asserts), the conformance rows, the demo that shows it, the gate results. Note what is not tested.
- **The history:** what existed before (`git show <base>:<path>`), what was deleted and why, the alternatives considered and rejected.
- **The neighbors:** the callers, the consumers downstream, what else would break if it changed.

For a large target, delegate the sweeps to an `Explore` agent with a narrow brief and keep only its conclusions. Read the central files yourself.

Anything not verified is marked "(not verified)" in the output. Never fill a gap with a plausible guess.

## Step 3: teach it in layers

Write the explanation in this order. Each layer stands on the one before, so a reader can stop at any layer and still hold something true. Size each section to the target: a small helper gets a few lines per layer, a feature gets the full treatment.

1. **In one paragraph.** What it is, what problem it solves, for whom. A reader who stops here can say what it does at a meeting.
2. **Why it exists.** The real limitation or defect it answers, what was wrong or missing before, and what would happen without it. Name the triggering issue, ruling or failure.
3. **The mental model.** The two to five concepts a person must hold in their head, and how they relate. One small diagram (ASCII in the terminal) when the relations are structural. Define every term the rest of the text uses.
4. **Where it sits.** Its layer, the interfaces it implements or drives, what it depends on and what depends on it. For fair_llm: the Design Principle 0 answer (already handled, extend the interface, or private to one implementation) and why.
5. **The adopter's path.** The smallest code a user of this writes, made only of implement, declare, configure, or pass a component to a seam. Then what fairlib does on their behalf.
6. **How it runs.** A step-by-step walk of the main path with file:line at each hop: input, each transformation, state changed, events emitted, output. Then the one or two most important alternate paths (error, retry, resume, cancel).
7. **The contracts and invariants.** What every implementation must do, what is guaranteed to callers, what must never happen (ordering, atomicity, idempotence, bounds, security). Where each is enforced, and where it is only promised.
8. **The decisions.** Each non-obvious design choice: the choice, the alternatives, why this one won, who decided (a ruling of the user's is cited as such), and what it costs. This is the section that lets the user defend the work.
9. **Failure modes.** What can go wrong, how it surfaces (typed error, degraded response, event), how a caller recovers, and the known gaps or residue left for later.
10. **How it is proven.** The tests and suites that hold each claim above, by name, and what each actually asserts. The honest list of what is not covered.
11. **Changing it safely.** Where to make the likely next changes, what to run after (tests, conformance, chassis, demos), and the traps: the coupling that is not obvious, the test that pins a behavior on purpose.
12. **What was removed or replaced.** The old surface, why it went, and the migration note, so the user can answer "where did X go?".
13. **Glossary.** Every project-specific name used, one line each.

## Step 4: prove the expertise

End with:

- **Questions an expert can answer.** Eight to fifteen questions a sharp reviewer, a teammate or a cadet would ask, each with a short answer and its file:line or test. Include at least two "what happens if" questions and one "why not do it the obvious other way".
- **Ten-second version.** Three bullet points the user can say out loud.
- **Open items.** Anything unresolved, unverified or deferred, with where it is tracked.

Offer, in one line, to quiz the user on it (ask the questions without the answers, then grade).

## Delivery

- Always publish the explanation as an Artifact page, whatever the size of the target. Run the Artifact quickstart with intent `other` first (it carries the artifact-design guidance). Give the page the layers as navigable sections, file:line references, and the diagram drawn properly. Never ask whether to publish and never stop at a terminal-only answer.
- In the terminal, give the page link and the ten-second version only. The page holds the full explanation.
- Write in plain present-state prose: what is, not before/after narration, except in layer 12. ASCII only. No internal session noise (agent ids, scratch paths) unless the user needs them to find something.

## Rules

- Evidence first. Every factual claim comes from something read this session; mark the rest "(not verified)".
- Explain the reasoning, not just the mechanics: the decisions layer is the one that makes an expert.
- Name the user's own rulings as the user's decisions so they can recognize and own them.
- Do not change code, commit, or start agents that edit files while explaining. This skill is read-only. If the explanation surfaces a defect, report it at the end under Open items and ask before fixing.
- Do not disturb running work: if a background run is editing the tree, explain from committed state or the saved patch, and say which.
