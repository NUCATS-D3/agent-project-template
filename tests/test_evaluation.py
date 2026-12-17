"""Exercise the generated developer gate offline, including failure reporting."""

import runpy
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.mark.parametrize("last_answer", ["green", "blue"])
def test_gate_with_fake_services(last_answer, monkeypatch, capsys):
    module = Path(__file__).parents[1] / "template/tests/test_llm_example.py"
    gate = runpy.run_path(str(module))["test_synthetic_dev_gate"]
    answers = iter(["red", "blue", last_answer])
    logged = {}

    def create(*, model, messages):
        assert model == "fake"
        assert messages[1]["role"] == "user"
        choice = SimpleNamespace(message=SimpleNamespace(content=next(answers)))
        return SimpleNamespace(choices=[choice])

    run = SimpleNamespace(info=SimpleNamespace(run_id="offline-run"))
    tracker = SimpleNamespace(
        set_experiment=lambda name: None,
        start_run=lambda run_name: nullcontext(run),
        set_tags=logged.update,
        set_tag=logged.__setitem__,
        log_params=logged.update,
        log_metric=logged.__setitem__,
    )
    monkeypatch.setitem(sys.modules, "mlflow", tracker)
    monkeypatch.setattr("subprocess.check_output", lambda *args, **kwargs: "revision")
    monkeypatch.setenv("BEADS_ISSUE_ID", "synthetic-issue")
    client = SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create))
    )
    if last_answer == "green":
        gate((client, "fake"), capsys)
        assert logged["correct"] == 3
    else:
        with pytest.raises(AssertionError):
            gate((client, "fake"), capsys)
        assert logged["correct"] == 2
    assert logged["split"] == "dev"
    assert logged["beads.issue"] == "synthetic-issue"
    assert logged["git.commit"] == "revision"
    assert logged["dataset.synthetic"] == "true"
