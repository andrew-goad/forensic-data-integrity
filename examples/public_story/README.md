# The storm-day flights a delay dashboard loses

An airport operations team is writing its briefing for Friday, February 8, 2013. A dashboard says half the flights were on time. Should that number go in the passenger update?

On the first day of the Northeast blizzard, reporting carriers scheduled **930 domestic flights** out of Newark, JFK and LaGuardia. BTS recorded a standard arrival delay for **455**. Of those, **232** reached their gates less than 15 minutes late. This produces the dashboard's **51.0%**. Those same 232 flights represent **24.9%** of the whole schedule. A *regular arrival* here means a flight with the ordinary BTS arrival-delay measure. BTS records information about diversions separately. [BTS table and coverage](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D&gnoyr_VQ=FGJ) · [BTS field definitions](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) · [National Weather Service storm record](https://www.weather.gov/okx/storm02092013)

| Scheduled departure, local time | Scheduled | On time | At least 15 minutes late | Canceled | Diverted | On time among measured arrivals | On-time regular arrivals among scheduled flights |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before noon | 371 | 182 | 150 | 38 | 1 | 54.8% | 49.1% |
| Noon or later | 559 | 50 | 73 | 436 | 0 | 40.7% | 8.9% |
| All day | 930 | 232 | 223 | 474 | 1 | 51.0% | 24.9% |

**What to tell travelers.** Publish all four outcomes with the 930-flight denominator. The gap was particularly large from noon onward: 436 of the 559 flights scheduled to leave were canceled. Among all 474 cancellations that day, reporting carriers attributed 465 to weather. These are flight counts, so this table cannot establish how many passengers were stranded. An arrival-delay value of exactly 15 minutes counts as late. [BTS definition](https://www.bts.gov/archive/publications/transportation_statistics_annual_report/2013/table5_2) · [BTS technical directive and cancellation categories](https://www.bts.gov/topics/airlines-and-airports/number-19-technical-directive-time-reporting-effective-jan-1-2010)

## Replay the same CSV two ways

Use the flight field rules for a score of 91.11. Upload the CSV alone for a default score of 85.56. The default also flags varying widths in flight numbers and arrival delays. The flight rules check widths only for origin, destination and scheduled departure time. [Download the nine fields](input.csv) · [Inspect the flight rules](contract.json)

## What the scorecard found

The nine fields scored **91.11 out of 100**. The contract passed its required-field, key and format checks. The ledger nevertheless flags **475 missing arrival delays**. The cancellation and diversion flags account for every blank. The opposite pattern appears in the reason field: all 474 canceled flights have a reason, and all 456 other flights leave it blank. The diversion indicator also triggered the dominance check because 929 flights carried zero. Each warning points to a real pattern with a clear business explanation.

Dropping rows with missing delay produces the 51.0% headline. Filling those blanks with zero would count 707 flights as on time, including the 474 cancellations. The one diverted flight makes the distinction tangible. It was scheduled to leave Newark for Phoenix at 8 a.m. It landed at Indianapolis and eventually reached Phoenix 111 minutes late. Its regular arrival delay is blank, but BTS's separate diverted-arrival fields preserve the outcome. Keep the source blanks. The scorecard's 97.78 hypothetical score assumes selected warning deductions could be removed; it supplies no reason to change a single flight record.

## Verify the source and run the case

The included CSV contains nine selected fields from every qualifying row in the February 2013 BTS archive. It excludes aircraft tail numbers. The service date is fixed for this slice. Leading zeroes in scheduled departure times are significant. Delay minutes and the cancellation/diversion flags were serialized as integer strings, preserving missing values. Rows are ordered by origin, departure slot, carrier, flight number and destination. The reproducible ledger checks the 15-minute calculation against BTS's own `ArrDel15` field and checks that measured, canceled and diverted flights partition this slice.

From the project or operator-kit root, the first command verifies the source extract against the included CSV and ledger. It downloads the February 2013 ZIP temporarily. For an offline replay, use `--archive path/to/the-BTS-file.zip` in place of `--fetch`. The second command uses the scorecard's normal entry point and writes the JSON, Excel ledger and PowerPoint to a new output folder.

```powershell
python examples/public_story/reproduce.py --fetch
python src/forensic_diagnostic_engine.py --input examples/public_story/input.csv --contract examples/public_story/contract.json --output runs/storm-day
```

| Item | Identity |
| --- | --- |
| February 2013 reporting-carrier archive | SHA-256 `2d80d120b9c6827be1019ae4ec15a62efe3ea5b7314592e5c9d4928922e55023` |
| Selected input, February 8, 2013 | SHA-256 `30d25547d8ba13e87818f42b7370921d2addb32155d5df149d7405feb8fd1cbc` |
| Source population | 469,746 February rows; select `FlightDate=2013-02-08` and `Origin` equal to `EWR`, `JFK` or `LGA` |

[Download the official source ZIP](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2013_2.zip?download=full) · [Inspect the independent source-count ledger](evidence.json) · [Inspect the actual scorecard](scorecard.json)
