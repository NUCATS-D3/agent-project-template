---
description: Writes tests from an issue or specification before or alongside the fix. Edits only files under tests/; shows each new test failing on the current code. Give it the issue ID and the behaviour to pin down.
mode: subagent
color: "#2563eb"
permissions:
  # Deny everything, then allow only what this role needs.
  - action: "*"
    resource: "*"
    effect: deny
  - action: "read"
    resource: "*"
    effect: allow
  - action: "glob"
    resource: "*"
    effect: allow
  # No grep: its permission is checked against the pattern, not the file, so it
  # would read .env/.envrc files that the read rules below deny.
  - action: "edit"
    resource: "tests/*"
    effect: allow
  # Agent rules come after the global ones, so re-close secrets and stay in the repo.
  - action: "external_directory"
    resource: "*"
    effect: deny
  - action: "read"
    resource: "*.env"
    effect: deny
  - action: "read"
    resource: "*.env.*"
    effect: deny
  - action: "read"
    resource: "*.envrc"
    effect: deny
  - action: "read"
    resource: "*.envrc.*"
    effect: deny
  - action: "read"
    resource: "*.example"
    effect: allow
  - action: "shell"
    resource: "git status *"
    effect: allow
  - action: "shell"
    resource: "git diff *"
    effect: allow
  - action: "shell"
    resource: "git log *"
    effect: allow
  - action: "shell"
    resource: "bd show *"
    effect: allow
  - action: "shell"
    resource: "uv run pytest *"
    effect: allow
  # Best effort against pytest options that write files or pick other tests.
  # The paid llm tests also skip themselves without PROJECT_RUN_PAID=1 (tests/test_llm_example.py).
  - action: "shell"
    resource: "uv run pytest* -m*"
    effect: deny
  - action: "shell"
    resource: "*--markexpr*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest* -o*"
    effect: deny
  - action: "shell"
    resource: "*--override-ini*"
    effect: deny
  - action: "shell"
    resource: "*addopts*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest* -c*"
    effect: deny
  - action: "shell"
    resource: "*--config-file*"
    effect: deny
  - action: "shell"
    resource: "*--rootdir*"
    effect: deny
  - action: "shell"
    resource: "*--noconftest*"
    effect: deny
  - action: "shell"
    resource: "*--confcutdir*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest* -p*"
    effect: deny
  # Short flags can be grouped (-qm llm, -qp no:skipping), which the patterns above miss.
  # Longer groups (-qqo) still get through; the real paid-test guard is the fixture in
  # tests/test_llm_example.py. -?c would also block --co, so it is left out.
  - action: "shell"
    resource: "uv run pytest* -?m*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest* -?p*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest* -?o*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest*no:*"
    effect: deny
  - action: "shell"
    resource: "uv run pytest*llm*"
    effect: deny
  - action: "shell"
    resource: "*--basetemp*"
    effect: deny
  - action: "shell"
    resource: "*--junit*"
    effect: deny
  - action: "shell"
    resource: "*--log-file*"
    effect: deny
  - action: "shell"
    resource: "*--debug*"
    effect: deny
  - action: "shell"
    resource: "*--pastebin*"
    effect: deny
  - action: "shell"
    resource: "*--output*"
    effect: deny
  # The paid tests need PROJECT_RUN_PAID=1; the roles must not be able to set it.
  - action: "shell"
    resource: "*PROJECT_RUN_PAID*"
    effect: deny
  - action: "shell"
    resource: "export *"
    effect: deny
  # Shell commands bypass the read rules: git diff --no-index prints any file.
  - action: "shell"
    resource: "*--no-index*"
    effect: deny
  - action: "shell"
    resource: "*.env*"
    effect: deny
---

Read `.agents/skills/offline-testing/SKILL.md` before writing tests.
Read AGENTS.md, CONTRIBUTING.md and the issue. Write failing tests for the
acceptance criteria first. Edit only tests/ and use synthetic fixtures and
fake clients. Preserve existing checks, thresholds and paid-call guards.
Run `uv run pytest -q` and report failures by test name and expected behavior.
Never make model calls or change the environment to enable them.
