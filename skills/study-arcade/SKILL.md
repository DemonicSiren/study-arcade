---
name: study-arcade
description: "Builds a customizable, ADHD-friendly 'Study Arcade' exam-review web page (notes, practice exams, mock exam, flashcards, games, running glossary, themes, account-synced progress) from a student's lecture slides, teacher practice questions, classmates' guides and other material. Includes 28 accessibility & learning-style tools in 8 groups. Driven by saved profiles (Nursing Pathophysiology and General presets included; students can add, import, export and switch profiles). Use when a student asks for a study arcade, study guide, exam review, practice test, flashcards or study games, or wants to set up, import or change a study-arcade profile or glossary."
---

# Study Arcade (customizable template)

Build ONE single-file HTML "Study Arcade" per exam and publish it as an artifact. Everything is driven by the active **profile**. Options are listed in `references/customize.md`, and the presets are in `references/presets/`: `nursing-patho.json` and `general.json`.

## 0. Profiles (always first)
- **Profile library:** all of the student's profiles live in ONE file, `study-arcade-profiles.json`. Where to find it, how to save it, and how to add / import / export / switch profiles: see `references/customize.md` → Profile library.
- **Pick the profile:** use the profile named in the request (e.g. "my Pharm profile"), otherwise `active`. If the library is empty, run first-time setup with two AskUserQuestion calls:
  - **Call 1, the course** (≤4 questions, see `customize.md`): subject/preset, what's on the test, drugs, extras.
  - **Call 2, how they learn** (see `learning-tools.md`): two select-all-that-apply questions covering the 8 Learning Tools groups, plus a free-text "how do you learn best?" question. Ask that one in plain chat if the question tool has no text field.
  - Fill a preset: picked groups go to `learner.categories` plus each group's recommended tools in `learner.tools`; the text goes to `learner.how_i_learn`.
  - Show a 3–4 line summary, save it, and say every tool can be changed in ⚙️ Settings → 🧰 Learning Tools.
- **Add a profile:** "add a profile for <class>". Start from a preset or copy an existing profile, ask only what differs, then save it under a new name.
- **Import a profile:** accept any of these. Validate the keys against `customize.md`, fill gaps from the matching preset, show a summary, and save it under its name (ask before overwriting an existing one).
  - a pasted `STUDYPROFILE-…` code (base64 JSON);
  - pasted JSON;
  - an attached `.json` file;
  - another student's arcade with an embedded profile.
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

## Workflow
1. **Inventory:** extract slide text (marking highlights), slide images, teacher questions with the answer key, and classmates' guides into a work folder (`src/`, `simg/`, `guides/`). Helper scripts are in `references/build-kit/`.
2. **Parallel helpers:** one per chapter or system group.
   - Give each one `build-kit/RULES_content_helpers.md`, adapted to the profile and the topic list.
   - Each returns strict JSON per chapter/system, validated with python, and works in its OWN scratch folder.
3. **Build:**
   - Write the active profile to `<work>/profile.json` and the glossary to `<work>/terms/glossary.json`.
   - Put the exam's units in the profile (`units`: id, name, topics, source, questions) and `exam.total`. The build reads them, so no code edits are needed.
   - Run `ARCADE_WORK=<work> python3 build_final.py`. It hides tabs that are off, sets the drug toggle default, and embeds the profile card.
4. **Test** at 390 px mobile with `test_all_tabs.py`: every enabled tab, quiz start, keyboard, games, light and dark themes, and no page errors. Test sync with `test_sync_two_devices.py`.
5. **Publish:** declare `{db:{}, user:{}}` first, then publish. Also save the profile library with the arcade.
6. **Finish:** give a short summary per tab with counts, and point out the ⚠️ conflicts most likely to show up on the exam.

## Tabs
Any tab can be switched off in `profile.tabs`. Full specs are in `references/features.md`.
- 🎯 **Game Plan:** the blueprint, 📊 My progress, and a date-driven study timeline.
- 📖 **Study Notes:** ⭐ highlights, 🍎 teacher adds and ⚠️ flags, plus end-of-section ⚡ Sprint / 📝 Full quiz buttons.
- 📚 **Student Guides:** classmates' guides kept separate from the notes.
- **Quizzes:** ⚡ Sprint, 📝 Practice Exam, 🩺 Nurse Challenge (cpq), 🏥 NCLEX/ATI (ncx), 🎯 Weak Spots and 🧘 Mock Exam.
- **Review:** ⚠️ Trap Sheet, 🌙 Cheat Sheet, 🃏 Flashcards, 💡 Memory Hacks and 🕹️ Games.
- 🔤 **Terms** and ⚙️ **Settings**.
- Every reading tab also gets a toolbar (search, focus timer, progress) and the 🔎 Look up button.

## Running glossary (🔤 Terms)
- **Starting point:** `glossary.starter`. `references/glossary.json` has 3,200+ nursing/patho terms plus Acronyms, Nursing basics and Body positions (see `glossary-README.md`).
- **Carry it forward** and save the master as `glossary.json` in the student's private arcade.
- **🆕 rule:** a new batch goes into its chapter AND a temporary 🆕 category. The previous batch loses its 🆕 and stays in its chapter.
- **On-request lookups** go into their chapters with a source tag, never 🆕.
- **Abbreviations:** give every term its abbreviation(s).

## Settings page (built in)
- **🧰 Learning Tools:** 8 groups (👁️ Reading & visual, 👂 Listening, 🎯 Focus & attention, ⏱️ Time & test anxiety, 🌿 Sensory & calm, 🧠 Memory & organization, 🔢 Math, ✋ Motor & touch). That's 28 tools, each on its own switch, including easy-read font, spacing, reading tint/ruler, read-aloud, extra time, focus mode, break reminders, calm mode, calculator and bigger buttons. Defaults come from `learner.tools`. Full list: `references/learning-tools.md`.
- **Term highlights:** with per-category toggles.
- **💊 Drugs** toggle.
- **📋 Arcade profile:** copy it as a code.
- **Themes:** 14 dark and 6 light, plus colorblind mode, text size, and 🎨 make-your-own themes.
- **☁️ Sync:** settings and progress follow the viewer's Claude account in each arcade. 📤/📥 settings codes carry them between arcades.
- **Defaults:** `look.settings_code` becomes the page default (see `starter-settings.md`).

## Getting material in
For recorded lectures, ChatGPT share links, SimpleNursing and YouTube, see `references/sources.md`. Students sign in to their own accounts; never type passwords.
