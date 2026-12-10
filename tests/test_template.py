"""Render the template with different answers and check the generated projects.

Setup tasks (git init, uv lock, bd init, direnv allow) are skipped here; the
generated project's own tests run with `uv run pytest`.
"""

import json
import re
import subprocess
from pathlib import Path

import pytest
from copier import run_copy

TEMPLATE = Path(__file__).resolve().parents[1]


def render(tmp_path: Path, **answers) -> Path:
    data = {"project_name": "demo-project", **answers}
    dst = tmp_path / data["project_name"]
    run_copy(str(TEMPLATE), dst, data=data, defaults=True, unsafe=True, skip_tasks=True, quiet=True)
    return dst


def test_iil_project_layout(tmp_path):
    p = render(tmp_path, azure_key_set="IIL", tokens="HF_TOKEN KAGGLE_API_TOKEN")
    envrc = (p / ".envrc").read_text()
    assert "use azure IIL" in envrc
    assert "use secrets tokens HF_TOKEN KAGGLE_API_TOKEN" in envrc
    assert (p / ".envrc.example").read_text() == envrc
    assert json.loads((p / "opencode.json").read_text())["model"] == "azure-claude/claude-opus-5-5"
    assert (p / "src/demo_project/__init__.py").exists()
    assert (p / ".claude/skills/land-the-plane").is_symlink()
    assert (p / ".claude/skills/land-the-plane/SKILL.md").exists()
    assert "## Verify" in (p / "AGENTS.md").read_text()
    assert (p / "notebooks/explore.py").exists()


def test_aida_project_uses_aida_model(tmp_path):
    p = render(tmp_path, azure_key_set="AIDA")
    assert "use azure AIDA" in (p / ".envrc").read_text()
    assert json.loads((p / "opencode.json").read_text())["model"] == "azure-claude-aida/claude-opus-5-5"


def test_no_azure_and_no_notebook(tmp_path):
    p = render(tmp_path, azure_key_set="none", include_marimo=False)
    envrc = (p / ".envrc").read_text()
    assert "use azure" not in envrc
    assert "use secrets" not in envrc
    assert not (p / "opencode.json").exists()
    assert not (p / "notebooks").exists()
    assert "holds no keys" in (p / "README.md").read_text()


def test_generated_files_assign_no_secrets(tmp_path):
    # .envrc names key sets and token names; it must never assign a key or token.
    p = render(tmp_path, azure_key_set="AIDA", tokens="HF_TOKEN UTS_API_KEY")
    assignment = re.compile(r"^\s*(export\s+)?\w*(KEY|TOKEN|SECRET|PASSWORD)\w*\s*=", re.M)
    offenders = [
        str(f.relative_to(p))
        for f in p.rglob("*")
        if f.is_file()
        and f.name != "check_sensitive.py"  # holds the detection patterns themselves
        and assignment.search(f.read_text(errors="ignore"))
    ]
    assert offenders == []


@pytest.mark.parametrize("bad", ["Demo", "demo project", "1demo", "demo_project"])
def test_rejects_bad_project_names(tmp_path, bad):
    with pytest.raises(ValueError, match="Validation error"):
        render(tmp_path, project_name=bad)


def test_rejects_bad_token_names(tmp_path):
    with pytest.raises(ValueError, match="Validation error"):
        render(tmp_path, tokens="HF_TOKEN; rm -rf ~")


def test_generated_project_passes_its_own_tests(tmp_path):
    p = render(tmp_path, azure_key_set="IIL")
    run = lambda *cmd: subprocess.run(cmd, cwd=p, capture_output=True, text=True)
    lock = run("uv", "lock", "-q")
    assert lock.returncode == 0, lock.stderr
    sync = run("uv", "sync", "--locked", "-q")
    assert sync.returncode == 0, sync.stderr
    tests = run("uv", "run", "pytest", "-q")
    assert tests.returncode == 0, tests.stdout + tests.stderr
    assert "1 passed" in tests.stdout
