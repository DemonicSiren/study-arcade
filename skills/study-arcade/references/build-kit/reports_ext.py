# reports_ext.py: 🛠️ Question reports (report / hide / edit a question, fix code for Claude, RESOLVED toast),
# plus ⚙️ Settings cards for 🧹 Reset and backup and 🗑️ Clear my data.
# Add-on contract: see build_final.py ("add-on modules (v1.2.0)"). Storage: localStorage "ppxQfix" (syncs as progress).

SETTINGS_CARD = '''
  <div class="card" id="qfCard"><div class="big">🛠️ Question reports</div>
    <p class="muted" style="margin-top:4px">Questions you flagged with <b>🛠️ Report</b> in any quiz. 🙈 hidden ones are left out of every quiz, Weak Spots and the Real Exam Mix; ✏️ edited ones show your version everywhere.</p>
    <div id="qfList"></div>
    <div class="row" style="margin-top:8px"><button class="btn" id="qfCopy">📋 Copy fix code</button><button class="btn" id="qfDl">⬇️ Download .json</button></div>
    <p class="muted" style="margin:8px 0 0">Paste the code to Claude and say "fix my reported questions".</p>
    <div id="qfCode" class="hidden qfcode"></div>
  </div>
  <div class="card" id="rbCard"><div class="big">🧹 Reset and backup</div>
    <p class="muted" style="margin-top:4px">Pick what to start over. Everything else stays.</p>
    <div class="qfpick" id="rbPick">
      <label><input type="checkbox" value="weak"> 🎯 Weak Spots</label>
      <label><input type="checkbox" value="flash"> 🃏 Flashcards</label>
      <label><input type="checkbox" value="games"> 🕹️ Game scores</label>
      <label><input type="checkbox" value="tl"> 🗓️ Timeline ticks</label>
      <label><input type="checkbox" value="mock"> 🧘 Mock history</label>
    </div>
    <div class="row" style="margin-top:8px"><button class="btn" id="rbGo">🧹 Reset what I picked</button></div>
    <div class="row" style="margin-top:8px"><button class="btn" id="rbSave">⬇️ Download progress backup (.json)</button><button class="btn" id="rbLoad">⬆️ Restore from a backup file</button><input type="file" id="rbFile" accept=".json,application/json" class="hidden"></div>
    <p class="muted" style="margin:8px 0 0">The backup covers progress (scores, Weak Spots, flashcards, timeline, mock history, reports). It doesn't include lecture recordings or transcripts. Your look and tools are in the STUDYARCADE- settings code above.</p>
    <div id="rbMsg" class="muted" role="status" aria-live="polite"></div>
  </div>
  <div class="card" id="cdCard"><div class="big">🗑️ Clear my data</div>
    <p class="muted" style="margin-top:4px">What is stored where: your settings, progress, scores and question reports for this arcade live in this browser's storage on this device, and (if you are signed in to Claude) in two private records on your account, one for settings and one for progress. Nobody else can see them. Lecture recordings and transcripts you add stay on this device only.</p>
    <div class="row"><button class="btn" id="cdGo">🗑️ Clear my data</button></div>
    <div id="cdMsg" class="muted" role="status" aria-live="polite"></div>
  </div>
'''

CSS = r'''
.qrep{padding:6px 10px;font-size:.85rem;min-height:44px;min-width:44px;margin-left:6px}
.qfchip{background:#5c6bc0;color:#fff}
.qfrow{display:flex;justify-content:flex-end;flex-wrap:wrap;gap:6px;align-items:center;margin-top:6px}
.qfsheet{position:fixed;inset:0;z-index:95;background:#0008;display:flex;align-items:flex-end;justify-content:center}
.qfbox{background:var(--panel);color:var(--ink);border:2px solid var(--accent);border-radius:18px 18px 0 0;padding:14px 16px 18px;width:100%;max-width:640px;max-height:92vh;overflow:auto;box-sizing:border-box;transition:transform .2s}
.qfbox textarea,.qfbox input[type=text]{width:100%;box-sizing:border-box;background:var(--bg);color:var(--ink);border:1px solid #555;border-radius:10px;padding:9px;font:inherit;min-height:44px}
.qfbox label{display:block;margin:8px 0 4px}
.qfq{margin:8px 0;font-size:.92rem}
.qfchips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.qfchips button{border-radius:999px;padding:8px 12px;min-height:44px;font-size:.9rem}
.qfchips button[aria-pressed="true"]{background:var(--accent);color:#111;border-color:var(--accent)}
.qfchips button[aria-pressed="true"]::before{content:"✓ "}
.qfbox .row .btn{min-height:44px}
.qfeo{display:flex;gap:8px;align-items:center;margin:6px 0}
.qfeo label{display:flex;align-items:center;gap:4px;margin:0;white-space:nowrap;min-height:44px;min-width:44px}
.qfeo input[type=radio]{width:22px;height:22px}
.qfeo input[type=text]{flex:1}
.qferr{color:var(--bad);font-weight:600;margin-top:6px}
.qfnote{background:#ffb74d22;border-left:4px solid #ffb74d;padding:6px 8px;border-radius:6px;margin:6px 0;font-size:.9rem}
.qfcode{word-break:break-all;font-size:.75rem;margin-top:6px;color:var(--muted)}
.qfitem{background:var(--panel2);border-radius:12px;padding:10px;margin:8px 0}
.qfitem .row{margin-top:6px}.qfitem .btn{min-height:44px;padding:6px 12px;font-size:.88rem}
.qfst{display:inline-block;border-radius:999px;padding:2px 9px;font-size:.78rem;font-weight:700;background:#444;color:#fff;margin-right:6px}
.qfpick{display:flex;flex-wrap:wrap;gap:6px}
.qfpick label{display:flex;align-items:center;gap:6px;background:var(--panel2);border-radius:10px;padding:8px 12px;min-height:44px;box-sizing:border-box;cursor:pointer}
.qfpick input{width:20px;height:20px}
body.light .qfsheet{background:#0005}
body.light .qfbox textarea,body.light .qfbox input[type=text]{border-color:#bbb}
body.light .qfst{background:#e0e0ea;color:#222}
body.light .qfchip{background:#3949ab;color:#fff}
body.light .qfchips button[aria-pressed="true"]{color:#fff}
body.cb .qfchips button[aria-pressed="true"]{outline:3px solid currentColor;outline-offset:1px}
body.t-calm .qfbox{transition:none}
@media (max-width:520px){.qfbox{padding:12px 12px 16px;border-radius:14px 14px 0 0}.qrep{padding:6px 8px}}
'''

JS = r'''
// ---------- 🛠️ QUESTION REPORTS ----------
(()=>{
 const FK="ppxQfix";
 const REASONS=["The answer key is wrong","Two answers could be right","Typo or confusing wording","Makes no sense (the question or its answer doesn't add up)","Contradicts my slides or teacher","Not on my exam","Other"];
 const today=()=>{ const d=new Date(); return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0"); };
 const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 const plain=s=>{ const t=document.createElement("template"); t.innerHTML=String(s==null?"":s); return (t.content.textContent||"").replace(/\s+/g," ").trim(); };
 const toast=(h,ms)=>{ const L=window.__lt; if(L&&L.toast) return L.toast(h,ms);
   const d=document.createElement("div"); d.className="lttoast"; d.innerHTML=h; document.body.appendChild(d); if(ms) setTimeout(()=>d.remove(),ms); return d; };
 let FX={v:2,r:{}};
 function load(){ try{ const o=JSON.parse(localStorage.getItem(FK)||"null"); FX=(o&&o.r&&typeof o.r==="object")?o:{v:2,r:{}}; }catch(_){ FX={v:2,r:{}}; } }
 function store(){ try{ localStorage.setItem(FK,JSON.stringify(FX)); }catch(_){} }
 const qk=q=>(typeof qkey==="function"?qkey(q):plain(q.q).slice(0,140));
 const rkey=q=>q._rk||q.id||qk(q);
 const rep=q=>FX.r[rkey(q)];
 const isHidden=q=>{ const r=rep(q); return !!(r&&r.hide); };
 function status(r){ if(r.status==="resolved") return "resolved"; return r.edit?"edited":r.hide?"hidden":"open"; }
 // ----- pools -----
 const POOLS=()=>[typeof Q!=="undefined"?Q:null,typeof NCX!=="undefined"?NCX:null,typeof GQ!=="undefined"?GQ:null,typeof CPQ!=="undefined"?CPQ:null,
   typeof TRQ!=="undefined"?TRQ:null,typeof SNQZ!=="undefined"?SNQZ:null,typeof SNQ!=="undefined"?SNQ:null].concat(window.__qpools||[]).filter(a=>Array.isArray(a));
 const STASH=new Map(); // pool array -> [{q,i}] removed because hidden
 function fixQ(q){ if(!q||typeof q!=="object") return q; if(!q._rk) q._rk=q.id||qk(q); const r=FX.r[q._rk];
   if(r&&r.edit){ if(!q._orig) q._orig={q:q.q,o:(q.o||[]).slice(),e:q.e}; q.q=r.edit.q; q.o=r.edit.o.slice(); q.e=r.edit.e; q._ed=1; }
   else if(q._ed&&q._orig){ q.q=q._orig.q; q.o=q._orig.o.slice(); q.e=q._orig.e; q._ed=0; }
   return q; }
 function applyAll(){
   const pools=POOLS();
   pools.forEach(a=>a.forEach(q=>{ if(q&&!q._rk) q._rk=q.id||qk(q); }));
   let wk=false; const W=(typeof WEAK!=="undefined"&&WEAK)?WEAK:null;
   pools.forEach(a=>{ const st=STASH.get(a)||[]; st.sort((x,y)=>x.i-y.i).forEach(x=>a.splice(Math.min(x.i,a.length),0,x.q)); const out=[];
     for(let i=0;i<a.length;i++){ if(isHidden(a[i])){ out.push({q:a[i],i}); if(W){ const k=qk(a[i]); if(W[k]){ delete W[k]; wk=true; } } a.splice(i,1); i--; } }
     out.forEach((x,j)=>x.i+=j); STASH.set(a,out); });
   pools.forEach(a=>a.forEach(q=>{ const before=qk(q); fixQ(q); const after=qk(q); if(W&&before!==after&&W[before]){ W[after]=W[before]; delete W[before]; wk=true; } }));
   STASH.forEach(st=>st.forEach(x=>fixQ(x.q)));
   try{ if(typeof QMAP!=="undefined") QMAP=null; }catch(_){}
   try{ if(wk&&typeof wSave==="function") wSave(); if(typeof wBadge==="function") wBadge(); if(typeof wDraw==="function") wDraw(); }catch(_){}
   try{ if(typeof cpFill==="function") cpFill(); }catch(_){}
   ["ncxCh","cpqCh"].forEach(id=>{ try{ const e=$(id); const s=e&&(e.querySelector(".sel")||e.querySelector("button")); if(s) s.click(); }catch(_){} });
   drawList();
 }
 function findQ(k){ for(const a of POOLS()) for(const q of a) if(rkey(q)===k) return q; for(const st of STASH.values()) for(const x of st) if(rkey(x.q)===k) return x.q; return null; }
 function upsert(q){ const k=rkey(q); let r=FX.r[k]; const now=today();
   if(!r){ const o=q._orig||{q:q.q,o:q.o||[],e:q.e};
     r=FX.r[k]={id:q.id||k,key:k,status:"open",hide:false,reasons:[],note:"",snap:{q:plain(o.q),o:o.o.map(plain),e:plain(o.e),c:q.c,topic:plain(q.topic||""),t:q.t?1:0},edit:null,created:now,updated:now,resolved:null}; }
   r.updated=now; return r; }
 // ----- quiz hooks -----
 const REPQ={};
 function chipsFor(q){ const r=rep(q); if(!r) return ""; return (r.edit?' <span class="chip qfchip">✏️ edited by you</span>':"")+(status(r)!=="resolved"||r.hide?' <span class="chip qfchip">🛠️ Reported</span>':""); }
 function btnFor(q){ const k=rkey(q); REPQ[k]=q; return `<button class="btn qrep" data-qrep="${esc(k)}" aria-label="Report a problem with this question">🛠️ Report</button>`; }
 function addHeader(){ const z=quiz; if(!z||z.finished||!z.list||!z.list[z.i]) return; const A=$(z.area); if(!A) return; const row=A.querySelector(".card .row"); if(!row||row.querySelector(".qrep")) return;
   const q=z.list[z.i].q; if(row.children[0]) row.children[0].insertAdjacentHTML("beforeend",chipsFor(q)); row.insertAdjacentHTML("beforeend",btnFor(q)); }
 function addReview(area,qs){ const A=$(area); if(!A) return; [...A.querySelectorAll(".review")].forEach((d,i)=>{ const q=qs[i]; if(!q||d.querySelector(".qrep")) return; d.insertAdjacentHTML("beforeend",`<div class="qfrow">${chipsFor(q)}${btnFor(q)}</div>`); }); }
 if(typeof renderQ==="function"){ const _rq=renderQ; renderQ=function(){ const v=_rq.apply(this,arguments); try{ addHeader(); }catch(_){} return v; }; }
 if(typeof startQuiz==="function"){ const _sq=startQuiz; startQuiz=function(list,opts){ let L=Array.isArray(list)?list:[];
   if(L.length){ const k=L.filter(q=>!isHidden(q)); if(!k.length){ toast("🙈 Every question here is one you hid. Un-hide them in ⚙️ Settings → 🛠️ Question reports.",6000); return; } L=k; L.forEach(fixQ); }
   return _sq.call(this,L,opts); }; }
 if(typeof finish==="function"){ const _fi=finish; finish=function(){ const z=quiz; const v=_fi.apply(this,arguments);
   try{ if(z&&!z.finished&&z.list){ const done=z.list.slice(0,z.picks.length); addReview(z.area,done.filter((it,i)=>z.picks[i]!==0).map(it=>it.q)); } }catch(_){} return v; }; }
 if(typeof mSubmit==="function"){ const _ms=mSubmit; mSubmit=function(){ const z=(typeof mock!=="undefined")?mock:null; const v=_ms.apply(this,arguments);
   try{ if(z&&z.list) addReview("mockArea",z.list.filter(x=>x.pick!==0).map(x=>x.q)); }catch(_){} return v; }; }
 // ----- sheet -----
 let SH=null, LASTF=null;
 function close(){ if(SH){ SH.remove(); SH=null; } if(LASTF&&LASTF.focus) try{ LASTF.focus(); }catch(_){} }
 function sheet(inner){ if(SH) SH.remove(); LASTF=document.activeElement; SH=document.createElement("div"); SH.className="qfsheet"; SH.id="qfSheet";
   SH.innerHTML=`<div class="qfbox" role="dialog" aria-modal="true" aria-labelledby="qfT">${inner}</div>`; document.body.appendChild(SH);
   SH.addEventListener("click",e=>{ if(e.target===SH) close(); });
   SH.addEventListener("keydown",e=>{ e.stopPropagation(); if(e.key==="Escape") close(); });
   const x=SH.querySelector("#qfX"); if(x) x.onclick=close; return SH; }
 function current(q){ return quiz&&!quiz.finished&&quiz.list&&quiz.list[quiz.i]&&rkey(quiz.list[quiz.i].q)===rkey(q); }
 function openReport(q){ const r=rep(q); const sel=new Set(r?r.reasons:[]);
   const s=sheet(`<div class="row" style="justify-content:space-between;align-items:center"><b id="qfT" class="big">🛠️ Report this question</b><button class="btn" id="qfX" aria-label="Close">✕</button></div>
    <div class="qfq muted">${esc(plain(q.q).slice(0,220))}</div>
    <div><b>What's wrong?</b> <span class="muted">(pick one or more)</span></div>
    <div class="qfchips" role="group" aria-label="What's wrong">${REASONS.map((t,i)=>`<button class="btn" data-ri="${i}" aria-pressed="${sel.has(t)}">${esc(t)}</button>`).join("")}</div>
    <label for="qfNote">Note <span class="muted">(optional)</span></label><textarea id="qfNote" rows="2" maxlength="600" placeholder="e.g. my slides say 5.0, not 5.5">${esc(r?r.note:"")}</textarea>
    <div class="row" style="margin-top:10px"><button class="btn primary" id="qfSend">📬 Send to Claude</button><button class="btn" id="qfHide">🙈 Hide it</button><button class="btn" id="qfFix">✏️ Fix it myself</button></div>
    <div id="qfMsg" class="qferr" role="alert"></div>`);
   s.querySelector(".qfchips").onclick=e=>{ const b=e.target.closest("button[data-ri]"); if(!b) return; b.setAttribute("aria-pressed",b.getAttribute("aria-pressed")==="true"?"false":"true"); };
   const pick=()=>[...s.querySelectorAll(".qfchips button[aria-pressed=true]")].map(b=>REASONS[+b.dataset.ri]);
   const keep=()=>{ const r=upsert(q); r.reasons=pick(); r.note=$("qfNote").value.trim().slice(0,600); if(r.status==="resolved") r.status="open"; r.resolved=null; return r; };
   $("qfSend").onclick=()=>{ if(!pick().length&&!$("qfNote").value.trim()){ $("qfMsg").textContent="Pick at least one reason (or write a note)."; return; }
     const r=keep(); r.status=status(r); store(); close(); refreshCurrent(q); drawList(); toast("📬 Saved. Copy the fix code in ⚙️ Settings → 🛠️ Question reports and paste it to Claude.",5000); };
   $("qfHide").onclick=()=>{ const r=keep(); r.hide=true; r.status=status(r); store(); close(); const cur=current(q); applyAll(); toast("🙈 Hidden. It won't come up again in any quiz. Un-hide it in ⚙️ Settings.",5000); if(cur) skipCurrent(); };
   $("qfFix").onclick=()=>{ const r=keep(); r.status=status(r); store(); openEditor(q); };
   const f=s.querySelector(".qfchips button"); if(f) f.focus(); }
 function refreshCurrent(q){ if(current(q)&&!quiz.answered) renderQ(); else document.querySelectorAll(`.qrep[data-qrep="${CSS.escape(rkey(q))}"]`).forEach(b=>{ const p=b.parentElement; if(p&&!p.querySelector(".qfchip")) b.insertAdjacentHTML("beforebegin",chipsFor(q)); }); }
 function skipCurrent(){ const z=quiz; z.list.splice(z.i,1); z.picks.length=Math.min(z.picks.length,z.i);
   if(z.i<z.list.length) renderQ(); else if(z.list.length) finish(false); else { const a=$(z.area); quiz=null; if(a) a.innerHTML=""; const s=$(z.setup||""); if(s) s.classList.remove("hidden"); } }
 function openEditor(q){ const r=rep(q); const cur=r&&r.edit?r.edit:(q._orig||{q:q.q,o:q.o,e:q.e}); const orig=q._orig||{q:q.q,o:q.o,e:q.e};
   const s=sheet(`<div class="row" style="justify-content:space-between;align-items:center"><b id="qfT" class="big">✏️ Fix it myself</b><button class="btn" id="qfX" aria-label="Close">✕</button></div>
    ${q.t?'<div class="qfnote">🍎 This is your teacher\'s question. Your version shows in your quizzes; the original stays on record.</div>':""}
    <label for="qfeQ"><b>Question</b></label><textarea id="qfeQ" rows="3">${esc(plain(cur.q))}</textarea>
    <fieldset style="border:0;padding:0;margin:8px 0"><legend><b>Options</b> <span class="muted">(tick the correct one)</span></legend>
    ${[0,1,2,3].map(i=>`<div class="qfeo"><label for="qfeC${i}"><input type="radio" name="qfeC" id="qfeC${i}" value="${i}" ${i===0?"checked":""}> ✓</label><input type="text" id="qfeO${i}" aria-label="Option ${i+1}" value="${esc(plain((cur.o||[])[i]))}"></div>`).join("")}</fieldset>
    <label for="qfeE"><b>Why</b> <span class="muted">(rationale)</span></label><textarea id="qfeE" rows="3">${esc(plain(cur.e))}</textarea>
    <div class="row" style="margin-top:10px"><button class="btn primary" id="qfeSave">💾 Save my version</button>${r&&r.edit?'<button class="btn" id="qfeRestore">↩ Restore original</button>':""}<button class="btn" id="qfeCancel">Cancel</button></div>
    <div id="qfeMsg" class="qferr" role="alert"></div>`);
   $("qfeCancel").onclick=close;
   if($("qfeRestore")) $("qfeRestore").onclick=()=>{ restore(rkey(q)); close(); };
   $("qfeSave").onclick=()=>{ const m=$("qfeMsg"); const stem=$("qfeQ").value.trim(); const opts=[0,1,2,3].map(i=>$("qfeO"+i).value.trim());
     const ck=[...s.querySelectorAll('input[name="qfeC"]:checked')]; const why=$("qfeE").value.trim();
     if(!stem){ m.textContent="The question can't be empty."; return; }
     if(opts.some(o=>!o)){ m.textContent="All 4 options need text."; return; }
     if(new Set(opts.map(o=>o.toLowerCase())).size!==4){ m.textContent="Two options are the same. Make all 4 different."; return; }
     if(ck.length!==1){ m.textContent="Tick exactly one correct option."; return; }
     const c=+ck[0].value; const ord=[c].concat([0,1,2,3].filter(i=>i!==c));
     const asHtml=(txt,list)=>{ const hit=(list||[]).find(h=>plain(h)===txt); return hit!=null?hit:esc(txt); };
     const ed={q:asHtml(stem,[orig.q]),o:ord.map(i=>asHtml(opts[i],orig.o)),e:asHtml(why,[orig.e])};
     const same=ed.q===orig.q&&ed.e===orig.e&&ed.o.every((x,i)=>x===orig.o[i]);
     const rr=upsert(q); rr.edit=same?null:ed; if(rr.status==="resolved") rr.status="open"; rr.status=status(rr); store(); close();
     const wasCur=current(q)&&!quiz.answered; applyAll(); if(wasCur) renderQ();
     toast(same?"↩ That matches the original, so nothing was changed.":"✏️ Saved. Your version shows in every quiz on this account.",5000); };
   const f=$("qfeQ"); if(f) f.focus(); }
 function restore(k){ const r=FX.r[k]; if(!r) return; r.edit=null; r.status=status(r); r.updated=today(); store(); const q=findQ(k); const wasCur=q&&current(q)&&!quiz.answered; applyAll(); if(wasCur) renderQ(); toast("↩ Original question restored.",4000); }
 function unhide(k){ const r=FX.r[k]; if(!r) return; r.hide=false; r.status=status(r); r.updated=today(); store(); applyAll(); toast("👀 It's back in your quizzes.",4000); }
 document.addEventListener("click",e=>{ const b=e.target.closest(".qrep"); if(!b) return; const q=REPQ[b.dataset.qrep]||findQ(b.dataset.qrep); if(q) openReport(q); });
 // ----- settings list + exports -----
 const STL={open:"📬 Sent",hidden:"🙈 Hidden",edited:"✏️ Edited",resolved:"✅ Resolved"};
 const ACT={fix:"fixed",remove:"removed",keep:"kept",ask:"needs your call"};
 function drawList(){ const L=$("qfList"); if(!L) return; const rs=Object.values(FX.r).sort((a,b)=>(b.updated||"").localeCompare(a.updated||""));
   if(!rs.length){ L.innerHTML='<p class="muted">No reports yet. Tap 🛠️ Report on any question that looks wrong.</p>'; return; }
   L.innerHTML=rs.map(r=>{ const st=status(r); const has=!!findQ(r.key);
     return `<div class="qfitem" data-k="${esc(r.key)}"><span class="qfst">${STL[st]||st}</span>${r.hide&&st==="resolved"?'<span class="qfst">🙈 Hidden</span>':""}${r.edit&&st==="resolved"?'<span class="qfst">✏️ Edited</span>':""}<b>${esc((r.snap&&r.snap.q||"").slice(0,160))}</b>
      ${r.reasons&&r.reasons.length?`<div class="muted" style="font-size:.85rem">${r.reasons.map(esc).join(" · ")}</div>`:""}${r.note?`<div style="font-size:.85rem">📝 ${esc(r.note)}</div>`:""}
      ${r.resolved?`<div style="font-size:.85rem">🛠️ Claude ${esc(ACT[r.resolved.action]||r.resolved.action)}${r.resolved.why?": "+esc(r.resolved.why):""}</div>`:""}
      <div class="row">${r.edit?'<button class="btn" data-qa="restore">↩ Restore</button>':""}${r.hide?'<button class="btn" data-qa="unhide">👀 Un-hide</button>':""}${has?'<button class="btn" data-qa="edit">✏️ Edit</button>':""}</div></div>`; }).join(""); }
 document.addEventListener("click",e=>{ const b=e.target.closest("#qfList button[data-qa]"); if(!b) return; const k=b.closest(".qfitem").dataset.k;
   if(b.dataset.qa==="restore") restore(k); else if(b.dataset.qa==="unhide") unhide(k); else { const q=findQ(k); if(q) openEditor(q); } });
 function payload(){ const ed=x=>x?{q:plain(x.q),o:x.o.map(plain),e:plain(x.e)}:null;
   return {version:2,kind:"studyfix",subject:typeof ARCADE_SUBJECT!=="undefined"?ARCADE_SUBJECT:"",built:typeof BUILD_DATE!=="undefined"?BUILD_DATE:"",made:today(),
     reports:Object.values(FX.r).filter(r=>status(r)!=="resolved").map(r=>({id:r.id,status:status(r),reasons:r.reasons||[],note:r.note||"",snap:r.snap,edit:ed(r.edit),created:r.created,updated:r.updated,resolved:r.resolved||null}))}; }
 const code=()=>"STUDYFIX-"+btoa(unescape(encodeURIComponent(JSON.stringify(payload()))));
 // file saves: artifact "downloads" capability first, plain link as fallback (standalone file)
 if(!window.__arcadeSave){ let DLP=null; const getDL=()=>DLP||(DLP=(window.claude&&typeof claude.use==="function")?claude.use("downloads").catch(()=>null):Promise.resolve(null));
   setTimeout(getDL,0);
   window.__arcadeSave=async(name,text,mime)=>{ const dl=await Promise.race([getDL(),new Promise(r=>setTimeout(()=>r(undefined),1500))]);
     if(dl){ try{ await dl.save({filename:name,data:text}); return "saved"; }catch(e){ return (e&&e.code==="declined")?"declined":"failed"; } }
     try{ const u=URL.createObjectURL(new Blob([text],{type:mime||"application/json"})); const a=document.createElement("a"); a.href=u; a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u),4000); return "saved"; }catch(_){ return "failed"; } }; }
 async function dl(name,text){ return (await window.__arcadeSave(name,text,"application/json"))==="saved"; }
 (()=>{ const c=$("qfCopy"); if(!c) return;
   c.onclick=async()=>{ const p=payload(), box=$("qfCode"); if(!p.reports.length){ box.classList.remove("hidden"); box.textContent="Nothing to send yet: no open, hidden or edited reports."; return; }
     const t=code(); box.textContent=t; box.classList.remove("hidden");
     try{ await navigator.clipboard.writeText(t); c.textContent="✅ Copied"; setTimeout(()=>c.textContent="📋 Copy fix code",2500); }catch(_){ box.insertAdjacentText("afterbegin","Select and copy this: "); } };
   $("qfDl").onclick=async()=>{ const p=payload(); if(!await dl("study-fix-"+today()+".json",JSON.stringify(p,null,1))){ const box=$("qfCode"); box.textContent=JSON.stringify(p); box.classList.remove("hidden"); } }; })();
 // ----- RESOLVED (Claude's decisions embedded by the build) -----
 function resolvedPass(){ const RS=(typeof RESOLVED!=="undefined"&&RESOLVED&&typeof RESOLVED==="object")?RESOLVED:{}; const n={fix:0,remove:0,keep:0,ask:0}; let N=0;
   Object.values(FX.r).forEach(r=>{ const d=RS[r.id]||RS[r.key]; if(!d||!d.action) return; const o=r.resolved;
     if(o&&o.action===d.action&&(o.date||"")===(d.date||"")&&(o.why||"")===(d.why||"")) return;
     r.resolved={action:d.action,why:d.why||"",date:d.date||""}; N++; n[d.action]=(n[d.action]||0)+1;
     if(d.action==="fix"||d.action==="remove"){ r.hide=false; r.edit=null; r.status="resolved"; }
     else if(d.action==="keep") r.status="resolved"; /* "ask": the student's hide/edit choice stays */ });
   if(!N) return; store();
   const parts=[`${n.fix} fixed`,`${n.remove} removed`,`${n.keep} kept`].concat(n.ask?[`${n.ask} need${n.ask>1?"":"s"} your call`]:[]);
   const t=toast(`🛠️ Claude reviewed ${N} reported question${N>1?"s":""}: ${parts.join(", ")} <button class="btn" id="qfWhy" style="padding:4px 10px">(tap to see why)</button>`,20000);
   const w=$("qfWhy"); if(w) w.onclick=()=>{ const nb=document.querySelector('#nav button[data-t="settings"]'); if(nb) nb.click(); const c=$("qfCard"); if(c) c.scrollIntoView(); if(t&&t.remove) t.remove(); }; }
 load(); resolvedPass(); applyAll();
 window.__qfix={hidden:isHidden,apply:fixQ,key:rkey,refresh:()=>{ load(); applyAll(); },data:()=>FX};
})();

// ---------- 🧹 RESET + BACKUP, 🗑️ CLEAR MY DATA ----------
(()=>{
 const PK0=["ppArcadeFinal","ppGamesFinal","ppMockFinal","ppDoneFinal","ppWeakFinal","ppFinalDate"];
 const LS=window.localStorage; const isPK=k=>PK0.includes(k)||/^ppx[A-Z]/.test(k);
 const keys=f=>{ const o=[]; try{ for(let i=0;i<LS.length;i++){ const k=LS.key(i); if(f(k)) o.push(k); } }catch(_){} return o; };
 const set=(k,v)=>{ try{ LS.setItem(k,v); }catch(_){} };
 const msg=(id,t)=>{ const e=$(id); if(e) e.textContent=t; };
 const twoTap=(b,label,armLabel,fn)=>{ if(!b) return; b.onclick=()=>{ if(b.dataset.arm!=="1"){ b.dataset.arm="1"; b.textContent=armLabel; clearTimeout(b._t); b._t=setTimeout(()=>{ b.dataset.arm=""; b.textContent=label; },8000); return; }
   clearTimeout(b._t); b.dataset.arm=""; b.textContent=label; fn(); }; };
 // reset
 const RESET={
   weak:()=>{ try{ WEAK={}; wSave(); wBadge(); if(typeof wDraw==="function") wDraw(); }catch(_){ set("ppWeakFinal","{}"); } },
   flash:()=>{ try{ DN.flash={}; dSave(); }catch(_){} keys(k=>/^ppxSrs/.test(k)).forEach(k=>{ try{ LS.removeItem(k); }catch(_){} }); try{ if(typeof buildDeck==="function") buildDeck(); }catch(_){} },
   games:()=>{ try{ Object.keys(GB).forEach(k=>delete GB[k]); }catch(_){} set("ppGamesFinal","{}"); },
   tl:()=>{ try{ DN.tl={}; dSave(); if(typeof tlDraw==="function") tlDraw(); }catch(_){} },
   mock:()=>{ try{ MOCKH.length=0; }catch(_){} set("ppMockFinal","[]"); try{ if(typeof mHist==="function") mHist(); }catch(_){} } };
 const NAMES={weak:"Weak Spots",flash:"flashcards",games:"game scores",tl:"timeline ticks",mock:"mock history"};
 const picked=()=>[...document.querySelectorAll("#rbPick input:checked")].map(i=>i.value);
 const rb=$("rbGo");
 if(rb){ rb.addEventListener("click",e=>{ if(!picked().length){ e.stopImmediatePropagation(); msg("rbMsg","Tick at least one thing to reset first."); } },true);
   twoTap(rb,"🧹 Reset what I picked","Tap again to reset",()=>{ const p=picked(); p.forEach(k=>{ try{ RESET[k](); }catch(_){} });
     document.querySelectorAll("#rbPick input").forEach(i=>i.checked=false); msg("rbMsg","✅ Reset: "+p.map(k=>NAMES[k]).join(", ")+"."); }); }
 // backup
 const subj=typeof ARCADE_SUBJECT!=="undefined"?ARCADE_SUBJECT:"";
 const d0=()=>new Date().toISOString().slice(0,10);
 const sv=$("rbSave"); if(sv) sv.onclick=()=>{ const o={kind:"study-arcade-backup",version:2,subject:subj,made:d0(),keys:{}}; keys(isPK).forEach(k=>{ o.keys[k]=LS.getItem(k); });
   const txt=JSON.stringify(o); window.__arcadeSave("study-arcade-backup-"+d0()+".json",txt,"application/json").then(r=>msg("rbMsg", r==="saved"?"⬇️ Backup saved ("+Object.keys(o.keys).length+" parts).":r==="declined"?"Backup not saved (you said no).":"Downloads are blocked here. Use account sync, or open the arcade in its own tab and try again.")); };
 const ld=$("rbLoad"), fi=$("rbFile");
 if(ld&&fi){ ld.onclick=()=>fi.click(); fi.onchange=()=>{ const f=fi.files&&fi.files[0]; if(!f) return; const rd=new FileReader();
   rd.onload=()=>{ try{ const o=JSON.parse(rd.result); if(!o||o.kind!=="study-arcade-backup"||!o.keys) throw 0; let n=0;
       Object.entries(o.keys).forEach(([k,v])=>{ if(isPK(k)&&typeof v==="string"){ set(k,v); n++; } });
       msg("rbMsg","✅ Restored "+n+" parts. Reloading…"); setTimeout(()=>location.reload(),900); }
     catch(_){ msg("rbMsg","⚠️ That file isn't a Study Arcade backup."); } fi.value=""; };
   rd.readAsText(f); }; }
 // clear my data
 twoTap($("cdGo"),"🗑️ Clear my data","⚠️ Tap again to delete everything",async()=>{ msg("cdMsg","Deleting…"); window.__ppClearing=true;
   const local=keys(k=>/^pp/.test(k)); local.forEach(k=>{ try{ LS.removeItem(k); }catch(_){} });
   try{ for(let i=sessionStorage.length-1;i>=0;i--){ const k=sessionStorage.key(i); if(/^pp/.test(k)) sessionStorage.removeItem(k); } }catch(_){}
   try{ if(window.__lecWipe) await window.__lecWipe(); }catch(_){}
   let acct="";
   try{ if(window.claude&&claude.use){ const [db,user]=await Promise.all([claude.use("db"),claude.use("user")]);
       if(db&&user){ const id=await user.id(); const col=db.collection("data/users/"+id); await Promise.all([col.doc("arcadeProgress").set({__v:2,__wiped:Date.now()}),col.doc("arcadeSettings").set({})]); acct=" and from your Claude account"; } } }
   catch(_){ acct=" (your account copy could not be reached, so it may come back when you go online; try again then)"; }
   local.forEach(k=>{ try{ LS.removeItem(k); }catch(_){} });
   msg("cdMsg","✅ Deleted from this device"+acct+". Reloading…"); setTimeout(()=>location.reload(),1200); });
})();
'''
