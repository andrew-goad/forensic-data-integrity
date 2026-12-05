"""Verify the MSBF funded-path projection and the case's matched payoff comparison."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REVISION = "d89a9ae1d0ecb3aaa655862e7e343532e33c773d"
BASE = f"https://raw.githubusercontent.com/andrew-goad/merchant-sales-based-financing-strategy-simulator/{REVISION}/research-site/evidence/"
FILES = {
    "input.csv": ("funded_paths_25000.csv", "cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f"),
    "cohort_counts.csv": ("decision_counts.csv", "c808eae6a5c2da1dbe703009ef3444284574da786e0b83aa2570d94bbe158a9c"),
}


def check(test, reason):
    if not test:
        raise ValueError(reason)


def percent(n, d):
    return format(100 * Decimal(n) / d, ".2f")


def verify(upstream, scorecard):
    for local, (source, expected) in FILES.items():
        frozen = (HERE / local).read_bytes()
        check(sha256(frozen).hexdigest() == expected, f"Frozen source differs: {local}")
        if upstream:
            with urlopen(BASE + source, timeout=60) as response:
                check(frozen == response.read(), f"Upstream file differs: {source}")
    with (HERE / "cohort_counts.csv").open(newline="", encoding="utf-8") as stream:
        summary = [r for r in csv.DictReader(stream) if r["merchants"] == "25000"]
    sizes = Counter()
    authorized = Counter()
    for row in summary:
        sizes[row["scenario"]] += int(row["applications"])
        if row["governed_outcome"] in {"APPROVE_AS_REQUESTED_AUTHORIZED", "COUNTEROFFER_AUTHORIZED"}:
            authorized[row["scenario"]] += int(row["applications"])
    check(sizes == {"BASELINE": 25000, "RECESSION_ENERGY": 25000}, "Full governance counts differ")

    with (HERE / "input.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    check(len(rows) == len({r["merchant_key"] for r in rows}) == 3337, "Union of unique funded merchants differs")
    funded, paid = Counter(), Counter()
    paired = Counter()
    stress_blank = 0
    for row in rows:
        status = []
        for name in ("baseline", "recession_energy"):
            principal = row[name + "_principal_usd"]
            end = row[name + "_day120_receivable_usd"]
            check(bool(principal) == bool(end), f"Inconsistent funding and endpoint for {row['merchant_key']}")
            if principal:
                check(Decimal(principal) > 0 and Decimal(end) >= 0, "Unexpected principal or receivable")
                funded[name] += 1
                settled = Decimal(end) == 0
                paid[name] += int(settled)
                status.append(settled)
            elif name == "recession_energy":
                stress_blank += 1
        check(status, "Funded-union extract contains an unfunded merchant")
        if len(status) == 2:
            paired[tuple(status)] += 1
    check(funded == {k.lower(): n for k, n in authorized.items()}, "Funding totals differ from the decision table")
    check(funded == {"baseline": 3337, "recession_energy": 1005} and
          paid == {"baseline": 3161, "recession_energy": 962}, "Scenario payoff counts differ")
    check(stress_blank == 2332 and paired == {(True, True): 960, (True, False): 9,
                                             (False, True): 2, (False, False): 34}, "Paired endpoint counts differ")
    population = sum(paired.values())
    base_paired = sum(n for (b, s), n in paired.items() if b)
    stress_paired = sum(n for (b, s), n in paired.items() if s)
    rates = [percent(paid["baseline"], funded["baseline"]), percent(paid["recession_energy"], funded["recession_energy"]),
             percent(base_paired, population), percent(stress_paired, population)]
    check(rates == ["94.73", "95.72", "96.42", "95.72"], "Displayed payoff rates differ")
    saved = json.loads((HERE / "scorecard.json").read_text())
    check(saved["input_sha256"] == FILES["input.csv"][1] and saved["contract_status"] == "Passed" and
          saved["rows"] == 3337 and saved["score_pct"] == 88.0, "Saved CLI scorecard differs")
    for c in saved["columns"]:
        count = stress_blank if c["field"].startswith("recession_energy_") else 0
        check(c["missing"] == count, f"Unexpected missingness in {c['field']}")
    if scorecard:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "audit"
            cli = HERE.parents[2] / "src/forensic_diagnostic_engine.py"
            subprocess.run([sys.executable, "-B", str(cli), "--input", str(HERE / "input.csv"),
                            "--contract", str(HERE / "contract.json"), "--output", str(output)], check=True)
            check(json.loads((output / "scorecard.json").read_text()) == saved, "Fresh scorecard differs")
    return {"cohort_size": sizes["BASELINE"], "funded_union": len(rows), "stress_missing": stress_blank,
            "funded_baseline_stress": dict(funded), "paid_baseline_stress": dict(paid),
            "jointly_funded": population, "paired_payoffs": [base_paired, stress_paired],
            "misclassified_stress_payoffs_if_blanks_zero": stress_blank,
            "false_stress_paid_count": stress_blank + paid["recession_energy"],
            "score": saved["score_pct"], "source_bytes_verified_online": upstream}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", action="store_true", help="Fetch the pinned public files and compare their bytes")
    parser.add_argument("--scorecard", action="store_true", help="Run Python scorecard again (requires project dependencies)")
    args = parser.parse_args()
    print(json.dumps(verify(args.upstream, args.scorecard), indent=2))
