import json
SORT = [
 {"n":"Crohn's vs Ulcerative colitis","ch":17,"b":["Crohn's","Ulcerative colitis"],"i":[
  ["Anywhere from mouth to anus",0],["Skip lesions (patchy)",0],["Full wall thickness (transmural)",0],["Fistulas and adhesions",0],["Usually small intestine",0],["Malabsorption and steatorrhea",0],["Onset in adolescence",0],
  ["Starts in the rectum and moves up",1],["Continuous inflammation",1],["Colon only",1],["Mucosa and submucosa only",1],["Bloody diarrhea, up to 12 stools/day",1],["Toxic megacolon in severe flares",1],["Long-term risk of colorectal cancer",1]]},
 {"n":"Gastric vs Duodenal ulcer","ch":17,"b":["Gastric ulcer","Duodenal ulcer"],"i":[
  ["Pain WITH eating",0],["Antrum of the stomach",0],["Main factor: ↓ mucosal defense",0],
  ["Feels BETTER after eating",1],["Most common site",1],["Proximal duodenum",1],["Main factor: ↑ acid secretion",1]]},
 {"n":"Glomerulonephritis vs Nephrotic","ch":18,"b":["Glomerulonephritis (nephrItic)","Nephrotic syndrome"],"i":[
  ["Follows a strep infection",0],["Hematuria, dark \"cola\" urine",0],["RBC casts",0],["Periorbital / facial edema first",0],["High blood pressure",0],["↑ ASO titer, ↓ complement",0],
  ["Massive proteinuria",1],["Milky urine (lipiduria)",1],["Low albumin",1],["High cholesterol",1],["Massive, generalized edema",1],["BP low or normal",1],["Idiopathic in kids 2–6",1]]},
 {"n":"Benign vs Malignant tumor","ch":20,"b":["Benign","Malignant"],"i":[
  ["Encapsulated",0],["Differentiated (cells look fairly normal)",0],["Slower growth",0],["Damage by compression",0],["Does not spread",0],
  ["Infiltrates surrounding tissue",1],["Undifferentiated, nonfunctional cells",1],["Rapid growth, abnormal mitoses",1],["Metastasizes to distant sites",1],["Invades blood vessels",1]]},
 {"n":"Acute vs Chronic renal failure","ch":18,"b":["Acute","Chronic"],"i":[
  ["Sudden onset",0],["Starts with oliguria (LOW output)",0],["Caused by shock or burns",0],["Recovery = urine output ↑",0],["Massive nephrotoxin exposure",0],
  ["Slow, insidious onset",1],["Starts with polyuria, dilute urine",1],["Caused by diabetes or nephrosclerosis",1],["Anemia, fatigue, HTN early",1],["Polycystic kidney disease",1]]},
 {"n":"Which inheritance pattern?","ch":21,"b":["Autosomal dominant","Autosomal recessive","X-linked recessive"],"i":[
  ["Polycystic kidney disease (adult)",0],["Huntington's",0],["Familial hypercholesterolemia",0],["Marfan syndrome",0],["Appears in every generation",0],["No carriers",0],
  ["Cystic fibrosis",1],["PKU",1],["Sickle cell anemia",1],["Tay-Sachs",1],["Carrier × carrier = 25% affected",1],
  ["Duchenne muscular dystrophy",2],["Hemophilia A",2],["Color blindness",2],["Mostly affects males",2],["Often skips generations",2]]},
 {"n":"Down vs Turner vs Klinefelter","ch":21,"b":["Down syndrome","Turner syndrome","Klinefelter syndrome"],"i":[
  ["Trisomy 21",0],["Large tongue, flat face",0],["Epicanthic folds",0],["Hypotonia, loose joints",0],["High risk of heart defects",0],["Single palmar crease",0],
  ["XO",1],["Short stature",1],["Webbed neck",1],["Female, reproductive organs underdeveloped",1],
  ["XXY",2],["Tall stature",2],["Male with breast development",2]]},
 {"n":"Hepatitis: how does it spread?","ch":17,"b":["Fecal-oral","Blood / body fluids"],"i":[
  ["Hepatitis A",0],["Hepatitis E",0],["Hepatitis B",1],["Hepatitis C",1],["Hepatitis D (needs B)",1]]},
 {"n":"Upper vs Lower GI bleeding","ch":17,"b":["Upper GI","Lower GI"],"i":[
  ["Black, tarry stool",0],["Coffee-ground vomit",0],["Blood digested on the way down",0],["Bright red blood from the rectum",1],["Bleeding near the rectum / anus",1]]}
]
SLOTS = [
 [17,"Projectile = ___: sudden projectile vomiting with NO nausea → ↑ ICP","Pressure",["Poison","Pylorus","Pancreas"]],
 [17,"Vomit = lose acid → ___","Alkalosis",["Acidosis","Hyperkalemia","Hypernatremia"]],
 [17,"Diarrhea = lose base → ___","Acidosis",["Alkalosis","Hypercalcemia","Hyperglycemia"]],
 [17,"Stool color by height: BLACK / tarry = ___ GI bleed","Upper",["Lower","Rectal","No"]],
 [17,"4 F's of gallstones: Female, Fat, Fertile, ___","Forty",["Fever","Fair","Fluid"]],
 [17,"Vowels = bowels: Hepatitis A and E spread ___","Fecal-oral",["By blood","By air","By mosquitoes"]],
 [17,"Crohn's = C's: Can go anywhere, Chunks (skip lesions), Complete ___ thickness","Wall",["Mucosa","Colon","Rectum"]],
 [17,"UC = Up from the ___, Continuous, Colon only","Rectum",["Mouth","Ileum","Stomach"]],
 [17,"G-rr vs D-elighted: ___ ulcer feels better with food","Duodenal",["Gastric","Stress","Esophageal"]],
 [17,"Pancreatitis: pain radiates to the ___","Back",["Left arm","Jaw","Right shoulder"]],
 [17,"Gallbladder pain shoots to the RIGHT ___","Shoulder",["Hip","Knee","Ear"]],
 [18,"GN = \"HEH\": Hematuria, Edema, ___","Hypertension",["Hypotension","Hyperkalemia","Hypoglycemia"]],
 [18,"Stones by pH: Uric is ___","Acidic",["Alkaline","Neutral","Sterile"]],
 [18,"Dialysis drops: HD → ___, PD → Peritonitis","Hypotension",["Hypertension","Hyperglycemia","Hypothermia"]],
 [18,"Wilms = chromosome ___, APKD = 16","11",["21","13","18"]],
 [18,"Stress incontinence leaks with a ___","Sneeze",["Full bladder","Nap","Meal"]],
 [18,"Acute renal failure starts with ___ urine output","Low",["High","Normal","Dilute, high"]],
 [21,"PHaM = Dominant: Polycystic kidney, Huntington, Hypercholesterolemia, ___","Marfan",["Tay-Sachs","PKU","Sickle cell"]],
 [21,"CPST = Recessive: CF, PKU, Sickle cell, ___","Tay-Sachs",["Huntington","Marfan","Turner"]],
 [21,"C before A: ___ comes before amniocentesis","CVS",["AFP","PKU","Karyotype"]],
 [21,"Tiny Turner = ___","XO",["XXY","Trisomy 21","XY"]],
 [21,"Tall Klinefelter = ___","XXY",["XO","Trisomy 21","XX"]],
 [21,"Down = 21 & ___: always check it","Heart",["Kidneys","Liver","Lungs"]],
 [20,"Carcinoma = Covering (___ tissue)","Epithelial",["Connective","Nerve","Muscle"]],
 [20,"Sarcoma = Support tissue (___)","Connective",["Epithelial","Glandular","Skin"]],
 [20,"\"OMA is OK\": a plain -oma is usually ___","Benign",["Malignant","Metastatic","Viral"]],
 [20,"TNM = Tumor, Nodes, ___","Metastasis",["Margins","Mitosis","Markers"]],
 [20,"Nadir = lowest WBCs → ___ is the priority","Infection",["Nausea","Hair loss","Pain"]],
 [20,"Chemo hits rapidly dividing cells: Hair, Gut, ___","Marrow",["Muscle","Heart","Nerves"]],
 [20,"Initiation = the ___ first hit to DNA","Irreversible",["Reversible","Harmless","Viral"]]
]
DATA = 'const SORT='+json.dumps(SORT,ensure_ascii=False)+';\nconst SLOTS='+json.dumps(SLOTS,ensure_ascii=False)+';\n'

SECTION = r'''<section id="games" class="hidden">
  <div class="card"><h2 class="chh">🕹️ Games</h2><p class="muted">Eight ways to play with your own material. Everything comes from your slides, the Ch 21 lecture, your teacher's questions and the memory hacks. Each game gives XP and saves your best score.</p>
  <div class="row" id="gCh"><span class="muted">Chapter:</span><button class="btn sel" data-c="all">All</button><button class="btn" data-c="17">Ch 17</button><button class="btn" data-c="18">Ch 18</button><button class="btn" data-c="21">Ch 21</button><button class="btn" data-c="20">Ch 20</button></div></div>
  <div id="gMenu" class="gmenu"></div>
  <div id="gArea" class="hidden"></div>
</section>
'''
CSS = r'''
#gMenu.hidden,#gArea.hidden{display:none}
.gmenu{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.gcard{background:var(--panel2);border:2px solid #333;border-radius:16px;padding:14px;cursor:pointer;transition:transform .12s}
.gcard:hover{transform:translateY(-3px);border-color:var(--accent)}
.gcard .gi{font-size:2rem}.gcard .gb{font-size:.8rem;opacity:.75;margin-top:6px}
.ghead{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.gstat{display:flex;gap:8px;flex-wrap:wrap}
.gfield{position:relative;height:min(360px,38vh);background:linear-gradient(#11112a,#1b1b3a);border:2px solid #333;border-radius:16px;overflow:hidden}
.gfall{position:absolute;left:50%;transform:translateX(-50%);max-width:88%;background:#ffd54f;color:#222;font-weight:800;padding:10px 14px;border-radius:12px;text-align:center;box-shadow:0 4px 12px rgba(0,0,0,.4)}
.gfloor{position:absolute;bottom:0;left:0;right:0;height:6px;background:#ff5252}
.gbtns{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:10px}
.gbtns .btn{padding:14px 8px;font-size:1rem}
.gflash{animation:gfl .35s}@keyframes gfl{0%{background:#69f0ae55}100%{background:transparent}}
.gshake{animation:gsh .35s}@keyframes gsh{25%{transform:translateX(-6px)}75%{transform:translateX(6px)}}
.mm{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
@media(min-width:620px){.mm{grid-template-columns:repeat(4,1fr)}}
.mt{min-height:92px;border-radius:12px;background:#2a2a50;border:2px solid #444a8c;display:flex;align-items:center;justify-content:center;text-align:center;padding:8px;font-size:.85rem;font-weight:700;cursor:pointer;user-select:none}
.mt.up{background:#fff;color:#222}.mt.ok{background:#69f0ae;color:#111;border-color:#69f0ae;cursor:default}
.mt.bk{font-size:1.6rem}
.sbin{display:grid;gap:8px;margin-top:10px}
.sitem{background:#ffd54f;color:#222;font-weight:800;border-radius:14px;padding:16px;text-align:center;font-size:1.1rem;min-height:60px;display:flex;align-items:center;justify-content:center}
.pq{display:grid;grid-template-columns:70px 1fr 1fr;gap:6px;max-width:360px;margin:10px auto}
.pq div{border-radius:10px;padding:12px 6px;text-align:center;font-weight:800;background:#2a2a50}
.pq .hd{background:#3a3a70}.pq .aff{background:#ff8a80;color:#222}.pq .car{background:#ffd54f;color:#222}.pq .ok{background:#69f0ae;color:#222}
.reels{display:flex;gap:8px;justify-content:center;margin:12px 0}
.reel{width:70px;height:70px;border-radius:14px;background:#fff;color:#222;font-size:2.2rem;display:flex;align-items:center;justify-content:center;box-shadow:inset 0 -6px 0 #ddd}
.gbar{height:8px;background:#2a2a40;border-radius:6px;overflow:hidden;margin:6px 0}.gbar>div{height:100%;background:#ff8a65;width:100%;transition:width .2s linear}
'''
JS = r'''
// ================= GAMES =================
let gChap="all", gLoop=null, gKey=null;
const GB=(()=>{try{return JSON.parse(localStorage.getItem("ppGames1721")||"{}")}catch(_){return {}}})();
const gBest=(k,v,low)=>{ if(v==null) return GB[k]; if(GB[k]==null||(low?v<GB[k]:v>GB[k])){GB[k]=v;try{localStorage.setItem("ppGames1721",JSON.stringify(GB))}catch(_){} return true;} return false; };
const gXP=n=>{S.xp+=n;save();hud();};
const inCh=c=>gChap==="all"||c==+gChap;
const GAMES=[
 ["blast","💥","Organ Blaster","Terms fall from the sky. Smash the right chapter before they hit the floor. Keys 1–4 work too."],
 ["punnett","🧬","Punnett Square Lab","Read the parents, guess the odds, watch the square fill in. Ch 21 practice."],
 ["match","🃏","Memory Match","Flip tiles to match each term with its meaning. Beat your best time."],
 ["sort","🐍","Snake or Sort","Sort each clue into the right bucket: Crohn's vs UC, GN vs nephrotic, and more."],
 ["risk","🚨","Who's at Risk?","Triage race: pick the right client or the priority action before time runs out."],
 ["slots","🎰","Mnemonic Slots","Spin the reels, then fill in the missing piece of a memory hack."]];
function gStop(){ if(gLoop){clearInterval(gLoop);cancelAnimationFrame(gLoop);gLoop=null;} gKey=null; }
function gMenu(){ gStop(); $("gArea").classList.add("hidden"); $("gMenu").classList.remove("hidden");
  $("gMenu").innerHTML=GAMES.map(g=>`<div class="gcard" data-g="${g[0]}"><div class="gi">${g[1]}</div><b>${g[2]}</b><div class="gb">${g[3]}</div><div class="gb">🏆 Best: <b>${gBest(g[0])==null?"–":gBest(g[0])+(g[0]==="match"?"s":"")}</b></div></div>`).join(""); }
function gOpen(id){ gStop(); $("gMenu").classList.add("hidden"); const a=$("gArea"); a.classList.remove("hidden"); a.innerHTML=""; ({blast:gBlast,punnett:gPunnett,match:gMatch,sort:gSort,risk:gRisk,slots:gSlots})[id](a); window.scrollTo(0,$("games").offsetTop-10); }
const gHead=(t,stats)=>`<div class="ghead"><button class="btn" onclick="gMenu()">← Games</button><b style="font-size:1.15rem">${t}</b><div class="gstat">${stats}</div></div>`;
const gOver=(a,title,msg,id,isBest)=>{ gStop(); a.innerHTML=gHead(title,"")+`<div class="card" style="text-align:center"><div style="font-size:3rem">${isBest?"🏆":"🎮"}</div><div class="big">${msg}</div>${isBest?'<p><b>New best!</b></p>':''}<div class="row" style="justify-content:center"><button class="btn primary" onclick="gOpen('${id}')">▶ Play again</button><button class="btn" onclick="gMenu()">All games</button></div></div>`; };
$("gMenu").onclick=e=>{const c=e.target.closest(".gcard"); if(c) gOpen(c.dataset.g);};
$("gCh").onclick=e=>{const b=e.target.closest("button"); if(!b) return; gChap=b.dataset.c; [...$("gCh").querySelectorAll("button")].forEach(x=>x.classList.toggle("sel",x===b)); gMenu();};
document.addEventListener("keydown",e=>{ if(activeTab==="games"&&gKey) gKey(e); });

// ---- 1. Organ Blaster ----
function gBlast(a){
  const pool=shuffle(F.filter(f=>inCh(f[0])&&f[1].length<70)); if(!pool.length){a.innerHTML=gHead("💥 Organ Blaster","")+"<p>No cards for this chapter.</p>";return;}
  let i=0,score=0,lives=3,y=0,speed=0.9,combo=0,cur=null,busy=false;
  a.innerHTML=gHead("💥 Organ Blaster",`<span class="chip chS">⭐ <b id="bS">0</b></span><span class="chip chT">❤️ <b id="bL">3</b></span><span class="chip ch21">🔥 x<b id="bC">0</b></span>`)+
   `<div class="gfield" id="bF"><div class="gfall" id="bT"></div><div class="gfloor"></div></div><div class="gbtns">`+CH.map((c,k)=>`<button class="btn" data-c="${c}"><span class="chip ch${c}">${k+1}</span> Ch ${c} · ${CHN[c]}</button>`).join("")+`</div><p class="muted">Which chapter is this from? Speed goes up as you score.</p>`;
  const T=$("bT"),Fd=$("bF");
  const nxt=()=>{ if(i>=pool.length){i=0;shuffle(pool);} cur=pool[i++]; T.textContent=cur[1]; y=-10; busy=false; };
  const hit=c=>{ if(busy||!cur) return; busy=true;
    if(c==cur[0]){ combo++; score+=10+Math.min(combo,10)*2; if(!document.body.classList.contains("t-slowgames")) speed=Math.min(3.2,speed+0.06); Fd.classList.remove("gflash");void Fd.offsetWidth;Fd.classList.add("gflash"); nxt(); }
    else{ combo=0; lives--; Fd.classList.remove("gshake");void Fd.offsetWidth;Fd.classList.add("gshake"); T.textContent="❌ "+cur[1]+" → Ch "+cur[0]; setTimeout(()=>lives>0&&nxt(),900); }
    upd(); };
  const upd=()=>{ $("bS").textContent=score; $("bL").textContent=lives; $("bC").textContent=combo; if(lives<=0){ gXP(Math.round(score/10)); const nb=gBest("blast",score); gOver(a,"💥 Organ Blaster",`Score: ${score}`,"blast",nb);} };
  a.querySelectorAll(".gbtns button").forEach(b=>b.onclick=()=>hit(+b.dataset.c));
  gKey=e=>{ const k=+e.key; if(k>=1&&k<=4){e.preventDefault();hit(CH[k-1]);} };
  nxt(); let last=performance.now();
  const step=t=>{ const dt=(t-last)/16.7; last=t; if(!busy){ y+=speed*dt*0.55; T.style.top=y+"px"; if(y>Fd.clientHeight-T.offsetHeight-6){ busy=true; combo=0; lives--; T.textContent="💥 "+cur[1]+" → Ch "+cur[0]; upd(); if(lives>0) setTimeout(nxt,900);} } if(gLoop!==null) gLoop=requestAnimationFrame(step); };
  gLoop=requestAnimationFrame(step);
}

// ---- 2. Punnett Lab ----
function gPunnett(a){
  let round=0,score=0; const N=8;
  const pat=()=>{ const r=Math.random();
    if(r<0.33){ // autosomal recessive
      const P=[["Aa","Aa"],["Aa","AA"],["Aa","aa"],["aa","AA"]][Math.floor(Math.random()*4)];
      const ask=Math.random()<0.6?"aff":"car";
      return {type:"Autosomal recessive (e.g. cystic fibrosis)",key:"A = normal, a = disease allele. Affected = aa.",m:P[0],d:P[1],xl:false,ask,
        q:ask==="aff"?"Chance a child is AFFECTED?":"Chance a child is a CARRIER?",cls:g=>g==="aa"?"aff":g==="Aa"||g==="aA"?"car":"ok",want:ask==="aff"?["aff"]:["car"]};}
    if(r<0.6){ // autosomal dominant
      const P=[["Dd","dd"],["Dd","Dd"],["DD","dd"]][Math.floor(Math.random()*3)];
      return {type:"Autosomal dominant (e.g. Huntington's)",key:"D = disease allele (one copy is enough), d = normal.",m:P[0],d:P[1],xl:false,ask:"aff",
        q:"Chance a child is AFFECTED?",cls:g=>g.includes("D")?"aff":"ok",want:["aff"]};}
    // X-linked recessive
    const M=["XᴴXʰ","XᴴXʰ","XᴴXᴴ"][Math.floor(Math.random()*3)], Dd=Math.random()<0.65?"XᴴY":"XʰY";
    const qs=[["son","Chance a SON is affected?"],["dau","Chance a DAUGHTER is a carrier?"],["any","Chance ANY child is affected?"]];
    const pick=qs[Math.floor(Math.random()*3)];
    return {type:"X-linked recessive (e.g. hemophilia A)",key:"Xᴴ = normal, Xʰ = disease allele on the X. Y has no backup copy.",m:M,d:Dd,xl:true,ask:pick[0],q:pick[1]};
  };
  const split=(g,xl)=>xl?(g.endsWith("Y")?[g.slice(0,2),"Y"]:[g.slice(0,2),g.slice(2)]):[g[0],g[1]];
  const draw=()=>{ if(round>=N){ gXP(score*3); const nb=gBest("punnett",score); gOver(a,"🧬 Punnett Square Lab",`${score} / ${N} correct`,"punnett",nb); return; }
    const P=pat(); const ma=split(P.m,P.xl), da=split(P.d,P.xl); const cells=[]; ma.forEach(x=>da.forEach(y=>cells.push(P.xl?(y==="Y"?x+"Y":(x==="Xᴴ"?x+y:y+x)):[x,y].sort((p,q)=>p===p.toUpperCase()&&q!==q.toUpperCase()?-1:0).join(""))));
    let ans,cls;
    if(P.xl){ cls=g=>g.endsWith("Y")?(g.startsWith("Xʰ")?"aff":"ok"):(g==="XʰXʰ"?"aff":g.includes("Xʰ")?"car":"ok");
      const sons=cells.filter(g=>g.endsWith("Y")), daus=cells.filter(g=>!g.endsWith("Y"));
      ans=P.ask==="son"?sons.filter(g=>cls(g)==="aff").length/sons.length*100:P.ask==="dau"?daus.filter(g=>cls(g)==="car").length/daus.length*100:cells.filter(g=>cls(g)==="aff").length/4*100; }
    else { cls=P.cls; ans=cells.filter(g=>P.want.includes(cls(g))).length*25; }
    a.innerHTML=gHead("🧬 Punnett Square Lab",`<span class="chip chS">Round ${round+1}/${N}</span><span class="chip ch21">✅ ${score}</span>`)+
     `<div class="card"><div><span class="chip ch21">${P.type}</span></div><p class="muted">${P.key}</p><p style="font-size:1.1rem">👩 Mom: <b>${P.m}</b> &nbsp;×&nbsp; 👨 Dad: <b>${P.d}</b></p>
      <div class="pq" id="pq"><div class="hd"></div><div class="hd">${da[0]}</div><div class="hd">${da[1]}</div><div class="hd">${ma[0]}</div><div>?</div><div>?</div><div class="hd">${ma[1]}</div><div>?</div><div>?</div></div>
      <p style="font-size:1.15rem;text-align:center"><b>${P.q}</b></p><div class="gbtns" id="pA">`+[0,25,50,75,100].map(v=>`<button class="btn" data-v="${v}">${v}%</button>`).join("")+`</div><div id="pR"></div></div>`;
    $("pA").onclick=e=>{ const b=e.target.closest("button"); if(!b||$("pA").dataset.done) return; $("pA").dataset.done=1; const ok=+b.dataset.v===ans; if(ok) score++;
      b.classList.add(ok?"primary":"sel"); const cs=[...$("pq").children].filter((_,k)=>[4,5,7,8].includes(k)); cs.forEach((c,k)=>{ setTimeout(()=>{c.textContent=cells[k]; c.className=cls(cells[k]);},k*180); });
      $("pR").innerHTML=`<p style="text-align:center;margin-top:10px">${ok?"✅ Nice!":"❌ It's <b>"+ans+"%</b>."} <span class="muted">🟥 affected · 🟨 carrier · 🟩 unaffected</span></p><div class="row" style="justify-content:center"><button class="btn primary" id="pN">Next →</button></div>`;
      $("pN").onclick=()=>{round++;draw();}; };
    gKey=e=>{ if(e.key==="Enter"&&$("pN")) { e.preventDefault(); $("pN").click(); } };
  };
  draw();
}

// ---- 3. Memory Match ----
function gMatch(a){
  const pool=shuffle(F.filter(f=>inCh(f[0])&&f[1].length<=48&&f[2].length<=48)).slice(0,6);
  if(pool.length<3){a.innerHTML=gHead("🃏 Memory Match","")+"<p>Not enough short cards for this chapter. Try All.</p>";return;}
  const tiles=shuffle(pool.flatMap((f,k)=>[{k,t:f[1],s:"❓"},{k,t:f[2],s:"💡"}]));
  let open=[],got=0,moves=0,t0=Date.now(),lock=false;
  a.innerHTML=gHead("🃏 Memory Match",`<span class="chip chS">⏱ <b id="mT">0</b>s</span><span class="chip chT">Moves <b id="mM">0</b></span>`)+`<p class="muted">Match each term (❓) with its meaning (💡).</p><div class="mm" id="mm">`+tiles.map((x,i)=>`<div class="mt bk" data-i="${i}">${x.s}</div>`).join("")+`</div>`;
  gLoop=setInterval(()=>{$("mT").textContent=Math.round((Date.now()-t0)/1000);},500);
  $("mm").onclick=e=>{ const el=e.target.closest(".mt"); if(!el||lock||el.classList.contains("ok")||el.classList.contains("up")) return; const x=tiles[+el.dataset.i];
    el.classList.remove("bk"); el.classList.add("up"); el.textContent=x.t; open.push(el);
    if(open.length===2){ moves++; $("mM").textContent=moves; const [p,q]=open; const A=tiles[+p.dataset.i],B=tiles[+q.dataset.i];
      if(A.k===B.k&&A!==B){ p.className=q.className="mt ok"; open=[]; got++; if(got===pool.length){ const s=Math.round((Date.now()-t0)/1000); gXP(10+pool.length*2); const nb=gBest("match",s,true); setTimeout(()=>gOver(a,"🃏 Memory Match",`Done in ${s}s · ${moves} moves`,"match",nb),500);} }
      else { lock=true; setTimeout(()=>{ [p,q].forEach(z=>{z.className="mt bk"; z.textContent=tiles[+z.dataset.i].s;}); open=[]; lock=false; },900); } } };
}

// ---- 4. Snake or Sort ----
function gSort(a){
  const sets=SORT.filter(s=>inCh(s.ch));
  a.innerHTML=gHead("🐍 Snake or Sort","")+`<p class="muted">Pick a matchup. Tap the bucket where each clue belongs.</p><div class="gmenu">`+(sets.length?sets:SORT).map((s,i)=>`<div class="gcard" data-s="${SORT.indexOf(s)}"><span class="chip ch${s.ch}">Ch ${s.ch}</span><div style="margin-top:6px"><b>${s.n}</b></div><div class="gb">${s.i.length} clues · 🏆 ${gBest("sort_"+SORT.indexOf(s))==null?"–":gBest("sort_"+SORT.indexOf(s))+"%"}</div></div>`).join("")+`</div>`;
  a.querySelector(".gmenu").onclick=e=>{const c=e.target.closest(".gcard"); if(c) play(SORT[+c.dataset.s],+c.dataset.s);};
  function play(S0,si){ const items=shuffle(S0.i.slice()); let k=0,ok=0,miss=[];
    const draw=()=>{ if(k>=items.length){ const pct=Math.round(ok/items.length*100); gXP(ok*2); const nb=gBest("sort",pct)|gBest("sort_"+si,pct);
        gOver(a,"🐍 "+S0.n,`${ok} / ${items.length} sorted right (${pct}%)`,"sort",gBest("sort_"+si)===pct&&nb);
        if(miss.length) a.querySelector(".card").insertAdjacentHTML("beforeend",`<div style="text-align:left;margin-top:10px"><b>Review:</b><ul>`+miss.map(m=>`<li>${m[0]} → <b>${S0.b[m[1]]}</b></li>`).join("")+`</ul></div>`); return; }
      const it=items[k];
      a.innerHTML=gHead("🐍 "+S0.n,`<span class="chip chS">${k+1}/${items.length}</span><span class="chip ch21">✅ ${ok}</span>`)+
       `<div class="sitem" id="sI">${it[0]}</div><div class="sbin" style="grid-template-columns:repeat(${S0.b.length},1fr)">`+S0.b.map((b,j)=>`<button class="btn" data-j="${j}" style="padding:18px 6px">${j+1}. ${b}</button>`).join("")+`</div><div id="sR" style="text-align:center;margin-top:8px"></div>`;
      const go=j=>{ if(a.querySelector(".sbin").dataset.done) return; a.querySelector(".sbin").dataset.done=1; const right=j===it[1]; if(right) ok++; else miss.push(it);
        $("sR").innerHTML=right?"✅ Yes!":`❌ That one's <b>${S0.b[it[1]]}</b>`; $("sI").classList.add(right?"gflash":"gshake"); setTimeout(()=>{k++;draw();},right?500:1300); };
      a.querySelectorAll(".sbin button").forEach(b=>b.onclick=()=>go(+b.dataset.j));
      gKey=e=>{ const n=+e.key; if(n>=1&&n<=S0.b.length){e.preventDefault();go(n-1);} };
    };
    draw(); }
}

// ---- 5. Who's at Risk? ----
function gRisk(a){
  const re=/greatest risk|highest risk|most at risk|priority|first|most concerning|immediately|report|most important|urgent/i;
  let pool=shuffle(NCX.concat(Q).filter(q=>inCh(q.c)&&(q.risk||re.test(q.q)))); const seen=new Set(); pool=pool.filter(q=>!seen.has(q.q)&&seen.add(q.q)).slice(0,10);
  if(pool.length<3){a.innerHTML=gHead("🚨 Who's at Risk?","")+"<p>Not enough triage questions for this chapter. Try All.</p>";return;}
  let k=0,score=0,lives=3,tl=0; const SEC=25;
  const draw=()=>{ if(k>=pool.length||lives<=0){ gXP(score/5|0); const nb=gBest("risk",score); gOver(a,"🚨 Who's at Risk?",`Score: ${score} · ${lives>0?"Shift complete!":"Out of lives"}`,"risk",nb); return; }
    const q=pool[k]; const opts=shuffle(q.o.map((t,i)=>({t,ok:i===0}))); tl=SEC;
    a.innerHTML=gHead("🚨 Who's at Risk?",`<span class="chip chS">${k+1}/${pool.length}</span><span class="chip chT">❤️ ${lives}</span><span class="chip ch21">⭐ ${score}</span>`)+
      `<div class="card"><span class="chip ch${q.c}">Ch ${q.c}</span><p style="font-size:1.1rem;margin-top:8px"><b>${q.q}</b></p><div class="gbar"><div id="rB"></div></div><div class="sbin" id="rO">`+opts.map((o,i)=>`<button class="btn" data-i="${i}" style="text-align:left;padding:14px">${i+1}. ${o.t}</button>`).join("")+`</div><div id="rR"></div></div>`;
    const fin=(i)=>{ if(gLoop){clearInterval(gLoop);gLoop=null;} if($("rO").dataset.done) return; $("rO").dataset.done=1; const ok=i!=null&&opts[i].ok;
      if(ok) score+=10+Math.round(tl); else lives--;
      [...$("rO").children].forEach((b,j)=>{ if(opts[j].ok) b.classList.add("primary"); else if(j===i) b.classList.add("sel"); });
      $("rR").innerHTML=`<p>${ok?"✅ Correct!":i==null?"⏰ Time's up.":"❌ Not quite."} <span class="muted">${q.e||""}</span></p><div class="row"><button class="btn primary" id="rN">Next →</button></div>`;
      $("rN").onclick=()=>{k++;draw();}; };
    $("rO").onclick=e=>{const b=e.target.closest("button"); if(b) fin(+b.dataset.i);};
    gKey=e=>{ const n=+e.key; if(n>=1&&n<=opts.length&&!$("rO").dataset.done){e.preventDefault();fin(n-1);} else if(e.key==="Enter"&&$("rN")){e.preventDefault();$("rN").click();} };
    gLoop=setInterval(()=>{ if(!document.body.classList.contains("t-slowgames")) tl-=0.2; const b=$("rB"); if(b) b.style.width=Math.max(0,tl/SEC*100)+"%"; if(tl<=0) fin(null); },200);
  };
  draw();
}

// ---- 6. Mnemonic Slots ----
function gSlots(a){
  const pool=shuffle(SLOTS.filter(s=>inCh(s[0]))).slice(0,10); if(!pool.length){a.innerHTML=gHead("🎰 Mnemonic Slots","")+"<p>No hacks for this chapter.</p>";return;}
  const SYM=["🍒","🧠","💊","🩺","⭐","🧬","🫀","🍀"]; let k=0,coins=0,streakS=0;
  const draw=()=>{ if(k>=pool.length){ gXP(coins/5|0); const nb=gBest("slots",coins); gOver(a,"🎰 Mnemonic Slots",`You won ${coins} 🪙`,"slots",nb); return; }
    const s=pool[k];
    a.innerHTML=gHead("🎰 Mnemonic Slots",`<span class="chip chS">${k+1}/${pool.length}</span><span class="chip ch21">🪙 ${coins}</span><span class="chip chT">🔥 ${streakS}</span>`)+
     `<div class="card" style="text-align:center"><div class="reels"><div class="reel">🎰</div><div class="reel">🎰</div><div class="reel">🎰</div></div><button class="btn primary" id="spin" style="font-size:1.1rem;padding:12px 24px">🎲 SPIN (Space)</button><div id="sQ"></div></div>`;
    const spin=()=>{ if($("spin").disabled) return; $("spin").disabled=true; const R=[...a.querySelectorAll(".reel")]; let n=0;
      gLoop=setInterval(()=>{ R.forEach(r=>r.textContent=SYM[Math.floor(Math.random()*SYM.length)]); if(++n>12){ clearInterval(gLoop); gLoop=null;
        const jack=Math.random()<0.2; if(jack){const z=SYM[Math.floor(Math.random()*SYM.length)];R.forEach(r=>r.textContent=z);} const mult=jack?3:1;
        const opts=shuffle([s[2]].concat(s[3]));
        $("sQ").innerHTML=`${jack?'<p><b>🎉 JACKPOT! This one pays 3×</b></p>':''}<p style="font-size:1.15rem;margin:12px 0">${s[1].replace("___","<b style='color:var(--accent)'>____</b>")}</p><div class="gbtns" id="sO">`+opts.map((o,i)=>`<button class="btn" data-i="${i}">${i+1}. ${o}</button>`).join("")+`</div><div id="sRr"></div>`;
        const pick=i=>{ if($("sO").dataset.done) return; $("sO").dataset.done=1; const ok=opts[i]===s[2]; if(ok){streakS++; coins+=10*mult+streakS*2;} else streakS=0;
          [...$("sO").children].forEach((b,j)=>{ if(opts[j]===s[2]) b.classList.add("primary"); else if(j===i) b.classList.add("sel"); });
          $("sRr").innerHTML=`<p>${ok?"✅ +"+(10*mult+streakS*2)+" 🪙":"❌ It's <b>"+s[2]+"</b>"}</p><button class="btn primary" id="sN">Next spin →</button>`; $("sN").onclick=()=>{k++;draw();}; };
        $("sO").onclick=e=>{const b=e.target.closest("button"); if(b) pick(+b.dataset.i);};
        gKey=e=>{ const m=+e.key; if(m>=1&&m<=4&&$("sO")&&!$("sO").dataset.done){e.preventDefault();pick(m-1);} else if(e.key==="Enter"&&$("sN")){e.preventDefault();$("sN").click();} };
      } },90); };
    $("spin").onclick=spin; gKey=e=>{ if(e.code==="Space"){e.preventDefault();spin();} };
  };
  draw();
}
gMenu();
'''

TIDY = [
 [17,"Appendicitis: how it develops",["Lumen blocked (fecalith, gallstone, foreign material)","Pressure rises and bacteria multiply","Wall gets inflamed, swollen, full of pus","Ischemia and necrosis","Gangrene","Rupture / perforation","Generalized peritonitis"]],
 [17,"Appendicitis: what the client feels",["Periumbilical pain + nausea and vomiting","Severe, localized RLQ pain + rebound tenderness","Rupture: pain suddenly eases for a while","Pain returns severe and generalized, with guarding"]],
 [17,"Intestinal obstruction chain",["Gas and fluid pile up above the blockage","Distention","Stronger contractions, ↑ pressure","Veins compressed → edematous wall","Wall becomes ischemic","Necrosis / gangrene","Bacteria leak → peritonitis, septic shock"]],
 [17,"The vomiting reflex",["Deep breath, glottis closes, breathing stops","Gastroesophageal sphincter relaxes + abdominal muscles contract","Reverse peristalsis expels stomach contents"]],
 [17,"Alcoholic liver disease stages",["Fatty liver (reversible if alcohol stops)","Alcoholic hepatitis","End-stage cirrhosis"]],
 [17,"Cirrhosis: how the liver is destroyed",["Chronic injury","Scarring","Fibrosis","↓ Blood flow","Necrosis"]],
 [17,"Viral hepatitis stages",["Preicteric: fatigue, anorexia, nausea","Icteric: jaundice, light stools, dark urine","Posticteric: recovery, weakness lingers"]],
 [17,"Acute pancreatitis",["Enzymes activate inside the pancreas","Autodigestion","Spreads to nearby tissue (no capsule)","Necrosis + widespread inflammation","Hypovolemia and circulatory collapse"]],
 [18,"Post-strep glomerulonephritis",["Strep infection","Antibodies form","Weeks later: ↑ ASO titer","Antigen-antibody complexes deposit in glomerulus","Acute inflammation","↑ Permeability (hematuria) + ↓ GFR","Renin ↑ → high BP + edema"]],
 [18,"Nephrotic syndrome: why the edema",["Glomerular capillaries too permeable","Large amounts of protein lost in urine","Hypoalbuminemia","↓ Oncotic pressure","Fluid shifts into the third space","Generalized edema","↓ Blood volume → ↑ aldosterone → even more edema"]],
 [18,"Nephrotoxin acute renal failure",["Filtrate becomes concentrated","Toxin makes the tubule wall swollen and necrotic","Lumen obstructed","High back pressure on filtrate","↓ GFR","Oliguria"]],
 [18,"Chronic renal failure stages",["Decreased renal reserve: no symptoms","Renal insufficiency: large volumes of dilute urine","End-stage: azotemia, anemia, acidosis, oliguria"]],
 [20,"Carcinogenesis",["Exposure to a carcinogen","Initiation: irreversible DNA mutation","Initiated cells proliferate","Promoters / repeated exposure","More DNA and cell changes","Malignant cell","Cancer (tumor)"]],
 [21,"Teratogen timing in pregnancy",["Weeks 0–2: death of the embryo","Weeks 3–8: MAJOR abnormalities (organs forming)","Week 8 to term: minor abnormalities"]],
 [21,"Genetic testing, earliest to latest",["Before conception (family history, carrier screening)","CVS: placental tissue (earlier)","Amniocentesis: amniotic fluid (later)","Newborn: PKU heel stick"]],
 [21,"How trisomy happens",["Error during meiosis","Nondisjunction: chromosomes fail to separate","Gamete gets an extra chromosome","Fertilization","Trisomy (e.g. Down syndrome, trisomy 21)"]]
]
DATA += 'const TIDY='+json.dumps(TIDY,ensure_ascii=False)+';\n'
CSS += r'''
.tshelf{min-height:60px;border:2px dashed #444a8c;border-radius:14px;padding:8px;display:grid;gap:6px;margin:8px 0}
.tstep{background:#69f0ae;color:#111;font-weight:800;border-radius:10px;padding:10px 12px}
.tpile{display:grid;gap:8px}
.tpile .btn{text-align:left;padding:12px;white-space:normal}
.lfloor{display:flex;flex-wrap:wrap;gap:8px;min-height:50px;padding:8px;border:2px dashed #555;border-radius:14px;margin:8px 0}
.lchip{display:inline-block;line-height:1.25;margin:2px;background:#ffd54f;color:#222;font-weight:800;border-radius:999px;padding:8px 12px;cursor:pointer;border:3px solid transparent;font-size:.9rem}
.lchip.pick{border-color:#fff;transform:scale(1.06)}
.lchip.bad{background:#ff8a80}
.lbaskets{display:grid;gap:8px}
.lbasket{border:2px solid #444a8c;border-radius:14px;padding:10px;min-height:90px;cursor:pointer;background:#1b1b3a}
.lbasket h4{margin:0 0 6px}
.lbasket .lchip{font-size:.8rem;padding:6px 10px}
'''
JS += r'''
// ---- 7. Tidy Up ----
function gTidy(a){
  const sets=shuffle(TIDY.filter(t=>inCh(t[0]))).slice(0,5); if(!sets.length){a.innerHTML=gHead("🧹 Tidy Up","")+"<p>No processes for this chapter.</p>";return;}
  let k=0,miss=0,t0=Date.now(),perfect=0;
  const draw=()=>{ if(k>=sets.length){ const s=Math.round((Date.now()-t0)/1000); const sc=Math.max(0,sets.length*100-miss*15-s); gXP(10+perfect*4); const nb=gBest("tidy",sc); gOver(a,"🧹 Tidy Up",`Score ${sc} · ${perfect}/${sets.length} spotless · ${miss} slips · ${s}s`,"tidy",nb); return; }
    const T=sets[k], steps=T[2]; let pos=0, slip=0; const pile=shuffle(steps.map((t,i)=>({t,i})));
    a.innerHTML=gHead("🧹 Tidy Up",`<span class="chip chS">${k+1}/${sets.length}</span><span class="chip chT">Slips ${miss}</span>`)+
     `<div class="card"><span class="chip ch${T[0]}">Ch ${T[0]}</span> <b style="font-size:1.1rem">${T[1]}</b><p class="muted">Someone knocked this process over. Tap the steps in order, first to last.</p>
      <div class="tshelf" id="tS"><span class="muted">Step 1 goes here…</span></div><div class="tpile" id="tP">`+pile.map(p=>`<button class="btn" data-i="${p.i}">${p.t}</button>`).join("")+`</div><div id="tR"></div></div>`;
    $("tP").onclick=e=>{ const b=e.target.closest("button"); if(!b||b.disabled) return;
      if(+b.dataset.i===pos){ if(pos===0) $("tS").innerHTML=""; $("tS").insertAdjacentHTML("beforeend",`<div class="tstep">${pos+1}. ${b.textContent}</div>`); b.remove(); pos++;
        if(pos===steps.length){ if(!slip) perfect++; $("tR").innerHTML=`<p style="text-align:center">${slip?"✅ Tidy!":"✨ Spotless, no slips!"}</p><div class="row" style="justify-content:center"><button class="btn primary" id="tN">Next mess →</button></div>`; $("tN").onclick=()=>{k++;draw();}; gKey=e=>{if(e.key==="Enter"){e.preventDefault();$("tN").click();}}; } }
      else { slip++; miss++; b.classList.remove("gshake"); void b.offsetWidth; b.classList.add("gshake"); a.querySelector(".chT").textContent="Slips "+miss; } };
    gKey=null; };
  draw();
}

// ---- 8. Laundry Sort ----
function gLaundry(a){
  const sets=SORT.filter(s=>inCh(s.ch));
  a.innerHTML=gHead("🧺 Laundry Sort","")+`<p class="muted">All the clues got dumped on the floor. Tap a clue, then tap its basket. Hit <b>Check</b> when the floor is clean.</p><div class="gmenu">`+(sets.length?sets:SORT).map(s=>`<div class="gcard" data-s="${SORT.indexOf(s)}"><span class="chip ch${s.ch}">Ch ${s.ch}</span><div style="margin-top:6px"><b>${s.n}</b></div><div class="gb">${s.i.length} clues · 🏆 ${gBest("laundry_"+SORT.indexOf(s))==null?"–":gBest("laundry_"+SORT.indexOf(s))+"%"}</div></div>`).join("")+`</div>`;
  a.querySelector(".gmenu").onclick=e=>{const c=e.target.closest(".gcard"); if(c) play(SORT[+c.dataset.s],+c.dataset.s);};
  function play(S0,si){ const items=shuffle(S0.i.map((x,i)=>({t:x[0],b:x[1],at:-1,id:i}))); let pick=null,tries=0,t0=Date.now();
    const render=()=>{ a.innerHTML=gHead("🧺 "+S0.n,`<span class="chip chS">Checks: ${tries}</span>`)+
      `<div class="lfloor" id="lF">`+(items.filter(x=>x.at<0).map(x=>`<span class="lchip ${pick===x.id?"pick":""} ${x.bad?"bad":""}" data-id="${x.id}">${x.t}</span>`).join("")||'<span class="muted">✨ Floor is clean!</span>')+`</div>
       <div class="lbaskets" style="grid-template-columns:repeat(${S0.b.length},1fr)">`+S0.b.map((b,j)=>`<div class="lbasket" data-j="${j}"><h4>🧺 ${b}</h4>`+items.filter(x=>x.at===j).map(x=>`<span class="lchip" data-id="${x.id}">${x.t}</span>`).join(" ")+`</div>`).join("")+`</div>
       <div class="row" style="justify-content:center;margin-top:10px"><button class="btn primary" id="lC" ${items.some(x=>x.at<0)?"disabled":""}>✅ Check</button></div><p class="muted" style="text-align:center">Changed your mind? Tap a clue in a basket (with nothing picked up) to grab it again.</p>`;
      $("lF").onclick=e=>{const c=e.target.closest(".lchip"); if(!c) return; pick=+c.dataset.id===pick?null:+c.dataset.id; render();};
      a.querySelectorAll(".lbasket").forEach(B=>B.onclick=e=>{ const c=e.target.closest(".lchip"); if(c&&pick==null){ const it=items.find(x=>x.id==c.dataset.id); it.at=-1; pick=it.id; render(); return; }
        if(pick==null) return; const it=items.find(x=>x.id===pick); it.at=+B.dataset.j; it.bad=false; pick=null; render(); });
      $("lC").onclick=()=>{ tries++; const wrong=items.filter(x=>x.at!==x.b); if(!wrong.length){ const pct=Math.max(0,100-(tries-1)*20); gXP(items.length); const nb=gBest("laundry",pct)|gBest("laundry_"+si,pct); gOver(a,"🧺 "+S0.n,`All folded! ${tries===1?"First try 🎉":tries+" checks"} · ${Math.round((Date.now()-t0)/1000)}s`,"laundry",gBest("laundry_"+si)===pct&&nb); return; }
        wrong.forEach(x=>{x.at=-1;x.bad=true;}); render(); };
    };
    render(); }
}
'''
JS = JS.replace(''' ["slots","🎰","Mnemonic Slots","Spin the reels, then fill in the missing piece of a memory hack."]];''',''' ["slots","🎰","Mnemonic Slots","Spin the reels, then fill in the missing piece of a memory hack."],
 ["tidy","🧹","Tidy Up","A disease process got knocked over. Tap the steps back into the right order."],
 ["laundry","🧺","Laundry Sort","Every clue is dumped on the floor at once. Toss each one into the right basket, then check."]];''')
JS = JS.replace("({blast:gBlast,punnett:gPunnett,match:gMatch,sort:gSort,risk:gRisk,slots:gSlots})","({blast:gBlast,punnett:gPunnett,match:gMatch,sort:gSort,risk:gRisk,slots:gSlots,tidy:gTidy,laundry:gLaundry})")
JS = JS.replace("\ngMenu();\n","\n")+"\ngMenu();\n"
