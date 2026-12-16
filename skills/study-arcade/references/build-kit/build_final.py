import json, re, html, os, sys, base64, io, glob
KIT = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('ARCADE_WORK', os.getcwd()); sys.path.insert(0, KIT)
from sysdef import ORDER, CHN, DIS, EXQ, COL, SRCCH, TOTAL
from PIL import Image
E3 = open(os.path.join(KIT, 'engine_base.html')).read()
B = os.path.join(WORK, 'build') + '/'; os.makedirs(B, exist_ok=True)
OUT = WORK + '/site/index.html'
TALL = {t['id']: t for t in json.load(open(WORK + '/src/teacher_all.json'))}

S = {}
for c in ORDER:
    p = os.environ.get('SDIR',WORK + '/out') + f'/S{c}.json'
    S[c] = json.load(open(p)) if os.path.exists(p) else None
    if not S[c]: print(f'note: no content file out/S{c}.json, so system {c} is skipped (expected if this exam does not cover it)')
SYS = [c for c in ORDER if S[c]]

# ---------- question ids + fix log (v1.2.0) ----------
# Every question needs a stable id "<chapter>-<bank>-<n>" (RULES_content_helpers.md). Reports, edits and fixes key on it.
# Older content with no ids at all gets hash ids (with a warning); new content with some ids must have all of them.
QBANKS = {'questions': 'q', 'nclex': 'ncx', 'cp': 'cp', 'trapq': 'trap', 'guideq': 'gq'}
def _norm(t): return re.sub(r'\W', '', str(t).lower())[:160]
_all = [(c, b, q) for c in SYS for b in QBANKS for q in (S[c].get(b) or [])]
_has = sum(1 for _, _, q in _all if q.get('id'))
_missing = [(c, b, q) for c, b, q in _all if not q.get('id')]
if _has and _missing:
    sys.exit('BUILD FAILED: %d question(s) have no id, e.g. %s' % (len(_missing), '; '.join(f'S{c}.{b}: {q.get("q", "")[:60]!r}' for c, b, q in _missing[:3])))
if not _has and _all:
    import hashlib
    print('note: this content has no question ids, so hash ids were made. New helper output must include "id" (see RULES_content_helpers.md).')
    for c, b, q in _all: q['id'] = f'{c}-{QBANKS[b]}-h' + hashlib.sha1(_norm(q.get('q', '')).encode()).hexdigest()[:8]
_ids = {}
for c, b, q in _all:
    k = _norm(q.get('q', ''))
    if q['id'] in _ids and _ids[q['id']] != k:
        sys.exit(f'BUILD FAILED: duplicate question id {q["id"]} (two different questions)')
    _ids[q['id']] = k
# fixlog.json (written by Claude when it reviews STUDYFIX- reports): {id: {action: fix|remove|keep|ask, why, date, q?, o?, e?}}
FIXLOG = {}
for _fp in (os.path.join(WORK, 'fixlog.json'), os.path.join(WORK, 'build', 'fixlog.json')):
    if os.path.exists(_fp):
        FIXLOG = json.load(open(_fp, encoding='utf-8')); break
_nfix = _nrem = 0
for c in SYS:
    for b in QBANKS:
        L = S[c].get(b)
        if not L: continue
        keep = []
        for q in L:
            f = FIXLOG.get(q.get('id'))
            if f and f.get('action') == 'remove': _nrem += 1; continue
            if f and f.get('action') == 'fix':
                for k in ('q', 'o', 'e', 'qs', 'think', 'ew', 'topic'):
                    if k in f: q[k] = f[k]
                _nfix += 1
            keep.append(q)
        S[c][b] = keep
for _tid in [t for t in TALL if (FIXLOG.get(f't-{t}') or {}).get('action') == 'remove']:
    TALL.pop(_tid); _nrem += 1
if FIXLOG: print(f'fixlog: {_nfix} fixed, {_nrem} removed, {len(FIXLOG)} logged')
RESOLVED = {k: {x: v.get(x) for x in ('action', 'why', 'date')} for k, v in FIXLOG.items()}

def ok4(q): return len(q.get('o', [])) == 4 and len(set(q['o'])) == 4

# ---------- assemble shared data for modules ----------
CPALL, TRAPS, TRQ, CHEAT = [], [], [], {}
for c in SYS:
    d = S[c]
    CPALL += [dict(q, c=c) for q in d.get('cp', []) if ok4(q)]
    TRAPS += [dict(t, c=c) for t in d.get('traps', [])]
    TRQ += [dict(q, c=c) for q in d.get('trapq', []) if ok4(q)]
    if d.get('cheat'): CHEAT[str(c)] = d['cheat']
json.dump(CPALL, open(B+'CP.json', 'w'), ensure_ascii=False)
json.dump({'traps': TRAPS, 'questions': TRQ}, open(B+'TRAPS.json', 'w'), ensure_ascii=False)
json.dump(CHEAT, open(B+'CHEAT.json', 'w'), ensure_ascii=False)
for m in ['cp_ext', 'prep_ext', 'tools_ext', 'games_ext', 'terms_ext', 'settings_ext', 'sync_ext', 'tools_a11y_ext']:
    sys.modules.pop(m, None)
import tools_ext as TX, cp_ext as CPX, prep_ext as PX, games_ext as GX, terms_ext as TM, settings_ext as SX, sync_ext as SY, tools_a11y_ext as LT, profile_maker_ext as PM

# ---------- add-on modules (v1.2.0) ----------
# Each add-on is an optional *_ext.py file in this folder. It may export:
#   GROUPS = [(id, label, who, [tools])]  new Learning Tools groups (appended after the built-in ones)
#   TOOLS  = {group_id: [tool tuples]}      tools added to an existing (or add-on) group
#   CSS, JS                                 strings appended after the core modules
#   DATA (string) or data(ctx) -> string    JS data; ctx is ADDON_CTX (built further down)
#   SETTINGS_CARD, PLAN_CARD                HTML put in ⚙️ Settings (after 🧰 Learning Tools) / 🎯 Game Plan
#   HEAD                                    tags put in <head> before the viewport meta (e.g. watch_ext's disabled-adaptations)
#   NAV, SECTION                            a new tab: its nav button(s) (data-t="id") go before 🔤 Terms, its <section id="id"> before the Terms section
ADDON_NAMES = ['srs_ext', 'quiz_ext', 'reports_ext', 'read_ext', 'write_ext', 'math_ext', 'extras_ext', 'lecture_ext', 'a11y_ext', 'watch_ext', 'medcard_ext', 'customtabs_ext', 'studio_ext', 'tour_ext']
if os.environ.get('ARCADE_ADDONS') is not None:  # comma list to build with only some add-ons (testing)
    ADDON_NAMES = [x for x in ADDON_NAMES if x in os.environ['ARCADE_ADDONS'].split(',')]
ADDONS = []
for _m in ADDON_NAMES:
    if os.path.exists(os.path.join(KIT, _m + '.py')):
        sys.modules.pop(_m, None); ADDONS.append(__import__(_m))
for _a in ADDONS:
    for _g in getattr(_a, 'GROUPS', []):
        if not any(x[0] == _g[0] for x in LT.CATS): LT.CATS.append((_g[0], _g[1], _g[2], []))
for _a in ADDONS:
    for _gid, _tl in getattr(_a, 'TOOLS', {}).items():
        _grp = next(x for x in LT.CATS if x[0] == _gid)
        _have = {t[0] for t in _grp[3]}
        _grp[3].extend(t for t in _tl if t[0] not in _have)
    for _g in getattr(_a, 'GROUPS', []):
        _grp = next(x for x in LT.CATS if x[0] == _g[0]); _have = {t[0] for t in _grp[3]}
        _grp[3].extend(t for t in _g[3] if t[0] not in _have)
LT.CARD = LT._card()
ADDON_NAV = ''.join(getattr(_a, 'NAV', '') for _a in ADDONS)
ADDON_TABS = re.findall(r'data-t="([^"]+)"', ADDON_NAV)
LT.TOOLMAP = {cid: [t[0] for t in tools] for cid, _, _, tools in LT.CATS}
LT.DATA = 'const LT_CATS=' + json.dumps(LT.TOOLMAP) + ';\n'

def chip(c): return f'<span class="chip ch{c}">{CHN[c]}</span>'

# ---------- question data ----------
Q, NC, F, GQ = [], [], [], []
seen = set()
def addq(lst, q):
    k = re.sub(r'\W', '', q['q'].lower())[:120]
    if k in seen: return
    seen.add(k); lst.append(q)
for c in SYS:
    d = S[c]
    for q in d.get('questions', []):
        if ok4(q): addq(Q, dict(q, c=c))
    for q in d.get('nclex', []):
        if ok4(q): NC.append(dict(q, c=c, ncx=1))
    F += [[c, f[1], f[2]] for f in d.get('flashcards', []) if len(f) >= 3]
    for tid in d.get('teacher_keep', []):
        t = TALL.get(tid)
        if t and ok4(t): addq(Q, {"c": c, "t": 1, "id": f"t-{tid}", "q": t['q'], "o": t['o'], "e": t['e'], "topic": "🍎 Teacher"})
    for q in d.get('guideq', []) or []:
        if ok4(q): GQ.append(dict(q, c=c, gq=1, topic=q.get('topic', 'Student guide')))
for q in PX.TRQ: addq(Q, dict(q))
for q in CPX.CP: addq(Q, dict(q))

# ---------- extra question sets: <work>/src/sets/*.json ----------
# {"id","name","emoji","note","groups":[{"id","name"}],"questions":[{"c","q","o":[correct first + 3],"e","topic","g":[group ids],"id"}]}
SETS = []
for _f in sorted(glob.glob(os.path.join(WORK, 'src', 'sets', '*.json'))):
    try: _s = json.load(open(_f))
    except Exception as _e: print('note: could not read question set', _f, _e); continue
    _sid = re.sub(r'\W', '', str(_s.get('id') or os.path.basename(_f)[:-5])) or 'set'
    _n0 = len(Q); _gc = {}
    for _q in _s.get('questions', []):
        if _q.get('c') in SYS and ok4(_q):
            _before = len(Q); addq(Q, dict(_q, xs=_sid, xg=list(_q.get('g', [])), topic=_q.get('topic') or _s.get('name', 'Set')))
            if len(Q) > _before:
                for _g in _q.get('g', []): _gc[_g] = _gc.get(_g, 0) + 1
    _groups = [dict(g, n=_gc.get(g['id'], 0)) for g in _s.get('groups', []) if _gc.get(g['id'])]
    SETS.append({'id': _sid, 'name': _s.get('name', _sid), 'emoji': _s.get('emoji', '📦'), 'note': _s.get('note', ''), 'groups': _groups, 'n': len(Q) - _n0})
    print(f"question set {_sid}: {len(Q) - _n0} added")

# ---------- head ----------
head = E3[:E3.index('<section id="plan">')]
chipcss = ''.join(f'.ch{c}{{background:{COL[c]}}}' for c in ORDER)
head = head.replace('.ch14{background:#b48cff}.ch15{background:#4fc3f7}.ch16{background:#69f0ae}', chipcss)
_PR = json.load(open(WORK + '/profile.json')) if os.path.exists(WORK + '/profile.json') else {}
ANAME = _PR.get('arcade_name') or 'Study Arcade'
_a1, _a2 = (ANAME.rsplit(' ', 2)[0], ' '.join(ANAME.rsplit(' ', 2)[1:])) if ANAME.endswith('Study Arcade') and ANAME != 'Study Arcade' else ('🎓', ANAME)
head = re.sub(r'<title>.*?</title>', '<title>' + html.escape(ANAME) + '</title>', head)
head = head.replace('<h1>🧠 Ch 14–16 <span>Study Arcade</span></h1>', '<h1>' + html.escape(_a1) + ' <span>' + html.escape(_a2) + '</span></h1>')
head = re.sub(r'<nav id="nav">.*?</nav>', '''<nav id="nav">
  <button data-t="plan" class="on">🎯 Game Plan</button>
  <button data-t="notes">📖 Study Notes</button>
  <button data-t="guides">📚 Student Guides</button>
  <button data-t="sprint">⚡ Sprint</button>
  <button data-t="test">📝 Practice Exam</button>
  <button data-t="cpq">🩺 Nurse Challenge</button>
  <button data-t="ncx">🏥 NCLEX/ATI</button>
  <button data-t="weak">🎯 Weak Spots</button>
  <button data-t="mock">🧘 Mock Exam</button>
  <button data-t="trap">⚠️ Trap Sheet</button>
  <button data-t="cheat">🌙 Cheat Sheet</button>
  <button data-t="flash">🃏 Flashcards</button>
  <button data-t="hacks">💡 Memory Hacks</button>
  <button data-t="games">🕹️ Games</button>
'''+ADDON_NAV+'''  <button data-t="terms">🔤 Terms</button>
  <button data-t="settings">⚙️ Settings</button>
</nav>''', head, flags=re.S)
head = head.replace('</style>', '.chT{background:#ff8a65}.chR{background:#ffb74d;color:#222}a.btn{text-decoration:none;display:inline-block}li.tadd{list-style:none}'
                    '.dis{font-size:.85rem;color:var(--muted,#aaa);margin:-4px 0 8px}.gwarn{background:#ff8a6522;border-left:4px solid #ff8a65;padding:8px 10px;border-radius:8px;margin:8px 0}'
                    '.gbody img{max-width:100%;height:auto;border-radius:8px;margin:6px 0}.gbody table{border-collapse:collapse;width:100%;font-size:.88rem;margin:6px 0}.gbody td,.gbody th{border:1px solid #3a3a60;padding:4px 6px;vertical-align:top;text-align:left}'
                    '.gbody{overflow-x:auto}.gby{font-size:.85rem;color:#aaa}.jumpbar{display:flex;flex-wrap:wrap;gap:6px}.jumpbar .btn{padding:6px 9px;font-size:.85rem}'
                    '.note .warn,.gbody .warn{background:#ff8a6522;border-left:4px solid #ff8a65;padding:6px 8px;border-radius:6px;margin:6px 0}\n</style>')

def jumpbar(prefix):
    return '<div class="jumpbar" style="margin-top:8px">' + ''.join(f'<button class="btn" data-j="{prefix}{c}">{chip(c)}</button>' for c in SYS) + '</div>'

# ---------- PLAN ----------
rows = ''.join(f'<tr><td>{chip(c)}</td><td class="muted" style="font-size:.85rem">{DIS[c]}</td><td><b>~{EXQ[c]}</b></td></tr>' for c in ORDER)
plan = f'''<section id="plan">
  <div class="card"><div class="big">🎯 Exam game plan</div>
    <p><b>{TOTAL} questions</b> across <b>{len(ORDER)} units</b>. What to expect from each:</p>
    <table><tr><th>Unit</th><th>Topics</th><th>≈Qs</th></tr>{rows}</table>
    <p class="muted">📖 <b>Study Notes</b> come from your course material (⭐ = slides you highlighted) plus your teacher's practice questions. 📚 <b>Student Guides</b> keeps classmates' guides separate. ⚠️ = conflicts and typos; when sources disagree, the order in your profile decides.</p>
  </div>
''' + TX.PLAN + '''</section>
'''

# ---------- NOTES ----------
NOTE_X = ('big', 'simple', 'words', 'rules', 'talk', 'why', 'vo')  # optional helper fields (RULES_content_helpers.md)
NX = {}
nh = ['<section id="notes" class="hidden">', '  <div class="card"><div class="row"><button class="btn" id="openAll">Open all</button><button class="btn" id="closeAll">Close all</button></div><p class="muted" style="margin-bottom:0">Slide information only (classmates\' guides are in 📚 Student Guides). ⭐ = from slides you highlighted. 🖼️ = info pulled out of a picture on the slide. 🍎 = something your teacher\'s questions add. ⚠️ = slide typo or contradiction.</p>',
      '  ' + jumpbar('nch') + '</div>']
for c in SYS:
    nh.append(f'  <h2 class="chh" id="nch{c}">{chip(c)} <span class="muted" style="font-size:.9rem">{SRCCH[c]} · ~{EXQ[c]} questions</span></h2><div class="dis">{DIS[c]}</div>')
    for i, n in enumerate(S[c]['notes'], 1):
        _x = {k: n[k] for k in NOTE_X if n.get(k)}
        if _x: NX[f'{c}:{i}'] = _x
        nh.append(f'  <details class="note" data-nx="{c}:{i}"><summary>{i}. {html.escape(n["title"])}</summary>\n    {n["html"]}\n  </details>')
    fl = S[c].get('flags') or []
    if fl:
        nh.append('  <details class="note"><summary>⚠️ Slide typos &amp; contradictions to know</summary><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in fl) + '</ul></details>')
    nq = sum(1 for q in Q if q['c'] == c)
    nh.append(f'  <div class="card qgo" style="padding:12px 14px"><b>Done reading {CHN[c]}?</b> <span class="muted">Test it now:</span><div class="row" style="margin-top:8px"><button class="btn primary" data-qgo="sprint" data-c="{c}">⚡ Sprint (10 Qs, 10 min)</button><button class="btn" data-qgo="quiz" data-c="{c}">📝 Full quiz ({nq} Qs)</button></div></div>')
nh.append('</section>\n')
notes = '\n'.join(nh)

# ---------- STUDENT GUIDES ----------
def embed(m):
    p = m.group(1)
    try:
        im = Image.open(p).convert('RGB'); im.thumbnail((760, 760))
        bio = io.BytesIO(); im.save(bio, 'JPEG', quality=72)
        return 'src="data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode() + '"'
    except Exception as e:
        print('img fail', p, e); return 'src=""'
gh = ['<section id="guides" class="hidden">', '  <div class="card"><h2 class="chh">📚 Student Guides</h2><p class="muted">Your classmates\' study guides, one per system, kept <b>separate from the slide notes</b> and shown in their own words. Where a guide disagrees with your slides or names a specific drug, there\'s a ⚠️ box: <b>go with the slides</b> on the test. Each guide has a short 📝 quiz on the parts that match your slides.</p>',
      '  <div class="row"><button class="btn" id="gOpenAll">Open all</button><button class="btn" id="gCloseAll">Close all</button><button class="btn primary" id="gqAll">📝 Quiz all guides</button></div>', '  ' + jumpbar('gch') + '</div>', '<div id="guidesArea"></div>']
for c in SYS:
    g = S[c].get('guide')
    gh.append(f'  <h2 class="chh" id="gch{c}">{chip(c)}</h2>')
    if not g:
        gh.append(f'  <div class="card muted">No classmate guide for {CHN[c]}. Use 📖 Study Notes for this one.</div>')
        continue
    body = re.sub(r'src="IMG:([^"]+)"', embed, g.get('html', ''))
    fl = g.get('flags') or []
    nq = sum(1 for q in GQ if q['c'] == c)
    gh.append(f'  <details class="note gsec"><summary>📚 {html.escape(g.get("title") or CHN[c])}' + (f' <span class="gby">· by {html.escape(g["authors"])}</span>' if g.get('authors') else '') + '</summary>')
    if fl: gh.append('    <div class="gwarn"><b>⚠️ Heads-up (slides win on the test):</b><ul>' + ''.join(f'<li>{html.escape(x)}</li>' for x in fl) + '</ul></div>')
    gh.append(f'    <div class="gbody">{body}</div>')
    gh.append('  </details>')
    if nq: gh.append(f'  <div class="row" style="margin:4px 0 10px"><button class="btn primary" data-gq="{c}">📝 Quiz this guide ({nq})</button></div>')
gh.append('</section>\n')
guides = '\n'.join(gh)

sprint = '''<section id="sprint" class="hidden">
  <div class="card" id="sprintSetup">
    <div class="big">⚡ 10-question sprint</div>
    <p class="muted">10 minutes on the clock. Instant feedback. Pick one system or mix them all.</p>
    <div class="row" id="sprintCh"></div><p></p>
    <button class="btn primary" id="sprintGo">Start Sprint ▶</button>
  </div>
  <div id="sprintArea"></div>
</section>
'''
nT = sum(1 for q in Q if q.get('t'))
SETS_HTML = ''.join(f'''<p><b>{html.escape(x['emoji'])} {html.escape(x['name'])}</b> <span class="muted">{html.escape(x['note'])}</span></p><div class="row xsRow"><button class="btn" data-n="S:{x['id']}">{html.escape(x['emoji'])} All {x['n']}</button>''' + ''.join(f'<button class="btn" data-n="S:{x["id"]}:{html.escape(g["id"])}">{html.escape(g["name"])} ({g["n"]})</button>' for g in x['groups']) + '</div>' for x in SETS if x['n'])
test = f'''<section id="test" class="hidden">
  <div class="card" id="testSetup">
    <div class="big">📝 Practice Exam</div>
    <p class="muted"><b>Real Exam Mix</b> = {TOTAL} questions split across units like your exam blueprint, drawn from everything incl. your teacher's questions. <b>🍎 Teacher's questions</b> = your teacher's practice questions, word for word.</p>
    <p><b>Length</b></p>
    <div class="row" id="testLen"><button class="btn sel" data-n="X">🎯 Real Exam Mix ({TOTAL})</button><button class="btn" data-n="T">🍎 Teacher's questions ({nT})</button><button class="btn" data-n="10">10</button><button class="btn" data-n="25">25</button><button class="btn" data-n="50">50</button><button class="btn" data-n="75">75</button><button class="btn" data-n="100">100</button><button class="btn" data-n="999">Everything ({len(Q)})</button></div>
    <div class="row" style="margin-top:6px"><label class="muted">✏️ Or type your own: <input type="number" id="testCustom" min="1" max="{len(Q)}" placeholder="e.g. 40" inputmode="numeric" style="width:96px;padding:7px;border-radius:9px;border:1px solid #555;background:var(--bg);color:var(--ink)"></label> <span class="muted" id="testCustomNote"></span></div>
{SETS_HTML}    <p><b>Mode</b></p>
    <div class="row" id="testMode"><button class="btn sel" data-m="learn">Learn Mode: answers as you go</button><button class="btn" data-m="exam">Exam Mode: results at the end</button></div>
    <p></p><button class="btn primary" id="testGo">Start ▶</button>
  </div>
  <div id="testArea"></div>
</section>
'''
flash = '''<section id="flash" class="hidden">
  <div class="card"><div class="row" id="flashCh"></div><div class="bar"><div id="flashBar" style="width:0%"></div></div><div class="muted" id="flashCount"></div></div>
  <div class="flash" id="flashCard">Tap to flip</div><p></p>
  <div class="row" style="justify-content:center"><button class="btn" id="flashAgain">🔁 Again (←)</button><button class="btn" id="flashFlip">Flip (Space)</button><button class="btn primary" id="flashGot">✅ Got it (→)</button></div>
</section>
'''
hacks = '<section id="hacks" class="hidden">\n' + '\n'.join(
    f'  <div class="card">{chip(c)} <span class="muted">{DIS[c]}</span>\n' + '\n'.join(f'    <div class="hack">{h}</div>' for h in S[c].get('hacks', [])) + '\n  </div>' for c in SYS) + '\n</section>\n'
ncx = '''<section id="ncx" class="hidden">
  <div class="card">
    <h2 class="chh">🏥 NCLEX/ATI Quizzes</h2>
    <p class="muted">Client scenarios written from your slides and teacher's questions, plus 🎯 "who is at greatest risk?" questions for every system. Pick a system, then a full quiz or a ⚡ sprint.</p>
    <div class="row" id="ncxCh"></div>
    <div id="ncxSetup"><div id="ncxTopics"></div></div>
    <div id="ncxArea"></div>
  </div>
</section>
'''
# ---------- games ----------
SORT = [dict(s, ch=c) for c in SYS for s in S[c].get('sort', []) if len(s.get('b', [])) >= 2]
SLOTS = [[c] + list(x[1:4]) for c in SYS for x in S[c].get('slots', []) if len(x) >= 4 and len(x[3]) == 3]
TIDY = [[c] + list(x[1:3]) for c in SYS for x in S[c].get('tidy', []) if len(x) >= 3]
gdata = 'const SORT=' + json.dumps(SORT, ensure_ascii=False) + ';\nconst SLOTS=' + json.dumps(SLOTS, ensure_ascii=False) + ';\nconst TIDY=' + json.dumps(TIDY, ensure_ascii=False) + ';\n'
gsec = GX.SECTION
gsec = re.sub(r'<div class="row" id="gCh">.*?</div></div>', '<div class="row" id="gCh"><span class="muted">Unit:</span><button class="btn sel" data-c="all">All</button>' + ''.join(f'<button class="btn" data-c="{c}">{CHN[c]}</button>' for c in SYS) + '</div></div>', gsec, flags=re.S)
gsec = re.sub(r'<p class="muted">Eight ways.*?</p>', '<p class="muted">Seven ways to play with your exam material. Everything comes from your slides, teacher\'s questions and the memory hacks. Each game gives XP and saves your best score.</p>', gsec, flags=re.S)
gjs = GX.JS
gjs = gjs.replace(' ["punnett","🧬","Punnett Square Lab","Read the parents, guess the odds, watch the square fill in. Ch 21 practice."],\n', '')
gjs = gjs.replace('Smash the right chapter before they hit the floor. Keys 1–4 work too.', 'Smash the right body system before they hit the floor. Keys 1–4 work too.')
gjs = gjs.replace("Crohn's vs UC, GN vs nephrotic, and more.", "right vs left HF, OA vs RA, Crohn's vs UC and more.")
old = '`<div class="gfield" id="bF"><div class="gfall" id="bT"></div><div class="gfloor"></div></div><div class="gbtns">`+CH.map((c,k)=>`<button class="btn" data-c="${c}"><span class="chip ch${c}">${k+1}</span> Ch ${c} · ${CHN[c]}</button>`).join("")+`</div><p class="muted">Which chapter is this from? Speed goes up as you score.</p>`'
assert old in gjs
gjs = gjs.replace(old, '`<div class="gfield" id="bF"><div class="gfall" id="bT"></div><div class="gfloor"></div></div><div class="gbtns" id="bB"></div><p class="muted">Which body system is this from? Speed goes up as you score.</p>`')
old = 'cur=pool[i++]; T.textContent=cur[1]; y=-10; busy=false; };'
assert old in gjs
gjs = gjs.replace(old, 'if(!$("bB")) return; cur=pool[i++]; T.textContent=cur[1]; y=-10; busy=false; BCH=shuffle(shuffle(CH.filter(c=>c!=cur[0])).slice(0,3).concat([cur[0]])); $("bB").innerHTML=BCH.map((c,k)=>`<button class="btn" data-c="${c}"><span class="chip ch${c}">${k+1}</span> ${CHN[c]}</button>`).join(""); $("bB").querySelectorAll("button").forEach(b=>b.onclick=()=>hit(+b.dataset.c)); };')
gjs = gjs.replace('let i=0,score=0,lives=3,y=0,speed=0.9,combo=0,cur=null,busy=false;', 'let i=0,score=0,lives=3,y=0,speed=0.9,combo=0,cur=null,busy=false,BCH=[];')
gjs = gjs.replace('hit(CH[k-1]);', 'hit(BCH[k-1]);')
gjs = gjs.replace('"❌ "+cur[1]+" → Ch "+cur[0]', '"❌ "+cur[1]+" → "+CHN[cur[0]]').replace('"💥 "+cur[1]+" → Ch "+cur[0]', '"💥 "+cur[1]+" → "+CHN[cur[0]]')
gjs = gjs.replace('<span class="chip ch${s.ch}">Ch ${s.ch}</span>', '<span class="chip ch${s.ch}">${CHN[s.ch]}</span>').replace('<span class="chip ch${q.c}">Ch ${q.c}</span>', '<span class="chip ch${q.c}">${CHN[q.c]}</span>')
gjs = gjs.replace("1721", "Final").replace('<span class="chip ch${T[0]}">Ch ${T[0]}</span>', '<span class="chip ch${T[0]}">${CHN[T[0]]}</span>')
# replace TIDY data inside games JS

body = plan + notes + guides + sprint + test + CPX.SECTION + ncx + PX.SECTION + flash + gsec + hacks + TM.SECTION + SX.SECTION.replace('<!--LT_CARD-->', LT.CARD) + '</div>\n'

# ---------- JS ----------
eng = E3[E3.index('// ---------- STATE ----------'):E3.index('// ---------- CRANIAL NERVES ----------')]
eng = eng.replace('const CH = [14,15,16];', 'const CH = ' + json.dumps(SYS) + ';').replace('const CHN = {14:"Neuro",15:"Eyes & Ears",16:"Endocrine"};', 'const CHN = ' + json.dumps({str(k): v for k, v in CHN.items()}, ensure_ascii=False) + ';\nconst ORDER_EX = ' + json.dumps([[c, EXQ[c]] for c in SYS]) + ';')
eng = eng.replace('ppArcade1416', 'ppArcadeFinal')
eng = eng.replace('["plan","notes","cn","sprint","test","flash","hacks","sn","snq","ncx","videos"]', '["plan","notes","guides","sprint","test","cpq","ncx","weak","mock","trap","cheat","flash","hacks","games","terms","settings"]'[:-1] + ''.join(',' + json.dumps(t) for t in ADDON_TABS) + ']')
eng = eng.replace('+`<button class="btn" data-c="d">🍬 Diabetes only</button>`', '+`<button class="btn" data-c="t">🍎 Teacher\'s questions</button><button class="btn" data-c="p">🔍 Patho Detective</button><button class="btn" data-c="k">🩺 Clinical Nurse</button><button class="btn" data-c="r">⚠️ Traps</button>`')
eng = eng.replace('sprintCh==="d"?Q.filter(q=>q.d)', 'sprintCh==="t"?Q.filter(q=>q.t):sprintCh==="p"?Q.filter(q=>q.cp==="patho"):sprintCh==="k"?Q.filter(q=>q.cp==="clinical"):sprintCh==="r"?Q.filter(q=>q.trap)').replace('sprintCh==="d"?"Sprint: 🍬 Diabetes"', 'sprintCh==="t"?"Sprint: 🍎 Teacher":sprintCh==="p"?"Sprint: 🔍 Patho Detective":sprintCh==="k"?"Sprint: 🩺 Clinical Nurse":sprintCh==="r"?"Sprint: ⚠️ Traps"')
# extra question sets in Practice Exam + Sprint
_o = 'if(testN==="T"){ picked=shuffle(Q.filter(q=>q.t)); }'; assert _o in eng
eng = eng.replace(_o, 'if(String(testN).startsWith("S:")){ const [,s0,g0]=testN.split(":"); picked=shuffle(Q.filter(q=>q.xs===s0&&(!g0||(q.xg||[]).includes(g0)))); }\n  else '+_o)
_o = '(testN==="X"?"🎯 Real Exam Mix":'; assert _o in eng
eng = eng.replace(_o, '(String(testN).startsWith("S:")?xsTitle(testN):testN==="X"?"🎯 Real Exam Mix":')
eng = eng.replace('sprintCh==="t"?Q.filter(q=>q.t)', 'String(sprintCh).startsWith("S:")?Q.filter(q=>q.xs===sprintCh.slice(2)):sprintCh==="t"?Q.filter(q=>q.t)')
eng = eng.replace('sprintCh==="t"?"Sprint: 🍎 Teacher"', 'String(sprintCh).startsWith("S:")?"Sprint: "+xsTitle(sprintCh):sprintCh==="t"?"Sprint: 🍎 Teacher"')
eng = eng.replace('<button class="btn" data-c="t">🍎 Teacher\'s questions</button>', '<button class="btn" data-c="t">🍎 Teacher\'s questions</button>`+XSETS.filter(x=>x.n).map(x=>`<button class="btn" data-c="S:${x.id}">${x.emoji} ${x.name}</button>`).join("")+`', 1)
eng = 'const XSETS = ' + json.dumps(SETS, ensure_ascii=False).replace('</', '<\\/') + ';\nfunction xsTitle(k){ const [,s0,g0]=String(k).split(":"); const x=XSETS.find(z=>z.id===s0); if(!x) return "Question set"; const g=g0&&x.groups.find(z=>z.id===g0); return g?g.name:x.emoji+" "+x.name; }\n' + eng
old = 'pk(q=>q.c===14,30),pk(q=>q.c===15,10),pk(q=>q.c===16&&!q.d,10),pk(q=>q.c===16&&q.d,10)'
assert old in eng
eng = eng.replace(old, '...ORDER_EX.map(([c,n])=>pk(q=>q.c===c,n))')
eng = eng.replace('function chip(c){return `<span class="chip ch${c}">Ch ${c} · ${CHN[c]}</span>`}', 'function chip(c){return `<span class="chip ch${c}">${CHN[c]}</span>`}')
eng = eng.replace('`<button class="btn sel" data-c="all">🎲 All chapters</button>`+CH.map(c=>`<button class="btn" data-c="${c}">Ch ${c}: ${CHN[c]}</button>`)', '`<button class="btn sel" data-c="all">🎲 All systems</button>`+CH.map(c=>`<button class="btn" data-c="${c}">${CHN[c]}</button>`)')
eng = eng.replace('`<button class="btn sel" data-c="all">All</button>`+CH.map(c=>`<button class="btn" data-c="${c}">Ch ${c}</button>`)', '`<button class="btn sel" data-c="all">All</button>`+CH.map(c=>`<button class="btn" data-c="${c}">${CHN[c]}</button>`)')
eng = eng.replace('"Sprint: Ch "+sprintCh', '"Sprint: "+CHN[sprintCh]')
eng += '''
document.querySelectorAll("button[data-j]").forEach(b=>b.onclick=()=>document.getElementById(b.dataset.j).scrollIntoView({behavior:"smooth"}));
document.addEventListener("click",e=>{ const b=e.target.closest("button[data-qgo]"); if(!b) return; const c=+b.dataset.c;
  if(b.dataset.qgo==="sprint"){ document.querySelector('#nav button[data-t="sprint"]').click(); const cb=document.querySelector(`#sprintCh button[data-c="${c}"]`); if(cb) cb.click(); $("sprintGo").click(); }
  else { document.querySelector('#nav button[data-t="test"]').click(); startQuiz(shuffle(Q.filter(q=>q.c===c)),{mode:"learn",area:"testArea",title:"📝 "+CHN[c]+" quiz",kind:"test",setup:"testSetup"}); }
  window.scrollTo(0,0); });
(()=>{ const ci=$("testCustom"); if(!ci) return; ci.addEventListener("input",()=>{ const n=Math.floor(+ci.value); if(n>0){ testN=Math.min(n,Q.length); [...$("testLen").children].forEach(x=>x.classList.remove("sel")); $("testCustomNote").textContent=n>Q.length?`max is ${Q.length}`:`${testN} questions, mixed across chapters`; } else { $("testCustomNote").textContent=""; } });
  ci.addEventListener("keydown",e=>{ e.stopPropagation(); if(e.key==="Enter") $("testGo").click(); });
  $("testLen").addEventListener("click",()=>{ ci.value=""; $("testCustomNote").textContent=""; }); })();
(()=>{ const rows=()=>[...document.querySelectorAll("#testSetup .xsRow button")];
  document.addEventListener("click",e=>{ const b=e.target.closest("#testSetup .xsRow button"); if(!b) return;
    testN=b.dataset.n; [...$("testLen").children].forEach(x=>x.classList.remove("sel")); rows().forEach(x=>x.classList.toggle("sel",x===b));
    const ci=$("testCustom"); if(ci){ ci.value=""; $("testCustomNote").textContent=""; } });
  $("testLen").addEventListener("click",()=>rows().forEach(x=>x.classList.remove("sel"))); })();
$("openAll").onclick=()=>document.querySelectorAll("#notes details.note").forEach(d=>d.open=true);
$("closeAll").onclick=()=>document.querySelectorAll("#notes details.note").forEach(d=>d.open=false);
$("gOpenAll").onclick=()=>document.querySelectorAll("#guides details.gsec").forEach(d=>d.open=true);
$("gCloseAll").onclick=()=>document.querySelectorAll("#guides details.gsec").forEach(d=>d.open=false);
$("guides").addEventListener("click",e=>{ const b=e.target.closest("button[data-gq]"); if(!b) return; const L=GQ.filter(q=>q.c==+b.dataset.gq); if(!L.length) return;
  startQuiz(shuffle(L.slice()),{mode:"learn",area:"guidesArea",title:"📚 Guide quiz · "+CHN[b.dataset.gq],kind:"guide"}); $("guidesArea").scrollIntoView({behavior:"smooth"}); });
$("gqAll").onclick=()=>{ startQuiz(shuffle(GQ.slice()),{mode:"learn",area:"guidesArea",title:"📚 All student-guide quizzes",kind:"guide"}); };
'''
extra = '''
// ---------- TOPIC QUIZ TABS ----------
function topicTab(id,DATA,label){
  let cur="all";
  function render(){
    $(id+"Ch").innerHTML=`<button class="btn ${cur==='all'?'sel':''}" data-c="all">🎲 All systems (${DATA.length})</button>`+CH.filter(c=>DATA.some(q=>q.c===c)).map(c=>`<button class="btn ${c===cur?'sel':''}" data-c="${c}">${chip(c)} <span class="muted">(${DATA.filter(q=>q.c===c).length})</span></button>`).join("");
    const pool=cur==='all'?DATA:DATA.filter(q=>q.c===cur);
    const topics=[...new Set(pool.map(q=>q.topic||"Other"))].sort((a,b)=>pool.filter(q=>(q.topic||"Other")===b).length-pool.filter(q=>(q.topic||"Other")===a).length);
    const card=(t,lab,n)=>`<div class="card"><div class="row" style="justify-content:space-between;align-items:center"><b>${lab}</b><span class="muted">${n} question${n>1?'s':''}</span></div><div class="row"><button class="btn primary" data-go="${encodeURIComponent(t)}">▶ Quiz</button>${n>=4?`<button class="btn" data-sp="${encodeURIComponent(t)}">⚡ Sprint (${Math.min(10,n)})</button>`:''}</div></div>`;
    $(id+"Topics").innerHTML=card("ALL",cur==='all'?'All systems':'All of '+CHN[cur],pool.length)+(pool.some(q=>q.risk)?card("__RISK__","🎯 Who's at greatest risk?",pool.filter(q=>q.risk).length):"")+topics.map(t=>card(t,t,pool.filter(q=>(q.topic||"Other")===t).length)).join("");
  }
  render();
  $(id+"Ch").onclick=e=>{const b=e.target.closest("button"); if(!b) return; cur=b.dataset.c==="all"?"all":+b.dataset.c; render();};
  $(id+"Topics").onclick=e=>{const b=e.target.closest("button[data-go],button[data-sp]"); if(!b) return;
    const t=decodeURIComponent(b.dataset.go||b.dataset.sp); const base=cur==='all'?DATA:DATA.filter(q=>q.c===cur);
    const pool=base.filter(q=>t==="ALL"||(t==="__RISK__"?q.risk:(q.topic||"Other")===t)); const sprint=!!b.dataset.sp;
    const name=t==="ALL"?(cur==='all'?'All systems':CHN[cur]):t==="__RISK__"?"Who's at risk":t;
    startQuiz(sprint?shuffle(pool).slice(0,10):shuffle(pool),{mode:"learn",area:id+"Area",title:(sprint?"⚡ "+label+" Sprint · ":label+" · ")+name,seconds:sprint?600:undefined,kind:id,setup:id+"Setup"});
  };
}
topicTab("ncx",NCX,"🏥 NCLEX/ATI");
'''
# tools: toolbar config + new timeline
tjs = TX.JS
tjs = re.sub(r'const TB=\{.*?\n\};', '''const TB={
 notes:{units:"#notes details.note",ph:"Search notes (e.g. troponin, Reed-Sternberg, JVD)"},
 guides:{units:"#guides details.gsec",ph:"Search the student guides"},
 flash:{flash:1,ph:"Search cards (only matching cards go in the pile)"},
 hacks:{units:"#hacks .hack",ph:"Search memory hacks"},
 ncx:{units:"#ncxTopics > .card",ph:"Search quiz topics"},
 cpq:{units:"#cpqTopics > .card",ph:"Search topics (e.g. stroke, cirrhosis)"},
 trap:{units:"#trapList .trapcard",ph:"Search traps"},
 cheat:{units:"#cheat .cheatcard",ph:"Search the cheat sheets"}
};''', tjs, count=1, flags=re.S)
a = tjs.index('// ---------- STUDY TIMELINE ----------')
TLJS = open(os.path.join(KIT, 'timeline.js')).read()
tjs = tjs[:a] + TLJS + tjs[tjs.index('\ndocument.addEventListener("click",e=>{ const a=e.target.closest("a.lecjump")', a):]
tjs = tjs.replace('1721', 'Final')
plan = plan.replace(TX.PLAN, TX.PLAN.replace('🗓️ Your study timeline</div>', '🗓️ Your study timeline <span id="tlWhen"></span></div>').replace('Small blocks, one chapter at a time, quiz right after you read.', 'Small blocks, a few systems a day, quiz right after you read. Set your exam date and the plan rebuilds itself. <label>📅 Exam: <input type="date" id="tlDate" style="background:#222;color:#fff;border:1px solid #555;border-radius:6px;padding:3px"></label>').replace('especially Monday', 'especially the night before').replace('🎬 video', '📚 Student Guide'))
body = plan.replace('<section id="plan">\n', '<section id="plan">\n' + SY.PLAN_CARD, 1) + notes + guides + sprint + test + CPX.SECTION + ncx + PX.SECTION + flash + gsec + hacks + TM.SECTION + SX.SECTION.replace('<!--LT_CARD-->', LT.CARD) + '</div>\n'
PROFILE = json.load(open(WORK + '/profile.json', encoding='utf-8')) if os.path.exists(WORK + '/profile.json') else {}
PM_DATA = PM.data(PROFILE)

# ---------- add-on output ----------
CX = {str(c): {k: S[c][k] for k in ('calc', 'labs', 'map') if S[c].get(k)} for c in SYS}
CX = {k: v for k, v in CX.items() if v}
ADDON_CTX = {'profile': PROFILE, 'NX': NX, 'CX': CX, 'SYS': SYS, 'CHN': CHN, 'Q': Q, 'F': F, 'work': WORK}
CORE_X = ('const NX=' + json.dumps(NX, ensure_ascii=False) + ';\nconst CX=' + json.dumps(CX, ensure_ascii=False)
          + ';\nconst FORMULAS=' + json.dumps(PROFILE.get('formulas') or [], ensure_ascii=False)
          + ';\nconst RESOLVED=' + json.dumps(RESOLVED, ensure_ascii=False) + ';\nconst BUILD_DATE=' + json.dumps(__import__('datetime').date.today().isoformat()) + ';\nconst SCHEMA_VERSION=2' + ';\nconst ARCADE_SUBJECT=' + json.dumps(PROFILE.get('subject', ''), ensure_ascii=False) + ';\n')
ADDON_DATA = ''.join((_a.data(ADDON_CTX) if hasattr(_a, 'data') else getattr(_a, 'DATA', '')) for _a in ADDONS)
ADDON_JS = ''.join('\n// ===== ' + _a.__name__ + ' =====\n' + getattr(_a, 'JS', '') for _a in ADDONS)
ADDON_CSS = ''.join(getattr(_a, 'CSS', '') for _a in ADDONS)
_sc = ''.join(getattr(_a, 'SETTINGS_CARD', '') for _a in ADDONS)
if _sc: body = body.replace(LT.CARD, LT.CARD + _sc, 1)
_hd = ''.join(getattr(_a, 'HEAD', '') for _a in ADDONS)
if _hd: head = head.replace('<meta name="viewport"', _hd + '<meta name="viewport"', 1)
_pc = ''.join(getattr(_a, 'PLAN_CARD', '') for _a in ADDONS)
if _pc: body = body.replace(SY.PLAN_CARD, SY.PLAN_CARD + _pc, 1)
_sx = ''.join(getattr(_a, 'SECTION', '') for _a in ADDONS)
if _sx: body = body.replace(TM.SECTION, _sx + TM.SECTION, 1)
body = body.replace('<!--PROFILE_CARD-->', '<!--PROFILE_CARD-->' + PM.CARD, 1)  # 🧩 profile maker sits under the 📋 profile card

def js(v): return json.dumps(v, ensure_ascii=False).replace('</', '<\\/')
# Pages opened from a folder (file://) can all share one browser storage, so two arcades would overwrite each other's progress.
# There, each arcade gets its own key prefix. Published pages already have their own storage and are left alone.
ARCADE_ID = __import__('hashlib').sha1(json.dumps([ANAME, PROFILE.get('subject', ''), [str(c) for c in SYS]], ensure_ascii=False).encode('utf-8')).hexdigest()[:10]
STORE_JS = 'const ARCADE_ID="' + ARCADE_ID + '";\n' + r'''(()=>{ if(location.protocol!=="file:") return; try{ const P="arcade-"+ARCADE_ID+":", S=Storage.prototype, g=S.getItem, s=S.setItem, r=S.removeItem, k=S.key, len=Object.getOwnPropertyDescriptor(S,"length").get;
  const mine=o=>{ const a=[]; for(let i=0,n=len.call(o);i<n;i++){ const x=k.call(o,i); if(x&&x.startsWith(P)) a.push(x.slice(P.length)); } return a; };
  S.getItem=function(n){ return g.call(this,P+n); }; S.setItem=function(n,v){ return s.call(this,P+n,v); }; S.removeItem=function(n){ return r.call(this,P+n); };
  S.key=function(i){ const a=mine(this); return i<a.length?a[i]:null; }; S.clear=function(){ mine(this).forEach(n=>r.call(this,P+n)); }; Object.defineProperty(S,"length",{configurable:true,get(){ return mine(this).length; }});
  addEventListener("storage",e=>{ if(e.key&&e.key.startsWith(P)) Object.defineProperty(e,"key",{value:e.key.slice(P.length)}); },true); }catch(_){} })();
'''
SYSINFO = {str(c): {"n": len(S[c]['notes']), "dis": DIS[c], "g": bool(S[c].get('guide'))} for c in SYS}
script = ('<script>\n' + STORE_JS + 'const Q = ' + js(Q) + ';\nconst F = ' + js(F) + ';\nconst NCX = ' + js(NC) + ';\nconst GQ = ' + js(GQ) + ';\nconst SYSINFO = ' + js(SYSINFO) + ';\nconst SNQZ=[],SNQ=[];\n'
          + gdata + CPX.DATA + PX.DATA + eng + extra + CPX.JS + PX.JS.replace('__STRATEGY__', PX.STRATEGY.replace('`', '\\`')) + tjs + gjs + TM.DATA + TM.JS + SX.JS + SY.JS + LT.DATA + LT.JS + PM_DATA + PM.JS + CORE_X + ADDON_DATA + ADDON_JS + '\n</script>\n</body>\n</html>\n')
script = script.replace('ppWeak1721', 'ppWeakFinal')
css = TX.CSS + GX.CSS + PX.CSS + TM.CSS + SX.CSS + SY.CSS + LT.CSS + PM.CSS + ADDON_CSS + ':root{' + ''.join(f'--c{c}:{COL[c].split(";")[0]};' for c in ORDER) + '}'
OFF_TABS = [t for t, on in (PROFILE.get('tabs') or {}).items() if on is False and t != 'settings']
for _tid in OFF_TABS:
    head = re.sub(r'\s*<button data-t="%s"[^>]*>.*?</button>' % re.escape(_tid), '', head)
if OFF_TABS:
    # remove the switched-off sections and every button that would jump to them (timeline "Go", end-of-notes sprint/quiz)
    script = script.replace('</script>', '''
(()=>{ const OFF=%s; const kill=()=>{ OFF.forEach(t=>{ const s=document.getElementById(t); if(s) s.remove();
  document.querySelectorAll(`[data-go="${t}"]`).forEach(b=>b.remove()); });
  if(OFF.includes("sprint")) document.querySelectorAll('[data-qgo="sprint"]').forEach(b=>b.remove());
  if(OFF.includes("test")) document.querySelectorAll('[data-qgo="quiz"]').forEach(b=>b.remove()); };
  kill(); new MutationObserver(kill).observe(document.getElementById("plan")||document.body,{childList:true,subtree:true}); })();
</script>''' % json.dumps(OFF_TABS), 1)
_defs = {}
_code = ((PROFILE.get('look') or {}).get('settings_code') or '').strip()
if _code.startswith('STUDYARCADE-'):
    try:
        import base64 as _b64d
        _defs.update(json.loads(_b64d.b64decode(_code[len('STUDYARCADE-'):]).decode()))
    except Exception as _e:
        print('note: look.settings_code could not be read:', _e)
_rx = ((PROFILE.get('drugs') or {}).get('default_toggle'))
if _rx in ('cls', 'name', 'both'): _defs['rx'] = _rx
_tools = ((PROFILE.get('learner') or {}).get('tools'))
if isinstance(_tools, dict) and _tools: _defs['tools'] = _tools
if _defs:
    script = script.replace('<script>\n', '<script>\nwindow.__ARCADE_DEFAULTS = ' + json.dumps(_defs, ensure_ascii=False) + ';\n', 1)
if PROFILE:
    import base64 as _b64
    _pc = 'STUDYPROFILE-' + _b64.b64encode(json.dumps(PROFILE, ensure_ascii=False).encode()).decode()
    _pn = html.escape(PROFILE.get('arcade_name') or PROFILE.get('preset') or 'Custom')
    _card = ('<div class="card"><div class="big">📋 Arcade profile</div><p class="muted">This arcade was built with the <b>' + _pn + '</b> profile ('
             + html.escape(PROFILE.get('subject', '')) + '). Copy its code to share it, or paste it to Claude to import it into your own profiles.</p>'
             '<div class="row"><button class="btn" id="profCopy">📋 Copy profile code</button></div><div id="profCode" class="hidden muted" style="word-break:break-all;font-size:.75rem;margin-top:6px">' + _pc + '</div></div>')
    body = body.replace('<!--PROFILE_CARD-->', _card)
out = head.replace('</style>', css + '</style>') + body + '<div id="ftimer"></div><div id="tdone"></div>\n' + script
# profile.challenge renames the Nurse Challenge tab and its two modes (e.g. mental health: "💬 Therapeutic Response")
_ch = PROFILE.get('challenge') or {}
_lab = [('🩺 Nurse Challenge', _ch.get('tab')),
        ('🔍 Pathophysiology Detective', _ch.get('why')), ('🔍 Patho Detective', _ch.get('why_short') or _ch.get('why')),
        ('🩺 Clinical Nurse Challenge', _ch.get('scenario')), ('🩺 Clinical Nurse', _ch.get('scenario_short') or _ch.get('scenario'))]
def _plain(s):  # labels land in HTML and in double-quoted / template JS strings, so keep them to plain text
    return re.sub(r'[<>&"`\\$]', '', s.strip())
for _old, _new in _lab:
    if isinstance(_new, str) and _new.strip():
        out = out.replace(_old, _plain(_new))
for _k, _key in (('patho', 'why_how'), ('clinical', 'scenario_how')):
    _t = _ch.get(_key)
    if isinstance(_t, str) and _t.strip():
        out = re.sub(r'(const CPHOW=\{.*?\b' + _k + r':)"[^"]*"', lambda m: m.group(1) + json.dumps(_plain(_t), ensure_ascii=False), out, count=1, flags=re.S)
os.makedirs(WORK + '/site', exist_ok=True)
open(OUT, 'w').write(out)
# ---------- page size guard (artifacts are capped at 16 MB) ----------
_mb = len(out.encode('utf-8')) / 1048576
print(f'page size: {_mb:.2f} MB')
if _mb > 12:
    _imgs = sorted(((len(m.group(0)), m.group(0)[:60]) for m in re.finditer(r'data:image/[^"\')\s]+', out)), reverse=True)[:8]
    print(('WARNING' if _mb <= 15.5 else 'BUILD FAILED') + f': page is {_mb:.1f} MB. Largest embedded images:')
    for n, h in _imgs: print(f'  {n/1048576:.2f} MB  {h}...')
    if _mb > 15.5: sys.exit('BUILD FAILED: page is over 15.5 MB; shrink or drop the images above (extract_slide_images.py resizes to 1200 px).')
from collections import Counter
print('Q', len(Q), dict(Counter(q['c'] for q in Q)), 'teacher', nT, 'NC', len(NC), 'F', len(F), 'GQ', len(GQ), 'CP', len(CPX.CP), 'TRQ', len(PX.TRQ),
      'SORT', len(SORT), 'SLOTS', len(SLOTS), 'TIDY', len(TIDY), 'bytes', len(out))
