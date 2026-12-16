# CLAUDE.md: Study Arcade plugin (developer context)

This repo **is** a Claude plugin: `study-arcade`. It builds a customizable, accessibility-first "Study Arcade" exam-review web page from a student's course materials. Read `docs/HANDOFF.md` for the full history and decisions, and `docs/CHANGELOG.md` for versions and the "next up" list.

## Layout
- `.claude-plugin/plugin.json`: manifest (name, version, description). `.claude-plugin/marketplace.json` lets this repo be added as a plugin marketplace.
- `commands/*.md`: slash commands `/study-arcade:start` (guided setup), `:update`, `:profile`, `:help`.
- `skills/study-arcade/SKILL.md`: the instructions Claude follows (keep it under ~1,500 words; push detail into `references/`).
- `skills/study-arcade/references/`:
  - `onboarding.md`: the guided start for new students (5 steps, plain words, progress updates); `build-kit/make_demo.py` builds the demo
  - `customize.md`: every profile option and the profile library rules
  - `learning-tools.md`: the 72 accessibility tools, setup questions and tailoring guide
  - `features.md`: tab-by-tab specs
  - `sources.md`: lectures, ChatGPT links, SimpleNursing, YouTube
  - `presets/*.json`, `profiles-example.json`
  - `glossary.json`: starter glossary, 3,227 terms; `glossary-README.md`
  - `starter-settings.md`
  - `build-kit/`: the page generator:
    - `engine_base.html`: base CSS + quiz engine (`startQuiz`, `renderQ`, `answer`, `next`, `finish`)
    - `build_final.py`: assembles the page; reads `<work>/profile.json`
    - one module per feature, each exporting NAV / SECTION / CSS / JS / DATA strings: `tools_ext` (toolbar, timer, done-store), `games_ext`, `cp_ext` (Nurse Challenge), `prep_ext` (weak spots, mock, traps, cheat sheet), `terms_ext`, `settings_ext` (highlights, themes, drugs, sync, codes), `sync_ext` (progress sync), `tools_a11y_ext` (Learning Tools), `profile_maker_ext` (🧩 Make a profile; embeds every preset)
    - add-on modules (optional; `build_final.py` loads whichever exist, see the contract comment near the top of it): `srs_ext` (spaced flashcards), `write_ext` (typed answers, writing tools), `lecture_ext` (🎙️ Lectures tab: record, add files, transcribe, transcripts), `quiz_ext` (quiz tools, NGN items, quiz defaults), `reports_ext` (question reports, reset/backup, clear data), `read_ext` (reading/structure tools), `math_ext` (dosage math, drug cards, diagrams), `extras_ext` (bundles, timers, sounds, Game Plan extras, more settings), `a11y_ext` (screen reader, keyboard, WCAG/BDA), `watch_ext` (⌚ Watch mode for Apple Watch and other tiny screens), `medcard_ext` (💊 Med Cards tab), `customtabs_ext` (🧩 own tab-bar buttons and link buttons, in Settings), `studio_ext` (🎬 Study Studio: video lessons and audio chats from the notes or own material), `tour_ext` (👋 first-open tour + ✅ Start here card; skipped when `navigator.webdriver` unless `window.__tourForce`). Add-ons can add a tab with `NAV` + `SECTION`. Add-ons share helpers through `window.__lt` and store synced progress in `ppx*` localStorage keys. `ARCADE_ADDONS=a,b` builds with only some of them.
    - `make_rules.py <work>`: fills `RULES_content_helpers.md` (+ `RULES_extra_fields.md`) from the profile
    - `sysdef.py`: reads units (ids, names, topics, question counts, colors) and `exam.total` from `<work>/profile.json`, or discovers units from `out/S*.json`. No per-exam code edits needed.
    - `timeline.js`: date-driven study plan
    - `RULES_*.md`: prompts for the parallel content and glossary helpers (adapt the topic table per exam)
    - `extract_slide_images.py <slides-folder>` / `parse_teacher_questions.py <txt> --unit ID:FIRST-LAST`: input helpers
    - `test_all_tabs.py`: older deeper test (all tabs and games); `tests/run_tests.py` is the main suite, `tests/test_sync.py` checks scores and progress across two devices
- `skills/study-arcade/references/demo-work/`: made-up data (marked [Sample]) for the student demo, building and testing. It ships in the plugin, so never put real course material here.
- `tests/run_tests.py`: builds the sample and smoke-tests every tab, quiz, game, tool and theme at 1200 px and 390 px.

## Build & test
Work from a git clone of the repo (if you started from the zip, run `git init` first).

```bash
pip install playwright python-pptx pillow && playwright install chromium   # once; needs network. Offline: use any Chromium already installed
python3 tests/run_tests.py                                                  # must print PASS
python3 tests/run_tests.py --all-presets                                    # every preset; run before a release
python3 tests/run_all.py                                                    # everything: all presets + every add-on suite (~5 min)
ARCADE_WORK=skills/study-arcade/references/demo-work python3 skills/study-arcade/references/build-kit/build_final.py
```
Builds write `site/`, `build/` and `shot_*.png` inside the work folder (gitignored). "note: no content file …" lines are normal when a unit has no helper output yet.

## Conventions (don't break these)
- **JS:**
  - New JS goes in a module, appended after the engine in the same `<script>`. Top-level `let`/function names (`startQuiz`, `beep`, `mockMin`, `S`, `DN`, `WEAK`, `GB`, `MOCKH`, `CH`, `CHN`, `Q`, `TERMS`) are shared, so don't redeclare them.
  - Wrap functions instead of editing the engine (Learning Tools wraps `startQuiz` and `beep`).
  - MutationObservers only on containers that re-render, guarded against loops.
  - Wrap localStorage access in try/catch. Never assign to `localStorage.setItem`; wrap `Storage.prototype.setItem`.
- **Account sync:** pages using it must declare the artifact capabilities `{db:{}, user:{}, downloads:true}` before publishing (add `room:{}` for Study buddy / Quiz battle). File saves go through `window.__arcadeSave(name, text, mime)`, which uses the `downloads` capability and falls back to a plain link in a standalone file; never add a raw `a.download` link. Data lives in `data/users/<id>/arcadeSettings` and `/arcadeProgress`.
- **Themes:** every new component needs a light-mode override (`body.light …`) and must work with `body.cb` (colorblind) and the `t-*` Learning Tools classes.
- **Mobile first:** test at 390 px. Tap targets ≥ 44 px.
- **Content rules:** profile-driven. Drug names use the rx markup in `customize.md`. Paraphrase outside sources. The correct answer is the longest option in ≤ 30% of questions.

## Privacy (hard rule)
Never commit: real student profiles or profile libraries, settings codes, progress exports, slides, teacher questions, classmates' guides, built arcades, logins, tokens or cookies. `.gitignore` covers the usual paths. Check `git status` before every commit. Examples must use made-up data marked `[Sample]`.

## Releasing
1. Bump `version` in `.claude-plugin/plugin.json` AND `.claude-plugin/marketplace.json`, and add a `docs/CHANGELOG.md` entry.
2. Run `python3 tests/run_tests.py` and make sure it passes.
3. Package the installable file (plugin files only):
   `zip -r study-arcade.plugin .claude-plugin/plugin.json commands skills README.md -x "*__pycache__*" "*/demo-work/site/*" "*/demo-work/build/*" "*/demo-work/shot_*"`
4. Commit, tag `vX.Y.Z`, and attach `study-arcade.plugin` to a GitHub Release.
5. Before submitting to any public plugin directory, add an icon (the license is PolyForm Noncommercial 1.0.0, see `LICENSE.md`).
