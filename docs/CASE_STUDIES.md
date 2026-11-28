# What a flagged field means in practice

For a first look at an unfamiliar file, start with the row, the distribution and what is missing. [Five questions to ask of the data](FIRST_READ.md). For the six cross-project exhibits see [Portfolio coverage](PORTFOLIO_COVERAGE.md).

The same first move works in both studies. Read the field that raised the flag alongside the field that gives it meaning. For a lender, that second field is the offer decision. For a weather analyst, it is the observer’s measurement flag.

## Lending · What was the average offer?

An analyst wants to describe the offers a credit strategy would have made. In Andrew’s published Baseline study, the scorecard gives five fields **94.00 out of 100**. Only the proposed-amount field raises a profile warning. It is blank on 416 of 1,408 applications. Follow one such application, APP-00001983, and the decision explains why. Manual review produced no amount at this stage. A declined application, APP-00001751, carries an explicit zero. The file is a decision-path-stratified sample of **synthetic** applications. Its averages describe this sample. [Published CDS source](https://github.com/andrew-goad/credit_decisioning_strategy/tree/ebd2b8e57f26d5ecc879690c1f513e347ce013dc)

| Recorded route | Applications | Amount captured |
| --- | ---: | --- |
| Approved as requested | 180 | A positive proposed offer |
| Counteroffer | 241 | A positive proposed offer |
| Manual review | 416 | Blank |
| Declined | 571 | Zero |
| **Total** | **1,408** | **$39,369,762.23 across 421 offers** |

| Calculation | Denominator | Result | What the number describes |
| --- | ---: | ---: | --- |
| Select records with the simulated offer flag | 421 | **$93,514.87** | Proposed dollars per offer. Use this for the question above. |
| Average every populated amount | 992 | $39,687.26 | Dollars per populated amount, including 571 declines. |
| Replace blanks with zero and average every record | 1,408 | $27,961.48 | Proposed dollars per sampled decision. State that denominator if this is the question. |

The total dollars agree across all three calculations. The definitions change which rows contribute to the average. Preserve the 416 blanks when preparing the source extract. Reconcile positive offers, decline zeros and manual-review blanks by route. Here all rows agree with their recorded offer flags. The included contract also checks distinct application IDs, required attributes and allowed codes. The detailed conditional amount reconciliation lives in the case replay. [Source rows](../examples/cds_offers/input.csv) · [Contract](../examples/cds_offers/contract.json) · [Scorecard](../examples/cds_offers/scorecard.json) · [Recount](../examples/cds_offers/evidence.json)

**Controlled test.** Append a second copy of APP-00000284, an auto-loan approval for $12,601.65. A simple sum now reports $39,382,363.88. The average column score still reads **94.00**. The contract changes from **Passed** to **Review** and identifies both record numbers, 1 and 1,409. Match the two occurrences to the source before calculating total exposure. The bundled source has exactly one occurrence.

## Weather · How many days had precipitation in New York’s driest month?

At the Central Park station in October 2024, **30 of 31 numeric readings are zero**. Only October 29 reports a positive daily amount, 0.3 mm. But two other days carry the observer’s `T` flag for trace precipitation. A count of positive amounts alone misses them. The National Weather Service lists October 2024 as Central Park’s driest month with 0.01 inches. The raw station series uses tenths of a millimetre. [NOAA field definitions](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) · [National Weather Service record](https://www.weather.gov/media/okx/Climate/CentralPark/extremes.pdf)

| October observation | Days | Why it matters |
| --- | ---: | --- |
| Positive daily amount | 1 | October 29 is the only day with measurable precipitation. |
| Zero numeric reading and `T` flag | 2 | October 9 and 24 recorded trace precipitation. |
| Zero numeric reading and blank measurement flag | 28 | No precipitation was recorded for these days. |
| **Any recorded precipitation** | **3** | **One measurable day plus two trace days.** |

The four-field scorecard reads **67.50 out of 100** and the configured contract passes. The measurement flag is blank on 29 days because no measurement note applies. The quality flag is blank on all 31 days because the observations did not fail a GHCN quality check. Both fields attract a generic missingness warning. Filling the blanks with invented observations or dropping the flag field would make the table harder to interpret. Preserve the two flag columns. Count trace and measurable days separately when that distinction matters. A lower profile score here gives the analyst a reason to consult the codebook.

The case contains one station-month from NOAA/NCEI’s GHCN–Daily collection, station `USW00094728`. Record identification is deterministic. The input table expands the selected 269-character `PRCP` record into 31 observations and projects four fields. The original flags remain in the stored source line. The frozen line lets a reader reproduce the result when later years are added to the live station file. The public-domain U.S. weather observations are credited to NOAA. The scorecard and interpretation are Andrew’s portfolio analysis. [Raw record](../examples/central_park/precipitation.dly) · [Station download](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00094728.dly) · [Dataset citation](https://doi.org/10.7289/V5D21VHZ) · [NCEI data policy](https://www.ncei.noaa.gov/archive)

[Daily rows](../examples/central_park/input.csv) · [Contract](../examples/central_park/contract.json) · [Scorecard](../examples/central_park/scorecard.json) · [Recount](../examples/central_park/evidence.json)

## The original 100-row demonstration

Andrew’s original six-column fixture includes an account code, IDs, status, a legacy field and a constant amount. In the legacy field, 30 empty entries and 10 literal `None` placeholders account for **40 missing observations out of 100**. The other 60 all hold `A`. A field called `Clean_Field` contains the same numeric value on every row. Its name alone cannot establish its usefulness for a model.

Run the native demonstration with `--demo` or load the CSV and its supplied format settings to reproduce **72.50** and the **81.67** hypothetical remediation score. CSV input preserves values as text. The small profile limits width checks to the original text columns so the printed lengths of numeric IDs do not introduce an extra deduction. This example configures no business key or required-field rule. [Original fixture in the historical source](https://github.com/andrew-goad/forensic-data-integrity/blob/6654869c244e74eaaad9794e3130c6151b9882a2/src/forensic_diagnostic_engine.py) · [CSV](../examples/original/input.csv) · [Format settings](../examples/original/contract.json) · [Result](../examples/original/scorecard.json)

## Repeat the checks

From the project root, use fresh output paths. The first command independently recounts the bundled rows without the reporting dependencies. Add `--scorecards` after installing the project requirements to run all three scorecards and the duplicate control. Add `--upstream` to fetch both source datasets and match the extracts to their original records.

```powershell
python -B examples/reproduce.py --verify
python -B examples/reproduce.py --verify --scorecards
python -B examples/reproduce.py --verify --upstream
python -B src/forensic_diagnostic_engine.py --input examples/cds_offers/input.csv --contract examples/cds_offers/contract.json --output cds-scorecard
python -B src/forensic_diagnostic_engine.py --input examples/central_park/input.csv --contract examples/central_park/contract.json --output central-park-scorecard
python -B examples/reproduce.py --duplicate-copy cds-duplicated.csv
python -B src/forensic_diagnostic_engine.py --input cds-duplicated.csv --contract examples/cds_offers/contract.json --output cds-duplicate-review
```

The CDS projection retains five original fields, original row order, empty strings and zeroes for the complete 1,408-row M2-01 published sample. Its evidence file pins both the raw upstream file and the smaller scorecard input. The NOAA evidence pins the selected original record because the station file is updated over time. Both extracts matched the upstream sources during preparation. The two saved case counts can be verified entirely offline. [Reproduction source](../examples/reproduce.py) · [Pinned CDS input](https://raw.githubusercontent.com/andrew-goad/credit_decisioning_strategy/ebd2b8e57f26d5ecc879690c1f513e347ce013dc/Module_2_Credit_Policy_Strategy_%26_Decision_Outcome_Simulation_Engine/v1.0/outputs/module2_credit_policy_strategy_decision_outcome_simulation_engine_v1.0_OUTPUT_RANDOM_SAMPLE_strategy_decisions_m2_01.csv)
