# Run your own forensic scorecard

Choose a reading depth in `site/index.html`: **1 minute** for a deliberate bad repair that invents apparent payoffs, **5 minutes** for the original/altered records and the check that rejects them, or **15 minutes** for the [executable negative-control trace](docs/FORENSIC_TRACE.md). These are suggested paths rather than timed comprehension results. The source extract remains unchanged; the local workbench, all saved cases and the full owned Python implementation remain available.

For an immediate result, extract the entire kit and open `site/index.html`. Select **Run your own forensic scorecard**. Start with an example, then load a local CSV. Inspect all fields, including ones that scored 100. Open a column to see how many entries are populated and which exact values appear most often. The browser performs its checks on your device. [Five questions to ask on a first read](docs/FIRST_READ.md)

For the Excel ledger, PowerPoint scorecard and field-specific rules, start in this folder and follow the [Python setup and run guide](docs/RUN_PROCEDURES.md). For a portfolio example, open **Portfolio scorecards** and start with the simulated merchant payoff case. Why does stress look better when the two portfolios fund different merchants? For a real-world example, open the storm-day flight study and decide which flights belong in an on-time headline. Both include source records and a runnable scorecard. [Portfolio collection](docs/PORTFOLIO_COVERAGE.md) · [Storm-day flights](examples/public_story/README.md)

| Question | Where to look |
| --- | --- |
| What can I learn from a field with no flags? | [Four-record walkthrough](docs/RUN_PROCEDURES.md#explore-four-records-by-hand) · [A first read of the merchant data](docs/FIRST_READ.md) |
| What makes a field lose points? | [Run procedures](docs/RUN_PROCEDURES.md) |
| Why might flagged data still be correct for a business decision? | [MSBF payoff comparison](examples/portfolio/msbf/README.md) · [Other portfolio cases](docs/PORTFOLIO_COVERAGE.md) · [Original teaching cases](docs/CASE_STUDIES.md) |
| What does this edition promise and how was it checked? | [Business requirements](docs/BUSINESS_REQUIREMENTS.md) · [Validation](docs/VALIDATION.md) |
| What changed since the original demonstration? | [Change log](CHANGELOG.md) · [Project history](docs/PROJECT_HISTORY.md) |
| What should be tested next? | [Product roadmap](docs/ROADMAP.md) |

In an extracted operator kit, `KIT_SHA256SUMS.txt` lists the SHA-256 of each delivered file. The release download includes a separate checksum for the entire ZIP.
