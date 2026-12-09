# Changelog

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
1. **Accessibility review:**
   - check the Learning Tools against published guidance (e.g. British Dyslexia Association style guide, WCAG 2.2);
   - add an optional bundled dyslexia-friendly webfont if the artifact CSP allows;
   - test read-aloud on iOS/Android.
2. **More presets:** nursing-pharm (names toggle default, drug-suffix glossary list), med-surg, anatomy, general sciences.
3. **Light-mode audit** of every game and the mock exam review screen; add a screenshot test per theme.
4. **In-page profile maker:** a guided form in ⚙️ Settings that outputs a `STUDYPROFILE-` code.
5. **Spaced repetition:** due-dates for flashcards and weak spots, feeding 📅 Today's review.
6. **LICENSE** (owner's choice), an icon, then **publish** to a plugin marketplace once stable.
