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
(()=>{
 const PK0=["ppArcadeFinal","ppGamesFinal","ppMockFinal","ppDoneFinal","ppWeakFinal","ppFinalDate"];
 // add-on progress keys: any localStorage key starting "ppx" + a capital letter (e.g. ppxSrs, ppxQfix) syncs too
 const isPK=k=>PK0.includes(k)||/^ppx[A-Z]/.test(k);
 const allPK=R=>{ const s=new Set(PK0); try{ for(let i=0;i<LS.length;i++){ const k=LS.key(i); if(isPK(k)) s.add(k); } }catch(_){} if(R) Object.keys(R).forEach(k=>{ if(isPK(k)) s.add(k); }); return [...s]; };
 const TK="ppSyncTimes"; const LS=window.localStorage; let T={};
 try{ T=JSON.parse(LS.getItem(TK)||"{}"); }catch(_){}
 const proto=Storage.prototype, orig=proto.setItem; let applying=false, REF=null, pushT=0;
 const msg=t=>{ ["myProgSync","syncPr"].forEach(id=>{ const e=$(id); if(e) e.textContent=t; }); };
 function push(){ if(!REF) return; clearTimeout(pushT); pushT=setTimeout(async()=>{
   const doc={}; allPK().forEach(k=>{ const v=LS.getItem(k); if(v!=null) doc[k]={v,t:T[k]||Date.now()}; });
   try{ await REF.set(doc); msg("☁️ Progress synced to your account"); }catch(_){ msg("📱 Progress saved on this device (sync failed)"); } },1500); }
 proto.setItem=function(k,v){ orig.call(this,k,v);
   try{ if(this===LS&&isPK(k)&&!applying){ T[k]=Date.now(); orig.call(LS,TK,JSON.stringify(T)); push(); drawProg(); } }catch(_){} };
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
   const snap=await ref.get(); const R=snap.exists?snap.data():{}; let changed=false;
   applying=true;
   for(const k of allPK(R)){ const r=R[k]; if(r&&r.t>(T[k]||0)&&typeof r.v==="string"){ orig.call(LS,k,r.v); T[k]=r.t; changed=true; } }
   orig.call(LS,TK,JSON.stringify(T)); applying=false;
   REF=ref;
   const needPush=allPK().some(k=>LS.getItem(k)!=null&&(!R[k]||(T[k]||0)>R[k].t||!T[k]));
   if(changed){ let done=false; try{ done=sessionStorage.getItem("ppSyncReloaded")==="1"; }catch(_){}
     if(!done){ try{ sessionStorage.setItem("ppSyncReloaded","1"); }catch(_){} msg("☁️ Loading your progress…"); location.reload(); return; } }
   if(needPush&&(snap.exists||!snap.metadata||!snap.metadata.fromCache)) push(); else msg("☁️ Progress synced to your account");
 }catch(e){ applying=false; msg("📱 Progress saved on this device (sync unavailable)"); } })();
})();
'''
