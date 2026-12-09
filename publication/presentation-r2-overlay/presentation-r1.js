/* Section/location cues only. Existing record/workbench state and genuine history are preserved. */
(()=>{"use strict";const rootPage=!!document.getElementById('decision');
const methods=new Set(['method','reproduce','reproduce-title','assumptions','assumptions-title']);
const overview=new Set(['','decision','payoff-title','main']);
const use=new Set(['run','run-title','file','paste-open','sample-form','sample','paste-panel','paste-text','paste-run','paste-cancel','run-status','run-error','clear','results','results-title','save','discovery-title','grain-note','file-profile','metric-score','metric-potential','metric-fields','result-interpretation','contract-result','trial-panel','trial-note','trial-toggle','show-fields','field-results','python']);
function update(){let id;try{id=decodeURIComponent(location.hash.slice(1))}catch{id=''};if(id==='menu'){if(document.querySelector('.portfolio-tabs [aria-current]'))return;id='';}const target=document.getElementById(id);let parent=rootPage?(overview.has(id)?'decision':methods.has(id)?'method':use.has(id)?'run':'repair-proof'):'repair-proof';if(rootPage&&target&&!overview.has(id)&&!methods.has(id)&&!use.has(id)){const owner=target.closest('section[id]');if(owner&&methods.has(owner.id))parent='method';if(owner&&use.has(owner.id))parent='run';}
document.querySelectorAll('.portfolio-tabs [data-parent]').forEach(a=>{if(a.dataset.parent===parent)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
if(!rootPage){const local=id==='two-merchants-title'?'two-merchants':id==='trace-title'?'trace':id;document.querySelectorAll('.r1-local-nav a').forEach(a=>{if(a.getAttribute('href')==='#'+local)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});}
if(target){let n=target;while(n){if(n.tagName==='DETAILS')n.open=true;n=n.parentElement;}requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));}}
addEventListener('hashchange',update);addEventListener('popstate',()=>requestAnimationFrame(update));requestAnimationFrame(update);
const menu=document.getElementById('menu');menu?.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary')?.focus();}});
if(rootPage)document.querySelectorAll('#menu a,.portfolio-tabs a').forEach(a=>{const href=a.getAttribute('href');if(href?.startsWith('#'))a.addEventListener('click',()=>{if(menu)menu.open=false;});});
})();
