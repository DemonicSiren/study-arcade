# srs: flashcards + free recall (srs_ext.py, write_ext.py)

## Features
- `spaced` · memory · Spaced flashcards: uses Leitner boxes (intervals 0, 1, 3, 7, 14 days). ✅ Got it moves a card up one box and 🔁 Again puts it back in box 0. The deck deals cards that are due first (oldest due first), then new cards. Cards that aren't due yet are held back, and an "All caught up" screen offers "Study them anyway". The tab shows "📅 N due today · M new". The data is stored in `ppxSrs`, so it syncs. Switching it off brings back the old deck right away.
- `spaced` + `daily` · When both are on, 📅 Today's review shows "🃏 N flashcards due today" and an Open Flashcards button, which deals the due cards from all chapters.
- `audiocards` · audio · 🎧 Listen-only flashcards: adds a 🎧 Listen button on Flashcards. It reads the front aloud. The student says the answer, then taps or presses Space to flip and hear the back. If the browser has no speechSynthesis, the button stays hidden and a toast shows once. With Mute sounds on, nothing is spoken.
- (always on) Swipe flashcards: on touch screens, swipe right = got it, swipe left = again, tap = flip. A colored ring plus a "✅ Got it" / "🔁 Again" label shows the result (blue and orange in colorblind mode). Calm mode keeps the card still. Bigger buttons raises the swipe distance from 60 px to 100 px.
- (always on) ☆ Save / ⭐ Saved only: saves the current card to `ppxSaved.flash` (a read-modify-write that leaves `notes` and `q` alone). ⭐ Saved only filters the pile to saved cards.
- (always on) ⬇️ Export cards: downloads `flashcards[-chN].csv` for the current chapter, or for saved cards only when that filter is on. Columns are front, back and chapter tag (`Ch12_Cardiovascular`). It is plain text, every field is quoted, `""` escapes quotes, it uses CRLF line endings and a UTF-8 BOM for Excel, and there is no header row. Download is a Blob link.
- (always on) ✍️ Type it: a Flashcards mode with a typing box under the card. Check & flip grades the answer and flips the card. Backs of 4 words or fewer are graded right/wrong (spelling-forgiving when spellok is on). Longer backs are graded by key words: "You got 5 of 8 key words. Missed: …".
- `braindump` · memory · 🧠 Brain dump: a button at the end of every note section opens a box ("Type or say everything you remember about …"). Check lists the section's bold terms and the glossary terms that appear in it but not in what was typed. It uses plain word matching (lowercase, punctuation ignored), and is fuzzy when spellok is on.
- `spellok` · writing · Forgive spelling: every typing box accepts a Damerau–Levenshtein distance of ≤1 for words up to 6 letters and ≤2 for longer words, after lowercasing, and shows "✅ Right! Spelled: X". Numbers and words of 1–3 letters must be exact, so mg ≠ mcg and 250 ≠ 350.
- `voice` · writing · 🎤 Speak your answer: puts a mic button on every typing box (SpeechRecognition / webkitSpeechRecognition, using the language from `<html lang>`). If the browser can't do speech-to-text, the button is hidden and a toast shows once.
- `predict` · writing · Word suggestions: up to 5 glossary terms that start with the word being typed show as tappable chips (same chapter first).
- `wordbank` · writing · Word-bank answers: shows tappable chips with the target's words plus 4–6 distractors. Distractors come from glossary terms of the same chapter, then other chapters, then a built-in fallback list. There is a ⌫ chip to remove the last word. In Brain dump the bank is the section's key terms.
- Shared component: `window.__typed = typedAnswer(target, opts)` returns a `.ta-box` element. Options are `{multi, placeholder, label, checkLabel, chapter, bank, grade(v), onCheck(r,v)}`. `el.__ta.check()` / `.decorate()` are available. Pure helpers: `window.__spellok(typed, target)`, `window.__grade`, `window.__dl`. For srs: `window.__srs.{key, stats, day, load}` and `window.__srsCsv(list)`.

## Helper content fields used
- None new. Uses the existing `F` flashcards `[chapter, front, back]`, `TERMS` (`t`, `c`) and note `<b>`/`<strong>` text. Brain dump skips bold labels ending in ":" (e.g. "Teacher adds:") and the `b.wb` spans from Bold word starts. With an empty glossary, Brain dump uses bold terms only, and Word bank falls back to a built-in list.
- Card key: `"<chapter>|<plain front, first 90 chars>"`, used in `ppxSrs` and `ppxSaved.flash`.
- Storage: `ppxSrs = {cardKey: {box: 0-4, due: "YYYY-MM-DD"}}` (local date) and `ppxSaved = {flash: [cardKey], notes: [...], q: [...]}`.

## Changelog
- Spaced flashcards (Leitner boxes 1/3/7/14 days) with "N due today" on Flashcards and in 📅 Today's review; progress syncs.
- 🎧 Listen-only flashcards, swipe gestures on phones, ☆ Save + ⭐ Saved only filter, ⬇️ Export cards to CSV for Anki/Quizlet.
- New free-recall input: ✍️ Type it on Flashcards and 🧠 Brain dump in Study Notes.
- New ✍️ Writing & typing tools: Forgive spelling, 🎤 Speak your answer, Word suggestions, Word-bank answers.

## Core changes needed
- None required; everything works through wrappers. Two notes for the core owners:
  - `engine_base.html` binds `$("flashGot").onclick=got` (and the same for again/flip/card) to the function itself, so later wraps are skipped for taps. srs_ext and write_ext re-bind these as `()=>got()`, etc. Making that change in the engine would protect future add-ons:
    `$("flashCard").onclick=()=>flip(); $("flashFlip").onclick=()=>flip(); $("flashGot").onclick=()=>got(); $("flashAgain").onclick=()=>again();`
    and in tools_ext.py: `$("flashGot").onclick=()=>got();`
  - tools_a11y_ext.py "🔊 Read this" clones the note and removes `summary,.rdb,button`. Adding `.bd-wrap` to that selector would stop it reading Brain dump result text aloud: `c.querySelectorAll("summary,.rdb,button,.bd-wrap")`.

## Not done
- Today's review shows the count of due flashcards and an Open Flashcards button. It does not mix weak questions linked to due cards into the quiz, because flashcards have no link to question ids.
- The export has no header row, so it imports cleanly into Anki/Quizlet. In Anki the student maps field 3 to Tags. Quizlet import ignores the tag column.
- The "☆" mark was chosen to match the other agents' note/question saves. The button reads "☆ Save", which becomes "⭐ Saved" once the card is saved.
- The Saved list has no Game Plan card here; that is up to the agent doing ☆ on notes/questions, which can read `ppxSaved.flash`.
