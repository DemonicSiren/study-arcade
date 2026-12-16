# Study Arcade: tab and feature specs

Nursing-specific items (Nurse Challenge, NCLEX/ATI, SimpleNursing, drug rules) apply when the profile enables them.

Reference for SKILL.md. The build kit implements all of these.

## Page structure (tabs)
- 🎯 Game Plan: exam blueprint + a dated, interactive **study timeline** counting down to the exam day the student gives. Built for ADHD: 3–5 blocks a day of ~25 min (read → quiz right after), one ⭐ "minimum-day" block per day, a warm-up win to start, 🎁 optional bonus blocks, the day before = teacher's questions + Real Exam Mix and stop early, exam morning = 15-min warm-up only, no new material. Each block has a checkbox (saved), a ▶ 25-min timer button and a Go → tab button; today's card glows; plus an ADHD tips card (move on breaks, phone away, body-doubling, sleep). Put the timeline at the top.
- 📖 Study Notes: one `<details class="note">` per slide topic, grouped by chapter with chips (`.ch14` etc.), 🍎 "Teacher adds" boxes where teacher Qs add facts, ⚠️ flags. Open/close-all buttons.
- Special quiz when asked (e.g. 🧠 Cranial Nerves: table + modes name↔number, function, sensory/motor/both, clinical).
- ⚡ Sprint (10 Q, 10-min timer; per chapter + special pools like 🍬 diabetes-only)
- 📝 Practice Exam: Real Exam Mix, 🍎 Teacher's questions (all, verbatim allowed since they're theirs), 25, All; Learn vs Exam mode
- 🃏 Flashcards (Space flip, → got it, ← again)
- 💡 Memory Hacks (mnemonics per chapter)
- 🩺 SimpleNursing: notes from the student's collection + SN study guides, labeled by chapter, chapter jump bar, ▶ SimpleNursing + ▶ YouTube buttons per section, SN quiz with chapter filter
- 🧩 SimpleNursing Quizzes: SN video-quiz questions filtered to scope, grouped Chapter → Topic, ▶ Full quiz + ⚡ Sprint per topic/chapter
- 🏥 NCLEX/ATI Quizzes: two separate sets — ✍️ written from slides & teacher Qs, 📚 filtered from test bank — plus a few 🎯 "who is at greatest risk" questions per chapter; chapter → topic → quiz/sprint
- 🎬 Videos: the student's SN collection videos (length, section timestamps, focus note, ▶ SimpleNursing + ▶ YouTube buttons, watched checkbox), all SN topic playlists by chapter, free YouTube videos by notes section. Videos can only be LINKED (artifact CSP blocks iframes/embeds; SN videos are paid/copyrighted — never download or re-host).
- 🎙️ Lecture Transcriptions: each recorded lecture's transcript, by chapter → section (`<details>`), every paragraph with its timestamp, a link to the student's transcript doc, and a note that slides win where the teacher misspoke.
- 🕹️ Games (8 games, chapter filter, XP + best score saved in localStorage):
  - 💥 Organ Blaster: flashcard fronts fall, tap/1–4 the right chapter, speeds up, combos, 3 lives.
  - 🧬 Punnett Square Lab: random AD / AR / X-linked recessive parents, guess the % (affected, carrier, son affected, daughter carrier), then the square fills in color-coded.
  - 🃏 Memory Match: 6 short term↔meaning pairs from the flashcards, timed.
  - 🐍 Snake or Sort: one clue at a time into 2–3 buckets (Crohn's vs UC, gastric vs duodenal, GN vs nephrotic, benign vs malignant, acute vs chronic, inheritance patterns, Down/Turner/Klinefelter…).
  - 🚨 Who's at Risk?: triage race over the risk/priority questions with a shrinking timer bar.
  - 🎰 Mnemonic Slots: spin reels, then fill the blank in a memory hack (random 3× jackpot).
  - 🧹 Tidy Up: a scrambled disease process (pathophysiology chain, stages, test timing), tap the steps back in order.
  - 🧺 Laundry Sort: all clues dumped on the floor at once, toss each into a basket, Check bounces wrong ones back.
  Write the sort sets, process chains and mnemonics ONLY from the student's notes/memory hacks (same content rules).
- 🤓 Patho for Dummy: a plain-English guide per chapter. Start with a "Start here" section, then one collapsible `<details class="dsec">` per section, with tables, mnemonics, priorities and a practice question with a hidden answer.
  - Use an outside guide (e.g. an AI chat the student shares) if the student has one; otherwise write it yourself from the slides + lecture only.
  - Add a ⚠️ banner: for the test, slides + answer key win; an outside guide may add drug names (the teacher may test classes), lab ranges and extras. Mark spots where the outside guide contradicts the teacher (e.g. NPO) "go with your teacher".
- 🩺 Nurse Challenge: the student's tests use two question styles a lot.
  - Modes: 🔍 **Pathophysiology Detective** (WHY / mechanism: cause → effect, watch ↑ vs ↓), 🩺 **Clinical Nurse Challenge** (short patient scenario → what is it / most concerning / FIRST action / greatest risk), and 🎯 Both.
  - Content: ~30 + 30 per big chapter, ~15 + 15 per 10-question chapter. Fields: `cp:"patho"|"clinical"`, plus a 🧠 tip appended to the rationale.
  - Pull an outside guide's own questions in this style from links the student shares. Keep exact duplicates of existing questions in this tab only (`tabOnly`) so Sprint/Practice don't repeat them.
  - Add the rest to the main bank, and add Sprint options 🔍 Patho Detective / 🩺 Clinical Nurse.
  - Prompt helpers with a shared CP_RULES.md (style + format + longest-correct ≤30%).
- 🎯 Weak Spots: wrap `answer()` so every miss in ANY quiz (and in the Mock Exam) is saved in localStorage by question text. A question graduates after 2 correct in a row. The nav button shows the count. Drill all or by chapter, and show the weakest topics.
- 🧘 Mock Exam: a custom engine, not startQuiz.
  - 60 questions by the blueprint split, no feedback until submit.
  - ← Back / Next →, 🚩 flag, a numbered navigator grid, and a submit confirmation done in the page (no confirm()).
  - Timer choice of 45/60/90/none, auto-submit at 0. Keys 1–4, ←/→, F.
  - Anxiety mode: a 1-minute box-breathing overlay (in 4 · hold 4 · out 4 · hold 4, skippable) at the start and at Q31.
  - Results: score, by chapter, weakest topics, full review. Misses go to Weak Spots; past mock scores are saved.
- ⚠️ Trap Sheet: every place slides / lecture / answer key / outside sources disagree or a slide has a typo, merged and ordered by test-likelihood. Each is a card (🪤 Trap → ✅ Pick → why).
  - Add a Trap Quiz where the tempting wrong answer is the trap (`trap:1`, also in the bank and in a Sprint ⚠️ Traps option).
  - Skip pure transcript mishearings no question could test.
- 🌙 Cheat Sheet: one printable page per chapter (~350–450 words: small h4s, tight bullets, 1–3 comparison tables, a 🧠 Mnemonics line, and "⚠️ Don't get tricked" with the top 3 traps).
  - Print buttons use print CSS (body.printing + .printme, white background, page breaks).
  - Tell the student's that if no print window opens, the student can open the page in its own tab to print.
- 🧠 Strategy hints: wrap `renderQ()` to add a "🧠 Strategy hint" button on clinical/priority questions (ABCs, unstable > stable, acute > chronic, assess first unless an emergency, cross out always/never) and on why-questions (follow the chain, check ↑/↓). Put a "How to attack a question" card in Nurse Challenge and Practice Exam.
- When the student asks "what else would help?", suggest the high-impact items first (weak spots, traps, mock exam), then ask which to build.
- **End-of-section quiz buttons:** at the bottom of each chapter/system in 📖 Study Notes, add a "Done reading X? Test it now" card with ⚡ Sprint (switches to the Sprint tab, selects that chapter, starts it) and 📝 Full quiz (switches to Practice Exam and runs `startQuiz` on all of that chapter's questions in Learn mode).
- ⌚ **Watch mode** (`watch_ext`): a full-screen overlay sized for an Apple Watch (162–205 CSS px wide). It is not a tab: it opens by itself when the screen is 260 px or narrower (switch in its Game Plan card), when the link ends in `#watch`, or from ⌚ Open Watch mode on the Game Plan. Top bar: ✕/‹, ⚙️ settings (showing the units picked) and ⭐ XP. One item per screen, buttons ≥ 44 px. Modes: ⚡ Quiz (from `Q`; the correct option is always `o[0]`, so options are shuffled; misses go to 🎯 Weak Spots), 🃏 Flashcards (from `F`: tap to flip, ✓ Got it / ↻ Missed), 🚑 Priority flash (one clinical `CPQ` question), 🔤 Acronym of the day (from `TERMS` entries with an abbreviation, same one all day), 🧪 Lab drill (a random value from a lab's range: ⬇ Low / Normal / ⬆ High, with the range and any note; labs from profile `watch.labs`, else the content's `labs`, else a built-in adult set), 🎰 Fill the blank (from `SLOTS`), 🎯 Weak spots, ⏱ 10-minute sprint (keeps running across modes, buzz + ☕ break screen at the end), 📅 exam countdown (exam date from Watch settings or the study timeline) with a daily goal of 2 rounds (1 on exam day), and 💤 idle nudge (10 minutes without a tap during a session; only while the page is open; never 22:00–08:00; switch in settings; End session stops it). ⚙️ settings (device-only, `arcadeWatchSet`): units, cards per round (5/10/15/20), large text, high contrast, idle nudge, exam date. 📤 My misses lists `arcadeKey` lines (questions: `qkey(q)`; cards: `<unit>|<front text>`), saved on the device in `arcadeWatchMiss`, with 📋 Copy. The Game Plan card's 📥 import box adds pasted keys to Weak Spots and due flashcards (`ppxSrs`); it also takes the native watch app's export. XP adds to the page XP. A short vibration on answers where the device supports it (off with 🌿 calm). Honors light themes, colorblind mode, gentle feedback, easy-read font, bigger buttons and read-aloud. The head gets `<meta name="disabled-adaptations" content="watch">`, so watchOS uses the real screen width instead of shrinking a 320 px layout. A web page can't send notifications; reminders come from calendar alerts, iPhone Shortcuts (`docs/watch/shortcuts.md`) or the native app (`watch-app/`). The arcade must be shared publicly for the watch to open it, because the watch can't sign in.
- 💊 **Med Cards** (`medcard_ext`, tab id `meds`, before 🔤 Terms): a running library of filled medication templates in the layout used for ATI-style review: 🏷️ category/class, 🎯 expected pharmacological action, 💡 therapeutic use, ⚠️ complications, 💉 administration, ⛔ contraindications/precautions, 🔀 interactions, 🩺 nursing interventions, 🗣️ client education, ✅ evaluation of effectiveness, plus a 🚨 high-alert/boxed-warning line. Type a drug or class: a drug name, prototype, brand name, suffix (-pril, -sartan, -olol, -dipine, -prazole, -statin, -xaban, -parin, -azepam, -cillin…) or a near spelling finds one of 29 built-in classes (written in plain words for the plugin, not copied from a book). The result opens on top and a card is saved under its category (❤️ Heart & blood pressure, 💧 Diuretics, 🩸 Blood & clotting, 🍬 Endocrine, 🩹 Pain & inflammation, 🍽️ GI, 🫁 Respiratory, 🧠 Mental health & neuro, 🦠 Anti-infectives, 💊 Other). Drugs in the notes become cards too: rx-marked names, built-in names and safe suffixes found in 📖 Notes, 📚 Guides, ⚠️ Traps, 🌙 Cheat Sheet and 💡 Hacks (tagged 📖 notes). Anything not built in: ✨ Ask Claude fills the template (needs the `sample` capability; the button hides without it); drugs from the notes wait in 📥 "needs filling" with a ✨ Fill all button (up to 40 at a time). Library like 🔤 Terms: category chips with counts, 🆕 (added in the last 3 days), a filter box, 🗑️ remove. 🙈 Practice hides every box until tapped; 📋 Copy as text; 🖨️ Print one card. Storage: `ppxMedLib` (cards) and `ppxMedAI` (Claude's templates), both synced. Build input: profile `meds.extra` and/or `<work>/meds/meds.json`, a list of entries in the built-in shape (`n`, `cat`, `p`, `k`, `s`, `alert`, `cls`, `act`, `use`, `comp`, `admin`, `contra`, `inter`, `nurse`, `edu`, `eval`); `"slides": true` entries start in the library. Paraphrase; check against the course's drug guide.
- 🎬 **Study Studio** (`studio_ext`, tab id `studio`, before 🔤 Terms), ideas from NotebookLM's Video/Audio Overviews. Sources: units of 📖 Notes (one chip per `h2.chh`) and 📥 My material (pasted text or a .txt/.md file such as a book chapter or the 🎙️ Lecture Companion notes; kept on the device in `arcStudioSrc`, never synced). Makes: 🎬 Video lesson (Claude writes 4–6 or 7–10 scenes: emoji, title, ≤4 bullets, narration; a 16:9 stage with bullets that build, captions, scene buttons, ⏮ ⏯ ⏭, ← → keys, speed 0.8–1.5, full screen, transcript), 🎧 Audio chat (Sam and Riley, two voices, transcript highlights the line being read), both with 🧠 check-yourself questions; ⚡ Quick lesson (no AI: one scene per note card or per heading of own material). Claude via `sample` (JSON, paraphrase rule in the prompt, source capped at 9k/16k characters); narration via `tts` (voices buttery/airy), else `speechSynthesis`, else captions on a timer; 🔇 Voice off. Saved: last 12 lessons in `ppxStudio` ({list}, synced). Claude's text is always set as text, never markup.
- 🧩 **My tabs & links** (`customtabs_ext`, ⚙️ Settings card): the student adds tab-bar buttons. 🔗 Link button: opens the website in a new tab (http/https only; a bare domain gets https://); never switches the arcade's tab. 📄 My own tab: a section with notes (URLs become links), a list of links (`Name | https://…` per line) and, if ticked, the site in a sandboxed iframe with a "blank box?" note. ✏️ edit (also from the tab), ↑↓ reorder, 🗑️ delete; up to 24. Buttons go before 🔤 Terms and join 🗂️ My tabs (hide, reorder, start tab). Storage `ppxTabs` ({list}, synced). Profile `custom_tabs`: starting buttons, same shape (`id`, `e`, `n`, `type` link|page, `url`, `embed`, `notes`, `links`).
- 👋 **Welcome tour + ✅ Start here** (`tour_ext`): on the first open per account (`ppxTour.tour`, synced; not on a `#watch` link, not in Watch mode, not in automated browsers unless `window.__tourForce`), a modal tour (role=dialog, focus trapped, Esc / ← → keys) with a highlight ring: welcome, tab bar, study timeline, Study Notes, quizzes, 🎬 Study Studio, 💊 Med Cards, ⚙️ Settings, done. Steps whose target is missing are skipped. 🎯 Game Plan card ✅ Start here: 📅 exam date (ticks when `#tlDate` has a value), ⚡ one Sprint (ticks when any quiz finishes), 🎨 theme (ticks on visiting Settings), 🧰 Learning Tools, ⌚ Watch mode (only with `watch_ext`), 📱 Home Screen; each with a Go button and a manual tick; ✕ hides the card. ⚙️ Settings › 👋 Getting started: ▶️ Replay the tour, ✅ Show the Start here card.
- 🔤 **Terms (running glossary, always the second-to-last tab):** see the Running glossary section.
- ⚙️ **Settings (always the last tab):** saved in localStorage.
  - **Term highlights:** glossary words get wrapped in `span.gl` across every tab (TreeWalker over text nodes; skip buttons, inputs, summary, chips, toolbars, the Terms and Settings tabs). Tapping one opens a bottom-sheet definition popup with "Open in 🔤 Terms". Short all-caps acronyms match case-sensitively, everything else case-insensitively, longest match first. Apply lazily when a tab opens, plus a debounced MutationObserver for re-rendered quiz areas (with a busy flag so it can't loop).
  - One highlight toggle per chapter, and separate toggles for 🩺 Acronyms, 🩺 Nursing basics and 🩺 Body positions, plus All / None / Final-exam chapters only. Highlight styles: dotted underline, highlighter, bold color.
  - **Hide definitions:** blurs definitions in the Terms tab (tap a term to reveal) for self-quizzing.
  - **Look:**
    - 14 color themes set through CSS variables (`body.th-<name>` overrides --bg, --panel, --panel2, --ink, --muted, --accent and --blue): Midnight, Ocean, Forest, Sunset, Candy, Lavender, Mint, Cherry, Coffee, Neon, Slate, Gold, Galaxy and High contrast. Show each as a button with a two-color swatch.
    - 6 light themes, grouped under ☁️ Light in the theme list (🌙 Dark first): Paper, Blush, Sage, Sky, Lilac and Peach (`th-l-*`).
      - Choosing a light theme also adds `body.light`. A custom theme whose background luminance is above 0.55 gets `body.light` too.
      - `body.light` must override every hard-coded dark color:
        - pastel backgrounds: .tadd, .pic, th, .opt right/wrong/picked, .fb, .bar, .tag, .tbar, toolbar inputs, game fields, baskets, mock options, term cards and popups;
        - light borders: cards, nav, buttons, options and table cells;
        - `--good` / `--bad` darkened to #1e9e64 / #d62f50;
        - accent text (h1 span, bold-color highlights) darkened with `color-mix(… #000)`.
      - Before shipping a new component, scan the CSS for dark backgrounds and give each one a light override.
      - Colorblind mode in light uses #0072b2 / #d55e00 with pale blue/orange backgrounds.
    - Colorblind mode uses the Okabe–Ito palette (right = blue ✓, wrong = orange ✗, colorblind-safe chip colors).
    - Text size A−/A/A+/A++.
    - Reset-look button.
  - **🎨 Make your own theme:** 4 color pickers (Accent, Background, Cards, Text) that preview live as a draft.
    - Apply a custom theme as inline CSS variables on body (and --bg on html). Derive --panel2 and --muted with `color-mix()` from the card, text and background colors.
    - Name the theme, then 💾 Save. Saving with an existing name updates that theme.
    - Saved themes are listed as swatch buttons with ✏️ edit (loads its colors back into the pickers) and 🗑️ delete (tap twice to confirm, no confirm()).
    - Store them in the settings object (`mine:[{n,acc,bg,card,ink}]`, active theme `"my:<i>"`); never save the unsaved draft. Tell the student's the themes sync to the student's account (see ☁️ Sync).
  - **☁️ Sync & carry over:**
    - Declare `{db:{}, user:{}}` on each arcade: declare first, then publish the code. Keep the settings (theme, saved themes, colorblind, text size, highlight toggles and style, hide-definitions) in `db.collection("data/users/"+await user.id()).doc("arcadeSettings")`, with an `updated` timestamp.
    - On load, newer wins between localStorage and the account. Debounce writes (~800 ms). Use a 10 s timeout and fall back to localStorage when signed out or when db is null. Show a status line (☁️ synced / 📱 this device only).
    - The db is per artifact, so syncing reaches all devices but not other arcades. To carry settings across arcades, add 📤 "Copy my settings code" (`STUDYARCADE-` + base64 JSON) and 📥 "Paste a settings code".
    - When the student gives Claude the student's code, decode it and make the student's theme and settings the DEFAULTS of every new arcade (until synced data loads).
- 🔎 **Look up button on every tab:** a floating button (icon-only on phones). Prefill it with selected text; it shows matching definitions, "Find it on this tab" (fills that tab's toolbar search) and "Open in 🔤 Terms".

### Toolbar on every tab except Game Plan, Sprint, Practice Exam, Games, Weak Spots and Mock Exam
A sticky bar at the top of the section with:
- 🔎 Search: filters that tab's units (note sections, hacks, quiz-topic cards, video rows, lecture sections), opens matching `<details>`, hides empty chapter headings; on Flashcards it filters the pile.
- ⏱ Focus timer: ONE shared timer (25 / 15 / ☕ 5, start/pause, reset) saved in localStorage, shown in every toolbar + a floating bubble while running; beep/vibrate + a "take a break" banner when done.
- ✅ Progress: a checkbox on each unit (reuse existing checkboxes like the videos' watched boxes), "x/y done" bar, saved in localStorage; Flashcards counts all-time "got it" cards.
Only observe the containers that re-render (e.g. the quiz-topic lists) with a MutationObserver: observing the whole section loops forever because the toolbar updates its own text. Put each unit's checkbox in its title (summary / `.chh` / the card's first `.row>b`), never inside body text.

### Build layout that scales
Keep build5.py as the base and add each feature as its own python module (tools_ext, games_ext, dummy_ext, cp_ext, prep_ext). Each module exports NAV/SECTION/CSS/JS/DATA strings, which build5.py concatenates. New JS goes after the engine, so it can wrap `answer`/`renderQ` and reuse `topicTab(id, DATA, label)` (pass a mutable array and re-click the chapter button to re-render). Watch for name clashes with engine globals (e.g. `fmt`).

  - **📊 Progress & scores per account, per arcade:**
    - Sync every progress key (XP/best, game records, mock history, done-checkboxes / flashcards mastered / timeline ticks, weak spots, exam date) to `data/users/<id>/arcadeProgress`, stored as `{key:{v:string,t:timestamp}}`. Give each arcade its own key suffix; the db is per artifact anyway.
    - Catch writes by wrapping `Storage.prototype.setItem`, never by assigning to `localStorage.setItem` (that creates a stored item instead). Keep per-key timestamps in localStorage, and debounce pushes (~1.5 s).
    - Merged item by item, not key by key: each ticked note, weak spot, card, game record and saved item carries its own change time, and the newest change wins, deletions included. XP is a per-device counter that adds up, so playing on two devices at once never loses points.
    - Each device checks the account when the page opens, before every upload, a few seconds after every upload, every minute while visible, and when you come back to the tab. A device that is ahead of the account uploads again.
    - On load, if anything came down from the account, reload once (guarded by a sessionStorage flag); later merges update the live page in place.
    - 🗑️ Clear my data leaves a wipe marker in the account so other devices drop their older copy instead of sending it back.
    - Show a 📊 My progress card at the top of Game Plan: XP, best quiz, best/last mock, notes done x/y, cards mastered, weak spots, timeline blocks, game records, sync status.
    - Test: `tests/test_sync.py` (a stubbed `window.claude` db shared by a laptop and a phone: one after the other, both at once, XP at once, un-ticking, reset, Clear my data, upgrading from the old format).


  - **💊 Drugs (Settings):** three buttons, Classes only / Names-generics / Both. Body classes `rx-cls` / `rx-name` / `rx-both` hide `.rxn` or `.rxc` + `.rxp` from the rx markup (`customize.md`). Default comes from `profile.drugs.default_toggle`, is saved with the settings, and is included in the settings code. A note shows how many drug mentions can switch, or explains that the arcade was built with classes only.

  - **🧰 Learning Tools (Settings):** 11 collapsible groups, 72 tools, each a switch or choice. Saved in `settings.tools`, synced, and included in settings codes. Implemented in `build-kit/tools_a11y_ext.py`: body classes `t-<id>` / `t-<id>-<value>`; startQuiz and mock-timer wrappers for extra time; a speechSynthesis read-aloud; floating 🫁 / 🧮 buttons; a resume prompt; and a Today's review card. See `learning-tools.md`.

  - **📝 Practice Exam sizes:** Real Exam Mix (blueprint), Teacher's questions, 10/25/50/75/100, Everything, plus a ✏️ type-your-own number box (Enter starts). Custom sizes mix across chapters in proportion to the bank.
  - **🧘 Mock Exam plan (📋 Choose chapters & question counts):** three modes. 🎯 Blueprint (default, follows `units[].questions`); 🔢 Questions each (checkbox + number per chapter); ％ Percentage (a total plus a % per chapter, with Split evenly). Shows how many questions each chapter has available and warns when a request is larger than the bank. Start is disabled at 0 questions. Mock results, Next/submit and the halfway breathing reset follow the chosen length.
