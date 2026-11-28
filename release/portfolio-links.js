// The published scorecards link to the portfolio exhibit that supplied each study.
(function () {
  "use strict";
  const portfolio = "https://andrew-goad.github.io/";
  const survival = "survival-strategy-framework/docs/showcase/";
  const studies = {
    msbf: "merchant-sales-based-financing-strategy-simulator/#25000/outcomes",
    cds: "credit_decisioning_strategy/#portfolio",
    metro2: "metro2-remediation-sandbox/#field-25",
    football: survival + "fourth-down.html",
    baseball: survival + "abs-replay.html",
    mortgage: survival + "mortgage-lock.html"
  };

  function linkProject(container, slug) {
    const title = container?.querySelector(".eyebrow");
    if (!title || !Object.hasOwn(studies, slug) || title.querySelector("a")) return;
    const link = document.createElement("a");
    link.href = portfolio + studies[slug];
    link.textContent = title.textContent;
    title.replaceChildren(link);
  }

  const report = document.getElementById("portfolio-report");
  if (report) {
    // Selecting a case or following a history entry replaces this one article.
    function linkSelectedProject() {
      const article = report.firstElementChild;
      if (article) linkProject(article, article.id.slice("case-".length));
    }
    linkSelectedProject();
    new MutationObserver(linkSelectedProject).observe(report, { childList: true });
  } else {
    const proof = document.querySelector(".case-proof");
    const slug = location.pathname.split("/").at(-2);
    linkProject(proof, slug);
  }
})();
