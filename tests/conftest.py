"""Exercise the current template, including changes made since the last tag."""

import shutil
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def template_source(tmp_path_factory):
    root = Path(__file__).resolve().parents[1]
    source = tmp_path_factory.mktemp("source")
    shutil.copy2(root / "copier.yml", source)
    shutil.copytree(
        root / "template",
        source / "template",
        symlinks=True,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    return source
