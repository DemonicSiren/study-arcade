# 🧰 Learning Tools: accessibility & learning-style tools, grouped by category, each switchable.
import json
CATS = [
 ("visual", "👁️ Reading & visual", "Dyslexia, low vision, visual stress, losing your place while reading", [
   ("easyfont", "Easy-read font", "Rounder, heavier letters that are easier to tell apart", None),
   ("spacing", "Extra spacing", "More space between letters, words and lines", None),
   ("narrow", "Shorter lines", "Narrower text so your eyes don't lose the line", None),
   ("tint", "Reading tint", "A soft colored overlay that can cut glare and visual stress", [("", "Off"), ("cream", "Cream"), ("blue", "Blue"), ("green", "Green"), ("rose", "Rose")]),
   ("ruler", "Reading ruler", "A highlight band that follows your finger or mouse", None),
   ("wordbold", "Bold word starts", "Bolds the first part of each word in notes to guide your eyes", None),
 ]),
 ("audio", "👂 Listening", "You learn best by hearing it, or reading is tiring", [
   ("readbtn", "🔊 Read-aloud buttons", "A speaker button on every note section and question", None),
   ("autoread", "Auto-read questions", "Each new quiz question and its options are read out loud", None),
   ("rate", "Speaking speed", "How fast the read-aloud voice talks", [("0.8", "Slow"), ("1", "Normal"), ("1.2", "Faster"), ("1.5", "Fast")]),
   ("visalert", "Visual alerts", "Flash the screen when a timer ends (on top of, or instead of, sound)", None),
 ]),
 ("focus", "🎯 Focus & attention", "ADHD, getting distracted, too much on the screen", [
   ("focusmode", "Quiz focus mode", "Hides the header, tabs and toolbars while you answer questions", None),
   ("onenote", "One section at a time", "Opening a note section closes the others", None),
   ("spot", "Spotlight", "Dims everything except the note section you have open", None),
   ("breaks", "Break reminders", "A friendly nudge to stand up and stretch", [("", "Off"), ("20", "Every 20 min"), ("30", "Every 30 min"), ("45", "Every 45 min")]),
 ]),
 ("time", "⏱️ Time & test anxiety", "Processing speed, extended-time accommodations, test anxiety", [
   ("xtime", "Extra time", "Stretches sprint, quiz and mock exam timers", [("", "Standard"), ("1.5", "1.5× time"), ("2", "2× time"), ("off", "Untimed")]),
   ("hideclock", "Hide the clock", "Keeps timing in the background without a countdown in your face", None),
   ("gentle", "Gentle feedback", "Wrong answers get a calm color instead of red", None),
   ("breathe", "🫁 Breathe button", "A floating button for a 1-minute box-breathing break any time", None),
 ]),
 ("sensory", "🌿 Sensory & calm", "Autism, sensory sensitivity, migraines, overwhelm", [
   ("calm", "Reduce motion", "Turns off animations and moving effects", None),
   ("mute", "Mute sounds", "No beeps or sound effects", None),
   ("novib", "No vibration", "Phone won't buzz when timers end", None),
   ("soft", "Softer colors", "Tones down bright, saturated colors", None),
   ("hidexp", "Hide points & streaks", "Removes XP, streak and best-score counters", None),
 ]),
 ("memory", "🧠 Memory & organization", "Executive function, forgetting where you were, getting started", [
   ("resume", "Pick up where I left off", "Remembers your last tab and spot and offers to take you back", None),
   ("daily", "Today's review", "A button on Game Plan that mixes your weak spots with fresh questions", None),
 ]),
 ("math", "🔢 Math & numbers", "Dyscalculia, dosage or lab-value math", [
   ("calc", "🧮 Calculator", "A floating calculator you can open on any tab", None),
 ]),
 ("motor", "✋ Motor & touch", "Fine-motor difficulty, tremor, small screens", [
   ("bigtap", "Bigger buttons", "Larger buttons and answer choices that are easier to tap", None),
   ("keys", "Keyboard shortcut hints", "Shows the keys you can use instead of tapping", None),
 ]),
 ("writing", "✍️ Writing & typing", "Spelling is hard, typing or handwriting is slow", []),
 ("language", "🗣️ Language & vocabulary", "New vocabulary, long or tricky question wording", []),
 ("structure", "🧩 Big picture & structure", "Losing the main idea, diagrams are hard to follow", []),
]

def _card():
    h = ['  <div class="card" id="ltCard"><div class="big">🧰 Learning Tools</div>',
         '    <p class="muted">Turn on whatever helps you learn. Tools are grouped by need; mix and match from any group. Your choices save to your account with your other settings.</p>',
         '    <div class="row"><button class="btn" id="ltOpenAll">Open all</button><button class="btn" id="ltCloseAll">Close all</button><button class="btn" id="ltReset">↺ Turn all tools off</button></div>',
         '    <div id="ltOn" class="muted" style="margin:8px 0"></div>']
    for cid, name, who, tools in CATS:
        if not tools: continue
        h.append(f'    <details class="tcat" data-cat="{cid}"><summary><b>{name}</b> <span class="tcnt" data-cnt="{cid}"></span><div class="muted" style="font-size:.82rem;font-weight:400">{who}</div></summary><div class="tlist">')
        for tid, lab, desc, choices in tools:
            if choices:
                btns = ''.join(f'<button class="btn" data-tool="{tid}" data-v="{v}">{n}</button>' for v, n in choices)
                h.append(f'      <div class="titem"><b>{lab}</b><div class="muted">{desc}</div><div class="row tch">{btns}</div></div>')
            else:
                h.append(f'      <label class="sw titem"><input type="checkbox" data-tool="{tid}"><span></span><div><b>{lab}</b><div class="muted">{desc}</div></div></label>')
        h.append('    </div></details>')
    h.append('  </div>')
    return '\n'.join(h) + '\n'

CARD = _card()
TOOLMAP = {cid: [t[0] for t in tools] for cid, _, _, tools in CATS}
DATA = 'const LT_CATS=' + json.dumps(TOOLMAP) + ';\n'

CSS = r'''
.tcat{background:var(--panel2);border:1px solid #3a3e78;border-radius:12px;padding:10px 12px;margin:8px 0}
.tcat summary{cursor:pointer;list-style:none}.tcat summary::-webkit-details-marker{display:none}
.tcat summary::before{content:"▸ ";color:var(--accent)}.tcat[open] summary::before{content:"▾ "}
.tcnt{font-size:.75rem;background:var(--accent);color:#1a1300;border-radius:999px;padding:1px 8px;margin-left:6px}.tcnt:empty{display:none}
.tlist{margin-top:8px}.titem{display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-top:1px solid #ffffff14;flex-wrap:wrap}
div.titem{flex-direction:column;gap:4px}label.titem{flex-wrap:nowrap}label.titem>div{flex:1;min-width:0}.titem .muted{font-size:.85rem}.tch .btn{padding:6px 11px;font-size:.85rem}
body.light .tcat{border-color:#d6d4e2}body.light .titem{border-color:#0000000f}
/* visual */
body.t-easyfont,body.t-easyfont button,body.t-easyfont input{font-family:"Atkinson Hyperlegible","Lexend","Verdana","Tahoma",sans-serif!important}
body.t-spacing .wrap p,body.t-spacing .wrap li,body.t-spacing .wrap td,body.t-spacing .q,body.t-spacing .opt,body.t-spacing .mopt,body.t-spacing summary,body.t-spacing .term,body.t-spacing .hack{letter-spacing:.035em;word-spacing:.14em;line-height:1.85!important}
body.t-narrow details.note>*:not(summary),body.t-narrow .q,body.t-narrow .gbody,body.t-narrow .hack,body.t-narrow .term .tdef{max-width:62ch}
#ltTint{position:fixed;inset:0;pointer-events:none;z-index:80;display:none;mix-blend-mode:multiply}
body.t-tint-cream #ltTint{display:block;background:#fff3c470}body.t-tint-blue #ltTint{display:block;background:#bfe3ff60}
body.t-tint-green #ltTint{display:block;background:#cdf5c960}body.t-tint-rose #ltTint{display:block;background:#ffd1dc60}
body:not(.light).t-tint-cream #ltTint,body:not(.light).t-tint-blue #ltTint,body:not(.light).t-tint-green #ltTint,body:not(.light).t-tint-rose #ltTint{mix-blend-mode:soft-light;opacity:.9}
#ltRuler{position:fixed;left:0;right:0;height:2.4em;pointer-events:none;z-index:79;display:none;background:color-mix(in srgb,var(--accent) 16%,transparent);border-top:2px solid color-mix(in srgb,var(--accent) 60%,transparent);border-bottom:2px solid color-mix(in srgb,var(--accent) 60%,transparent)}
body.t-ruler #ltRuler{display:block}
b.wb{font-weight:800}
/* listening */
.rdb{background:none;border:1px solid var(--accent);color:var(--ink);border-radius:999px;padding:3px 10px;margin:4px 0 6px;font-size:.85rem}
.rdb.on{background:var(--accent);color:#1a1300}
#ltFlash{position:fixed;inset:0;z-index:95;pointer-events:none;background:var(--accent);opacity:0;transition:opacity .25s}
#ltFlash.go{opacity:.55}
/* focus */
body.t-focusmode.quizzing:not(.focusPaused) header,body.t-focusmode.quizzing:not(.focusPaused) nav,body.t-focusmode.quizzing:not(.focusPaused) .tbar,body.t-focusmode.quizzing:not(.focusPaused) #lkBtn{display:none!important}
body.t-spot #notes:has(details.note[open]) details.note:not([open]),body.t-spot #guides:has(details.gsec[open]) details.gsec:not([open]){opacity:.35}
body.t-spot #notes:has(details.note[open]) .chh,body.t-spot #notes:has(details.note[open]) .dis{opacity:.45}
.lttoast{position:fixed;left:50%;top:14px;transform:translateX(-50%);z-index:96;background:var(--panel);border:2px solid var(--accent);border-radius:14px;padding:10px 14px;box-shadow:0 8px 30px #000a;max-width:92vw}
/* time & anxiety */
body.t-hideclock #tmr,body.t-hideclock .timer,body.t-hideclock #mTmr,body.t-hideclock #mTmr+*{visibility:hidden}
body.t-gentle .opt.wrong,body.t-gentle .mopt.wrong{background:var(--panel2)!important;border-color:var(--muted)!important}
body.t-gentle .fb.bad{background:var(--panel2)!important;border-color:var(--muted)!important}
body.t-gentle .fb.bad::before{content:"Not yet, and that's okay. ";font-weight:700}
.ltfab{position:fixed;right:12px;z-index:60;border-radius:999px;border:0;padding:11px 14px;font-size:1.05rem;box-shadow:0 4px 14px #0008;background:var(--panel2);color:var(--ink);cursor:pointer}
#ltBreathe{bottom:74px}#ltCalcBtn{bottom:130px}
#ltExitFocus{position:fixed;left:12px;top:10px;z-index:62;display:none;border-radius:999px;padding:6px 12px;border:1px solid var(--muted);background:var(--panel);color:var(--ink);font-size:.85rem}
body.t-focusmode.quizzing #ltExitFocus{display:block}
body.focusPaused.t-focusmode.quizzing header,body.focusPaused.t-focusmode.quizzing nav,body.focusPaused.t-focusmode.quizzing .tbar{display:revert!important}
/* sensory */
body.t-calm *,body.t-calm *::before,body.t-calm *::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
body.t-soft .chip,body.t-soft .btn.primary,body.t-soft nav button.on,body.t-soft .pill,body.t-soft mark,body.t-soft .gl{filter:saturate(.55)}
body.t-hidexp header .stats,body.t-hidexp #myProg .pgrid div:nth-child(-n+2){display:none!important}
/* memory */
#ltResume{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:61;border-radius:999px;padding:10px 16px;background:var(--accent);color:#1a1300;border:0;font-weight:700;box-shadow:0 4px 14px #0008;max-width:90vw}
/* math */
#ltCalc{position:fixed;right:10px;bottom:186px;z-index:70;background:var(--panel);border:2px solid var(--accent);border-radius:14px;padding:10px;width:232px;box-shadow:0 8px 30px #000a}
#ltCalc input{width:100%;font-size:1.2rem;padding:8px;border-radius:8px;border:1px solid #555;background:var(--bg);color:var(--ink);text-align:right}
#ltCalc .kp{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:6px}#ltCalc .kp button{padding:10px 0;border-radius:8px;border:1px solid #444;background:var(--panel2);color:var(--ink);font-size:1rem}
/* motor */
body.t-bigtap .btn,body.t-bigtap nav button{min-height:48px;padding:12px 18px;font-size:1.02rem}
body.t-bigtap .opt,body.t-bigtap .mopt{min-height:58px;padding:14px 16px;font-size:1.05rem}
body.t-bigtap .sw span{transform:scale(1.15)}
body.t-keys #opts::before,body.t-keys #mOpts::before{content:"⌨️ Keys: 1–4 to answer · Enter = next";display:block;font-size:.8rem;color:var(--muted);margin:4px 0}
@media (max-width:520px){.ltfab{padding:9px 11px;font-size:.95rem}#ltBreathe{bottom:66px}#ltCalcBtn{bottom:116px}}
/* phones: the floating button stack sits in a right-hand gutter, so answer options never run under it */
@media (max-width:520px){body:is(.t-breathe,.t-calc,.t-formulas,.t-just5) :is(#opts .opt,#mOpts .mopt){margin-right:58px;width:calc(100% - 58px)}}
'''

JS = r'''
// ---------- 🧰 LEARNING TOOLS ----------
(()=>{
 const LTX=window.__lt=window.__lt||{hooks:[]}; const H=window.__hl; if(!H) return; const ST=H.ST; if(!ST.tools||typeof ST.tools!=="object") ST.tools={};
 const T=()=>(H.ST.tools&&typeof H.ST.tools==="object")?H.ST.tools:(H.ST.tools={}), on=k=>!!T()[k];
 const add=(id,tag,html)=>{ let e=document.getElementById(id); if(!e){ e=document.createElement(tag); e.id=id; if(html) e.innerHTML=html; document.body.appendChild(e);} return e; };
 add("ltTint","div"); const ruler=add("ltRuler","div"); add("ltFlash","div");
 // ----- speech -----
 const SS=window.speechSynthesis; let speaking=null;
 const clean=t=>t.replace(/\s+/g," ").replace(/[⭐🍎🖼️⚠️📌🔊]/gu,"").trim();
 function say(text,btn){ if(!SS) { toast("🔇 Read-aloud isn't supported in this browser."); return; } SS.cancel(); document.querySelectorAll(".rdb.on").forEach(b=>b.classList.remove("on"));
   if(speaking===btn&&btn){ speaking=null; return; } const u=new SpeechSynthesisUtterance(clean(text)); u.rate=+(T().rate||1); speaking=btn||null;
   if(btn){ btn.classList.add("on"); u.onend=()=>{ btn.classList.remove("on"); speaking=null; }; } SS.speak(u); }
 const qText=root=>{ const q=root.querySelector(".q"); if(!q) return ""; const os=[...root.querySelectorAll("#opts .opt, #mOpts .mopt")].map((b,i)=>"Option "+(i+1)+". "+b.textContent.replace(/^\s*\d\s*/,"")); return q.textContent+". "+os.join(". "); };
 function decorate(root){ if(!on("readbtn")) return;
   root.querySelectorAll("details.note[open], details.gsec[open], details.dsec[open]").forEach(d=>{ if(d.querySelector(":scope > .rdb")) return; const b=document.createElement("button"); b.className="rdb"; b.textContent="🔊 Read this";
     b.onclick=e=>{ e.preventDefault(); const c=d.cloneNode(true); c.querySelectorAll("summary,.rdb,button,.bd-wrap").forEach(x=>x.remove()); say(d.querySelector("summary").textContent+". "+c.textContent,b); }; d.querySelector("summary").after(b); });
   root.querySelectorAll(".q").forEach(q=>{ if(q.nextElementSibling&&q.nextElementSibling.classList.contains("rdb")) return; const b=document.createElement("button"); b.className="rdb"; b.textContent="🔊 Read question";
     b.onclick=()=>say(qText(q.parentElement),b); q.after(b); }); }
 // ----- word-start bolding (notes) -----
 function boldify(root){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p||p.closest("summary,button,.wb,script,style,.chip,.rdb")) return 2; return /[A-Za-z]{4,}/.test(n.nodeValue)?1:2; }});
   const L=[]; while(w.nextNode()) L.push(w.currentNode);
   L.forEach(n=>{ const f=document.createDocumentFragment(); n.nodeValue.split(/(\s+)/).forEach(tok=>{ const m=tok.match(/^([^A-Za-z]*)([A-Za-z]{4,})(.*)$/s);
     if(m){ if(m[1]) f.appendChild(document.createTextNode(m[1])); const k=Math.ceil(m[2].length/2); const b=document.createElement("b"); b.className="wb"; b.textContent=m[2].slice(0,k); f.appendChild(b); f.appendChild(document.createTextNode(m[2].slice(k)+m[3])); }
     else f.appendChild(document.createTextNode(tok)); }); n.parentNode.replaceChild(f,n); }); }
 function unbold(){ document.querySelectorAll("b.wb").forEach(b=>{ const t=document.createTextNode(b.textContent); b.replaceWith(t); t.parentNode&&t.parentNode.normalize(); }); }
 // ----- extra time (wrap startQuiz + mock) -----
 const _sq=startQuiz; startQuiz=function(list,opts){ const o=Object.assign({},opts||{}); const x=T().xtime;
   if(o.seconds&&x){ o.seconds=x==="off"?0:Math.round(o.seconds*(+x)); } return _sq(list,o); };
 const mg=document.getElementById("mockGo"); if(mg) mg.addEventListener("click",()=>{ const x=T().xtime; if(!x) return; const base=mockMin; mockMin=x==="off"?0:Math.round(base*(+x)); setTimeout(()=>{ mockMin=base; },0); },true);
 // ----- sounds / vibration / visual alerts -----
 const _beep=beep; beep=function(){ if(!on("mute")){ try{const a=new (window.AudioContext||window.webkitAudioContext)(); [0,0.35,0.7].forEach(t=>{const o=a.createOscillator(),g=a.createGain();o.frequency.value=880;o.connect(g);g.connect(a.destination);g.gain.setValueAtTime(.2,a.currentTime+t);o.start(a.currentTime+t);o.stop(a.currentTime+t+.2);});}catch(_){} }
   if(!on("novib")){ try{navigator.vibrate&&navigator.vibrate([300,150,300]);}catch(_){} } if(on("visalert")) flash(); };
 function flash(){ const f=$("ltFlash"); let n=0; const iv=setInterval(()=>{ f.classList.toggle("go"); if(++n>=6){ clearInterval(iv); f.classList.remove("go"); } },300); }
 // ----- toast -----
 function toast(html,ms){ const d=document.createElement("div"); d.className="lttoast"; d.innerHTML=html+' <button class="btn" style="padding:4px 10px;margin-left:6px">✕</button>'; d.querySelector("button:last-child").onclick=()=>d.remove(); document.body.appendChild(d); if(ms) setTimeout(()=>d.remove(),ms); return d; }
 // ----- breaks -----
 let lastBreak=Date.now(); setInterval(()=>{ const m=+(T().breaks||0); if(!m) return; if(Date.now()-lastBreak>=m*60000){ lastBreak=Date.now(); if(on("visalert")) flash();
   toast(`🧘 <b>Break time.</b> Stand up, stretch, sip water. ${typeof breathe==="function"?'<button class="btn" id="ltTb" style="padding:4px 10px">🫁 1-min breathe</button>':""}`,60000); const b=$("ltTb"); if(b) b.onclick=()=>{ breathe("🧘 Break time",null); }; } },20000);
 // ----- exit focus -----
 const xf=add("ltExitFocus","button"); xf.textContent="👁️ Show menus"; xf.onclick=()=>{ document.body.classList.toggle("focusPaused"); xf.textContent=document.body.classList.contains("focusPaused")?"🎯 Back to focus":"👁️ Show menus"; };
 // ----- floating buttons -----
 const bb=add("ltBreathe","button"); bb.className="ltfab"; bb.textContent="🫁"; bb.title="1-minute breathing break"; bb.onclick=()=>{ if(typeof breathe==="function") breathe("🫁 One minute. You've got this.",null); };
 const cb=add("ltCalcBtn","button"); cb.className="ltfab"; cb.textContent="🧮"; cb.title="Calculator";
 const calc=add("ltCalc","div",'<div class="row" style="justify-content:space-between;align-items:center"><b>🧮 Calculator</b><button class="btn" id="ltCx" style="padding:3px 9px">✕</button></div><input id="ltCi" inputmode="decimal" placeholder="0"><div class="kp">'+["7","8","9","÷","4","5","6","×","1","2","3","−","0",".","(",")","C","⌫","=","+"].map(k=>`<button data-k="${k}">${k}</button>`).join("")+'</div><div class="muted" style="font-size:.75rem;margin-top:4px">Tip: show every step on paper for dosage math.</div>');
 calc.classList.add("hidden"); cb.onclick=()=>calc.classList.toggle("hidden"); $("ltCx").onclick=()=>calc.classList.add("hidden");
 const ev=s=>{ s=s.replace(/×/g,"*").replace(/÷/g,"/").replace(/−/g,"-"); if(!/^[\d+\-*/().\s]+$/.test(s)) return "?"; try{ const r=Function('"use strict";return ('+s+')')(); return Number.isFinite(r)?String(+r.toFixed(6)):"?"; }catch(_){ return "?"; } };
 calc.querySelector(".kp").onclick=e=>{ const k=e.target.closest("button"); if(!k) return; const i=$("ltCi"), v=k.dataset.k; if(v==="C") i.value=""; else if(v==="⌫") i.value=i.value.slice(0,-1); else if(v==="=") i.value=ev(i.value); else i.value+=v; };
 $("ltCi").addEventListener("keydown",e=>{ e.stopPropagation(); if(e.key==="Enter") e.target.value=ev(e.target.value); });
 // ----- resume -----
 const RK="ppResumeFinal"; let rs={}; try{ rs=JSON.parse(localStorage.getItem(RK)||"{}"); }catch(_){}
 let rT=0; const rSave=()=>{ clearTimeout(rT); rT=setTimeout(()=>{ try{ if(typeof activeTab!=="undefined"&&activeTab!=="settings") localStorage.setItem(RK,JSON.stringify({t:activeTab,y:Math.round(scrollY),d:Date.now()})); }catch(_){} },800); };
 addEventListener("scroll",rSave,{passive:true}); document.getElementById("nav").addEventListener("click",rSave);
 // ----- daily review -----
 function dailyCard(){ let c=$("ltDaily"); if(!on("daily")){ if(c) c.remove(); return; } if(c) return; c=document.createElement("div"); c.id="ltDaily"; c.className="card";
   c.innerHTML='<div class="big">📅 Today\'s review</div><p class="muted">Your weak spots first, topped up with fresh questions, about 15 in all. Small and doable.</p><button class="btn primary" id="ltDailyGo">▶ Start today\'s review</button><div id="planArea"></div>';
   const mp=$("myProg"); if(mp) mp.after(c); else $("plan").prepend(c);
   $("ltDailyGo").onclick=()=>{ let weak=[]; try{ const keys=new Set(Object.keys(WEAK||{})); weak=ALLQ().filter(q=>keys.has(qkey(q))); }catch(_){}
     const fresh=shuffle(Q.filter(q=>!weak.includes(q))).slice(0,Math.max(5,15-weak.length)); startQuiz(shuffle(weak.slice(0,10)).concat(fresh),{mode:"learn",area:"planArea",title:"📅 Today's review",kind:"daily"}); }; }
 // ----- quiz focus mode detection + auto-read -----
 let lastQ=""; const mo=new MutationObserver(()=>{ const sec=typeof activeTab!=="undefined"?$(activeTab):null; const q=sec?sec.querySelector(".q"):null;
   document.body.classList.toggle("quizzing",!!q);
   if(sec){ decorate(sec); }
   if(q&&on("autoread")&&q.textContent!==lastQ){ lastQ=q.textContent; setTimeout(()=>LTX.say(qText(q.parentElement),null),250); }
   if(!q){ lastQ=""; document.body.classList.remove("focusPaused"); xf.textContent="👁️ Show menus"; } });
 mo.observe(document.querySelector(".wrap")||document.body,{childList:true,subtree:true});
 document.addEventListener("toggle",e=>{ const d=e.target; if(!(d instanceof HTMLDetailsElement)||!d.open) return;
   if(on("onenote")&&(d.matches("#notes details.note")||d.matches("#guides details.gsec"))){ d.closest("section").querySelectorAll("details.note[open],details.gsec[open]").forEach(x=>{ if(x!==d) x.open=false; }); }
   if(on("readbtn")) decorate(d.closest("section")||document);
   if(on("wordbold")&&d.matches("#notes details.note")&&!d.dataset.wb){ d.dataset.wb="1"; boldify(d); } },true);
 // ----- ruler -----
 const mv=y=>{ ruler.style.top=(y-18)+"px"; }; addEventListener("pointermove",e=>{ if(on("ruler")) mv(e.clientY); },{passive:true}); addEventListener("touchmove",e=>{ if(on("ruler")&&e.touches[0]) mv(e.touches[0].clientY); },{passive:true});
 ruler.style.top="40vh";
 // ----- apply -----
 function apply(){ const b=document.body; b.className=b.className.split(" ").filter(x=>!/^t-/.test(x)).join(" ");
   Object.entries(T()).forEach(([k,v])=>{ if(v===true) b.classList.add("t-"+k); else if(typeof v==="string"&&v) b.classList.add("t-"+k+"-"+v); });
   bb.style.display=on("breathe")?"":"none"; cb.style.display=on("calc")?"":"none"; if(!on("calc")) calc.classList.add("hidden");
   if(!on("readbtn")) document.querySelectorAll(".rdb").forEach(x=>x.remove()); else document.querySelectorAll("section").forEach(decorate);
   if(!on("wordbold")){ unbold(); document.querySelectorAll("details.note[data-wb]").forEach(d=>delete d.dataset.wb); } else document.querySelectorAll("#notes details.note[open]").forEach(d=>{ if(!d.dataset.wb){ d.dataset.wb="1"; boldify(d); } });
   if(!on("autoread")&&!on("readbtn")&&SS) SS.cancel();
   dailyCard(); syncUI(); LTX.hooks.forEach(f=>{ try{ f(); }catch(e){ console.error(e); } }); }
 function syncUI(){ document.querySelectorAll('#ltCard input[data-tool]').forEach(i=>i.checked=on(i.dataset.tool));
   document.querySelectorAll('#ltCard button[data-tool]').forEach(x=>x.classList.toggle("sel",(T()[x.dataset.tool]||"")===x.dataset.v));
   let total=0; Object.entries(LT_CATS).forEach(([c,ids])=>{ const n=ids.filter(k=>{ const v=T()[k]; return v===true||(typeof v==="string"&&v); }).length; total+=n; const e=document.querySelector(`[data-cnt="${c}"]`); if(e) e.textContent=n?n+" on":""; });
   const o=$("ltOn"); if(o) o.textContent=total?`✅ ${total} tool${total>1?"s":""} on`:"No tools on yet. Open a group below."; }
 const card=$("ltCard");
 if(card){ card.addEventListener("change",e=>{ const i=e.target.closest("input[data-tool]"); if(!i) return; if(i.checked) T()[i.dataset.tool]=true; else delete T()[i.dataset.tool]; H.save(); apply(); });
   card.addEventListener("click",e=>{ const x=e.target.closest("button[data-tool]"); if(!x) return; if(x.dataset.v) T()[x.dataset.tool]=x.dataset.v; else delete T()[x.dataset.tool]; H.save(); apply(); });
   $("ltOpenAll").onclick=()=>card.querySelectorAll("details.tcat").forEach(d=>d.open=true); $("ltCloseAll").onclick=()=>card.querySelectorAll("details.tcat").forEach(d=>d.open=false);
   $("ltReset").onclick=()=>{ Object.keys(T()).forEach(k=>delete T()[k]); H.save(); apply(); }; }
 window.__ltApply=apply; apply();
 // resume prompt
 setTimeout(()=>{ if(!on("resume")||!rs.t||rs.t==="plan"||Date.now()-(rs.d||0)>14*864e5) return; const nb=document.querySelector(`#nav button[data-t="${rs.t}"]`); if(!nb) return;
   const r=add("ltResume","button"); r.textContent=`↩ Pick up where you left off: ${nb.textContent.trim()}`; r.onclick=()=>{ nb.click(); setTimeout(()=>scrollTo(0,rs.y||0),80); r.remove(); }; setTimeout(()=>r&&r.remove(),20000); },600);
 Object.assign(LTX,{say,toast,on,T,decorate,flash,qText,apply,clean,add});
})();
'''
