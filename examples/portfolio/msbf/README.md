# Can the funded portfolios be compared directly?

A portfolio manager compares modeled day-120 payoff under Baseline and Recession Energy, two scenarios applied to the same 25,000 synthetic applicants. In the stress scenario 95.72% of funded merchants paid off, compared with 94.73% in Baseline. Did the same merchants fare better under stress?

The five-field scorecard gives the input **88.00 out of 100**. Two fields, stress principal and stress day-120 receivable, are blank for the same 2,332 of 3,337 merchants. The original study includes a merchant when **either** scenario funds them. A blank pair means stress issued no financing. An explicit $0.00 balance records a funded account reaching payoff. The supplied contract checks key uniqueness and the shape of observed monetary fields. Its **Passed** status is consistent with both missingness warnings. The 100-point hypothetical scenario assumes the density deductions clear. Filling those blanks would damage this analysis.

| Denominator | Baseline paid / funded | Stress paid / funded | Stress minus Baseline |
| --- | ---: | ---: | ---: |
| Each scenario’s funded portfolio | 3,161 / 3,337 (94.73%) | 962 / 1,005 (95.72%) | +1.00 percentage point |
| The same merchants funded twice | 969 / 1,005 (96.42%) | 962 / 1,005 (95.72%) | −0.70 percentage points |

Differences use unrounded rates. Among the 1,005 merchants eligible for a paired payoff comparison, 960 paid off in both scenarios, nine only in Baseline, two only under stress, and 34 in neither. M005143 received $2,500 in both scenarios. On day 120 its Baseline balance was zero and its stress balance was $64.47. By contrast, M000006 received $5,000 under Baseline and no financing under stress. Counting its two fields as zero would invent a stress payoff. Blanket zero-filling would give 3,294 apparent stress payoffs despite only 1,005 funded accounts.

**Decision.** Report each portfolio’s payoff rate when describing the simulated book. Use the matched group when comparing performance on the same simulated merchants. Changes in financing terms and simulated sales can both contribute to the observed paired difference. This replay uses synthetic scenarios and supplies no causal estimate for actual merchants.

[Try the two-record reveal in the scorecard](../../../site/collection/msbf/evidence.html#two-merchants).

## Source and reproduction

The two CSVs are complete files from Andrew’s public MSBF repository at commit `d89a9ae1d0ecb3aaa655862e7e343532e33c773d`. `input.csv` is a byte-identical copy of `funded_paths_25000.csv`. `cohort_counts.csv` is a byte-identical copy of `decision_counts.csv`. The recount selects the rows labeled 25,000 and sums the governed outcomes and funding authorizations by scenario. The program calculates the payoff table from the unique paired merchant IDs. The two published tables agree on the 3,337 Baseline authorizations (2,815 as requested and 522 counteroffers) and 1,005 stress authorizations (862 and 143). The other 21,663 applicants received financing under neither scenario and are outside this funded-path extract.

| Source file | SHA-256 |
| --- | --- |
| [Funded paths](https://github.com/andrew-goad/merchant-sales-based-financing-strategy-simulator/blob/d89a9ae1d0ecb3aaa655862e7e343532e33c773d/research-site/evidence/funded_paths_25000.csv) | `cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f` |
| [Cohort decision totals](https://github.com/andrew-goad/merchant-sales-based-financing-strategy-simulator/blob/d89a9ae1d0ecb3aaa655862e7e343532e33c773d/research-site/evidence/decision_counts.csv) | `c808eae6a5c2da1dbe703009ef3444284574da786e0b83aa2570d94bbe158a9c` |

From the scorecard project root run `python -B examples/portfolio/msbf/reproduce.py` for an offline recount. Add `--upstream` to check both source files against the pinned revision and `--scorecard` to generate a fresh scorecard and verify it against the saved JSON. To obtain all three reports, run `python -B src/forensic_diagnostic_engine.py --input examples/portfolio/msbf/input.csv --contract examples/portfolio/msbf/contract.json --output msbf-audit` with a new output folder. [Publisher’s study definitions](https://github.com/andrew-goad/merchant-sales-based-financing-strategy-simulator/blob/d89a9ae1d0ecb3aaa655862e7e343532e33c773d/research-site/evidence/STUDY_SOURCES.md) · [Retained source license](SOURCE_LICENSE.txt)
