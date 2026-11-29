"""Andrew R. Goad's forensic intake scorecard.

Run the original synthetic demonstration with no arguments. To produce operational
outputs, supply --input FILE.csv --output NEW_DIRECTORY, optionally with --contract.
The column score summarizes the four published diagnostics; contract checks are
a separate test of the data owner's rules.
"""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from decimal import Decimal, InvalidOperation, MAX_EMAX, MIN_EMIN, localcontext
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import pandas as pd


NULL_THRESHOLD = 0.20
FORMAT_DEVIATION_LIMIT = 0.05
BIAS_THRESHOLD = 0.99
WEIGHTS = {"Density": 0.30, "Format_Inconsistency": 0.25, "Dominant_Bias": 0.20, "Zero_Variance": 0.25}
STRING_NULLS = ["nan", "null", "na", "n/a", "none", "undefined", "???", ".", ""]
SAMPLE_LIMIT = 10


def _share(value):
    try:
        ratio = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("Thresholds must be numbers between 0 and 1.") from exc
    if not ratio.is_finite() or not 0 <= ratio <= 1:
        raise ValueError("Thresholds must be between 0 and 1 inclusive.")
    return ratio


def _threshold_count(share, records):
    # A threshold can have more significant digits than the default Decimal context.
    # Preserve its full coefficient when converting a proportion to a record count.
    with localcontext() as ctx:
        ctx.prec = len(share.as_tuple().digits) + len(str(records))
        ctx.Emin, ctx.Emax = MIN_EMIN, MAX_EMAX
        return share * records


def _field_list(obj, key):
    values = obj.get(key, [])
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"Contract {key} must be an array of field names.")
    if len(set(values)) != len(values):
        raise ValueError(f"Duplicate field in contract {key}.")
    return values


def _validate_contract(contract):
    if not isinstance(contract, dict):
        raise ValueError("The contract must be a JSON object.")
    allowed = {"required", "key", "patterns", "format_fields", "null_tokens"}
    unknown = set(contract) - allowed
    if unknown:
        raise ValueError(f"Unknown contract option: {sorted(unknown)[0]}")
    for key in ("required", "key", "format_fields"):
        names = _field_list(contract, key)
        if names:
            _headers(names)
    patterns = contract.get("patterns", {})
    if not isinstance(patterns, dict):
        raise ValueError("Contract patterns must map field names to regular expressions.")
    for name, pattern in patterns.items():
        if not isinstance(name, str) or not name.strip() or not isinstance(pattern, str):
            raise ValueError("Each pattern must have a field name and a string expression.")
        _headers([name])
        try:
            re.compile(pattern)
        except re.error as exc:
            raise ValueError(f"Invalid pattern for {name}: {exc}") from exc
    tokens = contract.get("null_tokens", STRING_NULLS)
    if not isinstance(tokens, list) or any(not isinstance(t, str) for t in tokens):
        raise ValueError("Contract null_tokens must be a list of strings.")


def _headers(names):
    if not names or any(not h.strip() for h in names):
        raise ValueError("An input header is empty.")
    if len(set(names)) != len(names):
        raise ValueError("Input headers must be unique.")
    # Header labels are displayed in the Excel, JSON and presentation artifacts.
    if any(any(ord(c) < 32 for c in name) or len(name) > 32767 for name in names):
        raise ValueError("A header cannot contain control characters or exceed 32767 characters.")


def read_csv(path):
    """Read strict, rectangular UTF-8 CSV without type guessing or NA coercion."""
    raw = Path(path).read_bytes()
    if b"\x00" in raw:
        raise ValueError("CSV contains a NUL byte. Use UTF-8 text.")
    reader = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    headers = next(reader, [])
    _headers(headers)
    records = []
    for number, row in enumerate(reader, 1):
        if len(row) != len(headers):
            raise ValueError(f"Data record {number} has {len(row)} fields; expected {len(headers)}.")
        records.append(row)
    if not records:
        raise ValueError("The input has no data records.")
    return pd.DataFrame(records, columns=headers, dtype=object), hashlib.sha256(raw).hexdigest()


def _finding(rule, count, denom, indices, note):
    return {"rule": rule, "count": int(count), "denominator": int(denom),
            "record_numbers": [int(i) + 1 for i in indices[:SAMPLE_LIMIT]], "note": note}


def _samples(series, mode):
    # Only record positions are disclosed; raw field values stay with the operator.
    return series.index[series.eq(mode)][:SAMPLE_LIMIT]


class DataForensicEngine:
    def __init__(self, df, *, contract=None, null_threshold=NULL_THRESHOLD,
                 format_deviation_limit=FORMAT_DEVIATION_LIMIT, bias_threshold=BIAS_THRESHOLD):
        self.df = df
        self.contract = {} if contract is None else deepcopy(contract)
        _validate_contract(self.contract)
        self.null_threshold = _share(null_threshold)
        self.format_deviation_limit = _share(format_deviation_limit)
        self.bias_threshold = _share(bias_threshold)
        self.tokens = {t.strip().lower() for t in self.contract.get("null_tokens", STRING_NULLS)}
        self.column_scores = {}
        self.red_flags = {}
        self.dataset_score = 0.0
        self.simulated_score = 0.0
        self.plot_buffer = None
        self.report = None

    def _profile(self, field, series):
        total = len(series)
        # Count physical missingness and placeholders once, across pandas dtypes.
        physical = series.isna() | series.map(lambda v: isinstance(v, str) and v == "").fillna(False).astype(bool)
        placeholder = (~physical) & series.map(lambda v: isinstance(v, str) and v.strip().lower() in self.tokens).fillna(False).astype(bool)
        missing = physical | placeholder
        observed = series[~missing]
        observed_n = len(observed)
        missing_n = total - observed_n
        try:
            frequencies = Counter(observed)
        except TypeError as exc:
            raise ValueError(f"Field {field} contains a non-scalar value.") from exc
        distinct = len(frequencies)
        alerts = []
        if missing_n > _threshold_count(self.null_threshold, total):
            alerts.append(_finding("Density", missing_n, total, series.index[missing],
                                   "Missing cells exceed the density threshold. Check source coverage and sentinel definitions."))
        if observed_n:
            mode, count = frequencies.most_common(1)[0]
            if count >= _threshold_count(self.bias_threshold, observed_n):
                alerts.append(_finding("Dominant_Bias", count, observed_n, _samples(observed, mode),
                                       "One value dominates the observed cells. Confirm whether the field is expected to be concentrated."))
            use_length = "format_fields" not in self.contract or field in self.contract["format_fields"]
            if use_length and all(isinstance(v, str) for v in frequencies):
                widths = observed.astype(object).map(len)
                width, width_n = Counter(widths).most_common(1)[0]
                outliers = observed_n - width_n
                if outliers > _threshold_count(self.format_deviation_limit, observed_n):
                    alerts.append(_finding("Format_Inconsistency", outliers, observed_n, widths.index[widths.ne(width)],
                                           f"Observed text varies from the most common width ({width} characters). Confirm the field specification."))
        if distinct <= 1:
            alerts.append(_finding("Zero_Variance", observed_n, observed_n, observed.index,
                                   f"{distinct} distinct observed values. Check whether the field is meant to vary."))
        score = 100 - sum(round(100 * WEIGHTS[a["rule"]]) for a in alerts)
        return {"field": field, "observed": observed_n, "missing": missing_n,
                "physical_missing": int(physical.sum()), "placeholder_missing": int(placeholder.sum()),
                "distinct": distinct, "score_pct": score, "alerts": alerts}, missing

    def _contract_checks(self, data, masks):
        findings = []
        required = self.contract.get("required", [])
        key = self.contract.get("key", [])
        patterns = self.contract.get("patterns", {})
        referred = dict.fromkeys([*required, *key, *patterns, *self.contract.get("format_fields", [])])
        for field in referred:
            if field not in data:
                findings.append({"fields": [field], **_finding("Missing_Field", 1, 1, [],
                                  "The named field is absent from the submitted header.")})
        for field in required:
            if field in data and masks[field].any():
                bad = data.index[masks[field]]
                findings.append({"fields": [field], **_finding("Required_Missing", len(bad), len(data), bad,
                                 "A required field is missing on these data records.")})
        if key and all(k in data for k in key):
            incomplete = pd.concat([masks[k] for k in key], axis=1).any(axis=1)
            if incomplete.any():
                bad = data.index[incomplete]
                findings.append({"fields": key, **_finding("Key_Missing", len(bad), len(data), bad,
                                 "At least one key component is missing.")})
            complete = data.loc[~incomplete, key]
            duplicated = complete.duplicated(keep=False)
            if duplicated.any():
                bad = complete.index[duplicated]
                findings.append({"fields": key, **_finding("Duplicate_Key", len(bad), len(complete), bad,
                                 "These records share a complete key. Investigate all members before selecting an occurrence.")})
        for field, pattern in patterns.items():
            if field in data:
                observed = data.loc[~masks[field], field]
                ok = observed.astype(str).str.fullmatch(pattern)
                bad = observed.index[~ok]
                if len(bad):
                    findings.append({"fields": [field], **_finding("Pattern_Mismatch", len(bad), len(observed), bad,
                                     "The observed field does not match the owner's full-field expression.")})
        return findings

    def run_audit(self):
        """Recompute the original 0–1 API scores and a machine-readable audit."""
        self.report = None
        self.plot_buffer = None
        self.column_scores = {}
        self.red_flags = {}
        self.dataset_score = self.simulated_score = 0.0
        if not isinstance(self.df, pd.DataFrame) or self.df.empty:
            raise ValueError("The input must be a DataFrame with at least one field and one data record.")
        data = self.df.reset_index(drop=True).copy(deep=False)
        names = list(map(str, data.columns))
        _headers(names)
        data.columns = names
        columns, masks = [], {}
        for name in names:
            profile, masks[name] = self._profile(name, data[name])
            columns.append(profile)
        findings = self._contract_checks(data, masks)
        score = sum(c["score_pct"] for c in columns) / len(columns)
        recoverable = sum(round(WEIGHTS[a["rule"]]*100) for c in columns for a in c["alerts"]
                          if a["rule"] in ("Density", "Format_Inconsistency"))
        potential = score + recoverable / len(columns)
        self.column_scores = {c["field"]: {"Score": c["score_pct"] / 100,
                              "Alerts": {a["rule"]: a["note"] for a in c["alerts"]}} for c in columns}
        self.red_flags = {k: v["Alerts"] for k, v in self.column_scores.items() if v["Alerts"]}
        self.dataset_score, self.simulated_score = score / 100, potential / 100
        active = any(self.contract.get(k) for k in ("required", "key", "patterns"))
        status = "Review" if findings else ("Passed" if active else "Not configured")
        self.report = {
            "schema_version": 1, "input_kind": "dataframe", "input_sha256": None, "contract_sha256": None,
            "rows": len(data), "field_count": len(names),
            "score_pct": round(score, 4), "potential_pct": round(potential, 4),
            "contract_status": status, "contract_findings": findings, "columns": columns,
            "policy": {"null_threshold": float(self.null_threshold), "format_deviation_limit": float(self.format_deviation_limit),
                       "bias_threshold": float(self.bias_threshold), "weights": dict(WEIGHTS), "contract": self.contract,
                       "null_tokens": sorted(self.tokens), "sample_limit": SAMPLE_LIMIT},
        }
        thresholds = {"null_threshold": self.null_threshold, "format_deviation_limit": self.format_deviation_limit,
                      "bias_threshold": self.bias_threshold}
        # A high-precision command-line value can straddle an equality boundary.
        # Preserve its exact decimal form when JSON's ordinary float loses precision.
        for name, ratio in thresholds.items():
            if Decimal(str(float(ratio))) != ratio:
                self.report["policy"].setdefault("exact_decimal_thresholds", {})[name] = str(ratio)
        self._plot_scores()
        self._generate_scorecard()
        return self.report

    def _generate_scorecard(self):
        print(f"Dataset Score: {self.dataset_score:.2%}")
        print(f"Simulated Score after fixes: {self.simulated_score:.2%}")
        print(f"Contract checks: {self.report['contract_status']}")

    def _ready(self):
        if self.report is None:
            raise ValueError("Run the audit before exporting a scorecard.")

    def _plot_scores(self):
        from matplotlib.figure import Figure
        self._ready()
        ranked = sorted(self.report["columns"], key=lambda item: item["score_pct"])[:7]
        fig = Figure(figsize=(6.0, 3.1), layout="constrained")
        ax = fig.subplots()
        ax.barh(range(len(ranked)), [c["score_pct"] for c in ranked], color="#076b63")
        ax.set_yticks(range(len(ranked)), [c["field"][:27] for c in ranked], fontsize=9)
        for label in ax.get_yticklabels():
            label.set_parse_math(False)
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Column score (out of 100)")
        ax.set_title(f"Lowest-scoring fields · {len(ranked)} of {self.report['field_count']}")
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=120)
        buf.seek(0)
        self.plot_buffer = buf

    def export_to_excel(self, filename="Forensic_Audit_Ledger.xlsx"):
        """Write a local ledger. All input-derived labels are explicit Excel text."""
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
        self._ready()
        book = Workbook()
        book.remove(book.active)

        def sheet(name, headers, rows, widths):
            tab = book.create_sheet(name)
            for row_index, values in enumerate([headers, *rows], 1):
                for col_index, value in enumerate(values, 1):
                    cell = tab.cell(row=row_index, column=col_index, value=value)
                    if isinstance(value, str):
                        cell.data_type = "s"
            for cell in tab[1]:
                cell.fill = PatternFill("solid", fgColor="163B48")
                cell.font = Font(bold=True, color="FFFFFF")
            for i, width in enumerate(widths, 1):
                tab.column_dimensions[get_column_letter(i)].width = width
            tab.freeze_panes = "A2"
            tab.auto_filter.ref = tab.dimensions

        report = self.report
        sheet("Run", ["Measure", "Result"], [
            ("Data records", report["rows"]), ("Fields", report["field_count"]), ("Score (0–100)", report["score_pct"]),
            ("Potential (0–100; density and width deductions restored)", report["potential_pct"]),
            ("Owner contract", report["contract_status"]), ("Input SHA-256 (CSV runs)", report.get("input_sha256", "")),
            ("Contract SHA-256 (JSON file runs)", report.get("contract_sha256", "")),
            ("Record number", "1-based data records; the header is excluded.")], [60, 75])
        sheet("Fields", ["Column", "Integrity_Score", "Status", "Alert_Types", "Forensic_Rationale",
                         "Observed", "Missing", "Physical_Missing", "Placeholder_Missing", "Distinct"],
              [(c["field"], c["score_pct"] / 100, "REVIEW" if c["alerts"] else "PASS",
                ", ".join(a["rule"] for a in c["alerts"]) or "None", " | ".join(a["note"] for a in c["alerts"]) or "No heuristic flags",
                c["observed"], c["missing"], c["physical_missing"], c["placeholder_missing"], c["distinct"]) for c in report["columns"]],
              [33, 20, 13, 45, 82, 15, 15, 20, 23, 13])
        labels = ["Field(s)", "Rule", "Count", "Denominator", "Example record numbers", "Reviewer action"]
        def row(fields, item):
            return (", ".join(fields), item["rule"], item["count"], item["denominator"],
                    ", ".join(map(str, item["record_numbers"])), item["note"])
        widths = [40, 25, 13, 17, 36, 95]
        sheet("Findings", labels, [row([c["field"]], a) for c in report["columns"] for a in c["alerts"]], widths)
        sheet("Contract", labels, [row(a["fields"], a) for a in report["contract_findings"]], widths)
        # Keep the column ledger first for callers using read_excel without a tab name.
        book.move_sheet("Fields", offset=-1)
        for cell in book["Fields"]["B"][1:]:
            cell.number_format = "0.0%"
        book.save(filename)

    def export_to_pptx(self, filename="Executive_Scorecard.pptx"):
        from pptx import Presentation
        from pptx.util import Inches, Pt
        self._ready()
        self.plot_buffer.seek(0)
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = "Forensic data integrity scorecard"
        slide.shapes.title.text_frame.paragraphs[0].runs[0].font.size = Pt(30)
        def block(x, y, w, h, txt, size):
            frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
            frame.word_wrap = True
            frame.text = txt
            for p in frame.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(size)
        block(.5, 1.15, 9, .45, f"{self.report['rows']:,} data records   ·   {self.report['field_count']:,} fields", 18)
        block(.5, 1.9, 3.3, 2.8, f"Intake score\n{self.dataset_score:.1%}\n\nOwner contract\n{self.report['contract_status']}", 22)
        slide.shapes.add_picture(self.plot_buffer, Inches(3.9), Inches(1.65), width=Inches(5.7))
        block(.55, 5.15, 9, 1.4, f"Simulated score: {self.simulated_score:.1%} if density and width deductions clear. "
              "Check source records and agreed field definitions before acting. The ledger lists review counts and record positions.", 17)
        prs.save(filename)


def build_demo():
    return pd.DataFrame({
        "User_ID": range(1, 101),
        "Account_Code": ["PREM100"] * 92 + ["PREM-99", "BASIC", "???", "X1"] * 2,
        "Status": ["Active"] * 99 + ["Inactive"],
        "Legacy_Field": [float("nan")] * 30 + ["None"] * 10 + ["A"] * 60,
        "Unique_Noise": [f"ID{i}" for i in range(100)],
        "Clean_Field": [10.5] * 100,
    })


def read_contract(path):
    def unique_pairs(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("The contract contains a duplicate JSON key.")
        return obj
    raw = Path(path).read_bytes()
    parsed = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_pairs)
    _validate_contract(parsed)
    return parsed, hashlib.sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="Rectangular comma-separated UTF-8 CSV with a header")
    source.add_argument("--demo", action="store_true", help="Use the original synthetic DataFrame demonstration")
    parser.add_argument("--output", type=Path, help="New directory for JSON, Excel and PowerPoint; existing paths are refused")
    parser.add_argument("--contract", type=Path, help="Local JSON contract for required fields, key, patterns and profile settings")
    parser.add_argument("--null-threshold", default=NULL_THRESHOLD, help="Density alert above this share; default 0.20")
    parser.add_argument("--format-deviation-limit", default=FORMAT_DEVIATION_LIMIT, help="Width alert above this share; default 0.05")
    parser.add_argument("--bias-threshold", default=BIAS_THRESHOLD, help="Concentration alert at or above this share; default 0.99")
    args = parser.parse_args(argv)
    try:
        if args.input and not args.output:
            raise ValueError("Supply --output NEW_DIRECTORY when auditing a CSV.")
        if args.output and (args.output.exists() or args.output.is_symlink()):
            raise ValueError("The output path already exists. Choose a new directory.")
        df, source_hash = read_csv(args.input) if args.input else (build_demo(), None)
        contract, contract_hash = read_contract(args.contract) if args.contract else (None, None)
        engine = DataForensicEngine(df, contract=contract,
                                    null_threshold=args.null_threshold, format_deviation_limit=args.format_deviation_limit,
                                    bias_threshold=args.bias_threshold)
        result = engine.run_audit()
        result["input_kind"] = "csv" if args.input else "synthetic_dataframe_demo"
        result["input_sha256"] = source_hash
        result["contract_sha256"] = contract_hash
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            # All three artifacts are staged together on the destination filesystem.
            with TemporaryDirectory(prefix=".scorecard-", dir=args.output.parent) as temp:
                stage = Path(temp) / "completed"
                stage.mkdir()
                engine.export_to_excel(stage / "Forensic_Audit_Ledger.xlsx")
                engine.export_to_pptx(stage / "Executive_Scorecard.pptx")
                (stage / "scorecard.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
                stage.rename(args.output)
            print(f"Wrote the scorecard, ledger and presentation to {args.output}")
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"Input or output error: {exc}\n")


if __name__ == "__main__":
    main()
