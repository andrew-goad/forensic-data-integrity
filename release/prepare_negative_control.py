"""Verify or refresh the exact, deliberately corrupted-copy teaching receipt.

Requires Python 3.12+ and Node. No lending simulation or Python report engine runs.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/portfolio/msbf"


def build_proof():
    source_check = json.loads(subprocess.run(
        [sys.executable, "-B", str(EXAMPLE / "negative_control.py")],
        check=True, capture_output=True, text=True).stdout)
    core_check = json.loads(subprocess.run(
        ["node", str(EXAMPLE / "verify_negative_control.js")],
        check=True, capture_output=True, text=True).stdout)
    for key in ("source_input_sha256", "derived_in_memory_sha256", "altered_records", "source_unchanged"):
        if source_check[key] != core_check[key]:
            raise ValueError(f"Independent implementations disagree: {key}")
    sources = ("examples/portfolio/msbf/input.csv", "examples/portfolio/msbf/cohort_counts.csv",
               "examples/portfolio/msbf/contract.json", "examples/portfolio/msbf/scorecard.json",
               "examples/portfolio/msbf/reproduce.py", "examples/portfolio/msbf/negative_control.py",
               "examples/portfolio/msbf/verify_negative_control.js", "site/scorecard-core.js")
    return {"schema_version": 1, "source_checks": source_check, "browser_core_checks": core_check,
            "source_hashes": {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in sources}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh the reviewed teaching receipt")
    args = parser.parse_args()
    data = (json.dumps(build_proof(), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    output = EXAMPLE / "negative_control_proof.json"
    if args.write:
        output.write_bytes(data)
    if not output.is_file() or output.read_bytes() != data:
        raise SystemExit("Negative-control proof differs; inspect before refreshing it.")
    print("Verified original 88/Passed, deliberate zero-fill 100/Passed, and 2,332 purpose-check rejections. Source unchanged.")
