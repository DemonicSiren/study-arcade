"""🎙️ lecture_ext tests: record, recover, add files, pins, transcripts, search, delete, built-in transcripts, the Claude page
(no microphone), separate storage per arcade, and erase-all. Uses Chromium's pretend microphone.
Usage: python tests/test_lecture.py                     → prints PASS
       python tests/test_lecture.py --speech FILE WORD  also transcribes FILE with the real speech model (downloads ~45 MB)
"""
import io, json, math, os, shutil, struct, subprocess, sys, tempfile, wave
from pathlib import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'demo-work')
KIT = os.path.join(ROOT, 'skills', 'study-arcade', 'references', 'build-kit')
FAILS = []


def check(ok, msg):
    if not ok: FAILS.append(msg); print('  FAIL', msg)


def build(tag, name=None, transcript=False, tabs=None):
    w = os.path.join(tempfile.mkdtemp(prefix='arc_lec_' + tag + '_'), 'w')
    shutil.copytree(SAMPLE, w, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    pp = os.path.join(w, 'profile.json'); p = json.load(open(pp, encoding='utf-8'))
    if name: p['arcade_name'] = name
    if tabs: p.setdefault('tabs', {}).update(tabs)
    json.dump(p, open(pp, 'w', encoding='utf-8'), ensure_ascii=False)
    if transcript:
        json.dump({'title': '[Sample] Heart lecture', 'sections': [{'h': '[Sample] Start', 'items': [['0:12', '[Sample] Built-in line.']]}]},
                  open(os.path.join(w, 'out', 'T12.json'), 'w', encoding='utf-8'))
    r = subprocess.run([sys.executable, os.path.join(KIT, 'build_final.py')], env=dict(os.environ, ARCADE_WORK=w), capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit('BUILD FAILED')
    return Path(w, 'site', 'index.html')


def tone(sec=3):
    b = io.BytesIO(); f = wave.open(b, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(8000)
    f.writeframes(b''.join(struct.pack('<h', int(6000 * math.sin(i / 4))) for i in range(8000 * sec))); f.close(); return b.getvalue()


def main():
    from playwright.sync_api import sync_playwright
    page = build('a', transcript=True); other = build('b', name='[Sample] Other arcade'); off = build('off', tabs={'lec': False})
    check('<button data-t="lec"' not in off.read_text(encoding='utf-8'), 'tab can be switched off in the profile')
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'])
        for vp in ({'width': 1200, 'height': 900}, {'width': 390, 'height': 844}):
            t = f"{vp['width']}: "
            cx = b.new_context(viewport=vp, permissions=['microphone']); pg = cx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
            go = lambda: (pg.goto(page.as_uri()), pg.click('#nav button[data-t="lec"]'))
            go()
            check(pg.is_visible('#lec') and pg.is_visible('#lcRec'), t + 'tab and Record show')
            check('Built-in line' in pg.locator('#lcBuilt').text_content(), t + 'built-in transcript shows')
            check(pg.locator('#lec12-0\\:12').count() == 1, t + 'built-in lines have jump targets')
            # record, pause, resume, stop
            pg.click('#lcRec'); pg.wait_for_function("lcRec.textContent.includes('Pause')"); pg.wait_for_timeout(1500)
            pg.click('#lcRec'); check('Resume' in pg.inner_text('#lcRec'), t + 'pause'); pg.click('#lcRec'); pg.wait_for_timeout(400)
            pg.click('#lcStop'); pg.wait_for_selector('.lcItem audio'); pg.wait_for_function("lcMsg.textContent.includes('Saved')")
            check(pg.evaluate('__lec.R[0].blob.size') > 500, t + 'recording has sound')
            go(); pg.wait_for_selector('.lcItem audio'); check(pg.locator('.lcItem').count() == 1, t + 'recording kept after reload')
            # a recording cut off by closing the page comes back
            pg.click('#lcRec'); pg.wait_for_timeout(11000); pg.reload(); pg.wait_for_timeout(500)
            pg.evaluate("""()=>new Promise(ok=>{ const q=indexedDB.open('ppLec-'+ARCADE_ID); q.onsuccess=()=>{ const s=q.result.transaction('part','readwrite').objectStore('part'); const g=s.getAll(); g.onsuccess=()=>{ g.result.forEach(x=>{ x.t-=60000; s.put(x); }); s.transaction.oncomplete=()=>{ q.result.close(); ok(); }; }; }; })""")
            go(); pg.wait_for_function("lcMsg.textContent.includes('cut off')", timeout=5000)
            check(pg.locator('.lcItem').count() == 2, t + 'cut-off recording recovered')
            pg.wait_for_function("[...document.querySelectorAll('.lcItem audio')].every(a=>isFinite(a.duration)&&a.duration>1)", timeout=5000)
            # add files
            pg.set_input_files('#lcFile', [{'name': 'Week 1.wav', 'mimeType': 'audio/wav', 'buffer': tone()}, {'name': 'notes.pdf', 'mimeType': 'application/pdf', 'buffer': b'x'}])
            pg.wait_for_function("__lec.R.length===3"); pg.wait_for_function("lcMsg.textContent.includes('Added')")
            check("isn't an audio" in pg.inner_text('#lcMsg'), t + 'wrong file type explained')
            it = pg.locator('.lcItem').first; check(it.locator('.lcName').input_value() == 'Week 1', t + 'file name becomes the title')
            pg.wait_for_function("document.querySelector('.lcItem audio').duration>2.9")
            it.locator('.row select').nth(0).select_option(index=1)
            pg.evaluate("document.querySelector('.lcItem audio').currentTime=2"); it.get_by_text('Pin this spot').click(); it.locator('.lcPin input').fill('[Sample] on the exam')
            # transcript
            it.get_by_text('Add its transcript').click(); it.locator('textarea').fill('0:01 [Sample] preload is stretch\n[0:02] <img src=x onerror=boom()> afterload'); it.get_by_text('Save transcript').click()
            it = pg.locator('.lcItem').first; it.locator('.lcSeg').nth(1).wait_for(); check(it.locator('.lcSeg').count() == 2, t + 'transcript lines')
            it.get_by_label('Search this transcript').fill('afterload'); check(it.locator('.lcSeg:visible').count() == 1, t + 'search')
            check(it.locator('.lcSeg img').count() == 0, t + 'transcript text is never run as HTML')
            pg.wait_for_timeout(700); go(); pg.wait_for_selector('.lcPin')
            r = pg.evaluate("(({name,c,segs,pins})=>({name,c,segs,pins}))(__lec.R[0])")
            check(r['pins'] == [[2, '[Sample] on the exam']] and len(r['segs']) == 2 and r['c'], t + f'kept after reload: {r}')
            # parsers
            check(pg.evaluate("__lec.parse('WEBVTT\\n\\n00:01:05.500 --> 00:01:07.000\\n<v A>Hi\\nthere')") == [[65, 'Hi there']], t + 'vtt')
            check(pg.evaluate("__lec.parse('1\\r\\n00:00:02,000 --> 00:00:03,000\\r\\nOne\\r\\n\\r\\n2\\r\\n01:00:00,000 --> 01:00:01,000\\r\\nTwo')") == [[2, 'One'], [3600, 'Two']], t + 'srt')
            check(pg.evaluate("__lec.parse('Plain line\\n12:30\\nNext\\n120/80 is fine')") == [[None, 'Plain line'], [750, 'Next'], [None, '120/80 is fine']], t + 'plain text')
            # size rules
            small = pg.evaluate("[...document.querySelectorAll('#lec button,#lec label.btn,#lec select,#lec input[type=text]')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.textContent||e.ariaLabel)")
            check(not small, t + f'tap targets under 44 px: {small[:5]}')
            check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), t + 'no sideways scroll')
            if '--shot' in sys.argv: pg.screenshot(path=os.path.join(tempfile.gettempdir(), f"lec_{vp['width']}.png"), full_page=True)
            # delete asks twice
            n = pg.locator('.lcItem').count(); d = pg.locator('.lcItem').first.get_by_text('Delete'); d.click(); check(pg.locator('.lcItem').count() == n, t + 'one tap does not delete')
            pg.locator('.lcItem').first.get_by_text('Tap again').click(); check(pg.locator('.lcItem').count() == n - 1, t + 'delete')
            # two arcades opened from a folder keep their own progress and lectures
            pg.evaluate("localStorage.setItem('ppxTestOnly','a')"); pg.goto(other.as_uri()); pg.click('#nav button[data-t="lec"]'); pg.wait_for_timeout(300)
            check(pg.evaluate("localStorage.getItem('ppxTestOnly')") is None, t + 'progress is separate'); check(pg.locator('.lcItem').count() == 0, t + 'lectures are separate')
            pg.evaluate("localStorage.clear()"); go(); check(pg.evaluate("localStorage.getItem('ppxTestOnly')") == 'a', t + "one arcade can't clear another")
            pg.evaluate('__lecWipe()'); go(); pg.wait_for_timeout(300); check(pg.locator('.lcItem').count() == 0, t + 'erase removes lectures')
            check(not errs, t + f'page errors: {errs[:3]}'); cx.close()
        # microphone refused in an ordinary tab: say what to change
        cx = b.new_context(); pg = cx.new_page()
        pg.add_init_script("navigator.mediaDevices.getUserMedia=()=>Promise.reject(new DOMException('no','NotAllowedError'))"); pg.goto(page.as_uri()); pg.click('#nav button[data-t="lec"]'); pg.click('#lcRec')
        pg.wait_for_selector('#lcMic:visible'); check('Allow it for this page' in pg.inner_text('#lcMic'), 'refused message'); check(pg.is_enabled('#lcRec'), 'can try again'); cx.close()
        # a Claude page: a frame with no microphone, and (second time) Claude's own dictation
        for dic in (False, True):
            cx = b.new_context(permissions=['microphone']); pg = cx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script("if(self!==top){ const H={}; window.__H=H; window.claude={use:async n=>n==='dictation'&&%s?{start:async()=>{},stop:async()=>{},onPartial:f=>{H.p=f},onFinal:f=>{H.f=f},onState:f=>{H.s=f}}:null}; }" % ('true' if dic else 'false'))
            pg.route('https://host.test/**', lambda r: r.fulfill(content_type='text/html', body=page.read_text(encoding='utf-8') if r.request.url.endswith('/a') else '<iframe src="https://frame.test/a" style="width:100%;height:800px">'))
            pg.route('https://frame.test/**', lambda r: r.fulfill(content_type='text/html', body=page.read_text(encoding='utf-8')))
            pg.goto('https://host.test/'); fr = pg.wait_for_selector('iframe').content_frame(); fr.wait_for_selector('#nav button[data-t="lec"]'); fr.click('#nav button[data-t="lec"]'); fr.wait_for_timeout(300)
            check(not fr.is_visible('#lcRec'), 'frame: Record is hidden'); check(fr.is_visible('#lcFile + label'), 'frame: adding files still works')
            fr.set_input_files('#lcFile', {'name': 'x.wav', 'mimeType': 'audio/wav', 'buffer': tone(1)}); fr.wait_for_selector('.lcItem audio')
            check(fr.get_by_text('📝 Transcribe', exact=True).count() == 0, "frame: no Transcribe button that can't work")
            if dic:
                check('Live captions' in fr.inner_text('#lcMic'), 'frame: captions explained'); fr.click('#lcCap'); fr.wait_for_timeout(100); fr.evaluate("__H.f({text:'[Sample] hello class'})"); fr.click('#lcStop'); fr.wait_for_timeout(200)
                check(fr.evaluate("__lec.R.some(r=>r.segs.some(s=>s[1]==='[Sample] hello class'))"), 'frame: captions saved')
            else: check("isn't a setting" in fr.inner_text('#lcMic'), 'frame: says it is not a device setting')
            check(not errs, f'frame: page errors {errs[:3]}'); cx.close()
        if '--speech' in sys.argv:
            i = sys.argv.index('--speech'); f, word = sys.argv[i + 1], sys.argv[i + 2].lower()
            cx = b.new_context(); pg = cx.new_page(); pg.on('console', lambda m: print('  console:', m.text[:300]) if m.type in ('warning', 'error') else None)
            pg.goto(page.as_uri()); pg.click('#nav button[data-t="lec"]'); pg.set_input_files('#lcFile', f); pg.get_by_text('📝 Transcribe', exact=True).click(); pg.get_by_text('⚡ Faster').click()
            pg.wait_for_function("/ready|No speech|didn't work|can't read/.test(lcMsg.textContent)", timeout=400000)
            print('  ', pg.inner_text('#lcMsg')); segs = pg.evaluate('__lec.R[0].segs'); print('  ', segs)
            check(any(word in s[1].lower() for s in segs), 'speech model wrote the word down')
        b.close()
    print('FAIL ' + str(len(FAILS)) if FAILS else 'PASS'); sys.exit(1 if FAILS else 0)


main()
