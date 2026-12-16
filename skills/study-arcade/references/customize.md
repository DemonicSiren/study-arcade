# Customizing a Study Arcade (profiles)

Every arcade is driven by a **profile**: a small JSON settings file. Start from a preset (see **Presets** below), change what you need, and save it. When building, write the active profile to `<work>/profile.json`. The build kit reads `arcade_name`, `units`, `exam.total`, `tabs`, `drugs.default_toggle`, `learner.tools`, `look.settings_code` and `challenge` from it. Everything else in the profile guides what Claude and the helpers write.

## Profile library
Students keep all their profiles in ONE file, **`study-arcade-profiles.json`**:
```json
{"active": "Patho", "profiles": {"Patho": {...}, "Pharm": {...}}}
```
(See `profiles-example.json`.)

**Finding the library, in this order:**
1. A profile or library the student pastes or attaches in this chat.
2. `study-arcade-profiles.json` in the student's Claude Project.
3. `study-arcade-profiles.json` inside the student's latest arcade artifact.
4. Nothing found → run **first-time setup** (below). It creates the library with one profile.

Save the library back to where it came from after every change. With no Project, save it as a file inside the arcade artifact.

**Managing profiles:**
- **Add:** "add a profile for <class>". Start from a preset or a copy of an existing profile, ask only what differs, and save it under the new name.
- **Import:** accept any of these:
  - a `STUDYPROFILE-…` code (base64 of the profile JSON);
  - pasted JSON;
  - an attached .json file;
  - the code from someone's arcade (⚙️ Settings → 📋 Arcade profile);
  - a code from the in-page **🧩 Make a profile** form (⚙️ Settings). Its `units` are empty and `exam.blueprint` is `ask`, so ask for the units and split when building that class's first arcade.

  Validate the keys against the table below, fill gaps from the matching preset, show a short summary, and save. Ask before overwriting an existing name.
- **Export:** give the `STUDYPROFILE-…` code (base64 of the profile JSON), plus a .json file on request.
- **Switch / rename / delete:** change `active` or the names. Confirm before deleting.

**Question fix log.** Keep `fixlog.json` (Claude's decisions on 🛠️ reported questions, keyed by question id) next to the profile in the library, and copy it into the work folder before every build so fixed questions stay fixed and removed ones never come back. Settings codes (`STUDYARCADE-`) and fix codes (`STUDYFIX-`) carry `"version": 2`.

## First-time setup (two short rounds)
**Round 1, the course** (one AskUserQuestion call):
1. **Subject / preset**: Nursing course · Anatomy & Physiology · Another science · Any other course. For a nursing course, use the course name they type or ask one quick follow-up: Pathophysiology · Pharmacology · Med-Surg · Mental Health (→ `nursing-patho` / `nursing-pharm` / `nursing-med-surg` / `nursing-mental-health`; any other nursing course starts from `nursing-med-surg`). Another science → `sciences`; anything else → `general`.
2. **What's on the test**: My highlighted slides + teacher's questions · Every slide · A topic list I'll give you.
3. **Drugs** (nursing only): Classes only · Generic names (only ones on my slides) · Both, with a toggle.
4. **Extras**: Games · Mock exam · Classmates' study guides tab · NCLEX/clinical question styles (multi-select).

**Round 2, how they learn:** two select-all-that-apply questions over the 8 Learning Tools groups, plus a free-text "How do you learn best?" question. If the question tool has no free-text field, ask that one in plain chat. `learning-tools.md` gives the recommended tools for each group and how to tailor content to the answer.

Then show a 3–4 line summary and save the profile. Tell the student every setting can be changed later, and every tool in ⚙️ Settings → 🧰 Learning Tools.

## Every option
| Key | What it changes | Values |
|---|---|---|
| `preset` | Which preset the profile started from (used to fill gaps on import) | `nursing-patho` · `nursing-pharm` · `nursing-med-surg` · `nursing-mental-health` · `anatomy` · `sciences` · `general` · your own |
| `arcade_name` | Page title and heading (build reads it) | text |
| `subject` | Wording in notes and setup | text |
| `units` | The chapters/systems on this exam (build reads it). Each item: `id` (number used in helper files `out/S{id}.json` and the questions' `c`), `name` (shown on chips, emoji welcome), `topics`, `source` (e.g. "Ch 12"), `questions` (how many on the exam), optional `color` | list. If empty, units are found from `out/S*.json` and `exam.total` is split evenly |
| `exam.total` | Total questions on the real exam (build reads it) | number |
| `exam.blueprint` | Human-readable split, or `ask` to ask the student, then fill `units[].questions` | text / `ask` |
| `exam.mock_minutes` | Default mock-exam length (the student can change it on the page) | number / `ask` |
| `learner.adhd_friendly` | Short bullets, bold keywords, tables, small timed blocks, ⭐ minimum-day block | true/false |
| `learner.study_block_minutes` | Size of each study-timeline block | number |
| `learner.blocks_per_day` | How many blocks a day the timeline aims for | text, e.g. `"3-5"` |
| `learner.categories` | Learning Tools groups they picked: `visual`, `audio`, `focus`, `time`, `sensory`, `memory`, `math`, `motor`, `writing`, `language`, `structure` | list |
| `learner.tools` | Tools switched on from the start (build reads it; see `learning-tools.md`) | `{"readbtn":true,"xtime":"1.5",…}` |
| `learner.how_i_learn` | Their own words on how they learn best; used to tailor the content | text |
| `scope.mode` | What counts as test material | `highlighted` · `all-slides` · `topic-list` |
| `scope.read_slide_pictures` | Pull text from images on in-scope slides into 🖼️ boxes | true/false |
| `scope.exclude_topics` | Topics to leave out (e.g. pediatrics) | list |
| `scope.notes`, `drugs.notes` | Explanations for humans only | text |
| `source_priority` | Who wins when sources disagree (⚠️ flags + "📌 Know both") | ordered list |
| `drugs.content` | What gets written: classes, generic names, both, or no drug content | `classes` · `names` · `both` · `none` |
| `drugs.default_toggle` | What the page shows first; students can switch in ⚙️ Settings → 💊 Drugs (build reads it) | `cls` · `name` · `both` |
| `drugs.names_only_if_listed` | Only generic names that appear in the course material | true/false |
| `questions.styles` | Question styles to write | list |
| `questions.options_per_question` | Must stay **4**: the quiz engine only accepts 4-option questions | 4 |
| `questions.longest_correct_max` | Max share of questions where the right answer is the longest option | 0–1 |
| `questions.teacher_questions_verbatim` | Use the teacher's own questions word for word | true/false |
| `tabs.<id>` | Turn tabs on/off (build reads it). Ids: plan, notes, guides, lec (Lectures), sprint, test, cpq (Nurse Challenge), ncx (NCLEX/ATI), weak, mock, trap, cheat, flash, hacks, games, terms. `settings` can't be turned off. Leave `lec` on unless the student asks, even with no lecture files: they add recordings in the page. Turning a tab off also removes every button that jumps to it | true/false |
| `challenge.tab`, `.why`, `.scenario` | Rename the 🩺 Nurse Challenge tab and its two modes (build reads it). `why_short` / `scenario_short` are the shorter Sprint button labels; `why_how` / `scenario_how` replace the tip shown under each mode. Plain text only | e.g. mental health: `"scenario": "💬 Therapeutic Response"` |
| `style_notes` | Extra writing rules for Claude and every helper (layout per topic, language to use) | text |
| `version` | Profile schema version. Current: `2`. On import of an older profile (no version), fill missing keys from the matching preset, drop unknown `learner.tools` ids, and set 2 | number |
| `formulas` | Course-given conversions and formulas for the 📏 Formulas tool: `[["label","formula"]]` | list |
| `learner.home_language` | Optional. Helpers add a translated meaning (`hl`) to each glossary term, shown under the English meaning | text |
| `debriefs` | Saved `STUDYDEBRIEF-` results from past exams (topics, styles, what felt unprepared); weight the next arcade toward them | list |
| `glossary.starter` | Starting running glossary (`references/glossary.json` = 3,200+ nursing terms; `empty` = start fresh) | path / `empty` |
| `glossary.new_terms_rule` | Show each new batch under 🆕 New terms until the next batch | true/false |
| `glossary.extra_lists` | Extra glossary categories with their own toggles | list |
| `look.settings_code` | A `STUDYARCADE-…` code that becomes the page's default look: theme, colorblind mode, text size, highlights, saved themes, drug toggle and Learning Tools (build reads it) | code |
| `sources.*` | Optional inputs to look for | `optional` / `off` |
| `custom_tabs` | Optional. Starting buttons for ⚙️ 🧩 My tabs & links (the student can change them). Each: `id`, `e` (emoji), `n` (name), `type` (`link` or `page`), `url` (https), and for pages `notes`, `links` ([{`l`,`u`}]), `embed` | list |
| `publishing.public_and_private_copies` | Keep a shareable public link plus a private copy | true/false |

Defaults set by the profile only apply until the student changes something. After that, their own saved (and synced) settings win.

## Drug markup (so the 💊 toggle works)
Write every drug mention that has a name as:

`<span class="rx"><span class="rxc">ACE inhibitors</span><span class="rxn"><span class="rxp"> (</span>lisinopril<span class="rxp">)</span></span></span>`

- **Order:** class first, then the generic name.
- **Where:** notes, questions, options, rationales, flashcards and glossary definitions.
- **No name listed:** write the class only, with no markup.
- **`drugs.content: classes`:** write classes only. The toggle's note then explains there's nothing to switch.
- **Brand names:** only if the course material uses them.

## Presets
| Preset | For | What's different |
|---|---|---|
| `nursing-patho` | Nursing: Pathophysiology | Highlighted slides, drug classes + names, 🔍 Patho Detective / 🩺 Clinical Nurse, 3,200+ term starter glossary |
| `nursing-pharm` | Nursing: Pharmacology | 💊 toggle opens on Names; drug-class, adverse-effect, hold-parameter and teaching questions; optional dosage calculations; 🔍 Mechanism Detective / 🩺 Safe Med Challenge; extra list "Drug suffixes" |
| `nursing-med-surg` | Nursing: Medical-Surgical (and other nursing courses) | Priority, see-first and delegation questions; 🩺 Priority Challenge; extra list "Normal lab values" |
| `nursing-mental-health` | Nursing: Mental Health / Psychiatric | Therapeutic-communication, safety, psych-med and legal/ethical questions; 🧠 Why Detective / 💬 Therapeutic Response; person-first language; extra lists "Therapeutic communication", "Defense mechanisms", "Legal & ethical terms" |
| `anatomy` | Anatomy & Physiology | No drugs; Nurse Challenge and NCLEX tabs off; identify-the-structure and trace-the-pathway questions; reads slide diagrams; extra lists "Directional terms", "Word roots, prefixes & suffixes", "Body regions & planes" |
| `sciences` | Biology, chemistry, microbiology, physics | No drugs; Nurse Challenge and NCLEX tabs off; graph/data and worked-calculation questions; extra list "Units & formulas" |
| `general` | Any other course | Every slide in scope, no drugs, empty glossary |

Extra glossary lists start empty unless the starter glossary already has them (Acronyms, Nursing basics, Body positions). Fill them from the course material as the arcade is built.

## Making a new preset
Copy a preset, rename `preset`, change values, and save it next to the others (or in your Project).
