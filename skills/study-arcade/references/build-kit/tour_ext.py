"""👋 Welcome tour and ✅ Start here checklist (add-on).

- The first time an arcade opens (per account: `ppxTour` syncs), a short skippable tour points at the
  tab bar, the study timeline, Study Notes, Sprint, Settings and Learning Tools. Not on Watch mode, and not in automated browsers (tests set `window.__tourForce`).
- 🎯 Game Plan gets a ✅ Start here card: set your exam date, do one Sprint, pick a theme, turn on
  Learning Tools, try Watch mode, put the arcade on your Home Screen. Items tick themselves when done
  (or by hand); the card can be closed.
- ⚙️ Settings › 👋 Getting started replays the tour and brings the card back.
"""

PLAN_CARD = '''  <div class="card hidden" id="tuStart"><div class="tuHead"><div class="big">✅ Start here</div>
    <button class="btn" id="tuHide" type="button" aria-label="Close the Start here card">✕</button></div>
    <p class="muted" style="margin:4px 0 8px">A few quick things to get the most out of your arcade. <span id="tuCount"></span></p>
    <ul id="tuList" class="tuList"></ul>
  </div>
'''

SETTINGS_CARD = '''
    <div class="card" id="tuCard"><div class="big">👋 Getting started</div>
      <p class="muted" style="margin:6px 0">New here, or showing a friend? Take the 1-minute tour again.</p>
      <div class="row"><button class="btn primary" id="tuReplay" type="button">▶️ Replay the tour</button>
        <button class="btn" id="tuShow" type="button">✅ Show the Start here card</button></div>
    </div>
'''

CSS = r'''
#tuStart .tuHead{display:flex;justify-content:space-between;align-items:center;gap:8px}
#tuStart .btn,#tuCard .btn{min-height:44px}
.tuList{list-style:none;margin:0;padding:0}
.tuList li{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:6px 0;border-bottom:1px solid #2c2f5c}
.tuList li:last-child{border-bottom:0}
.tuList .tuTick{min-width:44px;min-height:44px;border-radius:12px;border:2px solid var(--accent);background:transparent;color:inherit;font-size:1.1rem;cursor:pointer}
.tuList li.done .tuTick{background:var(--accent);color:#1a1300}
.tuList li.done .tuTxt{text-decoration:line-through;opacity:.7}
.tuList .tuTxt{flex:1 1 160px}
.tuList .tuTxt small{display:block;opacity:.75}
#tuOv{position:fixed;inset:0;z-index:9000;pointer-events:none}
#tuOv .tuShade{position:fixed;inset:0;background:rgba(5,6,20,.55);pointer-events:auto}
#tuOv .tuRing{position:fixed;border:3px solid var(--accent);border-radius:14px;box-shadow:0 0 0 9999px rgba(5,6,20,.55);transition:all .25s;pointer-events:none}
#tuOv.ring .tuShade{background:transparent}
#tuOv .tuBox{position:fixed;left:50%;transform:translateX(-50%);width:min(92vw,420px);background:var(--panel,#1c1d3a);color:inherit;border:2px solid var(--accent);border-radius:16px;padding:14px 16px;pointer-events:auto;box-shadow:0 10px 40px rgba(0,0,0,.5)}
#tuOv .tuBox h3{margin:0 0 6px;font-size:1.15rem}
#tuOv .tuBox p{margin:0 0 10px;line-height:1.5}
#tuOv .tuBtns{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
#tuOv .tuBtns .btn{min-height:44px}
#tuOv .tuDots{margin-left:auto;font-size:.85rem;opacity:.75}
@media (prefers-reduced-motion:reduce){#tuOv .tuRing{transition:none}}
body.light .tuList li{border-color:#e0e0ee}
body.light #tuOv .tuBox{background:#fff;color:#1a1a2e}
body.light #tuOv .tuShade{background:rgba(30,30,60,.35)}
body.light #tuOv .tuRing{box-shadow:0 0 0 9999px rgba(30,30,60,.35)}
body.cb #tuOv .tuRing{border-style:dashed}
'''

JS = r'''
(()=>{
 const $t=id=>document.getElementById(id), nav=$t("nav"); if(!nav) return;
 const el=(tag,cls,txt)=>{ const x=document.createElement(tag); if(cls) x.className=cls; if(txt!=null) x.textContent=txt; return x; };
 const get=()=>{ try{ const v=JSON.parse(localStorage.getItem("ppxTour")||"null"); return v&&typeof v==="object"?v:{}; }catch(e){ return {}; } };
 const put=v=>{ try{ localStorage.setItem("ppxTour",JSON.stringify(v)); }catch(e){} };
 const mark=(k,val)=>{ const T=get(); T[k]=val===undefined?Date.now():val; put(T); };
 const go=t=>{ const b=nav.querySelector(`button[data-t="${t}"]`); if(b){ b.click(); return true; } return false; };
 const visible=x=>!!(x&&x.offsetParent!==null&&x.getBoundingClientRect().width>0);

 // ── ✅ Start here ──
 const ITEMS=[
  {k:"date",t:"📅 Set your exam date",s:"Your study plan counts down to it.",go:()=>{ go("plan"); const d=$t("tlDate"); if(d){ d.scrollIntoView({block:"center"}); try{ d.focus(); }catch(e){} } },auto:()=>{ const d=$t("tlDate"); return !!(d&&d.value); }},
  {k:"sprint",t:"⚡ Do one Sprint",s:"A quick quiz. The best way to learn is to test yourself.",go:()=>go("sprint"),need:'button[data-t="sprint"]'},
  {k:"theme",t:"🎨 Pick a theme and text size",s:"In ⚙️ Settings. Dark, light and colorblind-friendly.",go:()=>go("settings")},
  {k:"tools",t:"🧰 Check your Learning Tools",s:"Read-aloud, focus mode, extra time and more. Turn on what helps.",go:()=>{ go("settings"); setTimeout(()=>{ const c=document.querySelector("#settings .card .big"); const lt=[...document.querySelectorAll("#settings .big")].find(b=>/Learning Tools/.test(b.textContent)); (lt||c)&&(lt||c).scrollIntoView({block:"start"}); },30); }},
  {k:"watch",t:"⌚ Try Watch mode",s:"Quick quizzes on an Apple Watch or any tiny screen.",go:()=>{ const c=$t("wmCard"); go("plan"); if(c) c.scrollIntoView({block:"center"}); },need:"#wmCard"},
  {k:"home",t:"📱 Put it on your Home Screen",s:"iPhone: Share › Add to Home Screen. Android: ⋮ › Add to Home screen.",go:null},
 ];
 function drawStart(){ const card=$t("tuStart"); if(!card) return; const T=get();
  card.classList.toggle("hidden",!!T.hideStart);
  const L=$t("tuList"); L.textContent=""; let n=0, done=0;
  ITEMS.forEach(it=>{ if(it.need&&!document.querySelector(it.need)) return; n++;
   const d=!!(T["c_"+it.k]||(it.auto&&it.auto())); if(d) done++;
   const li=el("li",d?"done":null); const tick=el("button","tuTick",d?"✓":""); tick.type="button";
   tick.setAttribute("aria-pressed",d); tick.setAttribute("aria-label",(d?"Done: ":"Mark done: ")+it.t.replace(/^\S+\s/,""));
   tick.onclick=()=>{ mark("c_"+it.k,d?0:Date.now()); drawStart(); };
   const tx=el("span","tuTxt",it.t); tx.append(el("small",null,it.s)); li.append(tick,tx);
   if(it.go){ const g=el("button","btn","Go"); g.type="button"; g.setAttribute("aria-label","Go: "+it.t.replace(/^\S+\s/,"")); g.onclick=it.go; li.append(g); }
   L.append(li); });
  $t("tuCount").textContent=n?`${done} of ${n} done.`:"";
  if(n&&done===n&&!T.allDone){ mark("allDone"); $t("tuCount").textContent="🎉 All done. You're set up!"; } }
 if($t("tuHide")) $t("tuHide").onclick=()=>{ mark("hideStart",1); drawStart(); };
 // Sprint done: any finished quiz counts
 try{ if(typeof finish==="function"){ const f0=finish; finish=function(){ const r=f0.apply(this,arguments); try{ if(!get().c_sprint){ mark("c_sprint"); drawStart(); } }catch(e){} return r; }; } }catch(e){}
 document.addEventListener("change",ev=>{ if(ev.target&&ev.target.id==="tlDate") drawStart(); });
 nav.addEventListener("click",ev=>{ const b=ev.target.closest("button[data-t]"); if(b&&b.dataset.t==="settings"&&!get().c_theme){ mark("c_theme"); } if(b&&b.dataset.t==="plan") setTimeout(drawStart,0); });

 // ── 👋 Tour ──
 const STEPS=[
  {t:"👋 Welcome to your Study Arcade",p:"Everything here is built from your class material. Want a 1-minute tour?",first:true},
  {sel:"#nav",t:"🗂️ The tabs",p:"Tap a tab to switch. On a phone, swipe the row sideways to see them all."},
  {sel:"#tlTop",tab:"plan",t:"🗓️ Your study plan",p:"Set your exam date here. The plan splits the work into small blocks and counts down for you."},
  {sel:'#nav button[data-t="notes"]',t:"📖 Study Notes",p:"Notes from your slides. ⭐ marks what your teacher stressed. Each section ends with a quick quiz button."},
  {sel:'#nav button[data-t="sprint"]',t:"⚡ Quizzes",p:"Sprint for a quick round, Practice Exam for the real thing, and Weak Spots to fix what you miss."},
  {sel:'#nav button[data-t="studio"]',t:"🎬 Study Studio",p:"Turn your notes or book into a narrated video lesson or a two-host audio chat."},
  {sel:'#nav button[data-t="meds"]',t:"💊 Med Cards",p:"Type any drug or class for a filled medication template."},
  {sel:'#nav button[data-t="settings"]',t:"⚙️ Settings",p:"Themes, text size, 🧰 Learning Tools (read-aloud, focus mode, extra time…) and your own tabs. Your settings and scores follow your Claude account."},
  {t:"✅ You're set",p:"Start with the ✅ Start here card on the Game Plan. You can replay this tour any time in ⚙️ Settings › 👋 Getting started.",last:true},
 ];
 let ov=null, i=0, steps=[], lastFocus=null;
 function close(done){ if(!ov) return; ov.remove(); ov=null; document.removeEventListener("keydown",key,true); window.removeEventListener("resize",place);
  if(done) mark("tour"); go("plan"); drawStart(); try{ lastFocus&&lastFocus.focus(); }catch(e){} }
 function key(ev){ if(!ov) return; if(ev.key==="Escape"){ ev.preventDefault(); close(true); }
  else if(ev.key==="ArrowRight"){ ev.preventDefault(); move(1); } else if(ev.key==="ArrowLeft"){ ev.preventDefault(); move(-1); }
  else if(ev.key==="Tab"){ const f=[...ov.querySelectorAll("button")]; if(!f.length) return; const a=f.indexOf(document.activeElement);
   if(ev.shiftKey&&a<=0){ ev.preventDefault(); f[f.length-1].focus(); } else if(!ev.shiftKey&&a===f.length-1){ ev.preventDefault(); f[0].focus(); } } }
 function place(){ if(!ov) return; const s=steps[i], ring=ov.querySelector(".tuRing"), box=ov.querySelector(".tuBox");
  const tg=s.sel?document.querySelector(s.sel):null;
  if(tg&&visible(tg)){ const r=tg.getBoundingClientRect(), pad=6; ov.classList.add("ring"); ring.style.display="";
   Object.assign(ring.style,{left:(r.left-pad)+"px",top:(r.top-pad)+"px",width:(r.width+pad*2)+"px",height:(Math.min(r.height,innerHeight*.5)+pad*2)+"px"});
   const below=r.top+Math.min(r.height,innerHeight*.5)+pad+12, bh=box.offsetHeight||180;
   box.style.top=(below+bh<innerHeight?below:Math.max(10,r.top-bh-18))+"px"; }
  else { ov.classList.remove("ring"); ring.style.display="none"; box.style.top=Math.max(10,(innerHeight-(box.offsetHeight||200))/2)+"px"; } }
 function show(){ const s=steps[i], box=ov.querySelector(".tuBox"); box.textContent="";
  if(s.tab) go(s.tab);
  const tg=s.sel?document.querySelector(s.sel):null; if(tg) try{ tg.scrollIntoView({block:"center",inline:"center"}); }catch(e){}
  const h=el("h3",null,s.t); h.id="tuH"; box.append(h,el("p",null,s.p));
  const B=el("div","tuBtns"); const btn=(txt,cls,f)=>{ const b=el("button","btn"+(cls?" "+cls:""),txt); b.type="button"; b.onclick=f; B.append(b); return b; };
  let first;
  if(s.first){ first=btn("▶️ Start the tour","primary",()=>move(1)); btn("Not now",null,()=>close(true)); }
  else if(s.last){ first=btn("👍 Got it","primary",()=>close(true)); btn("◀ Back",null,()=>move(-1)); }
  else { first=btn("Next ▶","primary",()=>move(1)); btn("◀ Back",null,()=>move(-1)); btn("Skip tour",null,()=>close(true)); }
  if(!s.first&&!s.last) B.append(el("span","tuDots",`${i} of ${steps.length-2}`));
  box.append(B); setTimeout(()=>{ place(); try{ first.focus(); }catch(e){} },60); }
 function move(d){ i=Math.max(0,Math.min(steps.length-1,i+d)); show(); }
 function start(){ if(ov) return; if(document.body.classList.contains("wmOn")) return;
  steps=STEPS.filter(s=>!s.sel||document.querySelector(s.sel)); i=0; lastFocus=document.activeElement;
  ov=el("div"); ov.id="tuOv"; ov.setAttribute("role","dialog"); ov.setAttribute("aria-modal","true"); ov.setAttribute("aria-labelledby","tuH");
  ov.append(el("div","tuShade"),el("div","tuRing"),el("div","tuBox")); document.body.append(ov);
  document.addEventListener("keydown",key,true); window.addEventListener("resize",place); show(); }
 if($t("tuReplay")) $t("tuReplay").onclick=()=>start();
 if($t("tuShow")) $t("tuShow").onclick=()=>{ mark("hideStart",0); go("plan"); drawStart(); const c=$t("tuStart"); if(c) c.scrollIntoView({block:"start"}); };

 drawStart();
 // first visit: wait a moment so sync can bring in an earlier "tour done" from another device
 setTimeout(()=>{ const T=get(); if(T.tour||(navigator.webdriver&&!window.__tourForce)||/[#&]watch\b/.test(location.hash)||/[?&]notour\b/.test(location.search)) return; start(); },1500);
 window.__tour={start,close,get,drawStart};
})();
'''
