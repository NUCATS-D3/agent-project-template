---
name: clean-code
description: Find and remove dead code, and review a codebase for real defects, without changing behavior. Use when the user asks to clean up code, remove dead or unused code, find unused exports/files/dependencies, tidy a project, or "review the project/codebase" as a whole (not a single diff). Covers detection tools per language, triage of false positives, verification, and filing review findings in the project's issue tracker (Beads when present).
---

# Clean code

Two jobs, often asked together: **remove dead code** (behavior-preserving) and **review the project** (find real defects and file them). Neither job is a license to restyle or refactor beyond what was asked.

## Ground rules

- Preserve behavior. Dead-code removal must not change what the program does; if a change could, it is a bug fix, not cleanup: file it instead.
- Verify every candidate before deleting it. Tool output is a list of suspects, not a verdict.
- Leave unrelated and other people's work alone. Start from a clean `git status`, or note what was already dirty.
- Keep anything deliberately reserved for tracked future work, and say which issue it belongs to.
- Commit, push and sync only as the active instructions allow (e.g. the user says so, or `land-the-plane`).

## A. Dead code

### 1. Baseline

Run the project's typecheck, tests and build first, so later failures are attributable to the cleanup.

### 2. Detect

Use the compiler first, then a whole-program tool with the project's *real* entry points. Put tool configs in a temp directory unless the user wants them committed.

| Language | Locals / imports | Unused exports, files, dependencies |
|---|---|---|
| TypeScript / JS | `tsc --noEmit --noUnusedLocals` (add `--noUnusedParameters` only if wanted); run it for every tsconfig | `npx -y knip@5 --config <tmp>/knip.json --no-progress` |
| Python | `ruff check --select F401,F811,F841` | `vulture . --min-confidence 80` |
| Go | `go vet`, `staticcheck -checks U1000` | `golang.org/x/tools/cmd/deadcode` |
| Rust | compiler warnings (`cargo build`, `cargo clippy`) | `cargo machete` / `cargo udeps` for dependencies |

knip needs every entry point listed, or it reports half the code as unused. Look for: bundler entries (`esbuild`/`vite`/`webpack` configs), workers and child-process scripts, webview/browser bundles, CLIs, plugin manifests, test files and test configs, `package.json` `main`/`bin`/`exports`. Example:

```json
{
  "entry": ["src/extension.ts", "src/worker.ts", "src/webview/*/main.ts", "cli/main.ts", "test/**/*.ts", "esbuild.mjs", "vitest.config.mts"],
  "project": ["src/**/*.ts", "cli/**/*.ts", "test/**/*.ts"],
  "ignoreDependencies": ["@types/vscode"]
}
```

Also look past the code for dead **configuration**: manifest entries (plugin panes, commands, actions, settings, scripts in `package.json`) that nothing invokes, assets nothing loads, CI steps for removed tools.

### 3. Triage each suspect

For every candidate, search the whole repository by word, including non-code files (manifests, JSON, YAML, shell scripts, HTML, docs):

```sh
grep -rnw NAME . --exclude-dir={node_modules,dist,.git}
grep -cw NAME path/to/defining/file   # >1 means it is used in its own file
```

Classify:

- **Dead**: no reference anywhere, including its own file. Remove it.
- **Exported but only used in its own file**: not dead. Leave it (dropping `export` is optional tidying; don't do it unasked in bulk).
- **False positive**: reached in ways tools can't see. Common cases:
  - module aliases (e.g. a bundler alias replacing `vscode` with a stand-in): everything the alias target exports looks unused;
  - names referenced by string: command ids, `package.json` `contributes`, plugin manifests, routes, reflection, templates, dependency injection;
  - ambient declarations such as `*.d.ts` for CSS or asset imports;
  - code used only by tests (keep it if the tests are meaningful);
  - public API of a library meant for other packages.
- **Write-only state** (a field assigned but never read) is dead too; remove the field and its assignments.

### 4. Remove and verify

- Remove the smallest unit (one function, field, import, manifest entry), then its now-unused imports.
- Re-run the typecheck (including the unused-locals check), tests and build; re-run the detector to confirm the count dropped and nothing new appeared.
- If something registers at runtime (plugins, extensions), reload or re-link it and confirm it still loads.

### 5. Report

List what was removed and why it was dead, what was kept on purpose (and for which issue), and the false-positive categories, so the next pass is faster. Keep it short.

## B. Project review

### 1. Split by area

Read the README and layout, then split the code into 4–6 areas along its architecture (e.g. connections/drivers, data import/export, query/language, UI, plugin/CI). Each area should be reviewable in one sitting.

### 2. Review in parallel

Start one read-only sub-agent per area with a fresh context. Prompt template:

> You are reviewing code in the repository at `<path>` (`<one-line description>`). READ-ONLY review: do not edit files, do not commit, do not run destructive commands; you may run the typecheck or targeted tests. Your area: `<paths and what they do>`. Look for real problems: `<security, data loss, correctness, concurrency, resource leaks, error handling, specific risks for this area>`. Prefer concrete, verified findings over style nits. For each finding give: severity (high/medium/low), file:line, what goes wrong and when (a concrete scenario), and a suggested fix. Verify each claim by reading the code paths involved; mark anything uncertain as "unverified". Finish with a short list of things that look solid. Keep the report under ~900 words.

Tailor "look for" per area: transactions and shared sessions for database code, injection and escaping wherever strings become SQL/shell/HTML, auth and origin checks for local servers, cleanup on cancel/failure for long operations.

### 3. Verify before reporting

Check every high-severity finding yourself by reading the cited code. Keep "unverified" labels on the rest. Drop findings that don't hold up.

### 4. Report

One combined report ordered by severity (high → medium → low summarized by area), each item with file:line and a one-line scenario, then what looks solid and a suggested order of work. Ask before fixing.

### 5. File in the tracker

When the project uses Beads (`.beads/`), file findings before fixing them:

- First check for existing issues (`bd list --status=open`, `bd search <keywords>`) so nothing is duplicated; reference them instead.
- Create one epic for the review, then children: one issue per concrete high/medium bug (P0 for data loss or exploitable security, P1 for other bugs), and grouped P2 issues for the small findings per area.
- Each description carries file:line, the concrete scenario, and the suggested fix, so the issue can be picked up cold.
- Sync per the project's Beads workflow (`bd dolt push`) when landing.

Other trackers: same structure (one parent, children by severity) with the tracker's own commands.

## While changing code

- Match the surrounding style, naming and comment density.
- Delete rather than comment out; git keeps history.
- No speculative abstractions, flags or "for later" hooks unless a tracked issue needs them.
- Comments explain why, not what.
