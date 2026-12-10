# ⌚ Study Arcade for Apple Watch (native app)

A real watch app with everything the web Watch mode has, plus things a web page can't do:

- **Notifications on the watch:** pop quizzes you answer right on the notification (tap a choice, get ✅/❌ and the why), a daily study reminder, the 10-minute sprint alarm, and an **idle nudge** 10 minutes after your last tap during a session. Quiet hours are respected.
- **Haptics** on right, wrong and break time.
- **Modes:** ❓ Quiz · 🃏 Flashcards · 🎯 Weak spots (leave after 2 right in a row) · 🚨 Priority flash · 🔤 Acronym of the day · 🧪 Lab drill · ⏱️ 10-min sprint · 📅 Exam countdown with a daily mini goal · 📤 My misses.
- **Settings:** systems, cards per round, pop quizzes per day, quiet hours, daily reminder, exam date, large text, high contrast.
- **Private:** your content file goes from your iPhone straight to your watch. No account, no server, nothing in this repo.

**You don't need a Mac.** GitHub builds the app on a Mac in the cloud and sends it to TestFlight. You install it from the TestFlight app on your iPhone, and the watch half installs itself.

**You do need** an Apple Developer Program membership ($99 a year). Apple requires it for any app on a real device that isn't from the App Store. Everything below works from an iPhone or iPad (use Safari, and "Request Desktop Website" if a page looks cramped).

---

## Step 1: join the Apple Developer Program (once, ~1–2 days for approval)
1. Install the **Apple Developer** app on your iPhone or iPad.
2. Account › **Enroll Now**. Sign in with your Apple ID and pay.
3. When you're approved, open <https://developer.apple.com/account> › **Membership details** and note your **Team ID** (10 letters/numbers).

## Step 2: register the app ID
1. Pick a bundle prefix that's yours, like `com.yourname` (letters, dots, no spaces). The app will be `com.yourname.studyarcade`.
2. <https://developer.apple.com/account/resources/identifiers/list> › **+** › App IDs › App.
   - Bundle ID (explicit): `com.yourname.studyarcade`. Description: Study Arcade. Continue › Register.
   - Do it again for `com.yourname.studyarcade.watchkitapp`.

## Step 3: create the app in App Store Connect
1. <https://appstoreconnect.apple.com> › **Apps** › **+** › New App.
2. Platform **iOS**, name **Study Arcade** (or anything unique, like "Study Arcade Watch – yourname"), language, bundle ID `com.yourname.studyarcade`, SKU `studyarcade`. Access: Full.
3. Make an API key for GitHub: **Users and Access** › **Integrations** › **App Store Connect API** › **Team Keys** › **+**. Name it "GitHub", access **Admin** (needed so the build can make its own signing certificate). Generate.
4. Note the **Issuer ID** (top of the page) and the key's **Key ID**, then tap **Download** for the `.p8` file. **You can only download it once.** Open it in Files › it's a text file starting with `-----BEGIN PRIVATE KEY-----`. Copy all of it.

## Step 4: give GitHub the keys
On github.com, open your copy of this repo › **Settings** › **Secrets and variables** › **Actions**.

**Secrets** tab › New repository secret (these stay hidden, even from you):

| Name | Value |
|---|---|
| `ASC_KEY_ID` | the Key ID from step 3 |
| `ASC_ISSUER_ID` | the Issuer ID from step 3 |
| `ASC_KEY` | the whole `.p8` text, including the BEGIN and END lines |

**Variables** tab › New repository variable:

| Name | Value |
|---|---|
| `APPLE_TEAM_ID` | your Team ID from step 1 |
| `BUNDLE_PREFIX` | your prefix from step 2, e.g. `com.yourname` |
| `TESTFLIGHT` | `true` |

## Step 5: build
1. On github.com: **Actions** › **Watch app** › **Run workflow** › Run.
2. Wait ~15 minutes. Both jobs should get a green check. If one is red, open it: the last lines say what's wrong (usually a typo in a secret or bundle ID).
3. App Store Connect then "processes" the build for 5–30 minutes. You'll get an email.

## Step 6: install
1. App Store Connect › your app › **TestFlight** › Internal Testing › **+** › add yourself.
   (If it asks about encryption, the app uses none beyond Apple's standard: answer **None of the algorithms**.)
2. Install **TestFlight** from the App Store on your iPhone, open the invite, and install Study Arcade.
3. The watch app installs automatically. If not: Watch app on iPhone › scroll to Study Arcade › **Install**.

TestFlight builds expire after 90 days. To renew, run the workflow again.

## Step 7: load your content
1. Save `watch-content.json` to Files on your iPhone.
2. Open **Study Arcade** on the iPhone › **Choose file…** › pick it. It's sent to the watch automatically (keep both nearby).
3. On the watch, open Study Arcade › allow notifications › ⚙️ Settings: set your exam date, reminder time and quiet hours.

## Bringing misses back to the arcade
Watch › 📤 My misses › **Send to iPhone**. iPhone app › **Copy for the arcade**. In the arcade: 🎯 Game Plan › ⌚ Study on your watch › 📥 Bring in misses from the watch › paste › Add. Missed questions go to 🎯 Weak Spots and missed cards come back first in 🃏 Flashcards.

---

## For developers
- `project.yml` is an [XcodeGen](https://github.com/yonaskolb/XcodeGen) spec; CI runs `python3 make_icon.py && xcodegen generate`. With a Mac: same commands, then open `StudyArcade.xcodeproj`.
- `Shared/`: content model (`Content.swift`) and the iPhone ⇄ watch link (`Link.swift`). `iOS/`: the companion app. `Watch/`: state (`Study.swift`), notifications (`Notifier.swift`), screens (`WatchApp.swift`).
- Content format: `docs/watch/content-format.md`. A made-up file for testing: `examples/sample-watch.json`.
- Never commit a real `watch-content.json` (it's gitignored). It holds course material.
