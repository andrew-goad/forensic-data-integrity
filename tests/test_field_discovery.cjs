"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const {auditCSV, auditCSVWithValues, limits} = require("../site/scorecard-core.js");

function explore(source, contract = {}) {
  const result = auditCSVWithValues(source, contract);
  assert.deepEqual(result.report, auditCSV(source, contract));
  assert.equal(result.topValues.length, result.report.columns.length);
  return result;
}

test("walkthrough explores complete identifiers and a flagged service field", () => {
  const source = "record_id,service_code\n0001,AB12\n0002,AB13\n0002,???\n0004,AB14\n";
  const {report, topValues} = explore(source);
  const [ids, services] = report.columns;
  assert.equal(report.score_pct, 85);
  assert.deepEqual([ids.observed, ids.distinct, ids.alerts.length], [4, 3, 0]);
  assert.deepEqual(topValues[0], [{value:"0002",count:2},{value:"0001",count:1},{value:"0004",count:1}]);
  assert.deepEqual([services.observed, services.placeholder_missing], [3, 1]);
  assert.deepEqual(services.alerts[0].record_numbers, [3]);
  assert.deepEqual(topValues[1], ["AB12","AB13","AB14"].map(value => ({value,count:1})));
  const exported = JSON.stringify(report);
  for (const literal of ["0002", "AB12", "AB13", "AB14"]) assert.ok(!exported.includes(literal));
});

test("rank exact strings with first-observed ties and retain five per field", () => {
  const values = ["10","2","001","1","0"," 1","1 ","x","1","001","0","10","2"];
  const {report, topValues} = explore("code\n" + values.join("\n") + '\n""\n???\n');
  assert.deepEqual(
    topValues[0],
    ["10","2","001","1","0"].map(value => ({value,count:2}))
  );
  assert.equal(report.columns[0].observed, values.length);
  assert.equal(report.columns[0].distinct, 8);
});

test("an all-missing field has no representative value", () => {
  const {report, topValues} = explore('value\n""\n NA\n???\n');
  assert.deepEqual(topValues, [[]]);
  assert.deepEqual([report.columns[0].physical_missing, report.columns[0].placeholder_missing], [1,2]);
});

test("a source-specific sentinel vocabulary governs profile, checks and local frequencies", () => {
  const {report, topValues} = explore('code\n NA\nna\n???\n""\n X \nX\n0\n',
                                      {null_tokens:["  x"],required:["code"]});
  assert.deepEqual(report.policy.null_tokens, ["x"]);
  assert.deepEqual(topValues[0], [" NA","na","???","0"].map(value => ({value,count:1})));
  assert.deepEqual(report.contract_findings[0].record_numbers, [4,5,6]);
  const emptyPolicy = explore('v\nN/A\n""\n \n', {null_tokens:[]});
  assert.deepEqual(emptyPolicy.topValues[0], [{value:"N/A",count:1},{value:" ",count:1}]);
  assert.throws(() => auditCSVWithValues("v\na\n", {null_tokens:[false]}), /null_tokens/);
});

test("quoted multiline and markup stay literal and outside the canonical export", () => {
  const value = '<img src=x onerror="discard">\r\nnext, line';
  const source = 'memo\n"' + value.replaceAll('"', '""') + '"\nordinary\n';
  const {report, topValues} = explore(source);
  assert.deepEqual(topValues[0], [{value,count:1},{value:"ordinary",count:1}]);
  assert.equal(report.rows, 2);
  assert.ok(!JSON.stringify(report).includes("onerror"));
});

test("discovery honors the CSV limit at large repeat and high cardinality", () => {
  const source = "group,record\n" + Array.from({length:limits.rows}, (_,i) =>
    (i % 2 ? "A" : "B") + "," + i).join("\n");
  const result = auditCSVWithValues(source);
  assert.deepEqual(result.topValues[0], [{value:"B",count:12500},{value:"A",count:12500}]);
  assert.deepEqual(result.topValues[1], ["0","1","2","3","4"].map(value=>({value,count:1})));
  assert.equal(result.report.columns[1].distinct, 25000);
  assert.throws(() => auditCSVWithValues(source+"\nA,25000"), /limit/);
});
