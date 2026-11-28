"""Verify the published game inventory and its scoped scorecard projection."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REVISION = "e653f638d271336f00e9659f411095eb0c432015"
RELATIVE = "labs/abs_challenges/forecast_study/data/game-audit.csv"
URL = f"https://raw.githubusercontent.com/andrew-goad/survival-strategy-framework/{REVISION}/{RELATIVE}"
SOURCE_DIGEST = "c141182ae7a67eb7d72f1f0530bae0e715cacc7398b63e9ebb4a6da3a343c673"
FIELDS = ["game_date", "game_pk", "disposition", "regular_takes", "tracked_regulation_reviews",
          "geometry_disagreements", "missing_tracking"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def recount(data):
    rows = list(csv.DictReader(StringIO(data.decode("utf-8"))))
    require(len(rows) == 2430 and len({r["game_pk"] for r in rows}) == len(rows), "Season coverage or game key differs")
    included = [r for r in rows if r["disposition"] == "included"]
    excluded = [r for r in rows if r["disposition"] != "included"]
    require(len(included) == 2422 and len(excluded) == 8, "Game disposition differs")
    require(all(all(r[f] == "" for f in FIELDS[3:]) for r in excluded), "Excluded games carry observations")
    require(all(all(r[f].isdigit() for f in FIELDS[3:]) for r in included), "Included game lacks its counts")
    totals = {f: sum(int(r[f]) for r in included) for f in FIELDS[3:]}
    require(list(totals.values()) == [366426, 10339, 5, 198], "Published coverage totals differ")
    require(sum(int(r["missing_tracking"]) > 0 for r in included) == 22, "Tracking-gap game count differs")
    require(sum(int(r["geometry_disagreements"]) > 0 for r in included) == 5, "Disagreement game count differs")
    counts = Counter(r["disposition"] for r in excluded)
    require(counts["No ABS at non-equipped venue"] == 4 and len(counts) == 5, "Exclusions differ")
    return totals


def project(raw):
    require(sha256(raw).hexdigest() == SOURCE_DIGEST, "Original season game inventory bytes changed")
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, FIELDS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    writer.writerows(csv.DictReader(StringIO(raw.decode("utf-8"))))
    return stream.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--upstream", action="store_true")
    group.add_argument("--source", type=Path, help="Local pinned game-audit.csv")
    args = parser.parse_args()
    data = (HERE / "input.csv").read_bytes()
    if args.upstream or args.source:
        if args.source:
            source = args.source.read_bytes()
        else:
            with urlopen(URL, timeout=40) as response:
                source = response.read()
        require(project(source) == data, "Released projection differs from pinned upstream")
    print(recount(data))
