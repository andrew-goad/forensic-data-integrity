/* Default CSV scoring rules used by the local workbench. Node can require this file for parity tests. */
(function (root) {
  "use strict";
  const limits = Object.freeze({bytes: 2097152, rows: 25000, fields: 200, cells: 500000});
  const weights = {Density: .30, Dominant_Bias: .20, Format_Inconsistency: .25, Zero_Variance: .25};
  const tokens = ["", ".", "???", "n/a", "na", "nan", "none", "null", "undefined"];
  const trim = value => value.replace(/^[\p{White_Space}\u001c-\u001f]+|[\p{White_Space}\u001c-\u001f]+$/gu, "");
  const length = value => [...value].length;
  const limitMessage = "For larger inputs use the local Python kit.";
  function parseCSV(source) {
    if (typeof source !== "string") throw new Error("CSV input must be text.");
    if (new TextEncoder().encode(source).length > limits.bytes) throw new Error("File exceeds 2 MiB. " + limitMessage);
    let text = source.replace(/^\uFEFF/, "");
    if (text.includes("\0")) throw new Error("Use a UTF-8 CSV without NUL characters.");
    let headers = null;
    const rows = [];
    let record = [], cell = "", inQuotes = false, afterQuote = false, started = false;
    const position = () => headers ? "data record " + (rows.length + 1) : "the header";
    function endCell() {
      if (cell.length > 131072 && length(cell) > 131072) throw new Error("A field exceeds 131,072 characters in " + position() + ".");
      record.push(cell);
      if (record.length > limits.fields) throw new Error("File exceeds 200 fields. " + limitMessage);
      cell = ""; afterQuote = false;
    }
    function endRecord() {
      if (started) endCell();
      if (!headers) {
        if (!record.length || record.some(h => !trim(h))) throw new Error("Every field needs a nonblank header.");
        if (new Set(record).size !== record.length) throw new Error("Header names must be unique.");
        if (record.some(h => /[\u0000-\u001f]/u.test(h) || length(h) > 32767)) throw new Error("A header contains a control character or exceeds 32,767 characters.");
        headers = record;
      } else {
        if (record.length !== headers.length) throw new Error("Data record " + (rows.length + 1) + " has " + record.length + " fields; expected " + headers.length + ".");
        rows.push(record);
        if (rows.length > limits.rows || rows.length * headers.length > limits.cells) throw new Error("File exceeds the browser's row or cell limit. " + limitMessage);
      }
      record = []; started = false;
    }
    for (let i = 0; i < text.length; i++) {
      const char = text[i];
      if (inQuotes) {
        if (char !== '"') { cell += char; continue; }
        if (text[i + 1] === '"') { cell += '"'; i++; continue; }
        inQuotes = false; afterQuote = true; continue;
      }
      if (char === "\r" || char === "\n") {
        if (char === "\r" && text[i + 1] === "\n") i++;
        endRecord();
      } else if (char === ",") {
        started = true; endCell();
      } else {
        if (afterQuote) throw new Error("Unexpected text after a quoted field in " + position() + ".");
        if (char === '"' && cell === "") inQuotes = true;
        else cell += char;
        started = true;
      }
    }
    if (inQuotes) throw new Error("Unclosed quoted field in " + position() + ".");
    if (started) endRecord();
    if (!headers || !rows.length) throw new Error("Include one header row and at least one data record.");
    return {headers, rows};
  }
  function largestGroup(counts) {
    let key, n = 0;
    for (const [value, freq] of counts) {
      if (freq > n) { key = value; n = freq; }
    }
    return [key, n];
  }
  // Map iteration follows first observation even when an exact text value looks like an integer.
  // Keep only five frequencies from the map already built to score this field.
  function topFive(counts) {
    const top = [];
    for (const [value, count] of counts) {
      const index = top.findIndex(item => item.count < count);
      if (index >= 0) {
        top.splice(index, 0, {value, count});
        if (top.length > 5) top.pop();
      } else if (top.length < 5) top.push({value, count});
    }
    return top;
  }
  function inspect(field, rows, colIndex, checkWidth, isMissing, topValues) {
    const values = new Map(), widths = new Map(), missingRecords = [], observedRecords = [];
    let physical = 0, placeholder = 0;
    rows.forEach((row,i) => {
      const value = row[colIndex];
      if (isMissing(value)) {
        if (value === "") physical++; else placeholder++;
        if (missingRecords.length < 10) missingRecords.push(i+1);
      } else {
        const width = length(value);
        values.set(value,(values.get(value) || 0)+1);
        widths.set(width,(widths.get(width) || 0)+1);
        if (observedRecords.length < 10) observedRecords.push(i+1);
      }
    });
    const n = rows.length, missing = physical + placeholder, observed = n - missing;
    const alerts = [];
    function finding(rule,count,denominator,record_numbers,note) {
      alerts.push({rule,count,denominator,record_numbers,note});
    }
    function examples(predicate) {
      const sample = [];
      for(let i=0; i<n && sample.length<10; i++) {
        const value=rows[i][colIndex];
        if (!isMissing(value) && predicate(value)) sample.push(i+1);
      }
      return sample;
    }
    if (100 * missing > 20 * n) finding("Density",missing,n,missingRecords,"Missing cells exceed the density threshold. Check source coverage and sentinel definitions.");
    if (observed) {
      const [mode, modeCount] = largestGroup(values);
      if (100 * modeCount >= 99 * observed) finding("Dominant_Bias",modeCount,observed,examples(v=>v===mode),"One value dominates the observed cells. Confirm whether the field is expected to be concentrated.");
      const [width, widthCount] = largestGroup(widths);
      if (checkWidth && 100 * (observed-widthCount) > 5 * observed) finding("Format_Inconsistency",observed-widthCount,observed,examples(v=>length(v)!==width),"Observed text varies from the most common width (" + width + " characters). Confirm the field specification.");
    }
    if (values.size <= 1) finding("Zero_Variance",observed,observed,observedRecords,values.size + " distinct observed values. Check whether the field is meant to vary.");
    if (topValues) topValues.push(topFive(values));
    return {field,observed,missing,physical_missing:physical,placeholder_missing:placeholder,distinct:values.size,
      score_pct:100-alerts.reduce((sum,a)=>sum+Math.round(100*weights[a.rule]),0), alerts};
  }
  // Only the site's bundled, reviewed contracts enter this path. A user's CSV always uses the default profile.
  function checkContract(headers, rows, contract, isMissing) {
    const findings = [];
    const required = contract.required || [], key = contract.key || [], patterns = contract.patterns || {};
    const index = new Map(headers.map((h,i)=>[h,i]));
    function finding(rule, fields, indices, denominator, note) {
      findings.push({fields,rule,count:indices.length,denominator,record_numbers:indices.slice(0,10).map(i=>i+1),note});
    }
    const referred = new Set([...required,...key,...Object.keys(patterns),...(contract.format_fields || [])]);
    for (const field of referred) if (!index.has(field)) findings.push({fields:[field],rule:"Missing_Field",count:1,denominator:1,record_numbers:[],note:"The named field is absent from the submitted header."});
    for (const field of required) {
      if (!index.has(field)) continue;
      const bad = [];
      rows.forEach((r,i)=>{if (isMissing(r[index.get(field)])) bad.push(i);});
      if (bad.length) finding("Required_Missing",[field],bad,rows.length,"A required field is missing on these data records.");
    }
    if (key.length && key.every(k=>index.has(k))) {
      const bad=[], groups=new Map();
      rows.forEach((r,i)=>{
        const values=key.map(k=>r[index.get(k)]);
        if (values.some(isMissing)) bad.push(i);
        else {
          const signature=JSON.stringify(values);
          if (!groups.has(signature)) groups.set(signature,[]);
          groups.get(signature).push(i);
        }
      });
      if (bad.length) finding("Key_Missing",key,bad,rows.length,"At least one key component is missing.");
      const duplicates=[...groups.values()].filter(g=>g.length>1).flat().sort((a,b)=>a-b);
      if (duplicates.length) finding("Duplicate_Key",key,duplicates,rows.length-bad.length,"These records share a complete key. Investigate all members before selecting an occurrence.");
    }
    for (const [field, pattern] of Object.entries(patterns)) {
      if (!index.has(field)) continue;
      const match = new RegExp("^(?:"+pattern+")(?![\\s\\S])","u");
      const bad=[]; let observed=0;
      rows.forEach((r,i)=>{const v=r[index.get(field)]; if (!isMissing(v)) {observed++; if(!match.test(v)) bad.push(i);}});
      if (bad.length) finding("Pattern_Mismatch",[field],bad,observed,"The observed field does not match the owner's full-field expression.");
    }
    return findings;
  }
  // Round an integer-point mean as Python does at four decimal places, including exact half-even ties.
  function meanPoints(total,count) {
    const scaled=total*10000, floor=Math.floor(scaled/count), twiceRemainder=2*(scaled%count);
    const up=twiceRemainder>count || (twiceRemainder===count && floor%2===1);
    return (floor+Number(up))/10000;
  }
  function score(text, contract, topValues) {
    const {headers,rows}=parseCSV(text);
    const configured = contract.null_tokens === undefined ? tokens : contract.null_tokens;
    if (!Array.isArray(configured) || configured.some(t => typeof t !== "string")) throw new Error("Contract null_tokens must be a list of strings.");
    const missingTokens = new Set(configured.map(t => trim(t).toLowerCase()));
    const isMissing = value => value === "" || missingTokens.has(trim(value).toLowerCase());
    const columns=headers.map((name,index)=>inspect(name,rows,index,!contract.format_fields || contract.format_fields.includes(name),isMissing,topValues));
    const findings=checkContract(headers,rows,contract,isMissing);
    const active=(contract.required || []).length || (contract.key || []).length || Object.keys(contract.patterns || {}).length;
    const total=columns.reduce((a,c)=>a+c.score_pct,0);
    const reclaim=columns.reduce((a,c)=>a+c.alerts.reduce((s,f)=>s+(["Density","Format_Inconsistency"].includes(f.rule)?Math.round(weights[f.rule]*100):0),0),0);
    return {schema_version:1,input_kind:"csv",input_sha256:null,contract_sha256:null,rows:rows.length,field_count:headers.length,
      score_pct:meanPoints(total,columns.length),potential_pct:meanPoints(total+reclaim,columns.length),
      contract_status:findings.length?"Review":active?"Passed":"Not configured",contract_findings:findings,columns,
      policy:{null_threshold:.2,format_deviation_limit:.05,bias_threshold:.99,weights:{...weights},contract:contract,null_tokens:[...missingTokens].sort(),sample_limit:10}};
  }
  function auditCSV(text, contract = {}) {
    return score(text, contract);
  }
  function auditCSVWithValues(text, contract = {}) {
    const topValues = [];
    const report = score(text, contract, topValues);
    return {report, topValues};
  }
  const api = Object.freeze({auditCSV,auditCSVWithValues,parseCSV,limits});
  if (typeof module !== "undefined" && module.exports) module.exports=api;
  else root.ForensicScorecard=api;
})(globalThis);
