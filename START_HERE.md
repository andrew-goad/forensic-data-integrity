# Run your own forensic scorecard

For an immediate result, extract the entire kit and open `site/index.html`. Select **Run your own forensic scorecard**. Start with an example to see the rows behind a finding, then load a local CSV. The browser performs its checks on your device.

For the Excel ledger, PowerPoint scorecard and field-specific rules, start in this folder and follow the [Python setup and run guide](docs/RUN_PROCEDURES.md). For a portfolio example, open **Portfolio scorecards** and start with the simulated merchant payoff case. Why does stress look better when the two portfolios fund different merchants? For a real-world example, open the storm-day flight study and decide which flights belong in an on-time headline. Both include source records and a runnable scorecard. [Portfolio collection](docs/PORTFOLIO_COVERAGE.md) · [Storm-day flights](examples/public_story/README.md)

| Question | Where to look |
| --- | --- |
| What makes a field lose points? | [Run procedures](docs/RUN_PROCEDURES.md) |
| Why might flagged data still be correct for a business decision? | [MSBF payoff comparison](examples/portfolio/msbf/README.md) · [Other portfolio cases](docs/PORTFOLIO_COVERAGE.md) · [Original teaching cases](docs/CASE_STUDIES.md) |
| What does this edition promise and how was it checked? | [Business requirements](docs/BUSINESS_REQUIREMENTS.md) · [Validation](docs/VALIDATION.md) |
| What changed since the original demonstration? | [Change log](CHANGELOG.md) · [Project history](docs/PROJECT_HISTORY.md) |
| What should be tested next? | [Product roadmap](docs/ROADMAP.md) |

In an extracted operator kit, `KIT_SHA256SUMS.txt` lists the SHA-256 of each delivered file. The release download includes a separate checksum for the entire ZIP.
