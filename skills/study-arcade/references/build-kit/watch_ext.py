# ⌚ Watch mode add-on (v1.3.0): a tiny-screen study mode for Apple Watch (and any screen under ~260 px).
# One thing on screen at a time, giant tap targets, rounds of 10:
#   🃏 Cards (flip, ✓ got it / ↻ again), ⚡ Quiz (4 big answer buttons, instant feedback),
#   🎰 Fill-in (memory-hack blanks from the Games data, if present).
# Opens by itself on a watch-sized screen, from the #watch link, or from the Game Plan card.
# Reuses Q / F / SLOTS / CH / CHN / S / save / hud / shuffle / wRecord; never edits the engine.

# watchOS shrinks web pages to a 320 px layout unless this tag is present; with it, the page gets the
# watch's real width (about 162 to 205 CSS px) and Watch mode can turn itself on.
HEAD = '<meta name="disabled-adaptations" content="watch">\n'

PLAN_CARD = '''  <div class="card" id="wmCard"><div class="big">⌚ Study on your watch</div>
    <p style="margin:6px 0">Quick 10-question rounds sized for an Apple Watch: flashcards, quiz and fill-in-the-blank. Your XP and Weak Spots count here too.</p>
    <div class="row"><button class="btn primary" id="wmOpen">⌚ Open Watch mode</button>
      <label class="sw"><input type="checkbox" id="wmAuto" checked><span></span> Open by itself on tiny screens</label></div>
    <details class="wmHow"><summary>How to get it on my Apple Watch</summary>
      <ol>
        <li>On your iPhone, copy your arcade's link and add <b>#watch</b> to the end.</li>
        <li>Text it to yourself in <b>Messages</b> (or email it to yourself).</li>
        <li>On the watch, open that message and tap the link. Watch mode starts on its own.</li>
        <li>Scroll with the Digital Crown. Tap <b>✕</b> to leave Watch mode.</li>
      </ol>
      <p class="muted" style="margin:4px 0">The watch opens links in a small built-in browser. The arcade link must be shared publicly, because the watch can't sign in to Claude. Progress saved on the watch stays on the watch unless that browser can reach your account.</p>
    </details>
  </div>
'''

CSS = r'''
#wm{position:fixed;inset:0;z-index:300;background:var(--bg);color:var(--ink);overflow-y:auto;-webkit-overflow-scrolling:touch;
  padding:max(6px,env(safe-area-inset-top)) max(6px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));
  font-size:15px;line-height:1.3;display:none}
body.wmOn #wm{display:block}
body.wmOn{overflow:hidden}
body.wmOn>*:not(#wm):not(#a11yLive):not(#ltTint){visibility:hidden}
#wm *{box-sizing:border-box}
#wm .wtop{display:flex;align-items:center;gap:4px;margin-bottom:6px}
#wm .wtop .wx{flex:none;width:44px;height:44px;border-radius:50%;border:0;background:var(--panel2);color:var(--ink);font-size:1.1rem;font-weight:800}
#wm .wtop .wu{flex:1;min-width:0;min-height:44px;border-radius:22px;border:1px solid var(--accent);background:var(--panel);color:var(--ink);font-size:.8rem;font-weight:700;padding:0 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#wm .wxp{flex:none;font-size:.75rem;font-weight:800;color:var(--accent);min-width:34px;text-align:right}
#wm .wbig{display:block;width:100%;min-height:52px;margin:6px 0;border-radius:16px;border:2px solid transparent;background:var(--panel2);color:var(--ink);font-size:1rem;font-weight:800;text-align:left;padding:8px 12px}
#wm .wbig.wp{background:var(--accent);color:#1a1300}
#wm .wbig small{display:block;font-size:.72rem;font-weight:600;opacity:.8}
#wm .wcount{font-size:.72rem;color:var(--muted);text-align:center;margin:2px 0 4px;font-weight:700}
#wm .wbar{height:5px;border-radius:3px;background:var(--panel2);overflow:hidden;margin-bottom:6px}#wm .wbar>i{display:block;height:100%;background:var(--accent)}
#wm .wcard{min-height:120px;display:flex;flex-direction:column;justify-content:center;text-align:center;background:var(--panel);border:2px dashed var(--muted);border-radius:18px;padding:10px 8px;font-weight:700;font-size:1rem;cursor:pointer;user-select:none;overflow-wrap:anywhere}
#wm .wcard.back{border-style:solid;border-color:var(--accent);font-weight:550;font-size:.92rem;text-align:left}
#wm .wcard .wh{font-size:.68rem;color:var(--muted);margin-top:8px;font-weight:600;text-align:center}
#wm .wrow{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:6px}
#wm .wrow button{min-height:52px;border-radius:16px;border:0;font-size:1rem;font-weight:800;color:#111}
#wm .wgot{background:var(--good)}#wm .wagain{background:var(--panel2);color:var(--ink)!important;border:2px solid var(--muted)!important}
#wm .wq{font-weight:700;font-size:.95rem;margin:2px 2px 6px;overflow-wrap:anywhere}
#wm .wo{display:flex;gap:8px;align-items:flex-start;width:100%;min-height:48px;margin:5px 0;padding:8px 10px;border-radius:14px;border:2px solid var(--panel2);background:var(--panel);color:var(--ink);font-size:.85rem;font-weight:600;text-align:left;overflow-wrap:anywhere}
#wm .wo b{flex:none;width:20px;height:20px;border-radius:6px;background:var(--panel2);font-size:.75rem;line-height:20px;text-align:center}
#wm .wo.ok{border-color:var(--good);background:color-mix(in srgb,var(--good) 22%,var(--panel))}
#wm .wo.no{border-color:var(--bad);background:color-mix(in srgb,var(--bad) 20%,var(--panel))}
#wm .wo.ok::after{content:"✓";margin-left:auto;font-weight:900}#wm .wo.no::after{content:"✗";margin-left:auto;font-weight:900}
#wm .wo:disabled{opacity:1}
#wm .wfb{margin:6px 0;padding:8px 10px;border-radius:12px;background:var(--panel2);font-size:.8rem;overflow-wrap:anywhere}
#wm .wfb.ok{border-left:4px solid var(--good)}#wm .wfb.no{border-left:4px solid var(--bad)}
#wm .wnext{background:var(--accent);color:#1a1300}
#wm .wscore{font-size:2.4rem;font-weight:900;color:var(--accent);text-align:center;margin:6px 0 0}
#wm .wmsg{text-align:center;font-weight:700;margin:0 0 6px}
#wm .chip{font-size:.65rem;padding:1px 6px}
#wm .wunits{display:grid;gap:4px}
body.light #wm .wo,body.light #wm .wcard{border-color:#d6d4e2}
body.light #wm .wo.ok{background:#e1f5ea}body.light #wm .wo.no{background:#fde6ea}
body.light #wm .wtop .wu{background:#fff}
body.cb #wm .wo.ok{border-color:#56b4e9}body.cb #wm .wo.no{border-color:#e69f00}body.cb #wm .wgot{background:#56b4e9}
body.light.cb #wm .wo.ok{background:#dcefff}body.light.cb #wm .wo.no{background:#fff0d6}
body.t-gentle #wm .wo.no{border-color:var(--muted);background:var(--panel2)}body.t-gentle #wm .wo.no::after{content:""}
body.t-gentle #wm .wfb.no{border-left-color:var(--muted)}
body.t-easyfont #wm,body.t-easyfont #wm button{font-family:"Atkinson Hyperlegible","Lexend","Verdana",sans-serif}
body.t-bigtap #wm .wo,body.t-bigtap #wm .wbig{min-height:60px}
.wmHow summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700}.wmHow ol{margin:4px 0;padding-left:22px}
@media (max-width:170px){#wm{font-size:14px}#wm .wtop .wx{width:40px;height:40px}}
'''

JS = r'''
// ---------- ⌚ WATCH MODE ----------
(()=>{
 const LTX=window.__lt||{}; const on=k=>{ try{ return LTX.on?LTX.on(k):false; }catch(_){ return false; } };
 const AK="arcadeWatchAuto";                       // device-only preference (not synced: it is about this screen)
 const auto=()=>{ try{ return localStorage.getItem(AK)!=="0"; }catch(_){ return true; } };
 const tiny=()=>Math.min(innerWidth,screen.width||innerWidth)<=260;
 const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
 const strip=h=>String(h==null?"":h).replace(/<span class="rxn">.*?<\/span>/g,m=>document.body.classList.contains("rx-cls")?"":m);
 const buzz=p=>{ try{ if(!on("calm")&&navigator.vibrate) navigator.vibrate(p); }catch(_){} };
 const units=(typeof CH!=="undefined"&&Array.isArray(CH)?CH:[...new Set(Q.map(q=>q.c))]).filter(c=>Q.some(q=>q.c==c)||F.some(f=>f[0]==c));
 const uname=c=>c==="all"?"All units":((typeof CHN!=="undefined"&&CHN[c])||("Unit "+c));
 const QS=()=>Q.filter(q=>Array.isArray(q.o)&&q.o.length>=2&&!q.type&&(W.u==="all"||q.c==W.u));
 const FS=()=>F.filter(f=>W.u==="all"||f[0]==W.u);
 const SL=()=>typeof SLOTS!=="undefined"&&Array.isArray(SLOTS)?SLOTS.filter(s=>W.u==="all"||s[0]==W.u):[];
 const W={u:"all",view:"home",deck:[],i:0,right:0,done:false,flip:false,mode:""};
 let box=null, lastFocus=null;
 function mount(){ if(box) return box; box=document.createElement("div"); box.id="wm"; box.setAttribute("role","dialog"); box.setAttribute("aria-label","Watch mode"); box.setAttribute("aria-modal","true");
   document.body.appendChild(box); box.addEventListener("click",onClick); return box; }
 function top(){ return `<div class="wtop"><button class="wx" data-w="${W.view==="home"?"exit":"home"}" aria-label="${W.view==="home"?"Close Watch mode":"Back to menu"}">${W.view==="home"?"✕":"‹"}</button>
   <button class="wu" data-w="units" aria-label="Unit: ${esc(uname(W.u))}. Tap to change">${esc(uname(W.u))}</button>
   <span class="wxp" aria-label="XP ${S.xp||0}">⭐${S.xp||0}</span></div>`; }
 function bar(){ const n=W.deck.length; return `<div class="wcount">${Math.min(W.i+1,n)} / ${n}</div><div class="wbar"><i style="width:${n?Math.round(W.i/n*100):0}%"></i></div>`; }
 function draw(){ mount(); let h=top();
   if(W.view==="home"){ const nq=QS().length, nf=FS().length, ns=SL().length;
     h+=`<button class="wbig wp" data-w="go" data-m="quiz" ${nq?"":"disabled"}>⚡ Quiz<small>${nq?"10 quick questions":"No questions here"}</small></button>
       <button class="wbig" data-w="go" data-m="cards" ${nf?"":"disabled"}>🃏 Flashcards<small>${nf?"Flip · got it · again":"No cards here"}</small></button>`;
     if(ns) h+=`<button class="wbig" data-w="go" data-m="fill">🎰 Fill the blank<small>Memory-hack blanks</small></button>`;
     if(typeof WEAK!=="undefined"&&Object.keys(WEAK).length) h+=`<button class="wbig" data-w="go" data-m="weak">🎯 Weak spots<small>${Object.keys(WEAK).length} to fix</small></button>`; }
   else if(W.view==="units"){ h+=`<div class="wunits">`+["all"].concat(units).map(c=>`<button class="wbig${c==W.u?" wp":""}" data-w="unit" data-u="${c}">${esc(uname(c))}</button>`).join("")+`</div>`; }
   else if(W.done){ const n=W.deck.length, pct=n?Math.round(W.right/n*100):0;
     h+=`<div class="wscore">${W.mode==="cards"?W.right+"/"+n:pct+"%"}</div><p class="wmsg">${W.mode==="cards"?"cards mastered":pct>=80?"You're cooking 🔥":pct>=60?"Nice work 💪":"Every miss is now a Weak Spot to fix 🎯"}</p>
       <button class="wbig wp" data-w="go" data-m="${W.mode}">↻ Another round</button><button class="wbig" data-w="home">Menu</button>`; }
   else if(W.mode==="cards"){ const f=W.deck[0];
     h+=`<div class="wcount">${W.right} mastered · ${W.deck.length} left</div>
       <div class="wcard${W.flip?" back":""}" data-w="flip" role="button" tabindex="0" aria-label="${W.flip?"Answer side. Tap to flip back":"Tap to flip"}">${W.flip?`<div>${strip(f[2])}</div>`:`<div>${strip(f[1])}</div><div class="wh">tap to flip</div>`}</div>
       <div class="wrow"><button class="wagain" data-w="again">↻ Again</button><button class="wgot" data-w="got">✓ Got it</button></div>`; }
   else { const it=W.deck[W.i];
     h+=bar()+`<div class="wq">${it.q}</div><div class="wopts">`+it.opts.map((o,k)=>`<button class="wo${W.ans!=null?(k===it.ok?" ok":k===W.ans?" no":""):""}" data-w="ans" data-k="${k}" ${W.ans!=null?"disabled":""}><b>${"ABCD"[k]||k+1}</b><span>${o}</span></button>`).join("")+`</div>`;
     if(W.ans!=null){ const good=W.ans===it.ok;
       h+=`<div class="wfb ${good?"ok":"no"}" role="status">${good?"✓ Correct":on("gentle")?"Not yet, and that's okay.":"✗ Not quite"}${it.e?"<br>"+it.e:""}</div><button class="wbig wnext" data-w="next">${W.i+1<W.deck.length?"Next ›":"See score"}</button>`; } }
   box.innerHTML=h; box.scrollTop=0;
   const f=box.querySelector(".wnext,.wcard,.wbig.wp:not([disabled]),.wx"); if(f) try{ f.focus({preventScroll:true}); }catch(_){}
   if(on("readaloud")&&LTX.say&&W.view==="play"&&!W.done){ const t=box.querySelector(W.mode==="cards"?".wcard":".wq"); if(t&&W.ans==null) try{ LTX.say(t.textContent); }catch(_){} } }
 function start(m){ W.mode=m; W.view="play"; W.i=0; W.right=0; W.done=false; W.flip=false; W.ans=null;
   if(m==="cards"){ W.deck=shuffle(FS()).slice(0,10); }
   else if(m==="fill"){ W.deck=shuffle(SL()).slice(0,10).map(s=>{ const o=shuffle([s[2]].concat(s[3]).slice(0,4)); return {q:esc(s[1]),opts:o.map(esc),ok:o.indexOf(s[2]),src:null}; }); }
   else { let pool=QS();
     if(m==="weak"&&typeof WEAK!=="undefined"&&typeof qmap==="function"){ const mp=qmap(); pool=Object.keys(WEAK).map(k=>mp[k]).filter(q=>q&&Array.isArray(q.o)&&!q.type); }
     W.deck=shuffle(pool).slice(0,10).map(q=>{ const ord=shuffle(q.o.map((_,i)=>i)).slice(0,4); if(!ord.includes(0)) ord[Math.floor(Math.random()*ord.length)]=0;
       return {q:strip(q.q),opts:ord.map(i=>strip(q.o[i])),ok:ord.indexOf(0),e:q.e?strip(q.e):"",src:q}; }); }
   if(!W.deck.length){ W.view="home"; } draw(); }
 function answer(k){ if(W.ans!=null) return; const it=W.deck[W.i]; W.ans=k; const good=k===it.ok;
   if(good){ W.right++; S.xp=(S.xp||0)+10; buzz(30); } else buzz([60,60,60]);
   try{ if(it.src&&typeof wRecord==="function") wRecord(it.src,good); }catch(_){}
   try{ save(); hud(); }catch(_){} draw(); }
 function onClick(e){ const b=e.target.closest("[data-w]"); if(!b||b.disabled) return; const a=b.dataset.w;
   if(a==="exit") return close(); if(a==="home"){ W.view="home"; W.done=false; return draw(); }
   if(a==="units"){ W.view="units"; return draw(); } if(a==="unit"){ W.u=b.dataset.u==="all"?"all":isNaN(+b.dataset.u)?b.dataset.u:+b.dataset.u; W.view="home"; return draw(); }
   if(a==="go") return start(b.dataset.m);
   if(a==="flip"){ W.flip=!W.flip; return draw(); }
   if(a==="got"){ W.deck.shift(); W.right++; S.xp=(S.xp||0)+2; try{ save(); hud(); }catch(_){} buzz(20); W.flip=false; if(!W.deck.length){ W.deck=new Array(W.right); W.done=true; } return draw(); }
   if(a==="again"){ const c=W.deck.shift(); W.deck.splice(Math.min(2,W.deck.length),0,c); W.flip=false; return draw(); }
   if(a==="ans") return answer(+b.dataset.k);
   if(a==="next"){ W.ans=null; W.i++; if(W.i>=W.deck.length){ W.done=true; } return draw(); } }
 function open(){ if(document.body.classList.contains("wmOn")) return; lastFocus=document.activeElement; W.view="home"; W.done=false; document.body.classList.add("wmOn"); draw(); }
 function close(){ document.body.classList.remove("wmOn"); try{ if(location.hash==="#watch") history.replaceState(null,"",location.pathname+location.search); }catch(_){}
   if(lastFocus&&lastFocus.focus) try{ lastFocus.focus(); }catch(_){} }
 document.addEventListener("keydown",e=>{ if(!document.body.classList.contains("wmOn")) return;
   if(e.key==="Escape"){ e.preventDefault(); e.stopImmediatePropagation(); if(W.view==="home") close(); else { W.view="home"; W.done=false; draw(); } return; }
   if(W.view!=="play"||W.done) { e.stopImmediatePropagation(); return; }
   if(W.mode==="cards"){ if(e.code==="Space"){ e.preventDefault(); W.flip=!W.flip; draw(); } else if(e.key==="ArrowRight") box.querySelector('[data-w="got"]').click(); else if(e.key==="ArrowLeft") box.querySelector('[data-w="again"]').click(); }
   else if(/^[1-4]$/.test(e.key)&&W.ans==null&&+e.key<=W.deck[W.i].opts.length) answer(+e.key-1);
   else if(e.key==="Enter"&&W.ans!=null){ e.preventDefault(); box.querySelector('[data-w="next"]').click(); }
   e.stopImmediatePropagation(); },true);
 const ob=document.getElementById("wmOpen"); if(ob) ob.onclick=open;
 const ab=document.getElementById("wmAuto"); if(ab){ ab.checked=auto(); ab.onchange=()=>{ try{ localStorage.setItem(AK,ab.checked?"1":"0"); }catch(_){} }; }
 const fromHash=()=>{ if(location.hash==="#watch") open(); };
 addEventListener("hashchange",fromHash);
 window.__watch={open,close,state:W};
 setTimeout(()=>{ if(location.hash==="#watch"||(auto()&&tiny())) open(); },0);
})();
'''
