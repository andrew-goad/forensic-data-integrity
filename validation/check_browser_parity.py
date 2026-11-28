"""Compare the browser's offline default scoring module with the Python CSV engine."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import csv
import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def csv_text(fields, rows):
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(fields)
    writer.writerows(rows)
    return stream.getvalue()


def verify(root):
    spec = importlib.util.spec_from_file_location("checked_engine", root / "src/forensic_diagnostic_engine.py")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    tests = {p.parent.name: p.read_bytes().decode("utf-8")
             for p in sorted((root/"examples").glob("*/input.csv"))}
    contracts = {}
    for path in sorted((root / "examples").glob("*/contract.json")):
        name = path.parent.name
        key = name + "_with_shipped_contract"
        tests[key] = tests[name]
        contracts[key] = json.loads(path.read_text(encoding="utf-8"))
    duplicate = "cds_with_duplicate_and_contract"
    tests[duplicate] = tests["cds_offers"] + tests["cds_offers"].splitlines()[1] + "\n"
    contracts[duplicate] = contracts["cds_offers_with_shipped_contract"]
    tests["bom_quoted_and_unicode"] = "\ufeff" + csv_text(["first", "second", "=1+1"], [
        ["a,\"b\"", "line1\r\nline2", ""], ["😀","e\u0301","1"],
        ["ð","None","X"],["\u2003???\u2003","x","00"],["a","x","null"],
    ])
    tests["all_hidden"] = csv_text(["v"], [["N/A"], [""], ["???"], ["."]])
    tests["bounds"] = csv_text(["id","dense20","dense21","length5","length6","mode99","mode98"],
                               [[f"{i:04}", "" if i<20 else str(i%2), "NaN" if i<21 else str(i%2),
                                 "xx" if i<5 else str(i%2), "xx" if i<6 else str(i%2),
                                 "a" if i<99 else "b", "a" if i<98 else "b"] for i in range(100)])
    tests["mode_tie"] = csv_text(["var","other"], [["long", "1"], ["x","1"], ["yr","2"],["other","2"]])
    tests["half_tie_32_fields"] = csv_text([f"f{i}" for i in range(32)], [
        [("ABC" if r%10 == 0 else str(r%2)) if c<3 else str(r%2) for c in range(32)] for r in range(20)])
    tests["empty"] = ""
    tests["header_only"] = "id,value\n"
    tests["empty_header"] = "id,\n1,2\n"
    tests["duplicate_header"] = "a,a\n1,2\n"
    tests["short_data_record"] = "a,b\n1\n"
    tests["long_data_record"] = "a,b\n1,2,3\n"
    tests["blank_record"] = "a,b\n1,2\n\n3,4\n"
    tests["quoted_tail"] = 'a,b\n"1"x,2\n'
    tests["open_quote"] = 'a,b\n"1,2\n'
    tests["bare_quote_in_value"] = 'a,b\none"two,2\n'
    tests["nul"] = "id,v\n1,a\0b\n"
    tests["field_over_limit"] = csv_text(["id","v"], [["1","a"*131073]])
    with TemporaryDirectory() as directory:
        path = Path(directory) / "batch.json"
        path.write_text(json.dumps({"sources":tests,"contracts":contracts}), encoding="utf-8")
        script = """
const {auditCSV}=require(process.argv[1]), fs=require('node:fs');
const batch=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const output={};
for(const [name,source] of Object.entries(batch.sources)){
  try{ output[name]={result:auditCSV(source,batch.contracts[name] || {})} }catch(error){ output[name]={error:error.message} }
}
console.log(JSON.stringify(output));
"""
        result = subprocess.run(["node","-e",script,str(root/"site/scorecard-core.js"),str(path)],
                                capture_output=True, text=True, check=True)
        browser = json.loads(result.stdout)
        successes = {}; errors = []
        for name, text in tests.items():
            source = Path(directory) / "data.csv"
            source.write_bytes(text.encode("utf-8"))
            try:
                frame, _ = engine.read_csv(source)
                with redirect_stdout(StringIO()):
                    py = engine.DataForensicEngine(frame, contract=contracts.get(name)).run_audit()
            except (csv.Error, ValueError) as exc:
                if "error" not in browser[name]:
                    raise ValueError(f"{name}: Python rejected input; browser accepted") from exc
                errors.append(name)
                continue
            if "error" in browser[name]:
                raise ValueError(f"{name}: Browser rejected valid input: {browser[name]['error']}")
            js = browser[name]["result"]
            for field in ("rows","field_count","columns","score_pct","potential_pct","contract_status",
                          "contract_findings","schema_version","policy"):
                if py[field] != js[field]:
                    raise ValueError(f"{name}: {field} differs between Python and browser")
            successes[name] = {"score_pct":py["score_pct"], "potential_pct":py["potential_pct"], "rows":len(frame)}
        return {"result":"pass","identical_profiles":successes,"consistent_rejections":errors,
                "node":subprocess.check_output(["node","--version"], text=True).strip(),
                "pandas":engine.pd.__version__}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    print(json.dumps(verify(parser.parse_args().root.resolve()), indent=2))
