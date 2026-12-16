"""Tests for watch_ext (⌚ Watch mode): auto-open on a watch-sized screen, #watch link, Game Plan button,
quiz / flashcards / fill-in rounds, unit picker, XP and Weak Spots, Esc, auto-open switch, light + colorblind themes.
Usage: python tests/test_watch.py   (honors ARCADE_ADDONS if set, else loads every add-on)
"""
import os, sys, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def ok(cond, msg):
    if not cond: FAILS.append(msg); print('  FAIL:', msg)


def build():
    tmp = tempfile.mkdtemp(prefix='arc_watch_')
    work = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, work, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=dict(os.environ, ARCADE_WORK=work, PYTHONUTF8='1'),
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit('build failed')
    return tmp, os.path.join(work, 'site', 'index.html')


def main():
    from playwright.sync_api import sync_playwright
    tmp, page = build()
    src = open(page, encoding='utf-8').read()
    if 'id="wmCard"' not in src:
        print('watch_ext not in this build (ARCADE_ADDONS), skipped'); print('PASS'); return
    ok('<meta name="disabled-adaptations" content="watch">' in src, 'watch adaptation meta missing from <head>')
    url = 'file://' + page
    errs = []
    on = lambda pg: pg.evaluate("document.body.classList.contains('wmOn')")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for theme in ('', 'light th-l-paper', 'cb'):
            pg = b.new_page(viewport={'width': 198, 'height': 242})  # 45 mm Apple Watch, CSS px
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url); pg.wait_for_timeout(500)
            if theme: pg.evaluate(f"document.body.classList.add(...{theme.split()!r})")
            ok(on(pg), f'[{theme}] did not open by itself on a watch-sized screen')
            ok(pg.evaluate("(()=>{const w=document.getElementById('wm');return w.scrollWidth<=w.clientWidth+1})()"), f'[{theme}] page scrolls sideways')
            xp0 = pg.evaluate('S.xp||0')
            # quiz round: answer every question wrong-or-right, check feedback, score, XP and weak spots
            pg.click('#wm [data-m="quiz"]')
            ok(pg.locator('#wm .wo').count() >= 2, f'[{theme}] quiz shows no options')
            for i in range(10):
                if not pg.is_visible('#wm .wo'): break
                box = pg.locator('#wm .wo').first.bounding_box()
                ok(box and box['height'] >= 44, f'[{theme}] answer button under 44 px')
                pg.click('#wm .wo >> nth=0')
                ok(pg.is_visible('#wm .wfb'), f'[{theme}] no feedback after answering')
                pg.click('#wm .wnext')
            ok(pg.is_visible('#wm .wscore'), f'[{theme}] quiz round did not end with a score')
            right = pg.evaluate("window.__watch.state.right")
            ok(pg.evaluate('S.xp') >= xp0 + 10 * right and pg.evaluate("document.getElementById('xp').textContent") == str(pg.evaluate('S.xp')), f'[{theme}] quiz XP not added to the page XP')
            if right < 10:
                ok(pg.evaluate("typeof WEAK==='undefined'||Object.keys(WEAK).length>0"), f'[{theme}] missed questions not added to Weak Spots')
            # flashcards: flip, again, got it until the round ends
            pg.click('#wm [data-w="home"]'); pg.click('#wm [data-m="cards"]')
            front = pg.inner_text('#wm .wcard'); pg.click('#wm .wcard')
            ok(pg.inner_text('#wm .wcard') != front, f'[{theme}] card did not flip')
            pg.click('#wm .wagain')
            for _ in range(40):
                if pg.is_visible('#wm .wscore'): break
                pg.click('#wm .wgot')
            ok(pg.is_visible('#wm .wscore'), f'[{theme}] flashcard round did not end')
            # settings: one unit, 5 per round, large text, high contrast
            pg.click('#wm [data-w="home"]'); pg.click('#wm [data-w="set"]')
            pg.click('#wm [data-w="unit"] >> nth=0'); pg.click('#wm [data-w="seg"][data-v="5"]')
            pg.click('#wm [data-w="tog"][data-k="big"]'); pg.click('#wm [data-w="tog"][data-k="hc"]')
            ok(pg.evaluate("document.getElementById('wm').classList.contains('wbigtext')&&document.getElementById('wm').classList.contains('whc')"), f'[{theme}] large text / high contrast not applied')
            pg.click('#wm [data-w="home"]')
            ok(pg.inner_text('#wm .wu') != '⚙️ All units', f'[{theme}] unit setting did not change the label')
            pg.click('#wm [data-m="quiz"]'); ok(pg.inner_text('#wm .wcount').strip().endswith('/ 5'), f'[{theme}] round size setting ignored')
            pg.click('#wm [data-w="home"]')
            # priority flash, acronym of the day, lab drill
            if pg.is_visible('#wm [data-m="prio"]'):
                pg.click('#wm [data-m="prio"]'); pg.click('#wm .wo >> nth=0'); ok(pg.is_visible('#wm .wfb'), f'[{theme}] priority gave no feedback'); pg.click('#wm .wnext')
                ok(pg.is_visible('#wm [data-m="quiz"]'), f'[{theme}] priority did not return to the menu')
            if pg.is_visible('#wm [data-m="acro"]'):
                pg.click('#wm [data-m="acro"]'); pg.click('#wm .wcard'); ok(pg.is_visible('#wm .wcard.back'), f'[{theme}] acronym did not flip'); pg.click('#wm [data-w="home"]')
            ok(pg.is_visible('#wm [data-m="lab"]'), f'[{theme}] lab drill missing')
            pg.click('#wm [data-m="lab"]')
            for _ in range(5):
                pg.click('#wm [data-w="labans"] >> nth=1'); ok(pg.is_visible('#wm .wfb'), f'[{theme}] lab drill gave no feedback'); pg.click('#wm .wnext')
            ok(pg.is_visible('#wm .wscore'), f'[{theme}] lab round did not end')
            pg.click('#wm [data-w="home"]')
            # sprint timer: start, then fast-forward to the break screen
            pg.click('#wm [data-w="sprint"]'); pg.click('#wm [data-w="sprintgo"]'); ok(pg.is_visible('#wm .wtimer'), f'[{theme}] sprint timer missing')
            pg.evaluate("window.__watch.state.sprintEnd=Date.now()+300"); pg.wait_for_timeout(1200)
            ok(pg.is_visible('#wm .wscore') and '☕' in pg.inner_text('#wm .wscore'), f'[{theme}] sprint did not end in a break')
            pg.click('#wm [data-w="home"]')
            # misses list + countdown
            pg.click('#wm [data-w="misses"]'); ok(pg.is_visible('#wm textarea') or 'No misses' in pg.inner_text('#wm'), f'[{theme}] misses screen empty')
            pg.click('#wm [data-w="home"]')
            pg.evaluate("window.__watch.settings.exam=new Date(Date.now()+3*864e5).toISOString().slice(0,10)"); pg.click('#wm [data-w="set"]'); pg.click('#wm [data-w="home"]')
            ok('day' in pg.inner_text('#wm .wcd'), f'[{theme}] exam countdown missing')
            pg.evaluate("localStorage.removeItem('arcadeWatchSet')")
            # fill-in
            pg.evaluate("window.__watch.settings.units=[]")
            pg.click('#wm [data-w="set"]'); pg.click('#wm [data-w="home"]')
            if pg.is_visible('#wm [data-m="fill"]'):
                pg.click('#wm [data-m="fill"]'); pg.click('#wm .wo >> nth=0')
                ok(pg.is_visible('#wm .wfb'), f'[{theme}] fill-in gave no feedback')
                pg.click('#wm .wx')
            pg.click('#wm .wx')
            ok(not on(pg), f'[{theme}] ✕ did not close Watch mode')
            pg.close()
        # phone: stays closed, opens from the Game Plan button and from #watch, Esc closes
        pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400)
        ok(not on(pg), 'Watch mode opened by itself on a phone')
        pg.click('#wmOpen'); ok(on(pg), 'Game Plan button did not open Watch mode')
        pg.keyboard.press('1'); ok(not pg.is_visible('#opts'), 'keys leaked through to the page behind')
        pg.keyboard.press('Escape'); ok(not on(pg), 'Esc did not close Watch mode')
        keys = pg.evaluate("[qkey(Q[0]), F[0][0]+'|'+F[0][1], 'not a real key']")
        pg.click('#wmImpBox > summary'); pg.fill('#wmImp', '\n'.join(keys)); pg.click('#wmImpGo')
        msg = pg.inner_text('#wmImpMsg')
        ok('Added 1' in msg and '1 cards' in msg and 'skipped 1' in msg, 'import box: ' + msg)
        ok(pg.evaluate("!!WEAK[qkey(Q[0])]"), 'imported question not in Weak Spots')
        pg.goto(url + '#watch'); pg.wait_for_timeout(400); ok(on(pg), '#watch link did not open Watch mode')
        pg.close()
        # watch with the auto-open switch off
        pg = b.new_page(viewport={'width': 198, 'height': 242}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(300); pg.click('#wm .wx'); pg.evaluate("document.getElementById('wmAuto').click()")
        pg.reload(); pg.wait_for_timeout(400)
        ok(not on(pg), 'auto-open switch off was ignored')
        b.close()
    ok(not errs, 'page errors: ' + '; '.join(errs[:3]))
    shutil.rmtree(tmp, ignore_errors=True)
    print('FAIL' if FAILS else 'PASS')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
