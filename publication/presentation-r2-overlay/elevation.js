/* Recorded specimen presentation. The scoring core and source bytes are unchanged. */
(function(root){
  "use strict";
  const allowedRecords=["M000006","M005143"];
  function recordView(core,csv,key,badCopy){
    if(!allowedRecords.includes(key))throw new Error("Choose one of the two recorded merchants in this exhibit.");
    const parsed=core.parseCSV(csv),idx=parsed.headers.indexOf("merchant_key");
    const rowIndex=parsed.rows.findIndex(r=>r[idx]===key);
    if(rowIndex<0)throw new Error("The selected merchant is unavailable in the bundled source. Read the paired evidence below.");
    const original=parsed.rows[rowIndex].slice(),shown=original.slice();
    const principalIndex=parsed.headers.indexOf("recession_energy_principal_usd"),balanceIndex=parsed.headers.indexOf("recession_energy_day120_receivable_usd");
    if(principalIndex<0||balanceIndex<0)throw new Error("The expected Stress fields are unavailable. Read the paired evidence below.");
    const unbooked=original[principalIndex]===""&&original[balanceIndex]==="";
    if(badCopy&&unbooked){shown[principalIndex]="0.00";shown[balanceIndex]="0.00";}
    const principal=shown[principalIndex],balance=shown[balanceIndex];
    return {key,recordNumber:rowIndex+1,principal,balance,unbooked,changed:badCopy&&unbooked,
      financed:principal!==""&&Number(principal)>0,payoff:principal!==""&&Number(principal)>0&&balance!==""&&Number(balance)===0};
  }
  const api=Object.freeze({recordView,allowedRecords});
  if(typeof module!=="undefined"&&module.exports){module.exports=api;return;}
  root.ForensicPresentation=api;
  const byId=id=>document.getElementById(id);
  function node(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
  function setQuery(values,push){
    const u=new URL(location.href);
    for(const [key,value] of Object.entries(values)){if(value===null)u.searchParams.delete(key);else u.searchParams.set(key,value);}
    if(u.href!==location.href)history[push?"pushState":"replaceState"](null,"",u);
  }
  function renderRecord(push=false){
    const selected=byId("proof-record"),bad=document.querySelector('input[name="proof-copy"]:checked').value==="bad";
    const error=byId("record-lens-error");error.hidden=true;error.textContent="";
    try{
      if(!root.ForensicScorecard||!root.ForensicCaseInputs?.msbf?.csv)throw new Error("The recorded specimen could not load. Reload this page or read the paired evidence below.");
      const v=recordView(root.ForensicScorecard,root.ForensicCaseInputs.msbf.csv,selected.value,bad);
      const out=byId("record-lens"),heading=node("div",undefined,"record-view-heading");
      heading.append(node("h3",v.key+" · "+(bad?"deliberate bad copy":"original source")),node("p","Record "+v.recordNumber+" after the header · Stress scenario · USD"));
      const values=node("dl",undefined,"record-values");
      for(const [label,value] of [["Financed principal",v.principal],["Day-120 receivable",v.balance]]){
        const pair=node("div");pair.append(node("dt",label),node("dd",value===""?"Blank — no recorded value":"$"+Number(value).toLocaleString("en-US",{minimumFractionDigits:2,maximumFractionDigits:2})));values.append(pair);
      }
      const verdict=node("div",undefined,"purpose-verdict"+(v.changed?" rejected":""));
      if(v.changed)verdict.append(node("strong","Invalid addition — zero principal is not Stress financing; not a payoff."),node("p","This record has no Stress booking. The added zero balance does not establish a payoff."));
      else if(v.unbooked)verdict.append(node("strong","Expected blanks — no Stress booking; excluded from Stress payoff population."));
      else verdict.append(node("strong",bad?"Unchanged financed Stress record — outstanding receivable; not a payoff.":"Financed in Stress — outstanding receivable; not a payoff."),node("p",bad?"This unchanged record does not validate the rejected copy.":"The merchant still owes $64.47 at day 120."));
      const overall=node("div",undefined,"copy-verdict"+(bad?" rejected":""));overall.append(node("strong",bad?"Deliberate bad copy: Rejected for the payoff claim":"Original purpose check: Passed"),node("p","Supported Stress payoffs / governed Stress bookings: 962 / 1,005. All 3,337 original records have Baseline financing; 2,332 lack Stress financing only."));
      out.replaceChildren(heading,values,verdict,overall,node("p","Switching this view changes neither the original source nor those recorded totals.","record-caption"));
      if(push)setQuery({proof_record:selected.value==="M000006"?null:selected.value,proof_copy:bad?"bad":null},true);
    }catch(e){byId("record-lens").replaceChildren();error.textContent=e.message;error.hidden=false;}
  }
  function restoreRecord(){
    const p=new URLSearchParams(location.search),key=p.get("proof_record")||"M000006",valid=allowedRecords.includes(key);
    byId("proof-record").value=valid?key:"M000006";
    const bad=p.get("proof_copy")==="bad";
    document.querySelector('input[name="proof-copy"][value="'+(bad?"bad":"original")+'"]').checked=true;
    renderRecord();
    if(!valid){const e=byId("record-lens-error");e.textContent="That record is not part of this two-record exhibit. Showing M000006; choose an available merchant above.";e.hidden=false;}
  }
  byId("proof-record").addEventListener("change",()=>renderRecord(true));
  document.querySelectorAll('input[name="proof-copy"]').forEach(r=>r.addEventListener("change",()=>renderRecord(true)));
  restoreRecord();window.addEventListener("popstate",restoreRecord);

  function revealArrival(){
    let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
    const target=byId(id);if(!target)return;
    let changed=false,parent=target.parentElement;while(parent){if(parent.tagName==="DETAILS"&&!parent.open){parent.open=true;changed=true;}parent=parent.parentElement;}
    if(target.tagName==="DETAILS"&&!target.open){target.open=true;changed=true;}
    if(changed)requestAnimationFrame(()=>target.scrollIntoView({block:"start"}));
  }
  window.addEventListener("hashchange",()=>requestAnimationFrame(revealArrival));
  window.addEventListener("popstate",()=>requestAnimationFrame(revealArrival));
  requestAnimationFrame(revealArrival);

  function wrapTables(scope){
    scope.querySelectorAll('table:not(.f1-proof-table)').forEach(table=>{
      if(table.parentElement.classList.contains("table-scroll"))return;
      const wrap=node("div",undefined,"table-scroll");wrap.tabIndex=0;wrap.setAttribute("role","region");
      wrap.setAttribute("aria-label",(table.caption?.textContent||"Evidence table")+". Scroll horizontally if needed.");
      table.before(wrap);wrap.append(table);
    });
  }
  wrapTables(document);
  for(const id of ["portfolio-report","field-results"]){new MutationObserver(()=>wrapTables(byId(id))).observe(byId(id),{childList:true,subtree:true});}
  window.addEventListener("beforeprint",()=>document.querySelectorAll(".paired-records,.f1-proof-details").forEach(d=>{d.dataset.printOpen=String(d.open);d.open=true;}));
  window.addEventListener("afterprint",()=>document.querySelectorAll("[data-print-open]").forEach(d=>{d.open=d.dataset.printOpen==="true";delete d.dataset.printOpen;}));
})(globalThis);
