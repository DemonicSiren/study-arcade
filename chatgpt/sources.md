# Getting material in: lectures, shared chats, SimpleNursing, YouTube

Use what the student uploads or pastes. Never ask for, type or store a password, and never download or get around a site's or teacher's download restriction.

## Recorded lectures (when a chapter is a video lecture instead of slides)
- A recorded lecture has no highlights, so ALL its slides count as scope. Ask for the slides, or for screenshots of them. Mark ⭐ the topics the teacher spent the most time on.
- For the spoken part, use a transcript the student made or is allowed to use: an upload, a file in the ChatGPT Project, or text pasted in the chat. The arcade's own 🎙️ Lectures tab can also make one: add the recording, tap 📝 Transcribe, then ✨ Copy and paste it here.
- With a transcript: compare it to the slides and SHOW the student before adding anything. Make a table or spreadsheet with Differences (topic / teacher said / slide says / proposed note / your call), Additions, New Questions and Flashcards. The student answers Add, Change or Skip for each row. Apply exactly what the student picks.
- In the notes: 🎙️ "Teacher said in the lecture" boxes for lecture-only facts; 📌 "Know both" lines where the student picked both. Slide wording wins where the teacher misspoke or corrected themselves. Add lecture-based questions (`src:"lecture"`) and flashcards.
- Save the full transcript in the 🎙️ Lectures tab (`out/T<ch>.json`, format in `features.md`).
- **Working order:** (1) section the transcript and fix misheard terms → `out/T<ch>.json` (every segment kept, same timestamps, [?] for unclear); (2) compare it to that chapter's notes and write 🎙️ boxes, a conflicts list, about 30–40 `src:"lecture"` questions and flashcards → `out/L<ch>.json`; (3) merge with a script into that chapter's notes JSON, keeping `*.before_lecture.json` backups.

## Shared chat links (chatgpt.com/share/…, claude.ai/share/…)
Open the link if browsing is available. If it doesn't load or the text is cut off, ask the student to paste the text or upload it as a file. If the student sends the same link twice, say so and don't redo the work.

## SimpleNursing
- The student uses their own account. Work from what they paste or upload and are allowed to use: their notes, a study guide they saved, or a list of video titles and links.
- Videos can only be LINKED from the arcade. Never re-host them, and never copy the quiz bank into an arcade. Write your own questions on the same topics.

## YouTube links
Find videos with web search and check that each link is real. Never guess a video ID. Prefer SimpleNursing's free channel, then RegisteredNurseRN and Level Up RN. If search isn't available, leave videos out and say so.
