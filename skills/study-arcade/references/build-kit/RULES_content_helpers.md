# FINAL EXAM Study Arcade — helper rules (nursing patho final; keep it ADHD-friendly)

The final = 100 questions spread ~evenly over 11 body systems (~9 each). ONLY these diseases are on it:

| c (system id = chapter) | System | Diseases on the final |
|---|---|---|
| 12 | Cardiac | Coronary artery disease; MI / angina; heart failure (right & left) |
| 18 | GU | Post-strep glomerulonephritis; polycystic kidney disease; renal cell carcinoma |
| 9 | Musculoskeletal | Osteoarthritis; osteoporosis; rheumatoid arthritis |
| 8 | Skin | Psoriasis; pemphigus; scleroderma |
| 14 | Nervous | Parkinson's disease; multiple sclerosis; ischemic stroke |
| 11 | Lymphatic | Hodgkin's lymphoma; multiple myeloma; elephantiasis |
| 16 | Endocrine | Diabetes mellitus; hypothyroidism; Cushing syndrome |
| 15 | Sensory | Cataracts; glaucoma; presbycusis |
| 10 | Circulatory (blood) | Iron deficiency anemia; pernicious anemia; DVT |
| 17 | GI | Peritonitis; Crohn's disease vs ulcerative colitis (IBD); cirrhosis |
| 13 | Respiratory | Asthma; COPD; pneumonia |

## Sources (read only what you need)
- Slide text: <WORK>/src/chNN.txt (NN = 08..24). Format: `--- S{n}` per slide, ` *HL*` after it if the student highlighted anything on that slide, `[HL]` before highlighted lines.
- Slide pictures: <WORK>/simg/c{ch}_s{slide}_*.jpg|png — LOOK at the ones on your disease slides with the Read tool and put their info in a 🖼️ box.
- Teacher's practice questions (all chapters, with answers & rationales, correct option FIRST): <WORK>/src/teacher_all.json (each has "id").
- Ch 23 (Adolescence) <WORK>/src/ch23.txt and Ch 24 (Aging) ch24.txt — new lectures; pull in anything about YOUR diseases (e.g. osteoporosis, OA, cataracts, presbycusis, type 2 diabetes, CAD, stroke in aging).
- Prior builds you MAY reuse/adapt (same question format) for your diseases: <previous build>/G1.json, G2.json (Ch17 GI), U.json (Ch18), <previous build>/q14.js, q1516.js (Ch14–16 question banks, JS arrays), <previous build>/CP17.json, CP18.json, TRAPS.json, CHEAT.json.
- Classmates' study guides: <WORK>/guides/ (see your task).

## Scope
1. Only the listed diseases for your system(s). Use EVERY slide that covers them (the disease's whole section incl. etiology, manifestations, diagnostics, treatment) + teacher questions about them + Ch 23/24 mentions. Slides she highlighted (*HL*) are top priority: put a ⭐ at the start of a note title whose slide(s) were highlighted. Ch 8 and Ch 9 have no highlights → use all slides on those diseases (no ⭐ there).
2. Drug CLASSES only (e.g. "bronchodilators", "corticosteroids", "anticoagulants", "dopamine agonists"). NEVER a specific drug name, except one a teacher question names (e.g. nitroglycerin, levodopa if her question names it).
3. No pediatrics unless a slide/teacher question about your disease covers it (post-strep GN in kids is fine — it's on the slides).
4. Slide typo/contradiction or slide vs teacher key conflict → ⚠️ line; teacher key wins. Slide vs classmate guide conflict → slides win, flag it.
5. ADHD writing: short bullets, **bold** key words, comparison tables (e.g. right vs left HF, angina vs MI, Crohn's vs UC, OA vs RA, type 1 vs type 2 DM, iron-def vs pernicious, asthma vs COPD), FIRST/priority cues, memory tricks.
6. Where a teacher question adds a fact not on a slide → `<div class="tadd">🍎 <b>Teacher adds:</b> …</div>`.
7. Write your OWN questions (don't copy the teacher's — hers are added separately). Single best answer, exactly 4 distinct options, CORRECT FIRST, 1–2 sentence rationale. Correct option must NOT be the longest in more than ~30% of items (check with python and rebalance).
8. Paraphrase everything from outside/classmate material.

## OUTPUT — one JSON file per system: <WORK>/out/S{c}.json
```
{
 "c": 12,
 "notes": [ {"title":"⭐ Angina pectoris", "html":"<ul><li>…</li></ul><table>…</table><div class=\"pic\">🖼️ <b>…</b> …</div><div class=\"tadd\">🍎 <b>Teacher adds:</b> …</div>"} ],   // 6–12, slide order, grouped by disease
 "questions": [ {"c":12,"topic":"Angina","q":"…","o":["correct","w","w","w"],"e":"…"} ],   // 35–45 recall + application
 "nclex": [ {"c":12,"topic":"…","q":"A client with…","o":[…],"e":"…","risk":1} ],   // 12–15 NCLEX/ATI scenarios; 3 of them "which client is at greatest risk" with "risk":1
 "cp": [ {"c":12,"mode":"patho"|"clinical","topic":"…","q":"…","o":[…],"e":"…","tip":"5-word memory tip"} ],   // 12: 6 "patho" (Patho Detective: WHY it happens) + 6 "clinical" (Clinical Nurse Challenge: priority/action/teaching)
 "flashcards": [ [12,"front","back"] ],   // 20–30
 "hacks": [ "<b>Trick:</b> explanation" ],   // 5–8 mnemonics
 "flags": [ "⚠️ slide typo / contradiction" ],
 "traps": [ {"c":12,"topic":"…","trap":"what students get wrong","answer":"the right answer","why":"short reason citing slide/teacher key"} ],   // 4–6
 "trapq": [ {question objects like above} ],   // 4 trap questions
 "cheat": "<h4>…</h4><ul><li>…</li></ul>",   // night-before one-screen cheat sheet for the system (allowed tags: h4 ul li b i table tr th td)
 "sort":  [ {"n":"Right vs Left heart failure","ch":12,"b":["Right HF","Left HF"],"i":[["JVD",0],["Crackles",1], …]} ],   // 1–2 two-bucket sorts, 8–14 items each
 "slots": [ [12,"Memory hack with ___ blank","answer",["wrong","wrong","wrong"]] ],   // 4
 "tidy":  [ [12,"Process title",["step1","step2",…]] ],   // 2–3 ordered processes (3–7 steps)
 "teacher_keep": ["T12-24", …],   // ids of teacher questions about YOUR diseases (these go in the bank + Real Exam Mix)
 "guide": {"title":"…","authors":"names if shown","html":"…","flags":["⚠️ guide says X, slides say Y"]},   // see task; null if no guide
 "guideq": [ {question objects, "topic":"Student guide"} ]   // 8–10 questions from the classmate guide content that AGREES with slides
}
```
Allowed note HTML: ul, li, b, i, br, table, tr, th, td, h4, div (class "pic" or "tadd" or "warn"). "topic" = the disease name, consistent (e.g. "Angina / MI", "Heart failure", "CAD").

Validate with python before finishing: valid JSON, every question 4 distinct options, counts in range, longest-correct ≤ 30%, no drug brand/generic names (scan for -pril, -olol, -statin, -sartan, -mab, -parin, -dopa (unless teacher), insulin types are fine as "insulin"). Final reply: just counts + flags + any problems (≤ 10 lines).

## Classmate guide ("guide" field)
Render the classmate's guide for your system as clean, readable HTML **in their own words** (it's their work; fix only obvious typos, don't rewrite). Keep their structure (headings, tables). Allowed tags: h4, p, ul, ol, li, b, i, br, table, tr, th, td, img. For a picture in a .docx guide use `<img src="IMG:/abs/path/to/file">` (the builder embeds it). Put the guide authors in "authors" if shown. Add "flags" where the guide conflicts with the slides/teacher key, names a specific drug (slides test classes), or covers something not on the final. Do not add your own content to the guide html.
