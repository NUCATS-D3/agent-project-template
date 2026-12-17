---
name: verification-before-completion
description: Use when the developer verifies a change before reporting completion, handing off or landing work.
---

# Verify the final change

Compare the working tree with the issue, including new files. For every
acceptance criterion, identify the evidence that would demonstrate it.

| Claim | Evidence |
|---|---|
| Dependencies match | Successful `uv sync --locked` |
| Offline checks pass | Fresh `uv run pytest -q` output after the final edit, including skips |
| A regression is fixed | Original failure and the same case passing after the fix |
| Review is resolved | Reviewer findings and their disposition, including repeat review |
| An evaluation supports a claim | MLflow run ID, dataset version and applicable split |

Only the developer may run paid evaluation with explicit approval for cost
and endpoints. Follow CONTRIBUTING.md. Keep human approvals with their owners.

For example, if offline tests pass and paid evaluation was skipped, report
both facts and leave model quality unverified. If a required check fails,
report the command, failure and remaining work. Rerun affected checks after
any correction.

Summarize changed files, results, skips and open decisions. Close only
satisfied issues. Verification alone grants no commit, push or sync authority.
