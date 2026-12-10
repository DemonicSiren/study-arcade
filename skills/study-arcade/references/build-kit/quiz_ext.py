# 📝 Quiz extras (v1.2.0 add-on): learning tools that act on quizzes, "why each wrong answer is wrong",
# 🔀 look-alike Sprints, resume an unfinished quiz / mock exam, ⚙️ Quiz defaults + Mock Exam options,
# and Next Gen NCLEX item types (sata, order, matrix, cloze, highlight).
# Wraps startQuiz / renderQ / answer / finish / wRecord / wDraw / mRender / mSubmit / mPlan / mPick / mPool; never edits them.
import json, os

NGN_TYPES = ('sata', 'order', 'matrix', 'cloze', 'highlight')

TOOLS = {
    'memory': [
        ('confidence', '😎 Confidence check', 'Before the answers unlock, tap how sure you are. Confident misses get extra practice and their own list at the end', None),
        ('mistakes', '🧩 My mistake patterns', 'Weak Spots sorts your misses into patterns (tricky wording, priority, traps, math) with a Drill button for each', None),
        ('mathspiral', '🧮 A little math every day', 'Mixes 2 untimed math problems into every Sprint and Today\'s review (when this arcade has math problems)', None),
    ],
    'focus': [
        ('just5', '▶ Just 5', 'A floating ▶ 5 button that starts a 5-question mini quiz, weak spots first', None),
    ],
    'motor': [
        ('undo', '↩ Undo a tap', 'In Learn mode, a 3-second Undo after you answer, in case you tapped the wrong one', None),
    ],
    'language': [
        ('keywords', '🔑 Mark key words', 'Highlights NOT, EXCEPT, LEAST, FIRST, BEST, MOST, PRIORITY and other words that change what a question asks', None),
        ('twochoice', '✌️ Two choices', 'In Learn mode, hides two wrong answers so you pick from two. Tap "Show all 4" any time', None),
    ],
    'structure': [
        ('thinkaloud', '🧭 How to think it through', 'After you answer, shows the reasoning steps that lead to the answer', None),
    ],
}


def data(ctx):
    """Typed (Next Gen) questions have no 4-option `o`, so the core build drops them; collect them here."""
    work = ctx.get('work') or ''
    sdir = os.environ.get('SDIR', os.path.join(work, 'out'))
    fix = {}
    for fp in (os.path.join(work, 'fixlog.json'), os.path.join(work, 'build', 'fixlog.json')):
        if os.path.exists(fp):
            try: fix = json.load(open(fp, encoding='utf-8'))
            except Exception: fix = {}
            break
    out = {'q': [], 'n': []}
    for c in ctx.get('SYS', []):
        p = os.path.join(sdir, f'S{c}.json')
        if not os.path.exists(p): continue
        try: d = json.load(open(p, encoding='utf-8'))
        except Exception: continue
        for bank, key, extra in (('questions', 'q', {}), ('nclex', 'n', {'ncx': 1})):
            for q in d.get(bank) or []:
                if q.get('type') not in NGN_TYPES: continue
                f = fix.get(q.get('id')) or {}
                if f.get('action') == 'remove': continue
                q = dict(q, c=c, **extra)
                if f.get('action') == 'fix':
                    for k in ('q', 'e', 'think', 'topic', 'choices', 'items', 'rows', 'cols', 'blanks', 'parts', 'a', 'stem'):
                        if k in f: q[k] = f[k]
                out[key].append(q)
    return 'window.__QZ_NGN=' + json.dumps(out, ensure_ascii=False).replace('</', '<\\/') + ';\n'


SETTINGS_CARD = '''  <div class="card" id="qzCard"><div class="big">⚙️ Quiz defaults</div>
    <p class="muted">How quizzes start and behave. Saved with your other settings.</p>
    <div class="titem qzrow"><b>📝 Practice Exam length</b><div class="row tch" data-qd="n"><button class="btn" data-v="X">🎯 Real Exam Mix</button><button class="btn" data-v="10">10</button><button class="btn" data-v="25">25</button><button class="btn" data-v="50">50</button><button class="btn" data-v="999">All</button></div></div>
    <div class="titem qzrow"><b>Mode to start in</b><div class="row tch" data-qd="mode"><button class="btn" data-v="learn">Learn (answers as you go)</button><button class="btn" data-v="exam">Exam (results at the end)</button></div></div>
    <div class="titem qzrow"><b>Rationale in Learn mode</b><div class="row tch" data-qd="rat"><button class="btn" data-v="now">Right away</button><button class="btn" data-v="end">At the end</button></div></div>
    <div class="titem qzrow"><b>Auto-advance after a correct answer</b><div class="row tch" data-qd="adv"><button class="btn" data-v="0">Off</button><button class="btn" data-v="1">1 s</button><button class="btn" data-v="2">2 s</button></div></div>
    <label class="sw titem"><input type="checkbox" data-qdc="norep"><span></span><div><b>Don't repeat questions I got right twice</b><div class="muted">In Sprints, Practice Exams and topic quizzes. Weak Spots, the Real Exam Mix and the Mock Exam still use everything.</div></div></label>
    <div class="big" style="margin-top:14px">🧘 Mock Exam options</div>
    <div class="titem qzrow"><b>Number of questions</b><div class="row tch" data-qd="mockN"><button class="btn" data-v="">Blueprint</button><button class="btn" data-v="30">30</button><button class="btn" data-v="60">60</button><button class="btn" data-v="100">100</button></div></div>
    <label class="sw titem"><input type="checkbox" data-qdc="mockWeak"><span></span><div><b>Weight by my weak topics</b><div class="muted">⚠️ Not exam-like: more questions from topics you miss, instead of the blueprint split. Good for practice, not for predicting your score.</div></div></label>
  </div>
'''

CSS = r'''
/* ===== quiz_ext ===== */
#qzCard .tch .btn{min-height:44px}
.qzcf{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:8px 0}.qzcf .btn{min-height:44px}
#opts.qzlock{opacity:.45;pointer-events:none}
.qzpulse{animation:qzp .45s 2}@keyframes qzp{50%{transform:scale(1.04)}}
.qzcftag{font-size:.85rem;margin:4px 0}
.opt.tc-hide{display:none!important}
.qzall4{margin:4px 0;min-height:44px}
mark.kw{background:color-mix(in srgb,var(--accent) 38%,transparent);color:inherit;font-weight:800;border-radius:4px;padding:0 2px;text-decoration:underline;text-underline-offset:3px}
body.light mark.kw{background:#ffe08a;color:#111}body.cb mark.kw{background:#f0e442;color:#111}
.qzew,.qzthink{margin-top:8px;padding:8px 10px;border-radius:10px;background:#ffffff0d;border-left:4px solid var(--bad);font-size:.95rem}
.qzthink{border-left-color:var(--blue)}.qzthink ol{margin:4px 0 0;padding-left:22px}
.qzewall summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700}.qzewall ul{margin:4px 0;padding-left:20px}
body.light .qzew,body.light .qzthink{background:#0000000a}body.cb .qzew{border-left-color:#d55e00}body.cb .qzthink{border-left-color:#0072b2}
.qzres{border:2px solid var(--accent)}.qzres .btn{min-height:44px}
.qzmist .qzmrow{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:6px 0;border-top:1px solid #ffffff14;flex-wrap:wrap}
.qzmist .btn{min-height:44px}body.light .qzmist .qzmrow{border-color:#0000001a}
#qzJust5{bottom:242px;font-weight:800}body.quizzing #qzJust5{display:none!important}
.chip.qzngnchip{background:#7e57c2;color:#fff}.chip.qzmath{background:#26a69a;color:#fff}
body.cb .chip.qzngnchip{background:#0072b2!important;color:#fff!important}body.cb .chip.qzmath{background:#009e73!important;color:#fff!important}
.ngn button.opt .ck{display:inline-block;width:26px;font-weight:800}
.ngn button.opt[aria-pressed="true"]{border-color:var(--blue);background:#1b2d55}
.ngrow{display:flex;align-items:center;gap:8px;background:var(--panel2);border:2px solid #343869;border-radius:12px;padding:6px 8px;margin:6px 0}
.ngrow .ngt{flex:1;min-width:0}.ngrow .btn{min-width:44px;min-height:44px;padding:0 10px}
.ngmx{overflow-x:auto}.ngmx table{width:100%}.ngmx td,.ngmx th{text-align:center;vertical-align:middle}.ngmx td:first-child{text-align:left}
.ngcell{min-width:44px;min-height:44px;border-radius:10px;border:2px solid #3a3e78;background:var(--panel2);color:var(--ink);font-weight:800}
.ngcell[aria-pressed="true"]{background:var(--blue);color:#111;border-color:var(--blue)}
.ngcl{font-size:1.08rem;line-height:2.4}.ngcl select{min-height:44px;font:inherit;font-size:1rem;padding:4px 8px;border-radius:8px;background:var(--panel2);color:var(--ink);border:2px solid #3a3e78;margin:2px;max-width:100%}
.nghls{line-height:1.9}.nghl{font:inherit;background:none;color:var(--ink);border:2px dashed #ffffff30;border-radius:6px;padding:6px 5px;margin:2px 1px;min-height:44px;cursor:pointer;text-align:left}
.nghl[aria-pressed="true"]{background:color-mix(in srgb,var(--accent) 40%,transparent);border:2px solid var(--accent)}
.ngok{border-color:var(--good)!important;border-style:solid!important}.ngbad{border-color:var(--bad)!important;border-style:solid!important}.ngmiss{border-color:var(--good)!important;border-style:dashed!important}
.ngmark{font-weight:800;margin-left:6px}
body.light .ngrow{border-color:#d6d4e2}body.light .ngcell,body.light .ngcl select{border-color:#c9c7da}body.light .nghl{border-color:#0000002a}
body.light .ngn button.opt[aria-pressed="true"]{background:#dfe8ff}
body.cb .ngok{border-color:#0072b2!important}body.cb .ngbad,body.cb .ngmiss{border-color:#d55e00!important}
body.t-gentle .ngbad{border-color:var(--muted)!important}
@media (max-width:520px){#qzJust5{bottom:216px}}
'''

JS = r'''
// ---------- 📝 QUIZ EXTRAS ----------
(()=>{
 const LT=window.__lt||{hooks:[]}; if(!LT.hooks) LT.hooks=[]; const H=window.__hl;
 const on=k=>{ try{ return LT.on?LT.on(k):!!((H&&H.ST.tools)||{})[k]; }catch(_){ return false; } };
 const toast=(h,ms)=>{ try{ return LT.toast?LT.toast(h,ms):null; }catch(_){ return null; } };
 const strip=s=>String(s==null?"":s).replace(/<[^>]+>/g,"");
 const QD=()=>{ const st=H?H.ST:{}; if(!st.quiz||typeof st.quiz!=="object") st.quiz={}; return st.quiz; };
 const QDV=k=>{ const v=QD()[k]; return v!=null?v:({n:"X",mode:"learn",rat:"now",adv:"0",mockN:""})[k]; };
 const ld=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)||"null"); return v==null?d:v; }catch(_){ return d; } };
 const sv=(k,v)=>{ try{ if(v==null) localStorage.removeItem(k); else localStorage.setItem(k,JSON.stringify(v)); }catch(_){} };
 const isReal=z=>!!z&&/Real Exam Mix/.test(z.title||"");
 const learnOK=()=>!!(quiz&&!quiz.finished&&quiz.mode==="learn"&&!isReal(quiz));
 const rk=q=>q.id||qkey(q);

 // ===== Next Gen NCLEX item types =====
 const NGN_LAB={sata:"☑️ Select all that apply",order:"↕️ Put in order",matrix:"▦ Grid",cloze:"⬇️ Drop-down",highlight:"🖍️ Highlight"};
 const arr=x=>Array.isArray(x);
 function ngnOK(q){ try{ const t=q.type;
   if(t==="sata") return arr(q.choices)&&q.choices.length>=3&&arr(q.a)&&q.a.length>=1&&q.a.every(i=>i>=0&&i<q.choices.length);
   if(t==="order") return arr(q.items)&&q.items.length>=2;
   if(t==="matrix") return arr(q.rows)&&arr(q.cols)&&q.cols.length>=2&&arr(q.a)&&q.a.length===q.rows.length;
   if(t==="cloze") return arr(q.blanks)&&arr(q.a)&&q.a.length===q.blanks.length&&q.blanks.every(arr)&&/\{1\}/.test(q.q||"");
   if(t==="highlight") return arr(q.parts)&&q.parts.length>=2&&arr(q.a)&&q.a.length>=1;
 }catch(_){} return false; }
 function ngnSum(q){ const t=q.type;
   if(t==="sata") return "Select: "+q.a.map(i=>q.choices[i]).join("; ");
   if(t==="order") return q.items.map((x,i)=>(i+1)+". "+x).join(" → ");
   if(t==="matrix") return q.rows.map((r,i)=>r+": "+q.cols[q.a[i]]).join("; ");
   if(t==="cloze") return strip(q.q).replace(/\{(\d+)\}/g,(m,n)=>"["+((q.blanks[n-1]||[])[q.a[n-1]]||"?")+"]");
   if(t==="highlight") return "Highlight: "+q.a.map(i=>q.parts[i]).join("; "); return ""; }
 const isNGN=q=>!!(q&&q._ng);
 function ngnPrep(q){ if(q&&q.type&&NGN_LAB[q.type]&&!q._ng&&ngnOK(q)){ q._ng=1; q.o=[ngnSum(q)]; } return q; }
 const NG=window.__QZ_NGN||{q:[],n:[]};
 [[NG.q||[],Q],[NG.n||[],typeof NCX!=="undefined"?NCX:null]].forEach(([src,dst])=>{ if(!dst) return;
   src.forEach(q=>{ ngnPrep(q); if(!q._ng) return; if(!dst.some(x=>x.id&&x.id===q.id)) dst.push(q); }); });
 try{ ALLQ().forEach(ngnPrep); }catch(_){}

 // ===== math problems as 4-option questions (mathspiral) =====
 const CALCQ=[];
 try{ Object.keys(typeof CX!=="undefined"?CX:{}).forEach(c=>((CX[c]||{}).calc||[]).forEach((p,i)=>{ const a=+p.answer; if(!p||!p.q||!isFinite(a)) return;
   const r=v=>String(+(+v).toPrecision(4)), u=p.unit?" "+p.unit:"";
   const ds=[...new Set(shuffle([a*2,a/2,a*10,a/10,a+1,a*1.5,a+5,a+10]).filter(v=>v>0).map(r))].filter(v=>v!==r(a)).slice(0,3);
   while(ds.length<3) ds.push(String(ds.length+2+Math.abs(a)));
   const steps=arr(p.steps)&&p.steps.length?`<ol>${p.steps.map(s=>`<li>${s.text||""}${s.value!=null?`: <b>${s.value}</b> ${s.unit||""}`:""}</li>`).join("")}</ol>`:"";
   CALCQ.push({c:+c,id:`calc-${c}-${i+1}`,q:p.q,o:[r(a)+u].concat(ds.map(d=>d+u)),e:`${steps}Answer: <b>${r(a)}${u}</b>`,topic:"🧮 Math",math:1,mspiral:1}); })); }catch(_){}
 try{ QMAP=null; }catch(_){}  // rebuild the Weak Spots map with the NGN questions
 // math problems are not in ALLQ(), so add missed ones to the Weak Spots list here (QMAP can be reset by other add-ons)
 if(typeof wList==="function"){ const _wl=wList; wList=function(c){ const L=_wl(c), have=new Set(L);
   CALCQ.forEach(q=>{ const w=WEAK[qkey(q)]; if(w&&!have.has(q)&&(c==="all"||w.c==c)) L.push(q); }); return L; }; }
 try{ if((NG.n||[]).length){ const b=document.querySelector('#ncxCh button[data-c="all"]'); if(b) b.click(); } }catch(_){}
 try{ if(typeof mPool==="function"){ const _mp=mPool; mPool=function(){ return _mp().filter(q=>!isNGN(q)); }; } }catch(_){}

 // ===== right-twice store (Quiz defaults: don't repeat) =====
 const RCK="ppxQuizRight"; let RC=ld(RCK,{}); if(typeof RC!=="object"||!RC) RC={};
 const rcSave=()=>sv(RCK,RC);
 function rcRec(q,ok){ const k=rk(q); if(!k) return; if(ok) RC[k]=(RC[k]||0)+1; else delete RC[k]; rcSave(); }
 const mastered=q=>(RC[rk(q)]||0)>=2;

 // ===== confident misses need 3 in a row =====
 if(typeof wRecord==="function"){ const _wr=wRecord; wRecord=function(q,ok){ try{ const k=qkey(q), w=WEAK[k];
     if(ok&&w&&(w.need||2)>2&&w.n+1<w.need){ w.n++; wSave(); wBadge(); return; } }catch(_){} return _wr(q,ok); }; }

 // ===== startQuiz =====
 let resuming=false, advT=0, undoEl=null;
 const PRACTICE=["sprint","test","ncx","cpq","just5"];
 const _sq=startQuiz; startQuiz=function(list,opts){ opts=Object.assign({},opts||{}); list=(list||[]).slice();
   const real=/Real Exam Mix/.test(opts.title||"");
   if(!resuming){
     const old=document.getElementById("qzRes"); if(old) old.remove();
     if(QD().norep&&PRACTICE.includes(opts.kind)&&!real){ const keep=list.filter(q=>!mastered(q));
       if(keep.length<list.length){ let fill=[];
         if(opts.kind==="sprint"||opts.kind==="just5"){ const chs=new Set(list.filter(mastered).map(q=>q.c)); fill=shuffle(Q.filter(q=>chs.has(q.c)&&!list.includes(q)&&!mastered(q))).slice(0,list.length-keep.length); }
         if(keep.length+fill.length) list=keep.concat(fill); else toast("✨ You've got all of these right twice, so here they are anyway.",4000); } }
     if(on("mathspiral")&&CALCQ.length&&(opts.kind==="sprint"||opts.kind==="daily")){
       shuffle(CALCQ).slice(0,2).forEach(cq=>{ if(!list.includes(cq)) list.splice(1+Math.floor(Math.random()*list.length),0,cq); }); }
   }
   if(!list.length){ toast("Nothing to quiz here yet.",4000); return; }
   // The engine finds #opts/#fb/#quitBtn/#again by id, so a quiz (or results page) left open in another tab would
   // capture the new quiz's buttons. Clear it and show that tab's setup again.
   if(quiz&&quiz.area&&quiz.area!==opts.area){ const A=$(quiz.area); if(A) A.innerHTML=""; const s=quiz.setup&&$(quiz.setup); if(s) s.classList.remove("hidden"); }
   return _sq(list,opts); };

 // ===== renderQ =====
 const _rq=renderQ; renderQ=function(){ const z=quiz, it=z&&z.list[z.i];
   if(it&&isNGN(it.q)) ngnRender(); else _rq(); after(); };
 function after(){ const z=quiz; if(!z||z.finished) return; z.cf=z.cf||[]; const it=z.list[z.i]; if(!it) return; const A=$(z.area); if(!A) return;
   if(undoEl){ undoEl.remove(); undoEl=null; }
   // Untimed math: while _fz is set, "seconds" reads the frozen value and ignores the clock's ticks (no flicker between ticks).
   if(!(Object.getOwnPropertyDescriptor(z,"seconds")||{}).get){ let sec=z.seconds; Object.defineProperty(z,"seconds",{configurable:true,enumerable:true,get(){ return z._fz!=null?z._fz:sec; },set(v){ if(z._fz==null) sec=v; }}); }
   z._fz=null; z._fz=(it.q.mspiral&&z.seconds>0)?z.seconds:null;
   if(it.q.mspiral){ const d=A.querySelector(".card .row > div"); if(d) d.insertAdjacentHTML("beforeend",' <span class="chip qzmath">🧮 Untimed math</span>'); }
   if(on("keywords")) kwMark(A);
   if(!isNGN(it.q)){ applyTwo(); applyCf(); }
   resSave(); }
 setInterval(()=>{ const z=quiz; if(!z||z.finished||z._fz==null) return; const it=z.list[z.i]; if(!it||!it.q.mspiral){ z._fz=null; return; }
   z.seconds=z._fz; const t=$("tmr"); if(t) t.textContent=fmt(z.seconds)+" ⏸"; },400);

 // ===== keywords =====
 const KWS="NOT|EXCEPT|LEAST|FIRST|BEST|MOST|PRIORITY|INITIAL|IMMEDIATE|ALWAYS|NEVER", KW1=new RegExp("\\b("+KWS+")\\b","i"), KWS_RE=new RegExp("\\b("+KWS+")\\b","i");
 function kwMark(root){ (root||document).querySelectorAll(".q").forEach(q=>{
   const w=document.createTreeWalker(q,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p||p.closest("mark.kw,button,select,script,style")) return 2; return KW1.test(n.nodeValue)?1:2; }});
   const L=[]; while(w.nextNode()) L.push(w.currentNode);
   L.forEach(n=>{ const f=document.createDocumentFragment(); n.nodeValue.split(KWS_RE).forEach((s,i)=>{ if(!s) return; if(i%2){ const m=document.createElement("mark"); m.className="kw"; m.textContent=s; f.appendChild(m); } else f.appendChild(document.createTextNode(s)); }); n.parentNode.replaceChild(f,n); }); }); }
 function kwClear(){ document.querySelectorAll("mark.kw").forEach(m=>{ const p=m.parentNode; m.replaceWith(document.createTextNode(m.textContent)); p&&p.normalize(); }); }

 // ===== two choices =====
 function applyTwo(){ const z=quiz; if(!on("twochoice")||!learnOK()||z.answered||$("qzAll4")) return; const o=$("opts"); if(!o) return;
   const btns=[...o.querySelectorAll(".opt")], it=z.list[z.i]; if(btns.length!==4) return;
   const wrong=btns.filter((b,j)=>it.order[j]!==0), keep=wrong[Math.floor(Math.random()*wrong.length)];
   wrong.filter(b=>b!==keep).forEach(b=>b.classList.add("tc-hide"));
   o.insertAdjacentHTML("afterend",'<button class="btn qzall4" id="qzAll4">👀 Show all 4</button>'); $("qzAll4").onclick=showAll4; }
 function showAll4(){ document.querySelectorAll(".opt.tc-hide").forEach(b=>b.classList.remove("tc-hide")); const b=$("qzAll4"); if(b) b.remove(); }

 // ===== confidence =====
 const CFL=["😬 Guessing","🤔 Kind of sure","😎 Sure"];
 function applyCf(){ const z=quiz; if(!on("confidence")||!learnOK()||z.answered||z.cf[z.i]!=null||$("qzCf")) return; const o=$("opts"); if(!o) return;
   o.insertAdjacentHTML("beforebegin",`<div class="qzcf" id="qzCf" role="group" aria-label="How sure are you?"><span class="muted">How sure are you?</span>${CFL.map((l,i)=>`<button class="btn" data-cf="${i}">${l}</button>`).join("")}</div>`);
   o.classList.add("qzlock");
   $("qzCf").onclick=e=>{ const b=e.target.closest("button[data-cf]"); if(!b) return; z.cf[z.i]=+b.dataset.cf; unCf(); o.insertAdjacentHTML("beforebegin",`<div class="qzcftag muted" id="qzCfTag">You said: ${CFL[+b.dataset.cf]}</div>`); resSave(); }; }
 function unCf(all){ const c=$("qzCf"); if(c) c.remove(); const o=$("opts"); if(o) o.classList.remove("qzlock"); if(all){ const t=$("qzCfTag"); if(t) t.remove(); } }

 // ===== answer =====
 const _an=answer; answer=function(k){ const z=quiz; if(!z||z.finished||z.answered) return _an(k); const it=z.list[z.i]; if(!it) return _an(k);
   if(isNGN(it.q)) return;
   const o=$("opts"), btn=o&&o.querySelectorAll(".opt")[k]; if(btn&&btn.classList.contains("tc-hide")) return;
   const cf=$("qzCf"); if(cf){ cf.classList.remove("qzpulse"); void cf.offsetWidth; cf.classList.add("qzpulse"); return; }
   const key=qkey(it.q), pre={xp:S.xp,streak,w:WEAK[key]?JSON.parse(JSON.stringify(WEAK[key])):undefined,rc:RC[rk(it.q)]};
   _an(k); if(!z.answered) return;
   const ok=it.order[k]===0; rcRec(it.q,ok);
   if(!ok&&z.cf&&z.cf[z.i]===2&&WEAK[key]){ WEAK[key].need=3; wSave(); }
   if(z.mode==="learn") post(it,k,ok,pre,key);
   resSave(); };
 function post(it,k,ok,pre,key){ const z=quiz; showAll4(); const fb=$("fb"), chosen=it.order[k];
   if(fb&&QDV("rat")==="end") fb.innerHTML=`<div class="fb ${ok?"good":"bad"}"><b>${ok?"✓ Correct":"✗ Not quite"}</b> <span class="muted">· rationale at the end</span></div>`;
   else if(fb){ ewBox(fb,it.q,chosen); if(on("thinkaloud")&&learnOK()) thinkBox(fb,it.q); }
   if(on("undo")&&learnOK()) undoToast(pre,key);
   autoAdv(ok); }
 function autoAdv(ok){ const z=quiz, adv=+QDV("adv")||0; if(!ok||!adv||z.mode!=="learn") return; const i=z.i; clearTimeout(advT);
   advT=setTimeout(()=>{ if(quiz===z&&z.i===i&&z.answered&&!z.finished) next(); },adv*1000); }
 function ewBox(fb,q,chosen){ if(!arr(q.ew)||!arr(q.o)||!q.ew.some(x=>x)||fb.querySelector(".qzew")) return;
   const mine=chosen!==0&&q.ew[chosen], rest=q.o.map((o,j)=>[j,o,q.ew[j]]).filter(([j,,w])=>j!==0&&j!==chosen&&w);
   let h='<div class="qzew">'; if(mine) h+=`<div><b>❌ Why “${q.o[chosen]}” is wrong:</b> ${q.ew[chosen]}</div>`;
   if(rest.length) h+=`<details class="qzewall"><summary>${mine?"See all":"🔎 See why the others are wrong"}</summary><ul>${rest.map(([j,o,w])=>`<li><b>${o}</b>: ${w}</li>`).join("")}</ul></details>`;
   fb.insertAdjacentHTML("beforeend",h+"</div>"); }
 function thinkBox(fb,q){ if(!arr(q.think)||!q.think.length||fb.querySelector(".qzthink")) return;
   fb.insertAdjacentHTML("beforeend",`<div class="qzthink"><b>🧭 How to think it through</b><ol>${q.think.map(s=>`<li>${s}</li>`).join("")}</ol></div>`); }
 function undoToast(pre,key){ const z=quiz, i=z.i; if(undoEl) undoEl.remove();
   undoEl=toast('<button class="btn" id="qzUndo" style="min-height:44px">↩ Undo</button>',3000); const b=$("qzUndo"); if(!b) return;
   b.onclick=()=>{ if(quiz!==z||z.i!==i||!z.answered||z.finished) return; clearTimeout(advT);
     S.xp=pre.xp; streak=pre.streak; if(pre.w===undefined) delete WEAK[key]; else WEAK[key]=pre.w; wSave(); wBadge();
     const q=z.list[i].q; if(pre.rc===undefined) delete RC[rk(q)]; else RC[rk(q)]=pre.rc; rcSave();
     z.picks.length=i; save(); hud(); if(undoEl){ undoEl.remove(); undoEl=null; } renderQ(); }; }

 // ===== NGN renderer =====
 function ngnInit(it){ const q=it.q; if(it.ng) return it.ng; const ng={sel:[],m:q.rows?q.rows.map(()=>null):[],b:q.blanks?q.blanks.map(()=>""):[]};
   if(q.type==="sata") ng.show=shuffle(q.choices.map((_,i)=>i));
   if(q.type==="order"){ let o=shuffle(q.items.map((_,i)=>i)); for(let t=0;t<5&&o.every((x,i)=>x===i);t++) o=shuffle(o); ng.ord=o; }
   return it.ng=ng; }
 function ngnRender(){ const z=quiz, it=z.list[z.i], q=it.q, A=$(z.area); z.answered=false; const ng=ngnInit(it); ng.done=false; const pct=Math.round(z.i/z.list.length*100);
   A.innerHTML=`<div class="card qzngn" data-type="${q.type}">
    <div class="row" style="justify-content:space-between"><div>${chip(q.c)} <span class="chip qzngnchip">${NGN_LAB[q.type]}</span>${q.topic?' <span class="chip" style="background:#444;color:#fff">'+q.topic+'</span>':''}</div>
    <div class="muted">${z.title} · Q ${z.i+1}/${z.list.length} ${z.seconds?`· ⏱ <span class="timer" id="tmr">${fmt(z.seconds)}</span>`:""}</div></div>
    <div class="bar"><div style="width:${pct}%"></div></div>
    <div class="q">${q.type==="cloze"?(q.stem||"Choose the option that best completes each blank."):q.q}</div>
    <div id="ngn" class="ngn"></div>
    <div class="row" style="margin-top:8px"><button class="btn primary" id="ngnGo">Submit answer</button> <span class="muted" id="ngnMsg"></span></div>
    <div id="fb"></div>
    <div class="row" style="justify-content:flex-end;margin-top:10px"><button class="btn" id="quitBtn">Quit</button> <button class="btn primary hidden" id="nextBtn">Next ↵</button></div></div>`;
   ngnDraw(); $("ngnGo").onclick=ngnSubmit; $("nextBtn").onclick=()=>next(); $("quitBtn").onclick=()=>finish(true);
   $("ngn").onclick=ngnClick; $("ngn").onchange=e=>{ const s=e.target.closest("select[data-b]"); if(s&&!ng.done) ng.b[+s.dataset.b]=s.value; }; }
 const mk=(ok,miss)=>ok?'<span class="ngmark">✓</span>':miss?'<span class="ngmark">✓ missed</span>':'<span class="ngmark">✗</span>';
 function ngnDraw(){ const z=quiz, it=z.list[z.i], q=it.q, ng=it.ng, D=ng.done, box=$("ngn"); if(!box) return; let h="";
   if(q.type==="sata"){ const A=new Set(q.a);
     h=ng.show.map((i,k)=>{ const s=ng.sel.includes(i); const cls=D?(s&&A.has(i)?"ngok":s?"ngbad":A.has(i)?"ngmiss":""):"";
       return `<button class="opt ${cls}" data-i="${i}" aria-pressed="${s}" ${D?"disabled":""}><span class="ck">${s?"☑":"☐"}</span>${q.choices[i]}${D&&(s||A.has(i))?mk(s&&A.has(i),!s):""}</button>`; }).join(""); }
   else if(q.type==="order"){ h='<p class="muted" style="margin:0">Use ↑ ↓ to put these in the right order (first at the top).</p>'+ng.ord.map((ix,p)=>`<div class="ngrow ${D?(ix===p?"ngok":"ngbad"):""}"><span class="k">${p+1}</span><span class="ngt">${q.items[ix]}${D?mk(ix===p):""}</span><button class="btn" data-up="${p}" aria-label="Move up" ${D||!p?"disabled":""}>↑</button><button class="btn" data-dn="${p}" aria-label="Move down" ${D||p===ng.ord.length-1?"disabled":""}>↓</button></div>`).join(""); }
   else if(q.type==="matrix"){ h=`<div class="ngmx"><table><tr><th></th>${q.cols.map(c=>`<th>${c}</th>`).join("")}</tr>${q.rows.map((r,ri)=>`<tr><td>${r}</td>${q.cols.map((c,ci)=>{ const s=ng.m[ri]===ci; const cls=D?(ci===q.a[ri]?(s?"ngok":"ngmiss"):s?"ngbad":""):""; return `<td><button class="ngcell ${cls}" data-r="${ri}" data-c="${ci}" aria-pressed="${s}" aria-label="${strip(r)}: ${strip(c)}" ${D?"disabled":""}>${s?"●":""}${D&&ci===q.a[ri]?"✓":D&&s?"✗":""}</button></td>`; }).join("")}</tr>`).join("")}</table></div>`; }
   else if(q.type==="cloze"){ h='<div class="ngcl">'+q.q.replace(/\{(\d+)\}/g,(m,n)=>{ const b=+n-1, opts=q.blanks[b]||[], v=ng.b[b]; const cls=D?(v!==""&&+v===q.a[b]?"ngok":"ngbad"):"";
       return `<select data-b="${b}" class="${cls}" aria-label="Blank ${n}" ${D?"disabled":""}><option value="">Choose…</option>${opts.map((o,i)=>`<option value="${i}" ${String(i)===String(v)?"selected":""}>${o}</option>`).join("")}</select>${D?mk(v!==""&&+v===q.a[b]):""}`; })+'</div>'; }
   else if(q.type==="highlight"){ const A=new Set(q.a); h='<p class="muted" style="margin:0 0 4px">Tap each part to highlight it.</p><div class="nghls">'+q.parts.map((p,i)=>{ const s=ng.sel.includes(i); const cls=D?(s&&A.has(i)?"ngok":s?"ngbad":A.has(i)?"ngmiss":""):"";
       return `<button class="nghl ${cls}" data-i="${i}" aria-pressed="${s}" ${D?"disabled":""}>${p}${D&&(s||A.has(i))?mk(s&&A.has(i),!s):""}</button>`; }).join(" ")+'</div>'; }
   box.innerHTML=h; if(on("keywords")) kwMark(box.parentElement); }
 function ngnClick(e){ const z=quiz, it=z.list[z.i], ng=it.ng; if(ng.done) return; const b=e.target.closest("button"); if(!b) return;
   if(b.dataset.i!=null){ const i=+b.dataset.i, k=ng.sel.indexOf(i); if(k<0) ng.sel.push(i); else ng.sel.splice(k,1); }
   else if(b.dataset.up!=null){ const p=+b.dataset.up; [ng.ord[p-1],ng.ord[p]]=[ng.ord[p],ng.ord[p-1]]; }
   else if(b.dataset.dn!=null){ const p=+b.dataset.dn; [ng.ord[p+1],ng.ord[p]]=[ng.ord[p],ng.ord[p+1]]; }
   else if(b.dataset.r!=null){ ng.m[+b.dataset.r]=+b.dataset.c; }
   else return; ngnDraw(); const f=b.dataset.up!=null?`[data-up="${+b.dataset.up-1}"]`:b.dataset.dn!=null?`[data-dn="${+b.dataset.dn+1}"]`:null; const nb=f&&$("ngn").querySelector(f); if(nb&&!nb.disabled) nb.focus(); }
 function ngnScore(q,ng){ let plus=0,minus=0,max=1;
   if(q.type==="sata"||q.type==="highlight"){ const A=new Set(q.a); max=A.size; ng.sel.forEach(i=>A.has(i)?plus++:minus++); }
   else if(q.type==="order"){ max=q.items.length; ng.ord.forEach((ix,p)=>{ if(ix===p) plus++; }); }
   else if(q.type==="matrix"){ max=q.rows.length; ng.m.forEach((c,r)=>{ if(c===q.a[r]) plus++; }); }
   else if(q.type==="cloze"){ max=q.blanks.length; ng.b.forEach((v,i)=>{ if(v!==""&&+v===q.a[i]) plus++; }); }
   const pts=Math.max(0,plus-minus); return {plus,minus,pts,max,full:pts===max&&minus===0}; }
 function ngnSubmit(){ const z=quiz; if(!z||z.answered||z.finished) return; const it=z.list[z.i], q=it.q, ng=it.ng;
   const empty=(q.type==="sata"||q.type==="highlight")?!ng.sel.length:q.type==="matrix"?ng.m.some(x=>x==null):q.type==="cloze"?ng.b.some(x=>x===""):false;
   if(empty){ const m=$("ngnMsg"); if(m) m.textContent=q.type==="matrix"?"Pick one answer in every row first.":q.type==="cloze"?"Fill every blank first.":"Pick at least one first."; return; }
   z.answered=true; const sc=ngnScore(q,ng); ng.done=true; z.picks[z.i]=sc.full?0:null;
   if(sc.full){ S.xp+=10; streak++; if(streak%5===0) S.xp+=15; } else { S.xp+=sc.pts*2; streak=0; }
   save(); hud(); try{ wRecord(q,sc.full); }catch(_){} rcRec(q,sc.full);
   const g=$("ngnGo"); if(g) g.classList.add("hidden");
   if(z.mode==="exam"){ resSave(); setTimeout(next,250); return; }
   ngnDraw(); const fb=$("fb");
   fb.innerHTML=QDV("rat")==="end"?`<div class="fb ${sc.full?"good":"bad"}"><b>${sc.full?"✓ Full credit":"Partial credit"}</b> · ${sc.pts}/${sc.max} <span class="muted">· rationale at the end</span></div>`
     :`<div class="fb ${sc.full?"good":"bad"}"><b>${sc.full?"✓ Full credit":"Partial credit"}</b> · score <b>${sc.pts}/${sc.max}</b> <span class="muted">(+${sc.plus} right${sc.minus?`, −${sc.minus} wrong pick${sc.minus>1?"s":""}`:""})</span><div style="margin-top:6px">✓ <b>Answer:</b> ${q.o[0]}</div>${q.e?`<div style="margin-top:6px">${q.e}</div>`:""}</div>`;
   if(QDV("rat")!=="end"&&on("thinkaloud")&&learnOK()) thinkBox(fb,q);
   $("nextBtn").classList.remove("hidden"); autoAdv(sc.full); resSave(); }

 // ===== finish =====
 const _fin=finish; finish=function(quit){ const z=quiz, was=!!(z&&!z.finished); _fin(quit); if(!was) return;
   sv(RQ,null); clearTimeout(advT); if(undoEl){ undoEl.remove(); undoEl=null; }
   const A=$(z.area); if(!A) return; const n=z.picks.length;
   const cw=z.list.slice(0,n).map((it,i)=>[it,i]).filter(([it,i])=>z.picks[i]!==0&&z.cf&&z.cf[i]===2);
   if(cw.length){ const first=A.querySelector(".card"); const h=`<div class="card qzcw"><div class="big">😎 Confident but wrong (${cw.length})</div><p class="muted">You felt sure about these, so they're the sneakiest. They need 3 right in a row to leave Weak Spots.</p>${cw.map(([it])=>`<div class="review"><b>${it.q.q}</b><div style="color:var(--good)">✓ ${it.q.o[0]}</div></div>`).join("")}</div>`; if(first) first.insertAdjacentHTML("afterend",h); }
   const miss=[]; for(let i=0;i<n;i++) if(z.picks[i]!==0) miss.push(i);
   const revs=A.querySelectorAll(".card:not(.qzcw) .review"); miss.forEach((i,j)=>{ const r=revs[j], q=z.list[i].q, p=z.picks[i]; if(r&&p!=null&&p!==0&&arr(q.ew)&&q.ew[p]) r.insertAdjacentHTML("beforeend",`<div class="qzew">❌ Why it's wrong: ${q.ew[p]}</div>`); });
   if(z.kind==="just5"&&!quit){ toast('🎉 Done! Keep going? <button class="btn primary" id="qzMore5" style="min-height:44px">▶ 5 more</button>',10000); const b=$("qzMore5"); if(b) b.onclick=()=>{ b.closest(".lttoast")&&b.closest(".lttoast").remove(); just5(); }; } };

 // ===== resume an unfinished quiz =====
 const RQ="ppxQuizResume", RM="ppxMockResume";
 const ref=q=>q.mspiral||!(q.id||qkey(q))?{x:q}:q.id?{i:q.id}:{k:qkey(q)};
 function resSave(){ const z=quiz; if(!z||z.finished||resuming||!z.list.length||!$(z.area)) return; try{
   const i=z.answered?z.i+1:z.i;
   sv(RQ,{ids:z.list.map(it=>ref(it.q)),ord:z.list.map(it=>it.order),picks:z.picks.slice(0,i),cf:(z.cf||[]).slice(0,i+1),i,n:z.list.length,
     mode:z.mode,area:z.area,title:z.title,sec:z.seconds||0,kind:z.kind,setup:z.setup||"",tab:typeof activeTab!=="undefined"?activeTab:"",t:Date.now()}); }catch(_){} }
 function lookup(){ const id={}, k={}; const all=[].concat(ALLQ(),typeof GQ!=="undefined"?GQ:[],CALCQ); all.forEach(q=>{ if(q.id) id[q.id]=q; k[qkey(q)]=q; }); return d=>d.x?ngnPrep(d.x):d.i!=null?(id[d.i]||null):(k[d.k]||null); }
 function banner(area,id,html,go,no){ const A=$(area); if(!A) return null; A.innerHTML=`<div class="card qzres" id="${id}">${html}<div class="row" style="margin-top:8px"><button class="btn primary" data-r="go">↩ Continue</button><button class="btn" data-r="no">Start over</button></div></div>`;
   $(id).onclick=e=>{ const b=e.target.closest("button[data-r]"); if(!b) return; $(id).remove(); (b.dataset.r==="go"?go:no)(); }; return A; }
 const RQ0=ld(RQ,null), RM0=ld(RM,null);  // read once at load: only quizzes left from an earlier visit are offered
 function resOffer(){ const r=RQ0; if(r&&quiz&&!quiz.finished) return; if(!r||!arr(r.ids)||!r.n||Date.now()-(r.t||0)>21*864e5){ if(r) sv(RQ,null); return; }
   if(!banner(r.area,"qzRes",`<div class="big">↩ Continue your ${r.n}-question quiz (Q ${Math.min(r.i+1,r.n)})</div><div class="muted">${strip(r.title)}</div>`,()=>resGo(r),()=>sv(RQ,null))){ sv(RQ,null); return; }
   const nb=r.tab&&document.querySelector(`#nav button[data-t="${r.tab}"]`);
   if(nb&&r.tab!=="plan"){ toast(`↩ You have an unfinished quiz. <button class="btn" id="qzResTab" style="min-height:44px">Go to it</button>`,9000); const b=$("qzResTab"); if(b) b.onclick=()=>{ nb.click(); b.closest(".lttoast")&&b.closest(".lttoast").remove(); }; } }
 function resGo(r){ const get=lookup(), list=[], ord=[]; r.ids.forEach((d,j)=>{ const q=get(d); if(q){ list.push(q); ord.push(r.ord[j]); } });
   if(!list.length){ sv(RQ,null); toast("That quiz's questions changed, so it can't continue.",4000); return; }
   const same=list.length===r.ids.length; const st=r.setup&&$(r.setup); if(st) st.classList.add("hidden");
   resuming=true; try{ startQuiz(list,{mode:r.mode,area:r.area,title:r.title,seconds:r.sec||0,kind:r.kind,setup:r.setup||undefined}); }finally{ resuming=false; }
   const z=quiz; if(!z) return; z.seconds=r.sec||0; z.list.forEach((it,j)=>{ if(arr(ord[j])&&ord[j].length===it.order.length) it.order=ord[j]; });
   if(same){ z.picks=(r.picks||[]).slice(); z.cf=(r.cf||[]).slice(); z.i=Math.min(r.i||0,z.list.length-1); }
   if(same&&(r.i||0)>=z.list.length){ finish(false); return; } renderQ(); }
 // mock exam
 function mSave(){ try{ if(typeof mock==="undefined"||!mock||!mock.list) return;
   sv(RM,{ids:mock.list.map(x=>ref(x.q)),ord:mock.list.map(x=>x.order),picks:mock.list.map(x=>x.pick),flags:mock.list.map(x=>x.flag),i:mock.i,left:mock.left,half:mock.half,el:Date.now()-mock.start,mm:mockMin,n:mock.list.length,t:Date.now()}); }catch(_){} }
 function mOffer(){ const r=RM0; if(r&&typeof mock!=="undefined"&&mock) return; if(!r||!arr(r.ids)||!r.n||!$("mockArea")||Date.now()-(r.t||0)>21*864e5){ if(r) sv(RM,null); return; }
   banner("mockArea","qzMRes",`<div class="big">↩ Continue your ${r.n}-question mock exam (Q ${Math.min((r.i||0)+1,r.n)})</div><div class="muted">${r.mm?`⏸ The timer was paused while you were away: ${fmt(r.left)} left.`:"No timer."}</div>`,()=>mGo(r),()=>sv(RM,null)); }
 function mGo(r){ const get=lookup(), list=[]; r.ids.forEach((d,j)=>{ const q=get(d); if(q) list.push({q,order:arr(r.ord[j])?r.ord[j]:shuffle([0,1,2,3]),pick:r.picks[j]==null?null:r.picks[j],flag:!!(r.flags||[])[j]}); });
   if(!list.length){ sv(RM,null); toast("That mock exam's questions changed, so it can't continue.",4000); return; }
   mockMin=r.mm||0; mock={list,i:Math.min(r.i||0,list.length-1),left:r.left||0,half:!!r.half,start:Date.now()-(r.el||0)}; $("mockSetup").classList.add("hidden");
   clearInterval(mockInt); if(mockMin) mockInt=setInterval(()=>{ mock.left--; const t=$("mTmr"); if(t) t.textContent=fmt(mock.left); if(mock.left<=0){ clearInterval(mockInt); mSubmit(true);} },1000); mRender(); }
 if(typeof mRender==="function"){
   const _mr=mRender; mRender=function(){ _mr(); try{ if(on("keywords")) kwMark($("mockArea")); }catch(_){} mSave(); };
   const _ms=mSubmit; mSubmit=function(t){ const z=mock; sv(RM,null); _ms(t); try{ if(!z) return; const revs=$("mockArea").querySelectorAll(".review");
     z.list.filter(x=>x.pick!==0).forEach((x,j)=>{ const r=revs[j], q=x.q; if(r&&x.pick!=null&&arr(q.ew)&&q.ew[x.pick]) r.insertAdjacentHTML("beforeend",`<div class="qzew">❌ Why it's wrong: ${q.ew[x.pick]}</div>`); }); }catch(_){} }; }
 addEventListener("pagehide",()=>{ resSave(); mSave(); }); document.addEventListener("visibilitychange",()=>{ if(document.hidden){ resSave(); mSave(); } });
 setInterval(()=>{ if(typeof mock!=="undefined"&&mock) mSave(); if(quiz&&!quiz.finished&&quiz.seconds) resSave(); },10000);

 // ===== Mock Exam options =====
 if(typeof mPlan==="function"){ const _pl=mPlan; mPlan=function(){ const p=_pl(), n=+QDV("mockN"); if(!n||MP.mode!=="bp") return p;
   const tot=p.reduce((s,x)=>s+x[1],0)||1; const out=p.map(([c,k])=>[c,Math.floor(n*k/tot)]); let left=n-out.reduce((s,x)=>s+x[1],0);
   for(let j=0;left>0&&out.length;j=(j+1)%out.length){ out[j][1]++; left--; } return out; }; }
 if(typeof mPick==="function"){ const _pk=mPick; mPick=function(){ if(!QD().mockWeak) return _pk();
   const plan=mPlan(), N=plan.reduce((s,x)=>s+x[1],0), chs=new Set(plan.filter(x=>x[1]>0).map(x=>x[0])), wt={};
   Object.values(WEAK).forEach(w=>{ const t=w.topic||""; wt[t]=(wt[t]||0)+1; });
   const P=mPool().filter(q=>chs.has(q.c)).map(q=>{ const w=1+3*Math.min(3,wt[q.topic||""]||0)+(WEAK[qkey(q)]?3:0); return [Math.pow(Math.random(),1/w),q]; });
   return shuffle(P.sort((a,b)=>b[0]-a[0]).slice(0,N).map(x=>x[1])).map(q=>({q,order:shuffle([0,1,2,3]),pick:null,flag:false})); }; }
 function mockNote(){ const mp=$("mockPlan"); if(!mp) return; let e=$("qzMockNote"); const n=QDV("mockN"), w=QD().mockWeak;
   if(!n&&!w){ if(e) e.remove(); } else { if(!e){ mp.insertAdjacentHTML("afterend",'<p class="muted" id="qzMockNote" style="margin:6px 0 0"></p>'); e=$("qzMockNote"); }
     e.innerHTML=`⚙️ ${n?`<b>${n} questions</b> (blueprint mode)`:""}${n&&w?" · ":""}${w?"<b>weighted by your weak topics</b> (not exam-like)":""}. Change this in ⚙️ Settings → Quiz defaults.`; }
   const s=document.querySelector("#mpMode button.sel"); if(s) s.click(); }

 // ===== just 5 =====
 const j5=document.createElement("button"); j5.id="qzJust5"; j5.className="ltfab"; j5.textContent="▶ 5"; j5.title="Just 5 questions"; j5.setAttribute("aria-label","Start a 5-question mini quiz"); j5.style.display="none"; document.body.appendChild(j5);
 function just5(){ let weak=[]; try{ const ks=new Set(Object.keys(WEAK)); weak=shuffle(ALLQ().filter(q=>ks.has(qkey(q)))); }catch(_){}
   const pick=weak.slice(0,5); if(pick.length<5) pick.push(...shuffle(Q.filter(q=>!pick.includes(q))).slice(0,5-pick.length));
   const tab=["sprint","test"].find(t=>$(t+"Area")); if(!tab||!pick.length) return; const nb=document.querySelector(`#nav button[data-t="${tab}"]`); if(nb) nb.click();
   const st=$(tab+"Setup"); if(st) st.classList.add("hidden");
   startQuiz(pick,{mode:"learn",area:tab+"Area",title:"▶ Just 5",seconds:300,kind:"just5",setup:tab+"Setup"}); scrollTo(0,0); }
 j5.onclick=just5;

 // ===== mistake patterns (Weak Spots) =====
 const MTAGS=[["neg","🔄 Negative wording (NOT / EXCEPT / LEAST)",q=>/\b(NOT|EXCEPT|LEAST)\b/.test(strip(q.q))],["pri","🚨 Priority & who's at risk",q=>q.cp==="clinical"||!!q.risk],["trap","⚠️ Traps",q=>!!q.trap],["math","🧮 Math",q=>!!(q.math||q.mspiral)]];
 function mistakesCard(){ let c=$("qzMist"); if(!on("mistakes")){ if(c) c.remove(); return; } const ws=$("weakSum"); if(!ws) return;
   let L=[]; try{ L=wList("all"); }catch(_){}
   const rows=MTAGS.map(([id,lab,f])=>[id,lab,L.filter(f)]).filter(r=>r[2].length);
   if(!c){ ws.insertAdjacentHTML("afterend",'<div class="qzmist" id="qzMist" style="margin-top:10px"></div>'); c=$("qzMist"); }
   c.innerHTML=`<div class="big">🧩 My mistake patterns</div>`+(rows.length?rows.map(([id,lab,qs])=>`<div class="qzmrow"><span>${lab} · <b>${qs.length}</b></span><button class="btn" data-mt="${id}">Drill</button></div>`).join(""):`<p class="muted">${L.length?"Your misses don't fit a pattern yet. Nice.":"No misses yet, so no patterns."}</p>`);
   c.onclick=e=>{ const b=e.target.closest("button[data-mt]"); if(!b) return; const t=MTAGS.find(x=>x[0]===b.dataset.mt); const qs=wList("all").filter(t[2]); if(!qs.length) return;
     startQuiz(shuffle(qs),{mode:"learn",area:"weakArea",title:"🎯 Weak Spots · "+t[1],kind:"weak",setup:"weakSetup"}); }; }
 if(typeof wDraw==="function"){ const _wd=wDraw; wDraw=function(){ _wd(); try{ mistakesCard(); }catch(_){} }; }

 // ===== 🔀 Mix look-alikes (Sprint) =====
 const tok=s=>" "+String(s||"").toLowerCase().replace(/<[^>]+>/g,"").replace(/[^a-z0-9]+/g," ").trim()+" ";
 const tmatch=(q,b)=>{ const t=tok(q.topic), n=tok(b); return t.trim()&&n.trim()&&(t===n||t.includes(n)||n.includes(t)); };
 function lookPairs(){ if(typeof SORT==="undefined"||!arr(SORT)) return []; const out=[];
   SORT.forEach(s=>{ if(!arr(s.b)||s.b.length<2) return; const A=Q.filter(q=>!isNGN(q)&&tmatch(q,s.b[0])), B=Q.filter(q=>!isNGN(q)&&!A.includes(q)&&tmatch(q,s.b[1])); if(A.length&&B.length) out.push([A,B]); }); return out; }
 function lookList(n){ const P=lookPairs().map(([A,B])=>{ const a=shuffle(A), b=shuffle(B), L=[]; for(let i=0;i<Math.max(a.length,b.length);i++){ if(a[i]) L.push(a[i]); if(b[i]) L.push(b[i]); } return L; });
   const out=[]; let k=0; while(out.length<n&&P.some(L=>L.length)){ const L=P[k%P.length]; out.push(...L.splice(0,2)); k++; } return out.slice(0,n); }
 if($("sprintCh")&&lookPairs().length){ $("sprintCh").insertAdjacentHTML("beforeend",'<button class="btn" data-c="mix" title="Alternates between topics that are easy to mix up">🔀 Mix look-alikes</button>');
   $("sprint").addEventListener("click",e=>{ if(!e.target.closest("#sprintGo")||sprintCh!=="mix") return; e.stopPropagation(); e.preventDefault();
     const L=lookList(10); if(!L.length) return; $("sprintSetup").classList.add("hidden");
     startQuiz(L,{mode:"learn",area:"sprintArea",title:"Sprint: 🔀 Look-alikes",seconds:600,kind:"sprint",setup:"sprintSetup"}); },true); }

 // ===== ⚙️ Quiz defaults card =====
 function qdSync(){ const c=$("qzCard"); if(!c) return;
   c.querySelectorAll("[data-qd]").forEach(r=>{ const v=String(QDV(r.dataset.qd)); r.querySelectorAll("button[data-v]").forEach(b=>b.classList.toggle("sel",b.dataset.v===v)); });
   c.querySelectorAll("input[data-qdc]").forEach(i=>i.checked=!!QD()[i.dataset.qdc]); }
 function qdApply(k){ if(!k||k==="n"){ const b=document.querySelector(`#testLen button[data-n="${QDV("n")}"]`); if(b) b.click(); }
   if(!k||k==="mode"){ const b=document.querySelector(`#testMode button[data-m="${QDV("mode")}"]`); if(b) b.click(); }
   if(!k||k==="mockN"||k==="mockWeak") mockNote(); }
 const qc=$("qzCard");
 if(qc&&H){ qc.addEventListener("click",e=>{ const b=e.target.closest("[data-qd] button[data-v]"); if(!b) return; const k=b.parentElement.dataset.qd; QD()[k]=b.dataset.v; H.save(); lastQD=JSON.stringify(QD()); qdSync(); qdApply(k); });
   qc.addEventListener("change",e=>{ const i=e.target.closest("input[data-qdc]"); if(!i) return; if(i.checked) QD()[i.dataset.qdc]=true; else delete QD()[i.dataset.qdc]; H.save(); lastQD=JSON.stringify(QD()); qdSync(); qdApply(i.dataset.qdc); }); }

 // ===== tool on/off hook =====
 let lastQD=null;
 function hook(){ const s=JSON.stringify(QD()); if(s!==lastQD){ lastQD=s; qdSync(); qdApply(); }
   j5.style.display=on("just5")?"":"none";
   if(on("keywords")) kwMark(document); else kwClear();
   if(!on("twochoice")) showAll4(); else if(quiz&&!quiz.finished) applyTwo();
   if(!on("confidence")) unCf(true); else if(quiz&&!quiz.finished&&quiz.cf) applyCf();
   if(!on("thinkaloud")) document.querySelectorAll(".qzthink").forEach(x=>x.remove());
   else if(quiz&&!quiz.finished&&quiz.answered&&learnOK()&&QDV("rat")!=="end"){ const fb=$("fb"), it=quiz.list[quiz.i]; if(fb&&it) thinkBox(fb,it.q); }
   if(!on("undo")&&undoEl){ undoEl.remove(); undoEl=null; }
   mistakesCard(); }
 LT.hooks.push(hook); hook();
 setTimeout(()=>{ try{ resOffer(); mOffer(); }catch(e){ console.error(e); } },700);
 window.__qz={CALCQ,lookList,ngnScore,ngnOK,isNGN,ngnPrep};
})();
'''
