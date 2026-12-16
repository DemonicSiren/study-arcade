# 🧩 Profile maker: a guided form in ⚙️ Settings that builds a STUDYPROFILE- code from a preset, no chat needed.
import json, os, glob
from tools_a11y_ext import CATS

_PDIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'presets'))
if os.name == 'nt' and len(_PDIR) > 200 and not _PDIR.startswith('\\\\?\\'):
    _PDIR = '\\\\?\\' + _PDIR  # Windows long-path form, for deeply nested folders
PRESETS = {}
for _f in sorted(glob.glob(os.path.join(glob.escape(_PDIR), '*.json'))):
    _p = json.load(open(_f, encoding='utf-8'))
    PRESETS[_p.get('preset') or os.path.basename(_f)[:-5]] = _p

# order and labels shown in the preset picker
_ORDER = [('nursing-patho', 'Nursing: Pathophysiology'), ('nursing-pharm', 'Nursing: Pharmacology'),
          ('nursing-med-surg', 'Nursing: Med-Surg (or another nursing course)'), ('nursing-mental-health', 'Nursing: Mental Health'),
          ('anatomy', 'Anatomy & Physiology'), ('sciences', 'General sciences'), ('general', 'Any other course')]
_PICK = [(k, n) for k, n in _ORDER if k in PRESETS] + [(k, k) for k in PRESETS if k not in dict(_ORDER)]

# recommended starting tools per Learning Tools group (same as learning-tools.md)
REC = {"visual": {"easyfont": True, "spacing": True, "narrow": True, "ruler": True}, "audio": {"readbtn": True, "rate": "1", "follow": True},
       "focus": {"focusmode": True, "onenote": True, "spot": True, "breaks": "30"},
       "time": {"xtime": "1.5", "hideclock": True, "gentle": True, "breathe": True},
       "sensory": {"calm": True, "mute": True, "soft": True}, "memory": {"resume": True, "daily": True, "spaced": True},
       "math": {"calc": True, "steps": True, "formulas": True, "rangebar": True}, "motor": {"bigtap": True, "keys": True},
       "writing": {"voice": True, "spellok": True, "wordbank": True}, "language": {"preview": True, "simpler": True, "keywords": True},
       "structure": {"bigpicture": True, "patterns": True, "talkthru": True}}

# optional tabs a student can switch off here (plan, notes, sprint, test, terms and settings always stay)
TABS = [("guides", "📚 Classmates' study guides"), ("lec", "🎙️ Lectures (recordings and transcripts)"), ("cpq", "🩺 Nurse Challenge (clinical / why questions)"), ("ncx", "🏥 NCLEX / ATI style"),
        ("weak", "🎯 Weak Spots"), ("mock", "🧘 Mock Exam"), ("trap", "⚠️ Trap Sheet"), ("cheat", "🌙 Cheat Sheet"),
        ("flash", "🃏 Flashcards"), ("hacks", "💡 Memory Hacks"), ("games", "🕹️ Games")]


def _btns(id_, items):
    return f'<div class="row pmch" id="{id_}">' + ''.join(f'<button class="btn" data-v="{v}">{n}</button>' for v, n in items) + '</div>'


CARD = ('<div class="card" id="pmCard"><div class="big">🧩 Make a profile</div>'
        '<p class="muted">Set up a profile for another class without typing anything to Claude. Pick a starting point, answer a few questions, then copy the code and paste it to Claude: "import this profile". Nothing here changes this arcade.</p>'
        '<details id="pmBox"><summary class="btn">✏️ Open the profile maker</summary><div class="pmform">'
        '<p class="pmq">1. What class is it for?</p>'
        '<select id="pmPreset" aria-label="Starting preset">' + ''.join(f'<option value="{k}">{n}</option>' for k, n in _PICK) + '</select>'
        '<button class="btn" id="pmFromThis" style="margin-top:8px">📋 Start from this arcade\'s profile instead</button>'
        '<label class="pml">Course name<input id="pmSubject" type="text" maxlength="80" placeholder="e.g. Nursing: Mental Health"></label>'
        '<label class="pml">Arcade title<input id="pmName" type="text" maxlength="60" placeholder="e.g. Mental Health Study Arcade"></label>'
        '<p class="pmq">2. What\'s on the test?</p>'
        + _btns('pmScope', [('highlighted', '🖍️ My highlighted slides + teacher\'s questions'), ('all-slides', '📑 Every slide'), ('topic-list', '📝 A topic list I\'ll give')]) +
        '<p class="pmq">3. Medications</p>'
        + _btns('pmDrugs', [('none', '🚫 None in this class'), ('classes', '💊 Classes only'), ('names', '🏷️ Generic names'), ('both', '🔀 Both')]) +
        '<div id="pmShowWrap"><p class="muted" style="margin:6px 0 2px">Show first:</p>'
        + _btns('pmShow', [('cls', 'Classes'), ('name', 'Names'), ('both', 'Both')]) + '</div>'
        '<p class="pmq">4. The exam</p>'
        '<div class="row"><label class="pml pmn">Questions on the real exam<input id="pmTotal" type="number" min="1" max="500" inputmode="numeric"></label>'
        '<label class="pml pmn">Mock exam minutes (blank = ask me)<input id="pmMin" type="number" min="5" max="600" inputmode="numeric"></label></div>'
        '<p class="pmq">5. Tabs to include</p><div class="pmgrid" id="pmTabs">'
        + ''.join(f'<label class="sw"><input type="checkbox" data-tab="{t}"><span></span>{n}</label>' for t, n in TABS) +
        '</div><p class="pmq">6. How you learn</p>'
        '<label class="sw"><input type="checkbox" id="pmAdhd"><span></span>ADHD-friendly layout (short bullets, bold keywords, small timed blocks)</label>'
        '<label class="pml pmn">Study block length (minutes)<input id="pmBlock" type="number" min="5" max="120" inputmode="numeric"></label>'
        '<p class="muted" style="margin:8px 0 2px">Pick every group that sounds like you. Each one switches on its helpful tools:</p><div class="pmgrid" id="pmCats">'
        + ''.join(f'<label class="sw"><input type="checkbox" data-cat="{cid}"><span></span><div><b>{name}</b><div class="muted" style="font-size:.82rem">{who}</div></div></label>' for cid, name, who, _ in CATS) +
        '</div><label class="pml">How do you learn best? (optional)<textarea id="pmHow" rows="3" maxlength="600" placeholder="e.g. I remember stories and tables, I like to hear things read out, long paragraphs lose me"></textarea></label>'
        '<div class="row" style="margin-top:12px"><button class="btn sel" id="pmMake">✨ Make my profile code</button><button class="btn" id="pmReset">↺ Start over</button></div>'
        '<div id="pmOut" class="hidden"><p id="pmSum" class="muted" style="margin:10px 0 6px"></p>'
        '<textarea id="pmCode" rows="4" readonly aria-label="Profile code"></textarea>'
        '<div class="row"><button class="btn" id="pmCopy">📋 Copy code</button></div>'
        '<p class="muted" style="margin-top:6px">Paste this code to Claude with the study-arcade plugin and say <b>"import this profile"</b>. Claude saves it with your other profiles and uses it for that class\'s arcades.</p></div>'
        '</div></details></div>\n')

CSS = r'''
#pmBox>summary{list-style:none;display:inline-block;cursor:pointer;min-height:44px}#pmBox>summary::-webkit-details-marker{display:none}
.pmform{margin-top:10px}.pmq{font-weight:700;margin:16px 0 6px}
.pml{display:block;margin:8px 0;font-weight:600}.pml input,.pml textarea,#pmPreset,#pmCode{display:block;width:100%;box-sizing:border-box;margin-top:4px;min-height:44px;padding:10px 12px;border-radius:12px;border:1px solid #3a3e78;background:var(--panel2);color:var(--ink);font:inherit}
.pmn{flex:1 1 220px}.pmn input{max-width:220px}
#pmCode{font-family:ui-monospace,Consolas,monospace;font-size:.75rem;word-break:break-all;min-height:90px}
.pmgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:4px 14px}
.pmch .btn{min-height:44px}
body.light .pml input,body.light .pml textarea,body.light #pmPreset,body.light #pmCode{background:#fff!important;color:var(--ink)!important;border-color:#cfcde0!important}
body.cb .pmch .btn.sel{outline:3px dashed currentColor;outline-offset:2px}
'''


def data(profile):
    cur = profile if isinstance(profile, dict) and profile else None
    return ('const PM_PRESETS=' + json.dumps(PRESETS, ensure_ascii=False).replace('</', '<\\/') + ';\n'
            + 'const PM_REC=' + json.dumps(REC) + ';\n'
            + 'const PM_CUR=' + json.dumps(cur, ensure_ascii=False).replace('</', '<\\/') + ';\n')


JS = r'''
(()=>{ if(!$("pmCard")) return;
 const KEY="pmDraft", clone=o=>JSON.parse(JSON.stringify(o));
 const enc=o=>"STUDYPROFILE-"+btoa(unescape(encodeURIComponent(JSON.stringify(o))));
 let base=null;
 const pick=(id,v)=>[...$(id).querySelectorAll("button")].forEach(b=>b.classList.toggle("sel",b.dataset.v===v));
 const picked=id=>{ const b=$(id).querySelector("button.sel"); return b?b.dataset.v:null; };
 const num=(id,lo,hi)=>{ const n=parseInt($(id).value,10); return isFinite(n)&&n>=lo&&n<=hi?n:null; };
 function fill(p){ base=clone(p);
   $("pmSubject").value=p.subject||""; $("pmName").value=p.arcade_name||"";
   pick("pmScope",(p.scope||{}).mode||"all-slides");
   const d=p.drugs||{}; pick("pmDrugs",d.content||"none"); pick("pmShow",d.default_toggle||"both");
   $("pmTotal").value=(p.exam||{}).total||""; const mm=(p.exam||{}).mock_minutes; $("pmMin").value=typeof mm==="number"?mm:"";
   const tb=p.tabs||{}; $("pmTabs").querySelectorAll("input").forEach(i=>i.checked=tb[i.dataset.tab]!==false);
   const L=p.learner||{}; $("pmAdhd").checked=!!L.adhd_friendly; $("pmBlock").value=L.study_block_minutes||25;
   const cats=L.categories||[]; $("pmCats").querySelectorAll("input").forEach(i=>i.checked=cats.includes(i.dataset.cat));
   $("pmHow").value=L.how_i_learn||""; showWrap(); $("pmOut").classList.add("hidden"); }
 function showWrap(){ $("pmShowWrap").style.display=picked("pmDrugs")==="none"?"none":""; }
 function make(){ const p=clone(base||PM_PRESETS.general||{});
   const s=$("pmSubject").value.trim(), n=$("pmName").value.trim();
   if(s) p.subject=s; if(n) p.arcade_name=n;
   p.scope=Object.assign({},p.scope,{mode:picked("pmScope")||"all-slides"});
   const dc=picked("pmDrugs")||"none"; p.drugs=Object.assign({},p.drugs,{content:dc,default_toggle:dc==="none"?"both":(picked("pmShow")||"both")});
   p.exam=Object.assign({},p.exam); const t=num("pmTotal",1,500); if(t) p.exam.total=t; const m=num("pmMin",5,600); p.exam.mock_minutes=m||"ask";
   p.tabs=Object.assign({},p.tabs); $("pmTabs").querySelectorAll("input").forEach(i=>p.tabs[i.dataset.tab]=i.checked);
   const cats=[...$("pmCats").querySelectorAll("input:checked")].map(i=>i.dataset.cat), tools={};
   cats.forEach(c=>Object.assign(tools,PM_REC[c]||{}));
   p.learner=Object.assign({},p.learner,{adhd_friendly:$("pmAdhd").checked,study_block_minutes:num("pmBlock",5,120)||25,categories:cats,tools,how_i_learn:$("pmHow").value.trim()});
   p.units=[]; if(p.exam) p.exam.blueprint="ask";
   return p; }
 function show(){ const p=make(), off=Object.keys(p.tabs).filter(k=>p.tabs[k]===false).length;
   $("pmCode").value=enc(p);
   $("pmSum").innerHTML="<b>"+(p.arcade_name||"Study Arcade").replace(/[<>&]/g,"")+"</b> · "+(p.subject||"").replace(/[<>&]/g,"")
     +"<br>Test material: "+p.scope.mode+" · Drugs: "+p.drugs.content+" · Exam: "+(p.exam.total||"?")+" questions"
     +"<br>"+(off?off+" tab"+(off>1?"s":"")+" off · ":"All tabs on · ")+(p.learner.categories.length?p.learner.categories.length+" learning group"+(p.learner.categories.length>1?"s":"")+" picked":"No learning groups picked");
   $("pmOut").classList.remove("hidden"); $("pmCopy").textContent="📋 Copy code"; }
 function saveDraft(){ try{ localStorage.setItem(KEY,JSON.stringify({p:make(),preset:$("pmPreset").value})); }catch(_){} }
 ["pmScope","pmDrugs","pmShow"].forEach(id=>$(id).addEventListener("click",e=>{ const b=e.target.closest("button"); if(!b) return; pick(id,b.dataset.v); if(id==="pmDrugs") showWrap(); saveDraft(); }));
 $("pmPreset").onchange=()=>{ fill(PM_PRESETS[$("pmPreset").value]||{}); saveDraft(); };
 const fb=$("pmFromThis"); if(!PM_CUR) fb.remove(); else fb.onclick=()=>{ if(PM_PRESETS[PM_CUR.preset]) $("pmPreset").value=PM_CUR.preset; fill(PM_CUR); saveDraft(); };
 $("pmCard").addEventListener("input",e=>{ if(e.target.id!=="pmCode") saveDraft(); });
 $("pmMake").onclick=()=>{ show(); saveDraft(); };
 $("pmReset").onclick=()=>{ try{ localStorage.removeItem(KEY); }catch(_){} fill(PM_PRESETS[$("pmPreset").value]||{}); };
 $("pmCopy").onclick=async()=>{ const c=$("pmCode"); try{ await navigator.clipboard.writeText(c.value); $("pmCopy").textContent="✅ Copied"; }catch(_){ c.focus(); c.select(); $("pmCopy").textContent="Select all & copy"; } };
 let d=null; try{ d=JSON.parse(localStorage.getItem(KEY)||"null"); }catch(_){}
 if(d&&d.p){ if(PM_PRESETS[d.preset]) $("pmPreset").value=d.preset; fill(d.p); }
 else { const k=PM_CUR&&PM_PRESETS[PM_CUR.preset]?PM_CUR.preset:$("pmPreset").value; $("pmPreset").value=k; fill(PM_PRESETS[k]||{}); }
})();
'''
