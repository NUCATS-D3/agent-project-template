---
name: systematic-debugging
description: Use when the developer plans a fix, investigates a failing test or diagnoses unexpected behavior.
---

# Plan and debug a change

Start with an observable acceptance criterion. For a multi-step change,
record the order, dependencies and verification for each step in Beads.
Ask the tester for a failing offline example before changing behavior.

| Evidence | Next step |
|---|---|
| Failure is intermittent | Record the seed, input order and relevant versions. Repeat the same synthetic case. |
| Failure is reproducible | Trace the first incorrect value from the public input through its transformations. |
| Several causes fit | Predict how one observation would distinguish them and check it before editing. |
| A fix fails | Revisit the prediction and discard unsupported assumptions before another change. |

For example, when equivalent answers score differently, compare the synthetic
raw answers and normalized values. If normalization drops a valid character,
fix that transformation and test a neighboring case that should stay distinct.

Keep real records, secrets and model calls out of the reproduction. Preserve
gold labels and thresholds. Run `uv run pytest -q` after the change and
report the cause, evidence and residual uncertainty to the reviewer.
