---
name: source-of-truth-search
description: Prove that a repo's documentation (README, architecture, trust and security text, DB schema, endpoint list, diagrams, run commands) is absolutely true against the code. Use when docs are declared the source of truth, before a release or handoff, after a milestone that changes behaviour, or when the user says "verify the docs", "source of truth" or "are the docs exact". If the docs match the code we are in the clear; every mismatch is a finding.
---

# Source-of-truth search

Principle: a document declared the source of truth must be provably true. Nobody is
trusted, including earlier agents' summaries, the README's own text, and your own
memory: every claim is re-derived from the code, the config, a migrated database, or a
captured response. A claim nobody can verify is reported as UNVERIFIABLE, never
assumed true. When docs and code agree, the repo is in the clear; when they differ,
decide per finding which one is wrong (the code is the default truth; if the code is
the wrong one, that is a bug to file, not a doc to bend).

## When to run
- The user declares docs "source of truth" or asks for an exactness audit.
- After any milestone, release or migration that changes behaviour, schema, routes,
  permissions, commands or topology.
- Before handing a repo to people who will rely on the docs and never read the code.

## Step 0 - Scope and freeze
1. List the documents in scope (README sections, docs/*.md, diagrams as SVG/PNG/Mermaid,
   generated blocks such as a schema dump) and their owners. Docs are verified one
   area at a time (areas below); each area has one verifier.
2. Verifiers are READ-ONLY. No verifier edits the documents, because someone may be
   editing them concurrently and because findings must be reviewed before they land.
   Fixes are applied afterwards by one writer.
3. Safety for every verifier: never touch the live deployment (containers, volumes,
   ports, real external services), never run compose in the repo directory against
   the live project, never write to a real remote. Use the in-memory test harness, a
   throwaway database container with its own name and port (removed at the end), or a
   copy of the config in a scratch directory (`docker compose config` starts nothing).
   Python only inside the repo's venv.
4. Note the git head and the migration head at the start; re-check both before
   reporting, because the tree can move while verifiers run.

## Step 1 - Split every document into atomic claims
Every sentence, table cell, number, version, port, path, env var, setting name,
default, command, diagram label and diagram arrow is a claim. Compound sentences are
split ("A write goes to GitHub first and then to the database" is two claims plus a
scope claim: which operations, exactly). Quantifiers ("every", "only", "never",
"no roles") are claims that need a search proving the absence of counterexamples.

## Step 2 - Verify each claim against primary evidence
Evidence order: running behaviour (a captured response, a migrated database) beats
code beats config beats comments beats other docs. Never use another doc as evidence.

Areas and what counts as evidence:
- **Architecture and operations.** compose file, Dockerfile, entrypoints, proxy config,
  pyproject versions, wiring. Every box and arrow in a topology diagram: does the
  connection exist, who initiates it, and is a real connection missing. Every shell
  command: read the script it calls; check argument names, env var names, defaults,
  and that the command does what the text says. Settings and their validators
  (schema code), defaults, thresholds, schedules.
- **Credentials, trust and security.** The auth flow end to end, what is stored and
  where, cookie flags and contents, CSRF coverage (list every state-changing route and
  whether it checks), redirect safety, membership/authorization checks and their
  cache and grace behaviour, which credential makes which call, permissions the code
  actually needs (grep every external API call, map each to the permission it
  requires, compare with the permissions the docs claim and the install guide asks
  for: claimed-but-unneeded and needed-but-unclaimed are both findings), secrets at
  rest, headers on file downloads, upload limits, what is sent to third parties,
  AI/LLM authority claims (prove by grep that no path lets model output change
  state). Also search for security-relevant truths the docs omit or understate.
  Trust text must never overstate; understating is also reported.
- **Endpoints and behaviour.** Enumerate the registered routes from the running app,
  diff against the documented table (missing, extra, wrong method, wrong purpose,
  wrong auth). Call the JSON endpoints and compare exact bodies, keys, types, status
  codes and headers with the documented examples. Error semantics (400/401/404/409/
  422), signed-out and non-member behaviour, mode-only routes in the other mode.
- **Flows, workers and state machines.** For each documented flow, trace the code:
  order of steps, transaction boundaries, which effects happen in-request and which
  in a worker, retry/backoff numbers, intervals. For a state diagram, derive the true
  transition table from the code (for each operation that feeds the status rule, the
  result from each starting status) and compare to every arrow and label: arrows that
  cannot occur, transitions that can occur but are missing, wrong labels.
- **Database.** Migrate a throwaway database to head. Regenerate any generated schema
  block and diff it byte for byte against the doc; ALSO introspect the catalog
  independently, because the generator itself can omit things (constraints, partial
  indexes, ON DELETE, defaults, checks, enums). Compare models to the migrated schema
  (migration drift check). Verify every one-line table description by finding who
  writes and reads that table. Verify the diagram: one box per table, spelled
  exactly, every drawn relationship is a real foreign key with the right direction
  and label, no real foreign key is missing, group labels are true, counts are right.

## Step 3 - Report format (every verifier, same shape)
A table: claim | verdict (TRUE / FALSE / PARTLY / UNVERIFIABLE) | evidence
(file:line or captured output) | exact corrected wording if not TRUE. Be exhaustive
and adversarial. End with a short list of only the FALSE / PARTLY / omitted items.
A verifier that finds nothing wrong says what it tried to break.

## Step 4 - Triage and apply (one writer)
1. Merge the verifier reports. For each non-TRUE item decide: fix the doc, fix the
   code (it is a bug), or both (a design problem the doc exposed). Items that are
   security-relevant or that show a doc was understating risk go to the user
   immediately, in plain words.
2. Apply doc fixes with the exact wording the verifier gave, then re-render any
   diagram and LOOK at it (text clipping, overlapping labels, arrows) rather than
   trusting the markup. Read a file fully before rewriting it; never write a file in
   the same expression that reads it.
3. Regenerate generated blocks with their generator; keep or add a test that fails
   when the block is stale.
4. Re-run the affected verifier on the fixed text for every FALSE item. The audit is
   done only when a full pass yields zero FALSE and zero PARTLY, and every
   UNVERIFIABLE item is either made verifiable or removed from the doc (a document
   that is the source of truth contains nothing nobody can check).

## Step 5 - Keep it true
- Add the doc areas and generators to the repo's gate (a test or CI check) so drift
  fails a build: generated schema block, route table, version/port claims where a
  machine can compare them.
- Record the audit: date, git head, migration head, per-area verdict counts, and the
  list of items fixed. Put it where the repo keeps such records.
- Re-run this skill after any milestone that touches behaviour, schema, routes,
  permissions, commands or topology.

## Pitfalls this skill exists to prevent
- Trusting an agent's summary or the doc's own wording as evidence.
- Verifying that a diagram looks right against the brief instead of against the code.
- Documenting how a system is "supposed" to work (buttons, transitions) when the code
  derives it (a calculated status, a worker doing the write).
- A generator that silently omits what it does not model.
- Fixing a doc while another writer is editing it, or truncating a file while
  rewriting it.
