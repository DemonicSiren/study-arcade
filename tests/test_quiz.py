"""quiz_ext tests: quiz learning tools, why-wrong rationale, look-alike Sprint, resume, Quiz defaults, Mock options, NGN item types.
Usage: python tests/test_quiz.py   (honors ARCADE_ADDONS; set PYTHONUTF8=1 on Windows)
Builds into its own temp copies of skills/study-arcade/references/demo-work (one with 3 sample NGN questions, one with the new helper fields stripped).
"""
import os, sys, json, shutil, subprocess, tempfile, time
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []

NGN = [
    {"id": "12-q-91", "type": "sata", "topic": "Angina", "q": "[Sample] Which findings should the nurse report? Select all that apply.",
     "choices": ["Chest pain at rest", "Heart rate 72", "New ST changes", "Pain eased by rest", "Sweating and pale"], "a": [0, 2, 4],
     "e": "[Sample] Rationale.", "think": ["Look for signs the heart is not getting oxygen", "Report anything new or at rest"]},
    {"id": "12-q-92", "type": "order", "topic": "Angina", "q": "[Sample] Put the nurse's actions in order.",
     "items": ["Check the airway", "Give oxygen", "Get a 12-lead ECG", "Call the provider"], "e": "[Sample] Rationale."},
    {"id": "12-q-93", "type": "matrix", "topic": "Heart failure", "q": "[Sample] For each finding, mark left or right heart failure.",
     "rows": ["Crackles", "Swollen neck veins", "Pink frothy sputum"], "cols": ["Left", "Right"], "a": [0, 1, 0], "e": "[Sample] Rationale."},
]
CLOZE = {"id": "x-cloze", "c": 12, "type": "cloze", "topic": "Angina", "q": "[Sample] The nurse should first {1} and then {2}.",
         "blanks": [["give oxygen", "walk the client"], ["get an ECG", "send home"]], "a": [0, 0], "e": "[Sample] Rationale."}
HL = {"id": "x-hl", "c": 12, "type": "highlight", "topic": "Angina", "q": "[Sample] Highlight the findings that need follow-up.",
      "parts": ["Client is 58.", "Pain 8/10 at rest.", "Ate breakfast.", "BP 82/50."], "a": [1, 3], "e": "[Sample] Rationale."}


def check(cond, msg):
    if not cond: FAILS.append(msg); print('  FAIL:', msg)


def make_work(kind):
    tmp = tempfile.mkdtemp(prefix='arc_quiz_')
    w = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, w, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    if kind == 'ngn':
        p = os.path.join(w, 'out', 'S12.json'); d = json.load(open(p, encoding='utf-8'))
        d['questions'] += [dict(q, c=12) for q in NGN]
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    else:  # strip the new helper fields
        for f in os.listdir(os.path.join(w, 'out')):
            p = os.path.join(w, 'out', f); d = json.load(open(p, encoding='utf-8'))
            for b in ('questions', 'nclex', 'cp', 'trapq', 'guideq'):
                for q in d.get(b) or []:
                    for k in ('think', 'ew', 'qs'): q.pop(k, None)
            for k in ('calc', 'labs', 'map'): d.pop(k, None)
            d['sort'] = []
            json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, ARCADE_WORK=w, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:]); sys.exit('BUILD FAILED (' + kind + ')')
    return tmp, Path(os.path.join(w, 'site', 'index.html')).as_uri()


def quiet(pg):
    """Other add-ons can pop toasts (session summary, check-ins) over the page; close those, keep ours."""
    pg.evaluate("document.querySelectorAll('.lttoast').forEach(t=>{ if(!t.querySelector('[id^=qz]')) t.remove(); })")


def tool(pg, tid, want=True):
    """Turn a Learning Tool on/off through the Settings card, like a student."""
    quiet(pg)
    pg.click('#nav button[data-t="settings"]')
    pg.evaluate("t=>{ const i=document.querySelector(`#ltCard input[data-tool='${t}']`); i.closest('details').open=true; }", tid)
    if pg.evaluate("t=>document.querySelector(`#ltCard input[data-tool='${t}']`).checked", tid) != want:
        pg.locator(f'#ltCard label:has(input[data-tool="{tid}"])').click()
    check(pg.evaluate("t=>document.body.classList.contains('t-'+t)", tid) == want, f'tool {tid} body class should be {want}')


def tab(pg, t):
    quiet(pg)
    pg.click(f'#nav button[data-t="{t}"]')


def go_quiz(pg, js_list, mode='learn', title='Test quiz', kind='sprint'):
    tab(pg, 'sprint')
    pg.evaluate(f"""()=>{{ $("sprintSetup").classList.add("hidden"); startQuiz({js_list},{{mode:"{mode}",area:"sprintArea",title:"{title}",kind:"{kind}",setup:"sprintSetup"}}); }}""")


def k_of(pg, idx):  # option button index showing original option idx (0 = correct)
    return pg.evaluate(f"quiz.list[quiz.i].order.indexOf({idx})")


def opt(pg, idx):
    pg.locator('#opts >> visible=true >> .opt').nth(k_of(pg, idx)).click()


def fresh(pg, url):
    pg.goto(url); pg.evaluate("localStorage.clear()"); pg.goto(url); pg.wait_for_timeout(250)


def no_helpers(pg, where, area):
    for sel in ('#qzCf', '.opt.tc-hide', '#qzAll4', '.qzthink', '.qzcftag'):
        check(pg.locator(f'{area} {sel}').count() == 0, f'{where}: learn helper {sel} must not appear')
    check(pg.locator('#qzUndo').count() == 0, f'{where}: undo must not appear')


def suite_desktop(pg, url):
    fresh(pg, url)
    # tools are in the spec's groups
    for g, t in (('memory', 'confidence'), ('memory', 'mistakes'), ('memory', 'mathspiral'), ('focus', 'just5'), ('motor', 'undo'),
                 ('language', 'keywords'), ('language', 'twochoice'), ('structure', 'thinkaloud')):
        check(pg.locator(f'#ltCard details[data-cat="{g}"] input[data-tool="{t}"]').count() == 1, f'{t} should be in group {g}')
    base_html = pg.evaluate("document.body.className")

    # NGN data arrived, single-answer questions untouched
    check(pg.evaluate("Q.filter(q=>q.type).length") == 3, 'three NGN questions in Q')
    check(pg.evaluate("Q.filter(q=>q.type).every(q=>q._ng&&q.o.length===1)"), 'NGN questions prepared')
    go_quiz(pg, "[Q.find(q=>!q.type)]")
    check(pg.locator('#opts >> visible=true >> .opt').count() == 4 and pg.locator('#ngn').count() == 0, 'single-answer question renders 4 options')

    # why each wrong answer is wrong (always on)
    go_quiz(pg, "[Q.find(q=>!q.type&&q.ew)]"); opt(pg, 1)
    check('Why' in pg.inner_text('.qzew'), 'ew: picked wrong option explained')
    check(pg.locator('.qzew details.qzewall summary').inner_text().strip() == 'See all', 'ew: See all toggle')
    pg.click('#nextBtn >> visible=true')  # finish -> review
    go_quiz(pg, "[Q.find(q=>!q.type&&q.ew)]"); opt(pg, 0)
    check(pg.locator('.qzew details').count() == 1, 'ew: correct answer still offers the others')

    # keywords
    tool(pg, 'keywords', True)
    go_quiz(pg, "[Q.find(q=>/FIRST/.test(q.q))]")
    check(pg.locator('#sprintArea .q mark.kw').count() >= 1 and pg.inner_text('#sprintArea .q mark.kw') == 'FIRST', 'keywords: FIRST marked')
    tool(pg, 'keywords', False); tab(pg, 'sprint')
    check(pg.locator('mark.kw').count() == 0 and 'FIRST' in pg.inner_text('#sprintArea .q'), 'keywords off: marks removed, text intact')

    # two choices
    tool(pg, 'twochoice', True)
    go_quiz(pg, "Q.filter(q=>!q.type).slice(0,3)")
    check(pg.locator('#opts >> visible=true >> .opt.tc-hide').count() == 2 and pg.locator('#qzAll4').count() == 1, 'twochoice hides 2 wrong')
    check(pg.locator(f'#opts >> visible=true >> .opt:nth-child({k_of(pg,0)+1})').get_attribute('class').find('tc-hide') < 0, 'twochoice keeps the correct one')
    pg.click('#qzAll4'); check(pg.locator('.opt.tc-hide').count() == 0, 'Show all 4 restores')
    opt(pg, 0); pg.click('#nextBtn >> visible=true')
    check(pg.locator('.opt.tc-hide').count() == 2, 'twochoice on next question')
    tool(pg, 'twochoice', False); tab(pg, 'sprint')
    check(pg.locator('.opt.tc-hide').count() == 0 and pg.locator('#qzAll4').count() == 0, 'twochoice off restores')

    # confidence
    tool(pg, 'confidence', True)
    go_quiz(pg, "Q.filter(q=>!q.type).slice(0,2)")
    check(pg.locator('#qzCf button').count() == 3, 'confidence bar shown')
    pg.keyboard.press('1'); check(not pg.evaluate("quiz.answered"), 'confidence: options locked until picked')
    pg.click('#qzCf button[data-cf="2"]'); key = pg.evaluate("qkey(quiz.list[0].q)")
    opt(pg, 1)
    check(pg.evaluate(f"WEAK[{json.dumps(key)}].need") == 3, 'confident miss needs 3 in a row')
    pg.click('#nextBtn >> visible=true'); pg.click('#qzCf button[data-cf="0"]'); opt(pg, 0); pg.click('#nextBtn >> visible=true')
    check('Confident but wrong' in pg.inner_text('#sprintArea'), 'confident-but-wrong list on results')
    for _ in range(2):
        go_quiz(pg, f"[ALLQ().find(q=>qkey(q)==={json.dumps(key)})]"); pg.click('#qzCf button[data-cf="1"]'); opt(pg, 0)
    check(pg.evaluate(f"!!WEAK[{json.dumps(key)}]"), 'confident miss still weak after 2 right')
    go_quiz(pg, f"[ALLQ().find(q=>qkey(q)==={json.dumps(key)})]"); pg.click('#qzCf button[data-cf="1"]'); opt(pg, 0)
    check(pg.evaluate(f"!WEAK[{json.dumps(key)}]"), 'confident miss graduates after 3 right')
    go_quiz(pg, "Q.slice(0,1)")
    tool(pg, 'confidence', False); tab(pg, 'sprint')
    check(pg.locator('#qzCf').count() == 0 and pg.locator('#opts.qzlock').count() == 0, 'confidence off unlocks')

    # undo
    tool(pg, 'undo', True)
    go_quiz(pg, "Q.filter(q=>!q.type).slice(0,2)")
    xp = pg.evaluate("S.xp"); key = pg.evaluate("qkey(quiz.list[0].q)"); opt(pg, 1)
    check(pg.locator('#qzUndo').count() == 1, 'undo toast appears')
    pg.click('#qzUndo')
    check(not pg.evaluate("quiz.answered") and pg.evaluate("S.xp") == xp and pg.evaluate(f"!WEAK[{json.dumps(key)}]"), 'undo reverses pick, XP and Weak Spots')
    check(pg.locator('#opts >> visible=true >> .opt:not([disabled])').count() == 4, 'undo re-enables options')
    pg.wait_for_timeout(3200); check(pg.locator('#qzUndo').count() == 0, 'undo toast gone after 3 s')
    tool(pg, 'undo', False)

    # thinkaloud
    tool(pg, 'thinkaloud', True)
    go_quiz(pg, "[Q.find(q=>!q.type&&q.think)]"); opt(pg, 0)
    check(pg.locator('.qzthink ol li').count() == 2, 'thinkaloud numbered steps')
    tool(pg, 'thinkaloud', False); check(pg.locator('.qzthink').count() == 0, 'thinkaloud off removes list')

    # learn helpers never in Exam mode / Real Exam Mix / Mock Exam
    for t in ('twochoice', 'confidence', 'undo', 'thinkaloud'): tool(pg, t, True)
    tab(pg, 'test'); pg.click('#testLen button[data-n="10"]'); pg.click('#testMode button[data-m="exam"]'); pg.click('#testGo')
    no_helpers(pg, 'Exam mode', '#testArea'); pg.keyboard.press('1'); pg.wait_for_timeout(400); no_helpers(pg, 'Exam mode after answer', '#testArea'); pg.click('#quitBtn >> visible=true')
    pg.click('#again >> visible=true'); pg.click('#testLen button[data-n="X"]'); pg.click('#testMode button[data-m="learn"]'); pg.click('#testGo')
    check('Real Exam Mix' in pg.inner_text('#testArea'), 'Real Exam Mix started')
    no_helpers(pg, 'Real Exam Mix', '#testArea'); pg.keyboard.press('1'); pg.wait_for_timeout(200); no_helpers(pg, 'Real Exam Mix after answer', '#testArea'); pg.click('#quitBtn >> visible=true'); pg.click('#again >> visible=true')
    tab(pg, 'mock'); pg.uncheck('#mockBreath'); pg.click('#mockGo'); pg.click('#mOpts .mopt >> nth=0')
    no_helpers(pg, 'Mock Exam', '#mockArea')
    for t in ('twochoice', 'confidence', 'undo', 'thinkaloud'): tool(pg, t, False)
    # mock resume (timer paused while away)
    tab(pg, 'mock'); pg.click('#mNext'); left = pg.evaluate("mock.left"); pg.wait_for_timeout(300)
    pg.reload(); pg.wait_for_timeout(2300); tab(pg, 'mock')
    check('Continue your' in pg.inner_text('#qzMRes') and 'mock exam (Q 2)' in pg.inner_text('#qzMRes'), 'mock resume offer')
    pg.click('#qzMRes button[data-r="go"]')
    check(pg.evaluate("mock.i") == 1 and pg.evaluate("mock.list[0].pick!==null"), 'mock resumes at Q2 with pick kept')
    check(left - pg.evaluate("mock.left") <= 2, 'mock timer paused while away')
    pg.click('#mSubmit'); pg.click('#mYes'); check(pg.evaluate("localStorage.getItem('ppxMockResume')") is None, 'mock resume cleared on submit')

    # mathspiral
    tool(pg, 'mathspiral', True)
    n_calc = pg.evaluate("__qz.CALCQ.length"); check(n_calc >= 1, 'calc problems turned into questions')
    tab(pg, 'sprint'); pg.click('#sprintCh button[data-c="all"]'); pg.click('#sprintGo')
    check(pg.evaluate("quiz.list.filter(it=>it.q.mspiral).length") == min(2, n_calc), 'mathspiral mixes math into Sprint')
    pg.evaluate("quiz.i=quiz.list.findIndex(it=>it.q.mspiral); renderQ()"); s0 = pg.evaluate("quiz.seconds"); pg.wait_for_timeout(2200)
    check(pg.evaluate("quiz.seconds") == s0 and pg.locator('.chip.qzmath').count() == 1, 'math problem is untimed')
    pg.click('#quitBtn >> visible=true'); pg.click('#again >> visible=true'); tool(pg, 'mathspiral', False)
    tab(pg, 'sprint'); pg.click('#sprintGo'); check(pg.evaluate("quiz.list.filter(it=>it.q.mspiral).length") == 0, 'mathspiral off')
    pg.click('#quitBtn >> visible=true'); pg.click('#again >> visible=true')

    # mix look-alikes
    tab(pg, 'sprint'); check(pg.locator('#sprintCh button[data-c="mix"]').count() == 1, 'look-alikes button')
    pg.click('#sprintCh button[data-c="mix"]'); pg.click('#sprintGo')
    tops = pg.evaluate("quiz.list.map(it=>it.q.topic)")
    check('Look-alikes' in pg.inner_text('#sprintArea') and len(tops) >= 4, 'look-alikes sprint started')
    check(all(tops[i] != tops[i + 1] for i in range(0, len(tops) - 1, 2)), f'look-alikes alternate topics {tops}')
    pg.click('#quitBtn >> visible=true'); pg.click('#again >> visible=true')

    # just5 + mistakes
    tool(pg, 'just5', True); check(pg.is_visible('#qzJust5'), 'just5 button visible')
    pg.click('#qzJust5'); check(pg.evaluate("quiz.kind") == 'just5' and pg.evaluate("quiz.list.length") == 5, 'just5 starts 5 questions')
    check(not pg.is_visible('#qzJust5'), 'just5 button hidden while quizzing')
    for i in range(5):
        opt(pg, 1 if i < 2 else 0); pg.click('#nextBtn >> visible=true')
    check(pg.locator('#qzMore5').count() == 1, 'just5 Keep going toast')
    pg.click('#qzMore5'); check(pg.evaluate("quiz.kind") == 'just5' and pg.evaluate("quiz.i") == 0, '5 more starts again'); pg.click('#quitBtn >> visible=true')
    tool(pg, 'just5', False); check(not pg.is_visible('#qzJust5'), 'just5 off hides button')
    pg.evaluate("wRecord(Q.find(q=>/FIRST/.test(q.q)),false); wRecord(__qz.CALCQ[0],false)")
    tool(pg, 'mistakes', True); tab(pg, 'weak')
    txt = pg.inner_text('#qzMist') if pg.locator('#qzMist').count() else ''
    check('mistake patterns' in txt and 'Math' in txt, 'mistakes card with math tag')
    pg.click('#qzMist button[data-mt="math"]'); check(pg.evaluate("quiz.list.every(it=>it.q.mspiral)"), 'mistakes Drill math'); pg.click('#quitBtn >> visible=true')
    tool(pg, 'mistakes', False); tab(pg, 'weak'); check(pg.locator('#qzMist').count() == 0, 'mistakes off removes card')

    # all tools off -> page back to how it was
    tab(pg, 'plan')
    check(pg.evaluate("document.body.className") == base_html, 'body classes back to start')
    for sel in ('mark.kw', '.tc-hide', '#qzAll4', '#qzCf', '.qzthink', '#qzMist', '#qzUndo'):
        check(pg.locator(sel).count() == 0, f'leftover {sel}')

    # resume an unfinished quiz
    tab(pg, 'test'); pg.click('#testLen button[data-n="10"]'); pg.click('#testMode button[data-m="learn"]'); pg.click('#testGo')
    for _ in range(2):  # the shuffled quiz may hand us an NGN item, where "1" only ticks a box
        pg.keyboard.press('1'); pg.wait_for_timeout(150)
        if not pg.locator('#nextBtn >> visible=true').count() and pg.locator('#ngnGo >> visible=true').count():
            pg.click('#ngnGo >> visible=true'); pg.wait_for_timeout(150)
        if pg.locator('#nextBtn >> visible=true').count(): pg.click('#nextBtn >> visible=true')
        else: pg.evaluate('next()')
    pg.reload(); pg.wait_for_timeout(900); tab(pg, 'test')
    check('Continue your 10-question quiz (Q 3)' in pg.inner_text('#qzRes'), 'resume offer text')
    pg.click('#qzRes button[data-r="go"]')
    check(pg.evaluate("quiz.i") == 2 and pg.evaluate("quiz.picks.length") == 2 and pg.evaluate("quiz.list.length") == 10, 'resume restores position')
    pg.reload(); pg.wait_for_timeout(900); tab(pg, 'test'); pg.click('#qzRes button[data-r="no"]')
    check(pg.evaluate("localStorage.getItem('ppxQuizResume')") is None and pg.locator('#qzRes').count() == 0, 'Start over clears')

    # Quiz defaults
    tab(pg, 'settings')
    pg.click('#qzCard [data-qd="n"] button[data-v="25"]'); pg.click('#qzCard [data-qd="mode"] button[data-v="exam"]')
    pg.reload(); pg.wait_for_timeout(300)
    check('sel' in pg.get_attribute('#testLen button[data-n="25"]', 'class') and 'sel' in pg.get_attribute('#testMode button[data-m="exam"]', 'class'), 'defaults preselect length and mode')
    check(pg.evaluate("__hl.ST.quiz.n") == '25', 'defaults stored in ST.quiz')
    tab(pg, 'settings'); pg.click('#qzCard [data-qd="rat"] button[data-v="end"]'); pg.click('#qzCard [data-qd="adv"] button[data-v="1"]')
    go_quiz(pg, "[Q.find(q=>!q.type&&q.ew), Q.filter(q=>!q.type)[3]]"); opt(pg, 0)
    check('rationale at the end' in pg.inner_text('#fb') and pg.locator('.qzew').count() == 0, 'rationale at the end')
    pg.wait_for_timeout(1400); check(pg.evaluate("quiz.i") == 1, 'auto-advance after 1 s')
    pg.click('#quitBtn >> visible=true')
    tab(pg, 'settings'); pg.locator('#qzCard label:has(input[data-qdc="norep"])').click()
    pg.evaluate("()=>{ const q=Q.find(x=>!x.type); localStorage.setItem('ppxQuizRight',JSON.stringify({[q.id]:2})); }"); pg.reload(); pg.wait_for_timeout(200)
    go_quiz(pg, "Q.filter(q=>!q.type).slice(0,3)", kind='test')
    check(pg.evaluate("quiz.list.length") == 2, "don't repeat questions I got right twice")
    pg.click('#quitBtn >> visible=true')
    tab(pg, 'settings'); pg.click('#qzCard [data-qd="mockN"] button[data-v="30"]'); pg.locator('#qzCard label:has(input[data-qdc="mockWeak"])').click()
    check('not exam-like' in pg.inner_text('#qzCard').lower(), 'weak weighting labeled not exam-like')
    check(pg.evaluate("mPlan().reduce((s,x)=>s+x[1],0)") == 30, 'mock 30 questions')
    check(pg.evaluate("mPick().length") > 0 and pg.evaluate("mPick().every(x=>!x.q.type)"), 'weighted mock picks, no NGN in mock')
    tab(pg, 'mock'); check('30 questions' in pg.inner_text('#qzMockNote'), 'mock note shows options')
    tab(pg, 'settings'); pg.click('#qzCard [data-qd="mockN"] button[data-v=""]'); pg.locator('#qzCard label:has(input[data-qdc="mockWeak"])').click()
    for k, v in (('n', 'X'), ('mode', 'learn'), ('rat', 'now'), ('adv', '0')): pg.click(f'#qzCard [data-qd="{k}"] button[data-v="{v}"]')
    pg.locator('#qzCard label:has(input[data-qdc="norep"])').click()
    check(pg.locator('#qzMockNote').count() == 0, 'mock note gone when options reset')

    # NGN item types
    go_quiz(pg, "Q.filter(q=>q.type==='sata')")
    check(pg.locator('#ngn button.opt').count() == 5 and 'Select all' in pg.inner_text('#sprintArea'), 'sata renders')
    for t in ("Chest pain at rest", "New ST changes", "Sweating and pale"):
        pg.locator('#ngn button.opt', has_text=t).click()
    tool(pg, 'thinkaloud', True); tab(pg, 'sprint')
    pg.click('#ngnGo'); check('Full credit' in pg.inner_text('#fb') and pg.locator('.qzthink').count() == 1, 'sata full credit + think steps')
    tool(pg, 'thinkaloud', False); tab(pg, 'sprint')
    go_quiz(pg, "Q.filter(q=>q.type==='sata')")
    for t in ("Chest pain at rest", "Heart rate 72"): pg.locator('#ngn button.opt', has_text=t).click()
    pg.click('#ngnGo'); f = pg.inner_text('#fb'); check('Partial' in f and '0/3' in f and '−1' in f, f'sata +/- scoring: {f[:80]}')
    pg.click('#nextBtn >> visible=true'); check('Select:' in pg.inner_text('#sprintArea'), 'review shows the NGN answer')
    go_quiz(pg, "Q.filter(q=>q.type==='order')")
    for _ in range(12):  # bubble into the right order with the arrow buttons
        cur = pg.evaluate("quiz.list[0].ng.ord")
        if cur == sorted(cur): break
        p = next(i for i in range(len(cur)) if cur[i] != i); pg.click(f'#ngn button[data-up="{cur.index(p)}"]')
    pg.click('#ngnGo'); check('Full credit' in pg.inner_text('#fb'), 'order full credit')
    go_quiz(pg, "Q.filter(q=>q.type==='matrix')")
    for r, c in ((0, 0), (1, 0), (2, 0)): pg.click(f'#ngn .ngcell[data-r="{r}"][data-c="{c}"]')
    pg.click('#ngnGo'); check('2/3' in pg.inner_text('#fb'), 'matrix partial credit 2/3')
    pg.evaluate(f"window.__X=[{json.dumps(CLOZE)},{json.dumps(HL)}].map(__qz.ngnPrep)")
    go_quiz(pg, "[__X[0]]"); pg.click('#ngnGo'); check('Fill every blank' in pg.inner_text('#ngnMsg'), 'cloze asks to fill blanks')
    pg.select_option('#ngn select[data-b="0"]', '0'); pg.select_option('#ngn select[data-b="1"]', '1'); pg.click('#ngnGo')
    check('1/2' in pg.inner_text('#fb'), 'cloze partial credit')
    go_quiz(pg, "[__X[1]]"); pg.locator('#ngn .nghl[data-i="1"]').click(); pg.locator('#ngn .nghl[data-i="3"]').click(); pg.click('#ngnGo')
    check('Full credit' in pg.inner_text('#fb'), 'highlight full credit')
    go_quiz(pg, "Q.filter(q=>q.type).concat([__X[0]])", mode='exam')
    pg.locator('#ngn button.opt').first.click(); pg.click('#ngnGo'); pg.wait_for_timeout(450)
    check(pg.evaluate("quiz.i") == 1 and pg.locator('#fb .fb').count() == 0, 'NGN exam mode: no feedback, auto next')
    pg.click('#quitBtn >> visible=true')


def suite_phone(pg, url):
    fresh(pg, url)
    pg.click('#nav button[data-t="settings"]'); pg.click('#stTheme button[data-v="l-paper"]')
    check(pg.evaluate("document.body.classList.contains('light')"), 'light theme on')
    check(pg.is_visible('#qzCard'), 'Quiz defaults card visible at 390')
    for t in ('confidence', 'twochoice', 'keywords', 'just5'): tool(pg, t, True)
    go_quiz(pg, "[Q.find(q=>/FIRST/.test(q.q))]")
    check(not pg.is_visible('#qzJust5'), '390: floating ▶ 5 hidden while answering')
    hs = pg.evaluate("[...document.querySelectorAll('#qzCf button,#qzAll4')].map(b=>b.getBoundingClientRect().height)")
    check(hs and min(hs) >= 44, f'390: helper tap targets >= 44px {hs}')
    bg = pg.evaluate("getComputedStyle(document.querySelector('mark.kw')).backgroundColor")
    check(bg not in ('rgba(0, 0, 0, 0)', ''), 'light: keyword mark visible')
    for t in ('confidence', 'twochoice', 'keywords', 'just5'): tool(pg, t, False)
    go_quiz(pg, "Q.filter(q=>q.type==='matrix').concat(Q.filter(q=>q.type==='order'))")
    hs = pg.evaluate("[...document.querySelectorAll('#ngn .ngcell')].map(b=>b.getBoundingClientRect().height)")
    check(min(hs) >= 44, '390: grid cells >= 44px')
    w = pg.evaluate("document.querySelector('#sprintArea .card').scrollWidth<=document.documentElement.clientWidth+1")
    check(w, '390: NGN grid fits the screen')
    pg.screenshot(path=os.path.join(tempfile.gettempdir(), 'arc_quiz_390.png'))


def suite_stripped(pg, url):
    fresh(pg, url)
    for t in ('thinkaloud', 'mathspiral', 'mistakes', 'keywords'): tool(pg, t, True)
    tab(pg, 'sprint'); check(pg.locator('#sprintCh button[data-c="mix"]').count() == 0, 'no look-alike button without sort pairs')
    pg.click('#sprintGo'); check(pg.evaluate("quiz.list.filter(it=>it.q.mspiral).length") == 0, 'no math without calc')
    opt(pg, 1); check(pg.locator('.qzthink').count() == 0 and pg.locator('.qzew').count() == 0, 'no think/ew without fields')
    pg.click('#quitBtn >> visible=true')
    for t in ('thinkaloud', 'mathspiral', 'mistakes', 'keywords'): tool(pg, t, False)


def main():
    t0 = time.time()
    tmp1, url = make_work('ngn'); tmp2, url2 = make_work('strip')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, vp, fn, u in (('desktop', {'width': 1200, 'height': 900}, suite_desktop, url),
                                ('phone', {'width': 390, 'height': 844}, suite_phone, url),
                                ('stripped', {'width': 1200, 'height': 900}, suite_stripped, url2)):
            pg = b.new_page(viewport=vp); errs = []
            pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
            print(f'[{name}]')
            try: fn(pg, u)
            except Exception as e:
                import traceback; ln=[f for f in traceback.extract_tb(e.__traceback__) if f.filename.endswith('test_quiz.py')][-1].lineno
                FAILS.append(f'{name}: exception at test line {ln}: {str(e)[:300]}'); print('  EXC line', ln, str(e)[:300])
            for e in errs: FAILS.append(f'{name}: page error {e}'); print('  PAGE ERROR', e)
            pg.close()
        b.close()
    for t in (tmp1, tmp2): shutil.rmtree(t, ignore_errors=True)
    print(f'{time.time()-t0:.0f}s')
    if FAILS:
        print('FAIL', len(FAILS)); [print(' -', f) for f in FAILS]; sys.exit(1)
    print('PASS')


if __name__ == '__main__':
    main()
