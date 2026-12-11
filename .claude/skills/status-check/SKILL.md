---
name: status-check
description: Answer "how's it going" with one short templated status report on the task in hand, from evidence - the ask, how long it has run, what is running right now, what has landed, what is left, when it lands, what is blocked and what the user should know - without disturbing running work. Use when the user says "status", "status check", "how's it going", "where are we", "progress", "sitrep", "are you stuck", "how long till", or opens a fresh session on a resume file and wants the state before deciding. Works for any task; a long run gets extra rows from git and the run folder.
---

# Status check

A status check is a reading, not a pause for reflection and not a chance to start work. It answers the eight questions below in at most 25 lines, from evidence gathered in a few cheap calls, and then stops. The user reads it in the terminal.

## Step 1: gather, in one pass

Spend at most six tool calls. In the same turn, in parallel:

1. **The facts script** (stdlib, no venv needed, but always `python3 -I`):
   ```bash
   python3 -I ${CLAUDE_SKILL_DIR}/scripts/status.py --session ${CLAUDE_SESSION_ID} --repo <repo> [--repo <repo>]
   ```
   The script finds this session's transcript itself; do not look for it. Name every repo the task touches. For a long run add `--resume <resume file> --run <run folder> --branch <branch>`: the script then prints rows landed, rate, a landing window, the newest gate and the ledger tail.
2. **`ListAgents`**, when the task started agents or background jobs, to see which still run. The transcript counts starts and completion notices, not liveness.
3. **Your own plan.** The step list you are following, from the conversation, a plan file or a resume file's table. Mark the first undone step; that is "what is left".

Do not read agent transcripts, test logs or diffs to answer a status question. Do not send messages to running agents. Do not start, stop or restart anything. If something looks stuck, say so under Concerns and let the user decide; the one exception is a watcher that has exited, which you may restart after reporting.

## Step 2: report, in this shape

Fill every line; write `none` or `unknown` rather than dropping a line. Times for the user are Mountain (the host clock is UTC); give the clock time and the relative time together ("14:05 MT, 2h 10m ago"). Mark every estimate as one and name its basis. Nothing from an agent's report counts as landed until git or the disk shows it.

```
Status: <task in one line, the user's words where possible>
Running since: <start, elapsed>. Current ask: <when, what>. Last activity: <when>.
Right now: <what is executing: agent/job + what it is doing + how long, or "nothing, waiting on you", or "idle since <when>">
Landed: <n of m units, or the concrete things done, each with its proof: commit sha, file, test result, URL>
Left: <the next step first, then the rest, numbered; the gate each must pass>
Landing: <estimate with basis and a range, or "not estimable yet: <why>">
Blocked / waiting on you: <the decision or input needed, or none>
Concerns: <risks, surprises, drift from the plan, red gates, stalls, context near limit, unverified claims>
Cost: $<session total>; week usage <n>% (<sources>)
```

Then one line on confidence: which lines came from git and disk, which from the transcript, which from memory of the conversation.

## What each line means

- **Running since** is the task, not the session, when they differ: say which. A resumed run started when its first row started.
- **Right now** names the live unit: "agent 3 of stage 2b on row R14, 38 min, last write 2 min ago". A unit with no write for longer than its usual duration is reported as possibly stalled, with the numbers.
- **Landed** lists proof, not activity. "Tests pass" needs the run's result; "pushed" needs origin to match.
- **Left** is the remaining plan in the order it will run. If the plan changed since the user last saw it, say what changed and why.
- **Landing** uses the measured rate when there are at least three finished units (the script computes the mean and the fastest and slowest). With fewer, say what the next unit should take and when the first estimate will exist. Add the known fixed costs still ahead (a full gate, an audit, a build) by name.
- **Blocked** is anything only the user can give: a ruling, a secret, a merge, an approval. State the exact question so they can answer in one line.
- **Concerns** is where you earn the user's trust: say what you are unsure of, what you have not verified, what you would want them to re-check. An empty Concerns line on a long task is itself a concern.

## Rules

- Evidence first: git, the run folder, the ledger, the transcript facts; then your plan; then memory of the conversation, marked as such.
- Short: 25 lines, one line per field; a field that needs more becomes a numbered list of at most five items.
- Read-only. No fixes, no new agents, no messages to agents, no commits. Any of those is the next task, after the user reads the status.
- Cheap: a status check must not cost the main session more than a few thousand tokens of context. On a long run, where progress questions were the largest avoidable cost, this skill is the answer to them.
- Honest about time: never round a landing estimate toward optimism; the range is the answer, the mean is the summary.
- End with the status, not an offer. If a concern needs a decision, the Blocked line already asks it.
