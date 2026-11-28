"""Rebuild the two Metro 2 worklists as a single narrow, dated intake exhibit."""
import argparse
from collections import Counter
import csv
from datetime import date, timedelta
from hashlib import sha256
import io
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
COMMIT = "d09a27901841c4f98994ea6268d4e120a7ed754a"
FILES = {
    "Metro2_Manual_Review_25000.csv": "60b1bc4493f049718cabbb6fc682fdb3966196097c595347511c778633a8fb4d",
    "Metro2_Field25_Source_Exceptions_25000.csv": "3c0d4bcedab421ddb614c1dd5a51d2e6476eb7960d3e22f74a35e6bd6268882a",
}
COLUMNS = ["account", "worklist", "bank_impact_start", "bank_impact_end", "reporting_as_of", "latest_history_month",
           "source_dofd", "effective_dofd", "source_status", "effective_status", "date_action"]


def read_source(name, source):
    path = f"docs/downloads/{name}"
    if source is None:
        url = f"https://raw.githubusercontent.com/andrew-goad/metro2-remediation-sandbox/{COMMIT}/{path}"
        with urlopen(url, timeout=60) as response:
            raw = response.read()
    else:
        raw = (source / path).read_bytes()
    if sha256(raw).hexdigest() != FILES[name]:
        raise ValueError(f"Pinned source changed: {name}")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))


def reconstruct(source=None):
    rows = []
    for r in read_source("Metro2_Manual_Review_25000.csv", source):
        if r["internal_fields_to_clear"] == "DOFD" and r["original_dofd"]:
            action = "Explicit proposed clear"
        elif not r["original_dofd"] and not r["internal_fields_to_clear"]:
            action = "Already blank"
        else:
            raise ValueError("Unclassified original date or clearance instruction in the cure queue.")
        if r["proposed_effective_dofd"] or r["proposed_effective_status_17a"] != "11":
            raise ValueError("Unexpected effective date or status among the selected open reviews.")
        rows.append([r["account"], "Monthly cure review", r["bank_impact_start"], r["bank_impact_end"],
                     r["reporting_as_of"], r["latest_history_month"], r["original_dofd"], r["proposed_effective_dofd"],
                     r["original_status_17a"], r["proposed_effective_status_17a"], action])
    for r in read_source("Metro2_Field25_Source_Exceptions_25000.csv", source):
        if (r["source_field25"], r["effective_field25"], r["date_evidence_gap"], r["exception_reason"],
                r["bank_cure_review_flag"]) != ("", "", "DATE_ABSENT_IN_SOURCE", "DATE_REQUIRED_BY_STATUS", "0"):
            raise ValueError("Source exception or review membership differs from the archived case.")
        rows.append([r["account"], "Source date research", r["bank_impact_start"], r["bank_impact_end"],
                     r["reporting_as_of"], r["latest_history_month"], r["source_field25"], r["effective_field25"],
                     r["source_status_17a"], r["effective_status_17a"], "Research required date"])
    if len({r[0] for r in rows}) != 3178 or len(rows) != 3178 or Counter(r[-1] for r in rows) != {
            "Explicit proposed clear": 2340, "Already blank": 708, "Research required date": 130}:
        raise ValueError("Worklist population, overlap or action totals changed.")
    for r in rows:
        cutoff = date.fromisoformat(r[4])
        latest = date.fromisoformat(r[5])
        if latest != (cutoff.replace(day=1) - timedelta(days=1)).replace(day=1):
            raise ValueError("The latest history month must precede the reporting cutoff by one month.")
    opener = next(r for r in rows if r[0] == "24064")
    if opener[2:10] != ["2023-12-01","2024-01-01","2024-05-01","2024-04-01","2023-11-01","","84","11"]:
        raise ValueError("Worked account's incident, cutoff or source fields changed.")
    buf = io.StringIO(newline="")
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(COLUMNS)
    out.writerows(rows)
    return buf.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Offline upstream repository checkout; omit to retrieve pinned files")
    parser.add_argument("--output", type=Path, help="Write a new CSV; by default verify packaged input.csv")
    args = parser.parse_args()
    data = reconstruct(args.source)
    if args.output:
        with args.output.open("xb") as dest:
            dest.write(data)
    elif data != (HERE / "input.csv").read_bytes():
        raise ValueError("The packaged Metro 2 extract differs from the reconstructed bytes.")
    print("Verified 3,178 distinct accounts: 2,340 proposed clears, 708 already blank, 130 servicing referrals.")
