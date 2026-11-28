"""Recreate the analytical CSV or verify its bytes against the public pinned NFL study."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
COMMIT = "e653f638d271336f00e9659f411095eb0c432015"
PATH = "labs/fourth_down/decisions.csv"
URL = f"https://raw.githubusercontent.com/andrew-goad/survival-strategy-framework/{COMMIT}/{PATH}"
EXPECTED = "abe263c6ff02d43fb5118421835e265a78ebd6605279f01c56fbfb1fcc4dcb40"
FIELDS = ["season", "game_id", "play_id", "team", "seconds", "return_seconds", "return_type", "any_return", "minute_return"]


def reconstruct(source=None):
    if source is None:
        with urlopen(URL, timeout=60) as response:
            raw = response.read()
    else:
        raw = (source / PATH).read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("Public decision ledger changed; review its identity before replacing this extract.")
    full = list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))
    rows = [r for r in full if 2020 <= int(r["season"]) <= 2025 and r["action"] == "field_goal" and
            -8 <= int(r["score_margin"]) < 0 and 0 < int(r["seconds"]) <= 300]
    if len(full) != 6012 or len(rows) != 170 or len({(r["game_id"], r["play_id"]) for r in rows}) != len(rows):
        raise ValueError("Unexpected decision count, cohort grain or selection.")
    categories = [0, 0, 0]
    for row in rows:
        clock = int(row["return_seconds"])
        has_return = clock != -1
        full_minute = clock >= 60
        if (clock < -1 or clock > int(row["seconds"]) or has_return != bool(row["return_type"]) or
                has_return != (int(row["return_play"]) >= 0) or has_return != (int(row["return_drive"]) >= 0) or
                int(row["any_return"]) != int(has_return) or int(row["minute_return"]) != int(full_minute)):
            raise ValueError("Later snap fields disagree with the archived outcome.")
        categories[int(has_return) + int(full_minute)] += 1
    gb = [r for r in rows if r["game_id"] == "2020_20_TB_GB" and r["play_id"] == "3728"]
    if categories != [101, 33, 36] or len({r["game_id"] for r in rows}) != 155 or len(gb) != 1 or (
            gb[0]["seconds"], gb[0]["return_seconds"], gb[0]["team"]) != ("129", "-1", "GB"):
        raise ValueError("Recount or worked Green Bay decision differs from the documented case.")
    buf = io.StringIO(newline="")
    out = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n", extrasaction="ignore")
    out.writeheader()
    out.writerows(rows)
    return buf.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Offline checkout of the source repository; omit to download pinned bytes")
    parser.add_argument("--output", type=Path, help="Write a new CSV; by default verify the supplied input.csv")
    args = parser.parse_args()
    data = reconstruct(args.source)
    if args.output:
        with args.output.open("xb") as dest:
            dest.write(data)
    elif data != (HERE / "input.csv").read_bytes():
        raise ValueError("The packaged NFL extract differs from the reconstructed bytes.")
    print("Verified 170 decisions in 155 games: 101 no return, 33 under a minute, 36 with at least 60 seconds.")
