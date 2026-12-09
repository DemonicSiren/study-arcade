CSS = r'''
.tbar{position:sticky;top:0;z-index:20;background:#15152a;border:1px solid #333;border-radius:14px;padding:10px 12px;margin:0 0 12px;box-shadow:0 4px 14px rgba(0,0,0,.35)}
.tbar .r{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.tbar input[type=search]{flex:1;min-width:180px;padding:9px 10px;border-radius:10px;border:1px solid #444;background:#0d0d1a;color:inherit;font-size:1rem}
.tbar .tm{font-variant-numeric:tabular-nums;font-weight:800;font-size:1.1rem;min-width:62px;text-align:center}
.tbar .sb{padding:6px 10px;font-size:.85rem}
.tbar .pg{flex:1;min-width:140px;height:10px;background:#2a2a40;border-radius:6px;overflow:hidden}
.tbar .pg>div{height:100%;background:linear-gradient(90deg,#69f0ae,#ffd54f);width:0%}
.tbar .pt{font-size:.85rem;white-space:nowrap}
.tbar .hits{font-size:.8rem;opacity:.75}
.dn{width:20px;height:20px;vertical-align:middle;margin-right:8px;accent-color:#69f0ae;cursor:pointer}
.isdone>summary,.hack.isdone,.card.isdone{opacity:.55}
.isdone>summary::after{content:" ✅"}
.tbar .r+.r{margin-top:8px}
#ftimer{position:fixed;right:14px;bottom:14px;z-index:50;background:#ffd54f;color:#222;font-weight:800;border-radius:999px;padding:8px 14px;box-shadow:0 4px 14px rgba(0,0,0,.4);display:none;cursor:pointer;font-variant-numeric:tabular-nums}
#tdone{position:fixed;left:50%;top:18px;transform:translateX(-50%);z-index:60;background:#69f0ae;color:#111;font-weight:800;border-radius:14px;padding:12px 18px;box-shadow:0 6px 20px rgba(0,0,0,.5);display:none;max-width:92vw;text-align:center}
.tlday{border-left:6px solid #444}
.tlday.today{border-left-color:#ffd54f;box-shadow:0 0 0 2px #ffd54f55}
.tlday.past{opacity:.7}
.tlb{display:flex;gap:10px;align-items:flex-start;padding:9px 0;border-top:1px solid #333}
.tlb:first-of-type{border-top:none}
.tlb{flex-wrap:wrap}.tlb .tx{flex:1 1 220px}@media(max-width:560px){.tlb .bt{width:100%;padding-left:30px}}
.tlb.isdone .tx{text-decoration:line-through;opacity:.6}
.tlb .bt{display:flex;gap:6px;flex-wrap:wrap}
.tlb .bt .btn{padding:5px 9px;font-size:.8rem}
.tag{display:inline-block;font-size:.72rem;padding:2px 7px;border-radius:999px;background:#2a2a40;margin-left:4px}
'''
PLAN = r'''
  <div class="card" id="tlTop"><div class="big">🗓️ Your study timeline</div>
    <p>Small blocks, one chapter at a time, quiz right after you read. Tick each block as you finish it: today's card glows yellow and your ticks are saved.</p>
    <div class="row"><span class="chip chS">Overall: <b id="tlDone">0</b>/<b id="tlAll">0</b> blocks</span><span class="chip chT" id="tlCount"></span></div>
    <div class="bar" style="margin-top:8px"><div id="tlBar" style="width:0%"></div></div>
  </div>
  <div id="tl"></div>
  <div class="card"><div class="big">🧠 Made for an ADHD brain</div>
    <ul>
      <li><b>25 on, 5 off.</b> Hit <b>▶ 25 min</b> on a block; the timer follows you to every tab (yellow bubble, bottom right). On the break, <b>move</b>: walk, stretch, water. No phone scrolling.</li>
      <li><b>Minimum-day rule:</b> low-energy day? Do just the <b>⭐ starred block</b>. That still counts, and starting usually turns into more.</li>
      <li><b>Read → quiz → move on.</b> Every reading block ends with a quiz, so your brain gets a quick win instead of a wall of notes.</li>
      <li><b>Tick the box.</b> Checking blocks off (and watching the bar fill) is the reward. Earn XP in the quizzes too.</li>
      <li><b>Remove friction:</b> phone in another room, water and a snack before you start, headphones or a body-double (study on FaceTime with a friend, or a "study with me" video).</li>
      <li><b>Stuck on a block?</b> Switch to 🃏 Flashcards or a 🎬 video for 10 minutes, then come back. Variety is allowed.</li>
      <li><b>Sleep is studying.</b> Your brain saves what you learned while you sleep, so the plan stops early each night, especially Monday.</li>
    </ul>
    <p class="muted">Keyboard: <span class="kbd">1</span>–<span class="kbd">4</span> answer · <span class="kbd">Enter</span> next · Flashcards: <span class="kbd">Space</span> flip, <span class="kbd">→</span> got it, <span class="kbd">←</span> again.</p>
  </div>
'''
JS = r'''
// ---------- SHARED FOCUS TIMER ----------
const TMK="ppTimer1721"; let TM={end:0,left:0,run:false,len:25*60,label:"Focus"};
try{Object.assign(TM,JSON.parse(localStorage.getItem(TMK)||"{}"));}catch(_){}
const tmSave=()=>{try{localStorage.setItem(TMK,JSON.stringify(TM));}catch(_){}};
const tmLeft=()=>TM.run?Math.max(0,Math.round((TM.end-Date.now())/1000)):(TM.left||TM.len);
const tfmt=s=>String(Math.floor(s/60)).padStart(2,"0")+":"+String(s%60).padStart(2,"0");
function tmStart(min,label){ if(min){TM.len=min*60;TM.left=TM.len;TM.label=label||(min<=5?"Break":"Focus");} const l=TM.left||TM.len; TM.end=Date.now()+l*1000; TM.run=true; tmSave(); tmTick(); }
function tmPause(){ if(!TM.run) return; TM.left=tmLeft(); TM.run=false; tmSave(); tmTick(); }
function tmReset(){ TM.run=false; TM.left=TM.len; tmSave(); tmTick(); }
function beep(){ try{const a=new (window.AudioContext||window.webkitAudioContext)(); [0,0.35,0.7].forEach(t=>{const o=a.createOscillator(),g=a.createGain();o.frequency.value=880;o.connect(g);g.connect(a.destination);g.gain.setValueAtTime(.2,a.currentTime+t);o.start(a.currentTime+t);o.stop(a.currentTime+t+.2);});}catch(_){} try{navigator.vibrate&&navigator.vibrate([300,150,300]);}catch(_){} }
function tmDoneMsg(){ const d=$("tdone"); d.innerHTML=TM.label==="Break"?"⏰ Break's over! Pick your next block. <button class='btn sb' onclick='tmStart(25,\"Focus\");this.parentNode.style.display=\"none\"'>▶ 25 min</button>":"🎉 25 minutes done! Stand up, stretch, drink water. <button class='btn sb' onclick='tmStart(5,\"Break\");this.parentNode.style.display=\"none\"'>☕ 5-min break</button> <button class='btn sb' onclick='this.parentNode.style.display=\"none\"'>✕</button>"; d.style.display="block"; beep(); }
function tmTick(){ const l=tmLeft(); if(TM.run&&l<=0){ TM.run=false; TM.left=TM.len; tmSave(); tmDoneMsg(); }
  const txt=tfmt(tmLeft()); document.querySelectorAll(".tbar .tm").forEach(e=>e.textContent=txt);
  document.querySelectorAll(".tbar .tp").forEach(b=>b.textContent=TM.run?"Pause":"▶ Start");
  const f=$("ftimer"); f.style.display=TM.run?"block":"none"; f.textContent=(TM.label==="Break"?"☕ ":"⏱ ")+txt; }
setInterval(tmTick,1000);

// ---------- DONE / PROGRESS STORE ----------
const DK="ppDone1721"; let DN={}; try{DN=JSON.parse(localStorage.getItem(DK)||"{}");}catch(_){}
const dSave=()=>{try{localStorage.setItem(DK,JSON.stringify(DN));}catch(_){}};
const ukey=el=>(el.dataset.uk||(el.dataset.uk=(el.querySelector("summary,b")||el).textContent.trim().slice(0,90)));

// ---------- TOOLBAR (search + timer + progress) ----------
const TB={
 notes:{units:"#notes details.note",ph:"Search notes (e.g. cirrhosis, BUN, Wilms)"},
 flash:{flash:1,ph:"Search cards (only matching cards go in the pile)"},
 hacks:{units:"#hacks .hack",ph:"Search memory hacks"},
 sn:{units:"#snNotes details.note",ph:"Search SimpleNursing notes"},
 snq:{units:"#snqTopics > .card",ph:"Search quiz topics"},
 ncx:{units:"#ncxTopics > .card",ph:"Search quiz topics"},
 cpq:{units:"#cpqTopics > .card",ph:"Search topics (e.g. cirrhosis, dialysis)"},
 trap:{units:"#trapList .trapcard",ph:"Search traps (e.g. lipase, alkalosis)"},
 cheat:{units:"#cheat .cheatcard",ph:"Search the cheat sheets"},
 videos:{units:"#ytList .ytrow, #snvList .card",ph:"Search videos (e.g. dialysis, Down)",own:1},
 lec:{units:"#lec details.lecsec",ph:"Search what the teacher said (e.g. CVS, carrier)"},
 dummy:{units:"#dummy details.dsec",ph:"Search the plain-English guide (e.g. jaundice, dumping)"}
};
function decorate(id){ const c=TB[id]; if(!c.units) return; DN[id]=DN[id]||{};
  document.querySelectorAll(c.units).forEach(u=>{ if(u.dataset.dec) return; u.dataset.dec=1;
    let cb=u.querySelector("input[data-y]");
    if(!cb){ cb=document.createElement("input"); cb.type="checkbox"; cb.className="dn"; cb.title="Mark done"; cb.checked=!!DN[id][ukey(u)];
      cb.addEventListener("click",e=>e.stopPropagation());
      cb.addEventListener("change",()=>{ if(cb.checked) DN[id][ukey(u)]=1; else delete DN[id][ukey(u)]; dSave(); u.classList.toggle("isdone",cb.checked); prog(id); });
      const host=u.matches("details")?u.querySelector("summary"):(u.querySelector(".chh")||u.querySelector(".row>b")||u.querySelector("b")||u);
      host.prepend(cb); }
    else cb.addEventListener("change",()=>{u.classList.toggle("isdone",cb.checked);prog(id);});
    u.classList.toggle("isdone",cb.checked); });
  prog(id); }
function prog(id){ const bar=document.querySelector(`#${id} .tbar`); if(!bar) return; let d=0,a=0;
  if(TB[id].flash){ a=F.length; d=Object.keys(DN.flash||{}).length; }
  else document.querySelectorAll(TB[id].units).forEach(u=>{a++; const cb=u.querySelector("input.dn,input[data-y]"); if(cb&&cb.checked) d++;});
  bar.querySelector(".pg>div").style.width=(a?Math.round(d/a*100):0)+"%";
  bar.querySelector(".pt").textContent=TB[id].flash?`${d}/${a} cards mastered (all time)`:`${d}/${a} done`; }
function search(id,v){ v=v.trim().toLowerCase(); const c=TB[id], hit=document.querySelector(`#${id} .tbar .hits`);
  if(c.flash){ FQ=v; buildDeck(); hit.textContent=v?`${ftotal} card${ftotal===1?"":"s"} match`:""; return; }
  let n=0; document.querySelectorAll(c.units).forEach(u=>{ const ctx=(u.closest(".card")&&u.closest(".card")!==u?(u.closest(".card").querySelector("b")||{}).textContent||"":"");
    const m=!v||(u.textContent+" "+ctx).toLowerCase().includes(v); u.style.display=m?"":"none"; if(m&&v) n++; if(v&&u.matches("details")) u.open=m; });
  if(id==="videos") document.querySelectorAll("#ytList .card").forEach(cd=>{ cd.style.display=[...cd.querySelectorAll(".ytrow")].some(r=>r.style.display!=="none")?"":"none"; });
  document.querySelectorAll(`#${id} h2.chh`).forEach(h=>{ if(!v){h.style.display="";return;} let e=h.nextElementSibling,any=false; while(e&&!e.matches("h2.chh")){ if(e.style.display!=="none"&&(e.matches(c.units)||e.querySelector&&[...e.querySelectorAll(c.units)].some(x=>x.style.display!=="none"))) {any=true;break;} e=e.nextElementSibling;} h.style.display=any?"":"none"; });
  hit.textContent=v?`${n} match${n===1?"":"es"}`:""; }
Object.keys(TB).forEach(id=>{ const sec=$(id); if(!sec) return; const d=document.createElement("div"); d.className="tbar";
  d.innerHTML=`<div class="r"><input type="search" placeholder="🔎 ${TB[id].ph}"><span class="hits"></span></div>
   <div class="r"><span class="tm">25:00</span><button class="btn sb tp" title="Start/pause">▶</button><button class="btn sb" data-m="25">25</button><button class="btn sb" data-m="15">15</button><button class="btn sb" data-m="5">☕ 5</button><button class="btn sb" data-rs="1" title="Reset">↺</button>
   <div class="pg"><div></div></div><span class="pt"></span></div>`;
  sec.prepend(d);
  d.querySelector("input").addEventListener("input",e=>search(id,e.target.value));
  d.querySelector(".tp").onclick=()=>TM.run?tmPause():tmStart();
  d.querySelectorAll("button[data-m]").forEach(b=>b.onclick=()=>tmStart(+b.dataset.m,+b.dataset.m<=5?"Break":"Focus"));
  d.querySelector("button[data-rs]").onclick=tmReset;
  decorate(id);
  const live=$(id+"Topics"); if(live) new MutationObserver(()=>{ decorate(id); const q=d.querySelector("input").value; if(q) search(id,q); }).observe(live,{childList:true});
});
// flashcards: search filter + all-time mastered
let FQ=""; DN.flash=DN.flash||{};
buildDeck=function(){ fdeck=shuffle(F.filter(f=>(fCh==="all"||f[0]==+fCh)&&(!FQ||(f[1]+" "+f[2]).toLowerCase().includes(FQ)))); ftotal=fdeck.length; fdone=0; drawCard(); };
const _got=got; got=function(){ if(fcur){ DN.flash[fcur[1].slice(0,90)]=1; dSave(); } _got(); prog("flash"); };
$("flashGot").onclick=()=>got(); buildDeck(); prog("flash");
$("ftimer").onclick=()=>TM.run?tmPause():tmStart();
tmTick();

// ---------- STUDY TIMELINE ----------
// (build_final.py inserts timeline.js here)

document.addEventListener("click",e=>{ const a=e.target.closest("a.lecjump"); if(!a) return; e.preventDefault();
  const sec=a.closest("section"); const chip=a.closest("details"); let ch=17; const h=[...document.querySelectorAll("#notes h2.chh, #notes [id^=nch]")];
  if(a.dataset.ch) ch=+a.dataset.ch;
  const sec2=x=>x.split(":").reduce((m,v)=>m*60+(+v),0);
  let p=document.getElementById("lec"+ch+"-"+a.dataset.t);
  if(!p){ const want=sec2(a.dataset.t); let best=null; document.querySelectorAll(`[id^="lec${ch}-"]`).forEach(q=>{ const s=sec2(q.id.split("-").slice(1).join("-")); if(s<=want&&(!best||s>best[0])) best=[s,q]; }); p=best&&best[1]; }
  if(!p) return;
  document.querySelector('#nav button[data-t="lec"]').click(); const d=p.closest("details"); if(d) d.open=true;
  setTimeout(()=>{ p.scrollIntoView({behavior:"smooth",block:"center"}); p.style.transition="background 1.5s"; p.style.background="#ffd54f55"; setTimeout(()=>p.style.background="",2500); },60); });
'''
