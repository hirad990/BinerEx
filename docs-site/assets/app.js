(()=>{"use strict";
const root=document.documentElement;
const isFa=root.lang==="fa"||location.pathname.includes("/fa/");
const assetBase=isFa?"../assets/":"./assets/";
const $=(s,scope=document)=>scope.querySelector(s);
const $$=(s,scope=document)=>[...scope.querySelectorAll(s)];
const safeStore={get(k){try{return localStorage.getItem(k)}catch{return null}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
// Responsive navigation
const nav=$(".primary-nav"),navToggle=$(".nav-toggle");
if(nav&&navToggle)navToggle.addEventListener("click",()=>{const open=nav.classList.toggle("open");navToggle.setAttribute("aria-expanded",String(open));});
// Persisted appearance
const themeButton=$("#theme-toggle");
const applyTheme=theme=>{root.dataset.theme=theme;safeStore.set("binerex-theme",theme);if(themeButton){themeButton.innerHTML=theme==="dark"?'<i class="fa-solid fa-sun" aria-hidden="true"></i>':'<i class="fa-solid fa-moon" aria-hidden="true"></i>';themeButton.setAttribute("aria-label",theme==="dark"?(isFa?"تغییر به حالت روشن":"Switch to light mode"):(isFa?"تغییر به حالت تاریک":"Switch to dark mode"));themeButton.title=themeButton.getAttribute("aria-label");}};
applyTheme(safeStore.get("binerex-theme")==="light"?"light":"dark");
if(themeButton)themeButton.addEventListener("click",()=>applyTheme(root.dataset.theme==="dark"?"light":"dark"));
// Clipboard buttons
$$("[data-copy]").forEach(button=>{const original=button.textContent.trim()||"Copy";button.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(button.getAttribute("data-copy")||"");button.textContent=isFa?"کپی شد":"Copied";}catch{button.textContent=isFa?"کد را انتخاب کنید":"Select code";}setTimeout(()=>button.textContent=original,1500);});});
// Highlight.js: the whole HTML page remains useful without JavaScript.
if(window.hljs){$$("pre code").forEach(code=>{if(!code.className)code.classList.add("language-python");try{window.hljs.highlightElement(code)}catch{}});}
// Module catalogue local filtering
const moduleSearch=$("#module-search");
if(moduleSearch){const entries=$$(".module-entry"),count=$("#module-count");moduleSearch.addEventListener("input",()=>{const query=moduleSearch.value.trim().toLowerCase();let shown=0;entries.forEach(entry=>{const match=(entry.dataset.search||entry.textContent.toLowerCase()).includes(query);entry.hidden=!match;if(match)shown++;});if(count)count.textContent=isFa?"نمایش "+shown+" از "+entries.length+" ماژول.":"Showing "+shown+" of "+entries.length+" modules.";$$(".module-group").forEach(group=>group.hidden=!$$(".module-entry:not([hidden])",group).length);});}
// Smart Search dialog: indexed, ranked, keyboard-first.
const dialog=$("#smart-search"),searchInput=$("#smart-search-input"),results=$("#smart-search-results");
let searchIndex=null,activeResult=0,searchLinks=[];
const closeSearch=()=>{if(dialog){dialog.hidden=true;root.classList.remove("search-open");if(searchInput)searchInput.value="";if(results)results.replaceChildren();}};
const openSearch=async()=>{if(!dialog)return;dialog.hidden=false;root.classList.add("search-open");if(searchInput){searchInput.focus();searchInput.select();}if(!searchIndex){try{const response=await fetch(assetBase+"search-index.json");if(!response.ok)throw new Error("Index unavailable");searchIndex=await response.json();}catch{searchIndex=[];if(results)results.textContent=isFa?"نمایهٔ جست‌وجو بارگذاری نشد.":"Search index could not be loaded.";}}renderResults("");};
const renderResults=query=>{if(!results)return;results.replaceChildren();searchLinks=[];activeResult=0;const words=query.toLowerCase().split(/\s+/).filter(Boolean);const ranked=(searchIndex||[]).map(item=>{const title=(isFa&&item.title_fa?item.title_fa:item.title)||"";const desc=(isFa&&item.description_fa?item.description_fa:item.description)||"";const hay=(title+" "+desc+" "+(item.keywords||[]).join(" ")).toLowerCase();let score=0;for(const word of words){if(title.toLowerCase().startsWith(word))score+=8;else if(title.toLowerCase().includes(word))score+=5;if(hay.includes(word))score+=2;}return{item,title,desc,score};}).filter(x=>!words.length||x.score>0).sort((a,b)=>b.score-a.score).slice(0,14);
if(!ranked.length){const empty=document.createElement("p");empty.className="search-empty";empty.textContent=isFa?"نتیجه‌ای پیدا نشد. عبارت دیگری را امتحان کنید.":"No results. Try a different keyword.";results.append(empty);return;}
ranked.forEach(({item,title,desc})=>{const a=document.createElement("a");a.className="search-result";a.href=isFa?"../fa/"+(item.href_fa||item.href):"./"+item.href;a.innerHTML='<span class="search-result-icon"><i class="fa-solid '+(item.kind==="module"?"fa-cubes":item.kind==="guide"?"fa-book-open":"fa-file-lines")+'" aria-hidden="true"></i></span><span class="search-result-copy"></span><i class="fa-solid fa-arrow-up-right-from-square search-result-arrow" aria-hidden="true"></i>';const copy=$(".search-result-copy",a);const strong=document.createElement("strong"),small=document.createElement("small");strong.textContent=title;small.textContent=desc;copy.append(strong,small);results.append(a);searchLinks.push(a);a.addEventListener("mouseenter",()=>{activeResult=searchLinks.indexOf(a);updateActive();});});updateActive();};
const updateActive=()=>searchLinks.forEach((a,i)=>{a.classList.toggle("active",i===activeResult);if(i===activeResult)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});
if(searchInput)searchInput.addEventListener("input",()=>renderResults(searchInput.value));
const opener=$("#smart-search-open");if(opener)opener.addEventListener("click",openSearch);
if(dialog)dialog.addEventListener("click",event=>{if(event.target===dialog)closeSearch();});
document.addEventListener("keydown",event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==="k"){event.preventDefault();openSearch();}if(event.key==="Escape"&&dialog&&!dialog.hidden)closeSearch();if(dialog&&!dialog.hidden&&searchLinks.length){if(event.key==="ArrowDown"){event.preventDefault();activeResult=(activeResult+1)%searchLinks.length;updateActive();}if(event.key==="ArrowUp"){event.preventDefault();activeResult=(activeResult-1+searchLinks.length)%searchLinks.length;updateActive();}if(event.key==="Enter"&&document.activeElement===searchInput){event.preventDefault();searchLinks[activeResult]?.click();}}});
$$("[data-close-search]").forEach(x=>x.addEventListener("click",closeSearch));
// Try It: run CPython-compatible code inside a browser Web Worker using Pyodide.
const editor=$("#python-editor"),runButton=$("#run-python"),stopButton=$("#stop-python"),output=$("#python-output"),status=$("#python-status");
if(editor&&runButton&&output){
 let worker=null,busy=false,timeout=null;
 const setStatus=value=>{if(status)status.textContent=value;};
 const bootWorker=()=>{if(worker)return worker;worker=new Worker(assetBase+"python-worker.js");worker.onmessage=event=>{const data=event.data||{};if(data.type==="status")setStatus(data.text);if(data.type==="stdout"||data.type==="stderr"){output.textContent+=data.text;}if(data.type==="result"){busy=false;runButton.disabled=false;if(stopButton)stopButton.disabled=true;clearTimeout(timeout);setStatus(isFa?"اجرا تمام شد":"Finished");if(data.repr)output.textContent+=(output.textContent?"\n":"")+data.repr;}if(data.type==="error"){busy=false;runButton.disabled=false;if(stopButton)stopButton.disabled=true;clearTimeout(timeout);setStatus(isFa?"خطا":"Error");output.textContent+="\n"+data.text;}if(data.type==="ready")setStatus(isFa?"محیط پایتون آماده است":"Python environment ready");};worker.onerror=error=>{busy=false;runButton.disabled=false;if(stopButton)stopButton.disabled=true;setStatus(isFa?"خطای Worker":"Worker error");output.textContent+="\n"+error.message;};return worker;};
 runButton.addEventListener("click",()=>{if(busy)return;busy=true;runButton.disabled=true;if(stopButton)stopButton.disabled=false;output.textContent="";setStatus(isFa?"در حال آماده‌سازی پایتون و نصب BinerEx…":"Preparing Python and installing BinerEx…");bootWorker().postMessage({type:"run",code:editor.value});timeout=setTimeout(()=>{if(worker){worker.terminate();worker=null;}busy=false;runButton.disabled=false;if(stopButton)stopButton.disabled=true;setStatus(isFa?"زمان اجرا تمام شد":"Execution timed out");output.textContent+="\n"+(isFa?"اجرا بیش از حد طول کشید؛ دوباره تلاش کنید.":"Execution took too long. Restart the runner and try again.");},120000);});
 if(stopButton)stopButton.addEventListener("click",()=>{if(worker)worker.terminate();worker=null;busy=false;clearTimeout(timeout);runButton.disabled=false;stopButton.disabled=true;setStatus(isFa?"متوقف شد":"Stopped");});
 $$("[data-sample]").forEach(button=>button.addEventListener("click",()=>{editor.value=button.dataset.sample||"";output.textContent="";setStatus(isFa?"نمونه بارگذاری شد":"Sample loaded");}));
}
// Subtle reveal motion; content remains visible if observers are unavailable.
if(!matchMedia("(prefers-reduced-motion: reduce)").matches&&"IntersectionObserver"in window){document.body.classList.add("motion-ready");const targets=$$(".section-block,.doc-section,.feature-card,.stat");targets.forEach(x=>x.classList.add("reveal"));const observer=new IntersectionObserver(items=>items.forEach(item=>{if(item.isIntersecting){item.target.classList.add("visible");observer.unobserve(item.target);}}),{threshold:.08});targets.forEach(x=>observer.observe(x));}
})();