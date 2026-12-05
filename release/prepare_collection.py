"""Prepare (or verify) the offline project selector and its seven local evidence pages."""
import argparse
import csv
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("msbf", "portfolio/msbf"),
    ("cds", "cds_offers"),
    ("metro2", "portfolio/metro2"),
    ("mortgage", "portfolio/mortgage"),
    ("football", "portfolio/survival"),
    ("baseball", "portfolio/baseball"),
    ("flights", "public_story"),
)
ASSETS = ("input.csv", "contract.json", "scorecard.json")
MSBF_TRACE_ASSETS = ("cohort_counts.csv", "reproduce.py", "negative_control.py", "verify_negative_control.js", "negative_control_proof.json")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def merchant_reveal(source):
    proof = json.loads((source / "negative_control_proof.json").read_text(encoding="utf-8"))
    for name, expected in proof["source_hashes"].items():
        if sha(ROOT / name) != expected:
            raise ValueError(f"Negative-control source changed: {name}. Recompute and review the proof.")
    with (source / "input.csv").open(newline="", encoding="utf-8-sig") as stream:
        rows = {row["merchant_key"]: (number, row) for number, row in enumerate(csv.DictReader(stream), 1)
                if row["merchant_key"] in {"M000006", "M005143"}}
    amounts = {}
    for merchant in (6, 5143):
        number, record = rows[f"M{merchant:06d}"]
        amounts[f"record_{merchant}"] = str(number)
        for scenario, prefix in (("baseline", "baseline"), ("stress", "recession_energy")):
            value = record[f"{prefix}_day120_receivable_usd"]
            amounts[f"{scenario}_{merchant}"] = "$" + escape(value) if value else "Blank"
            principal = record[f"{prefix}_principal_usd"]
            amounts[f"{scenario}_principal_{merchant}"] = "$" + escape(principal) if principal else "Blank"
    return (source / "two-merchants.html").read_text(encoding="utf-8").format(**amounts)


def evidence_html(case, source_folder, digests):
    report = case["report"]
    title = escape(case["title"])
    metrics = "".join(f'<dt>{escape(m["label"])}</dt><dd>{escape(m["value"])}</dd>' for m in case["metrics"])
    comparison = case.get("comparison")
    comparison_table = ""
    if comparison:
        headings = "".join(f'<th scope="col">{escape(label)}</th>' for label in comparison["columns"])
        body = []
        for cells in comparison["rows"]:
            body.append('<tr><th scope="row">' + escape(cells[0]) + '</th>'
                        + ''.join(f"<td>{escape(cell)}</td>" for cell in cells[1:]) + '</tr>')
        caption = f'<caption>{escape(comparison["caption"])}</caption>' if comparison.get("caption") else ""
        comparison_table = f"<table>{caption}<thead><tr>{headings}</tr></thead><tbody>{''.join(body)}</tbody></table>"
    flags = []
    for field in report["columns"]:
        alerts = ", ".join(f'{a["rule"]} ({a["count"]:,}/{a["denominator"]:,})' for a in field["alerts"])
        flags.append(f'<tr><th scope="row">{escape(field["field"])}</th><td>{field["score_pct"]}</td><td>{escape(alerts or "No profile flags")}</td></tr>')
    route = "#public-story" if case["slug"] == "flights" else "#case-" + case["slug"]
    reveal = merchant_reveal(ROOT / "examples" / source_folder) if case["slug"] == "msbf" else ""
    question_id = ' id="denominators"' if case["slug"] == "msbf" else ""
    flight = case["slug"] == "flights"
    csv_label = "Download CSV only" if flight else "Input CSV"
    replay_note = '<p>Use the flight field rules for a score of 91.11. Upload the CSV alone for a default score of 85.56. The default also flags varying widths in flight numbers and arrival delays. The flight rules check widths only for origin, destination and scheduled departure time. <a href="../../index.html#public-story">Open the flight replay</a>.</p>' if flight else ""
    checksums = "".join(f"<li>{escape(name)} <code>{value}</code></li>" for name,value in digests.items())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Scorecard evidence</title><link rel="stylesheet" href="../../scorecard.css">
<style>.case-proof {{max-width:58rem;margin:auto;padding:1.5rem}}.case-proof h1 {{font-size:clamp(2.1rem,6vw,4rem)}}.case-proof h2 {{font-size:1.7rem;margin-top:1.75rem}}.case-proof table {{border-collapse:collapse;width:100%;text-align:left}}.case-proof th,.case-proof td {{padding:.45rem .55rem;border-bottom:1px solid #ccd9d6;overflow-wrap:anywhere}}.case-proof code,.case-proof a {{overflow-wrap:anywhere}}.case-proof dd {{margin:0 0 .5rem;font-weight:bold}}.case-proof .files {{display:flex;flex-wrap:wrap;gap:1.1rem}}</style><link rel="stylesheet" href="../../portfolio-shell.css"></head>
<body class="portfolio-experience"><header class="portfolio-shell"><div class="portfolio-shell-inner"><div class="portfolio-shell-row"><a class="portfolio-home" href="https://andrew-goad.github.io/">Andrew R. Goad</a><a class="portfolio-title" href="../../index.html">Forensic Data Integrity</a>
<details><summary>Contents</summary><nav aria-label="Evidence sections"><a href="../../index.html{route}">Return to the case</a><a href="#evidence">Field results</a><a href="#files">Source and files</a></nav></details></div><nav class="portfolio-tabs" aria-label="Project"><a href="../../index.html">Overview</a><a href="#evidence" aria-current="page" aria-label="Evidence explorer"><span class="portfolio-tab-full">Evidence explorer</span><span class="portfolio-tab-short" aria-hidden="true">Evidence</span></a><a href="../../index.html#method" aria-label="Methods &amp; parameters"><span class="portfolio-tab-full">Methods &amp; parameters</span><span class="portfolio-tab-short" aria-hidden="true">Methods</span></a><a href="../../index.html#run">Run your own</a><a href="../../index.html#assumptions" aria-label="Assumptions &amp; next steps"><span class="portfolio-tab-full">Assumptions &amp; next steps</span><span class="portfolio-tab-short" aria-hidden="true">Assumptions</span></a></nav></div></header>
<main class="case-proof"><p class="eyebrow">{escape(case["project"])}</p><h1>{title}</h1><p>{escape(case["scope"])}</p>{reveal}
<h2{question_id}>{escape(case["question"])}</h2><p>{escape(case["answer"])}</p>{comparison_table}<dl>{metrics}</dl><p>{escape(case["interpretation"])}</p>
<h2 id="evidence">What the scorecard found</h2><p>{report["rows"]:,} records · {report["field_count"]} fields · profile {report["score_pct"]:.2f}/100 · business rules {escape(report["contract_status"].lower())}.</p>
<table><thead><tr><th>Field</th><th>Points</th><th>Rule and count over its eligible records</th></tr></thead><tbody>{''.join(flags)}</tbody></table>
<h2 id="files">Inspect the evidence</h2><p class="files"><a href="input.csv" download>{csv_label}</a><a href="contract.json" download>Field rules</a><a href="scorecard.json" download>Full scorecard JSON</a><a href="{escape(case["source_url"],quote=True)}">Upstream source</a></p>{replay_note}
<p>The offline kit includes the reproduction procedure in <code>examples/{escape(source_folder)}</code>. In the kit root, pass this case’s <code>input.csv</code> and <code>contract.json</code> to the Python runner. The full JSON lists affected record numbers and denominators for each flag.</p><details><summary>File SHA-256 values</summary><ul>{checksums}</ul></details>
<p><a href="../../index.html{route}">Return to the case</a></p></main></body></html>"""


def render(destination):
    entries = []
    inputs = {}
    for slug, source_folder in CASES:
        source = ROOT / "examples" / source_folder
        case = json.loads((source / "case.json").read_text())
        report = json.loads((source / "scorecard.json").read_text())
        assets = ASSETS + (MSBF_TRACE_ASSETS if slug == "msbf" else ())
        digests = {name: sha(source / name) for name in assets}
        if report["input_sha256"] != digests["input.csv"] or report["contract_sha256"] != digests["contract.json"]:
            raise ValueError(f"Scorecard inputs have changed for {slug}. Rerun the forensic operator.")
        with (source / "input.csv").open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            fields = next(reader)
            if fields != [f["field"] for f in report["columns"]] or sum(1 for row in reader) != report["rows"]:
                raise ValueError(f"Scorecard coverage differs for {slug}")
        folder = destination / "collection" / slug
        folder.mkdir(parents=True, exist_ok=True)
        for name in assets:
            shutil.copyfile(source / name, folder / name)
        prefix = "collection/" + slug + "/"
        case.update(slug=slug, report=report, input_url=prefix+"input.csv", contract_url=prefix+"contract.json",
                    report_url=prefix+"scorecard.json", documentation_url=prefix+"evidence.html")
        (folder / "evidence.html").write_text(evidence_html(case, source_folder, digests),encoding="utf-8")
        entries.append(case)
        # Distribute only the reviewed CSV projection and its exact field contract.
        # Script bytes make the same Explore button available when opened from disk.
        inputs[slug] = {
            "csv": (source / "input.csv").read_bytes().decode("utf-8"),
            "contractText": (source / "contract.json").read_bytes().decode("utf-8"),
        }
    (destination / "portfolio-inputs.js").write_text("window.ForensicCaseInputs = "+json.dumps(inputs,ensure_ascii=True)+";\n",encoding="utf-8")
    collection = {"portfolio": entries[:-1], "public_story": entries[-1]}
    (destination / "portfolio-cases.js").write_text("window.ForensicCasesV2 = "+json.dumps(collection,ensure_ascii=True,indent=2)+";\n",encoding="utf-8")


def inventory(root):
    return {p.relative_to(root).as_posix():sha(p) for p in (root / "collection").rglob("*") if p.is_file()}


def refresh_or_verify(site, write=False):
    with tempfile.TemporaryDirectory() as temporary:
        out = Path(temporary)
        render(out)
        if write:
            for p in out.rglob("*"):
                if p.is_file():
                    target = site / p.relative_to(out)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(p, target)
        scripts = ("portfolio-cases.js", "portfolio-inputs.js")
        if inventory(site) != inventory(out) or any(sha(site / f) != sha(out / f) for f in scripts):
            raise SystemExit("Staged collection differs. Check the source and remove obsolete generated case files.")
    print(f"Verified {len(CASES)} source-linked scorecards and local evidence pages.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Refresh generated assets after reviewing source changes")
    args = parser.parse_args()
    refresh_or_verify(ROOT / "site", args.write)
