"""Build the sample arcade and smoke-test it in headless Chromium (desktop + 390 px phone).
Usage: python3 tests/run_tests.py                  sample profile only
       python3 tests/run_tests.py --preset NAME    sample units with a preset from references/presets/
       python3 tests/run_tests.py --all-presets    sample profile, then every preset
(needs: pip install playwright python-pptx pillow && playwright install chromium)
"""
import os, subprocess, sys, json, shutil, tempfile, copy
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
PRESETS = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'presets')


def preset_work(name):
    """Copy the sample work folder and swap in a preset, keeping the sample's units, exam size and name."""
    tmp = tempfile.mkdtemp(prefix='arcade-' + name + '-')
    work = os.path.join(tmp, 'work')
    shutil.copytree(WORK, work, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    sample = json.load(open(os.path.join(WORK, 'profile.json'), encoding='utf-8'))
    prof = copy.deepcopy(json.load(open(os.path.join(PRESETS, name + '.json'), encoding='utf-8')))
    prof['units'] = sample.get('units', [])
    prof.setdefault('exam', {})['total'] = (sample.get('exam') or {}).get('total', 20)
    prof['arcade_name'] = '[Sample] ' + prof.get('arcade_name', name)
    json.dump(prof, open(os.path.join(work, 'profile.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return work, prof, tmp


def check_maker(pg, label):
    """🧩 Profile maker: pick a preset, fill the form, make a code, and decode it."""
    import base64
    f = []
    pg.click('#pmBox > summary')
    if not pg.is_visible('#pmPreset'): return [f'{label}: profile maker did not open']
    pg.select_option('#pmPreset', 'nursing-mental-health')
    pg.fill('#pmSubject', '[Sample] Psych Nursing'); pg.fill('#pmTotal', '60'); pg.fill('#pmMin', '90')
    pg.click('#pmScope button[data-v="topic-list"]'); pg.click('#pmDrugs button[data-v="classes"]')
    pg.locator('#pmTabs label:has(input[data-tab="games"])').click()
    for c in ('audio', 'time'): pg.locator(f'#pmCats label:has(input[data-cat="{c}"])').click()
    pg.fill('#pmHow', 'stories and tables')
    pg.click('#pmMake')
    code = pg.input_value('#pmCode')
    if not code.startswith('STUDYPROFILE-'): return [f'{label}: maker code missing']
    p = json.loads(base64.b64decode(code[len('STUDYPROFILE-'):]).decode('utf-8'))
    want = {'preset': 'nursing-mental-health', 'subject': '[Sample] Psych Nursing'}
    for k, v in want.items():
        if p.get(k) != v: f.append(f'{label}: maker {k}={p.get(k)!r}')
    checks = [(p['scope']['mode'], 'topic-list'), (p['drugs']['content'], 'classes'), (p['exam']['total'], 60),
              (p['exam']['mock_minutes'], 90), (p['tabs']['games'], False), (p['tabs']['mock'], True),
              (sorted(p['learner']['categories']), ['audio', 'time']), (p['learner']['tools'].get('xtime'), '1.5'),
              (p['learner']['tools'].get('readbtn'), True), (p['learner']['how_i_learn'], 'stories and tables'),
              (p['units'], []), ((p.get('challenge') or {}).get('scenario'), '💬 Therapeutic Response')]
    for got, exp in checks:
        if got != exp: f.append(f'{label}: maker expected {exp!r}, got {got!r}')
    pg.click('#pmReset'); pg.evaluate("document.getElementById('pmBox').open=false")
    return f


def run(work, label, prof=None):
    env = dict(os.environ, ARCADE_WORK=work)
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True)
    summary = [l for l in r.stdout.splitlines() if l.startswith('Q ')]
    print(f'[{label}] build:', summary[0][:120] if summary else (r.stderr[-800:] or r.stdout[-400:]))
    if r.returncode: return [f'{label}: BUILD FAILED']
    fails = []
    page = os.path.join(work, 'site', 'index.html')
    if prof:  # preset checks on the built page: switched-off tabs gone, challenge labels applied
        htm = open(page, encoding='utf-8').read()
        for t, on in (prof.get('tabs') or {}).items():
            if on is False and f'data-t="{t}"' in htm: fails.append(f'{label}: tab {t} should be off')
        ch = prof.get('challenge') or {}
        if (prof.get('tabs') or {}).get('cpq', True):
            for k in ('tab', 'why', 'scenario'):
                if ch.get(k) and ch[k] not in htm: fails.append(f'{label}: challenge.{k} label missing')
    from playwright.sync_api import sync_playwright
    page_url = Path(page).as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for vp in ({'width': 1200, 'height': 900}, {'width': 390, 'height': 844}):
            pg = b.new_page(viewport=vp); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(page_url); pg.evaluate('localStorage.clear()'); pg.reload()
            tabs = pg.evaluate("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.t)")
            for t in tabs:
                pg.click(f'#nav button[data-t="{t}"]')
                if not pg.is_visible('#' + t): fails.append(f'{label}: tab {t} not visible')
            if 'sprint' in tabs:
                pg.click('#nav button[data-t="sprint"]'); pg.click('#sprintGo'); pg.keyboard.press('1'); pg.keyboard.press('Enter')
            if 'test' in tabs:
                pg.click('#nav button[data-t="test"]'); pg.click('#testGo'); pg.keyboard.press('1')
                if pg.locator('#testSetup .xsRow button').count():
                    for sel, want in (('#testSetup .xsRow button[data-n="S:review"]', 3), ('#testSetup .xsRow button[data-n="S:review:r2"]', 2)):
                        pg.click('#nav button[data-t="test"]'); pg.evaluate("document.querySelector('#testArea .btn, #testArea button') && 0")
                        pg.evaluate("$('testSetup').classList.remove('hidden')"); pg.click(sel); pg.click('#testGo')
                        got = pg.evaluate("(document.querySelector('#testArea').innerText.match(/Q \\d+\\/(\\d+)/)||[])[1]")
                        if str(got) != str(want): fails.append(f'{label}: question set {sel} gave {got} questions, expected {want}')
                    pg.click('#nav button[data-t="sprint"]'); pg.click('#sprintCh button[data-c="S:review"]'); pg.click('#sprintGo')
                    if 'Sample' not in pg.inner_text('#sprintArea'): fails.append(f'{label}: question-set sprint did not start')
            if 'cpq' in tabs:
                pg.click('#nav button[data-t="cpq"]')
                for m in ('clinical', 'both', 'patho'): pg.click(f'#cpMode button[data-m="{m}"]')
            if 'games' in tabs:
                pg.click('#nav button[data-t="games"]')
                for i in range(pg.locator('#gMenu .gcard').count()):
                    pg.evaluate('gMenu()'); pg.locator('#gMenu .gcard').nth(i).click(); pg.wait_for_timeout(150)
            if 'settings' in tabs:
                pg.click('#nav button[data-t="settings"]'); pg.click('#ltOpenAll')
                for el in pg.locator('#ltCard label:has(input[data-tool])').all(): el.click()
                for v in ('l-paper', 'midnight'): pg.locator(f'#stTheme button[data-v="{v}"]').click()
                for v in ('cls', 'name', 'both'): pg.locator(f'#stRx button[data-v="{v}"]').click()
                pg.click('#ltReset')
                fails += check_maker(pg, f"{label} {vp['width']}px")
            if 'terms' in tabs:
                pg.click('#nav button[data-t="terms"]'); pg.fill('#tSearch', 'a'); pg.click('#tQuiz')
            pg.click('#nav button[data-t="plan"]')
            pg.screenshot(path=os.path.join(work, f"shot_{vp['width']}.png"))
            if errs: fails += [f"{label} {vp['width']}px: {e}" for e in errs]
            print(f"[{label}] {vp['width']}px: {len(tabs)} tabs checked, {len(errs)} page errors")
        b.close()
    return fails


args = sys.argv[1:]
fails = []
if '--preset' in args:
    names = [args[args.index('--preset') + 1]]
elif '--all-presets' in args:
    fails += run(WORK, 'sample')
    names = sorted(f[:-5] for f in os.listdir(PRESETS) if f.endswith('.json'))
else:
    fails += run(WORK, 'sample'); names = []
for n in names:
    w, prof, tmp = preset_work(n)
    try:
        fails += run(w, n, prof)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
print('PASS' if not fails else 'FAIL:\n' + '\n'.join(fails))
sys.exit(1 if fails else 0)
