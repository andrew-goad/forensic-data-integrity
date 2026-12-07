(function(){
  "use strict";
  function reveal(){
    let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
    const target=document.getElementById(id);if(!target)return;
    let changed=false,p=target.parentElement;while(p){if(p.tagName==="DETAILS"&&!p.open){p.open=true;changed=true;}p=p.parentElement;}
    if(target.tagName==="DETAILS"&&!target.open){target.open=true;changed=true;}
    if(changed)requestAnimationFrame(()=>target.scrollIntoView({block:"start"}));
  }
  document.querySelectorAll("table").forEach(table=>{
    const wrap=document.createElement("div");wrap.className="table-scroll";wrap.tabIndex=0;wrap.setAttribute("role","region");wrap.setAttribute("aria-label",(table.caption?.textContent||"Evidence table")+". Scroll horizontally if needed.");table.before(wrap);wrap.append(table);
  });
  window.addEventListener("hashchange",reveal);window.addEventListener("popstate",reveal);reveal();
})();
