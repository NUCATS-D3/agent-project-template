"""Real Copier tasks and teammate setup against a disposable local Git remote."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


def test_owner_and_teammate(template_source, tmp_path, monkeypatch):
    for tool in ("bd", "direnv", "uv"):
        if not shutil.which(tool):
            if os.environ.get("GITHUB_ACTIONS") == "true":
                pytest.fail(f"required lifecycle tool missing in CI: {tool}")
            pytest.skip(f"install {tool} to exercise the full local workflow")
    home = tmp_path / "home"
    home.mkdir()
    for key in list(os.environ):
        if key.startswith(("BEADS_", "BD_", "DIRENV_", "GIT_", "XDG_")) or key in (
            "VIRTUAL_ENV",
            "PROJECT_RUN_PAID",
            "UV_PROJECT_ENVIRONMENT",
        ):
            monkeypatch.delenv(key)
    monkeypatch.setenv(
        "UV_CACHE_DIR", os.getenv("UV_CACHE_DIR", str(Path.home() / ".cache/uv"))
    )
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Demo")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "demo@example.invalid")

    def run(cwd, *args):
        result = subprocess.run(
            args, check=False, cwd=cwd, capture_output=True, text=True, timeout=180
        )
        assert result.returncode == 0, (args, result.stdout, result.stderr)
        return result.stdout

    owner = tmp_path / "demo-project"
    remote = tmp_path / "origin.git"
    clone = tmp_path / "teammate"
    run(
        tmp_path,
        sys.executable,
        "-m",
        "copier",
        "copy",
        "--trust",
        "--defaults",
        "-d",
        "clinical_project=true",
        "-d",
        "azure_key_set=none",
        str(template_source),
        str(owner),
    )
    assert (owner / "uv.lock").is_file()
    assert (owner / ".beads").is_dir()
    assert run(owner, "git", "status", "--porcelain") == ""
    assert not run(owner, "git", "ls-files", ".beads/hooks/*.backup")
    run(owner, "direnv", "exec", ".", "true")
    run(owner, "git", "init", "--bare", str(remote))
    run(owner, "git", "remote", "add", "origin", str(remote))
    run(owner, "git", "push", "-u", "origin", "HEAD")
    run(owner, "bd", "create", "Synthetic workflow", "-t", "task", "--description=Demo")
    run(owner, "bd", "dolt", "push", "--yes")
    run(owner, "git", "push")
    run(tmp_path, "git", "clone", str(remote), str(clone))
    shutil.copy2(clone / ".envrc.example", clone / ".envrc")
    run(clone, "direnv", "allow", ".")
    run(clone, "sh", "scripts/install-hooks.sh")
    run(clone, "bd", "bootstrap")
    assert "Synthetic workflow" in run(clone, "bd", "ready")
    for project in (owner, clone):
        assert (project / ".agents/skills/beads/SKILL.md").is_file()
        hook = (
            project
            / run(project, "git", "rev-parse", "--git-path", "hooks/pre-commit").strip()
        )
        assert os.access(hook, os.X_OK)
        assert hook.read_text().count('scripts/check_sensitive.py" || exit 1') == 1
        run(project, "python3", "scripts/check_sensitive.py", "--all")
        run(project, "uv", "sync", "--locked")
        assert "2 passed" in run(project, "uv", "run", "pytest", "-q")
        assert "1 skipped" in run(project, "uv", "run", "pytest", "-m", "llm", "-q")
