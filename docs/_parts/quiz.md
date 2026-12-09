# quiz_ext: quiz tools, resume, quiz defaults, Next Gen NCLEX items

Module: `skills/study-arcade/references/build-kit/quiz_ext.py`. Test: `tests/test_quiz.py`.

## Features
- `confidence` · memory · 😎 Confidence check: before the options unlock, the student taps 😬 Guessing / 🤔 Kind of sure / 😎 Sure. A miss after 😎 needs 3 right in a row to leave Weak Spots (not 2), and the results screen lists "Confident but wrong" on its own. Learn mode only.
- `mistakes` · memory · 🧩 My mistake patterns: a card on Weak Spots that sorts current misses into negative wording (NOT/EXCEPT/LEAST in the stem), priority (`cp:"clinical"` or `risk`), traps (`trap`) and math, with a Drill button for each.
- `mathspiral` · memory · 🧮 A little math every day: mixes 2 math problems from the chapters' `calc` into every Sprint and Today's review, as 4-option questions built from the answer (distractors ×2, ÷2, ×10 and so on). The Sprint clock pauses while a math problem is on screen. Does nothing when there is no `calc`.
- `just5` · focus · ▶ Just 5: a floating ▶ 5 button (right side, bottom 186 px; 166 px on phones; hidden while answering) that starts 5 questions with Weak Spots first, 5 minutes (extra time still applies), kind `just5`. At the end a toast offers "▶ 5 more".
- `undo` · motor · ↩ Undo a tap: Learn mode only. For 3 s after an answer, an Undo toast clears the pick and reverses XP, streak, Weak Spots and the right-twice count, then re-shows the question.
- `keywords` · language · 🔑 Mark key words: wraps NOT, EXCEPT, LEAST, FIRST, BEST, MOST, PRIORITY, INITIAL, IMMEDIATE, ALWAYS, NEVER (whole words, any case) in `.q` text in `<mark class="kw">`, including the Mock Exam. Turning it off unwraps them.
- `twochoice` · language · ✌️ Two choices: Learn mode only. Hides two wrong options (keeps the correct one and one random wrong one) with a "👀 Show all 4" button. All four come back after answering.
- `thinkaloud` · structure · 🧭 How to think it through: after answering in Learn mode, adds the question's `think` steps as a numbered list under the rationale.
- Why each wrong answer is wrong (always on, not a tool): when a question has `ew`, answering in Learn mode shows why the picked wrong option is wrong, with the other wrong options behind "See all". If the student was right, "See why the others are wrong" is offered. Results reviews (quiz and Mock Exam) add the line for the picked option too.
- 🔀 Mix look-alikes (Sprint option): a Sprint chip that builds a 10-question Sprint from the Laundry Sort pairs (`sort[].b`): questions whose `topic` matches each bucket, alternating A, B, A, B. Shown only when at least one pair has questions on both sides.
- Resume an unfinished quiz: quiz state is saved after every answer (and when the tab is hidden) in `ppxQuizResume`. After a reload, the quiz's area shows "↩ Continue your N-question quiz (Q k)" or "Start over", plus a toast with a "Go to it" button. The Mock Exam does the same with `ppxMockResume`; its timer only counts while the exam is open.
- ⚙️ Quiz defaults (Settings card): Practice Exam length (Real Exam Mix / 10 / 25 / 50 / All), Learn or Exam mode, rationale right away or at the end, auto-advance after a correct answer (off / 1 s / 2 s), and "Don't repeat questions I got right twice" (Sprints, Practice Exams, topic quizzes, ▶ 5; never Weak Spots, the Real Exam Mix or the Mock Exam). Stored in `__hl.ST.quiz`.
- 🧘 Mock Exam options (same card): question count (Blueprint / 30 / 60 / 100, scaled from the blueprint split) and "Weight by my weak topics", labeled not exam-like. A note under the Mock Exam setup shows what is active.
- Next Gen NCLEX item types: questions with `type` of `sata`, `order`, `matrix`, `cloze` or `highlight` get their own renderer with a Submit button and partial-credit scoring (+1 per right choice, −1 per wrong pick for sata and highlight; per row, position or blank for the others). Full credit counts as right for score, XP and Weak Spots. Single-answer questions are not changed. Typed questions are kept out of the Mock Exam (its renderer only knows 4 options) and the look-alike Sprint.
- Fix (side effect): starting a quiz in one tab clears a quiz or results page left open in another tab. The engine finds `#opts`, `#quitBtn` and `#again` by id, so a stale copy used to grab the new quiz's buttons.

## Helper content fields used
- `ew` · every question object · `["", "why option 1 is wrong", "why option 2 is wrong", "why option 3 is wrong"]`, parallel to `o` (index 0 is the correct answer, left empty).
- `think` · every question object · `["step", …]`, 2–4 short reasoning steps.
- `calc` · chapter level (`CX[c].calc`) · `[{q, answer, unit, steps:[{text, value, unit}]}]` (used by mathspiral).
- `sort` · chapter level · `[{n, b:[bucketA, bucketB], i:[…]}]`. The bucket names should match question `topic`s for 🔀 Mix look-alikes.
- `topic`, `cp`, `risk`, `trap` · question objects · used by the mistake-pattern tags.
- Next Gen items (`questions` or `nclex` banks; they need an `id` like every question; no `o` needed, the page makes a one-line answer summary for the results review):
  - `{"id":"12-q-91","type":"sata","topic":"…","q":"Which findings … Select all that apply.","choices":["…","…","…","…","…"],"a":[0,2,4],"e":"…","think":[…]}`: 3–6 choices, `a` = indexes of every correct choice.
  - `{"type":"order","q":"Put the actions in order.","items":["first","second","third","fourth"],"e":"…"}`: `items` are written in the correct order; the page shuffles them.
  - `{"type":"matrix","q":"For each finding, mark …","rows":["Crackles","JVD"],"cols":["Left HF","Right HF"],"a":[0,1],"e":"…"}`: `a[r]` = the correct column for row r.
  - `{"type":"cloze","stem":"Complete the sentence.","q":"The nurse should first {1} and then {2}.","blanks":[["give oxygen","walk the client"],["get an ECG","send home"]],"a":[0,0],"e":"…"}`: `{n}` placeholders are 1-based; `a[n-1]` = index of the right option in `blanks[n-1]`.
  - `{"type":"highlight","q":"Highlight the findings that need follow-up.","parts":["Client is 58.","Pain 8/10 at rest.","BP 82/50."],"a":[1,2],"e":"…"}`: `parts` are the passage split into tappable phrases; `a` = indexes to highlight.
  - Bow-tie and unfolding case studies are not supported yet.

## Changelog
- New Learning Tools: 😎 Confidence check, 🧩 My mistake patterns, 🧮 A little math every day (memory); ▶ Just 5 (focus); ↩ Undo a tap (motor); 🔑 Mark key words, ✌️ Two choices (language); 🧭 How to think it through (structure). Learn-mode helpers never act in Exam mode, the Real Exam Mix or the Mock Exam.
- After answering, the rationale explains why the option you picked is wrong (helper field `ew`), with the rest behind "See all".
- Sprint: 🔀 Mix look-alikes alternates between topics that are easy to confuse.
- Unfinished quizzes and Mock Exams can be continued after a reload; the Mock Exam timer pauses while you're away.
- New ⚙️ Quiz defaults card: default Practice Exam length and mode, rationale now or at the end, auto-advance, don't repeat questions you got right twice, and Mock Exam options (30/60/100 questions, weight by weak topics).
- Next Gen NCLEX item types: select all that apply, ordered response, matrix/grid, drop-down cloze and highlight, with partial-credit scoring.
- Fixed: a quiz left open in one tab no longer steals the buttons of a new quiz started in another tab.

## Core changes needed
- `build_final.py`: `ok4()` drops typed questions (no 4-option `o`), so quiz_ext re-reads `out/S*.json` in `data(ctx)` and pushes them into `Q` / `NCX` at page load (fixlog `remove`/`fix` honored there). Cleaner fix, if wanted: `def ok4(q): return q.get('type') in ('sata','order','matrix','cloze','highlight') or (len(q.get('o', [])) == 4 and len(set(q['o'])) == 4)`, then drop `data()` from quiz_ext. The duplicate check `addq` keys on `q['q']`, which typed questions have, so nothing else changes. Note the build's "Everything (N)" and NCLEX counts do not include typed questions until then.
- `engine_base.html` `renderQ`/`answer`/`finish`: they look up `#opts`, `#fb`, `#nextBtn`, `#quitBtn`, `#again`, `#rematch` with `getElementById`, so a quiz left open in another tab captures the new quiz's buttons. quiz_ext works around it by clearing the old area when a quiz starts elsewhere. Proper fix: scope lookups to the area, e.g. in renderQ `const $a=s=>A.querySelector("#"+s);` and use `$a("opts")`, `$a("nextBtn")`, `$a("quitBtn")`, and in answer/finish `$(z.area).querySelector(...)`.
- `prep_ext.py` `mRender`: renders only 4-option questions, so typed questions are filtered out of `mPool()` by quiz_ext. If the Mock Exam should include NGN items, it needs a per-type renderer (the quiz_ext renderers could be shared).
- Docs: `learning-tools.md` / `features.md` need the 8 tools above, the Quiz defaults card, and the NGN JSON shapes in `RULES_content_helpers.md`.

## Not done
- Undo in games (Tidy Up and Laundry Sort): the spec's undo row also mentions games; those live in `games_ext.py`, which this task doesn't own. Only quiz answers can be undone.
- Undo for Next Gen items: their Submit isn't undoable (only single-answer questions).
- Bow-tie items and unfolding case studies (spec "More ideas" 1): not built; the five common NGN types are.
- Confidence is not asked on Next Gen items.
- The resume toast/banner for Today's review only works while the 📅 Today's review card exists (its area lives in that card).
