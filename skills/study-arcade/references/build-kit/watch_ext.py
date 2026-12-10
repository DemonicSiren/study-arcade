# ⌚ Watch mode add-on (v1.3.0): a tiny-screen study mode for Apple Watch (and any screen under ~260 px).
# One thing on screen at a time, giant tap targets, short rounds:
#   ⚡ Quiz · 🃏 Flashcards · 🚑 Priority flash · 🔤 Acronym of the day · 🧪 Lab drill · 🎰 Fill the blank
#   🎯 Weak spots · ⏱ 10-min sprint · 📅 exam countdown + daily goal · 💤 idle nudge (while the page is open)
#   📤 My misses (arcadeKey list) — and a 📥 import box on the Game Plan, which also takes the native watch app's export.
# Opens by itself on a watch-sized screen, from the #watch link, or from the Game Plan card.
# Reuses Q / F / CPQ / TERMS / SLOTS / CH / CHN / S / save / hud / shuffle / WEAK / wRecord / qkey / TLDATE; never edits the engine.
import json

# watchOS shrinks web pages to a 320 px layout unless this tag is present; with it, the page gets the
# watch's real width (about 162 to 205 CSS px) and Watch mode can turn itself on.
HEAD = '<meta name="disabled-adaptations" content="watch">\n'

# Normal adult ranges used by 🧪 Lab drill when the content has no `labs` of its own (profile watch.labs overrides).
DEFAULT_LABS = [
    {"name": "Serum pH", "low": 7.35, "high": 7.45, "unit": ""},
    {"name": "PaCO2", "low": 35, "high": 45, "unit": "mmHg"},
    {"name": "PaO2", "low": 80, "high": 100, "unit": "mmHg"},
    {"name": "HCO3", "low": 22, "high": 26, "unit": "mEq/L"},
    {"name": "Sodium", "low": 135, "high": 145, "unit": "mEq/L"},
    {"name": "Potassium", "low": 3.5, "high": 5.0, "unit": "mEq/L"},
    {"name": "Fasting glucose", "low": 70, "high": 100, "unit": "mg/dL"},
    {"name": "Heart rate (adult)", "low": 60, "high": 100, "unit": "bpm"},
    {"name": "Respiratory rate (adult)", "low": 12, "high": 20, "unit": "/min"},
]


def data(ctx):
    labs = ((ctx.get('profile') or {}).get('watch') or {}).get('labs')
    if not labs:
        labs = [l for v in (ctx.get('CX') or {}).values() for l in (v.get('labs') or [])]
    return 'const WATCH_LABS=' + json.dumps(labs or DEFAULT_LABS, ensure_ascii=False) + ';\n'


PLAN_CARD = '''  <div class="card" id="wmCard"><div class="big">⌚ Study on your watch</div>
    <p style="margin:6px 0">Short rounds sized for an Apple Watch: quiz, flashcards, priority questions, acronyms, lab drill, a 10-minute sprint and an exam countdown. Your XP and Weak Spots count here too.</p>
    <div class="row"><button class="btn primary" id="wmOpen">⌚ Open Watch mode</button>
      <label class="sw"><input type="checkbox" id="wmAuto" checked><span></span> Open by itself on tiny screens</label></div>
    <details class="wmHow"><summary>How to get it on my Apple Watch</summary>
      <ol>
        <li>On your iPhone, copy your arcade's link and add <b>#watch</b> to the end.</li>
        <li>Text it to yourself in <b>Messages</b> (or email it to yourself).</li>
        <li>On the watch, open that message and tap the link. Watch mode starts on its own.</li>
        <li>Scroll with the Digital Crown. Tap <b>✕</b> to leave Watch mode.</li>
      </ol>
      <p class="muted" style="margin:4px 0">The watch opens links in a small built-in browser. The arcade link must be shared publicly, because the watch can't sign in to Claude. A web page can't send notifications, so for reminders use calendar alerts, Shortcuts or the watch app.</p>
    </details>
    <details class="wmHow" id="wmImpBox"><summary>📥 Bring in misses from the watch</summary>
      <p class="muted" style="margin:4px 0">On the watch (Watch mode or the watch app), open <b>📤 My misses</b> and copy the list. Paste it here: missed questions go to 🎯 Weak Spots and missed cards come back first in 🃏 Flashcards.</p>
      <textarea id="wmImp" rows="4" placeholder="One per line"></textarea>
      <div class="row"><button class="btn" id="wmImpGo">📥 Add to my Weak Spots</button><span id="wmImpMsg" class="muted" role="status"></span></div>
    </details>
  </div>
'''

CSS = r'''
#wm{position:fixed;inset:0;z-index:300;background:var(--bg);color:var(--ink);overflow-y:auto;-webkit-overflow-scrolling:touch;
  padding:max(6px,env(safe-area-inset-top)) max(6px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));
  font-size:15px;line-height:1.3;display:none}
body.wmOn #wm{display:block}
body.wmOn{overflow:hidden}
body.wmOn>*:not(#wm):not(#a11yLive):not(#ltTint){visibility:hidden}
#wm *{box-sizing:border-box}
#wm.wbigtext{font-size:18px}
#wm.whc{--bg:#000;--panel:#000;--panel2:#1a1a1a;--ink:#fff;--muted:#ddd;--accent:#ffeb3b;background:#000}
#wm.whc .wo,#wm.whc .wcard,#wm.whc .wbig:not(.wp){border-color:#fff!important}
#wm .wtop{display:flex;align-items:center;gap:4px;margin-bottom:6px}
#wm .wtop .wx{flex:none;width:44px;height:44px;border-radius:50%;border:0;background:var(--panel2);color:var(--ink);font-size:1.1rem;font-weight:800}
#wm .wtop .wu{flex:1;min-width:0;min-height:44px;border-radius:22px;border:1px solid var(--accent);background:var(--panel);color:var(--ink);font-size:.8rem;font-weight:700;padding:0 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#wm .wxp{flex:none;font-size:.75rem;font-weight:800;color:var(--accent);min-width:34px;text-align:right}
#wm .wbig{display:block;width:100%;min-height:52px;margin:6px 0;border-radius:16px;border:2px solid transparent;background:var(--panel2);color:var(--ink);font-size:1rem;font-weight:800;text-align:left;padding:8px 12px}
#wm .wbig.wp{background:var(--accent);color:#1a1300}
#wm .wbig small{display:block;font-size:.72rem;font-weight:600;opacity:.8}
#wm .wbig[disabled]{opacity:.45}
#wm .wcd{text-align:center;font-weight:800;font-size:.8rem;margin:0 0 4px;padding:6px;border-radius:12px;background:var(--panel)}
#wm .wcd b{color:var(--accent)}
#wm .wcount{font-size:.72rem;color:var(--muted);text-align:center;margin:2px 0 4px;font-weight:700}
#wm .wbar{height:5px;border-radius:3px;background:var(--panel2);overflow:hidden;margin-bottom:6px}#wm .wbar>i{display:block;height:100%;background:var(--accent)}
#wm .wcard{min-height:120px;display:flex;flex-direction:column;justify-content:center;text-align:center;background:var(--panel);border:2px dashed var(--muted);border-radius:18px;padding:10px 8px;font-weight:700;font-size:1rem;cursor:pointer;user-select:none;overflow-wrap:anywhere}
#wm .wcard.back{border-style:solid;border-color:var(--accent);font-weight:550;font-size:.92rem;text-align:left}
#wm .wcard .wh{font-size:.68rem;color:var(--muted);margin-top:8px;font-weight:600;text-align:center}
#wm .wrow{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
#wm .wrow3{grid-template-columns:1fr 1fr 1fr}
#wm .wrow button{min-height:52px;border-radius:16px;border:0;font-size:1rem;font-weight:800;color:#111;background:var(--panel2);color:var(--ink)}
#wm .wrow3 button{font-size:.8rem;padding:0 2px}
#wm .wgot{background:var(--good)!important;color:#111!important}#wm .wagain{border:2px solid var(--muted)!important}
#wm .wq{font-weight:700;font-size:.95rem;margin:2px 2px 6px;overflow-wrap:anywhere}
#wm .wo{display:flex;gap:8px;align-items:flex-start;width:100%;min-height:48px;margin:5px 0;padding:8px 10px;border-radius:14px;border:2px solid var(--panel2);background:var(--panel);color:var(--ink);font-size:.85rem;font-weight:600;text-align:left;overflow-wrap:anywhere}
#wm .wo b{flex:none;width:20px;height:20px;border-radius:6px;background:var(--panel2);font-size:.75rem;line-height:20px;text-align:center}
#wm .wo.ok,#wm .wrow button.ok{border:2px solid var(--good);background:color-mix(in srgb,var(--good) 22%,var(--panel))}
#wm .wo.no,#wm .wrow button.no{border:2px solid var(--bad);background:color-mix(in srgb,var(--bad) 20%,var(--panel))}
#wm .wo.ok::after{content:"✓";margin-left:auto;font-weight:900}#wm .wo.no::after{content:"✗";margin-left:auto;font-weight:900}
#wm .wo:disabled,#wm .wrow button:disabled{opacity:1}
#wm .wfb{margin:6px 0;padding:8px 10px;border-radius:12px;background:var(--panel2);font-size:.8rem;overflow-wrap:anywhere}
#wm .wfb.ok{border-left:4px solid var(--good)}#wm .wfb.no{border-left:4px solid var(--bad)}
#wm .wnext{background:var(--accent);color:#1a1300}
#wm .wscore{font-size:2.4rem;font-weight:900;color:var(--accent);text-align:center;margin:6px 0 0}
#wm .wmsg{text-align:center;font-weight:700;margin:0 0 6px}
#wm .wlab{text-align:center;font-size:2rem;font-weight:900;margin:6px 0 0}#wm .wlabu{text-align:center;font-size:.8rem;color:var(--muted);margin-bottom:4px}
#wm .wtimer{text-align:center;font-size:2.6rem;font-weight:900;font-variant-numeric:tabular-nums;margin:10px 0 4px}
#wm .wset label{display:flex;align-items:center;gap:8px;min-height:44px;font-size:.85rem;font-weight:700;padding:4px 2px;border-bottom:1px solid #ffffff14}
#wm .wset input[type=checkbox]{width:24px;height:24px;flex:none;accent-color:var(--accent)}
#wm .wset h4{margin:10px 0 2px;font-size:.8rem;color:var(--muted)}
#wm .wseg{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}#wm .wseg button{min-height:44px;border-radius:12px;border:2px solid var(--panel2);background:var(--panel);color:var(--ink);font-weight:800}
#wm .wseg button.on{background:var(--accent);color:#1a1300;border-color:var(--accent)}
#wm textarea{width:100%;min-height:90px;font-size:.7rem;border-radius:10px;background:var(--panel);color:var(--ink);border:1px solid var(--muted);padding:6px}
#wm .chip{font-size:.65rem;padding:1px 6px}
body.light #wm .wo,body.light #wm .wcard{border-color:#d6d4e2}
body.light #wm .wo.ok{background:#e1f5ea}body.light #wm .wo.no{background:#fde6ea}
body.light #wm .wtop .wu{background:#fff}
body.light #wm .wset label{border-color:#0000001a}
body.cb #wm .wo.ok,body.cb #wm .wrow button.ok{border-color:#56b4e9}body.cb #wm .wo.no,body.cb #wm .wrow button.no{border-color:#e69f00}body.cb #wm .wgot{background:#56b4e9!important}
body.light.cb #wm .wo.ok{background:#dcefff}body.light.cb #wm .wo.no{background:#fff0d6}
body.t-gentle #wm .wo.no{border-color:var(--muted);background:var(--panel2)}body.t-gentle #wm .wo.no::after{content:""}
body.t-gentle #wm .wfb.no{border-left-color:var(--muted)}
body.t-easyfont #wm,body.t-easyfont #wm button{font-family:"Atkinson Hyperlegible","Lexend","Verdana",sans-serif}
body.t-bigtap #wm .wo,body.t-bigtap #wm .wbig{min-height:60px}
.wmHow summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700}.wmHow ol{margin:4px 0;padding-left:22px}
#wmImp{width:100%;box-sizing:border-box;min-height:90px;border-radius:12px;border:1px solid #3a3e78;background:var(--panel2);color:var(--ink);font:inherit;font-size:.85rem;padding:8px;margin:6px 0}
body.light #wmImp{background:#fff;border-color:#cfcde0}
@media (max-width:170px){#wm{font-size:14px}#wm .wtop .wx{width:40px;height:40px}}
'''

JS = r'''
// ---------- ⌚ WATCH MODE ----------
(()=>{
 const LTX=window.__lt||{}; const on=k=>{ try{ return LTX.on?LTX.on(k):false; }catch(_){ return false; } };
 const AK="arcadeWatchAuto", SK="arcadeWatchSet", MK="arcadeWatchMiss";   // device-only (the watch can't sign in to sync)
 const ld=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)||"null"); return v==null?d:v; }catch(_){ return d; } };
 const st=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(_){} };
 const auto=()=>{ try{ return localStorage.getItem(AK)!=="0"; }catch(_){ return true; } };
 const tiny=()=>Math.min(innerWidth,screen.width||innerWidth)<=260;
 const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
 const plain=h=>{ const d=document.createElement("div"); d.innerHTML=String(h==null?"":h); return (d.textContent||"").replace(/\s+/g," ").trim(); };
 const strip=h=>String(h==null?"":h).replace(/<span class="rxn">.*?<\/span>/g,m=>document.body.classList.contains("rx-cls")?"":m);
 const buzz=p=>{ try{ if(!on("calm")&&navigator.vibrate) navigator.vibrate(p); }catch(_){} };
 const today=()=>{ const d=new Date(); return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0"); };
 const hash=s=>{ let h=0; for(const c of String(s)) h=(h*31+c.charCodeAt(0))|0; return Math.abs(h); };
 const units=(typeof CH!=="undefined"&&Array.isArray(CH)?CH:[...new Set(Q.map(q=>q.c))]).filter(c=>Q.some(q=>q.c==c)||F.some(f=>f[0]==c));
 const uname=c=>(typeof CHN!=="undefined"&&CHN[c])||("Unit "+c);
 // ----- settings (spec: systems, cards per session, large text, high contrast, exam date, idle nudge) -----
 const SET=Object.assign({units:[],n:10,big:false,hc:false,nudge:true,exam:""},ld(SK,{}));
 const saveSet=()=>st(SK,SET);
 const inU=c=>!SET.units.length||SET.units.some(u=>u==c);
 const QS=()=>Q.filter(q=>Array.isArray(q.o)&&q.o.length>=2&&!q.type&&inU(q.c));
 const FS=()=>F.filter(f=>inU(f[0]));
 const PS=()=>(typeof CPQ!=="undefined"&&Array.isArray(CPQ)?CPQ:[]).filter(q=>q.cp==="clinical"&&Array.isArray(q.o)&&inU(q.c));
 const SL=()=>typeof SLOTS!=="undefined"&&Array.isArray(SLOTS)?SLOTS.filter(s=>inU(s[0])):[];
 const AC=()=>(typeof TERMS!=="undefined"&&Array.isArray(TERMS)?TERMS:[]).filter(t=>t&&t.d&&(t.a||/^[A-Z0-9&\/\- ]{2,10}$/.test(t.t||"")));
 const LB=()=>(typeof WATCH_LABS!=="undefined"?WATCH_LABS:[]).filter(l=>l&&l.name&&+l.high>+l.low);
 const wk=()=>typeof WEAK!=="undefined"?Object.keys(WEAK).length:0;
 const keyQ=q=>typeof qkey==="function"?qkey(q):plain(q.q).slice(0,140);
 const keyF=f=>f[0]+"|"+plain(f[1]).slice(0,90);
 // ----- misses on this device, exported as arcadeKey lines (same format as the native watch app) -----
 const miss=k=>{ const M=ld(MK,[]); if(!M.includes(k)){ M.push(k); st(MK,M.slice(-500)); } };
 const unmiss=k=>{ const M=ld(MK,[]); const i=M.indexOf(k); if(i>=0){ M.splice(i,1); st(MK,M); } };
 // ----- exam countdown -----
 const examDate=()=>SET.exam||(typeof TLDATE!=="undefined"?TLDATE:"")||"";
 function countdown(){ const e=examDate(); if(!/^\d{4}-\d\d-\d\d$/.test(e)) return "";
   const d=Math.round((new Date(e+"T00:00")-new Date(today()+"T00:00"))/864e5); if(d<0) return "";
   const done=ld("arcadeWatchDay",{}); const r=done.d===today()?done.r|0:0, goal=d===0?1:2;
   return `<div class="wcd" role="status">${d===0?"📅 <b>Exam today!</b> Warm up only":"📅 <b>"+d+"</b> day"+(d===1?"":"s")+" left"} · goal ${Math.min(r,goal)}/${goal} round${goal>1?"s":""}${r>=goal?" ✅":""}</div>`; }
 const roundDone=()=>{ const v=ld("arcadeWatchDay",{}); st("arcadeWatchDay",{d:today(),r:(v.d===today()?v.r|0:0)+1}); };
 // ----- state -----
 const W={view:"home",mode:"",deck:[],i:0,right:0,done:false,flip:false,ans:null,lab:null,sprintEnd:0};
 let box=null, lastFocus=null, idleT=0, tick=0;
 function mount(){ if(box) return box; box=document.createElement("div"); box.id="wm"; box.setAttribute("role","dialog"); box.setAttribute("aria-label","Watch mode"); box.setAttribute("aria-modal","true");
   document.body.appendChild(box); box.addEventListener("click",onClick); return box; }
 const label=()=>!SET.units.length?"All units":SET.units.length===1?uname(SET.units[0]):SET.units.length+" units";
 function top(){ const home=W.view==="home"; return `<div class="wtop"><button class="wx" data-w="${home?"exit":"home"}" aria-label="${home?"Close Watch mode":"Back to menu"}">${home?"✕":"‹"}</button>
   <button class="wu" data-w="set" aria-label="Settings. Units: ${esc(label())}">⚙️ ${esc(label())}</button>
   <span class="wxp" aria-label="XP ${S.xp||0}">⭐${S.xp||0}</span></div>`; }
 const bar=()=>{ const n=W.deck.length; return `<div class="wcount">${Math.min(W.i+1,n)} / ${n}</div><div class="wbar"><i style="width:${n?Math.round(W.i/n*100):0}%"></i></div>`; };
 const item=(name,mode,sub,ok,primary)=>ok?`<button class="wbig${primary?" wp":""}" data-w="go" data-m="${mode}">${name}<small>${sub}</small></button>`:"";
 function home(){ const acr=AC();
   return countdown()
    +item("⚡ Quiz","quiz",SET.n+" quick questions",QS().length,true)
    +item("🃏 Flashcards","cards","Flip · got it · again",FS().length)
    +item("🚑 Priority flash","prio","One priority question",PS().length)
    +item("🔤 Acronym of the day","acro","Today's: "+esc(acr.length?acr[hash(today())%acr.length].t:""),acr.length)
    +item("🧪 Lab drill","lab","High, low or normal?",LB().length)
    +item("🎰 Fill the blank","fill","Memory-hack blanks",SL().length)
    +item("🎯 Weak spots","weak",wk()+" to fix",wk())
    +`<button class="wbig" data-w="sprint">⏱ 10-min sprint<small>${W.sprintEnd>Date.now()?"Running: tap to see it":"Timer with a buzz for your break"}</small></button>`
    +`<button class="wbig" data-w="misses">📤 My misses<small>${ld(MK,[]).length} saved on this device</small></button>`; }
 function settings(){ const seg=(k,vals)=>`<div class="wseg">`+vals.map(v=>`<button class="${SET[k]==v?"on":""}" data-w="seg" data-k="${k}" data-v="${v}">${v}</button>`).join("")+`</div>`;
   return `<div class="wset"><h4>Units</h4><label><input type="checkbox" data-w="uall" ${SET.units.length?"":"checked"}> All units</label>`
    +units.map(c=>`<label><input type="checkbox" data-w="unit" data-u="${c}" ${SET.units.some(u=>u==c)?"checked":""}> ${esc(uname(c))}</label>`).join("")
    +`<h4>Per round</h4>${seg("n",[5,10,15,20])}<h4>Display</h4>`
    +`<label><input type="checkbox" data-w="tog" data-k="big" ${SET.big?"checked":""}> Large text</label>`
    +`<label><input type="checkbox" data-w="tog" data-k="hc" ${SET.hc?"checked":""}> High contrast</label>`
    +`<label><input type="checkbox" data-w="tog" data-k="nudge" ${SET.nudge?"checked":""}> 💤 Nudge me after 10 min idle</label>`
    +`<h4>Exam date</h4><label style="border:0"><input type="date" data-w="exam" value="${esc(examDate())}" style="width:100%;min-height:44px;font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--muted);border-radius:10px"></label></div>`
    +`<button class="wbig wp" data-w="home">✓ Done</button>`; }
 function quizScreen(){ const it=W.deck[W.i];
   let h=(W.mode==="prio"?"":bar())+`<div class="wq">${it.q}</div><div class="wopts">`+it.opts.map((o,k)=>`<button class="wo${W.ans!=null?(k===it.ok?" ok":k===W.ans?" no":""):""}" data-w="ans" data-k="${k}" ${W.ans!=null?"disabled":""}><b>${"ABCD"[k]||k+1}</b><span>${o}</span></button>`).join("")+`</div>`;
   if(W.ans!=null){ const good=W.ans===it.ok;
     h+=`<div class="wfb ${good?"ok":"no"}" role="status">${good?"✓ Correct":on("gentle")?"Not yet, and that's okay.":"✗ Not quite"}${it.e?"<br>"+it.e:""}</div><button class="wbig wnext" data-w="next">${W.i+1<W.deck.length?"Next ›":W.mode==="prio"?"Done":"See score"}</button>`; }
   return h; }
 function labScreen(){ const L=W.lab; if(!L) return "";
   const dp=x=>(String(x).split(".")[1]||"").length, fmt=v=>(+v).toFixed(Math.max(dp(L.l.low),dp(L.l.high)));
   let h=bar()+`<div class="wq" style="text-align:center">${esc(L.l.name)}</div><div class="wlab">${fmt(L.v)}</div><div class="wlabu">${esc(L.l.unit||"")}</div>`
    +`<div class="wrow wrow3">`+["Low","Normal","High"].map(x=>`<button data-w="labans" data-v="${x}" class="${W.ans?(x===L.r?"ok":x===W.ans?"no":""):""}" ${W.ans?"disabled":""}>${x==="Low"?"⬇ ":x==="High"?"⬆ ":""}${x}</button>`).join("")+`</div>`;
   if(W.ans) h+=`<div class="wfb ${W.ans===L.r?"ok":"no"}" role="status">${W.ans===L.r?"✓ Correct":"✗ It's "+L.r}<br>Normal: ${fmt(L.l.low)}–${fmt(L.l.high)} ${esc(L.l.unit||"")}${L.l.note?"<br>"+esc(L.l.note):""}</div><button class="wbig wnext" data-w="labnext">${W.i+1<W.deck.length?"Next ›":"See score"}</button>`;
   return h; }
 const mmss=ms=>{ const s=Math.max(0,Math.ceil(ms/1000)); return Math.floor(s/60)+":"+String(s%60).padStart(2,"0"); };
 function draw(){ mount(); box.classList.toggle("wbigtext",!!SET.big); box.classList.toggle("whc",!!SET.hc);
   let h=top();
   if(W.view==="home") h+=home();
   else if(W.view==="set") h+=settings();
   else if(W.view==="nudge") h+=`<div class="wscore">💤</div><p class="wmsg">Still there? A quick round keeps it fresh.</p><button class="wbig wp" data-w="go" data-m="quiz">⚡ 5-question round</button><button class="wbig" data-w="end">End session</button>`;
   else if(W.view==="sprint"){ const left=W.sprintEnd-Date.now();
     h+=left>0?`<div class="wtimer" role="timer">${mmss(left)}</div><p class="wmsg">Sprint! Pick a mode, the timer keeps going.</p><button class="wbig wp" data-w="go" data-m="quiz">⚡ Quiz</button><button class="wbig" data-w="go" data-m="cards">🃏 Flashcards</button><button class="wbig" data-w="sprintstop">⏹ Stop timer</button>`
      :`<div class="wtimer">10:00</div><p class="wmsg">10 minutes of study, then a buzz for your break.</p><button class="wbig wp" data-w="sprintgo">▶ Start sprint</button>`; }
   else if(W.view==="break") h+=`<div class="wscore">☕</div><p class="wmsg">Sprint done! Take 5: stand up, water, stretch.</p><button class="wbig wp" data-w="sprintgo">▶ Another sprint</button><button class="wbig" data-w="home">Menu</button>`;
   else if(W.view==="misses"){ const M=ld(MK,[]);
     h+=M.length?`<p class="wmsg">${M.length} miss${M.length>1?"es":""} on this device. Copy them and paste into 📥 on the Game Plan of another device.</p><textarea readonly aria-label="Missed items">${esc(M.join("\n"))}</textarea><button class="wbig wp" data-w="copy">📋 Copy list</button><button class="wbig" data-w="clearmiss">🗑 Clear list</button>`
      :`<p class="wmsg">No misses saved here yet. 🎉</p>`; }
   else if(W.done){ const n=W.deck.length, pct=n?Math.round(W.right/n*100):0;
     h+=`<div class="wscore">${W.mode==="cards"?W.right+"/"+n:pct+"%"}</div><p class="wmsg">${W.mode==="cards"?"cards mastered":pct>=80?"You're cooking 🔥":pct>=60?"Nice work 💪":"Every miss is now a Weak Spot to fix 🎯"}</p>
       <button class="wbig wp" data-w="go" data-m="${W.mode}">↻ Another round</button><button class="wbig" data-w="home">Menu</button>`; }
   else if(W.mode==="cards"||W.mode==="acro"){ const f=W.deck[0];
     h+=W.mode==="acro"?`<div class="wcount">🔤 Acronym of the day</div>`:`<div class="wcount">${W.right} mastered · ${W.deck.length} left</div>`;
     h+=`<div class="wcard${W.flip?" back":""}" data-w="flip" role="button" tabindex="0" aria-label="${W.flip?"Answer side. Tap to flip back":"Tap to flip"}">${W.flip?`<div>${strip(f[2])}</div>`:`<div>${strip(f[1])}</div><div class="wh">tap to flip</div>`}</div>`;
     h+=W.mode==="acro"?`<div class="wrow"><button data-w="acronext">🔀 Another</button><button class="wgot" data-w="home">✓ Done</button></div>`
      :`<div class="wrow"><button class="wagain" data-w="again">↻ Missed</button><button class="wgot" data-w="got">✓ Got it</button></div>`; }
   else if(W.mode==="lab") h+=labScreen();
   else h+=quizScreen();
   box.innerHTML=h; box.scrollTop=0;
   const f=box.querySelector(".wnext,.wcard,.wbig.wp:not([disabled]),.wx"); if(f) try{ f.focus({preventScroll:true}); }catch(_){}
   if(on("readaloud")&&LTX.say&&W.view==="play"&&!W.done&&W.ans==null){ const t=box.querySelector(W.mode==="cards"||W.mode==="acro"?".wcard":".wq"); if(t) try{ LTX.say(t.textContent); }catch(_){} } }
 // ----- rounds -----
 const mkQ=q=>{ const ord=shuffle(q.o.map((_,i)=>i)).slice(0,4); if(!ord.includes(0)) ord[Math.floor(Math.random()*ord.length)]=0;   // correct answer is always o[0]: shuffle before showing
   return {q:strip(q.q),opts:ord.map(i=>strip(q.o[i])),ok:ord.indexOf(0),e:q.e?strip(q.e):"",src:q}; };
 function newLab(){ const L=shuffle(LB())[0], r=["Low","Normal","High"][Math.floor(Math.random()*3)], span=+L.high-+L.low;
   const v=r==="Normal"?+L.low+span*(.15+Math.random()*.7):r==="Low"?+L.low-span*(.1+Math.random()*.5):+L.high+span*(.1+Math.random()*.5);
   W.lab={l:L,r,v}; }
 function start(m){ const n=m==="prio"?1:W.view==="nudge"?5:SET.n; W.mode=m; W.view="play"; W.i=0; W.right=0; W.done=false; W.flip=false; W.ans=null;
   if(m==="cards") W.deck=shuffle(FS()).slice(0,n);
   else if(m==="acro"){ const a=AC(); const t=a[hash(today())%a.length]; W.deck=[[t.c,esc(t.t)+(t.a&&t.a!==t.t?" ("+esc(t.a)+")":""),esc(t.d)]]; }
   else if(m==="lab"){ W.deck=new Array(Math.min(n,10)).fill(0); newLab(); }
   else if(m==="fill") W.deck=shuffle(SL()).slice(0,n).map(s=>{ const o=shuffle([s[2]].concat(s[3]).slice(0,4)); return {q:esc(s[1]),opts:o.map(esc),ok:o.indexOf(s[2]),src:null}; });
   else if(m==="prio") W.deck=shuffle(PS()).slice(0,1).map(mkQ);
   else { let pool=QS();
     if(m==="weak"&&typeof WEAK!=="undefined"&&typeof qmap==="function"){ const mp=qmap(); pool=Object.keys(WEAK).map(k=>mp[k]).filter(q=>q&&Array.isArray(q.o)&&!q.type); }
     W.deck=shuffle(pool).slice(0,n).map(mkQ); }
   if(!W.deck.length) W.view="home"; arm(); draw(); }
 function finish(){ W.done=true; if(W.mode!=="prio"&&W.mode!=="acro") roundDone(); if(W.mode==="prio"){ W.view="home"; W.done=false; } }
 function answer(k){ if(W.ans!=null) return; const it=W.deck[W.i]; W.ans=k; const good=k===it.ok;
   if(good){ W.right++; S.xp=(S.xp||0)+10; buzz(30); } else buzz([60,60,60]);
   if(it.src){ try{ if(typeof wRecord==="function") wRecord(it.src,good); }catch(_){} const key=keyQ(it.src); good?(typeof WEAK==="undefined"||!WEAK[key])&&unmiss(key):miss(key); }
   try{ save(); hud(); }catch(_){} draw(); }
 // ----- 💤 idle nudge: only during a session, only while the page is open, never in quiet hours (22:00–08:00) -----
 const quiet=()=>{ const h=new Date().getHours(); return h>=22||h<8; };
 function arm(){ clearTimeout(idleT); if(!SET.nudge||!document.body.classList.contains("wmOn")) return;
   idleT=setTimeout(()=>{ if(quiet()||!document.body.classList.contains("wmOn")) return; W.view="nudge"; buzz([200,100,200]); draw(); },10*60*1000); }
 // ----- ⏱ sprint -----
 function sprintTick(){ clearInterval(tick); tick=setInterval(()=>{ const left=W.sprintEnd-Date.now();
   if(left<=0){ clearInterval(tick); W.sprintEnd=0; buzz([300,150,300,150,300]); try{ LTX.toast&&LTX.toast("☕ Sprint done! Take a 5-minute break.",6000); }catch(_){} if(document.body.classList.contains("wmOn")){ W.view="break"; draw(); } return; }
   const t=box&&box.querySelector(".wtimer"); if(t&&W.view==="sprint") t.textContent=mmss(left); },500); }
 function onClick(e){ const b=e.target.closest("[data-w]"); if(!b||b.disabled) return; const a=b.dataset.w; arm();
   if(a==="exit") return close(); if(a==="home"){ W.view="home"; W.done=false; return draw(); }
   if(a==="set"){ W.view="set"; return draw(); }
   if(a==="uall"){ SET.units=[]; saveSet(); return draw(); }
   if(a==="unit"){ const u=b.dataset.u, v=isNaN(+u)?u:+u; SET.units=b.checked?SET.units.concat([v]):SET.units.filter(x=>x!=v); saveSet(); return draw(); }
   if(a==="seg"){ SET[b.dataset.k]=+b.dataset.v; saveSet(); return draw(); }
   if(a==="tog"){ SET[b.dataset.k]=!!b.checked; saveSet(); if(b.dataset.k==="nudge") arm(); return draw(); }
   if(a==="exam") return;
   if(a==="end"){ clearTimeout(idleT); W.view="home"; return close(); }
   if(a==="go") return start(b.dataset.m);
   if(a==="sprint"){ W.view="sprint"; return draw(); }
   if(a==="sprintgo"){ W.sprintEnd=Date.now()+10*60*1000; sprintTick(); W.view="sprint"; return draw(); }
   if(a==="sprintstop"){ W.sprintEnd=0; clearInterval(tick); W.view="home"; return draw(); }
   if(a==="misses"){ W.view="misses"; return draw(); }
   if(a==="copy"){ const t=box.querySelector("textarea"); try{ navigator.clipboard.writeText(t.value).then(()=>{ b.textContent="✓ Copied"; },()=>{ t.select(); b.textContent="Select + copy"; }); }catch(_){ t.select(); } return; }
   if(a==="clearmiss"){ if(b.dataset.ok){ st(MK,[]); return draw(); } b.dataset.ok=1; b.textContent="Tap again to clear"; return; }
   if(a==="flip"){ W.flip=!W.flip; return draw(); }
   if(a==="acronext"){ const t=shuffle(AC())[0]; W.deck=[[t.c,esc(t.t)+(t.a&&t.a!==t.t?" ("+esc(t.a)+")":""),esc(t.d)]]; W.flip=false; return draw(); }
   if(a==="got"){ const c=W.deck.shift(); unmiss(keyF(c)); W.right++; S.xp=(S.xp||0)+2; try{ save(); hud(); }catch(_){} buzz(20); W.flip=false; if(!W.deck.length){ W.deck=new Array(W.right); finish(); } return draw(); }
   if(a==="again"){ const c=W.deck.shift(); miss(keyF(c)); W.deck.splice(Math.min(2,W.deck.length),0,c); W.flip=false; return draw(); }
   if(a==="ans") return answer(+b.dataset.k);
   if(a==="labans"){ W.ans=b.dataset.v; const ok=W.ans===W.lab.r; if(ok){ W.right++; S.xp=(S.xp||0)+5; buzz(30); } else buzz([60,60,60]); try{ save(); hud(); }catch(_){} return draw(); }
   if(a==="labnext"){ W.ans=null; W.i++; if(W.i>=W.deck.length) finish(); else newLab(); return draw(); }
   if(a==="next"){ W.ans=null; W.i++; if(W.i>=W.deck.length) finish(); return draw(); } }
 function onChange(e){ const t=e.target; if(t&&t.dataset&&t.dataset.w==="exam"){ SET.exam=t.value||""; saveSet(); } }
 function open(){ if(document.body.classList.contains("wmOn")) return; lastFocus=document.activeElement; W.view=W.sprintEnd>Date.now()?"sprint":"home"; W.done=false; document.body.classList.add("wmOn"); mount(); box.onchange=onChange; draw(); arm(); }
 function close(){ clearTimeout(idleT); document.body.classList.remove("wmOn"); try{ if(location.hash==="#watch") history.replaceState(null,"",location.pathname+location.search); }catch(_){}
   if(lastFocus&&lastFocus.focus) try{ lastFocus.focus(); }catch(_){} }
 document.addEventListener("keydown",e=>{ if(!document.body.classList.contains("wmOn")) return; arm();
   if(e.target&&/^(INPUT|TEXTAREA)$/.test(e.target.tagName)&&e.key!=="Escape") return;
   if(e.key==="Escape"){ e.preventDefault(); e.stopImmediatePropagation(); if(W.view==="home") close(); else { W.view="home"; W.done=false; draw(); } return; }
   if(W.view!=="play"||W.done){ e.stopImmediatePropagation(); return; }
   const click=s=>{ const x=box.querySelector(s); if(x&&!x.disabled) x.click(); };
   if(W.mode==="cards"||W.mode==="acro"){ if(e.code==="Space"){ e.preventDefault(); W.flip=!W.flip; draw(); } else if(e.key==="ArrowRight") click('[data-w="got"]'); else if(e.key==="ArrowLeft") click('[data-w="again"]'); }
   else if(W.mode==="lab"){ if(/^[1-3]$/.test(e.key)) click(`[data-w="labans"]:nth-child(${e.key})`); else if(e.key==="Enter"){ e.preventDefault(); click('[data-w="labnext"]'); } }
   else if(/^[1-4]$/.test(e.key)&&W.ans==null&&+e.key<=W.deck[W.i].opts.length) answer(+e.key-1);
   else if(e.key==="Enter"&&W.ans!=null){ e.preventDefault(); click('[data-w="next"]'); }
   e.stopImmediatePropagation(); },true);
 // ----- Game Plan card: open, auto switch, 📥 import (also takes the native watch app's export) -----
 const ob=document.getElementById("wmOpen"); if(ob) ob.onclick=open;
 const ab=document.getElementById("wmAuto"); if(ab){ ab.checked=auto(); ab.onchange=()=>{ try{ localStorage.setItem(AK,ab.checked?"1":"0"); }catch(_){} }; }
 function importKeys(text){ const lines=String(text||"").split(/\r?\n/).map(s=>s.trim()).filter(Boolean); let nq=0,nf=0,skip=0;
   const QM=typeof qmap==="function"?qmap():{}; const FK={}; F.forEach(f=>FK[keyF(f)]=f);
   let R={}; try{ R=JSON.parse(localStorage.getItem("ppxSrs")||"{}")||{}; }catch(_){}
   lines.forEach(k=>{ if(QM[k]&&typeof WEAK!=="undefined"){ const q=QM[k]; WEAK[k]={c:q.c,topic:q.topic||"",n:0,miss:(WEAK[k]?WEAK[k].miss:0)+1}; nq++; }
     else if(FK[k]){ R[k]={box:0,due:today()}; nf++; } else skip++; });
   try{ if(nq&&typeof wSave==="function") wSave(); if(typeof wBadge==="function") wBadge(); }catch(_){}
   if(nf) try{ localStorage.setItem("ppxSrs",JSON.stringify(R)); }catch(_){}
   return {nq,nf,skip}; }
 const ig=document.getElementById("wmImpGo"); if(ig) ig.onclick=()=>{ const r=importKeys(document.getElementById("wmImp").value), m=document.getElementById("wmImpMsg");
   m.textContent=`Added ${r.nq} to 🎯 Weak Spots and ${r.nf} cards to review${r.skip?`, skipped ${r.skip} not in this arcade`:""}.`; if(r.nq+r.nf) document.getElementById("wmImp").value=""; };
 addEventListener("hashchange",()=>{ if(location.hash==="#watch") open(); });
 window.__watch={open,close,state:W,settings:SET,importKeys};
 setTimeout(()=>{ if(location.hash==="#watch"||(auto()&&tiny())) open(); },0);
})();
'''
