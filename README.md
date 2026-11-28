# Forensic Data Integrity

**Run your own forensic scorecard** to see which fields deserve a second look before you trust a report. Open the workbench, choose a local CSV or paste a few rows, then inspect the count and denominator behind each alert. Your data stays in your browser. [Open the workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run)

**Using the offline kit?** Extract the whole ZIP and open `site/index.html` in a browser. Choose **Run your own forensic scorecard**. For Excel and PowerPoint reports, or to check a rule such as “every account ID must be unique,” use the local Python runner. [Local setup and commands](docs/RUN_PROCEDURES.md)

## Two decisions worth investigating

| Question | What the data shows | What an analyst should do |
| --- | --- | --- |
| What was the average offer in a simulated credit portfolio? | In a sample of 1,408 baseline applications selected by decision path, 421 received simulated offers. The remaining outcomes include 416 manual reviews with blank amounts and 571 declines with zero amounts. The average among offers was $93,514.87. Averaging every populated amount gives $39,687.26. | Establish which decisions actually carry an offer before reporting an average. Profile the source before choosing a missing-value treatment. |
| On how many days did Central Park record precipitation in October 2024? | Thirty of 31 daily amounts read zero. Two of those days carry NOAA’s trace flag. The month had one day with measurable precipitation and three days with any recorded precipitation, including traces. | Read the measurement flag alongside the amount. A blank flag can be valid even when the generic completeness check flags its column. |

The credit figures describe this sample. Its selection deliberately represents different decision paths. The scorecard points to the field that needs interpretation. Each case then shows how to answer the business question from the underlying records. The original 100-row synthetic demo remains available. [Reproduce the cases and inspect their sources](docs/CASE_STUDIES.md)

## What Andrew built

Andrew R. Goad developed the original Python intake audit to give analysts a field-level explanation and executives a short scorecard. The four checks cover missing values (including disguised blanks), inconsistent text lengths, a value that dominates a field, and fields with at most one observed value. The weighted score summarizes those four checks. A lower score gives a reviewer somewhere to start. A high score can still accompany a broken business rule.

The Python runner can also evaluate a data contract. In a controlled copy of the CDS sample, adding one previously counted offer adds $12,601.65 to a naïve total. The profile score stays at 94, but the key rule identifies both occurrences. The original sample contains one application per ID. Analysts can take the JSON result into another process, filter the Excel ledger by finding, and use the PowerPoint scorecard for a review meeting. The runner reads the source without editing it. To see the actual handoff for the CDS case, open its [Excel ledger](site/evidence/CDS_Audit_Ledger.xlsx) or [executive scorecard](site/evidence/CDS_Executive_Scorecard.pptx).

| Start here | What you can do |
| --- | --- |
| [Workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run) | Run the four default checks on a CSV in a browser. |
| [Run procedures](docs/RUN_PROCEDURES.md) | Set up Python, choose thresholds, test a contract and interpret outputs. |
| [Case studies](docs/CASE_STUDIES.md) | See how two sources with very different conventions change an analyst’s answer. |
| [Business requirements](docs/BUSINESS_REQUIREMENTS.md) and [validation record](docs/VALIDATION.md) | Trace each requirement to the implemented check and its acceptance evidence. |
| [Project history](docs/PROJECT_HISTORY.md), [change log](CHANGELOG.md) and [roadmap](docs/ROADMAP.md) | Follow the original design, this edition's fixes and the next experiments. |
| [Release notes](RELEASE_NOTES.md) | Choose the right download and verify it. |

The score is an intake heuristic. It measures the configured patterns in this file. Accuracy of individual values, fairness, suitability for a business use and ownership of a repair require source evidence and review.
