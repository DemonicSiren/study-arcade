"""Tests for customtabs_ext (🧩 My tabs & links) and studio_ext (🎬 Study Studio).
Custom tabs: add a link button and an own-page tab, validation, edit, reorder, delete, works with
🗂️ My tabs, survives reload, link buttons never switch the tab, user text is never markup.
Studio: sources from the notes + own material, ⚡ Quick lesson with no Claude, video and audio lessons
with stand-ins for `sample` and `tts`, play/pause/next, saved list, refusal, light + colorblind, 390 px.
Usage: python tests/test_studio.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_watch import build, ok, FAILS  # same sample build

FAKE = r'''
window.__spoken=[]; window.__prompts=[];
const __S=(()=>{ const f=async p=>({text:""}); f.json=async p=>{ window.__prompts.push(p);
  if(/REFUSE/.test(p)) throw {code:"rate_limited"};
  if(/two-host/.test(p)) return {title:"Chat <b>t</b>",lines:[{who:"Sam",text:"So what is it?"},{who:"Riley",text:"It is a <img src=x onerror=alert(1)> thing."},{who:"Sam",text:"Got it."}],check:[{q:"Q1?",a:"A1"}]};
  return {title:"Video title",scenes:[{emoji:"🫀",title:"Scene one",bullets:["a","b"],say:"First scene words."},{emoji:"🧠",title:"Scene two",bullets:["c"],say:"Second scene."},{emoji:"✅",title:"Wrap",bullets:[],say:"Done."}],check:[{q:"What?",a:"That."}]}; }; return f; })();
const __T={speak:(t,o)=>{ window.__spoken.push([typeof t==="string"?t:JSON.stringify(t),o&&o.voice||""]); return new Promise(r=>setTimeout(r,60)); },stop(){},setRate(){},onState(){},onLine(){}};
window.claude={use:n=>Promise.resolve(n==="sample"?__S:n==="tts"?__T:null)};
'''


def tabs(pg):
    return pg.eval_on_selector_all('#nav > *', 'b=>b.filter(x=>x.offsetParent!==null||x.style.display!=="none").map(x=>x.textContent.trim())')


def main():
    from playwright.sync_api import sync_playwright
    tmp, page = build()
    src = open(page, encoding='utf-8').read()
    has_ct, has_st = 'id="ctCard"' in src, 'id="studio"' in src
    if not (has_ct or has_st):
        print('customtabs_ext / studio_ext not in this build (ARCADE_ADDONS), skipped'); print('PASS'); return
    url = 'file://' + page
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 390, 'height': 844})
        ctx.route(lambda u: not u.startswith('file:'), lambda r: r.fulfill(status=200, body='ok'))
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.goto(url); pg.wait_for_timeout(400)
        pg.evaluate("localStorage.removeItem('ppxTabs');localStorage.removeItem('ppxStudio');localStorage.removeItem('arcStudioSrc')"); pg.reload(); pg.wait_for_timeout(400)

        if has_ct:
            pg.click('#nav button[data-t="settings"]')
            ok(pg.is_visible('#ctCard'), 'My tabs & links card not in Settings')
            # validation
            pg.fill('#ctN', 'Portal'); pg.fill('#ctU', 'javascript:alert(1)'); pg.click('#ctSave')
            ok('website' in pg.inner_text('#ctMsg'), 'bad URL accepted')
            ok(pg.evaluate("!localStorage.getItem('ppxTabs')"), 'bad URL saved')
            # link button (bare domain gets https://)
            pg.fill('#ctE', '🏫'); pg.fill('#ctN', 'School <b>portal</b>'); pg.fill('#ctU', 'example.edu/login'); pg.click('#ctSave')
            T = pg.evaluate("JSON.parse(localStorage.getItem('ppxTabs')).list")
            ok(len(T) == 1 and T[0]['url'] == 'https://example.edu/login' and T[0]['type'] == 'link', f'link not saved right: {T}')
            lb = pg.locator('#nav button[data-ct]').first
            ok('School <b>portal</b>' in lb.text_content() and pg.evaluate("!document.querySelector('#nav b')"), 'name rendered as markup')
            # own page tab
            pg.check('#ctForm input[value="page"]')
            ok(pg.is_visible('#ctNotes'), 'page fields do not show for My own tab')
            pg.fill('#ctE', '📓'); pg.fill('#ctN', 'Clinical'); pg.fill('#ctU', '')
            pg.fill('#ctNotes', 'Bring stethoscope. See https://example.org/guide <script>x</script>')
            pg.fill('#ctLinks', 'Drug guide | https://example.com/drugs\nnot a link here\nexample.net')
            pg.click('#ctSave')
            ok('skipped 1' in pg.inner_text('#ctMsg'), 'bad link line not reported')
            pg.click('#nav button[data-ct]:has-text("Clinical")')
            sid = pg.evaluate("document.querySelector('#nav button.on').dataset.t")
            ok(pg.is_visible('#' + sid) and not pg.is_visible('#settings') and not pg.is_visible('#plan'), 'own tab does not open / others not hidden')
            ok(pg.evaluate(f"document.querySelectorAll('#{sid} .ctLinks a').length") == 2, 'links not listed')
            ok(pg.evaluate(f"document.querySelector('#{sid} .ctNotes a').href") == 'https://example.org/guide', 'URL in notes not linked')
            ok(pg.evaluate(f"!document.querySelector('#{sid} script')"), 'notes rendered as markup')
            # link button never switches the tab and opens a new page
            with ctx.expect_page(timeout=3000) as pop:
                lb.click()
            ok('example.edu' in pop.value.url, f'link opened {pop.value.url}')
            pop.value.close()
            ok(pg.is_visible('#' + sid), 'link button switched the tab')
            # edit via the tab, reorder, survive reload
            pg.click(f'#{sid} button:has-text("Edit")')
            ok(pg.is_visible('#settings') and pg.input_value('#ctN') == 'Clinical', 'edit did not load the tab')
            pg.fill('#ctN', 'Clinicals'); pg.click('#ctSave')
            pg.click('#ctList .ctItem >> nth=1 >> button[aria-label^="Move up"]')
            live = tabs(pg); ok(live.index(next(n for n in live if 'Clinicals' in n)) < live.index(next(n for n in live if 'School' in n)), f'tab bar not reordered: {live}')
            pg.reload(); pg.wait_for_timeout(400)
            names = [x for x in tabs(pg)]
            ci, li, ti = [next((i for i, n in enumerate(names) if k in n), -1) for k in ('Clinicals', 'School', 'Terms')]
            ok(ci >= 0 and li >= 0 and ci < li, f'order not kept after reload: {names}')
            if ti >= 0: ok(li < ti, f'custom tabs not before Terms: {names}')
            # 🗂️ My tabs lists them and can hide one
            if pg.query_selector('#xTabs'):
                pg.click('#nav button[data-t="settings"]')
                rows = pg.inner_text('#xTabs')
                ok('Clinicals' in rows, '🗂️ My tabs does not list custom tabs')
                pg.click('#xTabs [data-hd="%s"]' % sid)
                ok(not pg.is_visible('#nav button[data-t="%s"]' % sid), 'hide from My tabs did not work')
                pg.click('#xTabs [data-hd="%s"]' % sid)
            # delete
            pg.click('#nav button[data-t="settings"]')
            n0 = pg.evaluate("document.querySelectorAll('#nav [data-ct]').length")
            pg.click('#ctList .ctItem >> nth=0 >> button[aria-label^="Delete"]')
            ok(pg.evaluate("document.querySelectorAll('#nav [data-ct]').length") == n0 - 1 and not pg.query_selector('#' + sid), 'delete did not remove button + section')
            for sel in ('#ctSave', '#ctList button', '#ctForm label.ctPick'):
                h = pg.eval_on_selector_all(sel, 'b=>Math.min(...b.filter(x=>x.offsetParent).map(x=>x.getBoundingClientRect().height))')
                ok(h >= 43.5, f'{sel} tap target {h}px')

        if has_st:
            # without Claude: quick lesson only
            pg.click('#nav button[data-t="studio"]')
            ok(pg.is_visible('#studio') and not pg.is_visible('#plan'), 'studio tab does not open')
            ok(pg.is_visible('#stNoAI') and pg.is_disabled('#stVideo'), 'AI buttons not disabled without Claude')
            chips = pg.eval_on_selector_all('#stSrc button[aria-pressed]', 'b=>b.map(x=>x.textContent)')
            ok(len(chips) >= 1, 'no unit sources from the notes')
            pg.click('#stAdd summary')
            pg.fill('#stAddN', 'Lecture <i>3</i>'); pg.fill('#stAddT', '# Lecture 3\n## Shock\n- Low perfusion\n- Treat cause\n? Q | a | b')
            pg.click('#stAddGo')
            ok(pg.evaluate("JSON.parse(localStorage.getItem('arcStudioSrc')).length") == 1, 'own material not stored')
            ok(pg.evaluate("!Object.keys(localStorage).some(k=>k.startsWith('ppx')&&/Low perfusion/.test(localStorage.getItem(k)))"), 'own material leaked into a synced key')
            pg.click('#stQuick')
            ok(pg.is_visible('#stPlayer') and pg.evaluate("__studio.state().cur") is not None, 'quick lesson did not open')
            n = pg.evaluate("document.querySelectorAll('#stDots button').length")
            ok(n >= 2, f'quick lesson has {n} scenes')
            pg.click('#stVoice')  # silent captions on a timer
            pg.select_option('#stRate', '1.5')
            pg.click('#stNext'); ok(pg.evaluate("__studio.state().idx") == 1, 'next did not move')
            pg.click('#stPrev'); ok(pg.evaluate("__studio.state().idx") == 0, 'prev did not move')
            pg.click('#stPlay'); ok(pg.evaluate("__studio.state().playing"), 'play did not start')
            pg.click('#stPlay'); ok(not pg.evaluate("__studio.state().playing"), 'pause did not stop')
            ok(pg.evaluate("__studio.saved().length") == 1, 'lesson not saved')
            # with Claude + tts
            pg2 = ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e))); pg2.add_init_script(FAKE)
            pg2.goto(url); pg2.wait_for_timeout(500)
            pg2.click('#nav button[data-t="studio"]')
            ok(not pg2.is_disabled('#stVideo') and not pg2.is_visible('#stNoAI'), 'AI buttons off with Claude')
            pg2.click('#stVideo'); pg2.wait_for_function("__studio.state().cur", timeout=4000)
            ok('SOURCE' in pg2.evaluate("__prompts[0]") and 'own words' in pg2.evaluate("__prompts[0]"), 'prompt missing source / paraphrase rule')
            ok(pg2.inner_text('#stSTitle') == 'Scene one' and pg2.evaluate("document.querySelectorAll('#stDots button').length") == 3, 'video lesson not shown')
            ok('What?' in pg2.inner_text('#stCheck'), 'check questions missing')
            pg2.click('#stPlay')
            pg2.wait_for_function("__studio.state().done", timeout=8000)
            ok(len(pg2.evaluate("__spoken")) == 3, f'tts did not narrate every scene: {pg2.evaluate("__spoken")}')
            ok('Replay' in pg2.inner_text('#stPlay'), 'no replay at the end')
            pg2.evaluate("__spoken.length=0")
            pg2.click('#stAudio'); pg2.wait_for_function("__studio.state().cur && __studio.saved()[0].kind==='audio'", timeout=4000)
            ok(pg2.evaluate("!document.querySelector('#stLines img')"), 'Claude text rendered as markup')
            pg2.click('#stPlay'); pg2.wait_for_function("__studio.state().done", timeout=8000)
            voices = [v for _, v in pg2.evaluate("__spoken")]
            ok(voices == ['buttery', 'airy', 'buttery'], f'two hosts not in two voices: {voices}')
            ok(pg2.evaluate("__studio.saved().length") == 3, 'lessons not all saved')
            # refusal message
            pg2.evaluate("localStorage.setItem('arcStudioSrc',JSON.stringify([{id:'r',n:'REFUSE',text:'REFUSE'}]))")
            pg2.click('#nav button[data-t="plan"]'); pg2.click('#nav button[data-t="studio"]')
            pg2.evaluate("__studio.picked.clear();__studio.picked.add('m:r')")
            pg2.click('#stVideo'); pg2.wait_for_timeout(300)
            ok('busy' in pg2.inner_text('#stMsg'), 'rate limit not explained')
            # themes, widths, targets
            for theme in ('light th-l-paper', 'cb'):
                pg2.evaluate(f"document.body.className='{theme}'"); pg2.wait_for_timeout(50)
                ok(pg2.is_visible('#stStage'), f'stage hidden in {theme}')
            w = pg2.evaluate("document.documentElement.scrollWidth")
            ok(w <= 392, f'studio wider than 390 px ({w})')
            for sel in ('#stVideo', '#stDots button', '#stPlay', '#stSrc button'):
                h = pg2.eval_on_selector_all(sel, 'b=>Math.min(...b.filter(x=>x.offsetParent).map(x=>x.getBoundingClientRect().height))')
                ok(h >= 43.5, f'{sel} tap target {h}px')
        b.close()
    ok(not errs, f'page errors: {errs[:3]}')
    print('FAIL' if FAILS else 'PASS')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
