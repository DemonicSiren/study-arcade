"""Tests for medcard_ext (💊 Med Cards): lookup by drug / class / suffix / misspelling, the running library
(cards from searches and from the notes, filed by category, 🆕, filter, remove), practice hide, Claude fill
(with a stand-in for the `sample` capability) including "Fill all", light + colorblind themes, 390 px.
Usage: python tests/test_meds.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_watch import build, ok, FAILS  # same sample build

FAKE = r'''
window.__asked=[];
window.claude={use:n=>Promise.resolve(n==="sample"?(()=>{ const f=async p=>({text:""}); f.json=async p=>{
  const m=p.match(/typed: """([^"]*)"""/); const q=m?m[1]:""; window.__asked.push(q);
  if(/zz/.test(q)) return {error:"Not a medication"};
  return {name:q.toLowerCase(),isClass:false,cat:"🧠 Mental health & neuro",examples:["Test class"],alert:"",cls:"Test class <b>x</b>",
          act:"Does a test thing.",use:["Use one"],comp:["Comp one"],admin:["Admin one"],contra:["Contra one"],inter:["Inter one"],
          nurse:["Nurse one"],edu:["Edu one"],eval:["Eval one"]}; }; return f; })():null)};
'''


def main():
    from playwright.sync_api import sync_playwright
    tmp, page = build()
    src = open(page, encoding='utf-8').read()
    if 'id="meds"' not in src:
        print('medcard_ext not in this build (ARCADE_ADDONS), skipped'); print('PASS'); return
    ok('data-t="meds"' in src, 'nav button missing')
    url = 'file://' + page
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        # ── without Claude ──
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(400)
        pg.evaluate("localStorage.removeItem('ppxMedLib')"); pg.reload(); pg.wait_for_timeout(400)
        pg.click('#nav button[data-t="meds"]')
        ok(pg.is_visible('#meds') and not pg.is_visible('#terms'), 'tab does not open / other tabs not hidden')
        notes_cards = pg.evaluate("Object.values(__meds.lib()).filter(c=>c.src==='notes').length")
        ok(notes_cards > 0, 'no cards made from drugs in the notes')

        def look(q):
            pg.fill('#mdIn', q); pg.click('#mdGo'); pg.wait_for_timeout(150)
            return pg.inner_text('#mdOut')
        t = look('metoprolol')
        ok('metoprolol' in t and 'Beta blockers' in t and 'Nursing interventions' in t, 'drug name did not fill the beta-blocker template')
        ok(pg.evaluate("__meds.lib()['metoprolol'].cat") == '❤️ Heart & blood pressure', 'metoprolol not filed under ❤️')
        ok('ACE inhibitors' in look('quinapril'), 'suffix -pril did not find ACE inhibitors')
        ok('Loop diuretics' in look('furosemid'), 'misspelling did not find loop diuretics')
        ok('Heparin' in look('HEPARIN'), 'case-insensitive lookup failed')
        t = look('zzqdrug')
        ok("isn't in the built-in list" in t and 'Ask Claude' not in t, 'miss without Claude wrong')
        ok(pg.evaluate("!__meds.lib()['zzqdrug']"), 'unknown drug was added without a template')
        # library
        cats = pg.eval_on_selector_all('#mdCats button', 'b=>b.map(x=>x.textContent)')
        ok(any('🆕' in c for c in cats) and any('Heart' in c for c in cats), f'category chips wrong: {cats}')
        pg.click('#mdCats button:has-text("Heart")')
        heads = pg.eval_on_selector_all('#mdLib .mdCat', 'b=>b.map(x=>x.textContent)')
        ok(len(heads) == 1 and 'Heart' in heads[0], f'category filter shows {heads}')
        pg.click('#mdCats button:has-text("All")')
        pg.fill('#mdFilter', 'quin'); pg.wait_for_timeout(100)
        items = pg.eval_on_selector_all('#mdLib summary b', 'b=>b.map(x=>x.textContent)')
        ok(items == ['quinapril'], f'filter shows {items}')
        pg.fill('#mdFilter', ''); pg.wait_for_timeout(100)
        d = pg.locator('#mdLib details.mdItem:has(summary b:text-is("quinapril"))')
        d.locator('summary').click(); pg.wait_for_timeout(100)
        ok('Client education' in d.inner_text(), 'library card does not open its template')
        btns = pg.eval_on_selector_all('#meds button, #meds summary, #meds input', 'b=>b.filter(x=>x.offsetParent).map(x=>[x.textContent.trim().slice(0,20),Math.round(x.getBoundingClientRect().height)])')
        small = [x for x in btns if x[1] < 44]
        ok(not small, f'tap targets under 44 px: {small[:5]}')
        d.locator('button:has-text("Remove card")').click(); pg.wait_for_timeout(100)
        ok(pg.evaluate("!__meds.lib()['quinapril']"), 'remove card failed')
        # practice hide
        look('metoprolol')
        pg.click('#mdHide')
        ok(pg.evaluate("[...document.querySelectorAll('#mdOut .mdBox')].every(b=>b.classList.contains('hid'))"), 'practice did not hide boxes')
        pg.click('#mdOut .mdBox >> nth=0')
        ok(not pg.evaluate("document.querySelector('#mdOut .mdBox').classList.contains('hid')"), 'tap did not reveal a box')
        pg.click('#mdHide')
        ok(pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), 'page scrolls sideways at 390 px')
        # persists after reload (synced key)
        pg.reload(); pg.wait_for_timeout(400)
        ok(pg.evaluate("!!__meds.lib()['metoprolol']"), 'library not kept after reload')
        for theme in ('light th-l-paper', 'cb'):
            pg.evaluate(f"document.body.classList.add(...{theme.split()!r})")
            pg.click('#nav button[data-t="meds"]'); look('warfarin')
            ok('Warfarin' in pg.inner_text('#mdOut'), f'[{theme}] lookup failed')
            pg.evaluate(f"document.body.classList.remove(...{theme.split()!r})")
        pg.close()

        # ── with Claude (stand-in for the sample capability) ──
        pg = b.new_page(viewport={'width': 390, 'height': 844})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script(FAKE)
        pg.goto(url); pg.wait_for_timeout(500)
        pg.evaluate("localStorage.removeItem('ppxMedLib');localStorage.removeItem('ppxMedAI')")
        # a drug in the notes that isn't built in → waiting card
        pg.evaluate("""(()=>{ const n=document.getElementById('notes'); const s=document.createElement('p');
          s.innerHTML='<span class="rx"><span class="rxc">Test class</span><span class="rxn"> (quetiapine)</span></span>'; n.append(s); })()""")
        pg.reload(); pg.wait_for_timeout(600)
        pg.evaluate("""(()=>{ const n=document.getElementById('notes'); const s=document.createElement('p');
          s.innerHTML='<span class="rx"><span class="rxc">Test class</span><span class="rxn"> (quetiapine)</span></span>'; n.append(s); })()""")
        pg.click('#nav button[data-t="meds"]'); pg.wait_for_timeout(200)
        ok(pg.evaluate("!!(__meds.lib()['quetiapine']||{}).pending"), 'notes drug outside the built-in list not added as a waiting card')
        fa = pg.locator('#mdFillAll button')
        ok(fa.count() == 1, 'Fill all button missing')
        if fa.count():
            fa.click(); pg.wait_for_timeout(800)
            c = pg.evaluate("__meds.lib()['quetiapine']")
            ok(c and not c.get('pending') and c['cat'] == '🧠 Mental health & neuro', f'fill all did not file the card: {c}')
        pg.fill('#mdIn', 'Zolpidem'); pg.click('#mdGo'); pg.wait_for_timeout(200)
        pg.click('#mdOut button:has-text("Ask Claude")'); pg.wait_for_timeout(400)
        t = pg.inner_text('#mdOut')
        ok('Does a test thing.' in t and 'Written by Claude' in t, 'Claude answer not shown')
        ok(pg.evaluate("document.querySelector('#mdOut').innerHTML.includes('&lt;b&gt;x')"), 'Claude text was not escaped')
        ok(pg.evaluate("!!__meds.lib()['zolpidem']"), 'Claude card not saved to the library')
        n_asked = len(pg.evaluate('__asked'))
        pg.fill('#mdIn', 'zolpidem'); pg.click('#mdGo'); pg.wait_for_timeout(200)
        ok(len(pg.evaluate('__asked')) == n_asked and 'Does a test thing.' in pg.inner_text('#mdOut'), 'second lookup asked Claude again instead of the saved card')
        pg.fill('#mdIn', 'zzbad'); pg.click('#mdGo'); pg.wait_for_timeout(150)
        pg.click('#mdOut button:has-text("Ask Claude")'); pg.wait_for_timeout(300)
        ok('Not a medication' in pg.inner_text('#mdOut'), 'Claude refusal not shown')
        ok(pg.evaluate("!__meds.lib()['zzbad']"), 'non-drug was saved')
        b.close()
    ok(not errs, f'page errors: {errs[:3]}')
    print('FAIL' if FAILS else 'PASS')
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
