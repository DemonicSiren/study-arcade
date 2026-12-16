# 🧰 Learning Tools (accessibility & learning styles)

Every arcade's ⚙️ Settings has a **🧰 Learning Tools** card: 11 groups and 72 tools, each tool its own switch or choice. Students can mix tools from any group, and their choices sync with their settings. The profile can switch tools on from the start with `learner.tools` (e.g. `{"readbtn": true, "xtime": "1.5", "breaks": "30"}`).

## Setup questions (second AskUserQuestion call in first-time setup)
1. **"Which of these would help you study? (select all that apply)"** (multiSelect): 👁️ Reading & visual · 👂 Listening · 🎯 Focus & attention · ⏱️ Extra time & test anxiety
2. **"Any of these too? (select all that apply)"** (multiSelect): 🌿 Sensory & calm · 🧠 Memory & organization · 🔢 Math & numbers · ✋ Motor & touch
3. **"And these? (select all that apply)"** (multiSelect): ✍️ Writing & typing · 🗣️ Language & vocabulary · 🧩 Big picture & structure
4. **"In your own words, how do you learn best?"** (`kind: "text"`; if the question tool has no free-text field, ask this in plain chat). Placeholder: *e.g. "I have dyslexia; I remember stories and pictures; long paragraphs lose me; I need extra time on tests."*

Save the picked groups in `learner.categories` and the text in `learner.how_i_learn`. For each picked group, switch on its **recommended tools** (below) in `learner.tools`. Tell the student they can change any tool in ⚙️ Settings → 🧰 Learning Tools.

**Recommended starting tools per group:** `visual` → easyfont, spacing, narrow, ruler; `audio` → readbtn, rate=1; `focus` → focusmode, onenote, spot, breaks=30; `time` → xtime=1.5, hideclock, gentle, breathe; `sensory` → calm, mute, soft; `audio` also gets follow; `memory` → resume, daily, spaced; `math` → calc, steps, formulas, rangebar; `motor` → bigtap, keys; `writing` → voice, spellok, wordbank; `language` → preview, simpler, keywords; `structure` → bigpicture, patterns, talkthru.

The card also has one-tap **bundles** named by need ("Reading is tiring", "I lose focus", "Tests make me anxious", "Math is hard", "Words trip me up", "Writing is hard", "Big picture is hard") that switch on a group's recommended tools, and a **Try it** button on every tool row (on for 20 s).

## Using "how I learn best" to tailor content
Read `learner.how_i_learn` before writing anything, and pass it to every content helper. Examples:
- "visual / pictures": more comparison tables, flow-style step lists (A → B → C), 🖼️ boxes, color-coded chips.
- "stories / real patients": turn mnemonics into mini-stories, and open each disease with a one-line patient vignette.
- "hearing it / audio": switch on `readbtn` (+ `autoread` if they want), and write notes in full spoken-style sentences that read well aloud.
- "dyslexia / reading is hard": shorter sentences, no dense paragraphs, plain words first (term in bold + plain meaning).
- "hands-on / doing": more games (sort, tidy), more sprints, and "try it" questions right after each note.
- "anxiety": gentle feedback, untimed or extra time, encouraging cheat-sheet tone, a Mock Exam with breathing resets on.
- "dyscalculia / math": worked examples with every step written out, units on every line, calculator on.
- "spelling / handwriting / typing is hard": turn on spellok and voice; prefer tap answers over typing.
- "big picture / main idea / diagrams confuse me": write a big line and rule cards for every section; describe every diagram in words (talk).
- "vocabulary / wording / language": write simple versions and words previews for every section; keep question stems short.
- "ADHD": the default arcade style (short chunks, small timed blocks, ⭐ minimum-day blocks, quiz right after reading).
Never write a diagnosis into anything the student didn't ask for; use their words only to tailor the arcade.

## Every tool
"Needs content" names the helper field (RULES_content_helpers.md) the tool reads; without it the tool shows nothing and does not error.

### 👁️ Reading & visual (`visual`)
_For: Dyslexia, low vision, visual stress, losing your place while reading_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `easyfont` | Easy-read font | Rounder, heavier letters that are easier to tell apart | on/off |  |
| `spacing` | Extra spacing | More space between letters, words and lines | on/off |  |
| `narrow` | Shorter lines | Narrower text so your eyes don't lose the line | on/off |  |
| `tint` | Reading tint | A soft colored overlay that can cut glare and visual stress | (none)=Off / `cream`=Cream / `blue`=Blue / `green`=Green / `rose`=Rose |  |
| `ruler` | Reading ruler | A highlight band that follows your finger or mouse | on/off |  |
| `wordbold` | Bold word starts | Bolds the first part of each word in notes to guide your eyes | on/off |  |
| `syllables` | 🔤 Syllables & word parts | Glossary pop-ups and 🔤 Terms show how to say a word, its parts, and a slow 🔊 | on/off | glossary syl, parts |
| `gradient` | 🌈 Line color guide | Each line of notes and questions fades into a color, so your eyes find the next line | on/off |  |
| `declutter` | 🧹 Declutter | Hides extra chips, header stats and decoration; one calm panel color | on/off |  |
| `mask` | 🎭 Reading mask | Dims the whole screen except a window that follows your finger or mouse | (none)=Off / `1`=1 line / `3`=3 lines |  |
| `describe` | 🖼️ Picture descriptions | Shows what each 🖼️ slide picture shows, in words, with a 🔊 button | on/off | .pic data-desc |

### 👂 Listening (`audio`)
_For: You learn best by hearing it, or reading is tiring_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `readbtn` | 🔊 Read-aloud buttons | A speaker button on every note section and question | on/off |  |
| `autoread` | Auto-read questions | Each new quiz question and its options are read out loud | on/off |  |
| `rate` | Speaking speed | How fast the read-aloud voice talks | `0.8`=Slow / `1`=Normal / `1.2`=Faster / `1.5`=Fast |  |
| `visalert` | Visual alerts | Flash the screen when a timer ends (on top of, or instead of, sound) | on/off |  |
| `audiocards` | 🎧 Listen-only flashcards | A Listen mode on Flashcards: the front is read out, you say the answer, then flip to hear the back | on/off |  |
| `follow` | ✨ Follow along | Read-aloud highlights each word (or sentence) as it is spoken | on/off |  |
| `replay` | ⏸️ Sentence pauses & replay | Read-aloud pauses between sentences; ⟲ repeats the last sentence | (none)=Off / `0.5`=Short pause / `1`=Long pause |  |
| `transcripts` | 📄 Video key points | A short key-points list for the videos that go with a note section | on/off | vo |
| `listen` | 🎧 Listen mode | A 🎧 button on each chapter reads all its sections in order, like a podcast | on/off |  |

### 🎯 Focus & attention (`focus`)
_For: ADHD, getting distracted, too much on the screen_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `focusmode` | Quiz focus mode | Hides the header, tabs and toolbars while you answer questions | on/off |  |
| `onenote` | One section at a time | Opening a note section closes the others | on/off |  |
| `spot` | Spotlight | Dims everything except the note section you have open | on/off |  |
| `breaks` | Break reminders | A friendly nudge to stand up and stretch | (none)=Off / `20`=Every 20 min / `30`=Every 30 min / `45`=Every 45 min |  |
| `just5` | ▶ Just 5 | A floating ▶ 5 button that starts a 5-question mini quiz, weak spots first | on/off |  |
| `onepage` | 🃏 One card at a time | Nurse Challenge, NCLEX topics, traps and memory hacks show one card with ← → buttons | on/off |  |
| `buddy` | Study buddy | Shows how many others are studying this arcade right now (a count, never names) | on/off |  |

### ⏱️ Time & test anxiety (`time`)
_For: Processing speed, extended-time accommodations, test anxiety_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `xtime` | Extra time | Stretches sprint, quiz and mock exam timers | (none)=Standard / `1.5`=1.5× time / `2`=2× time / `off`=Untimed |  |
| `hideclock` | Hide the clock | Keeps timing in the background without a countdown in your face | on/off |  |
| `gentle` | Gentle feedback | Wrong answers get a calm color instead of red | on/off |  |
| `breathe` | 🫁 Breathe button | A floating button for a 1-minute box-breathing break any time | on/off |  |
| `vistimer` | Visual timer | A pie that shrinks as time runs out, instead of numbers | on/off |  |

### 🌿 Sensory & calm (`sensory`)
_For: Autism, sensory sensitivity, migraines, overwhelm_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `calm` | Reduce motion | Turns off animations and moving effects | on/off |  |
| `mute` | Mute sounds | No beeps or sound effects | on/off |  |
| `novib` | No vibration | Phone won't buzz when timers end | on/off |  |
| `soft` | Softer colors | Tones down bright, saturated colors | on/off |  |
| `hidexp` | Hide points & streaks | Removes XP, streak and best-score counters | on/off |  |
| `noise` | Focus sounds | Soft background noise to cover distractions. Starts when you tap; Mute sounds silences it | (none)=Off / `brown`=Brown / `white`=White / `rain`=Rain |  |

### 🧠 Memory & organization (`memory`)
_For: Executive function, forgetting where you were, getting started_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `resume` | Pick up where I left off | Remembers your last tab and spot and offers to take you back | on/off |  |
| `daily` | Today's review | A button on Game Plan that mixes your weak spots with fresh questions | on/off |  |
| `spaced` | Spaced flashcards | Cards come back on a schedule (1 → 3 → 7 → 14 days); due cards first, then new ones | on/off |  |
| `confidence` | 😎 Confidence check | Before the answers unlock, tap how sure you are. Confident misses get extra practice and their own list at the end | on/off |  |
| `mistakes` | 🧩 My mistake patterns | Weak Spots sorts your misses into patterns (tricky wording, priority, traps, math) with a Drill button for each | on/off |  |
| `mathspiral` | 🧮 A little math every day | Mixes 2 untimed math problems into every Sprint and Today's review (when this arcade has math problems) | on/off | calc |
| `pretest` | 🎲 Guess first | Opening a note section starts with 3 quick guess questions (no score saved) | on/off | question topics |
| `whyprompt` | 🤔 Why? prompts | Tap-to-reveal 🤔 Why? questions under key facts | on/off | why |
| `braindump` | 🧠 Brain dump | A box at the end of each note section: type or say everything you remember, then see which key terms you left out | on/off |  |

### 🔢 Math & numbers (`math`)
_For: Dyscalculia, dosage or lab-value math_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `calc` | 🧮 Calculator | A floating calculator you can open on any tab | on/off |  |
| `steps` | Step-by-step math | Dosage problems show one step at a time, with units on every line. Tap "Next step" or try the step yourself | on/off | calc |
| `dimtrack` | Picture the math | Shows dosage math as a row of fraction tiles; units that cancel get crossed out | on/off | calc track |
| `rangebar` | Lab-value range bars | Every lab value gets a small low / normal / high bar with a dot for the number | on/off | labs + data-lab |
| `formulas` | 📏 Formula card | A floating button that opens your conversions and formulas | on/off | profile formulas (nursing fallback) |
| `unitcolor` | Color-coded units | mg, mcg, g, kg, mL, L, units, mEq and gtt each get their own color, so mixed-up units stand out | on/off |  |

### ✋ Motor & touch (`motor`)
_For: Fine-motor difficulty, tremor, small screens_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `bigtap` | Bigger buttons | Larger buttons and answer choices that are easier to tap | on/off |  |
| `keys` | Keyboard shortcut hints | Shows the keys you can use instead of tapping | on/off |  |
| `undo` | ↩ Undo a tap | In Learn mode, a 3-second Undo after you answer, in case you tapped the wrong one | on/off |  |
| `slowgames` | Slow games | No speed-up in Organ Blaster and no shrinking timer bar in Who's at Risk | on/off |  |

### ✍️ Writing & typing (`writing`)
_For: Spelling is hard, typing or handwriting is slow_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `spellok` | Forgive spelling | Typed answers count when they're close: "pyelonefritis" is right, and you see the correct spelling | on/off |  |
| `voice` | 🎤 Speak your answer | A microphone button on every typing box, using your browser's speech-to-text. Where the page can't use the microphone, it points to the keyboard's own microphone | on/off |  |
| `predict` | Word suggestions | While you type, matching glossary terms show up as chips you can tap | on/off |  |
| `wordbank` | Word-bank answers | Typing boxes get a row of words to tap instead of typing everything | on/off |  |

### 🗣️ Language & vocabulary (`language`)
_For: New vocabulary, long or tricky question wording_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `keywords` | 🔑 Mark key words | Highlights NOT, EXCEPT, LEAST, FIRST, BEST, MOST, PRIORITY and other words that change what a question asks | on/off |  |
| `twochoice` | ✌️ Two choices | In Learn mode, hides two wrong answers so you pick from two. Tap "Show all 4" any time | on/off |  |
| `preview` | 📖 Words to know | Each note section starts with its key words and plain meanings | on/off | words |
| `simpler` | 🗣️ Say it simpler | A button swaps a note section (or a practice question) for a plain-words version | on/off | simple, qs |

### 🧩 Big picture & structure (`structure`)
_For: Losing the main idea, diagrams are hard to follow_

| Tool id | Tool | What it does | Values | Needs content |
|---|---|---|---|---|
| `thinkaloud` | 🧭 How to think it through | After you answer, shows the reasoning steps that lead to the answer | on/off | think |
| `bigpicture` | 🎯 The point first | Each note section opens with its main idea in one line | on/off | big |
| `mustknow` | ✅ Must-know only | Hides nice-to-know details; a chip shows how many are hidden | on/off | .nice markup |
| `patterns` | 🔁 Rule cards | "If you see X → think Y" cards at the end of each section and in 💡 Memory Hacks | on/off | rules |
| `talkthru` | 💬 Diagrams in words | A sentence version under each table, flow chart and 🖼️ box | on/off | talk |
| `mindmap` | 🗺️ Mind maps | A 🗺️ Map button on each chapter in Study Notes; tap to expand, tap a leaf to jump | on/off | map |
| `sources` | 📍 Show sources | Small chips show where each fact came from (slide, teacher question, lecture) | on/off | data-src |

## Notes
- Read-aloud uses the browser's built-in speech (no sign-in needed); if a browser has none, the student sees a short notice.
- Extra time multiplies every timed quiz and the mock exam (`off` = untimed). The clock can be hidden while timing continues.
- Focus mode hides menus only while a question is on screen; a 👁️ "Show menus" button lets students out any time.
- Font: the easy-read font uses Atkinson Hyperlegible / Lexend if installed, otherwise Verdana/Tahoma (no downloads).
- These tools support learning; they don't replace official accommodations from the school's disability office.
