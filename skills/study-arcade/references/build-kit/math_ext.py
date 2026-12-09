# 🔢 Math & numbers add-on (v1.2.0): dosage practice, step-by-step math, picture-the-math tiles,
# lab range bars, formula card, color-coded units, 💊 drug cards + "Which class?", 🏷️ label-the-diagram cards.
# Everything hides quietly when its content (calc, labs, formulas, rx markup / drugs, diagrams) is missing.
import json, os, re, io, base64, html as _html

TOOLS = {'math': [
    ('steps', 'Step-by-step math', 'Dosage problems show one step at a time, with units on every line. Tap "Next step" or try the step yourself', None),
    ('dimtrack', 'Picture the math', 'Shows dosage math as a row of fraction tiles; units that cancel get crossed out', None),
    ('rangebar', 'Lab-value range bars', 'Every lab value gets a small low / normal / high bar with a dot for the number', None),
    ('formulas', '📏 Formula card', 'A floating button that opens your conversions and formulas', None),
    ('unitcolor', 'Color-coded units', 'mg, mcg, g, kg, mL, L, units, mEq and gtt each get their own color, so mixed-up units stand out', None),
]}


def _strip(s):
    return re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip()


_RX = re.compile(r'<span class="rxc">(.*?)</span>(?:\s*<span class="rxn">(?:<span class="rxp">[^<]*</span>)?(.*?)(?:<span class="rxp">[^<]*</span>)?</span>)?', re.S)


def _lst(v):
    if v is None: return []
    if isinstance(v, str): return [v] if v.strip() else []
    if isinstance(v, list): return [str(x) for x in v if isinstance(x, (str, int, float)) and str(x).strip()]
    return []


def _img(src, work):
    """data URI → as is; IMG:path → embedded (PNG if it has transparency, else JPEG)."""
    if not isinstance(src, str) or not src: return ''
    if src.startswith('data:image/'): return src
    if not src.startswith('IMG:'): return ''
    p = src[4:]
    for cand in (p, os.path.join(work, p)):
        if os.path.exists(cand):
            try:
                from PIL import Image
                im = Image.open(cand); im.thumbnail((900, 900)); bio = io.BytesIO()
                if im.mode in ('RGBA', 'LA', 'P'):
                    im.convert('RGBA').save(bio, 'PNG'); mt = 'png'
                else:
                    im.convert('RGB').save(bio, 'JPEG', quality=80); mt = 'jpeg'
                return f'data:image/{mt};base64,' + base64.b64encode(bio.getvalue()).decode()
            except Exception as e:
                print('note: diagram image could not be read:', cand, e); return ''
    print('note: diagram image not found:', p); return ''


def _labels(v):
    out = []
    for b in v if isinstance(v, list) else []:
        try:
            x, y, w, h = (float(b[k]) for k in ('x', 'y', 'w', 'h'))
            lab = str(b.get('label') or '').strip()
            if lab and 0 <= x <= 100 and 0 <= y <= 100 and 0 < w <= 100 and 0 < h <= 100:
                out.append({'x': x, 'y': y, 'w': w, 'h': h, 'label': lab})
        except Exception:
            pass
    return out


def data(ctx):
    work, prof = ctx.get('work') or '.', ctx.get('profile') or {}
    sdir = os.environ.get('SDIR', os.path.join(work, 'out'))
    S = {}
    for c in ctx.get('SYS') or []:
        p = os.path.join(sdir, f'S{c}.json')
        try: S[c] = json.load(open(p, encoding='utf-8'))
        except Exception: S[c] = {}
    dc = (prof.get('drugs') or {}).get('content')
    names_ok = dc not in ('classes', 'none')
    # ----- 💊 drug classes from rx markup + optional helper `drugs` -----
    drugs = {}
    def get(cls):
        k = cls.lower()
        if k not in drugs: drugs[k] = {'cls': cls, 'names': [], 'c': [], 'seen': [], 'action': '', 'effects': [], 'nursing': [], 'teaching': []}
        return drugs[k]
    def addname(d, n):
        for x in re.split(r'[,;/]| or ', n):
            x = x.strip(' ()')
            if x and x.lower() not in [y.lower() for y in d['names']]: d['names'].append(x)
    def scan(text, c, seen=None):
        for m in _RX.finditer(text or ''):
            cls = _strip(m.group(1))
            if not cls or len(cls) > 80: continue
            d = get(cls)
            if c not in d['c']: d['c'].append(c)
            if m.group(2): addname(d, _strip(m.group(2)))
            if seen and seen not in d['seen'] and len(d['seen']) < 6: d['seen'].append(seen)
    if dc != 'none':
        for c, d in S.items():
            for n in d.get('notes') or []:
                scan(n.get('html'), c, _strip(n.get('title')))
            for key in ('questions', 'nclex', 'cp', 'trapq'):
                for q in d.get(key) or []:
                    scan(' '.join([q.get('q', ''), q.get('e', '')] + [str(o) for o in q.get('o', [])]), c)
            for f in d.get('flashcards') or []:
                scan(' '.join(str(x) for x in f[1:3]), c)
            for g in d.get('drugs') or []:
                if not isinstance(g, dict) or not _strip(g.get('class')): continue
                x = get(_strip(g['class']))
                if c not in x['c']: x['c'].append(c)
                for n in _lst(g.get('names')): addname(x, _strip(n))
                if g.get('action') and not x['action']: x['action'] = str(g['action'])
                for k in ('effects', 'nursing', 'teaching'):
                    x[k] += [v for v in _lst(g.get(k)) if v not in x[k]]
    DR = list(drugs.values())
    if not names_ok:
        for d in DR: d['names'] = []
    # ----- 🏷️ diagrams (chapter level) -----
    DG = []
    for c, d in S.items():
        for i, g in enumerate(d.get('diagrams') or []):
            if not isinstance(g, dict): continue
            src, labs = _img(g.get('img'), work), _labels(g.get('labels'))
            if src and labs: DG.append({'c': c, 'title': _strip(g.get('title')) or f'Diagram {i + 1}', 'img': src, 'labels': labs})
    j = lambda v: json.dumps(v, ensure_ascii=False).replace('</', '<\\/')
    return 'const MX_DRUGS=' + j(DR) + ';\nconst MX_NAMES_OK=' + j(names_ok) + ';\nconst MX_DIAG=' + j(DG) + ';\n'


CSS = r'''
/* ===== 🔢 math_ext ===== */
#mpCard .btn,#dxCard .btn,#dgCard .btn,.dgw .btn,.mpbox .btn,.pic .dgopen{min-height:44px}
#testSetup.hidden~#mpCard{display:none}
.mpq{font-weight:600;margin:6px 0 10px;line-height:1.5}
.mpsteps{margin:8px 0;padding-left:1.4em}.mpsteps li{margin:6px 0;padding:6px 8px;border-radius:10px;background:var(--panel2)}
.mpv{font-size:1.05rem}.mpu{color:var(--muted);font-weight:600}
.mpans{margin:8px 0;padding:10px 12px;border-radius:12px;border:2px solid var(--good);font-weight:700}
.mptry{margin:8px 0}.mptry input,.dgtype input{min-height:44px;width:120px;font-size:1.05rem;padding:6px 8px;border-radius:9px;border:1px solid #555;background:var(--bg);color:var(--ink)}
.dgtype input{width:min(220px,60vw)}
.mpfb{margin-top:6px;min-height:1.2em}.mpfb.ok{color:var(--good)}.mpfb.no{color:var(--bad)}
body.t-gentle .mpfb.no{color:var(--muted)}
.mptrack{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:10px 0;padding:10px;border-radius:12px;background:var(--panel2);overflow-x:auto}
.mpfr{display:inline-flex;flex-direction:column;align-items:center;min-width:64px;border-radius:10px;border:1px solid #444a8c;background:var(--panel);padding:4px 8px}
.mpfr>span{padding:3px 2px;white-space:nowrap}.mpfr>span:first-child{border-bottom:2px solid var(--ink)}
.mpx,.mpeq{font-weight:800;font-size:1.2rem}.mpres{font-weight:800;padding:6px 10px;border-radius:10px;border:2px solid var(--good)}
.mtu{position:relative;display:inline-block;font-weight:700}
.mtu.x{opacity:.6}.mtu.x::after{content:"";position:absolute;left:-3px;right:-3px;top:52%;border-top:3px solid var(--bad);transform-origin:left;animation:mtstrike .45s ease-out both;animation-delay:calc(var(--k,0)*.35s)}
@keyframes mtstrike{from{transform:scaleX(0)}to{transform:scaleX(1)}}
body.cb .mtu.x::after{border-top-color:#e69f00}
/* range bars */
.mrb{display:inline-flex;align-items:center;gap:5px;vertical-align:middle;margin:0 4px;font-size:.78rem;font-weight:700;white-space:nowrap}
.mrbz{position:relative;display:inline-flex;width:84px;height:10px;border-radius:6px;overflow:visible;outline:1px solid #0006}
.mrbz i{display:block;height:100%}.mrbz i:first-child{border-radius:6px 0 0 6px}.mrbz i:nth-child(3){flex:1;border-radius:0 6px 6px 0}
.mrbz .z1{background:#4f8dff}.mrbz .z2{background:#3ddc97}.mrbz .z3{background:#ff5c7a}
.mrbd{position:absolute;top:50%;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;background:#fff;border:2px solid #111;box-shadow:0 0 0 1px #fff}
.mrb-low .mrbt{color:#7fb0ff}.mrb-normal .mrbt{color:var(--good)}.mrb-high .mrbt{color:#ff7a93}
body.light .mrbz .z1{background:#2f6fe0}body.light .mrbz .z2{background:#1e9e64}body.light .mrbz .z3{background:#d62f50}
body.light .mrb-low .mrbt{color:#1d55b8}body.light .mrb-high .mrbt{color:#b3203f}
body.cb .mrbz .z1{background:#56b4e9}body.cb .mrbz .z2{background:#bbbbbb}body.cb .mrbz .z3{background:#e69f00}
body.cb .mrb-low .mrbt{color:#56b4e9}body.cb .mrb-normal .mrbt{color:var(--ink)}body.cb .mrb-high .mrbt{color:#e69f00}
body.light.cb .mrb-low .mrbt{color:#0072b2}body.light.cb .mrb-high .mrbt{color:#a65a00}
/* unit colors (each also has its own underline style, so color is never the only cue) */
.mu{font-weight:700;border-bottom:2px solid currentColor;padding:0 1px}
.u-mg{color:#ff9f43}.u-mcg{color:#ff6bd6;border-bottom-style:double;border-bottom-width:4px}.u-g{color:#ffd54f;border-bottom-style:dotted}
.u-kg{color:#69f0ae;border-bottom-style:dashed}.u-ml{color:#4fc3f7}.u-l{color:#80deea;border-bottom-style:dotted}
.u-units{color:#ff8a80;border-bottom-style:double;border-bottom-width:4px}.u-meq{color:#b388ff;border-bottom-style:dashed}.u-gtt{color:#bcaaa4;border-bottom-style:dotted}
body.light .u-mg{color:#b35400}body.light .u-mcg{color:#a3168a}body.light .u-g{color:#7a6000}body.light .u-kg{color:#0f7a3e}body.light .u-ml{color:#0b62a8}
body.light .u-l{color:#00737f}body.light .u-units{color:#b3261e}body.light .u-meq{color:#5b2bb5}body.light .u-gtt{color:#6d4c41}
body.cb .u-mg{color:#e69f00}body.cb .u-mcg{color:#cc79a7}body.cb .u-g{color:#f0e442}body.cb .u-kg{color:#009e73}body.cb .u-ml{color:#56b4e9}body.cb .u-l{color:#56b4e9}body.cb .u-units{color:#d55e00}body.cb .u-meq{color:#cc79a7}body.cb .u-gtt{color:#bbbbbb}
body.light.cb .u-mg{color:#a65a00}body.light.cb .u-g{color:#6b6400}body.light.cb .u-ml,body.light.cb .u-l{color:#0072b2}body.light.cb .u-gtt{color:#555}body.light.cb .u-mcg,body.light.cb .u-meq{color:#8a3d6a}
/* formula card */
#mxFormBtn{bottom:186px}
#mxForm{position:fixed;right:10px;bottom:242px;z-index:70;background:var(--panel);border:2px solid var(--accent);border-radius:14px;padding:10px 12px;width:min(320px,92vw);max-height:55vh;overflow:auto;box-shadow:0 8px 30px #000a}
#mxForm table{width:100%;border-collapse:collapse;font-size:.92rem}#mxForm td{padding:6px 4px;border-top:1px solid #ffffff1a;vertical-align:top}#mxForm td:first-child{font-weight:700}
body.light #mxForm td{border-color:#0000001a}
@media (max-width:520px){#mxFormBtn{bottom:166px}#mxForm{bottom:216px}}
/* drug cards */
.dxcard{min-height:200px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;cursor:pointer;background:var(--panel2);border:2px dashed #444a8c;border-radius:20px;padding:20px;margin:8px 0;user-select:none}
.dxcard.back{text-align:left;align-items:stretch;border-style:solid}.dxcard h4{margin:8px 0 2px;font-size:.95rem;color:var(--accent)}.dxcard ul{margin:2px 0;padding-left:1.2em}
.dxfront{font-size:1.35rem;font-weight:700}
body.light .dxcard{border-color:#c9c6dc}
.dxo{display:block;width:100%;text-align:left;min-height:48px;background:var(--panel2);color:var(--ink);border:2px solid #343869;border-radius:14px;padding:10px 14px;margin:6px 0;font-size:1rem}
.dxo.r{border-color:var(--good);background:#143a2e}.dxo.w{border-color:var(--bad);background:#3e1726}
.dxo.r::after{content:"  ✓";font-weight:900}.dxo.w::after{content:"  ✗";font-weight:900}
body.light .dxo{border-color:#cfcde0}body.light .dxo.r{background:#ddf5ea}body.light .dxo.w{background:#fde3e8}
body.cb .dxo.r{border-color:#56b4e9;background:#0d2a40}body.cb .dxo.w{border-color:#e69f00;background:#3a2a05}
body.light.cb .dxo.r{background:#dcefff}body.light.cb .dxo.w{background:#fff0d6}
body.t-gentle .dxo.w{background:var(--panel2);border-color:var(--muted)}
body.t-hidexp .mxp{display:none}
/* diagrams */
.dgw{margin:8px 0}.dgimg{position:relative;display:inline-block;max-width:100%;line-height:0}.dgimg img{max-width:100%;height:auto;border-radius:8px;display:block}
.dgb{position:absolute;display:flex;align-items:center;justify-content:center;padding:0 2px;border-radius:6px;border:2px solid var(--accent);background:var(--panel);color:var(--ink);font-size:.78rem;font-weight:800;line-height:1.1;cursor:pointer;overflow:hidden}
.dgb.open{background:#fffbe6;color:#111}.dgb.cur{outline:3px solid var(--blue);outline-offset:1px}
body.light .dgb{background:#ffe680;color:#111}body.light .dgb.open{background:#fff}
body.cb .dgb.cur{outline-color:#56b4e9}
'''

JS = r'''
// ---------- 🔢 MATH, DRUG CARDS, LABEL THE DIAGRAM ----------
(()=>{
 const LT=window.__lt; if(!LT||!LT.on) return;
 const on=k=>LT.on(k), g=id=>document.getElementById(id), $$=(s,r)=>[...(r||document).querySelectorAll(s)];
 const esc=s=>String(s==null?"":s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
 const fmtN=v=>{ v=+v; return Number.isFinite(v)?String(+v.toFixed(4)):"?"; };
 const near=(a,b)=>{ a=+a; b=+b; return Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=Math.max(Math.abs(b)*0.01,1e-9); };
 const readNum=s=>{ const m=String(s||"").replace(/,/g,"").match(/-?\d*\.?\d+(?:e-?\d+)?/i); return m?+m[0]:NaN; };
 const stopKeys=el=>el.addEventListener("keydown",e=>e.stopPropagation());
 const CXX=(typeof CX==="object"&&CX)||{};
 const CHNAME=c=>(typeof CHN==="object"&&CHN[c])||("Unit "+c);
 const chipH=c=>`<span class="chip ch${c}">${esc(CHNAME(c))}</span>`;
 // ===== data =====
 const PROBS=[]; Object.entries(CXX).forEach(([c,v])=>(v&&Array.isArray(v.calc)?v.calc:[]).forEach(p=>{ if(p&&p.q&&Number.isFinite(+p.answer)) PROBS.push(Object.assign({},p,{c:+(p.c||c)})); }));
 const LABS={}; Object.values(CXX).forEach(v=>(v&&Array.isArray(v.labs)?v.labs:[]).forEach(l=>{ if(l&&l.name&&Number.isFinite(+l.low)&&Number.isFinite(+l.high)&&+l.high>+l.low) LABS[String(l.name).trim().toLowerCase()]={name:l.name,unit:l.unit||"",low:+l.low,high:+l.high}; }));
 // ===== dimensional analysis tiles =====
 function factor(s){ const m=String(s==null?"":s).trim().match(/^(-?[\d,]*\.?\d+)\s*(.*)$/); return m?{n:+m[1].replace(/,/g,""),u:m[2].trim(),raw:String(s)}:{n:NaN,u:String(s||"").trim(),raw:String(s)}; }
 function trackHTML(p){ const T=(p.track||[]).filter(f=>Array.isArray(f)&&f.length>=2).map(f=>[factor(f[0]),factor(f[1])]); if(!T.length) return "";
   const nums=[],dens=[]; T.forEach(([a,b])=>{ if(a.u) nums.push(a); if(b.u) dens.push(b); });
   let k=0; nums.forEach(a=>{ const d=dens.find(b=>!b.x&&b.u.toLowerCase()===a.u.toLowerCase()); if(d){ a.x=d.x=true; a.k=d.k=k++; } });
   const cell=f=>{ const n=Number.isFinite(f.n)?esc(fmtN(f.n)):""; return f.u?`${n} <span class="mtu${f.x?" x":""}" style="--k:${f.k||0}"${f.x?` aria-label="${esc(f.u)} (cancels)"`:""}>${esc(f.u)}</span>`:(n||esc(f.raw)); };
   let val=1, okN=true; T.forEach(([a,b])=>{ if(!Number.isFinite(a.n)||!Number.isFinite(b.n)||b.n===0) okN=false; else val*=a.n/b.n; });
   const left=nums.filter(a=>!a.x).map(a=>a.u), under=dens.filter(b=>!b.x).map(b=>b.u);
   const unit=left.join("·")+(under.length?" / "+under.join("·"):"");
   return `<div class="mptrack" role="group" aria-label="Picture the math: fraction tiles">`+T.map(([a,b],i)=>(i?`<span class="mpx" aria-hidden="true">×</span>`:"")+`<span class="mpfr"><span>${cell(a)}</span><span>${cell(b)}</span></span>`).join("")
     +(okN?`<span class="mpeq">=</span><span class="mpres" data-val="${val}">${esc(fmtN(val))} ${esc(unit)}${near(val,p.answer)?" ✓":""}</span>`:"")+`</div>`; }
 // ===== one problem =====
 const stepLi=(s,i)=>`<li class="mpst" data-i="${i}"><span class="mpt">${s.text||""}</span> → <b class="mpv">${esc(Number.isFinite(+s.value)&&s.value!==""&&s.value!=null?fmtN(s.value):(s.value||""))}</b> <span class="mpu">${esc(s.unit||"(no unit)")}</span></li>`;
 const ansH=p=>`<div class="mpans" data-final="${+p.answer}">✅ Answer: <b class="mpav">${esc(fmtN(p.answer))}</b> <span class="mpu">${esc(p.unit||"")}</span></div>`;
 function unitHint(v,a){ for(const f of [1000,0.001,2.2,1/2.2,60,1/60]) if(near(v*f,a)) return " Your number is off by a unit conversion (×1000, 2.2 or 60?). Check your units."; return ""; }
 function render(box,p){ const S=(p.steps||[]).filter(s=>s&&typeof s==="object"); const stepMode=on("steps")&&S.length;
   box.classList.add("mpbox"); box._p=p; box._i=0;
   box.innerHTML=`<div class="mpq">${chipH(p.c)} ${p.q}</div>`+(on("dimtrack")?trackHTML(p):"")+`<ol class="mpsteps"></ol>`+
    (stepMode?`<div class="row mpctl"><button class="btn primary" data-mp="next">Next step ▶</button><button class="btn" data-mp="try">✏️ I'll try it</button></div><div class="mptry hidden"><label><span class="mplab"></span> <input class="mpin" inputmode="decimal" aria-label="Your value for this step"> <span class="mpu mpiu"></span></label> <button class="btn" data-mp="check">Check</button> <button class="btn" data-mp="next">Show me</button><div class="mpfb" aria-live="polite"></div></div>`
     :`<div class="mptry"><label>Your answer: <input class="mpin" inputmode="decimal" aria-label="Your answer"> <span class="mpu">${esc(p.unit||"")}</span></label> <button class="btn primary" data-mp="checkA">Check</button> ${S.length?'<button class="btn" data-mp="all">Show the steps</button>':'<button class="btn" data-mp="all">Show the answer</button>'}<div class="mpfb" aria-live="polite"></div></div>`);
   const inp=box.querySelector(".mpin"); stopKeys(inp);
   inp.addEventListener("keydown",e=>{ if(e.key==="Enter"){ const b=box.querySelector('[data-mp="check"],[data-mp="checkA"]'); if(b) b.click(); } });
   box.onclick=e=>{ const b=e.target.closest("button[data-mp]"); if(!b) return; act(box,b.dataset.mp); };
   if(stepMode) prepTry(box); }
 function prepTry(box){ const S=box._p.steps||[], s=S[box._i]; const t=box.querySelector(".mptry"); if(!t||!s||!t.querySelector(".mplab")) return; t.querySelector(".mplab").innerHTML=`Step ${box._i+1}: ${s.text||""} =`; t.querySelector(".mpiu").textContent=s.unit||""; t.querySelector(".mpin").value=""; t.querySelector(".mpfb").textContent=""; t.querySelector(".mpfb").className="mpfb"; }
 function reveal(box){ const p=box._p, S=p.steps||[]; if(box._i>=S.length) return; box.querySelector(".mpsteps").insertAdjacentHTML("beforeend",stepLi(S[box._i],box._i)); box._i++;
   if(box._i>=S.length){ done(box); } else prepTry(box); }
 function done(box){ const p=box._p; if(!box.querySelector(".mpans")) box.querySelector(".mpsteps").insertAdjacentHTML("afterend",ansH(p)); $$(".mpctl,.mptry",box).forEach(x=>x.classList.add("hidden")); }
 function act(box,a){ const p=box._p, S=p.steps||[], fb=box.querySelector(".mpfb"), inp=box.querySelector(".mpin");
   if(a==="next") reveal(box);
   else if(a==="try"){ box.querySelector(".mptry").classList.toggle("hidden"); prepTry(box); inp.focus(); }
   else if(a==="check"){ const s=S[box._i], v=readNum(inp.value); if(!s) return;
     if(near(v,s.value)){ fb.className="mpfb ok"; reveal(box); const f=box.querySelector(".mpfb"); if(f&&box._i<S.length){ f.className="mpfb ok"; f.textContent="✅ Yes! Now try the next step."; } }
     else { fb.className="mpfb no"; fb.textContent=Number.isFinite(v)?"Not yet. Try again, or tap Show me."+unitHint(v,s.value):"Type a number first."; } }
   else if(a==="checkA"){ const v=readNum(inp.value);
     if(near(v,p.answer)){ fb.className="mpfb ok"; fb.textContent="✅ Right!"; while(box._i<S.length) reveal(box); done(box); }
     else { fb.className="mpfb no"; fb.textContent=Number.isFinite(v)?"Not yet. Try again, or look at the steps."+unitHint(v,p.answer):"Type a number first."; } }
   else if(a==="all"){ while(box._i<S.length) reveal(box); done(box); } }
 window.__math={render,problems:()=>PROBS.slice(),trackHTML};
 // ===== 🔢 Dosage practice card =====
 let mpIdx=0, mpCh="all", mpMode="";
 const mpList=()=>PROBS.filter(p=>mpCh==="all"||p.c==mpCh);
 function mpShow(){ const L=mpList(); if(!L.length) return; mpIdx=(mpIdx+L.length)%L.length; mpMode=on("steps")+"|"+on("dimtrack"); render(g("mpBox"),L[mpIdx]); g("mpPos").textContent=`Problem ${mpIdx+1} of ${L.length}`; }
 function mpInit(){ if(!PROBS.length||g("mpCard")) return; const host=g("test")||g("plan"); if(!host) return;
   const chs=[...new Set(PROBS.map(p=>p.c))]; const c=document.createElement("div"); c.className="card"; c.id="mpCard";
   c.innerHTML=`<div class="big">🔢 Dosage practice</div><p class="muted">${PROBS.length} math problem${PROBS.length>1?"s":""} from your course. No timer and no score: work them one at a time. For more help, turn on <b>Step-by-step math</b> or <b>Picture the math</b> in ⚙️ Settings → 🧰 Learning Tools → 🔢.</p>`
    +(chs.length>1?`<div class="row" id="mpCh"><button class="btn sel" data-c="all">All</button>${chs.map(x=>`<button class="btn" data-c="${x}">${esc(CHNAME(x))}</button>`).join("")}</div>`:"")
    +`<div id="mpBox"></div><div class="row" style="justify-content:space-between;margin-top:8px"><button class="btn" id="mpPrev">◀ Previous</button><span class="muted" id="mpPos"></span><button class="btn" id="mpNext">Next problem ▶</button></div>`;
   host.appendChild(c);
   g("mpPrev").onclick=()=>{ mpIdx--; mpShow(); }; g("mpNext").onclick=()=>{ mpIdx++; mpShow(); };
   const ch=g("mpCh"); if(ch) ch.onclick=e=>{ const b=e.target.closest("button"); if(!b) return; mpCh=b.dataset.c; mpIdx=0; $$("button",ch).forEach(x=>x.classList.toggle("sel",x===b)); mpShow(); };
   mpShow(); }
 // ===== range bars =====
 function rbOne(sp){ if(sp.closest(".mpbox,#ltCard")) return; const L=LABS[String(sp.dataset.lab||"").trim().toLowerCase()]; const v=parseFloat(String(sp.textContent).replace(/,/g,""));
   if(!L||!Number.isFinite(v)||sp._mrb&&sp._mrb.isConnected) return;
   const pad=(L.high-L.low)*0.6, mn=L.low-pad, mx=L.high+pad, W=x=>Math.max(0,Math.min(100,(x-mn)/(mx-mn)*100));
   const z=v<L.low?"low":v>L.high?"high":"normal", ar=z==="low"?"↓":z==="high"?"↑":"✓";
   const b=document.createElement("span"); b.className="mrb mrb-"+z; b.setAttribute("role","img");
   const lab=`${L.name} ${v}${L.unit?" "+L.unit:""}: ${z} (normal ${L.low}–${L.high})`; b.setAttribute("aria-label",lab); b.title=lab;
   b.innerHTML=`<span class="mrbz" aria-hidden="true"><i class="z1" style="width:${W(L.low)}%"></i><i class="z2" style="width:${W(L.high)-W(L.low)}%"></i><i class="z3"></i><b class="mrbd" style="left:${Math.max(3,Math.min(97,W(v)))}%"></b></span><span class="mrbt" aria-hidden="true">${ar} ${z}</span>`;
   // put the bar after the unit text when the unit follows the number ("6.2 mEq/L")
   let at=sp; const nx=sp.nextSibling;
   if(L.unit&&nx&&nx.nodeType===3){ const m=nx.nodeValue.match(new RegExp("^\\s*"+L.unit.replace(/[.*+?^${}()|[\]\\/]/g,"\\$&"))); if(m&&m[0].length<nx.nodeValue.length){ nx.splitText(m[0].length); at=nx; } else if(m) at=nx; }
   at.after(b); sp._mrb=b; }
 const rbAll=root=>{ if(!Object.keys(LABS).length) return; $$("[data-lab]",root).forEach(rbOne); if(root.matches&&root.matches("[data-lab]")) rbOne(root); };
 const rbOff=()=>$$(".mrb").forEach(b=>{ const p=b.parentNode; b.remove(); p&&p.normalize(); });
 // ===== unit colors =====
 const UCLS={mg:"u-mg",mcg:"u-mcg",g:"u-g",kg:"u-kg",ml:"u-ml",l:"u-l",unit:"u-units",units:"u-units",meq:"u-meq",gtt:"u-gtt",gtts:"u-gtt"};
 const URX=/(\d\s?)(mcg|mg|kg|mEq|mL|ml|gtts?|units?|g|L)(?![A-Za-z])/g, ULEAD=/^(\s*)(mcg|mg|kg|mEq|mL|ml|gtts?|units?|g|L)(?![A-Za-z])/;
 const UNOGO="input,textarea,select,button,script,style,.mu,.mrb,.chip,[contenteditable],#ltCard,summary .rdb";
 function ucOne(n){ const s=n.nodeValue; let parts=[], last=0, m;
   const prev=n.previousSibling; const lead=prev&&/\d$/.test(prev.textContent||"")&&s.match(ULEAD);
   if(lead){ parts.push([lead[1],null],[lead[2],lead[2]]); last=lead[0].length; }
   URX.lastIndex=last; while((m=URX.exec(s))){ const st=m.index+m[1].length; parts.push([s.slice(last,st),null],[m[2],m[2]]); last=st+m[2].length; }
   if(!parts.length) return; parts.push([s.slice(last),null]);
   const f=document.createDocumentFragment(); parts.forEach(([t,u])=>{ if(!t) return; if(u){ const e=document.createElement("span"); e.className="mu "+(UCLS[u.toLowerCase()]||"u-mg"); e.textContent=t; f.appendChild(e); } else f.appendChild(document.createTextNode(t)); });
   n.parentNode.replaceChild(f,n); }
 function ucAll(root){ if(!root||(root.closest&&root.closest(UNOGO))) return; const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){ const p=n.parentElement; if(!p||p.closest(UNOGO)) return 2; return /[a-zA-Z]/.test(n.nodeValue)?1:2; }});
   const L=[]; while(w.nextNode()) L.push(w.currentNode); L.forEach(ucOne); }
 const ucOff=()=>$$(".mu").forEach(s=>{ const p=s.parentNode; s.replaceWith(document.createTextNode(s.textContent)); p&&p.normalize(); });
 // ===== 📏 formula card =====
 const NURSE=[["1 kg","2.2 lb"],["1 g","1,000 mg"],["1 mg","1,000 mcg"],["1 L","1,000 mL"],["1 tsp","5 mL"],["1 tbsp","15 mL"],["1 oz","30 mL"],["1 inch","2.54 cm"],
   ["Dose (D/H × Q)","ordered dose ÷ dose on hand × quantity (volume)"],["Weight-based dose","dose per kg × weight in kg"],["IV rate (mL/h)","total volume (mL) ÷ time (h)"],
   ["Drip rate (gtt/min)","volume (mL) × drop factor (gtt/mL) ÷ time (min)"],["°C","(°F − 32) ÷ 1.8"]];
 const FL0=(typeof FORMULAS!=="undefined"&&Array.isArray(FORMULAS)?FORMULAS:[]).filter(x=>Array.isArray(x)&&x.length>=2&&String(x[0]).trim());
 const SUBJ=typeof ARCADE_SUBJECT==="string"?ARCADE_SUBJECT:"";
 const FL=FL0.length?FL0:(/nurs/i.test(SUBJ)?NURSE:[]), FBUILT=!FL0.length;
 function fabSlot(btn){ const phone=matchMedia("(max-width:520px)").matches, slots=phone?[166,216,266,316]:[186,242,298,354];
   const used=$$(".ltfab").filter(x=>x!==btn&&x.offsetParent!==null&&getComputedStyle(x).display!=="none").map(x=>parseInt(getComputedStyle(x).bottom));
   const s=slots.find(v=>!used.some(u=>Math.abs(u-v)<20))||slots[slots.length-1]; btn.style.bottom=s+"px"; const f=g("mxForm"); if(f) f.style.bottom=(s+(phone?50:56))+"px"; }
 function formulas(){ let b=g("mxFormBtn"), f=g("mxForm");
   if(!on("formulas")||!FL.length){ if(b) b.remove(); if(f) f.remove(); return; }
   if(!b){ b=document.createElement("button"); b.id="mxFormBtn"; b.className="ltfab"; b.textContent="📏"; b.title="Formulas & conversions"; b.setAttribute("aria-label","Formulas and conversions"); document.body.appendChild(b);
     b.onclick=()=>{ let f=g("mxForm"); if(f){ f.remove(); return; } f=document.createElement("div"); f.id="mxForm"; f.setAttribute("role","dialog"); f.setAttribute("aria-label","Formulas and conversions");
       f.innerHTML=`<div class="row" style="justify-content:space-between;align-items:center"><b>📏 Formulas &amp; conversions</b><button class="btn" id="mxFormX" aria-label="Close">✕</button></div>`+(FBUILT?`<div class="muted" style="font-size:.8rem;margin:4px 0">Common nursing conversions (built in). Check them against your course.</div>`:"")
        +`<table>${FL.map(([a,c])=>`<tr><td>${esc(a)}</td><td>${esc(c)}</td></tr>`).join("")}</table>`; document.body.appendChild(f); g("mxFormX").onclick=()=>f.remove(); fabSlot(b); }; }
   fabSlot(b); }
 addEventListener("resize",()=>{ const b=g("mxFormBtn"); if(b) fabSlot(b); });
 // ===== 💊 drug cards + Which class? =====
 const DR=(typeof MX_DRUGS!=="undefined"&&Array.isArray(MX_DRUGS))?MX_DRUGS:[]; const DG0=(typeof MX_DIAG!=="undefined"&&Array.isArray(MX_DIAG))?MX_DIAG:[];
 const rxMode=()=>{ try{ return (window.__hl&&window.__hl.ST&&window.__hl.ST.rx)||"both"; }catch(_){ return "both"; } };
 const namesOn=()=>MX_NAMES_OK&&rxMode()!=="cls";
 const rxH=d=>`<span class="rx"><span class="rxc">${esc(d.cls)}</span>${d.names.length?`<span class="rxn"><span class="rxp"> (</span>${esc(d.names.join(", "))}<span class="rxp">)</span></span>`:""}</span>`;
 const ul=(h,L)=>L&&L.length?`<h4>${h}</h4><ul>${L.map(x=>`<li>${x}</li>`).join("")}</ul>`:"";
 function backH(d){ const info=d.action||d.effects.length||d.nursing.length||d.teaching.length;
   return `<div class="dxfront" style="font-size:1.05rem">${rxH(d)}</div>`+(d.action?`<h4>⚙️ What it does</h4><div>${d.action}</div>`:"")+ul("⚠️ Key side effects",d.effects)+ul("🩺 Nursing care",d.nursing)+ul("🗣️ Teach the patient",d.teaching)
     +(d.seen.length?`<h4>📖 In your notes</h4><div class="muted">${d.seen.map(esc).join(" · ")}</div>`:"")+(info?"":`<div class="muted" style="margin-top:8px">Your course material doesn't list what this class does yet. Look it up in your notes above.</div>`); }
 let dxDeck=[], dxI=0, dxFlip=false;
 function dxCards(){ const L=DR.map(d=>({front:`<div class="muted" style="font-size:.85rem">💊 Drug class</div><div class="dxfront">${rxH(d)}</div>`,back:backH(d)}));
   if(namesOn()) DR.forEach(d=>d.names.forEach(n=>L.push({front:`<div class="muted" style="font-size:.85rem">🏷️ Which class is this?</div><div class="dxfront">${esc(n)}</div>`,back:`<div class="muted">${esc(n)} is in this class:</div>`+backH(d)})));
   return L; }
 function dxDraw(){ const a=g("dxArea"); if(!a) return; const c=dxDeck[dxI]; if(!c){ a.innerHTML=""; return; }
   a.innerHTML=`<div class="dxcard${dxFlip?" back":""}" id="dxFlipCard" tabindex="0" role="button" aria-label="Drug card, tap to flip">${dxFlip?c.back:c.front+'<div class="muted" style="font-size:.85rem;margin-top:10px">tap to flip</div>'}</div><div class="row" style="justify-content:space-between"><button class="btn" data-dx="prev">◀</button><span class="muted">${dxI+1} of ${dxDeck.length}</span><button class="btn" data-dx="shuf">🔀 Shuffle</button><button class="btn primary" data-dx="nextc">▶</button></div>`;
   const fc=g("dxFlipCard"); fc.onclick=()=>{ dxFlip=!dxFlip; dxDraw(); }; fc.onkeydown=e=>{ e.stopPropagation(); if(e.key==="Enter"||e.key===" "){ e.preventDefault(); dxFlip=!dxFlip; dxDraw(); } }; }
 let gm=null;
 function gmItems(){ const it=[]; if(namesOn()) DR.forEach(d=>d.names.forEach(n=>it.push({p:`<div class="muted">Which class is</div><div class="dxfront">${esc(n)}</div>`,a:d.cls})));
   DR.forEach(d=>{ if(d.action) it.push({p:`<div class="muted">Which class does this?</div><div style="font-weight:600;margin-top:4px">${d.action}</div>`,a:d.cls}); }); return it; }
 const canGame=()=>DR.length>=2&&gmItems().length>0;
 function gmDraw(){ const a=g("dxArea"); if(!a||!gm) return; const it=gm.L[gm.i];
   if(!it){ a.innerHTML=`<div class="dxcard back" style="text-align:center;align-items:center"><div class="dxfront">🧩 Done!</div><div class="mxp">${gm.ok} of ${gm.L.length} right</div></div><div class="row"><button class="btn primary" data-dx="game">🔁 Play again</button></div>`; return; }
   const opts=shuffle([it.a].concat(shuffle(DR.map(d=>d.cls).filter(c=>c!==it.a)).slice(0,3)));
   a.innerHTML=`<div class="muted mxp">Round ${gm.i+1} of ${gm.L.length} · ${gm.ok} right</div><div class="dxcard back" style="cursor:default">${it.p}</div>`+opts.map(o=>`<button class="dxo" data-cls="${esc(o)}">${esc(o)}</button>`).join("")+`<div class="mpfb" aria-live="polite"></div><div class="row"><button class="btn primary hidden" data-dx="gnext">Next ▶</button></div>`;
   $$(".dxo",a).forEach(b=>b.onclick=()=>{ if(gm.done) return; gm.done=true; const right=b.dataset.cls===it.a; if(right) gm.ok++;
     $$(".dxo",a).forEach(x=>{ x.disabled=true; if(x.dataset.cls===it.a) x.classList.add("r"); else if(x===b) x.classList.add("w"); });
     const fb=a.querySelector(".mpfb"); fb.className="mpfb "+(right?"ok":"no"); fb.textContent=right?"✅ Yes!":"Not this time. It's "+it.a+"."; a.querySelector('[data-dx="gnext"]').classList.remove("hidden"); }); }
 function dxInit(){ if(!DR.length||g("dxCard")) return; const host=g("flash"); if(!host) return; const c=document.createElement("div"); c.className="card"; c.id="dxCard";
   c.innerHTML=`<div class="big">💊 Drug cards</div><p class="muted">${DR.length} drug class${DR.length>1?"es":""} from your course material. Flip a card to see what your course says about it. The 💊 switch in ⚙️ Settings still decides whether names show.</p><div class="row"><button class="btn primary" data-dx="study">🃏 Study drug cards</button>${canGame()?'<button class="btn" data-dx="game">🧩 Which class?</button>':""}</div><div id="dxArea"></div>`;
   host.appendChild(c);
   c.addEventListener("click",e=>{ const b=e.target.closest("button[data-dx]"); if(!b) return; const v=b.dataset.dx;
     if(v==="study"){ gm=null; dxDeck=dxCards(); dxI=0; dxFlip=false; dxDraw(); }
     else if(v==="prev"&&dxDeck.length){ dxI=(dxI-1+dxDeck.length)%dxDeck.length; dxFlip=false; dxDraw(); }
     else if(v==="nextc"&&dxDeck.length){ dxI=(dxI+1)%dxDeck.length; dxFlip=false; dxDraw(); }
     else if(v==="shuf"){ dxDeck=shuffle(dxDeck); dxI=0; dxFlip=false; dxDraw(); }
     else if(v==="game"){ const L=shuffle(gmItems()).slice(0,10); if(!L.length||DR.length<2) return; gm={L,i:0,ok:0,done:false}; gmDraw(); }
     else if(v==="gnext"&&gm){ gm.i++; gm.done=false; gmDraw(); } }); }
 // ===== 🏷️ label the diagram =====
 const nrm=s=>String(s||"").toLowerCase().replace(/[^a-z0-9]/g,"");
 function lev(a,b){ const d=Array.from({length:a.length+1},(_,i)=>[i]); for(let j=1;j<=b.length;j++) d[0][j]=j; for(let i=1;i<=a.length;i++) for(let j=1;j<=b.length;j++) d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1)); return d[a.length][b.length]; }
 const close=(t,want)=>{ const a=nrm(t), b=nrm(want); if(!a) return false; return a===b||(b.length>=5&&lev(a,b)<=(b.length>=9?2:1)); };
 function dgRender(el,d){ el.classList.add("dgw"); el._d=d; el._cur=-1; el._got=0;
   el.innerHTML=`<div class="dgimg"><img src="${d.img}" alt="${esc(d.title)}">${d.labels.map((l,i)=>`<button class="dgb" data-i="${i}" style="left:${l.x}%;top:${l.y}%;width:${l.w}%;height:${l.h}%" aria-label="Hidden label ${i+1}, tap to show">${i+1}</button>`).join("")}</div>`
    +`<div class="row" style="margin-top:6px"><button class="btn" data-dg="all">👁️ Show all</button><button class="btn" data-dg="hide">🙈 Cover all</button><button class="btn primary" data-dg="type">⌨️ Type the names</button></div>`
    +`<div class="dgtype hidden"><label>Label <b class="dgn"></b>: <input class="dgin" aria-label="Type the label name"></label> <button class="btn" data-dg="check">Check</button> <button class="btn" data-dg="skip">Show it</button><div class="mpfb" aria-live="polite"></div></div>`;
   const inp=el.querySelector(".dgin"); stopKeys(inp); inp.addEventListener("keydown",e=>{ if(e.key==="Enter") dgAct(el,"check"); });
   el.onclick=e=>{ const b=e.target.closest(".dgb"); if(b){ e.stopPropagation(); dgSet(el,+b.dataset.i,!b.classList.contains("open")); return; } const x=e.target.closest("button[data-dg]"); if(x){ e.stopPropagation(); dgAct(el,x.dataset.dg); } }; }
 function dgSet(el,i,open){ const b=el.querySelector(`.dgb[data-i="${i}"]`); if(!b) return; b.classList.toggle("open",open); b.textContent=open?el._d.labels[i].label:String(i+1); b.setAttribute("aria-label",open?el._d.labels[i].label:`Hidden label ${i+1}, tap to show`); }
 function dgNext(el){ const n=el._d.labels.length; $$(".dgb",el).forEach(b=>b.classList.remove("cur")); let k=-1; for(let s=1;s<=n;s++){ const i=(el._cur+s)%n; if(!el.querySelector(`.dgb[data-i="${i}"]`).classList.contains("open")){ k=i; break; } }
   el._cur=k; const t=el.querySelector(".dgtype");
   if(k<0){ t.querySelector(".mpfb").className="mpfb ok"; t.querySelector(".mpfb").textContent=`🎉 All labeled. ${el._got} of ${n} from memory.`; t.querySelector("label").classList.add("hidden"); $$('[data-dg="check"],[data-dg="skip"]',t).forEach(x=>x.classList.add("hidden")); return; }
   el.querySelector(`.dgb[data-i="${k}"]`).classList.add("cur"); t.querySelector(".dgn").textContent=k+1; const i=t.querySelector(".dgin"); i.value=""; i.focus({preventScroll:true}); }
 function dgAct(el,a){ const n=el._d.labels.length, t=el.querySelector(".dgtype"), fb=t.querySelector(".mpfb");
   if(a==="all") for(let i=0;i<n;i++) dgSet(el,i,true);
   else if(a==="hide"){ for(let i=0;i<n;i++) dgSet(el,i,false); }
   else if(a==="type"){ for(let i=0;i<n;i++) dgSet(el,i,false); el._cur=-1; el._got=0; t.classList.remove("hidden"); t.querySelector("label").classList.remove("hidden"); $$('[data-dg="check"],[data-dg="skip"]',t).forEach(x=>x.classList.remove("hidden")); fb.textContent=""; dgNext(el); }
   else if(a==="check"&&el._cur>=0){ const want=el._d.labels[el._cur].label, v=t.querySelector(".dgin").value;
     if(close(v,want)){ el._got++; dgSet(el,el._cur,true); fb.className="mpfb ok"; fb.textContent=nrm(v)===nrm(want)?"✅ Yes!":`✅ Yes! Spelled: ${want}`; dgNext(el); }
     else { fb.className="mpfb no"; fb.textContent="Not yet. Try again, or tap Show it."; } }
   else if(a==="skip"&&el._cur>=0){ fb.className="mpfb"; fb.textContent=`It's ${el._d.labels[el._cur].label}.`; dgSet(el,el._cur,true); dgNext(el); } }
 const PICD=[]; $$(".pic[data-labels]").forEach((p,k)=>{ let L=[]; try{ L=JSON.parse(p.dataset.labels); }catch(_){ return; } const im=p.querySelector("img"); if(!im||!im.getAttribute("src")) return;
   L=(Array.isArray(L)?L:[]).filter(b=>b&&b.label&&[b.x,b.y,b.w,b.h].every(v=>Number.isFinite(+v))); if(!L.length) return;
   const nt=p.closest("details.note"), title=(p.dataset.title||(nt&&nt.querySelector("summary")?nt.querySelector("summary").textContent:"")||"Diagram "+(k+1)).trim();
   const d={c:nt&&nt.dataset.nx?+nt.dataset.nx.split(":")[0]:"",title,img:im.getAttribute("src"),labels:L.map(b=>({x:+b.x,y:+b.y,w:+b.w,h:+b.h,label:String(b.label)}))}; PICD.push(d);
   const btn=document.createElement("button"); btn.className="btn dgopen"; btn.textContent="🏷️ Practice the labels"; btn.style.marginTop="6px"; p.appendChild(btn);
   btn.onclick=e=>{ e.preventDefault(); let w=p.querySelector(".dgw"); if(w){ w.remove(); btn.textContent="🏷️ Practice the labels"; return; } w=document.createElement("div"); p.appendChild(w); dgRender(w,d); btn.textContent="✕ Close label practice"; }; });
 const DGALL=DG0.concat(PICD);
 function dgInit(){ if(!DGALL.length||g("dgCard")) return; const host=g("flash"); if(!host) return; const c=document.createElement("div"); c.className="card"; c.id="dgCard";
   c.innerHTML=`<div class="big">🏷️ Label the diagram</div><p class="muted">Each label is covered. Tap a box to peek, or tap ⌨️ Type the names to test yourself.</p><div class="row" id="dgList">${DGALL.map((d,i)=>`<button class="btn${i?"":" sel"}" data-i="${i}">${d.c!==""&&typeof CHN==="object"&&CHN[d.c]?chipH(d.c)+" ":""}${esc(d.title)}</button>`).join("")}</div><div id="dgArea"></div>`;
   host.appendChild(c); dgRender(g("dgArea"),DGALL[0]);
   g("dgList").onclick=e=>{ const b=e.target.closest("button[data-i]"); if(!b) return; $$("button",g("dgList")).forEach(x=>x.classList.toggle("sel",x===b)); dgRender(g("dgArea"),DGALL[+b.dataset.i]); }; }
 // ===== watch re-rendered content (quiz questions, new cards) for bars + unit colors =====
 const wrap=document.querySelector(".wrap")||document.body;
 const mo=new MutationObserver(recs=>{ const rb=on("rangebar"), uc=on("unitcolor"); if(!rb&&!uc) return; const roots=new Set();
   recs.forEach(r=>r.addedNodes.forEach(n=>{ const e=n.nodeType===1?n:n.parentElement; if(e&&!e.closest(".mu,.mrb")) roots.add(e); }));
   roots.forEach(e=>{ if(!e.isConnected) return; if(rb) rbAll(e); if(uc) ucAll(e); }); mo.takeRecords(); });
 mo.observe(wrap,{childList:true,subtree:true});
 // ===== tool hook: set up when on, fully undo when off =====
 function sync(){ mo.takeRecords();
   if(on("rangebar")) rbAll(wrap); else rbOff();
   if(on("unitcolor")) ucAll(wrap); else ucOff();
   mo.takeRecords();
   formulas();
   if(g("mpBox")&&mpMode!==on("steps")+"|"+on("dimtrack")) mpShow(); }
 setTimeout(()=>{ try{ mpInit(); dxInit(); dgInit(); }catch(e){ console.error(e); } LT.hooks.push(sync); sync(); },0);
})();
'''
