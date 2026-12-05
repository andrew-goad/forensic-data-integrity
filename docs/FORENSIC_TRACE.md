# Reproduce a repair that should fail

This is the 15-minute reading path for an engineer or data scientist. The time is a suggested depth, not a measured completion result. The example uses an existing public five-field extract, retained code and recorded simulation outputs. It creates no new lending campaign.

## Start with a deliberate negative control

Would the checks stop a repair that improves completeness but invents a business outcome? In a copy of the existing public extract, replace both blank Stress amounts with `0.00`. This changes **2,332 records / 4,664 cells** in memory. It is an intentionally bad transformation, not an observed corruption in the original simulation. No source file is rewritten.

| Evidence | Original source | Deliberate zero-fill copy |
| --- | ---: | ---: |
| Unchanged browser core's profile score | 88 | 100 |
| Declared key and format contract | Passed | Passed |
| Populated Stress principal / receivable pairs | 1,005 | 3,337 |
| Governed Stress booking count | 1,005 | 1,005 |
| Observed principals that are not positive | 0 | 2,332 |
| Zero balances, whether financed or not | 962 | 3,294 |
| Payoffs supported by positive principal | 962 | 962 |
| Source-purpose check | Passed | Rejected |

The [computed receipt](../examples/portfolio/msbf/negative_control_proof.json) contains the exact source identities, both browser-core results and the independently implemented source-purpose checks. The copied zero balances obey the decimal pattern, and paired nullness is still consistent, so those narrower checks do not catch the bad repair. Positive financing and reconciliation to the governed funding count do.

Run from the full checkout or teaching kit with Python 3.12+ and Node:

```sh
python -B examples/portfolio/msbf/negative_control.py
node examples/portfolio/msbf/verify_negative_control.js
```

The first command uses only Python's standard library and the retained inputs. The second uses the unchanged browser scoring core under Node. Both must report the same derived-byte hash and 2,332 changed records. Neither invokes the lending simulation or Python report-writing engine. Native browser navigation, printing and the Python report engine are distinct qualifications. Inspect the [purpose source](../examples/portfolio/msbf/negative_control.py) and [browser-core execution source](../examples/portfolio/msbf/verify_negative_control.js). To regenerate or verify the combined receipt, use `python -B release/prepare_negative_control.py --write` or omit `--write` for comparison only.

## After rejecting the repair, choose the reporting population

A portfolio manager wants to compare payoff by day 120. Each scenario's funded portfolio gives Baseline **3,161 / 3,337 (94.73%)** and Stress **962 / 1,005 (95.72%)**. Restricting both scenarios to the same 1,005 funded identities gives Baseline **969 / 1,005 (96.42%)** and Stress **962 / 1,005 (95.72%)**.

The Stress-minus-Baseline difference changes from **+1.00 percentage points** to **−0.70 percentage points**, calculated from unrounded rates. Both calculations describe their stated populations. Neither establishes a causal effect: matching identities does not hold principal, financing terms or scenario exposure constant.

## 1. Fix the source and record grain

- Input: [`examples/portfolio/msbf/input.csv`](../examples/portfolio/msbf/input.csv), one row per merchant funded in either scenario, **3,337 unique keys and five fields**.
- Source study: **25,000 synthetic applicants**; **21,663** have no financing in either scenario and are outside this extract.
- Upstream: Andrew's MSBF commit `d89a9ae1d0ecb3aaa655862e7e343532e33c773d`, `research-site/evidence/funded_paths_25000.csv`.
- Input SHA-256: `cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f`.
- The paired [cohort totals](../examples/portfolio/msbf/cohort_counts.csv) have SHA-256 `c808eae6a5c2da1dbe703009ef3444284574da786e0b83aa2570d94bbe158a9c`.

These are existing published files, not a new collection assembled from private CDS/MSBF records. Preserve the [source license and attribution](../examples/portfolio/msbf/SOURCE_LICENSE.txt).

## 2. Read the field and its companion

| Field | Meaning in this extract | Required relationship for this recount |
| --- | --- | --- |
| `merchant_key` | One synthetic merchant identity | Present, unique, `M` followed by six digits |
| `baseline_principal_usd` | Amount financed in Baseline, USD | A populated principal is positive and has a day-120 receivable |
| `baseline_day120_receivable_usd` | Contractual amount still owed at day 120, USD | Populated and nonnegative when Baseline funded; zero records payoff |
| `recession_energy_principal_usd` | Amount financed in Stress, USD | A blank pair records no financing; populated principal is positive |
| `recession_energy_day120_receivable_usd` | Contractual amount still owed at day 120 under Stress, USD | Count a payoff only when funded and the observed balance is exactly zero |

Data record **1**, `M000006`, has Baseline principal **$5,000.00**, Baseline receivable **$0.00**, and two blank Stress fields. It contributes no Stress loan to either the denominator or payoff numerator.

Data record **668**, `M005143`, has **$2,500.00** principal in each scenario, Baseline receivable **$0.00** and Stress receivable **$64.47**. It belongs in both funded denominators and only the Baseline payoff numerator. Record numbers start after the header. [Inspect the two records](../site/collection/msbf/evidence.html#trace).

## 3. Know what each check establishes

| Layer | Implemented evidence | What remains a review question |
| --- | --- | --- |
| Profile | [`src/forensic_diagnostic_engine.py`](../src/forensic_diagnostic_engine.py) checks missingness, width, concentration and variation | A pattern flag does not determine whether the value is wrong or should be changed |
| Declared field contract | [`contract.json`](../examples/portfolio/msbf/contract.json) requires the key, checks uniqueness and observed value formats; width checks apply to the key | This contract does not choose the funded population or verify a causal comparison |
| Source/relationship reconciliation | [`reproduce.py`](../examples/portfolio/msbf/reproduce.py) verifies fixed file hashes, paired availability, positive principal, nonnegative balances, authorization totals and matched cells | Source interpretations and simulation assumptions still bound the result |
| Reporting conclusion | State day 120, numerator, denominator, scenario and source identity together | The analyst must choose the population that answers the actual question |

The two Stress columns each have **2,332 missing values out of 3,337**, above the configured **20%** missingness threshold. Each loses **30 points**. The other three fields score 100, so `(100 + 100 + 100 + 70 + 70) / 5 = 88.00`. The contract passes because it requires only the key and checks the form of observed monetary values. Those two results are compatible.

The executed negative control fills every Stress blank with zero. Its **100** profile and **Passed** declared contract do not validate the invented outcome. The source-purpose checks reject its zero principals and funding-count mismatch. They still recover **962** payoff records with a positive financed principal.

## 4. Reproduce the recorded comparison offline

From the repository or extracted teaching-kit root, use Python 3.12:

```sh
python -B examples/portfolio/msbf/reproduce.py
```

This standard-library command checks the two input hashes and recalculates the saved figures. Expected results include:

| Output | Expected value |
| --- | ---:|
| Funded union | 3,337 |
| Missing Stress pairs | 2,332 |
| Funded in both scenarios | 1,005 |
| Matched Baseline / Stress payoffs | 969 / 962 |
| Both paid / Baseline only / Stress only / neither | 960 / 9 / 2 / 34 |
| Saved profile score | 88.00 |

The script uses `Decimal` for monetary tests. It treats a blank as absent and `0.00` as an observed value. Its source includes the exact paired-state checks. Optional `--upstream` retrieves the named public source revision and compares bytes; it requires network access and is separate from the offline recount.

## 5. Inspect the implementation and reproduce the scorecard separately

The complete owned Python source is in [`src/`](../src/forensic_diagnostic_engine.py); the browser counterpart is [`site/scorecard-core.js`](../site/scorecard-core.js). The [run procedures](RUN_PROCEDURES.md) explain environment setup, missing-value conventions, custom contracts and output interpretation. The new teaching kit also carries the [release/build procedures](../release/REBUILD.md) and source.

After installing the declared dependencies, this command writes JSON, the Excel ledger and PowerPoint scorecard to a new folder:

```sh
python -B src/forensic_diagnostic_engine.py --input examples/portfolio/msbf/input.csv --contract examples/portfolio/msbf/contract.json --output runs/msbf-review
```

Use a fresh destination. Reading this instruction or executing the standard-library recount above does not qualify a fresh report-generation run. The dated validation records identify what was actually executed.

[`tests/test_engine.py`](../tests/test_engine.py) includes exact threshold boundaries, custom missing markers, same-width format errors, unique/composite keys, output identities and preservation of an existing output directory. [`validation/check_browser_parity.py`](../validation/check_browser_parity.py) compares declared Python and JavaScript behavior; [`validation/check_workbench_switches.py`](../validation/check_workbench_switches.py) checks the actual screen when the input changes. The [validation record](VALIDATION.md) retains their environments and limits.

For a compact business-rule counterexample, open the CDS worked example in the local workbench and select **Try a duplicate row**. The deliberately copied offer adds **$12,601.65** to a naive proposed-principal total. The profile remains **94.00**, while the key check identifies records **1 and 1,409**. The original input remains unchanged. [Original case and replay](CASE_STUDIES.md).

## What to carry into a decision meeting

Bring the question, source identity, record grain, field definitions, declared rule, affected record numbers and the chosen numerator/denominator. Keep a data owner's interpretation and an unexecuted test visibly separate from measured results. Full working chats are excluded from this edition; the selected attributed AI-collaboration account and the owned code remain available under the [disclosure policy](../PUBLIC_DISCLOSURE_POLICY.md).
