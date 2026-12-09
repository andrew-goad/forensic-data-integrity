(function () {
  "use strict";
  const el = id => document.getElementById(id);
  const sampleNames = {original:"Original intake demo",central_park:"Central Park weather",cds_offers:"CDS offers"};
  const labels = {Density:"Missing values",Format_Inconsistency:"Inconsistent width",Dominant_Bias:"Value concentration",Zero_Variance:"Little variation"};
  const pct = n => n.toLocaleString("en-US",{maximumFractionDigits:2}) + "%";
  const count = n => n.toLocaleString("en-US");
  const runs = window.ForensicScorecard;
  let current=null, requestNumber=0, pendingPublic=false;
  function writeSelection(sample,duplicate,sourceCase,fields="all",push=true) {
    const u=new URL(location.href);
    const key=sample ? "sample:"+sample : sourceCase ? "case:"+sourceCase.slug : null;
    for(const name of ["workbench","duplicate","fields"])u.searchParams.delete(name);
    if(key){u.searchParams.set("workbench",key);if(duplicate)u.searchParams.set("duplicate","1");if(fields==="flagged")u.searchParams.set("fields","flagged");}
    if(key)u.hash="run";
    if(u.href!==location.href)history[push?"pushState":"replaceState"](null,"",u);
  }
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
  function frequentValues(field, values) {
    const disclosure=node("details",undefined,"frequency-inspector");
    disclosure.append(node("summary","Show most frequent values"));
    const privacy=node("p","Opening this list displays raw cell values on this screen. They stay in this tab and are omitted from the saved scorecard.","hint");
    const panel=node("div",undefined,"frequency-panel");
    disclosure.append(privacy,panel);
    disclosure.addEventListener("toggle",()=>{
      panel.replaceChildren();
      if (!disclosure.open) return;
      panel.append(node("p",count(field.observed)+" of "+count(field.observed+field.missing)+" records have observed values. Missing entries excluded below · "+count(field.physical_missing)+" empty · "+count(field.placeholder_missing)+" other missing markers."));
      if (!field.observed) {
        panel.append(node("p","No observed values in this field."));
        return;
      }
      const table=node("table",undefined,"frequency-table");
      table.append(node("caption","Most frequent observed values"));
      const head=node("thead"), labels=node("tr");
      for (const label of ["Exact value","Occurrences","Share of observed"]) {
        const th=node("th",label); th.scope="col"; labels.append(th);
      }
      head.append(labels);
      const body=node("tbody");
      for (const {value,count:occurrences} of values) {
        const tr=node("tr"), cell=node("th"); cell.scope="row";
        cell.append(node("code",JSON.stringify(value)));
        tr.append(cell,node("td",count(occurrences)),node("td",pct(100*occurrences/field.observed)));
        body.append(tr);
      }
      table.append(head,body);
      panel.append(table,node("p","Showing "+count(values.length)+" of "+count(field.distinct)+" distinct observed values. Quotes preserve spaces and leading zeroes. Ties follow first appearance.","hint"));
    });
    return disclosure;
  }
  function renderDiscovery(report, sourceNote) {
    el("grain-note").textContent=sourceNote || "Start by asking what one record represents. A value that appears once on each row is a possible key. Confirm its meaning with the source owner.";
    const definitions=[
      ["Populated on every row",c=>c.observed===report.rows],
      ["Contain repeated values",c=>c.distinct<c.observed],
      ["Distinct value on every row",c=>c.distinct===report.rows && c.observed===report.rows]
    ];
    const list=el("file-profile"); list.replaceChildren();
    for (const [label,test] of definitions) {
      const fields=report.columns.filter(test).map(c=>c.field);
      const item=node("div"), summary=node("dd");
      summary.append(node("strong",count(fields.length)+" of "+count(report.field_count)+" fields"));
      if (fields.length) {
        const visible=fields.slice(0,3).join(", ");
        summary.append(node("span",visible+(fields.length>3?" and "+count(fields.length-3)+" more":"")));
      }
      item.append(node("dt",label),summary); list.append(item);
    }
  }
  function renderFields() {
    const out=el("field-results");
    out.replaceChildren();
    const fields=current.report.columns.filter(c=>el("show-fields").value==="all" || c.alerts.length);
    if (!fields.length) { out.append(node("p","No fields triggered a default scoring rule under this profile.","hint")); return; }
    const active = fields.find(c=>c.alerts.length) || fields[0];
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
      } else body.append(node("p","No pattern crossed a scoring threshold. Explore the values to see how this field is used.","hint"));
      body.append(frequentValues(c,current.topValues[current.report.columns.indexOf(c)]));
      details.append(summary,body); details.open = c===active;
      out.append(details);
    });
  }
  function renderResult(state) {
    const {report:r, name, sample, duplicate, sourceCase}=state;
    const grainNotes={
      original:"One row is one generated intake record in the original demonstration.",
      central_park:"One row is one daily observation at the Central Park station in October 2024.",
      cds_offers:"One source row represents one simulated application on the selected baseline run."
    };
    const scope=sourceCase?.scope || grainNotes[sample];
    renderDiscovery(r,scope ? scope+" A distinct value on every row describes this file. Check the source definition before choosing an identifier." : null);
    const flagged=r.columns.filter(c=>c.alerts.length).length;
    el("results-title").textContent=name;
    el("metric-score").textContent=pct(r.score_pct); el("metric-potential").textContent=pct(r.potential_pct);
    el("metric-fields").textContent=flagged+" of "+r.field_count;
    const formats=r.policy.contract.format_fields;
    const widths=!formats?"Width checks apply to every field.":formats.length?"Text-width checks apply to "+formats.join(", ")+".":"No fields are selected for width checks.";
    el("result-interpretation").textContent=count(r.rows)+" data records · "+count(r.field_count)+" fields. "+
      (sample || sourceCase?"Worked-example profile. ":"Default CSV profile. Values are read as text. ")+widths+
      " Record numbers start at 1 after the header.";
    const box=el("contract-result"); box.replaceChildren(); box.className="";
    if (r.contract_status==="Review") {
      box.className="contract-review"; box.append(node("strong","Declared contract: Review."));
      for(const f of r.contract_findings) box.append(node("p",f.fields.join(", ")+": "+f.note+" "+count(f.count)+" of "+count(f.denominator)+" records. Example records: "+f.record_numbers.join(", ")+"."));
    } else if(r.contract_status==="Passed") {
      box.append(node("p","Declared contract: Passed. The configured required-field, key and/or pattern rules passed; this is not a purpose-specific validation.","hint"));
    } else {
      box.append(node("p",sample || sourceCase ? "Declared contract: Not configured. This example configures field-width checks for the profile only; no configured required-field, key or pattern rules." :
        "Declared contract: Not configured. No configured required-field, key or pattern rules; default field profile only. Use the local Python kit to configure rules.","hint"));
    }
    el("trial-panel").hidden=sample!=="cds_offers";
    if(sample==="cds_offers") {
      el("trial-note").textContent=duplicate?
        "The copied application adds $12,601.65 in proposed principal. The key check identifies records 1 and 1,409. The 94% field score stays the same.":
        "Try repeating the first application in a separate simulation and compare the field score with the unique-key check.";
      el("trial-toggle").textContent=duplicate?"Restore original sample":"Try a duplicate row";
    }
    el("show-fields").value=new URLSearchParams(location.search).get("fields")==="flagged"?"flagged":"all";
    renderFields();
  }
  function hideReport() {
    current=null; el("results").hidden=true; el("field-results").replaceChildren();
    el("contract-result").replaceChildren(); el("file-profile").replaceChildren();
    el("grain-note").textContent=""; el("results-title").textContent="";
    el("result-interpretation").textContent=""; el("trial-panel").hidden=true;
    for (const id of ["metric-score","metric-potential","metric-fields","trial-note","trial-toggle"]) el(id).textContent="";
    el("show-fields").value="all";
  }
  function resetOutput() {
    // A pending file read or digest must never restore an old result or error after a switch.
    requestNumber++;
    pendingPublic=false;
    hideReport();
    el("run-error").hidden=true; el("run-error").textContent="";
    el("run-status").textContent="";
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
  async function run(getSource,name,{kind,sample=null,duplicate=false,sourceCase=null,restore=false}) {
    resetOutput();
    // History can restore an unselected URL before a public result exists.
    pendingPublic=Boolean(sample||sourceCase);
    const shouldFocus=!restore || location.hash==="#run" || location.hash==="#results";
    if(!restore)writeSelection(sample,duplicate,sourceCase);
    const seq=requestNumber;
    if (kind!=="paste") {
      el("paste-text").value="";
      setPaste(false,false);
    }
    if (kind!=="file") el("file").value="";
    el("clear").hidden=false;
    el("run-status").textContent="Reading "+name+"…";
    try {
      const source=await getSource();
      if(seq!==requestNumber) return;
      const data=typeof source==="string"?new TextEncoder().encode(source):source;
      const text=typeof source==="string"?source:new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(source);
      const contractText=sourceCase ? window.ForensicCaseInputs[sourceCase.slug].contractText : sample ? window.forensicContracts[sample] : null;
      const {report,topValues}=runs.auditCSVWithValues(text,contractText?JSON.parse(contractText):{});
      const hashes=await Promise.all([hash(data),contractText?hash(new TextEncoder().encode(contractText)):null]);
      if(seq!==requestNumber) return;
      pendingPublic=false;
      report.input_sha256=hashes[0]; report.contract_sha256=hashes[1];
      current={report,topValues,name,sample,duplicate,sourceCase,kind};
      el("results").hidden=false; renderResult(current);
      el("run-status").textContent="Scorecard ready.";
      if(shouldFocus){el("results").focus({preventScroll:true}); el("results").scrollIntoView({block:"start"});}
    } catch(error) {
      if(seq!==requestNumber) return;
      pendingPublic=false;
      hideReport(); el("run-status").textContent="";
      el("run-error").textContent="Could not score this input. "+(error.name==="TypeError" && /encoded data/i.test(error.message)?"Use a UTF-8 CSV file.":error.message);
      el("run-error").hidden=false;
      el("run-error").scrollIntoView({block:"nearest"});
    }
  }
  function runExample(sample,duplicate=false,restore=false) {
    if (!Object.hasOwn(sampleNames,sample)) return;
    el("sample").value=sample;
    let csv=window.forensicExamples[sample];
    if(duplicate) {
      // This controlled trial uses the fixed single-line, LF-terminated CDS fixture.
      const records=csv.trimEnd().split(/\r?\n/);
      csv=records.concat(records[1]).join("\n")+"\n";
    }
    return run(()=>csv,sampleNames[sample]+(duplicate?" · deliberate duplicate":""),{kind:"example",sample,duplicate,restore});
  }
  document.addEventListener("click",event=>{
    const button=event.target.closest?.("button[data-study]");
    if (!button) return;
    const slug=button.dataset.study;
    const collection=window.ForensicCasesV2;
    const sourceCase=collection.portfolio.find(c=>c.slug===slug) || (collection.public_story?.slug===slug ? collection.public_story : null);
    const input=window.ForensicCaseInputs?.[slug];
    if (!sourceCase || !input) return;
    if (slug==="cds") {
      runExample("cds_offers");
      return;
    }
    run(()=>input.csv,sourceCase.title,{kind:"example",sourceCase});
  });
  el("file").addEventListener("change",()=>{
    const file=el("file").files[0]; if (!file) return;
    run(async()=>{
      if(file.size>runs.limits.bytes) throw new Error("File exceeds 2 MiB. For larger inputs use the local Python kit.");
      return new Uint8Array(await file.arrayBuffer());
    },file.name,{kind:"file"});
  });
  el("paste-open").addEventListener("click",()=>setPaste(el("paste-panel").hidden,true));
  el("paste-cancel").addEventListener("click",()=>setPaste(false,true));
  el("paste-text").addEventListener("input",()=>{
    resetOutput();writeSelection(null,false,null,"all",false);
    el("file").value="";
    el("clear").hidden=false;
  });
  el("paste-run").addEventListener("click",()=>run(()=>el("paste-text").value,"Pasted CSV",{kind:"paste"}));
  el("sample-form").addEventListener("submit",e=>{e.preventDefault();runExample(el("sample").value);});
  document.querySelectorAll("[data-case]").forEach(b=>b.addEventListener("click",()=>runExample(b.dataset.case)));
  el("trial-toggle").addEventListener("click",()=>{if(current?.sample==="cds_offers")runExample("cds_offers",!current.duplicate);});
  el("show-fields").addEventListener("change",()=>{if(current){renderFields();if(current.sample||current.sourceCase)writeSelection(current.sample,current.duplicate,current.sourceCase,el("show-fields").value);}});
  el("save").addEventListener("click",()=>{
    if(!current)return;
    const exported={...current.report,presentation_context:{source_name:current.name,origin:current.kind,public_example:current.sourceCase?.slug||current.sample||null,deliberate_duplicate:current.duplicate,field_filter:el("show-fields").value,raw_cell_values_included:false}};
    const blob=new Blob([JSON.stringify(exported,null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob);
    const a=node("a");a.href=url;a.download="forensic-scorecard.json";document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  el("clear").addEventListener("click",()=>{
    resetOutput();writeSelection(null,false,null);el("paste-text").value="";el("file").value="";setPaste(false,false);
    el("clear").hidden=true;
    el("run-status").textContent="Input and result cleared.";el("file").focus();
  });
  async function restoreWorkbench(){
    const p=new URLSearchParams(location.search),selected=p.get("workbench");
    if(!selected){if(pendingPublic||current?.sample||current?.sourceCase){resetOutput();el("clear").hidden=true;}return;}
    const duplicate=p.get("duplicate")==="1";
    const active=current?.sample?"sample:"+current.sample:current?.sourceCase?"case:"+current.sourceCase.slug:null;
    if(active===selected && Boolean(current?.duplicate)===duplicate){el("show-fields").value=p.get("fields")==="flagged"?"flagged":"all";renderFields();return;}
    try {
      if(selected.startsWith("sample:")&&Object.hasOwn(sampleNames,selected.slice(7))){await runExample(selected.slice(7),selected==="sample:cds_offers"&&duplicate,true);}
      else if(selected.startsWith("case:")){
        const slug=selected.slice(5),collection=window.ForensicCasesV2;
        const sourceCase=collection.portfolio.find(c=>c.slug===slug)||(collection.public_story?.slug===slug?collection.public_story:null);
        if(!sourceCase||!window.ForensicCaseInputs?.[slug])throw new Error("That saved example is unavailable. Choose a worked example or load your CSV.");
        await run(()=>window.ForensicCaseInputs[slug].csv,sourceCase.title,{kind:"example",sourceCase,restore:true});
      }else throw new Error("That saved example is unavailable. Choose a worked example or load your CSV.");
    }catch(error){resetOutput();el("run-error").textContent=error.message;el("run-error").hidden=false;}
  }
  window.addEventListener("popstate",restoreWorkbench);
  restoreWorkbench();
  const menu=el("menu"); menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{menu.open=false;}));
  document.addEventListener("keydown",e=>{if(e.key==="Escape" && menu.open){menu.open=false;menu.querySelector("summary").focus();}});
  document.addEventListener("click",e=>{if(menu.open&&!menu.contains(e.target))menu.open=false;});
})();
