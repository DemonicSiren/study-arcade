// ---------- STUDY TIMELINE (rebuilds from the exam date the student picks) ----------
const TLK="tl"; DN[TLK]=DN[TLK]||{};
const TLDK="ppFinalDate"; let TLDATE=(()=>{ const d=new Date(); d.setDate(d.getDate()+7); return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0"); })(); try{ TLDATE=localStorage.getItem(TLDK)||TLDATE; }catch(_){}
const isoOf=d=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
const dOf=s=>{const [y,m,d]=s.split("-").map(Number); return new Date(y,m-1,d);};
const DOW=["Sun","Mon","Tue","Wed","Thu","Fri","Sat"], MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const dayLab=d=>`${DOW[d.getDay()]}, ${MON[d.getMonth()]} ${d.getDate()}`;
function sysBlocks(c){ const I=SYSINFO[c], nm=CHN[c]; const b=[
  [`📖 Notes: <b>${nm}</b> (${I.n} sections) · ${I.dis}. Start with the ⭐ ones.`,"notes",25,"nch"+c,"s"+c+"_0"],
  [`⚡ ${nm} sprint, then 🃏 flashcards for ${nm}. Redo every miss.`,"sprint",15,"","s"+c+"_1"]];
  if(I.g) b.push([`📚 Student Guide: ${nm}. Skim it, read the ⚠️ box, take its 📝 quiz.`,"guides",10,"gch"+c,"s"+c+"_2"]);
  return b; }
function tlBuild(){
  const today=new Date(); const t0=new Date(today.getFullYear(),today.getMonth(),today.getDate()); const ex=dOf(TLDATE);
  let start=t0; const days=[]; for(let d=new Date(start); d<ex; d.setDate(d.getDate()+1)) days.push(new Date(d));
  const TL=[]; const sys=CH.slice();
  if(days.length<=1){ // cram mode
    TL.push({d:isoOf(days[0]||t0),t:"Cram day: one pass through every system",b:sys.map(c=>[`📖 ${CHN[c]}: open the 🌙 Cheat Sheet card, then a ⚡ sprint.`,"cheat",15,"cheat"+c,"cr"+c]).concat([["🛌 Sleep. A rested brain beats one more hour of reading.","plan",0,"","crS"]])});
  } else {
    const review=days[days.length-1]; const study=days.slice(0,-1);
    const nStudy=study.length; const per=Math.max(1,Math.ceil(sys.length/Math.max(1,nStudy-(nStudy>=6?1:0))));
    let k=0, mix=0;
    study.forEach((d,i)=>{
      if(k>=sys.length || (nStudy>=6 && i===Math.floor(nStudy/2) && mix===0)){ mix++;
        TL.push({d:isoOf(d),t:"🔁 Mix day: patch the holes",b:[["⭐ 🎯 Weak Spots: drill everything you've missed so far.","weak",25,"","mx"+i+"_0"],["🩺 Nurse Challenge → 🎯 Both mixed, all systems.","cpq",25,"","mx"+i+"_1"],["🕹️ Games: Laundry Sort + Tidy Up on the systems you studied.","games",15,"","mx"+i+"_2"]]}); return; }
      const todays=sys.slice(k,k+per); k+=per;
      const B=[]; todays.forEach(c=>sysBlocks(c).forEach(x=>B.push(x)));
      B[0]=[...B[0]]; B[0][0]="⭐ "+B[0][0];
      B.push([`🏥 NCLEX/ATI → today's systems: a quick sprint each.`,"ncx",15,"","d"+i+"_n"]);
      TL.push({d:isoOf(d),t:"Systems: "+todays.map(c=>CHN[c]).join(" · "),b:B});
    });
    if(k<sys.length){ const last=TL.filter(x=>x.t.startsWith("Systems"))[0]||TL[0]; sys.slice(k).forEach(c=>sysBlocks(c).forEach(x=>last.b.push(x))); }
    TL.push({d:isoOf(review),t:"Review day: teacher's questions + full test",b:[
      ["⭐ 🍎 Practice Exam → Teacher's questions in Learn mode. Read every rationale.","test",25,"","rv_0"],
      ["⚠️ Trap Sheet: read every ✅ Pick line, then take the Trap Quiz.","trap",20,"","rv_1"],
      ["🧘 Mock Exam (100 Qs, exam mode). Aim for 80%+, then 🎯 Weak Spots.","mock",50,"","rv_2"],
      ["🌙 Cheat Sheet skim + 💡 Memory Hacks.","cheat",20,"","rv_3"],
      ["🛌 Stop early. Pack your stuff, set two alarms, sleep. Sleep locks in what you learned.","plan",0,"","rv_4"]]});
  }
  TL.push({d:TLDATE,t:"Exam day 🍀",b:[["⭐ 15-min warm-up only: 🃏 Flashcards (All) + skim 💡 Memory Hacks. No new material.","flash",15,"","ex_0"],["🍳 Eat protein, drink water, arrive early. Read every question twice. You've got this.","plan",0,"","ex_1"]]});
  return tlAdapt(TL); }
// Adaptive plan: in the last 5 days before the exam, a reading block on a unit you've mastered
// (8+ answers, 80%+ right, at most 1 weak spot; stats from ppxChStats) becomes a Weak Spots drill on your weakest topics.
// Ticked blocks never change: a ticked reading block stays, a ticked swapped block ("sw<unit>") stays swapped.
function tlAdapt(TL){ let st={}; try{ st=JSON.parse(localStorage.getItem("ppxChStats")||"{}")||{}; }catch(_){}
  const wk={}, wt={}; try{ Object.values(typeof WEAK!=="undefined"&&WEAK||{}).forEach(w=>{ wk[w.c]=(wk[w.c]||0)+1; if(w.topic) wt[w.topic]=(wt[w.topic]||0)+1; }); }catch(_){}
  const mast=c=>{ const s=st[c]; return !!(s&&s[1]>=8&&s[0]/s[1]>=0.8&&(wk[c]||0)<=1); };
  const top=Object.entries(wt).sort((a,b)=>b[1]-a[1]).slice(0,3).map(x=>x[0].replace(/[<>&"]/g,""));
  const ex=dOf(TLDATE);
  TL.forEach(D=>{ const left=Math.round((ex-dOf(D.d))/864e5); if(left>5||left<1) return;
    D.b=D.b.map(B=>{ const m=/^s(.+)_0$/.exec(B[4]); if(!m) return B; const c=m[1], sk="sw"+c;
      if(DN[TLK][B[4]]) return B; if(!DN[TLK][sk]&&!mast(c)) return B;
      return [`🎯 Weak Spots drill${top.length?": "+top.join(", "):" on your misses"}.<span class="tlsw">🔄 Swapped in: you've mastered ${CHN[c]}, so this block drills your weakest topics instead of re-reading.</span>`,"weak",25,"",sk]; }); });
  return TL; }
function tlDraw(){ const today=new Date(); const iso=isoOf(today); const TL=tlBuild(); let all=0,done=0;
  $("tl").innerHTML=TL.map((D,i)=>{ const cls=D.d===iso?"today":(D.d<iso?"past":""); const dd=D.b.filter(B=>DN[TLK][B[4]]).length; all+=D.b.length; done+=dd;
   return `<div class="card tlday ${cls}" id="tld${i}"><div class="row" style="justify-content:space-between;align-items:center"><div><b style="font-size:1.1rem">${dayLab(dOf(D.d))}</b>${D.d===iso?' <span class="tag" style="background:#ffd54f;color:#222">TODAY</span>':''} · ${D.t}</div><span class="muted">${dd}/${D.b.length} ✓</span></div>`+
   D.b.map(B=>{const k=B[4],ck=!!DN[TLK][k]; return `<div class="tlb ${ck?"isdone":""}"><input type="checkbox" class="dn" data-k="${k}" ${ck?"checked":""}><div class="tx">${B[0]}${B[2]?`<span class="tag">${B[2]} min</span>`:""}</div><div class="bt">${B[2]?`<button class="btn" data-tm="${Math.min(B[2],25)}">▶ ${Math.min(B[2],25)} min</button>`:""}${B[1]!=="plan"?`<button class="btn primary" data-go="${B[1]}" data-sc="${B[3]||""}">Go →</button>`:""}</div></div>`;}).join("")+`</div>`; }).join("");
  $("tlDone").textContent=done; $("tlAll").textContent=all; $("tlBar").style.width=(all?Math.round(done/all*100):0)+"%";
  const ex=dOf(TLDATE); const days=Math.round((ex-new Date(today.getFullYear(),today.getMonth(),today.getDate()))/864e5);
  $("tlCount").textContent=days>1?`⏳ ${days} days to go`:days===1?"⏳ Exam is TOMORROW":days===0?"🍀 Exam day!":"✅ Exam done";
  $("tlWhen").textContent="· exam "+dayLab(ex); $("tlDate").value=TLDATE;
}
$("tl").addEventListener("click",e=>{ const g=e.target.closest("button[data-go]"); if(g){ const nb=document.querySelector(`#nav button[data-t="${g.dataset.go}"]`); if(!nb) return; nb.click(); window.scrollTo(0,0);
    if(g.dataset.sc){ setTimeout(()=>{ const el=document.getElementById(g.dataset.sc); if(el) el.scrollIntoView({behavior:"smooth"}); },80); } return; }
  const t=e.target.closest("button[data-tm]"); if(t){ tmStart(+t.dataset.tm,"Focus"); } });
$("tl").addEventListener("change",e=>{ const c=e.target.closest("input[data-k]"); if(!c) return; if(c.checked) DN[TLK][c.dataset.k]=1; else delete DN[TLK][c.dataset.k]; dSave(); tlDraw(); });
$("plan").prepend($("tl")); $("plan").prepend($("tlTop"));
$("tlDate").addEventListener("change",e=>{ if(!e.target.value) return; TLDATE=e.target.value; try{localStorage.setItem(TLDK,TLDATE);}catch(_){} tlDraw(); });
tlDraw(); setInterval(tlDraw,6e5);
