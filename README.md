# agent-project-template

A [Copier](https://copier.readthedocs.io/) template for new Python projects that
use the agent coding setup from
[code-setup](https://github.com/NUCATS-D3/code-setup): uv, direnv with key sets,
OpenCode, Beads, MLflow, marimo, and verification tests.

## Create a project

Follow the [machine checklist](https://github.com/NUCATS-D3/code-setup/blob/main/book/getting-started.md)
first. Install Git, uv, direnv and its helpers, Beads and OpenCode. Configure
models on the machine. Review the template before trusting its tasks.

Sign in with `gh auth login` for access to this private repository. Copier
selects the latest release tag by default. To reproduce this release, add
`--vcs-ref v0.2.0` before the repository name.

```sh
cd ~/projects
uvx copier copy --trust gh:NUCATS-D3/agent-project-template my-project
```

For a clinical project, answer **yes** to the clinical guidance question.
It defaults to **no**. You can also pass `-d clinical_project=true` before the
repository name. Keep evaluation skills enabled to include both
`agent-evaluation` and `mlflow-tracking`.

Copier also asks for project details, an Azure key set (`IIL`, `AIDA` or none),
extra token names, an MLflow experiment and an optional marimo notebook.
`--trust` allows Copier to initialize Git, lock dependencies, install hooks,
make initial commits, initialize Beads and run `direnv allow`.

## Clinical projects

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
| `.agents/skills/`, `.claude/skills/` | Copier bundles `clean-code` and `land-the-plane` and links the bundled skills for Claude Code |
| `.agents/skills/beads/` | Installed and committed by `bd init` with Beads 1.4.0 |
| marimo skills | `include_marimo` includes notebook authoring, pairing, retrospectives, batch runs and conversion from Jupyter and Streamlit |
| Role skills in every project | `systematic-debugging`, `offline-testing`, `code-review` and `verification-before-completion` |
| `.opencode/agents/` | Offline tester and read-only reviewer |
| `CONTRIBUTING.md` | Responsibilities, verification, handoff and developer-only paid evaluation |
| `docs/` with `clinical-data-handling` and `omop-query` | Included with `clinical_project` |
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

## Upgrade a v0.1.0 project

Start with a clean working tree. From a project created with this template,
upgrade to v0.2.0 to add clinical guidance and the new agent roles.

```sh
cd my-project
git status --short
uvx copier update --trust --vcs-ref v0.2.0 -d clinical_project=true
```

For a nonclinical project, omit `-d clinical_project=true` and decline clinical
guidance when prompted. Review `git status` and `git diff`, including any
changes to Beads instructions in `AGENTS.md`. Resolve conflicts before running
the checks below.

```sh
uv lock
uv sync --locked
uv run pytest -q
```

For clinical projects, confirm that `docs/readiness.md` and
`.agents/skills/clinical-data-handling/SKILL.md` exist. Check both OpenCode
roles in `.opencode/agents/`. Review the new files and commit the updated
`.copier-answers.yml` and `uv.lock` with the project changes.

Use `uvx copier update --trust` to follow the latest release. For a local preview from a reviewed template checkout, run
`uvx copier copy --trust --vcs-ref HEAD . ../my-project`.

## Develop the template

```sh
uv run pytest -q      # renders each variant and runs the generated project's tests
```

Tests exercise the current source tree. With bd, direnv and uv installed,
the lifecycle test runs Copier tasks under a temporary home, publishes to
a local bare Git repository, bootstraps a second clone and checks both.
No Azure calls or external Git remotes are needed. Dependency resolution
may use the network. Local runs skip this test if a tool is missing.
GitHub Actions installs direnv and Beads 1.4.0 and runs the lifecycle test
in a separate step. Missing tools fail that step. The test also checks that
Beads hook backups stay out of the generated project's Git index.

Change files under `template/`. Questions and setup tasks are in `copier.yml`.
Tag releases so `copier update` has versions to move between.
