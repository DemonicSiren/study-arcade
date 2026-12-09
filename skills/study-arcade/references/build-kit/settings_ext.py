NAV = '  <button data-t="settings">⚙️ Settings</button>\n'
SECTION = '''<section id="settings" class="hidden">
  <div class="card"><h2 class="chh">⚙️ Settings</h2><p class="muted" style="margin-top:0">Changes apply right away and follow your Claude account (see ☁️ Sync at the bottom).</p></div>
<!--LT_CARD-->
  <div class="card">
    <div class="big">🖍️ Term highlights</div>
    <p class="muted">Words from 🔤 Terms get a dotted highlight everywhere in the arcade (notes, guides, quizzes, cheat sheets…). <b>Tap a highlighted word</b> to see its definition.</p>
    <label class="sw"><input type="checkbox" id="stHl"><span></span> Highlight terms</label>
    <div id="stCats" style="margin-top:10px">
      <div class="row"><button class="btn" id="stAll">✅ All</button><button class="btn" id="stNone">⬜ None</button><button class="btn" id="stFinal">🎓 Final-exam chapters only</button></div>
      <p style="margin:12px 0 4px"><b>Separate lists</b></p><div class="stgrid" id="stSep"></div>
      <p style="margin:12px 0 4px"><b>Chapters</b></p><div class="stgrid" id="stChs"></div>
    </div>
    <p style="margin:14px 0 4px"><b>Highlight style</b></p>
    <div class="row" id="stHlStyle"><button class="btn" data-v="line">Dotted underline</button><button class="btn" data-v="marker">Highlighter</button><button class="btn" data-v="bold">Bold color</button></div>
    <p class="muted" id="stHlEx" style="margin-top:8px">Example: the client has <span class="gl" data-k="__ex">orthopnea</span> and needs <span class="gl" data-k="__ex">semi-Fowler's</span>.</p>
  </div>
  <div class="card">
    <div class="big">🔤 Terms tab</div>
    <label class="sw"><input type="checkbox" id="stHide"><span></span> Hide definitions (tap a term to reveal; great for self-quizzing)</label>
  </div>
  <div class="card">
    <div class="big">💊 Drugs</div>
    <p class="muted">Choose how medications show in notes, questions and terms. Most patho teachers test drug <b>classes</b>; generic names appear only where your slides or teacher list them.</p>
    <div class="row" id="stRx"><button class="btn" data-v="cls">💊 Classes only</button><button class="btn" data-v="name">🏷️ Names / generics</button><button class="btn" data-v="both">🔀 Both</button></div>
    <p class="muted" id="stRxNote" style="margin-top:8px"></p>
    <p style="margin-top:6px">Example: <span class="rx"><span class="rxc">ACE inhibitors</span><span class="rxn"><span class="rxp"> (</span>lisinopril<span class="rxp">)</span></span></span></p>
  </div>
<!--PROFILE_CARD-->
  <div class="card">
    <div class="big">🎨 Look</div>
    <p style="margin:6px 0 4px"><b>Color theme</b></p>
    <div class="row" id="stTheme"></div>
    <div class="card" style="margin-top:12px;background:var(--panel2)"><b>🎨 Make your own theme</b>
      <div class="mkgrid" style="margin-top:8px">
        <label>Accent<input type="color" id="mkAcc" value="#ff6ec7"></label>
        <label>Background<input type="color" id="mkBg" value="#120d22"></label>
        <label>Cards<input type="color" id="mkCard" value="#1f1836"></label>
        <label>Text<input type="color" id="mkInk" value="#f6f2ff"></label>
      </div>
      <p class="muted" style="margin:6px 0">Changes preview live. Name it and save to keep it.</p>
      <div class="row"><input id="mkName" maxlength="20" placeholder="Theme name (e.g. My Pink)" style="flex:1;min-width:150px;padding:9px;border-radius:9px;border:1px solid #555;background:var(--bg);color:var(--ink);font-size:1rem"><button class="btn primary" id="mkSave">💾 Save theme</button></div>
      <div id="mkMsg" class="muted" style="margin-top:6px"></div>
      <div id="mkList" style="margin-top:8px"></div>
    </div>
    <p style="margin:14px 0 4px"><b>Colorblind-friendly</b></p>
    <label class="sw"><input type="checkbox" id="stCb"><span></span> Colorblind mode (right = blue ✓, wrong = orange ✗, colorblind-safe chip colors)</label>
    <p style="margin:14px 0 4px"><b>Text size</b></p>
    <div class="row" id="stSize"><button class="btn" data-v="15">A−</button><button class="btn" data-v="17">A</button><button class="btn" data-v="19">A+</button><button class="btn" data-v="21">A++</button></div>
    <div class="card" style="margin-top:14px;background:var(--panel2)"><b>Preview</b><div class="row" style="margin-top:6px"><span class="chip ch12">❤️ Cardiac</span><span class="chip ch13">🫁 Respiratory</span><span class="chip ch17">🍽️ GI</span><button class="btn primary">Primary</button></div>
      <div class="opt right" style="margin-top:8px;padding:8px;border:2px solid;border-radius:10px">Correct answer</div><div class="opt wrong" style="margin-top:6px;padding:8px;border:2px solid;border-radius:10px">Wrong answer</div></div>
    <div class="row" style="margin-top:10px"><button class="btn" id="stReset">↺ Reset look to default</button></div>
  </div>
  <div class="card">
    <div class="big">☁️ Sync &amp; carry over</div>
    <p id="syncSt" class="muted">Checking your account…</p><p id="syncPr" class="muted" style="margin-top:-6px"></p>
    <p class="muted" style="margin-bottom:6px">Your settings, saved themes, <b>progress and scores</b> (XP, quiz and mock scores, weak spots, checked-off notes, flashcards, study-timeline ticks, game records) follow your Claude account to any device where you open <b>this</b> arcade. Each arcade keeps its own progress. To bring them into a <b>different</b> arcade, copy your settings code here and paste it into the other arcade's Settings (or send it to Claude so new arcades start with it).</p>
    <div class="row"><button class="btn" id="stExp">📤 Copy my settings code</button><button class="btn" id="stImpBtn">📥 Paste a settings code</button></div>
    <div id="stImpBox" class="hidden" style="margin-top:8px"><textarea id="stImp" rows="3" style="width:100%;border-radius:10px;padding:8px;background:var(--bg);color:var(--ink);border:1px solid #777" placeholder="Paste a STUDYARCADE-… code"></textarea><div class="row" style="margin-top:6px"><button class="btn primary" id="stImpGo">Apply code</button></div></div>
    <div id="stCode" class="muted" style="margin-top:6px;word-break:break-all;font-size:.8rem"></div>
  </div>
</section>
'''
CSS = r'''
.gl{cursor:help;border-radius:3px}
body.rx-cls .rxn{display:none}body.rx-name .rxc,body.rx-name .rxp{display:none}.rxn{font-style:italic}
body.hl-line .gl{text-decoration:underline dotted var(--accent);text-decoration-thickness:2px;text-underline-offset:3px}
body.hl-marker .gl{background:color-mix(in srgb,var(--accent) 28%,transparent);padding:0 1px}
body.hl-bold .gl{color:var(--accent);font-weight:700}
body.hl-off .gl{text-decoration:none;background:none;color:inherit;font-weight:inherit;cursor:inherit}
#glPop{position:fixed;left:8px;right:8px;bottom:8px;max-width:560px;margin:0 auto;max-height:55vh;overflow:auto;z-index:70;background:var(--panel);border:2px solid var(--accent);border-radius:16px;padding:12px 14px;box-shadow:0 10px 40px #000c}
#glPop .gt{font-size:1.1rem;font-weight:800}#glPop .ge{margin:8px 0;padding-top:8px;border-top:1px solid #ffffff22}#glPop .ge:first-of-type{border-top:0;padding-top:0}
.stgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:6px}.stgrid label{min-width:0;overflow-wrap:anywhere}#settings .card{overflow:hidden}
.stgrid label{display:flex;align-items:center;gap:8px;background:var(--panel2);border:1px solid #3a3e78;border-radius:10px;padding:8px 10px;cursor:pointer;font-size:.92rem;min-height:44px}
.stgrid input{width:20px;height:20px;accent-color:var(--accent);flex:none}
.sw{display:flex;align-items:center;gap:10px;cursor:pointer;min-height:44px}
.sw input{position:absolute;opacity:0;width:1px;height:1px}
.sw span{flex:none;width:48px;height:28px;border-radius:999px;background:#555;position:relative;transition:.2s}
.sw span::after{content:"";position:absolute;left:3px;top:3px;width:22px;height:22px;border-radius:50%;background:#fff;transition:.2s}
.sw input:checked+span{background:var(--accent)}.sw input:checked+span::after{left:23px}
.sw input:focus-visible+span{outline:3px solid var(--blue)}
.mkgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.mkgrid label{display:flex;flex-direction:column;align-items:center;gap:4px;font-size:.85rem}.mkgrid input{width:100%;height:44px;border:1px solid #555;border-radius:10px;background:none;padding:2px;cursor:pointer}.mine{display:flex;align-items:center;gap:6px;margin:4px 0}.mine .btn{padding:8px 12px}
.tswatch{display:inline-flex;align-items:center;gap:6px}.tswatch i{display:inline-block;width:16px;height:16px;border-radius:50%;border:2px solid #fff8}
body.hidedef #tList .term .tdef{filter:blur(6px);user-select:none;cursor:pointer}
body.hidedef #tList .term.rev .tdef{filter:none}
#stCats.off{opacity:.45;pointer-events:none}
/* themes */
body.th-ocean{--bg:#06141f;--panel:#0d2233;--panel2:#123049;--ink:#eaf6ff;--muted:#9cc3dd;--accent:#4dd0e1;--blue:#82b1ff}
body.th-forest{--bg:#0b140d;--panel:#14241a;--panel2:#1b3123;--ink:#eefaf0;--muted:#a8c9b0;--accent:#9ccc65;--blue:#80cbc4}
body.th-sunset{--bg:#1a0e14;--panel:#2a1520;--panel2:#3a1c2b;--ink:#fff1f4;--muted:#e0aebd;--accent:#ff8a65;--blue:#f48fb1}
body.th-candy{--bg:#160f22;--panel:#231838;--panel2:#30214d;--ink:#fbf2ff;--muted:#cdb3e6;--accent:#ff80ab;--blue:#b388ff}
body.th-mono{--bg:#000;--panel:#111;--panel2:#1c1c1c;--ink:#fff;--muted:#cfcfcf;--accent:#ffeb3b;--blue:#90caf9}
body.th-lavender{--bg:#14111f;--panel:#1f1a30;--panel2:#2a2342;--ink:#f6f2ff;--muted:#c3b8e3;--accent:#c3a6ff;--blue:#9fa8ff}
body.th-mint{--bg:#08161a;--panel:#0f2429;--panel2:#153238;--ink:#ecfffb;--muted:#a3d4cb;--accent:#64ffda;--blue:#80d8ff}
body.th-cherry{--bg:#16070b;--panel:#260d14;--panel2:#36121d;--ink:#fff0f2;--muted:#e3a5b1;--accent:#ff4f6d;--blue:#ff8fa3}
body.th-coffee{--bg:#15100c;--panel:#231a14;--panel2:#30241b;--ink:#fbf3ea;--muted:#cdb59e;--accent:#e0a96d;--blue:#bcaaa4}
body.th-neon{--bg:#05050c;--panel:#0d0d1d;--panel2:#15152c;--ink:#f4f4ff;--muted:#a6a6d9;--accent:#39ff14;--blue:#00e5ff}
body.th-slate{--bg:#111418;--panel:#1b2027;--panel2:#252c35;--ink:#eef2f6;--muted:#a7b3c0;--accent:#7ab8ff;--blue:#90a4ae}
body.th-gold{--bg:#0d0b06;--panel:#1a160b;--panel2:#262011;--ink:#fffaf0;--muted:#d8c79a;--accent:#ffc400;--blue:#ffe082}
body.th-galaxy{--bg:#0a0618;--panel:#160f2e;--panel2:#211644;--ink:#f3eeff;--muted:#b9a9e8;--accent:#ff6ec7;--blue:#7c4dff}
body[class*="th-"] .card,body[class*="th-"] nav button,body[class*="th-"] .pill{border-color:color-mix(in srgb,var(--accent) 25%,transparent)}
body.th-mono .card{border-color:#555}

/* ---------- LIGHT MODE ---------- */
body.th-l-paper{--bg:#f7f5f0;--panel:#ffffff;--panel2:#f0ede6;--ink:#1f1d2b;--muted:#5d5a6e;--accent:#ffb300;--blue:#3567d6}
body.th-l-blush{--bg:#fff4f6;--panel:#ffffff;--panel2:#ffe8ee;--ink:#2a1820;--muted:#7a5560;--accent:#ff6f91;--blue:#c2185b}
body.th-l-sage{--bg:#f2f6f0;--panel:#ffffff;--panel2:#e5efe2;--ink:#1b2a1d;--muted:#55695a;--accent:#7cc47f;--blue:#2e7d32}
body.th-l-sky{--bg:#eff6fb;--panel:#ffffff;--panel2:#e0eef8;--ink:#14212d;--muted:#4f6677;--accent:#4fc3f7;--blue:#0277bd}
body.th-l-lilac{--bg:#f6f3fb;--panel:#ffffff;--panel2:#ece6f7;--ink:#221a33;--muted:#64587a;--accent:#b39ddb;--blue:#5e35b1}
body.th-l-peach{--bg:#fff6f0;--panel:#ffffff;--panel2:#ffeadf;--ink:#2b1c14;--muted:#7a5d4f;--accent:#ffab7a;--blue:#d84315}
body.light{--good:#1e9e64;--bad:#d62f50;color-scheme:light}
html:has(body.light){background:var(--bg)}
body.light .card,body.light .pill,body.light nav button,body.light details.note,body.light .term,body.light .gcard,body.light .stgrid label,body.light .tlb,body.light .tlday{border-color:#d6d4e2!important}
body.light .card,body.light details.note{box-shadow:0 1px 3px #0000000f}
body.light .btn{border-color:#cfcde0}
body.light .btn.primary,body.light nav button.on{border-color:var(--accent)}
body.light nav button{background:var(--panel)}
body.light .opt{border-color:#d3d1e3}
body.light td,body.light th,body.light table.cnt td,body.light table.cnt th,body.light .gbody td,body.light .gbody th,body.light .cheatbody td,body.light .cheatbody th{border-color:#d3d1e3}
body.light th{background:#efedf7}
body.light .tadd{background:#fff1e2}
body.light .pic{background:#e9f2fc}
body.light .opt .k{background:#e9e8f5;color:var(--ink)}
body.light .opt.right,body.light .fb.good{background:#e1f5ea}
body.light .opt.wrong,body.light .fb.bad,body.light .bad{background:#fde6ea}
body.light .opt.picked{background:#e4ecfb}
body.light .bar,body.light .tbar .pg,body.light .tag,body.light .gbar,body.light .mnav button,body.light .term .ab{background:#e8e6f1;color:var(--ink)}
body.light .tbar{background:color-mix(in srgb,var(--panel) 92%,transparent);border-color:#d6d4e2;backdrop-filter:blur(6px)}
body.light .tbar input[type=search],body.light #lkPop input,body.light #tSearch,body.light #tlDate,body.light #mkName{background:#fff!important;color:var(--ink)!important;border-color:#cfcde0!important}
body.light .gfield,body.light .lbasket,body.light .mopt{background:#f3f2f9;border-color:#d6d4e2}
body.light .mt,body.light .pq div,body.light .hintbox{background:#efeef8;color:var(--ink)}
body.light .pq .hd{background:#e1dff2}
body.light .mopt.picked{background:#fff3c4}
body.light .term,body.light #lkPop{background:var(--panel)}
body.light #lkPop .term{background:var(--panel2)}
body.light #lkPop,body.light #glPop{border-color:#cfcde0;box-shadow:0 8px 30px #0003}
body.light .dis,body.light .gby{color:var(--muted)}
body.light .trapans{color:#13804f}
body.light .ytrow,body.light .review,body.light .tlb{border-color:#e2e0ec}
body.light .sw span{background:#c9c7d6}body.light .sw input:checked+span{background:var(--accent)}
body.light h1 span{color:color-mix(in srgb,var(--accent) 70%,#000)}
body.light.hl-bold .gl{color:color-mix(in srgb,var(--accent) 55%,#000)}
body.light.hl-line .gl{text-decoration-color:color-mix(in srgb,var(--accent) 75%,#000)}
body.light.hl-marker .gl{background:color-mix(in srgb,var(--accent) 35%,transparent)}
body.light mark{background:#ffe066}
body.light .breath{background:#f7f5f0ee;color:var(--ink)}
body.light .gwarn,body.light .warn{background:#fff0e8!important}
body.light #glPop .ge{border-color:#0000001a}
body.light .gtgl{color:var(--ink)}
body.light.cb .opt.right{background:#dcefff!important}body.light.cb .opt.wrong{background:#fff0d6!important}body.light.cb .bad{background:#fff0d6!important}
body.light.cb{--good:#0072b2;--bad:#d55e00}
body.light.cb .opt.right::after{color:#0072b2}body.light.cb .opt.wrong::after{color:#d55e00}
body.light.cb .ch9{outline:none}
/* colorblind (Okabe–Ito) */
body.cb{--good:#56b4e9;--bad:#e69f00}
body.cb .opt.right{background:#0d2a40!important}body.cb .opt.wrong{background:#3a2a05!important}
body.cb .opt.right::after{content:"  ✓";font-weight:900;color:#56b4e9}body.cb .opt.wrong::after{content:"  ✗";font-weight:900;color:#e69f00}
body.cb .ok{background:#56b4e9!important;border-color:#56b4e9!important;color:#111!important}body.cb .bad{background:#3a2a05!important;border-color:#e69f00!important}
body.cb .ch12{background:#e69f00!important;color:#111!important}body.cb .ch10{background:#d55e00!important;color:#fff!important}body.cb .ch13{background:#56b4e9!important;color:#111!important}
body.cb .ch11{background:#009e73!important;color:#fff!important}body.cb .ch14{background:#cc79a7!important;color:#111!important}body.cb .ch15{background:#f0e442!important;color:#111!important}
body.cb .ch16{background:#0072b2!important;color:#fff!important}body.cb .ch18{background:#ffffff!important;color:#111!important}body.cb .ch17{background:#999999!important;color:#111!important}
body.cb .ch9{background:#000!important;color:#fff!important;outline:1px solid #fff}body.cb .ch8{background:#e3c4f5!important;color:#111!important}
@media (max-width:520px){.mkgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.stgrid{grid-template-columns:repeat(2,minmax(0,1fr))}#lkBtn{padding:10px 12px;font-size:.95rem;opacity:.92}#lkBtn .lkt{display:none}.stgrid label{font-size:.82rem;padding:6px 8px}}
'''
JS = r'''
// ---------- SETTINGS + TERM HIGHLIGHTS ----------
(()=>{
 const SK="ppFinalSettings"; let ST={};
 try{ ST=JSON.parse(localStorage.getItem(SK)||"{}"); }catch(_){}
 const def={hl:true,off:[],style:"line",hide:false,theme:"midnight",cb:false,size:17,acc:"",mine:[],draft:null,rx:"both",tools:{}};
 try{ if(window.__ARCADE_DEFAULTS) Object.assign(def, window.__ARCADE_DEFAULTS); }catch(_){}
 for(const k in def) if(ST[k]===undefined) ST[k]=def[k];
 const pack=()=>{ const o=Object.assign({},ST); delete o.draft; return o; };
 let CLOUD=null, cloudT=0;
 const save=()=>{ ST.updated=Date.now(); try{ localStorage.setItem(SK,JSON.stringify(pack())); }catch(_){} if(CLOUD){ clearTimeout(cloudT); cloudT=setTimeout(()=>{ CLOUD.set(pack()).then(()=>syncMsg("☁️ Synced to your Claude account")).catch(()=>syncMsg("⚠️ Couldn't reach your account; saved on this device")); },800); } };
 const syncMsg=t=>{ const e=$("syncSt"); if(e) e.textContent=t; };
 const CATS=TCH.map(([c,n])=>[String(c),n]);
 const SEP=CATS.filter(([c])=>/^[A-Z]$/.test(c)), CHS=CATS.filter(([c])=>!/^[A-Z]$/.test(c));
 const THEMES=[["midnight","🌌 Midnight","#ffcc33","#181a33"],["ocean","🌊 Ocean","#4dd0e1","#0d2233"],["forest","🌲 Forest","#9ccc65","#14241a"],["sunset","🌅 Sunset","#ff8a65","#2a1520"],["candy","🍬 Candy","#ff80ab","#231838"],["lavender","💜 Lavender","#c3a6ff","#1f1a30"],["mint","🍃 Mint","#64ffda","#0f2429"],["cherry","🍒 Cherry","#ff4f6d","#260d14"],["coffee","☕ Coffee","#e0a96d","#231a14"],["neon","⚡ Neon","#39ff14","#0d0d1d"],["slate","🪨 Slate","#7ab8ff","#1b2027"],["gold","✨ Gold","#ffc400","#1a160b"],["galaxy","🌠 Galaxy","#ff6ec7","#160f2e"],["mono","⚫ High contrast","#ffeb3b","#000"],["l-paper","☀️ Paper","#ffb300","#f7f5f0"],["l-blush","🌸 Blush","#ff6f91","#fff4f6"],["l-sage","🌿 Sage","#7cc47f","#f2f6f0"],["l-sky","🩵 Sky","#4fc3f7","#eff6fb"],["l-lilac","🪻 Lilac","#b39ddb","#f6f3fb"],["l-peach","🍑 Peach","#ffab7a","#fff6f0"]];
 // ----- look -----
 const isLight=h=>{ h=(h||"#000").replace("#",""); const r=parseInt(h.slice(0,2),16),g=parseInt(h.slice(2,4),16),bb=parseInt(h.slice(4,6),16); return (0.2126*r+0.7152*g+0.0722*bb)/255>0.55; };
 function applyLook(){ const b=document.body;
   b.className=b.className.split(" ").filter(x=>!/^(th-|hl-|rx-|cb$|hidedef$|light$)/.test(x)).join(" "); b.classList.add("rx-"+(ST.rx||"both"));
   const VARS=["--accent","--bg","--panel","--panel2","--ink","--muted"]; VARS.forEach(v=>b.style.removeProperty(v));
   const my=ST.draft||(ST.theme.startsWith("my:")?ST.mine[+ST.theme.slice(3)]:null);
   if(my){ b.style.setProperty("--accent",my.acc); b.style.setProperty("--bg",my.bg); b.style.setProperty("--panel",my.card);
     b.style.setProperty("--panel2",`color-mix(in srgb,${my.card} 82%,${my.ink})`); b.style.setProperty("--ink",my.ink); b.style.setProperty("--muted",`color-mix(in srgb,${my.ink} 68%,${my.bg})`);
     document.documentElement.style.setProperty("--bg",my.bg); if(isLight(my.bg)) b.classList.add("light"); }
   else { document.documentElement.style.removeProperty("--bg"); if(ST.theme!=="midnight") b.classList.add("th-"+ST.theme); if(ST.theme.startsWith("l-")) b.classList.add("light"); }
   if(ST.cb) b.classList.add("cb");
   b.classList.add("hl-"+(ST.hl?ST.style:"off"));
   if(ST.hide) b.classList.add("hidedef");
   document.documentElement.style.fontSize=ST.size+"px"; drawMine(); if(window.__ltApply) window.__ltApply(); document.body.style.fontSize=ST.size+"px";
   $("stTheme").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",!ST.draft&&x.dataset.v===ST.theme));
   $("stSize").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",+x.dataset.v===ST.size)); $("stRx").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",x.dataset.v===(ST.rx||"both")));
   $("stHlStyle").querySelectorAll("button").forEach(x=>x.classList.toggle("sel",x.dataset.v===ST.style));
   $("stCb").checked=ST.cb; $("stHide").checked=ST.hide; $("stHl").checked=ST.hl; $("stCats").classList.toggle("off",!ST.hl);
 }
 const sw=([v,n,a,bg])=>`<button class="btn" data-v="${v}"><span class="tswatch"><i style="background:linear-gradient(135deg,${bg} 50%,${a} 50%)"></i>${n}</span></button>`;
 $("stTheme").innerHTML=`<div style="width:100%" class="muted">🌙 Dark</div>`+THEMES.filter(t=>!t[0].startsWith("l-")).map(sw).join("")+`<div style="width:100%;margin-top:6px" class="muted">☀️ Light</div>`+THEMES.filter(t=>t[0].startsWith("l-")).map(sw).join("");
 $("stTheme").onclick=e=>{const b=e.target.closest("button"); if(!b) return; ST.theme=b.dataset.v; ST.draft=null; save(); applyLook();};
 $("stRx").onclick=e=>{const b=e.target.closest("button"); if(!b) return; ST.rx=b.dataset.v; save(); applyLook();};
 (()=>{ const n=document.querySelectorAll(".wrap .rx").length-1, el=$("stRxNote"); if(el) el.textContent=n>0?`${n} drug mentions in this arcade can switch.`:"This arcade was built with drug classes only, so there are no names to switch yet. New arcades mark generic names so this toggle works."; })();
 $("stSize").onclick=e=>{const b=e.target.closest("button"); if(!b) return; ST.size=+b.dataset.v; save(); applyLook();};
 $("stHlStyle").onclick=e=>{const b=e.target.closest("button"); if(!b) return; ST.style=b.dataset.v; save(); applyLook();};
 $("stCb").onchange=e=>{ST.cb=e.target.checked; save(); applyLook();};
 $("stHide").onchange=e=>{ST.hide=e.target.checked; save(); applyLook();};
 const escH=x=>x.replace(/[&<>"]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[m]));
 function drawMine(){ $("mkList").innerHTML=ST.mine.length?"<b>Your saved themes</b>"+ST.mine.map((m,i)=>`<div class="mine"><button class="btn ${!ST.draft&&ST.theme==="my:"+i?"sel":""}" data-my="${i}"><span class="tswatch"><i style="background:linear-gradient(135deg,${m.bg} 50%,${m.acc} 50%)"></i>${escH(m.n)}</span></button><button class="btn" data-ed="${i}" title="Edit">✏️</button><button class="btn" data-del="${i}" title="Delete">🗑️</button></div>`).join(""):'<span class="muted">No saved themes yet.</span>'; }
 const mkRead=()=>({acc:$("mkAcc").value,bg:$("mkBg").value,card:$("mkCard").value,ink:$("mkInk").value});
 ["mkAcc","mkBg","mkCard","mkInk"].forEach(id=>$(id).addEventListener("input",()=>{ ST.draft=mkRead(); applyLook(); $("mkMsg").textContent="Previewing… save it to keep it."; }));
 $("mkSave").onclick=()=>{ const n=$("mkName").value.trim()||("My theme "+(ST.mine.length+1)); const t=Object.assign(mkRead(),{n});
   const j=ST.mine.findIndex(m=>m.n.toLowerCase()===n.toLowerCase()); let i; if(j>=0){ ST.mine[j]=t; i=j; } else { ST.mine.push(t); i=ST.mine.length-1; }
   ST.theme="my:"+i; ST.draft=null; save(); applyLook(); $("mkMsg").textContent=`✅ Saved "${n}"`+(j>=0?" (updated)":""); };
 $("mkList").onclick=e=>{ const a=e.target.closest("button"); if(!a) return;
   if(a.dataset.my!==undefined){ ST.theme="my:"+a.dataset.my; ST.draft=null; save(); applyLook(); }
   else if(a.dataset.ed!==undefined){ const m=ST.mine[+a.dataset.ed]; $("mkAcc").value=m.acc; $("mkBg").value=m.bg; $("mkCard").value=m.card; $("mkInk").value=m.ink; $("mkName").value=m.n; $("mkMsg").textContent="Editing: change colors, then 💾 Save (same name updates it)."; }
   else if(a.dataset.del!==undefined){ const k=+a.dataset.del; if(a.dataset.sure!=="1"){ a.dataset.sure="1"; a.textContent="Delete?"; setTimeout(()=>{a.dataset.sure="";a.textContent="🗑️";},2500); return; }
     const cur=ST.theme.startsWith("my:")?+ST.theme.slice(3):-1; ST.mine.splice(k,1); if(cur===k) ST.theme="midnight"; else if(cur>k) ST.theme="my:"+(cur-1); save(); applyLook(); } };
 $("stReset").onclick=()=>{ ST.theme="midnight"; ST.cb=false; ST.size=17; ST.draft=null; save(); applyLook(); };
 $("tList").addEventListener("click",e=>{ const t=e.target.closest(".term"); if(t&&document.body.classList.contains("hidedef")) t.classList.toggle("rev"); });
 // ----- category toggles -----
 const cnt=c=>TERMS.filter(t=>String(t.c)===c).length;
 const box=([c,n])=>`<label><input type="checkbox" data-cat="${c}"> ${/^[A-Z]$/.test(c)?n:"Ch "+c+" · "+n} <span class="muted">(${cnt(c)})</span></label>`;
 $("stSep").innerHTML=SEP.map(box).join("")||'<span class="muted">Coming soon</span>'; $("stChs").innerHTML=CHS.map(box).join("");
 const syncBoxes=()=>document.querySelectorAll("#stCats input[data-cat]").forEach(i=>i.checked=!ST.off.includes(i.dataset.cat));
 $("stCats").addEventListener("change",e=>{ const i=e.target.closest("input[data-cat]"); if(!i) return; const c=i.dataset.cat;
   ST.off=ST.off.filter(x=>x!==c); if(!i.checked) ST.off.push(c); save(); rebuild(); });
 $("stAll").onclick=()=>{ ST.off=[]; save(); syncBoxes(); rebuild(); };
 $("stNone").onclick=()=>{ ST.off=CATS.map(x=>x[0]); save(); syncBoxes(); rebuild(); };
 $("stFinal").onclick=()=>{ ST.off=CATS.map(x=>x[0]).filter(c=>!CH.includes(+c)); save(); syncBoxes(); rebuild(); };
 $("stHl").onchange=e=>{ ST.hl=e.target.checked; save(); applyLook(); rebuild(); };
 // ----- highlight engine -----
 const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");
 let MAP=new Map(), RX_CS=null, RX_CI=null;
 function keyOf(s){ return s.replace(/\s*\([^)]*\)\s*/g," ").replace(/\s+/g," ").trim(); }
 function build(){
   MAP=new Map(); const cs=[],ci=[];
   if(ST.hl) TERMS.forEach(t=>{ if(ST.off.includes(String(t.c))) return;
     const keys=new Set([keyOf(t.t)]); if(t.a) t.a.split(/[\/,;]| or /).forEach(a=>{a=a.trim(); if(a) keys.add(a);});
     keys.forEach(k=>{ if(k.length<2||k.length>60) return; const caps=k.length<=6&&k===k.toUpperCase()&&/[A-Z]/.test(k);
       const mk=caps?k:k.toLowerCase(); if(!MAP.has(mk)){ MAP.set(mk,[]); (caps?cs:ci).push(k); } const L=MAP.get(mk); if(!L.includes(t)) L.push(t); }); });
   const pat=L=>L.sort((a,b)=>b.length-a.length).map(esc).join("|");
   RX_CS=cs.length?new RegExp("(?<![A-Za-z0-9])("+pat(cs)+")(?![A-Za-z0-9])","g"):null;
   RX_CI=ci.length?new RegExp("(?<![A-Za-z0-9])("+pat(ci)+")(?![A-Za-z0-9])","gi"):null;
 }
 const SKIP=new Set(["SCRIPT","STYLE","BUTTON","INPUT","TEXTAREA","SELECT","OPTION","NAV","SUMMARY","MARK","CANVAS","svg"]);
 const NOGO="#terms,#settings,#lkPop,#glPop,#gArea,.tbar,#ftimer,#tdone,.chip,.tag,.gfield,header";
 let busy=false;
 function wrapText(node){
   const s=node.nodeValue; if(!s||s.length<2||!/[A-Za-z]/.test(s)) return;
   const hits=[];
   for(const rx of [RX_CS,RX_CI]){ if(!rx) continue; rx.lastIndex=0; let m; while((m=rx.exec(s))){ hits.push([m.index,m.index+m[1].length,m[1],rx===RX_CS]); } }
   if(!hits.length) return;
   hits.sort((a,b)=>a[0]-b[0]||(b[1]-b[0])-(a[1]-a[0]));
   const keep=[]; let end=-1; for(const h of hits){ if(h[0]>=end){ keep.push(h); end=h[1]; } }
   const f=document.createDocumentFragment(); let p=0;
   for(const [a,b,w,cs] of keep){ if(a>p) f.appendChild(document.createTextNode(s.slice(p,a)));
     const sp=document.createElement("span"); sp.className="gl"; sp.dataset.k=cs?w:w.toLowerCase(); sp.textContent=w; f.appendChild(sp); p=b; }
   if(p<s.length) f.appendChild(document.createTextNode(s.slice(p)));
   node.parentNode.replaceChild(f,node);
 }
 function apply(root){
   if(!root||!ST.hl||(!RX_CS&&!RX_CI)) return; if(root.closest&&root.closest(NOGO)) return;
   busy=true;
   const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p) return 2;
     if(p.closest(".gl")||p.closest(NOGO)) return 2; for(let e=p;e&&e!==root.parentElement;e=e.parentElement){ if(SKIP.has(e.tagName)) return 2; } return 1; }});
   const L=[]; while(w.nextNode()) L.push(w.currentNode); L.forEach(wrapText);
   busy=false;
 }
 function clear(){ busy=true; document.querySelectorAll("span.gl:not([data-k='__ex'])").forEach(s=>{ const t=document.createTextNode(s.textContent); s.replaceWith(t); t.parentNode&&t.parentNode.normalize(); }); busy=false; }
 const done=new Set();
 function applyTab(id){ if(done.has(id)) return; done.add(id); const sec=$(id); if(sec) apply(sec); }
 function rebuild(){ clear(); done.clear(); build(); if(typeof activeTab!=="undefined") applyTab(activeTab); }
 document.getElementById("nav").addEventListener("click",e=>{ const b=e.target.closest("button[data-t]"); if(b) setTimeout(()=>applyTab(b.dataset.t),30); });
 let pend=new Set(), tmr=0;
 new MutationObserver(ms=>{ if(busy||!ST.hl) return; ms.forEach(m=>m.addedNodes.forEach(n=>{ if(n.nodeType===1&&!n.classList.contains("gl")) pend.add(n); else if(n.nodeType===3&&n.parentElement) pend.add(n.parentElement); }));
   clearTimeout(tmr); tmr=setTimeout(()=>{ const L=[...pend]; pend.clear(); L.forEach(n=>{ if(document.body.contains(n)){ const sec=n.closest("section"); if(sec&&done.has(sec.id)) apply(n); } }); },60);
 }).observe(document.querySelector(".wrap")||document.body,{childList:true,subtree:true});
 // ----- definition popup -----
 const pop=document.createElement("div"); pop.id="glPop"; pop.className="hidden"; document.body.appendChild(pop);
 const TN=Object.fromEntries(TCH.map(([c,n])=>[String(c),n]));
 const lab=c=>/^[A-Z]$/.test(String(c))?TN[c]:"Ch "+c+" · "+TN[c];
 document.addEventListener("click",e=>{
   const g=e.target.closest("span.gl");
   if(g){ e.preventDefault(); e.stopPropagation();
     const L=g.dataset.k==="__ex"?[{t:"Example",d:"Tap any highlighted word to see its definition here.",c:"A",a:""}]:(MAP.get(g.dataset.k)||[]);
     pop.innerHTML=`<div class="row" style="justify-content:space-between;align-items:center"><span class="gt">🔤 ${g.textContent}</span><button class="btn" id="glX" style="padding:6px 12px">✕</button></div>`+
       L.slice(0,4).map(t=>`<div class="ge"><b>${t.t}</b>${t.a?` <span class="ab">${t.a}</span>`:""} <span class="chip" style="background:#555;color:#fff">${lab(t.c)}</span><div>${t.d}</div></div>`).join("")+
       `<div class="row" style="margin-top:6px"><button class="btn" id="glMore">Open in 🔤 Terms</button></div>`;
     pop.classList.remove("hidden");
     $("glX").onclick=()=>pop.classList.add("hidden");
     $("glMore").onclick=()=>{ pop.classList.add("hidden"); $("lkIn").value=g.textContent; $("lkTerms").click(); };
     return; }
   if(!pop.classList.contains("hidden")&&!pop.contains(e.target)) pop.classList.add("hidden");
 },true);
 document.addEventListener("keydown",e=>{ if(e.key==="Escape") pop.classList.add("hidden"); });
 applyLook(); syncBoxes(); build(); setTimeout(()=>{ if(typeof activeTab!=="undefined") applyTab(activeTab); },50);
 window.__hl={rebuild,apply,ST,save,applyLook};
 // ----- arcade profile card -----
 (()=>{ const b=$("profCopy"); if(!b) return; b.onclick=async()=>{ const c=$("profCode").textContent; try{ await navigator.clipboard.writeText(c); b.textContent="✅ Copied"; }catch(_){ $("profCode").classList.remove("hidden"); b.textContent="Select and copy the code"; } }; })();
 // ----- export / import -----
 const enc=o=>"STUDYARCADE-"+btoa(unescape(encodeURIComponent(JSON.stringify(o))));
 const dec=t=>JSON.parse(decodeURIComponent(escape(atob(t.trim().replace(/^STUDYARCADE-/,"")))));
 const KEEP=["hl","off","style","hide","theme","cb","size","mine","rx","tools","xTabs","xAuto","xVol","xChime","xForgive","xNoShame","xCountOn","xNoiseVol","xCheck","xTpw","quiz"];
 // v2 codes carry every setting (add-ons store theirs in ST too) plus "version"; unknown tool ids are dropped on import.
 const STSKIP=["draft","version"];
 function adopt(o){ Object.keys(o||{}).forEach(k=>{ if(!STSKIP.includes(k)&&(KEEP.includes(k)||(o.version||1)>=2)&&o[k]!==undefined) ST[k]=o[k]; });
   if(ST.tools&&typeof ST.tools==="object"&&typeof LT_CATS!=="undefined"){ const ok=new Set(Object.values(LT_CATS).flat()); Object.keys(ST.tools).forEach(k=>{ if(!ok.has(k)) delete ST.tools[k]; }); }
   if(!Array.isArray(ST.mine)) ST.mine=[]; if(!Array.isArray(ST.off)) ST.off=[]; ST.draft=null; }
 $("stExp").onclick=async()=>{ const o={version:2}; Object.keys(ST).forEach(k=>{ if(!STSKIP.includes(k)) o[k]=ST[k]; }); const code=enc(o); $("stCode").textContent=code;
   try{ await navigator.clipboard.writeText(code); $("stCode").insertAdjacentText("afterbegin","✅ Copied! "); }catch(_){ $("stCode").insertAdjacentText("afterbegin","Select and copy this: "); } };
 $("stImpBtn").onclick=()=>$("stImpBox").classList.toggle("hidden");
 $("stImpGo").onclick=()=>{ try{ adopt(dec($("stImp").value)); save(); applyLook(); syncBoxes(); rebuild(); $("stCode").textContent="✅ Settings applied."; $("stImpBox").classList.add("hidden"); }catch(_){ $("stCode").textContent="⚠️ That code didn't work. Copy the whole STUDYARCADE-… line."; } };
 // ----- account sync (db) -----
 (async()=>{ try{
   if(!window.claude||!claude.use){ syncMsg("📱 Saved on this device (account sync not available here)."); return; }
   const tm=setTimeout(()=>syncMsg("📱 Saved on this device (couldn't reach your account)."),10000);
   const [db,user]=await Promise.all([claude.use("db"),claude.use("user")]);
   if(!db||!user){ clearTimeout(tm); syncMsg("📱 Saved on this device. Sign in to Claude to sync across devices."); return; }
   const id=await user.id(); const ref=db.collection("data/users/"+id).doc("arcadeSettings");
   const snap=await ref.get(); clearTimeout(tm);
   if(snap.exists){ const r=snap.data(); if((r.updated||0)>(ST.updated||0)){ adopt(Object.assign({},r,{version:2})); ST.updated=r.updated; try{localStorage.setItem(SK,JSON.stringify(pack()));}catch(_){} applyLook(); syncBoxes(); rebuild(); } }
   CLOUD=ref;
   if(!snap.exists||(ST.updated||0)>((snap.data()||{}).updated||0)){ if(snap.exists||!snap.metadata||!snap.metadata.fromCache) await ref.set(pack()); }
   syncMsg("☁️ Synced to your Claude account: your themes and settings follow you to any device.");
 }catch(e){ syncMsg("📱 Saved on this device (account sync unavailable)."); } })();
})();
'''
