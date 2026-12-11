---
name: python-testing
description: How to write and run pytest tests in the FAIR lab repos - test-first, pytest in the repo venv, pytest.mark.asyncio for async, skipif-gated tests that need an API key or a GPU, fixtures, parametrization, mocking, and coverage. Use when writing or fixing Python tests in fair_llm, its consumers, or the AI_Engineer course repo.
---

> **In AI_Engineer:** this skill comes from the FAIR Lab plugin. Rules that name fair_llm or fairlib apply only there. Here the repo's own conventions (README, `COURSE_PLAN.md`, `ALIGNMENT.md`) win, including Unicode course-map symbols such as ⑥ in comments and docstrings.

# Python testing (FAIR lab)

The repo's `CLAUDE.md` wins over anything here.

## Run in the venv

Always `<repo>/.venv/bin/pytest` (or `<repo>/.venv/bin/python -m pytest`), never system Python.

```bash
.venv/bin/pytest tests/ -q                       # whole suite
.venv/bin/pytest tests/modules/memory/ -q        # one module
.venv/bin/pytest tests/x/test_y.py::test_z -x    # one test, stop at first failure
.venv/bin/pytest --lf                            # last failures
.venv/bin/pytest tests/ --cov=fairlib --cov-report=term-missing
```

Coverage finds untested paths. fair_llm also has a floor: `make qa` fails below `COV_FAIL_UNDER` in its Makefile (85 on main). Other repos set their own, if any.

## Test first

1. Write a failing test for the behavior (or the bug's reproduction) and watch it fail for the right reason.
2. Write the smallest code that passes.
3. Refactor with the suite green.

A bug fix ships with the test that would have caught it.

## Lab conventions

- Async tests: `@pytest.mark.asyncio`. fairlib contracts are async; test the async method, there are no sync twins.
- Tests needing an API key or a GPU: gate them with `pytest.mark.skipif` inside the test file so they skip on their own. Never use an ignore list.
  ```python
  _LIVE_KEY = os.environ.get("GEMINI_API_KEY")

  @pytest.mark.skipif(not _LIVE_KEY, reason="GEMINI_API_KEY not set")
  @pytest.mark.asyncio
  async def test_live_round_trip() -> None: ...
  ```
- Markers are only those the repo declares in `pyproject.toml`; do not add categorization markers by habit.
- Typed errors are asserted by type: `with pytest.raises(ConfigurationError):`, never by matching a broad built-in.
- Behavior is observed through typed events (subscribe on the event bus), not by counting memory or matching message strings.
- Interface behavior is proven by the interface's conformance suite against minimal partners; when you change a contract, change its conformance check first.
- Adapter tests and conformance suites define the contract: a new implementation makes them green, it does not rewrite them.
- When code is removed, its tests are removed; live behavior moves to the surviving surface.
- Before writing a test file, check whether the path exists; extend it instead of overwriting.
- Test docstrings follow the comment rules: ASCII, plain prose, no issue/PR/task/finding numbers.

## pytest patterns

Fixtures, with teardown after `yield`:

```python
@pytest.fixture
def store(tmp_path: Path) -> FileSessionStore:
    return FileSessionStore(tmp_path)
```

Use `tmp_path` for files, `monkeypatch` for env vars and attributes, shared fixtures in `conftest.py`, and scopes (`module`, `session`) only for expensive setup that tests do not mutate.

Parametrize with readable ids:

```python
@pytest.mark.parametrize(
    ("raw", "expected"),
    [("a", 1), ("", 0)],
    ids=["one-char", "empty"],
)
def test_count(raw: str, expected: int) -> None:
    assert count(raw) == expected
```

Mocking: prefer a minimal real partner (a fake implementing the interface) over `unittest.mock`. When you do mock, use `autospec=True` so signature drift fails the test, and `AsyncMock` for coroutines. Patch where the name is looked up, not where it is defined.

## Good tests

- Assert behavior and outcomes, not implementation details; one behavior per test, named for it.
- Cover the error paths and boundaries, not only the happy path.
- No sleeps for synchronization, no network in unit tests, no order dependence between tests.
- A test that cannot fail is not a test: check that it fails when the code is wrong.
