# Forensic Data Integrity

**Get to know your data and make the findings usable.** Andrew R. Goad built a workbench that profiles missing values (including disguised blanks), text-length variation, concentrated values and fields with no variation. Inspect fields and trace example record numbers to the source data. Use Python for configurable validation rules, JSON reports, filterable Excel audit ledgers and executive PowerPoint scorecards.

[**Open the browser workbench**](https://andrew-goad.github.io/forensic-data-integrity/#run) · [Configure Python checks and reports](docs/RUN_PROCEDURES.md) · [Explore the recorded examples](https://andrew-goad.github.io/forensic-data-integrity/#portfolio) · [All six portfolios](https://andrew-goad.github.io/)

The complete owned source, tests, examples and run/build procedures are available. The recorded investigations connect profile findings to source definitions and separate business-purpose checks; those checks are not automatically performed by the generic browser workbench. [Worked trace and reproduction](docs/FORENSIC_TRACE.md) · [Disclosure scope](PUBLIC_DISCLOSURE_POLICY.md)

**Run your own forensic scorecard.** Choose a local UTF-8 CSV or paste rows. The browser applies the default profile checks and lets you inspect every field, including those with no warnings. Review observed and missing counts, common values and example record numbers. Save the complete field report as JSON, retaining its counts, settings and source context while omitting displayed raw values. Your input stays in the tab and is not retained after reload.

**Configure checks and reporting in Python.** Set thresholds and missing-value markers, identify required fields, test single or composite business-key uniqueness, and specify full-match value patterns. Contract results are reported separately from the profile score. Produce the JSON report, filterable Excel audit ledger and executive PowerPoint from the same run. The source is read without editing it. [Local setup, rules and outputs](docs/RUN_PROCEDURES.md)

Python contracts can check date-format patterns supplied for a field. The recorded [Metro 2 extraction](examples/portfolio/metro2/extract.py) also checks that the latest history month matches the month before the reporting cutoff, while the [mortgage reproduction](examples/portfolio/mortgage/reproduce.py) checks each saved horizon against the fourth observed release in its recorded calendar.

**See the actual outputs.** The retained CDS sample has a [complete field report in JSON](https://andrew-goad.github.io/forensic-data-integrity/collection/cds/scorecard.json), an [Excel audit ledger](https://andrew-goad.github.io/forensic-data-integrity/evidence/CDS_Audit_Ledger.xlsx) with Fields, Run, Findings and Contract sheets, and a [single-slide PowerPoint scorecard](https://andrew-goad.github.io/forensic-data-integrity/evidence/CDS_Executive_Scorecard.pptx). [Preview the retained reports](https://andrew-goad.github.io/forensic-data-integrity/#reports). The simulated score is labeled; record examples are bounded even though the field report is complete.

**Choose your download.** The [frozen teaching kit](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Scorecard_Teaching_Kit.zip) includes the offline browser workbench, public Python implementation, configurable checks, worked datasets, sample reports, tests and run procedures. Python generates JSON reports, Excel audit ledgers and PowerPoint scorecards. The examples demonstrate how to interpret findings in source context. This download retains its earlier presentation; the current discovery page uses the exact original build inputs and must reproduce the same bytes before deployment; this is not a new offline edition. [Teaching kit checksum](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Teaching_Kit_SHA256.txt) · [Historical v1.0.0 kit and checksum](https://github.com/andrew-goad/forensic-data-integrity/releases/tag/v1.0.0)

**Using the offline kit?** Extract the whole ZIP and open `site/index.html` in a browser. Choose **Run your own forensic scorecard**. For Excel and PowerPoint reports, or to check a rule such as “every account ID must be unique,” use the local Python runner. [Local setup and commands](docs/RUN_PROCEDURES.md)

Opening an unfamiliar dataset? Start with what one row represents. Explore a field even if it scored 100, then use a companion field to explain a blank or an unexpected value. [Five questions for a first read](docs/FIRST_READ.md)

## Worked examples

### A repair that should be rejected

The recorded exercise deliberately fills both Stress amounts with `0.00` on the 2,332 records without Stress financing in the public 3,337-row extract. The original remains unchanged. The unchanged browser core scores the original **88** and the bad copy **100**; both pass the declared key/format contract. A separate source-purpose check rejects the copy because its newly observed principals are zero and its populated funding pairs exceed the 1,005 governed bookings. A naive zero-balance count rises from **962** to **3,294**, while payoffs supported by positive financing remain **962**. This controlled failure demonstrates what completeness and format checks cannot establish. [Computed proof](examples/portfolio/msbf/negative_control_proof.json) · [Python purpose check](examples/portfolio/msbf/negative_control.py) · [Browser-core check](examples/portfolio/msbf/verify_negative_control.js)

### Supporting decisions worth investigating

**Did more merchants pay off under stress?** The published [MSBF simulation](https://andrew-goad.github.io/merchant-sales-based-financing-strategy-simulator/#25000/outcomes) followed 25,000 applicants. Among each scenario’s funded merchants, 94.73% paid off by day 120 under Baseline and 95.72% under energy stress. The scorecard found 2,332 blank stress receivables in the 3,337-row funded extract. Those merchants never received stress financing. Compare the same 1,005 merchants funded in both scenarios and the order reverses. Of those merchants, 969 paid off under Baseline (96.42%) and 962 under stress (95.72%). Financing terms could also change. This comparison supports a description of the simulation; estimating the causal effect of stress would require a different design. [Inspect the MSBF source, scorecard and paired counts](examples/portfolio/msbf/README.md)

**Were half the flights on time during a blizzard?** On February 8, 2013, reporting carriers scheduled 930 domestic departures from Newark, JFK and LaGuardia. Only 455 flights had the usual arrival-delay measurement. Of those, 232 were on time (51.0%). The same 232 account for just 24.9% of all scheduled flights. The scorecard found 475 blank delays, and the government records explain every one through 474 cancellations and one diversion. An airport briefing should give travelers all four outcomes together. [Follow the public flight records](examples/public_story/README.md)

The portfolio collection runs the same tool against six inputs from four projects. [CDS](https://andrew-goad.github.io/credit_decisioning_strategy/#portfolio) shows how to define an offer. [Metro 2](https://andrew-goad.github.io/metro2-remediation-sandbox/#field-25) shows how a blank delinquency date can call for three different actions. The [Survival studies](https://andrew-goad.github.io/survival-strategy-framework/docs/showcase/index.html#field-studies) examine timing and event evidence in NFL fourth downs, MLB challenges and mortgage rate locks. Each case has its own source, contract, record grain and denominator. The score orders fields for inspection within a run; scores across these differently configured datasets do not establish which project has the best data or forecast. [Explore all six portfolio scorecards](docs/PORTFOLIO_COVERAGE.md)

The Central Park precipitation example and Andrew’s original six-field demonstration remain available as shorter introductions to the checks. [Explore the original teaching cases](docs/CASE_STUDIES.md)

## What Andrew built

Andrew R. Goad developed the original Python intake audit to give analysts a field-level explanation and executives a short scorecard. The four checks cover missing values (including disguised blanks), inconsistent text lengths, a value that dominates a field, and fields with at most one observed value. The weighted score summarizes those four checks. A lower score gives a reviewer somewhere to start. A high score can still accompany a broken business rule.

The Python runner can also evaluate a data contract. In a controlled copy of the CDS sample, adding one previously counted offer adds $12,601.65 to a naïve total. The profile score stays at 94, but the key rule identifies both occurrences. The original sample contains one application per ID. Analysts can take the JSON result into another process, filter the Excel ledger by finding, and use the PowerPoint scorecard for a review meeting. The runner reads the source without editing it. The actual retained report samples are linked above.

| Start here | What you can do |
| --- | --- |
| [Workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run) | Inspect all fields, see their most common values and run the four default checks locally. |
| [Run procedures](docs/RUN_PROCEDURES.md) | Set up Python, choose thresholds, test a contract and interpret outputs. |
| [Portfolio scorecards](docs/PORTFOLIO_COVERAGE.md) | Find a question from MSBF, CDS, Metro 2 or Survival and rerun it. |
| [Storm-day flights](examples/public_story/README.md) | Reconcile a public reporting headline against all scheduled flights. |
| [Business requirements](docs/BUSINESS_REQUIREMENTS.md) and [validation record](docs/VALIDATION.md) | Trace each requirement to the implemented check and its acceptance evidence. |
| [Project history](docs/PROJECT_HISTORY.md)<!-- repo-history:start --> · [Selected AI collaboration excerpts](AI_COLLABORATION.md)<!-- repo-history:end -->, [change log](CHANGELOG.md) and [roadmap](docs/ROADMAP.md) | Follow the original design, this edition's fixes and the next experiments. Full working conversations are excluded. |
| [Release notes](RELEASE_NOTES.md) | Choose the right download and verify it. |

Andrew’s code and documentation are distributed under the [MIT License](LICENSE). Source datasets and materials credited to other authors retain their own terms and attribution.

The score is an intake heuristic. It measures the configured patterns in this file. Accuracy of individual values, fairness, suitability for a business use and ownership of a repair require source evidence and review.

## Presentation and package editions

The current discovery presentation uses the separately reviewed **Publish reviewed Forensic discovery R2** manual workflow. The original public kit is built from the pinned previously deployed R3.2 source and verified against its existing checksum and complete public-file manifest. The discovery overlay then changes only presentation files. This reproduces the existing teaching edition, not a new kit or analytical execution. No teaching ZIP is committed to the source repository. The original publication workflow and accepted presentation remain in repository history and source. Use [rebuild and edition guidance](release/REBUILD.md) before preparing any future offline edition.
