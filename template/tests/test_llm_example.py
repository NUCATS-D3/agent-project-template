"""Synthetic dev examples. See CONTRIBUTING.md for the developer-only live run."""

import os
import subprocess

import pytest

CASES = (
    ("The box is red.", "red"),
    ("The box was red. It is now blue.", "blue"),
    ("The blue cup is beside the green box.", "green"),
)
PROMPT = "Return just the current color of the box in lowercase."
MIN_CORRECT = len(CASES)


def evaluate(complete):
    return sum(complete(PROMPT, text).strip() == expected for text, expected in CASES)


def test_synthetic_scoring():
    answers = iter(["red\n", "red", "green"])
    assert evaluate(lambda prompt, text: next(answers)) == 2


@pytest.fixture
def paid_model():
    if os.getenv("PROJECT_RUN_PAID") != "1":
        pytest.skip("developer must opt in to paid calls")
    endpoint = os.getenv("AZURE_OPENAI_BASE_URL") or os.getenv("AZURE_OPENAI_ENDPOINT")
    model = os.getenv("AZURE_OPENAI_MODEL")
    key = os.getenv("AZURE_OPENAI_API_KEY")
    if not (endpoint and model and key and os.getenv("MLFLOW_TRACKING_URI")):
        pytest.fail("Configure Azure v1 endpoint, deployment, key and MLflow URI")
    from openai import OpenAI

    return OpenAI(base_url=endpoint, api_key=key, timeout=60, max_retries=1), model


@pytest.mark.llm
def test_synthetic_dev_gate(paid_model, capsys):
    import mlflow

    client, model = paid_model

    def complete(prompt, text):
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
        )
        return response.choices[0].message.content or ""

    mlflow.set_experiment(os.getenv("MLFLOW_EXPERIMENT_NAME", "synthetic-dev"))
    with mlflow.start_run(run_name="box-color-dev") as run:
        with capsys.disabled():
            print(f"MLflow run {run.info.run_id}")
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip()
        mlflow.set_tags({"git.commit": revision, "dataset.synthetic": "true"})
        if issue := os.getenv("BEADS_ISSUE_ID"):
            mlflow.set_tag("beads.issue", issue)
        mlflow.log_params(
            {
                "dataset": "box-color-v1",
                "split": "dev",
                "model": model,
                "prompt_version": "v1",
                "required": MIN_CORRECT,
            }
        )
        correct = evaluate(complete)
        mlflow.log_metric("correct", correct)
        assert correct >= MIN_CORRECT
