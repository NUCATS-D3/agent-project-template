---
name: clinical-data-handling
description: Use before planning clinical data work, reviewing data flows, or sharing clinical results.
---

# Clinical data handling

Read docs/readiness.md and the four linked decisions. Work with synthetic
fixtures, schemas and approved summaries. Keep records and row-level outputs
outside the coding workspace. Never request patient examples in chat.

1. Identify the purpose, owner and data classification. Ask the owner about
   unresolved decisions without including records or private locations.
2. Develop and test on synthetic inputs. Describe which approved operator
   should run the code, in which environment, and what outputs they may release.
3. Compare proposed logging with docs/experiment-tracking.md. Keep raw inputs,
   prompts containing records, responses and traces out of project tools.
4. Hand off to the human reviewer for clinical interpretation and release.
   On unexpected exposure stop processing and follow docs/data-handling.md.
   Leave approvals to humans.
