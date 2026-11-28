# One blank date, three decisions

**Can a blank effective date of first delinquency tell a reviewer whether to clear it?** The Metro 2 Remediation Sandbox published two worklists from the same 25,000-account synthetic run. This exhibit includes every row from the monthly cure-review queue and the separate missing-date source-exception queue. They contain 3,178 distinct accounts with no overlap. All show a blank effective date.

| Why is the effective date blank? | Accounts | Source evidence or next step |
| --- | ---: | --- |
| Explicit proposed clear | 2,340 | The monthly queue retains a source date, an explicit `DOFD` clear action and proposed status 11. Keep reviewing the dated original performance for cure. |
| Already blank | 708 | These monthly cases had a blank source date and no clear instruction. They remain on the cure queue. |
| Required date absent at source | 130 | The exception list retains the published required-date flag and `DATE_ABSENT_IN_SOURCE`. Refer the gap to servicing to establish the correct date. |

The arithmetic describes **these two selected worklists**, not all accounts with blank dates in the 25,000-account study. It also does not combine the separate missing-rating worklist with the date-exception list. The dates are internal sandbox fields and the clear is a proposed action. This exercise does not generate a bureau maintenance record.

**Account 24064.** The bank issue started in December 2023 and ended in January 2024. The first-of-month reporting cutoff is May 1, 2024; the newest history in evidence is April 2024. Its source status is 84, and its source delinquency date is November 1, 2023. The bank's proposal changes the effective status to 11 and explicitly clears that date while preserving November’s prior delinquency in its original history. The original record shows zero consecutive current months out of the three required. Cure therefore remains open. The next review needs May performance, first observable at the June 1 snapshot. All 3,178 selected rows meet the one-month offset between latest history month and reporting cutoff.

**What the forensic scorecard adds.** The effective date column scores **45** (all 3,178 values missing, zero distinct observed values). The source date column has 838 missing dates and scores **70**. The eleven-field dataset averages **92.27**, and the contract passes. The contract checks the record key, required review context and selected field formats. It deliberately leaves the two delinquency dates nullable. Only a join to the original review instruction or servicing flag distinguishes the three operations.

**Source and changes.** Revision `d09a27901841c4f98994ea6268d4e120a7ed754a`. The extractor projects named fields, renames the two date and two status fields to a common schema, appends the queue and reason-derived action category and retains the original row order within each queue. It verifies the identity and uniqueness of the union and the month offset. No new credit decisions or date clearances were generated. [Monthly cure-review CSV](https://github.com/andrew-goad/metro2-remediation-sandbox/blob/d09a27901841c4f98994ea6268d4e120a7ed754a/docs/downloads/Metro2_Manual_Review_25000.csv) · [Source-date exceptions CSV](https://github.com/andrew-goad/metro2-remediation-sandbox/blob/d09a27901841c4f98994ea6268d4e120a7ed754a/docs/downloads/Metro2_Field25_Source_Exceptions_25000.csv)

From this repository's root:

```powershell
python examples/portfolio/metro2/extract.py
python src/forensic_diagnostic_engine.py --input examples/portfolio/metro2/input.csv --contract examples/portfolio/metro2/contract.json --output runs/metro2-review
```

The first command checks the extract against the two pinned source CSVs. Use `--source PATH_TO_METRO2_CHECKOUT` to verify locally. The second runs offline with the bundled CSV and contract. Compare its JSON with `scorecard.json`.
