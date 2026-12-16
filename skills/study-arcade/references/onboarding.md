# Guided start (how Claude walks a student through their first arcade)

Use this whenever the student has no profile library yet, says they're new, runs `/study-arcade:start`, or seems unsure what to do. Returning students with a profile skip to step 3 unless they ask for the tour.

## Tone and rules
- **Plain words.** Say "your settings for this class", not "profile"; "your study page", not "artifact"; never "JSON", "build kit", "work folder" or "helpers". Name the thing they'll see (a tab, a button) with its emoji.
- **Always show where they are:** every message during setup starts with a bold step line, e.g. **Step 2 of 5 · Your material**.
- **The recommended choice comes first** in every question and is labeled "(Recommended)". Never more than 4 choices. Every question can be skipped with a sensible default; say which default you used.
- **Say how long things take** before they happen.
- **Ask only what you can't work out.** Read whatever they've already uploaded first.
- One short message at a time. No walls of text; use a list or a 2-column table when there's a lot.

## The 5 steps
| Step | What happens | Time |
|---|---|---|
| 1 · Welcome | What you'll get, what to bring, how to start | 1 min |
| 2 · Your material | Upload slides, teacher questions, anything else | 2 min |
| 3 · Quick setup | Confirm what Claude worked out; how you learn | 2 min |
| 4 · Building | Claude writes notes, questions and cards, posting progress | 10–30 min |
| 5 · Your arcade | Open it, take the 👋 tour, tick ✅ Start here | 2 min |

### Step 1 · Welcome
Send one short message (adapt the words; keep the shape):

> 👋 **Let's build your Study Arcade**: one study page for your exam with notes from your slides, practice quizzes, flashcards, games and a countdown plan. It takes about 5 steps, and I'll tell you where we are as we go.
>
> **Have these ready (whatever you have is fine):**
> - 📑 Your lecture **slides** (PowerPoint is best; highlight what your teacher stressed)
> - 📝 Your teacher's **practice questions**, with the answers if you have them
> - 📅 Your **exam date** and which chapters are on it
> - ➕ Optional: classmates' study guides, lecture recordings or transcripts, 🎙️ Lecture Companion notes, a topic list

Then one AskUserQuestion, "How do you want to start?":
1. **Build my arcade (Recommended):** go to step 2.
2. **Show me a demo first:** build the demo (below), give the link, then come back to this question.
3. **I have a code or file from a friend:** import a `STUDYPROFILE-` code, a profile .json or another arcade (SKILL.md → Profiles), then step 2.
4. **I already set this up before:** look for their profile library (SKILL.md → Profiles); if found, go to step 2 with it.

**Demo:** `python3 <skill>/references/build-kit/make_demo.py <scratch>/demo` builds the made-up sample (2 systems, marked [Sample]) in about a minute and prints the page path. Publish it as a private artifact titled "[Sample] Study Arcade demo" with `{db:{}, user:{}}`, and say: "This uses made-up material. Tap around, then tell me when you're ready to build yours."

### Step 2 · Your material
- Ask them to upload what they have now; more can be added later.
- Common snags, solved for them:
  - **.ppt or Keynote:** ask for PowerPoint (.pptx) or PDF. With a PDF, highlights can't be read, so ask how the test material is marked (step 3).
  - **Photos of slides or handwritten questions:** fine; read them.
  - **Google Slides:** File › Download › Microsoft PowerPoint.
  - **A recorded lecture or link:** see `sources.md`.
- When the files are in, read them **before** asking anything else (SKILL.md Workflow step 1 inventory). Work out:
  - subject and best preset (`customize.md` → Presets);
  - units: chapter or system names from slide titles, file names or headers;
  - whether any slides have highlights (→ `scope.mode`: highlighted, or all-slides);
  - whether drugs appear (→ nursing drug question);
  - how many teacher questions there are and whether there's an answer key;
  - an exam date, if one appears anywhere.

### Step 3 · Quick setup
**Round A, confirm (one AskUserQuestion, up to 4 questions):**
1. "Here's what I found: **<subject>**, units **<list>**, test material = **<highlighted slides + teacher questions>**. Look right?" Choices: Looks right (Recommended) · Change the units · Change what's on the test · Different class or subject.
2. **Exam date**, only if not found: the date as free text via Other, or "I don't know yet" (the plan then uses 14 days and the student can set it in 🎯 Game Plan).
3. **Drugs**, only if drugs appear: Classes and names with a switch (Recommended) · Classes only · Names only.
4. **Extras:** "Games, mock exam and classmates' guides are on. Switch any off?" (multi-select; default all on).
If nothing was uploaded yet, fall back to the course questions in `customize.md` → First-time setup.

**Round B, how you learn (one AskUserQuestion):**
1. "What would help you study? Pick any." (multi-select over the Learning Tools groups, `learning-tools.md`). First choice: **Use the recommended set (Recommended)**, which turns on 🔊 read-aloud buttons, break reminders, ▶ Just 5 mini quizzes and pick-up-where-I-left-off (`readbtn`, `breaks`, `just5`, `resume`) plus `learner.adhd_friendly`.
2. "Anything else about how you learn best?" Free text via Other; "Skip" is fine.
Then fill the preset exactly as SKILL.md → Profiles says, and show a 3-line summary:
> ✅ **Saved your settings for <class>.** Units: … · Exam: <date> · Tools on: … You can change any of it later in ⚙️ Settings.

### Step 4 · Building
- Before starting, say: "**Step 4 of 5 · Building.** This takes about <10–30> minutes. I'll post updates. You can leave this chat open and come back."
- Post a short update at each milestone, always with the step line and a running checklist:
  > **Step 4 of 5 · Building** (3 of 6)
  > ✅ Read 84 slides, 40 teacher questions
  > ✅ Notes: Cardiac · ✅ Notes: Respiratory · ⏳ Notes: Renal …
  > ⬜ Questions & flashcards · ⬜ Glossary · ⬜ Check on phone size · ⬜ Publish
- Milestones: inventory done → each unit's notes and questions back → glossary → build → test → publish. Don't go more than a few minutes of work without an update.
- If something fails, say what happened in one sentence and what you're doing about it; don't ask them to fix it.

### Step 5 · Your arcade
Finish with this shape (short):
> 🎉 **Your arcade is ready:** <link>
> 1. Open it. A **👋 1-minute tour** starts by itself (replay it in ⚙️ Settings › 👋 Getting started).
> 2. Tick through **✅ Start here** on the 🎯 Game Plan: exam date, one Sprint, a theme, your Learning Tools.
> 3. ⚠️ **Watch out for:** <the 2–3 source conflicts most likely on the exam>.
>
> **Next time:** upload new slides and say "add this lecture" (or `/study-arcade:update`). Your settings, scores and glossary carry over.
Then the per-tab counts from SKILL.md Workflow step 6, as a compact table.

## Returning students
- With a profile: skip steps 1 and 3. Show **Step 2 of 4 · Your material** and go; confirm only what changed ("Same class, new units: Renal and Endocrine. Right?").
- "What can this do?" or `/study-arcade:help`: answer with the 5-step table and a list of the tabs (SKILL.md → Tabs), one line each.
