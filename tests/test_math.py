"""🔢 math_ext tests: dosage practice (steps, dimtrack), rangebar, formulas, unitcolor, 💊 drug cards, 🏷️ label-the-diagram.
Builds into its own temp copies of the sample (honors ARCADE_ADDONS; else loads all add-ons) and drives the page with Playwright.
Usage: python tests/test_math.py   → prints PASS
"""
import os, sys, json, shutil, subprocess, tempfile, base64, re
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def check(ok, msg):
    if not ok: FAILS.append(msg); print('  FAIL', msg)


def copy_work(tag):
    tmp = tempfile.mkdtemp(prefix='arc_math_' + tag + '_')
    w = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, w, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    return w


def jload(p): return json.load(open(p, encoding='utf-8'))
def jsave(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300"><rect width="400" height="300" fill="#f4f4f4"/>'
       '<circle cx="200" cy="150" r="90" fill="#e57373"/><rect x="20" y="20" width="120" height="40" fill="#ccc"/>'
       '<rect x="260" y="20" width="120" height="40" fill="#ccc"/><rect x="140" y="250" width="120" height="40" fill="#ccc"/></svg>')
SVG_URI = 'data:image/svg+xml;base64,' + base64.b64encode(SVG.encode()).decode()
LABELS = [{'x': 5, 'y': 6.7, 'w': 30, 'h': 13.3, 'label': '[Sample] Left atrium'},
          {'x': 65, 'y': 6.7, 'w': 30, 'h': 13.3, 'label': '[Sample] Right atrium'},
          {'x': 35, 'y': 83.3, 'w': 30, 'h': 13.3, 'label': '[Sample] Apex'}]


def make_main():
    w = copy_work('main')
    p = os.path.join(w, 'out', 'S12.json'); d = jload(p)
    d['drugs'] = [{'class': 'ACE inhibitors', 'names': ['lisinopril'], 'action': '[Sample] Relaxes blood vessels by blocking angiotensin II.',
                   'effects': ['[Sample] Dry cough'], 'nursing': ['[Sample] Check blood pressure first'], 'teaching': ['[Sample] Rise slowly']},
                  {'class': '[Sample] Beta blockers', 'names': ['[Sample] metoprolol'], 'action': '[Sample] Slows the heart rate.',
                   'effects': ['[Sample] Slow pulse'], 'nursing': ['[Sample] Hold if pulse is low'], 'teaching': []}]
    d['diagrams'] = [{'title': '[Sample] Heart', 'img': SVG_URI, 'labels': LABELS}]
    d['notes'][0]['html'] += f'<div class="pic" data-desc="[Sample] heart" data-labels=\'{json.dumps(LABELS)}\'><img src="{SVG_URI}" alt=""></div>'
    jsave(p, d)
    return w


def strip_new(w, subject, drugs_none):
    for f in Path(w, 'out').glob('S*.json'):
        d = jload(f)
        for k in ('calc', 'labs', 'map', 'drugs', 'diagrams'): d.pop(k, None)
        for n in d.get('notes', []):
            for k in ('big', 'simple', 'words', 'rules', 'talk', 'why', 'vo'): n.pop(k, None)
            n['html'] = re.sub(r'<span data-lab="[^"]*">([^<]*)</span>', r'\1', n['html'])
        jsave(f, d)
    pr = jload(os.path.join(w, 'profile.json')); pr.pop('formulas', None); pr['subject'] = subject
    if drugs_none: pr['drugs']['content'] = 'none'
    jsave(os.path.join(w, 'profile.json'), pr)


def build(w):
    env = dict(os.environ, ARCADE_WORK=w, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode: print(r.stdout[-1500:], r.stderr[-2500:]); raise SystemExit('BUILD FAILED')
    return Path(w, 'site', 'index.html').as_uri()


def tool(pg, tid, want=True):
    pg.click('#nav button[data-t="settings"]')
    pg.evaluate("document.querySelectorAll('#ltCard details.tcat').forEach(d=>d.open=true)")
    box = pg.locator(f'#ltCard input[data-tool="{tid}"]')
    if box.is_checked() != want: pg.locator(f'#ltCard label:has(input[data-tool="{tid}"])').click()
    check(box.is_checked() == want, f'{tid} switch did not turn {"on" if want else "off"}')
    check(pg.evaluate(f'document.body.classList.contains("t-{tid}")') == want, f'body class t-{tid} wrong')


def tab(pg, t): pg.click(f'#nav button[data-t="{t}"]')


def open_page(b, url, vp):
    ctx = b.new_context(viewport=vp); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(300)
    return ctx, pg, errs


def main_checks(b, url, vp, light):
    lab = f'[main {vp["width"]}{" light" if light else ""}]'; print(lab)
    ctx, pg, errs = open_page(b, url, vp)
    if light:
        tab(pg, 'settings'); pg.click('#stTheme button[data-v^="l-"]'); check(pg.evaluate('document.body.classList.contains("light")'), lab + ' light theme')
    # ----- dosage practice, steps off -----
    tab(pg, 'test')
    check(pg.is_visible('#mpCard'), lab + ' dosage card missing')
    prob = pg.evaluate('window.__math.problems()[0]')
    pg.fill('#mpBox .mpin', '10'); pg.click('#mpBox [data-mp="checkA"]')
    check('Right' in pg.inner_text('#mpBox .mpfb'), lab + ' answer 10 not accepted')
    check(pg.locator('#mpBox .mpst').count() == len(prob['steps']), lab + ' steps not all shown after right answer')
    # ----- steps on -----
    tool(pg, 'steps'); tab(pg, 'test')
    check(pg.locator('#mpBox [data-mp="next"]').first.is_visible(), lab + ' steps: no Next step button')
    pg.click('#mpBox [data-mp="try"]'); pg.fill('#mpBox .mpin', '505'); pg.click('#mpBox [data-mp="check"]')
    check(pg.locator('#mpBox .mpst').count() == 1, lab + ' steps: 505 is within 1% of 500 and should reveal step 1')
    pg.fill('#mpBox .mpin', '3'); pg.click('#mpBox [data-mp="check"]')
    check(pg.locator('#mpBox .mpst').count() == 1 and 'Not yet' in pg.inner_text('#mpBox .mpfb'), lab + ' steps: wrong value accepted')
    n = 0
    while pg.locator('#mpBox .mpans').count() == 0 and n < 10:
        pg.locator('#mpBox .mpctl [data-mp="next"]').click(); n += 1
    lis = pg.locator('#mpBox .mpst')
    check(lis.count() == len(prob['steps']), lab + f' steps: revealed {lis.count()} of {len(prob["steps"])}')
    for i in range(lis.count()):
        check(pg.locator('#mpBox .mpst').nth(i).locator('.mpu').inner_text().strip() != '', lab + f' step {i+1} has no unit')
    fin = float(pg.get_attribute('#mpBox .mpans', 'data-final')); last = float(lis.nth(lis.count() - 1).locator('.mpv').inner_text())
    check(abs(fin - prob['answer']) < 1e-9 and abs(last - prob['answer']) < 1e-9, lab + ' final value does not match answer')
    check(prob['unit'] in pg.inner_text('#mpBox .mpans'), lab + ' answer unit missing')
    # ----- dimtrack -----
    tool(pg, 'dimtrack'); tab(pg, 'test')
    check(pg.locator('#mpBox .mptrack .mpfr').count() == len(prob['track']), lab + ' dimtrack tiles')
    check(pg.locator('#mpBox .mtu.x').count() == 2, lab + ' dimtrack: mg should cancel (2 struck units)')
    check(abs(float(pg.get_attribute('#mpBox .mpres', 'data-val')) - prob['answer']) < 1e-6, lab + ' dimtrack result != answer')
    check('mL' in pg.inner_text('#mpBox .mpres'), lab + ' dimtrack result unit')
    tool(pg, 'calm'); tab(pg, 'test')
    check(pg.evaluate("getComputedStyle(document.querySelector('#mpBox .mtu.x'),'::after').animationName") == 'none', lab + ' calm should stop the strike animation')
    tool(pg, 'calm', False); tool(pg, 'dimtrack', False); tool(pg, 'steps', False); tab(pg, 'test')
    check(pg.locator('#mpBox .mptrack').count() == 0 and pg.locator('#mpBox [data-mp="checkA"]').count() == 1, lab + ' steps/dimtrack off did not restore')
    # ----- rangebar + unitcolor -----
    tab(pg, 'notes'); pg.evaluate("document.querySelectorAll('#notes details.note').forEach(d=>d.open=true)")
    pg.wait_for_timeout(700); before = pg.inner_html("#notes")
    tool(pg, 'rangebar'); tab(pg, 'notes')
    nlab = pg.locator('#notes [data-lab]').count()
    check(pg.locator('#notes .mrb').count() == nlab and nlab > 0, lab + f' rangebar: {pg.locator("#notes .mrb").count()} bars for {nlab} values')
    first = pg.locator('#notes .mrb').first
    check('mrb-high' in first.get_attribute('class') and 'high' in first.get_attribute('aria-label'), lab + ' Potassium 6.2 should be high')
    c1 = pg.evaluate("getComputedStyle(document.querySelector('.mrbz .z3')).backgroundColor")
    tab(pg, 'settings'); pg.locator('label:has(#stCb)').click()
    c2 = pg.evaluate("getComputedStyle(document.querySelector('.mrbz .z3')).backgroundColor")
    check(c1 != c2, lab + ' rangebar colors should change in colorblind mode'); pg.locator('label:has(#stCb)').click()
    tool(pg, 'unitcolor'); tab(pg, 'notes')
    cls = pg.evaluate("[...document.querySelectorAll('#notes .mu')].map(e=>e.className+':'+e.textContent)")
    check(any('u-mg' in c for c in cls) and any('u-ml' in c for c in cls) and any('u-meq' in c for c in cls), lab + f' unitcolor classes {cls[:6]}')
    check(pg.locator('button .mu, input .mu, .opt .mu').count() == 0, lab + ' unitcolor wrapped inside a button')
    # quiz text gets colored too (observer)
    tab(pg, 'sprint'); pg.click('#sprintGo'); pg.wait_for_timeout(100)
    check(pg.locator('#sprintArea .q').count() == 1, lab + ' sprint did not start')
    tool(pg, 'unitcolor', False); tool(pg, 'rangebar', False); tab(pg, 'notes')
    check(pg.locator('.mu').count() == 0 and pg.locator('.mrb').count() == 0, lab + ' leftover unit/bar spans')
    check(pg.inner_html('#notes') == before, lab + ' notes HTML not restored after rangebar+unitcolor off')
    # ----- formulas -----
    tool(pg, 'calc'); tool(pg, 'formulas')
    fb = pg.locator('#mxFormBtn'); check(fb.is_visible(), lab + ' 📏 button missing')
    want = '166px' if vp['width'] < 520 else '186px'
    check(pg.evaluate("document.getElementById('mxFormBtn').style.bottom") == want, lab + ' 📏 slot ' + pg.evaluate("document.getElementById('mxFormBtn').style.bottom"))
    fb.click(); check(pg.locator('#mxForm tr').count() == 2, lab + ' formula rows (profile has 2)')
    pg.click('#mxFormX'); check(pg.locator('#mxForm').count() == 0, lab + ' formula card close')
    tool(pg, 'formulas', False); tool(pg, 'calc', False); check(pg.locator('#mxFormBtn, #mxForm').count() == 0, lab + ' 📏 left behind')
    # ----- drug cards -----
    tab(pg, 'flash'); check(pg.is_visible('#dxCard'), lab + ' drug card missing')
    pg.click('#dxCard [data-dx="study"]'); check('ACE inhibitors' in pg.inner_text('#dxArea') or 'Beta' in pg.inner_text('#dxArea'), lab + ' drug card front')
    pg.click('#dxFlipCard'); check('What it does' in pg.inner_text('#dxArea'), lab + ' drug card back')
    fc = pg.locator('#flashCount').inner_text()
    pg.click('#dxCard [data-dx="game"]'); pg.locator('#dxArea .dxo').first.click()
    check(pg.locator('#dxArea .dxo.r').count() == 1 and pg.locator('#dxArea .mpfb').inner_text() != '', lab + ' Which class? feedback')
    # ----- diagrams -----
    check(pg.is_visible('#dgCard'), lab + ' diagram card missing')
    check(pg.locator('#dgList button').count() == 2, lab + ' diagram list should have helper + pic-box diagram')
    pg.locator('#dgArea .dgb').first.click(); check(pg.locator('#dgArea .dgb').first.inner_text() == LABELS[0]['label'], lab + ' tap to reveal')
    pg.click('#dgArea [data-dg="type"]')
    for i, l in enumerate(LABELS):
        pg.fill('#dgArea .dgin', l['label'].replace('Left', 'Lef') if i == 0 else l['label']); pg.keyboard.press('Enter')
    check('All labeled' in pg.inner_text('#dgArea .mpfb') and '3 of 3' in pg.inner_text('#dgArea .mpfb'), lab + ' type the names: ' + pg.inner_text('#dgArea .mpfb'))
    check(pg.locator('#flashCount').inner_text() == fc, lab + ' typing in the label box changed the flashcards')
    tab(pg, 'notes'); pg.evaluate("document.querySelectorAll('#notes details.note').forEach(d=>d.open=true)")
    pg.locator('#notes .dgopen').first.click(); check(pg.locator('#notes .dgw .dgb').count() == 3, lab + ' inline label practice')
    pg.locator('#notes .dgopen').first.click(); check(pg.locator('#notes .dgw').count() == 0, lab + ' inline label practice close')
    check(not errs, lab + ' page errors: ' + '; '.join(errs[:3]))
    ctx.close()


def stripped_checks(b, url, nursing):
    lab = f'[stripped {"nursing" if nursing else "general"}]'; print(lab)
    for vp in ({'width': 1200, 'height': 900}, {'width': 390, 'height': 844}):
        ctx, pg, errs = open_page(b, url, vp)
        for t in ('steps', 'dimtrack', 'rangebar', 'formulas', 'unitcolor'): tool(pg, t)
        tab(pg, 'test'); check(pg.locator('#mpCard').count() == 0, lab + ' dosage card should hide')
        tab(pg, 'notes'); pg.evaluate("document.querySelectorAll('#notes details.note').forEach(d=>d.open=true)"); pg.wait_for_timeout(50)
        check(pg.locator('.mrb').count() == 0, lab + ' range bars without labs')
        check(pg.locator('#dgCard').count() == 0, lab + ' diagram card should hide')
        if nursing:
            check(pg.locator('#mxFormBtn').count() == 1, lab + ' nursing fallback 📏 missing')
            pg.click('#mxFormBtn'); check(pg.locator('#mxForm tr').count() >= 10 and 'built in' in pg.inner_text('#mxForm'), lab + ' nursing fallback list')
            check(pg.locator('#dxCard').count() == 1 and pg.locator('#dxCard [data-dx="game"]').count() == 0, lab + ' rx-markup drug cards (1 class, no game)')
        else:
            check(pg.locator('#mxFormBtn, #mxForm').count() == 0, lab + ' 📏 should not show without formulas')
            check(pg.locator('#dxCard').count() == 0, lab + ' drug cards should hide when drugs.content is none')
        for t in ('steps', 'dimtrack', 'rangebar', 'formulas', 'unitcolor'): tool(pg, t, False)
        check(pg.locator('.mu, .mrb, #mxFormBtn, #mxForm').count() == 0, lab + ' leftovers after off')
        check(not errs, lab + ' page errors: ' + '; '.join(errs[:3]))
        ctx.close()


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    wm = make_main(); um = build(wm)
    ws1 = copy_work('stripA'); strip_new(ws1, 'Nursing: Pathophysiology', False); us1 = build(ws1)
    ws2 = copy_work('stripB'); strip_new(ws2, '[Sample] General course', True); us2 = build(ws2)
    with sync_playwright() as p:
        b = p.chromium.launch()
        main_checks(b, um, {'width': 1200, 'height': 900}, False)
        main_checks(b, um, {'width': 390, 'height': 844}, True)
        stripped_checks(b, us1, True)
        stripped_checks(b, us2, False)
        b.close()
    for w in (wm, ws1, ws2): shutil.rmtree(os.path.dirname(w), ignore_errors=True)
    if FAILS:
        print(f'FAIL ({len(FAILS)})'); sys.exit(1)
    print('PASS')
