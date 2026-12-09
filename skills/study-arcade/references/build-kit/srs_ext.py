# 🃏 Flashcard add-on (v1.2.0): spaced repetition (Leitner boxes), 🎧 listen mode,
# swipe on touch, ⭐ save + saved-only filter, ⬇️ CSV export (Anki / Quizlet).
# Wraps buildDeck / drawCard / got / again / flip; never edits the engine.

TOOLS = {
    "memory": [("spaced", "Spaced flashcards",
                "Cards come back on a schedule (1 → 3 → 7 → 14 days); due cards first, then new ones", None)],
    "audio": [("audiocards", "🎧 Listen-only flashcards",
               "A Listen mode on Flashcards: the front is read out, you say the answer, then flip to hear the back", None)],
}

CSS = r'''
#srsBar{margin-top:10px}#srsBar .row{justify-content:center;flex-wrap:wrap;gap:6px}
#srsBar .btn{min-height:44px}#srsBar .btn.sel{background:var(--accent);color:#1a1300}
#srsDue{text-align:center;font-weight:700;margin:4px 0 2px}#srsDue:empty{display:none}
#srsDaily{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px;padding-top:10px;border-top:1px solid #ffffff1a}
#srsDaily .btn{min-height:44px}
body.light #srsDaily{border-top-color:#0000001a}
#flashCard{touch-action:pan-y;position:relative}
#flashCard.sw-r{box-shadow:0 0 0 4px #43a047}#flashCard.sw-l{box-shadow:0 0 0 4px #e53935}
body.cb #flashCard.sw-r{box-shadow:0 0 0 4px #1e88e5}body.cb #flashCard.sw-l{box-shadow:0 0 0 4px #fb8c00}
#flashCard[data-hint]::after{content:attr(data-hint);position:absolute;top:8px;right:12px;font-size:.9rem;font-weight:700;background:var(--panel);color:var(--ink);border-radius:999px;padding:3px 10px}
body.light #flashCard[data-hint]::after{background:#fff;color:#222;box-shadow:0 1px 4px #0003}
#flashCard.dragging{transition:none}
body:not(.t-calm) #flashCard{transition:transform .18s ease}
.srsDone{font-size:1.05rem;font-weight:600}.srsDone .btn{margin-top:10px;min-height:44px}
'''

JS = r'''
// ---------- 🃏 FLASHCARDS: spaced, saved, export, listen, swipe ----------
(()=>{
 const LTX=window.__lt||{}; const on=k=>{ try{ return LTX.on?LTX.on(k):false; }catch(_){ return false; } };
 const toast=(h,ms)=>{ try{ return LTX.toast&&LTX.toast(h,ms); }catch(_){} };
 const card=$("flashCard"); if(!card||typeof buildDeck!=="function") return;
 const plain=h=>{ const d=document.createElement("div"); d.innerHTML=String(h==null?"":h); return (d.textContent||"").replace(/\s+/g," ").trim(); };
 const key=f=>f[0]+"|"+plain(f[1]).slice(0,90);
 // ----- storage (ppx keys sync to the account) -----
 const SK="ppxSrs", VK="ppxSaved";
 const load=k=>{ try{ const v=JSON.parse(localStorage.getItem(k)||"null"); return v&&typeof v==="object"?v:{}; }catch(_){ return {}; } };
 const store=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(_){} };
 const day=(off)=>{ const d=new Date(); d.setDate(d.getDate()+(off||0)); return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0"); };
 const INT=[0,1,3,7,14];
 function mark(f,ok){ const R=load(SK), k=key(f), r=R[k]||{box:0};
   const box=ok?Math.min(4,(r.box|0)+1):0; R[k]={box,due:day(INT[box])}; store(SK,R); }
 function stats(){ const R=load(SK), t=day(0); let due=0,nw=0,later=0,next=null;
   F.forEach(f=>{ const r=R[key(f)]; if(!r) nw++; else if(r.due<=t) due++; else { later++; if(!next||r.due<next) next=r.due; } }); return {due,nw,later,next}; }
 window.__srs={key,stats,day,load:()=>load(SK)};
 // ----- saved cards: ppxSaved = {flash:[], notes:[], q:[]} shared with other add-ons -----
 const savedList=()=>{ const v=load(VK); return Array.isArray(v.flash)?v.flash:[]; };
 function toggleSaved(k){ const v=load(VK); const L=Array.isArray(v.flash)?v.flash:[]; const i=L.indexOf(k); if(i>=0) L.splice(i,1); else L.push(k); v.flash=L; store(VK,v); return i<0; }
 // ----- UI bar under the card -----
 const row=$("flashGot").parentElement; const bar=document.createElement("div"); bar.id="srsBar";
 bar.innerHTML='<div id="srsDue" aria-live="polite"></div><div class="row" id="srsRow"><button class="btn" id="fSave" title="Save this card to your ⭐ saved list">☆ Save</button><button class="btn" id="fSavedOnly" aria-pressed="false">⭐ Saved only</button><button class="btn" id="fListen" aria-pressed="false" style="display:none">🎧 Listen</button><button class="btn" id="fExport" title="Download a CSV for Anki or Quizlet">⬇️ Export cards</button></div>';
 row.after(bar);
 let savedOnly=false, listen=false, extra=false, later=0;
 // ----- wraps -----
 const _bd=buildDeck; buildDeck=function(){ _bd.apply(this,arguments); post(); };
 function post(){ let d=fdeck.slice(), changed=false;
   if(savedOnly){ const S1=new Set(savedList()); d=d.filter(f=>S1.has(key(f))); changed=true; }
   later=0;
   if(on("spaced")&&!extra){ const R=load(SK), t=day(0), due=[], nw=[];
     d.forEach(f=>{ const r=R[key(f)]; if(!r) nw.push(f); else if(r.due<=t) due.push(f); else later++; });
     due.sort((a,b)=>R[key(a)].due<R[key(b)].due?-1:R[key(a)].due>R[key(b)].due?1:0); d=due.concat(nw); changed=true; }
   extra=false;
   if(changed){ fdeck=d; ftotal=d.length; fdone=0; drawCard(); } else info(); }
 const _dc=drawCard; drawCard=function(){ _dc.apply(this,arguments); info();
   if(!fcur&&on("spaced")&&later&&!savedOnly){ const s=stats(); card.innerHTML=`<div class="srsDone">✅ All caught up for today!<br><span class="muted" style="font-size:.95rem">${later} card${later>1?"s":""} not due yet${s.next?` · next one ${s.next}`:""}.</span><br><button class="btn" id="srsMore">Study them anyway</button></div>`;
     $("srsMore").onclick=e=>{ e.stopPropagation(); extra=true; buildDeck(); }; }
   if(!fcur&&savedOnly&&!savedList().length) card.innerHTML='<div class="srsDone">⭐ No saved cards yet.<br><span class="muted" style="font-size:.95rem">Tap ☆ Save on a card to add it here.</span></div>';
   if(fcur&&listen) speak(plain(fcur[1])); };
 const _got=got; got=function(){ if(fcur&&on("spaced")) mark(fcur,true); const r=_got.apply(this,arguments); info(); daily(); return r; };
 const _again=again; again=function(){ if(fcur&&on("spaced")) mark(fcur,false); const r=_again.apply(this,arguments); info(); daily(); return r; };
 const _flip=flip; flip=function(){ const r=_flip.apply(this,arguments); if(listen&&fcur) speak(plain(fflip?fcur[2]:fcur[1])); return r; };
 card.onclick=()=>flip(); $("flashFlip").onclick=()=>flip(); $("flashGot").onclick=()=>got(); $("flashAgain").onclick=()=>again();
 function info(){ const due=$("srsDue");
   if(on("spaced")){ const s=stats(); due.textContent=`📅 ${s.due} due today · ${s.nw} new`; } else due.textContent="";
   const sv=$("fSave"), k=fcur?key(fcur):null, isS=k&&savedList().includes(k);
   sv.textContent=isS?"⭐ Saved":"☆ Save"; sv.disabled=!fcur; sv.setAttribute("aria-pressed",isS?"true":"false");
   const n=savedList().length; const so=$("fSavedOnly"); so.textContent=`⭐ Saved only${n?` (${n})`:""}`; so.classList.toggle("sel",savedOnly); so.setAttribute("aria-pressed",String(savedOnly)); }
 $("fSave").onclick=()=>{ if(!fcur) return; const now=toggleSaved(key(fcur)); info(); toast(now?"⭐ Saved. Find it with ⭐ Saved only.":"Removed from saved.",2000); };
 $("fSavedOnly").onclick=()=>{ savedOnly=!savedOnly; buildDeck(); info(); };
 // ----- 🎧 listen mode -----
 const SS=window.speechSynthesis; let warned=false;
 function speak(t){ if(!t||on("mute")||!SS||!LTX.say) return; try{ LTX.say(t,null); }catch(_){} }
 $("fListen").onclick=()=>{ listen=!listen; $("fListen").classList.toggle("sel",listen); $("fListen").setAttribute("aria-pressed",String(listen));
   if(!listen){ try{ SS&&SS.cancel(); }catch(_){} return; }
   if(on("mute")) toast("🔇 Sounds are muted. Turn off Mute sounds to hear the cards.",3500);
   else toast("🎧 Listen mode: hear the front, say your answer out loud, then tap or press Space to hear the back.",3500);
   if(fcur) speak(plain(fflip?fcur[2]:fcur[1])); };
 // file saves: artifact "downloads" capability first, plain link as fallback (standalone file)
 if(!window.__arcadeSave){ let DLP=null; const getDL=()=>DLP||(DLP=(window.claude&&typeof claude.use==="function")?claude.use("downloads").catch(()=>null):Promise.resolve(null));
   setTimeout(getDL,0);
   window.__arcadeSave=async(name,text,mime)=>{ const dl=await Promise.race([getDL(),new Promise(r=>setTimeout(()=>r(undefined),1500))]);
     if(dl){ try{ await dl.save({filename:name,data:text}); return "saved"; }catch(e){ return (e&&e.code==="declined")?"declined":"failed"; } }
     try{ const u=URL.createObjectURL(new Blob([text],{type:mime||"application/json"})); const a=document.createElement("a"); a.href=u; a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(u),4000); return "saved"; }catch(_){ return "failed"; } }; }
 // ----- ⬇️ export CSV -----
 const q=s=>'"'+String(s).replace(/"/g,'""')+'"';
 const tag=c=>("Ch"+c+"_"+plain(CHN[c]||"")).replace(/[^\p{L}\p{N}]+/gu,"_").replace(/^_+|_+$/g,"");
 function csv(list){ return "﻿"+list.map(f=>[plain(f[1]),plain(f[2]),tag(f[0])].map(q).join(",")).join("\r\n")+"\r\n"; }
 window.__srsCsv=csv;
 $("fExport").onclick=async()=>{ let L=F.filter(f=>fCh==="all"||f[0]==+fCh); if(savedOnly){ const S1=new Set(savedList()); L=L.filter(f=>S1.has(key(f))); }
   if(!L.length){ toast("No cards to export here.",2500); return; }
   const fn="flashcards"+(fCh==="all"?"":"-ch"+fCh)+".csv";
   const r=await (window.__arcadeSave?window.__arcadeSave(fn,csv(L),"text/csv;charset=utf-8"):Promise.resolve("failed")); if(r!=="saved"){ toast(r==="declined"?"Export cancelled.":"Downloads are blocked here.",3000); return; }
   toast(`⬇️ ${L.length} card${L.length>1?"s":""} exported (front, back, chapter tag). In Anki: File → Import, comma-separated, map field 3 to Tags.`,5000); };
 // ----- swipe (touch): right = got it, left = again, tap = flip -----
 let sx=null, sy=0, dx=0;
 card.addEventListener("touchstart",e=>{ if(e.touches.length!==1) { sx=null; return; } sx=e.touches[0].clientX; sy=e.touches[0].clientY; dx=0; card.classList.add("dragging"); },{passive:true});
 card.addEventListener("touchmove",e=>{ if(sx==null) return; dx=e.touches[0].clientX-sx; const dy=e.touches[0].clientY-sy;
   if(Math.abs(dx)<Math.abs(dy)) return; if(!on("calm")) card.style.transform=`translateX(${dx*0.6}px) rotate(${dx/40}deg)`;
   const th=on("bigtap")?100:60; card.classList.toggle("sw-r",dx>th); card.classList.toggle("sw-l",dx<-th);
   if(dx>th) card.dataset.hint="✅ Got it"; else if(dx<-th) card.dataset.hint="🔁 Again"; else delete card.dataset.hint; },{passive:true});
 card.addEventListener("touchend",e=>{ if(sx==null) return; const t=e.changedTouches[0]; const DX=t.clientX-sx, DY=t.clientY-sy; sx=null;
   card.classList.remove("dragging"); card.style.transform=""; const th=on("bigtap")?100:60;
   if(Math.abs(DX)>th&&Math.abs(DX)>Math.abs(DY)*1.5&&fcur){ e.preventDefault(); const right=DX>0;
     card.classList.remove("sw-r","sw-l"); card.classList.add(right?"sw-r":"sw-l"); card.dataset.hint=right?"✅ Got it":"🔁 Again";
     if(right) got(); else again();
     setTimeout(()=>{ card.classList.remove("sw-r","sw-l"); delete card.dataset.hint; },on("calm")?600:350); }
   else { card.classList.remove("sw-r","sw-l"); delete card.dataset.hint; } },{passive:false});
 card.addEventListener("touchcancel",()=>{ sx=null; card.style.transform=""; card.classList.remove("sw-r","sw-l","dragging"); delete card.dataset.hint; });
 // ----- 📅 Today's review (daily tool) -----
 function daily(){ const box=$("ltDaily"); let d=$("srsDaily");
   if(!box||!on("spaced")){ if(d) d.remove(); return; }
   if(!d){ d=document.createElement("div"); d.id="srsDaily"; const go=$("ltDailyGo"); if(go&&go.parentElement===box) go.after(d); else box.appendChild(d); }
   const s=stats(); d.innerHTML=`<span>🃏 ${s.due?`<b>${s.due}</b> flashcard${s.due>1?"s":""} due today`:"No flashcards due today ✅"}${s.nw?` · ${s.nw} new`:""}</span><button class="btn" id="srsDailyGo">Open Flashcards</button>`;
   $("srsDailyGo").onclick=()=>{ const nb=document.querySelector('#nav button[data-t="flash"]'); if(nb) nb.click(); fCh="all"; [...$("flashCh").children].forEach((x,i)=>x.classList.toggle("sel",i===0)); buildDeck(); }; }
 document.getElementById("nav").addEventListener("click",e=>{ if(e.target.closest('button[data-t="plan"]')) setTimeout(daily,30); });
 // ----- tool hook -----
 let lastSp=on("spaced");
 function hook(){ const sp=on("spaced"); if(sp!==lastSp){ lastSp=sp; buildDeck(); }
   const ac=on("audiocards"), ok=!!(SS&&window.SpeechSynthesisUtterance);
   $("fListen").style.display=ac&&ok?"":"none";
   if(ac&&!ok&&!warned){ warned=true; toast("🎧 Listen mode needs read-aloud, which this browser doesn't support.",4000); }
   if(!ac&&listen){ listen=false; $("fListen").classList.remove("sel"); try{ SS&&SS.cancel(); }catch(_){} }
   info(); daily(); }
 (LTX.hooks=LTX.hooks||[]).push(hook);
 if(on("spaced")) buildDeck(); hook();
})();
'''
