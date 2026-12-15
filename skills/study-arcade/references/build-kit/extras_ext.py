# ✨ Extras (v1.2.0): visual timer, focus sounds, slow games, study buddy, tool bundles + Try it,
# weekly tool check-in, teacher pattern report, after-exam debrief, quiz battle, exam countdown,
# shortcut help, search all tabs, session summary, match-my-device theme, sound volume / soft chime,
# streak forgiveness, My tabs. The adaptive study plan lives in timeline.js.
import json, re
from collections import Counter

TOOLS = {
    "time": [("vistimer", "Visual timer", "A pie that shrinks as time runs out, instead of numbers", None)],
    "sensory": [("noise", "Focus sounds", "Soft background noise to cover distractions. Starts when you tap; Mute sounds silences it",
                 [("", "Off"), ("brown", "Brown"), ("white", "White"), ("rain", "Rain")])],
    "motor": [("slowgames", "Slow games", "No speed-up in Organ Blaster and no shrinking timer bar in Who's at Risk", None)],
    "focus": [("buddy", "Study buddy", "Shows how many others are studying this arcade right now (a count, never names)", None)],
}

# ---------- teacher pattern report (build time) ----------
STOP = set('''a an the of to in on for with and or but is are was were be been being this that these those which what who whom
whose when where why how client patient nurse nursing most best first following would should will could can does do did has have
had its it as at by from into than then there their they them he she his her you your not except all any each other some such
only also more less likely one two three four five about after before during over under very mg ml'''.split())
PRIO = re.compile(r"\b(first|priority|prioriti\w*|most important|immediate\w*|initial|best action|greatest risk|highest risk|most concerning|urgent\w*|report to)\b", re.I)
MECH = re.compile(r"\b(why|causes?|caused|mechanism|explains?|results? (of|from)|due to|because|patho\w*|leads? to)\b", re.I)
TRICKS = [
    ("not", re.compile(r"\b(NOT|EXCEPT|LEAST)\b"), "NOT / EXCEPT / LEAST", "Circle the negative word. You're hunting for the one that is wrong."),
    ("teach", re.compile(r"further (teaching|education|instruction)|needs more teaching|understanding of", re.I), "\"Needs further teaching\"", "Pick the statement that is wrong. That's the client who needs teaching."),
    ("sata", re.compile(r"select all|all that apply", re.I), "Select all that apply", "Judge each option on its own, true or false."),
    ("likely", re.compile(r"\b(most likely|best explains|best describes|most appropriate)\b", re.I), "\"Most likely / best\"", "More than one may be true. Pick the most complete or most direct answer."),
    ("abs", re.compile(r"\b(always|never|all|none|only)\b", re.I), "Absolute words in options", "Options with always / never / only are rarely right."),
]

def _words(s):
    return {w for w in re.findall(r"[a-z]{4,}", re.sub(r"<[^>]+>", " ", s or "").lower()) if w not in STOP}

def teacher_patterns(ctx):
    Q = ctx.get('Q') or []; CHN = ctx.get('CHN') or {}
    T = [q for q in Q if q.get('t') == 1]
    if len(T) < 5: return None
    bags = {}
    for q in Q:
        if q.get('t') or not q.get('topic'): continue
        bags.setdefault((q['c'], q['topic']), Counter()).update(_words(q['q'] + ' ' + q['o'][0]))
    topics, styles, tricks, units = Counter(), Counter(), Counter(), Counter()
    for q in T:
        units[str(CHN.get(q['c'], q['c']))] += 1
        w = _words(q['q'] + ' ' + q['o'][0]); best, bs = None, 1
        for (c, t), bag in bags.items():
            if c != q['c']: continue
            s = sum(1 for x in w if x in bag)
            if s > bs: best, bs = t, s
        topics[best or str(CHN.get(q['c'], q['c']))] += 1
        st = 'priority' if PRIO.search(q['q']) else 'mechanism' if MECH.search(q['q']) else 'recall'
        styles[st] += 1
        for tid, rx, _, _ in TRICKS:
            src = ' '.join(q['o']) if tid == 'abs' else q['q']
            if rx.search(src): tricks[tid] += 1
    return {"n": len(T), "units": units.most_common(), "topics": topics.most_common(8), "styles": dict(styles),
            "tricks": [[t, l, tip, tricks[t]] for t, _, l, tip in TRICKS if tricks[t]]}

def data(ctx):
    return 'const XTPAT=' + json.dumps(teacher_patterns(ctx), ensure_ascii=False).replace('</', '<\\/') + ';\n'

PLAN_CARD = '''  <div class="card hidden" id="xTeach"></div>
  <div class="card hidden" id="xDebrief"></div>
  <div class="card hidden" id="xStreak"></div>
  <div class="card hidden" id="xBattle"></div>
'''

SETTINGS_CARD = '''  <div class="card" id="xMore"><div class="big">✨ More settings</div>
    <p style="margin:6px 0 4px"><b>🌗 Theme</b></p>
    <label class="sw"><input type="checkbox" id="xAuto"><span></span> Match my device (switch between a light and a dark theme with your phone or computer)</label>
    <p class="muted" id="xAutoNote" style="margin:4px 0 0"></p>
    <p style="margin:14px 0 4px"><b>🔔 Sounds</b></p>
    <label class="xrange">Beep and timer volume <input type="range" id="xVol" min="0" max="100" step="5"> <span id="xVolN"></span></label>
    <label class="sw"><input type="checkbox" id="xChime"><span></span> Soft chime instead of the beep</label>
    <div class="row"><button class="btn" id="xBeepTest">🔔 Test sound</button></div>
    <p style="margin:14px 0 4px"><b>🔥 Study streak</b></p>
    <label class="sw"><input type="checkbox" id="xForgive"><span></span> Forgive one missed day a week</label>
    <label class="sw"><input type="checkbox" id="xNoShame"><span></span> Kind wording ("Welcome back!" instead of "Streak lost")</label>
    <p style="margin:14px 0 4px"><b>🗓️ Exam countdown</b></p>
    <label class="sw"><input type="checkbox" id="xCountOn"><span></span> Show "🗓️ N days" in the header (tap it to open Game Plan)</label>
    <p style="margin:14px 0 4px"><b>⌨️ Keyboard</b></p>
    <div class="row"><button class="btn" id="xKeysBtn">⌨️ Show keyboard shortcuts</button><span class="muted">or press <span class="kbd">?</span> on any tab</span></div>
    <p style="margin:14px 0 4px"><b>🗂️ My tabs</b></p>
    <p class="muted" style="margin:0 0 6px">Move tabs with ↑ / ↓, hide ones you don't use, and pick the tab the arcade opens on.</p>
    <div id="xTabs"></div>
    <div class="row" style="margin-top:6px"><button class="btn" id="xTabsReset">↺ Show all tabs</button></div>
  </div>
'''

CSS = r'''
/* ✨ extras */
.vtpie{display:inline-flex;vertical-align:middle;margin:0 2px}.vtpie svg{display:block}
.vtpie .vtbg{fill:var(--panel2);stroke:var(--muted);stroke-width:1}.vtpie .vtfg{fill:none;stroke:var(--accent);stroke-width:16;transition:stroke-dasharray 1s linear}
body.t-vistimer #tmr,body.t-vistimer #mTmr,body.t-vistimer .tbar .tm{display:none}
body.t-vistimer #ftimer{color:transparent!important;min-width:64px;min-height:40px}
#vtF{position:fixed;right:20px;bottom:18px;z-index:51;pointer-events:none}
body.t-hideclock .vtpie,body.t-hideclock #vtF{display:none!important}
body.t-calm .vtpie .vtfg{transition:none}
body.t-slowgames .gbar{display:none}
.xhead{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0}
.xchip{border:1px solid var(--accent);background:var(--panel2);color:var(--ink);border-radius:999px;padding:6px 12px;min-height:44px;font-size:.9rem;cursor:pointer}
body.t-hidexp #xCount{display:none!important}body.t-hidexp #xStreak{display:none!important}
#xBuddy{cursor:default;border-style:dashed}
.xbund{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}.xbund .btn{min-height:44px}
.xtry{margin-left:auto;padding:6px 10px!important;font-size:.8rem!important;min-height:36px;flex:none;align-self:center}
.xtrybox{background:var(--panel2);border:1px dashed var(--accent);border-radius:10px;padding:8px 10px;margin:6px 0;width:100%}
.xrange{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-height:44px}.xrange input{flex:1;min-width:140px;accent-color:var(--accent);height:32px}
.xrow{display:flex;align-items:center;gap:6px;padding:4px 0;border-top:1px solid #ffffff14;flex-wrap:wrap}.xrow .xn{flex:1;min-width:120px}
.xrow .btn{min-width:44px;min-height:44px;padding:6px 10px}.xrow.xoff .xn{opacity:.5;text-decoration:line-through}
body.light .xrow{border-color:#0000000f}
.xpick{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.xpick .btn.sel{background:var(--accent);color:#1a1300}
.xbar{height:10px;background:var(--panel2);border-radius:6px;overflow:hidden;margin:2px 0 6px}.xbar>div{height:100%;background:var(--accent)}
#xKeys{position:fixed;left:10px;right:10px;top:60px;max-width:520px;margin:0 auto;max-height:75vh;overflow:auto;z-index:97;background:var(--panel);border:2px solid var(--accent);border-radius:16px;padding:12px 16px;box-shadow:0 10px 40px #000c}
#xKeys td{padding:4px 8px;border:0}#xKeys .kbd{white-space:nowrap}
body.light #xKeys{box-shadow:0 8px 30px #0003}
.xres{display:block;width:100%;text-align:left;margin:4px 0;min-height:44px}.xres small{display:block;opacity:.7}
.xgrp{margin-top:8px;font-weight:700}
.xhit{outline:3px solid var(--accent)!important;outline-offset:2px}
.tlsw{display:block;font-size:.8rem;color:var(--muted);margin-top:2px}
#xBattle .bq{font-size:1.05rem;margin:8px 0}#xBattle .bopt{display:block;width:100%;text-align:left;margin:5px 0;min-height:48px}
#xBattle .bopt.ok{border-color:var(--good);background:color-mix(in srgb,var(--good) 25%,transparent)}#xBattle .bopt.no{border-color:var(--bad)}
body.cb #xBattle .bopt.ok::after{content:"  ✓"}body.cb #xBattle .bopt.no::after{content:"  ✗"}
#xBattle input,#xDebrief input,#xDebrief textarea{padding:9px;border-radius:9px;border:1px solid #555;background:var(--bg);color:var(--ink);font-size:1rem}
body.light #xBattle input,body.light #xDebrief input,body.light #xDebrief textarea{background:#fff;border-color:#cfcde0}
@media (max-width:520px){#vtF{right:16px;bottom:16px}.xchip{padding:5px 10px;font-size:.82rem}}
'''

JS = r'''
// ---------- ✨ EXTRAS ----------
(()=>{
 const LT=window.__lt, H=window.__hl; if(!LT||!H) return; const ST=H.ST;
 const on=k=>LT.on(k), T=()=>LT.T(), toast=(h,ms)=>LT.toast(h,ms);
 const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]));
 const LS={get(k,d){ try{ const v=localStorage.getItem(k); return v==null?d:JSON.parse(v); }catch(_){ return d; } }, set(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(_){} }, del(k){ try{ localStorage.removeItem(k); }catch(_){} }};
 const iso=d=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
 const examISO=()=>{ try{ return localStorage.getItem("ppFinalDate")||(typeof TLDATE!=="undefined"?TLDATE:""); }catch(_){ return typeof TLDATE!=="undefined"?TLDATE:""; } };
 const daysTo=s=>{ if(!s) return null; const [y,m,d]=s.split("-").map(Number); const t=new Date(); return Math.round((new Date(y,m-1,d)-new Date(t.getFullYear(),t.getMonth(),t.getDate()))/864e5); };
 const goTab=t=>{ const b=document.querySelector(`#nav button[data-t="${t}"]`); if(b){ b.click(); return true; } return false; };
 const hilite=el=>{ if(!el) return; el.scrollIntoView({block:"center"}); el.classList.add("xhit"); setTimeout(()=>el.classList.remove("xhit"),2500); };
 const head=document.querySelector("header"); const hx=document.createElement("div"); hx.className="xhead"; hx.id="xHead"; if(head) head.appendChild(hx);

 // ===== ⏱️ visual timer =====
 const totals=new WeakMap();
 const pieSVG=f=>{ f=Math.max(0,Math.min(1,f)); const C=50.27; return `<svg viewBox="0 0 36 36" width="30" height="30" aria-hidden="true"><circle cx="18" cy="18" r="16" class="vtbg"/><circle cx="18" cy="18" r="8" class="vtfg" stroke-dasharray="${(f*C).toFixed(2)} ${C}" transform="rotate(-90 18 18)"/></svg>`; };
 const lab=s=>s<=0?"Time's up":`${Math.ceil(s/60)} minute${Math.ceil(s/60)===1?"":"s"} left`;
 function pieAfter(el,secs,total){ let p=el.nextElementSibling; if(!p||!p.classList.contains("vtpie")){ p=document.createElement("span"); p.className="vtpie"; p.setAttribute("role","img"); el.after(p); }
   p.innerHTML=pieSVG(total?secs/total:0); p.setAttribute("aria-label",lab(secs)); }
 function vtTick(){ if(!on("vistimer")) return;
   try{ const t=$("tmr"); if(t&&typeof quiz!=="undefined"&&quiz&&quiz.seconds!=null){ const tot=Math.max(totals.get(quiz)||0,quiz.seconds); totals.set(quiz,tot); pieAfter(t,quiz.seconds,tot); } }catch(_){}
   try{ const m=$("mTmr"); if(m&&typeof mock!=="undefined"&&mock){ const tot=Math.max(totals.get(mock)||0,mock.left); totals.set(mock,tot); pieAfter(m,mock.left,tot); } }catch(_){}
   try{ document.querySelectorAll(".tbar .tm").forEach(e=>pieAfter(e,tmLeft(),TM.len)); }catch(_){}
   try{ const f=$("ftimer"); let o=$("vtF"); if(f&&f.style.display==="block"){ if(!o){ o=document.createElement("span"); o.id="vtF"; o.className="vtpie"; o.setAttribute("role","img"); document.body.appendChild(o); } o.innerHTML=pieSVG(tmLeft()/TM.len); o.setAttribute("aria-label","Focus timer: "+lab(tmLeft())); f.setAttribute("aria-label","Focus timer: "+lab(tmLeft())); } else if(o) o.remove(); }catch(_){}
 }
 let vtI=null;
 function vtHook(){ if(on("vistimer")){ if(!vtI) vtI=setInterval(vtTick,1000); vtTick(); }
   else { clearInterval(vtI); vtI=null; document.querySelectorAll(".vtpie").forEach(x=>x.remove()); const f=$("ftimer"); if(f) f.removeAttribute("aria-label"); } }
 new MutationObserver(()=>{ if(on("vistimer")&&($("tmr")||$("mTmr"))&&!document.querySelector("#tmr+.vtpie,#mTmr+.vtpie")) vtTick(); }).observe(document.querySelector(".wrap")||document.body,{childList:true,subtree:true});

 // ===== 🌿 focus sounds =====
 let AC=null, src=null, gn=null, lfo=null, nzKind="", tapped=false, waiting=false;
 const nzVol=()=>0.15*((ST.xNoiseVol==null?100:ST.xNoiseVol)/100);
 function nzStop(){ try{ src&&src.stop(); }catch(_){} src=null; clearInterval(lfo); lfo=null; if(AC){ try{ AC.close(); }catch(_){} } AC=null; nzKind=""; }
 function nzStart(k){ nzStop(); const C=window.AudioContext||window.webkitAudioContext; if(!C) return; try{
   AC=new C(); const n=AC.sampleRate*2, buf=AC.createBuffer(1,n,AC.sampleRate), d=buf.getChannelData(0); let last=0;
   for(let i=0;i<n;i++){ const w=Math.random()*2-1; if(k==="brown"){ last=(last+0.02*w)/1.02; d[i]=last*3.5; } else d[i]=w; }
   src=AC.createBufferSource(); src.buffer=buf; src.loop=true; gn=AC.createGain(); gn.gain.value=nzVol(); let node=src;
   if(k==="rain"){ const bp=AC.createBiquadFilter(); bp.type="bandpass"; bp.frequency.value=1200; bp.Q.value=0.6; const am=AC.createGain(); src.connect(bp); bp.connect(am); node=am;
     lfo=setInterval(()=>{ try{ am.gain.setTargetAtTime(0.5+Math.random()*0.7,AC.currentTime,0.12); }catch(_){} },250); }
   node.connect(gn); gn.connect(AC.destination); src.start(); nzKind=k; }catch(_){ nzStop(); } }
 addEventListener("pointerdown",()=>{ tapped=true; if(waiting){ waiting=false; nzHook(); } },true);
 addEventListener("keydown",()=>{ tapped=true; if(waiting){ waiting=false; nzHook(); } },true);
 function nzRow(){ const row=document.querySelector('#ltCard button[data-tool="noise"]'); const host=row&&row.closest(".titem"); if(!host) return;
   let r=$("xNzVol"); if(!r){ const l=document.createElement("label"); l.className="xrange"; l.innerHTML='🔉 Volume <input type="range" id="xNzVol" min="0" max="100" step="5">'; host.appendChild(l); r=$("xNzVol");
     r.addEventListener("input",()=>{ ST.xNoiseVol=+r.value; if(gn) gn.gain.value=nzVol(); }); r.addEventListener("change",()=>H.save()); }
   r.value=ST.xNoiseVol==null?100:ST.xNoiseVol; r.closest("label").style.display=T().noise?"":"none"; }
 function nzHook(){ const want=(!on("mute")&&T().noise)||""; nzRow();
   if(!want){ nzStop(); waiting=false; return; } if(nzKind===want) return;
   if(tapped) nzStart(want); else waiting=true; }

 // ===== ✋ slow games (patches the two game loops; see docs: core change) =====
 (()=>{ const SL="document.body.classList.contains('t-slowgames')";
   try{ if(typeof gBlast==="function"){ const s=gBlast.toString(), s2=s.replace("speed=Math.min(3.2,speed+0.06)",`speed=${SL}?speed:Math.min(3.2,speed+0.06)`); if(s2!==s) gBlast=(0,eval)("("+s2+")"); } }catch(_){}
   try{ if(typeof gRisk==="function"){ const s=gRisk.toString(), s2=s.replace("tl-=0.2;",`tl-=${SL}?0:0.2;`); if(s2!==s) gRisk=(0,eval)("("+s2+")"); } }catch(_){} })();

 // ===== 👥 study buddy (room presence, else a shared db collection; hides when neither works) =====
 let bud={mode:"",room:null,db:null,id:null,iv:null,count:null,dead:false};
 const budChip=()=>{ let c=$("xBuddy"); if(!on("buddy")||bud.count==null||bud.dead){ if(c) c.remove(); return; }
   if(!c){ c=document.createElement("span"); c.id="xBuddy"; c.className="xchip"; c.setAttribute("aria-live","polite"); hx.appendChild(c); }
   c.textContent=bud.count?`👥 ${bud.count} other${bud.count===1?"":"s"} studying now`:"👥 Just you right now"; };
 const visible=()=>document.visibilityState!=="hidden";
 async function budStart(){ if(bud.mode||bud.dead) return; bud.mode="starting";
   try{ if(!window.claude||!claude.use) throw 0;
     const room=await claude.use("room").catch(()=>null);
     if(room&&on("buddy")){ bud.room=room; bud.mode="room";
       const cnt=()=>{ bud.count=room.peers().filter(p=>!p.isMe&&p.kind==="viewer"&&p.presence&&p.presence.studying).length; budChip(); };
       bud.unsub=room.onPeers(cnt,()=>{ bud.dead=true; budChip(); }); room.presence({studying:visible()}).catch(()=>{}); return; }
     const [db,user]=await Promise.all([claude.use("db"),claude.use("user")]);
     if(!db||!user||!on("buddy")) throw 0; bud.db=db; bud.id=await user.id(); bud.mode="db";
     const beat=async()=>{ if(!on("buddy")) return; try{ if(visible()) await db.collection("presence").doc(bud.id).set({t:Date.now()});
         const snap=await db.collection("presence").where("t",">",Date.now()-180000).get(); bud.count=snap.docs.filter(d=>d.id!==bud.id).length; budChip(); }
       catch(_){ bud.dead=true; clearInterval(bud.iv); budChip(); } };
     beat(); bud.iv=setInterval(beat,60000);
   }catch(_){ bud.mode=""; bud.count=null; budChip(); } }
 function budStop(){ clearInterval(bud.iv); bud.iv=null; if(bud.unsub){ try{ bud.unsub(); }catch(_){} bud.unsub=null; }
   if(bud.room){ bud.room.presence({studying:null}).catch(()=>{}); } if(bud.db&&bud.id){ bud.db.collection("presence").doc(bud.id).delete().catch(()=>{}); }
   bud.mode=""; bud.room=null; bud.db=null; bud.count=null; budChip(); }
 document.addEventListener("visibilitychange",()=>{ if(bud.room) bud.room.presence({studying:visible()}).catch(()=>{}); });
 function budHook(){ if(on("buddy")) budStart(); else budStop(); budChip(); }

 // ===== 🧰 tool bundles + Try it =====
 const BUNDLES=[["📖 Reading is tiring",{easyfont:true,spacing:true,narrow:true,ruler:true,readbtn:true,rate:"1",follow:true}],
  ["🎯 I lose focus",{focusmode:true,onenote:true,spot:true,breaks:"30",just5:true}],
  ["😰 Tests make me anxious",{xtime:"1.5",hideclock:true,gentle:true,breathe:true}],
  ["🔢 Math is hard",{calc:true,steps:true,formulas:true,rangebar:true}],
  ["🗣️ Words trip me up",{preview:true,simpler:true,keywords:true}],
  ["✍️ Writing is hard",{voice:true,spellok:true,wordbank:true}],
  ["🧩 Big picture is hard",{bigpicture:true,patterns:true,talkthru:true}]];
 const ALL_TOOLS=new Set([].concat(...Object.values(typeof LT_CATS!=="undefined"?LT_CATS:{})));
 const card=$("ltCard");
 const tname=id=>{ const e=card&&card.querySelector(`[data-tool="${id}"]`); const it=e&&e.closest(".titem"); const b=it&&it.querySelector("b"); return b?b.textContent:id; };
 if(card){
   const bx=document.createElement("div"); bx.id="xBundles";
   const avail=BUNDLES.map(([n,t])=>[n,Object.fromEntries(Object.entries(t).filter(([k])=>ALL_TOOLS.has(k)))]).filter(([,t])=>Object.keys(t).length);
   bx.innerHTML='<p style="margin:8px 0 2px"><b>⚡ One-tap bundles</b> <span class="muted" style="font-size:.85rem">turn on the tools that usually help. Change any of them below.</span></p><div class="xbund">'+avail.map(([n],i)=>`<button class="btn" data-xb="${i}">${n}</button>`).join("")+'</div>';
   const p=card.querySelector("p.muted"); (p||card.firstElementChild).after(bx);
   bx.addEventListener("click",e=>{ const b=e.target.closest("button[data-xb]"); if(!b) return; const [n,t]=avail[+b.dataset.xb];
     const before=Object.assign({},T()); const newly=Object.keys(t).filter(k=>T()[k]!==t[k]); Object.assign(T(),t); H.save(); LT.apply();
     const d=toast(`✅ ${esc(n)}: ${newly.length?newly.length+" tool"+(newly.length>1?"s":"")+" turned on ("+newly.map(k=>esc(tname(k))).join(", ")+")":"already on"}. ${newly.length?'<button class="btn" id="xUndoB" style="padding:4px 10px">↩ Undo</button>':""}`,9000);
     const u=d.querySelector("#xUndoB"); if(u) u.onclick=()=>{ Object.keys(T()).forEach(k=>delete T()[k]); Object.assign(T(),before); H.save(); LT.apply(); d.remove(); }; });
   // Try it
   const SAMPLE='<div class="xtrybox"><b>Try it here:</b><p style="margin:6px 0">The kidneys filter about 180 liters of blood a day. When they fail, waste builds up and fluid is retained, so the client may gain weight and swell.</p><div class="q">Which finding should the nurse report first? [Sample]</div><p class="muted" style="margin:4px 0 0">Look at the rest of the page too. The tool turns itself off in <b class="xleft">20</b> s.</p></div>';
   const trying={};
   card.querySelectorAll(".titem").forEach(it=>{ const i=it.querySelector("[data-tool]"); if(!i) return; const id=i.dataset.tool;
     const b=document.createElement("button"); b.type="button"; b.className="btn xtry"; b.dataset.xtry=id; b.textContent="👀 Try it"; b.setAttribute("aria-label","Try "+tname(id)+" for 20 seconds"); it.appendChild(b); });
   card.addEventListener("click",e=>{ const b=e.target.closest("button[data-xtry]"); if(!b) return; e.preventDefault(); e.stopPropagation(); const id=b.dataset.xtry; const it=b.closest(".titem");
     if(trying[id]){ trying[id].end(); return; }
     const cur=T()[id]; if(cur===true||(typeof cur==="string"&&cur)){ toast(`👍 ${esc(tname(id))} is already on.`,3000); return; }
     const ch=it.querySelector('button[data-tool][data-v]:not([data-v=""])'); T()[id]=ch?ch.dataset.v:true; LT.apply();
     const box=document.createElement("div"); box.innerHTML=SAMPLE; const bxx=box.firstElementChild; it.appendChild(bxx); try{ LT.decorate(bxx); }catch(_){}
     let left=20; b.textContent="⏹ Stop"; const iv=setInterval(()=>{ left--; const l=bxx.querySelector(".xleft"); if(l) l.textContent=left; if(left<=0) end(); },1000);
     function end(){ clearInterval(iv); delete trying[id]; if(T()[id]!==undefined) delete T()[id]; bxx.remove(); b.textContent="👀 Try it"; LT.apply(); }
     trying[id]={end}; },true);
   // "Try" must never save: it only lives in memory until it ends. Keep a save from persisting a trial.
   const _save=H.save; H.save=function(){ const keep={}; Object.keys(trying).forEach(k=>{ keep[k]=T()[k]; delete T()[k]; }); const r=_save.apply(this,arguments); Object.assign(T(),keep); return r; };
   window.__hl.save=H.save;
 }

 // ===== 🗳️ weekly check-in =====
 function checkIn(force){ const ids=[...ALL_TOOLS].filter(k=>{ const v=T()[k]; return v===true||(typeof v==="string"&&v); }); if(!ids.length) return;
   const C=ST.xCheck=ST.xCheck||{t:0,miss:{}}; if(!C.t&&!force){ C.t=Date.now(); H.save(); return; } if(!force&&Date.now()-C.t<7*864e5) return;
   const picked=new Set();
   const d=toast(`<b>🗳️ Which tools helped this week?</b><div class="xpick">${ids.map(k=>`<button class="btn" data-xc="${k}">${esc(tname(k))}</button>`).join("")}</div><div class="row"><button class="btn primary" id="xCkSave">Save</button><button class="btn" id="xCkLater">Ask me later</button></div>`);
   d.querySelector(".xpick").onclick=e=>{ const b=e.target.closest("button[data-xc]"); if(!b) return; const k=b.dataset.xc; if(picked.has(k)) picked.delete(k); else picked.add(k); b.classList.toggle("sel",picked.has(k)); b.setAttribute("aria-pressed",picked.has(k)); };
   d.querySelector("#xCkLater").onclick=()=>{ C.t=Date.now()-6*864e5; H.save(); d.remove(); };
   d.querySelector("#xCkSave").onclick=()=>{ C.t=Date.now(); C.last=[...picked]; ids.forEach(k=>{ C.miss[k]=picked.has(k)?0:(C.miss[k]||0)+1; }); Object.keys(C.miss).forEach(k=>{ if(!ids.includes(k)) delete C.miss[k]; }); H.save(); d.remove();
     const sug=ids.filter(k=>C.miss[k]>=2);
     if(sug.length){ const s=toast(`Thanks! 💡 You haven't picked these two weeks in a row. Turn any off? <div class="xpick">${sug.map(k=>`<button class="btn" data-xo="${k}">Turn off ${esc(tname(k))}</button>`).join("")}</div>`,30000);
       s.querySelector(".xpick").onclick=e=>{ const b=e.target.closest("button[data-xo]"); if(!b) return; delete T()[b.dataset.xo]; C.miss[b.dataset.xo]=0; H.save(); LT.apply(); b.disabled=true; b.textContent="✅ Off"; }; }
     else toast("Thanks! Saved. 💚",3000); }; }
 setTimeout(()=>checkIn(false),4000);
 window.__xCheckIn=checkIn;

 // ===== 🔢 answer tracking (session, per-unit stats, study days) =====
 const SES={start:Date.now(),n:0,r:0,weak0:new Set(Object.keys((typeof WEAK!=="undefined"&&WEAK)||{})),shown:false,last:Date.now()};
 const _ans=answer; answer=function(k){ const z=quiz; const was=!z||z.answered; const r=_ans.apply(this,arguments);
   try{ if(z&&!was&&z.answered){ const it=z.list[z.i], ok=it.order[k]===0; SES.n++; if(ok) SES.r++;
     const st=LS.get("ppxChStats",{}); const s=st[it.q.c]||[0,0]; s[1]++; if(ok) s[0]++; st[it.q.c]=s; LS.set("ppxChStats",st);
     const days=LS.get("ppxDays",[]); const td=iso(new Date()); if(!days.includes(td)){ days.push(td); LS.set("ppxDays",days.slice(-120)); streakDraw(); } } }catch(_){}
   return r; };

 // ===== 🔥 study streak with forgiveness =====
 function streak(){ const days=new Set(LS.get("ppxDays",[])); const d=new Date(); if(!days.has(iso(d))) d.setDate(d.getDate()-1);
   let n=0, misses=[]; for(let i=0;i<400;i++){ const k=iso(d); if(days.has(k)) n++; else if(ST.xForgive!==false&&n>0&&!misses.some(m=>m-d<7*864e5)){ misses.push(new Date(d)); } else break; d.setDate(d.getDate()-1); }
   return {n,used:misses.length}; }
 function streakDraw(){ const c=$("xStreak"); if(!c) return; const s=streak(); if(!s.n){ c.classList.add("hidden"); return; } c.classList.remove("hidden");
   c.innerHTML=`<div class="big">🔥 ${s.n}-day study streak</div><p class="muted" style="margin:4px 0 0">${s.used?"One missed day was forgiven this week. 💚":ST.xForgive!==false?"Miss a day? One per week is forgiven.":"Study a few questions each day to keep it going."}</p>`; }
 (()=>{ const s=streak(), prev=LS.get("ppxStreakSeen",null);
   if(prev&&prev.n>=2&&s.n===0&&!on("hidexp")) setTimeout(()=>toast(ST.xNoShame!==false?"👋 <b>Welcome back!</b> Every day you study counts. Answer a few questions to start a new run.":"🔥 Streak lost. Answer a question today to start a new one.",9000),1500);
   LS.set("ppxStreakSeen",{n:s.n,d:iso(new Date())}); streakDraw(); })();

 // ===== 📋 session summary =====
 const minutes=()=>Math.max(1,Math.round((Date.now()-SES.start)/60000));
 function sumData(){ const W=(typeof WEAK!=="undefined"&&WEAK)||{}; const nw=Object.keys(W).filter(k=>!SES.weak0.has(k)).length;
   const byC={}; Object.values(W).forEach(w=>{ byC[w.c]=(byC[w.c]||0)+1; }); const top=Object.entries(byC).sort((a,b)=>b[1]-a[1])[0];
   const acc=SES.n?Math.round(SES.r/SES.n*100):0;
   const step=top&&top[1]>=2?{t:`Drill ${top[1]} weak spots in ${CHN[top[0]]||top[0]}`,go:"weak",c:top[0]}:acc<70?{t:"Do a ⚡ Sprint to lock in today's topics",go:"sprint"}:{t:"Try a 🧘 Mock Exam to see where you stand",go:"mock"};
   return {m:minutes(),n:SES.n,acc,nw,step,d:Date.now()}; }
 function sumShow(s,title){ const d=toast(`<b>${title}</b><div>⏱️ ${s.m} min · ✏️ ${s.n} questions · 🎯 ${s.acc}% right · 🆕 ${s.nw} new weak spot${s.nw===1?"":"s"}</div><div style="margin-top:6px">👉 Next: <button class="btn primary" id="xSumGo" style="padding:6px 10px">${esc(s.step.t)}</button></div>`);
   d.id="xSummary"; d.querySelector("#xSumGo").onclick=()=>{ d.remove(); if(goTab(s.step.go)&&s.step.c){ setTimeout(()=>{ const b=document.querySelector(`#weakSetup button[data-c="${s.step.c}"]`); if(b) hilite(b); },80); } }; return d; }
 ["pointerdown","keydown","scroll"].forEach(ev=>addEventListener(ev,()=>{ SES.last=Date.now(); },{passive:true,capture:true}));
 setInterval(()=>{ if(!SES.shown&&SES.n>0&&Date.now()-SES.last>=20*60000){ SES.shown=true; sumShow(sumData(),"📋 Nice session! Here's how it went"); } },30000);
 addEventListener("pagehide",()=>{ if(SES.n>=5) LS.set("ppSessLastFinal",sumData()); });
 (()=>{ const s=LS.get("ppSessLastFinal",null); LS.del("ppSessLastFinal"); if(s&&s.n&&Date.now()-s.d<7*864e5) setTimeout(()=>sumShow(s,"📋 Last time you studied"),1500); })();
 window.__xSummary=()=>sumShow(sumData(),"📋 This session");

 // ===== 🗓️ exam countdown chip =====
 function countDraw(){ let c=$("xCount"); const n=daysTo(examISO()); if(ST.xCountOn===false||n==null||n<0){ if(c) c.remove(); return; }
   if(!c){ c=document.createElement("button"); c.id="xCount"; c.className="xchip"; c.onclick=()=>{ goTab("plan"); window.scrollTo(0,0); }; hx.prepend(c); }
   c.textContent=n===0?"🍀 Exam today":n===1?"🗓️ 1 day":`🗓️ ${n} days`; c.setAttribute("aria-label",(n===0?"Exam is today":`${n} day${n===1?"":"s"} until the exam`)+". Open Game Plan"); }
 countDraw(); setInterval(countDraw,60000); const tld=$("tlDate"); if(tld) tld.addEventListener("change",()=>setTimeout(()=>{ countDraw(); debriefDraw(); },0));

 // ===== ⌨️ shortcut help =====
 const KEYS={quiz:[["1–4","Pick an answer"],["Enter","Next question"]],mock:[["1–4","Pick an answer"],["→ / ←","Next / previous question"],["F","Flag the question"]],
  flash:[["Space","Flip the card"],["→","Got it"],["←","Again"]],games:[["1–4","Answer in Organ Blaster, Who's at Risk and more"],["Enter","Next (Who's at Risk)"]]};
 const tabKeys=t=>t==="flash"?KEYS.flash:t==="mock"?KEYS.mock:t==="games"?KEYS.games:["sprint","test","cpq","ncx","weak","guides","plan","notes","trap"].includes(t)?KEYS.quiz:[];
 function keysShow(){ let k=$("xKeys"); if(k){ k.remove(); return; } const t=typeof activeTab!=="undefined"?activeTab:"plan"; const nb=document.querySelector(`#nav button[data-t="${t}"]`);
   const rows=L=>L.map(([a,b])=>`<tr><td><span class="kbd">${a}</span></td><td>${b}</td></tr>`).join("");
   k=document.createElement("div"); k.id="xKeys"; k.setAttribute("role","dialog"); k.setAttribute("aria-label","Keyboard shortcuts");
   const tk=tabKeys(t);
   k.innerHTML=`<div class="row" style="justify-content:space-between;align-items:center"><b>⌨️ Keyboard shortcuts</b><button class="btn" id="xKeysX" aria-label="Close">✕</button></div>
    <p class="xgrp">On this tab${nb?": "+esc(nb.textContent.trim()):""}</p>${tk.length?`<table>${rows(tk)}</table>`:'<p class="muted">No special keys here. Use Tab and Enter to move and press buttons.</p>'}
    <p class="xgrp">Everywhere</p><table>${rows([["?","Show or hide this list"],["Esc","Close pop-ups"],["Tab / Shift+Tab","Move between buttons"]])}</table>`;
   document.body.appendChild(k); $("xKeysX").onclick=()=>k.remove(); $("xKeysX").focus(); }
 document.addEventListener("keydown",e=>{ const tg=e.target, typing=tg&&(tg.isContentEditable||/^(TEXTAREA|SELECT)$/.test(tg.tagName)||(tg.tagName==="INPUT"&&!/^(checkbox|radio|range|button|submit|color)$/.test(tg.type)));
   if(e.key==="?"&&!typing){ e.preventDefault(); keysShow(); } else if(e.key==="Escape"){ const k=$("xKeys"); if(k) k.remove(); } });
 const kb=$("xKeysBtn"); if(kb) kb.onclick=keysShow;

 // ===== 🔎 search all tabs =====
 (()=>{ const pop=$("lkPop"); if(!pop) return; const row=$("lkTerms")&&$("lkTerms").parentElement; if(!row) return;
   const b=document.createElement("button"); b.className="btn"; b.id="xSearchAll"; b.textContent="🌐 Search all tabs"; row.appendChild(b);
   const out=document.createElement("div"); out.id="xSearchOut"; pop.appendChild(out);
   const txt=el=>(el.textContent||"").replace(/\s+/g," ").trim();
   const snip=(s,q)=>{ const i=s.toLowerCase().indexOf(q); const a=Math.max(0,i-30); return (a?"…":"")+s.slice(a,a+90)+(s.length>a+90?"…":""); };
   b.onclick=()=>{ const q=($("lkIn").value||"").trim().toLowerCase(); if(q.length<2){ out.innerHTML='<p class="muted">Type at least 2 letters first.</p>'; return; }
     const G=[]; const add=(tab,label,items)=>{ if(document.querySelector(`#nav button[data-t="${tab}"]`)&&items.length) G.push([label,items.slice(0,6),items.length]); };
     const els=(sel,tab)=>[...document.querySelectorAll(sel)].filter(e=>txt(e).toLowerCase().includes(q)).map(e=>({t:txt(e.querySelector("summary,b")||e).slice(0,80),s:snip(txt(e),q),go:()=>{ goTab(tab); if(e.matches("details")) e.open=true; setTimeout(()=>hilite(e),60); }}));
     add("notes","📖 Study Notes",els("#notes details.note","notes"));
     add("test","📝 Questions",Q.filter(x=>(x.q+" "+x.o.join(" ")).replace(/<[^>]+>/g,"").toLowerCase().includes(q)).map(x=>({t:x.q.replace(/<[^>]+>/g,"").slice(0,90),s:CHN[x.c]||"",go:()=>{ goTab("test"); const su=$("testSetup"); if(su) su.classList.add("hidden"); startQuiz([x],{mode:"learn",area:"testArea",title:"🔎 Found question",kind:"search",setup:"testSetup"}); }})));
     add("flash","🃏 Flashcards",F.filter(f=>(f[1]+" "+f[2]).toLowerCase().includes(q)).map(f=>({t:f[1].replace(/<[^>]+>/g,"").slice(0,80),s:String(f[2]).replace(/<[^>]+>/g,"").slice(0,90),go:()=>{ goTab("flash"); const i=document.querySelector("#flash .tbar input"); if(i){ i.value=f[1].replace(/<[^>]+>/g,"").slice(0,40); i.dispatchEvent(new Event("input",{bubbles:true})); } }})));
     add("hacks","💡 Memory Hacks",els("#hacks .hack","hacks"));
     add("trap","⚠️ Traps",els("#trapList .trapcard","trap"));
     add("cheat","🌙 Cheat Sheet",els("#cheat .cheatcard","cheat"));
     if(typeof TERMS!=="undefined") add("terms","🔤 Terms",TERMS.filter(t=>(t.t+" "+(t.d||"")).toLowerCase().includes(q)).map(t=>({t:t.t,s:String(t.d||"").replace(/<[^>]+>/g,"").slice(0,90),go:()=>{ $("lkIn").value=t.t; $("lkTerms").click(); }})));
     out.innerHTML=""; if(!G.length){ out.innerHTML=`<p class="muted">Nothing found for "${esc(q)}".</p>`; return; }
     G.forEach(([l,items,n])=>{ const h=document.createElement("div"); h.className="xgrp"; h.textContent=`${l} (${n})`; out.appendChild(h);
       items.forEach(it=>{ const r=document.createElement("button"); r.className="btn xres"; r.textContent=it.t; const sm=document.createElement("small"); sm.textContent=it.s; r.appendChild(sm); r.onclick=()=>{ pop.classList.add("hidden"); it.go(); }; out.appendChild(r); }); }); };
   $("lkIn").addEventListener("input",()=>{ out.innerHTML=""; }); })();

 // ===== 🌗 match my device =====
 const mq=window.matchMedia?matchMedia("(prefers-color-scheme: dark)"):null;
 const autoNote=()=>{ const n=$("xAutoNote"), A=ST.xAuto; if(n) n.textContent=A&&A.on?`Light: ${A.light.replace(/^l-/,"")} · Dark: ${A.dark}. Tap a theme above to change the light or the dark one.`:""; };
 function autoApply(){ const A=ST.xAuto; if(!A||!A.on||!mq) return; const want=mq.matches?A.dark:A.light; if(ST.theme!==want){ ST.theme=want; ST.draft=null; H.applyLook(); } }
 const xa=$("xAuto"); if(xa){ xa.checked=!!(ST.xAuto&&ST.xAuto.on); xa.onchange=()=>{ const cur=ST.theme||"midnight"; const A=ST.xAuto=ST.xAuto||{light:"l-paper",dark:"midnight"};
     A.on=xa.checked; if(xa.checked){ if(cur.startsWith("l-")) A.light=cur; else if(!cur.startsWith("my:")) A.dark=cur; } H.save(); autoApply(); autoNote(); }; }
 const thb=$("stTheme"); if(thb) thb.addEventListener("click",()=>{ const A=ST.xAuto; if(!A||!A.on) return; const t=ST.theme; if(t.startsWith("l-")) A.light=t; else A.dark=t; H.save(); setTimeout(()=>{ autoApply(); autoNote(); },0); });
 if(mq){ try{ mq.addEventListener("change",autoApply); }catch(_){ try{ mq.addListener(autoApply); }catch(__){} } } autoApply(); autoNote();

 // ===== 🔔 volume + soft chime (wraps beep) =====
 const _beep=beep;
 function chime(vol){ try{ const a=new (window.AudioContext||window.webkitAudioContext)(); const g0=0.2*vol;
   (ST.xChime?[[523.25,0],[659.25,0.18],[783.99,0.36]]:[[880,0],[880,0.35],[880,0.7]]).forEach(([f,t])=>{ const o=a.createOscillator(),g=a.createGain(); o.type="sine"; o.frequency.value=f; o.connect(g); g.connect(a.destination);
     if(ST.xChime){ g.gain.setValueAtTime(0.0001,a.currentTime+t); g.gain.exponentialRampToValueAtTime(g0,a.currentTime+t+0.02); g.gain.exponentialRampToValueAtTime(0.0001,a.currentTime+t+0.9); o.start(a.currentTime+t); o.stop(a.currentTime+t+0.95); }
     else { g.gain.setValueAtTime(g0,a.currentTime+t); o.start(a.currentTime+t); o.stop(a.currentTime+t+0.2); } }); setTimeout(()=>{ try{ a.close(); }catch(_){} },2000); }catch(_){} }
 beep=function(){ const vol=(ST.xVol==null?100:ST.xVol)/100; if((vol===1&&!ST.xChime)||on("mute")) return _beep.apply(this,arguments);
   const t=T(), m=t.mute; t.mute=true; try{ _beep.apply(this,arguments); }finally{ if(m===undefined) delete t.mute; else t.mute=m; } if(vol>0) chime(vol); };
 const xv=$("xVol"); if(xv){ xv.value=ST.xVol==null?100:ST.xVol; const lbl=()=>$("xVolN").textContent=xv.value+"%"; lbl(); xv.oninput=()=>{ ST.xVol=+xv.value; lbl(); }; xv.onchange=()=>H.save(); }
 const xc=$("xChime"); if(xc){ xc.checked=!!ST.xChime; xc.onchange=()=>{ ST.xChime=xc.checked; H.save(); }; }
 const bt=$("xBeepTest"); if(bt) bt.onclick=()=>{ if(on("mute")) toast("🔇 Sounds are muted in 🧰 Learning Tools.",3000); else beep(); };
 const sw=(id,key,cb)=>{ const e=$(id); if(!e) return; e.checked=ST[key]!==false; e.onchange=()=>{ ST[key]=e.checked; H.save(); cb&&cb(); }; };
 sw("xForgive","xForgive",streakDraw); sw("xNoShame","xNoShame"); sw("xCountOn","xCountOn",countDraw);

 // ===== 🗂️ My tabs =====
 const nav=$("nav"); const ORIG=[...nav.querySelectorAll("button[data-t]")].map(b=>b.dataset.t);
 const TB0=()=>{ const X=ST.xTabs||{}; return {order:Array.isArray(X.order)?X.order:[],hide:Array.isArray(X.hide)?X.hide:[],start:X.start||""}; };
 function tabsApply(){ const X=TB0(); const bs=[...nav.querySelectorAll("button[data-t]")]; const dom=bs.map(b=>b.dataset.t), tI=Math.max(0,ORIG.indexOf("terms")); const idx=t=>{ const i=X.order.indexOf(t); if(i>=0) return i; const o=ORIG.indexOf(t); return o>=0?1000+o:1000+tI-1+dom.indexOf(t)/1000; };
   bs.sort((a,b)=>idx(a.dataset.t)-idx(b.dataset.t)).forEach(b=>nav.appendChild(b));
   bs.forEach(b=>{ const h=X.hide.includes(b.dataset.t)&&b.dataset.t!=="settings"; b.style.display=h?"none":""; }); tabsDraw(); }
 function tabsDraw(){ const box=$("xTabs"); if(!box) return; const X=TB0(); const bs=[...nav.querySelectorAll("button[data-t]")];
   box.innerHTML=bs.map((b,i)=>{ const t=b.dataset.t, hid=X.hide.includes(t), st=(X.start||"plan")===t; return `<div class="xrow ${hid?"xoff":""}"><span class="xn">${esc(b.textContent.trim())}</span>
     <button class="btn" data-up="${t}" aria-label="Move ${esc(b.textContent.trim())} up" ${i?"":"disabled"}>↑</button><button class="btn" data-dn="${t}" aria-label="Move down" ${i<bs.length-1?"":"disabled"}>↓</button>
     ${t==="settings"?'<span class="muted" style="font-size:.8rem;min-width:88px">always shown</span>':`<button class="btn" data-hd="${t}" aria-pressed="${hid}">${hid?"👁️ Show":"🙈 Hide"}</button>`}
     <button class="btn ${st?"sel":""}" data-st="${t}" aria-pressed="${st}" ${hid?"disabled":""}>${st?"⭐ Start tab":"Start here"}</button></div>`; }).join(""); }
 const tb=$("xTabs"); if(tb) tb.addEventListener("click",e=>{ const b=e.target.closest("button"); if(!b) return; const X=TB0(); const cur=[...nav.querySelectorAll("button[data-t]")].map(x=>x.dataset.t);
   if(b.dataset.up||b.dataset.dn){ const t=b.dataset.up||b.dataset.dn, i=cur.indexOf(t), j=i+(b.dataset.up?-1:1); if(j<0||j>=cur.length) return; [cur[i],cur[j]]=[cur[j],cur[i]]; X.order=cur; }
   else if(b.dataset.hd){ const t=b.dataset.hd; X.hide=X.hide.includes(t)?X.hide.filter(x=>x!==t):X.hide.concat(t); if(X.start===t) X.start=""; if(typeof activeTab!=="undefined"&&activeTab===t) goTab("settings"); }
   else if(b.dataset.st){ X.start=b.dataset.st==="plan"?"":b.dataset.st; }
   else return; ST.xTabs=X; H.save(); tabsApply(); const f=tb.querySelector(`[data-${b.dataset.up?"up":b.dataset.dn?"dn":b.dataset.hd?"hd":"st"}="${b.dataset.up||b.dataset.dn||b.dataset.hd||b.dataset.st}"]`); if(f&&!f.disabled) f.focus(); });
 const tr=$("xTabsReset"); if(tr) tr.onclick=()=>{ ST.xTabs={order:[],hide:[],start:""}; H.save(); tabsApply(); };
 tabsApply();
 (()=>{ const X=TB0(); if(X.start&&!X.hide.includes(X.start)){ setTimeout(()=>{ const b=nav.querySelector(`button[data-t="${X.start}"]`); if(b&&!b.dataset.ctLink&&typeof activeTab!=="undefined"&&activeTab==="plan") b.click(); },0); } })();

 // ===== 🍎 teacher pattern report =====
 const SNAME={priority:"🚨 Priority / first action",mechanism:"🔍 Why / mechanism",recall:"🧠 Recall a fact"};
 const qStyle=q=>/\b(first|priority|prioriti\w*|most important|immediate\w*|initial|best action|greatest risk|highest risk|most concerning|urgent\w*|report to)\b/i.test(q.q)?"priority":/\b(why|causes?|caused|mechanism|explains?|results? (of|from)|due to|because|patho\w*|leads? to)\b/i.test(q.q)?"mechanism":"recall";
 (()=>{ const c=$("xTeach"); if(!c) return; const P=typeof XTPAT!=="undefined"?XTPAT:null; if(!P){ c.remove(); return; }
   const tot=Object.values(P.styles).reduce((a,b)=>a+b,0)||1; const mx=Math.max(...P.topics.map(t=>t[1]),1);
   c.innerHTML=`<div class="big">🍎 How your teacher asks</div><p class="muted">From ${P.n} of your teacher's practice questions. Study where the arrows point.</p>
    <p class="xgrp">Topics they ask about most</p>${P.topics.map(([t,n])=>`<div>${esc(t)} <span class="muted">· ${n}</span><div class="xbar"><div style="width:${Math.round(n/mx*100)}%"></div></div></div>`).join("")}
    <p class="xgrp">Question styles</p>${Object.entries(P.styles).sort((a,b)=>b[1]-a[1]).map(([s,n])=>`<div>${SNAME[s]||esc(s)} <span class="muted">· ${Math.round(n/tot*100)}%</span><div class="xbar"><div style="width:${Math.round(n/tot*100)}%"></div></div></div>`).join("")}
    ${P.tricks.length?`<p class="xgrp">Wording tricks to watch for</p><ul>${P.tricks.map(([,l,tip,n])=>`<li><b>${esc(l)}</b> (${n}×): ${esc(tip)}</li>`).join("")}</ul>`:""}
    <label class="sw"><input type="checkbox" id="xTpw"><span></span> Lean 🎯 Real Exam Mix toward these topics and styles (same unit split as the exam)</label>`;
   c.classList.remove("hidden"); const w=$("xTpw"); w.checked=ST.xTpw!==false; w.onchange=()=>{ ST.xTpw=w.checked; H.save(); }; })();
 const _sq=startQuiz; startQuiz=function(list,opts){
   try{ const P=typeof XTPAT!=="undefined"?XTPAT:null; if(P&&ST.xTpw!==false&&opts&&/^🎯 Real Exam Mix/.test(opts.title||"")&&Array.isArray(list)&&list.length){
     const TOP=new Set(P.topics.slice(0,4).map(t=>t[0])); const topS=Object.entries(P.styles).sort((a,b)=>b[1]-a[1])[0][0];
     const hid=q=>typeof window.__qHidden==="function"&&window.__qHidden(q);
     const w=q=>1+(TOP.has(q.topic)?2:0)+(qStyle(q)===topS?1:0)+(q.t?1:0);
     const by={}; list.forEach(q=>{ by[q.c]=(by[q.c]||0)+1; }); const out=[];
     Object.entries(by).forEach(([c,n])=>{ let pool=Q.filter(q=>String(q.c)===c&&!hid(q)); const got=[];
       while(got.length<n&&pool.length){ const tw=pool.reduce((s,q)=>s+w(q),0); let r=Math.random()*tw, k=0; for(;k<pool.length-1;k++){ r-=w(pool[k]); if(r<=0) break; } got.push(pool[k]); pool.splice(k,1); }
       out.push(...got); });
     if(out.length===list.length) list=shuffle(out); } }catch(_){}
   return _sq.call(this,list,opts); };

 // ===== 📝 after-exam debrief =====
 function debriefDraw(){ const c=$("xDebrief"); if(!c) return; const n=daysTo(examISO()); if(n==null||n>=0){ c.classList.add("hidden"); c.innerHTML=""; return; }
   if(c.dataset.on==="1"&&!c.classList.contains("hidden")) return; c.dataset.on="1"; c.classList.remove("hidden");
   const D=LS.get("ppxDebrief",{})||{}; const topics=new Set(D.topics||[]), styles=new Set(D.styles||[]);
   const P=typeof XTPAT!=="undefined"&&XTPAT?XTPAT.topics.map(t=>t[0]):[];
   const TOP=[...new Set(CH.map(x=>CHN[x]).concat(P,[...new Set(Q.map(q=>q.topic).filter(t=>t&&!/Teacher/.test(t)))].slice(0,14)))];
   const ST2=["🚨 Priority / first action","🔍 Why / mechanism","🧠 Recall a fact","🏥 Client scenarios","☑️ Select all that apply","🔢 Math / dosage","🚫 NOT / EXCEPT wording"];
   const chips=(L,S,k)=>`<div class="xpick">${L.map(t=>`<button class="btn ${S.has(t)?"sel":""}" data-${k}="${esc(t)}" aria-pressed="${S.has(t)}">${esc(t)}</button>`).join("")}</div>`;
   c.innerHTML=`<div class="big">📝 How did the exam go?</div><p class="muted">Two minutes now makes your next arcade smarter. Tap what showed up. Then copy the code and give it to Claude when you build your next arcade.</p>
    <p class="xgrp">Which topics showed up a lot?</p>${chips(TOP,topics,"xt")}
    <p class="xgrp">Which question styles?</p>${chips(ST2,styles,"xs")}
    <p class="xgrp">What felt unprepared?</p><textarea id="xDbU" rows="3" style="width:100%" placeholder="e.g. lots of lab values, drug classes I skipped">${esc(D.unprepared||"")}</textarea>
    <p class="xgrp">Score <span class="muted">(only if you want to share it)</span></p><input id="xDbS" inputmode="numeric" maxlength="12" placeholder="e.g. 84%" value="${esc(D.score||"")}">
    <div class="row" style="margin-top:10px"><button class="btn primary" id="xDbSave">💾 Save</button><button class="btn" id="xDbCopy">📋 Copy debrief code</button></div><div id="xDbMsg" class="muted" style="margin-top:6px;word-break:break-all"></div>`;
   c.querySelectorAll(".xpick").forEach(p=>p.addEventListener("click",e=>{ const b=e.target.closest("button"); if(!b) return; const on2=!b.classList.contains("sel"); b.classList.toggle("sel",on2); b.setAttribute("aria-pressed",on2); }));
   const read=()=>({v:1,subject:typeof ARCADE_SUBJECT!=="undefined"?ARCADE_SUBJECT:"",exam:examISO(),topics:[...c.querySelectorAll("button[data-xt].sel")].map(b=>b.dataset.xt),styles:[...c.querySelectorAll("button[data-xs].sel")].map(b=>b.dataset.xs),unprepared:$("xDbU").value.trim().slice(0,600),score:$("xDbS").value.trim(),saved:iso(new Date())});
   $("xDbSave").onclick=()=>{ LS.set("ppxDebrief",read()); $("xDbMsg").textContent="✅ Saved (it syncs with your progress)."; };
   $("xDbCopy").onclick=async()=>{ const d=read(); LS.set("ppxDebrief",d); const code="STUDYDEBRIEF-"+btoa(unescape(encodeURIComponent(JSON.stringify(d))));
     try{ await navigator.clipboard.writeText(code); $("xDbMsg").textContent="✅ Copied! Paste it to Claude with your next course's files. "+code; }catch(_){ $("xDbMsg").textContent="Select and copy this code: "+code; } }; }
 debriefDraw();

 // ===== ⚔️ quiz battle (live rooms; hidden unless the page can join one) =====
 (async()=>{ const c=$("xBattle"); if(!c) return; let room=null; try{ if(window.claude&&claude.use) room=await claude.use("room"); }catch(_){}
   if(!room||typeof room.join!=="function"){ c.remove(); return; }
   const QS=12, SEC=20; let R=null, me={n:"",s:0,host:false}, un=null, iv=null, ans={};
   const seedOf=s=>{ let h=2166136261; for(const ch of s){ h^=ch.charCodeAt(0); h=Math.imul(h,16777619); } return h>>>0; };
   const rng=seed=>()=>{ seed=(seed+0x6D2B79F5)|0; let t=Math.imul(seed^seed>>>15,1|seed); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; };
   const pick=code=>{ const r=rng(seedOf(code)); const L=Q.slice().sort((a,b)=>(a.q<b.q?-1:1)); for(let i=L.length-1;i>0;i--){ const j=Math.floor(r()*(i+1)); [L[i],L[j]]=[L[j],L[i]]; } return L.slice(0,QS).map(q=>({q,order:[0,1,2,3].map(x=>[x,r()]).sort((a,b)=>a[1]-b[1]).map(x=>x[0])})); };
   c.classList.remove("hidden");
   const lobby=()=>{ c.innerHTML=`<div class="big">⚔️ Quiz battle</div><p class="muted">Same ${QS} questions, same time, with friends who have this arcade open. Scores show by first name. Nothing here touches your Weak Spots.</p>
     <div class="row"><input id="xBn" maxlength="16" placeholder="Your first name" style="flex:1;min-width:140px"></div>
     <div class="row" style="margin-top:6px"><button class="btn primary" id="xBnew">🆕 Start a room</button><input id="xBc" maxlength="6" placeholder="Room code" style="width:120px;text-transform:uppercase"><button class="btn" id="xBjoin">Join</button></div><div id="xBmsg" class="muted" style="margin-top:6px"></div>`;
     $("xBn").value=me.n; $("xBnew").onclick=()=>enter(Math.random().toString(36).slice(2,8).toUpperCase(),true); $("xBjoin").onclick=()=>{ const v=$("xBc").value.trim().toUpperCase().replace(/[^A-Z0-9]/g,""); if(v.length<4){ $("xBmsg").textContent="Type the room code your friend shared."; return; } enter(v,false); }; };
   const peersQB=()=>R?R.room.peers().filter(p=>p.presence&&p.presence.qb):[];
   const hostP=()=>peersQB().find(p=>p.presence.qb.host);
   async function enter(code,host){ me.n=($("xBn").value||"").trim().slice(0,16); if(!me.n){ $("xBmsg").textContent="Add your first name so friends know who's who."; return; }
     try{ const nr=await room.join("qb-"+code.toLowerCase()); R={room:nr,code,list:pick(code)}; me={n:me.n,s:0,host,i:-1}; ans={};
       await nr.presence({qb:{n:me.n,s:0,host,start:null}}); un=nr.onPeers(draw); iv=setInterval(draw,500); draw(); }catch(_){ $("xBmsg").textContent="Couldn't open the room. Try again in a moment."; } }
   async function leave(){ clearInterval(iv); if(un) un(); try{ await R.room.leave(); }catch(_){} R=null; lobby(); }
   function board(){ return `<p class="xgrp">🏆 Scoreboard</p><ol>${peersQB().slice().sort((a,b)=>(+b.presence.qb.s||0)-(+a.presence.qb.s||0)).map(p=>`<li>${esc(String(p.presence.qb.n||"?").slice(0,16))}${p.isMe&&p.sameTab?" (you)":""} · ${+p.presence.qb.s||0}</li>`).join("")}</ol>`; }
   function draw(){ if(!R) return; const h=hostP(); const start=h&&+h.presence.qb.start;
     if(!start){ c.innerHTML=`<div class="big">⚔️ Room <span class="kbd">${esc(R.code)}</span></div><p class="muted">Share the code. ${me.host?"Start when everyone's in.":"Waiting for the host to start…"}</p>${board()}<div class="row">${me.host?'<button class="btn primary" id="xBgo">▶ Start battle</button>':""}<button class="btn" id="xBleave">Leave</button></div>`;
       if($("xBgo")) $("xBgo").onclick=()=>R.room.presence({qb:{n:me.n,s:me.s,host:true,start:Date.now()+3000}}); $("xBleave").onclick=leave; return; }
     const i=Math.floor((Date.now()-start)/(SEC*1000));
     if(Date.now()<start){ c.innerHTML=`<div class="big">⚔️ Get ready… ${Math.ceil((start-Date.now())/1000)}</div>${board()}`; return; }
     if(i>=R.list.length){ clearInterval(iv); iv=null; c.innerHTML=`<div class="big">⚔️ Battle over!</div><p>You scored <b>${me.s}</b>.</p>${board()}<div class="row"><button class="btn" id="xBleave">Leave room</button></div>`; $("xBleave").onclick=leave; return; }
     if(me.i===i&&c.querySelector(".bq")){ const l=c.querySelector(".bleft"); if(l) l.textContent=Math.max(0,Math.ceil((start+(i+1)*SEC*1000-Date.now())/1000)); const sb=c.querySelector(".bboard"); if(sb) sb.innerHTML=board(); return; }
     me.i=i; const it=R.list[i];
     c.innerHTML=`<div class="row" style="justify-content:space-between"><b>⚔️ Q ${i+1}/${R.list.length}</b><span class="muted">⏱ <span class="bleft">${SEC}</span> s</span></div><div class="bq">${it.q.q}</div>${it.order.map((oi,k)=>`<button class="btn bopt" data-k="${k}">${k+1}. ${it.q.o[oi]}</button>`).join("")}<div class="bboard">${board()}</div>`;
     c.querySelectorAll(".bopt").forEach(b=>b.onclick=()=>{ if(ans[i]!=null) return; const k=+b.dataset.k; ans[i]=k; const ok=it.order[k]===0; if(ok){ me.s+=10+Math.max(0,Math.ceil((start+(i+1)*SEC*1000-Date.now())/2000)); }
       c.querySelectorAll(".bopt").forEach((x,j)=>{ x.disabled=true; if(it.order[j]===0) x.classList.add("ok"); else if(j===k) x.classList.add("no"); });
       R.room.presence({qb:{n:me.n,s:me.s,host:me.host,start:me.host?start:null}}).catch(()=>{}); }); }
   lobby(); })();

 // ===== hooks =====
 LT.hooks.push(()=>{ vtHook(); nzHook(); budHook(); });
 vtHook(); nzHook(); budHook();
 window.__xx={noise:()=>nzKind,buddy:()=>bud,streak,countDraw,debriefDraw,tabsApply};
})();
'''
