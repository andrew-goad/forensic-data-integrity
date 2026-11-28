# Validation record

**Release question.** Can someone audit a local file, trace an alert to the right records, and explain what it means for the decision they are making? The tests use independent counts, retained source data and the actual JSON, Excel and PowerPoint outputs.

## What prompted the changes

We replayed the original Python source at commit `6654869c244e74eaaad9794e3130c6151b9882a2` in isolated runs. The 100-record, six-column demonstration produced **71.67%** on pandas 2.2.3 and **84.17%** on pandas 3.0.1. Both versions projected **89.17%**. A datatype check limited several rules to pandas object columns, so changing the default representation of text changed the result.

| Controlled input | Original result | Acceptance result in this edition |
| --- | --- | --- |
| Two physical missing cells among four object values | Reported 100% missing on pandas 2.2.3 | Two missing cells out of four. Native missingness and placeholder matches are disjoint. |
| One `???` in four pandas nullable-string values | Returned 100% for the field | Recognizes the one missing value on both pandas versions. |
| All values missing | Raised `IndexError` on both pandas versions | Reports zero observed values. Concentration and width have no observations to evaluate. |
| Header but no data, or no fields | Empty input yielded a field score or a nonnumeric dataset score | Stops with an input error. |
| Original six-column DataFrame | Different scores across pandas versions | **72.50**, with a simulated score of **81.6667**, on both tested versions. The legacy field contains 30 physical gaps and 10 literal `None` placeholders. |

The archived dashboard image documents prior project presentation. Its claims do not supply observations for these tests. [Project history](PROJECT_HISTORY.md) · [Historical source replay](../validation/replay_original.py)

## Acceptance results

| Requirement | What was executed and observed |
| --- | --- |
| Intake, scores and contract · BR-01–05 | A 100-record, nine-field CSV included a byte-order mark, leading-zero identifiers, quoted commas, doubled quotes and an embedded line break. The exact 20% missing and 5% width boundaries stayed clear. Values just above those boundaries flagged. Exactly 99% concentration flagged. The field average was **85.5556** and the simulated result was **95.0000**. Both occurrences of the duplicate ID were reported, at logical records **1 and 3**. |
| Exports and reruns · BR-06, BR-09 | A reader independently opened the JSON, XLSX and PPTX. Workbook field scores, physical and placeholder counts, issue counts, denominators, examples and actions reconciled to JSON. A formula-like header remained literal Excel text. The executive slide matched row count, field count, rounded score, simulated score and contract status, and contained an embedded chart. A second run at the existing destination failed and preserved every artifact byte. Both pandas versions passed. |
| Browser scoring · BR-07 | The browser module and Python agreed on all **13 accepted profiles** and all **11 shared rejection cases**. Comparisons include the three bundled cases with and without their supplied contracts, the injected duplicate, control characters, missing tokens, Unicode widths, and exact boundary conditions. One 32-field fixture tested rounding of 97.65625 to **97.6562**. The test compares each alert's count, denominator and record examples as well as the headline score. |
| Portfolio decision · BR-08 | The 1,408 sampled CDS decisions contain 421 offers, 416 manual reviews with blank amounts, and 571 declines with zero amounts. Repeating the $12,601.65 offer keeps the contracted profile score at **94.00** and changes the contract to **Review**. Both occurrences surface at records **1 and 1,409**. The supplied Excel and PowerPoint examples were opened and reconciled to the genuine, unique-key run. |
| Public observations · BR-08 | The Central Park station record for October 2024 contains 31 daily measurements. Counts from the fixed-width observation distinguish one positive amount and two zero-amount days flagged as trace. Including trace gives **three** precipitation days. All 31 quality flags are blank in the source. See the original record and its field definitions in the case study. |
| Local API and operator · BR-09 | The existing DataFrame example and CLI were exercised under pandas **2.2.3** and **3.0.1** with Python **3.12.14** on Linux. The **14 engine regression tests** passed in both configurations. |

A case can have a high numerical score and a failed key check. A low score can come from valid conventions. The tests establish repeatability and consistency with the declared rules. An upstream source owner still decides which findings require action. [Worked cases](CASE_STUDIES.md) · [Business requirements](BUSINESS_REQUIREMENTS.md)

## Reproduce the checks

Use the [run procedures](RUN_PROCEDURES.md) to set up Python. From the repository root or the extracted operator kit:

```powershell
python -B -m unittest discover -s tests -v
python -B validation/check_outputs.py --root .
python -B validation/check_browser_parity.py --root .
```

The third command adds Node.js for testing the browser scoring module. It was run with Node **24.22.3**. Visitors can use the site in a browser or the Python operator without installing Node. The output checks create temporary files and open the actual workbook and slide deck. To replay the historical engine in a checkout that contains its Git history, run `python -B validation/replay_original.py --repo .`. The release handoff separately records clean-extraction and website checks for the exact distributed kit.

A Linux Office-compatible renderer was used to inspect the sample slide. Native Windows, Excel Desktop, PowerPoint Desktop, physical phones, and production operational outcomes were outside this validation.
