# ♿ Accessibility baseline (v1.2.0, improvement 5): screen reader + keyboard support, WCAG 2.2 fixes,
# British Dyslexia Association style items. Always on (no switch): none of this changes how the page looks
# for a mouse/touch user except a focus ring when tabbing, bigger tap targets and darker accent text in light themes.
# Works by patching the DOM after render (renderQ/answer wrapped, MutationObservers on re-rendering containers).

SETTINGS_CARD = r'''
  <div class="card" id="a11yCard"><div class="big">⌨️ Keyboard &amp; screen reader</div>
    <p class="muted">Everything works without a mouse. These keys work on every tab:</p>
    <ul class="a11yKeys">
      <li><span class="kbd">Tab</span> / <span class="kbd">Shift</span>+<span class="kbd">Tab</span>: move between buttons. The first Tab press offers <b>Skip to content</b>.</li>
      <li><span class="kbd">←</span> <span class="kbd">→</span> on the tab bar: move between tabs, then <span class="kbd">Enter</span> to open one.</li>
      <li><span class="kbd">↑</span> <span class="kbd">↓</span> in a question: move between answer choices; <span class="kbd">Space</span> or <span class="kbd">Enter</span> answers. <span class="kbd">1</span>–<span class="kbd">4</span> still work.</li>
      <li><span class="kbd">Esc</span>: closes the calculator, look-up box, definition popup, breathing break and messages.</li>
    </ul>
    <p class="muted" style="margin-bottom:0">Screen readers hear right/wrong, timer warnings and messages as they happen. Your device's "reduce motion" setting is honored even when the Reduce motion tool is off.</p>
  </div>
'''

CSS = r'''
/* ===== ♿ a11y_ext ===== */
.a11y-sr{position:absolute!important;width:1px!important;height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;white-space:nowrap!important;border:0!important}
.a11y-skip{position:fixed;left:10px;top:-80px;z-index:200;background:var(--accent);color:#1a1300;font-weight:800;padding:12px 18px;border-radius:12px;text-decoration:none;min-height:44px}
.a11y-skip:focus{top:10px}
/* visible focus ring in every theme: ink-colored outline with a background-colored halo, so it shows on any surface */
:focus-visible{outline:3px solid var(--ink)!important;outline-offset:2px!important;box-shadow:0 0 0 6px var(--bg)!important}
.sw input:focus-visible{box-shadow:none!important}
.sw input:focus-visible+span{outline:3px solid var(--ink)!important;outline-offset:3px;box-shadow:0 0 0 6px var(--bg)}
body.cb :focus-visible{outline-style:solid!important}
section[tabindex="-1"]:focus,.q[tabindex="-1"]:focus,#fb:focus{outline:none!important;box-shadow:none!important}
/* WCAG 2.4.11 focus not obscured: keep the focused thing clear of the sticky toolbar and the floating buttons */
html{scroll-padding-top:90px;scroll-padding-bottom:120px}
:focus{scroll-margin-top:90px;scroll-margin-bottom:120px}
/* target size: our rule is 44 px (WCAG 2.5.8 asks for 24 px) */
.btn,nav button,.opt,.mopt,.rdb,.ltfab,#lkBtn,.lttoast .btn,#ltCalc .kp button,.jumpbar .btn,.tch .btn{min-height:44px}
.ltfab,#lkBtn,#ltCx,#lkX,#glX,.lttoast .btn{min-width:44px}
.rdb{display:inline-flex;align-items:center}
input.dn,.stgrid input,:where(input[type=checkbox]){width:24px;height:24px}
.a11yDone{display:flex;align-items:center;gap:8px;min-height:44px;margin:4px 0;font-size:.9rem;color:var(--muted);cursor:pointer}
.a11yDnMark{display:inline-block;width:22px;height:22px;border:2px solid var(--muted);border-radius:5px;margin-right:8px;vertical-align:middle;position:relative;cursor:pointer}
.a11yDnMark.on{background:#69f0ae;border-color:#69f0ae}.a11yDnMark.on::after{content:"✓";position:absolute;inset:0;text-align:center;line-height:18px;font-weight:900;color:#111;font-size:14px}
body.cb .a11yDnMark.on{background:#56b4e9;border-color:#56b4e9}
body.light .a11yDone{color:var(--muted-a11y)}
body.light .gcard .gb{opacity:1}
.a11yKeys li{margin:6px 0}
/* chips with no color for this arcade (unit not in the profile) */
.chip.a11yChipFb{background:#c9c7d6!important;color:#111!important}
/* BDA style guide: left-aligned, roomy lines and paragraphs in reading text */
details.note,details.note p,details.note li,details.note td,.gbody,.gbody p,.gbody li,.hack,.cheatbody,.cheatbody p,.cheatbody li,.fb,.q,.term{text-align:left;text-align-last:auto;hyphens:manual}
details.note p,details.note li,.gbody p,.gbody li,.hack,.cheatbody li,.fb{line-height:1.6}
details.note p,.gbody p{margin:0 0 .85em}
details.note li,.gbody li{margin:.45em 0}
body.t-easyfont details.note :is(i,em,cite,dfn),body.t-easyfont .gbody :is(i,em,cite,dfn),body.t-easyfont .hack :is(i,em),body.t-easyfont .fb :is(i,em){font-style:normal!important;font-weight:700}
body.t-easyfont.light{--panel:#fffdf7}
body.th-mono{--ink:#f2f2ee;--bg:#0b0b0b}
/* contrast: accent-colored TEXT is too pale on light themes (accent stays as a fill color) */
body.light .hack b,body.light .cheatbody h4,body.light .cheatbody h3,body.light .big b,body.light .trapcard b,body.light .score,body.light .tlday b,body.light a:not(.btn){color:color-mix(in srgb,var(--accent) 38%,#000)}
body.light{--muted-a11y:color-mix(in srgb,var(--muted) 82%,#000)}
body.light .muted,body.light .dis,body.light .gby,body.light .gb{color:var(--muted-a11y)!important}
body.light .btn:not(.primary):not(.yt){color:var(--ink)}
/* reduced motion from the device, even without the calm tool */
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;scroll-behavior:auto!important}}
@media (max-width:520px){html{scroll-padding-bottom:100px}:focus{scroll-margin-bottom:100px}}
'''

JS = r'''
(()=>{
 const LT=()=>window.__lt||{};
 const $$=(s,r)=>[...(r||document).querySelectorAll(s)];
 let kbd=false; addEventListener("keydown",e=>{ if(e.key==="Tab"||e.key.startsWith("Arrow")) kbd=true; },true); addEventListener("pointerdown",()=>{ kbd=false; },true);
 // ----- live region -----
 const live=document.createElement("div"); live.id="a11yLive"; live.className="a11y-sr"; live.setAttribute("aria-live","polite"); live.setAttribute("role","status"); document.body.appendChild(live);
 let liveT=0; function announce(msg){ msg=String(msg||"").replace(/\s+/g," ").trim(); if(!msg) return; clearTimeout(liveT); live.textContent=""; liveT=setTimeout(()=>{ live.textContent=msg; },60); }
 window.__a11y={announce};
 // ----- skip link -----
 const skip=document.createElement("a"); skip.className="a11y-skip"; skip.href="#"; skip.textContent="Skip to content";
 skip.onclick=e=>{ e.preventDefault(); const s=document.getElementById(typeof activeTab!=="undefined"?activeTab:"plan"); if(!s) return; s.setAttribute("tabindex","-1"); s.focus(); };
 document.body.prepend(skip);
 // ----- nav as a tablist -----
 const nav=document.getElementById("nav");
 function navSync(){ if(!nav) return; nav.setAttribute("role","tablist"); nav.setAttribute("aria-label","Sections");
   $$("button[data-t]",nav).forEach(b=>{ const t=b.dataset.t, s=document.getElementById(t); b.id=b.id||"tab-"+t; b.setAttribute("role","tab");
     const on=b.classList.contains("on"); b.setAttribute("aria-selected",on?"true":"false"); b.tabIndex=on?0:-1;
     if(s){ b.setAttribute("aria-controls",t); s.setAttribute("role","tabpanel"); s.setAttribute("aria-labelledby",b.id); } }); }
 if(nav){ nav.addEventListener("click",()=>setTimeout(navSync,0));
   nav.addEventListener("keydown",e=>{ const L=$$("button[data-t]",nav).filter(b=>b.offsetParent!==null); const i=L.indexOf(document.activeElement); if(i<0) return;
     let j=null; if(e.key==="ArrowRight"||e.key==="ArrowDown") j=(i+1)%L.length; else if(e.key==="ArrowLeft"||e.key==="ArrowUp") j=(i-1+L.length)%L.length; else if(e.key==="Home") j=0; else if(e.key==="End") j=L.length-1;
     if(j==null) return; e.preventDefault(); e.stopPropagation(); L.forEach(b=>b.tabIndex=-1); L[j].tabIndex=0; L[j].focus(); });
   new MutationObserver(()=>navSync()).observe(nav,{childList:true}); navSync(); }
 // ----- quiz options as a radiogroup -----
 let stemN=0;
 function patchGroup(box,optSel,stem,pickedIdx){ if(!box) return; const opts=$$(optSel,box); if(!opts.length) return;
   if(stem){ if(!stem.id) stem.id="a11yStem"+(++stemN); box.setAttribute("aria-labelledby",stem.id); }
   box.setAttribute("role","radiogroup");
   const sel=opts.findIndex((b,i)=>pickedIdx!=null?i===pickedIdx:b.classList.contains("picked"));
   opts.forEach((b,i)=>{ b.setAttribute("role","radio"); b.setAttribute("aria-checked",i===sel?"true":"false"); b.tabIndex=(sel<0?i===0:i===sel)?0:-1; });
   if(!box.dataset.a11yKeys){ box.dataset.a11yKeys="1"; box.addEventListener("keydown",e=>{ const L=$$(optSel,box); const i=L.indexOf(document.activeElement); if(i<0) return;
     let j=null; if(e.key==="ArrowDown"||e.key==="ArrowRight") j=(i+1)%L.length; else if(e.key==="ArrowUp"||e.key==="ArrowLeft") j=(i-1+L.length)%L.length; if(j==null) return;
     e.preventDefault(); e.stopPropagation(); L.forEach(b=>b.tabIndex=-1); L[j].tabIndex=0; L[j].focus(); }); } }
 const area=()=>quiz&&document.getElementById(quiz.area);
 if(typeof renderQ==="function"){ const _rq=renderQ; renderQ=function(){ const A=area(); const had=kbd&&A&&(A.contains(document.activeElement)||document.activeElement===document.body); const r=_rq.apply(this,arguments);
   try{ const A2=area(); if(A2){ const st=A2.querySelector(".q"); patchGroup(A2.querySelector("#opts"),".opt",st,null); const fb=A2.querySelector("#fb"); if(fb){ fb.setAttribute("tabindex","-1"); }
       const qb=A2.querySelector("#quitBtn"); if(qb) qb.setAttribute("aria-label","Quit this quiz");
       if(had){ const f=A2.querySelector("#opts .opt"); f&&f.focus({preventScroll:false}); } } }catch(e){ console.error(e); }
   return r; }; }
 if(typeof answer==="function"){ const _an=answer; answer=function(k){ const z=quiz, was=z&&z.answered; const hadFocus=kbd||(document.activeElement&&document.activeElement.closest&&document.activeElement.closest("#opts")); const r=_an.apply(this,arguments);
   try{ if(z&&!was&&z.answered){ const it=z.list[z.i], ok=it.order[k]===0, btns=$$("#opts .opt"); const box=document.getElementById("opts");
       patchGroup(box,".opt",null,k);
       if(z.mode==="exam"){ announce("Answer "+(k+1)+" saved."); return r; }
       btns.forEach((b,j)=>{ if(b.querySelector(".a11y-sr")) return; const s=document.createElement("span"); s.className="a11y-sr";
         s.textContent=it.order[j]===0?(j===k?" (your answer, correct)":" (correct answer)"):(j===k?" (your answer, incorrect)":""); if(s.textContent) b.appendChild(s); });
       const right=btns.find((b,j)=>it.order[j]===0); const rt=right?right.textContent.replace(/\(.*?\)\s*$/,"").replace(/^\s*\d\s*/,""):"";
       const fbt=($("fb")||{}).textContent||"";
       announce(ok?"Correct. "+fbt:"Incorrect. The answer is: "+rt+". "+fbt);
       const nb=$("nextBtn"); if(hadFocus&&nb&&!nb.classList.contains("hidden")) nb.focus(); } }catch(e){ console.error(e); }
   return r; }; }
 // mock exam options (re-rendered by mRender)
 function patchMock(){ const box=document.getElementById("mOpts"); if(!box||box.dataset.a11yDone) return; box.dataset.a11yDone="1";
   const st=box.parentElement&&box.parentElement.querySelector(".q"); patchGroup(box,".mopt",st,null);
   if(kbd&&document.activeElement===document.body){ const p=box.querySelector('.mopt[tabindex="0"]'); p&&p.focus(); } }
 // ----- timer warnings -----
 let lastQS=null, lastMS=null;
 setInterval(()=>{ try{ if(quiz&&!quiz.finished&&quiz.seconds!=null){ const s=quiz.seconds; if(lastQS!==s){ if(s===60) announce("One minute left."); else if(s===10) announce("Ten seconds left."); else if(s===0&&lastQS===1) announce("Time is up. Finish this one, or keep going."); lastQS=s; } } }catch(_){}
   try{ if(typeof mock!=="undefined"&&mock&&mock.left!=null){ const s=mock.left; if(lastMS!==s){ if(s===300) announce("Five minutes left in the mock exam."); else if(s===60) announce("One minute left in the mock exam."); lastMS=s; } } }catch(_){} },500);
 // ----- labels for icon-only buttons and unlabeled inputs -----
 const ICON={"✕":"Close","✖":"Close","×":"Times","÷":"Divide","−":"Minus","-":"Minus","+":"Plus","=":"Equals","⌫":"Backspace",".":"Decimal point","(":"Open bracket",")":"Close bracket",
   "🫁":"Breathing break","🧮":"Calculator","🔎":"Look up a word","🔍":"Search","🔊":"Read aloud","⟲":"Repeat last sentence","↺":"Repeat","▶":"Play","⏸":"Pause","⏹":"Stop","⏭":"Skip","⏮":"Back",
   "◀":"Previous","←":"Previous","→":"Next","↑":"Move up","↓":"Move down","✓":"Done","✔":"Done","🗑":"Delete","📋":"Copy","⚙️":"Settings","🎤":"Speak your answer","❓":"Help","ℹ️":"More information","⭐":"Star","🚩":"Flag","📌":"Pin"};
 const iconOnly=t=>{ t=(t||"").trim(); return !!t&&!/[\p{L}\p{N}]/u.test(t.replace(/[×÷−]/g,"")) || /^[×÷−]$/.test(t); };
 const visText=el=>{ const c=el.cloneNode(true); c.querySelectorAll(".a11y-sr").forEach(x=>x.remove()); return c.textContent.trim(); };
 function nameFor(el){ const t=visText(el); if(el.title) return el.title; const k=t.replace(/️/g,""); return ICON[t]||ICON[k]||ICON[[...k][0]]||null; }
 function labelEl(el){ if(el.hasAttribute("aria-label")||el.hasAttribute("aria-labelledby")) return;
   const t=visText(el); if(el.matches("button,[role=button],a")){ if(iconOnly(t)||!t){ const n=nameFor(el); if(n) el.setAttribute("aria-label",n); } return; }
   if(el.matches("input,select,textarea")){ if(el.type==="hidden"||el.closest("label")||(el.id&&document.querySelector(`label[for="${CSS.escape(el.id)}"]`))) return;
     if(el.classList.contains("dn")){ const sum=el.closest("summary"); const row=el.closest(".tlb"); const host=sum||row||el.parentElement;
       let txt=host?host.textContent.trim().replace(/\s+/g," ").slice(0,80):""; el.setAttribute("aria-label","Mark done"+(txt?": "+txt:"")); return; }
     const n=el.getAttribute("placeholder")||el.title||(el.closest(".row,div")&&el.closest(".row,div").textContent.trim().slice(0,60))||el.type; if(n) el.setAttribute("aria-label",n); } }
 // checkbox inside <summary> = nested interactive. Move the real checkbox into the section (labelled) and leave a
 // look-alike, non-focusable box in the summary that mirrors it and toggles it on click.
 function fixSummaryBox(cb){ if(cb.dataset.a11yMoved) return; cb.dataset.a11yMoved="1"; const d=cb.closest("details"), sum=cb.closest("summary"); if(!d||!sum) return;
   const mark=document.createElement("span"); mark.className="a11yDnMark"; mark.setAttribute("aria-hidden","true"); cb.replaceWith(mark);
   const lab=document.createElement("label"); lab.className="a11yDone"; lab.appendChild(cb); lab.appendChild(document.createTextNode(" Mark this section done"));
   cb.removeAttribute("aria-label"); cb.removeAttribute("title");
   sum.after(lab); const sync=()=>mark.classList.toggle("on",cb.checked); cb.addEventListener("change",sync); sync();
   mark.addEventListener("click",e=>{ e.preventDefault(); e.stopPropagation(); cb.click(); }); }
 // clickable cards that are <div>s: make them real buttons for the keyboard
 const CLICKY=".gcard,.lbasket,.mt.bk,#flashCard";
 function clicky(el){ if(el.dataset.a11yClick) return; el.dataset.a11yClick="1"; if(!el.hasAttribute("role")) el.setAttribute("role","button"); if(!el.hasAttribute("tabindex")) el.tabIndex=0;
   if(el.id==="flashCard"&&!el.hasAttribute("aria-label")) el.setAttribute("aria-description","Flip card");
   el.addEventListener("keydown",e=>{ if(e.target!==el) return; if(e.key==="Enter"||(e.key===" "&&el.id!=="flashCard")){ e.preventDefault(); e.stopPropagation(); el.click(); } }); }
 // chips: readable text on whatever background the theme gives them
 const lum=c=>{ c=String(c); const sr=c.startsWith("color(srgb"); const m=c.replace(/^color\(srgb/,"").match(/[\d.]+/g); if(!m) return null; if(c.includes("/")&&sr) m[3]=c.split("/")[1].match(/[\d.]+/)[0]; const [r,g,b]=m.slice(0,3).map(v=>{ v=sr?+v:+v/255; return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4); }); return {L:.2126*r+.7152*g+.0722*b,a:m[3]==null?1:+m[3]}; };
 const ratio=(a,b)=>(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
 function fixChip(el){ if(!el.isConnected||el.offsetParent===null) return; if(el.dataset.a11yC){ el.style.removeProperty("color"); el.classList.remove("a11yChipFb"); delete el.dataset.a11yC; }
   const cs=getComputedStyle(el), bg=lum(cs.backgroundColor), fg=lum(cs.color); if(!bg||!fg) return;
   if(bg.a===0){ el.classList.add("a11yChipFb"); el.dataset.a11yC="fb"; return; }
   if(ratio(bg.L,fg.L)<4.5){ const dark=ratio(bg.L,lum("rgb(17,17,17)").L), lite=ratio(bg.L,1); el.style.setProperty("color",dark>=lite?"#111":"#fff","important"); el.dataset.a11yC="1"; } }
 // ----- popups: dialog roles + Escape -----
 function dialogs(){ [["ltCalc","Calculator"],["lkPop","Look up a word"],["glPop","Definition"]].forEach(([id,n])=>{ const e=document.getElementById(id); if(e&&!e.getAttribute("role")){ e.setAttribute("role","dialog"); e.setAttribute("aria-label",n); } });
   $$(".breath").forEach(b=>{ if(!b.getAttribute("role")){ b.setAttribute("role","dialog"); b.setAttribute("aria-label","Breathing break"); const s=b.querySelector("#bskip"); if(s&&kbd) setTimeout(()=>s.focus(),0); const t=b.querySelector("#bt"); if(t) t.setAttribute("aria-live","polite"); } }); }
 const cbtn=document.getElementById("ltCalcBtn"), calc=document.getElementById("ltCalc");
 if(cbtn&&calc){ cbtn.setAttribute("aria-controls","ltCalc"); const syncC=()=>cbtn.setAttribute("aria-expanded",calc.classList.contains("hidden")?"false":"true"); syncC();
   cbtn.addEventListener("click",()=>{ syncC(); if(!calc.classList.contains("hidden")){ const i=document.getElementById("ltCi"); i&&i.focus(); } });
   new MutationObserver(syncC).observe(calc,{attributes:true,attributeFilter:["class"]});
   const ci=document.getElementById("ltCi"); if(ci){ ci.setAttribute("aria-label","Calculator input"); ci.addEventListener("keydown",e=>{ if(e.key==="Escape") closeTop(); }); } }
 const vis=e=>e&&e.isConnected&&!e.classList.contains("hidden")&&getComputedStyle(e).display!=="none"&&getComputedStyle(e).visibility!=="hidden";
 const OPENER={ltCalc:"ltCalcBtn",lkPop:"lkBtn"};
 function closeTop(){
   const br=$$(".breath").pop(); if(br){ const s=br.querySelector("#bskip"); if(s){ s.click(); return true; } br.remove(); return true; }
   const cands=$$("body > *").filter(e=>e.id!=="a11yLive"&&vis(e)&&getComputedStyle(e).position==="fixed"&&(e.matches(".lttoast,#ltCalc,#lkPop,#glPop,#tdone,[role=dialog]")||e.querySelector("button")))
     .filter(e=>e.matches(".lttoast,#ltCalc,#lkPop,#glPop,#tdone,[role=dialog]")||[...e.querySelectorAll("button")].some(b=>/^[✕✖×]$/.test(b.textContent.trim())||/^close$/i.test(b.getAttribute("aria-label")||"")))
     .sort((a,b)=>(+getComputedStyle(b).zIndex||0)-(+getComputedStyle(a).zIndex||0));
   const top=cands[0]; if(!top) return false;
   const x=[...top.querySelectorAll("button")].find(b=>/^[✕✖×]$/.test(b.textContent.trim())||/^close$/i.test(b.getAttribute("aria-label")||""));
   if(x) x.click(); else if(top.id==="tdone") top.style.display="none"; else if(top.classList.contains("lttoast")) top.remove(); else top.classList.add("hidden");
   const op=document.getElementById(OPENER[top.id]); if(op&&top.contains(document.activeElement)||document.activeElement===document.body){ op&&op.focus(); }
   return true; }
 document.addEventListener("keydown",e=>{ if(e.key!=="Escape") return; if(closeTop()) e.stopPropagation(); });
 // ----- toasts and other pop-in messages -> live region -----
 new MutationObserver(ms=>{ ms.forEach(m=>m.addedNodes.forEach(n=>{ if(n.nodeType!==1) return; if(n.classList.contains("lttoast")) announce(visText(n).replace(/\s*✕\s*$/,""));
   if(n.classList.contains("breath")) dialogs(); })); }).observe(document.body,{childList:true});
 const td=document.getElementById("tdone"); if(td) new MutationObserver(()=>{ if(vis(td)) announce(td.textContent); }).observe(td,{attributes:true,attributeFilter:["style"],childList:true});
 // ----- reduced motion: also stop smooth JS scrolling -----
 const rm=window.matchMedia?matchMedia("(prefers-reduced-motion: reduce)"):{matches:false};
 const calm=()=>rm.matches||document.body.classList.contains("t-calm");
 const _siv=Element.prototype.scrollIntoView; Element.prototype.scrollIntoView=function(o){ if(o&&typeof o==="object"&&calm()) o=Object.assign({},o,{behavior:"auto"}); return _siv.call(this,o); };
 // ----- focus not obscured (WCAG 2.4.11) -----
 document.addEventListener("focusin",e=>{ const el=e.target; if(!el||!el.getBoundingClientRect||el===document.body) return; requestAnimationFrame(()=>{ const r=el.getBoundingClientRect(); if(!r.height) return;
   let top=0, bot=innerHeight;
   $$("section:not(.hidden) .tbar, header, nav").forEach(t=>{ if(t.contains(el)) return; const cs=getComputedStyle(t); if(cs.position!=="sticky"&&cs.position!=="fixed") return; const q=t.getBoundingClientRect(); if(q.height&&q.top<=1&&q.bottom>top) top=q.bottom; });
   $$("body > *").forEach(t=>{ if(t.contains(el)||t.id==="a11yLive") return; const cs=getComputedStyle(t); if(cs.position!=="fixed"||!vis(t)||cs.pointerEvents==="none") return; const q=t.getBoundingClientRect();
     if(!q.height||q.height>innerHeight*.6) return; if(q.right<r.left||q.left>r.right) return; if(q.top>innerHeight*.5&&q.top<bot) bot=q.top; });
   if(r.top<top) scrollBy(0,r.top-top-8); else if(r.bottom>bot&&r.height<bot-top) scrollBy(0,r.bottom-bot+8); }); });
 // ----- one debounced pass over changed content -----
 let pend=new Set(), pT=0;
 function pass(root){ root=root||document;
   $$("button,[role=button],a[href],input,select,textarea",root).forEach(labelEl);
   if(root.matches&&root.matches("button,input")) labelEl(root);
   $$("summary input.dn",root).forEach(fixSummaryBox);
   $$(CLICKY,root).forEach(clicky); if(root.matches&&root.matches(CLICKY)) clicky(root);
   $$(".chip",root).forEach(fixChip);
   patchMock(); dialogs(); }
 const flush=()=>{ const L=[...pend]; pend.clear(); if(L.includes(document.body)) pass(document); else L.forEach(n=>n.isConnected&&pass(n)); };
 new MutationObserver(ms=>{ ms.forEach(m=>m.addedNodes.forEach(n=>{ if(n.nodeType===1&&n.id!=="a11yLive"&&!n.classList.contains("a11y-sr")) pend.add(n); })); if(pend.size){ clearTimeout(pT); pT=setTimeout(flush,40); } })
   .observe(document.body,{childList:true,subtree:true});
 // re-check chips when the theme / colorblind / tools change, and when a tab is shown
 const rechip=()=>setTimeout(()=>$$(".chip").forEach(fixChip),0);
 (window.__lt=window.__lt||{hooks:[]}).hooks=(window.__lt.hooks||[]); window.__lt.hooks.push(rechip);
 if(nav) nav.addEventListener("click",()=>setTimeout(()=>{ const s=document.getElementById(activeTab); s&&$$(".chip",s).forEach(fixChip); },30));
 document.addEventListener("toggle",e=>{ if(e.target instanceof HTMLDetailsElement&&e.target.open) $$(".chip",e.target).forEach(fixChip); },true);
 pass(document);
})();
'''
