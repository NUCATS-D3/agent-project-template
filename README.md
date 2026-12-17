# agent-project-template

A [Copier](https://copier.readthedocs.io/) template for new Python projects that
use the agent coding setup from
[code-setup](https://github.com/NUCATS-D3/code-setup): uv, direnv with key sets,
OpenCode, Beads, MLflow, marimo, and verification tests.

## Create a project

Follow the [machine checklist](https://github.com/NUCATS-D3/code-setup/blob/main/book/getting-started.md)
first. Install Git, uv, direnv and its helpers, Beads and OpenCode. Configure
models on the machine. Install marimo, OMOP query and clean-code skills
separately when needed. Review the template before trusting its tasks.

```sh
cd ~/projects
uvx copier copy --trust gh:NUCATS-D3/agent-project-template my-project
```

Copier asks for the project name, description, Azure key set (`IIL`, `AIDA`, or
none), extra tokens (for example `HF_TOKEN`), the MLflow experiment name, and
whether to include clinical guidance, evaluation skills and a marimo notebook. `--trust` lets it run the setup tasks:
`git init`, `uv lock`, a first commit, `bd init` (which makes its own commit),
and `direnv allow`. A task whose tool is not installed prints what to run later.

This repository is private, so `gh auth login` must have run first.

## Clinical projects

Select **clinical project** (`-d clinical_project=true`, off by default).
Start with synthetic fixtures. Open the generated `docs/readiness.md` with
the owner. It links to guidance on data handling, agent scope, experiment
tracking and clinical validation. Keep approval evidence in the designated
institutional system. This scaffold grants no access or approval.

Use a coding workspace separate from clinical storage. Authorized operators
run reviewed code in approved compute. Humans decide what outputs may leave
that environment. Review prompts, notebook output, traces and MLflow artifacts
separately from Git. Keep patient data out of all starter examples.

The generated README covers publishing and teammate setup, including
`bd bootstrap`. The owner publishes the issue history before anyone clones.
See CONTRIBUTING.md in the generated project for the issue-to-review workflow.

## What a new project contains

| File | Purpose |
|---|---|
| `pyproject.toml` | uv project with a `src/` package; pytest skips `llm`-marked tests unless you pass `-m llm` |
| `.envrc`, `.envrc.example` | `use azure <SET>`, `use secrets tokens ...`, MLflow settings; no keys |
| `opencode.json` | the OpenCode model for the chosen key set (for example `azure-claude-aida/claude-opus-5-5`) |
| `AGENTS.md`, `CLAUDE.md` | Verify commands and rules for agents; `bd init` appends its Beads section |
| `.agents/skills/land-the-plane`, `.claude/skills/` | the session-closing skill for OpenCode, Codex, and Claude Code |
| `.opencode/agents/` | Offline tester and read-only reviewer |
| `CONTRIBUTING.md` | Responsibilities, verification, handoff and developer-only paid evaluation |
| `docs/` and `clinical-data-handling` | Optional clinical guidance and project skill |
| `agent-evaluation` and `mlflow-tracking` | Optional project skills, enabled by default with `include_evaluation` |
| `tests/` | Smoke test, offline scoring and an opt-in Azure synthetic evaluation logged to MLflow |
| `scripts/check_sensitive.py`, `scripts/install-hooks.sh`, `.sensitive-allow` | pre-commit check that blocks likely PHI, secrets, and data files (see below) |
| `.github/workflows/tests.yml` | the same check on every tracked file, then offline tests, on pull requests and pushes to main |
| `notebooks/explore.py` | optional marimo notebook that logs a run to MLflow on a button press |

## PHI and secrets check

Once installed, the pre-commit hook runs `scripts/check_sensitive.py` on the staged files. It blocks:

- **likely PHI**: SSNs, medical record numbers, dates of birth, US phone numbers,
  and email addresses outside allowed domains
- **secrets**: private keys, AWS/GitHub/OpenAI/Anthropic/Hugging Face tokens, and
  assignments such as `API_KEY = "..."`; with
  [gitleaks](https://github.com/gitleaks/gitleaks) installed (`brew install gitleaks`)
  its ruleset runs as well
- **files that should not be in git**: `.csv`, `.parquet`, `.xlsx`, databases,
  DICOM and HL7 files, `.env` files, private keys, and anything over 5 MB

It prints the file, line and rule while omitting matched text. Keep filenames free of identifiers. It uses only the
Python standard library, so it needs no install.

The copy step installs the hook. With Beads, git's hooks live in `.beads/hooks`;
the check runs alongside Beads' own hook. Each teammate runs
`sh scripts/install-hooks.sh` once after cloning. CI runs
`python3 scripts/check_sensitive.py --all` on pull requests and pushes to main, because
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

Review changes in existing roles and project docs. Refresh the lock with
`uv lock` if dependencies changed, then run `uv sync --locked && uv run pytest -q`.
The GitHub copy command uses the latest tag. To preview a reviewed checkout
before release, use `uvx copier copy --trust --vcs-ref HEAD . ../my-project`.

## Develop the template

```sh
uv run pytest -q      # renders each variant and runs the generated project's tests
```

Tests exercise the current source tree. With bd, direnv and uv installed,
the lifecycle test runs Copier tasks under a temporary home, publishes to
a local bare Git repository, bootstraps a second clone and checks both.
No Azure calls or external Git remotes are needed. Dependency resolution
may use the network. The lifecycle test skips when a required tool is missing.

Change files under `template/`. Questions and setup tasks are in `copier.yml`.
Tag releases (`git tag v0.2.0`) so `copier update` has versions to move between.
