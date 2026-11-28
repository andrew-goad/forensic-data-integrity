# The offense never got the ball back

**Should a missing return-play label disqualify a fourth down from the denominator?** In the Survival Strategy Framework’s real NFL study, an empty return type means the kicking team never took a qualifying offensive snap on a later regulation possession. The field remains empty for a known outcome. The remaining time is recorded as `-1`.

We selected all held-out field-goal attempts in seasons 2020–25 with the possession team down one to eight points and between one and 300 seconds left. The study’s original fourth-quarter qualification and exclusions apply. The table contains 170 decisions in 155 games. Two decisions in the same game each retain their own record and clock.

| What happened after the field-goal decision? | Decisions |
| --- | ---: |
| No qualifying snap on a later regulation possession | 101 |
| First later snap left 0–59 seconds | 33 |
| First later snap left at least 60 seconds | 36 |

The unconditional outcome rate is **36/170 (21.2%)**. Restricting analysis to the 69 kicks with a later qualifying snap yields **36/69 (52.2%)**. Each rate answers a different question. Dropping rows with a blank `return_type` would silently substitute the second one for the first. In the NFC Championship Game recorded as `2020_20_TB_GB`, play `3728`, Green Bay kicked with 129 seconds left. Its offense never returned to take a qualifying snap. The whistle closed this opportunity. Censoring it as a still-open opportunity or filling in a play type would change the outcome definition.

**What the forensic scorecard adds.** It finds 101 missing return types and scores that field 70. The nine-field dataset averages **96.67**. The contract passes because it requires complete decision keys, clocks and endpoint flags, while allowing the conditional play type to be blank. The independent source-extraction check additionally compares return-play, return-drive, return clock and both flags on every selected record. The hypothetical score of 100 if the missingness penalty cleared does not justify filling these values. Source play labels and future return times are outcomes for this case; at decision time only pre-snap information is available. This is a descriptive recount of executed calls. The ledger contains no observed result for the unchosen alternative.

**Source and changes.** Study revision `e653f638d271336f00e9659f411095eb0c432015`, frozen `decisions.csv` (6,012 decisions) SHA-256 `abe263c6ff02d43fb5118421835e265a78ebd6605279f01c56fbfb1fcc4dcb40`. This derivative selects a defined later-game subset and nine existing fields, preserving source order and values. Attribution: Andrew Goad’s derived fourth-down cohort, from nflverse/nflfastR play-by-play, CC BY 4.0. The source study records the raw files, digests, clock and event logic. [Pinned study and worked plays](https://github.com/andrew-goad/survival-strategy-framework/tree/e653f638d271336f00e9659f411095eb0c432015/labs/fourth_down) · [Upstream play-by-play](https://github.com/nflverse/nflverse-data/releases/tag/pbp) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

From this repository's root:

```powershell
python examples/portfolio/survival/extract.py
python src/forensic_diagnostic_engine.py --input examples/portfolio/survival/input.csv --contract examples/portfolio/survival/contract.json --output runs/nfl-fourth-down
```

The first command checks the frozen extract against the pinned source. Use `--source PATH_TO_SURVIVAL_CHECKOUT` to verify locally. The second runs offline with the bundled CSV and contract. Compare the JSON with `scorecard.json`.
