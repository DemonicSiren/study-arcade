# 📖 read_ext: reading, listening, language and big-picture Learning Tools, plus ☆ save / 📝 sticky notes.
# Add-on module for build_final.py (see the add-on contract there). Content tools hide quietly when their data is missing.
import json, os, glob

TOOLS = {
 "visual": [
   ("syllables", "🔤 Syllables & word parts", "Glossary pop-ups and 🔤 Terms show how to say a word, its parts, and a slow 🔊", None),
   ("gradient", "🌈 Line color guide", "Each line of notes and questions fades into a color, so your eyes find the next line", None),
   ("declutter", "🧹 Declutter", "Hides extra chips, header stats and decoration; one calm panel color", None),
   ("mask", "🎭 Reading mask", "Dims the whole screen except a window that follows your finger or mouse", [("", "Off"), ("1", "1 line"), ("3", "3 lines")]),
   ("describe", "🖼️ Picture descriptions", "Shows what each 🖼️ slide picture shows, in words, with a 🔊 button", None),
 ],
 "audio": [
   ("follow", "✨ Follow along", "Read-aloud highlights each word (or sentence) as it is spoken", None),
   ("replay", "⏸️ Sentence pauses & replay", "Read-aloud pauses between sentences; ⟲ repeats the last sentence", [("", "Off"), ("0.5", "Short pause"), ("1", "Long pause")]),
   ("transcripts", "📄 Video key points", "A short key-points list for the videos that go with a note section", None),
   ("listen", "🎧 Listen mode", "A 🎧 button on each chapter reads all its sections in order, like a podcast", None),
 ],
 "focus": [
   ("onepage", "🃏 One card at a time", "Nurse Challenge, NCLEX topics, traps and memory hacks show one card with ← → buttons", None),
 ],
 "memory": [
   ("pretest", "🎲 Guess first", "Opening a note section starts with 3 quick guess questions (no score saved)", None),
   ("whyprompt", "🤔 Why? prompts", "Tap-to-reveal 🤔 Why? questions under key facts", None),
 ],
 "language": [
   ("preview", "📖 Words to know", "Each note section starts with its key words and plain meanings", None),
   ("simpler", "🗣️ Say it simpler", "A button swaps a note section (or a practice question) for a plain-words version", None),
 ],
 "structure": [
   ("bigpicture", "🎯 The point first", "Each note section opens with its main idea in one line", None),
   ("mustknow", "✅ Must-know only", "Hides nice-to-know details; a chip shows how many are hidden", None),
   ("patterns", "🔁 Rule cards", "\"If you see X → think Y\" cards at the end of each section and in 💡 Memory Hacks", None),
   ("talkthru", "💬 Diagrams in words", "A sentence version under each table, flow chart and 🖼️ box", None),
   ("mindmap", "🗺️ Mind maps", "A 🗺️ Map button on each chapter in Study Notes; tap to expand, tap a leaf to jump", None),
   ("sources", "📍 Show sources", "Small chips show where each fact came from (slide, teacher question, lecture)", None),
 ],
}

PLAN_CARD = ('  <div class="card" id="rdSaved"><div class="big">⭐ My saved</div>'
             '<p class="muted" style="margin:4px 0">Tap ☆ on any note section or question to keep it here.</p>'
             '<div id="rdSavedBody"></div><div id="rdSavedArea"></div></div>\n')


def _terms(work):
    """syl / parts / hl from the glossary files (terms_ext.py does not pass them into TERMS)."""
    td = os.environ.get('TDIR', os.path.join(work, 'terms'))
    out = {}
    files = [os.path.join(td, 'glossary.json')] + sorted(glob.glob(os.path.join(td, 'G*.json'))) + \
        [os.path.join(td, f + '.json') for f in ('NA', 'NB', 'NP', 'SN')]
    for p in files:
        if not os.path.exists(p): continue
        try:
            d = json.load(open(p, encoding='utf-8'))
        except Exception:
            continue
        L = d.get('terms', []) if isinstance(d, dict) else d
        for t in L if isinstance(L, list) else []:
            if not isinstance(t, dict): continue
            name = (t.get('t') or t.get('term') or '').strip()
            if not name: continue
            e = {}
            if isinstance(t.get('syl'), str) and t['syl'].strip(): e['s'] = t['syl'].strip()
            if isinstance(t.get('parts'), list):
                pp = [[str(x[0]), str(x[1])] for x in t['parts'] if isinstance(x, (list, tuple)) and len(x) >= 2]
                if pp: e['p'] = pp
            if isinstance(t.get('hl'), str) and t['hl'].strip(): e['h'] = t['hl'].strip()
            if e and name.lower() not in out: out[name.lower()] = e
    return out


def data(ctx):
    prof = ctx.get('profile') or {}
    lr = prof.get('learner') or {}
    j = lambda v: json.dumps(v, ensure_ascii=False).replace('</', '<\\/')
    return ('const RD_SYL=' + j(_terms(ctx.get('work') or '')) + ';\nconst RD_ADHD=' + j(bool(lr.get('adhd_friendly')))
            + ';\nconst RD_HOME=' + j(lr.get('home_language') or '') + ';\n')


CSS = r'''
/* ===== read_ext ===== */
body{--rdgA:#5aaeff;--rdgB:#ff7a8a}body.light{--rdgA:#1557c0;--rdgB:#b3261e}body.cb{--rdgA:#56b4e9;--rdgB:#e69f00}body.light.cb{--rdgA:#0b5fa5;--rdgB:#9a5b00}
.rdstar{display:inline-flex;align-items:center;justify-content:center;color:var(--ink);font-size:1.15rem;min-width:44px;min-height:44px;margin:-10px -6px -10px 4px;cursor:pointer;float:right;line-height:1}
.rdstar::before{content:"☆"}.rdstar.on::before{content:"★";color:var(--accent)}
.rdsticky{display:block;clear:both;font-size:.85rem;font-weight:400;margin:6px 0 0;padding:4px 8px;border-left:3px solid var(--accent);background:color-mix(in srgb,var(--accent) 10%,transparent);border-radius:6px;white-space:pre-wrap}
.rdsticky::before{content:"📝 " attr(data-t)}
.rdtop>div:empty,.rdbot>div:empty{display:none}
.rdbar{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.rdbtn{min-height:44px;border-radius:999px;border:1px solid var(--accent);background:none;color:var(--ink);padding:6px 12px;font-size:.88rem;cursor:pointer}
.rdbtn.on{background:var(--accent);color:#1a1300}
.rdbig{background:color-mix(in srgb,var(--accent) 18%,transparent);border-left:5px solid var(--accent);padding:8px 10px;border-radius:8px;margin:6px 0;font-weight:600}
.rdbox{background:var(--panel2);border:1px solid #ffffff1f;border-radius:10px;padding:8px 12px;margin:8px 0}
.rdbox ul{margin:4px 0;padding-left:20px}
.rdcards{display:grid;gap:6px;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));margin-top:6px}
.rdcard{background:var(--panel);border-radius:8px;padding:8px 10px;border-left:4px solid var(--accent)}
.rdcard b{display:block}
.rdtalk,.rddesc{font-size:.92rem;margin:4px 0 10px;padding:6px 10px;border-left:3px dashed var(--muted);border-radius:4px}
.rddesc .rdbtn{min-height:44px;padding:4px 10px;margin-left:6px}
.rdsrc{display:inline-block;font-size:.72rem;border:1px solid var(--muted);border-radius:999px;padding:0 7px;margin-left:6px;color:var(--muted);vertical-align:middle;white-space:nowrap}
.rdwhy{display:block;margin:4px 0}
.rdwhya{display:block;margin:4px 0 0 8px;padding:4px 8px;border-left:3px solid var(--accent)}
.rdnice{min-height:44px}
details.note.rd-pt>:not(summary):not(.rdtop),details.note.rd-pt .rdtop>:not(.rd-s-pt){display:none!important}
.rdpt{background:var(--panel2);border:2px solid var(--accent);border-radius:12px;padding:10px 12px;margin:8px 0}
.rdptq{margin:6px 0;font-weight:600}
.rdpto{display:block;width:100%;text-align:left;margin:6px 0;min-height:44px}
.rdpto.rdok{border-color:var(--good)!important;background:color-mix(in srgb,var(--good) 22%,transparent)}
.rdpto.rdno{border-color:var(--bad)!important;background:color-mix(in srgb,var(--bad) 18%,transparent)}
.rdpto.rdok::before{content:"✓ ";font-weight:900}.rdpto.rdno::before{content:"✗ ";font-weight:900}
body.t-mustknow details.note:not(.rd-shownice) .nice{display:none!important}
.rdw.rds-on{background:color-mix(in srgb,var(--accent) 16%,transparent)}
.rdw.rdw-on{background:var(--accent);color:#1a1300;border-radius:3px}
span.gw{color:color-mix(in srgb,var(--rdgA) calc(var(--gp,0)*90%),var(--ink))}
span.gw.gwB{color:color-mix(in srgb,var(--rdgB) calc(var(--gp,0)*90%),var(--ink))}
#rdMask{position:fixed;left:0;right:0;top:40vh;height:2.2em;pointer-events:none;z-index:78;box-shadow:0 0 0 100vmax rgba(0,0,0,.55);border-top:2px solid var(--accent);border-bottom:2px solid var(--accent)}
body.t-mask-3 #rdMask{height:5.4em}
body.light #rdMask{box-shadow:0 0 0 100vmax rgba(0,0,0,.42)}
body.t-declutter header .stats{display:none!important}
body.t-declutter .chip.chT,body.t-declutter .chip.chR,body.t-declutter .chip.chD,body.t-declutter .chip.chC,body.t-declutter .chip.chSN,body.t-declutter .card>.row .chip[style]{display:none!important}
body.t-declutter .pic{border:0!important;box-shadow:none!important}
body.t-declutter,html:has(body.t-declutter){background-image:none!important}
body.t-declutter .card,body.t-declutter details.note,body.t-declutter .hack,body.t-declutter .term,body.t-declutter .pic,body.t-declutter .tadd,body.t-declutter .rdbox{background:var(--panel)!important;box-shadow:none!important;background-image:none!important}
body.t-declutter .gby,body.t-declutter .dis{display:none!important}
.rd-oph{display:none!important}
.rdop{display:flex;gap:12px;align-items:center;justify-content:center;margin:8px 0}
.rdop span{min-width:64px;text-align:center;font-weight:700}
#hacks:not(.rd-rv) .rdx-hackrules{display:none}#hacks.rd-rv>.card:not(.rdx-hackrules){display:none!important}
.rdmapb{margin-left:8px;vertical-align:middle;font-size:.85rem}
.rdmap{overflow:auto;-webkit-overflow-scrolling:touch}
.rdmap svg{display:block}
.mmn{cursor:pointer}.mmn rect{fill:var(--panel2);stroke:var(--accent);stroke-width:1.5}
.mmn.leaf rect{stroke-dasharray:5 3}.mmn.jump rect{fill:color-mix(in srgb,var(--accent) 18%,var(--panel2))}
.mmn text{fill:var(--ink);font-size:13px;font-family:inherit}.mmn:focus{outline:none}.mmn:focus-visible rect{stroke-width:3.5}
.mme{fill:none;stroke:var(--muted);stroke-width:1.5}
details.note.rd-jump{outline:3px solid var(--accent);outline-offset:2px}
#rdPlayer{position:fixed;top:8px;left:50%;transform:translateX(-50%);z-index:90;display:flex;gap:4px;align-items:center;background:var(--panel);border:2px solid var(--accent);border-radius:999px;padding:3px 8px;max-width:96vw;box-shadow:0 6px 20px #0008}
#rdPlayer .rdnow{font-size:.85rem;max-width:52vw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#rdPlayer button{min-width:44px;min-height:44px;border:0;background:none;color:var(--ink);font-size:1.1rem;cursor:pointer;border-radius:999px}
.rdsyl{margin-top:6px;font-size:.92rem}.rdsyl .rdsy{font-weight:700;letter-spacing:.03em}
.rdparts{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}.rdparts span{border:1px solid var(--muted);border-radius:8px;padding:1px 7px;font-size:.85rem}
.rdhl{margin-top:4px;font-size:.92rem;font-style:italic}
.rdqbar{display:inline-flex;gap:4px;align-items:center}.rdqbar button{min-width:44px;min-height:44px}
.rdqstar{background:none;border:0;font-size:1.2rem;color:var(--ink);cursor:pointer}.rdqstar.on{color:var(--accent)}
#notes.rd-savedonly details.note[data-nx]:not(.rd-saved){display:none}
.rdsl{display:flex;align-items:center;gap:6px;margin:4px 0}.rdsl .rdbtn{flex:1;text-align:left}
.rded textarea{width:100%;min-height:70px;border-radius:8px;border:1px solid var(--muted);background:var(--bg);color:var(--ink);font:inherit;padding:8px;box-sizing:border-box}
body.light .rdbox,body.light .rdpt{border-color:#d6d4e2}body.light #rdPlayer{box-shadow:0 6px 20px #0003}
body.light .rdcard{background:#fff}
@media (max-width:520px){.rdcards{grid-template-columns:1fr}}
'''

JS = r'''
(()=>{
 const LT=window.__lt, H=window.__hl; if(!LT||!LT.on||!H) return;
 const on=k=>LT.on(k), T=()=>LT.T();
 const $$=(s,r)=>[...(r||document).querySelectorAll(s)];
 const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[m]));
 const SS=window.speechSynthesis, SU=window.SpeechSynthesisUtterance, canSpeak=!!(SS&&SU&&SS.speak);
 const NXD=typeof NX!=="undefined"?NX:{}, CXD=typeof CX!=="undefined"?CX:{}, SYL=typeof RD_SYL!=="undefined"?RD_SYL:{};
 const nx=d=>NXD[d.dataset.nx]||{};
 const NOTES=()=>$$("#notes details.note[data-nx]");
 const norm=s=>String(s||"").replace(/<[^>]+>/g,"").replace(/^\s*\d+\.\s*/,"").replace(/\[sample\]/ig,"").replace(/[^\p{L}\p{N} ]+/gu," ").replace(/\s+/g," ").trim().toLowerCase();
 const mix=a=>{ a=a.slice(); for(let i=a.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; } return a; };
 const el=(tag,cls,html)=>{ const e=document.createElement(tag); if(cls) e.className=cls; if(html!=null) e.innerHTML=html; return e; };
 const rdJ=(k,d)=>{ try{ const v=JSON.parse(localStorage.getItem(k)||"null"); return v&&typeof v==="object"&&!Array.isArray(v)?v:d; }catch(_){ return d; } };
 const wrJ=(k,v)=>{ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(_){} };
 const qid=q=>q&&(q.id||(typeof qkey==="function"?qkey(q):String(q.q||"").replace(/<[^>]+>/g,"").slice(0,140)));
 let busy=0;

 // ================= saved (ppxSaved: {notes:[], q:[]}, other keys kept) + sticky notes (ppxNotes) =================
 function saved(){ const o=rdJ("ppxSaved",{}); if(!Array.isArray(o.notes)) o.notes=[]; if(!Array.isArray(o.q)) o.q=[]; return o; }
 function toggleSaved(kind,id){ const o=saved(), L=o[kind], i=L.indexOf(id); if(i>=0) L.splice(i,1); else L.push(id); wrJ("ppxSaved",o); savedCard(); return i<0; }
 const stickies=()=>rdJ("ppxNotes",{});

 // ================= note skeleton (always: ☆, 📝, slots) =================
 const TOP=["pt","bar","ed","big","prev"], BOT=["why","rules","vo","nice"];
 function skel(d){ if(d.querySelector(":scope > .rdtop")) return; const s=d.querySelector("summary"); if(!s) return;
   if(!d.dataset.rdt){ d.dataset.rdt=norm(s.textContent); d.dataset.rdtitle=s.textContent.replace(/^\s*\d+\.\s*/,"").trim(); }
   const st=el("span","rdstar"); st.setAttribute("aria-hidden","true"); st.title="Save this section"; s.appendChild(st);
   const sk=el("div","rdsticky"); sk.hidden=true; s.appendChild(sk);
   const top=el("div","rdtop"); TOP.forEach(k=>top.appendChild(el("div","rd-s-"+k))); s.after(top);
   const bot=el("div","rdbot"); BOT.forEach(k=>bot.appendChild(el("div","rd-s-"+k))); d.appendChild(bot);
   const sv=el("button","rdbtn rdsave","☆ Save"); sv.type="button"; sv.setAttribute("aria-pressed","false"); const nb=el("button","rdbtn rdnb","📝 My note"); nb.type="button"; top.querySelector(".rd-s-bar").append(sv,nb); }
 const slot=(d,k)=>d.querySelector(".rd-s-"+k);
 function markSaved(){ const o=saved(), N=stickies();
   NOTES().forEach(d=>{ const s=o.notes.includes(d.dataset.nx); d.classList.toggle("rd-saved",s); const b=d.querySelector("summary .rdstar"); if(b) b.classList.toggle("on",s); const sb=d.querySelector(".rdsave"); if(sb){ sb.textContent=s?"★ Saved":"☆ Save"; sb.classList.toggle("on",s); sb.setAttribute("aria-pressed",s); }
     const sk=d.querySelector("summary .rdsticky"); if(sk){ const t=N[d.dataset.nx]||""; sk.hidden=!t; sk.dataset.t=t; } }); }
 function editNote(d){ const s=slot(d,"ed"); if(s.firstChild){ s.innerHTML=""; return; } const t=stickies()[d.dataset.nx]||"";
   s.innerHTML=`<div class="rded rdbox"><textarea aria-label="My note for this section" placeholder="Your own note: a memory trick, a question for class…">${esc(t)}</textarea><div class="rdbar"><button class="rdbtn on" data-a="save">💾 Save note</button>${t?'<button class="rdbtn" data-a="del">🗑️ Delete note</button>':""}<button class="rdbtn" data-a="x">Cancel</button></div></div>`;
   const ta=s.querySelector("textarea"); ta.addEventListener("keydown",e=>e.stopPropagation()); ta.focus();
   s.querySelector(".rdbar").onclick=e=>{ const b=e.target.closest("button"); if(!b) return; const N=stickies();
     if(b.dataset.a==="save"){ const v=ta.value.trim(); if(v) N[d.dataset.nx]=v.slice(0,2000); else delete N[d.dataset.nx]; wrJ("ppxNotes",N); LT.toast("📝 Note saved",1800); }
     if(b.dataset.a==="del"){ delete N[d.dataset.nx]; wrJ("ppxNotes",N); }
     s.innerHTML=""; markSaved(); }; }

 // ================= per-note content tools =================
 function bodyEls(d){ return [...d.children].filter(x=>x.tagName!=="SUMMARY"&&!x.matches(".rdtop,.rdbot,.rdb,.rd-simple")); }
 function setSlot(d,k,want,html){ const s=slot(d,k); if(!s) return; const has=s.dataset.v||""; const v=want?html:""; if(has===v) return; s.dataset.v=v; s.innerHTML=v; }
 function simpleSwap(d,toSimple){ const orig=d.querySelector(":scope > .rd-orig");
   if(toSimple&&!orig){ const o=el("div","rd-orig"); o.hidden=true; const B=bodyEls(d); B[0]?B[0].before(o):d.querySelector(".rdbot").before(o); B.forEach(x=>o.appendChild(x)); const sm=el("div","rd-simple",nx(d).simple); o.after(sm); }
   else if(!toSimple&&orig){ const sm=d.querySelector(":scope > .rd-simple"); if(sm) sm.remove(); [...orig.childNodes].forEach(x=>orig.before(x)); orig.remove(); }
   const b=d.querySelector(".rdsimp"); if(b){ b.textContent=toSimple?"↩ Original wording":"🗣️ Say it simpler"; b.classList.toggle("on",toSimple); } }
 function visuals(d){ return $$("table,.pic,li,p",d).filter(e=>!e.closest(".rdtop,.rdbot,.rd-simple,.rdx")&&(e.matches("table,.pic")||(!e.closest("table,.pic")&&!e.querySelector("li,p")&&(e.textContent.match(/→/g)||[]).length>=2))); }
 function noteDecor(d){ skel(d); const X=nx(d);
   setSlot(d,"big",on("bigpicture")&&X.big,`<div class="rdbig">🎯 <b>The point:</b> ${esc(X.big)}</div>`);
   const W=Array.isArray(X.words)?X.words.filter(w=>Array.isArray(w)&&w[0]):[];
   setSlot(d,"prev",on("preview")&&W.length,`<div class="rdbox">📖 <b>Words to know</b><ul>${W.map(w=>`<li><b>${esc(w[0])}</b>: ${esc(w[1]||"")}</li>`).join("")}</ul></div>`);
   const R=Array.isArray(X.rules)?X.rules.filter(r=>typeof r==="string"&&r):[];
   setSlot(d,"rules",on("patterns")&&R.length,`<div class="rdbox">🔁 <b>Rule cards</b><div class="rdcards">${R.map(rcard).join("")}</div></div>`);
   const V=Array.isArray(X.vo)?X.vo.filter(Boolean):[];
   setSlot(d,"vo",on("transcripts")&&V.length,`<details class="rdbox"><summary>📄 <b>Video key points</b> (${V.length})</summary><ul>${V.map(v=>`<li>${esc(v)}</li>`).join("")}</ul></details>`);
   const nn=$$(".nice",d).filter(x=>!x.closest(".rd-simple")).length;
   setSlot(d,"nice",on("mustknow")&&nn,`<button class="rdbtn rdnice" type="button">${d.classList.contains("rd-shownice")?"Hide extra details":`+${nn} extra detail${nn>1?"s":""} hidden`}</button>`);
   if(!on("mustknow")) d.classList.remove("rd-shownice");
   // simpler (notes)
   const bar=slot(d,"bar"); let sb=bar.querySelector(".rdsimp");
   if(on("simpler")&&X.simple){ if(!sb){ sb=el("button","rdbtn rdsimp","🗣️ Say it simpler"); sb.type="button"; bar.appendChild(sb); } }
   else { if(d.querySelector(":scope > .rd-orig")) simpleSwap(d,false); if(sb) sb.remove(); }
   // talk-through
   d.querySelectorAll(".rdx-talk").forEach(x=>{ if(!on("talkthru")) x.remove(); });
   const TK=Array.isArray(X.talk)?X.talk.filter(Boolean):[];
   if(on("talkthru")&&TK.length&&!d.querySelector(".rdx-talk")){ visuals(d).slice(0,TK.length).forEach((v,i)=>{ const t=el("div","rdx rdx-talk rdtalk",`💬 <b>In words:</b> ${esc(TK[i])}`); if(v.matches("li,p")) v.appendChild(t); else v.after(t); }); }
   // why prompts
   const WY=Array.isArray(X.why)?X.why.filter(w=>Array.isArray(w)&&w[0]&&w[1]):[];
   d.querySelectorAll(".rdx-why").forEach(x=>{ if(!on("whyprompt")) x.remove(); });
   if(!on("whyprompt")||!WY.length) setSlot(d,"why",false,"");
   else if(!d.querySelector(".rdx-why")&&!slot(d,"why").dataset.v){ const left=[];
     const cand=$$("li,p",d).filter(e=>!e.closest(".rdtop,.rdbot,.rdx,.rd-orig[hidden] .rd-none"));
     WY.forEach(([f,w])=>{ const k=norm(f); const hit=k.length>3&&cand.find(e=>norm(e.textContent).includes(k));
       if(hit) hit.appendChild(el("span","rdx rdx-why rdwhy",whyHtml(w))); else left.push([f,w]); });
     if(left.length) setSlot(d,"why",true,`<div class="rdbox">🤔 <b>Why is that?</b><ul>${left.map(([f,w])=>`<li>${esc(f)}<span class="rdwhy">${whyHtml(w)}</span></li>`).join("")}</ul></div>`); }
 }
 const whyHtml=w=>`<button class="rdbtn rdwhyb" type="button" aria-expanded="false">🤔 Why?</button><span class="rdwhya" hidden>${esc(w)}</span>`;
 function rcard(r){ const i=r.indexOf("→"); return i>0?`<div class="rdcard"><span>${esc(r.slice(0,i).trim())}</span><b>→ ${esc(r.slice(i+1).trim())}</b></div>`:`<div class="rdcard">${esc(r)}</div>`; }

 // ================= page-wide content tools =================
 function describe(){ $$(".rdx-desc").forEach(x=>{ if(!on("describe")) x.remove(); }); if(!on("describe")) return;
   $$(".pic[data-desc]").forEach(p=>{ const t=(p.dataset.desc||"").trim(); if(!t||(p.nextElementSibling&&p.nextElementSibling.classList.contains("rdx-desc"))) return;
     const b=el("div","rdx rdx-desc rddesc",`🖼️ <b>What the picture shows:</b> ${esc(t)} <button class="rdbtn rdsay" type="button" aria-label="Read the description">🔊</button>`); b.querySelector("button").dataset.say=t; p.after(b); }); }
 const srcLab=s=>{ s=String(s).trim(); let m; if((m=s.match(/^S(\d+)$/i))) return "Slide "+m[1]; if((m=s.match(/^T(\d+)$/i))) return "Teacher Q "+m[1]; if((m=s.match(/^L(\d+)\s*(.*)$/i))) return "Lecture "+m[1]+(m[2]?" · "+m[2]:""); return s; };
 function sources(){ $$(".rdx-src").forEach(x=>{ if(!on("sources")) x.remove(); }); if(!on("sources")) return;
   $$("[data-src]").forEach(e=>{ if(e.closest("#settings")||e.querySelector(":scope > .rdx-src")) return; const s=el("span","rdx rdx-src rdsrc","📍 "+esc(srcLab(e.dataset.src))); s.title="Source: "+srcLab(e.dataset.src); e.appendChild(s); }); }
 function termDecor(){ const sy=on("syllables");
   $$("#glPop .ge, #lkPop .term, #tList .term").forEach(t=>{ const nm=t.querySelector("b.tt")||t.querySelector("b"); if(!nm) return; const E=SYL[nm.textContent.trim().toLowerCase()]||{};
     const want=(sy&&(E.s||E.p)?"s":"")+(E.h?"h":""); if((t.dataset.rdsyl||"")===want) return; t.dataset.rdsyl=want; t.querySelectorAll(".rdsyl").forEach(x=>x.remove()); if(!want) return;
     const box=el("div","rdsyl"); let h="";
     if(want.includes("s")){ h+=(E.s?`🗣️ <span class="rdsy">${esc(E.s)}</span> `:"")+`<button class="rdbtn rdsay" type="button" aria-label="Say it slowly">🔊</button>`;
       if(E.p) h+=`<div class="rdparts">${E.p.map(p=>`<span><b>${esc(p[0])}</b> = ${esc(p[1])}</span>`).join("")}</div>`; }
     if(E.h) h+=`<div class="rdhl">🌍 ${typeof RD_HOME!=="undefined"&&RD_HOME?esc(RD_HOME)+": ":""}${esc(E.h)}</div>`;
     box.innerHTML=h; const sb=box.querySelector(".rdsay"); if(sb){ sb.dataset.say=nm.textContent.trim(); sb.dataset.rate="0.8"; }
     const def=t.querySelector(".tdef")||t.lastElementChild; (def&&def!==nm?def:t).after(box); }); }

 // ================= speech: follow along + sentence queue + replay =================
 let RUN=null, gen=0, lastSent="";
 const SKIPSEL="button,.rdb,script,style,.k,svg,input,textarea,select,.rd-orig,.rdpt,.rded";
 function unwrapWords(){ const P=new Set(); $$("span.rdw").forEach(s=>{ P.add(s.parentNode); s.replaceWith(...s.childNodes); }); P.forEach(p=>p&&p.normalize&&p.normalize()); }
 function hl(cls,L){ $$("span."+cls).forEach(s=>s.classList.remove(cls)); (L||[]).forEach(s=>s&&s.classList.add(cls)); }
 function endRun(){ if(RUN&&RUN.btn) RUN.btn.classList.remove("on"); RUN=null; hl("rdw-on"); hl("rds-on"); unwrapWords(); }
 function stopRead(){ gen++; endRun(); if(canSpeak) try{ SS.cancel(); }catch(_){} }
 function collect(parts,wrap){ const sents=[]; let cur=null;
   const end=()=>{ if(cur&&cur.words.length) sents.push(cur); cur=null; };
   const add=(t,s)=>{ if(!cur) cur={pre:"",words:[]}; cur.words.push({t,s}); if(/[.!?]["')\]]*$/.test(t)&&cur.words.length>2) end(); };
   parts.forEach(({el:root,prefix})=>{ if(!root) return; end(); cur={pre:prefix||"",words:[]}; let blk=null;
     const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p||!/\S/.test(n.nodeValue)) return 2; const sk=p.closest(SKIPSEL); if(sk&&sk!==root&&root.contains(sk)) return 2; return p.getClientRects().length?1:2; }});
     const N=[]; while(w.nextNode()) N.push(w.currentNode);
     N.forEach(n=>{ const b=n.parentElement.closest("li,p,td,th,summary,h1,h2,h3,h4,.q,.opt,div")||root; if(blk&&b!==blk&&cur&&cur.words.length) end(); blk=b;
       const toks=n.nodeValue.split(/(\s+)/);
       if(wrap){ const f=document.createDocumentFragment(); toks.forEach(t=>{ if(!t) return; if(/^\s+$/.test(t)){ f.appendChild(document.createTextNode(t)); return; } const s=el("span","rdw"); s.textContent=t; f.appendChild(s); add(t,s); }); n.parentNode.replaceChild(f,n); }
       else toks.forEach(t=>{ if(t&&!/^\s+$/.test(t)) add(t,null); }); }); });
   end(); return sents; }
 const textSents=t=>String(t).replace(/\s+/g," ").split(/(?<=[.!?])\s+/).map(x=>({pre:"",words:x.split(" ").filter(Boolean).map(t=>({t,s:null}))})).filter(s=>s.words.length);
 function sentText(s){ let txt=s.pre?s.pre+" ":""; s.words.forEach(w=>{ const c=w.t.replace(/[\p{Extended_Pictographic}️‍]/gu,""); w.a=txt.length; txt+=c; w.b=txt.length; txt+=" "; }); return txt.replace(/\s+/g," ").trim(); }
 function utter(txt,rate){ const u=new SU(txt); u.rate=rate||+(T().rate||1); return u; }
 function runSents(sents,btn,opts){ opts=opts||{};
   if(!canSpeak){ LT.toast("🔇 Read-aloud isn't supported in this browser.",4000); return; }
   const my=++gen; RUN={btn,sents,i:0}; if(btn) btn.classList.add("on"); const gap=(+T().replay||0)*1000;
   const next=()=>{ if(my!==gen||!RUN) return; const r=RUN; if(r.i>=r.sents.length){ endRun(); opts.onDone&&opts.onDone(); return; }
     const s=r.sents[r.i], txt=sentText(s); if(!txt){ r.i++; next(); return; } lastSent=txt;
     const u=utter(txt); let fin=false; const done=()=>{ if(fin||my!==gen) return; fin=true; hl("rdw-on"); r.i++; setTimeout(next,gap); };
     u.onstart=()=>{ if(my===gen) hl("rds-on",s.words.map(w=>w.s)); };
     u.onboundary=e=>{ if(my!==gen||(e.name&&e.name!=="word")) return; const w=s.words.filter(w=>w.a<=e.charIndex).pop(); hl("rdw-on",w?[w.s]:[]); };
     u.onend=done; u.onerror=done; try{ SS.speak(u); }catch(_){ endRun(); } };
   next(); }
 function noteParts(d){ return [{el:d.querySelector("summary")}].concat([...d.children].filter(x=>x.tagName!=="SUMMARY"&&!x.matches(".rdb")).map(x=>({el:x}))); }
 function readParts(parts,btn,opts){ stopRead(); if(!canSpeak){ runSents([],btn,opts); return; } runSents(collect(parts,on("follow")),btn,opts); }
 // 🔊 buttons from the core: take over when follow or replay is on
 document.addEventListener("click",e=>{ const b=e.target.closest(".rdb"); if(!b||b.classList.contains("rdmine")||!(on("follow")||on("replay"))) return;
   e.stopPropagation(); e.preventDefault(); if(RUN&&RUN.btn===b){ stopRead(); return; }
   const q=b.previousElementSibling;
   if(q&&q.classList.contains("q")){ const card=q.parentElement; readParts([{el:q}].concat($$("#opts .opt",card).map((o,i)=>({el:o,prefix:"Option "+(i+1)+"."}))),b); return; }
   const d=b.closest("details"); if(d) readParts(noteParts(d),b); },true);
 const _say=LT.say; LT.say=function(text,btn){ if(canSpeak&&(on("follow")||on("replay"))&&typeof text==="string"){ if(RUN&&btn&&RUN.btn===btn){ stopRead(); return; } stopRead(); return runSents(textSents(text),btn||null); } return _say.apply(this,arguments); };
 function replayBtns(){ const want=on("replay")&&canSpeak;
   $$(".rdrep").forEach(x=>{ if(!want||!(x.previousElementSibling&&x.previousElementSibling.matches(".rdb:not(.rdmine)"))) x.remove(); });
   if(want) $$(".rdb:not(.rdmine)").forEach(b=>{ if(b.nextElementSibling&&b.nextElementSibling.classList.contains("rdrep")) return; const r=el("button","rdb rdmine rdrep","⟲"); r.type="button"; r.title="Repeat the last sentence"; r.setAttribute("aria-label","Repeat the last sentence"); b.after(r); }); }

 // ================= 🎧 listen mode =================
 let POD=null;
 function podDraw(){ let p=document.getElementById("rdPlayer"); if(!POD){ if(p) p.remove(); return; }
   if(!p){ p=el("div",""); p.id="rdPlayer"; p.setAttribute("role","region"); p.setAttribute("aria-label","Listen mode player");
     p.innerHTML='<span aria-hidden="true">🎧</span><span class="rdnow" aria-live="polite"></span><button data-a="pp" aria-label="Pause or play">⏸️</button><button data-a="sk" aria-label="Skip to next section">⏭️</button><button data-a="st" aria-label="Stop listening">⏹️</button>';
     document.body.appendChild(p); p.onclick=e=>{ const b=e.target.closest("button"); if(!b||!POD) return;
       if(b.dataset.a==="st") podStop(); else if(b.dataset.a==="sk") podPlay(POD.list,POD.i+1);
       else if(POD.paused){ POD.paused=false; if(RUN){ try{ SS.resume(); }catch(_){} } else podPlay(POD.list,POD.i); podDraw(); }
       else { POD.paused=true; try{ SS.pause(); }catch(_){} podDraw(); } }; }
   const d=POD.list[POD.i]; p.querySelector(".rdnow").textContent="Now reading: "+(d?d.dataset.rdtitle||"":"");
   p.querySelector('[data-a="pp"]').textContent=POD.paused?"▶️":"⏸️"; }
 function podPlay(list,i){ const d=list[i]; if(!d){ podStop(); LT.toast("🎧 Chapter finished. Nice listening!",3000); return; }
   POD={list,i,paused:false}; try{ SS.resume(); }catch(_){} d.dataset.rdpt="1"; d.open=true; d.scrollIntoView({block:"start"}); podDraw();
   readParts(noteParts(d),null,{onDone:()=>{ if(POD&&POD.list===list&&POD.i===i) podPlay(list,i+1); }}); }
 function podStop(){ POD=null; stopRead(); podDraw(); }
 function podChapter(c){ const L=NOTES().filter(d=>d.dataset.nx.split(":")[0]===String(c)); if(L.length) podPlay(L,0); }
 function listenBtns(){ const want=on("listen")&&canSpeak; $$("#notes h2.chh").forEach(h=>{ const c=(h.id||"").replace(/^nch/,""); let b=h.querySelector(".rdlisten");
     if(want&&c&&NOTES().some(d=>d.dataset.nx.split(":")[0]===c)){ if(!b){ b=el("button","rdbtn rdlisten rdmapb","🎧 Listen"); b.type="button"; b.dataset.c=c; h.appendChild(b); } } else if(b) b.remove(); });
   if(!on("listen")&&POD) podStop(); }

 // ================= 🗺️ mind map =================
 function mapBtns(){ $$("#notes h2.chh").forEach(h=>{ const c=(h.id||"").replace(/^nch/,""); let b=h.querySelector(".rdmapbtn"); const m=CXD[c]&&CXD[c].map;
   if(on("mindmap")&&m&&m.label){ if(!b){ b=el("button","rdbtn rdmapb rdmapbtn","🗺️ Map"); b.type="button"; b.dataset.c=c; b.setAttribute("aria-expanded","false"); h.appendChild(b); } }
   else { if(b) b.remove(); const p=document.getElementById("rdMap"+c); if(p) p.remove(); } }); }
 const wrapLab=(s,n,lines)=>{ const w=String(s).split(/\s+/); const out=[""]; w.forEach(x=>{ const l=out[out.length-1]; if(!l) out[out.length-1]=x; else if((l+" "+x).length<=n) out[out.length-1]=l+" "+x; else out.push(x); });
   const r=out.slice(0,lines); if(out.length>lines) r[lines-1]=r[lines-1].slice(0,n-1)+"…"; return r.map(x=>x.length>n?x.slice(0,n-1)+"…":x); };
 function mapDraw(p){ const c=p.dataset.c, root=CXD[c].map, open=p._open||(p._open=new Set(["0"])); const wide=(p.clientWidth||innerWidth)>=600;
   const N=[]; let leaf=0, maxD=0;
   const walk=(n,path,depth,pnote)=>{ const kids=Array.isArray(n.kids)?n.kids.filter(k=>k&&k.label):[]; const o={n,path,depth,note:n.note||pnote,kids:kids.length,open:open.has(path)}; N.push(o); maxD=Math.max(maxD,depth);
     if(kids.length&&o.open){ const ch=kids.map((k,i)=>walk(k,path+"."+i,depth+1,n.note||pnote)); o.ch=ch; o.pos=(ch[0].pos+ch[ch.length-1].pos)/2; } else o.pos=leaf++; return o; };
   walk(root,"0",0,null);
   const g=wide?{w:190,h:34,cw:220,rh:46,L:1}:{w:118,h:50,cw:128,rh:86,L:2}; const n=wide?24:15;
   const X=o=>wide?10+o.depth*g.cw:10+o.pos*g.cw, Y=o=>wide?10+o.pos*g.rh:10+o.depth*g.rh;
   const W=wide?(maxD+1)*g.cw+20:leaf*g.cw+20, Hh=wide?leaf*g.rh+20:(maxD+1)*g.rh+20;
   let s=`<svg width="${W}" height="${Hh}" viewBox="0 0 ${W} ${Hh}" role="tree" aria-label="Mind map of ${esc(root.label)}">`;
   N.forEach(o=>(o.ch||[]).forEach(k=>{ const x1=wide?X(o)+g.w:X(o)+g.w/2, y1=wide?Y(o)+g.h/2:Y(o)+g.h, x2=wide?X(k):X(k)+g.w/2, y2=wide?Y(k)+g.h/2:Y(k);
     s+=wide?`<path class="mme" d="M${x1},${y1} C${(x1+x2)/2},${y1} ${(x1+x2)/2},${y2} ${x2},${y2}"/>`:`<path class="mme" d="M${x1},${y1} C${x1},${(y1+y2)/2} ${x2},${(y1+y2)/2} ${x2},${y2}"/>`; }));
   N.forEach(o=>{ const mark=o.kids?(o.open?"− ":"+ "):""; const L=wrapLab(mark+o.n.label,n,g.L); const lf=!o.kids;
     s+=`<g class="mmn${lf?" leaf":""}${lf&&o.note?" jump":""}" data-p="${o.path}" tabindex="0" role="treeitem" ${o.kids?`aria-expanded="${o.open}"`:""} aria-label="${esc(o.n.label)}${lf&&o.note?", jump to the note":""}"><rect x="${X(o)}" y="${Y(o)}" width="${g.w}" height="${g.h}" rx="9"/>`+
       L.map((t,i)=>`<text x="${X(o)+g.w/2}" y="${Y(o)+g.h/2+(i-(L.length-1)/2)*15+4.5}" text-anchor="middle">${esc(t)}</text>`).join("")+`</g>`; });
   p.querySelector(".rdmapsvg").innerHTML=s+"</svg>"; p._nodes=Object.fromEntries(N.map(o=>[o.path,o])); }
 function jumpNote(title){ const k=norm(title); const d=NOTES().find(x=>x.dataset.rdt===k)||NOTES().find(x=>k&&(x.dataset.rdt||"").includes(k));
   if(!d){ LT.toast("🗺️ That note isn't in this arcade.",2500); return; } d.open=true; d.scrollIntoView({block:"start",behavior:on("calm")?"auto":"smooth"}); d.classList.add("rd-jump"); setTimeout(()=>d.classList.remove("rd-jump"),1600); }
 function mapClick(p,g){ const o=p._nodes&&p._nodes[g.dataset.p]; if(!o) return; if(o.kids){ o.open?p._open.delete(o.path):p._open.add(o.path); mapDraw(p); const f=p.querySelector(`g[data-p="${o.path}"]`); f&&f.focus(); } else if(o.note) jumpNote(o.note); else LT.toast("🗺️ No note linked to this point.",2000); }

 // ================= 🃏 one card at a time =================
 const OP=[{box:"#cpqTopics",item:":scope > .card"},{box:"#ncxTopics",item:":scope > .card"},{box:"#trapList",item:".trapcard"},{box:"#hacks",item:".hack"}];
 const opIdx={};
 function opRun(){ busy++; try{ OP.forEach(c=>{ const box=document.querySelector(c.box); if(!box) return; const all=$$(c.item,box);
     all.forEach(x=>x.classList.remove("rd-oph")); if(c.box==="#hacks") $$("#hacks > .card",box).forEach(x=>x.classList.remove("rd-oph"));
     let nav=document.querySelector(`.rdop[data-for="${c.box}"]`);
     if(!on("onepage")){ if(nav) nav.remove(); return; }
     const vis=all.filter(x=>x.style.display!=="none"); let i=Math.max(0,Math.min(opIdx[c.box]||0,vis.length-1)); opIdx[c.box]=i;
     vis.forEach((x,k)=>x.classList.toggle("rd-oph",k!==i));
     if(c.box==="#hacks") $$("#hacks > .card:not(.rdx-hackrules)",box).forEach(cd=>{ if(cd.querySelector(".hack")&&!cd.contains(vis[i])) cd.classList.add("rd-oph"); });
     if(!nav){ nav=el("div","rdop rdx",'<button class="rdbtn" data-d="-1" aria-label="Previous card">←</button><span aria-live="polite"></span><button class="rdbtn" data-d="1" aria-label="Next card">→</button>'); nav.dataset.for=c.box;
       if(c.box==="#hacks"){ const f=box.querySelector(".rdx-hackf"); f?f.after(nav):box.prepend(nav); } else box.before(nav); }
     nav.querySelector("span").textContent=vis.length?`${i+1} / ${vis.length}`:"0 / 0";
     nav.querySelector('[data-d="-1"]').disabled=i<=0; nav.querySelector('[data-d="1"]').disabled=i>=vis.length-1; }); } finally { busy--; } }
 document.addEventListener("click",e=>{ const b=e.target.closest(".rdop button[data-d]"); if(!b) return; const k=b.closest(".rdop").dataset.for; opIdx[k]=(opIdx[k]||0)+(+b.dataset.d); opRun(); });
 // 🔁 rule cards as a Memory Hacks filter
 function hackRules(){ const box=document.getElementById("hacks"); if(!box) return; const all=[];
   Object.entries(NXD).forEach(([k,x])=>(Array.isArray(x.rules)?x.rules:[]).forEach(r=>{ if(typeof r==="string"&&r) all.push([k.split(":")[0],r]); }));
   let f=box.querySelector(".rdx-hackf"), rb=box.querySelector(".rdx-hackrules");
   if(!on("patterns")||!all.length){ if(f) f.remove(); if(rb) rb.remove(); box.classList.remove("rd-rv"); return; }
   if(f) return; f=el("div","rdx rdx-hackf rdbar",`<button class="rdbtn on" data-v="h" type="button">💡 All hacks</button><button class="rdbtn" data-v="r" type="button">🔁 Rule cards (${all.length})</button>`); box.prepend(f);
   const byC={}; all.forEach(([c,r])=>(byC[c]=byC[c]||[]).push(r));
   rb=el("div","card rdx rdx-hackrules",Object.entries(byC).map(([c,L])=>`<div style="margin:6px 0">${typeof chip==="function"?chip(+c||c):esc(c)}<div class="rdcards">${L.map(rcard).join("")}</div></div>`).join("")); f.after(rb);
   f.onclick=e=>{ const b=e.target.closest("button"); if(!b) return; box.classList.toggle("rd-rv",b.dataset.v==="r"); f.querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b)); }; }

 // ================= 🎲 guess first =================
 let lastSum=null, lastSumT=0;
 document.addEventListener("click",e=>{ const s=e.target.closest("#notes details.note > summary"); if(s){ lastSum=s.parentElement; lastSumT=Date.now(); } },true);
 function ptPool(d){ const c=d.dataset.nx.split(":")[0], t=d.dataset.rdt||"", seen=new Set();
   const all=[].concat(typeof Q!=="undefined"?Q:[],typeof NCX!=="undefined"?NCX:[],typeof CPQ!=="undefined"?CPQ:[]).filter(q=>String(q.c)===c&&Array.isArray(q.o)&&q.o.length===4&&!seen.has(qid(q))&&seen.add(qid(q)));
   const m=all.filter(q=>{ const k=norm(q.topic); return k&&t&&(k===t||t.includes(k)||k.includes(t)); });
   return mix(m).concat(mix(all.filter(q=>!m.includes(q)))).slice(0,3); }
 function ptStart(d){ const L=ptPool(d); if(!L.length) return; d.classList.add("rd-pt"); ptShow(d,L,0,0); }
 function ptEnd(d){ d.dataset.rdpt="1"; d.classList.remove("rd-pt"); const s=slot(d,"pt"); if(s) s.innerHTML=""; }
 function ptShow(d,L,i,sc){ const s=slot(d,"pt");
   if(i>=L.length){ s.innerHTML=`<div class="rdpt"><b>🎲 You guessed ${sc} of ${L.length}.</b> No score saved. Now read and find out why.<div class="rdbar"><button class="rdbtn on" data-a="go" type="button">📖 Read the section</button></div></div>`; s.querySelector("button").onclick=()=>ptEnd(d); return; }
   const q=L[i], ord=mix([0,1,2,3]);
   s.innerHTML=`<div class="rdpt"><div class="muted">🎲 Guess first · ${i+1} of ${L.length} · no score saved, guessing helps you remember</div><div class="rdptq">${q.q}</div>${ord.map(oi=>`<button class="btn rdpto" type="button" data-o="${oi}">${q.o[oi]}</button>`).join("")}<div class="rdptfb"></div><div class="rdbar"><button class="rdbtn" data-a="skip" type="button">Skip, just read</button></div></div>`;
   s.querySelector(".rdpt").onclick=e=>{ const b=e.target.closest("button"); if(!b) return;
     if(b.dataset.a==="skip"){ ptEnd(d); return; } if(b.dataset.a==="next"){ ptShow(d,L,i+1,sc); return; }
     if(b.dataset.o==null||s.querySelector(".rdpto:disabled")) return; const ok=+b.dataset.o===0; if(ok) sc++;
     s.querySelectorAll(".rdpto").forEach(x=>{ x.disabled=true; if(+x.dataset.o===0) x.classList.add("rdok"); else if(x===b) x.classList.add("rdno"); });
     s.querySelector(".rdptfb").innerHTML=`<p>${ok?"✅ Good guess!":"Not this time, and that's fine: guessing first helps it stick."}</p>${q.e?`<div class="muted">${q.e}</div>`:""}<div class="rdbar"><button class="rdbtn on" data-a="next" type="button">${i+1<L.length?"Next guess →":"Done →"}</button></div>`; }; }

 // ================= 🌈 line color guide =================
 const GSKIP="table,button,summary,.gw,script,style,svg,input,textarea,select,.chip,.rdb,.rd-orig,.rdmap,.rdpt,.rded,.rdsrc,.k";
 function gradWrap(root){ if(!root||root.closest("#settings")) return; const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p||!/\S/.test(n.nodeValue)) return 2; return p.closest(GSKIP)?2:1; }});
   const N=[]; while(w.nextNode()) N.push(w.currentNode); if(!N.length) return; busy++;
   N.forEach(n=>{ const f=document.createDocumentFragment(); n.nodeValue.split(/(\s+)/).forEach(t=>{ if(!t) return; if(/^\s+$/.test(t)) f.appendChild(document.createTextNode(t)); else { const s=el("span","gw"); s.textContent=t; f.appendChild(s); } }); n.parentNode.replaceChild(f,n); });
   busy--; }
 function gradMeasure(){ const S=$$("span.gw"); let line=[], top=null, k=0; const rg=document.createRange();
   const flush=()=>{ if(!line.length) return; const l=Math.min(...line.map(x=>x[1].left)), r=Math.max(...line.map(x=>x[1].right)), wd=Math.max(1,r-l), rev=k%2===1, B=Math.floor(k/2)%2===1;
     line.forEach(([s,rc])=>{ let p=((rc.left+rc.right)/2-l)/wd; if(rev) p=1-p; s.style.setProperty("--gp",p.toFixed(2)); s.classList.toggle("gwB",B); }); line=[]; k++; };
   S.forEach(s=>{ rg.selectNodeContents(s); const rc=rg.getClientRects()[0]; if(!rc||!rc.width) return; if(top===null||Math.abs(rc.top-top)>rc.height*0.6||(line.length&&rc.left<line[line.length-1][1].left)){ flush(); top=rc.top; } line.push([s,rc]); }); flush(); }
 function gradOff(){ busy++; const P=new Set(); $$("span.gw").forEach(s=>{ P.add(s.parentNode); s.replaceWith(...s.childNodes); }); P.forEach(p=>p&&p.normalize&&p.normalize()); busy--; }
 function gradAll(){ if(!on("gradient")){ if(document.querySelector("span.gw")) gradOff(); return; }
   $$("#notes details.note[open]").forEach(d=>bodyEls(d).concat($$(".rd-simple",d)).forEach(gradWrap)); $$(".q").forEach(gradWrap); gradMeasure(); }

 // ================= questions: ☆ and 🗣️ simpler (learn mode only) =================
 const learnOK=()=>typeof quiz!=="undefined"&&quiz&&!quiz.finished&&quiz.mode==="learn"&&quiz.kind!=="mock"&&!/Real Exam Mix/.test(quiz.title||"")&&(typeof activeTab==="undefined"||activeTab!=="mock");
 function qDecor(){ if(typeof quiz==="undefined"||!quiz||quiz.finished) return; const A=document.getElementById(quiz.area); if(!A) return; const it=quiz.list[quiz.i]; if(!it) return;
   const row=A.querySelector(".card > .row"), qe=A.querySelector(".q"); if(!row||!qe) return; let bar=row.querySelector(".rdqbar");
   if(!bar){ bar=el("span","rdqbar"); row.appendChild(bar); } const id=qid(it.q);
   let st=bar.querySelector(".rdqstar"); if(!st){ st=el("button","rdqstar"); st.type="button"; bar.appendChild(st); }
   const sv=saved().q.includes(id); st.textContent=sv?"★":"☆"; st.classList.toggle("on",sv); st.setAttribute("aria-label",sv?"Remove from saved":"Save this question"); st.dataset.id=id;
   let sb=bar.querySelector(".rdqsimp"); const want=on("simpler")&&it.q.qs&&learnOK();
   if(want&&!sb){ sb=el("button","rdbtn rdqsimp","🗣️ Say it simpler"); sb.type="button"; bar.prepend(sb); }
   if(!want&&sb){ if(qe.dataset.rdorig!=null){ qe.innerHTML=it.q.q; delete qe.dataset.rdorig; } sb.remove(); } }
 document.addEventListener("click",e=>{
   const st=e.target.closest(".rdqstar"); if(st){ const now=toggleSaved("q",st.dataset.id); st.textContent=now?"★":"☆"; st.classList.toggle("on",now); st.setAttribute("aria-label",now?"Remove from saved":"Save this question"); return; }
   const qs=e.target.closest(".rdqsimp"); if(qs){ if(!learnOK()) return; const it=quiz.list[quiz.i], qe=document.getElementById(quiz.area).querySelector(".q"); if(!qe||!it.q.qs) return;
     const toS=qe.dataset.rdorig==null; qe.innerHTML=toS?it.q.qs:it.q.q; if(toS) qe.dataset.rdorig="1"; else delete qe.dataset.rdorig; qs.textContent=toS?"↩ Original wording":"🗣️ Say it simpler"; qs.classList.toggle("on",toS); if(on("gradient")){ gradWrap(qe); gradMeasure(); } return; }
   const d=e.target.closest("details.note[data-nx]");
   const star=e.target.closest(".rdstar,.rdsave"); if(star&&d){ e.preventDefault(); e.stopPropagation(); const now=toggleSaved("notes",d.dataset.nx); markSaved(); LT.toast(now?"⭐ Saved to My saved on 🎯 Game Plan":"Removed from My saved",1600); return; }
   if(!d) { const sy=e.target.closest(".rdsay"); if(sy) sayOne(sy.dataset.say,+sy.dataset.rate||0); const rp=e.target.closest(".rdrep"); if(rp) repeatLast(); const lb=e.target.closest(".rdlisten"); if(lb) podChapter(lb.dataset.c);
     const mb=e.target.closest(".rdmapbtn"); if(mb) toggleMap(mb); const g=e.target.closest(".rdmap g.mmn"); if(g) mapClick(g.closest(".rdmap"),g); return; }
   if(e.target.closest(".rdnb")){ editNote(d); return; }
   if(e.target.closest(".rdsimp")){ simpleSwap(d,!d.querySelector(":scope > .rd-orig")); if(on("gradient")) gradAll(); return; }
   if(e.target.closest(".rdnice")){ d.classList.toggle("rd-shownice"); slot(d,"nice").dataset.v=""; noteDecor(d); return; }
   const wb=e.target.closest(".rdwhyb"); if(wb){ const a=wb.nextElementSibling; a.hidden=!a.hidden; wb.setAttribute("aria-expanded",!a.hidden); return; }
   const sy=e.target.closest(".rdsay"); if(sy) sayOne(sy.dataset.say,+sy.dataset.rate||0); if(e.target.closest(".rdrep")) repeatLast(); });
 document.addEventListener("keydown",e=>{ const g=e.target.closest&&e.target.closest(".rdmap g.mmn"); if(g&&(e.key==="Enter"||e.key===" ")){ e.preventDefault(); e.stopPropagation(); mapClick(g.closest(".rdmap"),g); } },true);
 function sayOne(t,rate){ if(!t) return; stopRead(); if(!canSpeak){ LT.toast("🔇 Read-aloud isn't supported in this browser.",3000); return; } try{ SS.speak(utter(t,rate||undefined)); }catch(_){} }
 function repeatLast(){ if(!lastSent){ LT.toast("⟲ Nothing has been read yet.",2000); return; } sayOne(lastSent); }
 function toggleMap(b){ const c=b.dataset.c; let p=document.getElementById("rdMap"+c);
   if(p){ p.remove(); b.setAttribute("aria-expanded","false"); return; }
   p=el("div","card rdx rdmap",`<div class="row" style="justify-content:space-between;align-items:center"><b>🗺️ ${esc(CXD[c].map.label)}</b><span class="muted" style="font-size:.82rem">Tap + to open a branch, tap a leaf to jump to its note</span></div><div class="rdmapsvg"></div>`);
   p.id="rdMap"+c; p.dataset.c=c; const h=b.closest("h2"); const nx2=h.nextElementSibling; (nx2&&nx2.classList.contains("dis")?nx2:h).after(p); b.setAttribute("aria-expanded","true"); mapDraw(p); }

 // ================= ⭐ My saved card =================
 function savedCard(){ const B=document.getElementById("rdSavedBody"); if(!B) return; const o=saved();
   const notes=o.notes.map(k=>NOTES().find(d=>d.dataset.nx===k)).filter(Boolean);
   const Lq=(typeof ALLQ==="function"?ALLQ():[].concat(typeof Q!=="undefined"?Q:[])); const ids=new Set(o.q), seen=new Set(); const qs=Lq.filter(q=>{ const k=qid(q); if(!ids.has(k)||seen.has(k)) return false; seen.add(k); return true; });
   const N=stickies(), nn=Object.keys(N).filter(k=>NOTES().some(d=>d.dataset.nx===k)).length;
   B.innerHTML=(notes.length||qs.length||nn)?
     (notes.length?`<p style="margin:6px 0 2px"><b>📖 Note sections (${notes.length})</b></p>`+notes.map(d=>`<div class="rdsl"><button class="rdbtn" data-go="${d.dataset.nx}">${esc(d.dataset.rdtitle||"")}</button><button class="rdbtn" data-un="${d.dataset.nx}" aria-label="Remove from saved">✕</button></div>`).join(""):"")+
     (qs.length?`<div class="rdbar"><button class="rdbtn on" id="rdSavedQuiz">▶ Quiz my ${qs.length} saved question${qs.length>1?"s":""}</button></div>`:"")+
     (nn?`<p class="muted" style="margin:4px 0">📝 You have ${nn} personal note${nn>1?"s":""} in 📖 Study Notes.</p>`:"")
     :`<p class="muted">Nothing saved yet.</p>`;
   B.onclick=e=>{ const g=e.target.closest("[data-go]"), u=e.target.closest("[data-un]");
     if(u){ toggleSaved("notes",u.dataset.un); markSaved(); return; }
     if(g){ const nb=document.querySelector('#nav button[data-t="notes"]'); if(nb) nb.click(); const d=NOTES().find(x=>x.dataset.nx===g.dataset.go); if(d){ d.open=true; setTimeout(()=>d.scrollIntoView({block:"start"}),30); } return; }
     if(e.target.closest("#rdSavedQuiz")&&typeof startQuiz==="function") startQuiz(mix(qs),{mode:"learn",area:"rdSavedArea",title:"⭐ My saved questions",kind:"saved"}); }; }
 function savedFilter(){ const ca=document.getElementById("closeAll"); if(!ca||document.getElementById("rdSavedOnly")) return; const b=el("button","btn","⭐ Saved only"); b.id="rdSavedOnly"; b.type="button"; b.setAttribute("aria-pressed","false");
   b.onclick=()=>{ const n=document.getElementById("notes"); const v=n.classList.toggle("rd-savedonly"); b.classList.toggle("sel",v); b.setAttribute("aria-pressed",v); if(v&&!saved().notes.length) LT.toast("☆ Tap the star on a note section to save it.",2500); }; ca.after(b); }

 // ================= 🎭 mask =================
 function mask(){ let m=document.getElementById("rdMask"); if(!T().mask){ if(m) m.remove(); return; } if(!m){ m=el("div",""); m.id="rdMask"; m.setAttribute("aria-hidden","true"); document.body.appendChild(m); } }
 const mvMask=y=>{ const m=document.getElementById("rdMask"); if(m) m.style.top=(y-m.offsetHeight/2)+"px"; };
 addEventListener("pointermove",e=>mvMask(e.clientY),{passive:true}); addEventListener("touchmove",e=>{ if(e.touches[0]) mvMask(e.touches[0].clientY); },{passive:true});

 // ================= wiring =================
 if(typeof renderQ==="function"){ const _rq=renderQ; renderQ=function(){ const r=_rq.apply(this,arguments); try{ qDecor(); if(on("gradient")) gradAll(); replayBtns(); }catch(e){ console.error(e); } return r; }; }
 document.addEventListener("toggle",e=>{ const d=e.target; if(!(d instanceof HTMLDetailsElement)||!d.matches("#notes details.note[data-nx]")) return;
   if(d.open){ noteDecor(d); if(on("pretest")&&!d.dataset.rdpt&&lastSum===d&&Date.now()-lastSumT<800) ptStart(d); if(on("gradient")) setTimeout(gradAll,0); setTimeout(replayBtns,0); }
   else if(RUN&&!POD&&d.contains(RUN.btn)) stopRead(); },true);
 let sT=0; const sweep=()=>{ clearTimeout(sT); sT=setTimeout(()=>{ if(busy) return; try{ replayBtns(); describe(); sources(); termDecor(); if(on("gradient")){ const q=$$(".q").some(x=>!x.querySelector(".gw")); if(q) gradAll(); } }catch(e){ console.error(e); } },120); };
 new MutationObserver(()=>{ if(!busy) sweep(); }).observe(document.querySelector(".wrap")||document.body,{childList:true,subtree:true});
 ["glPop","lkPop"].forEach(id=>{ const x=document.getElementById(id); if(x) new MutationObserver(()=>{ if(!busy) sweep(); }).observe(x,{childList:true,subtree:true}); });
 ["cpqTopics","ncxTopics","trapList"].forEach(id=>{ const x=document.getElementById(id); if(x) new MutationObserver(()=>{ if(!busy&&on("onepage")) setTimeout(opRun,0); }).observe(x,{childList:true}); });
 let iT=0; document.addEventListener("input",e=>{ if(!on("onepage")||!(e.target.matches&&e.target.matches("input"))) return; clearTimeout(iT); iT=setTimeout(opRun,150); });
 document.getElementById("nav").addEventListener("click",e=>{ const b=e.target.closest("button[data-t]"); if(!b) return; if(b.dataset.t==="plan") savedCard(); setTimeout(()=>{ if(on("onepage")) opRun(); if(on("gradient")) gradAll(); },60); });
 let rT=0; addEventListener("resize",()=>{ clearTimeout(rT); rT=setTimeout(()=>{ if(on("gradient")) gradMeasure(); $$(".rdmap").forEach(mapDraw); },200); });
 addEventListener("storage",e=>{ if(e.key==="ppxSaved"||e.key==="ppxNotes"){ markSaved(); savedCard(); } });
 const PREV={}; const SPEECH=["follow","replay","listen"];
 function rdApply(){ busy++; try{
   NOTES().forEach(noteDecor); markSaved(); savedFilter();
   if(!on("pretest")) NOTES().forEach(d=>{ if(d.classList.contains("rd-pt")) ptEnd(d); });
   describe(); sources(); termDecor(); listenBtns(); mapBtns(); hackRules(); mask(); replayBtns(); qDecor();
   if(!(on("follow")||on("replay"))&&RUN&&!POD) stopRead();
   SPEECH.forEach(k=>{ const v=!!T()[k]; if(v&&!PREV[k]&&!canSpeak) LT.toast("🔇 Read-aloud isn't supported in this browser, so this tool can't work here.",4000); PREV[k]=v; });
 } catch(e){ console.error(e); } finally { busy--; } opRun(); gradAll(); }
 LT.hooks.push(rdApply);
 try{ if(typeof RD_ADHD!=="undefined"&&RD_ADHD&&!localStorage.getItem("ppRdPretestInit")){ localStorage.setItem("ppRdPretestInit","1"); if(T().pretest===undefined){ T().pretest=true; H.save(); } } }catch(_){}
 SPEECH.forEach(k=>PREV[k]=!!T()[k]);
 if(typeof LT.apply==="function") LT.apply(); else rdApply();
 savedCard();
 window.__rd={stopRead,podStop,gradAll,opRun};
})();
'''
