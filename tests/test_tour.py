"""Tests for tour_ext (👋 welcome tour + ✅ Start here card): opens on first visit, Next/Back/Esc/keyboard,
skips missing tabs, remembered after reload, replay from Settings, Start here ticks (exam date, Sprint,
by hand), close + bring back, Watch mode never gets the tour, light + colorblind, 390 px, 44 px targets.
Usage: python tests/test_tour.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_watch import build, ok, FAILS  # same sample build

FORCE = 'window.__tourForce=true;'


def main():
    from playwright.sync_api import sync_playwright
    tmp, page = build()
    src = open(page, encoding='utf-8').read()
    if 'id="tuStart"' not in src:
        print('tour_ext not in this build (ARCADE_ADDONS), skipped'); print('PASS'); return
    url = 'file://' + page
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844})
        ctx.add_init_script(FORCE)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.evaluate("localStorage.removeItem('ppxTour')"); pg.reload()
        pg.wait_for_selector('#tuOv', timeout=4000)
        ok('Welcome' in pg.inner_text('#tuOv'), 'welcome step missing')
        ok(pg.evaluate("document.activeElement.textContent").startswith('▶️'), 'focus not on Start')
        pg.click('#tuOv button:has-text("Start the tour")')
        seen = []
        for _ in range(12):
            seen.append(pg.inner_text('#tuOv h3'))
            if pg.query_selector('#tuOv button:has-text("Got it")'): break
            # the highlighted thing is on screen
            ok(pg.evaluate("(()=>{const r=document.querySelector('#tuOv .tuBox').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+2})()"), f'tour box off screen at {seen[-1]}')
            pg.click('#tuOv button:has-text("Next")')
        ok(any('Settings' in s for s in seen) and any('Study plan' in s or 'study plan' in s for s in seen), f'steps: {seen}')
        pg.click('#tuOv button:has-text("Back")'); ok('Got it' not in pg.inner_text('#tuOv'), 'Back did not go back')
        pg.keyboard.press('ArrowRight'); ok('Got it' in pg.inner_text('#tuOv'), 'arrow key did not move')
        pg.keyboard.press('Escape'); ok(not pg.query_selector('#tuOv'), 'Esc did not close')
        ok(pg.evaluate("!!__tour.get().tour"), 'tour not remembered')
        pg.reload(); pg.wait_for_timeout(1900)
        ok(not pg.query_selector('#tuOv'), 'tour came back after reload')
        # missing tabs are skipped
        pg.evaluate("document.querySelector('#nav button[data-t=\"meds\"]')?.remove()")
        pg.click('#nav button[data-t="settings"]'); pg.click('#tuReplay'); pg.wait_for_selector('#tuOv')
        pg.click('#tuOv button:has-text("Start the tour")')
        titles = []
        for _ in range(12):
            titles.append(pg.inner_text('#tuOv h3'))
            if pg.query_selector('#tuOv button:has-text("Got it")'): break
            pg.click('#tuOv button:has-text("Next")')
        ok(not any('Med Cards' in t for t in titles), 'step for a missing tab shown')
        pg.click('#tuOv button:has-text("Got it")')
        # ✅ Start here
        ok(pg.is_visible('#tuStart'), 'Start here card not on the Game Plan')
        cnt = pg.inner_text('#tuCount')
        ok(' of ' in cnt and 'done' in cnt, f'count: {cnt}')  # date/theme may already count (profile date, Settings visit)
        pg.fill('#tlDate', '2030-05-01'); pg.dispatch_event('#tlDate', 'change')
        ok(pg.evaluate("document.querySelector('#tuList li').classList.contains('done')"), 'exam date did not tick')
        pg.evaluate("finish&&0"); pg.evaluate("__tour.get()")
        pg.click('#nav button[data-t="sprint"]')
        pg.evaluate("(()=>{ try{ finish(); }catch(e){} })()")
        pg.click('#nav button[data-t="plan"]'); pg.wait_for_timeout(50)
        ok(pg.evaluate("!!__tour.get().c_sprint"), 'finishing a quiz did not tick Sprint')
        last = pg.locator('#tuList li').last
        last.locator('.tuTick').click(); ok('done' in last.get_attribute('class'), 'tick by hand failed')
        last.locator('.tuTick').click(); ok('done' not in (last.get_attribute('class') or ''), 'untick failed')
        pg.click('#tuHide'); ok(not pg.is_visible('#tuStart'), 'close did not hide the card')
        pg.reload(); pg.wait_for_timeout(300); ok(not pg.is_visible('#tuStart'), 'card came back after reload')
        pg.click('#nav button[data-t="settings"]'); pg.click('#tuShow'); ok(pg.is_visible('#tuStart'), 'Show card did not bring it back')
        for sel in ('#tuList .tuTick', '#tuList .btn', '#tuHide', '#tuReplay'):
            h = pg.eval_on_selector_all(sel, 'b=>Math.min(...b.filter(x=>x.offsetParent).map(x=>x.getBoundingClientRect().height))')
            ok(h >= 43.5, f'{sel} tap target {h}px')
        for theme in ('light th-l-paper', 'cb'):
            pg.evaluate(f"document.body.className='{theme}'"); pg.click('#nav button[data-t="settings"]'); pg.click('#tuReplay')
            ok(pg.is_visible('#tuOv .tuBox'), f'tour hidden in {theme}'); pg.keyboard.press('Escape')
        ok(pg.evaluate("document.documentElement.scrollWidth") <= 392, 'wider than 390 px')
        # fresh visitor on a watch link: no tour
        pg2 = ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)))
        pg2.goto(url); pg2.evaluate("localStorage.removeItem('ppxTour')"); pg2.goto(url + '#watch'); pg2.reload(); pg2.wait_for_timeout(1900)
        ok(not pg2.query_selector('#tuOv'), 'tour opened on a #watch link')
        # automated browsers without the flag (all other suites) never see it
        ctx3 = b.new_context(viewport={'width': 1200, 'height': 800}); pg3 = ctx3.new_page()
        pg3.goto(url); pg3.wait_for_timeout(1900); ok(not pg3.query_selector('#tuOv'), 'tour opened in an unflagged automated browser')
        b.close()
    ok(not errs, f'page errors: {errs[:3]}')
    print('FAIL' if FAILS else 'PASS')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
