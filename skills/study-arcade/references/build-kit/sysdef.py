"""Units (chapters/systems) and the exam blueprint, read from <work>/profile.json.

profile.json → "units": [
  {"id": 12, "name": "❤️ Cardiac", "topics": "CAD · Angina / MI · Heart failure", "source": "Ch 12", "questions": 10, "color": "#ef5350"},
  ...]
and optionally "exam": {"total": 100}.
- id: number used in helper output files (out/S{id}.json) and question "c" fields.
- If "units" is missing, units are discovered from out/S*.json and the exam total is split evenly.
"""
import json, os, glob, re
WORK = os.environ.get('ARCADE_WORK', os.getcwd())
_pp = os.path.join(WORK, 'profile.json')
PROFILE = json.load(open(_pp)) if os.path.exists(_pp) else {}
_units = PROFILE.get('units') or []
if not _units:
    ids = sorted({int(m.group(1)) for f in glob.glob(os.path.join(WORK, 'out', 'S*.json'))
                  for m in [re.search(r'S(\d+)\.json$', f)] if m})
    _units = [{"id": i, "name": f"Unit {i}"} for i in ids]
_total = int(((PROFILE.get('exam') or {}).get('total')) or 100)
PALETTE = ["#ef5350", "#4fc3f7;color:#222", "#aed581;color:#222", "#b48cff", "#ffb74d;color:#222", "#4dd0e1;color:#222",
           "#fff176;color:#222", "#a1887f", "#90a4ae;color:#222", "#f48fb1;color:#222", "#e57373;color:#222", "#81c784;color:#222"]
ORDER = [int(u["id"]) for u in _units]
CHN = {int(u["id"]): u.get("name") or f"Unit {u['id']}" for u in _units}
DIS = {int(u["id"]): u.get("topics", "") for u in _units}
SRCCH = {int(u["id"]): u.get("source", "") for u in _units}
COL = {int(u["id"]): u.get("color") or PALETTE[i % len(PALETTE)] for i, u in enumerate(_units)}
EXQ = {int(u["id"]): int(u["questions"]) for u in _units if u.get("questions")}
if ORDER and len(EXQ) < len(ORDER):            # split whatever is left evenly
    left = [c for c in ORDER if c not in EXQ]; rest = max(0, _total - sum(EXQ.values()))
    for k, c in enumerate(left): EXQ[c] = rest // len(left) + (1 if k < rest % len(left) else 0)
TOTAL = sum(EXQ.values())
