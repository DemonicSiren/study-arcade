"""Tests for extras_ext.py (+ the adaptive plan in timeline.js).
Builds two temp copies of the sample (one with 6 made-up teacher questions, one untouched) and drives them in Chromium
at 1200 px and 390 px. Honors ARCADE_ADDONS if set. Prints PASS or FAIL.
"""
import os, sys, json, shutil, subprocess, tempfile, base64, datetime
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
fails = []
def check(ok, msg):
    if not ok: fails.append(msg); print('  ✗', msg)

def make_work(tmp, name, teacher):
    w = os.path.join(tmp, name)
    shutil.copytree(SAMPLE, w, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    if teacher:
        stems = ['Which action should the nurse take FIRST for a client with [Sample] anemia and dizziness?',
                 'Why does a client with [Sample] anemia feel tired?',
                 'Which statement by the client needs further teaching about [Sample] iron pills?',
                 'Which finding is NOT expected in [Sample] anemia?',
                 'What is the priority for a client with [Sample] bleeding and low hemoglobin?',
                 'What is the normal range of [Sample] hemoglobin?']
        T = [{'id': f'T{i+1}', 'q': s, 'o': [f'[Sample] right {i}', f'[Sample] always wrong {i}', f'[Sample] wrong B{i}', f'[Sample] wrong C{i}'], 'e': '[Sample] Rationale.'} for i, s in enumerate(stems)]
        json.dump(T, open(os.path.join(w, 'src', 'teacher_all.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        p = os.path.join(w, 'out', 'S10.json'); d = json.load(open(p, encoding='utf-8'))
        d['teacher_keep'] = [t['id'] for t in T]; json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, ARCADE_WORK=w, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode: print(r.stdout[-500:], r.stderr[-1500:]); fails.append(f'{name}: BUILD FAILED'); return None
    return Path(os.path.join(w, 'site', 'index.html')).as_uri()

ROOM_STUB = r'''
(()=>{ const mk=(peers)=>{ let fn=null; const P=[{peer:"me",by:null,isMe:true,sameTab:true,kind:"viewer",guest:false,presence:{},updatedAt:0}].concat(peers);
  return { peers:()=>P, onPeers:(f)=>{ fn=f; setTimeout(()=>f({peers:P,joined:P,left:[],updated:[]}),10); return ()=>{ fn=null; }; },
    presence:(p)=>{ P[0]={...P[0],presence:{...P[0].presence,...p}}; Object.keys(p).forEach(k=>{ if(p[k]===null) delete P[0].presence[k]; }); if(fn) setTimeout(()=>fn({peers:P,joined:[],left:[],updated:[P[0]]}),5); return Promise.resolve(); },
    connected:()=>true, leave:()=>Promise.resolve() }; };
  const lobby=mk([{peer:"p2",by:null,isMe:false,sameTab:false,kind:"viewer",guest:false,presence:{studying:true},updatedAt:0}]);
  lobby.join=async(n)=>{ window.__joined=n; return mk([{peer:"p3",by:null,isMe:false,sameTab:false,kind:"viewer",guest:false,presence:{qb:{n:"Pat",s:20,host:false}},updatedAt:0}]); };
  window.claude={use:async(n)=>n==="room"?lobby:null}; })();
'''

def T(pg, js): return pg.evaluate(js)
def tool_on(pg, k): return T(pg, f'!!(window.__hl.ST.tools||{{}})["{k}"]')
def sw(pg, tid): pg.locator(f'#ltCard label:has(input[data-tool="{tid}"]) > span').first.click()
def nav(pg, t): pg.click(f'#nav button[data-t="{t}"]')
def iso(d): return d.strftime('%Y-%m-%d')

def run_page(b, url, vp, label, teacher, stub=False, scheme='dark'):
    pg = b.new_page(viewport=vp, color_scheme=scheme); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    if stub: pg.add_init_script(ROOM_STUB)
    pg.goto(url); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
    L = f'{label} {vp["width"]}px'
    today = datetime.date.today()
    if stub:
        nav(pg, 'settings'); pg.click('#ltOpenAll'); sw(pg, 'buddy'); pg.wait_for_timeout(300)
        check('1 other' in (pg.text_content('#xBuddy') or ''), f'{L}: buddy count with room stub')
        sw(pg, 'buddy'); pg.wait_for_timeout(100); check(pg.locator('#xBuddy').count() == 0, f'{L}: buddy chip removed when off')
        nav(pg, 'plan'); check(pg.is_visible('#xBattle'), f'{L}: battle card shown when room is available')
        pg.fill('#xBn', 'Sam'); pg.click('#xBnew'); pg.wait_for_timeout(200)
        check(T(pg, 'String(window.__joined||"")').startswith('qb-'), f'{L}: battle joined a named room')
        check('Pat' in pg.text_content('#xBattle') and 'Sam' in pg.text_content('#xBattle'), f'{L}: battle scoreboard shows names')
        pg.click('#xBgo'); pg.wait_for_timeout(3400)
        check(pg.locator('#xBattle .bopt').count() == 4, f'{L}: battle question shows')
        wk0 = T(pg, 'Object.keys(WEAK).length'); pg.locator('#xBattle .bopt').nth(0).click()
        check(T(pg, 'Object.keys(WEAK).length') == wk0, f'{L}: battle does not touch Weak Spots')
        check(pg.locator('#xBattle .bopt.ok').count() == 1, f'{L}: battle shows right answer')
        check(not errs, f'{L}: page errors {errs}'); pg.close(); return

    # ---- no db/room: buddy and battle hide quietly
    check(pg.locator('#xBattle').count() == 0, f'{L}: battle card should be removed without rooms')
    # ---- countdown chip
    exam = T(pg, 'localStorage.getItem("ppFinalDate")||TLDATE'); n = (datetime.date.fromisoformat(exam) - today).days
    check(str(n) in (pg.text_content('#xCount') or ''), f'{L}: countdown chip shows {n}')
    nav(pg, 'notes'); pg.click('#xCount'); check(T(pg, 'activeTab') == 'plan', f'{L}: chip opens Game Plan')
    # ---- teacher card
    if teacher:
        check(pg.is_visible('#xTeach') and 'NOT / EXCEPT' in pg.text_content('#xTeach'), f'{L}: teacher pattern card')
        nav(pg, 'test'); pg.click('#testGo'); pg.wait_for_timeout(100)
        check(T(pg, 'quiz&&quiz.list.length') == T(pg, 'ORDER_EX.reduce((s,x)=>s+Math.min(x[1],Q.filter(q=>q.c===x[0]).length),0)'), f'{L}: Real Exam Mix keeps its size')
        pg.click('#quitBtn')
    else:
        check(pg.locator('#xTeach').count() == 0, f'{L}: teacher card hidden without teacher questions')
    # ---- settings: bundles + Try it
    nav(pg, 'settings'); pg.click('#ltOpenAll')
    check(pg.locator('#xBundles button').count() >= 4, f'{L}: bundle buttons')
    pg.locator('#xBundles button', has_text='I lose focus').click()
    check(tool_on(pg, 'focusmode') and tool_on(pg, 'onenote'), f'{L}: focus bundle turned tools on')
    pg.click('#xUndoB'); check(not tool_on(pg, 'focusmode'), f'{L}: bundle undo')
    pg.locator('button[data-xtry="calm"]').click()
    check(T(pg, 'document.body.classList.contains("t-calm")') and pg.locator('.xtrybox').count() == 1, f'{L}: Try it turns calm on with a sample')
    check('"calm"' not in (T(pg, 'localStorage.getItem("ppFinalSettings")') or ''), f'{L}: Try it is not saved')
    pg.locator('button[data-xtry="calm"]').click()
    check(not T(pg, 'document.body.classList.contains("t-calm")') and pg.locator('.xtrybox').count() == 0, f'{L}: Try it stop undoes')
    # ---- vistimer
    sw(pg, 'vistimer'); check(T(pg, 'document.body.classList.contains("t-vistimer")'), f'{L}: vistimer class')
    nav(pg, 'sprint'); pg.click('#sprintGo'); pg.wait_for_timeout(1300)
    check(pg.locator('#tmr + .vtpie').count() == 1 and 'minute' in (pg.get_attribute('#tmr + .vtpie', 'aria-label') or ''), f'{L}: quiz timer pie with aria-label')
    check(not pg.is_visible('#tmr'), f'{L}: digits hidden under vistimer')
    check(pg.locator('.tbar .vtpie').count() >= 1, f'{L}: toolbar focus-timer pie')
    pg.click('#quitBtn'); nav(pg, 'settings'); sw(pg, 'vistimer')
    check(pg.locator('.vtpie').count() == 0, f'{L}: vistimer off removes pies')
    # ---- noise
    pg.click('#ltCard button[data-tool="noise"][data-v="brown"]'); pg.wait_for_timeout(100)
    check(T(pg, '__xx.noise()') == 'brown' and pg.is_visible('#xNzVol'), f'{L}: brown noise playing + volume slider')
    sw(pg, 'mute'); check(T(pg, '__xx.noise()') == '', f'{L}: mute silences noise'); sw(pg, 'mute')
    check(T(pg, '__xx.noise()') == 'brown', f'{L}: unmute resumes')
    pg.click('#ltCard button[data-tool="noise"][data-v=""]'); check(T(pg, '__xx.noise()') == '' and not pg.is_visible('#xNzVol'), f'{L}: noise off')
    # ---- slowgames
    check('t-slowgames' in T(pg, 'gBlast.toString()') and 't-slowgames' in T(pg, 'gRisk.toString()'), f'{L}: slowgames patched the games')
    sw(pg, 'slowgames'); nav(pg, 'games')
    if pg.locator('#gMenu .gcard[data-g="risk"]').count():
        pg.click('#gMenu .gcard[data-g="risk"]'); pg.wait_for_timeout(1200)
        if pg.locator('#rB').count():
            check(T(pg, '$("rB").style.width') in ('', '100%') and not pg.is_visible('.gbar'), f'{L}: Who\'s at Risk bar off')
        T(pg, 'gMenu()')
    nav(pg, 'settings'); sw(pg, 'slowgames'); check(not T(pg, 'document.body.classList.contains("t-slowgames")'), f'{L}: slowgames off')
    # ---- buddy without account: nothing shows, no errors
    sw(pg, 'buddy'); pg.wait_for_timeout(200); check(pg.locator('#xBuddy').count() == 0, f'{L}: buddy hidden with no db'); sw(pg, 'buddy')
    # ---- shortcut help
    pg.keyboard.press('?'); check(pg.is_visible('#xKeys'), f'{L}: ? opens shortcuts'); pg.keyboard.press('Escape'); check(pg.locator('#xKeys').count() == 0, f'{L}: Esc closes')
    pg.click('#xKeysBtn'); check(pg.is_visible('#xKeys'), f'{L}: ⌨️ button'); pg.click('#xKeysX')
    # ---- sounds
    pg.evaluate('document.getElementById("xVol").value=40;document.getElementById("xVol").dispatchEvent(new Event("input"));document.getElementById("xVol").dispatchEvent(new Event("change"))')
    pg.locator('label:has(#xChime) > span').click(); pg.click('#xBeepTest')
    check(T(pg, '__hl.ST.xVol') == 40 and T(pg, '__hl.ST.xChime') is True, f'{L}: volume + chime saved')
    # ---- countdown switch
    pg.locator('label:has(#xCountOn) > span').click(); check(pg.locator('#xCount').count() == 0, f'{L}: countdown hidden by its switch')
    pg.locator('label:has(#xCountOn) > span').click(); check(pg.locator('#xCount').count() == 1, f'{L}: countdown back')
    sw(pg, 'hidexp'); check(not pg.is_visible('#xCount'), f'{L}: hidexp hides countdown'); sw(pg, 'hidexp')
    # ---- match my device
    pg.locator('label:has(#xAuto) > span').click()
    pg.emulate_media(color_scheme='light'); pg.wait_for_timeout(100); check(T(pg, 'document.body.classList.contains("light")'), f'{L}: auto theme light')
    pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(100); check(not T(pg, 'document.body.classList.contains("light")'), f'{L}: auto theme dark')
    pg.locator('label:has(#xAuto) > span').click()
    # ---- My tabs
    first = T(pg, '[...document.querySelectorAll("#nav button")][0].dataset.t')
    pg.click(f'#xTabs button[data-dn="{first}"]'); check(T(pg, '[...document.querySelectorAll("#nav button")][1].dataset.t') == first, f'{L}: tab moved down')
    pg.click('#xTabs button[data-hd="games"]'); check(not pg.is_visible('#nav button[data-t="games"]'), f'{L}: tab hidden')
    pg.click('#xTabs button[data-st="flash"]'); pg.reload(); pg.wait_for_timeout(300)
    check(T(pg, 'activeTab') == 'flash', f'{L}: start tab opens')
    nav(pg, 'settings'); pg.click('#xTabsReset')
    check(pg.is_visible('#nav button[data-t="games"]') and T(pg, '[...document.querySelectorAll("#nav button")][0].dataset.t') == first, f'{L}: show all tabs reset')
    # ---- search all tabs
    pg.click('#lkBtn'); pg.fill('#lkIn', 'Sample'); pg.click('#xSearchAll')
    check(pg.locator('#xSearchOut .xres').count() >= 3 and pg.locator('#xSearchOut .xgrp').count() >= 2, f'{L}: search all tabs grouped results')
    pg.locator('#xSearchOut .xres').first.click(); check(not pg.is_visible('#lkPop'), f'{L}: result jumps')
    # ---- answers: stats, streak, session summary
    nav(pg, 'sprint'); pg.click('#sprintGo')
    for _ in range(3): pg.keyboard.press('1'); pg.keyboard.press('Enter')
    st = json.loads(T(pg, 'localStorage.getItem("ppxChStats")') or '{}')
    check(sum(v[1] for v in st.values()) == 3, f'{L}: per-unit stats recorded ({st})')
    check(iso(today) in (T(pg, 'localStorage.getItem("ppxDays")') or ''), f'{L}: study day recorded')
    pg.click('#quitBtn'); T(pg, '__xSummary()'); check('3 questions' in pg.text_content('#xSummary'), f'{L}: session summary')
    pg.click('#xSumGo')
    # ---- streak forgiveness
    days = [iso(today - datetime.timedelta(d)) for d in (0, 1, 3, 4)]
    T(pg, f'localStorage.setItem("ppxDays",JSON.stringify({json.dumps(days)}))')
    check(T(pg, '__xx.streak().n') == 4, f'{L}: one missed day forgiven')
    T(pg, '__hl.ST.xForgive=false'); check(T(pg, '__xx.streak().n') == 2, f'{L}: no forgiveness'); T(pg, '__hl.ST.xForgive=true')
    # ---- weekly check-in (never turns anything off by itself)
    nav(pg, 'settings'); pg.click('#ltOpenAll'); sw(pg, 'calm')
    for _ in range(2):
        T(pg, '__xCheckIn(true)'); pg.click('#xCkSave')
    check(tool_on(pg, 'calm') and pg.locator('button[data-xo="calm"]').count() == 1, f'{L}: check-in suggests, does not turn off')
    pg.click('button[data-xo="calm"]'); check(not tool_on(pg, 'calm'), f'{L}: suggestion button turns it off')
    # ---- adaptive plan + debrief
    ex = iso(today + datetime.timedelta(3))
    T(pg, f'localStorage.setItem("ppWeakFinal","{{}}");localStorage.setItem("ppFinalDate","{ex}");localStorage.setItem("ppxChStats",JSON.stringify({{"10":[10,10],"12":[10,10]}}));'
          'const d=JSON.parse(localStorage.getItem("ppDoneFinal")||"{}");d.tl={"s12_0":1};localStorage.setItem("ppDoneFinal",JSON.stringify(d));')
    pg.reload(); pg.wait_for_timeout(300)
    check(pg.locator('#tl input[data-k="sw10"]').count() == 1 and 'Swapped' in pg.text_content('#tl'), f'{L}: mastered unit reading swapped for a drill')
    check(pg.locator('#tl input[data-k="s12_0"]').count() == 1 and pg.locator('#tl input[data-k="sw12"]').count() == 0, f'{L}: ticked block not changed')
    check(not pg.is_visible('#xDebrief'), f'{L}: no debrief before the exam')
    T(pg, f'localStorage.setItem("ppFinalDate","{iso(today - datetime.timedelta(2))}")'); pg.reload(); pg.wait_for_timeout(300)
    check(pg.is_visible('#xDebrief'), f'{L}: debrief after the exam')
    pg.locator('#xDebrief button[data-xt]').first.click(); pg.locator('#xDebrief button[data-xs]').first.click()
    pg.fill('#xDbU', 'lab values'); pg.fill('#xDbS', '84%'); pg.click('#xDbCopy'); pg.wait_for_timeout(100)
    msg = pg.text_content('#xDbMsg'); code = msg[msg.find('STUDYDEBRIEF-'):].strip()
    try:
        d = json.loads(base64.b64decode(code[len('STUDYDEBRIEF-'):]).decode('utf-8'))
        check(d['topics'] and d['styles'] and d['unprepared'] == 'lab values' and d['score'] == '84%', f'{L}: debrief code content {d}')
    except Exception as e: check(False, f'{L}: debrief code did not decode ({e})')
    check(T(pg, '!!localStorage.getItem("ppxDebrief")'), f'{L}: debrief saved to ppxDebrief')
    # ---- light theme smoke
    nav(pg, 'settings'); pg.click('#ltOpenAll'); pg.click('#stTheme button[data-v="l-paper"]'); sw(pg, 'vistimer'); nav(pg, 'plan')
    check(not errs, f'{L}: page errors {errs}')
    pg.close()

def main():
    tmp = tempfile.mkdtemp(prefix='arc-extras-test-')
    try:
        u1 = make_work(tmp, 'teach', True); u2 = make_work(tmp, 'plain', False)
        if not (u1 and u2): raise SystemExit
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            for vp in ({'width': 1200, 'height': 900}, {'width': 390, 'height': 844}):
                print('teacher build', vp['width']); run_page(b, u1, vp, 'teach', True)
                print('plain build', vp['width']); run_page(b, u2, vp, 'plain', False, scheme='light')
                print('room stub', vp['width']); run_page(b, u1, vp, 'room', True, stub=True)
            b.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('PASS' if not fails else 'FAIL:\n' + '\n'.join(fails))
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
