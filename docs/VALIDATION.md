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

## Portfolio inputs and storm-day flight records · BR-10

All six portfolio results and the flight result were rerun through the Python command used by an operator and through the browser's scoring module. The results were compared field by field, including counts, affected record numbers, the declared contract, and the input identity. The [coverage table](PORTFOLIO_COVERAGE.md) names the population for each result. The [flight case](../examples/public_story/README.md) identifies the date, airports and records eligible for its arrival calculation.

| Challenge | Independent reconstruction | What could make a published conclusion wrong? |
| --- | --- | --- |
| MSBF · funded merchants | The 25,000-applicant study yielded 3,337 merchants funded in at least one scenario and 1,005 funded in both. The matched payoff counts are 969 and 962. | Mixing the two funding populations reverses the apparent direction. Zero-filling stress balances adds 2,332 fictional payoffs. |
| CDS and Metro 2 · recorded meanings | 421 of 1,408 CDS decisions had an offer. The Metro 2 effective date was blank for all 3,178 worklist accounts, including 2,340 proposed clears. | An empty field can encode an inapplicable amount, an unchanged blank or a request for research. Count the recorded action. |
| NFL and MLB · missing observations | The NFL outcomes include 101 no-return plays, 33 late returns and 36 returns with at least a minute left. The MLB game inventory covers 2,430 games, with 10,339 tracked official regulation reviews and five disagreements. | Dropping no-return plays changes the NFL denominator from 170 to 69. Agreement among chosen, tracked reviews has a different denominator from all taken pitches. |
| Mortgages · time and outcome | Of 183 records observed for four releases, six reached the target exactly at that deadline. In a test copy, changing those six outcomes to misses reduced hits from 26 to 20 and preserved a score of 100. | Elapsed time alone cannot establish whether a target was reached. The supplied study outcome identifies the six changes. |
| Storm-day air travel · source-specific missingness | A recount of all 469,746 February source rows independently produced the 930 included departures. The official arrival-delay indicator divided them into 232 on time, 223 late and 475 without regular arrival measures. In a test copy, zero-filling the 475 raised the profile from 91.11 to 94.44 and the on-time count from 232 to 707. | A higher completeness score can accompany a worse answer. Count the 474 cancellations and one diversion separately. |

Run `python -B validation/verify_collection.py --root .` with the Python environment and Node from the procedures above. In the source checkout, `python -B release/prepare_collection.py` checks that every reading page, downloadable input, contract and saved scorecard matches the corresponding reviewed example. A normal release build performs that check before producing the kit. The private handoff records the clean-build, artifact and visitor checks on this specific successor.

## Getting to know an unflagged field · BR-11

The browser can reveal the five most common observed values in any field, including fields with a score of 100. Independent CSV counts were compared with the browser for all 63 fields in the nine scored examples, including 45 fields with no profile alerts. The CDS outcome field, for example, contains 571 declines, 416 manual reviews, 241 counteroffers and 180 approvals. The figures sum to the 1,408 records in that sample.

Six focused tests cover counts and denominators, zero versus blank, leading zeroes, ties in first-observed order, a contract that defines its own missing-value markers and the supported 25,000-row limit. A synthetic private marker was displayed only when the applicable field disclosure was opened; it was absent from the downloadable scorecard. All seven **Explore these records** inputs and their field rules were checked byte for byte against their saved Python results. The standalone offline kit uses those same inputs.

Run the discovery checks from the extracted kit or source checkout:

```powershell
node --test tests/test_field_discovery.cjs
python -B validation/verify_frequencies.py --root .
```

The four-row example in the [run procedures](RUN_PROCEDURES.md) and the [MSBF first-read exercise](FIRST_READ.md) give a reviewer a way to repeat those checks through the interface.

## Switching datasets in the workbench · BR-12

The independent RC2 audit scored a distinctive pasted CSV, loaded a different file, then reopened **Paste CSV**. The first draft reappeared beside the second file's report. A malformed upload also hid the original **Clear result** button. The second file's saved JSON had the correct aggregates. The regression check exercises what a reviewer can see as well as what they can save.

| Action | Acceptance criterion |
| --- | --- |
| Score paste A, then load valid file B | The reopened editor is empty. The field list, displayed frequencies and saved JSON belong to B. |
| Score A, then choose a malformed file | The error is actionable. A's draft and result are gone. There is no current report to download. **Clear input and result** removes the error and selected input. |
| Score A, then run a built-in or portfolio example | Reopening the editor shows no A rows. The result belongs to the chosen example. |
| Submit a malformed paste, correct it and rescore | The draft remains editable, and the resulting fields and saved report match the corrected input. |

At a 390 × 844 viewport in Chromium 149 on Linux, RC2 failed all 11 focused checks. The corrected local website passed all 11. These checks also cover a file read finishing after the input was cleared or after another example opened, a saved JSON comparison with the featured example's reference report, and the opening link to the storm-day case. No scoring action made a network request.

Run the browser test against a freshly extracted kit from its root. Install the optional test dependencies once in your test environment. The subsequent file-based check runs offline.

```powershell
python -m pip install playwright
python -m playwright install chromium
python -B validation/check_workbench_switches.py --page site/index.html --width 390
```

The [run procedures](RUN_PROCEDURES.md#1-run-it-in-a-browser) describe these controls for operators. The candidate handoff carries execution receipts for the specific build.

## Current teaching edition

The nine saved inputs retain their published scores. The flight input scores 85.56 using the default width checks and 91.11 using the three declared width fields. Both profiles include 930 flights and 475 missing arrival delays. The flight replay section names the rules beside the input download.

Two regression tests cover precision beyond the usual 28 decimal digits and an unused numeric pandas category. The current Python engine preserves the full policy threshold when it converts a share to a count and measures widths only on the recorded values. With one missing entry in five, an exact threshold below 0.20 now yields 70 and exactly 0.20 yields 100. The mixed-category example now gives the same field report as the corresponding ordinary column.

## Two Python edge cases

The independent audit identified these two historical v1.0.0 limits outside the nine scored CSV examples. Both were replayed on pandas 2.2.3. The table applies to that archived download.

| Input | Observed behavior | How to handle this input |
| --- | --- | --- |
| One missing value and four distinct one-character codes, with density threshold `0.19999999999999999999999999999` | The exact threshold is below one fifth, but multiplication rounds it to equality at this boundary. The result keeps the field at 100, even though the exact comparison calls for 70. A control with threshold `0.199` scores 70. | Check the reported missing count against the exact policy fraction if that level of precision matters. Default density uses 0.20 and permits exactly one missing value in five. |
| A pandas categorical column with “open”, a missing value and “open”, plus an unused integer category | The optional DataFrame width check raises `TypeError` when pandas applies the text-length function to that unused integer category. | Removing unused categories in a copy retains both observed values and the missing cell. The replay then completes with two observed values. |
