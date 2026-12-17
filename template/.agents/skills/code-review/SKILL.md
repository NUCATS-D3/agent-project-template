---
name: code-review
description: Use when the developer requests or responds to review, or the reviewer checks a change against an issue.
---

# Code review

## Developer request

Give the reviewer the issue, acceptance criteria, scope including new files,
and test results. Identify skipped checks and outstanding human decisions.

## Read-only review

Inspect the changed files and relevant callers. Map each criterion to an
observable outcome and a test that would detect a regression. Check boundary
cases, synthetic fixtures, reproducibility and preservation of quality gates.
Stay read-only, including Beads. Only run offline checks with `uv run pytest -q`.
Never call a model or approve clinical use.

| Finding | Report |
|---|---|
| Blocking | File and line, triggering input, observed or predicted impact, and smallest correction |
| Follow-up | Concrete improvement and why it can wait |
| No findings | Scope reviewed, checks run and remaining uncertainty |

Lead with blockers. For example, if an empty answer list earns full credit,
cite the scoring branch and the criterion it violates. Say whether a test
reproduced the result or you inferred it from the diff.

## Developer response

Check each finding against the code and issue. Fix confirmed blockers and add
regression coverage. Record evidence in Beads for any disputed blocker.
File follow-ups, rerun affected checks and request review of the revised diff.
