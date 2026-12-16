"""Scores and progress across devices: a laptop and a phone signed in to the same account.

Builds the sample with every add-on, stubs the account database with one shared store, and checks:
  1. one device's work shows up on the other (XP, best quiz, notes, cards, weak spots, games, mock, saves, streak);
  2. two devices open at the same time, each doing different work, lose nothing;
  3. a device that comes back to the tab picks up the other device's newer work.
Run:  python tests/test_sync.py   (prints PASS or FAIL)
"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / 'skills' / 'study-arcade' / 'references' / 'build-kit'
FAILS = []


def ok(c, m):
    print(('  ok  ' if c else '  FAIL ') + m)
    if not c: FAILS.append(m)


STUB = """
window.claude={use:async(n)=>{ if(n==='user') return {id:async()=>'u1'};
 if(n==='db') return {collection:(p)=>({doc:(d)=>{const key=p+'/'+d; return {
   get:async()=>{const v=await window.__dbget(key); return {exists:v!=null, data:()=>v?JSON.parse(v):undefined, metadata:{fromCache:false}};},
   set:async(o)=>{await window.__dbset(key,JSON.stringify(o));} };}})};
 return null; }};
"""

PROG = '''()=>{ const g=k=>{try{return JSON.parse(localStorage.getItem(k)||"null")}catch(_){return null}};
  const S=g("ppArcadeFinal")||{}, DN=g("ppDoneFinal")||{};
  return {xp:S.xp||0, best:S.best??null, notes:Object.keys(DN.notes||{}).sort(), flash:Object.keys(DN.flash||{}).sort(),
    weak:Object.keys(g("ppWeakFinal")||{}).sort(), games:g("ppGamesFinal")||{}, mock:(g("ppMockFinal")||[]).length,
    saved:Object.keys(g("ppxSaved")||{}).sort(), srs:Object.keys((g("ppxSrs")||{}).c||g("ppxSrs")||{}).length,
    grid:(document.getElementById("myProgGrid")||{}).innerText||"" }; }'''


def build(work):
    env = dict(os.environ, PYTHONUTF8='1', ARCADE_WORK=str(work))
    env.pop('ARCADE_ADDONS', None)
    r = subprocess.run([sys.executable, str(KIT / 'build_final.py')], env=env, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit(1)


def main():
    work = Path(tempfile.mkdtemp(prefix='arcsync'))
    shutil.copytree(ROOT / 'skills' / 'study-arcade' / 'references' / 'demo-work', work, dirs_exist_ok=True)
    for d in ('site', 'build'): shutil.rmtree(work / d, ignore_errors=True)
    build(work); url = (work / 'site' / 'index.html').as_uri()
    STORE = {}
    with sync_playwright() as p:
        b = p.chromium.launch()

        def device(name, w, store=None, seed=None):
            store = STORE if store is None else store
            c = b.new_context(viewport={'width': w, 'height': 900}, has_touch=w < 600)
            c.add_init_script(STUB)
            if seed: c.add_init_script('if(!sessionStorage.getItem("__seed")){ sessionStorage.setItem("__seed","1"); localStorage.clear(); ' + seed + ' }')
            c.expose_function('__dbget', lambda k: store.get(k))
            c.expose_function('__dbset', lambda k, v: store.__setitem__(k, v))
            pg = c.new_page(); pg._errs = []
            pg.on('pageerror', lambda e: pg._errs.append(f'{name}: {e}'))
            pg.goto(url); pg.wait_for_timeout(1500); return pg

        def settle(*pgs):  # pushes are debounced 1.5 s
            for pg in pgs: pg.wait_for_timeout(2200)

        def toasts(pg): pg.evaluate('document.querySelectorAll(".lttoast,#xSummary").forEach(e=>e.remove())')

        def sprint(pg, n=3):
            toasts(pg); pg.click('#nav button[data-t="sprint"]'); pg.evaluate('document.getElementById("sprintGo").click()'); pg.wait_for_timeout(300)
            for _ in range(n):
                # options are shuffled; press the key of the right one (o[0]) so the run always earns XP
                k = pg.evaluate('()=>{ try{ const it=quiz.list[quiz.i]; const i=(it.order||[]).indexOf(0); return i<0?0:i; }catch(_){ return 0; } }')
                pg.keyboard.press(str(k + 1)); pg.wait_for_timeout(80); pg.keyboard.press('Enter'); pg.wait_for_timeout(80)
            pg.evaluate('()=>{ try{ finish(); }catch(_){} }')

        def note(pg, i):
            toasts(pg); pg.click('#nav button[data-t="notes"]')
            pg.evaluate('i=>{ const c=document.querySelectorAll("#notes details.note input.dn")[i]; if(!c.checked) c.click(); }', i)

        def reload(pg): pg.reload(); pg.wait_for_timeout(2500)

        # ---------- 1. laptop works, phone opens later ----------
        print('1. laptop -> phone')
        A = device('laptop', 1200)
        sprint(A, 4); note(A, 0)
        for _ in range(6):  # answers are shuffled, so always picking the first can miss all four
            if A.evaluate(PROG)['xp']: break
            sprint(A, 4)
        A.evaluate('''()=>{ gBest("tidy",42); WEAK["x-test"]={c:CH[0],topic:"t",n:0,miss:1}; localStorage.setItem("ppWeakFinal",JSON.stringify(WEAK));
          MOCKH.push({p:72,d:Date.now()}); localStorage.setItem("ppMockFinal",JSON.stringify(MOCKH));
          localStorage.setItem("ppxSaved",JSON.stringify({"n:1:0":{t:Date.now()}}));
          const r=JSON.parse(localStorage.getItem("ppxSrs")||"{}"); r["test-card"]={b:2,due:Date.now()+86400000}; localStorage.setItem("ppxSrs",JSON.stringify(r)); }''')
        settle(A); a = A.evaluate(PROG)
        ok('data/users/u1/arcadeProgress' in STORE, 'laptop uploaded progress to the account')
        P = device('phone', 390); reload(P); ph = P.evaluate(PROG)
        for k in ('xp', 'best', 'notes', 'weak', 'games', 'mock', 'saved', 'srs'):
            ok(a[k] == ph[k], f'phone has the laptop\'s {k}: {ph[k]!r} (laptop {a[k]!r})')
        ok(a['xp'] > 0, f'quiz earned XP ({a["xp"]})')

        # ---------- 2. both open at once, different work ----------
        print('2. both open at once')
        base_xp = ph['xp']
        own = lambda pg: pg.evaluate('(()=>{ const m=JSON.parse(localStorage.getItem("ppSyncMeta")); return m.xp.d[m.dev]||0; })()')
        oa, op = own(A), own(P)
        note(A, 1); sprint(A, 3); settle(A)
        note(P, 2); sprint(P, 3); settle(P)   # the phone has not reloaded since the laptop's work
        xa, xp_ = own(A) - oa, own(P) - op
        reload(A); reload(P); settle(A, P); reload(A); reload(P)
        a, ph = A.evaluate(PROG), P.evaluate(PROG)
        want = sorted(set(a['notes']) | set(ph['notes']))
        ok({'0', '1', '2'} <= {n.split(':')[-1] for n in a['notes']} or len(a['notes']) >= 3, f'laptop keeps all 3 notes done: {a["notes"]}')
        ok(len(ph['notes']) >= 3, f'phone keeps all 3 notes done: {ph["notes"]}')
        ok(a['notes'] == ph['notes'], 'both devices show the same notes done')
        ok(a['xp'] == ph['xp'], f'both devices show the same XP ({a["xp"]} / {ph["xp"]})')
        ok(a['xp'] == base_xp + xa + xp_, f'no XP lost (laptop +{xa}, phone +{xp_}, now {a["xp"]} from {base_xp})')
        ok(a['grid'] == ph['grid'], 'My progress card matches on both')

        # ---------- 3. coming back to the tab picks up newer work ----------
        print('3. switch back to a tab')
        note(P, 3); settle(P)
        A.evaluate('document.dispatchEvent(new Event("visibilitychange"))'); A.wait_for_timeout(3500)
        ok(len(A.evaluate(PROG)['notes']) >= 4, 'laptop picks up the phone\'s newer note when it comes back to the tab')

        def pull(pg): pg.evaluate('document.dispatchEvent(new Event("visibilitychange"))'); pg.wait_for_timeout(5500)
        def xp(pg): return pg.evaluate(PROG)['xp']

        # ---------- 4. XP earned on both at once adds up ----------
        print('4. XP on both at once')
        A.wait_for_timeout(4500); pull(A); pull(P); x0 = xp(A)
        A.evaluate('()=>{ S.xp+=15; save(); }'); P.evaluate('()=>{ S.xp+=25; save(); }'); settle(A, P)
        A.wait_for_timeout(4500); pull(A); P.wait_for_timeout(100); pull(P)
        ok(xp(A) == x0 + 40 and xp(P) == x0 + 40, f'both show {x0}+15+25 XP: laptop {xp(A)}, phone {xp(P)}')
        ok(A.evaluate('S.xp') == x0 + 40, "the laptop's live score updated without a reload")

        # ---------- 5. un-ticking and resets reach the other device; a stale page can't undo them ----------
        print('5. un-tick, reset')
        A.evaluate('()=>{ const c=document.querySelectorAll("#notes details.note input.dn")[0]; if(c.checked) c.click(); }')
        P.evaluate('()=>{ for(const k in WEAK) delete WEAK[k]; wSave(); }'); settle(A, P)
        A.wait_for_timeout(4500); pull(A); P.wait_for_timeout(100); pull(P)
        a, ph = A.evaluate(PROG), P.evaluate(PROG)
        ok(len(a['notes']) == 3 and a['notes'] == ph['notes'], f'un-ticked note is gone on both ({len(a["notes"])} / {len(ph["notes"])})')
        ok(not P.evaluate('document.querySelectorAll("#notes details.note input.dn")[0].checked'), "phone's box for it is un-ticked on screen")
        ok(a['weak'] == [] and ph['weak'] == [], f'weak spots reset on both ({len(a["weak"])} / {len(ph["weak"])})')
        note(P, 4); settle(P); A.wait_for_timeout(4500); pull(A)
        ok(len(A.evaluate(PROG)['notes']) == 4, 'a new tick after a pull keeps everything else')

        # ---------- 6. clear my data wipes the account and the other device ----------
        print('6. clear my data')
        toasts(A); A.click('#nav button[data-t="settings"]')
        A.evaluate('()=>{ const b=document.getElementById("cdGo"); b.click(); b.click(); }'); A.wait_for_timeout(3500)
        P.wait_for_timeout(4500); pull(P); P.wait_for_timeout(500); reload(P); settle(P)
        ph = P.evaluate(PROG)
        ok(ph['xp'] == 0 and ph['notes'] == [] and ph['mock'] == 0 and ph['games'] == {}, f'phone is cleared too: xp {ph["xp"]}, notes {len(ph["notes"])}, mock {ph["mock"]}, games {ph["games"]}')
        reload(A); settle(A); ok(xp(A) == 0, f'laptop stays cleared after reload (xp {xp(A)})')

        # ---------- 7. upgrading from v1.2.0 (old sync format, XP already saved on both devices) ----------
        print('7. upgrade from the old sync format')
        OLD = {'data/users/u1/arcadeProgress': json.dumps({'ppArcadeFinal': {'v': json.dumps({'xp': 50, 'best': 80}), 't': 1000},
                                                           'ppDoneFinal': {'v': json.dumps({'notes': {'Old note': 1}}), 't': 1000}})}
        def old_dev(name, w):
            return device(name, w, OLD, seed='''localStorage.setItem("ppArcadeFinal",JSON.stringify({xp:50,best:80}));
              localStorage.setItem("ppDoneFinal",JSON.stringify({notes:{"Old note":1}})); localStorage.setItem("ppSyncTimes",JSON.stringify({ppArcadeFinal:1000,ppDoneFinal:1000}));''')
        A2 = old_dev('laptop2', 1200); A2.evaluate('()=>{ S.xp+=10; save(); }'); settle(A2)
        P2 = old_dev('phone2', 390); settle(P2); reload(P2)
        N2 = device('newphone', 390, OLD); settle(N2); reload(N2)
        ok(xp(N2) == 60, f'a brand-new device opening an old-format account starts at 60 XP ({xp(N2)})')
        ok(xp(P2) == 60, f'upgraded phone shows 50+10 XP, not double-counted ({xp(P2)})')
        ok(P2.evaluate(PROG)['best'] == 80, 'best score kept')
        ok('Old note' in P2.evaluate(PROG)['notes'], 'old ticked notes kept')
        errs = A2._errs + P2._errs

        errs += A._errs + P._errs
        ok(not errs, f'no page errors {errs[:3]}')
        b.close()
    shutil.rmtree(work, ignore_errors=True)
    print('PASS' if not FAILS else 'FAIL ' + str(len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == '__main__':
    main()
