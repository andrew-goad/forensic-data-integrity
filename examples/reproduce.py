"""Recount the two case studies offline. Optionally compare the frozen extracts to upstream."""
import argparse
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
CDS_REVISION = "ebd2b8e57f26d5ecc879690c1f513e347ce013dc"
CDS_SOURCE = (
    "https://raw.githubusercontent.com/andrew-goad/credit_decisioning_strategy/" + CDS_REVISION
    + "/Module_2_Credit_Policy_Strategy_%26_Decision_Outcome_Simulation_Engine/v1.0/outputs/"
    + "module2_credit_policy_strategy_decision_outcome_simulation_engine_v1.0_OUTPUT_RANDOM_SAMPLE_strategy_decisions_m2_01.csv"
)
NOAA_SOURCE = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00094728.dly"
CDS_COLUMNS = ["application_id", "product_type", "decision_outcome", "simulated_offer_exposure_flag", "approved_amount"]
WEATHER_COLUMNS = ["date", "prcp_tenths_mm", "measurement_flag", "quality_flag"]
CDS_SOURCE_SHA = "9b8b3d014c9cabbdb05e6ab48839218e41ca787549cc47978cb24762a4241bf1"
NOAA_LINE_SHA = "2b09ef323cdb2bc32472ad23f46f26ce204d5952b838e013bf0eb58d7365eada"
DEMO_SHA = "04c09737d7990f82045dc76b8d1e4d4e9f0bc0d8e6d08f7a9a09761b22f034a8"
LINE_PREFIX = b"USW00094728202410PRCP"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def records(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def csv_bytes(columns, rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, columns, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def weather_rows(raw):
    require(len(raw) == 269 and raw.startswith(LINE_PREFIX), "Unexpected NOAA record or length")
    rows = []
    for day in range(1, 32):
        start = 21 + 8 * (day - 1)
        value = int(raw[start:start + 5])
        measurement, quality, source = raw[start + 5:start + 8].decode("ascii")
        # These are assertions about the chosen historical month, not universal NOAA filtering rules.
        require(value >= 0 and measurement in {" ", "T"} and quality == " " and source == "W",
                f"Chosen October sample differs on day {day}. Check the upstream revision.")
        rows.append(dict(zip(WEATHER_COLUMNS, [date(2024, 10, day).isoformat(), str(value),
                                                measurement.strip(), quality.strip()])))
    return rows


def money(number):
    return format(number.quantize(Decimal("0.01")), ".2f")


def check_credit(data):
    rows = records(data)
    ids = [r["application_id"] for r in rows]
    require(len(rows) == len(set(ids)) == 1408 and all(ids), "Synthetic application IDs must be unique and complete")
    categories = Counter()
    offered = []
    numeric = []
    for r in rows:
        status = r["decision_outcome"]
        value = r["approved_amount"]
        flag = r["simulated_offer_exposure_flag"]
        require(status in {"APPROVE", "COUNTEROFFER", "MANUAL_REVIEW", "DECLINE"}, "Unknown decision")
        categories[status] += 1
        if status in {"APPROVE", "COUNTEROFFER"}:
            require(flag == "true" and value != "" and Decimal(value) > 0, "Offer does not tie to its source flag")
            offered.append(Decimal(value))
        elif status == "DECLINE":
            require(flag == "false" and value != "" and Decimal(value) == 0, "Unexpected decline amount")
        else:
            require(flag == "false" and value == "", "Unexpected reviewed amount")
        if value != "":
            numeric.append(Decimal(value))
    total = sum(offered)
    require(total == sum(numeric), "Total principal must reconcile across both denominators")
    first = rows[0]
    require(first["application_id"] == "APP-00000284" and first["simulated_offer_exposure_flag"] == "true",
            "Duplicate control must use the featured offered application")
    return {"input_sha256": sha(data), "source_sha256": CDS_SOURCE_SHA, "source_revision": CDS_REVISION,
            "sample": "M2_01_LATEST_RUN_DECISION_PATH_STRATIFIED_RANDOM", "rows": len(rows),
            "unique_applications": len(set(ids)), "decision_counts": dict(sorted(categories.items())),
            "offer_rows": len(offered), "populated_amounts": len(numeric), "blank_amounts": len(rows) - len(numeric),
            "zero_amounts": numeric.count(Decimal("0")), "proposed_principal": money(total),
            "mean_per_offer": money(total / len(offered)), "mean_per_populated_amount": money(total / len(numeric)),
            "mean_per_decision_in_sample": money(total / len(rows)),
            "deliberate_duplicate": {"application_id": first["application_id"],
                                     "source_record": 1, "appended_record": len(rows) + 1,
                                     "extra_proposed_principal": money(Decimal(first["approved_amount"])),
                                     "naive_total": money(total + Decimal(first["approved_amount"]))}}


def check_weather(data):
    raw = (HERE / "central_park/precipitation.dly").read_bytes()
    require(sha(raw) == NOAA_LINE_SHA, "The selected NOAA source record changed")
    original = weather_rows(raw.rstrip(b"\r\n"))
    require(data == csv_bytes(WEATHER_COLUMNS, original), "Weather extract differs from the included GHCN record")
    trace_dates = [r["date"] for r in original if r["measurement_flag"] == "T"]
    measurable_dates = [r["date"] for r in original if int(r["prcp_tenths_mm"]) > 0]
    no_precip = [r for r in original if r["prcp_tenths_mm"] == "0" and r["measurement_flag"] == ""]
    return {"input_sha256": sha(data), "selected_record_sha256": sha(raw), "station": "USW00094728",
            "rows": len(original), "numeric_zeroes": sum(r["prcp_tenths_mm"] == "0" for r in original),
            "blank_measurement_flags": sum(r["measurement_flag"] == "" for r in original),
            "blank_quality_flags": sum(r["quality_flag"] == "" for r in original), "trace_dates": trace_dates,
            "measurable_dates": measurable_dates, "days_with_any_recorded_precipitation":
                len(set(trace_dates) | set(measurable_dates)), "days_with_no_recorded_precipitation": len(no_precip),
            "reported_total_mm": str(Decimal(sum(int(r["prcp_tenths_mm"]) for r in original)) / 10)}


def verify_upstream(credit_csv, weather_csv):
    def download(url):
        req = Request(url, headers={"User-Agent": "ForensicDataIntegrity-case-replay/1"})
        with urlopen(req, timeout=60) as response:
            return response.read()
    source = download(CDS_SOURCE)
    require(sha(source) == CDS_SOURCE_SHA, "Pinned CDS source hash differs")
    original = records(source)
    require(all(r["sample_reason"] == "M2_01_LATEST_RUN_DECISION_PATH_STRATIFIED_RANDOM" and
                r["module2_run_id"] == "M2-01" and r["strategy_name"] == "BASELINE_STRATEGY"
                for r in original), "Unexpected rows in the CDS source")
    require(csv_bytes(CDS_COLUMNS, original) == credit_csv, "CDS projection differs from upstream")
    lines = [line for line in download(NOAA_SOURCE).splitlines() if line.startswith(LINE_PREFIX)]
    require(len(lines) == 1 and sha(lines[0] + b"\n") == NOAA_LINE_SHA,
            "NOAA's historical month changed. Review the revision before updating the example.")
    require(csv_bytes(WEATHER_COLUMNS, weather_rows(lines[0])) == weather_csv,
            "NOAA projection differs from upstream")


def verify_scorecards(credit):
    """Exercise the user-facing CLI and compare its JSON against the packaged snapshots."""
    engine = HERE.parent / "src/forensic_diagnostic_engine.py"
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        for example in ("cds_offers", "central_park", "original"):
            folder = HERE / example
            subprocess.run([sys.executable, "-B", str(engine), "--input", str(folder / "input.csv"),
                            "--contract", str(folder / "contract.json"), "--output", str(work / example)],
                           check=True, stdout=subprocess.DEVNULL)
            actual = json.loads((work / example / "scorecard.json").read_text(encoding="utf-8"))
            expected = json.loads((folder / "scorecard.json").read_text(encoding="utf-8"))
            require(actual == expected, f"Fresh CLI scorecard differs for {example}")
        rows = records(credit)
        controlled = work / "duplicate.csv"
        controlled.write_bytes(csv_bytes(CDS_COLUMNS, [*rows, rows[0]]))
        subprocess.run([sys.executable, "-B", str(engine), "--input", str(controlled),
                        "--contract", str(HERE / "cds_offers/contract.json"),
                        "--output", str(work / "changed")],
                       check=True, stdout=subprocess.DEVNULL)
        result = json.loads((work / "changed/scorecard.json").read_text(encoding="utf-8"))
        findings = result["contract_findings"]
        require(result["score_pct"] == 94 and result["contract_status"] == "Review" and
                len(findings) == 1 and findings[0]["rule"] == "Duplicate_Key" and
                findings[0]["count"] == 2 and findings[0]["record_numbers"] == [1, 1409],
                "Deliberate duplicate should keep the 94-point profile and identify both records for review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Verify bundled data and printed case totals (default)")
    parser.add_argument("--scorecards", action="store_true", help="Run the local CLI and compare all three saved JSONs, plus the duplicate control")
    parser.add_argument("--upstream", action="store_true", help="Also fetch the source files and re-create both extracts")
    parser.add_argument("--duplicate-copy", type=Path, metavar="NEW_CSV",
                        help="After validation, create a separate CDS copy with one deliberately duplicated offer")
    args = parser.parse_args()
    credit = (HERE / "cds_offers/input.csv").read_bytes()
    weather = (HERE / "central_park/input.csv").read_bytes()
    require(sha((HERE / "original/input.csv").read_bytes()) == DEMO_SHA, "Original demo CSV changed")
    for folder, result in [("cds_offers", check_credit(credit)), ("central_park", check_weather(weather))]:
        require(result == json.loads((HERE / folder / "evidence.json").read_text(encoding="utf-8")),
                f"Case count or published input changed: {folder}")
    if args.scorecards:
        verify_scorecards(credit)
    if args.upstream:
        verify_upstream(credit, weather)
    if args.duplicate_copy:
        rows = records(credit)
        data = csv_bytes(CDS_COLUMNS, [*rows, rows[0]])
        with args.duplicate_copy.open("xb") as output:
            output.write(data)
        print(f"Deliberately duplicated APP-00000284 in {args.duplicate_copy}")
    print("Verified 1,408 synthetic decisions, 31 observed weather days and the original 100-row example.")
    if args.scorecards:
        print("All three CLI scorecards and the separate duplicate control reproduced.")
    if args.upstream:
        print("Both upstream source extracts reproduced byte for byte.")


if __name__ == "__main__":
    main()
