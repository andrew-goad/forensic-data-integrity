# Change log

## Current teaching edition

- The opening flight figure shows the same 232 on-time arrivals against 455 measured arrivals and 930 scheduled departures. The raw CSV and the flight-specific replay now explain their different scores at the point of use.
- The Python operator preserves an exact decimal threshold in its record-count comparison and ignores unused category labels when measuring text width. Two focused tests cover the cases reported in the audit.
- The updated teaching kit carries the project MIT license and keeps the source attribution with its examples. The original v1.0.0 release and its checksum identify the historical operator.

## v1.0.0 · Forensic scorecard release candidate

The reference implementation for this change is commit `6654869c244e74eaaad9794e3130c6151b9882a2`. Andrew’s original DataFrame audit supplied the four weighted profile checks, the improvement estimate, an Excel ledger and a PowerPoint scorecard. This edition adds a local-file workflow and makes each result easier to verify.

| Area | Change and reason |
| --- | --- |
| Missing-value counting | Classify native/empty missing cells before matching trimmed text placeholders. A cell can contribute to missingness once. Include `none` as the original documentation described. Operators can supply a source-specific vocabulary. |
| pandas text and empty fields | Look at observed text values when applying the format and placeholder checks. The predecessor relied on the `object` dtype. The same original demo scored 71.67 under pandas 2.2.3 and 84.17 under pandas 3.0.1. An all-missing field now has an explicit outcome. |
| Statistical evidence | Keep the original four deductions and declare the denominator for each. Calculate concentration and text-length frequencies among observed values. Findings report counts and example record numbers, giving the analyst a way to challenge the result. |
| Meaning of a score | Describe the frequent-value check as concentration. The projected score assumes density and length findings can be resolved. This edition separates that estimate from observed evidence and from business-rule compliance. |
| New contract checks | Operators can specify required fields, business keys and full-match patterns. The separate contract result can surface a duplicate key or missing required value even when the average profile score is high. |
| New operator workflow | The Python CLI reads a CSV without changing its identifiers, accepts explicit limits and writes a JSON result, Excel ledger and PowerPoint summary into a new directory. This removes the need to edit or uncomment a demonstration to generate reports. |
| New public-facing experience | The offline-capable browser workbench places **Run your own forensic scorecard** at the top and calculates the four default checks on a local CSV. The original demo, CDS offer analysis and Central Park weather workbench remain available. A portfolio selector opens recorded results from four projects, and a separate public exhibit follows a storm-day travel decision. |
| Field discovery | The local workbench now lets readers explore every field, including fields with no alerts. It shows up to five exact observed values, their frequencies and the observed denominator. The display reuses the scoring pass and its source-specific placeholder vocabulary. Downloaded scorecards still contain field evidence and counts without these example values. |
| Portfolio and public evidence | Added scorecard-ready MSBF, Metro 2, NFL, MLB and mortgage extracts alongside the existing CDS sample. Added 930 BTS storm-day flights as a standalone public case. Each includes a source-backed calculation and the scorecard generated from its input and contract. The evidence identifies which conclusions need source conventions or subsequent outcome data. |
| Reproduction and release | Business requirements, the run guide, the case source notes and the validation record accompany the operator kit. The SHA-256 manifest identifies the release ZIP. The ZIP carries a separate file inventory. |

The original dashboard image is retained as a historical portfolio artifact. The [portfolio coverage](docs/PORTFOLIO_COVERAGE.md), [storm-day flight study](examples/public_story/README.md), [original teaching cases](docs/CASE_STUDIES.md) and [validation record](docs/VALIDATION.md) identify the inputs, results and execution scope for this edition. [Original repository and source history](docs/PROJECT_HISTORY.md)

## RC3 · Switching files in the workbench

An independent review of RC2 found that reopening **Paste CSV** could reveal an earlier file's pasted rows beside a different file's scorecard. The new file's calculations and saved JSON were correct, but someone sharing the screen could show the wrong source. Choosing another CSV or running a worked example now discards the previous draft. A failed paste stays available for correction. **Clear input and result** also works after an input error. [Operator guidance](docs/RUN_PROCEDURES.md#1-run-it-in-a-browser) · [Source-switch checks](docs/VALIDATION.md#switching-datasets-in-the-workbench--br-12)

The opening of the website now links directly to the storm-day flight question. A reader can see how filling valid blanks with zero raised the score and counted canceled flights as on time.

## Original public demonstration

In March 2026 the project introduced a Python class and a 100-row, six-field demonstration. Subsequent commits developed the README and executive dashboard. The original six columns remain available for comparison in `examples/original/input.csv`. For method-level changes, compare this candidate with the [pinned original source](https://github.com/andrew-goad/forensic-data-integrity/blob/6654869c244e74eaaad9794e3130c6151b9882a2/src/forensic_diagnostic_engine.py).
