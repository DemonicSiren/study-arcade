PLAN_CARD = '''  <div class="card" id="myProg"><div class="row" style="justify-content:space-between;align-items:center"><div class="big">📊 My progress</div><span class="muted" id="myProgSync" style="font-size:.85rem"></span></div>
    <div class="pgrid" id="myProgGrid"></div></div>
'''
CSS = '''
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:8px;margin-top:8px}
.pgrid div{background:var(--panel2);border-radius:12px;padding:10px;text-align:center}
.pgrid b{display:block;font-size:1.35rem}.pgrid span{font-size:.8rem;color:var(--muted)}
@media (max-width:520px){.pgrid{grid-template-columns:repeat(3,minmax(0,1fr))}.pgrid b{font-size:1.1rem}}
'''
JS = r'''
// ---------- PROGRESS + SCORES: SYNC TO ACCOUNT ----------
// Every progress key is merged item by item (a ticked note, a weak spot, a card, a game record), newest change wins,
// deletions included. XP is a per-device counter that adds up, so two devices played at once never lose points.
// Each device pulls when the page opens, before every upload, and when you come back to the tab.
(()=>{
 const PK0=["ppArcadeFinal","ppGamesFinal","ppMockFinal","ppDoneFinal","ppWeakFinal","ppFinalDate"];
 // add-on progress keys: any localStorage key starting "ppx" + a capital letter (e.g. ppxSrs, ppxQfix) syncs too
 const isPK=k=>PK0.includes(k)||/^ppx[A-Z]/.test(k);
 const LS=window.localStorage, proto=Storage.prototype, oSet=proto.setItem, oRem=proto.removeItem;
 const allPK=R=>{ const s=new Set(PK0); try{ for(let i=0;i<LS.length;i++){ const k=LS.key(i); if(isPK(k)) s.add(k); } }catch(_){} if(R) Object.keys(R).forEach(k=>{ if(isPK(k)) s.add(k); }); return [...s]; };
 const SEP="\u0001", XK="ppArcadeFinal", MK="ppSyncMeta", J=v=>JSON.stringify(v);
 const get=k=>{ try{ return LS.getItem(k); }catch(_){ return null; } };
 const xpOf=s=>{ try{ return (JSON.parse(s)||{}).xp||0; }catch(_){ return 0; } };
 // a stored value as a flat map of paths: top-level keys, plus one level down for objects; array items keyed by content
 function flat(k,s){ const o={}; if(s==null) return {o,kind:null}; let v;
   try{ v=JSON.parse(s); }catch(_){ o[""]=s; return {o,kind:"raw"}; }
   if(Array.isArray(v)){ v.forEach(x=>{ o["#"+J(x)]=x; }); return {o,kind:"arr"}; }
   if(v&&typeof v==="object"){ for(const a in v){ if(k===XK&&a==="xp") continue; const x=v[a];
       if(x&&typeof x==="object"&&!Array.isArray(x)){ o[a+SEP]=1; for(const b in x) o[a+SEP+b]=x[b]; } else o[a]=x; }
     return {o,kind:"obj"}; }
   o[""]=v; return {o,kind:"val"}; }
 function unflat(k,o,kind){
   if(kind==="raw") return o[""]==null?"":String(o[""]); if(kind==="val") return J(o[""]);
   if(kind==="arr"){ const a=Object.keys(o).map(p=>o[p]); const tm=x=>x&&typeof x==="object"?(x.d||x.t||x.at||0):0;
     if(a.length&&a.every(x=>typeof tm(x)==="number"&&tm(x)>0)) a.sort((x,y)=>tm(x)-tm(y)); return J(a); }
   const v={}; for(const p in o){ const i=p.indexOf(SEP); if(i<0){ v[p]=o[p]; continue; } const a=p.slice(0,i), b=p.slice(i+1); if(!v[a]||typeof v[a]!=="object") v[a]={}; if(b) v[a][b]=o[p]; }
   if(k===XK) v.xp=xpTotal(); return J(v); }
 // ----- this device's sync notes: an id, a time for every path, and the XP counters -----
 let M=null; try{ M=JSON.parse(get(MK)||"null"); }catch(_){}
 if(!M||!M.p){ let T={}; try{ T=JSON.parse(get("ppSyncTimes")||"{}"); }catch(_){}
   M={dev:"d"+Math.random().toString(36).slice(2,10),p:{},xp:{e:0,d:{}}};
   allPK().forEach(k=>{ const v=get(k); if(v==null) return; const t=T[k]||1; M.p[k]={}; Object.keys(flat(k,v).o).forEach(pa=>{ M.p[k][pa]=t; }); });
   const x0=xpOf(get(XK)); if(x0) M.xp.d["base"]=x0; M.mig=1; }
 function xpTotal(){ let n=0; for(const d in M.xp.d) n+=M.xp.d[d]||0; return n; }
 const saveM=()=>{ try{ oSet.call(LS,MK,J(M)); }catch(_){} };
 saveM();
 // what the page's own code last loaded or wrote for each key (a page write is diffed against this, then laid on top of the merged copy)
 const PREV={}; allPK().forEach(k=>{ PREV[k]=get(k); });
 let REF=null, pushT=0, chkT=0, busy=false;
 const msg=t=>{ ["myProgSync","syncPr"].forEach(id=>{ const e=$(id); if(e) e.textContent=t; }); };
 function local(k,before,v){ if(window.__ppClearing) return null; const now=Date.now(), P=M.p[k]=M.p[k]||{};
   if(k===XK){ const ox=xpOf(PREV[k]), nx=v==null?0:xpOf(v);
     if(nx<ox) M.xp={e:now,d:{[M.dev]:nx}}; else if(nx>ox) M.xp.d[M.dev]=(M.xp.d[M.dev]||0)+(nx-ox); }
   const a=flat(k,PREV[k]).o, n=flat(k,v), c=flat(k,before); PREV[k]=v;
   if(v==null){ Object.keys(c.o).concat(Object.keys(a)).forEach(p=>{ P[p]=now; }); saveM(); return null; }
   const o=c.kind?c.o:{};
   for(const p in n.o) if(!(p in a)||J(a[p])!==J(n.o[p])){ o[p]=n.o[p]; P[p]=now; }
   for(const p in a) if(!(p in n.o)){ delete o[p]; P[p]=now; }
   saveM(); return unflat(k,o,n.kind||c.kind); }
 proto.setItem=function(k,v){ if(this!==LS||!isPK(k)) return oSet.call(this,k,v);
   const before=get(k); oSet.call(this,k,v);
   try{ const m=local(k,before,String(v)); if(m!=null&&m!==String(v)) oSet.call(LS,k,m); push(); drawProg(); }catch(_){} };
 proto.removeItem=function(k){ if(this!==LS||!isPK(k)) return oRem.call(this,k);
   const before=get(k); oRem.call(this,k); try{ local(k,before,null); push(); }catch(_){} };
 // ----- merge the account copy into this device -----
 function mergeIn(R){ const ch=[]; const W=R.__wiped||0; let ahead=false;
   let rx=R.__xp; if(!rx&&R[XK]&&typeof R[XK].v==="string"){ const x=xpOf(R[XK].v); if(x) rx={e:0,d:{base:x}}; } if(W>M.xp.e) M.xp={e:W,d:{}};
   // first sync after upgrading: this device's old XP total may already be in the account, so take the account's counters
   // and add only what this device has beyond them
   if(M.mig&&rx&&rx.d){ const L0=xpTotal(); M.xp={e:rx.e||0,d:Object.assign({},rx.d)}; const extra=L0-xpTotal(); if(extra>0) M.xp.d[M.dev]=(M.xp.d[M.dev]||0)+extra; M.mig=0; }
   else if(rx&&rx.d){ if(rx.e>M.xp.e) M.xp={e:rx.e,d:Object.assign({},rx.d)}; else if(rx.e===M.xp.e) for(const d in rx.d) M.xp.d[d]=Math.max(M.xp.d[d]||0,rx.d[d]||0); }
   for(const k of allPK(R)){ const r=R[k]&&typeof R[k]==="object"?R[k]:null, before=get(k);
     const L=flat(k,before), Rf=r&&typeof r.v==="string"?flat(k,r.v):{o:{},kind:null}, Lp=M.p[k]=M.p[k]||{}, Rp=r&&r.p&&typeof r.p==="object"?r.p:null;
     const o=Object.assign({},L.o);
     const paths=new Set([...Object.keys(L.o),...Object.keys(Rf.o),...Object.keys(Lp),...Object.keys(Rp||{})]);
     for(const p of paths){ const lt=Lp[p]||0, rt=Rp?(Rp[p]||0):(p in Rf.o?(+r.t||1):0); if(lt>rt) ahead=true;
       if(rt>lt){ if(p in Rf.o) o[p]=Rf.o[p]; else delete o[p]; Lp[p]=rt; }
       else if(W&&lt<W&&rt<W){ delete o[p]; Lp[p]=W; } }
     const kind=L.kind||Rf.kind; let nv=null;
     if(kind&&(Object.keys(o).length||k===XK||L.kind)) nv=unflat(k,o,kind);
     if(k===XK&&!kind&&xpTotal()) nv=unflat(k,o,"obj");
     if(nv!==before){ if(nv==null) oRem.call(LS,k); else oSet.call(LS,k,nv); ch.push(k); } }
   const RX=(R.__xp&&R.__xp.d)||{}; if((R.__xp?R.__xp.e:0)!==M.xp.e||Object.keys(M.xp.d).some(d=>(M.xp.d[d]||0)>(RX[d]||0))) ahead=true;
   saveM(); ch.ahead=ahead; return ch; }
 // put merged values into the page's live state so nothing stale is shown (or written back)
 function refresh(keys){ const g=(k,d)=>{ try{ const v=JSON.parse(get(k)); return v==null?d:v; }catch(_){ return d; } };
   try{ if(keys.includes(XK)){ Object.assign(S,g(XK,{})); PREV[XK]=get(XK); } }catch(_){}
   try{ if(keys.includes("ppDoneFinal")){ const v=g("ppDoneFinal",{}); Object.keys(DN).forEach(x=>{ delete DN[x]; }); Object.assign(DN,v); PREV.ppDoneFinal=get("ppDoneFinal");
       Object.keys(TB).forEach(id=>{ const c=TB[id]; if(!c.units) return; DN[id]=DN[id]||{};
         document.querySelectorAll(c.units).forEach(u=>{ const cb=u.querySelector("input.dn"); if(!cb) return; const on=!!DN[id][ukey(u)]; cb.checked=on; u.classList.toggle("isdone",on); });
         try{ prog(id); }catch(_){} }); } }catch(_){}
   try{ if(keys.includes("ppWeakFinal")){ const v=g("ppWeakFinal",{}); Object.keys(WEAK).forEach(x=>{ delete WEAK[x]; }); Object.assign(WEAK,v); PREV.ppWeakFinal=get("ppWeakFinal"); wBadge(); if(typeof wDraw==="function"&&activeTab==="weak") wDraw(); } }catch(_){}
   try{ if(keys.includes("ppGamesFinal")){ const v=g("ppGamesFinal",{}); Object.keys(GB).forEach(x=>{ delete GB[x]; }); Object.assign(GB,v); PREV.ppGamesFinal=get("ppGamesFinal"); } }catch(_){}
   try{ if(keys.includes("ppMockFinal")){ const v=g("ppMockFinal",[]); MOCKH.length=0; v.forEach(x=>MOCKH.push(x)); PREV.ppMockFinal=get("ppMockFinal"); mHist(); } }catch(_){}
   try{ window.dispatchEvent(new CustomEvent("ppsync",{detail:{keys}})); }catch(_){}
   drawProg(); }
 function docOut(R){ const d={__v:2,__xp:M.xp}; if(R&&R.__wiped) d.__wiped=R.__wiped;
   allPK().forEach(k=>{ const v=get(k), p=M.p[k]||{}, ts=Object.values(p); if(v==null&&!ts.length) return; d[k]={v,p,t:ts.length?Math.max(...ts):Date.now()}; });
   return d; }
 function push(){ if(!REF||window.__ppClearing) return; clearTimeout(pushT); pushT=setTimeout(async()=>{
   if(busy){ push(); return; } busy=true;
   try{ const snap=await REF.get(); const R=snap.exists?(snap.data()||{}):{}; const ch=mergeIn(R); if(ch.length) refresh(ch);
     await REF.set(docOut(R)); if(M.mig){ M.mig=0; saveM(); } msg("☁️ Progress synced to your account");
     clearTimeout(chkT); chkT=setTimeout(()=>{ lastPull=0; pull(); },2500+Math.random()*2000); }
   catch(_){ msg("📱 Progress saved on this device (sync failed)"); }
   busy=false; },1500); }
 let lastPull=0;
 let pullT=0;
 async function pull(){ if(!REF) return; const wait=busy?800:Math.max(0,4000-(Date.now()-lastPull));
   if(wait){ clearTimeout(pullT); pullT=setTimeout(pull,wait); return; } lastPull=Date.now(); busy=true;
   try{ const snap=await REF.get(); const R=snap.exists?(snap.data()||{}):{}; const ch=mergeIn(R); if(ch.length){ refresh(ch); msg("☁️ Picked up progress from your other device"); } busy=false; if(ch.ahead) push(); }catch(_){ busy=false; } }
 document.addEventListener("visibilitychange",()=>{ if(document.visibilityState==="visible") pull(); });
 addEventListener("focus",()=>pull());
 setInterval(()=>{ if(document.visibilityState==="visible") pull(); },60000);
 // ----- dashboard -----
 function drawProg(){ const g=$("myProgGrid"); if(!g) return;
   let flashN=0, notesN=0, notesAll=0, tlN=0, gN=0, mockBest=null, mockLast=null, weakN=0;
   try{ flashN=Object.keys((DN&&DN.flash)||{}).length; notesN=Object.keys((DN&&DN.notes)||{}).length; tlN=Object.keys((DN&&DN.tl)||{}).length; }catch(_){}
   notesAll=document.querySelectorAll("#notes details.note").length;
   try{ gN=Object.keys(GB||{}).length; }catch(_){}
   try{ if(MOCKH.length){ mockBest=Math.max(...MOCKH.map(h=>h.p)); mockLast=MOCKH[MOCKH.length-1].p; } }catch(_){}
   try{ weakN=Object.keys(WEAK||{}).length; }catch(_){}
   const box=(v,l)=>`<div><b>${v}</b><span>${l}</span></div>`;
   g.innerHTML=box(S.xp||0,"⭐ XP")+box(S.best==null?"–":S.best+"%","🏆 Best quiz")+box(mockBest==null?"–":mockBest+"%","🧘 Best mock")+box(mockLast==null?"–":mockLast+"%","🧘 Last mock")+
     box(`${notesN}/${notesAll}`,"📖 Notes done")+box(flashN,"🃏 Cards mastered")+box(weakN,"🎯 Weak spots")+box(tlN,"🗓️ Blocks done")+box(gN,"🕹️ Game records"); }
 $("plan").prepend($("myProg")); drawProg(); setInterval(drawProg,5000);
 document.getElementById("nav").addEventListener("click",e=>{ if(e.target.closest('button[data-t="plan"]')) setTimeout(drawProg,50); });
 // ----- account -----
 (async()=>{ try{
   if(!window.claude||!claude.use){ msg("📱 Progress saved on this device"); return; }
   const [db,user]=await Promise.all([claude.use("db"),claude.use("user")]);
   if(!db||!user){ msg("📱 Progress saved on this device · sign in to Claude to sync"); return; }
   const id=await user.id(); const ref=db.collection("data/users/"+id).doc("arcadeProgress");
   busy=true; const snap=await ref.get(); const R=snap.exists?(snap.data()||{}):{}; const ch=mergeIn(R); busy=false;
   REF=ref; lastPull=Date.now();
   if(ch.length){ let done=false; try{ done=sessionStorage.getItem("ppSyncReloaded")==="1"; }catch(_){}
     if(!done){ try{ sessionStorage.setItem("ppSyncReloaded","1"); }catch(_){} msg("☁️ Loading your progress…"); location.reload(); return; }
     refresh(ch); }
   if((ch.ahead||!snap.exists)&&(snap.exists||!snap.metadata||!snap.metadata.fromCache)) push(); else msg("☁️ Progress synced to your account");
 }catch(e){ busy=false; msg("📱 Progress saved on this device (sync unavailable)"); } })();
})();
'''
