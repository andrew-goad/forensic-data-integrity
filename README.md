# Forensic Data Integrity

**Test whether your data supports the decision.** Profile fields, check declared rules, and trace suspect results to the records and definitions behind them. Inspect anomalies in your browser, then reproduce the checks with the Python kit.

**Run your own forensic scorecard.** Choose a local CSV or paste a few rows. Tell the workbench which values count as missing and inspect every field, including those with no warnings. A blank delay on a canceled flight and a zero-minute delay on a flight that arrived describe different events. The scorecard shows where to investigate. The companion fields help explain what a value means. Your file stays in your browser. [Open the workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run) · [All six portfolios](https://andrew-goad.github.io/)

| Time available | Follow this question |
| --- | --- |
| About 1 minute | [Could a successful-looking repair invent payoffs?](site/index.html#decision) Inspect the original and deliberate bad copy: profile 88 → 100, declared contract still Passed, purpose Rejected. |
| About 5 minutes | [Which check rejects the bad repair?](site/index.html#repair-proof) Inspect exact original/altered records, the limited contract and 2,332 failures of positive financing. |
| About 15 minutes | [Can I reproduce the negative control?](docs/FORENSIC_TRACE.md) Run independent purpose and browser-core checks on the same source bytes. |

These are suggested reading paths, not measured completion times. The complete owned source, tests, examples and run/build procedures are available. [Disclosure scope](PUBLIC_DISCLOSURE_POLICY.md)

**Choose your download.** The [updated teaching kit](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Scorecard_Teaching_Kit.zip) includes the controlled bad-repair experiment, its executable checks, the two-merchant exercise and the paired flight replay. [Teaching kit checksum](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Teaching_Kit_SHA256.txt) · [Audited v1.0.0 kit and checksum](https://github.com/andrew-goad/forensic-data-integrity/releases/tag/v1.0.0)

**Using the offline kit?** Extract the whole ZIP and open `site/index.html` in a browser. Choose **Run your own forensic scorecard**. For Excel and PowerPoint reports, or to check a rule such as “every account ID must be unique,” use the local Python runner. [Local setup and commands](docs/RUN_PROCEDURES.md)

Opening an unfamiliar dataset? Start with what one row represents. Explore a field even if it scored 100, then use a companion field to explain a blank or an unexpected value. [Five questions for a first read](docs/FIRST_READ.md)

## A repair that should be rejected

The F1 exercise deliberately fills both Stress amounts with `0.00` on the 2,332 unbooked records of the public 3,337-row extract. The original remains unchanged. The unchanged browser core scores the original **88** and the bad copy **100**; both pass the declared key/format contract. A separate source-purpose check rejects the copy because its newly observed principals are zero and its populated funding pairs exceed the 1,005 governed bookings. A naive zero-balance count rises from **962** to **3,294**, while payoffs supported by positive financing remain **962**. This controlled failure demonstrates what completeness and format checks cannot establish. [Computed proof](examples/portfolio/msbf/negative_control_proof.json) · [Python purpose check](examples/portfolio/msbf/negative_control.py) · [Browser-core check](examples/portfolio/msbf/verify_negative_control.js)

## Supporting decisions worth investigating

**Did more merchants pay off under stress?** The published [MSBF simulation](https://andrew-goad.github.io/merchant-sales-based-financing-strategy-simulator/#25000/outcomes) followed 25,000 applicants. Among each scenario’s funded merchants, 94.73% paid off by day 120 under Baseline and 95.72% under energy stress. The scorecard found 2,332 blank stress receivables in the 3,337-row funded extract. Those merchants never received stress financing. Compare the same 1,005 merchants funded in both scenarios and the order reverses. Of those merchants, 969 paid off under Baseline (96.42%) and 962 under stress (95.72%). Financing terms could also change. This comparison supports a description of the simulation; estimating the causal effect of stress would require a different design. [Inspect the MSBF source, scorecard and paired counts](examples/portfolio/msbf/README.md)

**Were half the flights on time during a blizzard?** On February 8, 2013, reporting carriers scheduled 930 domestic departures from Newark, JFK and LaGuardia. Only 455 flights had the usual arrival-delay measurement. Of those, 232 were on time (51.0%). The same 232 account for just 24.9% of all scheduled flights. The scorecard found 475 blank delays, and the government records explain every one through 474 cancellations and one diversion. An airport briefing should give travelers all four outcomes together. [Follow the public flight records](examples/public_story/README.md)

The portfolio collection runs the same tool against six inputs from four projects. [CDS](https://andrew-goad.github.io/credit_decisioning_strategy/#portfolio) shows how to define an offer. [Metro 2](https://andrew-goad.github.io/metro2-remediation-sandbox/#field-25) shows how a blank delinquency date can call for three different actions. The [Survival studies](https://andrew-goad.github.io/survival-strategy-framework/docs/showcase/index.html#field-studies) examine timing and event evidence in NFL fourth downs, MLB challenges and mortgage rate locks. Each case has its own source, contract, record grain and denominator. The score orders fields for inspection within a run; scores across these differently configured datasets do not establish which project has the best data or forecast. [Explore all six portfolio scorecards](docs/PORTFOLIO_COVERAGE.md)

The Central Park precipitation example and Andrew’s original six-field demonstration remain available as shorter introductions to the checks. [Explore the original teaching cases](docs/CASE_STUDIES.md)

## What Andrew built

Andrew R. Goad developed the original Python intake audit to give analysts a field-level explanation and executives a short scorecard. The four checks cover missing values (including disguised blanks), inconsistent text lengths, a value that dominates a field, and fields with at most one observed value. The weighted score summarizes those four checks. A lower score gives a reviewer somewhere to start. A high score can still accompany a broken business rule.

The Python runner can also evaluate a data contract. In a controlled copy of the CDS sample, adding one previously counted offer adds $12,601.65 to a naïve total. The profile score stays at 94, but the key rule identifies both occurrences. The original sample contains one application per ID. Analysts can take the JSON result into another process, filter the Excel ledger by finding, and use the PowerPoint scorecard for a review meeting. The runner reads the source without editing it. To see the actual handoff for the CDS case, open its [Excel ledger](site/evidence/CDS_Audit_Ledger.xlsx) or [executive scorecard](site/evidence/CDS_Executive_Scorecard.pptx).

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
