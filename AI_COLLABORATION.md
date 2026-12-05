# When does filling a blank invent a payoff?

This is a curated account with selected, attributed quotations. Full working conversations are excluded from this public-edition proposal. The owned implementation, tests and run procedures remain available for inspection and reproduction.

In Andrew Goad’s merchant financing simulation, 2,332 merchants had a blank balance under stress. Should an analyst enter zero? The Forensic Data Integrity scorecard flagged the blanks. The financing records showed that these merchants had never received a stress advance. Entering zero would count each of them as having paid one off. [Inspect the merchant study and rerun the count](examples/portfolio/msbf/README.md)

## Decide what one unfamiliar table can tell you

On March 20, 2026, Andrew asked Gemini, “How will you know columns with unexpected variety of values?” Gemini suggested measuring the share of distinct values. An ID, though, can legitimately differ on every row. When the design drifted toward comparing versions, Andrew called the tool “an initial data interviewer” and asked Gemini to return to one table. Gemini revised the job aid. Andrew then asked for adjustable warning thresholds and explanations of their defaults. [Original design history](docs/PROJECT_HISTORY.md)

## Check whether `None` is an answer

That morning, ChatGPT warned that the word `None` could be a valid answer. Its afternoon draft nevertheless included `none` among the missing-value markers. Andrew asked Gemini to review the code for logic errors. Gemini showed the problem with four risk responses, High, Medium, Low and None. Andrew took that finding back to ChatGPT, which returned revised code with `none` removed.

The released Python scorecard includes `none` by default. An analyst who knows the questionnaire can give the runner a replacement list of missing-value markers in its JSON settings file. The list applies across the input file. A physically empty cell still counts as missing.

| Settings for those four risk responses | Answers counted | Missing |
| --- | ---: | ---: |
| Default list, including `none` | 3 | 1 |
| Same list with `none` removed | 4 | 0 |

[How to set the list](docs/RUN_PROCEDURES.md) · [Python implementation](src/forensic_diagnostic_engine.py) · [Tests for missing values](tests/test_engine.py)

## Count only the merchants who received financing

During the portfolio build, Andrew asked, “What can the data itself tell us about itself.” He asked to try the scorecard on his financing simulation. Of 25,000 synthetic applicants, 3,337 received financing in at least one scenario. The financed portfolios had different mixes of merchants. Comparing the same 1,005 financed identities removes that membership difference, while their financing terms can still differ. Of those 1,005, 969 paid off by day 120 under Baseline and 962 under stress. This is a descriptive comparison, not a causal estimate. [Business requirements](docs/BUSINESS_REQUIREMENTS.md)

## Look at the rows still on the screen

Before publication, Andrew brought an independent audit back to the build discussion. The reviewer pasted one dataset, scored a second and reopened the paste panel. The score belonged to the second dataset, but the screen showed rows from the first. The repair clears the old draft when the source changes and keeps a failed paste editable. A browser test inspects both the screen and the saved result. Andrew approved publication after the independent recheck. [Validation record](docs/VALIDATION.md#switching-datasets-in-the-workbench--br-12) · [Browser regression](validation/check_workbench_switches.py)

*Sources.* The design and code exchanges come from the March 20 Gemini activity and ChatGPT’s *Code Review Feedback*. The portfolio question and publication decision come from the later owner-supplied build discussion. Independent audits documented the browser defect and its recheck.
