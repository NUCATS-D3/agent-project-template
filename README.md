# agent-project-template

Create a Python project with [Copier](https://copier.readthedocs.io/),
uv, offline tests, Beads issue tracking and local agent skills. Add marimo,
MLflow evaluation and clinical guidance as needed.

## Create a project

Use a shell with Git, Python 3, [uv](https://docs.astral.sh/uv/getting-started/installation/),
[direnv](https://direnv.net/) and [Beads](https://github.com/gastownhall/beads)
on your path. Set your Git commit name and email and enable the direnv shell
hook. We test with Beads 1.4.0. OpenCode is optional.

Review [the setup tasks](copier.yml) before using `--trust`. They initialize
a local Git repository, lock dependencies, install hooks, make initial commits,
initialize Beads and allow direnv. Nothing is published during setup.

Run this from the directory where you want to create `my-project`. The default
setup needs no GitHub sign-in, organization membership, Azure keys or model
service. The first run downloads dependencies.

```sh
uvx copier copy --trust --defaults --vcs-ref v0.3.0 https://github.com/NUCATS-D3/agent-project-template.git my-project
cd my-project
uv sync --locked
uv run pytest -q
bd ready
```

Omit `--defaults` to answer questions interactively. Leave the Azure key
set at `none` and token names blank unless you have the matching team direnv
helpers. Package author details are optional and saved in Git. Use a GitHub
noreply email or leave it blank. To create an external repository later,
follow the generated README. Its example creates a private repository.

For a clinical project, answer **yes** to the clinical guidance question.
It defaults to **no**. You can also pass `-d clinical_project=true` before the
repository name. Keep evaluation skills enabled to include both
`agent-evaluation` and `mlflow-tracking`.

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
| `opencode.json` | only for Azure projects, the OpenCode model for the chosen key set (for example `azure-claude-aida/claude-opus-5-5`) |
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

The Northwestern staff email exception is commented out in new projects.
Only enable a domain exception after confirming it applies to all addresses
in that domain and its subdomains. Review existing exceptions on upgrade.

For synthetic test data, add `path <glob>` to `.sensitive-allow`, or put
`sensitive-scan: allow` on the line. Patterns cannot find names or free-text
clinical details, so the check is a guardrail, not de-identification: keep real
patient data out of repositories.

## Upgrade an existing project

Start with a clean working tree. Projects created from v0.1.0 or v0.2.0
can upgrade to v0.3.0 for the bundled skills and license notices.
Review saved author details and Azure settings. Copier reuses prior answers.

```sh
cd my-project
git status --short
uvx copier update --trust --vcs-ref v0.3.0 -d clinical_project=true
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

## Reuse and credits

The [MIT license](LICENSE) covers original template code, scaffold files,
documentation and project skills. Keep the MIT notice with copies or substantial
portions of the template. Generated repositories carry the notices in
`LICENSES/`. Project owners choose terms for their own additions.

The [generated project credits](template/README.md.jinja#reuse-and-credits)
identify the Beads and marimo components. Beads setup files use
[MIT](template/LICENSES/Beads.txt). The six optional marimo skills and their
supporting files use [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0).
Copyright 2026 Marimo Team. The full Apache license is bundled in
`template/LICENSES/` and copied when marimo is enabled.
