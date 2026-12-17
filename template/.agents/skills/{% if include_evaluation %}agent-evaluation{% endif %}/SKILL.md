---
name: agent-evaluation
description: Use when defining evaluation criteria or comparing a model change.
---

# Evaluate a change

Record intended behavior and the acceptance threshold in Beads before work.
Start with synthetic dev cases and a deterministic baseline. Run the offline
suite, examine failures and add regression cases. Preserve reference labels.
Use the developer-only model check in CONTRIBUTING.md only with explicit
authorization. Compare like splits and cite MLflow run IDs. Reserve fresh
held-out data for one agreed final assessment after freezing the configuration.
The starter smoke test alone cannot establish clinical validity.
