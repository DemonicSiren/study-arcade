"""Parse a teacher's practice-question document (converted to plain text) into src/teacher_all.json.

Usage:
  pandoc questions.docx -t plain -o questions.txt
  python3 parse_teacher_questions.py questions.txt --unit 12:1-15 --unit 10:16-30 [--prefix T1]
Expects numbered questions ("1. stem  A. ... B. ... C. ... D. ...") followed by an
"Answer Key" section with lines like "1. B. <answer text>" and "Rationale: ...".
--unit ID:FIRST-LAST assigns question numbers to a unit id (the "c" field).
Output is appended to <ARCADE_WORK>/src/teacher_all.json with the correct option first.
"""
import re, json, os, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument('txt'); ap.add_argument('--unit', action='append', default=[]); ap.add_argument('--prefix', default='T')
a = ap.parse_args()
ranges = []
for u in a.unit:
    cid, rng = u.split(':'); lo, hi = rng.split('-'); ranges.append((int(lo), int(hi), int(cid)))
t = open(a.txt).read()
qpart, kpart = re.split(r'\n\S*\s*[Aa]nswer [Kk]ey[^\n]*', t, 1)
qs = {}
for m in re.finditer(r'(?ms)^\s*(\d+)\.\s+(.*?)(?=^\s*\d+\.\s|\Z)', qpart):
    body = ' '.join(m.group(2).split()); parts = re.split(r'\s([A-D])\.\s', ' ' + body)
    qs[int(m.group(1))] = (parts[0].strip(), {parts[i]: parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)})
keys = {}
for m in re.finditer(r'(?ms)^\s*(\d+)\.\s+([A-D])\.\s+(.*?)\n\s*Rationale:\s*(.*?)(?=^\s*\d+\.\s|\Z)', kpart):
    keys[int(m.group(1))] = (m.group(2), ' '.join(m.group(4).split()))
out = []
for n, (stem, opts) in sorted(qs.items()):
    if n not in keys or len(opts) != 4: print('skipped', n); continue
    L, e = keys[n]; c = next((cid for lo, hi, cid in ranges if lo <= n <= hi), 0)
    out.append(dict(id=f'{a.prefix}-{n}', c=c, t=1, n=n, q=stem, o=[opts[L]] + [v for k, v in opts.items() if k != L], e=e))
dst = os.path.join(os.environ.get('ARCADE_WORK', os.getcwd()), 'src', 'teacher_all.json'); os.makedirs(os.path.dirname(dst), exist_ok=True)
prev = json.load(open(dst)) if os.path.exists(dst) else []
json.dump(prev + out, open(dst, 'w'), ensure_ascii=False, indent=0)
print(len(out), 'questions →', dst)
