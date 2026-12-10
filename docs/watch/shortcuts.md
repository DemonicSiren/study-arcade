# ⌚ Study reminders and pop quizzes with iPhone Shortcuts

No Mac, no app, no developer account. Everything here is built in the **Shortcuts** app on your iPhone. The notifications show on your Apple Watch whenever your iPhone is locked.

What you get:

| Shortcut | What it does |
|---|---|
| 🔔 **Study reminder** | A nudge at times you pick, with a link to your arcade's Watch mode |
| ❓ **Pop quiz** | A random question from your content file shows as a notification. Scroll down for the answer and the why |
| 🔤 **Acronym of the day** | One abbreviation each morning |
| 🎯 **Quiz me** (optional) | An interactive quiz you start with Siri ("Hey Siri, quiz me") |

Being honest about the limits:
- **No idle nudge.** Shortcuts can't tell whether you're studying, so reminders only come at fixed times. The idle nudge lives in the arcade's Watch mode (while it's open) and in the native watch app.
- **Quiet hours = the times you choose.** Only add automations between your quiet hours (for example 8:00 AM to 10:00 PM).
- **No ready-made download.** Shortcut files are signed by Apple when you share them from your own phone, so they can't be generated for you. You build each one once by following the steps below (about 5 minutes each). After that, you can share them with classmates from the Shortcuts app.
- Answering from the notification itself isn't possible. The pop quiz shows the question first and hides the answer further down, so you think before you scroll.

---

## Step 0: put your content file in iCloud Drive (once)

1. Save `watch-content.json` to your iPhone (from email, Messages or Files: tap it, then **Save to Files**).
2. In **Files**, move it to **iCloud Drive › Shortcuts**. Keep the name `watch-content.json`.

That file stays in your own iCloud. Nothing is uploaded anywhere else.

The file needs these lists (the arcade's watch export already has them):
- `popQuiz`: items with `question`, `choices` (the correct answer first), `why`
- `acronyms`: items with `term`, `meaning`

---

## 1. 🔔 Study reminder

**Make the shortcut**
1. Shortcuts › **+** › name it **Study reminder**.
2. Add **Show Notification**. Text: `⌚ Time for a 10-minute round. Open Watch mode.`
3. Add **URL** with your arcade link plus `#watch` at the end, then **Open URLs**. (On the watch you'll use the Messages link instead; this part helps on the phone.)

**Run it on a schedule**
1. **Automation** tab › **+** › **Time of Day**. Pick a time, **Daily** (or only the days you study).
2. Choose **Run Immediately** and turn **Notify When Run** off.
3. Pick **Study reminder**.
4. Repeat for each reminder time.

**Watch tip:** text your arcade link (with `#watch`) to yourself and pin that conversation in Messages. On the watch, open Messages › that conversation › tap the link.

---

## 2. ❓ Pop quiz

Build a shortcut named **Pop quiz** with these actions, in order:

1. **Get File from Folder**: Folder **Shortcuts**, path `watch-content.json`. Turn off "Error If Not Found" if you like.
2. **Get Dictionary from** *File*.
3. **Get Value for** `popQuiz` **in** *Dictionary*.
4. **Get Item from List**: **Random Item** from *Dictionary Value*. Rename the result **Q** (tap the result's name and type a new one).
5. **Get Value for** `choices` **in** *Q*. Rename it **Choices**.
6. **Get Item from List**: **First Item** from *Choices*. Rename it **Answer**.
7. **Count** *Choices* (Count: Items). Rename it **N**.
8. **Random Number** between `1` and *N*. Rename it **R**.
9. **Get Item from List**: **Items in Range** from *R* to *N* of *Choices*. Then **Add to Variable** `Mixed`.
10. **If** *R* **is greater than** `1`:
    - **Calculate** *R* `-` `1`.
    - **Get Item from List**: **Items in Range** from `1` to *Calculation Result* of *Choices*.
    - **Add to Variable** `Mixed`.
    - **End If**.
    
    Steps 8–10 rotate the choices so the right answer isn't always first.
11. **Combine Text** *Mixed* with **New Lines**.
12. **Get Value for** `question` **in** *Q*, then **Get Value for** `why` **in** *Q*.
13. **Show Notification** with this text (the blank lines push the answer below the fold):

```
❓ [question]

[Combined Text]

⬇️ Think, then scroll
.
.
.
.
✅ [Answer]
💡 [why]
```

Insert the variables by tapping **Variables** above the keyboard and picking them.

**Schedule it:** add **Time of Day** automations (Run Immediately, Notify When Run off) at the times you want a pop quiz. The spec's default is 3 a day, for example 11:00 AM, 3:00 PM and 7:00 PM. Keep them inside your quiet hours.

---

## 3. 🔤 Acronym of the day

1. **Get File from Folder**: Shortcuts › `watch-content.json`.
2. **Get Dictionary from** *File*.
3. **Get Value for** `acronyms` **in** *Dictionary*.
4. **Get Item from List**: **Random Item**. Rename it **A**.
5. **Get Value for** `term` **in** *A*, then **Get Value for** `meaning` **in** *A*.
6. **Show Notification**: `🔤 Acronym of the day: [term]` on the first line, then a few `.` lines, then `= [meaning]`.

Automation: **Time of Day**, 8:00 AM daily, Run Immediately.

---

## 4. 🎯 Quiz me (optional, interactive)

Start it with Siri on the phone or the watch ("Hey Siri, quiz me"). It asks one question at a time and you tap your answer.

1. Copy steps 1–11 of **Pop quiz** (long-press the Pop quiz shortcut › **Duplicate**, then delete its **Show Notification**).
2. Replace step 11 (Combine Text) with **Choose from List**: *Mixed*, prompt = the `question` value.
3. **If** *Chosen Item* **is** *Answer*: **Show Result** `✅ Right! [why]`. **Otherwise**: **Show Result** `❌ It's [Answer]. [why]`. **End If**.
4. For a 5-question round, add **Repeat** `5` times and move everything from the **Random Item** action down to the last **End If** inside it. Add **Set Variable** `Mixed` to *Nothing* (an empty **Text**) as the first action inside the repeat, so each question starts fresh.

If the watch says it can't open the file, run **Quiz me** on the phone. Some watch models can't read iCloud Drive files from Shortcuts.

---

## Troubleshooting

- **Nothing shows on the watch:** notifications go to the watch only while the iPhone is locked. Check Watch app › Notifications › Shortcuts is on (Mirror my iPhone).
- **"Couldn't find file":** check the file is at iCloud Drive › Shortcuts › `watch-content.json`, and open the Files app once so iCloud downloads it.
- **The automation asks before running:** edit it and pick **Run Immediately**.
- **New content:** export a new `watch-content.json` and replace the old one. Nothing else changes.
