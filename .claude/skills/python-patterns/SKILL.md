---
name: python-patterns
description: Python style and idioms for the FAIR lab repos - PEP 8, type annotations on every signature, immutable value types, ruff/black/isort from the venv, typed errors, async contracts, plain-prose ASCII comments, config through settings. Use when writing or reviewing Python in fair_llm, its consumers, or the AI_Engineer course repo and structure, typing or idiom is in question.
---

> **In AI_Engineer:** this skill comes from the FAIR Lab plugin. Rules that name fair_llm or fairlib apply only there. Here the repo's own conventions (README, `COURSE_PLAN.md`, `ALIGNMENT.md`) win, including Unicode course-map symbols such as ⑥ in comments and docstrings.

# Python patterns (FAIR lab)

The repo's `CLAUDE.md` (Design Principles, Coding Rules, Python Standards) is binding and wins over this file.

## Style and tooling

- PEP 8; Python 3.11+ (CI uses 3.12).
- Format and lint from the venv: `<repo>/.venv/bin/ruff check`, `<repo>/.venv/bin/ruff format`. Imports ordered stdlib, third-party, local (isort rules via ruff).
- Static checks: `<repo>/.venv/bin/bandit -r fairlib/` for security; pyright where the repo runs it.

## Types

- Annotate every function signature, including `-> None`.
- Use built-in generics and unions: `list[str]`, `dict[str, int]`, `X | None`.
- Avoid `Any` when a real type, a `Protocol`, or a `TypeVar` fits.
- Value types are immutable: `@dataclass(frozen=True)`, `NamedTuple`, or a frozen Pydantic model. Tool inputs and outputs are Pydantic models, never raw dicts.
- One operation with no state is a callable, not a class.

## Errors

- Raise the project's typed errors (`FairlibError` subclasses in fair_llm), so callers route recovery by type. Built-ins only from the list in CLAUDE.md.
- Catch specific exceptions; never bare `except:` or a silent `except Exception: pass`.
- Chain causes: `raise ConfigurationError("...") from exc`.
- A degraded result is a typed object plus an event, never a quiet default.
- Render a caught foreign exception with the project's helpers (`exception_text`), not `str(exc)`.

## Async

- Contracts are async; a sync caller calls the async method. No sync twins.
- Never block inside a coroutine (no `time.sleep`, blocking file or network I/O); use `asyncio` primitives or a thread offload.
- Always `await` coroutines; keep references to tasks you create.

## Idioms

- Context managers for every resource (`with open(...)`, `async with`).
- Comprehensions for simple transforms; a named generator function when it grows conditions.
- Generators for large or streamed data.
- `isinstance` over `type(x) ==` (and `exact_isinstance` for foreign exceptions in fair_llm).
- `x is None`, never `x == None`.
- No mutable default arguments: default to `None` and build inside.
- `"".join(parts)` over `+=` in loops.
- No `from x import *`; explicit imports; no shadowed builtins.
- Library code logs through the project logger, never `print()`. Demos print by design and never `assert`.

## Comments and docstrings

- Plain prose: no double-backtick RST refs, no `*emphasis*` or `**bold**`, no heading bars.
- ASCII only: write ` - `, `'`, `"`, `->`.
- No internal reference numbers (issue/PR/ADR/CWE/task/finding ids).
- Short and declarative; describe what is, not what changed. Interface docstrings say what an implementer must do.

## Configuration and secrets

- One source of truth: `settings.yml` -> Pydantic schemas -> the settings singleton. No provider kwargs that bypass the schema.
- Secrets from `.env` via python-dotenv or settings, never in source.

## Simplicity

fairlib is taught. Prefer the design with fewer concepts on the adopter's path, and remove any field, keyword or setting a change leaves unread.
