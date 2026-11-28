"""Compare local-only browser frequencies to independent CSV counts. Requires Python and Node.js."""
import argparse
from collections import Counter
import csv
from io import StringIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def require(value, message):
    if not value:
        raise ValueError(message)


def reference(text, contract):
    reader = csv.reader(StringIO(text.lstrip("\ufeff"), newline=""))
    fields = next(reader)
    rows = list(reader)
    result = []
    missing = {"", ".", "???", "n/a", "na", "nan", "none", "null", "undefined"}
    if "null_tokens" in contract:
        missing = {token.strip().lower() for token in contract["null_tokens"]}
    for i, field in enumerate(fields):
        eligible = [r[i] for r in rows if r[i] != "" and r[i].strip().lower() not in missing]
        counts = Counter(eligible)
        result.append({"field": field, "observed": len(eligible), "top": [
            {"value": value, "count": n} for value, n in counts.most_common(5)]})
    return result


def verify(root):
    # Raw strings have the same count when exactly equal. Include non-ASCII, quoted values,
    # multiline cells, spaces, ties at rank five, missing tokens and an entirely absent field.
    marker="private,synthetic-cell"
    fixture=StringIO(newline="")
    writer=csv.writer(fixture)
    writer.writerow(["category", "unobserved", "test value"])
    for value, empty in zip(["Z", "A", " Q ", "z", "K", "B", "C", "Z", "A", "001", "1", "z", "???", ""],
                            ["", "na", "N/A", " null ", ".", "???" , "NONE", "NaN", "undefined", "", ".", "NA", "", ""]):
        writer.writerow([value, empty, marker+'\n<a>literal</a>'])
    batch={"fixture":{"csv":fixture.getvalue(),"contract":{}},
           "custom_markers":{"csv":"label\nNA\nna\n  withheld  \nNA\n\"\"\n",
                             "contract":{"null_tokens":["WITHHELD"]}}}
    for source in sorted((root/"examples").rglob("input.csv")):
        contract=source.with_name("contract.json")
        if contract.is_file():
            name=source.parent.relative_to(root/"examples").as_posix()
            batch[name]={"csv":source.read_bytes().decode("utf-8"),"contract":json.loads(contract.read_text(encoding="utf-8"))}
    with TemporaryDirectory() as out:
        path=Path(out)/"sources.json"
        path.write_text(json.dumps(batch, ensure_ascii=True),encoding="utf-8")
        script="""
const fs=require("node:fs"), core=require(process.argv[1]), samples=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
const result={};
for(const [name,{csv,contract}] of Object.entries(samples)){
  const {report,topValues}=core.auditCSVWithValues(csv,contract);
  const old=core.auditCSV(csv,contract);
  if(JSON.stringify(old)!==JSON.stringify(report)) throw Error(name+": local view changed exportable report");
  result[name]={topValues,report};
}
process.stdout.write(JSON.stringify(result));
"""
        proc=subprocess.run(["node","-e",script,str(root/"site/scorecard-core.js"),str(path)],capture_output=True,text=True)
        require(proc.returncode==0,proc.stderr or "Node.js frequency check failed")
        results=json.loads(proc.stdout)
    counts={}
    for name,item in batch.items():
        expected=reference(item["csv"],item["contract"])
        report=results[name]["report"]
        top=results[name]["topValues"]
        require(len(report["columns"])==len(top)==len(expected),f"{name}: missing frequency field")
        ordinary=0
        for i,c in enumerate(report["columns"]):
            require((c["field"],c["observed"],top[i])==(expected[i]["field"],expected[i]["observed"],expected[i]["top"]),
                    f"{name}: counts, ordering, exact string or eligible denominator differed for {c['field']}")
            if not c["alerts"]:
                ordinary+=1
        if name=="fixture":
            require(marker not in json.dumps(report), "A raw cell reached the downloadable report")
            require(not top[1] and top[2][0]["value"].endswith("<a>literal</a>"), "Missing-only or multiline literal differed")
            require(len(top[0])==5,"Ties and rank-five limit were not exercised")
        elif name=="custom_markers":
            require(top[0]==[{"value":"NA","count":2},{"value":"na","count":1}], "Configured markers lost a valid literal")
        else:
            saved=json.loads((root/"examples"/name/"scorecard.json").read_text(encoding="utf-8"))
            require(all(report[k]==saved[k] for k in ("columns","score_pct","potential_pct","policy","contract_findings")),
                    f"{name}: profile changed when local values enabled")
        counts[name]={"fields":len(expected),"unflagged_fields":ordinary,"top_five_matches":len(expected)}
    require(counts["cds_offers"]["unflagged_fields"]>0, "Missing genuine unflagged decision field")
    cds=results["cds_offers"]
    i=next(i for i,c in enumerate(cds["report"]["columns"]) if c["field"]=="decision_outcome")
    require(not cds["report"]["columns"][i]["alerts"] and
            [(v["value"],v["count"]) for v in cds["topValues"][i]]==
            [("DECLINE",571),("MANUAL_REVIEW",416),("COUNTEROFFER",241),("APPROVE",180)],
            "Ordinary CDS field does not reproduce all four outcomes and counts")
    return {"result":"pass","profiles":counts,
            "tested":["Unflagged CDS categories","Missing-only field","Exact strings and quoted multiline text",
                      "First observed wins rank-five ties","Observed-value denominators","Supplied missing-token policy","No private sentinel in report",
                      "Identical existing report fields and scores"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    print(json.dumps(verify(parser.parse_args().root.resolve()),indent=2))
