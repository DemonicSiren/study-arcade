"""Tests for srs_ext (spaced flashcards, listen mode, swipe, save, CSV export) and write_ext
(typedAnswer, Type it, brain dump, spellok, voice, predict, wordbank).
Usage: python tests/test_srs.py   (honors ARCADE_ADDONS if set, else loads every add-on)
"""
import os, sys, json, shutil, subprocess, tempfile, csv, io, glob
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def ok(cond, msg):
    if not cond: FAILS.append(msg); print('  FAIL:', msg)


def build(strip=False):
    tmp = tempfile.mkdtemp(prefix='arc_srs_')
    work = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, work, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    if strip:  # an older arcade: no new note fields, no glossary extras, empty glossary
        for p in glob.glob(os.path.join(work, 'out', 'S*.json')):
            d = json.load(open(p, encoding='utf-8'))
            for n in d.get('notes', []):
                for k in ('big', 'simple', 'words', 'rules', 'talk', 'why', 'vo'): n.pop(k, None)
            for k in ('calc', 'labs', 'map'): d.pop(k, None)
            json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        gp = os.path.join(work, 'terms', 'glossary.json')
        g = json.load(open(gp, encoding='utf-8')); g['terms'] = []
        json.dump(g, open(gp, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, ARCADE_WORK=work, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-2500:]); sys.exit('BUILD FAILED')
    return Path(os.path.join(work, 'site', 'index.html')).as_uri(), tmp


def tool(pg, tid):
    """Flip a Learning Tools switch like a student: Settings → open groups → click its label."""
    back = pg.evaluate('activeTab')
    pg.click('#nav button[data-t="settings"]'); pg.click('#ltOpenAll')
    pg.locator(f'#ltCard label:has(input[data-tool="{tid}"])').click()
    if back != 'settings': pg.click(f'#nav button[data-t="{back}"]')


def tool_on(pg, tid): return pg.evaluate(f'document.body.classList.contains("t-{tid}")')


def fresh(pg, url):
    pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload()


def flash(pg):
    pg.click('#nav button[data-t="flash"]')
    pg.click('#flashCh button[data-c="all"]')


def test_spaced(pg, url):
    print('- spaced'); fresh(pg, url); flash(pg)
    base = pg.evaluate('[fdeck.length, F.length]')
    ok(base[0] == base[1], f'deck starts full {base}')
    ok(pg.inner_text('#srsDue').strip() == '', 'no due line while spaced is off')
    tool(pg, 'spaced'); ok(tool_on(pg, 'spaced'), 'spaced body class')
    ok('new' in pg.inner_text('#srsDue'), 'due line shows new count')
    keys = []
    for _ in range(3):
        keys.append(pg.evaluate('__srs.key(fcur)')); pg.click('#flashGot')
    pg.reload(); flash(pg)
    R = pg.evaluate('JSON.parse(localStorage.getItem("ppxSrs"))'); today = pg.evaluate('__srs.day(0)')
    ok(all(k in R and R[k]['due'] > today and R[k]['box'] == 1 for k in keys), f'3 got cards scheduled later {R}')
    ok(pg.evaluate('__srs.stats().due') == 0, 'nothing due after 3 got')
    inDeck = pg.evaluate('fdeck.map(__srs.key)')
    ok(not any(k in inDeck for k in keys), 'got cards not dealt today')
    ok(len(inDeck) == base[1] - 3, f'deck = new cards only ({len(inDeck)})')
    k4 = pg.evaluate('__srs.key(fcur)'); pg.click('#flashAgain')
    R = pg.evaluate('JSON.parse(localStorage.getItem("ppxSrs"))')
    ok(R[k4]['box'] == 0 and R[k4]['due'] <= today, 'again card due today')
    ok(pg.evaluate('__srs.stats().due') == 1 and '1 due today' in pg.inner_text('#srsDue'), 'due count 1 after again')
    pg.reload(); flash(pg)
    ok(pg.evaluate('__srs.key(fdeck[0])') == k4, 'due card dealt first after reload')
    # Today's review
    pg.click('#nav button[data-t="plan"]'); tool(pg, 'daily')
    ok('1 flashcard due' in pg.inner_text('#srsDaily'), 'daily card shows due count')
    pg.click('#srsDailyGo'); ok(pg.evaluate('activeTab') == 'flash', 'daily button opens Flashcards')
    tool(pg, 'daily'); tool(pg, 'spaced')
    ok(pg.evaluate('fdeck.length') == base[1], 'spaced off: full deck back')
    ok(pg.inner_text('#srsDue').strip() == '' and pg.locator('#srsDaily').count() == 0, 'spaced off: due line and daily line gone')


def test_save_export(pg, url):
    print('- save + export'); fresh(pg, url)
    pg.evaluate('localStorage.setItem("ppxSaved", JSON.stringify({notes:["n1"], q:["q1"]}))'); pg.reload(); flash(pg)
    k = pg.evaluate('__srs.key(fcur)'); pg.click('#fSave')
    v = pg.evaluate('JSON.parse(localStorage.getItem("ppxSaved"))')
    ok(v.get('flash') == [k] and v.get('notes') == ['n1'] and v.get('q') == ['q1'], f'ppxSaved read-modify-write {v}')
    ok('Saved' in pg.inner_text('#fSave'), 'save button shows saved')
    pg.click('#fSavedOnly'); ok(pg.evaluate('fdeck.length') == 1, 'saved-only filter')
    pg.click('#fSavedOnly'); ok(pg.evaluate('fdeck.length==F.length'), 'saved-only off')
    pg.evaluate('''F.push([F[0][0], '[Sample] He said "hi", ok', 'line, <b>two</b>'])''')
    with pg.expect_download() as d: pg.click('#fExport')
    raw = open(d.value.path(), 'rb').read()
    ok(raw.startswith(b'\xef\xbb\xbf'), 'CSV has BOM')
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    n = pg.evaluate('F.length')
    ok(len(rows) == n and all(len(r) == 3 for r in rows), f'CSV rows {len(rows)} vs {n}')
    ok(rows[-1][:2] == ['[Sample] He said "hi", ok', 'line, two'], f'CSV quoting {rows[-1]}')
    ok(rows[-1][2].startswith('Ch') and ' ' not in rows[-1][2], f'chapter tag {rows[-1][2]}')


def test_typed(pg, url):
    print('- typedAnswer, Type it, writing tools'); fresh(pg, url); flash(pg)
    pg.click('#fTypeIt'); ok(pg.locator('#fTypeBox .ta-in').count() == 1, 'Type it shows a box')
    back = pg.evaluate('(()=>{const d=document.createElement("div");d.innerHTML=fcur[2];return d.textContent.replace(/\\s+/g," ").trim()})()')
    pg.fill('#fTypeBox .ta-in', back); pg.press('#fTypeBox .ta-in', 'Space')
    ok(pg.evaluate('fflip') is False, 'typing space does not flip')
    pg.click('#fTypeBox .ta-check')
    ok(pg.evaluate('fflip') is True, 'Check flips the card')
    ok('✅' in pg.inner_text('#fTypeBox .ta-res'), 'typed back is graded right')
    pg.click('#flashGot'); ok(pg.locator('#fTypeBox .ta-in').input_value() == '', 'next card gets a fresh box')
    pg.click('#fTypeIt'); ok(pg.inner_html('#fTypeBox') == '', 'Type it off clears box')
    # spellok pure function
    ok(pg.evaluate('__spellok("pyelonefritis","pyelonephritis")') is True, 'pyelonefritis accepted')
    ok(pg.evaluate('__spellok("nephritis","pyelonephritis")') is False, 'nephritis rejected')
    ok(pg.evaluate('__spellok("mcg","mg")') is False and pg.evaluate('__spellok("250","350")') is False, 'units/numbers exact')
    ok(pg.evaluate('__spellok("insulin","insluin")') is True, 'transposition accepted')
    pg.evaluate('document.getElementById("flash").appendChild(Object.assign(__typed("pyelonephritis",{chapter:12}),{id:"tst"}))')
    pg.fill('#tst .ta-in', 'pyelonefritis'); pg.click('#tst .ta-check')
    ok('Not quite' in pg.inner_text('#tst .ta-res'), 'spellok off: near miss is wrong')
    tool(pg, 'spellok'); pg.click('#tst .ta-check')
    ok('Spelled: pyelonephritis' in pg.inner_text('#tst .ta-res'), 'spellok on: Right! Spelled')
    pg.fill('#tst .ta-in', 'nephritis'); pg.click('#tst .ta-check')
    ok('Not quite' in pg.inner_text('#tst .ta-res'), 'spellok on: nephritis wrong')
    tool(pg, 'spellok')
    # predict
    tool(pg, 'predict'); pg.fill('#tst .ta-in', ''); pg.type('#tst .ta-in', 'pye')
    chips = pg.locator('#tst .ta-chips .ta-chip').all_inner_texts()
    ok('Pyelonephritis' in chips and len(chips) <= 5, f'predict chips {chips}')
    if chips: pg.locator('#tst .ta-chips .ta-chip').first.click(); ok(pg.input_value('#tst .ta-in') == chips[0], 'chip fills input')
    tool(pg, 'predict'); ok(pg.locator('#tst .ta-chips .ta-chip').count() == 0, 'predict off: chips gone')
    # wordbank
    tool(pg, 'wordbank'); words = pg.locator('#tst .ta-bank .ta-chip').all_inner_texts()
    ok('pyelonephritis' in words and 1 + 4 + 1 <= len(words) <= 1 + 6 + 1, f'wordbank words {words}')
    pg.fill('#tst .ta-in', ''); pg.locator('#tst .ta-bank .ta-chip[data-w="pyelonephritis"]').click(); pg.click('#tst .ta-check')
    ok('Right' in pg.inner_text('#tst .ta-res'), 'wordbank tap answers')
    tool(pg, 'wordbank'); ok(pg.locator('#tst .ta-bank .ta-chip').count() == 0, 'wordbank off: bank gone')
    # voice (Chromium has webkitSpeechRecognition)
    has = pg.evaluate('!!(window.SpeechRecognition||window.webkitSpeechRecognition)')
    tool(pg, 'voice')
    ok(pg.locator('#tst .ta-mic').count() == (1 if has else 0), 'voice mic button')
    tool(pg, 'voice'); ok(pg.locator('.ta-mic').count() == 0, 'voice off: mic gone')


def test_braindump(pg, url, stripped=False):
    print('- braindump' + (' (stripped)' if stripped else '')); fresh(pg, url)
    pg.click('#nav button[data-t="notes"]')
    n = pg.locator('#notes details.note[data-nx]').count()
    ok(pg.locator('.bd-wrap').count() == 0, 'no brain dump while off')
    tool(pg, 'braindump'); ok(pg.locator('.bd-wrap').count() == n, f'brain dump on every section ({n})')
    d = pg.locator('#notes details.note[data-nx]').first
    d.locator('summary').click()
    skip = d.locator('button[data-a="skip"]')  # read_ext 🎲 Guess first (on for ADHD-friendly profiles): skip it like a student
    try: skip.first.wait_for(state='visible', timeout=2500); skip.first.click()  # it appears a moment after the section opens
    except Exception: pass
    ok(d.locator('.bd-wrap > .btn').is_visible(), 'brain dump reachable after opening the section')
    d.locator('.bd-wrap > .btn').click()
    d.locator('.bd-wrap .ta-in').fill('Angina is chest pain.'); d.locator('.bd-wrap .ta-check').click()
    res = d.locator('.bd-wrap .ta-res').inner_text(); miss = d.locator('.bd-wrap .ta-miss').all_inner_texts()
    ok(res.strip() != '' and 'Angina' not in miss, f'brain dump check: {res!r} {miss}')
    if not stripped: ok(any(m for m in miss) or 'all' in res, 'brain dump lists missed terms')
    tool(pg, 'braindump'); ok(pg.locator('.bd-wrap').count() == 0, 'brain dump off: removed')


def test_audiocards(pg, url):
    print('- audiocards'); fresh(pg, url)
    pg.evaluate('(()=>{window.__spoken=[]; speechSynthesis.speak=u=>__spoken.push(u.text); return 1})()'); flash(pg)
    ok(not pg.is_visible('#fListen'), 'listen hidden while off')
    tool(pg, 'audiocards'); ok(pg.is_visible('#fListen'), 'listen visible when on')
    front = pg.evaluate('fcur[1]'); pg.click('#fListen'); pg.click('#flashFlip')
    sp = pg.evaluate('__spoken')
    ok(any('front' in s or front[:10] in s for s in sp) and len(sp) >= 2, f'listen speaks front and back {sp}')
    tool(pg, 'audiocards'); ok(not pg.is_visible('#fListen'), 'listen hidden after off')


def test_swipe(pg, url):
    print('- swipe'); fresh(pg, url); flash(pg)
    sw = '''dx=>{const el=document.getElementById('flashCard');const r=el.getBoundingClientRect();const x=r.left+r.width/2,y=r.top+r.height/2;
      const mk=(type,X)=>{const t=new Touch({identifier:1,target:el,clientX:X,clientY:y});el.dispatchEvent(new TouchEvent(type,{touches:type==='touchend'?[]:[t],changedTouches:[t],bubbles:true,cancelable:true}));};
      mk('touchstart',x);mk('touchmove',x+dx);mk('touchend',x+dx);}'''
    d0 = pg.evaluate('fdone'); pg.evaluate(f'({sw})(150)')
    ok(pg.evaluate('fdone') == d0 + 1, 'swipe right = got it')
    ok(pg.evaluate('document.getElementById("flashCard").classList.contains("sw-r")'), 'right swipe color hint')
    c = pg.evaluate('__srs.key(fcur)'); pg.evaluate(f'({sw})(-150)')
    ok(pg.evaluate('fdone') == d0 + 1 and pg.evaluate('__srs.key(fcur)') != c, 'swipe left = again')
    pg.evaluate(f'({sw})(10)'); ok(pg.evaluate('fflip') is False, 'small move does nothing')
    pg.tap('#flashCard'); ok(pg.evaluate('fflip') is True, 'tap flips')
    tool(pg, 'calm'); pg.evaluate(f'({sw})(150)'); ok(pg.evaluate('fdone') == d0 + 2, 'swipe works in calm')
    ok(pg.evaluate('document.getElementById("flashCard").style.transform') == '', 'calm: no card movement')
    tool(pg, 'calm')


def test_layout(pg, url):
    print('- phone layout + light theme'); fresh(pg, url); flash(pg)
    pg.click('#nav button[data-t="settings"]'); pg.locator('#stTheme button[data-v^="l-"]').first.click(); flash(pg)
    ok(pg.evaluate('document.body.classList.contains("light")'), 'light theme on')
    pg.click('#fTypeIt')
    bg = pg.evaluate('getComputedStyle(document.querySelector("#fTypeBox .ta-in")).backgroundColor')
    ok(bg in ('rgb(255, 255, 255)',), f'light input bg {bg}')
    small = pg.evaluate('[...document.querySelectorAll("#srsBar button, #fTypeBox button")].filter(b=>b.offsetParent&&b.getBoundingClientRect().height<44).map(b=>b.textContent)')
    ok(not small, f'tap targets >= 44px {small}')
    ok(pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), 'no horizontal overflow')


def test_no_speech(b, url):
    print('- speech APIs missing')
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    ctx.add_init_script('''for (const k of ["SpeechRecognition","webkitSpeechRecognition","speechSynthesis","SpeechSynthesisUtterance"]) {
      try { delete window[k]; } catch(e) {} try { Object.defineProperty(window, k, {value: undefined, configurable: true}); } catch(e) {} }''')
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    fresh(pg, url); flash(pg)
    tool(pg, 'voice'); tool(pg, 'audiocards')
    toasts = ' '.join(pg.locator('.lttoast').all_inner_texts())
    ok("Speech-to-text isn't supported" in toasts, 'voice unsupported toast')
    ok('Listen mode needs read-aloud' in toasts, 'audiocards unsupported toast')
    ok(not pg.is_visible('#fListen'), 'listen hidden when unsupported')
    pg.click('#fTypeIt'); ok(pg.locator('.ta-mic').count() == 0, 'no mic when unsupported')
    n = pg.locator('.lttoast').count(); tool(pg, 'voice'); tool(pg, 'voice')
    ok(pg.locator('.lttoast').count() == n, 'voice toast only once')
    ok(not errs, f'page errors without speech: {errs}')
    ctx.close()


def main():
    from playwright.sync_api import sync_playwright
    url, tmp = build(); url2, tmp2 = build(strip=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for vp, touch in (({'width': 1200, 'height': 900}, False), ({'width': 390, 'height': 844}, True)):
            print(f'== {vp["width"]}px')
            ctx = b.new_context(viewport=vp, has_touch=touch); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            if vp['width'] == 1200:
                test_spaced(pg, url); test_save_export(pg, url); test_typed(pg, url); test_braindump(pg, url); test_audiocards(pg, url)
                test_braindump(pg, url2, stripped=True)
                pg.goto(url2); flash(pg); tool(pg, 'wordbank'); tool(pg, 'predict'); pg.click('#fTypeIt')
                ok(pg.locator('#fTypeBox .ta-bank .ta-chip').count() >= 5, 'wordbank falls back without glossary')
            else:
                test_swipe(pg, url); test_spaced(pg, url); test_layout(pg, url)
            ok(not errs, f'page errors at {vp["width"]}: {errs}')
            ctx.close()
        test_no_speech(b, url)
        b.close()
    shutil.rmtree(tmp, ignore_errors=True); shutil.rmtree(tmp2, ignore_errors=True)
    if FAILS:
        print(f'FAIL ({len(FAILS)})'); sys.exit(1)
    print('PASS')


if __name__ == '__main__':
    main()
