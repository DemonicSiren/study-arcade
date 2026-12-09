# read_ext: reading, listening, language and big-picture tools; save and annotate

Module: `skills/study-arcade/references/build-kit/read_ext.py`. Test: `tests/test_read.py`.

## Features
- `syllables` (visual) 🔤 Syllables & word parts: glossary pop-up, 🔎 Look up and 🔤 Terms entries show `syl` (e.g. pye·lo·ne·FRY·tis), the `parts` breakdown and a 🔊 that says the term at rate 0.8.
- `gradient` (visual) 🌈 Line color guide: BeeLine-style. Words in open note sections and question stems fade into a color, and the direction alternates from line to line. Lines are measured with Range.getClientRects, re-measured on resize (debounced), tables are skipped, and turning it off unwraps every span. Colors are CSS variables with light and colorblind versions.
- `declutter` (visual) 🧹 Declutter: CSS only. Hides extra chips (keeps the chapter chip), header stats, `.pic` borders, guide bylines and unit topic lines, and uses one plain panel color.
- `mask` (visual, choice: off / 1 line / 3 lines) 🎭 Reading mask: a fixed see-through window (box-shadow 0 0 0 100vmax) that follows the pointer or a finger and dims everything else. Removed from the page when off.
- `describe` (visual) 🖼️ Picture descriptions: shows `.pic[data-desc]` text under each 🖼️ box, with a 🔊.
- `follow` (audio) ✨ Follow along: 🔊 read-aloud highlights each word (onboundary charIndex) inside its sentence. Where a voice sends no word boundaries, the sentence highlight from onstart is the fallback. Word spans are removed on end or cancel.
- `replay` (audio, choice: off / 0.5 s / 1 s) ⏸️ Sentence pauses & replay: read-aloud is queued one utterance per sentence with the chosen gap, and a ⟲ button next to each 🔊 repeats the last sentence spoken.
- `transcripts` (audio) 📄 Video key points: a collapsible key-points list at the end of note sections that have `vo`.
- `listen` (audio) 🎧 Listen mode: a 🎧 Listen button on each chapter heading in Study Notes reads every section in order. A top player shows "Now reading", with play/pause, skip and stop. It uses follow and replay when they are on.
- `onepage` (focus) 🃏 One card at a time: Nurse Challenge topics, NCLEX topics, Trap Sheet cards and Memory Hacks show one card with ← / → buttons and an "N / M" counter. It respects the search box filter.
- `pretest` (memory) 🎲 Guess first: when a student taps open a note section, 3 questions on that section's topic come first (q.topic matched to the note title, filled from the same chapter). Answers show after each guess, no score/XP/Weak Spots are saved, then the section opens. "Skip, just read" is always there. On by default when the profile has `learner.adhd_friendly` (set once per device).
- `whyprompt` (memory) 🤔 Why? prompts: a tap-to-reveal "🤔 Why?" under each fact from `why`. If the fact text isn't found in the note, it goes in a "Why is that?" box at the end of the section.
- `preview` (language) 📖 Words to know: a box at the top of each note section lists `words` and their plain meanings.
- `simpler` (language) 🗣️ Say it simpler: a button on each note section swaps in `simple` and toggles back. On questions it swaps the stem for `qs`, in Learn-mode quizzes only. It never appears in Exam mode, the Mock Exam or the Real Exam Mix.
- `bigpicture` (structure) 🎯 The point first: a highlighted "🎯 The point:" line from `big` at the top of each section.
- `mustknow` (structure) ✅ Must-know only: hides `.nice` details in notes. A chip shows "+N extra details hidden" and tapping it shows them for that section.
- `patterns` (structure) 🔁 Rule cards: "If you see X → think Y" cards from `rules` at the end of each section. 💡 Memory Hacks also gets an "All hacks / 🔁 Rule cards (N)" filter.
- `talkthru` (structure) 💬 Diagrams in words: "💬 In words:" lines from `talk`, in order, under each table, `.pic` box and arrow flow (A → B → C).
- `mindmap` (structure) 🗺️ Mind maps: a 🗺️ Map button on each chapter heading that has `CX[c].map`. It draws an SVG tree with tap-to-expand branches (keyboard Enter/Space works too), and tapping a leaf opens and jumps to its note section. The tree runs left-to-right on wide screens and top-down on phones, and is redrawn on resize.
- `sources` (structure) 📍 Show sources: `data-src` values become small chips ("Slide 14", "Teacher Q 7", "Lecture 2 · 12:40").
- Save and annotate (always on, not a tool): a "☆ Save" button at the top of every open note section (an aria-hidden ☆ mirror in the section title also saves on tap; there are no buttons inside `<summary>`, which avoids axe nested-interactive), plus ☆ in each quiz question's header row. A "⭐ Saved only" filter sits on Study Notes, and a "⭐ My saved" Game Plan card lists saved sections (jump or remove) and has "▶ Quiz my saved questions". 📝 My note per section opens an in-page editor, and the note shows under the section title.
- Home-language glossary (always on when data exists): a term's `hl` shows under the English meaning in the pop-up, Look up and Terms, labelled with `learner.home_language` when set. It is hidden when there is no `hl`.

## Helper content fields used
- `NX["c:n"].big`: note, string.
- `NX.simple`: note, HTML string.
- `NX.words`: note, `[["term","plain meaning"],…]`.
- `NX.rules`: note, `["If you see … → think …",…]`.
- `NX.talk`: note, `["sentence",…]`, one per table / flow / 🖼️ box, in order.
- `NX.why`: note, `[["fact","why it's true"],…]`.
- `NX.vo`: note, `["key point",…]`.
- `.nice`: class inside note HTML.
- `.pic[data-desc]`: inside note HTML.
- `data-src`: on note bullets.
- `CX[c].map`: `{label, kids:[{label, note, kids}]}`, where a leaf's `note` (or its nearest ancestor's) is a note title.
- Question `qs` and `id`: `id` is the key for saved questions, with qkey(q) as the fallback.
- Glossary entry `syl`, `parts` and `hl`: read by read_ext from `<work>/terms/glossary.json`, `G*.json`, NA/NB/NP/SN.json, because terms_ext doesn't pass them into TERMS.
- Profile `learner.adhd_friendly` (pretest default) and `learner.home_language` (label for `hl`), both passed through `data(ctx)`.
- Storage: `ppxSaved` = `{notes:["c:n"], q:[id]}`. It is read-modify-write, so other keys such as `flash` are kept. `ppxNotes` = `{"c:n": "text"}`. Both sync as progress. `ppRdPretestInit` is a device-only flag.

## Changelog
- New Learning Tools: syllables, gradient, declutter, mask, describe (Reading & visual); follow, replay, transcripts, listen (Listening); onepage (Focus); pretest, whyprompt (Memory); preview, simpler (Language); bigpicture, mustknow, patterns, talkthru, mindmap, sources (Big picture & structure).
- 🎲 Guess first pretest before reading a note section (on by default for ADHD-friendly profiles).
- 🎧 Listen mode: a whole chapter read aloud like a podcast, with play/pause/skip.
- ☆ Save note sections and questions; a ⭐ My saved card on Game Plan; ⭐ Saved only filter in Study Notes; 📝 personal notes per section. Both sync with progress.
- Home-language glossary meanings (`hl`) in the term pop-up and Terms tab.

## Core changes needed
1. `terms_ext.py` drops `syl`, `parts` and `hl` when it builds TERMS. read_ext works around this by re-reading the glossary files in `data(ctx)`. A cleaner fix, in both the glossary.json loop and the G*.json loop of terms_ext.py, would be to add:
   `**({k: t[k] for k in ('syl', 'parts', 'hl') if t.get(k)})` to each `T.append({...})` dict (both loops).
2. Optional: so that `pretest` defaults on through the normal settings defaults instead of the one-time device flag, add this in `build_final.py` after `_tools = ...`:
   `if (PROFILE.get('learner') or {}).get('adhd_friendly'): _defs.setdefault('tools', {}).setdefault('pretest', True)`
   (Note: `_defs['tools']` is replaced wholesale by `learner.tools`, so the line must come after it.)
3. `tools_a11y_ext.py` autoread calls its private `say()`, so auto-read questions don't get the follow/replay behavior. Use `LTX.say` in the MutationObserver's auto-read line: `setTimeout(()=>LTX.say(qText(q.parentElement),null),250)`. Do the same in `decorate()`'s onclick handlers if you prefer that to read_ext's capture-phase click take-over.

## Not done
- Video rows: this build has no videos tab, so `vo` (which is a note field in NX) shows as a "📄 Video key points" list in the note section, not under a video row.
- ☆ on flashcards: the task asked for notes and questions only; flashcards belong to the agent that owns `ppxSaved.flash`.
- Auto-read questions (`autoread`) don't get follow/replay until core change 3 is made.
- The 🎲 pretest runs only when a student taps a section open (not for Open all, jumps or Listen mode), to avoid opening dozens of pretests at once.
- Follow-along on questions highlights the stem and option text, but the spoken "Option N." prefix has no on-page word.
