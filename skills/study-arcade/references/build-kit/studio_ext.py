"""🎬 Study Studio (add-on): turn the notes, lecture material or book text into a narrated video
lesson or a two-host audio chat, in the spirit of NotebookLM's Video and Audio Overviews.

- Sources: any unit of the arcade's 📖 Notes, plus 📥 My material (pasted text or a .txt/.md file such
  as the 🎙️ Lecture Companion notes export or a book chapter). My material stays on this device
  (localStorage `arcStudioSrc`, not synced); nothing is uploaded except to Claude when asked.
- 🎬 Video lesson and 🎧 Audio chat are written by Claude (artifact capability `sample`), as JSON,
  paraphrased, with 3 check-yourself questions at the end.
- ⚡ Quick lesson builds a video lesson straight from the notes, with no Claude call.
- Narration: the `tts` capability (Claude voices) when offered, else the browser's voice, else silent
  captions on a timer. Words are always on screen (captions + transcript).
- Lessons are saved in `ppxStudio` (last 12, synced).
"""

NAV = '<button data-t="studio">🎬 Study Studio</button>'

SECTION = '''
<section id="studio" class="hidden">
  <div class="card"><div class="big">🎬 Study Studio</div>
    <p class="muted" style="margin:6px 0">Turn your notes, lecture material or book into a narrated video lesson or a two-host audio chat. Pick what to learn from, then pick what to make.</p>
    <div class="stH">1. What to learn from</div>
    <div id="stSrc" class="stChips" role="group" aria-label="Sources"></div>
    <details id="stAdd"><summary>📥 Add my own material (lecture notes, book text…)</summary>
      <p class="muted">Paste text or pick a .txt / .md file, like the 🎙️ Lecture Companion notes file. It stays on this device.</p>
      <label class="stFull">Name <input id="stAddN" maxlength="60" placeholder="e.g. Chapter 12 reading"></label>
      <label class="stFull">Text <textarea id="stAddT" rows="5" placeholder="Paste here"></textarea></label>
      <div class="row"><label class="btn">📄 Pick a file<input type="file" id="stAddF" accept=".txt,.md,text/plain,text/markdown" hidden></label>
        <button class="btn primary" id="stAddGo" type="button">➕ Add</button><span id="stAddMsg" class="muted" role="status"></span></div>
    </details>
    <div class="stH">2. What to make</div>
    <div class="row stMake">
      <button class="btn primary" id="stVideo" type="button">🎬 Video lesson</button>
      <button class="btn primary" id="stAudio" type="button">🎧 Audio chat</button>
      <button class="btn" id="stQuick" type="button">⚡ Quick lesson (no AI)</button>
      <label class="stLen">Length <select id="stLen"><option value="short">Short (~3 min)</option><option value="long">Longer (~6 min)</option></select></label>
    </div>
    <p id="stNoAI" class="muted hidden">🎬 and 🎧 need Claude, which isn't available in this view. ⚡ Quick lesson still works.</p>
    <p id="stMsg" class="muted" role="status" aria-live="polite"></p>
  </div>
  <div class="card hidden" id="stPlayer">
    <div class="stTop"><div class="big" id="stTitle"></div><button class="btn" id="stClose" type="button" aria-label="Close lesson">✕</button></div>
    <div id="stStage" class="stStage" aria-live="off">
      <div class="stEmoji" id="stEmoji" aria-hidden="true"></div>
      <div class="stSTitle" id="stSTitle"></div>
      <ul class="stBul" id="stBul"></ul>
      <div class="stCap" id="stCap"></div>
    </div>
    <div id="stDots" class="stDots" role="group" aria-label="Scenes"></div>
    <div class="row stCtl">
      <button class="btn" id="stPrev" type="button" aria-label="Previous">⏮</button>
      <button class="btn primary" id="stPlay" type="button">▶️ Play</button>
      <button class="btn" id="stNext" type="button" aria-label="Next">⏭</button>
      <label class="stLen">Speed <select id="stRate"><option>0.8</option><option selected>1</option><option>1.25</option><option>1.5</option></select></label>
      <button class="btn" id="stVoice" type="button" aria-pressed="true">🔊 Voice on</button>
      <button class="btn" id="stFull" type="button">⛶ Full screen</button>
    </div>
    <p class="muted" id="stVoiceNote"></p>
    <details id="stScript"><summary>📜 Transcript</summary><ol id="stLines" class="stLines"></ol></details>
    <div id="stCheck"></div>
  </div>
  <div class="card"><div class="big">📼 My lessons</div><div id="stSaved"></div></div>
</section>
'''

CSS = r'''
#studio .stH{font-weight:700;margin:14px 0 6px}
#studio .stChips{display:flex;flex-wrap:wrap;gap:6px}
#studio .stChips button{min-height:44px}
#studio .stChips button[aria-pressed="true"]{background:var(--accent);color:#1a1300;border-color:var(--accent)}
#studio .stChips .stX{padding:0 10px}
#studio details>summary{min-height:44px;display:flex;align-items:center;cursor:pointer}
#studio label.stFull{display:flex;flex-direction:column;gap:4px;margin:8px 0}
#studio input:not([type=file]),#studio textarea,#studio select{min-height:44px;padding:8px 10px;border-radius:10px;border:1px solid #555;background:#151628;color:inherit;font:inherit;box-sizing:border-box}
#studio textarea{width:100%}
#studio .stLen{display:inline-flex;align-items:center;gap:6px}
#studio .btn{min-height:44px}
#studio .stTop{display:flex;justify-content:space-between;align-items:center;gap:8px}
#studio .stStage{position:relative;aspect-ratio:16/9;max-height:72vh;width:100%;border-radius:16px;overflow:hidden;margin:10px 0;
  background:radial-gradient(circle at 20% 15%,#3a2f80,#14152b 70%);color:#fff;display:flex;flex-direction:column;justify-content:center;padding:4% 6% 14%;box-sizing:border-box}
#studio .stStage.audio{background:radial-gradient(circle at 80% 20%,#1f5f6b,#121a2b 70%)}
#studio .stEmoji{font-size:clamp(2rem,7vw,4.2rem);line-height:1}
#studio .stSTitle{font-size:clamp(1.1rem,3.6vw,2.1rem);font-weight:800;margin:.3em 0}
#studio .stBul{margin:0;padding-left:1.2em;font-size:clamp(.85rem,2.4vw,1.3rem);line-height:1.45}
#studio .stBul li{opacity:0;transform:translateY(6px);transition:opacity .4s,transform .4s}
#studio .stBul li.on{opacity:1;transform:none}
#studio .stCap{position:absolute;left:4%;right:4%;bottom:4%;background:rgba(0,0,0,.62);border-radius:10px;padding:.4em .7em;font-size:clamp(.78rem,2vw,1.05rem);line-height:1.4;max-height:34%;overflow:auto}
#studio .stCap:empty{display:none}
#studio .stStage:fullscreen{max-height:none;border-radius:0;aspect-ratio:auto}
#studio .stDots{display:flex;flex-wrap:wrap;gap:4px}
#studio .stDots button{min-width:44px;min-height:44px;border-radius:10px;border:1px solid #2c2f5c;background:var(--panel);color:inherit}
#studio .stDots button.on{background:var(--accent);color:#1a1300}
#studio .stLines li{margin:4px 0;padding:4px 6px;border-radius:8px}
#studio .stLines li.on{background:rgba(255,204,0,.18);outline:2px solid var(--accent)}
#studio .stLines b{margin-right:4px}
#studio .stSavedRow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 0;border-bottom:1px solid #2c2f5c}
#studio .stSavedRow .xn{flex:1 1 160px}
#studio .stQ{margin:8px 0}
@media (max-width:640px){#studio .stStage{aspect-ratio:auto;min-height:300px;padding:18px 18px 110px}#studio .stCap{max-height:96px}}
@media (prefers-reduced-motion:reduce){#studio .stBul li{transition:none}}
body.light #studio input:not([type=file]),body.light #studio textarea,body.light #studio select{background:#fff;border-color:#bbb}
body.light #studio .stDots button{border-color:#d6d6e6}
body.light #studio .stLines li.on{background:#fff3c4}
body.light #studio .stSavedRow{border-color:#e0e0ee}
body.cb #studio .stLines li.on{outline-style:dashed}
'''

JS = r'''
(()=>{
 const $s=id=>document.getElementById(id); if(!$s("studio")) return;
 const nav=$s("nav");
 const el=(tag,cls,txt)=>{ const x=document.createElement(tag); if(cls) x.className=cls; if(txt!=null) x.textContent=txt; return x; };
 const LS={get:(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true;}catch(e){return false;}}};
 const msg=t=>{ $s("stMsg").textContent=t||""; };
 let sample=null, tts=null, busy=false, picked=new Set();

 // ── sources ──
 function units(){ const out=[]; const N=$s("notes"); if(!N) return out;
  N.querySelectorAll("h2.chh").forEach(h=>{ const id=h.id||("u"+out.length), parts=[]; let n=h.nextElementSibling;
   while(n&&!(n.matches&&n.matches("h2.chh"))){ if(n.matches&&n.matches("details.note")) parts.push({t:(n.querySelector("summary")||{}).textContent||"",b:[...n.querySelectorAll("li")].map(li=>li.textContent.replace(/\s+/g," ").trim()).filter(Boolean)}); n=n.nextElementSibling; }
   if(parts.length) out.push({id:"n:"+id,n:h.textContent.replace(/\s+/g," ").trim(),parts}); });
  return out; }
 const mine=()=>LS.get("arcStudioSrc",[]).filter(x=>x&&x.id&&x.text);
 function sources(){ return [...units().map(u=>({id:u.id,n:u.n,kind:"notes",u})),...mine().map(m=>({id:"m:"+m.id,n:m.n,kind:"mine",m}))]; }
 const textOf=s=>s.kind==="notes"?s.u.parts.map(p=>"## "+p.t.trim()+"\n"+p.b.map(b=>"- "+b).join("\n")).join("\n"):s.m.text;
 function drawSrc(){ const box=$s("stSrc"); box.textContent=""; const S=sources();
  [...picked].forEach(id=>{ if(!S.some(s=>s.id===id)) picked.delete(id); });
  if(!picked.size&&S.length) picked.add(S[0].id);
  S.forEach(s=>{ const b=el("button","btn",(s.kind==="mine"?"📥 ":"📖 ")+s.n); b.type="button"; b.setAttribute("aria-pressed",picked.has(s.id));
   b.onclick=()=>{ picked.has(s.id)?picked.delete(s.id):picked.add(s.id); drawSrc(); }; box.append(b);
   if(s.kind==="mine"){ const x=el("button","btn stX","🗑️"); x.type="button"; x.setAttribute("aria-label","Remove "+s.n);
    x.onclick=()=>{ if(!confirm(`Remove “${s.n}” from this device?`)) return; LS.set("arcStudioSrc",mine().filter(m=>"m:"+m.id!==s.id)); picked.delete(s.id); drawSrc(); }; box.append(x); } });
  if(!S.length) box.append(el("p","muted","No notes in this arcade yet. Add your own material below.")); }
 function addMine(n,text){ text=String(text||"").replace(/\r/g,"").trim(); if(!text){ $s("stAddMsg").textContent="Paste some text or pick a file first."; return; }
  const M=mine(); const m={id:Date.now().toString(36),n:(n||text.split("\n")[0]).replace(/^#+\s*/,"").trim().slice(0,60)||"My material",text:text.slice(0,200000)};
  M.push(m); if(!LS.set("arcStudioSrc",M)){ $s("stAddMsg").textContent="That's too big to keep on this device. Try a shorter part."; return; }
  picked.add("m:"+m.id); $s("stAddN").value=""; $s("stAddT").value=""; $s("stAddMsg").textContent="✅ Added “"+m.n+"”."; drawSrc(); }
 $s("stAddGo").onclick=()=>addMine($s("stAddN").value.trim(),$s("stAddT").value);
 $s("stAddF").onchange=ev=>{ const f=ev.target.files&&ev.target.files[0]; if(!f) return;
  if(f.size>1500000){ $s("stAddMsg").textContent="That file is too big. Try one chapter at a time."; return; }
  f.text().then(t=>{ addMine($s("stAddN").value.trim()||f.name.replace(/\.(txt|md)$/i,""),t); ev.target.value=""; }); };
 function chosen(){ const S=sources().filter(s=>picked.has(s.id)); return {S,name:S.map(s=>s.n).join(" + "),text:S.map(s=>"# "+s.n+"\n"+textOf(s)).join("\n\n")}; }

 // ── making lessons ──
 const LEN={short:{sc:"4 to 6",ln:"14 to 18",cap:9000},long:{sc:"7 to 10",ln:"24 to 32",cap:16000}};
 async function askJSON(prompt){ let v=null; try{ v=sample.json?await sample.json(prompt):null; }catch(e){ if(e&&e.code) throw e; }
  if(!v){ const r=await sample(prompt); const t=(r&&r.text)||""; const m=t.match(/\{[\s\S]*\}/); v=m?JSON.parse(m[0]):null; } return v; }
 const clean=(s,n)=>String(s==null?"":s).replace(/\s+/g," ").trim().slice(0,n);
 async function make(kind){ if(busy) return; const C=chosen(); if(!C.S.length){ msg("Pick at least one source above."); return; }
  if(!sample){ msg("Claude isn't available here. Try ⚡ Quick lesson."); return; }
  const L=LEN[$s("stLen").value]||LEN.short; const src=C.text.slice(0,L.cap);
  const rules=`Teach a nursing/college student from the SOURCE below. Explain in your own words (do not copy sentences), be accurate, plain language, short sentences, bold nothing, no markdown. Only use facts in the source or basic textbook knowledge. End with 3 check-yourself questions with short answers. Reply with JSON only.`;
  const prompt=kind==="video"
   ?`${rules}\nMake a narrated explainer video of ${L.sc} scenes. JSON shape: {"title":"…","scenes":[{"emoji":"one emoji","title":"≤8 words","bullets":["≤10 words", "…up to 4"],"say":"what the narrator says, 2-4 sentences, ≤450 characters"}],"check":[{"q":"…","a":"…"}]}\nSOURCE (${C.name}):\n"""${src}"""`
   :`${rules}\nWrite a lively two-host study podcast of ${L.ln} turns between Sam (curious, asks questions, makes connections) and Riley (explains clearly, uses memory tricks and nursing priorities). Each turn ≤400 characters. JSON shape: {"title":"…","lines":[{"who":"Sam"|"Riley","text":"…"}],"check":[{"q":"…","a":"…"}]}\nSOURCE (${C.name}):\n"""${src}"""`;
  busy=true; ["stVideo","stAudio"].forEach(i=>$s(i).disabled=true); msg(kind==="video"?"🎬 Claude is writing your video lesson…":"🎧 Claude is writing your audio chat…");
  try{ const v=await askJSON(prompt); const les=normalize(kind,v,C.name); if(!les) throw {msg:"Claude's answer didn't come back in the right shape. Try again."};
   saveLesson(les); open(les); msg("");
  }catch(e){ const c=e&&e.code; msg(c==="rate_limited"?"Claude is busy right now. Wait a minute and try again.":c==="not_granted"?"Claude is turned off for this page. ⚡ Quick lesson still works.":(e&&e.msg)||"Something went wrong. Try again.");
   if(c==="not_granted"){ sample=null; aiUi(); }
  }finally{ busy=false; ["stVideo","stAudio"].forEach(i=>$s(i).disabled=!sample); } }
 function normalize(kind,v,src){ if(!v||typeof v!=="object") return null;
  const check=(Array.isArray(v.check)?v.check:[]).slice(0,5).map(x=>({q:clean(x&&x.q,300),a:clean(x&&x.a,400)})).filter(x=>x.q&&x.a);
  const base={id:Date.now().toString(36),kind,title:clean(v.title,80)||src,src:clean(src,120),at:Date.now(),check};
  if(kind==="video"){ const sc=(Array.isArray(v.scenes)?v.scenes:[]).slice(0,14).map(s=>({emoji:[...clean(s&&s.emoji,8)].slice(0,2).join("")||"📘",title:clean(s&&s.title,90),bullets:(Array.isArray(s&&s.bullets)?s.bullets:[]).slice(0,5).map(b=>clean(b,140)).filter(Boolean),say:clean(s&&s.say,1200)})).filter(s=>s.title||s.say);
   return sc.length?Object.assign(base,{scenes:sc}):null; }
  const ln=(Array.isArray(v.lines)?v.lines:[]).slice(0,60).map(l=>({who:/riley/i.test(l&&l.who)?"Riley":"Sam",text:clean(l&&l.text,900)})).filter(l=>l.text);
  return ln.length?Object.assign(base,{lines:ln}):null; }
 function quick(){ const C=chosen(); if(!C.S.length){ msg("Pick at least one source above."); return; } const sc=[];
  C.S.forEach(s=>{ if(s.kind==="notes") s.u.parts.forEach(p=>sc.push({title:p.t.trim(),bullets:p.b.slice(0,4)}));
   else { let cur=null; s.m.text.split("\n").forEach(line=>{ const t=line.trim(); if(!t) return; const h=t.match(/^#{1,3}\s+(.*)/);
     if(h||!cur){ cur={title:h?h[1]:s.n,bullets:[]}; sc.push(cur); if(h) return; } if(cur.bullets.length<4) cur.bullets.push(t.replace(/^[-*•!?]\s*/,"").split("|")[0].trim()); }); } });
  const scenes=sc.filter(s=>s.title||s.bullets.length).slice(0,40).map(s=>({emoji:"📘",title:clean(s.title,90),bullets:s.bullets.map(b=>clean(b,140)).filter(Boolean),say:clean(s.title+". "+s.bullets.join(". "),1200)}));
  if(!scenes.length){ msg("Nothing to make a lesson from in that source."); return; }
  const les={id:Date.now().toString(36),kind:"video",title:"⚡ "+clean(C.name,70),src:clean(C.name,120),at:Date.now(),check:[],scenes,quick:true};
  saveLesson(les); open(les); msg(""); }
 $s("stVideo").onclick=()=>make("video"); $s("stAudio").onclick=()=>make("audio"); $s("stQuick").onclick=quick;

 // ── saved ──
 // stored as {list:[…]}: account sync treats a bare array as an unordered set
 const saved=()=>{ const v=LS.get("ppxStudio",null); return (Array.isArray(v)?v:(v&&Array.isArray(v.list))?v.list:[]).filter(x=>x&&x.id&&(x.scenes||x.lines)).sort((a,b)=>(b.at||0)-(a.at||0)); };
 const putSaved=A=>LS.set("ppxStudio",{list:A});
 function saveLesson(l){ const A=saved().filter(x=>x.id!==l.id); A.unshift(l); while(A.length>12) A.pop(); while(A.length&&!putSaved(A)) A.pop(); drawSaved(); }
 function drawSaved(){ const box=$s("stSaved"); box.textContent=""; const A=saved(); if(!A.length){ box.append(el("p","muted","Lessons you make are kept here (the last 12).")); return; }
  A.forEach(l=>{ const r=el("div","stSavedRow"); r.append(el("span","xn",(l.kind==="audio"?"🎧 ":"🎬 ")+l.title+" · "+new Date(l.at).toLocaleDateString()));
   const p=el("button","btn","▶️ Open"); p.type="button"; p.setAttribute("aria-label","Open "+l.title); p.onclick=()=>open(l); r.append(p);
   const d=el("button","btn","🗑️"); d.type="button"; d.setAttribute("aria-label","Delete "+l.title); d.onclick=()=>{ if(confirm(`Delete “${l.title}”?`)){ putSaved(saved().filter(x=>x.id!==l.id)); if(cur&&cur.id===l.id) close(); drawSaved(); } }; r.append(d);
   box.append(r); }); }

 // ── narrator: Claude voice → browser voice → timed captions ──
 let voiceOn=true, run=0, timers=[];
 const rate=()=>parseFloat($s("stRate").value)||1;
 const later=(f,ms)=>{ const t=setTimeout(f,ms); timers.push(t); return t; };
 const est=t=>Math.max(1800,String(t).length*60/rate());
 function browserVoice(who){ try{ const V=speechSynthesis.getVoices().filter(v=>/^en/i.test(v.lang)); return V.length?V[(who==="Riley"?1:0)%V.length]:null; }catch(e){ return null; } }
 function say(text,who){ const my=run;
  if(voiceOn&&tts) return tts.speak(text,Object.assign({rate:Math.min(1.5,Math.max(.7,rate()))},who?{voice:who==="Riley"?"airy":"buttery"}:{})).catch(e=>{ if(e&&e.code==="not_granted"){ tts=null; voiceNote(); } if(e&&(e.code==="busy"||e.code==="rate_limited")) return new Promise(r=>later(r,est(text))); if(my===run&&e&&e.code&&e.code!=="viewer_stopped"&&e.code!=="interrupted") return new Promise(r=>later(r,est(text))); throw "stopped"; });
  if(voiceOn&&window.speechSynthesis&&window.SpeechSynthesisUtterance) return new Promise(res=>{ try{ const u=new SpeechSynthesisUtterance(text); u.rate=rate(); const v=browserVoice(who); if(v) u.voice=v; if(who==="Riley") u.pitch=1.15;
   let done=false; const fin=()=>{ if(!done){ done=true; res(); } }; u.onend=fin; u.onerror=fin; later(fin,est(text)*2.2+4000); speechSynthesis.speak(u); }catch(e){ later(res,est(text)); } });
  return new Promise(r=>later(r,est(text))); }
 function hush(){ run++; timers.forEach(clearTimeout); timers=[]; try{ tts&&tts.stop(); }catch(e){} try{ window.speechSynthesis&&speechSynthesis.cancel(); }catch(e){} }
 function voiceNote(){ $s("stVoiceNote").textContent=!voiceOn?"Voice is off: captions move on by themselves.":tts?"🔊 Narrated with a Claude voice.":window.speechSynthesis?"🔊 Narrated with your device's voice.":"No voice on this device: captions move on by themselves."; }
 $s("stVoice").onclick=()=>{ voiceOn=!voiceOn; $s("stVoice").setAttribute("aria-pressed",voiceOn); $s("stVoice").textContent=voiceOn?"🔊 Voice on":"🔇 Voice off"; voiceNote(); if(playing){ pause(); play(); } };
 $s("stRate").onchange=()=>{ try{ tts&&tts.setRate&&tts.setRate(Math.min(1.5,Math.max(.7,rate()))); }catch(e){} };

 // ── player ──
 let cur=null, idx=0, playing=false;
 const count=()=>cur?(cur.kind==="audio"?cur.lines.length:cur.scenes.length):0;
 function open(l){ hush(); playing=false; cur=l; idx=0; $s("stPlayer").classList.remove("hidden"); $s("stTitle").textContent=(l.kind==="audio"?"🎧 ":"🎬 ")+l.title;
  $s("stStage").classList.toggle("audio",l.kind==="audio");
  const D=$s("stDots"); D.textContent=""; const n=count();
  if(l.kind==="video") for(let i=0;i<n;i++){ const b=el("button",null,String(i+1)); b.type="button"; b.setAttribute("aria-label","Scene "+(i+1)+": "+l.scenes[i].title); b.onclick=()=>jump(i); D.append(b); }
  const OL=$s("stLines"); OL.textContent="";
  (l.kind==="audio"?l.lines.map(x=>[x.who+":",x.text]):l.scenes.map(s=>[s.emoji+" "+s.title+":",s.say])).forEach(([h,t],i)=>{ const li=el("li"); li.append(el("b",null,h),document.createTextNode(t)); li.onclick=()=>jump(i); OL.append(li); });
  $s("stScript").open=l.kind==="audio";
  const K=$s("stCheck"); K.textContent=""; if(l.check&&l.check.length){ K.append(el("div","stH","🧠 Check yourself"));
   l.check.forEach(c=>{ const d=el("details","stQ"); d.append(el("summary",null,c.q),el("p",null,"✅ "+c.a)); K.append(d); }); }
  voiceNote(); show(); $s("stPlayer").scrollIntoView({block:"start"}); }
 function close(){ hush(); playing=false; cur=null; $s("stPlayer").classList.add("hidden"); }
 function show(reveal){ if(!cur) return; const n=count();
  [...$s("stDots").children].forEach((b,i)=>b.classList.toggle("on",i===idx));
  [...$s("stLines").children].forEach((li,i)=>li.classList.toggle("on",i===idx));
  const B=$s("stBul"); B.textContent="";
  if(cur.kind==="video"){ const s=cur.scenes[idx]; $s("stEmoji").textContent=s.emoji; $s("stSTitle").textContent=s.title; s.bullets.forEach(b=>B.append(el("li",reveal?null:"on",b))); $s("stCap").textContent=s.say; }
  else { const l=cur.lines[idx]; $s("stEmoji").textContent=l.who==="Riley"?"🧑‍🏫":"🙋"; $s("stSTitle").textContent=l.who; $s("stCap").textContent=l.text; }
  $s("stPrev").disabled=idx<=0; $s("stNext").disabled=idx>=n-1;
  $s("stPlay").textContent=playing?"⏸ Pause":(idx>=n-1&&done?"🔁 Replay":"▶️ Play"); }
 let done=false;
 function step(){ if(!playing||!cur) return; const my=run, n=count();
  show(cur.kind==="video");
  const text=cur.kind==="video"?cur.scenes[idx].say:cur.lines[idx].text, who=cur.kind==="audio"?cur.lines[idx].who:null;
  if(cur.kind==="video"){ const lis=[...$s("stBul").children], per=est(text)/(lis.length+1); lis.forEach((li,i)=>later(()=>li.classList.add("on"),per*(i+.5))); }
  const li=$s("stLines").children[idx]; if(li&&$s("stScript").open) try{ li.scrollIntoView({block:"nearest"}); }catch(e){}
  say(text,who).then(()=>{ if(my!==run||!playing) return; $s("stBul").querySelectorAll("li").forEach(x=>x.classList.add("on"));
   if(idx<n-1){ later(()=>{ if(my===run&&playing){ idx++; step(); } },cur.kind==="video"?700:250); } else { playing=false; done=true; show(); } },()=>{}); }
 function play(){ if(!cur) return; if(done&&idx>=count()-1){ idx=0; } done=false; hush(); playing=true; step(); }
 function pause(){ hush(); playing=false; show(); }
 function jump(i){ if(!cur) return; const was=playing; hush(); playing=false; done=false; idx=Math.max(0,Math.min(count()-1,i)); if(was){ playing=true; step(); } else show(); }
 $s("stPlay").onclick=()=>playing?pause():play();
 $s("stPrev").onclick=()=>jump(idx-1); $s("stNext").onclick=()=>jump(idx+1);
 $s("stClose").onclick=close;
 $s("stFull").onclick=()=>{ const s=$s("stStage"); try{ document.fullscreenElement?document.exitFullscreen():(s.requestFullscreen||s.webkitRequestFullscreen).call(s); }catch(e){} };
 document.addEventListener("keydown",ev=>{ if(!cur||$s("studio").classList.contains("hidden")||/INPUT|TEXTAREA|SELECT/.test((ev.target||{}).tagName||"")) return;
  if(ev.key==="ArrowRight"){ jump(idx+1); ev.preventDefault(); } else if(ev.key==="ArrowLeft"){ jump(idx-1); ev.preventDefault(); } });

 // ── tab ──
 nav.addEventListener("click",ev=>{ const b=ev.target.closest("button[data-t]"); if(!b||b.dataset.ctLink) return; const on=b.dataset.t==="studio";
  $s("studio").classList.toggle("hidden",!on); if(on){ drawSrc(); drawSaved(); } else if(playing) pause(); });
 function aiUi(){ $s("stNoAI").classList.toggle("hidden",!!sample); ["stVideo","stAudio"].forEach(i=>$s(i).disabled=!sample); }
 aiUi(); drawSaved(); voiceNote();
 try{ if(window.claude&&claude.use){ claude.use("sample").then(s=>{ sample=s||null; aiUi(); }).catch(()=>{}); claude.use("tts").then(t=>{ tts=t||null; voiceNote(); }).catch(()=>{}); } }catch(e){}
 window.__studio={sources,chosen,picked,open,quick,saved,state:()=>({idx,playing,done,cur:cur&&cur.id,tts:!!tts,sample:!!sample})};
})();
'''
