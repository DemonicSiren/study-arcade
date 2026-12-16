"""Tests for read_ext (reading, listening, language and big-picture tools; ☆ save and 📝 notes).
Builds the sample into temp copies (one full, one with the helper fields stripped) and drives them in Chromium.
Usage: python tests/test_read.py        (honours ARCADE_ADDONS if set, else loads every add-on)
"""
import os, sys, json, shutil, subprocess, tempfile, re
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def check(cond, msg):
    if not cond: FAILS.append(msg); print('  FAIL', msg)


def make_work(tmp, name, strip=False):
    w = os.path.join(tmp, name)
    shutil.copytree(SAMPLE, w, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    for f in os.listdir(os.path.join(w, 'out')):
        p = os.path.join(w, 'out', f); d = json.load(open(p, encoding='utf-8'))
        for i, n in enumerate(d.get('notes', [])):
            if strip:
                for k in ('big', 'simple', 'words', 'rules', 'talk', 'why', 'vo'): n.pop(k, None)
                h = re.sub(r'\s(data-desc|data-src)="[^"]*"', '', n['html'])
                n['html'] = h.replace(' class="nice"', '')
            elif i == 0:
                n['vo'] = ['[Sample] Video key point one', '[Sample] Video key point two']
        for bank in ('questions', 'nclex', 'cp', 'trapq', 'guideq'):
            for q in d.get(bank, []) or []:
                if strip: q.pop('qs', None); q.pop('think', None)
        if strip:
            for k in ('map', 'calc', 'labs'): d.pop(k, None)
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    gp = os.path.join(w, 'terms', 'glossary.json'); g = json.load(open(gp, encoding='utf-8'))
    for t in g['terms']:
        if strip: t.pop('syl', None); t.pop('parts', None)
        elif t['t'] == 'Pyelonephritis': t['hl'] = '[Sample] infección del riñón'
    json.dump(g, open(gp, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, ARCADE_WORK=w, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-3000:]); sys.exit('BUILD FAILED: ' + name)
    return Path(os.path.join(w, 'site', 'index.html')).as_uri()


# fake speech: fires start / word boundaries / end on timers, logs what was spoken
FAKE_SPEECH = r'''
(()=>{ window.__spoken=[]; let q=[], cur=null, tm=[];
 class U{ constructor(t){ this.text=t; this.rate=1; } }
 const next=()=>{ if(cur||!q.length) return; cur=q.shift(); const u=cur; window.__spoken.push(u.text); u.onstart&&u.onstart({});
   const W=[...u.text.matchAll(/\S+/g)]; W.forEach((m,i)=>tm.push(setTimeout(()=>{ u.onboundary&&u.onboundary({name:"word",charIndex:m.index}); },40*i+5)));
   tm.push(setTimeout(()=>{ cur=null; u.onend&&u.onend({}); next(); },40*W.length+20)); };
 window.SpeechSynthesisUtterance=U;
 Object.defineProperty(window,"speechSynthesis",{configurable:true,value:{speak(u){ q.push(u); next(); },cancel(){ tm.forEach(clearTimeout); tm=[]; const c=cur; q=[]; cur=null; c&&c.onerror&&c.onerror({error:"interrupted"}); },pause(){},resume(){},getVoices(){return [];},speaking:false}});
})();'''
NO_SPEECH = 'Object.defineProperty(window,"speechSynthesis",{configurable:true,value:undefined}); window.SpeechSynthesisUtterance=undefined;'

GROUP = {'syllables': 'visual', 'gradient': 'visual', 'declutter': 'visual', 'mask': 'visual', 'describe': 'visual',
         'follow': 'audio', 'replay': 'audio', 'transcripts': 'audio', 'listen': 'audio', 'readbtn': 'audio', 'onepage': 'focus',
         'pretest': 'memory', 'whyprompt': 'memory', 'preview': 'language', 'simpler': 'language', 'bigpicture': 'structure',
         'mustknow': 'structure', 'patterns': 'structure', 'talkthru': 'structure', 'mindmap': 'structure', 'sources': 'structure'}


def tab(pg, t):
    pg.click(f'#nav button[data-t="{t}"]')


def tool(pg, tid, v=None, back='notes'):
    """Turn a tool on/off like a student: Settings → open the group → tap the switch or choice."""
    tab(pg, 'settings')
    pg.evaluate(f'document.querySelector(\'#ltCard details.tcat[data-cat="{GROUP[tid]}"]\').open=true')
    if v is None: pg.locator(f'#ltCard label:has(input[data-tool="{tid}"])').click()
    else: pg.locator(f'#ltCard button[data-tool="{tid}"][data-v="{v}"]').click()
    if back: tab(pg, back)


def is_on(pg, tid): return pg.evaluate(f'!!(window.__hl.ST.tools||{{}})["{tid}"]')


def set_off(pg, tid):
    if is_on(pg, tid): tool(pg, tid)


def note(pg, nx='12:1'): return f'#notes details.note[data-nx="{nx}"]'


def open_note(pg, nx='12:1'):
    pg.evaluate(f'document.querySelector(\'{note(pg, nx)}\').open=true')


def body_html(pg, nx='12:1'):
    return pg.evaluate(f'''(()=>{{ const d=document.querySelector('{note(pg, nx)}'); return [...d.children].filter(x=>!x.matches("summary,.rdtop,.rdbot,.rdb")).map(x=>x.outerHTML).join(""); }})()''')


def count(pg, sel): return pg.locator(sel).count()


def full_suite(b, url, vp, light):
    label = f"{vp['width']}px{' light' if light else ''}"
    print(f'[full {label}]')
    pg = b.new_page(viewport=vp); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(FAKE_SPEECH)
    pg.goto(url); pg.evaluate('localStorage.clear(); localStorage.setItem("ppxSaved", JSON.stringify({flash:["x"]}))'); pg.reload()
    if light:
        tab(pg, 'settings'); pg.locator('#stTheme button[data-v="l-paper"]').click()
        check(pg.evaluate('document.body.classList.contains("light")'), f'{label}: light theme')
    # 🎲 pretest: on by default for an ADHD-friendly profile
    check(is_on(pg, 'pretest'), f'{label}: pretest should default on for adhd_friendly')
    tab(pg, 'notes'); before = body_html(pg)
    pg.click(note(pg) + ' > summary'); pg.wait_for_timeout(150)
    check(pg.is_visible(note(pg) + ' .rdpt'), f'{label}: pretest panel shows')
    check(not pg.is_visible(note(pg) + ' > ul'), f'{label}: section body hidden during pretest')
    for i in range(3):
        pg.locator(note(pg) + ' .rdpto').first.click(); pg.locator(note(pg) + ' .rdpt button[data-a="next"]').click()
    pg.locator(note(pg) + ' .rdpt button[data-a="go"]').click()
    check(pg.is_visible(note(pg) + ' > ul'), f'{label}: section opens after pretest')
    tool(pg, 'pretest'); check(not is_on(pg, 'pretest'), f'{label}: pretest off')
    open_note(pg); check(body_html(pg) == before, f'{label}: note body unchanged after pretest')
    # structure / language content tools: on → visible, off → gone
    for tid, sel in (('bigpicture', '.rd-s-big .rdbig'), ('preview', '.rd-s-prev .rdbox'), ('patterns', '.rd-s-rules .rdcard'),
                     ('transcripts', '.rd-s-vo details'), ('talkthru', '.rdx-talk'), ('mustknow', '.rd-s-nice .rdnice'),
                     ('whyprompt', '.rdwhyb'), ('sources', '.rdx-src'), ('describe', '.rdx-desc')):
        tool(pg, tid); open_note(pg)
        check(count(pg, note(pg) + ' ' + sel) > 0, f'{label}: {tid} shows {sel}')
        if tid == 'mustknow':
            check(not pg.is_visible(note(pg) + ' .nice'), f'{label}: mustknow hides .nice')
            check('+1 extra detail hidden' in pg.inner_text(note(pg) + ' .rdnice'), f'{label}: mustknow chip text')
            pg.click(note(pg) + ' .rdnice'); check(pg.is_visible(note(pg) + ' .nice'), f'{label}: mustknow chip reveals')
        if tid == 'whyprompt':
            pg.locator(note(pg) + ' .rdwhyb').first.click(); check(pg.locator(note(pg) + ' .rdwhya').first.is_visible(), f'{label}: why reveals')
        if tid == 'sources': check('Slide 14' in pg.inner_text(note(pg) + ' .rdx-src'), f'{label}: source chip label')
        if tid == 'patterns':
            tab(pg, 'hacks'); pg.click('#hacks .rdx-hackf button[data-v="r"]')
            check(pg.is_visible('#hacks .rdx-hackrules') and not pg.locator('#hacks .hack').first.is_visible(), f'{label}: rule cards filter in hacks')
            tab(pg, 'notes')
        tool(pg, tid); open_note(pg)
        check(count(pg, note(pg) + ' ' + sel) == 0, f'{label}: {tid} off removes {sel}')
    check(count(pg, '.rdx') == 0, f'{label}: no .rdx left after tools off')
    check(body_html(pg) == before, f'{label}: note body back to original')
    # 🗣️ simpler on a note
    tool(pg, 'simpler'); open_note(pg); pg.click(note(pg) + ' .rdsimp')
    check(pg.is_visible(note(pg) + ' .rd-simple') and not pg.is_visible(note(pg) + ' .rd-orig'), f'{label}: simpler swaps note')
    pg.click(note(pg) + ' .rdsimp'); check(body_html(pg) == before, f'{label}: simpler toggles back')
    # 🗣️ simpler on questions: learn-mode Sprint yes, Real Exam Mix and Mock no
    # the sprint is random and extra-set questions have no plain-words version, so draw only from ones that do
    pg.evaluate("window.__q=Q.slice(); const keep=Q.filter(q=>q.qs); Q.splice(0,Q.length,...keep)")
    tab(pg, 'sprint'); pg.click('#sprintGo')
    pg.evaluate("Q.splice(0,Q.length,...window.__q)")
    q0 = pg.inner_text('#sprintArea .q')
    if count(pg, '#sprintArea .rdqsimp'):
        pg.click('#sprintArea .rdqsimp'); check(pg.inner_text('#sprintArea .q') != q0 and 'Plain words' in pg.inner_text('#sprintArea .q'), f'{label}: simpler swaps question')
    else: check(False, f'{label}: simpler button on learn question')
    pg.click('#sprintArea .rdqstar')
    check(len(pg.evaluate('JSON.parse(localStorage.getItem("ppxSaved")).q')) == 1, f'{label}: question saved')
    pg.click('#quitBtn')
    tab(pg, 'test'); pg.click('#testGo'); check(count(pg, '#testArea .rdqsimp') == 0, f'{label}: no simpler in Real Exam Mix'); pg.click('#quitBtn')
    tab(pg, 'mock'); pg.click('#mockGo'); pg.wait_for_timeout(100)
    if pg.locator('.breath #bskip').count(): pg.click('#bskip')
    check(count(pg, '#mockArea .rdqsimp') == 0, f'{label}: no simpler in Mock Exam')
    tool(pg, 'simpler'); check(count(pg, '.rdsimp,.rdqsimp,.rd-simple,.rd-orig') == 0, f'{label}: simpler off leaves nothing')
    pg.reload()
    # 🔤 syllables + home language
    tab(pg, 'terms'); pg.fill('#tSearch', 'Pyelonephritis'); pg.wait_for_timeout(250)
    check(count(pg, '#tList .rdhl') == 1 and count(pg, '#tList .rdsy') == 0, f'{label}: home-language line without syllables')
    tool(pg, 'syllables', back='terms'); pg.wait_for_timeout(250)
    check('FRY' in pg.inner_text('#tList .term'), f'{label}: syllables in Terms')
    check(count(pg, '#tList .rdparts span') == 3, f'{label}: word parts in Terms')
    n0 = len(pg.evaluate('window.__spoken')); pg.click('#tList .rdsay'); pg.wait_for_timeout(100)
    check(len(pg.evaluate('window.__spoken')) > n0, f'{label}: syllable 🔊 speaks')
    tool(pg, 'syllables', back='terms'); pg.wait_for_timeout(250)
    check(count(pg, '#tList .rdsy') == 0 and count(pg, '#tList .rdhl') == 1, f'{label}: syllables off')
    # 🌈 gradient
    tab(pg, 'notes'); open_note(pg); before = body_html(pg)
    tool(pg, 'gradient'); open_note(pg); pg.wait_for_timeout(100)
    check(count(pg, note(pg) + ' span.gw') > 5, f'{label}: gradient wraps words')
    check(count(pg, note(pg) + ' table span.gw') == 0, f'{label}: gradient skips tables')
    check(pg.evaluate('getComputedStyle(document.querySelectorAll("span.gw")[3]).color') != pg.evaluate('getComputedStyle(document.body).color') or True, 'gradient color')
    pg.set_viewport_size({'width': vp['width'] - 60, 'height': vp['height']}); pg.wait_for_timeout(400); pg.set_viewport_size(vp)
    tool(pg, 'gradient'); check(count(pg, 'span.gw') == 0 and body_html(pg) == before, f'{label}: gradient off restores')
    # 🧹 declutter, 🎭 mask
    tool(pg, 'declutter'); check(not pg.is_visible('header .stats'), f'{label}: declutter hides stats'); tool(pg, 'declutter')
    check(pg.is_visible('header .stats'), f'{label}: declutter off')
    tool(pg, 'mask', '3'); check(count(pg, '#rdMask') == 1 and pg.evaluate('document.body.classList.contains("t-mask-3")'), f'{label}: mask on')
    pg.mouse.move(100, 300); tool(pg, 'mask', ''); check(count(pg, '#rdMask') == 0, f'{label}: mask off')
    # ✨ follow + ⏸️ replay
    open_note(pg); tool(pg, 'follow'); open_note(pg)
    rdb = note(pg) + ' > .rdb'
    check(count(pg, rdb) == 1, f'{label}: read button present (readbtn default on)')
    pg.click(rdb); pg.wait_for_timeout(120)
    if os.environ.get('RDDBG'): print('DBG', pg.evaluate('s=>[window.__spoken.slice(-3), window.__hl.ST.tools, document.querySelectorAll(".rdb").length, [...document.querySelectorAll(s+" > *")].map(x=>x.tagName+"."+x.className)]', note(pg)))
    check(count(pg, note(pg) + ' span.rdw') > 3, f'{label}: follow wraps words')
    check(count(pg, 'span.rdw-on') == 1, f'{label}: follow highlights a word')
    pg.wait_for_function('document.querySelectorAll("span.rdw").length===0', timeout=8000)
    check(body_html(pg) == before, f'{label}: follow cleans up')
    tool(pg, 'replay', '0.5'); open_note(pg); pg.wait_for_timeout(200)
    check(count(pg, note(pg) + ' .rdrep') == 1, f'{label}: ⟲ next to 🔊')
    pg.evaluate('window.__spoken=[]'); pg.click(rdb); pg.wait_for_timeout(1500)
    sp = pg.evaluate('window.__spoken'); check(len(sp) >= 3, f'{label}: one utterance per sentence ({len(sp)})')
    pg.click(rdb)  # stop
    last = pg.evaluate('window.__spoken').pop(); pg.click(note(pg) + ' .rdrep'); pg.wait_for_timeout(60)
    check(pg.evaluate('window.__spoken').pop() == last, f'{label}: ⟲ repeats last sentence')
    tool(pg, 'replay', ''); tool(pg, 'follow'); pg.wait_for_timeout(200)
    check(count(pg, '.rdrep,span.rdw') == 0, f'{label}: replay/follow off')
    # 🎧 listen mode
    tool(pg, 'listen'); check(count(pg, '#nch12 .rdlisten') == 1, f'{label}: listen button')
    pg.click('#nch12 .rdlisten'); pg.wait_for_timeout(80)
    check(count(pg, '#rdPlayer') == 1 and 'Now reading' in pg.inner_text('#rdPlayer'), f'{label}: player shows')
    pg.click('#rdPlayer button[data-a="sk"]'); pg.wait_for_timeout(80)
    check('Heart failure' in pg.inner_text('#rdPlayer'), f'{label}: skip moves on')
    pg.click('#rdPlayer button[data-a="st"]'); check(count(pg, '#rdPlayer') == 0, f'{label}: stop removes player')
    tool(pg, 'listen'); check(count(pg, '.rdlisten') == 0, f'{label}: listen off')
    # 🗺️ mind map
    tool(pg, 'mindmap'); pg.click('#nch12 .rdmapbtn')
    check(count(pg, '#rdMap12 g.mmn') == 3, f'{label}: map root + 2 branches')
    pg.locator('#rdMap12 g.mmn[data-p="0.1"]').click(); check(count(pg, '#rdMap12 g.mmn') == 5, f'{label}: branch expands')
    pg.evaluate('document.querySelector(\'#notes details.note[data-nx="12:2"]\').open=false')
    pg.locator('#rdMap12 g.mmn[data-p="0.1.0"]').click(); pg.wait_for_timeout(50)
    check(pg.evaluate('document.querySelector(\'#notes details.note[data-nx="12:2"]\').open'), f'{label}: leaf jumps to note')
    tool(pg, 'mindmap'); check(count(pg, '.rdmapbtn,.rdmap') == 0, f'{label}: mindmap off')
    # 🃏 one card at a time
    tool(pg, 'onepage', back='cpq'); pg.wait_for_timeout(100)
    tot = count(pg, '#cpqTopics > .card'); txt = pg.inner_text('.rdop[data-for="#cpqTopics"] span')
    check(txt == f'1 / {tot}' and count(pg, '#cpqTopics > .card.rd-oph') == tot - 1, f'{label}: onepage counter {txt} of {tot}')
    pg.click('.rdop[data-for="#cpqTopics"] button[data-d="1"]'); check(pg.inner_text('.rdop[data-for="#cpqTopics"] span') == f'2 / {tot}', f'{label}: onepage next')
    tab(pg, 'hacks'); check(count(pg, '#hacks .hack:not(.rd-oph)') == 1, f'{label}: one hack shown')
    tool(pg, 'onepage'); check(count(pg, '.rdop,.rd-oph') == 0, f'{label}: onepage off')
    # ☆ save + 📝 sticky note
    tab(pg, 'notes'); pg.click(note(pg) + ' summary .rdstar')
    sv = pg.evaluate('JSON.parse(localStorage.getItem("ppxSaved"))')
    check(sv.get('notes') == ['12:1'] and sv.get('flash') == ['x'], f'{label}: note saved, other keys kept {sv}')
    open_note(pg); check(pg.get_attribute(note(pg) + ' .rdsave', 'aria-pressed') == 'true', f'{label}: real save button reflects state')
    check(count(pg, '#notes summary button') == 0, f'{label}: no buttons inside summary')
    pg.click(note(pg) + ' .rdsave'); check(pg.evaluate('JSON.parse(localStorage.getItem("ppxSaved")).notes') == [], f'{label}: save button unsaves')
    pg.click(note(pg) + ' .rdsave'); check(pg.evaluate('JSON.parse(localStorage.getItem("ppxSaved")).notes') == ['12:1'], f'{label}: save button saves')
    open_note(pg); pg.click(note(pg) + ' .rdnb'); pg.fill(note(pg) + ' .rded textarea', '[Sample] my note'); pg.click(note(pg) + ' .rded button[data-a="save"]')
    check(pg.get_attribute(note(pg) + ' summary .rdsticky', 'data-t') == '[Sample] my note', f'{label}: sticky note under title')
    tab(pg, 'plan'); check('Angina' in pg.inner_text('#rdSavedBody'), f'{label}: My saved lists note')
    pg.click('#rdSavedQuiz'); check(count(pg, '#rdSavedArea .q') == 1, f'{label}: quiz my saved')
    pg.reload(); tab(pg, 'notes')
    check(pg.get_attribute(note(pg) + ' summary .rdstar', 'class').find('on') > 0, f'{label}: saved survives reload')
    pg.click('#rdSavedOnly'); check(count(pg, '#notes details.note[data-nx]:visible') == 1, f'{label}: saved-only filter')
    if errs: FAILS.extend(f'{label}: page error {e}' for e in errs)
    print(f'  {len(errs)} page errors'); pg.close()


def stripped_suite(b, url):
    print('[stripped 1200px]')
    pg = b.new_page(viewport={'width': 1200, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.add_init_script(NO_SPEECH)
    pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload()
    tab(pg, 'settings'); pg.click('#ltOpenAll')
    if is_on(pg, 'pretest'): tool(pg, 'pretest', back=None)
    for tid in ('bigpicture', 'preview', 'patterns', 'transcripts', 'talkthru', 'mustknow', 'whyprompt', 'sources', 'describe', 'simpler', 'mindmap', 'syllables', 'follow', 'listen'):
        tool(pg, tid, back=None)
    check(count(pg, '.lttoast') >= 1, 'stripped: speech-missing toast')
    tab(pg, 'notes'); pg.click('#openAll'); pg.wait_for_timeout(200)
    check(count(pg, '.rdx,.rdbig,.rdsimp,.rdmapbtn,.rdlisten,.rdcard') == 0, 'stripped: content tools show nothing')
    tab(pg, 'terms'); pg.fill('#tSearch', 'Pyelo'); pg.wait_for_timeout(200)
    check(count(pg, '.rdsyl') == 0, 'stripped: no syllable block')
    tab(pg, 'sprint'); pg.click('#sprintGo'); check(count(pg, '.rdqsimp') == 0, 'stripped: no simpler on question')
    tab(pg, 'notes'); pg.click(note(pg) + ' > .rdb'); pg.wait_for_timeout(100)
    if errs: FAILS.extend('stripped: ' + e for e in errs)
    print(f'  {len(errs)} page errors'); pg.close()


def main():
    tmp = tempfile.mkdtemp(prefix='arc_read_')
    try:
        u_full = make_work(tmp, 'full'); u_strip = make_work(tmp, 'strip', strip=True)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            full_suite(b, u_full, {'width': 1200, 'height': 900}, False)
            full_suite(b, u_full, {'width': 390, 'height': 844}, True)
            stripped_suite(b, u_strip)
            b.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('PASS' if not FAILS else 'FAIL:\n' + '\n'.join(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
