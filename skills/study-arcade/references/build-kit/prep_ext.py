import json, os
import os; D = os.path.join(os.environ.get('ARCADE_WORK', os.getcwd()), 'build') + '/'
TR = json.load(open(D+'TRAPS.json')) if os.path.exists(D+'TRAPS.json') else {"traps": [], "questions": []}
CHEAT = json.load(open(D+'CHEAT.json')) if os.path.exists(D+'CHEAT.json') else {}
TRQ = [dict(q, trap=1) for q in TR.get('questions', []) if len(q.get('o', [])) == 4]
from sysdef import CHN, ORDER

DATA = 'const TRQ=' + json.dumps(TRQ, ensure_ascii=False) + ';\n'

NAV = ('  <button data-t="weak">🎯 Weak Spots</button>\n'
       '  <button data-t="mock">🧘 Mock Exam</button>\n'
       '  <button data-t="trap">⚠️ Trap Sheet</button>\n'
       '  <button data-t="cheat">🌙 Cheat Sheet</button>\n')

STRATEGY = '''<div class="card strat"><div class="big">🧠 How to attack a question</div>
<ol>
<li><b>Read the last sentence first.</b> What are they really asking: FIRST? MOST concerning? EXCEPT? WHY?</li>
<li><b>Circle the key clue</b> in the stem: a lab, a symptom, a timing ("2 weeks after strep", "after eating").</li>
<li><b>Name the problem in your head</b> before you look at the options.</li>
<li><b>Priority questions:</b> <b>ABCs</b> (airway → breathing → circulation) · <b>unstable before stable</b> · <b>acute before chronic</b> · <b>actual before potential</b> · physical needs before feelings · assess first, unless it's an emergency.</li>
<li><b>🔍 "Why" questions:</b> pick the <b>cause → effect chain</b>, and double-check the direction (↑ vs ↓).</li>
<li><b>Cross out</b> options with <i>always/never</i>, options that delay care, and two options that say the same thing.</li>
<li><b>Stuck?</b> Flag it, breathe in 4, hold 4, out 4, and come back. Your first answer is usually right unless you find a real reason to change it.</li>
</ol></div>'''

def trap_html():
    out = []
    for c in ORDER:
        ts = [t for t in TR.get('traps', []) if t.get('c') == c]
        if not ts: continue
        out.append(f'<h2 class="chh"><span class="chip ch{c}">{CHN[c]}</span> <span class="muted">({len(ts)} traps)</span></h2>')
        for t in ts:
            out.append(f'<div class="card trapcard"><div class="muted" style="font-size:.85rem">{t.get("topic","")}</div>'
                       f'<div>🪤 <b>Trap:</b> {t["trap"]}</div><div class="trapans">✅ <b>Pick:</b> {t["answer"]}</div>'
                       f'<div class="muted">{t.get("why","")}</div></div>')
    return '\n'.join(out)

def cheat_html():
    out = []
    for c in ORDER:
        h = CHEAT.get(str(c))
        if not h: continue
        out.append(f'<div class="card cheatcard" id="cheat{c}"><div class="row" style="justify-content:space-between;align-items:center">'
                   f'<h2 class="chh" style="margin:0"><span class="chip ch{c}">{CHN[c]}</span></h2>'
                   f'<button class="btn noprint" data-print="{c}">🖨️ Print this page</button></div><div class="cheatbody">{h}</div></div>')
    return '\n'.join(out)

SECTION = f'''<section id="weak" class="hidden">
  <div class="card"><h2 class="chh">🎯 My Weak Spots</h2>
  <p class="muted">Every question you miss, in <b>any</b> tab, lands here automatically. Get it right <b>twice in a row</b> and it graduates out. Drill these and you're fixing exactly what you don't know yet.</p>
  <div id="weakSum"></div><div id="weakSetup"></div><div id="weakArea"></div></div>
</section>
<section id="mock" class="hidden">
  <div class="card" id="mockSetup"><h2 class="chh">🧘 Mock Exam</h2>
  <p>A full-length practice exam split across units like your blueprint, drawn from everything: your teacher's questions, your slides, Nurse Challenge and traps. Feels like the real thing: <b>no answers shown until you submit</b>, you can <b>go back</b>, and you can <b>🚩 flag</b> questions to revisit.</p>
  <p><b>Anxiety mode:</b> a 1-minute breathing reset before you start and another at the halfway point (you can skip them). Misses go straight to 🎯 Weak Spots.</p>
  <div class="row" id="mockTime"><span class="muted">Time:</span><button class="btn" data-m="90">90 min</button><button class="btn sel" data-m="120">120 min</button><button class="btn" data-m="150">150 min</button><button class="btn" data-m="0">No timer</button></div>
  <div class="row"><label class="muted"><input type="checkbox" id="mockBreath" checked> Breathing resets</label></div>
  <details class="tcat" id="mockPlan" style="margin-top:10px"><summary><b>📋 Choose chapters &amp; question counts</b> <span class="tcnt" id="mpSum"></span><div class="muted" style="font-size:.82rem;font-weight:400">Default = your exam blueprint. Pick chapters and set how many questions each, or a percentage of a total.</div></summary>
    <div class="row" id="mpMode" style="margin-top:8px"><button class="btn sel" data-v="bp">🎯 Blueprint</button><button class="btn" data-v="n">🔢 Questions each</button><button class="btn" data-v="pct">％ Percentage</button></div>
    <div class="row" id="mpTotalRow" style="margin-top:8px;display:none"><label>Total questions <input type="number" id="mpTotal" min="1" max="500" value="100" inputmode="numeric" style="width:90px;padding:6px;border-radius:8px;border:1px solid #555;background:var(--bg);color:var(--ink)"></label><button class="btn" id="mpEven">Split evenly</button></div>
    <div id="mpRows" style="margin-top:8px"></div>
    <div class="row" style="margin-top:6px"><button class="btn" id="mpAll">✅ All chapters</button><button class="btn" id="mpNone">⬜ None</button><button class="btn" id="mpReset">↺ Back to blueprint</button></div>
    <p class="muted" id="mpNote" style="margin:6px 0 0"></p>
  </details>
  <div class="row" style="margin-top:8px"><button class="btn primary" id="mockGo">▶ Start Mock Exam</button></div>
  <div id="mockHist" class="muted" style="margin-top:8px"></div></div>
  <div id="mockArea"></div>
</section>
<section id="trap" class="hidden">
  <div class="card"><h2 class="chh">⚠️ Trap Sheet</h2>
  <p class="muted">Every spot where your slides, your teacher's lecture and the answer key don't agree, or a slide has a typo. These are the questions most likely to trick you. Read the <b>✅ Pick</b> line, then take the quiz: the wrong answers are the tempting traps.</p>
  <div class="row" id="trapGo"><button class="btn primary" data-c="all">⚠️ Trap Quiz: all ({len(TRQ)})</button>''' + ''.join(
    f'<button class="btn" data-c="{c}">{CHN[c]} ({sum(1 for q in TRQ if q["c"]==c)})</button>' for c in ORDER if any(q["c"]==c for q in TRQ)) + f'''</div>
  <div id="trapArea"></div></div>
  <div id="trapList">{trap_html()}</div>
</section>
<section id="cheat" class="hidden">
  <div class="card noprint"><h2 class="chh">🌙 Night-Before Cheat Sheet</h2>
  <p class="muted">One card per unit, only the highest-yield facts, mnemonics and traps. Skim it the night before and the morning of the exam instead of rereading all your notes. <b>No new material on exam morning!</b></p>
  <div class="row"><button class="btn primary" data-print="all">🖨️ Print all 11</button></div>
  <p class="muted" id="printMsg"></p></div>
  {cheat_html()}
</section>
'''

CSS = r'''
.trapcard{border-left:5px solid #ff8a65;padding:10px 12px}
.trapans{margin:4px 0;color:#69f0ae}
.strat ol{margin:6px 0 0 18px;padding:0}.strat li{margin:4px 0}
.hintbox{background:#2a2a50;border-left:4px solid #ffd54f;border-radius:8px;padding:8px 10px;margin-top:8px;font-size:.92rem}
.mnav{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin:8px 0}
.mnav button{padding:6px 0;font-size:.75rem;border-radius:6px;background:#2a2a40;border:1px solid #444;color:inherit;cursor:pointer}
.mnav button.ans{background:#3f6fb5}.mnav button.flg{background:#ffb74d;color:#222}.mnav button.cur{outline:2px solid #ffd54f}
.mopt{display:block;width:100%;text-align:left;margin:6px 0;padding:12px;border-radius:10px;border:2px solid #444;background:#1b1b3a;color:inherit;cursor:pointer;font-size:1rem}
.mopt.picked{border-color:#ffd54f;background:#3a3410}
.breath{position:fixed;inset:0;z-index:80;background:#0b0b1eee;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:20px}
.bcirc{width:160px;height:160px;border-radius:50%;background:radial-gradient(#69f0ae55,#69f0ae22);border:3px solid #69f0ae;transition:transform 4s ease-in-out;margin:24px}
.cheatbody{font-size:.92rem}.cheatbody h4{margin:10px 0 4px;color:var(--accent)}.cheatbody ul{margin:2px 0 6px 18px;padding:0}.cheatbody table{border-collapse:collapse;width:100%;font-size:.85rem;margin:4px 0}.cheatbody td,.cheatbody th{border:1px solid #3a3a60;padding:3px 6px;text-align:left;vertical-align:top}
@media print{
 body.printing *{visibility:hidden !important}
 body.printing .printme, body.printing .printme *{visibility:visible !important}
 body.printing .printme{position:absolute;left:0;top:0;width:100%}
 body.printing .printme .cheatcard{page-break-after:always;background:#fff !important;color:#000 !important;border:none;box-shadow:none}
 body.printing .printme *{color:#000 !important;background:transparent !important}
 body.printing .noprint{display:none !important}
 .tbar,#ftimer{display:none !important}
}
'''

JS = r'''
// ================= WEAK SPOTS =================
const WK="ppWeakFinal"; let WEAK={}; try{WEAK=JSON.parse(localStorage.getItem(WK)||"{}");}catch(_){}
const wSave=()=>{try{localStorage.setItem(WK,JSON.stringify(WEAK));}catch(_){}};
const qkey=q=>(q.q||"").replace(/<[^>]+>/g,"").slice(0,140);
const ALLQ=()=>[].concat(Q,typeof NCX!=="undefined"?NCX:[],typeof SNQZ!=="undefined"?SNQZ:[],typeof SNQ!=="undefined"?SNQ:[],typeof CPQ!=="undefined"?CPQ:[],TRQ);
let QMAP=null; const qmap=()=>{ if(!QMAP){QMAP={}; ALLQ().forEach(q=>{QMAP[qkey(q)]=q;});} return QMAP; };
function wRecord(q,ok){ const k=qkey(q); if(!k) return;
  if(!ok){ WEAK[k]={c:q.c,topic:q.topic||"",n:0,miss:(WEAK[k]?WEAK[k].miss:0)+1}; }
  else if(WEAK[k]){ WEAK[k].n++; if(WEAK[k].n>=2){ delete WEAK[k]; S.xp+=5; } }
  wSave(); wBadge(); }
function wBadge(){ const b=document.querySelector('#nav button[data-t="weak"]'); if(b){ const n=Object.keys(WEAK).length; b.textContent="🎯 Weak Spots"+(n?` (${n})`:""); } }
const _answer=answer; answer=function(k){ const z=quiz; const already=z&&z.answered; _answer(k); if(!already&&z){ const it=z.list[z.i]; wRecord(it.q,it.order[k]===0); } };
function wList(c){ const m=qmap(); return Object.keys(WEAK).filter(k=>m[k]&&(c==="all"||WEAK[k].c==c)).map(k=>m[k]); }
function wDraw(){ const all=wList("all"); const byC={}, byT={};
  all.forEach(q=>{ byC[q.c]=(byC[q.c]||0)+1; const t=q.topic||"Other"; byT[t]=(byT[t]||0)+1; });
  const topT=Object.entries(byT).sort((a,b)=>b[1]-a[1]).slice(0,8);
  $("weakSum").innerHTML=all.length?`<div class="big">${all.length} question${all.length>1?"s":""} to fix</div>
   <div class="row">`+CH.filter(c=>byC[c]).map(c=>`<span class="chip ch${c}">${CHN[c]}: ${byC[c]}</span>`).join("")+`</div>
   ${topT.length?`<p class="muted" style="margin:8px 0 4px">Weakest topics:</p><div class="row">`+topT.map(([t,n])=>`<span class="chip" style="background:#444;color:#fff">${t} · ${n}</span>`).join("")+`</div>`:""}`
   :`<div class="big">✨ No weak spots yet!</div><p class="muted">Do a ⚡ Sprint, 📝 Practice Exam or 🧘 Mock Exam. Anything you miss shows up here.</p>`;
  $("weakSetup").innerHTML=all.length?`<div class="row" style="margin-top:10px"><button class="btn primary" data-c="all">🎯 Drill all (${all.length})</button>`+CH.filter(c=>byC[c]).map(c=>`<button class="btn" data-c="${c}">${CHN[c]} (${byC[c]})</button>`).join("")+`<button class="btn" id="wClear">🧹 Clear list</button></div>`:"";
  wBadge(); }
$("weakSetup").onclick=e=>{ const b=e.target.closest("button"); if(!b) return;
  if(b.id==="wClear"){ b.textContent="Tap again to clear"; if(b.dataset.ok){ WEAK={}; wSave(); wDraw(); } b.dataset.ok=1; return; }
  const L=wList(b.dataset.c); if(!L.length) return; startQuiz(shuffle(L.slice()),{mode:"learn",area:"weakArea",title:"🎯 Weak Spots"+(b.dataset.c==="all"?"":" · "+CHN[b.dataset.c]),kind:"weak",setup:"weakSetup"}); };
document.querySelector('#nav').addEventListener("click",e=>{ const b=e.target.closest('button[data-t="weak"]'); if(b&&!(quiz&&quiz.area==="weakArea"&&$("weakArea").innerHTML)) wDraw(); });
wDraw();

// ================= STRATEGY HINTS =================
const HINTRE=/FIRST|priority|PRIORITY|most concerning|greatest risk|highest risk|most important|immediately|report|best indicates|most likely|expect/i;
const STRAT_CLIN="🩺 <b>Clinical:</b> 1) What's the question asking (FIRST? MOST?) 2) Circle the key clue 3) Name the problem 4) <b>ABCs</b> → unstable before stable → acute before chronic → assess before act (unless emergency) 5) Cross out always/never and anything that delays care.";
const STRAT_PATHO="🔍 <b>Why question:</b> name what's broken → follow it one step at a time (cause → effect) → pick the option with the right chain AND the right direction (↑ vs ↓). Ignore true facts that don't explain THIS finding.";
const _renderQ=renderQ; renderQ=function(){ _renderQ(); const it=quiz.list[quiz.i]; const q=it.q;
  const isC=q.cp==="clinical"||(!q.cp&&HINTRE.test(q.q)), isP=q.cp==="patho"||/^why |what (causes|explains)|which mechanism|best explains/i.test(q.q);
  if(!(isC||isP)) return; const fb=$("fb"); if(!fb) return;
  fb.insertAdjacentHTML("beforebegin",`<div class="row" style="margin-top:6px"><button class="btn" id="hintBtn" style="padding:5px 10px;font-size:.85rem">🧠 Strategy hint</button></div><div id="hintBox"></div>`);
  $("hintBtn").onclick=()=>{ $("hintBox").innerHTML=`<div class="hintbox">${isP&&!isC?STRAT_PATHO:STRAT_CLIN}</div>`; $("hintBtn").remove(); }; };
// strategy card in Nurse Challenge + Practice Exam
(()=>{ const card=`__STRATEGY__`; const a=$("cpqSetup"); if(a) a.insertAdjacentHTML("beforebegin",card); const t=$("testSetup"); if(t) t.insertAdjacentHTML("afterend",card.replace('class="card strat"','class="card strat" style="margin-top:10px"')); })();

// ================= TRAP QUIZ =================
$("trapGo").onclick=e=>{ const b=e.target.closest("button"); if(!b) return; const L=b.dataset.c==="all"?TRQ:TRQ.filter(q=>q.c==+b.dataset.c); if(!L.length) return;
  startQuiz(shuffle(L.slice()),{mode:"learn",area:"trapArea",title:"⚠️ Trap Quiz"+(b.dataset.c==="all"?"":" · "+CHN[b.dataset.c]),kind:"trap",setup:"trapGo"}); };

// ================= CHEAT SHEET PRINT =================
document.addEventListener("click",e=>{ const b=e.target.closest("button[data-print]"); if(!b) return;
  document.querySelectorAll(".printme").forEach(x=>x.classList.remove("printme"));
  const tgt=b.dataset.print==="all"?$("cheat"):$("cheat"+b.dataset.print); tgt.classList.add("printme"); document.body.classList.add("printing");
  try{ window.print(); }catch(_){ }
  setTimeout(()=>{ document.body.classList.remove("printing"); },500);
  $("printMsg").textContent="If no print window opened, open this page in its own browser tab (or download it) and print from there."; });

// ================= MOCK EXAM =================
const MH="ppMockFinal"; let MOCKH=[]; try{MOCKH=JSON.parse(localStorage.getItem(MH)||"[]");}catch(_){}
let mock=null, mockMin=120, mockInt=null;
function mHist(){ $("mockHist").innerHTML=MOCKH.length?"Past mock scores: "+MOCKH.slice(-5).map(h=>`<b>${h.p}%</b> <span class="muted">(${h.d})</span>`).join(" · "):""; }
mHist();
$("mockTime").onclick=e=>{const b=e.target.closest("button"); if(!b) return; mockMin=+b.dataset.m; [...$("mockTime").querySelectorAll("button")].forEach(x=>x.classList.toggle("sel",x===b));};
function mPool(){ const seen=new Set(); return Q.concat(TRQ).filter(q=>{const k=qkey(q); if(seen.has(k)) return false; seen.add(k); return true;}); }
let MP={mode:"bp",on:{},n:{},pct:{},total:100};
function mPlan(){ if(MP.mode==="bp") return ORDER_EX.slice();
  const ids=CH.filter(c=>MP.on[c]!==false);
  if(MP.mode==="n") return ids.map(c=>[c,Math.max(0,+MP.n[c]||0)]);
  const tot=Math.max(1,+MP.total||0), sum=ids.reduce((s,c)=>s+(+MP.pct[c]||0),0)||1;
  let out=ids.map(c=>[c,Math.floor(tot*(+MP.pct[c]||0)/sum)]); let left=tot-out.reduce((s,x)=>s+x[1],0);
  for(let k=0;left>0&&out.length;k=(k+1)%out.length){ if(+MP.pct[out[k][0]]>0){ out[k][1]++; left--; } else if(out.every(x=>!(+MP.pct[x[0]]>0))) break; }
  return out; }
function mPick(){ const pool=mPool(); const take=(c,n)=>shuffle(pool.filter(q=>q.c===c)).slice(0,n);
  return shuffle([].concat(...mPlan().map(([c,n])=>take(c,n)))).map(q=>({q,order:shuffle([0,1,2,3]),pick:null,flag:false})); }
function breathe(msg,done){ const d=document.createElement("div"); d.className="breath";
  d.innerHTML=`<div class="big">${msg}</div><div class="bcirc" id="bc"></div><div class="big" id="bt">Breathe in…</div><p class="muted">Box breathing: in 4 · hold 4 · out 4 · hold 4</p><button class="btn" id="bskip">Skip ▶</button>`;
  document.body.appendChild(d); let step=0, rounds=0; const words=["Breathe in…","Hold…","Breathe out…","Hold…"];
  const tick=()=>{ $("bt").textContent=words[step%4]; $("bc").style.transform=step%4===0?"scale(1.35)":step%4===2?"scale(0.8)":$("bc").style.transform; step++; if(step%4===0) rounds++; if(rounds>=4) end(); };
  const iv=setInterval(tick,4000); tick(); function end(){ clearInterval(iv); d.remove(); done&&done(); } $("bskip").onclick=end; }
(()=>{ const pool=mPool(), avail=c=>pool.filter(q=>q.c===c).length, bp=Object.fromEntries(ORDER_EX);
  CH.forEach(c=>{ MP.n[c]=bp[c]||0; MP.pct[c]=bp[c]||0; });
  const inp=(id,c,v,max)=>`<input type="number" min="0" ${max?`max="${max}"`:""} data-${id}="${c}" value="${v}" inputmode="numeric" style="width:62px;padding:5px;border-radius:8px;border:1px solid #555;background:var(--bg);color:var(--ink)">`;
  function draw(){ const m=MP.mode; $("mpTotalRow").style.display=m==="pct"?"flex":"none";
    $("mpRows").innerHTML=m==="bp"?`<div class="muted">${ORDER_EX.map(([c,n])=>`${chip(c)} ${n}`).join(" · ")}</div>`:
      `<div style="overflow-x:auto"><table style="font-size:.88rem"><tr><th></th><th>Chapter</th><th>${m==="n"?"Questions":"%"}</th><th class="muted">Have</th></tr>`+CH.map(c=>`<tr><td><input type="checkbox" data-on="${c}" ${MP.on[c]!==false?"checked":""} style="width:20px;height:20px"></td><td>${chip(c)}</td><td>${m==="n"?inp("n",c,MP.n[c],avail(c)):inp("pct",c,MP.pct[c],100)}</td><td class="muted">${avail(c)}</td></tr>`).join("")+`</table></div>`;
    [...$("mpMode").children].forEach(b=>b.classList.toggle("sel",b.dataset.v===m)); note(); }
  function note(){ const plan=mPlan(), tot=plan.reduce((s,x)=>s+x[1],0); const short=plan.filter(([c,n])=>n>avail(c));
    $("mpSum").textContent=MP.mode==="bp"?"":tot+" Qs"; $("mockGo").disabled=!tot;
    $("mpNote").innerHTML=(tot?`<b>${tot} questions</b>: `+plan.filter(x=>x[1]).map(([c,n])=>`${CHN[c]} ${Math.min(n,avail(c))}`).join(" · "):"⚠️ Pick at least one chapter with questions.")+(short.length?`<br>⚠️ Not enough questions for ${short.map(([c])=>CHN[c]).join(", ")}, so you'll get all that exist.`:""); }
  $("mpMode").onclick=e=>{ const b=e.target.closest("button"); if(!b) return; MP.mode=b.dataset.v; draw(); };
  $("mpRows").addEventListener("input",e=>{ const t=e.target; if(t.dataset.n) MP.n[t.dataset.n]=+t.value; if(t.dataset.pct) MP.pct[t.dataset.pct]=+t.value; note(); });
  $("mpRows").addEventListener("change",e=>{ const t=e.target; if(t.dataset.on){ MP.on[t.dataset.on]=t.checked; note(); } });
  $("mpTotal").oninput=e=>{ MP.total=+e.target.value; note(); };
  $("mpEven").onclick=()=>{ CH.forEach(c=>{ if(MP.on[c]!==false) MP.pct[c]=1; }); draw(); };
  $("mpAll").onclick=()=>{ CH.forEach(c=>MP.on[c]=true); if(MP.mode==="bp") MP.mode="n"; draw(); };
  $("mpNone").onclick=()=>{ CH.forEach(c=>MP.on[c]=false); if(MP.mode==="bp") MP.mode="n"; draw(); };
  $("mpReset").onclick=()=>{ MP={mode:"bp",on:{},n:{...bp},pct:{...bp},total:ORDER_EX.reduce((s,x)=>s+x[1],0)}; $("mpTotal").value=MP.total; draw(); };
  MP.total=ORDER_EX.reduce((s,x)=>s+x[1],0); $("mpTotal").value=MP.total; draw(); })();
$("mockGo").onclick=()=>{ const go=()=>{ mock={list:mPick(),i:0,left:mockMin*60,half:false,start:Date.now()}; $("mockSetup").classList.add("hidden");
    clearInterval(mockInt); if(mockMin) mockInt=setInterval(()=>{ mock.left--; const t=$("mTmr"); if(t) t.textContent=fmt(mock.left); if(mock.left<=0){ clearInterval(mockInt); mSubmit(true);} },1000); mRender(); };
  if($("mockBreath").checked) breathe("🧘 Let's settle in first. You've studied for this.",go); else go(); };
function mRender(){ const z=mock, it=z.list[z.i], A=$("mockArea");
  if(!z.half&&z.i===Math.floor(z.list.length/2)&&$("mockBreath").checked){ z.half=true; breathe("⏸️ Halfway there! Quick reset.",null); }
  const nAns=z.list.filter(x=>x.pick!==null).length, nFl=z.list.filter(x=>x.flag).length;
  A.innerHTML=`<div class="card"><div class="row" style="justify-content:space-between;align-items:center"><b>🧘 Mock Exam · Q ${z.i+1}/${z.list.length}</b><span>${mockMin?`⏱ <b id="mTmr">${fmt(z.left)}</b>`:""}</span></div>
   <div class="muted">Answered ${nAns}/${z.list.length} · 🚩 ${nFl} flagged</div>
   <div class="q" style="margin-top:10px">${it.q.q}</div>
   <div id="mOpts">${it.order.map((oi,k)=>`<button class="mopt ${it.pick===oi?"picked":""}" data-k="${k}"><span class="k">${k+1}</span> ${it.q.o[oi]}</button>`).join("")}</div>
   <div class="row" style="justify-content:space-between;margin-top:10px"><button class="btn" id="mPrev">← Back</button><button class="btn" id="mFlag">${it.flag?"🚩 Unflag":"🚩 Flag"}</button><button class="btn primary" id="mNext">${z.i<z.list.length-1?"Next →":"Review & submit"}</button></div>
   <div class="mnav" id="mNav">${z.list.map((x,j)=>`<button class="${x.pick!==null?"ans":""} ${x.flag?"flg":""} ${j===z.i?"cur":""}" data-j="${j}">${j+1}</button>`).join("")}</div>
   <div class="row" style="justify-content:flex-end"><button class="btn" id="mSubmit">✅ Submit exam</button></div><div id="mConfirm"></div></div>`;
  $("mOpts").onclick=e=>{const b=e.target.closest(".mopt"); if(b){ it.pick=it.order[+b.dataset.k]; mRender(); }};
  $("mPrev").onclick=()=>{ if(z.i>0){z.i--; mRender();} };
  $("mNext").onclick=()=>{ if(z.i<z.list.length-1){z.i++; mRender();} else $("mSubmit").click(); };
  $("mFlag").onclick=()=>{ it.flag=!it.flag; mRender(); };
  $("mNav").onclick=e=>{const b=e.target.closest("button"); if(b){ z.i=+b.dataset.j; mRender(); }};
  $("mSubmit").onclick=()=>{ const un=z.list.filter(x=>x.pick===null).length; $("mConfirm").innerHTML=`<div class="hintbox">${un?`<b>${un} unanswered</b> and `:""}${nFl} flagged. Submit for real? <button class="btn primary" id="mYes">Yes, submit</button> <button class="btn" id="mNo">Keep going</button></div>`;
    $("mYes").onclick=()=>mSubmit(false); $("mNo").onclick=()=>{$("mConfirm").innerHTML="";}; };
}
function mSubmit(timeUp){ clearInterval(mockInt); const z=mock; let right=0; const byC={}, byT={};
  z.list.forEach(x=>{ const ok=x.pick===0; if(ok) right++; byC[x.q.c]=byC[x.q.c]||[0,0]; byC[x.q.c][1]++; if(ok) byC[x.q.c][0]++;
    const t=x.q.topic||"Other"; byT[t]=byT[t]||[0,0]; byT[t][1]++; if(ok) byT[t][0]++; wRecord(x.q,ok); });
  const p=Math.round(right/z.list.length*100); S.xp+=right*2; save(); hud();
  const d=new Date(); MOCKH.push({p,d:(d.getMonth()+1)+"/"+d.getDate()}); try{localStorage.setItem(MH,JSON.stringify(MOCKH));}catch(_){}
  const weakT=Object.entries(byT).filter(([t,v])=>v[0]<v[1]).sort((a,b)=>(a[1][0]/a[1][1])-(b[1][0]/b[1][1])).slice(0,6);
  const msg=p>=85?"🏆 You're ready. Trust your prep.":p>=75?"🔥 Passing territory! Drill your weak spots and you're set.":p>=65?"💪 Close! Focus Monday on the chapters below.":"🌱 Good info for Monday. Every miss is now in 🎯 Weak Spots.";
  $("mockArea").innerHTML=`<div class="card center">${timeUp?'<div class="muted">⏰ Time ran out, auto-submitted</div>':""}<div class="score">${right}/${z.list.length}</div><div class="big">${p}% · ${msg}</div>
   <p class="muted">Took ${Math.round((Date.now()-z.start)/60000)} min</p>
   <div class="row" style="justify-content:center"><button class="btn primary" id="mWeak">🎯 Drill my misses</button><button class="btn" id="mAgain">New mock exam</button></div></div>
   <div class="card"><div class="big">📊 By system</div><table><tr><th>System</th><th>Score</th><th>%</th></tr>${CH.filter(c=>byC[c]).map(c=>`<tr><td>${chip(c)}</td><td>${byC[c][0]}/${byC[c][1]}</td><td>${Math.round(byC[c][0]/byC[c][1]*100)}%</td></tr>`).join("")}</table></div>
   ${weakT.length?`<div class="card"><div class="big">🔎 Topics to review</div><div class="row">${weakT.map(([t,v])=>`<span class="chip" style="background:#444;color:#fff">${t} · ${v[0]}/${v[1]}</span>`).join("")}</div></div>`:""}
   <div class="card"><div class="big">📝 Review</div>${z.list.map((x,j)=>x.pick===0?"":`<div class="review">${chip(x.q.c)} <b>Q${j+1}.</b> ${x.q.q}${x.pick!==null?`<div style="color:var(--bad)">✗ You said: ${x.q.o[x.pick]}</div>`:'<div style="color:var(--bad)">✗ Left blank</div>'}<div style="color:var(--good)">✓ ${x.q.o[0]}</div><div class="muted">${x.q.e||""}</div></div>`).join("")}</div>`;
  $("mWeak").onclick=()=>document.querySelector('#nav button[data-t="weak"]').click();
  $("mAgain").onclick=()=>{ $("mockArea").innerHTML=""; $("mockSetup").classList.remove("hidden"); mHist(); };
  mock=null; window.scrollTo(0,$("mock").offsetTop); }
document.addEventListener("keydown",e=>{ if(activeTab!=="mock"||!mock||document.querySelector(".breath")) return;
  const n=+e.key; if(n>=1&&n<=4){ e.preventDefault(); const b=document.querySelectorAll("#mOpts .mopt")[n-1]; b&&b.click(); }
  else if(e.key==="ArrowRight"){ e.preventDefault(); $("mNext")&&$("mNext").click(); } else if(e.key==="ArrowLeft"){ e.preventDefault(); $("mPrev")&&$("mPrev").click(); }
  else if(e.key==="f"||e.key==="F"){ $("mFlag")&&$("mFlag").click(); } });
'''.replace('__STRATEGY__', STRATEGY.replace('`', "'"))
