"""Verify the frozen mortgage study input, scorecard, and horizon/label consistency."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from datetime import date
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

CASE = Path(__file__).resolve().parent
sys.path.insert(0, str(CASE.parents[2] / "src"))
from forensic_diagnostic_engine import DataForensicEngine, read_contract, read_csv

SOURCE_HASH = "e511d128fc0a9bb644858a639d05b3309324b5141150308cca3c7e140aa40a70"
CUTOFF = date(2026, 1, 1)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def horizon_exceptions(rows):
    """A non-event from this completed-window study must have all four releases."""
    return [n for n, r in enumerate(rows, 1) if r["hit"] == "0" and int(r["releases_seen"]) != 4]


def profile(frame, contract):
    with redirect_stdout(StringIO()):
        return DataForensicEngine(frame, contract=contract).run_audit()


def verify(upstream):
    path = CASE / "input.csv"
    source = path.read_bytes()
    check(sha256(source).hexdigest() == SOURCE_HASH, "Pinned derived starting-week table differs.")
    if upstream is not None:
        check(upstream.read_bytes() == source, "Upstream starting-week table differs from the frozen study.")
    records = list(csv.DictReader(StringIO(source.decode("utf-8"))))
    origins = [date.fromisoformat(r["origin"]) for r in records]
    ends = [date.fromisoformat(r["fourth_release"]) for r in records]
    check(len(origins) == len(set(origins)) == 203 and origins == sorted(origins), "Origin grain differs.")
    # The series uses the actual weekly release calendar, including holiday shifts.
    calendar = sorted(set(origins + ends))
    check(len(calendar) == 207 and all(calendar[calendar.index(s) + 4] == e for s, e in zip(origins, ends)),
          "The fourth observed release must agree with the saved horizon date.")
    check(not horizon_exceptions(records), "A censored window has too few observations.")
    counts = Counter((int(r["releases_seen"]), int(r["hit"])) for r in records)
    check(counts == {(1, 1): 3, (2, 1): 9, (3, 1): 8, (4, 1): 6, (4, 0): 177}, "Event counts differ.")
    starts_before = sum(s < CUTOFF for s in origins)
    ended_before = sum(e < CUTOFF for e in ends)
    pending = [s.isoformat() for s, e in zip(origins, ends) if s < CUTOFF <= e]
    check((starts_before, ended_before) == (160, 156) and pending ==
          ["2025-12-11", "2025-12-18", "2025-12-24", "2025-12-31"], "Training cutoff differs.")
    frame, file_hash = read_csv(path)
    contract, contract_hash = read_contract(CASE / "contract.json")
    result = profile(frame, contract)
    result.update(input_kind="csv", input_sha256=file_hash, contract_sha256=contract_hash)
    check(result == json.loads((CASE / "scorecard.json").read_text()), "Stored scorecard differs from the executable.")
    check(result["score_pct"] == 100 and result["contract_status"] == "Passed", "Genuine field checks differ.")
    # Keep this error in memory; the checked-in extract always retains the original labels.
    index = origins.index(date(2024, 9, 19))
    altered = frame.copy()
    altered.at[index, "releases_seen"] = "3"
    bad = profile(altered, contract)
    case_violations = horizon_exceptions(altered.to_dict("records"))
    check(bad["score_pct"] == 100 and bad["contract_status"] == "Passed" and case_violations == [index + 1],
          "The control must isolate the cross-field domain rule.")
    return {"source_sha256": file_hash, "decision_weeks": len(records), "score": result["score_pct"],
            "contract": result["contract_status"], "hits": sum(n for (time, event), n in counts.items() if event),
            "duration_four": counts[(4, 1)] + counts[(4, 0)], "fourth_release_hits": counts[(4, 1)],
            "censored_on_fourth": counts[(4, 0)], "starts_before_2026": starts_before,
            "completed_windows_before_2026": ended_before, "unfinished_origins": pending,
            "controlled_cross_field_failure_record": index + 1}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, help="Optional origins.csv from the pinned Survival repository")
    args = parser.parse_args()
    print(json.dumps(verify(args.upstream), indent=2))
