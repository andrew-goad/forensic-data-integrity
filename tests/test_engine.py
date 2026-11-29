"""Regression tests for score denominators, data contracts and normal operator outputs."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd
from openpyxl import load_workbook
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from forensic_diagnostic_engine import DataForensicEngine, build_demo, main, read_csv


def audit(frame, **kwargs):
    engine = DataForensicEngine(frame, **kwargs)
    with redirect_stdout(StringIO()):
        engine.run_audit()
    return engine


def by_rule(findings):
    return {i["rule"]: i for i in findings}


class ForensicScoreTests(unittest.TestCase):
    def test_policy_thresholds_keep_exact_decimal_boundaries(self):
        below = "0.19999999999999999999999999999"
        above = "0.20000000000000000000000000001"
        frame = pd.DataFrame({"field": ["a", "b", "c", "d", ""]})
        for threshold, score in [(below, 70), ("0.20", 100), (above, 100)]:
            with self.subTest(threshold=threshold):
                self.assertEqual(audit(frame, null_threshold=threshold).report["score_pct"], score)
        widths = pd.DataFrame({"field": ["a", "b", "c", "d", "ee"]})
        alerts = audit(widths, format_deviation_limit=below, bias_threshold=above).report["columns"][0]["alerts"]
        self.assertEqual(set(by_rule(alerts)), {"Format_Inconsistency"})

    def test_unused_category_cannot_change_observed_widths(self):
        values = ["open", None, "open"]
        categorical = pd.DataFrame({"field": pd.Categorical(values, categories=["open", 7])})
        plain = pd.DataFrame({"field": values})
        self.assertEqual(audit(categorical).report["columns"], audit(plain).report["columns"])

    def test_object_and_nullable_string_missing_values_once(self):
        for dtype in ("object", "string", "category"):
            with self.subTest(dtype=dtype):
                field = pd.Series([float("nan"), " None ", "???", "001", "000", "003"], dtype=dtype)
                r = audit(pd.DataFrame({"field": field})).report["columns"][0]
                self.assertEqual((r["physical_missing"], r["placeholder_missing"], r["missing"], r["distinct"]), (1, 2, 3, 3))
                self.assertEqual(by_rule(r["alerts"])["Density"]["record_numbers"], [1, 2, 3])
                self.assertEqual(r["score_pct"], 70)

    def test_threshold_boundaries(self):
        for blanks, width_short, anomalies in ((20, 4, ()), (21, 4, ("Density", "Format_Inconsistency"))):
            with self.subTest(blanks=blanks):
                # At equality: 20/100 missing and 4/80 short are allowed.
                observed = [f"{i:04}" for i in range(100 - blanks - width_short)] + [str(i) for i in range(width_short)]
                r = audit(pd.DataFrame({"v": [""] * blanks + observed})).report["columns"][0]
                self.assertEqual(tuple(a["rule"] for a in r["alerts"]), anomalies)
        r = audit(pd.DataFrame({"v": ["A"] * 99 + ["B"]})).report["columns"][0]
        self.assertEqual(by_rule(r["alerts"])["Dominant_Bias"]["count"], 99)

    def test_all_missing_and_diagnostic_samples(self):
        r = audit(pd.DataFrame({"v": [None] * 11 + [" N/A "]})).report
        col = r["columns"][0]
        self.assertEqual((r["score_pct"], r["potential_pct"]), (45, 75))
        self.assertEqual(col["observed"], 0)
        self.assertEqual(by_rule(col["alerts"])["Density"]["record_numbers"], list(range(1, 11)))
        self.assertNotIn("Dominant_Bias", by_rule(col["alerts"]))

    def test_default_demo_and_original_entry_points(self):
        e = audit(build_demo())
        self.assertAlmostEqual(e.dataset_score, .725)
        self.assertAlmostEqual(e.simulated_score, .8166666667)
        self.assertTrue(e.plot_buffer.getvalue().startswith(b"\x89PNG"))
        self.assertIn("Alerts", e.column_scores["Status"])
        self.assertEqual(e.report["input_kind"], "dataframe")
        self.assertEqual(e.report["contract_status"], "Not configured")
        self.assertEqual(e.report["columns"][3]["missing"], 40)

    def test_contract_does_not_adjust_an_otherwise_perfect_score(self):
        f = pd.DataFrame({"id": ["01", "02", "02", ""], "yy": ["AA", "BB", "CC", "DD"]})
        e = audit(f, null_threshold=1, contract={"key": ["id"], "required": ["missing", "id"], "patterns": {"yy": "[AB]{2}"}})
        self.assertEqual(e.report["score_pct"], 100)
        self.assertEqual(e.report["contract_status"], "Review")
        a = by_rule(e.report["contract_findings"])
        self.assertEqual((a["Duplicate_Key"]["count"], a["Duplicate_Key"]["denominator"], a["Duplicate_Key"]["record_numbers"]), (2, 3, [2, 3]))
        self.assertEqual(a["Pattern_Mismatch"]["record_numbers"], [3, 4])
        self.assertEqual(a["Key_Missing"]["record_numbers"], [4])
        self.assertEqual(a["Required_Missing"]["record_numbers"], [4])
        self.assertEqual(a["Missing_Field"]["fields"], ["missing"])

    def test_composite_key_and_custom_placeholder(self):
        f = pd.DataFrame({"id": ["01", "01", "01"], "period": ["NA", "NA", "NB"]}, index=[7, 9, 21])
        r = audit(f, contract={"key": ["id", "period"], "null_tokens": []}).report
        a = by_rule(r["contract_findings"])
        self.assertEqual(list(a), ["Duplicate_Key"])
        self.assertEqual(a["Duplicate_Key"]["record_numbers"], [1, 2])

    def test_same_length_format_error_needs_an_explicit_pattern(self):
        r = audit(pd.DataFrame({"id": ["0001", "00X2"], "note": ["A", "long prose"]}),
                  contract={"format_fields": ["id"], "patterns": {"id": "[0-9]{4}"}}).report
        self.assertEqual(r["score_pct"], 100)
        self.assertEqual(r["contract_findings"][0]["record_numbers"], [2])
        self.assertEqual(r["contract_status"], "Review")

    def test_state_resets_on_reuse_and_invalid_input(self):
        e = audit(pd.DataFrame({"old": [None, None]}))
        e.df = pd.DataFrame({"new": [1, 2, 3]})
        with redirect_stdout(StringIO()):
            e.run_audit()
        self.assertEqual(list(e.column_scores), ["new"])
        self.assertEqual(e.red_flags, {})
        e.df = pd.DataFrame()
        with self.assertRaises(ValueError):
            e.run_audit()
        self.assertIsNone(e.report)
        with self.assertRaises(ValueError):
            e.export_to_excel()

    def test_threshold_provenance_retains_extra_precision(self):
        field = pd.DataFrame({"x": ["A", "B", "C", "D", ""]})
        exact = "0.1999999999999999999999"
        r = audit(field, null_threshold=exact).report
        self.assertEqual(r["policy"]["exact_decimal_thresholds"]["null_threshold"], exact)
        self.assertIn("Density", by_rule(r["columns"][0]["alerts"]))

    def test_invalid_contract_or_threshold(self):
        for value in ({"required": "name"}, {"patterns": {"id": "["}}, {"key": ["id", "id"]}, {"bogus": []}, {"null_tokens": "na"}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                DataForensicEngine(pd.DataFrame({"id": ["1"]}), contract=value)
        for threshold in (-1, 1.1, float("nan"), "infinity"):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                DataForensicEngine(pd.DataFrame({"id": ["1"]}), null_threshold=threshold)


class OperatorTests(unittest.TestCase):
    def test_end_to_end_outputs_identities_and_inert_field_names(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv_file, contract, out = root/"in.csv", root/"rules.json", root/"out"
            raw = '\ufeff=1+1,comment\r\n001,"row\ncontinued"\r\n002,valid\r\n002,other\r\n'.encode()
            csv_file.write_bytes(raw)
            contract.write_text('{"key":["=1+1"],"format_fields":[]}', encoding="utf-8")
            df, digest = read_csv(csv_file)
            self.assertEqual(df.iloc[0, 0], "001")
            self.assertEqual(df.iloc[0, 1], "row\ncontinued")
            with redirect_stdout(StringIO()):
                main(["--input", str(csv_file), "--contract", str(contract), "--output", str(out)])
            self.assertEqual({f.name for f in out.iterdir()}, {"scorecard.json", "Forensic_Audit_Ledger.xlsx", "Executive_Scorecard.pptx"})
            result = json.loads((out / "scorecard.json").read_text())
            self.assertEqual(result["input_sha256"], sha256(raw).hexdigest())
            self.assertEqual(digest, result["input_sha256"])
            self.assertEqual(result["contract_sha256"], sha256(contract.read_bytes()).hexdigest())
            self.assertEqual(result["contract_findings"][0]["record_numbers"], [2, 3])
            book = load_workbook(out / "Forensic_Audit_Ledger.xlsx")
            self.assertEqual(book.sheetnames[0], "Fields")
            self.assertEqual(book["Fields"]["A2"].value, "=1+1")
            self.assertEqual(book["Fields"]["A2"].data_type, "s")
            self.assertEqual(book["Contract"]["E2"].value, "2, 3")
            self.assertFalse(any(c.data_type == "f" for sheet in book for row in sheet for c in row))
            book.close()
            slide = Presentation(out / "Executive_Scorecard.pptx").slides[0]
            visible = "\n".join(s.text for s in slide.shapes if s.has_text_frame)
            self.assertIn("Review", visible)
            self.assertIn("100.0%", visible)

    def test_invalid_csv(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"bad.csv"
            for payload in [b"", b"id\n", b"a,a\n1,2", b"id, \n1,2", b"a,b\n1", b'a\n"unterminated',
                            b'a\n\xff', b'a\n\0', b'a\n1\n\n']:
                with self.subTest(payload=payload):
                    p.write_bytes(payload)
                    with self.assertRaises((ValueError, UnicodeError, csv.Error)):
                        read_csv(p)

    def test_refuse_existing_paths_and_bad_contract(self):
        with TemporaryDirectory() as tmp, redirect_stderr(StringIO()):
            root = Path(tmp)
            src = root / "in.csv"
            src.write_text("id\n001\n")
            before = src.read_bytes()
            with self.assertRaises(SystemExit) as exc:
                main(["--input", str(src), "--output", str(src)])
            self.assertEqual(exc.exception.code, 2)
            self.assertEqual(src.read_bytes(), before)
            contract, out = root / "contract.json", root / "new"
            for contents in ['{"required":[],"required":["id"]}', "null", "[1]"]:
                contract.write_text(contents)
                with self.assertRaises(SystemExit):
                    main(["--input", str(src), "--contract", str(contract), "--output", str(out)])
                self.assertFalse(out.exists())

    def test_failed_artifact_write_leaves_no_partial_run(self):
        with TemporaryDirectory() as tmp, redirect_stderr(StringIO()), redirect_stdout(StringIO()):
            out = Path(tmp)/"new"
            with patch.object(DataForensicEngine, "export_to_pptx", side_effect=OSError("write interrupted")), self.assertRaises(SystemExit):
                main(["--demo", "--output", str(out)])
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
