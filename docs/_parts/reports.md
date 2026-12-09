# reports_ext: question reports, reset and backup, clear my data

## Features
- 🛠️ Report button on every engine quiz question (not during a running Mock Exam; in its results review). Sheet with 7 reason chips + note, then 📬 Send to Claude / 🙈 Hide it / ✏️ Fix it myself. Chips 🛠️ Reported and ✏️ edited by you.
- ✏️ Manual editor (stem, 4 options, correct radio, rationale; refuses empty/duplicate options and anything but one correct). Restore original. Hides and edits apply to every pool, Weak Spots, Real Exam Mix and Mock pool; synced in ppxQfix.
- ⚙️ Settings → 🛠️ Question reports: list with Restore / Un-hide / Edit; 📋 STUDYFIX- fix code; ⬇️ .json.
- RESOLVED (from fixlog.json) applied on load with a one-time summary toast.
- ⚙️ Settings → 🧹 Reset and backup: pick what to reset; full progress backup .json and restore.
- ⚙️ Settings → 🗑️ Clear my data: two-tap delete from device and account.

## Data shapes
- ppxQfix: {v:2, r:{<key>:{id,key,status:"open"|"hidden"|"edited"|"resolved",hide,reasons[],note,snap:{q,o[correct first],e,c,topic,t},edit|null,created,updated,resolved|null}}}
- STUDYFIX- code / .json: {"version":2,"kind":"studyfix","subject","built","made","reports":[…open, hidden, edited…]}
- Backup: {"kind":"study-arcade-backup","version":2,"subject","made","keys":{k:string}}
- window.__qfix = {hidden, apply, key, refresh, data}; window.__qpools lets add-ons register extra question arrays.

## fixlog.json format
Keyed by question id. action required (fix | remove | keep | ask); why shown to the student; date ISO. For fix, any of q, o (4 options, correct first), e, qs, think, ew, topic.

## Not done
- Two-device sync of hides untested (relies on ppx* sync).
- Clear my data removes all pp* keys on the origin (key names are not per-arcade).
