"""Reproduce the source audit of the March 2026 engine in a temporary folder."""
import argparse
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import platform
import runpy
import subprocess
from tempfile import TemporaryDirectory
import warnings

import numpy as np
import pandas as pd

COMMIT = "6654869c244e74eaaad9794e3130c6151b9882a2"
SOURCE = "src/forensic_diagnostic_engine.py"


def measure(original, frame):
    engine = original(frame)
    with redirect_stdout(StringIO()), warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            engine.run_audit()
        except (IndexError, TypeError, ValueError, ZeroDivisionError) as exc:
            return {"error": type(exc).__name__, "message": str(exc)}
    score = float(engine.dataset_score)
    return {
        "score_pct": round(100 * score, 2) if np.isfinite(score) else None,
        "columns": engine.column_scores,
        "warnings": sorted({str(item.message) for item in captured}),
    }


def replay(repo):
    raw = subprocess.check_output(["git", "-C", str(repo), "show", f"{COMMIT}:{SOURCE}"])
    with TemporaryDirectory() as directory:
        historical = Path(directory) / "original.py"
        historical.write_bytes(raw)
        with redirect_stdout(StringIO()) as demo_out:
            original = runpy.run_path(str(historical), run_name="__main__")
        scenarios = {
            "two_physical_gaps_in_four": pd.DataFrame({"v": pd.Series([np.nan, np.nan, "A", "A"], dtype=object)}),
            "two_literal_none_tokens_in_four": pd.DataFrame({"v": pd.Series(["None", "None", "A", "B"], dtype=object)}),
            "nullable_text_one_hidden_gap_in_four": pd.DataFrame({"v": pd.Series(["???", "A", "B", "C"], dtype="string")}),
            "all_physical_gaps": pd.DataFrame({"v": pd.Series([np.nan, np.nan], dtype=object)}),
            "header_without_records": pd.DataFrame({"v": pd.Series([], dtype=object)}),
            "no_fields": pd.DataFrame(),
        }
        return {
            "commit": COMMIT, "source_sha256": hashlib.sha256(raw).hexdigest(),
            "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__,
            "demo_stdout": demo_out.getvalue().strip(),
            "demo_missing_alerts": original["engine"].column_scores["Legacy_Field"]["Alerts"],
            "scenarios": {name: measure(original["DataForensicEngine"], df) for name, df in scenarios.items()},
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1],
                        help="Full Git checkout containing the historical commit")
    args = parser.parse_args()
    print(json.dumps(replay(args.repo), indent=2, allow_nan=False))
