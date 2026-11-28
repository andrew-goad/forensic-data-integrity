# Forensic Data Integrity v1.0.0

**Run your own forensic scorecard**. Choose a local CSV or paste a few rows. Inspect the field that lost points, how many records triggered a finding, and what a reviewer should check in the source. The website works without installing Python. [Open the scorecard workbench on GitHub Pages](https://andrew-goad.github.io/forensic-data-integrity/#run)

## Choose the right download

| Asset | What you get | First step |
| --- | --- | --- |
| `Forensic_Scorecard_Kit.zip` | Offline website, Python scorecard, worked datasets, documentation and validation materials | Extract the entire ZIP. Open `site/index.html` for the browser tool or `docs/RUN_PROCEDURES.md` for Python setup and commands. The worked CDS ledger and presentation are in `site/evidence/`. |
| `SHA256SUMS.txt` | The expected SHA-256 for the complete ZIP | In the download folder, compare the hash of your ZIP with the entry beside its filename. |

In PowerShell, run `Get-FileHash -Algorithm SHA256 .\Forensic_Scorecard_Kit.zip`. On macOS or Linux, use `shasum -a 256 Forensic_Scorecard_Kit.zip` or `sha256sum Forensic_Scorecard_Kit.zip`. The extracted `KIT_SHA256SUMS.txt` identifies the files inside the archive. The repository source download includes the release builder. Git records the development history.

## What you can do

- Find missing and disguised blanks, inconsistent text lengths, concentrated values and fields with no variation. The browser counts them locally and shows the evidence behind the field score.
- Run the local Python tool on your own CSV, add rules for required fields, patterns and business keys, then generate `scorecard.json`, an Excel ledger and a PowerPoint scorecard. The dataset score and contract result answer separate questions.
- Test why $39,687.26, the average populated amount in a synthetic sample selected by decision path, differs from $93,514.87 across the 421 actual simulated offers. Discover why Central Park recorded precipitation on three October 2024 days even though only one daily amount was greater than zero. Both examples include source notes and reproducible calculations.

The proposed publication uses the same checked source for the offline study and the website. Source conventions, field-specific business rules and follow-up evidence still determine how to handle a flagged column. The [change log](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/CHANGELOG.md) and [validation record](https://github.com/andrew-goad/forensic-data-integrity/blob/v1.0.0/docs/VALIDATION.md) document the changes and the evidence behind this edition. Both files are also included in the offline kit.
