---
name: study-arcade
description: "Builds a customizable, ADHD-friendly 'Study Arcade' exam-review web page (notes, practice exams, mock exam, flashcards, games, running glossary, themes, account-synced progress) from a student's lecture slides, teacher practice questions, classmates' guides and other material. Includes 72 accessibility & learning-style tools in 11 groups, spaced-repetition flashcards, Next Gen NCLEX items and in-page question reports. Driven by saved profiles (presets for Nursing Pathophysiology, Pharmacology, Med-Surg and Mental Health, Anatomy & Physiology, General Sciences and any course; students can add, import, export and switch profiles). Use when a student asks for a study arcade, study guide, exam review, practice test, flashcards or study games, or wants to set up, import or change a study-arcade profile or glossary."
---

# Study Arcade (customizable template)

Build ONE single-file HTML "Study Arcade" per exam and publish it as an artifact. Everything is driven by the active **profile**. Options are listed in `references/customize.md`, and the presets are in `references/presets/` (table in `customize.md` → Presets): `nursing-patho`, `nursing-pharm`, `nursing-med-surg`, `nursing-mental-health`, `anatomy`, `sciences` and `general`.

## Start here: guide new students
A student with no profile library, or who says they're new or unsure, or runs `/study-arcade:start`, gets the **guided start** in `references/onboarding.md`: a short welcome with a what-to-bring checklist, a choice to build, see a 1-minute demo (`build-kit/make_demo.py`) or import a friend's code, then 5 numbered steps with a **Step N of 5** line on every message. Read their uploads first and ask only what you can't work out; the recommended choice always comes first. Post progress updates while building, and end by pointing to the arcade's 👋 tour and ✅ Start here card. Use plain words: "your settings for this class", not "profile".

## 0. Profiles (always first)
- **Profile library:** all of the student's profiles live in ONE file, `study-arcade-profiles.json`. Where to find it, how to save it, and how to add / import / export / switch profiles: see `references/customize.md` → Profile library.
- **Pick the profile:** use the profile named in the request (e.g. "my Pharm profile"), otherwise `active`. If the library is empty, follow the guided start (`onboarding.md`); with nothing uploaded yet, its setup falls back to two AskUserQuestion calls:
  - **Call 1, the course** (≤4 questions, see `customize.md`): subject/preset, what's on the test, drugs, extras.
  - **Call 2, how they learn** (see `learning-tools.md`): two select-all-that-apply questions covering the 8 Learning Tools groups, plus a free-text "how do you learn best?" question. Ask that one in plain chat if the question tool has no text field.
  - Fill a preset: picked groups go to `learner.categories` plus each group's recommended tools in `learner.tools`; the text goes to `learner.how_i_learn`.
  - Show a 3–4 line summary, save it, and say every tool can be changed in ⚙️ Settings → 🧰 Learning Tools.
- **Add a profile:** "add a profile for <class>". Start from a preset or copy an existing profile, ask only what differs, then save it under a new name.
- **Import a profile** (a `STUDYPROFILE-…` code, pasted JSON, a `.json` file, or another arcade's embedded profile): validate the keys against `customize.md`, fill gaps from the matching preset, show a summary, and save it under its name (ask before overwriting).
- **Export a profile:** give a `STUDYPROFILE-…` code, and also a `.json` file if they want one. Every arcade also shows its profile in ⚙️ Settings → 📋 Arcade profile with a copy button.
- **Switch, rename or delete:** these change only the library. Delete only after the student confirms.

## Content rules (values come from the profile)
1. **Scope:** set by `scope.mode`.
   - `highlighted`: use python-pptx. A slide is in scope if ANY run has `<a:highlight>`; include the whole slide.
   - `all-slides`: every slide.
   - `topic-list`: every slide on the listed topics, with ⭐ on the highlighted ones.
   - If `read_slide_pictures` is on, read the images on in-scope slides into 🖼️ boxes.
   - Skip anything in `exclude_topics`.
2. **Drugs:** set by `drugs.content` (`classes` / `names` / `both` / `none`).
   - Only include generic names the course material lists (`names_only_if_listed`).
   - Mark every named drug with the rx markup in `customize.md`. That markup lets the ⚙️ 💊 toggle (Classes / Names / Both) work; it opens on `drugs.default_toggle`.
3. **Sources:** when sources disagree, follow `source_priority`. Flag conflicts with ⚠️ and "📌 Know both", and flag slide typos.
4. **Wording:** paraphrase outside material and write your own rationales. Teacher questions can be verbatim if `teacher_questions_verbatim` is on.
5. **Blueprint:** the Real Exam Mix and Mock Exam follow `exam.blueprint` exactly. If it says `ask`, ask the student.
6. **Questions:** the correct option is the longest in no more than `questions.longest_correct_max` of questions. Write only the styles in `questions.styles`.
7. **ADHD-friendly:** if `learner.adhd_friendly` is on, use short bullets, **bold** keywords, tables, memory tricks and small timed blocks (`study_block_minutes`).
8. **Tailor to how they learn:** read `learner.how_i_learn` and `learner.categories` before writing, and pass them to every helper. Adapt the content style (tables vs stories, spoken-style notes, worked math steps, gentler tone) as described in `learning-tools.md`.
9. **Preset style:** follow `style_notes` and pass it to every helper. The Nurse Challenge mode names come from `challenge`, so write its two question styles to match (e.g. mental health: why-questions plus best-therapeutic-response questions).

## Workflow
1. **Inventory:** extract slide text (marking highlights), slide images, teacher questions with the answer key, and classmates' guides into a work folder (`src/`, `simg/`, `guides/`). Helper scripts are in `references/build-kit/`.
2. **Parallel helpers:** one per chapter or system group.
   - Run `python build-kit/make_rules.py <work>`: it fills `RULES_content_helpers.md` from the profile (subject, units and topics, drugs, question styles, how they learn) and writes `<work>/RULES_content_helpers.md`. Give each helper that filled copy plus its topic list. Copy `fixlog.json` from the profile library into `<work>` first, if there is one.
   - Each returns strict JSON per chapter/system, validated with python, and works in its OWN scratch folder.
3. **Build:**
   - Write the active profile to `<work>/profile.json` and the glossary to `<work>/terms/glossary.json`.
   - Put the exam's units in the profile (`units`: id, name, topics, source, questions) and `exam.total`. The build reads them, so no code edits are needed.
   - 💊 For every drug in the in-scope slides that isn't a built-in class, write a med card to `<work>/meds/meds.json` (shape and rules in `features.md`, `"slides": true`, paraphrased).
   - Run `ARCADE_WORK=<work> python3 build_final.py`. It hides tabs that are off, sets the drug toggle default, and embeds the profile card.
4. **Test** at 390 px mobile with `test_all_tabs.py`: every enabled tab, quiz start, keyboard, games, light and dark themes, and no page errors. Test sync with `test_sync_two_devices.py`. The build prints the page size and fails over 15.5 MB, and fails on a missing or duplicate question id.
5. **Publish:** declare `{db:{}, user:{}, sample:{}, tts:{}, downloads:true}` first (`sample` lets 💊 Med Cards and 🎬 Study Studio ask Claude; `tts` narrates Studio lessons; `downloads` lets 💾 save buttons work) (add `room:{}` if the student wants 👥 Study buddy and ⚔️ Quiz battle with classmates), then publish. Add `dictation:{}` if the student wants 🎤 speech-to-text or 💬 live captions (computers only). Also save the profile library with the arcade.
6. **Finish:** give a short summary per tab with counts, and point out the ⚠️ conflicts most likely to show up on the exam.

## Tabs
Any tab can be switched off in `profile.tabs`. Full specs are in `references/features.md`.
- 🎯 **Game Plan:** the blueprint, 📊 My progress, and a date-driven study timeline.
- 📖 **Study Notes:** ⭐ highlights, 🍎 teacher adds and ⚠️ flags, plus end-of-section ⚡ Sprint / 📝 Full quiz buttons.
- 📚 **Student Guides:** classmates' guides kept separate from the notes.
- 🎙️ **Lectures:** record or add lecture recordings, pin spots, transcribe, and keep transcripts; `out/T<unit>.json` builds one in. Recordings stay on the student's device. Keep this tab on even when no lecture files were given, because students add their own in the page; turn it off only if the student asks.
- **Quizzes:** ⚡ Sprint, 📝 Practice Exam, 🩺 Nurse Challenge (cpq), 🏥 NCLEX/ATI (ncx), 🎯 Weak Spots and 🧘 Mock Exam.
- **Review:** ⚠️ Trap Sheet, 🌙 Cheat Sheet, 🃏 Flashcards, 💡 Memory Hacks and 🕹️ Games.
- 💊 **Med Cards:** type a drug or class for a filled medication template (ATI layout); every search and every drug in the notes becomes a card filed by category.
- 🎬 **Study Studio:** narrated video lessons and two-host audio chats from the notes or the student's own material; ⚡ Quick lesson needs no AI. 🧩 **My tabs & links** (Settings): the student's own link buttons and tabs.
- 🔤 **Terms** and ⚙️ **Settings**.
- ⌚ **Watch mode:** a full-screen tiny-screen overlay (Apple Watch); opens by itself on a watch, from `#watch`, or the Game Plan card.
- 👋 **Welcome tour** on first open and a ✅ **Start here** checklist on the Game Plan; replay in ⚙️ Settings.
- Every reading tab also gets a toolbar (search, focus timer, progress) and the 🔎 Look up button.

## Running glossary (🔤 Terms)
- **Starting point:** `glossary.starter`. `references/glossary.json` has 3,200+ nursing/patho terms plus Acronyms, Nursing basics and Body positions (see `glossary-README.md`).
- **Carry it forward** and save the master as `glossary.json` in the student's private arcade.
- **🆕 rule:** a new batch goes into its chapter AND a temporary 🆕 category. The previous batch loses its 🆕 and stays in its chapter.
- **On-request lookups** go into their chapters with a source tag, never 🆕.
- **Abbreviations:** give every term its abbreviation(s).

## Settings page (built in)
- **🧰 Learning Tools:** 11 groups (👁️ Reading & visual, 👂 Listening, 🎯 Focus & attention, ⏱️ Time & test anxiety, 🌿 Sensory & calm, 🧠 Memory & organization, 🔢 Math, ✋ Motor & touch, ✍️ Writing & typing, 🗣️ Language & vocabulary, 🧩 Big picture & structure). That's 72 tools, each on its own switch, plus one-tap bundles named by need and a 20-second Try it on every tool. Highlights: read-along word highlight, spaced flashcards, step-by-step dosage math, lab range bars, say it simpler, question key words, main idea first, voice answers, forgive spelling. Content tools read helper fields (`big`, `simple`, `words`, `rules`, `qs`, `think`, `calc`, `labs` …) and hide when a field is missing. Defaults come from `learner.tools`. Full list: `references/learning-tools.md`.
- **Term highlights:** with per-category toggles.
- **💊 Drugs** toggle.
- **📋 Arcade profile:** copy it as a code.
- **🧩 Make a profile:** a guided form (start from any preset or this arcade's profile; class, test material, drugs, exam size, tabs, learning groups) that outputs a `STUDYPROFILE-` code to paste back for import. Recommended tools for each picked group are switched on.
- **Themes:** 14 dark and 6 light, plus colorblind mode, text size, and 🎨 make-your-own themes.
- **☁️ Sync:** settings and progress follow the viewer's Claude account in each arcade. 📤/📥 settings codes carry them between arcades.
- **🛠️ Question reports, ⚙️ Quiz defaults, 🧹 Reset and backup, 🗑️ Clear my data, ⌨️ Keyboard & screen reader, My tabs, Match my device theme, volume and streak options.**
- **Defaults:** `look.settings_code` becomes the page default (see `starter-settings.md`).

## Fixing reported questions
Students tap 🛠️ Report on a question. When they paste a `STUDYFIX-` code (base64 UTF-8 JSON: `version`, `subject`, `built`, `reports[]` with `id`, `status`, `reasons`, `note`, `snap` = the question as built, correct first, `edit` = their own version or null) or attach the .json:
1. Match each report to its question by `id` in the work folder (or by `snap` text).
2. Check it against the course material in `source_priority` order, never outside knowledge alone.
3. Decide: **fix** (rewrite; keep 4 options, correct first, longest-correct ≤ 30%), **remove** (off-scope, duplicate, unfixable; "makes no sense" ones are rewritten to test one clear slide fact, else removed), **keep** (one-line reason), or **ask** (sources disagree: show both, add a ⚠️ Trap Sheet entry). Never reword teacher questions (`t-…` ids): a disputed key is **ask**. A student edit is a proposal: accept it if the sources back it.
4. Record every decision in `fixlog.json` in the profile library, keyed by id: `{"12-q-07":{"action":"fix","why":"…","date":"YYYY-MM-DD","q":"…","o":[…],"e":"…"}}`. Never delete entries. Copy it into `<work>` and rebuild: the build applies it and the page shows the student a summary.
5. Reply with a short table: question, decision, one-line reason.

## Other codes students may paste
- `STUDYDEBRIEF-` (after the exam, from 🎯 Game Plan): topics that showed up, question styles, what felt unprepared, optional score. Save it in the profile (`debriefs`) and weight the next arcade's notes, questions and Real Exam Mix toward those topics and styles.

## Getting material in
The artifact page frame blocks the microphone on every device, so never tell a student to look for a mic setting. Point them to their phone's recorder and 🎙️ Lectures → 📁 Add recordings. Record and 📝 Transcribe do work when the arcade's `.html` file is opened in a computer's browser, so offer the file if they want those.

For recorded lectures, ChatGPT share links, SimpleNursing and YouTube, see `references/sources.md`. Students sign in to their own accounts; never type passwords.
