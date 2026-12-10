#!/usr/bin/env python3
"""Block commits that contain likely PHI, secrets, or raw data files.

Run by the pre-commit hook (see scripts/install-hooks.sh) on staged content, and
by CI with --all on every tracked file. Findings name the file, line, and rule,
never the matched text, so PHI and keys do not end up in terminal or agent logs.

This is a guardrail, not de-identification: patterns cannot recognise names or
free-text clinical details. Keep real patient data out of the repository.

Exceptions go in .sensitive-allow (one per line):
    path tests/fixtures/synthetic/*     skip files matching a glob
    email-domain northwestern.edu       emails at this domain are not patient data
A line containing "sensitive-scan: allow" is skipped (for synthetic examples).
"""

from __future__ import annotations

import fnmatch
import os
import re
import shutil
import subprocess
import sys

MAX_BYTES = 5 * 1024 * 1024
ALLOW_MARKER = "sensitive-scan: allow"
ALWAYS_SKIP = ("uv.lock", "package-lock.json", "*.lock", "scripts/check_sensitive.py")
SAFE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "users.noreply.github.com")

DATA_EXTENSIONS = {
    # tabular and binary data
    ".csv", ".tsv", ".parquet", ".feather", ".arrow", ".xlsx", ".xls", ".sav", ".dta",
    ".sas7bdat", ".rds", ".rdata", ".h5", ".hdf5", ".pkl", ".pickle", ".npy", ".npz",
    # databases
    ".db", ".sqlite", ".sqlite3", ".duckdb",
    # clinical formats
    ".dcm", ".hl7",
    # credentials
    ".pem", ".key", ".p12", ".pfx",
}
SECRET_FILENAMES = {".env", ".envrc", "id_rsa", "id_ed25519", "id_ecdsa"}

PHI_RULES = {
    "us-ssn": re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b"),
    "mrn": re.compile(
        r"\b(?:MRN|medical\s+record\s+(?:number|no\.?|#))\s*[:#=]?\s*[A-Z0-9-]*\d{5,}", re.I
    ),
    "date-of-birth": re.compile(
        r"\b(?:DOB|date\s+of\s+birth|birth\s*date)\s*[:=]?\s*"
        r"(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})",
        re.I,
    ),
    "us-phone": re.compile(r"(?<![\d.])(?:\+1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\d.])"),
}
# The top-level domain must be letters, so "setup-uv@v10.4.2" is not an email.
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})\b")
SECRET_RULES = {
    "private-key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "github-token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,})\b"),
    "openai-or-anthropic-key": re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}"),
    "huggingface-token": re.compile(r"\bhf_[A-Za-z0-9]{30,}\b"),
    "secret-assignment": re.compile(
        r"\b\w*(?:api[_-]?key|secret|token|password|passwd)\w*[\"']?\s*[:=]\s*[\"']?"
        r"[A-Za-z0-9/+_=-]{16,}",
        re.I,
    ),
}


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def load_allow(root: str) -> tuple[list[str], set[str]]:
    paths, domains = [], set(SAFE_EMAIL_DOMAINS)
    path = os.path.join(root, ".sensitive-allow")
    if os.path.exists(path):
        for raw in open(path, encoding="utf-8"):
            line = raw.split("#", 1)[0].strip()
            if line.startswith("path "):
                paths.append(line[5:].strip())
            elif line.startswith("email-domain "):
                domains.add(line[13:].strip().lower())
    return paths, domains


def email_allowed(domain: str, allowed: set[str]) -> bool:
    domain = domain.lower()
    return (
        domain.endswith(".invalid")
        or domain.endswith(".example")
        or any(domain == d or domain.endswith("." + d) for d in allowed)
    )


def scan_text(text: str, domains: set[str]) -> list[tuple[int, str]]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARKER in line:
            continue
        for name, rule in {**PHI_RULES, **SECRET_RULES}.items():
            if rule.search(line):
                findings.append((lineno, name))
        for match in EMAIL.finditer(line):
            if not email_allowed(match.group(1), domains):
                findings.append((lineno, "email-address"))
                break
    return findings


def scan(files: list[tuple[str, bytes]], allow_paths: list[str], domains: set[str]) -> list[str]:
    problems = []
    for path, data in files:
        if any(fnmatch.fnmatch(path, g) for g in (*ALWAYS_SKIP, *allow_paths)):
            continue
        name = os.path.basename(path)
        ext = os.path.splitext(name)[1].lower()
        if name in SECRET_FILENAMES or (name.startswith(".env.") and not name.endswith(".example")):
            problems.append(f"{path}: secrets-file (commit an .example copy without values instead)")
            continue
        if ext in DATA_EXTENSIONS:
            problems.append(f"{path}: data-file ({ext} files may hold patient data or credentials)")
            continue
        if len(data) > MAX_BYTES:
            problems.append(f"{path}: large-file (over {MAX_BYTES // 1024 // 1024} MB; data does not belong in git)")
            continue
        if b"\0" in data[:8000]:
            continue  # binary, and not a known data type
        for lineno, rule in scan_text(data.decode("utf-8", errors="replace"), domains):
            problems.append(f"{path}:{lineno}: {rule}")
    return problems


def staged_files() -> list[tuple[str, bytes]]:
    names = git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR").split(b"\0")
    return [(n.decode(), git("show", f":{n.decode()}")) for n in names if n]


def tracked_files() -> list[tuple[str, bytes]]:
    names = git("ls-files", "-z").split(b"\0")
    files = []
    for n in names:
        if n and os.path.isfile(n):
            with open(n, "rb") as f:
                files.append((n.decode(), f.read()))
    return files


def run_gitleaks(all_files: bool) -> bool:
    """Run gitleaks too when it is installed. Returns True when it found nothing."""
    if not shutil.which("gitleaks"):
        return True
    cmd = ["gitleaks", "git", "--redact", "--verbose", "--no-banner", "--log-level", "error"]
    cmd += [] if all_files else ["--pre-commit", "--staged"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("gitleaks found possible secrets (values redacted):", file=sys.stderr)
        print(result.stdout.strip() or result.stderr.strip(), file=sys.stderr)
    return result.returncode == 0


def main(argv: list[str]) -> int:
    all_files = "--all" in argv
    root = git("rev-parse", "--show-toplevel").decode().strip()
    os.chdir(root)
    allow_paths, domains = load_allow(root)
    files = tracked_files() if all_files else staged_files()
    problems = scan(files, allow_paths, domains)
    gitleaks_ok = run_gitleaks(all_files)
    if problems:
        print("Possible PHI, secrets, or data files (matched text not shown):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
    if problems or not gitleaks_ok:
        print(
            "\nCommit blocked. Remove the data, or if it is synthetic, add the path to\n"
            ".sensitive-allow or mark the line 'sensitive-scan: allow'. Do not bypass\n"
            "this check for real patient data.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
