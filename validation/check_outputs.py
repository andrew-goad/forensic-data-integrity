"""Run the actual scorecard CLI on a known CSV and read back all three reports.

    python validation/check_outputs.py --root .
"""
import argparse
import csv
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from pptx import Presentation


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cli(root, *args, succeeds):
    result = subprocess.run(
        [sys.executable, "-B", str(root / "src/forensic_diagnostic_engine.py"), *map(str, args)],
        text=True, capture_output=True,
    )
    require((result.returncode == 0) == succeeds, f"Unexpected CLI status {result.returncode}: {result.stderr}")
    return result


def controlled_input(path):
    names = ["id", "missing_at_limit", "missing_above_limit", "width_at_limit", "width_above_limit",
             "concentration_at_limit", "all_missing", "=1+1", "notes"]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(names)
        for i in range(100):
            value = "x" if i % 2 else "y"
            # 95/5, 94/6 width splits and 99/1 concentrated values exercise the boundary comparisons.
            writer.writerow([
                f"{i:05d}" if i != 2 else "00000",
                "" if i < 10 else " ??? " if i < 20 else value,
                "" if i < 10 else " None " if i < 21 else value,
                value if i < 95 else "xy", value if i < 94 else "xy", "a" if i < 99 else "b",
                "" if i % 2 else "N/A", value, 'a,"b"\r\nc' if i == 3 else value,
            ])


def check_reports(folder):
    report = json.loads((folder / "scorecard.json").read_text(encoding="utf-8"))
    workbook = load_workbook(folder / "Forensic_Audit_Ledger.xlsx", read_only=True, data_only=False)
    summary = dict(list(workbook["Run"].values)[1:])
    checks = {
        "Data records": report["rows"], "Fields": report["field_count"], "Score (0–100)": report["score_pct"],
        "Potential (0–100; density and width deductions restored)": report["potential_pct"],
        "Owner contract": report["contract_status"],
    }
    require(all(summary[k] == val for k, val in checks.items()), "Workbook run summary differs from JSON")
    if report.get("input_sha256"):
        require(summary["Input SHA-256 (CSV runs)"] == report["input_sha256"], "Workbook input digest differs")
    field_rows = list(workbook["Fields"].values)[1:]
    require(len(field_rows) == len(report["columns"]), "Workbook field count differs")
    for row, col in zip(field_rows, report["columns"]):
        require(row[0] == col["field"] and abs(row[1] * 100 - col["score_pct"]) < 1e-8
                and row[2] == ("REVIEW" if col["alerts"] else "PASS")
                and list(row[5:10]) == [col[k] for k in ("observed", "missing", "physical_missing", "placeholder_missing", "distinct")],
                f"Workbook field evidence differs for {col['field']}")
    for sheet, items in [
        ("Findings", [([c["field"]], item) for c in report["columns"] for item in c["alerts"]]),
        ("Contract", [(item["fields"], item) for item in report["contract_findings"]]),
    ]:
        expected = [
            (", ".join(fields), item["rule"], item["count"], item["denominator"],
             ", ".join(map(str, item["record_numbers"])) or None, item["note"])
            for fields, item in items
        ]
        require(list(workbook[sheet].values)[1:] == expected, f"Workbook {sheet} evidence differs from JSON")
    for row in workbook["Fields"].iter_rows(min_row=2):
        require(row[0].data_type != "f", "A source field name became a workbook formula")
    workbook.close()
    slides = Presentation(folder / "Executive_Scorecard.pptx").slides
    text = "\n".join(shape.text for slide in slides for shape in slide.shapes if shape.has_text_frame)
    for token in (f"{report['score_pct']:.1f}%", f"{report['potential_pct']:.1f}%", report["contract_status"],
                  f"{report['rows']:,} data records", f"{report['field_count']:,} fields"):
        require(token in text, f"Executive deck missing {token}")
    require(any(shape.shape_type == 13 for slide in slides for shape in slide.shapes),
            "Executive deck lacks an embedded chart image")
    return report


def verify(root):
    with TemporaryDirectory() as temp:
        work = Path(temp)
        data, rules, out = work / "intake.csv", work / "rules.json", work / "out"
        controlled_input(data)
        rules.write_text(json.dumps({
            "required": ["id","all_missing"], "key": ["id"], "patterns": {"id":"[0-9]{5}"},
            "format_fields": ["width_at_limit","width_above_limit"],
        }), encoding="utf-8")
        run_cli(root, "--input", data, "--contract", rules, "--output", out, succeeds=True)
        report = check_reports(out)
        require(report["input_sha256"] == digest(data), "Input file digest differs")
        fields = {c["field"]: c for c in report["columns"]}
        require(report["rows"] == 100 and report["field_count"] == 9, "Quoted logical records lost")
        expected = {
            "id": (100,0,0,99,100), "missing_at_limit": (80,10,10,2,100),
            "missing_above_limit": (79,10,11,2,70), "width_at_limit": (100,0,0,3,100),
            "width_above_limit": (100,0,0,3,75), "concentration_at_limit": (100,0,0,2,80),
            "all_missing": (0,50,50,0,45), "=1+1": (100,0,0,2,100), "notes": (100,0,0,3,100),
        }
        for field, metrics in expected.items():
            require(tuple(fields[field][k] for k in ("observed","physical_missing","placeholder_missing","distinct","score_pct")) == metrics,
                    f"Incorrect independent count for {field}")
        require(report["score_pct"] == round(770/9,4) and report["potential_pct"] == round(855/9,4),
                "Independent field-average or simulated score differs")
        findings = {item["rule"]: item for item in report["contract_findings"]}
        require(report["contract_status"] == "Review" and set(findings) == {"Required_Missing","Duplicate_Key"}, "Contract scope differs")
        require(findings["Duplicate_Key"]["record_numbers"] == [1,3] and findings["Duplicate_Key"]["denominator"] == 100,
                "Duplicate keys must list both original data records")
        require(findings["Required_Missing"]["count"] == 100, "Missing required records must all count")
        before = {p.name:digest(p) for p in out.iterdir()}
        run_cli(root, "--input", data, "--output", out, succeeds=False)
        require({p.name:digest(p) for p in out.iterdir()} == before, "Refused rerun changed existing outputs")
        demo_path = work / "demo"
        run_cli(root, "--demo", "--output", demo_path, succeeds=True)
        demo = check_reports(demo_path)
        require((demo["rows"], demo["field_count"], demo["score_pct"], demo["potential_pct"]) == (100, 6, 72.5, 81.6667),
                "New DataFrame demo differs from the checked calculation")
        return {
            "result":"pass", "python":platform.python_version(), "pandas":version("pandas"),
            "fixture":{"rows":100,"fields":9,"score_pct":report["score_pct"],"potential_pct":report["potential_pct"],
                       "duplicate_records":[1,3],"csv_sha256":digest(data)},
            "demo":{"rows":100,"fields":6,"score_pct":demo["score_pct"],"potential_pct":demo["potential_pct"]},
            "checked":["threshold boundaries","disjoint missing reasons","quoted comma/escaped quote/CRLF",
                       "fixed-width IDs","Excel literal header","all workbook field and finding rows",
                       "PowerPoint headline, values and embedded chart","refused rerun preserves all three artifacts"],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    print(json.dumps(verify(parser.parse_args().root.resolve()), indent=2))
