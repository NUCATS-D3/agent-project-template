"""The pre-commit check in generated projects: blocks PHI, secrets, and data files.

Fake identifiers are assembled at runtime so this repository never contains a
literal one.
"""

import os
import subprocess
from pathlib import Path

import pytest
from copier import run_copy

FAKE_SSN = "-".join(["219", "09", "9999"])  # noqa: FLY002
STAFF_EMAIL = "someone@northwestern.edu"  # synthetic; sensitive-scan: allow
FAKE_KEY = "".join(  # noqa: FLY002
    ["Zx9", "Qw8", "Er7", "Ty6", "Ui5", "Op4", "As3", "Df2", "Gh1", "Jk0"]
)
GIT_ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}


@pytest.fixture
def repo(tmp_path, template_source):
    dst = tmp_path / "demo-project"
    run_copy(
        str(template_source),
        dst,
        data={"project_name": "demo-project"},
        defaults=True,
        unsafe=True,
        skip_tasks=True,
        quiet=True,
    )
    run(dst, "git", "init", "-q")
    out = run(dst, "sh", "scripts/install-hooks.sh")
    assert out.returncode == 0, out.stderr
    assert run(dst, "git", "add", "-A").returncode == 0
    first = run(dst, "git", "commit", "-q", "-m", "init")
    assert first.returncode == 0, (
        first.stderr
    )  # the generated project passes its own check
    return dst


def run(cwd, *cmd):
    return subprocess.run(
        cmd, check=False, cwd=cwd, capture_output=True, text=True, env=GIT_ENV
    )


def commit(repo, name, content):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    run(repo, "git", "add", name)
    return run(repo, "git", "commit", "-q", "-m", f"add {name}")


def test_hook_is_installed_once(repo):
    run(repo, "sh", "scripts/install-hooks.sh")
    hook = Path(run(repo, "git", "rev-parse", "--git-path", "hooks").stdout.strip())
    text = (
        ((repo / hook) if not hook.is_absolute() else hook)
        .joinpath("pre-commit")
        .read_text()
    )
    assert text.count("check_sensitive.py") == 2  # one comment line, one command line


def test_full_scan_of_generated_project_is_clean(repo):
    result = run(repo, "python3", "scripts/check_sensitive.py", "--all")
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    ("content", "rule"),
    [
        (f"patient ssn {FAKE_SSN}\n", "us-ssn"),
        ("MRN: 0012345678\n", "mrn"),  # synthetic; sensitive-scan: allow
        ("DOB: 03/14/1961\n", "date-of-birth"),  # synthetic; sensitive-scan: allow
        (
            "call (312) 555-0142 tomorrow\n",  # synthetic; sensitive-scan: allow
            "us-phone",
        ),
        (
            "contact jane.doe@gmail.com\n",  # synthetic; sensitive-scan: allow
            "email-address",
        ),
        (f'API_KEY = "{FAKE_KEY}"\n', "secret-assignment"),
        (
            "-----BEGIN RSA PRIVATE KEY-----\n",  # synthetic; sensitive-scan: allow
            "private-key",
        ),
    ],
)
def test_blocks_phi_and_secrets_without_echoing_them(repo, content, rule):
    result = commit(repo, "notes.md", content)
    assert result.returncode != 0
    assert f"notes.md:1: {rule}" in result.stderr
    secret_part = content.split()[-1].strip('"')
    assert secret_part not in result.stderr  # findings never show the matched text


@pytest.mark.parametrize(
    "name", ["data/cohort.csv", "out/results.parquet", "notes.db", ".env"]
)
def test_blocks_data_and_secret_files(repo, name):
    result = commit(repo, name, "id,value\n1,2\n")
    assert result.returncode != 0
    assert name in result.stderr


def test_allows_synthetic_data_listed_in_allow_file(repo):
    with open(repo / ".sensitive-allow", "a") as f:
        f.write("path tests/fixtures/synthetic/*\n")
    result = commit(
        repo, "tests/fixtures/synthetic/cohort.csv", f"id,ssn\n1,{FAKE_SSN}\n"
    )
    assert result.returncode == 0, result.stderr


def test_staff_domain_requires_explicit_opt_in(repo):
    result = commit(repo, "example.md", f"{STAFF_EMAIL}\n")
    assert result.returncode != 0
    assert "email" in result.stderr


def test_inline_marker_and_staff_email_are_allowed(repo):
    with (repo / ".sensitive-allow").open("a") as allow:
        allow.write("email-domain northwestern.edu\n")
    content = (
        f"example ssn {FAKE_SSN}  # sensitive-scan: allow\n"
        f"maintainer: {STAFF_EMAIL}\n"
        "placeholder: user@example.com\n"
    )
    result = commit(repo, "README-extra.md", content)
    assert result.returncode == 0, result.stderr


def test_ordinary_code_passes(repo):
    content = 'version = "1.2.3"\ndate = "2026-12-10"\nport = 5000\n'
    result = commit(repo, "src/demo_project/config.py", content)
    assert result.returncode == 0, result.stderr
