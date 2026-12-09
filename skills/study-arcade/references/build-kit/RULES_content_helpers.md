# {{ARCADE_NAME}}: content helper rules

This is a template. `make_rules.py` fills every `{{…}}` from `<WORK>/profile.json` and writes `<WORK>/RULES_content_helpers.md`. Give helpers the filled copy, never this one.

**Subject:** {{SUBJECT}}. **Exam:** {{EXAM}}.

Only these units and topics are on it:

{{UNIT_TABLE}}

## How this student learns
{{LEARNER}}

## Sources (read only what you need)
- Slide text: `<WORK>/src/chNN.txt`. Format: `--- S{n}` per slide, ` *HL*` after it if the student highlighted anything on that slide, `[HL]` before highlighted lines.
- Slide pictures: `<WORK>/simg/c{ch}_s{slide}_*.jpg|png`. LOOK at the ones on your topic slides with the Read tool and put their information in a 🖼️ box.
- The teacher's practice questions (with answers and rationales, correct option first): `<WORK>/src/teacher_all.json` (each has "id").
- Classmates' study guides: `<WORK>/guides/` (see your task).
- `<WORK>/fixlog.json`, if present: decisions on questions the student reported. Never write again a question whose id is logged `"remove"`; reuse the logged text for one logged `"fix"`; keep ids stable.
- Source priority when sources disagree: {{SOURCE_PRIORITY}}.

## Scope
1. {{SCOPE}} Use every slide that covers your topics, plus the teacher's questions about them. Put a ⭐ at the start of a note title whose slide(s) were highlighted.
2. Medications: {{DRUGS}}
3. Leave out: {{EXCLUDE}}.
4. Slide typo or contradiction, or slide vs teacher key conflict → ⚠️ line; the teacher's key wins. Slide vs classmate guide conflict → slides win, flag it.
5. Writing: short bullets, **bold** key words, comparison tables for look-alike topics, FIRST/priority cues, memory tricks.{{STYLE_NOTES}}
6. Where a teacher question adds a fact not on a slide → `<div class="tadd">🍎 <b>Teacher adds:</b> …</div>`.
7. Write your OWN questions (don't copy the teacher's; theirs are added separately). Styles: {{QUESTION_STYLES}}. Exactly {{OPTIONS}} distinct options, CORRECT FIRST, 1–2 sentence rationale. The correct option must NOT be the longest in more than {{LONGEST}} of items (check with python and rebalance).
8. Paraphrase everything from outside or classmate material.
9. Every question object gets a stable `"id"`: `<unit>-<bank>-<nn>` with bank `q` (questions), `ncx` (nclex), `cp`, `trap` (trapq), `gq` (guideq), e.g. `12-q-07`. The build fails on a missing or duplicate id.

## OUTPUT: one JSON file per unit, `<WORK>/out/S{c}.json`
```
{
 "c": 12,
 "notes": [ {"title":"⭐ Topic", "html":"<ul><li>…</li></ul>…", "big":"…", "simple":"…", "words":[["term","plain meaning"]], "rules":["If you see … → think …"], "talk":["…"], "why":[["fact","why it's true"]]} ],   // 6–12, slide order, grouped by topic
 "questions": [ {"id":"12-q-01","c":12,"topic":"…","q":"…","o":["correct","w","w","w"],"e":"…","qs":"…","think":["…"],"ew":["","why w1 is wrong","…","…"]} ],   // 35–45 recall + application
 "nclex": [ {"id":"12-ncx-01","c":12,"topic":"…","q":"A client with…","o":[…],"e":"…","risk":1} ],   // 12–15 client scenarios; 3 "which client is at greatest risk" with "risk":1
 "cp": [ {"id":"12-cp-01","c":12,"mode":"patho"|"clinical","topic":"…","q":"…","o":[…],"e":"…","tip":"5-word memory tip"} ],   // 12: 6 "patho" ({{CH_WHY}}) + 6 "clinical" ({{CH_SCEN}})
 "flashcards": [ [12,"front","back"] ],   // 20–30
 "hacks": [ "<b>Trick:</b> explanation" ],   // 5–8 mnemonics
 "flags": [ "⚠️ slide typo / contradiction" ],
 "traps": [ {"c":12,"topic":"…","trap":"what students get wrong","answer":"the right answer","why":"short reason citing slide/teacher key"} ],   // 4–6
 "trapq": [ {question objects like above, "id":"12-trap-01"} ],   // 4
 "cheat": "<h4>…</h4><ul><li>…</li></ul>",   // night-before one-screen cheat sheet (tags: h4 ul li b i table tr th td)
 "sort":  [ {"n":"A vs B","ch":12,"b":["A","B"],"i":[["clue",0],["clue",1], …]} ],   // 1–2 two-bucket sorts, 8–14 items each
 "slots": [ [12,"Memory hack with ___ blank","answer",["wrong","wrong","wrong"]] ],   // 4
 "tidy":  [ [12,"Process title",["step1","step2",…]] ],   // 2–3 ordered processes (3–7 steps)
 "teacher_keep": ["T12-24", …],   // ids of teacher questions on YOUR topics
 "guide": {"title":"…","authors":"names if shown","html":"…","flags":["⚠️ guide says X, slides say Y"]},   // null if no guide
 "guideq": [ {question objects, "id":"12-gq-01", "topic":"Student guide"} ],   // 8–10, only from guide content that AGREES with the slides
 "calc": [ … ], "labs": [ … ], "map": { … }   // optional, see below
}
```
Allowed note HTML: ul, li, b, i, br, table, tr, th, td, h4, span (class "rx", "rxc", "rxn", "rxp" or attribute data-lab), div (class "pic", "tadd", "warn" or "nice"). "topic" = the topic name, spelled the same everywhere.

## Extra fields for the Learning Tools (write them every time: students can switch a tool on later)
The page hides each tool quietly when its field is missing, so older arcades still work.

| Field | Where | Shape | Rules |
|---|---|---|---|
| big | each note | string | One sentence, ≤ 20 words: the main idea of the section. |
| simple | each note | HTML (same tags as html) | The section in plain words: sentences ≤ 12 words, everyday words first with the term in bold, same facts, nothing added or dropped. |
| words | each note | `[["term","plain meaning"]]` | 3–5 key terms of that section; meanings ≤ 10 words. |
| rules | each note | `["If you see … → think …"]` | 2–4 pattern rules, only from the course material. |
| talk | each note | `["sentence"]`, one per table, flow or 🖼️ box, in order | Full sentences that say what the visual shows. |
| why | each note | `[["fact","why it's true"]]` | 2–3 per note. |
| nice markup | inside note html | `<div class="nice">…</div>` or `<li class="nice">` | Wrap details that are true but unlikely to be tested. Never wrap ⭐ highlighted content or teacher-question facts. |
| desc | 🖼️ boxes | `<div class="pic" data-desc="…">` | One or two sentences describing what the slide image shows. |
| data-src | note bullets | `<li data-src="S14">`, `"T7"` (teacher Q), `"L2 12:40"` (lecture) | Where the fact came from. |
| qs | every question | string | The same stem in plain words, same meaning, keeping any NOT/EXCEPT/FIRST word. Options are not rewritten. |
| think | every question | `["step", …]` | 2–4 short reasoning steps that lead to the answer. |
| ew | every question | `["", "why option 2 is wrong", …]` (index matches o; correct = "") | One line per wrong option. |
| calc | unit level, only when the course has math | `[{"c":12,"q":"…","answer":2.5,"unit":"mL","steps":[{"text":"…","value":…,"unit":"…"}],"track":[["500 mg","1 tab"],["1 tab","250 mg"]]}]` | Every step shows its unit. `track` is the dimensional-analysis chain (numerator, denominator). Check the arithmetic with python. |
| labs | unit level | `[{"name":"Potassium","unit":"mEq/L","low":3.5,"high":5.0}]` | Ranges only from the course material; if none, leave it out. Mark values in note HTML as `<span data-lab="Potassium">6.2</span>`. |
| map | unit level | `{"label":"…","kids":[{"label":"…","note":"<note title>","kids":[…]}]}` | ≤ 3 levels deep; leaves link to note titles. |
| vo | each note, only with student-supplied video rows | `["key point"]` | 3–6 points, paraphrased, never transcribed. |
{{EXTRA_FIELDS}}

## Validate with python before finishing
Valid JSON; every question has an id and {{OPTIONS}} distinct options; counts in range; longest-correct ≤ {{LONGEST}}; every `qs` keeps the NOT/EXCEPT/FIRST words of its stem; `calc` answers recompute; `ew` has one entry per option with "" for the correct one.{{DRUG_CHECK}} Final reply: just counts + flags + any problems (≤ 10 lines).

## Classmate guide ("guide" field)
Render the classmate's guide for your unit as clean, readable HTML **in their own words** (it's their work; fix only obvious typos, don't rewrite). Keep their structure (headings, tables). Allowed tags: h4, p, ul, ol, li, b, i, br, table, tr, th, td, img. For a picture in a .docx guide use `<img src="IMG:/abs/path/to/file">` (the builder embeds it). Put the guide authors in "authors" if shown. Add "flags" where the guide conflicts with the slides or teacher key, or covers something not on the exam. Do not add your own content to the guide html.
