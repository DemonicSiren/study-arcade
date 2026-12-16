# ✍️ Free-recall add-on (v1.2.0): one shared typed-answer component, window.__typed = typedAnswer(target, opts),
# used by "✍️ Type it" on Flashcards and by 🧠 Brain dump in Study Notes. The writing tools decorate it:
# spellok (forgive spelling), voice (🎤 speech-to-text), predict (glossary chips), wordbank (tap words).

TOOLS = {
    "memory": [("braindump", "🧠 Brain dump",
                "A box at the end of each note section: type or say everything you remember, then see which key terms you left out", None)],
    "writing": [
        ("spellok", "Forgive spelling", "Typed answers count when they're close: \"pyelonefritis\" is right, and you see the correct spelling", None),
        ("voice", "🎤 Speak your answer", "A microphone button on every typing box, using your browser's speech-to-text", None),
        ("predict", "Word suggestions", "While you type, matching glossary terms show up as chips you can tap", None),
        ("wordbank", "Word-bank answers", "Typing boxes get a row of words to tap instead of typing everything", None),
    ],
}

CSS = r'''
.ta-box{margin:10px auto 0;max-width:640px}
.ta-row{display:flex;gap:6px;align-items:stretch}
.ta-in{flex:1;min-width:0;min-height:44px;font-size:1rem;padding:9px 11px;border-radius:10px;border:1px solid #555;background:var(--bg);color:var(--ink);font-family:inherit}
textarea.ta-in{min-height:110px;resize:vertical}
.ta-row .btn{min-height:44px;min-width:44px}
.ta-mic.on{background:#e53935;color:#fff}
body.cb .ta-mic.on{background:#fb8c00;color:#111}
.ta-chips,.ta-bank{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.ta-chips:empty,.ta-bank:empty{display:none}
.ta-chip{min-height:44px;padding:6px 12px;border-radius:999px;border:1px solid var(--accent);background:var(--panel2);color:var(--ink);font-size:.95rem;cursor:pointer}
.ta-bank .ta-chip{border-style:dashed}
.ta-res{margin-top:8px;padding:8px 10px;border-radius:10px;background:var(--panel2)}.ta-res:empty{display:none}
.ta-res.ok{border-left:4px solid #43a047}.ta-res.no{border-left:4px solid #ff8a65}
body.cb .ta-res.ok{border-left-color:#1e88e5}body.cb .ta-res.no{border-left-color:#fb8c00}
body.t-gentle .ta-res.no{border-left-color:var(--muted)}
.ta-miss{display:inline-block;margin:3px 4px 0 0;padding:2px 9px;border-radius:999px;background:#ff8a6533;font-size:.9rem}
body.cb .ta-miss{background:#fb8c0033}
.bd-wrap{margin-top:10px;padding-top:8px;border-top:1px dashed #ffffff26}
.bd-wrap>.btn{min-height:44px}
#fTypeBox:empty{display:none}
body.light .ta-in{background:#fff;color:#222;border-color:#c9c6d8}
body.light .ta-chip{background:#f3f1fa;color:#222}
body.light .ta-res{background:#f3f1fa;color:#222}
body.light .bd-wrap{border-top-color:#0000002a}
body.light .ta-miss{background:#ffe0d6;color:#222}
'''

JS = r'''
// ---------- ✍️ FREE RECALL: typedAnswer + writing tools + brain dump + Type it ----------
(()=>{
 const LTX=window.__lt||{}; const on=k=>{ try{ return LTX.on?LTX.on(k):false; }catch(_){ return false; } };
 const toast=(h,ms)=>{ try{ return LTX.toast&&LTX.toast(h,ms); }catch(_){} };
 const esc=s=>String(s).replace(/[&<>"]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[m]));
 const plain=h=>{ const d=document.createElement("div"); d.innerHTML=String(h==null?"":h); return (d.textContent||"").replace(/\s+/g," ").trim(); };
 // ----- pure text helpers -----
 const norm=s=>String(s||"").toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g,"").replace(/[^\p{L}\p{N}\s]/gu," ").replace(/\s+/g," ").trim();
 function dl(a,b){ // Damerau–Levenshtein (optimal string alignment)
   const n=a.length,m=b.length; if(!n) return m; if(!m) return n; const d=[]; for(let i=0;i<=n;i++){ d[i]=[i]; } for(let j=0;j<=m;j++) d[0][j]=j;
   for(let i=1;i<=n;i++) for(let j=1;j<=m;j++){ const c=a[i-1]===b[j-1]?0:1; d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+c);
     if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1]) d[i][j]=Math.min(d[i][j],d[i-2][j-2]+1); } return d[n][m]; }
 // tolerance: ≤1 for words up to 6 letters, ≤2 for longer; numbers and 1–3 letter words (mg/mcg, K/Na) must be exact
 const tol=w=>/\d/.test(w)||w.length<=3?0:w.length<=6?1:2;
 const wordOK=(typed,target,fuzzy)=>typed===target||(fuzzy&&dl(typed,target)<=tol(target));
 function spell(typed,target,fuzzy){ const a=norm(typed), b=norm(target); if(!a||!b) return {ok:false,exact:false};
   if(a===b) return {ok:true,exact:true}; if(fuzzy===false) return {ok:false,exact:false};
   const aw=a.split(" "), bw=b.split(" ");
   if(aw.length===bw.length&&bw.every((w,i)=>wordOK(aw[i],w,true))) return {ok:true,exact:false};
   const A=a.replace(/ /g,""), B=b.replace(/ /g,""); if(!/\d/.test(B)&&A!==B&&dl(A,B)<=tol(B)) return {ok:true,exact:false};
   if(A===B) return {ok:true,exact:false}; return {ok:false,exact:false}; }
 const spellok=(typed,target)=>spell(typed,target,true).ok;
 const STOP=new Set("the a an and or of to in on for with without from by at as is are was were be been it its this that these those than then into over under not no can may will should must has have had do does".split(" "));
 const keyWords=t=>[...new Set(norm(t).split(" ").filter(w=>w.length>=4&&!STOP.has(w)||/\d/.test(w)))];
 function grade(typed,target){ const fz=on("spellok"), tw=norm(target).split(" ").filter(Boolean);
   if(tw.length<=4){ const r=spell(typed,target,fz); return {mode:"exact",ok:r.ok,exact:r.exact,near:r.ok&&!r.exact,target}; }
   const have=norm(typed).split(" ").filter(Boolean), K=keyWords(target); const miss=K.filter(k=>!have.some(h=>wordOK(h,k,fz)));
   const hit=K.length-miss.length; return {mode:"keys",ok:K.length?hit/K.length>=0.6:false,hit,total:K.length,missing:miss,target}; }
 // ----- glossary -----
 const TL=()=>{ try{ return Array.isArray(TERMS)?TERMS:[]; }catch(_){ return []; } };
 function suggest(prefix,chapter){ const p=norm(prefix); if(p.length<2) return [];
   const L=TL().filter(t=>t&&t.t&&norm(t.t).startsWith(p)); L.sort((a,b)=>((b.c==chapter)-(a.c==chapter))||a.t.length-b.t.length); return [...new Set(L.map(t=>t.t))].slice(0,5); }
 function distractors(chapter,avoid,n){ const av=new Set(avoid.map(norm)); const pick=L=>[...new Set(L.flatMap(t=>norm(t.t).split(" ")).filter(w=>w.length>=3&&!av.has(w)&&!STOP.has(w)))];
   let W=pick(TL().filter(t=>t.c==chapter)); if(W.length<n) W=W.concat(pick(TL().filter(t=>t.c!=chapter)).filter(w=>!W.includes(w)));
   if(W.length<n) W=W.concat(["pressure","infection","kidney","oxygen","fluid","nerve","blood","heart"].filter(w=>!av.has(w)&&!W.includes(w)));
   return shuffle(W).slice(0,n); }
 // ----- speech recognition -----
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition; let srWarned=false, live=null;
 // The artifact page frame refuses the microphone to the browser's own speech-to-text on every device. The host's dictation works there on some computers.
 const hosted=()=>!!(window.claude&&window.claude.use); let dict=null, dIn=null, dDone=null;
 const KEYB="🎤 This page can't use the microphone here, and it isn't a setting on your device. Tap the box and use the microphone on your keyboard instead.";
 if(hosted()) (async()=>{ try{ dict=await claude.use("dictation"); }catch(_){} if(!dict||!dict.onFinal){ dict=null; return; } dict.onFinal(({text})=>{ if(dIn&&text) put(dIn,text); }); dict.onState(({state})=>{ if(state==="idle"&&dDone) dDone(); }); })();
 const put=(input,t)=>{ input.value=(input.value?input.value.replace(/\s*$/," "):"")+t.trim(); input.dispatchEvent(new Event("input")); };
 function listenHosted(btn,input){ if(!dict){ toast(KEYB,7000); input.focus(); return; } let p; try{ p=dict.start(); }catch(e){ p=Promise.reject(e); }
   dIn=input; live={stop:()=>dict.stop()}; btn.classList.add("on"); btn.setAttribute("aria-pressed","true");
   dDone=()=>{ live=null; dIn=dDone=null; btn.classList.remove("on"); btn.setAttribute("aria-pressed","false"); };
   Promise.resolve(p).catch(()=>{ if(dDone) dDone(); toast(KEYB,7000); }); }
 function listen(btn,input){ if(live){ try{ live.stop(); }catch(_){} return; }
   if(hosted()) return listenHosted(btn,input);
   let r; try{ r=new SR(); }catch(_){ toast("🎤 Speech-to-text isn't available right now.",3000); return; }
   r.lang=document.documentElement.lang||"en-US"; r.interimResults=false; r.maxAlternatives=1; live=r; btn.classList.add("on"); btn.setAttribute("aria-pressed","true");
   r.onresult=e=>{ const t=[...e.results].map(x=>x[0].transcript).join(" ").trim(); if(t) put(input,t); };
   const done=()=>{ live=null; btn.classList.remove("on"); btn.setAttribute("aria-pressed","false"); };
   r.onend=done; r.onerror=e=>{ done(); const x=e&&e.error; if(x==="audio-capture") toast("🎤 No microphone was found.",4000); if(x!=="not-allowed"&&x!=="service-not-allowed") return; let f=true; try{ f=self!==top; }catch(_){}
     toast(f?KEYB:"🎤 The browser said no to the microphone. Allow it for this page, or tap the box and use the microphone on your keyboard.",7000); };
   try{ r.start(); }catch(_){ done(); } }
 // ----- the component -----
 function typedAnswer(target,opts){ opts=opts||{}; const box=document.createElement("div"); box.className="ta-box";
   const inp=document.createElement(opts.multi?"textarea":"input"); inp.className="ta-in"; if(!opts.multi){ inp.type="text"; inp.autocomplete="off"; inp.spellcheck=false; }
   inp.placeholder=opts.placeholder||"Type your answer"; inp.setAttribute("aria-label",opts.label||inp.placeholder);
   const row=document.createElement("div"); row.className="ta-row"; const chk=document.createElement("button"); chk.className="btn primary ta-check"; chk.type="button"; chk.textContent=opts.checkLabel||"Check";
   row.append(inp,chk); const chips=document.createElement("div"); chips.className="ta-chips"; const bank=document.createElement("div"); bank.className="ta-bank";
   const res=document.createElement("div"); res.className="ta-res"; res.setAttribute("aria-live","polite"); box.append(row,chips,bank,res);
   const api={target,opts,input:inp,box};
   ["keydown","keyup","keypress"].forEach(t=>inp.addEventListener(t,e=>{ e.stopPropagation(); if(t==="keydown"&&e.key==="Enter"&&!opts.multi){ e.preventDefault(); api.check(); } }));
   inp.addEventListener("input",()=>api.predict());
   api.predict=()=>{ chips.innerHTML=""; if(!on("predict")) return; const m=inp.value.match(/(\S+)$/); if(!m) return; const tail=opts.multi?m[1]:inp.value;
     suggest(tail,opts.chapter).forEach(s=>{ const b=document.createElement("button"); b.type="button"; b.className="ta-chip"; b.textContent=s;
       b.onclick=()=>{ inp.value=opts.multi?inp.value.replace(/(\S+)$/,s+" "):s; chips.innerHTML=""; inp.focus(); }; chips.appendChild(b); }); };
   api.decorate=()=>{ box.querySelectorAll(".ta-deco").forEach(x=>x.remove()); bank.innerHTML=""; api.predict();
     if(on("voice")&&SR){ const mic=document.createElement("button"); mic.type="button"; mic.className="btn ta-mic ta-deco"; mic.textContent="🎤"; mic.title="Speak your answer"; mic.setAttribute("aria-label","Speak your answer"); mic.setAttribute("aria-pressed","false");
       mic.onclick=()=>listen(mic,inp); row.insertBefore(mic,chk); }
     if(on("wordbank")){ const own=opts.bank||norm(target).split(" ").filter(Boolean); const extra=distractors(opts.chapter,own,4+Math.floor(Math.random()*3));
       shuffle([...new Set(own)].concat(extra)).forEach(w=>{ const b=document.createElement("button"); b.type="button"; b.className="ta-chip"; b.textContent=w; b.dataset.w=w;
         b.onclick=()=>{ inp.value=(inp.value.trim()?inp.value.trim()+(opts.multi?", ":" "):"")+w; inp.dispatchEvent(new Event("input")); }; bank.appendChild(b); });
       const bk=document.createElement("button"); bk.type="button"; bk.className="ta-chip"; bk.textContent="⌫"; bk.title="Remove last word"; bk.setAttribute("aria-label","Remove last word");
       bk.onclick=()=>{ inp.value=inp.value.replace(/[,\s]*[^,\s]+[,\s]*$/,""); }; bank.appendChild(bk); } };
   api.check=()=>{ const v=inp.value; const r=opts.grade?opts.grade(v):grade(v,target); api.last=r;
     if(r.html!=null){ res.innerHTML=r.html; }
     else if(r.mode==="exact"){ res.innerHTML=r.ok?(r.exact?"✅ Right!":"✅ Right! Spelled: <b>"+esc(plain(target))+"</b>"):(v.trim()?"Not quite. Answer: <b>"+esc(plain(target))+"</b>":"Type something first, or flip to see the answer."); }
     else res.innerHTML=(r.ok?"✅ ":"")+`You got <b>${r.hit} of ${r.total}</b> key words.`+(r.missing.length?" Missed: "+r.missing.map(w=>`<span class="ta-miss">${esc(w)}</span>`).join(""):"");
     res.className="ta-res "+(r.ok?"ok":"no"); if(opts.onCheck) try{ opts.onCheck(r,v); }catch(e){ console.error(e); } return r; };
   chk.onclick=()=>api.check(); box.__ta=api; api.decorate(); return box; }
 window.__typed=typedAnswer; window.__spellok=spellok; window.__grade=grade; window.__dl=dl;
 // ----- 🧠 brain dump -----
 function keyTerms(d){ const txt=" "+norm(d.textContent)+" "; const out=new Map();
   d.querySelectorAll("b,strong").forEach(b=>{ if(b.closest("summary,.bd-wrap,.rdb,button")||b.classList.contains("wb")) return; const raw=b.textContent.trim(); if(!raw||/:\s*$/.test(raw)||raw.length>60) return; const k=norm(raw); if(k&&!out.has(k)) out.set(k,raw); });
   TL().forEach(t=>{ const k=norm(t&&t.t); if(k&&k.length>=3&&txt.includes(" "+k+" ")&&!out.has(k)) out.set(k,t.t); });
   return [...out.entries()]; }
 function bdBox(d){ const w=document.createElement("div"); w.className="bd-wrap"; const b=document.createElement("button"); b.type="button"; b.className="btn"; b.textContent="🧠 Brain dump"; w.appendChild(b);
   b.onclick=()=>{ if(w.querySelector(".ta-box")) { w.querySelector(".ta-box").remove(); return; } const title=(d.querySelector("summary")||{}).textContent||"this section"; const K=keyTerms(d); const ch=(d.dataset.nx||"").split(":")[0];
     const ta=typedAnswer("",{multi:true,chapter:ch,bank:K.map(x=>x[1]),placeholder:`Type${on("voice")&&SR?" or say":""} everything you remember about ${title.replace(/^\d+\.\s*/,"").trim()}…`,checkLabel:"Check",
       grade:v=>{ const have=norm(v).split(" ").filter(Boolean), fz=on("spellok"); const miss=K.filter(([k])=>!k.split(" ").filter(x=>x.length>2||k.indexOf(" ")<0).every(p=>have.some(h=>wordOK(h,p,fz))));
         if(!K.length) return {ok:true,html:"✍️ Nice. This section has no bold or glossary terms to check against, so compare with the notes above."};
         if(!v.trim()) return {ok:false,html:"Type what you remember first, then Check."};
         return {ok:!miss.length,missing:miss.map(x=>x[1]),html:miss.length?`You covered <b>${K.length-miss.length} of ${K.length}</b> key terms. Not mentioned yet: `+miss.map(x=>`<span class="ta-miss">${esc(x[1])}</span>`).join(""):`✅ You mentioned all ${K.length} key terms!`}; }});
     w.appendChild(ta); ta.querySelector(".ta-in").focus(); };
   return w; }
 function braindump(){ const want=on("braindump");
   document.querySelectorAll("#notes details.note[data-nx]").forEach(d=>{ const have=d.querySelector(":scope > .bd-wrap"); if(want&&!have) d.appendChild(bdBox(d)); if(!want&&have) have.remove(); }); }
 // ----- ✍️ Type it on Flashcards -----
 let typeMode=false; const card=$("flashCard");
 if(card&&typeof drawCard==="function"){
   const tb=document.createElement("div"); tb.id="fTypeBox"; const btn=document.createElement("button"); btn.className="btn"; btn.id="fTypeIt"; btn.type="button"; btn.textContent="✍️ Type it"; btn.setAttribute("aria-pressed","false");
   const host=$("srsRow"); if(host) host.insertBefore(btn,host.firstChild); else { const r=document.createElement("div"); r.className="row"; r.style.justifyContent="center"; r.appendChild(btn); $("flashGot").parentElement.after(r); }
   ($("srsBar")||$("flashGot").parentElement).after(tb);
   const render=()=>{ tb.innerHTML=""; if(!typeMode||!fcur) return; const back=plain(fcur[2]);
     tb.appendChild(typedAnswer(back,{chapter:fcur[0],placeholder:"Type the back of the card, then Check",checkLabel:"Check & flip",onCheck:()=>{ if(!fflip) flip(); }})); };
   const _dc=drawCard; drawCard=function(){ const r=_dc.apply(this,arguments); render(); return r; };
   btn.onclick=()=>{ typeMode=!typeMode; btn.classList.toggle("sel",typeMode); btn.setAttribute("aria-pressed",String(typeMode)); render(); const i=tb.querySelector(".ta-in"); if(i) i.focus(); };
   card.onclick=()=>flip(); $("flashFlip").onclick=()=>flip(); $("flashGot").onclick=()=>got(); $("flashAgain").onclick=()=>again(); }
 // ----- tool hook -----
 function hook(){ document.querySelectorAll(".ta-box").forEach(b=>b.__ta&&b.__ta.decorate()); braindump();
   if(on("voice")&&!SR&&!srWarned){ srWarned=true; toast("🎤 Speech-to-text isn't supported in this browser, so the microphone button is hidden. Typing and word-bank still work.",5000); }
   if(!on("voice")&&live){ try{ live.stop(); }catch(_){} } }
 (LTX.hooks=LTX.hooks||[]).push(hook); hook();
})();
'''
