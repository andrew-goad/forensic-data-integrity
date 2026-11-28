(function () {
  "use strict";
  const el = id => document.getElementById(id);
  const sampleNames = {original:"Original intake demo",central_park:"Central Park weather",cds_offers:"CDS offers"};
  const labels = {Density:"Missing values",Format_Inconsistency:"Inconsistent width",Dominant_Bias:"Value concentration",Zero_Variance:"Little variation"};
  const pct = n => n.toLocaleString("en-US",{maximumFractionDigits:2}) + "%";
  const count = n => n.toLocaleString("en-US");
  const runs = window.ForensicScorecard;
  let current=null, requestNumber=0;
  function node(tag,text,className) {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (className) n.className=className;
    return n;
  }
  function ruleText(alert,field) {
    if (alert.rule==="Density") return count(alert.count)+" of "+count(alert.denominator)+" rows are missing a value.";
    if (alert.rule==="Dominant_Bias") return count(alert.count)+" of "+count(alert.denominator)+" observed entries share one exact value.";
    if (alert.rule==="Format_Inconsistency") return count(alert.count)+" of "+count(alert.denominator)+" observed entries have a different width from the most common width.";
    return count(field.distinct)+" distinct values across "+count(field.observed)+" observed entries.";
  }
  function renderFields() {
    const out=el("field-results");
    out.replaceChildren();
    const fields=current.report.columns.filter(c=>el("show-fields").value==="all" || c.alerts.length);
    if (!fields.length) { out.append(node("p","No fields triggered a default scoring rule under this profile.","hint")); return; }
    const active = fields.find(c=>c.alerts.length);
    fields.forEach(c=>{
      const details=node("details",undefined,"field");
      const summary=node("summary");
      summary.append(node("span",c.field,"name"),
        node("span",c.alerts.length ? c.alerts.length+" "+(c.alerts.length===1?"flag":"flags") : "No flags","pill"+(c.alerts.length?" flag":"")),
        node("span",c.score_pct+" / 100","field-score"));
      const body=node("div",undefined,"field-body");
      body.append(node("p",count(c.observed)+" observed · "+count(c.physical_missing)+" empty · "+count(c.placeholder_missing)+" other missing markers · "+count(c.distinct)+" distinct observed values."));
      if (c.alerts.length) {
        const list=node("ul");
        for (const a of c.alerts) {
          const item=node("li"); item.append(node("strong",labels[a.rule]+". "),document.createTextNode(ruleText(a,c)+" "+a.note));
          if (a.record_numbers.length) item.append(node("div","Example data records: "+a.record_numbers.join(", ")+".","hint"));
          list.append(item);
        }
        body.append(list);
      } else body.append(node("p","The active thresholds produced no scoring flags. A field can still contain plausible but incorrect values.","hint"));
      details.append(summary,body); details.open = c===active;
      out.append(details);
    });
  }
  function renderResult(state) {
    const {report:r, name, sample, duplicate}=state;
    const flagged=r.columns.filter(c=>c.alerts.length).length;
    el("results-title").textContent=name;
    el("metric-score").textContent=pct(r.score_pct); el("metric-potential").textContent=pct(r.potential_pct);
    el("metric-fields").textContent=flagged+" of "+r.field_count;
    el("result-interpretation").textContent=count(r.rows)+" data records · "+count(r.field_count)+" fields. "+
      (sample?"Worked-example profile. Text-width checks apply to "+r.policy.contract.format_fields.join(", ")+".":"Default CSV profile. Width checks apply to every field. Values are read as text.")+
      " Record numbers start at 1 after the header.";
    const box=el("contract-result"); box.replaceChildren(); box.className="";
    if (r.contract_status==="Review") {
      box.className="contract-review"; box.append(node("strong","Business rules need review."));
      for(const f of r.contract_findings) box.append(node("p",f.fields.join(", ")+": "+f.note+" "+count(f.count)+" of "+count(f.denominator)+" records. Example records: "+f.record_numbers.join(", ")+"."));
    } else if(r.contract_status==="Passed") {
      box.append(node("p","Business rules passed for the configured required fields, key and patterns.","hint"));
    } else {
      box.append(node("p",sample ? "This example specifies width checks. It has no required-field, key or pattern rules." :
        "No business contract supplied. Use the Python kit for your own required fields, key and patterns.","hint"));
    }
    el("trial-panel").hidden=sample!=="cds_offers";
    if(sample==="cds_offers") {
      el("trial-note").textContent=duplicate?
        "The copied application adds $12,601.65 in proposed principal. The key check identifies records 1 and 1,409. The 94% field score stays the same.":
        "Try repeating the first application in a separate simulation and compare the field score with the unique-key check.";
      el("trial-toggle").textContent=duplicate?"Restore original sample":"Try a duplicate row";
    }
    el("show-fields").value="all";
    renderFields();
  }
  function hideReport() {
    current=null; el("results").hidden=true; el("field-results").replaceChildren();
    el("contract-result").replaceChildren(); el("trial-panel").hidden=true;
  }
  function setPaste(visible,focus) {
    el("paste-panel").hidden=!visible; el("paste-open").setAttribute("aria-expanded",String(visible));
    if (focus) (visible?el("paste-text"):el("paste-open")).focus();
  }
  async function hash(data) {
    if (!window.crypto || !window.crypto.subtle) return null;
    const result=await crypto.subtle.digest("SHA-256",data);
    return [...new Uint8Array(result)].map(b=>b.toString(16).padStart(2,"0")).join("");
  }
  async function run(getSource,name,sample=null,duplicate=false) {
    const seq=++requestNumber;
    hideReport();
    el("run-error").hidden=true; el("run-error").textContent="";
    el("run-status").textContent="Reading "+name+"…";
    try {
      const source=await getSource();
      const data=typeof source==="string"?new TextEncoder().encode(source):source;
      const text=typeof source==="string"?source:new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(source);
      const contractText=sample ? window.forensicContracts[sample] : null;
      const report=runs.auditCSV(text,contractText?JSON.parse(contractText):{});
      const hashes=await Promise.all([hash(data),contractText?hash(new TextEncoder().encode(contractText)):null]);
      if(seq!==requestNumber) return;
      report.input_sha256=hashes[0]; report.contract_sha256=hashes[1];
      current={report,name,sample,duplicate};
      el("results").hidden=false; renderResult(current);
      el("run-status").textContent="Scorecard ready.";
      el("results").focus({preventScroll:true}); el("results").scrollIntoView({block:"start"});
    } catch(error) {
      if(seq!==requestNumber) return;
      hideReport(); el("run-status").textContent="";
      el("run-error").textContent="Could not score this input. "+(error.name==="TypeError" && /encoded data/i.test(error.message)?"Use a UTF-8 CSV file.":error.message);
      el("run-error").hidden=false;
      el("run-error").scrollIntoView({block:"nearest"});
    }
  }
  function runExample(sample,duplicate=false) {
    if (!Object.hasOwn(sampleNames,sample)) return;
    el("file").value=""; el("sample").value=sample; setPaste(false,false);
    let csv=window.forensicExamples[sample];
    if(duplicate) {
      // This controlled trial uses the fixed single-line, LF-terminated CDS fixture.
      const records=csv.trimEnd().split(/\r?\n/);
      csv=records.concat(records[1]).join("\n")+"\n";
    }
    run(()=>csv,sampleNames[sample]+(duplicate?" · deliberate duplicate":""),sample,duplicate);
  }
  el("file").addEventListener("change",()=>{
    const file=el("file").files[0]; if (!file) return;
    setPaste(false,false);
    run(async()=>{
      if(file.size>runs.limits.bytes) throw new Error("File exceeds 2 MiB. For larger inputs use the local Python kit.");
      return new Uint8Array(await file.arrayBuffer());
    },file.name);
  });
  el("paste-open").addEventListener("click",()=>setPaste(el("paste-panel").hidden,true));
  el("paste-cancel").addEventListener("click",()=>setPaste(false,true));
  el("paste-run").addEventListener("click",()=>{el("file").value="";run(()=>el("paste-text").value,"Pasted CSV");});
  el("sample-form").addEventListener("submit",e=>{e.preventDefault();runExample(el("sample").value);});
  document.querySelectorAll("[data-case]").forEach(b=>b.addEventListener("click",()=>runExample(b.dataset.case)));
  el("trial-toggle").addEventListener("click",()=>{if(current?.sample==="cds_offers")runExample("cds_offers",!current.duplicate);});
  el("show-fields").addEventListener("change",()=>{if(current)renderFields();});
  el("save").addEventListener("click",()=>{
    if(!current)return;
    const blob=new Blob([JSON.stringify(current.report,null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob);
    const a=node("a");a.href=url;a.download="forensic-scorecard.json";document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  el("clear").addEventListener("click",()=>{
    requestNumber++;hideReport();el("paste-text").value="";el("file").value="";setPaste(false,false);
    el("run-status").textContent="Input and result cleared.";el("file").focus();
  });
  const menu=el("menu"); menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{menu.open=false;}));
  document.addEventListener("keydown",e=>{if(e.key==="Escape" && menu.open){menu.open=false;menu.querySelector("summary").focus();}});
  document.addEventListener("click",e=>{if(menu.open&&!menu.contains(e.target))menu.open=false;});
})();
