# 🧰 Learning Tools (accessibility & learning styles)

Every arcade's ⚙️ Settings has a **🧰 Learning Tools** card: 8 groups, each tool its own switch or choice. Students can mix tools from any group, and their choices sync with their settings. The profile can switch tools on from the start with `learner.tools` (e.g. `{"readbtn": true, "xtime": "1.5", "breaks": "30"}`).

## Setup questions (second AskUserQuestion call in first-time setup)
1. **"Which of these would help you study? (select all that apply)"** (multiSelect): 👁️ Reading & visual · 👂 Listening · 🎯 Focus & attention · ⏱️ Extra time & test anxiety
2. **"Any of these too? (select all that apply)"** (multiSelect): 🌿 Sensory & calm · 🧠 Memory & organization · 🔢 Math & numbers · ✋ Motor & touch
3. **"In your own words, how do you learn best?"** (`kind: "text"`; if the question tool has no free-text field, ask this in plain chat). Placeholder: *e.g. "I have dyslexia; I remember stories and pictures; long paragraphs lose me; I need extra time on tests."*

Save the picked groups in `learner.categories` and the text in `learner.how_i_learn`. For each picked group, switch on its **recommended tools** (below) in `learner.tools`. Tell the student they can change any tool in ⚙️ Settings → 🧰 Learning Tools.

**Recommended starting tools per group:** `visual` → easyfont, spacing, narrow, ruler; `audio` → readbtn, rate=1; `focus` → focusmode, onenote, spot, breaks=30; `time` → xtime=1.5, hideclock, gentle, breathe; `sensory` → calm, mute, soft; `memory` → resume, daily; `math` → calc; `motor` → bigtap, keys.

## Using "how I learn best" to tailor content
Read `learner.how_i_learn` before writing anything, and pass it to every content helper. Examples:
- "visual / pictures": more comparison tables, flow-style step lists (A → B → C), 🖼️ boxes, color-coded chips.
- "stories / real patients": turn mnemonics into mini-stories, and open each disease with a one-line patient vignette.
- "hearing it / audio": switch on `readbtn` (+ `autoread` if they want), and write notes in full spoken-style sentences that read well aloud.
- "dyslexia / reading is hard": shorter sentences, no dense paragraphs, plain words first (term in bold + plain meaning).
- "hands-on / doing": more games (sort, tidy), more sprints, and "try it" questions right after each note.
- "anxiety": gentle feedback, untimed or extra time, encouraging cheat-sheet tone, a Mock Exam with breathing resets on.
- "dyscalculia / math": worked examples with every step written out, units on every line, calculator on.
- "ADHD": the default arcade style (short chunks, small timed blocks, ⭐ minimum-day blocks, quiz right after reading).
Never write a diagnosis into anything the student didn't ask for; use their words only to tailor the arcade.

## Every tool

### 👁️ Reading & visual (`visual`)
_For: Dyslexia, low vision, visual stress, losing your place while reading_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `easyfont` | Easy-read font | Rounder, heavier letters that are easier to tell apart | on/off |
| `spacing` | Extra spacing | More space between letters, words and lines | on/off |
| `narrow` | Shorter lines | Narrower text so your eyes don't lose the line | on/off |
| `tint` | Reading tint | A soft colored overlay that can cut glare and visual stress | (none)=Off / `cream`=Cream / `blue`=Blue / `green`=Green / `rose`=Rose |
| `ruler` | Reading ruler | A highlight band that follows your finger or mouse | on/off |
| `wordbold` | Bold word starts | Bolds the first part of each word in notes to guide your eyes | on/off |

### 👂 Listening (`audio`)
_For: You learn best by hearing it, or reading is tiring_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `readbtn` | 🔊 Read-aloud buttons | A speaker button on every note section and question | on/off |
| `autoread` | Auto-read questions | Each new quiz question and its options are read out loud | on/off |
| `rate` | Speaking speed | How fast the read-aloud voice talks | `0.8`=Slow / `1`=Normal / `1.2`=Faster / `1.5`=Fast |
| `visalert` | Visual alerts | Flash the screen when a timer ends (on top of, or instead of, sound) | on/off |

### 🎯 Focus & attention (`focus`)
_For: ADHD, getting distracted, too much on the screen_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `focusmode` | Quiz focus mode | Hides the header, tabs and toolbars while you answer questions | on/off |
| `onenote` | One section at a time | Opening a note section closes the others | on/off |
| `spot` | Spotlight | Dims everything except the note section you have open | on/off |
| `breaks` | Break reminders | A friendly nudge to stand up and stretch | (none)=Off / `20`=Every 20 min / `30`=Every 30 min / `45`=Every 45 min |

### ⏱️ Time & test anxiety (`time`)
_For: Processing speed, extended-time accommodations, test anxiety_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `xtime` | Extra time | Stretches sprint, quiz and mock exam timers | (none)=Standard / `1.5`=1.5× time / `2`=2× time / `off`=Untimed |
| `hideclock` | Hide the clock | Keeps timing in the background without a countdown in your face | on/off |
| `gentle` | Gentle feedback | Wrong answers get a calm color instead of red | on/off |
| `breathe` | 🫁 Breathe button | A floating button for a 1-minute box-breathing break any time | on/off |

### 🌿 Sensory & calm (`sensory`)
_For: Autism, sensory sensitivity, migraines, overwhelm_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `calm` | Reduce motion | Turns off animations and moving effects | on/off |
| `mute` | Mute sounds | No beeps or sound effects | on/off |
| `novib` | No vibration | Phone won't buzz when timers end | on/off |
| `soft` | Softer colors | Tones down bright, saturated colors | on/off |
| `hidexp` | Hide points & streaks | Removes XP, streak and best-score counters | on/off |

### 🧠 Memory & organization (`memory`)
_For: Executive function, forgetting where you were, getting started_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `resume` | Pick up where I left off | Remembers your last tab and spot and offers to take you back | on/off |
| `daily` | Today's review | A button on Game Plan that mixes your weak spots with fresh questions | on/off |

### 🔢 Math & numbers (`math`)
_For: Dyscalculia, dosage or lab-value math_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `calc` | 🧮 Calculator | A floating calculator you can open on any tab | on/off |

### ✋ Motor & touch (`motor`)
_For: Fine-motor difficulty, tremor, small screens_

| Tool id | Tool | What it does | Values |
|---|---|---|---|
| `bigtap` | Bigger buttons | Larger buttons and answer choices that are easier to tap | on/off |
| `keys` | Keyboard shortcut hints | Shows the keys you can use instead of tapping | on/off |

## Notes
- Read-aloud uses the browser's built-in speech (no sign-in needed); if a browser has none, the student sees a short notice.
- Extra time multiplies every timed quiz and the mock exam (`off` = untimed). The clock can be hidden while timing continues.
- Focus mode hides menus only while a question is on screen; a 👁️ "Show menus" button lets students out any time.
- Font: the easy-read font uses Atkinson Hyperlegible / Lexend if installed, otherwise Verdana/Tahoma (no downloads).
- These tools support learning; they don't replace official accommodations from the school's disability office.
