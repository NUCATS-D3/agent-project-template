# Experiment tracking

The owner documents the approved server and artifact store, access group,
retention period, deletion owner and output reviewer. The starter uses synthetic
examples. Keep clinical runs separate from local tutorial stores.

Agree on an allowlist of aggregate metrics, minimum reporting counts and any
suppression rules with the data steward. Use shareable dataset versions,
revision and run IDs. Check parameters, tags, error logs and filenames too.
Do not enable automatic tracing or log row-level predictions, raw prompts,
responses, example records or fitted artifacts without explicit review of that
specific data flow. Inspect a synthetic run before a clinical job and review
outputs in the approved environment before release.
