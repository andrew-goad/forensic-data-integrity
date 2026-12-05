/* Exercise the unchanged browser core under Node. This is not a browser-navigation test. */
"use strict";
const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto");
const assert = require("node:assert/strict");
const root = path.resolve(__dirname, "../../..");
const core = require(path.join(root, "site/scorecard-core.js"));
const inputPath = path.join(__dirname, "input.csv");
const original = fs.readFileSync(inputPath);
const expected = "cac56271aff85d1c6c73d9082346c1533335902b48e331b3c73c56940ae06d1f";
const digest = data => crypto.createHash("sha256").update(data).digest("hex");
assert.equal(digest(original), expected);
const contract = JSON.parse(fs.readFileSync(path.join(__dirname, "contract.json"), "utf8"));
const parsed = core.parseCSV(original.toString("utf8"));
const principal = parsed.headers.indexOf("recession_energy_principal_usd");
const balance = parsed.headers.indexOf("recession_energy_day120_receivable_usd");
assert.notEqual(principal, -1); assert.notEqual(balance, -1);
let changes = 0;
const altered = parsed.rows.map(row => {
  const copy = [...row];
  if (copy[principal] === "" && copy[balance] === "") {
    copy[principal] = "0.00"; copy[balance] = "0.00"; changes++;
  }
  return copy;
});
const csvCell = value => /[",\r\n]/.test(value) ? '"' + value.replaceAll('"', '""') + '"' : value;
const derived = [parsed.headers, ...altered].map(row => row.map(csvCell).join(",")).join("\n") + "\n";
const before = core.auditCSV(original.toString("utf8"), contract);
const after = core.auditCSV(derived, contract);
assert.equal(changes, 2332);
assert.equal(before.rows, 3337); assert.equal(after.rows, 3337);
assert.equal(before.score_pct, 88); assert.equal(after.score_pct, 100);
assert.equal(before.contract_status, "Passed"); assert.equal(after.contract_status, "Passed");
assert.equal(before.columns[principal].missing, 2332); assert.equal(before.columns[balance].missing, 2332);
assert.equal(after.columns[principal].missing, 0); assert.equal(after.columns[balance].missing, 0);
assert.equal(altered.filter(row => row[principal] !== "" && Number(row[principal]) <= 0).length, 2332);
assert.equal(altered.filter(row => row[balance] !== "" && Number(row[balance]) === 0).length, 3294);
assert.equal(altered.filter(row => Number(row[principal]) > 0 && row[balance] !== "" && Number(row[balance]) === 0).length, 962);
assert.deepEqual(fs.readFileSync(inputPath), original);
function summarized(report) {
  return {rows: report.rows, field_count: report.field_count, score_pct: report.score_pct,
    contract_status: report.contract_status, contract_findings: report.contract_findings,
    columns: report.columns.map(column => ({field: column.field, missing: column.missing,
      score_pct: column.score_pct, alerts: column.alerts}))};
}
console.log(JSON.stringify({experiment: "deliberate_negative_control_not_observed_source_corruption",
  execution_scope: "unchanged_browser_core_in_node_not_browser_navigation",
  source_input_sha256: digest(original), derived_in_memory_sha256: digest(derived),
  core_sha256: digest(fs.readFileSync(path.join(root, "site/scorecard-core.js"))),
  contract_sha256: digest(fs.readFileSync(path.join(__dirname, "contract.json"))),
  altered_records: changes, source_unchanged: true, original: summarized(before), deliberate_zero_fill: summarized(after)}, null, 2));
