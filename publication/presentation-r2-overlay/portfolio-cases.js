window.ForensicCasesV2 = {
  "portfolio": [
    {
      "title": "Did more merchants pay off under stress?",
      "project": "Merchant sales-based financing",
      "question": "Did merchants pay off more often under stress, or did a different group receive financing?",
      "scope": "25,000 simulated applicants. The published file contains 3,337 distinct merchants funded in at least one scenario. Payoff means a zero contractual receivable on monitoring day 120.",
      "answer": "Using each scenario’s own funded merchants, 94.73% paid off under Baseline and 95.72% under stress. Among the same 1,005 merchants funded twice, Baseline led, 96.42% to 95.72%.",
      "interpretation": "The scorecard flagged 2,332 blanks in each stress field. Those merchants received no stress financing. Treating a blank receivable as $0 would invent 2,332 payoffs. The paired result describes recorded simulated outcomes for the same merchant identities. Their financing terms could differ; matching identities does not hold exposure constant or establish a causal effect.",
      "source_url": "https://github.com/andrew-goad/merchant-sales-based-financing-strategy-simulator/blob/d89a9ae1d0ecb3aaa655862e7e343532e33c773d/research-site/evidence/funded_paths_25000.csv",
      "metrics": [
        {
          "label": "Both stress fields blank",
          "value": "2,332 of 3,337"
        },
        {
          "label": "Funded in both scenarios",
          "value": "1,005"
        },
        {
          "label": "Paid off in that shared group",
          "value": "969 Baseline · 962 stress"
        }
      ],
      "comparison": {
        "caption": "Payoff at day 120. Differences are Stress minus Baseline, computed from unrounded rates.",
        "columns": [
          "Merchants compared",
          "Baseline paid off",
          "Stress paid off",
          "Difference"
        ],
        "rows": [
          [
            "Each scenario’s funded merchants",
            "3,161 / 3,337 · 94.73%",
            "962 / 1,005 · 95.72%",
            "+1.00 percentage points"
          ],
          [
            "Same 1,005 merchants",
            "969 / 1,005 · 96.42%",
            "962 / 1,005 · 95.72%",
            "−0.70 percentage points"
          ]
        ]
      },
      "slug": "msbf",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f",
        "contract_sha256": "1dfc9b31ee1af3a4ab98f54be694c3325ffe5d729856926c869520da0a9c5f48",
        "rows": 3337,
        "field_count": 5,
        "score_pct": 88.0,
        "potential_pct": 100.0,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "merchant_key",
            "observed": 3337,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 3337,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "baseline_principal_usd",
            "observed": 3337,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 508,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "baseline_day120_receivable_usd",
            "observed": 3337,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 177,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "recession_energy_principal_usd",
            "observed": 1005,
            "missing": 2332,
            "physical_missing": 2332,
            "placeholder_missing": 0,
            "distinct": 283,
            "score_pct": 70,
            "alerts": [
              {
                "rule": "Density",
                "count": 2332,
                "denominator": 3337,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  8,
                  9,
                  10,
                  11,
                  12
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              }
            ]
          },
          {
            "field": "recession_energy_day120_receivable_usd",
            "observed": 1005,
            "missing": 2332,
            "physical_missing": 2332,
            "placeholder_missing": 0,
            "distinct": 44,
            "score_pct": 70,
            "alerts": [
              {
                "rule": "Density",
                "count": 2332,
                "denominator": 3337,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  8,
                  9,
                  10,
                  11,
                  12
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              }
            ]
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "merchant_key"
            ],
            "key": [
              "merchant_key"
            ],
            "patterns": {
              "merchant_key": "M[0-9]{6}",
              "baseline_principal_usd": "[0-9]+[.][0-9]{2}",
              "baseline_day120_receivable_usd": "[0-9]+[.][0-9]{2}",
              "recession_energy_principal_usd": "[0-9]+[.][0-9]{2}",
              "recession_energy_day120_receivable_usd": "[0-9]+[.][0-9]{2}"
            },
            "format_fields": [
              "merchant_key"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/msbf/input.csv",
      "contract_url": "collection/msbf/contract.json",
      "report_url": "collection/msbf/scorecard.json",
      "documentation_url": "collection/msbf/evidence.html"
    },
    {
      "title": "Which decisions actually received an offer?",
      "project": "Credit Decisioning Strategy",
      "question": "What was the average offer to an applicant who received one?",
      "scope": "1,408 synthetic baseline decisions sampled by decision path. This selected sample represents multiple routes through the policy.",
      "answer": "The 421 applicants who received an offer averaged $93,514.87. Counting all populated amounts gives $39,687.26 because the 571 declines have explicit zeroes.",
      "interpretation": "The 416 manual reviews carry blank amounts. Offer size, average proposed dollars per application, and the average of populated cells answer different questions. Use the recorded decision to choose your denominator.",
      "source_url": "https://github.com/andrew-goad/credit_decisioning_strategy/blob/ebd2b8e57f26d5ecc879690c1f513e347ce013dc/Module_2_Credit_Policy_Strategy_%26_Decision_Outcome_Simulation_Engine/v1.0/outputs/module2_credit_policy_strategy_decision_outcome_simulation_engine_v1.0_OUTPUT_RANDOM_SAMPLE_strategy_decisions_m2_01.csv",
      "metrics": [
        {
          "label": "Average of actual offers",
          "value": "$93,514.87"
        },
        {
          "label": "Average populated amount",
          "value": "$39,687.26"
        },
        {
          "label": "Per application, blanks as zero",
          "value": "$27,961.48"
        }
      ],
      "slug": "cds",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "a53a8cfce362fc7d533af38826d402f681f83dcdf819972a48326e28fd6e9357",
        "contract_sha256": "241ca9dd5618b0f111e774cf9c77d6a9aaa42259a030599f0d3a564fad8e9440",
        "rows": 1408,
        "field_count": 5,
        "score_pct": 94.0,
        "potential_pct": 100.0,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "application_id",
            "observed": 1408,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 1408,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "product_type",
            "observed": 1408,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 5,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "decision_outcome",
            "observed": 1408,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 4,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "simulated_offer_exposure_flag",
            "observed": 1408,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "approved_amount",
            "observed": 992,
            "missing": 416,
            "physical_missing": 416,
            "placeholder_missing": 0,
            "distinct": 282,
            "score_pct": 70,
            "alerts": [
              {
                "rule": "Density",
                "count": 416,
                "denominator": 1408,
                "record_numbers": [
                  993,
                  994,
                  995,
                  996,
                  997,
                  998,
                  999,
                  1000,
                  1001,
                  1002
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              }
            ]
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "application_id",
              "product_type",
              "decision_outcome",
              "simulated_offer_exposure_flag"
            ],
            "key": [
              "application_id"
            ],
            "patterns": {
              "application_id": "APP-[0-9]{8}",
              "decision_outcome": "APPROVE|COUNTEROFFER|MANUAL_REVIEW|DECLINE",
              "simulated_offer_exposure_flag": "true|false"
            },
            "format_fields": [
              "application_id"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/cds/input.csv",
      "contract_url": "collection/cds/contract.json",
      "report_url": "collection/cds/scorecard.json",
      "documentation_url": "collection/cds/evidence.html"
    },
    {
      "title": "One blank date, three decisions",
      "project": "Metro 2 Remediation Sandbox",
      "question": "Does a blank effective delinquency date mean the bank instructed someone to clear it?",
      "scope": "3,178 distinct synthetic accounts from two disjoint worklists in the archived 25,000-account study: 3,048 open cure reviews and 130 source-date exceptions.",
      "answer": "Every effective date is blank. Only 2,340 carry an explicit proposed clear. Another 708 already had a blank date, while 130 need servicing research because the required date was missing at source.",
      "interpretation": "Read the original date, proposed action, reporting cutoff and queue together. Account 24064 preserves its November late history, proposes clearing the November date and stays under review. The scorecard flags a field with no observed dates; the case identifies which action each bank reviewer needs to take.",
      "source_url": "https://github.com/andrew-goad/metro2-remediation-sandbox/tree/d09a27901841c4f98994ea6268d4e120a7ed754a/docs/downloads",
      "metrics": [
        {
          "label": "Explicit proposed clear",
          "value": "2,340"
        },
        {
          "label": "Already blank in cure queue",
          "value": "708"
        },
        {
          "label": "Required date to research",
          "value": "130"
        }
      ],
      "slug": "metro2",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "b9d17b89cf1fa43896040d1ce87e2da931e622e5671759f99f8218d309b72b95",
        "contract_sha256": "fe06626bd473b87f80363c566a97c4d3b569c8bdf37f4e98dfeb6bede949c34d",
        "rows": 3178,
        "field_count": 11,
        "score_pct": 92.2727,
        "potential_pct": 97.7273,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "account",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 3178,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "worklist",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "bank_impact_start",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 96,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "bank_impact_end",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 74,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "reporting_as_of",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 43,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "latest_history_month",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 43,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "source_dofd",
            "observed": 2340,
            "missing": 838,
            "physical_missing": 838,
            "placeholder_missing": 0,
            "distinct": 48,
            "score_pct": 70,
            "alerts": [
              {
                "rule": "Density",
                "count": 838,
                "denominator": 3178,
                "record_numbers": [
                  1,
                  19,
                  35,
                  58,
                  59,
                  79,
                  80,
                  87,
                  97,
                  100
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              }
            ]
          },
          {
            "field": "effective_dofd",
            "observed": 0,
            "missing": 3178,
            "physical_missing": 3178,
            "placeholder_missing": 0,
            "distinct": 0,
            "score_pct": 45,
            "alerts": [
              {
                "rule": "Density",
                "count": 3178,
                "denominator": 3178,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  6,
                  7,
                  8,
                  9,
                  10
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              },
              {
                "rule": "Zero_Variance",
                "count": 0,
                "denominator": 0,
                "record_numbers": [],
                "note": "0 distinct observed values. Check whether the field is meant to vary."
              }
            ]
          },
          {
            "field": "source_status",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 13,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "effective_status",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 7,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "date_action",
            "observed": 3178,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 3,
            "score_pct": 100,
            "alerts": []
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "account",
              "worklist",
              "bank_impact_start",
              "bank_impact_end",
              "reporting_as_of",
              "latest_history_month",
              "source_status",
              "effective_status",
              "date_action"
            ],
            "key": [
              "account",
              "reporting_as_of"
            ],
            "patterns": {
              "account": "[0-9]+",
              "reporting_as_of": "[0-9]{4}-[0-9]{2}-01",
              "latest_history_month": "[0-9]{4}-[0-9]{2}-01",
              "source_status": "[0-9]{2}",
              "effective_status": "[0-9]{2}"
            },
            "format_fields": [
              "reporting_as_of",
              "latest_history_month",
              "source_status",
              "effective_status"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/metro2/input.csv",
      "contract_url": "collection/metro2/contract.json",
      "report_url": "collection/metro2/scorecard.json",
      "documentation_url": "collection/metro2/evidence.html"
    },
    {
      "title": "Can you tell whether waiting paid off from the clock alone?",
      "project": "Survival Strategy Framework · Mortgage lock",
      "question": "When a buyer waited four weekly releases, did the national mortgage rate reach the quarter-point target?",
      "scope": "203 decision weeks from Andrew Goad's public historical mortgage study. Each origin has four later national mortgage releases in the study.",
      "answer": "Among 183 windows recorded at four releases, 177 expired above the target and six reached it on that final release. Treating the clock alone as the outcome would erase six of the 26 observed target hits.",
      "interpretation": "Every field passes the supplied contract, and the intake score is 100. The duration and event flag have to be interpreted together. At the January 1, 2026 split, 160 origins were earlier but only 156 had completed the four-release window used to qualify training labels.",
      "source_url": "https://github.com/andrew-goad/survival-strategy-framework/blob/e653f638d271336f00e9659f411095eb0c432015/labs/mortgage_lock/origins.csv",
      "metrics": [
        {
          "label": "Historical decision weeks",
          "value": "203"
        },
        {
          "label": "Windows at duration four",
          "value": "183"
        },
        {
          "label": "Target hits on release four",
          "value": "6"
        },
        {
          "label": "Completed pre-2026 windows",
          "value": "156 of 160"
        }
      ],
      "slug": "mortgage",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "e511d128fc0a9bb644858a639d05b3309324b5141150308cca3c7e140aa40a70",
        "contract_sha256": "bd87867862bb6acc1f8086994bf956c96ff485e5ad27210380aa445a6dbd8a40",
        "rows": 203,
        "field_count": 7,
        "score_pct": 100.0,
        "potential_pct": 100.0,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "origin",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 203,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "fourth_release",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 203,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "mortgage_fell",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "treasury_fell",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "treasury_fell_lag2",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "releases_seen",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 4,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "hit",
            "observed": 203,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "origin",
              "fourth_release",
              "mortgage_fell",
              "treasury_fell",
              "treasury_fell_lag2",
              "releases_seen",
              "hit"
            ],
            "key": [
              "origin"
            ],
            "patterns": {
              "origin": "[0-9]{4}-[0-9]{2}-[0-9]{2}",
              "fourth_release": "[0-9]{4}-[0-9]{2}-[0-9]{2}",
              "mortgage_fell": "[01]",
              "treasury_fell": "[01]",
              "treasury_fell_lag2": "[01]",
              "releases_seen": "[1-4]",
              "hit": "[01]"
            },
            "format_fields": [
              "origin",
              "fourth_release"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/mortgage/input.csv",
      "contract_url": "collection/mortgage/contract.json",
      "report_url": "collection/mortgage/scorecard.json",
      "documentation_url": "collection/mortgage/evidence.html"
    },
    {
      "title": "The offense never got the ball back",
      "project": "Survival Strategy Framework · NFL fourth down",
      "question": "If you drop the blank plays, how often does a trailing team appear to get the ball back with a minute left?",
      "scope": "170 held-out fourth-quarter field-goal decisions in 155 NFL games, seasons 2020–25. The kicking team was trailing by one to eight points with one to 300 seconds (five minutes or less) left in regulation; the original study qualification and exclusions apply.",
      "answer": "After 36 of 170 fourth-quarter field-goal decisions, a later qualifying offensive snap was observed with at least 60 seconds left (21.2%); dropping 101 blank return types changes the denominator to 69 and the same 36 become 52.2%.",
      "interpretation": "A blank return type and −1 return clock represent an observed no-return outcome. Removing those outcomes changes the denominator, not the 36 observed minute returns. This is descriptive subsequent-snap evidence, not a causal play recommendation.",
      "source_url": "https://github.com/andrew-goad/survival-strategy-framework/blob/e653f638d271336f00e9659f411095eb0c432015/labs/fourth_down/README.md",
      "metrics": [
        {
          "label": "No later snap",
          "value": "101 of 170"
        },
        {
          "label": "Full minute, all decisions",
          "value": "36 of 170 · 21.2%"
        },
        {
          "label": "Full minute, returns only",
          "value": "36 of 69 · 52.2%"
        }
      ],
      "slug": "football",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "d35319ee71bac241f5f70f2d652c799fb17b4ae250e6eff3bdf9c1d34f50bbec",
        "contract_sha256": "2b78eb8d1d0c3f80a1227a443adc0cf84cd02af1bbf037d3ec1900b7e96f31be",
        "rows": 170,
        "field_count": 9,
        "score_pct": 96.6667,
        "potential_pct": 100.0,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "season",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 6,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "game_id",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 155,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "play_id",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 162,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "team",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 31,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "seconds",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 108,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "return_seconds",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 58,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "return_type",
            "observed": 69,
            "missing": 101,
            "physical_missing": 101,
            "placeholder_missing": 0,
            "distinct": 3,
            "score_pct": 70,
            "alerts": [
              {
                "rule": "Density",
                "count": 101,
                "denominator": 170,
                "record_numbers": [
                  1,
                  2,
                  10,
                  12,
                  13,
                  14,
                  15,
                  16,
                  17,
                  18
                ],
                "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
              }
            ]
          },
          {
            "field": "any_return",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "minute_return",
            "observed": 170,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 100,
            "alerts": []
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "season",
              "game_id",
              "play_id",
              "team",
              "seconds",
              "return_seconds",
              "any_return",
              "minute_return"
            ],
            "key": [
              "game_id",
              "play_id"
            ],
            "patterns": {
              "season": "20[0-9]{2}",
              "play_id": "[0-9]+",
              "seconds": "[0-9]+",
              "return_seconds": "-1|[0-9]+",
              "any_return": "[01]",
              "minute_return": "[01]"
            },
            "format_fields": [
              "season"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/football/input.csv",
      "contract_url": "collection/football/contract.json",
      "report_url": "collection/football/scorecard.json",
      "documentation_url": "collection/football/evidence.html"
    },
    {
      "title": "When does pitch tracking disagree with a ruling?",
      "project": "Survival Strategy Framework · Baseball",
      "question": "Can a tracking-based ball or strike stand in for an official challenge ruling?",
      "scope": "One derived audit row for each of 2,430 scheduled 2026 regular-season MLB games in the published challenge study. The seven selected columns describe game coverage and observed agreement.",
      "answer": "Among 10,339 officially reviewed regulation pitches with a tracking-based call, the reconstructed call disagreed with the official result five times, in five different games.",
      "interpretation": "The denominator includes only reviewed pitches with usable tracking. Unchallenged pitches have no official challenge ruling to compare. The inventory also records 198 taken pitches without usable tracking across 22 included games. Read an inferred opportunity as an estimate.",
      "source_url": "https://github.com/andrew-goad/survival-strategy-framework/blob/e653f638d271336f00e9659f411095eb0c432015/labs/abs_challenges/forecast_study/data/game-audit.csv",
      "metrics": [
        {
          "label": "Games admitted to the study",
          "value": "2,422 of 2,430"
        },
        {
          "label": "Tracked rulings that disagreed",
          "value": "5 of 10,339"
        },
        {
          "label": "Taken pitches missing tracking",
          "value": "198 in 22 games"
        }
      ],
      "slug": "baseball",
      "report": {
        "schema_version": 1,
        "input_kind": "csv",
        "input_sha256": "46d90967358dec5f2c248b8afb1e3834ecf56b108b297ce301e9038aba851823",
        "contract_sha256": "40d5c68ee9e3ee6e804eaab6f391f3c11d1a1d70d25e5681d5969133b96d2f47",
        "rows": 2430,
        "field_count": 7,
        "score_pct": 91.4286,
        "potential_pct": 91.4286,
        "contract_status": "Passed",
        "contract_findings": [],
        "columns": [
          {
            "field": "game_date",
            "observed": 2430,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 184,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "game_pk",
            "observed": 2430,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 2430,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "disposition",
            "observed": 2430,
            "missing": 0,
            "physical_missing": 0,
            "placeholder_missing": 0,
            "distinct": 6,
            "score_pct": 80,
            "alerts": [
              {
                "rule": "Dominant_Bias",
                "count": 2422,
                "denominator": 2430,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  6,
                  7,
                  8,
                  9,
                  10
                ],
                "note": "One value dominates the observed cells. Confirm whether the field is expected to be concentrated."
              }
            ]
          },
          {
            "field": "regular_takes",
            "observed": 2422,
            "missing": 8,
            "physical_missing": 8,
            "placeholder_missing": 0,
            "distinct": 125,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "tracked_regulation_reviews",
            "observed": 2422,
            "missing": 8,
            "physical_missing": 8,
            "placeholder_missing": 0,
            "distinct": 14,
            "score_pct": 100,
            "alerts": []
          },
          {
            "field": "geometry_disagreements",
            "observed": 2422,
            "missing": 8,
            "physical_missing": 8,
            "placeholder_missing": 0,
            "distinct": 2,
            "score_pct": 80,
            "alerts": [
              {
                "rule": "Dominant_Bias",
                "count": 2417,
                "denominator": 2422,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  6,
                  7,
                  8,
                  9,
                  10
                ],
                "note": "One value dominates the observed cells. Confirm whether the field is expected to be concentrated."
              }
            ]
          },
          {
            "field": "missing_tracking",
            "observed": 2422,
            "missing": 8,
            "physical_missing": 8,
            "placeholder_missing": 0,
            "distinct": 11,
            "score_pct": 80,
            "alerts": [
              {
                "rule": "Dominant_Bias",
                "count": 2400,
                "denominator": 2422,
                "record_numbers": [
                  1,
                  2,
                  3,
                  4,
                  5,
                  6,
                  7,
                  8,
                  9,
                  10
                ],
                "note": "One value dominates the observed cells. Confirm whether the field is expected to be concentrated."
              }
            ]
          }
        ],
        "policy": {
          "null_threshold": 0.2,
          "format_deviation_limit": 0.05,
          "bias_threshold": 0.99,
          "weights": {
            "Density": 0.3,
            "Format_Inconsistency": 0.25,
            "Dominant_Bias": 0.2,
            "Zero_Variance": 0.25
          },
          "contract": {
            "required": [
              "game_date",
              "game_pk",
              "disposition"
            ],
            "key": [
              "game_pk"
            ],
            "patterns": {
              "game_date": "[0-9]{4}-[0-9]{2}-[0-9]{2}",
              "game_pk": "[0-9]{6}",
              "regular_takes": "[0-9]+",
              "tracked_regulation_reviews": "[0-9]+",
              "geometry_disagreements": "[0-9]+",
              "missing_tracking": "[0-9]+"
            },
            "format_fields": [
              "game_date",
              "game_pk"
            ]
          },
          "null_tokens": [
            "",
            ".",
            "???",
            "n/a",
            "na",
            "nan",
            "none",
            "null",
            "undefined"
          ],
          "sample_limit": 10
        }
      },
      "input_url": "collection/baseball/input.csv",
      "contract_url": "collection/baseball/contract.json",
      "report_url": "collection/baseball/scorecard.json",
      "documentation_url": "collection/baseball/evidence.html"
    }
  ],
  "public_story": {
    "title": "The storm-day flights a delay dashboard loses",
    "project": "New York air travel · U.S. Bureau of Transportation Statistics",
    "question": "Could an airport operations team tell travelers that half the day’s scheduled flights arrived on time?",
    "scope": "Friday, February 8, 2013. All 930 domestic flights in the BTS reporting-carrier file scheduled to depart JFK, LaGuardia or Newark that day, including flights that never left.",
    "answer": "232 flights had a nondiverted arrival less than 15 minutes late. Divide by the 455 flights with a reported arrival delay and that is 51.0%. Divide by all 930 scheduled flights and only 24.9% had a documented on-time nondiverted arrival.",
    "interpretation": "The source explains all 475 missing arrival delays: 474 flights were canceled and one was diverted. In a test copy, filling those blanks with zero raised the profile score from 91.11 to 94.44, but made 707 flights look on time. Only 232 had a documented on-time, nondiverted arrival.",
    "source_url": "https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=b0-gvzr&V0s1_b0yB=D&gnoyr_VQ=FGJ",
    "metrics": [
      {
        "label": "On time among measured arrivals",
        "value": "51.0%"
      },
      {
        "label": "Documented on-time nondiverted arrivals among scheduled flights",
        "value": "24.9%"
      },
      {
        "label": "Cancellations outside the delay calculation",
        "value": "474"
      },
      {
        "label": "Diversions outside the delay calculation",
        "value": "1"
      }
    ],
    "slug": "flights",
    "report": {
      "schema_version": 1,
      "input_kind": "csv",
      "input_sha256": "30d25547d8ba13e87818f42b7370921d2addb32155d5df149d7405feb8fd1cbc",
      "contract_sha256": "feca4e71364c27cdc44a48ba5a00452caf72b30f1979a0e129d36d0788628aad",
      "rows": 930,
      "field_count": 9,
      "score_pct": 91.1111,
      "potential_pct": 97.7778,
      "contract_status": "Passed",
      "contract_findings": [],
      "columns": [
        {
          "field": "origin",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 3,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "destination",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 86,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "carrier",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 15,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "flight_number",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 833,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "scheduled_departure",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 323,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "arrival_delay_minutes",
          "observed": 455,
          "missing": 475,
          "physical_missing": 475,
          "placeholder_missing": 0,
          "distinct": 125,
          "score_pct": 70,
          "alerts": [
            {
              "rule": "Density",
              "count": 475,
              "denominator": 930,
              "record_numbers": [
                9,
                15,
                28,
                31,
                35,
                50,
                56,
                60,
                61,
                62
              ],
              "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
            }
          ]
        },
        {
          "field": "cancelled",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 2,
          "score_pct": 100,
          "alerts": []
        },
        {
          "field": "diverted",
          "observed": 930,
          "missing": 0,
          "physical_missing": 0,
          "placeholder_missing": 0,
          "distinct": 2,
          "score_pct": 80,
          "alerts": [
            {
              "rule": "Dominant_Bias",
              "count": 929,
              "denominator": 930,
              "record_numbers": [
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                9,
                10
              ],
              "note": "One value dominates the observed cells. Confirm whether the field is expected to be concentrated."
            }
          ]
        },
        {
          "field": "cancellation_code",
          "observed": 474,
          "missing": 456,
          "physical_missing": 456,
          "placeholder_missing": 0,
          "distinct": 3,
          "score_pct": 70,
          "alerts": [
            {
              "rule": "Density",
              "count": 456,
              "denominator": 930,
              "record_numbers": [
                1,
                2,
                3,
                4,
                5,
                6,
                7,
                8,
                10,
                11
              ],
              "note": "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."
            }
          ]
        }
      ],
      "policy": {
        "null_threshold": 0.2,
        "format_deviation_limit": 0.05,
        "bias_threshold": 0.99,
        "weights": {
          "Density": 0.3,
          "Format_Inconsistency": 0.25,
          "Dominant_Bias": 0.2,
          "Zero_Variance": 0.25
        },
        "contract": {
          "required": [
            "origin",
            "destination",
            "carrier",
            "flight_number",
            "scheduled_departure",
            "cancelled",
            "diverted"
          ],
          "key": [
            "origin",
            "carrier",
            "flight_number",
            "scheduled_departure"
          ],
          "patterns": {
            "origin": "EWR|JFK|LGA",
            "destination": "[A-Z]{3}",
            "scheduled_departure": "([01][0-9]|2[0-3])[0-5][0-9]|2400",
            "flight_number": "[0-9]+",
            "arrival_delay_minutes": "-?[0-9]+",
            "cancelled": "[01]",
            "diverted": "[01]",
            "cancellation_code": "[ABCD]"
          },
          "format_fields": [
            "origin",
            "destination",
            "scheduled_departure"
          ]
        },
        "null_tokens": [
          "",
          ".",
          "???",
          "n/a",
          "na",
          "nan",
          "none",
          "null",
          "undefined"
        ],
        "sample_limit": 10
      }
    },
    "input_url": "collection/flights/input.csv",
    "contract_url": "collection/flights/contract.json",
    "report_url": "collection/flights/scorecard.json",
    "documentation_url": "collection/flights/evidence.html"
  }
};
