"""Replay the two FDA counting units offline or check a saved openFDA response."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLUMNS = ("report_date", "recall_number", "event_id")


def project(rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(sorted(rows, key=lambda row: (row["report_date"], row["recall_number"])))
    return stream.getvalue().encode("utf-8")


def count_units(records):
    if any(not all(row[column] for column in COLUMNS) for row in records):
        raise ValueError("Missing counting key or reporting date")
    if not all("20240101" <= row["report_date"] <= "20240131" for row in records):
        raise ValueError("Reporting date outside January 2024")
    events = Counter(row["event_id"] for row in records)
    return {
        "product_recall_records": len(records),
        "distinct_recall_numbers": len({row["recall_number"] for row in records}),
        "distinct_event_ids": len(events),
        "event_ids_covering_multiple_records": sum(n > 1 for n in events.values()),
        "records_whose_event_id_repeats": sum(n for n in events.values() if n > 1),
        "records_for_event_93644": events["93644"],
    }


def verify(response):
    frozen = (HERE / "input.csv").read_bytes()
    receipt = json.loads((HERE / "evidence.json").read_bytes())
    records = list(csv.DictReader(StringIO(frozen.decode("utf-8"))))
    if sha256(frozen).hexdigest() != receipt["csv_sha256"] or project(records) != frozen:
        raise ValueError("Frozen three-column CSV differs")
    result = count_units(records)
    if result != receipt["counts"]:
        raise ValueError("Frozen counts differ")
    if response:
        raw = response.read_bytes()
        source = json.loads(raw)
        page = source["meta"]["results"]
        if page["skip"] != 0 or len(source["results"]) != page["total"]:
            raise ValueError("Response does not include every record in the query")
        if project(source["results"]) != frozen:
            raise ValueError("Response has different identifiers or reporting dates from the saved study")
        same_bytes = sha256(raw).hexdigest() == receipt["response_sha256"]
        print("Response bytes match saved vintage." if same_bytes else
              "Response bytes differ from saved vintage. The complete three-column projection matches.")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--response", type=Path, help="optional raw JSON from the documented FDA query")
    verify(parser.parse_args().response)
