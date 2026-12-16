"""♿ a11y_ext test: axe-core (test only), keyboard, live region, Escape, WCAG 2.2 checks, BDA style checks.
Usage: python tests/test_a11y.py   (honors ARCADE_ADDONS; else every add-on loads)
axe-core 4.10.2 is downloaded once from cdnjs into the temp folder and cached. If it can't be downloaded,
the axe part is skipped with a message; the other checks still run.
"""
import os, sys, json, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
AXE_URL = 'https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js'
AXE_PATH = os.path.join(tempfile.gettempdir(), 'arcade-axe-core-4.10.2.min.js')
NEW_FIELDS = {'big', 'simple', 'words', 'rules', 'talk', 'why', 'vo', 'calc', 'labs', 'map', 'qs', 'think', 'ew', 'syl', 'parts', 'formulas'}
LIGHT = ['l-paper', 'l-blush', 'l-sage', 'l-sky', 'l-lilac', 'l-peach']
fails = []
t0 = time.time()


def get_axe():
    if os.path.exists(AXE_PATH) and os.path.getsize(AXE_PATH) > 100000:
        return open(AXE_PATH, encoding='utf-8').read()
    try:
        with urllib.request.urlopen(AXE_URL, timeout=20) as r:
            data = r.read()
        if len(data) < 100000 or b'axe' not in data[:2000]:
            raise ValueError('unexpected download (%d bytes)' % len(data))
        open(AXE_PATH + '.part', 'wb').write(data); os.replace(AXE_PATH + '.part', AXE_PATH)
        return data.decode('utf-8')
    except Exception as e:
        print(f'SKIP axe: could not download axe-core from {AXE_URL} ({e}). Other checks still run.')
        return None


def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k not in NEW_FIELDS}
    if isinstance(o, list): return [strip(v) for v in o]
    return o


def build(stripped=False):
    tmp = tempfile.mkdtemp(prefix='arc_a11y_')
    work = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, work, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    if stripped:
        for f in Path(work).rglob('*.json'):
            try: d = json.load(open(f, encoding='utf-8'))
            except Exception: continue
            json.dump(strip(d), open(f, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, ARCADE_WORK=work, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:]); fails.append('build failed' + (' (stripped)' if stripped else '')); return None, tmp
    return Path(os.path.join(work, 'site', 'index.html')).as_uri(), tmp


AXE_RUN = """async()=>{ const r=await axe.run(document,{resultTypes:['violations']});
 return r.violations.filter(v=>v.impact==='serious'||v.impact==='critical').map(v=>({id:v.id,impact:v.impact,help:v.help,
   nodes:v.nodes.slice(0,5).map(n=>n.target.join(' ')+' :: '+(n.failureSummary||'').split(String.fromCharCode(10)).join(' ').slice(0,220))})) }"""

CONTRAST = r"""()=>{
 const lin=v=>v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4);
 const parse=c=>{ c=String(c); const sr=c.startsWith('color(srgb'); const m=c.replace(/^color\(srgb/,'').match(/[\d.]+/g); if(!m) return null;
   let a=m[3]==null?1:+m[3]; if(sr&&c.includes('/')) a=+c.split('/')[1].match(/[\d.]+/)[0]; const k=sr?1:255; return [+m[0]/k,+m[1]/k,+m[2]/k,a]; };
 const bgOf=el=>{ let stack=[]; for(let e=el;e;e=e.parentElement){ const c=parse(getComputedStyle(e).backgroundColor); if(c&&c[3]>0){ stack.push(c); if(c[3]>=1) break; } }
   const base=parse(getComputedStyle(document.documentElement).backgroundColor)||[1,1,1,1]; let out=(stack.length&&stack[stack.length-1][3]>=1)?stack.pop():base;
   while(stack.length){ const c=stack.pop(); out=[0,1,2].map(i=>c[i]*c[3]+out[i]*(1-c[3])).concat(1); } return out; };
 const L=c=>.2126*lin(c[0])+.7152*lin(c[1])+.0722*lin(c[2]);
 const ratio=(el)=>{ const f=parse(getComputedStyle(el).color), b=bgOf(el); const fb=[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])); const a=L(fb),c=L(b); return (Math.max(a,c)+.05)/(Math.min(a,c)+.05); };
 const SEL={main:'section:not(.hidden) .card p:not(.muted),section:not(.hidden) details.note li',muted:'section:not(.hidden) .muted',button:'section:not(.hidden) .btn',nav:'nav button',chip:'section:not(.hidden) .chip',primary:'section:not(.hidden) .btn.primary'};
 const out={};
 for(const [k,s] of Object.entries(SEL)){ const els=[...document.querySelectorAll(s)].filter(e=>e.offsetParent!==null&&e.textContent.trim()&&getComputedStyle(e).opacity==='1').slice(0,40);
   let worst=99, w=null; els.forEach(e=>{ const r=ratio(e); if(r<worst){ worst=r; w=(e.id||e.className||e.tagName)+' "'+e.textContent.trim().slice(0,30)+'"'; } }); out[k]=[Math.round(worst*100)/100,w,els.length]; }
 return out; }"""

OBSCURED = r"""()=>{ const el=document.activeElement; if(!el||el===document.body) return null; const r=el.getBoundingClientRect(); if(!r.width||!r.height) return null;
 const pts=[[r.left+r.width/2,r.top+r.height/2],[r.left+3,r.top+3],[r.right-3,r.top+3],[r.left+3,r.bottom-3],[r.right-3,r.bottom-3]];
 let seen=0; for(const [x,y] of pts){ if(x<0||y<0||x>innerWidth||y>innerHeight) continue; const h=document.elementFromPoint(x,y); if(h&&(el.contains(h)||h.contains(el))) seen++; }
 return seen?null:(el.id||el.className||el.tagName)+' "'+(el.textContent||'').trim().slice(0,30)+'"'; }"""


def settings(pg, theme='midnight', cb=False, tools=None):
    pg.evaluate("localStorage.clear()")
    pg.evaluate("s=>localStorage.setItem('ppFinalSettings',JSON.stringify(s))", {'theme': theme, 'cb': cb, 'tools': tools or {}})
    pg.reload(); pg.wait_for_timeout(150)


def tabs(pg):
    return pg.evaluate("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.t)")


def go(pg, t):
    pg.click(f'#nav button[data-t="{t}"]'); pg.wait_for_timeout(60)


def start_sprint(pg):
    go(pg, 'sprint')
    for _ in range(3):  # other add-ons may offer to resume an unfinished quiz first: start fresh
        if pg.is_visible('#sprintArea #opts'): return
        if pg.locator('#sprintArea [data-r="no"]').count() and pg.is_visible('#sprintArea [data-r="no"]'): pg.click('#sprintArea [data-r="no"]'); pg.wait_for_timeout(80); continue
        if pg.is_visible('#sprintGo'): pg.click('#sprintGo'); pg.wait_for_timeout(80)
    pg.wait_for_selector('#sprintArea #opts', timeout=3000)


def run_axe(pg, axe, label):
    if not axe: return
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=axe)
    for t in tabs(pg):
        go(pg, t)
        if t == 'settings':
            pg.click('#ltOpenAll')
        for v in pg.evaluate(AXE_RUN):
            fails.append(f"axe {label} tab={t}: [{v['impact']}] {v['id']}: {v['help']}\n      " + '\n      '.join(v['nodes']))
    # mid-quiz, after answering, and the results screen
    start_sprint(pg)
    for stage in ('question', 'answered'):
        for v in pg.evaluate(AXE_RUN):
            fails.append(f"axe {label} sprint {stage}: [{v['impact']}] {v['id']}: {v['help']}\n      " + '\n      '.join(v['nodes']))
        if stage == 'question': pg.keyboard.press('1'); pg.wait_for_timeout(60)


def main():
    axe = get_axe()
    url, tmp = build()
    if not url: return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in ((1200, 900), (390, 844)):
            pg = b.new_page(viewport={'width': w, 'height': h}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url)
            pg.set_default_timeout(8000)
            # ---- axe on every enabled tab, dark + light ----
            try:
                for theme in ('midnight', 'l-paper'):
                    settings(pg, theme); run_axe(pg, axe, f'{w}px {theme}')
                settings(pg, 'midnight', cb=True); run_axe(pg, axe, f'{w}px colorblind') if w == 1200 else None

            except Exception as e:
                fails.append(f'{w}px section "axe on every enabled tab, dark + light" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- structure: skip link, live region, tablist ----
            try:
                settings(pg)
                st = pg.evaluate("""()=>({skip:!!document.querySelector('a.a11y-skip'),live:(document.getElementById('a11yLive')||{}).getAttribute?.('aria-live'),
                  role:document.getElementById('nav').getAttribute('role'),tabs:[...document.querySelectorAll('#nav button')].every(b=>b.getAttribute('role')==='tab'&&b.hasAttribute('aria-selected')),
                  fab:(document.getElementById('ltBreathe')||{}).getAttribute?.('aria-label')})""")
                if not (st['skip'] and st['live'] == 'polite' and st['role'] == 'tablist' and st['tabs']): fails.append(f'{w}px structure: {st}')
                if st['fab'] is None: fails.append(f'{w}px: 🫁 button has no aria-label')
                pg.keyboard.press('Tab')
                if not pg.evaluate("document.activeElement.classList.contains('a11y-skip')"): fails.append(f'{w}px: first Tab is not the skip link')
                pg.keyboard.press('Enter')
                if pg.evaluate("document.activeElement.id") != 'plan': fails.append(f'{w}px: skip link did not move focus to the open tab')
                # tablist arrows
                pg.focus('#nav button.on'); pg.keyboard.press('ArrowRight')
                nxt = pg.evaluate("document.activeElement.dataset.t")
                pg.keyboard.press('Enter'); pg.wait_for_timeout(50)
                if pg.evaluate("document.querySelector('#nav button.on').dataset.t") != nxt or pg.evaluate("document.querySelector('#nav button.on').getAttribute('aria-selected')") != 'true':
                    fails.append(f'{w}px: ArrowRight+Enter on the tab bar did not open the next tab')
                pg.keyboard.press('Home')
                if pg.evaluate("document.activeElement.dataset.t") != tabs(pg)[0]: fails.append(f'{w}px: Home on the tab bar')

            except Exception as e:
                fails.append(f'{w}px section "structure: skip link, live region, tabli" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- keyboard quiz ----
            try:
                start_sprint(pg)
                rg = pg.evaluate("""()=>{ const g=document.getElementById('opts'); const s=document.getElementById(g.getAttribute('aria-labelledby'));
                   return {role:g.getAttribute('role'),stem:s&&s.classList.contains('q'),radios:[...g.querySelectorAll('.opt')].map(b=>b.getAttribute('role')+':'+b.getAttribute('aria-checked'))}}""")
                if rg['role'] != 'radiogroup' or not rg['stem'] or any(r != 'radio:false' for r in rg['radios']): fails.append(f'{w}px radiogroup: {rg}')
                pg.focus('#nav button.on')
                for _ in range(60):
                    pg.keyboard.press('Tab')
                    if pg.evaluate("!!document.activeElement.closest('#opts')"): break
                else:
                    fails.append(f'{w}px: Tab never reached an answer option')
                pg.keyboard.press('ArrowDown')
                k = pg.evaluate("document.activeElement.dataset.k")
                if k != '1': fails.append(f'{w}px: ArrowDown in options went to {k}')
                pg.keyboard.press('Space'); pg.wait_for_timeout(150)
                ans = pg.evaluate("""()=>({ans:quiz.answered,checked:document.querySelector('#opts .opt[data-k="1"]').getAttribute('aria-checked'),
                   live:(document.getElementById('a11yLive')||{}).textContent||'',focus:document.activeElement.id})""")
                if not ans['ans'] or ans['checked'] != 'true': fails.append(f'{w}px: Space did not answer / aria-checked: {ans}')
                if not ans['live'].startswith(('Correct', 'Incorrect')): fails.append(f'{w}px: live region after answer: {ans["live"]!r}')
                if ans['focus'] != 'nextBtn': fails.append(f'{w}px: focus after answering is {ans["focus"]!r}, expected Next')
                pg.keyboard.press('Enter'); pg.wait_for_timeout(120)
                q2 = pg.evaluate("({i:quiz.i,f:!!document.activeElement.closest('#opts')})")
                if q2['i'] != 1 or not q2['f']: fails.append(f'{w}px: Enter on Next / focus on the new question: {q2}')
                pg.keyboard.press('Enter'); pg.wait_for_timeout(100)
                if not pg.evaluate("quiz.answered"): fails.append(f'{w}px: Enter on an option did not answer')
                # timer warning
                pg.evaluate("quiz.seconds=61"); pg.wait_for_timeout(1700)
                if 'minute' not in pg.evaluate("document.getElementById('a11yLive').textContent"): fails.append(f'{w}px: no one-minute timer warning')
                pg.click('#quitBtn')

            except Exception as e:
                fails.append(f'{w}px section "keyboard quiz" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- Escape: calculator (turned on through the Settings card), look-up, toast, breathe ----
            try:
                go(pg, 'settings'); pg.click('#ltOpenAll')
                for tool in ('calc', 'breathe'):
                    pg.locator(f'#ltCard label:has(input[data-tool="{tool}"])').click()
                pg.click('#ltCalcBtn')
                if not pg.is_visible('#ltCalc'): fails.append(f'{w}px: calculator did not open')
                if pg.evaluate("document.activeElement.id") != 'ltCi': fails.append(f'{w}px: calculator input not focused on open')
                pg.keyboard.press('Escape')
                if pg.is_visible('#ltCalc'): fails.append(f'{w}px: Escape did not close the calculator')
                if pg.evaluate("document.activeElement.id") != 'ltCalcBtn': fails.append(f'{w}px: focus did not return to the 🧮 button')
                pg.click('#lkBtn'); pg.keyboard.press('Escape')
                if pg.is_visible('#lkPop'): fails.append(f'{w}px: Escape did not close look-up')
                pg.evaluate("window.__lt.toast('🧘 <b>Test toast</b> hello')"); pg.wait_for_timeout(200)
                if 'Test toast' not in pg.evaluate("document.getElementById('a11yLive').textContent"): fails.append(f'{w}px: toast not announced')
                pg.keyboard.press('Escape')
                if pg.locator('.lttoast').count(): fails.append(f'{w}px: Escape did not close the toast')
                pg.click('#ltBreathe'); pg.wait_for_timeout(100)
                if pg.evaluate("document.querySelector('.breath')?.getAttribute('role')") != 'dialog': fails.append(f'{w}px: breathe overlay is not a dialog')
                pg.keyboard.press('Escape')
                if pg.locator('.breath').count(): fails.append(f'{w}px: Escape did not close the breathing overlay')

            except Exception as e:
                fails.append(f'{w}px section "Escape: calculator (turned on through th" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- WCAG 2.4.11: focus not obscured by sticky bars / floating buttons (tools with FABs are on) ----
            try:
                for t in ('notes', 'settings', 'trap'):
                    if t not in tabs(pg): continue
                    go(pg, t)
                    if t == 'notes': pg.click('#openAll')
                    pg.focus(f'#nav button[data-t="{t}"]')
                    for i in range(45):
                        pg.keyboard.press('Tab'); pg.wait_for_timeout(25)
                        o = pg.evaluate(OBSCURED)
                        if o: fails.append(f'{w}px {t}: focused element fully hidden: {o}'); break
                go(pg, 'settings'); pg.click('#ltOpenAll')
                for tool in ('calc', 'breathe'):
                    pg.locator(f'#ltCard label:has(input[data-tool="{tool}"])').click()
                if pg.is_visible('#ltCalcBtn') or pg.is_visible('#ltBreathe'): fails.append(f'{w}px: turning tools off left floating buttons')

            except Exception as e:
                fails.append(f'{w}px section "WCAG 2.4.11: focus not obscured by stick" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- target size: visible buttons >= 44 px tall (our rule), anything clickable >= 24 px (WCAG 2.5.8) ----
            try:
                for t in tabs(pg):
                    go(pg, t)
                    small = pg.evaluate("""()=>[...document.querySelectorAll('button,[role=button],[role=tab],input[type=checkbox],select')].filter(e=>e.offsetParent!==null&&!e.closest('.sw')).map(e=>{const r=e.getBoundingClientRect();
                       const need=e.matches('input')?24:44; const lab=e.matches('input')&&e.closest('label'); const rr=lab?lab.getBoundingClientRect():r; return Math.max(r.height,rr.height)<need-0.5?(e.id||e.className||e.tagName)+' '+Math.round(r.width)+'x'+Math.round(r.height)+' "'+e.textContent.trim().slice(0,20)+'"':null}).filter(Boolean)""")
                    if small: fails.append(f'{w}px tab {t}: small targets: ' + '; '.join(small[:6]))

            except Exception as e:
                fails.append(f'{w}px section "target size: visible buttons >= 44 px ta" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- summary checkbox moved out of <summary>, still marks done ----
            try:
                if 'notes' in tabs(pg):
                    go(pg, 'notes')
                    r = pg.evaluate("""()=>{ const d=document.querySelector('#notes details.note'); d.open=true; const inSum=document.querySelectorAll('#notes summary input').length;
                       const cb=d.querySelector('label.a11yDone input.dn'); if(!cb) return {inSum,cb:false}; cb.click(); const m=d.querySelector('summary .a11yDnMark').classList.contains('on'); cb.click();
                       return {inSum,cb:true,m,done:d.classList.contains('isdone')}; }""")
                    if r.get('inSum') or not r.get('cb') or not r.get('m') or r.get('done'): fails.append(f'{w}px notes done-checkbox: {r}')

            except Exception as e:
                fails.append(f'{w}px section "summary checkbox moved out of <summary>," crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- reduced motion without the calm tool ----
            try:
                pg.emulate_media(reduced_motion='reduce')
                d = pg.evaluate("()=>{ const e=document.createElement('div'); e.style.transition='opacity 2s'; document.body.appendChild(e); const v=parseFloat(getComputedStyle(e).transitionDuration); e.remove(); return v; }")
                if d > 0.01: fails.append(f'{w}px: prefers-reduced-motion not honored (transition {d}s)')
                pg.emulate_media(reduced_motion='no-preference')

            except Exception as e:
                fails.append(f'{w}px section "reduced motion without the calm tool" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- BDA: no justified text, line height >= 1.5 in notes, no italics with easyfont, no pure white on black ----
            try:
                if 'notes' in tabs(pg):
                    settings(pg, 'midnight', tools={'easyfont': True}); go(pg, 'notes'); pg.click('#openAll')
                    bda = pg.evaluate("""()=>{ const n=document.querySelector('#notes details.note li'); if(n) n.insertAdjacentHTML('beforeend',' <em id="a11yEm">emph</em>');
                       const els=[...document.querySelectorAll('#notes details.note *')].filter(e=>e.offsetParent!==null);
                       const just=els.filter(e=>getComputedStyle(e).textAlign==='justify').length;
                       const lh=[...document.querySelectorAll('#notes details.note li')].filter(e=>e.offsetParent!==null).map(e=>{const s=getComputedStyle(e); return parseFloat(s.lineHeight)/parseFloat(s.fontSize);});
                       const em=document.getElementById('a11yEm'); const it=em?getComputedStyle(em).fontStyle:'none'; em&&em.remove();
                       return {just,minlh:lh.length?Math.min(...lh):9,it}; }""")
                    if bda['just'] or bda['minlh'] < 1.5 or bda['it'] == 'italic': fails.append(f'{w}px BDA notes: {bda}')
                settings(pg, 'mono')
                ink = pg.evaluate("[getComputedStyle(document.body).color,getComputedStyle(document.body).backgroundColor]")
                if ink[0] == 'rgb(255, 255, 255)' and ink[1] == 'rgb(0, 0, 0)': fails.append(f'{w}px: high-contrast theme is pure white on pure black')

            except Exception as e:
                fails.append(f'{w}px section "BDA: no justified text, line height >= 1" crashed: {type(e).__name__}: {str(e)[:300]}')
            # ---- contrast measured in every light theme (and light + colorblind) ----
            try:
                if w == 1200:
                    for th in LIGHT + ['l-paper+cb']:
                        settings(pg, th.split('+')[0], cb=th.endswith('+cb'))
                        for t in [x for x in ('plan', 'notes', 'settings', 'hacks', 'games', 'cheat') if x in tabs(pg)]:
                            go(pg, t)
                            cr = pg.evaluate(CONTRAST)
                            if os.environ.get('A11Y_VERBOSE'): print('  contrast', th, t, {k: v[0] for k, v in cr.items()})
                            for k, (r, who, n) in cr.items():
                                if n and r < 4.5: fails.append(f'contrast {th} tab={t} {k}: {r}:1 at {who}')

            except Exception as e:
                fails.append(f'{w}px section "contrast measured in every light theme (" crashed: {type(e).__name__}: {str(e)[:300]}')
            if errs: fails.extend(f'{w}px page error: {e}' for e in errs)
            print(f'[{w}px] done at {time.time()-t0:.0f}s, {len(errs)} page errors')
            pg.close()

        # ---- copy of the sample with the new helper fields stripped ----
        url2, tmp2 = build(stripped=True)
        if url2:
            pg = b.new_page(viewport={'width': 390, 'height': 844}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url2); settings(pg)
            for t in tabs(pg): go(pg, t)
            start_sprint(pg); pg.keyboard.press('1')
            if pg.evaluate("document.getElementById('opts').getAttribute('role')") != 'radiogroup': fails.append('stripped: radiogroup missing')
            if errs: fails.extend(f'stripped page error: {e}' for e in errs)
            print('[stripped] done')
        shutil.rmtree(tmp2, ignore_errors=True)
        b.close()
    shutil.rmtree(tmp, ignore_errors=True)


main()
print(f'time {time.time()-t0:.0f}s')
print('PASS' if not fails else 'FAIL:\n' + '\n'.join(fails))
sys.exit(1 if fails else 0)
