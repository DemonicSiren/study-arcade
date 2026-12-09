import json, os, glob
from sysdef import ORDER, CHN
CHAPS = [(1,"Intro to Patho"),(2,"Fluids, Electrolytes & Acid-Base"),(4,"Pain"),(5,"Inflammation & Healing"),(6,"Infection"),(7,"Immunity"),
 (8,"Skin"),(9,"Musculoskeletal"),(10,"Blood"),(11,"Lymphatic"),(12,"Cardiovascular"),(13,"Respiratory"),(14,"Nervous system"),(15,"Eyes & Ears"),
 (16,"Endocrine"),(17,"GI"),(18,"Urinary"),(20,"Cancer"),(21,"Congenital & Genetic"),(23,"Adolescence"),(24,"Aging")]
TD = os.environ.get('TDIR', os.path.join(os.environ.get('ARCADE_WORK', os.getcwd()), 'terms'))
FIN = set()
for c in ORDER:
    p = f'{TD}/T{c}.json'
    if os.path.exists(p):
        for t in json.load(open(p)): FIN.add(t['term'].strip().lower())
T = []; HAVE = []
# Master glossary: <work>/terms/glossary.json (the running list carried between arcades). Chapter files (G{ch}.json, NA/NB/NP.json, SN.json) add on top.
_gp = f'{TD}/glossary.json'
if os.path.exists(_gp):
    _G = json.load(open(_gp))
    for _c, _n in _G.get('cats', {}).items():
        HAVE.append([int(_c) if _c.isdigit() else _c, _n])
    for t in _G.get('terms', []):
        T.append({'c': t['c'], 't': t['t'], 'd': t['d'], 'a': t.get('a', ''), 'f': 1 if (t['t'].lower() in FIN and t['c'] in ORDER) else 0, **({'s': 1} if t.get('s') else {}), **({k: t[k] for k in ('syl', 'parts', 'hl') if t.get(k)})})
EXTRA = [('A','Acronyms','NA'),('B','Nursing basics','NB'),('P','Body positions','NP')]
import glob as _glob, re as _re
_known = dict(CHAPS)
try:
    _known.update({int(k): v for k, v in json.load(open(f'{TD}/glossary.json')).get('cats', {}).items() if k.isdigit()})
except Exception:
    pass
_gids = sorted({int(m.group(1)) for f in _glob.glob(f'{TD}/G*.json') for m in [_re.search(r'G(\d+)\.json$', f)] if m} | {c for c, _ in CHAPS})
for ch, nm in [(c, _known.get(c, f'Chapter {c}')) for c in _gids]:
    p = f'{TD}/G{ch}.json'
    if not os.path.exists(p):
        p2 = f'{TD}/T{ch}.json'   # fallback: final-only list
        if not os.path.exists(p2): continue
        p = p2
    if not any(str(h[0]) == str(ch) for h in HAVE): HAVE.append([ch, nm])
    _have = set((str(x['c']), x['t'].lower()) for x in T)
    for t in json.load(open(p)):
        if (str(ch), (t.get('term') or '').strip().lower()) in _have: continue
        if t.get('term') and t.get('def'):
            k = t['term'].strip()
            T.append({'c': ch, 't': k, 'd': t['def'].strip(), 'a': (t.get('ab') or '').strip(), 'f': 1 if (k.lower() in FIN and ch in ORDER) else 0})
NAV = '  <button data-t="terms">🔤 Terms</button>\n'
SECTION = '''<section id="terms" class="hidden">
  <div class="card" id="termsSetup"><h2 class="chh">🔤 Terms</h2>
    <p class="muted">Your running glossary: every chapter so far, plain-English definitions from your slides. Type to search (term, abbreviation or anything in the definition). Filter by chapter, or tap 🎓 to see only words for this exam. Then quiz yourself.</p>
    <input id="tSearch" type="search" placeholder="🔎 Search terms (e.g. JVD, troponin, Kussmaul)" style="width:100%;padding:10px;border-radius:10px;border:1px solid #444;background:#15152a;color:#fff;font-size:1rem">
    <div class="row" style="margin-top:8px"><button class="btn" id="tFin">🎓 On this exam only</button></div><div class="row" id="tCh" style="margin-top:6px"></div>
    <div class="row" id="tLetters" style="margin-top:6px"></div>
    <div class="row" style="margin-top:8px"><button class="btn primary" id="tQuiz">🧠 Term quiz (shown terms)</button><span class="muted" id="tCount"></span></div>
  </div>
  <div id="termsArea"></div>
  <div id="tList"></div>
</section>
'''
CSS = '''
.term{background:var(--card,#1c1c33);border-radius:12px;padding:10px 12px;margin:8px 0;border-left:4px solid #555}
.term b.tt{font-size:1.05rem}.term .ab{background:#333;border-radius:6px;padding:1px 6px;margin-left:6px;font-size:.8rem}
.term.hit{outline:2px solid #ffd54f}.tLet{padding:4px 8px!important;min-width:32px}
#lkBtn{position:fixed;left:12px;bottom:14px;z-index:60;border-radius:999px;padding:12px 15px;font-size:1.05rem;background:#ffd54f;color:#222;border:0;box-shadow:0 4px 14px #0008;cursor:pointer;font-weight:700}
#lkPop{position:fixed;left:10px;right:10px;bottom:70px;max-width:560px;max-height:65vh;overflow:auto;z-index:61;background:#14142a;border:1px solid #555;border-radius:14px;padding:12px;box-shadow:0 8px 30px #000b}
#lkPop input{width:100%;padding:9px;border-radius:9px;border:1px solid #444;background:#0f0f20;color:#fff;font-size:1rem}
#lkPop .term{background:#1d1d36}
mark{background:#ffd54f;color:#222;border-radius:3px}
'''
for k, nm, f in EXTRA:
    p = f'{TD}/{f}.json'
    if not os.path.exists(p): continue
    if not any(str(h[0]) == k for h in HAVE): HAVE.append([k, nm])
    _have = set((str(x['c']), x['t'].lower()) for x in T)
    for t in json.load(open(p)):
        if (k, (t.get('term') or '').strip().lower()) in _have: continue
        if t.get('term') and t.get('def'): T.append({'c': k, 't': t['term'].strip(), 'd': t['def'].strip(), 'a': (t.get('ab') or '').strip(), 'f': 0})
_snp = f'{TD}/SN.json'
if os.path.exists(_snp):
    _seen = set((str(t['c']), t['t'].lower()) for t in T)
    for t in json.load(open(_snp)):
        k = (str(t['c']), t['term'].strip().lower())
        if k in _seen or not t.get('def'): continue
        c = t['c'] if isinstance(t['c'], str) else int(t['c'])
        if not any(str(h[0]) == str(c) for h in HAVE): continue
        T.append({'c': c, 't': t['term'].strip(), 'd': t['def'].strip(), 'a': (t.get('ab') or '').strip(), 'f': 1 if (t['term'].strip().lower() in FIN) else 0, 's': 1}); _seen.add(k)
NEWB = json.load(open(f'{TD}/NEW.json')) if os.path.exists(f'{TD}/NEW.json') else {'label':'','cats':[],'terms':[]}
_nt = set(x.lower() for x in NEWB.get('terms', []))
for t in T:
    if not t.get('s') and (str(t['c']) in NEWB.get('cats', []) or t['t'].lower() in _nt): t['n'] = 1
DATA = 'const TNEW=' + json.dumps(NEWB.get('label',''), ensure_ascii=False) + ';\nconst TCH=' + json.dumps(HAVE, ensure_ascii=False) + ';\nconst TERMS=' + json.dumps(T, ensure_ascii=False).replace('</', '<\\/') + ';\n'
JS = r'''
// ---------- TERMS ----------
(()=>{
 const esc=s=>s.replace(/[&<>]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[m]));
 const rx=q=>new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"),"ig");
 const hl=(s,q)=>q?s.replace(rx(q),m=>"<mark>"+m+"</mark>"):s;
 const match=(t,q)=>{ if(!q) return 0; q=q.toLowerCase(); const T=t.t.toLowerCase(),A=t.a.toLowerCase();
   if(T===q||A===q) return 4; if(T.startsWith(q)||A.startsWith(q)) return 3; if(T.includes(q)||A.includes(q)) return 2; if(t.d.toLowerCase().includes(q)) return 1; return 0; };
 const TN=Object.fromEntries(TCH); TCH.forEach(([c,n])=>{ if(!CHN[c]) CHN[c]=/^[A-Z]$/.test(c)?"🩺 "+n:"📘 Ch "+c+" · "+n; }); const tchip=c=>/^[A-Z]$/.test(c)?`<span class="chip" style="background:#26c6da;color:#111">🩺 ${TN[c]}</span>`:`<span class="chip ch${c}" style="${CH.includes(c)?"":"background:#555;color:#fff"}">Ch ${c} · ${TN[c]}</span>`;
 const card=(t,q)=>`<div class="term" style="border-left-color:var(--c${t.c},#777)"><b class="tt">${hl(esc(t.t),q)}</b>${t.a?`<span class="ab">${hl(esc(t.a),q)}</span>`:""}${t.f?" 🎓":""}${t.n?" 🆕":""}${t.s?` <span class="ab" title="Added from SimpleNursing">SN</span>`:""} ${tchip(t.c)}<div class="tdef" style="margin-top:4px">${q?t.d.replace(rx(q),m=>"<mark>"+m+"</mark>"):t.d}</div></div>`;
 let cur="all", let_="", fin=false, shown=[];
 const sorted=TERMS.slice().sort((a,b)=>a.t.localeCompare(b.t,undefined,{sensitivity:"base"}));
 function draw(){
  const q=$("tSearch").value.trim();
  let L=sorted.filter(t=>(cur==="all"||(cur==="new"?t.n:t.c===cur))&&(!fin||t.f));
  if(let_) L=L.filter(t=>t.t[0].toUpperCase()===let_);
  if(q) L=L.map(t=>[match(t,q),t]).filter(x=>x[0]).sort((a,b)=>b[0]-a[0]).map(x=>x[1]);
  shown=L; $("tCount").textContent=L.length+" term"+(L.length===1?"":"s");
  $("tList").innerHTML=L.length?L.map(t=>card(t,q)).join(""):`<div class="card muted">No term matches "${esc(q)}". Try the 🔎 search box on 📖 Study Notes for the full notes.</div>`;
 }
 $("tCh").innerHTML=`<button class="btn sel" data-c="all">All chapters (${TERMS.length})</button>`+(TERMS.some(t=>t.n)?`<button class="btn" data-c="new" title="${TNEW}">🆕 New terms (${TERMS.filter(t=>t.n).length})</button>`:"")+TCH.map(([c,n])=>`<button class="btn" data-c="${c}">${/^[A-Z]$/.test(c)?"🩺 "+n:"Ch "+c+" · "+n} (${TERMS.filter(t=>t.c===c).length})</button>`).join("");
 $("tFin").onclick=()=>{ fin=!fin; $("tFin").classList.toggle("sel",fin); draw(); };
 const lets=[...new Set(sorted.map(t=>t.t[0].toUpperCase()))].filter(x=>/[A-Z0-9]/.test(x));
 $("tLetters").innerHTML=`<button class="btn tLet sel" data-l="">A–Z</button>`+lets.map(l=>`<button class="btn tLet" data-l="${l}">${l}</button>`).join("");
 $("tCh").onclick=e=>{const b=e.target.closest("button"); if(!b) return; cur=b.dataset.c==="all"?"all":b.dataset.c==="new"?"new":(/^[A-Z]$/.test(b.dataset.c)?b.dataset.c:+b.dataset.c); $("tCh").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",x===b)); draw();};
 $("tLetters").onclick=e=>{const b=e.target.closest("button"); if(!b) return; let_=b.dataset.l; $("tLetters").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",x===b)); draw();};
 $("tSearch").oninput=draw;
 $("tQuiz").onclick=()=>{ const pool=shown.length>=4?shown:sorted; const qs=shuffle(pool.slice()).slice(0,20).map(t=>{
     const same=TERMS.filter(x=>x!==t&&x.c===t.c&&x.t.toLowerCase()!==t.t.toLowerCase()), other=TERMS.filter(x=>x!==t&&x.t!==t.t);
     const w=shuffle((same.length>=3?same:other).slice()).slice(0,3).map(x=>x.t);
     return {c:t.c,topic:"Terms",q:"Which term matches this definition?<br><i>"+t.d.replace(new RegExp(t.t.replace(/[.*+?^${}()|[\]\\]/g,"\\$&"),"ig"),"_____")+"</i>",o:[t.t].concat(w),e:"<b>"+esc(t.t)+"</b>"+(t.a?" ("+esc(t.a)+")":"")+": "+t.d}; });
   startQuiz(qs,{mode:"learn",area:"termsArea",title:"🧠 Term quiz",kind:"terms",setup:"termsSetup"}); };
 draw();
 // ---- floating look-up button on every tab ----
 const btn=document.createElement("button"); btn.id="lkBtn"; btn.innerHTML='🔎<span class="lkt"> Look up</span>'; btn.title="Look up a word (select a word on the page first, or type one)"; document.body.appendChild(btn);
 const pop=document.createElement("div"); pop.id="lkPop"; pop.className="hidden"; document.body.appendChild(pop);
 pop.innerHTML=`<div class="row" style="justify-content:space-between;align-items:center;margin-bottom:6px"><b>🔎 Look up a word</b><button class="btn" id="lkX">✕</button></div><input id="lkIn" type="search" placeholder="Type a word (e.g. orthopnea)"><div class="row" style="margin-top:6px"><button class="btn" id="lkTab">Find it on this tab</button><button class="btn" id="lkTerms">Open in 🔤 Terms</button></div><div id="lkOut" class="muted" style="margin-top:6px"></div>`;
 let sel="";
 document.addEventListener("selectionchange",()=>{ const s=String(window.getSelection()||"").trim(); if(s&&s.length<60&&!pop.contains(window.getSelection().anchorNode)) sel=s; });
 function lk(){ const q=$("lkIn").value.trim(); if(!q){ $("lkOut").innerHTML="Tip: highlight a word anywhere, then tap 🔎 Look up."; return; }
   const L=TERMS.map(t=>[match(t,q),t]).filter(x=>x[0]).sort((a,b)=>b[0]-a[0]).slice(0,8).map(x=>x[1]);
   $("lkOut").innerHTML=L.length?L.map(t=>card(t,q)).join(""):`No definition for "${esc(q)}" yet. Try "Find it on this tab".`; }
 btn.onclick=()=>{ if(!pop.classList.contains("hidden")){pop.classList.add("hidden");return;} pop.classList.remove("hidden"); $("lkIn").value=sel||$("lkIn").value; sel=""; lk(); $("lkIn").focus(); $("lkIn").select(); };
 $("lkX").onclick=()=>pop.classList.add("hidden");
 $("lkIn").oninput=lk;
 $("lkIn").onkeydown=e=>{ e.stopPropagation(); if(e.key==="Escape") pop.classList.add("hidden"); };
 $("lkTerms").onclick=()=>{ const q=$("lkIn").value.trim(); pop.classList.add("hidden"); document.querySelector('#nav button[data-t="terms"]').click(); cur="all"; let_=""; fin=false; $("tFin").classList.remove("sel"); $("tCh").querySelectorAll("button").forEach((x,i)=>x.classList.toggle("sel",i===0)); $("tLetters").querySelectorAll("button").forEach((x,i)=>x.classList.toggle("sel",i===0)); $("tSearch").value=q; draw(); window.scrollTo(0,0); };
 $("lkTab").onclick=()=>{ const q=$("lkIn").value.trim(); if(!q) return; const sec=document.getElementById(activeTab);
   const box=sec&&sec.querySelector("input.tbq, .tb input[type=search], input[type=search]");
   if(box&&box.id!=="lkIn"){ box.value=q; box.dispatchEvent(new Event("input",{bubbles:true})); pop.classList.add("hidden"); box.scrollIntoView({behavior:"smooth",block:"center"}); return; }
   pop.classList.add("hidden"); if(window.find){ window.find(q,false,false,true); } };
})();
'''
