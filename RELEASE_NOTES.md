# Forensic Data Integrity v1.0.0

**Run your own forensic scorecard** to learn what is in a file. Choose a local CSV or paste a few rows. Inspect all fields, open their common values and counts, then follow a finding back to the records behind it. The website works without installing Python. [Open the scorecard workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run)

On the opening screen, [try the storm-day flight question](https://andrew-goad.github.io/forensic-data-integrity/#public-story). Filling 475 blank delays with zero would raise the file's score and count all 474 canceled flights as on time.

When you switch to another file or run an example, the workbench discards the previous pasted rows. If your paste fails, you can edit and rescore it or choose **Clear input and result** to finish. The same controls work in the offline kit.

## Choose the right download

| Asset | What you get | First step |
| --- | --- | --- |
| `Forensic_Scorecard_Kit.zip` | Offline website, Python scorecard, worked datasets, documentation and validation materials | Extract the entire ZIP. Open `site/index.html` for the browser tool or `docs/RUN_PROCEDURES.md` for Python setup and commands. The worked CDS ledger and presentation are in `site/evidence/`. |
| `SHA256SUMS.txt` | The expected SHA-256 for the complete ZIP | In the download folder, compare the hash of your ZIP with the entry beside its filename. |

In PowerShell, run `Get-FileHash -Algorithm SHA256 .\Forensic_Scorecard_Kit.zip`. On macOS or Linux, use `shasum -a 256 Forensic_Scorecard_Kit.zip` or `sha256sum Forensic_Scorecard_Kit.zip`. The extracted `KIT_SHA256SUMS.txt` identifies the files inside the archive. The repository source download includes the release builder. Git records the development history.

## What you can do

- Open any field, including one with no alerts. The local workbench can display its five most common observed values and their counts. Raw examples stay out of the downloaded scorecard. [Five questions for a first read](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/docs/FIRST_READ.md)
- Find missing and disguised blanks, inconsistent text lengths, concentrated values and fields with no variation. The browser counts them locally and shows the evidence behind the field score.
- Run the local Python tool on your own CSV, add rules for required fields, patterns and business keys, then generate `scorecard.json`, an Excel ledger and a PowerPoint scorecard. The dataset score and contract result answer separate questions.
- Follow the same 1,005 merchants funded in both MSBF scenarios. The day-120 payoff comparison changes from an apparent stress lead across separately funded portfolios to 969 Baseline payoffs versus 962 stress payoffs in that shared group.
- Reconcile 930 scheduled New York-area flights on a blizzard day. The 51.0% on-time figure covers flights with measured arrival delay. The same on-time arrivals were 24.9% of the schedule. Use the case’s four-outcome table to brief travelers.
- Explore six scorecards across MSBF, CDS, Metro 2 and the Survival Framework’s NFL, MLB and mortgage rate-lock studies. Reopen each frozen input, inspect the score deductions and check the case interpretation against its own denominator. The cases assess the data behind the studies. Forecast accuracy and policy effectiveness require their own outcome-based tests. [Portfolio source and scope](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/docs/PORTFOLIO_COVERAGE.md) · [Public flight study](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/examples/public_story/README.md)

The proposed publication uses the same checked source for the offline study and the website. Source conventions, field-specific business rules and follow-up evidence still determine how to handle a flagged column. The [change log](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/CHANGELOG.md) and [validation record](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/docs/VALIDATION.md) document the changes and the evidence behind this edition. Both files are also included in the offline kit.
