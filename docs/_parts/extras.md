# extras_ext.py (+ timeline.js)

## Features
- `vistimer` · time · Visual timer: an SVG pie that shrinks (stroke-dasharray) replaces the digits of the quiz timer (#tmr), the Mock Exam timer (#mTmr), the toolbar focus timer and the floating focus bubble (#ftimer); each pie has an aria-label with minutes left; Hide the clock hides the pies too.
- `noise` · sensory · Focus sounds: choice Off / Brown / White / Rain, made with Web Audio (looping 2 s buffer; rain = white noise through a band-pass with random amplitude), gain 0.15 × a volume slider shown in the tool row; starts only after a tap, Mute sounds stops it, off by default.
- `slowgames` · motor · Slow games: Organ Blaster never speeds up past its starting speed, and Who's at Risk's shrinking timer bar stops and is hidden.
- `buddy` · focus · Study buddy: opt-in "👥 N others studying now" chip in the header; uses room presence when the page has the `room` capability, otherwise a shared `presence/<user id>` db doc written every 60 s while the tab is visible (count of docs from the last 3 min); hides itself when neither is available or a shared write fails. Count only, never names.
- One-tap bundles · Learning Tools card · Buttons at the top of 🧰 Learning Tools ("Reading is tiring", "I lose focus", "Tests make me anxious", "Math is hard", "Words trip me up", "Writing is hard", "Big picture is hard") turn on that need's recommended tools (only tools present in this arcade), with an Undo toast.
- Try it · Learning Tools card · A "👀 Try it" button on every tool row turns the tool on for 20 s with a sample paragraph and question in the card, then turns it back off; trials are never saved.
- Weekly check-in · Learning Tools · Once a week (only if any tool is on) a toast asks "Which tools helped this week?" with the tools that are on as chips; answers save in settings (`xCheck`); a tool not picked two check-ins in a row gets a "Turn off X" suggestion button. Nothing is ever turned off automatically.
- Adaptive study plan · 🎯 Game Plan timeline · In the last 5 days before the exam, the reading block of a unit you have mastered (8+ answers, 80%+ right, at most 1 weak spot) becomes a 🎯 Weak Spots drill on your weakest topics, with a "🔄 Swapped in" note. Ticked blocks never change.
- Teacher pattern report · 🎯 Game Plan · With 5+ teacher questions, a "🍎 How your teacher asks" card shows the topics they ask most (matched to the arcade's topics), question styles (priority / why-mechanism / recall) and wording tricks (NOT/EXCEPT/LEAST, "needs further teaching", select all, "most likely / best", absolute words), with tips. A switch (on by default) leans the 🎯 Real Exam Mix toward those topics and the top style while keeping the exam's unit split.
- After-exam debrief · 🎯 Game Plan · After the exam date, a card asks which topics and question styles showed up, what felt unprepared and (optionally) the score; saved in `ppxDebrief` (syncs with progress) and copyable as a `STUDYDEBRIEF-` code (base64 JSON) for Claude to weight the next arcade.
- Quiz battle · 🎯 Game Plan · Room code + first name; everyone in the room gets the same 12 questions (seeded from the code) on a shared 20 s clock started by the host, with a live scoreboard. Never touches Weak Spots, XP or stats. Only shown when the page can use the `room` capability.
- Exam countdown chip · header · "🗓️ N days" from the Game Plan exam date; tap to open Game Plan; hidden by Hide points & streaks or by its own switch in ✨ More settings.
- Shortcut help · everywhere · Press ? (or ⌨️ in ✨ More settings) for the keyboard shortcuts of the current tab; Esc closes.
- Search all tabs · 🔎 Look up · "🌐 Search all tabs" lists matches grouped by tab (notes, questions, flashcards, memory hacks, traps, cheat sheet, terms); each result jumps to its spot (opens the note, starts a one-question quiz, filters the flashcard pile, opens the term).
- Session summary · everywhere · After 20 idle minutes (and on the next visit after leaving a session with 5+ answers) a card shows minutes, questions answered, accuracy, new weak spots and one suggested next step with a button.
- Match my device · ✨ More settings · Follows prefers-color-scheme, switching between a chosen light and dark theme (picking a theme while it's on sets that slot).
- Sound volume + soft chime · ✨ More settings · Volume slider for beeps and timer sounds (on top of Mute) and a soft three-note chime instead of the beep; wraps `beep`.
- Study streak + forgiveness · 🎯 Game Plan / ✨ More settings · A "🔥 N-day study streak" card (days with at least one answer); one missed day a week is forgiven (switch), and kind wording ("Welcome back!") replaces "Streak lost" (switch). Hidden by Hide points & streaks.
- My tabs · ✨ More settings · Reorder tabs with ↑/↓, hide/show tabs (⚙️ Settings can't be hidden), choose the start tab, "↺ Show all tabs" reset. Stored in settings (`xTabs`), separate from profile.tabs.

## Helper content fields used
- none new. Teacher questions: `Q` items with `t == 1` (from `teacher_keep`); topics are matched against other questions' `topic` in the same unit.
- Progress keys (sync automatically): `ppxChStats` `{unit: [right, answered]}`, `ppxDays` `["YYYY-MM-DD", …]`, `ppxStreakSeen`, `ppxDebrief` `{v, subject, exam, topics[], styles[], unprepared, score, saved}`.
- Device-only: `ppSessLastFinal` (last session summary).
- Settings keys in `__hl.ST`: `xTabs {order[], hide[], start}`, `xAuto {on, light, dark}`, `xVol`, `xChime`, `xForgive`, `xNoShame`, `xCountOn`, `xNoiseVol`, `xCheck {t, miss{}, last[]}`, `xTpw`.

## Changelog
- New Learning Tools: ⏱️ Visual timer, 🌿 Focus sounds (brown/white/rain), ✋ Slow games, 🎯 Study buddy.
- One-tap tool bundles and a 20-second "Try it" on every tool; weekly "Which tools helped?" check-in.
- Study plan adapts in the last 5 days: mastered units' reading blocks become Weak Spots drills.
- Game Plan: 🍎 teacher pattern report (weights the Real Exam Mix), 📝 after-exam debrief with a STUDYDEBRIEF- code, 🔥 study streak, ⚔️ quiz battle (needs live rooms).
- Exam countdown chip, keyboard shortcut help (?), 🌐 search all tabs, session summary.
- ✨ More settings: match my device theme, sound volume + soft chime, streak forgiveness and kind wording, My tabs (reorder, hide, start tab).

## Core changes needed
1. **settings_ext.py, cross-device sync of the new settings keys.** `adopt()` copies only `KEEP` keys from the account/settings code, so my keys save locally (and are uploaded in `pack()`) but are not pulled onto another device. Change:
   `const KEEP=["hl","off","style","hide","theme","cb","size","mine","rx","tools"];`
   to
   `const KEEP=["hl","off","style","hide","theme","cb","size","mine","rx","tools","xTabs","xAuto","xVol","xChime","xForgive","xNoShame","xCountOn","xNoiseVol","xCheck","xTpw"];`
2. **games_ext.py, slow games without runtime patching.** I patch `gBlast`/`gRisk` at runtime (toString + indirect eval; falls back to doing nothing if the text changes). Cleaner, in games_ext.py JS:
   - `speed=Math.min(3.2,speed+0.06);` → `speed=document.body.classList.contains("t-slowgames")?speed:Math.min(3.2,speed+0.06);`
   - `tl-=0.2;` → `tl-=document.body.classList.contains("t-slowgames")?0:0.2;`
   (then the patch in extras_ext.py becomes a no-op and can be deleted).
3. **Publishing (SKILL.md / customize.md).** Study buddy works best and Quiz battle only works with the `room` capability. Declare `capabilities: {db:{}, user:{}, room:{}}` (no event topics needed: everything uses presence). Without `room`, buddy falls back to a shared `presence` collection that only Contributors and up can write under the default `{db:{}}` rules (Viewers can't), so for most viewers it hides; to let every signed-in viewer write their own presence doc, declare `db:{rules:[{path:"presence",read:"view",write:"owner"},{path:"presence/{self}",write:"interact"}]}` — note this still requires Contributor level, so `room` is the real fix.
4. **reports_ext (optional).** The Real Exam Mix weighting re-picks questions per unit from `Q`. If reports_ext hides questions, expose `window.__qHidden=q=>bool` so the re-pick skips them (I already call it if present).
5. **learning-tools.md / SKILL.md docs:** add the four tools and the bundles (recommended lists I used: reading = easyfont, spacing, narrow, ruler, readbtn, rate=1, follow; focus = focusmode, onenote, spot, breaks=30, just5; anxiety = xtime=1.5, hideclock, gentle, breathe; math = calc, steps, formulas, rangebar; words = preview, simpler, keywords; writing = voice, spellok, wordbank; big picture = bigpicture, patterns, talkthru). Tell Claude to read a pasted `STUDYDEBRIEF-` code (base64 JSON) and weight the next arcade's topics and question styles toward it.

## Not done
- **Shared-db check result:** under `{db:{}, user:{}}` signed-in viewers can *read* shared docs, but only Contributors and up can *write* them; Viewers never can. So a db-only "studying now" count can't work for typical viewers. Buddy therefore uses `room` presence first (needs `room:{}` declared) and falls back to db, hiding itself when shared writes fail. Quiz battle is built only on `room` and its card is removed when `room` is unavailable — so with today's declaration both features stay hidden. Tested only against a stubbed room (single page with fake peers), not two real viewers.
- Timeline weighting toward teacher patterns: only the Real Exam Mix is weighted; the study timeline is adapted by mastery/weak spots, not teacher patterns.
- "Session summary when the student leaves" can't render after the page closes, so it is saved on leave (5+ answers) and shown at the start of the next visit instead.
- Mock Exam answers aren't counted in session stats/per-unit stats (the mock doesn't go through `answer()`).
- Match my device switches the theme in memory; the choice is saved with the next settings save, which may also upload the device's current theme to the account (other devices re-evaluate on load when they also have it on).
