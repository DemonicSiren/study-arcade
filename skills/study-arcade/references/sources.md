# Getting material in — lectures, ChatGPT links, SimpleNursing, YouTube

## Recorded lectures (when a chapter is a video lecture instead of slides)
- A recorded lecture has no highlights, so ALL its slides count as scope. Capture the slides from the video (seek, play → wait ~700 ms → pause, then draw to canvas / screenshot; scan for distinct frames every 0.5 s so short slides aren't missed). Mark ⭐ the topics the student spent the most time on.
- Never download or get around a teacher's download restriction. For the spoken part, look for a transcript the student made: the student's uploads, the Project, Google Drive, transcription apps, and claude.ai doc links the student pastes (read those with the Claude Docs connector).
- With a transcript: compare it to the slides and SHOW the student before adding anything. Make a Sheet with tabs Differences (topic / teacher said / slide says / proposed note / Your call), Additions, New Questions, Flashcards; every row has an Add / Change / Skip dropdown (she may add the student's own option such as "Both"). Apply exactly what the student picks.
- In the notes: 🎙️ "Teacher said in the lecture" boxes for lecture-only facts; 📌 "Know both" lines where the student picked Both (slide wording + teacher wording side by side); slide wording wins where the student misspoke or corrected theirself. Add lecture-based questions (`src:"lecture"`) and flashcards.
- Also save the full transcript in the 🎙️ Lecture Transcriptions tab (and, if the student asks, a "Lecture Transcripts" tab in the student's PowerPoints-received Sheet: Chapter / Section / Time / What the teacher said).

## ChatGPT share links (students may send chatgpt.com/share/... links)
WebFetch only gets metadata, so open the link in the built-in browser.
- **Lecture transcript** = the student's first message (timestamps + text). Click "Show more" first, then read the page text.
- **ChatGPT's study guide** = the assistant reply. Convert its DOM to clean HTML in page JS: keep h1–h4/p/ul/ol/li/table/strong/em; drop svg/img/buttons and the "Chapter_0xx.pdf" citation text.
- **Getting big text out:** replace document.body with a `<pre>` holding `@@START@@…@@END@@` plus ~60k filler, so get_page_text overflows and saves to a file. Parse that file in the workspace, then navigate back to the link.
- **Widget "study arcades" ChatGPT built:** the questions live in the widget's source code. Walk React fibers up from a widget element, find the string containing `const bank=`, dump it the same way, and parse the array: `[mode, topic, q, options, correctIndex, rationale, tip]`. Don't call the share API with the student's session; it 401s, and the student's token is off-limits anyway.
- When a link's lecture comes in, use parallel helpers (with the previous chapter's output files as the example):
  - **Helper A:** sections the transcript and fixes misheard medical terms → out/T<ch>.json (every segment kept, same timestamps, [?] for unclear).
  - **Helper B:** compares the lecture to that chapter's notes and writes 🎙️ boxes (with a ▶ mm:ss link that jumps to the transcript; `data-ch` on the link, nearest earlier timestamp if not exact), a conflicts list (📌 Know both / ⚠️ go with slide/key), ~30–40 `src:"lecture"` questions and flashcards → out/L<ch>.json.
  - **Apply:** merge with a script into that chapter's notes JSON. Keep `*.before_lecture.json` backups.
- If the student pastes the same link twice, say so. Don't redo the work.

## SimpleNursing (the student signs in themselves in the built-in browser; never type passwords)
- Collections: members.simplenursing.com/collections/ → click the student's exam collection (buttons have no href; click via JS, read location.href).
- Playlists: `members.simplenursing.com/video-playlist?category=<slug>`; videos are `a.video_playlist__href` (wait until `data-original-title==='Currently playing'`). Pause the video after each click.
- Study guide PDF: override `window.open` to capture the URL, click "VIEW GUIDE" → CloudFront PDF (readable with WebFetch; encode spaces as %20; some are scanned images).
- Quizzes: click "START QUIZ"; questions + correct flags + rationales are in a Vue component's `$data.examAnswers` (`question_detail`, `quiz_bank_answers[{answer,correct,rationale}]`) — read without submitting. Loop playlists, store in localStorage (`__qres`), keep the loop script in localStorage and `eval` it per playlist; long playlists: run async + poll (50 s tool limit). Clean up localStorage afterwards.
- Relevant library categories: Pathophysiology (e.g. neuro-patho, endocrine-patho) and Med-Surg topic playlists; skip pediatrics unless in scope.
- Session may expire → ask the student's to sign in again (Cmd/Ctrl+Shift+B to show the browser pane).

## YouTube links
In the built-in browser open `youtube.com/results?search_query=...` and read `window.ytInitialData` (collect videoRenderer videoId/title/channel/length) — never guess video IDs. Prefer SimpleNursing's free channel, then RegisteredNurseRN, Level Up RN.
