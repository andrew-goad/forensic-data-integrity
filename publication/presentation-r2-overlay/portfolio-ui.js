/* Saved Python scorecards are part of the offline site. Rendering uses DOM text, including all field labels. */
(function () {
  "use strict";
  const el = id => document.getElementById(id);
  const collection = window.ForensicCasesV2;
  const select = el("portfolio-select");
  const container = el("portfolio-report");
  const format = number => Number(number).toLocaleString("en-US", { maximumFractionDigits: 2 });
  const ruleNames = {
    Density: "Missing values", Dominant_Bias: "Value concentration", Format_Inconsistency: "Inconsistent width",
    Zero_Variance: "Little variation", Missing_Field: "Missing field", Required_Missing: "Required value",
    Key_Missing: "Incomplete key", Duplicate_Key: "Duplicate key", Pattern_Mismatch: "Pattern mismatch"
  };
  function node(tag, text, cls) {
    const item = document.createElement(tag);
    if (text !== undefined) item.textContent = text;
    if (cls) item.className = cls;
    return item;
  }
  function link(label, href) {
    const item = node("a", label);
    item.href = href;
    return item;
  }
  function metricList(metrics, cls) {
    const dl = node("dl", undefined, cls);
    for (const {label, value} of metrics) {
      const pair = node("div");
      pair.append(node("dt",label), node("dd",value));
      const percent=typeof value==="string" && /^(\d+(?:\.\d+)?)%$/.exec(value);
      if (cls==="case-metrics" && percent && Number(percent[1])<=100) {
        const track=node("span",undefined,"metric-track");
        track.setAttribute("aria-hidden","true");
        const mark=node("span");
        mark.style.width=percent[1]+"%"; track.append(mark); pair.append(track);
        pair.className="percent-metric";
      }
      dl.append(pair);
    }
    return dl;
  }
  function evidenceLinks(c) {
    const group = node("div", undefined, "evidence-links");
    const isFlight = c.slug === "flights";
    const explore=node("button",isFlight ? "Score with flight field rules" : "Explore these records","secondary");
    explore.type="button"; explore.dataset.study=c.slug; group.append(explore);
    const destinations = [["Read the case notes", c.documentation_url], [isFlight ? "Download CSV only" : "Input CSV", c.input_url],
      ["Field rules", c.contract_url], ["Scorecard JSON", c.report_url], ["Original source", c.source_url]];
    for (const [name,url] of destinations) if (url) group.append(link(name,url));
    if (isFlight) group.append(node("p", "Score with flight field rules gives 91.11. Upload the CSV alone in the workbench and it scores 85.56. Both use the same 930 flights. The default also flags varying widths in flight numbers and arrival delays. The flight rules check widths only for the two airport codes and scheduled departure time.", "hint"));
    return group;
  }
  function findingLine(finding) {
    const li = node("li");
    const unit = {Density:"rows missing", Dominant_Bias:"observed values match the most frequent value",
      Format_Inconsistency:"observed values differ from the most common width", Zero_Variance:"observed entries in the field",
      Required_Missing:"rows missing a required value", Key_Missing:"rows missing part of the key", Duplicate_Key:"complete-key records sharing a key",
      Missing_Field:"required headers absent", Pattern_Mismatch:"observed entries outside the required pattern"}[finding.rule] || "records";
    const countText = finding.denominator === 0 ? "No observed values" : format(finding.count) + " of " + format(finding.denominator) + " " + unit;
    li.append(node("strong", (ruleNames[finding.rule] || finding.rule) + ". "), document.createTextNode(countText + ". " + finding.note));
    if (finding.record_numbers?.length) li.append(node("div", "Example data records: " + finding.record_numbers.join(", ") + ".", "hint"));
    return li;
  }
  function reportDetails(report) {
    const details = node("details", undefined, "saved-details");
    const flagged = report.columns.filter(field=>field.alerts.length).length;
    details.append(node("summary", "Inspect field evidence · " + flagged + " of " + format(report.field_count) + " fields flagged"));
    const fieldIntro = node("p", "Record numbers start at 1 after the header. Counts and denominators below use the selected file and its field rules.", "hint");
    details.append(fieldIntro);
    const configured = report.policy?.contract || {};
    if (configured.key?.length) details.append(node("p","Configured key: " + configured.key.join(", ") + ".", "hint"));
    if (report.contract_findings?.length) {
      details.append(node("h4","Contract findings"));
      const list = node("ul");
      for (const f of report.contract_findings) {
        const li=findingLine(f);
        if (f.fields?.length) li.prepend(node("strong",f.fields.join(", ")+" · "));
        list.append(li);
      }
      details.append(list);
    }
    const fields = [...report.columns].sort((a,b)=>a.score_pct-b.score_pct);
    for (const field of fields) {
      const fieldDetails=node("details",undefined,"field");
      const summary=node("summary");
      const n=field.alerts.length;
      summary.append(node("span",field.field,"name"),node("span",n?n+" "+(n===1?"flag":"flags"):"No flags","pill"+(n?" flag":"")),node("span",field.score_pct+" / 100","field-score"));
      const body=node("div",undefined,"field-body");
      body.append(node("p",format(field.observed)+" observed · "+format(field.physical_missing)+" empty · "+format(field.placeholder_missing)+" other missing markers · "+format(field.distinct)+" distinct observed values."));
      if (n) {
        const ul=node("ul");
        for (const flag of field.alerts) ul.append(findingLine(flag));
        body.append(ul);
      }
      fieldDetails.append(summary,body);
      details.append(fieldDetails);
    }
    return details;
  }
  function purposeMetrics(c) {
    return metricList(c.metrics || [], "case-metrics");
  }
  function comparisonTable(comparison) {
    const table=node("table",undefined,"cohort-comparison");
    table.append(node("caption",comparison.caption || "Compare the two populations"));
    const head=node("thead"), headings=node("tr"), body=node("tbody");
    for (const title of comparison.columns) {
      const th=node("th",title);
      th.scope="col"; headings.append(th);
    }
    head.append(headings);
    for (const entry of comparison.rows) {
      const tr=node("tr");
      const th=node("th",entry[0]); th.scope="row"; tr.append(th);
      for (const value of entry.slice(1)) tr.append(node("td",value));
      body.append(tr);
    }
    table.append(head,body);
    return table;
  }
  function scoreSummary(report) {
    const summary=metricList([
      {label:"Generic profile score", value:format(report.score_pct)+" / 100"},
      {label:"Declared contract", value:report.contract_status},
      {label:"Records audited", value:format(report.rows)}
    ], "saved-summary");
    const wrap=node("div");wrap.append(summary,node("p","The declared contract tests its configured required-field, key and/or pattern rules. It is not a purpose-specific validation.","hint"));return wrap;
  }
  const publicStory = collection?.public_story;
  if (publicStory?.report) {
    const c=publicStory, story=el("public-story");
    story.hidden=false;
    story.append(node("p",c.project,"eyebrow"),node("h3",c.title),node("p",c.scope,"story-scope"),node("h4",c.question),node("p",c.answer),purposeMetrics(c),
      node("p",c.interpretation));
    if (c.comparison) story.append(comparisonTable(c.comparison));
    story.append(scoreSummary(c.report),reportDetails(c.report),evidenceLinks(c));
  }

  const cases = collection?.portfolio || [];
  if (!cases.length) {
    select.replaceChildren(node("option","No saved scorecards found"));
    container.append(node("p","The saved case collection could not be loaded. Open the Python kit for its case inputs and reports.","notice"));
    return;
  }
  select.replaceChildren();
  const groups=new Map();
  for(const c of cases) {
    const [projectName,...parts]=c.project.split(" · ");
    const subtitle=parts.join(" · ");
    if(!groups.has(projectName)) {
      const group=node("optgroup");
      group.label=projectName; select.append(group); groups.set(projectName,group);
    }
    const option=node("option",subtitle ? subtitle+" — "+c.title : c.title);
    option.value=c.slug; groups.get(projectName).append(option);
  }
  select.disabled=false;

  function isCredit(c) {
    return /\b(?:CDS|Credit Decisioning(?: Strategy)?)\b/i.test(c.project);
  }
  function render(c, announce) {
    select.value=c.slug;
    const card=node("article",undefined,"saved-report");
    card.id="case-"+c.slug;
    if (isCredit(c)) {
      const oldAnchor=node("span");
      oldAnchor.id="credit";
      card.append(oldAnchor);
    }
    const heading=node("div",undefined,"saved-heading");
    heading.append(node("p",c.project,"eyebrow"),node("h3",c.question || c.title),node("p",c.scope,"story-scope"));
    if (c.slug === "msbf") {
      heading.append(link("Try two records: would you count a blank as a payoff?", c.documentation_url + "#two-merchants"));
    }
    const findings=node("div",undefined,"case-findings");
    const copy=node("div");
    copy.append(node("h4","What the records show"),node("p",c.answer),node("p",c.interpretation));
    findings.append(copy,purposeMetrics(c));
    const score=node("div",undefined,"saved-audit");
    score.append(scoreSummary(c.report),reportDetails(c.report));
    card.append(heading,findings);
    if (c.comparison) card.append(comparisonTable(c.comparison));
    card.append(score,evidenceLinks(c));
    container.replaceChildren(card);
    if(announce) el("portfolio-status").textContent="Showing "+c.project+" — "+c.title+".";
  }
  function fromHash() {
    if (location.hash==="#credit") return cases.find(isCredit);
    return cases.find(c=>location.hash==="#case-"+c.slug) || cases.find(c=>c.slug===new URLSearchParams(location.search).get("forensic_case"));
  }
  function onLocation() {
    const chosen=fromHash(),c=chosen||cases[0];
    if(select.value!==c.slug)render(c,true);
    if(chosen && (location.hash==="#credit" || location.hash==="#case-"+c.slug)) {
      // A legacy fragment remains valid and carries its selected case into later section links.
      const url=new URL(location.href);
      if(url.searchParams.get("forensic_case")!==c.slug){url.searchParams.set("forensic_case",c.slug);history.replaceState(history.state,"",url);}
      container.firstElementChild.scrollIntoView({block:"start"});
    }
  }
  select.addEventListener("change",()=>{
    const c=cases.find(c=>c.slug===select.value);
    if(!c) return;
    render(c,true);
    const url=new URL(location.href);url.searchParams.set("forensic_case",c.slug);url.hash="case-"+c.slug;
    if(location.href!==url.href) {
      try { history.pushState(null,"",url); } catch { location.hash=url.hash; }
    }
  });
  window.addEventListener("hashchange",onLocation);
  window.addEventListener("popstate",onLocation);
  render(fromHash() || cases[0],false);
  if (fromHash()) requestAnimationFrame(onLocation);
})();
