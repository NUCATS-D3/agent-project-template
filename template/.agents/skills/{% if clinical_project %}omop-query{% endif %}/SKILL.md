---
name: omop-query
description: Use when drafting, reviewing, debugging, or executing SQL against an OMOP Common Data Model database, including clinical concept sets, patient cohorts, longitudinal events, and cohort summaries.
---

# OMOP query

Turn the clinical question into SQL with explicit population, concept, time,
and counting semantics. Distinguish a draft, a syntax-checked query, and a query
executed against a named database or snapshot.

## Establish the query contract

Use the request and existing project definitions to establish:

- Population, inclusion/exclusion criteria, and whether the result counts
  people, visits, events, or cohort episodes.
- Index event/date, repeated-entry policy, lookback/follow-up, boundary
  inclusivity, and any observation-time requirement.
- Clinical concept set and intended scope: exact concepts, descendants,
  exclusions, source codes, drug ingredients, or note-derived findings.
- Output columns, denominator, and treatment of missing or unmapped data.

Ask only about unresolved choices that materially change the answer. Continue
drafting with labeled assumptions where useful; leave unresolved concept IDs
as parameters rather than inventing them.

## Discover the actual database

Inspect project connection helpers and SQL before introducing another client.
Confirm SQL dialect, accessible CDM/vocabulary/results schemas, tables, columns,
and CDM/vocabulary version when available. Use catalog metadata and bounded
queries; do not assume a complete or unmodified CDM from the project name.

Qualify table names with the confirmed schema. Bind data values with the
client's parameter syntax; compose identifiers with its identifier API.
PostgreSQL SQL, DuckDB SQL, and SQL Server SQL are not interchangeable.

## Resolve clinical concepts

Use the installed vocabulary to verify candidate `concept_id`, name, domain,
vocabulary, code, `standard_concept`, and validity. Name searches identify
candidates; a text match alone does not define a phenotype. Record the chosen
IDs, descendant policy, exclusions, and vocabulary release when known.

- Standard event fields such as `condition_concept_id` ordinarily contain
  standard concepts. Keep them distinct from `*_source_concept_id` and
  `*_source_value`; a source code string is not an OMOP concept ID.
- For source-to-standard mapping, inspect directional `Maps to` rows in
  `concept_relationship`, including validity. One source concept may map to
  several targets; handle the resulting domain and counting implications.
- Expand descendants using `concept_ancestor` from ancestor to descendant.
  Include the seed explicitly if needed, deduplicate the set, and implement
  exclusions after expansion. Verify domain and vocabulary validity for the
  query's purpose; historical source-code work may require retired concepts.
- Concept ID `0` means no matching concept. Preserve unmapped/missing status;
  it is not evidence that the clinical condition is absent.
- Domain matters: conditions, procedures, measurements, observations, and
  drugs can be stored in different tables. Drug ingredient concepts can seed
  descendant products; do not silently restrict the set to ingredient rows.

## Construct the cohort and event logic

Create a base relation at the requested grain before joining clinical events.
Use `EXISTS` for patient eligibility checks and aggregate event tables before
joining independent event domains. `COUNT(DISTINCT person_id)` cannot repair
an incorrectly defined denominator, index date, or episode assignment.

Do not assume custom membership tables use OMOP cohort columns. Standard
cohort tables use `subject_id`, `cohort_definition_id`, and cohort start/end
dates; local tables may differ. Earliest entry, every episode, and priority
assignment are separate choices.

Use clinical event dates for clinical windows. Specify whether events must
start within a window or overlap it. For an inclusive index **date** compared
with timestamps, use an upper bound before the next day to retain that entire
day. Do not substitute ingestion time for clinical time.

Require continuous observation only when the definition calls for it. Check
that the whole required interval is covered; do not use `min(start)` and
`max(end)` to bridge observation gaps. With no coverage requirement, describe
absence as no recorded qualifying event in the queried data.

Keep the base population when reporting prevalence or demographics: use
left joins, avoid event filters in `WHERE` that remove nonmatches, and handle
zero denominators explicitly. Label missing ages, values, units, and source
categories. Measurement thresholds require compatible units and appropriate
numeric values. Note mentions, negation, family history, and patient diagnoses
are distinct; keyword matches alone do not establish a diagnosis.

## Validate and execute within the request

Review join cardinality, temporal boundaries, missingness, and concept scope.
Check intermediate row and distinct-key counts when practical. Investigate
unexpected multiplication instead of adding `DISTINCT` to hide it.

When execution is requested and a configured connection is available, use
read-only access with bounded connection and statement timeouts. Prefer
catalog queries, aggregate checks, and `EXPLAIN` before a costly query;
`EXPLAIN ANALYZE` actually executes it. SQL drafting alone does not call for
opening a connection. Reuse existing authorization without repeated approval.

Stream large requested extracts rather than fetching all rows into memory.
Use existing secret configuration without displaying credentials. Keep
patient-level outputs in project-approved storage; summarize results in chat
unless detailed records were requested. A local snapshot has its own schema
and refresh time and may omit whole OMOP domains.

Return the SQL or saved SQL path, concise assumptions and concept-set
provenance, validation performed, and any remaining limitation. If execution
fails, report the error and preserve the draft; do not report invented counts.
