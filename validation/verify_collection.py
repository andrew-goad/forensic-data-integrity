"""Replay the published decision exhibits from the offline kit with Python and Node.js."""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit


# These identities refer to individual case extracts, independently checked against their sources.
# They also constrain the scope of redistribution, including MLB's game-level counts.
CASES = {
    "cds_offers": ("a53a8cfce362fc7d533af38826d402f681f83dcdf819972a48326e28fd6e9357", 1408, 94),
    "portfolio/msbf": ("cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f", 3337, 88),
    "portfolio/metro2": ("b9d17b89cf1fa43896040d1ce87e2da931e622e5671759f99f8218d309b72b95", 3178, 92.2727),
    "portfolio/survival": ("d35319ee71bac241f5f70f2d652c799fb17b4ae250e6eff3bdf9c1d34f50bbec", 170, 96.6667),
    "portfolio/mortgage": ("e511d128fc0a9bb644858a639d05b3309324b5141150308cca3c7e140aa40a70", 203, 100),
    "portfolio/baseball": ("46d90967358dec5f2c248b8afb1e3834ecf56b108b297ce301e9038aba851823", 2430, 91.4286),
    "public_story": ("30d25547d8ba13e87818f42b7370921d2addb32155d5df149d7405feb8fd1cbc", 930, 91.1111),
}


# Counts were recounted from each archived source before the teaching pages were generated.
# Attach each value to its denominator/role so reversing two otherwise genuine values fails.
METRICS = {
    "cds_offers": {
        "Average of actual offers": "$93,514.87", "Average populated amount": "$39,687.26",
        "Per application, blanks as zero": "$27,961.48"},
    "portfolio/msbf": {
        "Both stress fields blank": "2,332 of 3,337",
        "Funded in both scenarios": "1,005", "Paid off in that shared group": "969 Baseline · 962 stress"},
    "portfolio/metro2": {
        "Explicit proposed clear": "2,340", "Already blank in cure queue": "708", "Required date to research": "130"},
    "portfolio/survival": {
        "No later snap": "101 of 170", "Full minute, all decisions": "36 of 170 · 21.2%",
        "Full minute, returns only": "36 of 69 · 52.2%"},
    "portfolio/mortgage": {
        "Historical decision weeks": "203", "Windows at duration four": "183",
        "Target hits on release four": "6", "Completed pre-2026 windows": "156 of 160"},
    "portfolio/baseball": {
        "Games admitted to the study": "2,422 of 2,430", "Tracked rulings that disagreed": "5 of 10,339",
        "Taken pitches missing tracking": "198 in 22 games"},
    "public_story": {
        "On time among measured arrivals": "51.0%", "Documented on-time nondiverted arrivals among scheduled flights": "24.9%",
        "Cancellations outside the delay calculation": "474", "Diversions outside the delay calculation": "1"},
}


class EvidencePage(HTMLParser):
    """Keep visible text in order so each figure is tested beside its own label."""
    def __init__(self):
        super().__init__()
        self.text = []
        self.links = []

    def handle_data(self, text):
        if text.strip():
            self.text.append(text.strip())

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs).get("href", ""))



def require(value, message):
    if not value:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def local_file(site, url):
    parsed = urlsplit(url)
    path = (site / unquote(parsed.path)).resolve()
    require(not parsed.scheme and not parsed.netloc and path.is_relative_to(site) and path.is_file(),
            f"Missing or non-local visitor download: {url}")
    return path


def checked_msbf_table(folder, entry, page):
    with (folder / "input.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    baseline = "baseline_day120_receivable_usd"
    stress = "recession_energy_day120_receivable_usd"

    def paid(cohort, field):
        values = [Decimal(row[field]) for row in cohort if row[field] != ""]
        count = sum(value == 0 for value in values)
        return f"{count:,} / {len(values):,} · {100 * count / len(values):.2f}%"

    matched = [row for row in rows if row[baseline] and row[stress]]
    table = {"columns": ["Merchants compared", "Baseline paid off", "Stress paid off"], "rows": [
        ["Each scenario’s funded merchants", paid(rows, baseline), paid(rows, stress)],
        [f"Same {len(matched):,} merchants", paid(matched, baseline), paid(matched, stress)]]}
    require(entry.get("comparison") == table, "MSBF: incorrect scenario or shared-merchant comparison")
    for line in [table["columns"], *table["rows"]]:
        require(any(page.text[i:i + len(line)] == line for i in range(len(page.text))),
                "MSBF: detail page changes the scenario or denominator")


def offline_registry(path, variable):
    source = path.read_text(encoding="utf-8").strip()
    prefix = f"window.{variable} = "
    require(source.startswith(prefix) and source.endswith(";"), f"Invalid offline registry: {path.name}")
    return json.loads(source[len(prefix):-1])


def check_website(root, checked):
    site = root / "site"
    data = offline_registry(site / "portfolio-cases.js", "ForensicCasesV2")
    live_inputs = offline_registry(site / "portfolio-inputs.js", "ForensicCaseInputs")
    cases = [*data["portfolio"], data["public_story"]]
    require(set(live_inputs) == {case["slug"] for case in cases}, "Missing or unrecognized live case input")
    require(len({entry["slug"] for entry in cases}) == len(cases) == len(checked),
            "Missing, repeated or extra portfolio entry")
    seen = set()
    for entry in cases:
        name = next((key for key, value in checked.items() if value["input"] == entry["report"]["input_sha256"]), None)
        require(name is not None and name not in seen, f"Unknown or repeated source in {entry['slug']}")
        seen.add(name)
        folder = root / "examples" / name
        source_strings = live_inputs[entry["slug"]]
        require(set(source_strings) == {"csv", "contractText"}, f"{name}: unexpected live input fields")
        for key, filename, identity in (("csv", "input.csv", "input_sha256"), ("contractText", "contract.json", "contract_sha256")):
            encoded = source_strings[key].encode("utf-8")
            require(encoded == (folder / filename).read_bytes() and sha256(encoded).hexdigest() == entry["report"][identity],
                    f"{name}: wrong embedded {filename} in the live workbench")
        case = read_json(folder / "case.json")
        for key in ("title", "project", "question", "scope", "answer", "interpretation", "source_url", "metrics"):
            require(entry[key] == case[key], f"{name}: displayed {key} differs from case evidence")
        require(entry["report"] == read_json(folder / "scorecard.json"), f"{name}: wrong displayed scorecard")
        require((entry == data["public_story"]) == (name == "public_story"), f"{name}: wrong case collection")
        for key, filename in (("input_url", "input.csv"), ("contract_url", "contract.json"), ("report_url", "scorecard.json")):
            source = local_file(site, entry[key])
            require(source.read_bytes() == (folder / filename).read_bytes(), f"{name}: wrong download for {key}")
        page = EvidencePage()
        page.feed(local_file(site, entry["documentation_url"]).read_text(encoding="utf-8"))
        if name == "portfolio/msbf":
            checked_msbf_table(folder, entry, page)
        expected = METRICS[name]
        pairs = [(m["label"], m["value"]) for m in entry["metrics"]]
        require(len(pairs) == len(expected) and dict(pairs) == expected, f"{name}: wrong metric or denominator")
        adjacent = set(zip(page.text, page.text[1:]))
        require(all(pair in adjacent for pair in pairs), f"{name}: evidence page displays a wrong metric pairing")
        require(all(entry[k] in page.text for k in ("title", "scope", "question", "answer", "interpretation")),
                f"{name}: evidence page does not describe this case")
        require(entry["source_url"] in page.links, f"{name}: incorrect upstream evidence link")
        destination = "#public-story" if name == "public_story" else "#case-" + entry["slug"]
        require("../../index.html" + destination in page.links, f"{name}: wrong return link")
    return [entry["slug"] for entry in cases]


def replay(root, name, output):
    case = root / "examples" / name
    report = read_json(case / "scorecard.json")
    source_digest, count, expected_score = CASES[name]
    require(sha256((case / "input.csv").read_bytes()).hexdigest() == source_digest, f"{name}: case bytes changed")
    with (case / "input.csv").open(newline="", encoding="utf-8") as handle:
        require(sum(1 for _ in csv.DictReader(handle)) == count, f"{name}: wrong record count")
    subprocess.run([sys.executable, "-B", str(root / "src/forensic_diagnostic_engine.py"),
                    "--input", str(case / "input.csv"), "--contract", str(case / "contract.json"),
                    "--output", str(output)], capture_output=True, check=True)
    fresh = read_json(output / "scorecard.json")
    require(fresh == report, f"{name}: fresh Python scorecard differs from supplied report")
    require(report["rows"] == count and report["score_pct"] == expected_score and
            report["contract_status"] == "Passed", f"{name}: recorded outcome differs from case")
    script = """
const fs = require("node:fs"), core = require(process.argv[1]);
const input = fs.readFileSync(process.argv[2], "utf8");
const contract = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
process.stdout.write(JSON.stringify(core.auditCSV(input, contract)));
"""
    result = subprocess.run(["node", "-e", script, str(root / "site/scorecard-core.js"),
                             str(case / "input.csv"), str(case / "contract.json")],
                            capture_output=True, text=True, check=True)
    browser = json.loads(result.stdout)
    for field in ("rows", "field_count", "columns", "score_pct", "potential_pct", "contract_status",
                  "contract_findings", "schema_version", "policy"):
        require(browser[field] == report[field], f"{name}: {field} differs in JavaScript")
    return {"input": source_digest, "rows": count, "score": expected_score,
            "contract": report["contract_status"], "profile_matches": ["Python CLI", "browser scoring module"]}


def verify(root, profiles_only):
    with TemporaryDirectory() as tmp:
        checked = {name: replay(root, name, Path(tmp) / name.split("/")[-1]) for name in CASES}
    result = {"profiles": checked}
    if not profiles_only:
        result["verified_web_entries"] = check_website(root, checked)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--profiles-only", action="store_true", help="Run data/engine checks without the built site registry")
    args = parser.parse_args()
    print(json.dumps(verify(args.root.resolve(), args.profiles_only), indent=2))
