"""Render the template with different answers and check the generated projects.

Setup tasks (git init, uv lock, bd init, direnv allow) are skipped here; the
generated project's own tests run with `uv run pytest`.
"""

import json
import re
import subprocess
import tomllib
from pathlib import Path

import pytest
from copier import run_copy


def render(template_source, tmp_path: Path, **answers) -> Path:
    data = {"project_name": "demo-project", **answers}
    dst = tmp_path / data["project_name"]
    run_copy(
        str(template_source),
        dst,
        data=data,
        defaults=True,
        unsafe=True,
        skip_tasks=True,
        quiet=True,
    )
    return dst


def test_iil_project_layout(template_source, tmp_path):
    p = render(
        template_source,
        tmp_path,
        azure_key_set="IIL",
        tokens="HF_TOKEN KAGGLE_API_TOKEN",
    )
    envrc = (p / ".envrc").read_text()
    assert "use azure IIL" in envrc
    assert "use secrets tokens HF_TOKEN KAGGLE_API_TOKEN" in envrc
    assert (p / ".envrc.example").read_text() == envrc
    assert (
        json.loads((p / "opencode.json").read_text())["model"]
        == "azure-claude/claude-opus-5-5"
    )
    assert (p / "src/demo_project/__init__.py").exists()
    assert (p / ".claude/skills/land-the-plane").is_symlink()
    assert (p / ".claude/skills/land-the-plane/SKILL.md").exists()
    assert "## Verify" in (p / "AGENTS.md").read_text()
    assert (p / "notebooks/explore.py").exists()


def test_aida_project_uses_aida_model(template_source, tmp_path):
    p = render(template_source, tmp_path, azure_key_set="AIDA")
    assert "use azure AIDA" in (p / ".envrc").read_text()
    assert (
        json.loads((p / "opencode.json").read_text())["model"]
        == "azure-claude-aida/claude-opus-5-5"
    )


def test_no_azure_and_no_notebook(template_source, tmp_path):
    p = render(template_source, tmp_path, azure_key_set="none", include_marimo=False)
    envrc = (p / ".envrc").read_text()
    assert "use azure" not in envrc
    assert "use secrets" not in envrc
    assert not (p / "opencode.json").exists()
    assert not (p / "notebooks").exists()
    assert "holds no keys" in (p / "README.md").read_text()


def test_generated_files_assign_no_secrets(template_source, tmp_path):
    # .envrc names key sets and token names; it must never assign a key or token.
    p = render(
        template_source, tmp_path, azure_key_set="AIDA", tokens="HF_TOKEN UTS_API_KEY"
    )
    assignment = re.compile(
        r"^\s*(export\s+)?\w*(KEY|TOKEN|SECRET|PASSWORD)\w*\s*=", re.MULTILINE
    )
    offenders = [
        str(f.relative_to(p))
        for f in p.rglob("*")
        if f.is_file()
        and f.name != "check_sensitive.py"  # holds the detection patterns themselves
        and assignment.search(f.read_text(errors="ignore"))
    ]
    assert offenders == []


@pytest.mark.parametrize("bad", ["Demo", "demo project", "1demo", "demo_project"])
def test_rejects_bad_project_names(template_source, tmp_path, bad):
    with pytest.raises(ValueError, match="Validation error"):
        render(template_source, tmp_path, project_name=bad)


def test_rejects_bad_token_names(template_source, tmp_path):
    with pytest.raises(ValueError, match="Validation error"):
        render(template_source, tmp_path, tokens="HF_TOKEN; rm -rf ~")


def test_generated_project_passes_its_own_tests(template_source, tmp_path):
    p = render(template_source, tmp_path, azure_key_set="IIL")

    def run(*cmd):
        return subprocess.run(cmd, check=False, cwd=p, capture_output=True, text=True)

    lock = run("uv", "lock", "-q")
    assert lock.returncode == 0, lock.stderr
    sync = run("uv", "sync", "--locked", "-q")
    assert sync.returncode == 0, sync.stderr
    tests = run("uv", "run", "pytest", "-q")
    assert tests.returncode == 0, tests.stdout + tests.stderr
    assert "2 passed" in tests.stdout


def test_clinical_workflow(template_source, tmp_path):
    p = render(template_source, tmp_path, clinical_project=True)
    for name in (
        "clinical-data-handling",
        "omop-query",
        "agent-evaluation",
        "mlflow-tracking",
    ):
        skill = p / ".agents/skills" / name / "SKILL.md"
        assert (p / ".claude/skills" / name / "SKILL.md").samefile(skill)
    checklist = (p / "docs/readiness.md").read_text()
    for doc in (
        "data-handling",
        "agent-policy",
        "experiment-tracking",
        "clinical-validation",
    ):
        assert f"({doc}.md)" in checklist
        assert (p / "docs" / f"{doc}.md").is_file()
    for name in ("AGENTS.md", "README.md", "CONTRIBUTING.md"):
        assert "docs/readiness.md" in (p / name).read_text()
    for role in ("tester", "reviewer"):
        text = (p / f".opencode/agents/{role}.md").read_text()
        assert "mode: subagent" in text
        assert "PROJECT_RUN_PAID" in text
        assert ('action: "edit"' in text) == (role == "tester")


ROLE_GUIDES = {
    "offline-testing": ".opencode/agents/tester.md",
    "code-review": ".opencode/agents/reviewer.md",
    "systematic-debugging": "AGENTS.md",
    "verification-before-completion": ".agents/skills/land-the-plane/SKILL.md",
}


@pytest.mark.parametrize("name,entry", ROLE_GUIDES.items())
def test_role_guide(template_source, tmp_path, name, entry):
    p = render(
        template_source, tmp_path, include_marimo=False, include_evaluation=False
    )
    path = f".agents/skills/{name}/SKILL.md"
    assert path in (p / entry).read_text()
    guide = p / path
    assert guide.read_text().startswith(f"---\nname: {name}\ndescription: Use when ")
    assert (p / ".claude/skills" / name / "SKILL.md").samefile(guide)
    assert f"`{name}`" in (p / "CONTRIBUTING.md").read_text()


def test_minimal_skills(template_source, tmp_path):
    p = render(
        template_source,
        tmp_path,
        include_evaluation=False,
        include_marimo=False,
        azure_key_set="none",
    )
    assert not (p / "docs").exists()
    for folder in (".agents", ".claude"):
        assert {f.name for f in (p / folder / "skills").iterdir()} == {
            *ROLE_GUIDES,
            "land-the-plane",
            "clean-code",
        }
    assert "docs/readiness.md" not in (p / "README.md").read_text()
    assert "opencode.json" not in (p / "AGENTS.md").read_text()


def test_default_skills(template_source, tmp_path):
    p = render(template_source, tmp_path)
    skills = p / ".agents/skills"
    expected = {
        *ROLE_GUIDES,
        "land-the-plane",
        "clean-code",
        "agent-evaluation",
        "mlflow-tracking",
        "marimo-notebook",
        "marimo-pair",
        "marimo-batch",
        "retro-marimo-pair",
        "jupyter-to-marimo",
        "streamlit-to-marimo",
    }
    for folder in (skills, p / ".claude/skills"):
        assert {f.name for f in folder.iterdir()} == expected
    for name in expected:
        skill = skills / name / "SKILL.md"
        assert skill.resolve().is_relative_to(p)
        assert (p / ".claude/skills" / name / "SKILL.md").samefile(skill)
    assert (skills / "marimo-notebook/references/UI.md").is_file()
    assert (skills / "marimo-pair/scripts/execute-code.sh").is_file()


@pytest.mark.parametrize("marimo", [True, False])
def test_generated_license_scope(template_source, tmp_path, marimo):
    project = render(template_source, tmp_path, include_marimo=marimo)
    notices = project / "LICENSES"
    readme = (project / "README.md").read_text()
    assert not (project / "LICENSE").exists()
    assert (notices / "agent-project-template.txt").read_bytes() == (
        Path(__file__).resolve().parents[1] / "LICENSE"
    ).read_bytes()
    assert "Beads Contributors" in (notices / "Beads.txt").read_text()
    apache = notices / "Apache-2.0.txt"
    assert apache.exists() == marimo
    assert ("LICENSES/Apache-2.0.txt" in readme) == marimo
    if marimo:
        assert "END OF TERMS AND CONDITIONS" in apache.read_text()
        assert "Copyright 2026 Marimo Team" in readme
        example = project / ".agents/skills/marimo-pair/reference/execution-context.md"
        assert "Modified by NUCATS D3" in example.read_text()


def test_public_defaults(template_source, tmp_path):
    project = render(template_source, tmp_path)
    metadata = tomllib.loads((project / "pyproject.toml").read_text())["project"]
    assert "authors" not in metadata
    assert "use azure" not in (project / ".envrc").read_text()
    assert not (project / "opencode.json").exists()
    assert (
        "gh repo create demo-project --private" in (project / "README.md").read_text()
    )


@pytest.mark.parametrize(
    "author",
    [
        {"name": 'Example "Team"'},
        {"email": "demo@example.org"},
        {"name": "Example", "email": "demo@example.org"},
    ],
)
def test_author_metadata(template_source, tmp_path, author):
    project = render(
        template_source, tmp_path, **{f"author_{k}": v for k, v in author.items()}
    )
    metadata = tomllib.loads((project / "pyproject.toml").read_text())["project"]
    assert metadata["authors"] == [author]
