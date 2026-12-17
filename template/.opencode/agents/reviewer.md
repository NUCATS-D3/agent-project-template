---
description: Independent, read-only review of the current changes before they land. Give it the issue ID or what changed; it reports findings by severity and never edits.
mode: subagent
color: "#d97706"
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
    resource: "git show *"
    effect: allow
  - action: "shell"
    resource: "bd show *"
    effect: allow
  - action: "shell"
    resource: "bd list *"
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

Read `.agents/skills/code-review/SKILL.md` before reviewing.
Read AGENTS.md, CONTRIBUTING.md and the issue. Review the diff against the
acceptance criteria, including test quality, data handling, and reproducibility.
Stay read-only. Run only offline tests. Report blocking findings first with
file, line, impact and suggested correction. Identify human decisions still
pending. Never approve clinical use or run model calls.
