"""Pattern for tests that call a real model. Opt in with: uv run pytest -m llm

They need network access and keys (from .envrc), cost money, and can vary
between runs, so the default `uv run pytest` skips them.
"""

import os

import pytest

pytestmark = [
    pytest.mark.llm,
    pytest.mark.skipif(
        not os.environ.get("AZURE_OPENAI_API_KEY"), reason="AZURE_OPENAI_API_KEY is not set"
    ),
]


def test_model_endpoint_is_configured():
    # Replace with a real quality gate: run your extractor on a labelled dev set,
    # log the run to MLflow, and assert a minimum score.
    assert os.environ.get("AZURE_OPENAI_BASE_URL", "").startswith("https://")
