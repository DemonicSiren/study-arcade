# Changelog

## v1.8.0 (2026-12-15)
- **🎙️ Lectures tab:** record (pause, and recovery if the page closes), add audio or video files, playback speed, 📌 pins, on-device transcription (English), paste or open transcripts (.txt, .vtt, .srt), search, and copy out to make notes. Recordings stay on the device.
- **Microphone:** artifact pages can't use the microphone on any device, so the Lectures tab and 🎤 Speak your answer now say that and offer another way, instead of blaming the device's settings. `dictation:{}` is used where it's available.
- **Arcades opened as files:** each one keeps its own progress, so two arcades in the same browser no longer mix.
- **ChatGPT version:** `chatgpt/make_plugin.py` builds a ChatGPT plugin ZIP from the same source.
- **Fix:** finished items in ✅ Start here were too faint to read in light themes.
- **Tests:** new `tests/test_lecture.py`; `tests/test_read.py` no longer fails at random.

## v1.7.0 (2026-12-16)
- 🚀 **Friendlier start.** A guided start for new students (`references/onboarding.md`): a welcome with a what-to-bring checklist; a choice to build, see a 1-minute **demo** (`build-kit/make_demo.py`, made-up material) or import a friend's code; 5 numbered steps with a **Step N of 5** line; Claude reads the uploads and asks only what it can't work out, with the recommended answer first; progress updates while building; and a finish that points to the tour.
- 👋 **Welcome tour + ✅ Start here** (new add-on `tour_ext`): the first time an arcade opens, a skippable 1-minute tour of the tabs, study plan, notes, quizzes, Studio, Med Cards and Settings (keyboard and screen-reader friendly). The Game Plan gets a Start here checklist (exam date, one Sprint, theme, Learning Tools, Watch mode, Home Screen) that ticks itself. Replay both from ⚙️ Settings › 👋 Getting started. Synced (`ppxTour`).
- ⌨️ **Slash commands:** `/study-arcade:start`, `/study-arcade:update`, `/study-arcade:profile`, `/study-arcade:help` (`commands/`, now in the plugin package).
- 📘 `docs/getting-started.md`: install to first arcade, step by step. The README's How to use section is rewritten around it.
- 📦 The sample work folder (including the v1.6.0 sample question set) moved from `examples/sample-work` to `skills/study-arcade/references/demo-work` so it ships with the plugin for the demo.
- 🧪 `tests/test_tour.py`.

## v1.6.0 (2026-12-15)
- 🎯 **Extra question sets:** drop `<work>/src/sets/<id>.json` files (e.g. a teacher's Kahoot reviews) and the build adds them to the question pool with their own row in 📝 Practice Exam (all, or one group/game at a time) and a ⚡ Sprint button. Format and the Kahoot workflow are in `references/sources.md`.
- 🐞 **Fix: save buttons did nothing inside a Claude artifact.** 💾 Backup, ⬇️ flashcard CSV export and the question-report file used plain download links, which the artifact viewer blocks. They now go through one helper, `window.__arcadeSave`, that uses the artifact `downloads` capability (you confirm the save) and falls back to a normal download in a standalone file. Saying no shows a short message instead of a false "saved".
- 📦 Publishing now declares `{db:{}, user:{}, sample:{}, tts:{}, downloads:true}` (plus `room:{}` for Study buddy and Quiz battle).
- 🧪 Sample set in `examples/sample-work/src/sets/`; `tests/run_tests.py` checks the set buttons and sprint.

## v1.5.0 (2026-12-15)
- 🎬 **Study Studio tab** (new add-on `studio_ext`), ideas from NotebookLM's Video and Audio Overviews: pick units of the notes and/or 📥 your own material (pasted text or a .txt/.md file such as a book chapter or the 🎙️ Lecture Companion notes; it stays on the device), then make a 🎬 **video lesson** (narrated scenes with bullets that build, captions, scene buttons, speed, full screen) or a 🎧 **audio chat** (two hosts, two voices, live transcript). Claude writes both (`sample`), in its own words, with 🧠 check-yourself questions. ⚡ **Quick lesson** turns the notes into a video lesson with no AI. Narration uses Claude voices (`tts`), else the device's voice, else timed captions. The last 12 lessons are saved and synced (`ppxStudio`).
- 🧩 **My tabs & links** (new add-on `customtabs_ext`, ⚙️ Settings): add your own tab-bar buttons: 🔗 a link button that opens any website, or 📄 your own tab with notes, a list of links and (if the site allows it) the website shown inside. Edit, reorder, delete; works with 🗂️ My tabs; synced (`ppxTabs`). Profile key `custom_tabs` gives an arcade starting buttons.
- 🎙️ **Lecture Companion** (`lecture-companion/`): a separate one-file page for class. Load a deck, follow along, take notes, record the lecture; its notes file can go into 🎬 Study Studio.
- 🐞 🗂️ My tabs: tabs added after load (custom tabs) now sit before 🔤 Terms instead of jumping to the front, and a custom tab can be the start tab.
- 🧪 `tests/test_studio.py`.

## v1.4.0 (2026-12-10)
- 💊 **Med Cards tab** (new add-on `medcard_ext`): type a drug or class and get a filled medication template (ATI layout: class, action, uses, complications, administration, contraindications, interactions, nursing interventions, client education, evaluation). 29 built-in classes in plain words; drug names, brands, suffixes (-pril, -olol…) and near spellings find them. A running library like 🔤 Terms: every search and every drug found in the notes becomes a card filed by category, with 🆕, a filter and remove. ✨ Ask Claude fills anything else (artifact capability `sample`), including a "Fill all" for drugs from the notes. 🙈 Practice mode, 📋 copy, 🖨️ print. Synced (`ppxMedLib`, `ppxMedAI`). Builds can add cards with `<work>/meds/meds.json`.
- 🧱 Add-on contract: add-ons can add a tab with `NAV` + `SECTION`.
- 🧪 `tests/test_meds.py`.

## v1.3.0 (2026-12-10)
- ⌚ **Watch mode** (new add-on `watch_ext`): study on an Apple Watch. A full-screen, tiny-screen layout with ⚡ Quiz, 🃏 Flashcards, 🚑 Priority flash, 🔤 Acronym of the day, 🧪 Lab drill (high / low / normal), 🎰 Fill the blank and 🎯 Weak spots, a ⏱ 10-minute sprint with a break buzz, an 📅 exam countdown with a daily goal, a 💤 idle nudge (while the page is open, not in quiet hours) and ⚙️ settings (units, cards per round, large text, high contrast, exam date). It opens by itself on a watch-sized screen, from a link ending in `#watch`, or from the new ⌚ card on the Game Plan. XP and Weak Spots carry over. 📤 My misses exports `arcadeKey` lines; the Game Plan card's 📥 import box adds them to Weak Spots and flashcard review (it also takes the native watch app's export).
- 🧱 Add-on contract: add-ons may export `HEAD` (tags placed in `<head>`); `watch_ext` uses it for watchOS's `disabled-adaptations` meta tag.
- 🧪 `tests/test_watch.py`.
- ⌚ **Native Apple Watch app** (`watch-app/`, SwiftUI, watchOS 10 / iOS 17) with an iPhone companion that sends `watch-content.json` to the watch. Everything in Watch mode plus real watch notifications: pop quizzes answered right on the notification (✅/❌ and the why come back as a second notification), a daily reminder, the sprint alarm, and an idle nudge 10 minutes after the last tap during a session. Quiet hours, haptics, weak spots that leave after 2 right in a row, and 📤 misses sent to the iPhone for the arcade's import box. No Mac needed: `.github/workflows/watch-app.yml` builds it on a GitHub Mac on every change, and uploads to TestFlight once the App Store Connect key is set (`watch-app/README.md`; needs the $99/yr Apple Developer Program).
- 📱 **iPhone Shortcuts guide** (`docs/watch/shortcuts.md`): study reminders, pop-quiz notifications with the answer below the fold, acronym of the day and a Siri "quiz me", all without an app.
- 📄 `docs/watch/content-format.md` and a made-up `examples/sample-watch.json`. Real `watch-content*.json` files are gitignored.

## v1.2.1 (2026-12-09)
- 🐞 **Fix: scores and progress across devices.** With the arcade open on two devices at once, the later upload replaced the other device's progress (a ticked note or points earned could disappear). Progress now merges item by item with deletions kept, XP adds up across devices, and a device picks up the other's work when you come back to its tab. Accounts saved in the old format upgrade on first sync without double-counting XP. 🗑️ Clear my data now also clears your other devices.
- 🧪 `tests/test_sync.py` replaces `build-kit/test_sync_two_devices.py`.

## v1.2.0 (2026-12-09)
- 🧩 **Five new presets:** `nursing-pharm`, `nursing-med-surg`, `nursing-mental-health`, `anatomy` and `sciences`, each with its own question styles, glossary extra lists and writing notes. Presets table in `customize.md`; first-time setup now maps the course to a preset.
- 💬 **Preset-named challenge modes:** new profile key `challenge` renames the 🩺 Nurse Challenge tab, its two modes, their Sprint buttons and tips (e.g. mental health: 🧠 Why Detective / 💬 Therapeutic Response; pharm: 🔍 Mechanism Detective / 🩺 Safe Med Challenge).
- ✍️ New profile key `style_notes`: extra writing rules passed to every helper (e.g. person-first language for mental health).
- 🐞 **Fix:** with any tab switched off (e.g. the General preset), the tab bar crashed and no tab could open. The tab switcher now skips removed sections.
- 🧪 `tests/run_tests.py --all-presets` (or `--preset NAME`) builds and clicks through the sample with every preset, and checks switched-off tabs and challenge labels.
- 🧩 **In-page profile maker** (⚙️ Settings → Make a profile): pick a preset or start from this arcade's profile, answer six short sections (class, test material, medications, exam size, tabs, how you learn), and copy a `STUDYPROFILE-` code to import. Picked learning groups switch on their recommended tools. The draft is saved on the device. Every preset is embedded (about +30 KB per page).
- 🐞 **Fix:** in light themes, switches that were on still looked grey (only the knob moved). They now use the theme accent.
- 📜 License: PolyForm Noncommercial 1.0.0 (`LICENSE.md`, `license` in plugin.json).

**From the "Learning Tools by Learning Disability" build brief** (one add-on module per area, all optional and wired in by `build_final.py`):
- 🧰 **Learning Tools grow from 28 tools in 8 groups to 72 in 11.** New groups: ✍️ Writing & typing, 🗣️ Language & vocabulary, 🧩 Big picture & structure. One-tap bundles named by need, a 20-second Try it on every tool, and a weekly "which tools helped?" check-in. Full list in `references/learning-tools.md`.
- 🃏 **Spaced flashcards** (Leitner boxes 1/3/7/14 days) with "N due today" on Flashcards and in 📅 Today's review. Also 🎧 listen-only cards, swipe on phones, ☆ save, ⬇️ CSV export for Anki/Quizlet, ✍️ Type it, 🧠 Brain dump.
- ✍️ Writing tools: forgive spelling, 🎤 speak your answer, word suggestions, word-bank answers.
- 📖 Reading and structure tools: read-along word highlight, sentence replay, syllables, line gradient, declutter, reading mask, picture descriptions, one card at a time, words to know, 🗣️ say it simpler, main idea first, must-know only, rule cards, "in words" for tables, 🗺️ mind map, 🎲 Guess first pretest, 🤔 why prompts, source chips, 🎧 Listen mode for a whole chapter, ☆ saved notes and 📝 sticky notes, home-language glossary meanings.
- 📝 Quiz tools: confidence check, my mistake patterns, a little math every day, ▶ Just 5, ↩ undo a tap, key words marked, two choices, how to think it through. Every quiz now explains why the option you picked is wrong (`ew`). 🔀 Mix look-alikes Sprint. Unfinished quizzes and Mock Exams resume after a reload. ⚙️ Quiz defaults and Mock Exam options.
- 🏥 **Next Gen NCLEX items:** select all that apply, ordered response, matrix, drop-down cloze and highlight, with partial credit.
- 🔢 Math: step-by-step dosage math, dimensional-analysis tiles, lab range bars, 📏 formula card, color-coded units, a 🔢 Dosage practice card. 💊 Drug cards with a "Which class?" game. 🏷️ Label-the-diagram cards.
- 🛠️ **Question reports:** report any question (Send to Claude, Hide it, Fix it myself), a manual editor, a `STUDYFIX-` code, and Claude's decisions (`fixlog.json`) applied on the next build with a summary for the student.
- 🎯 Game Plan: teacher pattern report, after-exam debrief (`STUDYDEBRIEF-`), study streak with forgiveness, a study plan that swaps mastered reading for weak-spot drills in the last 5 days, exam countdown chip, session summary, search all tabs, ? shortcut help.
- ⚙️ Settings: Reset and backup, Clear my data, My tabs (reorder, hide, start tab), match my device theme, volume and soft chime, visual timer, focus sounds, slow games. 👥 Study buddy and ⚔️ Quiz battle need the `room` capability and hide without it.
- ♿ **Accessibility upgrades:** quiz options are a labelled radio group, a live region announces results and timers, skip link, tablist with arrow keys, Esc closes popups, a focus ring in every theme, 44 px targets, light-theme contrast fixes, reduced motion honored, and dyslexia-friendly reading text (BDA style guide). Tested with axe-core on every tab.
- 🧱 **Build:** stable question ids (`<unit>-<bank>-<n>`; the build fails on missing or duplicate ids), `fixlog.json`, schema `"version": 2` in profiles and codes, settings codes carry every setting and drop unknown tool ids, a page size guard (warns over 12 MB, fails over 15.5 MB), slide pictures resized to 1200 px, and `make_rules.py`, which fills the helper rules from the profile (no more nursing-only wording).
- 🐞 Fixes found in testing: floating buttons no longer cover answer options on phones, and ▶ 5 no longer sits on top of 📏; a quiz left open in one tab no longer takes over a new quiz's buttons.
- 🧪 Tests: `tests/run_all.py` runs the main suite on every preset plus one suite per add-on (`test_srs`, `test_quiz`, `test_reports`, `test_read`, `test_math`, `test_extras`, `test_a11y`). `test_all_tabs.py` now follows the profile's tabs and today's date.

## v1.1.0 (2026-12-08)
- 📝 **Practice Exam:** pick 10 / 25 / 50 / 75 / 100 / Everything, or type any number.
- 🧘 **Mock Exam:** a 📋 menu to choose chapters and set questions per chapter or percentages of a total (or keep the blueprint), with available-question counts and warnings.

## v1.0.1 (2026-12-08)
- Description set (GitHub + plugin manifest); `marketplace.json` added so the repo can be added as a plugin marketplace.
- `.gitignore` for personal data, course files and build output.
- Developer hand-off: `CLAUDE.md`, `docs/HANDOFF.md`, `/continue-arcade` Claude Code command, `examples/sample-work` (made-up data), and `tests/run_tests.py`.
- Privacy scrub: no personal names, links, paths, real exam dates or blueprint; glossary notes about one course's slide typos removed. The slide-image extractor and the teacher-question parser are now generic command-line tools.
- **Profile-driven build:** `units` (ids, names, topics, question counts), `exam.total`, `arcade_name` and `look.settings_code` now drive the page. Turning a tab off removes its section and every button that jumps to it. The study timeline defaults to one week out.
- Mock exam and practice exam counts follow the blueprint (no hard-coded 100). Build output messages were cleaned up.
- Docs fixed after an independent review (counts, the profile library rules in one place, two-round setup, install steps, README for non-technical readers).

## v1.0.0 (2026-12-08)
- Profile-driven template:
  - presets (nursing-patho, general);
  - profile library (add / import / export / switch);
  - 📋 Arcade profile card.
- 🧰 Learning Tools: 8 groups, 28 tools. Setup round 2 has select-all groups plus a "how do you learn best?" box.
- 💊 Drug toggle (Classes / Names / Both) with rx markup.
- Settings:
  - highlights;
  - 14 dark + 6 light themes, colorblind mode, text size, make-your-own themes;
  - account sync of settings and progress;
  - settings codes.
- 3,227-term starter glossary, plus the 🆕 new-terms rule.
- Fix: the mock exam's Next/submit and halfway-breathing point follow the real question count.

## Next up (ideas, in rough priority)
1. ~~**Accessibility review**~~ (done in v1.2.0; no webfont, since pages may not download fonts). Still to do: test read-aloud on a real iPhone and Android phone (checklist in `docs/_parts/a11y.md`).
2. ~~**More presets**~~ (done in v1.2.0: pharm, med-surg, mental health, anatomy, sciences).
3. **Light-mode audit** of every game and the mock exam review screen; add a screenshot test per theme.
4. ~~**In-page profile maker**~~ (done in v1.2.0).
5. ~~**Spaced repetition**~~ (done in v1.2.0 for flashcards; weak spots are not scheduled yet).
6. ~~LICENSE~~ (done: PolyForm Noncommercial). An icon, then **publish** to a plugin marketplace once stable.
7. Bow-tie and unfolding case-study NCLEX items; NGN items in the Mock Exam.
8. Undo in Tidy Up and Laundry Sort.
