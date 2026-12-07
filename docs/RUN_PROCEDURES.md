# Run your own forensic scorecard

Start with the browser to learn what a CSV contains. [Five questions for a first read](FIRST_READ.md) connects the field explorer to a worked merchant example. Choose Python when you need a business-key check, custom thresholds, an Excel ledger or an executive PowerPoint. Both work locally on your file.

For a complete worked trace before running your own file, use [Follow one field to a defensible count](FORENSIC_TRACE.md). It separates the score, declared contract, source-level checks and interpretation, then supplies the exact offline recount and optional report commands.

## 1. Run it in a browser

Extract the entire kit into a new folder. Open `site/index.html` and choose **Run your own forensic scorecard**. You can also open the [published workbench](https://andrew-goad.github.io/forensic-data-integrity/#run).

1. Choose a built-in example, select a local CSV or paste CSV text. For pasted text, choose **Score pasted CSV**.
2. Check how many data records and fields are in the file. Open any field, including one without alerts. Inspect the most common values to learn which codes or categories occur. Up to five exact observed values appear in descending frequency. Ties follow first appearance. Each count uses the observed entries in that field as its denominator. An all-missing field has no observed values to display.
3. For a flagged field, check the reason and trace the example record numbers back to the source. Download the result as JSON to keep its counts and settings. The raw example values are displayed locally and are excluded from this download. Use Python for your own data contract and formatted reports.

**Switching files during a review.** Choose another file or run a worked example to discard the previous pasted rows. Reopening **Paste CSV** then gives you an empty editor. If a paste fails, fix the text in place and choose **Score pasted CSV** again. If a file fails, the workbench shows the input error and offers **Clear input and result**. Choose **Clear input and result** before handing the screen to someone else to remove the input, error and field details from the workbench. Previously downloaded files remain in your downloads folder.

When you upload or paste your own CSV, the browser runs the four default profile checks. The three built-in examples carry their teaching profiles. The CDS scenario also lets you add a duplicate record to a temporary copy to see what the key check catches. Its limits are 2 MiB, 25,000 data records, 200 fields and 500,000 cells. For larger files, use the local Python runner. It loads the dataset into memory, so available memory and the size of the generated reports limit a run. No account or database is needed for the offline workbench.

The separate **Portfolio scorecards** selector shows the Python results for six dataset-and-contract pairs. Opening a saved result lets you inspect its own policy and evidence. The score ranks fields for follow-up within that run. To compare two scores, first reconcile their field mix, population, contract settings and source conventions. Use the underlying studies for forecast evaluation. [Portfolio source and scope](PORTFOLIO_COVERAGE.md)

## 2. Install the local Python runner

Download the [updated teaching kit](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Scorecard_Teaching_Kit.zip) for the two-merchant exercise and verify its [SHA-256 checksum](https://andrew-goad.github.io/forensic-data-integrity/downloads/Forensic_Teaching_Kit_SHA256.txt). The [original v1.0.0 release](https://github.com/andrew-goad/forensic-data-integrity/releases/tag/v1.0.0) includes its own kit and checksum. Extract it before running commands. Open a terminal **in the folder containing `requirements.txt`, `src` and `examples`**. The repository and operator kit use that same layout. Install [Python](https://www.python.org/downloads/) with `pip` and `venv`. Python 3.12 is a reproducible starting point. Dependencies are listed in [requirements.txt](../requirements.txt). You need an internet connection to install packages the first time, or a local package cache. The scorecard runs offline after setup.

**Windows PowerShell**, using the Python launcher:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/forensic_diagnostic_engine.py --demo --output "runs/first-demo"
```

**macOS or Linux**, using your installed Python 3.12 interpreter:

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python src/forensic_diagnostic_engine.py --demo --output "runs/first-demo"
```

The original in-memory demo has 100 rows and six columns. This edition reports **72.50** out of 100, with a projected **81.67**. To reproduce it from text, use both `examples/original/input.csv` and `examples/original/contract.json`. The latter limits the length check to fields that were originally text. With default checks on the bare CSV, all columns are text, so the width of `User_ID` also receives a finding and the score is **68.33**. Uploading or pasting that bare CSV into the browser uses the same all-text interpretation. The built-in original demo keeps its teaching profile.

Using the environment's interpreter directly avoids shell activation and PowerShell execution-policy changes. The examples below use `python` as shorthand for that same interpreter. Supply a **new output directory** each time. To use the original DataFrame demo without saving reports, run `python src/forensic_diagnostic_engine.py`. Excel or PowerPoint is useful for opening reports. Neither desktop application is needed to generate them.

## 3. Supply a CSV and an optional contract

```sh
python src/forensic_diagnostic_engine.py --input "examples/cds_offers/input.csv" --contract "examples/cds_offers/contract.json" --output "runs/cds-review"
python src/forensic_diagnostic_engine.py --input "examples/central_park/input.csv" --contract "examples/central_park/contract.json" --output "runs/weather-review"
python src/forensic_diagnostic_engine.py --input "my-feed.csv" --output "runs/my-feed"
```

On the two frozen case inputs these Python commands yield **94.00** for CDS and **67.50** for Central Park. Both case contracts pass. The contracts restrict the length check to specified identifier or date fields. Uploading your own CSV in the browser or omitting `--contract` in a Python CSV run evaluates lengths across all text columns, so scores can differ even when the source bytes match. For example, the same CDS input scores **74** with the generic profile and **94** with the accompanying contract. Compare inputs **and** effective policies. The independent case arithmetic can be checked with `python examples/reproduce.py --verify` from the project root.

### Run a portfolio or public case

From the kit root, run either example below. Each command uses the bundled data and contract, works offline after installation, and writes its own new output directory.

```powershell
python src/forensic_diagnostic_engine.py --input examples/portfolio/msbf/input.csv --contract examples/portfolio/msbf/contract.json --output runs/msbf-payoff
python src/forensic_diagnostic_engine.py --input examples/public_story/input.csv --contract examples/public_story/contract.json --output runs/storm-day
```

The MSBF field profile scores **88.00** and the flight profile **91.11**. Both contracts pass. Compare the saved JSON with the case’s packaged `scorecard.json`. Then reconcile the two business outcomes. Run `python examples/portfolio/msbf/reproduce.py` to recount funding and payoff from the archived files. Running `python examples/public_story/reproduce.py --fetch` verifies the flight extract against the official monthly archive using an internet connection. For an offline source replay, use the downloaded archive and the flight guide’s `--archive` option. All six portfolio input folders and the original record grains are listed in [Portfolio coverage](PORTFOLIO_COVERAGE.md). The same scorecard command works with their respective `input.csv` and `contract.json`.

A CSV must be UTF-8 (an initial BOM is accepted), comma-delimited, and contain a header and at least one data record. Use distinct, nonblank field names and a consistent number of cells in every record. Enclose fields containing commas, newlines or double quotes in double quotes. Double an embedded quote. Every CSV cell enters the analysis as text, preserving leading zeroes in IDs. The tool can also accept an existing pandas DataFrame in Python. To analyze a worksheet, database table or other source, export the intended rows to CSV or read them into pandas first. Refer to the selected source for its data dictionary, grain and null conventions.

### Explore four records by hand

Paste these lines into the browser workbench or save them as `records.csv`.

```csv
record_id,service_code
0001,AB12
0002,AB13
0002,???
0004,AB14
```

Select **Score pasted CSV** if you pasted the sample. Open `record_id`. All four entries are populated, the field scored 100, and yet there are only three distinct identifiers. The most frequent value is `0002`, present in two of four records. Open `service_code`. Each of `AB12`, `AB13` and `AB14` occurs once among the three observed entries. Record 3 contains the placeholder `???`. If each record should identify a separate application, check both instances of `0002` before counting applications.

To enforce that expectation in Python, save the following UTF-8 JSON as `contract.json`.

```json
{
  "required": ["record_id", "service_code"],
  "key": ["record_id"],
  "patterns": {"record_id": "[0-9]{4}"},
  "format_fields": ["record_id", "service_code"]
}
```

Run `python src/forensic_diagnostic_engine.py --input records.csv --contract contract.json --output runs/four-records`. One of four service codes is missing after interpreting `???` as a placeholder. Its field score is 70. The ID field scores 100, so the dataset scores **85**. The contract still reports two records (2 and 3) carrying the same key and a missing required service code on record 3. Repairing that code would restore the 15 dataset points lost to missingness if the other profile findings stay the same. Resolving the duplicate requires separate source evidence.

### Choose only the rules your source supports

| Option or contract member | Meaning |
| --- | --- |
| `--input PATH`, `--demo`, `--output PATH` | Pick one CSV or the original demo, then provide a new folder for the reports. Use quotes around paths containing spaces. |
| `--null-threshold` (0.20) | Flag missingness when the fraction of all records missing **exceeds** this limit. |
| `--format-deviation-limit` (0.05) | Flag an eligible text field when the fraction of observed values outside its most common length **exceeds** this limit. |
| `--bias-threshold` (0.99) | Flag concentration when the most frequent observed value accounts for **at least** this fraction of observed records. |
| `--contract PATH` | Optional JSON rule file describing the source. Use exact column names. |
| `required` | Array of fields expected to exist and have an observed value in every record. An absent field or missing required values need review. |
| `key` | Array naming the components of one business key. Every component must be present. All records participating in a duplicate complete key are counted. A key of `["station", "date"]` checks station–date pairs. |
| `patterns` | Object mapping field names to Python regular expressions. A pattern must match the whole observed value. Missing values are handled by `required` where applicable. JSON requires a backslash in a pattern to be escaped. For digits, `[0-9]` is often simpler. |
| `format_fields` | Optional array limiting the generic length check to named fields. A postal code may have a known width. A description, date format or decimal amount may need different rules. |
| `null_tokens` | Optional replacement list of text placeholders. Confirm the source convention first. For example, `NA` can be a valid category in a particular feed. Physical nulls remain missing. |

Thresholds are fractions in the range 0 to 1. A value of `0.05` means 5%. For example, to flag fields with over 10% missing, append `--null-threshold 0.10` to a run. Record the policy used before comparing results from different runs.

## How the score is calculated

The field score starts at 100. A triggered rule takes its deduction once. The dataset score is the **unweighted mean of the field scores**. Counts measure records within a field. A single record can contribute to several findings.

| Rule | Evidence | Field deduction |
| --- | --- | ---: |
| Missingness | Missing records ÷ all records. Count an empty/native null or a configured placeholder once. | 30 |
| Inconsistent text length | Observed values with a length different from the most frequent length ÷ observed values in an eligible text field. | 25 |
| Dominant value | Frequency of the most common observed value ÷ observed values, when any exist. | 20 |
| Zero variation | The field has zero or one distinct observed value. | 25 |

The default text placeholders use trimmed, case-insensitive matching for the empty string, `nan`, `null`, `na`, `n/a`, `none`, `undefined`, `???`, and `.`. Numeric zero is an observed value. Text-length checks find differences in width. A field can have the right width and contain an invalid code. Supply a pattern when the source has a specified format. A high concentration can be expected, as in an event that occurs rarely. A score of 100 means these four checks did not trigger under the settings used.

The projected score restores the points deducted for density and length only. It assumes a successful repair of those conditions with everything else held fixed. It does not change a source value or measure a completed repair. Contract results are reported separately and never averaged into the profile score.

For a custom threshold with more significant digits than Python's default decimal precision, the recorded setting can retain digits that round away during comparison. If a decision depends on such a boundary, compare the field's reported count and denominator directly with the exact policy fraction. [Tested example](VALIDATION.md#two-python-edge-cases)

## 4. Read the handoff

| Output in the new run folder | Use |
| --- | --- |
| `scorecard.json` | Machine-readable counts, scores, observed and potential outcomes, contract results and effective configuration. For a CSV run, retain its input digest so someone else can verify which file was assessed. |
| `Forensic_Audit_Ledger.xlsx` | Review the run, fields, findings and contract results. Check the affected count, denominator and available example record numbers against the source. |
| `Executive_Scorecard.pptx` | Explain the current score, the projected score and the review priorities to a decision-maker. The workbook and JSON give the supporting details. |

Record numbers are **one-based data records**, excluding the header. A quoted cell containing a newline still belongs to one data record. Examples are limited to the first ten affected records for a finding. The count includes every affected record. An absent column may have no record numbers. The local reports use evidence counts and field names. Treat exported reports according to your data-handling rules.

For automation, a **Passed** contract means the specified business constraints passed. **Review** means at least one contract finding needs attention. **Not configured** means no active business check established a pass. A configuration that only scopes text widths can change the generic profile without activating a required-field, key or pattern check.

A completed CLI run returns exit code 0 even when findings require attention. Check the contract status and field findings in the output. With no contract, the result identifies the profile-only run. Input and configuration errors return a nonzero exit. Read the terminal message, correct the input and rerun. If the output folder already exists, choose a different name.

For example, after a successful PowerShell run, this check shows whether the CSV bytes used for the audit still match the file you are reviewing:

```powershell
$result = Get-Content -Raw "runs/four-records/scorecard.json" | ConvertFrom-Json
(Get-FileHash -Algorithm SHA256 "records.csv").Hash -eq $result.input_sha256
$result.contract_status
```

## Use a DataFrame

```python
import pandas as pd
from src.forensic_diagnostic_engine import DataForensicEngine

frame = pd.DataFrame({"record_id": ["0001", "0002", "0002", "0004"],
                      "service_code": ["AB12", "AB13", "???", "AB14"]})
engine = DataForensicEngine(frame)
engine.run_audit()
engine.export_to_excel("Forensic_Audit_Ledger.xlsx")
engine.export_to_pptx("Executive_Scorecard.pptx")
```

One known edge case involves a pandas categorical column containing text and a missing value, with an unused numeric category in its definition. The width check can raise `TypeError` on the unused category. If this matches your input, make a copy and remove unused categories before running the audit, for example `frame["status"] = frame["status"].cat.remove_unused_categories()`. This keeps every observed value and missing cell. The CSV reader imports cells as text. [Tested Python limits](VALIDATION.md#two-python-edge-cases)

This snippet assumes the working directory is the project root and the Python dependencies are installed. Choose fresh output paths for programmatic exports. To verify the teaching examples or inspect independently reproduced cases, see the [case notes](CASE_STUDIES.md) and [validation record](VALIDATION.md).


## Restoring a browser investigation

Selections for public examples, the deliberate CDS duplicate, the portfolio case and the two-record failed-repair view travel in the URL. Back, Forward and reload can restore those selections from the bundled public data. The selected field filter is retained for those public examples. Uploaded or pasted CSV bytes are never put in the URL or browser storage. Reload clears your own input; save the result JSON first and reload the file if needed.

The JSON export retains the analytical report and its active policy, input/contract hashes when supported by the browser, plus a `presentation_context` identifying the displayed source and whether a public controlled duplicate was selected. It omits raw cell values. A downloaded JSON report is evidence of the configured checks, not permission to repair source data.
