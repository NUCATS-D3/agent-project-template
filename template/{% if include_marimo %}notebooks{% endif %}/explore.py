# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo",
#     "mlflow>=3,<4",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import os
    import subprocess

    import marimo as mo
    import mlflow

    return mlflow, mo, os, subprocess


@app.cell
def _(mo):
    mo.md("""
    # Explore

    A starting point for analysis. Change the setting, then press the button to
    log a run to MLflow. The tracking server and experiment come from `.envrc`.
    """)
    return


@app.cell
def _(mo):
    threshold = mo.ui.slider(0.0, 1.0, 0.05, value=0.5, label="threshold")
    log_button = mo.ui.run_button(label="Log run to MLflow")
    mo.hstack([threshold, log_button])
    return log_button, threshold


@app.cell
def _(threshold):
    # Replace with real work; keep the result a plain value so it can be logged.
    score = round(1 - abs(threshold.value - 0.5), 3)
    score
    return (score,)


@app.cell
def _(log_button, mlflow, mo, os, score, subprocess, threshold):
    # Runs only when the button is pressed, so editing the notebook never logs runs.
    mo.stop(not log_button.value, mo.md("Press **Log run to MLflow** to record this result."))
    mlflow.set_experiment(os.environ.get("MLFLOW_EXPERIMENT_NAME", "explore"))
    with mlflow.start_run(run_name="explore") as run:
        mlflow.log_param("threshold", threshold.value)
        mlflow.log_metric("score", score)
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        tags = {"git.commit": commit} if commit else {}
        if os.environ.get("BEADS_ISSUE_ID"):
            tags["beads.issue"] = os.environ["BEADS_ISSUE_ID"]
        mlflow.set_tags(tags)
    mo.md(f"Logged run `{run.info.run_id}`.")
    return


if __name__ == "__main__":
    app.run()
