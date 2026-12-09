"""Fill RULES_content_helpers.md from <work>/profile.json and write <work>/RULES_content_helpers.md.

Usage: ARCADE_WORK=<work folder> python make_rules.py   (or: python make_rules.py <work folder>)
Every helper gets the filled copy, so the rules always match the student's profile
(subject, units and topics, exam, medication rules, question styles, how they learn).
"""
import json, os, re, sys

KIT = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('ARCADE_WORK', os.getcwd())
P = json.load(open(os.path.join(WORK, 'profile.json'), encoding='utf-8'))
T = open(os.path.join(KIT, 'RULES_content_helpers.md'), encoding='utf-8').read()
# drop the template's own note line
T = re.sub(r'\nThis is a template\..*?\n', '\n', T, count=1)

units = P.get('units') or []
if units:
    rows = ['| c (unit id) | Unit | Topics on the exam | ≈ questions |', '|---|---|---|---|']
    rows += [f"| {u.get('id')} | {u.get('name', '')} | {u.get('topics', '')} | {u.get('questions', '')} |" for u in units]
    unit_table = '\n'.join(rows)
else:
    unit_table = '_(No units in the profile yet: ask the student which chapters and topics are on the exam, add them to profile.json, then run make_rules.py again.)_'

ex = P.get('exam') or {}
exam = f"{ex.get('total', '?')} questions" + (f" ({ex['blueprint']})" if ex.get('blueprint') and ex.get('blueprint') != 'ask' else '')

L = P.get('learner') or {}
lines = []
if L.get('adhd_friendly'):
    lines.append('- ADHD-friendly layout: short chunks, bold key words, one idea per bullet, a quick win early in each section.')
how = (L.get('how_i_learn') or '').strip()
if how:
    lines.append(f'- In their own words: "{how}". Tailor the notes to this (see learning-tools.md, "how I learn best").')
CAT_NOTES = {
    'visual': 'reading is tiring: short lines, tables over paragraphs, describe every picture (desc).',
    'audio': 'learns by listening: write notes that read well aloud (no bare symbols or arrows without words).',
    'focus': 'loses focus: small sections, the main idea first (big).',
    'time': 'needs time / test anxiety: calm wording, no trick phrasing beyond the exam style.',
    'memory': 'memory and organization: rule cards (rules), why prompts (why) and mnemonics in every section.',
    'math': 'math is hard: step-by-step calc problems with units on every line, lab ranges (labs).',
    'writing': 'spelling or typing is hard: prefer tap answers; flashcard backs short and spellable.',
    'language': 'vocabulary or wording is hard: simple versions (simple) and words previews (words) for every section; short question stems.',
    'structure': 'big picture is hard: a main-idea line (big) and rule cards for every section; describe every diagram in words (talk).',
}
for c in L.get('categories') or []:
    if c in CAT_NOTES: lines.append(f'- {CAT_NOTES[c][0].upper() + CAT_NOTES[c][1:]}')
learner = '\n'.join(lines) or '- No learning needs given. Write clearly and simply anyway.'

D = P.get('drugs') or {}
dc = D.get('content', 'classes')
drugs = {
    'none': 'none. Leave medications out entirely.',
    'classes': 'drug CLASSES only (e.g. "bronchodilators", "anticoagulants"). Never a specific drug name, except one a teacher question names.',
    'names': 'generic drug names, using the rx markup in customize.md.',
    'both': 'classes AND generic names, using the rx markup in customize.md so the student can switch between them.',
}.get(dc, str(dc))
if dc in ('names', 'both') and D.get('names_only_if_listed'):
    drugs += ' Only generic names that appear on the slides or teacher material.'
drug_check = (' No drug names outside the rx markup (scan for -pril, -olol, -statin, -sartan, -mab, -parin, -dopa).'
              if dc == 'classes' else '')

Qs = P.get('questions') or {}
ch = P.get('challenge') or {}
style = (P.get('style_notes') or '').strip()
sc = P.get('scope') or {}
mode = sc.get('mode', 'highlighted')
scope = {'highlighted': 'Highlighted slides (*HL*) plus the teacher\'s questions are in scope; other slides only for context.',
         'all-slides': 'Every slide is in scope.',
         'topic-list': 'Every slide on the listed topics is in scope.'}.get(mode, f'Scope: {mode}.')

fill = {
    'ARCADE_NAME': P.get('arcade_name') or 'Study Arcade',
    'SUBJECT': P.get('subject') or 'the course',
    'EXAM': exam,
    'UNIT_TABLE': unit_table,
    'LEARNER': learner,
    'SOURCE_PRIORITY': ' > '.join(P.get('source_priority') or ['teacher answer key', 'slides', 'lecture', 'classmates\' guides', 'outside sources']),
    'SCOPE': scope,
    'DRUGS': drugs,
    'EXCLUDE': '; '.join(sc.get('exclude_topics') or []) or 'anything not on the listed topics',
    'STYLE_NOTES': (' ' + style) if style else '',
    'QUESTION_STYLES': '; '.join(Qs.get('styles') or ['single best answer']),
    'OPTIONS': str(Qs.get('options_per_question', 4)),
    'LONGEST': f"{int(round(100 * float(Qs.get('longest_correct_max', 0.3))))}%",
    'CH_WHY': (ch.get('why') or 'Patho Detective') + ': why it happens',
    'CH_SCEN': (ch.get('scenario') or 'Clinical Nurse Challenge') + ': priority, action or response',
    'DRUG_CHECK': drug_check,
    'EXTRA_FIELDS': '',
}
extra = os.path.join(KIT, 'RULES_extra_fields.md')
if os.path.exists(extra):
    fill['EXTRA_FIELDS'] = open(extra, encoding='utf-8').read().strip()
out = T
for k, v in fill.items(): out = out.replace('{{' + k + '}}', v)
left = re.findall(r'\{\{[A-Z_]+\}\}', out)
if left: sys.exit('make_rules: unfilled placeholders ' + ', '.join(sorted(set(left))))
dst = os.path.join(WORK, 'RULES_content_helpers.md')
open(dst, 'w', encoding='utf-8').write(out)
print('wrote', dst)
