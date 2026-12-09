# Hand-off: how Study Arcade got here

The plugin grew out of one student's exam-prep workflow in claude.ai, refined across several nursing exams. This file records what exists and why, so development can continue (e.g. in Claude Code) without the original chat.

## Origin and goals
- **Inputs per exam:** chapter PowerPoints (the student's highlights mark what the teacher stressed), the teacher's NCLEX-style practice questions, and sometimes classmates' study guides, lecture transcripts, ChatGPT share links and a SimpleNursing account.
- **Output:** ONE single-file HTML page per exam, published as a Claude artifact (public link + private copy). It's mobile-first, game-like, and built for short focused study blocks.
- **Generalized (Dec 8):** turned into a shareable **template**. Every rule became a profile setting, a General preset was added, and accessibility tools for many kinds of learners were added. The owner keeps a separate personal skill tuned to their own classes. Features added there get offered here too (see CHANGELOG "Next up").

## Key decisions (keep unless the owner says otherwise)
- **Scope:** highlighted slides + teacher questions (or all slides / a topic list via the profile). Read pictures on in-scope slides.
- **Source priority:** teacher answer key > slides > lecture > classmates' guides > outside sources. Conflicts get flagged ⚠️ / "📌 Know both". Slide typos get flagged.
- **Drugs:** many teachers test **classes**. Generic names only if the course material lists them. Rx markup plus the 💊 toggle (Classes / Names / Both, default Both).
- **No pediatrics** unless in scope (nursing preset).
- **Questions:** the correct option is the longest in ≤ 30% of questions. Teacher questions are used verbatim. Everything else is paraphrased, with our own rationales.
- **Classmates' guides:** stay in a separate 📚 tab in their own words, with a ⚠️ heads-up box where they conflict with the slides.
- **Running glossary:**
  - carried across exams;
  - 🆕 = the latest batch only;
  - on-request lookups (e.g. SimpleNursing) are tagged but never 🆕;
  - every term carries its abbreviations, so search and highlights find both forms (e.g. Hyperlipidemia = HLD).
- **Parallel helpers:** one per chapter/system group. Each gets the shared RULES file, strict JSON output and python validation, and works in its own scratch folder (shared folders got overwritten).
- **Privacy:** students sign in to their own accounts (SimpleNursing etc.); Claude never types passwords. Nothing personal goes in the repo.

## Feature inventory (v1.0.1)
- **Tabs:** 🎯 Game Plan (blueprint, 📊 My progress, date-driven study timeline) · 📖 Study Notes (⭐, 🍎, 🖼️, ⚠️, plus end-of-section ⚡ Sprint / 📝 Full quiz buttons that jump and auto-start) · 📚 Student Guides · ⚡ Sprint · 📝 Practice Exam (Real Exam Mix to the blueprint, teacher's questions) · 🩺 Nurse Challenge (Patho Detective / Clinical) · 🏥 NCLEX/ATI · 🎯 Weak Spots · 🧘 Mock Exam (navigator, flags, timer choice, breathing resets) · ⚠️ Trap Sheet + quiz · 🌙 Cheat Sheet (printable) · 🃏 Flashcards · 💡 Memory Hacks · 🕹️ Games (Organ Blaster, Memory Match, Sort, Who's at Risk, Mnemonic Slots, Tidy Up, Laundry Sort) · 🔤 Terms · ⚙️ Settings.
- **On every reading tab:** a toolbar (search, shared focus timer, progress checkboxes) and the floating 🔎 Look up button.
- **Settings:**
  - term highlights (tap for definition; per-category toggles incl. Acronyms / Nursing basics / Body positions; 3 styles);
  - 🧰 Learning Tools (11 groups, 72 tools as of v1.2.0);
  - 💊 drugs;
  - 📋 Arcade profile card;
  - 14 dark + 6 light themes, colorblind mode, text size, 🎨 make-your-own themes;
  - ☁️ account sync of settings AND progress;
  - 📤/📥 `STUDYARCADE-` settings codes.
- **Profiles:**
  - presets (nursing-patho, general);
  - a library (add / import / export `STUDYPROFILE-` codes / switch / rename / delete);
  - two-round first-time setup: course questions, then select-all learning groups + a "how do you learn best?" text box that tailors the content.
- **Glossary:** 3,227 terms (Ch 1, 2, 4–18, 20, 21, 23, 24 + Acronyms 242, Nursing basics 198, Body positions 40; 303 from SimpleNursing study guides, tagged SN).

## Known limitations
- Units, blueprint, title, tab toggles and default settings now come from the profile (`units`, `exam.total`, `arcade_name`, `tabs`, `look.settings_code`). Some tab copy is still nursing-flavored (e.g. Nurse Challenge, NCLEX tab), which is fine to switch off for other courses.
- `engine_base.html` comes from an older build and is only partly modular.
- Account sync is per artifact. Moving settings between arcades uses settings codes.
- Read-aloud depends on the browser's built-in voices. Not yet checked on real phones.
- The easy-read font uses locally installed fonts only (no webfont download).
- No light-mode screenshot audit exists for games beyond Laundry Sort and Memory Match.
- The accessibility tools haven't been reviewed against published guidance or tested with students who have each disability.
