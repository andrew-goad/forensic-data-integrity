# When the fourth week is both a deadline and a success

A buyer tracks the national average 30-year mortgage rate and wants to see a fall of at least a quarter percentage point within the next four weekly releases. Suppose the study records a waiting time of four. Did the target arrive? In this file, **six starting weeks first reached the target on release four**. Another **177** used the same waiting time but ended without a crossing. Counting all 183 four-release waits as failures would lose six of the study’s 26 observed target hits.

| Releases observed | Reached the target | Window ended without a crossing |
| ---: | ---: | ---: |
| 1 | 3 | 0 |
| 2 | 9 | 0 |
| 3 | 8 | 0 |
| 4 | 6 | 177 |
| **Total** | **26** | **177** |

On September 5, 2024, the national average was 6.35%. The September 19 release reported 6.09%, reaching the first buyer’s target in two releases. September 19 was also a new starting point. The 5.84% target for that second buyer never appeared in the next four releases. These examples refer to weekly national averages. Individual loan quotes and realized borrowing costs depend on the lender and the borrower. [Andrew’s dated replay and source notes](https://github.com/andrew-goad/survival-strategy-framework/blob/e653f638d271336f00e9659f411095eb0c432015/labs/mortgage_lock/README.md) · [Freddie Mac survey](https://www.freddiemac.com/pmms)

## What the scorecard can establish

The score is **100**, and the supplied owner contract passes. All 203 rows have the required fields, each origin is unique, flags belong to their allowed values and durations run from one through four releases. Date fields have the expected text shape. A separate replay parses the dates and checks the saved fourth release against the dated weekly calendar. Durations count **published releases**. Holidays can move a release away from its customary weekday.

For a specific negative test, the replay changes only the second buyer’s saved duration from four to three in memory, leaving its event flag at zero. The profile still scores 100 and the generic contract passes: each individual field still holds an allowed value. The separate domain rule catches that row because a completed four-release window without a crossing must retain all four observations. This is a deliberately changed copy of a genuine historical summary.

## Which records could train the next year’s forecast?

The portfolio uses the fourth-release date as its conservative test for completed training labels. At January 1, 2026, **160** starts predate the cutoff but only **156** have their fourth release before it. The four windows starting December 11, 18, 24 and 31, 2025, are still open by that definition. Adding them to a completed-window training table based on start date alone would use future follow-up. A held-out forecasting result requires separate model evaluation.

## Data and reproduction

The seven-field CSV retains the exact bytes and row order of the 203 derived origin records published by the Survival Strategy Framework. Each row represents a **mortgage release date used as a decision week**, with a four-release follow-up window. The rate data underlying the original study came from Freddie Mac’s survey and the Federal Reserve's Treasury series. This kit distributes the study’s derived starts. It does not ship the underlying mortgage or Treasury rate series. Sources note the sample window and measurement timing. [Pinned input](https://github.com/andrew-goad/survival-strategy-framework/blob/e653f638d271336f00e9659f411095eb0c432015/labs/mortgage_lock/origins.csv) · [Mortgage series metadata](https://fred.stlouisfed.org/series/MORTGAGE30US) · [Treasury series metadata](https://fred.stlouisfed.org/series/DGS10)

From the Forensic Data Integrity project or extracted kit root after installing its requirements, run:

```powershell
python src/forensic_diagnostic_engine.py --input examples/portfolio/mortgage/input.csv --contract examples/portfolio/mortgage/contract.json --output runs/mortgage
python examples/portfolio/mortgage/reproduce.py
```

The first command creates JSON, XLSX and PPTX reports. The second reconciles the frozen file, reported counts, saved scorecard, cutoff and controlled error. It runs offline. To compare against the exact source, add `--upstream PATH/TO/labs/mortgage_lock/origins.csv` to the second command. [Input](input.csv) · [Contract](contract.json) · [Scorecard](scorecard.json)
