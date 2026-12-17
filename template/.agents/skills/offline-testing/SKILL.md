---
name: offline-testing
description: Use when the tester translates acceptance criteria into failing offline tests before implementation.
---

# Offline testing

Work only in `tests/`. Read the issue and existing tests. If two outcomes
could both satisfy a criterion, ask the developer to settle the ambiguity.

| Situation | Tester response |
|---|---|
| A behavior is missing | Exercise the public interface with a small synthetic example and assert the expected result. |
| A service is involved | Use a fake client and check the request and response handling locally. |
| The test already passes | Report existing coverage or find the missing boundary case. |
| Collection or setup fails | Report the blocker separately. It does not demonstrate the defect. |

Run `uv run pytest -q`. Give the developer the test name, criterion, expected
and observed values, and any unrelated failures. Leave implementation to the
developer. Preserve existing assertions, scoring thresholds and paid-test
guards. Never enable paid checks, call a model or change the environment.

For example, if duplicate answers must count once, submit two identical
synthetic answers and assert a count of one. A count of two reproduces the
bug. A missing import leaves the behavior untested.
