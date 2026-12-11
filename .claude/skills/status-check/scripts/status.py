"""Facts for a status check on the current task, from the session transcript, git and disk.

status.py (--session ID | --transcript FILE) [--repo PATH ...] [--hours N] [--costs FILE] [--tz Area/City]
          [--resume FILE] [--run DIR] [--branch NAME] [--since SHA] [--total N]

Prints one block of facts, each line naming its source in brackets: when the
session and the current ask started and how long ago, the last activity, the
agents and background jobs started and which have reported, the files written,
each repo's branch, dirty files, recent commits and push state, the session
cost, and, for a long run with a resume file, rows landed, rate, landing
estimate, newest gate and ledger tail. It reads no agent's transcript and
takes no report on trust. Stdlib only; run it with a venv python and -I.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROW_LINE = re.compile(
    r"^\|\s*\[( |x|X)\]\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([0-9a-f]{6,40})?\s*\|"
)


def when(text: str | None) -> datetime | None:
    if not text:
        return None
    return datetime.fromisoformat(str(text).replace("Z", "+00:00"))


def fmt_delta(delta: timedelta) -> str:
    total = max(0, int(delta.total_seconds()))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    if days:
        return f"{days}d {hours}h {minutes}m"
    if hours:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            b.get("text", "")
            for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def read_transcript(path: Path) -> dict:
    """Timestamps, human prompts, tool calls, agents, background jobs and files from one transcript."""
    facts: dict = {
        "session_id": None,
        "first": None,
        "last_prompt": None,
        "last_prompt_text": "",
        "prompts": 0,
        "tool_calls": 0,
        "last_activity": None,
        "agents": [],
        "background": [],
        "notifications": 0,
        "files": [],
        "interrupted": 0,
    }
    seen_files: set[str] = set()
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = rec.get("type")
            if kind not in ("user", "assistant"):
                continue
            if rec.get("isSidechain"):
                continue
            stamp = when(rec.get("timestamp"))
            facts["session_id"] = facts["session_id"] or rec.get("sessionId")
            if facts["first"] is None and stamp:
                facts["first"] = stamp
            if stamp:
                facts["last_activity"] = stamp
            content = rec.get("message", {}).get("content")
            blocks = content if isinstance(content, list) else []
            if kind == "user":
                if any(
                    isinstance(b, dict) and b.get("type") == "tool_result"
                    for b in blocks
                ):
                    continue
                if rec.get("isMeta"):
                    continue
                text = text_of(content).strip()
                if not text:
                    continue
                if "<task-notification>" in text:
                    facts["notifications"] += 1
                    continue
                if text.startswith("<"):
                    continue
                facts["prompts"] += 1
                facts["last_prompt"] = stamp
                facts["last_prompt_text"] = text
                continue
            for b in blocks:
                if not isinstance(b, dict) or b.get("type") != "tool_use":
                    continue
                facts["tool_calls"] += 1
                name = b.get("name", "")
                inp = b.get("input") or {}
                if name == "Agent":
                    facts["agents"].append(
                        (stamp, str(inp.get("description", ""))[:70])
                    )
                elif name == "Bash" and inp.get("run_in_background"):
                    facts["background"].append(
                        (stamp, str(inp.get("description", ""))[:70])
                    )
                elif name == "Workflow":
                    facts["background"].append((stamp, "workflow"))
                elif name in ("Write", "Edit", "NotebookEdit", "MultiEdit"):
                    fp = inp.get("file_path") or inp.get("notebook_path")
                    if fp and fp not in seen_files:
                        seen_files.add(fp)
                        facts["files"].append(fp)
            if rec.get("interruptedMessageId"):
                facts["interrupted"] += 1
    return facts


def run_git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
    )
    return proc.stdout.strip() if proc.returncode == 0 else ""


def repo_facts(repo: Path, hours: float) -> str | None:
    if not run_git(repo, "rev-parse", "--git-dir"):
        return None
    branch = run_git(repo, "rev-parse", "--abbrev-ref", "HEAD") or "?"
    dirty = run_git(repo, "status", "--porcelain")
    dirty_n = len(dirty.splitlines()) if dirty else 0
    recent = run_git(
        repo, "log", f"--since={int(hours * 60)} minutes ago", "--format=%h %s"
    )
    recent_n = len(recent.splitlines()) if recent else 0
    last = recent.splitlines()[0][:90] if recent else ""
    state = ""
    upstream = run_git(repo, "rev-parse", "--abbrev-ref", "@{upstream}")
    if upstream:
        counts = run_git(
            repo, "rev-list", "--left-right", "--count", f"{upstream}...HEAD"
        )
        if counts:
            behind, ahead = counts.split()
            state = f", {ahead} ahead / {behind} behind {upstream}"
    else:
        state = ", no upstream"
    line = f"{repo.name}: {branch}{state}; {dirty_n} dirty; {recent_n} commits in {hours:g}h"
    if last:
        line += f"; newest: {last}"
    return line


def commits_since(
    repo: Path, branch: str, since: str
) -> list[tuple[str, datetime, str]]:
    out = run_git(
        repo, "log", "--reverse", "--format=%h%x09%aI%x09%s", f"{since}..{branch}"
    )
    rows = []
    for line in out.splitlines():
        sha, stamp, subject = line.split("\t", 2)
        rows.append((sha, datetime.fromisoformat(stamp), subject))
    return rows


def resume_table(path: Path) -> tuple[int, int, int, str | None]:
    """(stages, stages ticked, rows named, first start sha) from a resume file's table."""
    stages = ticked = rows = 0
    first_sha = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = ROW_LINE.match(line)
        if not m:
            continue
        stages += 1
        if m.group(1).lower() == "x":
            ticked += 1
        if not m.group(2).lower().startswith(("audit", "close")):
            rows += len([r for r in m.group(3).split(",") if r.strip()])
        if first_sha is None and m.group(4):
            first_sha = m.group(4)
    return stages, ticked, rows, first_sha


def newest_gate(run_dir: Path) -> tuple[str, datetime, str] | None:
    gate = run_dir / "gate"
    if not gate.is_dir():
        return None
    best = None
    for chunk in gate.iterdir():
        summary = chunk / "summary.txt"
        if summary.is_file():
            mtime = summary.stat().st_mtime
            if best is None or mtime > best[0]:
                best = (mtime, summary)
    if best is None:
        return None
    text = best[1].read_text(encoding="utf-8", errors="replace").strip()
    first = text.splitlines()[0] if text else "(empty)"
    verdict = "red" if re.search(r"\b(fail|FAIL|error|rc=[1-9])\b", text) else "ok"
    stamp = datetime.fromtimestamp(best[0], timezone.utc)
    return best[1].parent.name, stamp, f"{verdict}: {first[:120]}"


def session_cost(costs: Path, session_id: str | None) -> float | None:
    if not costs.is_file():
        return None
    latest = None
    for line in costs.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if session_id and row.get("session_id") != session_id:
            continue
        if latest is None or str(row.get("timestamp")) > str(latest.get("timestamp")):
            latest = row
    return None if latest is None else float(latest.get("estimated_cost_usd") or 0)


def week_usage(state: Path) -> str | None:
    """The week's usage from the status line's saved JSON, with its age."""
    if not state.is_file():
        return None
    try:
        status = json.loads(state.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return None
    week = (status.get("rate_limits") or {}).get("seven_day") or {}
    pct = week.get("used_percentage", week.get("utilization"))
    if not isinstance(pct, (int, float)):
        return None
    age = datetime.now(timezone.utc) - datetime.fromtimestamp(
        state.stat().st_mtime, timezone.utc
    )
    return f"week usage {pct:.0f}%, read {fmt_delta(age)} ago [statusline_last.json]"


def long_run_lines(args, repo: Path, now: datetime, local) -> list[str]:
    lines = []
    since, total = args.since, args.total
    stages = None
    if args.resume:
        stages = resume_table(Path(args.resume).expanduser())
        since = since or stages[3]
        total = total or stages[2]
    if not since or not args.branch:
        return ["long run: pass --branch and --since (or a --resume with a start sha)"]
    start_text = run_git(repo, "log", "-1", "--format=%aI", since)
    started = datetime.fromisoformat(start_text) if start_text else None
    commits = commits_since(repo, args.branch, since)
    landed = len(commits)
    head = run_git(repo, "rev-parse", "--short", args.branch) or "?"
    origin = run_git(repo, "rev-parse", "--short", f"origin/{args.branch}")
    pushed = (
        "pushed" if origin == head else f"NOT pushed (origin at {origin or 'none'})"
    )
    lines.append(
        f"rows landed {landed}"
        + (f" of {total}" if total else "")
        + f"; head {head}, {pushed} [git]"
    )
    if commits:
        sha, stamp, subject = commits[-1]
        lines.append(
            f"last row {fmt_delta(now - stamp)} ago: {sha} {subject[:90]} [git]"
        )
    if stages:
        lines.append(f"stages ticked {stages[1]} of {stages[0]} [resume table]")
    if landed >= 3 and started:
        gaps, prev = [], started
        for _, stamp, _ in commits:
            gaps.append((stamp - prev).total_seconds())
            prev = stamp
        mean, fastest, slowest = sum(gaps) / len(gaps), min(gaps), max(gaps)
        lines.append(
            f"rate: mean {fmt_delta(timedelta(seconds=mean))} per row, fastest "
            f"{fmt_delta(timedelta(seconds=fastest))}, slowest {fmt_delta(timedelta(seconds=slowest))} [git]"
        )
        if total and total > landed:
            left = total - landed
            eta = now + timedelta(seconds=mean * left)
            low = now + timedelta(seconds=fastest * left)
            high = now + timedelta(seconds=slowest * left)
            lines.append(
                f"landing estimate: {left} rows left; {local(eta)} at the mean, "
                f"between {local(low)} and {local(high)} [estimate from git rate]"
            )
    elif total and total > landed:
        lines.append(
            f"landing estimate: not yet, needs 3 landed rows (have {landed}) [estimate]"
        )
    if args.run:
        run_dir = Path(args.run).expanduser()
        gate = newest_gate(run_dir)
        if gate:
            chunk, stamp, text = gate
            lines.append(
                f"newest gate {chunk}, {fmt_delta(now - stamp)} ago, {text} [gate folder]"
            )
        else:
            lines.append("newest gate: none [gate folder]")
        ledger = run_dir / "ledger.md"
        if ledger.is_file():
            rows = [
                ln
                for ln in ledger.read_text(
                    encoding="utf-8", errors="replace"
                ).splitlines()
                if ln.strip()
            ]
            lines.append(
                f"ledger {len(rows)} lines; last: {rows[-1][:160] if rows else '(empty)'} [ledger]"
            )
    return lines


def config_dir() -> Path:
    """The Claude Code config folder: CLAUDE_CONFIG_DIR, else ~/.claude."""
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def find_transcript(session: str) -> Path | None:
    """The main transcript of a session id, searched across every project folder."""
    hits = sorted((config_dir() / "projects").glob(f"*/{session}.jsonl"))
    return hits[0] if hits else None


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument(
        "--session",
        help="the session id; the transcript is found under the config folder",
    )
    which.add_argument("--transcript", help="the main session's .jsonl")
    ap.add_argument(
        "--repo",
        action="append",
        default=[],
        help="a repo to report; repeatable; default: cwd",
    )
    ap.add_argument("--hours", type=float, default=24, help="window for recent commits")
    ap.add_argument("--costs", default=str(config_dir() / "metrics/costs.jsonl"))
    ap.add_argument("--tz", default="America/Denver")
    ap.add_argument(
        "--state",
        default=str(config_dir() / "state/statusline_last.json"),
        help="the status line's saved JSON, for the week's usage",
    )
    ap.add_argument("--resume", help="long run: the resume file with the stage table")
    ap.add_argument("--run", help="long run: the run folder (gate/, ledger.md)")
    ap.add_argument("--branch", help="long run: the run's branch")
    ap.add_argument("--since", help="long run: start sha; default from --resume")
    ap.add_argument(
        "--total", type=int, help="long run: rows planned; default from --resume"
    )
    args = ap.parse_args()

    zone = ZoneInfo(args.tz)
    now = datetime.now(timezone.utc)

    def local(stamp: datetime) -> str:
        return stamp.astimezone(zone).strftime("%Y-%m-%d %H:%M %Z")

    if args.session:
        found = find_transcript(args.session)
        if found is None:
            print(
                f"no transcript for session {args.session} under {config_dir() / 'projects'}"
            )
            return 2
        transcript = found
    else:
        transcript = Path(args.transcript).expanduser()
    facts = read_transcript(transcript)
    print(f"facts at {local(now)}; source in brackets")
    if facts["first"]:
        print(
            f"session started {local(facts['first'])}, {fmt_delta(now - facts['first'])} ago; {facts['prompts']} prompts [transcript]"
        )
    if facts["last_prompt"]:
        ask = facts["last_prompt_text"].replace("\n", " ")[:140]
        print(
            f"current ask {fmt_delta(now - facts['last_prompt'])} ago: {ask!r} [transcript]"
        )
    if facts["last_activity"]:
        print(
            f"last activity {fmt_delta(now - facts['last_activity'])} ago; {facts['tool_calls']} tool calls; {facts['interrupted']} interruptions [transcript]"
        )
    started = len(facts["agents"]) + len(facts["background"])
    if started:
        print(
            f"agents {len(facts['agents'])}, background jobs {len(facts['background'])}, "
            f"completion notifications {facts['notifications']}: the rest run or are unreported, confirm with ListAgents [transcript]"
        )
        for stamp, desc in facts["agents"][-5:]:
            print(f"  agent {fmt_delta(now - stamp) if stamp else '?'} ago: {desc}")
        for stamp, desc in facts["background"][-5:]:
            print(
                f"  background {fmt_delta(now - stamp) if stamp else '?'} ago: {desc}"
            )
    if facts["files"]:
        shown = ", ".join(str(Path(*Path(f).parts[-2:])) for f in facts["files"][-8:])
        print(f"files written {len(facts['files'])}: {shown} [transcript]")

    repos = [Path(r).expanduser().resolve() for r in args.repo] or [Path.cwd()]
    for repo in repos:
        line = repo_facts(repo, args.hours)
        if line:
            print(f"{line} [git]")

    if args.resume or args.since:
        for line in long_run_lines(args, repos[0], now, local):
            print(line)

    cost = session_cost(Path(args.costs).expanduser(), facts["session_id"])
    if cost is not None:
        print(f"session cost ${cost:,.2f} at the last Stop [costs.jsonl]")
    usage = week_usage(Path(args.state).expanduser())
    if usage:
        print(usage)
    return 0


if __name__ == "__main__":
    sys.exit(main())
