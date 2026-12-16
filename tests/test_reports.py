"""🛠️ Question reports, 🧹 Reset and backup, 🗑️ Clear my data (reports_ext.py).
Builds the sample into a temp copy (honors ARCADE_ADDONS if set), drives it in headless Chromium, prints PASS.
Usage: python tests/test_reports.py
"""
import os, sys, json, shutil, tempfile, subprocess, base64
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def check(cond, what):
    if not cond:
        FAILS.append(what); print('  FAIL:', what)


def build(work):
    env = dict(os.environ, ARCADE_WORK=work, PYTHONUTF8='1')
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=env, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:]); sys.exit('BUILD FAILED')
    return os.path.join(work, 'site', 'index.html')


def ids(pg, arr):
    return pg.evaluate(f"typeof {arr}!=='undefined' ? {arr}.map(q=>q.id) : []")


def main():
    tmp = tempfile.mkdtemp(prefix='arc_rep_')
    work = os.path.join(tmp, 'w')
    shutil.copytree(SAMPLE, work, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    page = build(work)
    url = Path(page).as_uri()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 1200, 'height': 900}, accept_downloads=True)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(300)
        tab = lambda t: pg.click(f'#nav button[data-t="{t}"]')

        # ---- 1. report + Hide from a running Sprint ----
        print('1. report + hide')
        tab('sprint'); pg.click('#sprintGo')
        check(pg.locator('#sprintArea .qrep').count() == 1, 'Report button in the Sprint header')
        hid = pg.evaluate('quiz.list[quiz.i].q.id')
        pg.evaluate('wRecord(quiz.list[quiz.i].q,false)')  # make it a weak spot first
        pg.click('#sprintArea .qrep')
        check(pg.is_visible('#qfSheet'), 'report sheet opens')
        pg.click('#qfSheet button:has-text("The answer key is wrong")')
        pg.click('#qfHide')
        check(not pg.is_visible('#qfSheet'), 'sheet closes after Hide')
        check(pg.evaluate('quiz.list.every(it=>it.q.id!==%s)' % json.dumps(hid)), 'hidden question skipped in the running sprint')

        def hidden_everywhere(label):
            for arr in ('Q', 'NCX', 'GQ', 'CPQ', 'TRQ'):
                check(hid not in ids(pg, arr), f'{label}: {hid} still in {arr}')
            check(hid not in pg.evaluate('wList("all").map(q=>q.id)'), f'{label}: still in Weak Spots')
            for _ in range(4):
                tab('sprint')
                if pg.is_visible('#again'): pg.click('#again')
                pg.evaluate('quiz=null; $("sprintArea").innerHTML=""; $("sprintSetup").classList.remove("hidden")')
                pg.click('#sprintGo')
                check(hid not in pg.evaluate('quiz.list.map(it=>it.q.id)'), f'{label}: in a Sprint')
            tab('test'); pg.evaluate('$("testArea").innerHTML=""; $("testSetup").classList.remove("hidden")')
            pg.click('#testLen button[data-n="X"]'); pg.click('#testGo')
            check(hid not in pg.evaluate('quiz.list.map(it=>it.q.id)'), f'{label}: in the Real Exam Mix')
            pg.evaluate('$("testArea").innerHTML=""; $("testSetup").classList.remove("hidden")')
            pg.click('#testLen button[data-n="999"]'); pg.click('#testGo')
            check(hid not in pg.evaluate('quiz.list.map(it=>it.q.id)'), f'{label}: in Practice (everything)')
            check(hid not in pg.evaluate('mPool().map(q=>q.id)'), f'{label}: in the Mock pool')
        hidden_everywhere('after hide')
        pg.reload(); pg.wait_for_timeout(300)
        hidden_everywhere('after reload')
        st = pg.evaluate('JSON.parse(localStorage.getItem("ppxQfix")).r')
        check(st.get(hid, {}).get('status') == 'hidden' and st[hid]['reasons'] == ['The answer key is wrong'], 'stored as hidden with reason')

        # ---- 2. editor ----
        print('2. editor')
        eid = pg.evaluate('Q.find(q=>q.id && TRQ.some(t=>t.id===q.id)) ? Q.find(q=>TRQ.some(t=>t.id===q.id)).id : Q[3].id')
        orig = pg.evaluate('(()=>{const q=Q.find(q=>q.id===%s); return {q:q.q,o:q.o.slice()};})()' % json.dumps(eid))
        tab('test'); pg.evaluate('$("testSetup").classList.add("hidden"); startQuiz([Q.find(q=>q.id===%s)],{mode:"learn",area:"testArea",title:"t",kind:"test",setup:"testSetup"})' % json.dumps(eid))
        pg.click('#testArea .qrep'); pg.click('#qfSheet button:has-text("Typo or confusing wording")'); pg.click('#qfFix')
        check(pg.is_visible('#qfeQ'), 'editor opens')
        o0 = pg.input_value('#qfeO0')
        pg.fill('#qfeO1', o0); pg.click('#qfeSave')
        check('same' in pg.text_content('#qfeMsg'), 'editor refuses duplicate options')
        pg.fill('#qfeO1', ''); pg.click('#qfeSave')
        check('need text' in pg.text_content('#qfeMsg'), 'editor refuses an empty option')
        pg.fill('#qfeO1', '[Sample] Brand new right answer')
        pg.fill('#qfeQ', '[Sample] Edited stem about the heart?')
        pg.check('#qfeC1'); pg.click('#qfeSave')
        check(not pg.is_visible('#qfSheet'), 'editor closes on save')

        def edited_everywhere(label):
            for arr in ('Q', 'TRQ'):
                got = pg.evaluate('(()=>{const q=%s.find(q=>q.id===%s); return q?{q:q.q,o0:q.o[0]}:null;})()' % (arr, json.dumps(eid)))
                if got is None and arr == 'TRQ': continue
                check(got and got['q'] == '[Sample] Edited stem about the heart?' and got['o0'] == '[Sample] Brand new right answer', f'{label}: edit not applied in {arr}: {got}')
            check('Edited stem' in pg.text_content('#testArea .q'), f'{label}: edited stem on screen')
            check('edited by you' in pg.text_content('#testArea'), f'{label}: edited chip')
        edited_everywhere('after save')
        pg.reload(); pg.wait_for_timeout(300); tab('test')
        pg.evaluate('$("testSetup").classList.add("hidden"); startQuiz([Q.find(q=>q.id===%s)],{mode:"learn",area:"testArea",title:"t",kind:"test",setup:"testSetup"})' % json.dumps(eid))
        edited_everywhere('after reload')
        # Restore from Settings
        tab('settings')
        row = pg.locator(f'#qfList .qfitem[data-k="{eid}"]')
        check(row.count() == 1, 'report row in Settings')
        row.locator('button[data-qa="restore"]').click()
        back = pg.evaluate('(()=>{const q=Q.find(q=>q.id===%s); return {q:q.q,o:q.o};})()' % json.dumps(eid))
        check(back == orig, 'Restore brings back the original')
        check(pg.locator(f'#qfList .qfitem[data-k="{hid}"] button[data-qa="unhide"]').count() == 1, 'Un-hide button for the hidden one')
        # edit again (kept for the RESOLVED step)
        row.locator('button[data-qa="edit"]').click(); pg.fill('#qfeQ', '[Sample] Edited again?'); pg.click('#qfeSave')
        check(pg.evaluate('Q.find(q=>q.id===%s).q' % json.dumps(eid)) == '[Sample] Edited again?', 'Edit from Settings')

        # a third report: Send to Claude
        sid = pg.evaluate('Q.find(q=>q.id!==%s&&q.id!==%s).id' % (json.dumps(hid), json.dumps(eid)))
        tab('test'); pg.evaluate('$("testSetup").classList.add("hidden"); startQuiz([Q.find(q=>q.id===%s)],{mode:"learn",area:"testArea",title:"t",kind:"test",setup:"testSetup"})' % json.dumps(sid))
        pg.click('#testArea .qrep'); pg.click('#qfSend')
        check(pg.is_visible('#qfSheet') and 'reason' in pg.text_content('#qfMsg'), 'Send needs a reason')
        pg.click('#qfSheet button:has-text("Not on my exam")'); pg.fill('#qfNote', '[Sample] not in my unit'); pg.click('#qfSend')
        check(sid in pg.evaluate('Q.map(q=>q.id)'), 'sent question stays in quizzes')
        check('Reported' in pg.text_content('#testArea'), 'reported chip')

        # ---- 3. fix code ----
        print('3. fix code')
        tab('settings'); pg.click('#qfCopy'); pg.wait_for_timeout(200)
        code = pg.text_content('#qfCode'); code = code[code.index('STUDYFIX-'):]
        d = json.loads(base64.b64decode(code[len('STUDYFIX-'):]).decode('utf-8'))
        check(d.get('version') == 2 and 'subject' in d and d.get('built'), f'fix code header {list(d)}')
        check(len(d['reports']) == 3, f'3 reports in code, got {len(d["reports"])}')
        for r in d['reports']:
            check(all(k in r for k in ('id', 'status', 'reasons', 'snap')) and r['snap'].get('o') and len(r['snap']['o']) == 4, f'report fields {r}')
        stt = {r['id']: r['status'] for r in d['reports']}
        check(stt == {hid: 'hidden', eid: 'edited', sid: 'open'}, f'statuses {stt}')
        with pg.expect_download() as dlw: pg.click('#qfDl')
        dj = json.loads(Path(dlw.value.path()).read_text(encoding='utf-8'))
        check(len(dj['reports']) == 3, 'download .json has the reports')

        # ---- 4. Mock Exam: no report button while running ----
        print('4. mock exam')
        tab('mock'); pg.evaluate('$("mockBreath").checked=false')
        pg.click('#mockGo')
        check(pg.locator('#mockArea .mopt').count() == 4, 'mock running')
        check(pg.locator('#mockArea .qrep').count() == 0, 'no Report button during a running Mock Exam')
        pg.click('#mNext'); check(pg.locator('.qrep:visible').count() == 0, 'still none on Q2')
        pg.click('#mSubmit'); pg.click('#mYes')
        check(pg.locator('#mockArea .review .qrep').count() > 0, 'Report buttons in the mock results review')

        # ---- 5. 390px, light theme: sheet fits and buttons are big enough ----
        print('5. phone + light')
        pg.set_viewport_size({'width': 390, 'height': 844})
        for light in (False, True):
            pg.evaluate(f'document.body.classList.toggle("light",{str(light).lower()})')
            tab('sprint'); pg.evaluate('quiz=null; $("sprintArea").innerHTML=""; $("sprintSetup").classList.remove("hidden")'); pg.click('#sprintGo')
            bb = pg.locator('#sprintArea .qrep').bounding_box()
            check(bb and bb['height'] >= 44, f'report button tap target {bb}')
            pg.click('#sprintArea .qrep')
            box = pg.locator('#qfSheet .qfbox').bounding_box()
            check(box and box['x'] >= 0 and box['x'] + box['width'] <= 391, f'sheet fits 390px {box}')
            small = pg.evaluate('[...document.querySelectorAll("#qfSheet button")].filter(b=>b.getBoundingClientRect().height<44).map(b=>b.textContent)')
            check(not small, f'small buttons in sheet {small}')
            pg.keyboard.press('Escape'); check(not pg.is_visible('#qfSheet'), 'Escape closes the sheet')
        pg.evaluate('document.body.classList.remove("light")'); pg.set_viewport_size({'width': 1200, 'height': 900})

        # ---- 6. RESOLVED: rebuild with a fixlog (remove the hidden one, fix the edited one, keep the sent one) ----
        print('6. RESOLVED toast')
        json.dump({hid: {'action': 'remove', 'why': '[Sample] off scope', 'date': '2026-12-09'},
                   eid: {'action': 'fix', 'why': '[Sample] key corrected', 'date': '2026-12-09', 'q': '[Sample] Claude fixed stem?'},
                   sid: {'action': 'keep', 'why': '[Sample] it is on the blueprint', 'date': '2026-12-09'}},
                  open(os.path.join(work, 'fixlog.json'), 'w', encoding='utf-8'))
        build(work); pg.reload(); pg.wait_for_timeout(400)
        t = pg.locator('.lttoast:has-text("Claude reviewed")')
        check(t.count() == 1, 'RESOLVED toast shows')
        if t.count():
            check('3 reported questions: 1 fixed, 1 removed, 1 kept' in t.text_content(), f'toast text {t.text_content()}')
        r = pg.evaluate('JSON.parse(localStorage.getItem("ppxQfix")).r')
        check(r[hid]['hide'] is False and r[hid]['status'] == 'resolved', 'hide dropped for removed id')
        check(r[eid]['edit'] is None and r[eid]['status'] == 'resolved', 'edit dropped for fixed id')
        check(hid not in ids(pg, 'Q'), 'removed question absent')
        check(pg.evaluate('Q.find(q=>q.id===%s).q' % json.dumps(eid)) == '[Sample] Claude fixed stem?', 'fixed question shows new text')
        if t.count():
            t.locator('#qfWhy').click()
            check(pg.is_visible('#qfCard') and 'key corrected' in pg.text_content('#qfList'), 'tap to see why opens the list')
        pg.reload(); pg.wait_for_timeout(400)
        check(pg.locator('.lttoast:has-text("Claude reviewed")').count() == 0, 'RESOLVED toast only once')

        # ---- 7. Reset and backup ----
        print('7. reset + backup')
        pg.evaluate('wRecord(Q[0],false); MOCKH.push({p:50,d:"1/1"}); localStorage.setItem("ppMockFinal",JSON.stringify(MOCKH)); gBest("zz",5)')
        tab('settings')
        with pg.expect_download() as dlw: pg.click('#rbSave')
        bk = json.loads(Path(dlw.value.path()).read_text(encoding='utf-8'))
        check(bk['kind'] == 'study-arcade-backup' and 'ppxQfix' in bk['keys'] and 'ppWeakFinal' in bk['keys'], f'backup keys {list(bk.get("keys", {}))}')
        pg.click('#rbGo'); check('Tick' in pg.text_content('#rbMsg'), 'reset needs a pick')
        pg.locator('#rbPick label:has(input[value="weak"])').click(); pg.locator('#rbPick label:has(input[value="mock"])').click()
        pg.click('#rbGo')
        check(pg.evaluate('Object.keys(WEAK).length') > 0, 'first tap does not reset')
        pg.click('#rbGo')
        check(pg.evaluate('Object.keys(WEAK).length') == 0 and pg.evaluate('MOCKH.length') == 0, 'weak + mock reset')
        check(pg.evaluate('GB.zz') == 5, 'game scores untouched')
        bp = os.path.join(tmp, 'backup.json'); json.dump(bk, open(bp, 'w', encoding='utf-8'))
        pg.set_input_files('#rbFile', bp); pg.wait_for_timeout(1800)
        check(pg.evaluate('MOCKH.length') > 0 and pg.evaluate('Object.keys(WEAK).length') > 0, 'restore from backup')

        # ---- 8. Clear my data (with a stubbed account db) ----
        print('8. clear my data')
        ctx2 = b.new_context(viewport={'width': 390, 'height': 844})
        ctx2.add_init_script('''(()=>{ const W=k=>{ try{ const a=JSON.parse(localStorage.getItem("zzSets")||"[]"); a.push(k); localStorage.setItem("zzSets",JSON.stringify(a)); }catch(_){} };
          const doc=n=>({get:async()=>({exists:false,data:()=>({}),metadata:{fromCache:false}}),set:async v=>{ const ks=Object.keys(v); if(ks.length===0||(v.__wiped&&ks.every(k=>k==="__v"||k==="__wiped"))) W(n); }});
          window.claude={use:async t=>t==="db"?{collection:()=>({doc})}:{id:async()=>"u1"}}; })();''')
        p2 = ctx2.new_page(); p2.on('pageerror', lambda e: errs.append('ctx2: ' + str(e)))
        p2.goto(url); p2.wait_for_timeout(300)
        p2.evaluate('wRecord(Q[0],false)'); p2.wait_for_timeout(100)
        p2.click('#nav button[data-t="settings"]')
        p2.click('#cdGo')
        check(p2.evaluate('Object.keys(WEAK).length') > 0 and p2.evaluate('!!localStorage.getItem("ppWeakFinal")'), 'one tap does not clear')
        p2.click('#cdGo'); p2.wait_for_timeout(2500)
        left = p2.evaluate('Object.keys(localStorage).filter(k=>/^pp/.test(k)&&!/^ppSync|^ppFinalSettings$/.test(k))')
        check(p2.evaluate('Object.keys(WEAK).length') == 0, 'weak spots gone after clear + reload')
        sets = p2.evaluate('JSON.parse(localStorage.getItem("zzSets")||"[]")')
        check('arcadeProgress' in sets and 'arcadeSettings' in sets, f'account docs emptied (progress keeps only a wipe marker) {sets}')
        print('   keys after reload:', left)
        ctx2.close()

        check(not errs, f'page errors: {errs}')
        b.close()
    shutil.rmtree(tmp, ignore_errors=True)
    if FAILS:
        print('FAIL', len(FAILS)); sys.exit(1)
    print('PASS')


if __name__ == '__main__':
    main()
