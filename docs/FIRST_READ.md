# Get to know an unfamiliar file

Start with a question the file is meant to answer. Then see what one row, one field and one recorded value mean. This is useful even when every field passes its checks.

| Ask | Look in the file | Check with its producer or documentation |
| --- | --- | --- |
| What does one row represent? | Count rows and distinct identifiers. Inspect repeated identifiers before combining records. | One merchant, one financing scenario, one game, and one product within a recall event are different units. An identifier that happens to be unique today can repeat tomorrow. |
| Which values actually occur? | Open a field and inspect its common values, including their counts. Compare the leading value with all observed records in that field. | Confirm units, codes and rounding. A single station code can be correct in a one-station extract. A value that looks numeric may be an identifier with meaningful leading zeroes. |
| When is a blank expected? | Count empty cells separately from recognized placeholders. Look for the outcome or eligibility field that describes which records could carry a value. | Confirm whether the empty entry means inapplicable, unobserved or an outstanding source exception. Check before filling, deleting or grouping it. |
| Who belongs in my calculation? | Write down the numerator, denominator and any cutoffs. Try the same calculation on a comparable group. | A loan can only pay off after it was funded. A weekly deadline can be the date of either a successful event or a timeout. |
| What is still unknown? | Keep an example record number and the relevant companion fields. Trace a promising or unusual pattern to its original row. | Ask the question the file cannot answer on its own. A relationship in a simulated portfolio or a public reporting file does not establish why a person acted. |

## Try it on the merchant study

1. Open **Portfolio scorecards** and choose **Did more merchants pay off under stress?**. The input is one row per synthetic merchant funded in either scenario. It covers 3,337 of the 25,000 applicants.
2. Choose **Explore these records**. Inspect the Baseline and stress day-120 receivables. A recorded zero is a populated balance. A blank has no balance value. Check the count over observed balances and the count over all records.
3. Open the merchant key even though it is unflagged. All 3,337 values occur once in this file. Its declared business key and the project’s documentation explain why that matters.
4. Pair each receivable with the matching scenario’s financing amount. The 2,332 missing stress balances fall on the 2,332 merchants who received no stress financing. Among the 1,005 financed in both scenarios, the payoff counts are 969 Baseline and 962 stress.
5. Record the conclusion you can support. Payoff looks slightly higher under stress when using each scenario’s own funded group. For the comparable merchants it looks lower. The source describes simulated financing and outcomes; the composition and terms can change with policy.

The site’s local field explorer can show actual submitted values on request. Treat those displayed values as part of the original file when sharing your screen. The downloadable scorecard records useful counts, field names and example row positions. [Exact portfolio coverage](PORTFOLIO_COVERAGE.md) · [Operator procedures](RUN_PROCEDURES.md)
