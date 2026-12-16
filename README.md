# 🎮 Study Arcade

> Customizable Claude plugin that turns lecture slides, teacher practice questions and study guides into an interactive, accessibility-first "Study Arcade": notes, practice and mock exams, flashcards, games, a growing glossary, 72 learning tools, 20 themes and synced progress. Profile-based for any course; nursing preset included.

Give Claude your lecture slides, your teacher's practice questions and anything else you have. It builds one study page for your exam, made for short, focused study sessions:

- 🎯 A study timeline that counts down to your exam, plus 📊 your progress
- 📖 Notes from your slides (⭐ = what you highlighted), with 📚 classmates' guides kept separate
- 🎙️ A Lectures tab: add your recordings, play them back, pin key moments and keep the transcript beside them. Recordings stay on your device. Recording and transcribing inside the page need the arcade opened as a file in a computer's browser, because Claude's pages can't use the microphone.
- ⚡ Sprints, 📝 practice exams (your exam's split, a preset size, or type any number), 🧘 a mock exam where you pick chapters and question counts or percentages, 🎯 weak-spot drills
- 🩺 Clinical and 🏥 NCLEX-style questions (nursing preset), ⚠️ trap sheet, 🌙 cheat sheet
- 🃏 Flashcards, 💡 memory hacks, 🕹️ 7 study games
- 🔤 A running glossary that grows with every exam (the nursing preset starts with 3,200+ terms). Tap any highlighted word for its definition.
- 🧰 **Learning Tools**: 72 accessibility and learning-style tools in 11 groups, each with its own switch, plus one-tap bundles
- ⚙️ 20 themes (14 dark, 6 light), colorblind mode, make-your-own themes, a 💊 drug display toggle (classes / generic names / both), and settings plus scores that follow your Claude account

Everything is controlled by a **profile**: your course's units, what counts as test material, how drugs are shown, which tabs and question styles you get, and how you learn. Seven presets come with it: **Nursing: Pathophysiology**, **Nursing: Pharmacology**, **Nursing: Med-Surg**, **Nursing: Mental Health**, **Anatomy & Physiology**, **General Sciences** and **General (any course)**. You can keep several profiles (one per class), add new ones, import a friend's, and switch between them.

**A few words used here:** a **plugin** is an add-on that teaches Claude a new skill. An **artifact** is a web page Claude makes and saves to your account (your arcade is one). **Claude Code** is Claude's coding workspace; you only need it if you want to change the plugin itself.

---

## 💜 Where this came from

Study Arcade started as one student's study tool. Before every exam, that student turned lecture slides, a teacher's practice questions and their own notes into something they could actually stick with: short, focused sessions, a quick quiz right after each reading, games for when focus ran out, and a countdown that kept the exam date real. Exam by exam, that page grew into what you see here.

The nursing preset is the version built for those first classes. The profiles, presets and 72 learning tools came next, so that any student, in any course and with any way of learning, can have an arcade shaped around them.

### 🤖 Made with Claude, finished by hand

Study Arcade was built in partnership with Claude, Anthropic's AI assistant. Claude wrote much of the code and instructions; DemonicSiren directed every step, decided what it should do and how it should feel, and chose what made the cut. Each release is finalized and personally tested by DemonicSiren in real study sessions before it's shared, backed by automated tests that check every tab, preset, tool and game on desktop and phone.

### 🤝 Build on it

Made your own version? Please credit DemonicSiren and link back to this repo. Have an idea or a fix, big or small? [Leave it as an issue](https://github.com/DemonicSiren/study-arcade/issues). Every idea is welcome!

## 📥 How to install

**You need:** a Claude account and a computer (claude.ai in a browser, or the Claude desktop app). Install on a computer. Once installed, the plugin is saved to your Claude account.

> Menu names in Claude can change. If a button below is worded a little differently, look for the closest match on the **Plugins** page. (Steps written December 2026.)

1. **Download the plugin file.** On this GitHub page, open **Releases** on the right and download `study-arcade.plugin`. Save it somewhere easy to find, like Downloads.
2. **Open Customize.** In Claude, click **Customize** in the left sidebar.
3. **Go to Plugins.** Click **Plugins**.
4. **Choose upload.** Click the button to add a plugin and pick the **upload** option (in the desktop app: **Add plugin → Upload plugin**).
5. **Pick the file.** Select `study-arcade.plugin`. If the file picker only accepts `.zip` files, rename a copy to `study-arcade.zip` (it's already a zip inside) and pick that.
6. **Confirm.** Claude reminds you to install only plugins you trust. This one contains instructions, a glossary and page-building scripts. It has no connectors and nothing that runs on its own.
7. **Check it worked.** **study-arcade** now shows in your Plugins list. Start a new chat and type `/study-arcade:start`.

**Using Claude Code?** `/plugin marketplace add DemonicSiren/study-arcade`, then `/plugin install study-arcade@study-arcade`.

**Using ChatGPT instead?** Download `study-arcade-chatgpt.zip` from **Releases**, then in ChatGPT on the web choose **Plugins → Add ZIP file**. The steps and what's different are in [`chatgpt/README.md`](chatgpt/README.md).

**No Releases yet?** Click the green **Code** button → **Download ZIP** and unzip it. Open the unzipped folder (it's named like `study-arcade-main`), select **`.claude-plugin`, `commands`, `skills` and `README.md`**, and compress those four into a zip. Upload that zip in step 5. (On a Mac, press Cmd+Shift+. in Finder to see the hidden `.claude-plugin` folder.)

## ▶️ How to use it

**New?** Follow the step-by-step [🚀 Getting Started guide](docs/getting-started.md).

1. Start a new chat and type **`/study-arcade:start`**, or just say: *"Make me a study arcade for my next exam."*
2. Claude **guides you through 5 short steps** and shows where you are (**Step 2 of 5**). It says what to bring, offers a 1-minute **demo** with made-up material, and reads your uploads so it only asks what it can't work out. The recommended answer always comes first.
3. Upload your **slides** (highlight what your teacher stressed), your teacher's **practice questions**, and anything else you have: classmates' guides, lecture transcripts, 🎙️ Lecture Companion notes.
4. Claude confirms your class, units and exam date, asks how you learn, then builds while posting progress (10–30 minutes).
5. Open your arcade. A **👋 1-minute tour** starts the first time, and the 🎯 Game Plan has a **✅ Start here** checklist. Replay the tour any time in ⚙️ Settings › 👋 Getting started.
6. **Next lecture or exam:** `/study-arcade:update`. Your settings, scores and glossary carry over, and new words show up under 🆕 New terms.

| Command | What it does |
|---|---|
| `/study-arcade:start` | Guided setup (or a demo first) |
| `/study-arcade:update` | Add a lecture, chapter or more questions |
| `/study-arcade:profile` | Switch classes, add one, import or share settings |
| `/study-arcade:help` | What it can do |

## 🧰 Learning Tools

Open ⚙️ **Settings → 🧰 Learning Tools** in any arcade. Mix and match from any group; your choices follow your account.

| Group | Who it helps | Tools |
|---|---|---|
| 👁️ Reading & visual | Dyslexia, low vision, visual stress | Easy-read font, extra spacing, shorter lines, reading tint (cream/blue/green/rose), reading ruler, bold word starts |
| 👂 Listening | Learn by hearing, reading fatigue | 🔊 Read-aloud buttons, auto-read questions, speaking speed, visual alerts |
| 🎯 Focus & attention | ADHD, distraction | Quiz focus mode, one section at a time, spotlight, break reminders |
| ⏱️ Time & test anxiety | Processing speed, extended time, anxiety | Extra time (1.5×, 2×, untimed), hide the clock, gentle feedback, 🫁 breathe button |
| 🌿 Sensory & calm | Autism, sensory sensitivity, migraines | Reduce motion, mute sounds, no vibration, softer colors, hide points & streaks |
| 🧠 Memory & organization | Executive function | Pick up where I left off, today's review |
| 🔢 Math & numbers | Dyscalculia, dosage math | 🧮 Calculator |
| ✋ Motor & touch | Fine-motor difficulty, small screens | Bigger buttons, keyboard shortcut hints |

These tools support studying. They don't replace official accommodations from your school's disability services office.

## 🧩 Profiles: customize, add, import, share

Say any of these in a chat with the plugin installed:

| You say | What happens |
|---|---|
| "Set up my study arcade profile" | First-time setup (two short rounds) |
| "Add a profile for my Pharmacology class" | Makes a new profile from a preset or a copy of one you have, asking only what's different |
| "Switch to my Pharm profile" | Uses that profile for the next arcade |
| "Show my profiles" / "Rename…" / "Delete…" | Manages your profiles (asks before deleting) |
| "Export my Patho profile" | Gives you a profile code (starts with `STUDYPROFILE-`) you can send a friend |
| "Import this profile: STUDYPROFILE-…" (or attach the .json file) | Checks it, fills any gaps, shows a summary and saves it |
| "Change my profile: drugs = classes only, no games" | Edits the profile and rebuilds if needed |

Every arcade also shows its profile code under ⚙️ Settings → **📋 Arcade profile**, with a copy button, so a friend can import your setup. To set up another class without chatting, open ⚙️ Settings → **🧩 Make a profile**, answer a few questions, copy the code and tell Claude "import this profile".

**What you can change:** subject and name, your course's units and question split, ADHD-friendly layout, study-block length, what counts as test material (highlighted slides / every slide / a topic list), topics to skip, which source wins when they disagree, drug display, question styles, every tab on or off, the starting glossary, extra term lists, your Learning Tools, and the default look. The full list is in [`skills/study-arcade/references/customize.md`](skills/study-arcade/references/customize.md). Examples are in [`skills/study-arcade/references/profiles-example.json`](skills/study-arcade/references/profiles-example.json).

## 🛠️ Troubleshooting

- **The microphone doesn't work in my arcade, even though it's allowed on my phone.** It isn't your settings. Claude shows pages in a frame that blocks the microphone on every device. Record with your phone's own recorder (Voice Memos on iPhone and iPad), save it to Files, then tap 🎙️ Lectures → 📁 Add recordings.
- **No Customize or Plugins option:** update the Claude desktop app or refresh claude.ai. On work or school accounts, an admin may block uploading your own plugins; ask them, or use a personal account.
- **Upload rejected:** try the `.zip` rename in step 5, and make sure `.claude-plugin` is at the top level of the zip, not inside another folder.
- **The skill doesn't show in the / menu:** start a new chat after installing.
- **SimpleNursing (optional):** sign in to SimpleNursing yourself in Claude's built-in browser (desktop app) before asking. Claude never types passwords.
- **Remove the plugin:** Customize → Plugins → open study-arcade → Remove.

## 🎙️ Lecture Companion
[`lecture-companion/`](lecture-companion/) is a separate one-file page for following along in class: load your slides as a text deck, edit, cross out and highlight lines, record the lecture with "Teacher stressed this" timestamps, log slide errors, and save your notes plus audio. Open it at https://demonicsiren.github.io/study-arcade/ (served from the `gh-pages` branch; copy changes there when you update it), or open `lecture-companion/index.html` in Chrome. Its saved notes file can be added to an arcade's 🎬 Study Studio as a source.

## 🔒 Privacy
This repo contains no personal data, and `.gitignore` keeps profiles, settings codes, progress, course files (slides, teacher questions, guides) and logins out of commits. Your study data lives in your own Claude account and arcade pages.

---

## For developers

**Install from GitHub as a plugin marketplace.** This repo includes `.claude-plugin/marketplace.json`:
- Claude (where adding a marketplace from a Git repository is available): Customize → Plugins → add marketplace → `DemonicSiren/study-arcade` → install **study-arcade**.
- Claude Code: `/plugin marketplace add DemonicSiren/study-arcade`, then `/plugin install study-arcade@study-arcade`.

**Keep building it in Claude Code.** Open (clone) this repo in Claude Code at claude.ai/code or in the terminal, and run **`/continue-arcade`**. Claude reads `CLAUDE.md` and `docs/HANDOFF.md`, runs the tests, and picks up from "Next up" in `docs/CHANGELOG.md`. To run the tests yourself: `python3 tests/run_tests.py`.

### 📁 What's inside
```
(repo root = the plugin)
├── .claude-plugin/
│   ├── plugin.json                ← name, version, description
│   └── marketplace.json           ← lets the repo be added as a marketplace
├── README.md                      ← this guide
├── commands/                      ← /study-arcade:start, :update, :profile, :help
├── skills/study-arcade/
│   ├── SKILL.md                   ← instructions Claude follows
│   └── references/
│       ├── onboarding.md          ← the guided start (5 steps, what to ask, progress updates)
│       ├── demo-work/             ← made-up sample data ([Sample]) for the demo and the tests
│       ├── customize.md           ← every profile option + the profile library
│       ├── learning-tools.md      ← the 72 tools, setup questions, tailoring guide
│       ├── presets/               ← 7 presets (nursing patho/pharm/med-surg/mental health, anatomy, sciences, general)
│       ├── profiles-example.json  ← example library (Patho, Pharm, General)
│       ├── features.md            ← tab-by-tab specs
│       ├── sources.md             ← lectures, ChatGPT links, SimpleNursing, YouTube
│       ├── glossary.json          ← starter glossary (3,227 terms)
│       ├── glossary-README.md
│       ├── starter-settings.md    ← default look + settings code
│       └── build-kit/             ← the page builder, feature modules and helper scripts
├── CLAUDE.md                      ← developer guide (for Claude Code)
├── .claude/commands/continue-arcade.md
├── docs/                          ← getting-started.md, HANDOFF.md, CHANGELOG.md, watch/
└── tests/run_tests.py
```

## 📜 License
[PolyForm Noncommercial 1.0.0](LICENSE.md): free to use, change and share your own additions for noncommercial purposes (studying, teaching, schools). Selling it or using it commercially is not allowed.
