# Starter running glossary (`glossary.json`)

- **3,227 terms** covering pathophysiology Ch 1, 2, 4–18, 20, 21, 23, 24, plus 🩺 Acronyms (A), 🩺 Nursing basics (B) and 🩺 Body positions (P). 303 terms marked `s:1` were added from SimpleNursing study guides (paraphrased) and show a small "SN" tag.
- **Format:** `{"cats":{id:name}, "new":{"label","date","cats":[...],"terms":[...]}, "terms":[{c, t, d, a?, s?}]}`, where `c` is a chapter number or A/B/P, `t` the term, `d` a 1–2 sentence plain-English definition (only `<b>` HTML), `a` an abbreviation (several are separated by `/`), and `s:1` means from SimpleNursing.
- **Use:** copy it to `<work>/terms/glossary.json`; `terms_ext.py` loads it first, then adds any chapter files (`G{ch}.json`, `NA/NB/NP.json`, `SN.json`) on top without duplicates. `T{c}.json` files (final-exam-only lists) set the 🎓 "On the final" flag.
- **🆕 New-terms rule:** put each new batch's categories or terms in `terms/NEW.json` (`{"label","date","cats":[...],"terms":[...]}`). Only that batch shows 🆕; the previous batch just stays in its chapters. Terms looked up on request (e.g. SimpleNursing) never go in 🆕.
- **Course specifics:** chapter numbers follow one pathophysiology course's chapter order; slide-vs-teacher-key choices (e.g. the post-strep GN triad) follow one class's answer key. If a new student's slides or key differ, the slides and key win, so edit the definition.
- **After any change:** save the updated master as `glossary.json` inside the student's private arcade artifact, so the next arcade can carry it forward.
