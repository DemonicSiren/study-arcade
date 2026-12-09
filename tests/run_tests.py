"""Build the sample arcade and smoke-test it in headless Chromium (desktop + 390 px phone).
Usage: python3 tests/run_tests.py            (needs: pip install playwright python-pptx pillow && playwright install chromium)
"""
import os, subprocess, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'examples', 'sample-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
env = dict(os.environ, ARCADE_WORK=WORK)
r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True)
summary=[l for l in r.stdout.splitlines() if l.startswith('Q ')]
print('build:', summary[0][:120] if summary else (r.stderr[-800:] or r.stdout[-400:]))
if r.returncode: sys.exit('BUILD FAILED')
from playwright.sync_api import sync_playwright
page_url = 'file://' + os.path.join(WORK, 'site', 'index.html')
fails = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for vp in ({'width': 1200, 'height': 900}, {'width': 390, 'height': 844}):
        pg = b.new_page(viewport=vp); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(page_url); pg.evaluate('localStorage.clear()'); pg.reload()
        tabs = pg.evaluate("[...document.querySelectorAll('#nav button')].map(b=>b.dataset.t)")
        for t in tabs:
            pg.click(f'#nav button[data-t="{t}"]')
            if not pg.is_visible('#' + t): fails.append(f'tab {t} not visible')
        if 'sprint' in tabs:
            pg.click('#nav button[data-t="sprint"]'); pg.click('#sprintGo'); pg.keyboard.press('1'); pg.keyboard.press('Enter')
        if 'test' in tabs:
            pg.click('#nav button[data-t="test"]'); pg.click('#testGo'); pg.keyboard.press('1')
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
        if 'terms' in tabs:
            pg.click('#nav button[data-t="terms"]'); pg.fill('#tSearch', 'a'); pg.click('#tQuiz')
        pg.click('#nav button[data-t="plan"]')
        pg.screenshot(path=os.path.join(WORK, f"shot_{vp['width']}.png"))
        if errs: fails += [f"{vp['width']}px: {e}" for e in errs]
        print(f"{vp['width']}px: {len(tabs)} tabs checked, {len(errs)} page errors")
    b.close()
print('PASS' if not fails else 'FAIL:\n' + '\n'.join(fails))
sys.exit(1 if fails else 0)
