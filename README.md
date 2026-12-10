# agent-project-template

A [Copier](https://copier.readthedocs.io/) template for new Python projects that
use the agent coding setup from
[code-setup](https://github.com/NUCATS-D3/code-setup): uv, direnv with key sets,
OpenCode, Beads, MLflow, marimo, and verification tests.

## Create a project

Do the one-time machine setup in the code-setup README first (keys, direnv
helpers, OpenCode, Beads). Then:

```sh
cd ~/projects
uvx copier copy --trust gh:NUCATS-D3/agent-project-template my-project
```

Copier asks for the project name, description, Azure key set (`IIL`, `AIDA`, or
none), extra tokens (for example `HF_TOKEN`), the MLflow experiment name, and
whether to include a marimo notebook. `--trust` lets it run the setup tasks:
`git init`, `uv lock`, a first commit, `bd init` (which makes its own commit),
and `direnv allow`. A task whose tool is not installed prints what to run later.

This repository is private, so `gh auth login` must have run first.

## What a new project contains

| File | Purpose |
|---|---|
| `pyproject.toml` | uv project with a `src/` package; pytest skips `llm`-marked tests unless you pass `-m llm` |
| `.envrc`, `.envrc.example` | `use azure <SET>`, `use secrets tokens ...`, MLflow settings; no keys |
| `opencode.json` | the OpenCode model for the chosen key set (for example `azure-claude-aida/claude-opus-5-5`) |
| `AGENTS.md`, `CLAUDE.md` | Verify commands and rules for agents; `bd init` appends its Beads section |
| `.agents/skills/land-the-plane`, `.claude/skills/` | the session-closing skill for OpenCode, Codex, and Claude Code |
| `tests/` | a smoke test and a pattern for tests that call a real model |
| `scripts/check_sensitive.py`, `scripts/install-hooks.sh`, `.sensitive-allow` | pre-commit check that blocks likely PHI, secrets, and data files (see below) |
| `.github/workflows/tests.yml` | the same check on every tracked file, then offline tests, on every push |
| `notebooks/explore.py` | optional marimo notebook that logs a run to MLflow on a button press |

## PHI and secrets check

Every commit runs `scripts/check_sensitive.py` on the staged files. It blocks:

- **likely PHI**: SSNs, medical record numbers, dates of birth, US phone numbers,
  and email addresses outside allowed domains
- **secrets**: private keys, AWS/GitHub/OpenAI/Anthropic/Hugging Face tokens, and
  assignments such as `API_KEY = "..."`; with
  [gitleaks](https://github.com/gitleaks/gitleaks) installed (`brew install gitleaks`)
  its ruleset runs as well
- **files that should not be in git**: `.csv`, `.parquet`, `.xlsx`, databases,
  DICOM and HL7 files, `.env` files, private keys, and anything over 5 MB

It prints the file, line, and rule, never the matched text, so a finding does
not copy PHI or a key into your terminal or an agent's log. It uses only the
Python standard library, so it needs no install.

The copy step installs the hook. With Beads, git's hooks live in `.beads/hooks`;
the check runs alongside Beads' own hook. Each teammate runs
`sh scripts/install-hooks.sh` once after cloning. CI runs
`python3 scripts/check_sensitive.py --all` on every push, because
`git commit --no-verify` skips local hooks.

For synthetic test data, add `path <glob>` to `.sensitive-allow`, or put
`sensitive-scan: allow` on the line. Patterns cannot find names or free-text
clinical details, so the check is a guardrail, not de-identification: keep real
patient data out of repositories.

## Update a project when the template changes

```sh
cd my-project
uvx copier update --trust
```

Copier records the template version in `.copier-answers.yml` and merges template
changes into your project. Where you (or `bd init`, which appends to `.gitignore`
and `AGENTS.md`) changed the same lines, it leaves git conflict markers; resolve
them like a merge conflict. Review the diff before committing. Commit or stash
your own changes first, since Copier needs a clean working tree.

## Develop the template

```sh
uv run pytest -q      # renders each variant and runs the generated project's tests
```

Change files under `template/`. Questions and setup tasks are in `copier.yml`.
Tag releases (`git tag v0.2.0`) so `copier update` has versions to move between.
