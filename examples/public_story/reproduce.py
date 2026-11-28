"""Recount storm-day flights from BTS and verify the saved teaching slice, using the Python standard library."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO, TextIOWrapper
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCE = "https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2013_2.zip?download=full"
ARCHIVE_SHA256 = "2d80d120b9c6827be1019ae4ec15a62efe3ea5b7314592e5c9d4928922e55023"
MEMBER = "On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2013_2.csv"
DATE = "2013-02-08"
ORIGINS = {"EWR", "JFK", "LGA"}
FIELDS = ["origin", "destination", "carrier", "flight_number", "scheduled_departure",
          "arrival_delay_minutes", "cancelled", "diverted", "cancellation_code"]


def whole_number(value):
    if value == "":
        return ""
    number = Decimal(value)
    if number != number.to_integral_value():
        raise ValueError(f"Expected an integer in the source, received {value!r}")
    return str(int(number))


def summarize(rows):
    measured = [int(row[5]) for row in rows if row[5] != ""]
    return {
        "scheduled": len(rows), "delay_reported": len(measured),
        "on_time": sum(value < 15 for value in measured),
        "late_15_or_more": sum(value >= 15 for value in measured),
        "cancelled": sum(row[6] == "1" for row in rows),
        "diverted": sum(row[7] == "1" for row in rows),
        "weather_coded_cancellations": sum(row[6] == "1" and row[8] == "B" for row in rows),
    }


def reconstruct(archive):
    if sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("BTS archive differs from the pinned edition. Review the new source before comparison.")
    rows = []
    diversion_records = []
    source_count = 0
    with ZipFile(archive) as zipped, zipped.open(MEMBER) as binary, TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            source_count += 1
            if r["FlightDate"] != DATE or r["Origin"] not in ORIGINS:
                continue
            delay = whole_number(r["ArrDelay"])
            cancelled, diverted = whole_number(r["Cancelled"]), whole_number(r["Diverted"])
            on_time = delay != "" and int(delay) < 15
            if cancelled not in {"0", "1"} or diverted not in {"0", "1"}:
                raise ValueError("Unexpected cancellation or diversion indicator.")
            if int(cancelled) + int(diverted) + int(delay != "") != 1:
                raise ValueError("The three flight states do not partition this sample.")
            if (delay == "") != (r["ArrDel15"] == "") or (delay != "" and int(whole_number(r["ArrDel15"])) != int(not on_time)):
                raise ValueError("Computed 15-minute grouping differs from the published BTS indicator.")
            if (cancelled == "1") != (r["CancellationCode"] in {"A", "B", "C", "D"}):
                raise ValueError("Cancellation reason and flag disagree in the selected sample.")
            if diverted == "1":
                diversion_records.append({
                    "origin": r["Origin"], "destination": r["Dest"], "scheduled_departure": r["CRSDepTime"],
                    "first_diversion_airport": r["Div1Airport"], "reached_destination": whole_number(r["DivReachedDest"]),
                    "diverted_arrival_delay_minutes": whole_number(r["DivArrDelay"]),
                })
            rows.append((r["Origin"], r["Dest"], r["Reporting_Airline"], r["Flight_Number_Reporting_Airline"],
                         r["CRSDepTime"], delay, cancelled, diverted, r["CancellationCode"]))
    if not rows:
        raise ValueError("No records for the selected date and airports.")
    rows.sort(key=lambda r: (r[0], r[4], r[2], int(r[3]), r[1]))
    key_fields = {(r[0], r[2], r[3], r[4]) for r in rows}
    if len(key_fields) != len(rows):
        raise ValueError("Repeated flight identity in this single-date slice.")
    text = StringIO(newline="")
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)
    data = text.getvalue().encode("utf-8")
    ledger = {
        "source_url": SOURCE, "archive_sha256": ARCHIVE_SHA256, "source_csv": MEMBER,
        "source_month_rows": source_count, "flight_date": DATE, "input_sha256": sha256(data).hexdigest(),
        "all_flights": summarize(rows), "diversion_records": diversion_records,
        "by_origin": {code: summarize([r for r in rows if r[0] == code]) for code in sorted(ORIGINS)},
        "before_noon_local": summarize([r for r in rows if int(r[4]) < 1200]),
        "noon_or_later_local": summarize([r for r in rows if int(r[4]) >= 1200]),
    }
    return {"input.csv": data, "evidence.json": (json.dumps(ledger, indent=2) + "\n").encode("utf-8")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive", type=Path, help="Path to the official February 2013 BTS reporting-carrier ZIP")
    source.add_argument("--fetch", action="store_true", help="Download the pinned public ZIP to a temporary file")
    parser.add_argument("--output", type=Path, help="Write the rebuilt CSV and ledger to a new directory")
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        path = args.archive
        if args.fetch:
            path = Path(temp) / "february-2013.zip"
            with urlopen(Request(SOURCE, headers={"User-Agent": "ForensicScorecard-Reproduction/1.0"}), timeout=120) as remote, path.open("wb") as out:
                shutil.copyfileobj(remote, out)
        rebuilt = reconstruct(path)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        for filename, data in rebuilt.items():
            (args.output / filename).write_bytes(data)
        print(f"Rebuilt {len(rebuilt)} files in {args.output}")
    else:
        for filename, data in rebuilt.items():
            if (HERE / filename).read_bytes() != data:
                raise SystemExit("Rebuilt file differs: " + filename)
        print("BTS source, frozen flight rows and calculation ledger match.")


if __name__ == "__main__":
    main()
