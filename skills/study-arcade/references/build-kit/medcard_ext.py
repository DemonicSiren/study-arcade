"""💊 Med Cards tab (add-on): a running library of filled medication templates.

Type a drug name or class and get a filled medication template in the layout nursing
programs use for ATI-style review: class, purpose (expected action + therapeutic use),
complications, administration, contraindications/precautions, interactions, nursing
interventions, client education and evaluation of effectiveness.

- Running library (like 🔤 Terms): every drug or class searched, and every drug found in
  the notes (rx markup, built-in names, safe suffixes like -pril/-olol), gets a card filed by
  category, stored in ppxMedLib (synced). Category chips, 🆕 (last 3 days), filter, 🗑️ remove.
- Built-in classes (MEDS_BASE) are written for this plugin in plain words, not copied from
  any book. A drug name, prototype or suffix finds its class.
- Anything else: ✨ Ask Claude fills the template (artifact capability `sample`; hidden
  without it); "Fill all" fills the drugs from the notes. Answers cached in ppxMedAI (synced).
- 🙈 Practice hides every box until tapped; 📋 copies as text; 🖨️ prints one card.
- Build input: profile `meds.extra` and/or `<work>/meds/meds.json` (a list of entries in
  MEDS_BASE shape, e.g. written by the content helpers for every drug in the slides) add or
  replace built-in entries; entries with `"slides": true` also start in the library.
"""
import json

NAV = '  <button data-t="meds">💊 Med Cards</button>\n'

SECTION = '''<section id="meds" class="hidden">
  <div class="card"><div class="big">💊 Med cards</div>
    <p class="muted" style="margin:6px 0">Type a drug or a class (lisinopril, beta blockers, heparin, "-olol"…). You get a filled medication template, and a card is saved in its category below. Drugs found in your notes get cards too.</p>
    <form id="mdForm" autocomplete="off" role="search">
      <input id="mdIn" list="mdList" placeholder="Drug name or class" aria-label="Drug name or class">
      <datalist id="mdList"></datalist>
      <button class="btn primary" id="mdGo" type="submit">🔎 Fill it in</button>
    </form>
  </div>
  <div id="mdOut" aria-live="polite"></div>
  <div class="card"><div class="mdHead"><div class="big">🗂️ My med cards <span id="mdCount" class="mdSub"></span></div>
      <button class="btn" id="mdHide" type="button" aria-pressed="false">🙈 Practice: hide answers</button></div>
    <div id="mdCats" class="mdChips" role="toolbar" aria-label="Categories"></div>
    <input id="mdFilter" placeholder="🔎 Filter my cards" aria-label="Filter my cards">
    <div id="mdFillAll"></div>
    <div id="mdLib"></div>
  </div>
  <div class="card"><details><summary>📚 Built-in classes</summary><div id="mdAll" class="mdChips" style="margin-top:8px"></div></details>
    <p class="muted" style="margin:6px 0 0;font-size:.85rem">Study aid in plain words, not your textbook. Check doses and details with your ATI book or a drug guide.</p></div>
</section>
'''

FIELDS = [
    ("cls", "🏷️ Category / class"),
    ("act", "🎯 Expected pharmacological action"),
    ("use", "💡 Therapeutic use"),
    ("comp", "⚠️ Complications / adverse effects"),
    ("admin", "💉 Medication administration"),
    ("contra", "⛔ Contraindications / precautions"),
    ("inter", "🔀 Interactions"),
    ("nurse", "🩺 Nursing interventions"),
    ("edu", "🗣️ Client education"),
    ("eval", "✅ Evaluation of effectiveness"),
]

# n: name, k: drug names / other names, s: suffixes, p: prototype, alert: high-alert / boxed warning note
MEDS_BASE = [
 {"n": "ACE inhibitors", "cat": "❤️ Heart & blood pressure", "p": "lisinopril", "k": ["lisinopril", "enalapril", "captopril", "ramipril", "benazepril", "angiotensin-converting enzyme inhibitors"], "s": ["pril"],
  "cls": "Antihypertensive; renin-angiotensin-aldosterone system (RAAS) blocker",
  "act": "Blocks the enzyme that makes angiotensin II, so blood vessels relax and less aldosterone is released (less sodium and water kept).",
  "use": ["Hypertension", "Heart failure", "After a myocardial infarction", "Protects the kidneys in diabetes"],
  "comp": ["Dry, nagging cough (bradykinin build-up)", "Angioedema: swelling of lips, tongue, throat (emergency)", "First-dose hypotension", "Hyperkalemia", "Rising creatinine / kidney injury"],
  "admin": ["Oral, usually once daily", "Check BP before giving; hold if low per orders", "Start low; first dose at bedtime helps with dizziness"],
  "contra": ["Pregnancy (harms the fetus)", "History of angioedema", "Bilateral renal artery stenosis", "Caution: kidney disease, high potassium"],
  "inter": ["Potassium supplements, salt substitutes, potassium-sparing diuretics → hyperkalemia", "NSAIDs blunt the effect and stress the kidneys", "Lithium levels rise", "Other antihypertensives/diuretics → hypotension"],
  "nurse": ["Monitor BP, potassium, BUN and creatinine", "Watch the face and airway after early doses", "Rise slowly; fall precautions"],
  "edu": ["Report swelling of the face, lips or tongue right away (call 911 if trouble breathing)", "A dry cough can happen; tell the provider", "Avoid salt substitutes with potassium", "Use reliable birth control; stop and call if pregnant", "Change positions slowly"],
  "eval": ["BP at goal", "Fewer heart-failure symptoms (less edema, easier breathing)", "Stable kidney labs and potassium"]},
 {"n": "Angiotensin II receptor blockers (ARBs)", "cat": "❤️ Heart & blood pressure", "p": "losartan", "k": ["losartan", "valsartan", "irbesartan", "candesartan", "olmesartan", "arb", "arbs"], "s": ["sartan"],
  "cls": "Antihypertensive; RAAS blocker",
  "act": "Blocks angiotensin II at its receptor, relaxing vessels and lowering aldosterone. No bradykinin build-up, so little cough.",
  "use": ["Hypertension", "Heart failure", "Diabetic kidney protection", "Used when ACE inhibitor cough is a problem"],
  "comp": ["Hypotension, dizziness", "Hyperkalemia", "Angioedema (rare)", "Kidney injury"],
  "admin": ["Oral, once or twice daily, with or without food", "Check BP first"],
  "contra": ["Pregnancy", "Not combined with an ACE inhibitor or aliskiren", "Caution: kidney disease, dehydration"],
  "inter": ["Potassium supplements, potassium-sparing diuretics → hyperkalemia", "NSAIDs reduce effect", "Lithium levels rise"],
  "nurse": ["Monitor BP, potassium, kidney function", "Fall precautions at the start"],
  "edu": ["Rise slowly", "Avoid potassium salt substitutes", "Use birth control; report pregnancy", "Report facial swelling"],
  "eval": ["BP at goal", "Stable potassium and creatinine"]},
 {"n": "Beta blockers", "cat": "❤️ Heart & blood pressure", "p": "metoprolol", "k": ["metoprolol", "atenolol", "propranolol", "carvedilol", "labetalol", "esmolol", "beta-adrenergic blockers", "beta blocker"], "s": ["olol", "ilol", "alol"],
  "cls": "Beta-adrenergic antagonist; antihypertensive, antianginal, antidysrhythmic",
  "act": "Blocks beta-1 receptors in the heart (slower rate, weaker squeeze, lower O2 demand). Nonselective ones also block beta-2 in the lungs.",
  "use": ["Hypertension", "Angina", "Tachydysrhythmias", "Heart failure (metoprolol succinate, carvedilol)", "After MI", "Propranolol: migraine prevention, tremor, thyroid storm symptoms"],
  "comp": ["Bradycardia, heart block", "Hypotension", "Bronchospasm (nonselective)", "Fatigue, depression, sexual dysfunction", "Hides low-blood-sugar signs (fast heart rate)", "Rebound tachycardia/angina if stopped suddenly"],
  "admin": ["Take apical pulse for 1 full minute and BP first", "Hold per orders, often for HR < 60 or SBP < 90", "IV: give slowly with cardiac monitoring", "Metoprolol with food"],
  "contra": ["Severe bradycardia, heart block, cardiogenic shock", "Asthma/COPD (nonselective)", "Caution: diabetes, decompensated heart failure"],
  "inter": ["Calcium channel blockers (verapamil, diltiazem) → severe bradycardia", "Insulin/oral diabetes drugs: hypoglycemia masked", "Other antihypertensives → hypotension"],
  "nurse": ["Monitor HR, BP, ECG", "Check glucose more closely in diabetes", "Listen to lungs; watch for wheezing", "Daily weights in heart failure"],
  "edu": ["Check your pulse daily; call if under 60 or you feel faint", "Never stop suddenly; it is tapered", "Sweating may be the only low-sugar sign", "Rise slowly"],
  "eval": ["BP and HR at goal", "Fewer angina episodes", "Controlled heart rhythm"]},
 {"n": "Calcium channel blockers", "cat": "❤️ Heart & blood pressure", "p": "amlodipine", "k": ["amlodipine", "nifedipine", "diltiazem", "verapamil", "felodipine", "ccb", "ccbs"], "s": ["dipine"],
  "cls": "Antihypertensive, antianginal; non-dihydropyridines (verapamil, diltiazem) are also antidysrhythmics",
  "act": "Block calcium entry into vascular smooth muscle (vasodilation). Verapamil and diltiazem also slow the heart rate and AV conduction.",
  "use": ["Hypertension", "Angina", "Atrial fibrillation/flutter rate control (verapamil, diltiazem)", "Raynaud's (nifedipine)"],
  "comp": ["Hypotension, dizziness, headache, flushing", "Peripheral edema (ankles)", "Bradycardia, heart block (verapamil, diltiazem)", "Constipation (verapamil)", "Gingival overgrowth"],
  "admin": ["Check BP and HR first", "Don't crush extended-release forms", "IV diltiazem: continuous cardiac monitoring"],
  "contra": ["Severe hypotension", "Heart block or sick sinus (verapamil, diltiazem)", "Caution: heart failure (verapamil, diltiazem)"],
  "inter": ["Grapefruit juice raises levels", "Beta blockers → bradycardia/heart block (verapamil, diltiazem)", "Digoxin levels rise with verapamil"],
  "nurse": ["Monitor BP, HR, ECG", "Check for ankle edema", "Watch for constipation"],
  "edu": ["Avoid grapefruit juice", "Rise slowly", "Fiber and fluids for constipation", "Good oral hygiene and dental visits", "Don't stop suddenly"],
  "eval": ["BP at goal", "Fewer angina episodes", "Heart rate controlled in A-fib"]},
 {"n": "Loop diuretics", "cat": "💧 Diuretics", "p": "furosemide", "k": ["furosemide", "lasix", "bumetanide", "torsemide", "high-ceiling diuretics"], "s": [],
  "cls": "Diuretic (loop); high-ceiling",
  "act": "Blocks sodium and chloride reabsorption in the loop of Henle, so large amounts of water, sodium and potassium are lost in urine.",
  "use": ["Edema from heart failure, kidney or liver disease", "Pulmonary edema (fast IV effect)", "Hypertension", "Hypercalcemia"],
  "comp": ["Hypokalemia (the big one)", "Dehydration, hypotension", "Hyponatremia, hypochloremia, metabolic alkalosis", "Ototoxicity (fast IV push, high doses)", "Hyperglycemia, high uric acid (gout)"],
  "admin": ["Give in the morning to avoid nighttime urination", "IV push slowly (furosemide about 20 mg/min) to protect hearing", "Check potassium and BP first"],
  "contra": ["Anuria", "Severe fluid or electrolyte depletion", "Caution: sulfa allergy, digoxin use, gout, diabetes"],
  "inter": ["Digoxin: low potassium → digoxin toxicity", "Aminoglycosides, vancomycin → more ototoxicity", "Lithium levels rise", "NSAIDs reduce effect", "Other antihypertensives → hypotension"],
  "nurse": ["Daily weight, same time, same scale", "Strict intake and output", "Monitor potassium, sodium, BP, lung sounds", "Watch for muscle weakness, cramps, irregular pulse (low K)", "Fall precautions"],
  "edu": ["Take in the morning", "Eat potassium-rich foods (bananas, potatoes, oranges, spinach) if not on a potassium supplement", "Weigh daily; report gain > 2 lb in a day or 5 lb in a week", "Report ringing in the ears, cramps or weakness", "Rise slowly"],
  "eval": ["Less edema, weight down", "Clearer lung sounds", "Urine output up", "BP at goal"]},
 {"n": "Thiazide diuretics", "cat": "💧 Diuretics", "p": "hydrochlorothiazide", "k": ["hydrochlorothiazide", "hctz", "chlorthalidone", "chlorothiazide", "metolazone"], "s": ["thiazide"],
  "cls": "Diuretic (thiazide)",
  "act": "Blocks sodium and chloride reabsorption in the early distal tubule; milder than loops. Keeps calcium in the body.",
  "use": ["Hypertension (first-line)", "Mild edema", "Diabetes insipidus (nephrogenic)"],
  "comp": ["Hypokalemia, hyponatremia", "Dehydration, hypotension", "Hyperglycemia", "Hyperuricemia (gout)", "Hypercalcemia", "Raised LDL cholesterol"],
  "admin": ["Oral, in the morning", "Check BP and potassium"],
  "contra": ["Anuria", "Sulfa allergy (caution)", "Not effective when kidney function is very poor (except metolazone)", "Caution: gout, diabetes, pregnancy"],
  "inter": ["Digoxin: low potassium → toxicity", "Lithium levels rise", "NSAIDs reduce effect", "Other antihypertensives"],
  "nurse": ["Monitor BP, potassium, glucose, uric acid", "Daily weights, I&O"],
  "edu": ["Take in the morning", "Eat potassium-rich foods", "Report cramps, weakness, joint pain", "Check blood sugar if diabetic", "Rise slowly"],
  "eval": ["BP at goal", "Less edema"]},
 {"n": "Potassium-sparing diuretics", "cat": "💧 Diuretics", "p": "spironolactone", "k": ["spironolactone", "aldactone", "eplerenone", "triamterene", "amiloride", "aldosterone antagonists"], "s": [],
  "cls": "Diuretic (potassium-sparing); spironolactone and eplerenone are aldosterone antagonists",
  "act": "Blocks aldosterone (or sodium channels) in the distal tubule, so sodium and water are lost but potassium is kept.",
  "use": ["Heart failure", "Hypertension", "Edema from liver cirrhosis", "Primary hyperaldosteronism", "Paired with loop/thiazide diuretics to balance potassium"],
  "comp": ["Hyperkalemia (the big one)", "Dehydration", "Spironolactone: gynecomastia, menstrual changes, deeper voice"],
  "admin": ["Oral, with food", "Check potassium before giving"],
  "contra": ["Hyperkalemia", "Severe kidney disease", "Caution: with ACE inhibitors/ARBs, potassium supplements"],
  "inter": ["ACE inhibitors, ARBs, potassium supplements, salt substitutes → hyperkalemia", "Lithium levels rise", "NSAIDs"],
  "nurse": ["Monitor potassium (peaked T waves, irregular rhythm, weakness)", "Daily weights, I&O, BP"],
  "edu": ["Avoid salt substitutes and extra potassium-rich foods unless told otherwise", "Report muscle weakness, tingling or an irregular heartbeat", "Report breast changes"],
  "eval": ["Less edema", "BP at goal", "Potassium in normal range"]},
 {"n": "Cardiac glycosides (digoxin)", "cat": "❤️ Heart & blood pressure", "p": "digoxin", "k": ["digoxin", "lanoxin", "cardiac glycoside", "inotropes"], "s": [],
  "cls": "Cardiac glycoside; positive inotrope, negative chronotrope; antidysrhythmic",
  "act": "Makes the heart squeeze harder (more calcium in heart muscle) and slows the rate by slowing AV-node conduction.",
  "use": ["Heart failure (symptom control)", "Atrial fibrillation rate control"],
  "comp": ["Digoxin toxicity: nausea, vomiting, loss of appetite (often first)", "Vision changes: blurred, yellow-green halos", "Bradycardia and dysrhythmias", "Confusion, fatigue"],
  "admin": ["Take apical pulse for 1 full minute first", "Hold and report if HR < 60 in adults (per orders)", "Narrow therapeutic range: about 0.5–2.0 ng/mL (target often lower in heart failure)", "Antidote for toxicity: digoxin immune Fab"],
  "contra": ["Ventricular fibrillation", "Heart block without a pacemaker", "Caution: kidney disease, older adults, low K or Mg"],
  "inter": ["Loop and thiazide diuretics (low potassium) → toxicity", "Verapamil, amiodarone, quinidine raise digoxin levels", "Antacids reduce absorption", "St. John's wort lowers levels"],
  "nurse": ["Apical pulse before each dose", "Monitor digoxin level, potassium, magnesium, kidney function", "Watch for toxicity signs, especially GI and vision"],
  "edu": ["Learn to take your pulse; hold and call if under 60", "Report nausea, appetite loss or seeing yellow-green halos", "Take at the same time daily; don't double up", "Eat potassium-rich foods if on a diuretic"],
  "eval": ["Better heart-failure symptoms", "Heart rate controlled", "Digoxin level in range with no toxicity"]},
 {"n": "Nitrates", "cat": "❤️ Heart & blood pressure", "p": "nitroglycerin", "k": ["nitroglycerin", "isosorbide mononitrate", "isosorbide dinitrate", "nitro", "ntg", "organic nitrates"], "s": [],
  "cls": "Antianginal; vasodilator",
  "act": "Relaxes veins (less preload, less work for the heart) and widens coronary arteries, so the heart needs less oxygen and gets more.",
  "use": ["Acute angina (sublingual)", "Angina prevention (long-acting, patch)", "Heart failure, hypertensive emergency (IV)"],
  "comp": ["Headache (very common)", "Hypotension, dizziness, reflex tachycardia", "Tolerance with nonstop use"],
  "admin": ["Sublingual for chest pain: 1 dose every 5 minutes, up to 3; call 911 if pain isn't better 5 minutes after the first", "Patch/ointment: rotate sites, remove old one, use a 10–12 hour nitrate-free period daily (often at night)", "Wear gloves for ointment", "IV: glass bottle, special tubing, continuous BP monitoring"],
  "contra": ["PDE-5 inhibitors (sildenafil, tadalafil) within 24–48 hours: severe hypotension", "Severe anemia, head injury, increased ICP", "Hypotension"],
  "inter": ["Sildenafil and similar drugs → life-threatening hypotension", "Alcohol and other antihypertensives → hypotension"],
  "nurse": ["Check BP before and after doses", "Sit or lie the client down for sublingual doses", "Assess pain level and ECG"],
  "edu": ["Keep tablets in the original dark glass bottle; replace as directed", "A slight tingle under the tongue is normal", "Sit down before taking", "Headache is common; acetaminophen may help", "Never use with erectile dysfunction drugs"],
  "eval": ["Chest pain relieved", "Fewer angina episodes"]},
 {"n": "Heparin (unfractionated)", "cat": "🩸 Blood & clotting", "p": "heparin", "k": ["heparin", "unfractionated heparin", "ufh"], "s": [],
  "cls": "Anticoagulant", "alert": "High-alert medication.",
  "act": "Boosts antithrombin, which turns off thrombin and factor Xa so new clots don't form. Doesn't dissolve existing clots.",
  "use": ["DVT and PE treatment and prevention", "Acute coronary syndrome", "During dialysis, surgery, DIC"],
  "comp": ["Bleeding", "Heparin-induced thrombocytopenia (HIT): platelets drop, new clots form", "Bruising/hematoma at injection sites"],
  "admin": ["Subcut (abdomen, at least 2 inches from the navel) or IV infusion by pump", "Don't aspirate or rub subcut injections", "IV: two-nurse check; adjust by aPTT (often about 1.5–2.5 times control)", "Antidote: protamine sulfate"],
  "contra": ["Active bleeding", "Low platelets / history of HIT", "Caution: recent surgery, liver disease, uncontrolled hypertension"],
  "inter": ["Other anticoagulants, antiplatelets, NSAIDs, aspirin → bleeding", "Some herbals (garlic, ginkgo, ginger) → bleeding"],
  "nurse": ["Monitor aPTT (IV), platelets, hemoglobin/hematocrit", "Watch for bleeding: gums, urine, stool, bruising", "Bleeding precautions"],
  "edu": ["Report any unusual bleeding or bruising", "Use a soft toothbrush and an electric razor", "Avoid aspirin and NSAIDs unless prescribed"],
  "eval": ["No new clots", "aPTT in target range", "No bleeding"]},
 {"n": "Low-molecular-weight heparins", "cat": "🩸 Blood & clotting", "p": "enoxaparin", "k": ["enoxaparin", "lovenox", "dalteparin", "lmwh"], "s": ["parin"],
  "cls": "Anticoagulant", "alert": "High-alert medication. Boxed warning: spinal/epidural hematoma with neuraxial anesthesia.",
  "act": "Mostly turns off factor Xa through antithrombin; more predictable than heparin, so routine lab checks usually aren't needed.",
  "use": ["DVT prevention after surgery", "DVT/PE treatment", "Acute coronary syndrome"],
  "comp": ["Bleeding", "HIT (less often than heparin)", "Injection-site bruising"],
  "admin": ["Subcut deep in the abdomen ('love handles'), at least 2 inches from the navel", "Don't expel the air bubble from the prefilled syringe", "Don't aspirate or rub", "Partial antidote: protamine"],
  "contra": ["Active bleeding", "History of HIT", "Caution: kidney impairment (dose change), low body weight, epidural catheter"],
  "inter": ["Other anticoagulants, antiplatelets, NSAIDs → bleeding"],
  "nurse": ["Monitor platelets, CBC, kidney function", "Bleeding precautions", "Check for back pain or leg weakness after epidural/spinal anesthesia"],
  "edu": ["How to self-inject; rotate sides", "Expect some bruising at the site", "Report unusual bleeding"],
  "eval": ["No new clots", "No bleeding"]},
 {"n": "Warfarin", "cat": "🩸 Blood & clotting", "p": "warfarin", "k": ["warfarin", "coumadin", "vitamin k antagonist"], "s": [],
  "cls": "Anticoagulant; vitamin K antagonist", "alert": "High-alert medication. Boxed warning: major bleeding.",
  "act": "Blocks the liver's use of vitamin K to make clotting factors II, VII, IX and X. Takes 3–5 days to work fully.",
  "use": ["Long-term DVT/PE prevention and treatment", "Atrial fibrillation (stroke prevention)", "Mechanical heart valves"],
  "comp": ["Bleeding", "Rare: skin necrosis, purple toe syndrome"],
  "admin": ["Oral, same time daily (often evening)", "Dose adjusted by INR (usual goal 2–3; higher for some valves)", "Often overlapped with heparin at the start", "Antidote: vitamin K (phytonadione)"],
  "contra": ["Pregnancy", "Active bleeding", "Caution: falls risk, liver disease, poor follow-up"],
  "inter": ["Many! Antibiotics, amiodarone, NSAIDs, aspirin, acetaminophen (high doses) raise INR", "Vitamin K foods (leafy greens) lower effect if intake changes", "Herbals: ginkgo, garlic, ginseng raise bleeding risk; St. John's wort lowers effect", "Alcohol"],
  "nurse": ["Monitor PT/INR", "Bleeding precautions", "Check every new med for interactions"],
  "edu": ["Keep vitamin K intake steady; don't suddenly add or stop greens", "Keep INR appointments", "Report bleeding, dark stools, pink urine", "Avoid aspirin, NSAIDs and herbals unless approved", "Wear a medical alert ID"],
  "eval": ["INR in target range", "No new clots", "No bleeding"]},
 {"n": "Direct oral anticoagulants (DOACs)", "cat": "🩸 Blood & clotting", "p": "apixaban", "k": ["apixaban", "eliquis", "rivaroxaban", "xarelto", "dabigatran", "edoxaban", "doac", "noac"], "s": ["xaban"],
  "cls": "Anticoagulant; factor Xa inhibitor (apixaban, rivaroxaban, edoxaban) or direct thrombin inhibitor (dabigatran)", "alert": "Boxed warnings: stopping early raises stroke risk; spinal/epidural hematoma.",
  "act": "Directly blocks factor Xa or thrombin, so clots can't form. Works within hours; no routine INR checks.",
  "use": ["Atrial fibrillation (stroke prevention)", "DVT/PE treatment and prevention"],
  "comp": ["Bleeding", "Dabigatran: GI upset"],
  "admin": ["Oral; rivaroxaban higher doses with food", "Dabigatran: swallow capsule whole, keep in the original bottle", "Reversal: andexanet alfa (Xa inhibitors), idarucizumab (dabigatran)"],
  "contra": ["Active bleeding", "Mechanical heart valves", "Caution: kidney or liver impairment"],
  "inter": ["Other anticoagulants, antiplatelets, NSAIDs → bleeding", "Strong CYP3A4/P-gp inhibitors or inducers change levels"],
  "nurse": ["Monitor CBC, kidney and liver function", "Bleeding precautions", "Hold before procedures as ordered"],
  "edu": ["Don't skip or stop doses without the provider", "Report bleeding or dark stools", "Avoid NSAIDs", "Tell every provider and dentist you take it"],
  "eval": ["No stroke or new clots", "No bleeding"]},
 {"n": "Statins (HMG-CoA reductase inhibitors)", "cat": "❤️ Heart & blood pressure", "p": "atorvastatin", "k": ["atorvastatin", "simvastatin", "rosuvastatin", "pravastatin", "lovastatin", "hmg-coa reductase inhibitors", "statin"], "s": ["statin"],
  "cls": "Antilipemic",
  "act": "Blocks the liver enzyme that makes cholesterol, which lowers LDL and triglycerides and raises HDL a little.",
  "use": ["High LDL cholesterol", "Prevention of MI and stroke", "Atherosclerotic disease"],
  "comp": ["Muscle aches; rare rhabdomyolysis (severe muscle pain, dark urine)", "Liver enzyme elevation", "GI upset", "Small rise in blood sugar"],
  "admin": ["Oral, once daily; short-acting ones (simvastatin, lovastatin) in the evening", "Atorvastatin and rosuvastatin any time"],
  "contra": ["Pregnancy and breastfeeding", "Active liver disease", "Caution: heavy alcohol use"],
  "inter": ["Grapefruit juice raises levels (simvastatin, lovastatin, atorvastatin)", "Gemfibrozil, some antifungals and macrolides → more muscle injury", "Warfarin effect may increase"],
  "nurse": ["Check lipid panel and liver enzymes", "Check CK if muscle pain"],
  "edu": ["Report unexplained muscle pain, weakness or dark urine", "Avoid grapefruit juice", "Low-fat diet and exercise still matter", "Use birth control; stop if pregnant"],
  "eval": ["LDL at goal", "No muscle or liver problems"]},
 {"n": "Insulin", "cat": "🍬 Endocrine", "p": "insulin", "k": ["insulin", "regular insulin", "insulin lispro", "insulin aspart", "insulin glargine", "insulin detemir", "nph", "humalog", "novolog", "lantus"], "s": [],
  "cls": "Antidiabetic; hormone (rapid-, short-, intermediate- and long-acting)", "alert": "High-alert medication.",
  "act": "Moves glucose into cells, makes the liver store glucose and stops it releasing more, and pulls potassium into cells.",
  "use": ["Type 1 diabetes", "Type 2 diabetes not controlled by other drugs", "DKA and HHS (IV regular insulin)", "Hyperkalemia (with dextrose)", "Gestational diabetes"],
  "comp": ["Hypoglycemia: shaky, sweaty, fast pulse, confusion", "Hypokalemia (especially with IV insulin)", "Lipohypertrophy at overused sites", "Weight gain"],
  "admin": ["Check glucose first", "Two-nurse check", "Rapid-acting (lispro, aspart): give with the meal, within about 15 minutes", "Mixing: draw up clear (regular) before cloudy (NPH)", "Never mix glargine or detemir with other insulins", "Only regular insulin goes IV", "Rotate subcut sites within one area"],
  "contra": ["Hypoglycemia", "Caution: low potassium"],
  "inter": ["Beta blockers mask low-sugar signs", "Alcohol → hypoglycemia", "Corticosteroids, thiazides raise glucose"],
  "nurse": ["Monitor glucose, HbA1c, potassium", "Treat lows: 15 g fast carbs, recheck in 15 minutes", "Coordinate doses with meals"],
  "edu": ["Know low-sugar signs and the 15-15 rule", "Rotate sites; don't inject into scar or lumpy tissue", "Store unopened vials in the fridge; opened vial at room temperature up to 28 days", "Sick days: keep taking insulin and check glucose more often"],
  "eval": ["Glucose and HbA1c at goal", "No hypoglycemia episodes"]},
 {"n": "Biguanides (metformin)", "cat": "🍬 Endocrine", "p": "metformin", "k": ["metformin", "glucophage", "biguanide"], "s": [],
  "cls": "Oral antidiabetic", "alert": "Boxed warning: lactic acidosis.",
  "act": "Lowers glucose made by the liver and helps muscles use insulin better. Doesn't cause lows on its own.",
  "use": ["Type 2 diabetes (usual first choice)", "Polycystic ovary syndrome (off-label)"],
  "comp": ["GI upset: nausea, diarrhea, metallic taste", "Lactic acidosis (rare, serious)", "Vitamin B12 deficiency with long use"],
  "admin": ["Oral, with meals", "Hold before and 48 hours after iodinated contrast as ordered; restart once kidney function is checked"],
  "contra": ["Severe kidney impairment", "Conditions causing low oxygen or acidosis (shock, sepsis, severe heart failure)", "Heavy alcohol use, liver disease"],
  "inter": ["Iodinated contrast → kidney injury and lactic acidosis", "Alcohol → lactic acidosis"],
  "nurse": ["Monitor glucose, HbA1c, kidney function, B12", "Hold for contrast studies per protocol"],
  "edu": ["Take with food; GI upset usually eases", "Limit alcohol", "Report muscle pain, trouble breathing, unusual tiredness (lactic acidosis)"],
  "eval": ["HbA1c and glucose at goal"]},
 {"n": "Sulfonylureas", "cat": "🍬 Endocrine", "p": "glipizide", "k": ["glipizide", "glyburide", "glimepiride", "sulfonylurea"], "s": [],
  "cls": "Oral antidiabetic (insulin secretagogue)",
  "act": "Makes the pancreas release more insulin.",
  "use": ["Type 2 diabetes"],
  "comp": ["Hypoglycemia (especially older adults, skipped meals)", "Weight gain", "GI upset"],
  "admin": ["Oral, usually 30 minutes before breakfast"],
  "contra": ["Type 1 diabetes, DKA", "Caution: sulfa allergy, kidney/liver disease, older adults"],
  "inter": ["Alcohol (disulfiram-like reaction, lows)", "Beta blockers mask lows", "Many drugs raise the effect (sulfonamide antibiotics, warfarin)"],
  "nurse": ["Monitor glucose and HbA1c", "Watch for lows, especially at night or with poor intake"],
  "edu": ["Don't skip meals", "Know low-sugar signs and treatment", "Avoid alcohol"],
  "eval": ["HbA1c and glucose at goal without lows"]},
 {"n": "Opioid agonists", "cat": "🩹 Pain & inflammation", "p": "morphine", "k": ["morphine", "hydromorphone", "dilaudid", "oxycodone", "fentanyl", "hydrocodone", "codeine", "methadone", "meperidine", "opioids", "opioid analgesics", "narcotics"], "s": [],
  "cls": "Opioid analgesic (Schedule II for most)", "alert": "High-alert medication. Boxed warnings: respiratory depression, addiction and misuse, danger with benzodiazepines.",
  "act": "Bind mu opioid receptors in the brain and spinal cord, blocking pain signals and changing how pain is felt.",
  "use": ["Moderate to severe pain", "Pain after surgery, cancer pain", "Cough (codeine)", "Dyspnea at end of life", "Opioid use disorder (methadone)"],
  "comp": ["Respiratory depression (most serious)", "Sedation", "Constipation (doesn't go away)", "Nausea, vomiting", "Orthostatic hypotension", "Urinary retention", "Itching", "Tolerance, dependence, withdrawal"],
  "admin": ["Check pain, respiratory rate, sedation level and BP before giving", "Hold and report if RR < 12 or the client is hard to wake (per orders)", "Controlled substance: count, sign out, witness waste", "IV push slowly", "Antidote: naloxone"],
  "contra": ["Respiratory depression, severe asthma", "Paralytic ileus", "Caution: head injury, older adults, sleep apnea, liver/kidney impairment"],
  "inter": ["Benzodiazepines, alcohol, other CNS depressants → profound sedation and stopped breathing", "MAOIs (meperidine) → dangerous reaction"],
  "nurse": ["Reassess pain 15–30 min after IV, 30–60 min after oral", "Monitor RR, sedation scale, O2 saturation", "Bowel regimen with stool softener + stimulant laxative", "Fall precautions"],
  "edu": ["No alcohol or sleeping pills", "Don't drive until you know how it affects you", "Fluids, fiber and a laxative for constipation", "Store safely; never share", "Taper; don't stop suddenly after long use"],
  "eval": ["Pain at the client's goal", "Breathing and alertness stay safe"]},
 {"n": "NSAIDs", "cat": "🩹 Pain & inflammation", "p": "ibuprofen", "k": ["ibuprofen", "naproxen", "ketorolac", "celecoxib", "indomethacin", "meloxicam", "nonsteroidal anti-inflammatory drugs", "aspirin"], "s": [],
  "cls": "Nonsteroidal anti-inflammatory; analgesic, antipyretic", "alert": "Boxed warnings: heart attack/stroke risk and GI bleeding (all but aspirin).",
  "act": "Block COX enzymes so the body makes fewer prostaglandins: less pain, fever and inflammation. Aspirin also stops platelets sticking for the platelet's life.",
  "use": ["Mild to moderate pain", "Fever", "Inflammation: arthritis, injuries", "Dysmenorrhea", "Aspirin (low dose): MI and stroke prevention"],
  "comp": ["GI upset, ulcers, GI bleeding", "Kidney injury", "Raised BP, fluid retention, heart events", "Bleeding", "Aspirin: tinnitus (toxicity); Reye's syndrome in children with viral illness"],
  "admin": ["Oral with food or milk", "Ketorolac: short courses only (5 days max)", "Stop about a week before surgery as directed"],
  "contra": ["Active GI bleeding or ulcer", "Third trimester of pregnancy", "Right after CABG surgery", "Aspirin in children/teens with viral illness", "Caution: kidney disease, heart failure, asthma, older adults"],
  "inter": ["Anticoagulants, SSRIs, corticosteroids → bleeding", "Lower the effect of ACE inhibitors, ARBs, diuretics", "Lithium and methotrexate levels rise", "Alcohol → GI bleeding"],
  "nurse": ["Monitor for GI bleeding (black stools, coffee-ground vomit)", "Kidney function, BP", "Pain and temperature response"],
  "edu": ["Take with food", "Avoid alcohol", "Report black stools, stomach pain, swelling or less urine", "Don't combine different NSAIDs"],
  "eval": ["Pain, fever and swelling reduced", "No GI bleeding"]},
 {"n": "Acetaminophen", "cat": "🩹 Pain & inflammation", "p": "acetaminophen", "k": ["acetaminophen", "tylenol", "paracetamol", "apap"], "s": [],
  "cls": "Nonopioid analgesic, antipyretic", "alert": "Boxed warning: liver injury at high doses.",
  "act": "Lowers prostaglandins in the brain to reduce pain and fever. Little anti-inflammatory effect, and no stomach or platelet effects.",
  "use": ["Mild to moderate pain", "Fever", "Pain when NSAIDs aren't safe"],
  "comp": ["Hepatotoxicity with overdose or chronic high use", "Rare serious skin reactions"],
  "admin": ["Oral, rectal or IV", "Adult maximum usually 4 g/day (often 3 g/day or less with liver risk or older adults)", "Antidote for overdose: acetylcysteine"],
  "contra": ["Severe liver disease", "Caution: alcohol use disorder, malnutrition"],
  "inter": ["Alcohol → liver injury", "Warfarin: high regular doses raise INR", "Hidden acetaminophen in combination products (cold medicines, hydrocodone combos)"],
  "nurse": ["Add up acetaminophen from every source", "Monitor liver tests with long use"],
  "edu": ["Read labels for hidden acetaminophen", "Don't exceed the daily limit", "Avoid alcohol", "Report yellow skin or eyes, dark urine"],
  "eval": ["Pain and fever relieved", "Liver tests normal"]},
 {"n": "Corticosteroids (glucocorticoids)", "cat": "🍬 Endocrine", "p": "prednisone", "k": ["prednisone", "methylprednisolone", "hydrocortisone", "dexamethasone", "solu-medrol", "glucocorticoids", "steroids"], "s": [],
  "cls": "Glucocorticoid; anti-inflammatory, immunosuppressant",
  "act": "Turns down inflammation and the immune response, and replaces cortisol when the adrenal glands don't make enough.",
  "use": ["Asthma, COPD flares", "Autoimmune and inflammatory diseases (RA, lupus, IBD)", "Severe allergic reactions", "Adrenal insufficiency (replacement)", "Cerebral edema (dexamethasone)", "Transplant rejection prevention"],
  "comp": ["Hyperglycemia", "Infection risk, masked infection signs", "Fluid retention, hypertension, hypokalemia", "Osteoporosis, muscle wasting", "GI ulcers", "Mood changes, insomnia", "Cushingoid look with long use", "Adrenal suppression: stopping suddenly → adrenal crisis"],
  "admin": ["Oral in the morning with food (matches the body's rhythm)", "Taper; never stop suddenly after more than a short course", "Inhaled: rinse mouth after (thrush)"],
  "contra": ["Systemic fungal infections", "Live vaccines during high-dose therapy", "Caution: diabetes, heart failure, peptic ulcer, osteoporosis"],
  "inter": ["NSAIDs → GI bleeding", "Diuretics → more potassium loss", "Insulin/diabetes drugs need higher doses", "Vaccines work less well"],
  "nurse": ["Monitor glucose, potassium, BP, weight", "Watch for infection (fever may be hidden)", "Daily weights for fluid"],
  "edu": ["Take with food in the morning", "Never stop suddenly", "Avoid sick people; good hand hygiene", "Calcium, vitamin D and weight-bearing exercise", "Report weight gain, swelling, black stools"],
  "eval": ["Inflammation and symptoms better", "No serious side effects"]},
 {"n": "Proton pump inhibitors (PPIs)", "cat": "🍽️ GI", "p": "omeprazole", "k": ["omeprazole", "pantoprazole", "esomeprazole", "lansoprazole", "protonix", "prilosec", "ppi"], "s": ["prazole"],
  "cls": "Gastric acid reducer",
  "act": "Shuts off the proton pump in stomach cells, the last step of acid making, so acid drops a lot for about 24 hours.",
  "use": ["GERD, erosive esophagitis", "Peptic ulcers, H. pylori (with antibiotics)", "Stress ulcer prevention", "Zollinger-Ellison syndrome", "Protection with NSAID use"],
  "comp": ["Headache, diarrhea", "C. difficile infection", "Pneumonia risk", "With long use: low magnesium, low B12, bone fractures"],
  "admin": ["Oral, 30–60 minutes before breakfast", "Swallow delayed-release forms whole", "IV pantoprazole: follow mixing and timing directions"],
  "contra": ["Hypersensitivity", "Caution: osteoporosis, long-term use"],
  "inter": ["Clopidogrel effect lowered (omeprazole, esomeprazole)", "Lower absorption of drugs that need acid (ketoconazole, iron)", "Warfarin effect may increase"],
  "nurse": ["Monitor magnesium with long use", "Watch for severe diarrhea"],
  "edu": ["Take before breakfast", "Don't crush or chew", "Report watery diarrhea", "Raise the head of the bed, avoid late meals, limit trigger foods"],
  "eval": ["Heartburn and pain relieved", "Ulcer healing"]},
 {"n": "Beta-2 adrenergic agonists", "cat": "🫁 Respiratory", "p": "albuterol", "k": ["albuterol", "levalbuterol", "salmeterol", "formoterol", "proventil", "ventolin", "bronchodilators", "saba", "laba"], "s": ["terol"],
  "cls": "Bronchodilator; short-acting (SABA) or long-acting (LABA)",
  "act": "Stimulates beta-2 receptors in the airways, relaxing the smooth muscle so the airways open.",
  "use": ["Albuterol: quick relief of acute bronchospasm (rescue)", "Exercise-induced bronchospasm", "LABAs (salmeterol, formoterol): long-term control, always with an inhaled steroid in asthma"],
  "comp": ["Tachycardia, palpitations", "Tremor, nervousness", "Hypokalemia, hyperglycemia (high doses)"],
  "admin": ["Inhaler: shake, breathe out, seal lips, press and breathe in slowly, hold about 10 seconds", "Wait 1 minute between puffs", "Using with an inhaled steroid: bronchodilator first, then steroid", "Spacer helps"],
  "contra": ["Hypersensitivity", "LABA alone in asthma (must pair with a steroid)", "Caution: heart disease, hyperthyroidism, diabetes"],
  "inter": ["Nonselective beta blockers block the effect", "MAOIs, tricyclics → heart effects"],
  "nurse": ["Monitor breath sounds, O2 saturation, peak flow, HR", "Check inhaler technique"],
  "edu": ["Albuterol is the rescue inhaler; carry it", "Using the rescue inhaler more than usual means asthma is poorly controlled; call", "Never use a LABA for an attack", "Clean the mouthpiece"],
  "eval": ["Easier breathing, less wheezing", "Better peak flow and O2 saturation"]},
 {"n": "Thyroid hormone (levothyroxine)", "cat": "🍬 Endocrine", "p": "levothyroxine", "k": ["levothyroxine", "synthroid", "thyroid hormone", "t4"], "s": [],
  "cls": "Thyroid hormone replacement", "alert": "Boxed warning: not for weight loss.",
  "act": "Synthetic T4 that replaces missing thyroid hormone and brings metabolism back to normal.",
  "use": ["Hypothyroidism", "Myxedema coma (IV)", "After thyroid removal or radioactive iodine"],
  "comp": ["Too much = hyperthyroid signs: tachycardia, palpitations, nervousness, insomnia, heat intolerance, weight loss", "Angina, dysrhythmias in older or cardiac clients", "Bone loss with overtreatment"],
  "admin": ["Oral, same time each morning on an empty stomach, 30–60 minutes before breakfast, with water", "Start low in older adults and heart disease", "Lifelong therapy; dose changed by TSH"],
  "contra": ["Uncorrected adrenal insufficiency", "Recent MI, thyrotoxicosis", "Caution: heart disease, older adults"],
  "inter": ["Calcium, iron, antacids, PPIs reduce absorption (separate by 4 hours)", "Warfarin effect increases", "Diabetes drug needs may change"],
  "nurse": ["Monitor TSH and T4", "HR, BP, heart symptoms"],
  "edu": ["Take on an empty stomach every morning", "Same brand if possible", "Don't stop; it's lifelong", "Report chest pain, fast heartbeat, nervousness"],
  "eval": ["TSH in normal range", "Energy, weight and temperature tolerance back to normal"]},
 {"n": "SSRIs", "cat": "🧠 Mental health & neuro", "p": "sertraline", "k": ["sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram", "zoloft", "prozac", "selective serotonin reuptake inhibitors"], "s": [],
  "cls": "Antidepressant", "alert": "Boxed warning: suicidal thoughts in children, teens and young adults.",
  "act": "Block serotonin reuptake so more serotonin stays at the synapse. Full effect takes 2–6 weeks.",
  "use": ["Major depression", "Anxiety disorders, panic disorder", "OCD, PTSD", "Bulimia (fluoxetine)", "PMDD"],
  "comp": ["Nausea, insomnia or sleepiness, headache", "Sexual dysfunction", "Weight changes", "Serotonin syndrome: agitation, fever, sweating, tremor, muscle twitching", "Hyponatremia in older adults", "Bleeding risk", "Discontinuation syndrome if stopped suddenly"],
  "admin": ["Oral, usually once daily (morning if it keeps you awake)", "Fluoxetine is long-acting"],
  "contra": ["Within 14 days of an MAOI (5 weeks after fluoxetine)", "Caution: bipolar disorder, bleeding risk, older adults"],
  "inter": ["MAOIs, St. John's wort, tramadol, triptans, linezolid → serotonin syndrome", "NSAIDs, aspirin, warfarin → bleeding", "Alcohol"],
  "nurse": ["Monitor mood and suicide risk, especially early and at dose changes", "Watch for serotonin syndrome", "Sodium in older adults"],
  "edu": ["It takes a few weeks to work; keep taking it", "Report worsening mood or thoughts of self-harm right away", "Don't stop suddenly", "Avoid St. John's wort and alcohol"],
  "eval": ["Mood, sleep, appetite and function better", "Less anxiety"]},
 {"n": "Benzodiazepines", "cat": "🧠 Mental health & neuro", "p": "lorazepam", "k": ["lorazepam", "diazepam", "alprazolam", "midazolam", "clonazepam", "ativan", "valium", "xanax", "anxiolytics"], "s": ["azepam", "azolam"],
  "cls": "Anxiolytic, sedative-hypnotic, anticonvulsant (Schedule IV)", "alert": "Boxed warnings: with opioids, misuse, dependence and withdrawal. IV midazolam is high-alert.",
  "act": "Make GABA work better, calming the brain: less anxiety, sedation, muscle relaxation, seizure control.",
  "use": ["Anxiety, panic", "Status epilepticus (lorazepam, diazepam)", "Alcohol withdrawal", "Procedural sedation (midazolam)", "Muscle spasm (diazepam)", "Insomnia (short term)"],
  "comp": ["Drowsiness, confusion, falls (older adults)", "Respiratory depression (IV, with other depressants)", "Paradoxical agitation", "Dependence; withdrawal can cause seizures", "Anterograde amnesia"],
  "admin": ["IV slowly with resuscitation equipment ready", "Short-term use when possible", "Antidote: flumazenil (can trigger seizures)"],
  "contra": ["Acute narrow-angle glaucoma", "Severe respiratory disease, sleep apnea", "Pregnancy", "Caution: older adults, substance use history"],
  "inter": ["Opioids, alcohol, other CNS depressants → profound sedation, stopped breathing", "Grapefruit juice raises some levels"],
  "nurse": ["Monitor RR, sedation level, BP", "Fall precautions", "Taper to avoid withdrawal"],
  "edu": ["No alcohol", "Don't drive until you know the effect", "Don't stop suddenly", "Store safely"],
  "eval": ["Less anxiety, seizures controlled, calm without oversedation"]},
 {"n": "Aminoglycosides", "cat": "🦠 Anti-infectives", "p": "gentamicin", "k": ["gentamicin", "tobramycin", "amikacin", "neomycin", "streptomycin"], "s": [],
  "cls": "Antibiotic (bactericidal)", "alert": "Boxed warnings: ototoxicity, nephrotoxicity, neuromuscular blockade.",
  "act": "Bind bacterial ribosomes and stop protein making, killing gram-negative aerobic bacteria.",
  "use": ["Serious gram-negative infections (Pseudomonas, E. coli)", "Sepsis (often with a beta-lactam)", "Neomycin oral: bowel prep, hepatic encephalopathy"],
  "comp": ["Ototoxicity: tinnitus, hearing loss, dizziness (can be permanent)", "Nephrotoxicity: rising creatinine, less urine", "Neuromuscular blockade, respiratory paralysis (rare)"],
  "admin": ["IV over 30–60 minutes or IM (not absorbed orally)", "Peak and trough levels; draw trough right before the next dose", "Good hydration"],
  "contra": ["Myasthenia gravis", "Pregnancy (fetal hearing loss)", "Caution: kidney disease, older adults, hearing problems"],
  "inter": ["Loop diuretics, vancomycin, other nephrotoxic drugs → more ear and kidney damage", "Neuromuscular blockers → respiratory depression"],
  "nurse": ["Monitor peak/trough, BUN, creatinine, I&O", "Baseline and ongoing hearing and balance checks", "Encourage fluids"],
  "edu": ["Report ringing in ears, hearing changes, dizziness or less urine", "Drink plenty of fluids"],
  "eval": ["Infection clears (fever, WBC, cultures)", "Hearing and kidney function stay normal"]},
 {"n": "Penicillins", "cat": "🦠 Anti-infectives", "p": "amoxicillin", "k": ["amoxicillin", "penicillin", "ampicillin", "piperacillin-tazobactam", "amoxicillin-clavulanate", "augmentin", "nafcillin"], "s": ["cillin"],
  "cls": "Antibiotic, beta-lactam (bactericidal)",
  "act": "Break down the bacterial cell wall as bacteria grow, so they burst and die.",
  "use": ["Strep throat, ear and sinus infections", "Pneumonia", "Skin infections", "Syphilis (penicillin G)", "Broad-spectrum combos for serious infections"],
  "comp": ["Allergic reactions, from rash to anaphylaxis", "Diarrhea, C. difficile", "Superinfections (thrush, yeast)"],
  "admin": ["Ask about allergies first", "Get cultures before the first dose", "Observe 30 minutes after IM/IV first doses", "Amoxicillin with or without food"],
  "contra": ["Penicillin allergy", "Caution: cephalosporin allergy (small cross-sensitivity), kidney disease"],
  "inter": ["Probenecid raises levels", "May reduce oral contraceptive effect", "Warfarin effect may increase"],
  "nurse": ["Watch for allergic reactions; epinephrine ready", "Monitor infection signs and bowel pattern"],
  "edu": ["Finish the whole course", "Report rash, hives, swelling or trouble breathing", "Report frequent watery stools", "Use backup birth control", "Wear a medical alert ID for allergy"],
  "eval": ["Infection resolves", "No allergic reaction"]},
 {"n": "Vancomycin", "cat": "🦠 Anti-infectives", "p": "vancomycin", "k": ["vancomycin", "vanc", "glycopeptides"], "s": [],
  "cls": "Antibiotic, glycopeptide (bactericidal)",
  "act": "Blocks cell-wall building in gram-positive bacteria, including MRSA.",
  "use": ["MRSA and other serious gram-positive infections", "C. difficile (oral only)", "Endocarditis"],
  "comp": ["Infusion reaction (vancomycin flushing syndrome): flushing and rash of the face, neck and chest, hypotension, from infusing too fast", "Nephrotoxicity", "Ototoxicity", "Phlebitis"],
  "admin": ["IV over at least 60 minutes (longer for big doses)", "Trough (or AUC) levels; draw trough before the next dose", "Oral form only for C. difficile (not absorbed)"],
  "contra": ["Hypersensitivity", "Caution: kidney disease, hearing loss, older adults"],
  "inter": ["Aminoglycosides, loop diuretics, other nephrotoxic drugs → more kidney and ear damage"],
  "nurse": ["Monitor trough, BUN, creatinine, I&O, hearing", "Slow the infusion if flushing appears", "Check the IV site"],
  "edu": ["Report ringing in the ears, less urine, flushing"],
  "eval": ["Infection resolves; cultures clear", "Kidney function stays normal"]},
]

CSS = r'''
#meds .mdChips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
#meds .mdChips button{min-height:44px;padding:6px 12px;border-radius:999px;border:1px solid #3a3a60;background:#1d1f3a;color:inherit;cursor:pointer;font-size:.9rem}
#meds #mdForm{display:flex;gap:8px;flex-wrap:wrap}
#meds #mdIn{flex:1 1 200px;min-height:44px;font-size:1.05rem;padding:8px 12px;border-radius:10px;border:1px solid #555;background:#151628;color:inherit}
#meds .mdHead{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between}
#meds .mdName{font-size:1.35rem;font-weight:700}
#meds .mdSub{color:var(--muted,#aaa);font-size:.9rem}
#meds .mdAlert{background:#ef535022;border-left:4px solid #ef5350;padding:6px 10px;border-radius:8px;margin:8px 0;font-weight:600}
#meds .mdGrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px;margin-top:10px}
#meds .mdBox{border:1px solid #3a3a60;border-radius:12px;padding:10px 12px;background:#17182e}
#meds .mdBox.wide{grid-column:1/-1}
#meds .mdBox h4{margin:0 0 6px;font-size:.95rem;color:#ffd54f}
#meds .mdBox ul{margin:0;padding-left:18px}
#meds .mdBox li{margin:3px 0}
#meds .mdBox.hid .mdBody{filter:blur(7px);user-select:none;cursor:pointer}
#meds .mdBox.hid h4::after{content:" · tap to show";font-weight:400;color:var(--muted,#aaa)}
#meds .mdTools{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
#meds .mdTools .btn{min-height:44px}
#meds .mdSrc{font-size:.8rem;color:var(--muted,#aaa);margin-top:8px}
#meds .mdAi{border-style:dashed}
#meds .card>details>summary{min-height:44px;display:flex;align-items:center;cursor:pointer}
#meds #mdFilter{width:100%;min-height:44px;margin:8px 0;padding:8px 12px;border-radius:10px;border:1px solid #555;background:#151628;color:inherit;box-sizing:border-box}
#meds .mdChips button.sel{background:#ffd54f;color:#222;border-color:#ffd54f}
#meds .mdCat{margin:14px 0 4px;font-weight:700;font-size:1.05rem}
#meds details.mdItem{border:1px solid #3a3a60;border-radius:10px;margin:6px 0;background:#141528}
#meds details.mdItem>summary{min-height:44px;display:flex;align-items:center;flex-wrap:wrap;gap:8px;padding:6px 12px;cursor:pointer;list-style:none}
#meds details.mdItem>summary::-webkit-details-marker{display:none}
#meds details.mdItem>summary b{flex:1 1 auto}
#meds details.mdItem .card{margin:0;border:0;box-shadow:none}
#meds .mdTag{font-size:.75rem;padding:2px 7px;border-radius:999px;background:#2a2c50;color:var(--muted,#bbb);white-space:nowrap}
#meds .mdTag.new{background:#4dd0e1;color:#0b1a1d}
#meds .mdTag.pend{background:#ffb74d;color:#222}
body.light #meds details.mdItem{background:#fafaff;border-color:#d6d6e6}
body.light #meds .mdTag{background:#ececf6;color:#444}
body.light #meds #mdFilter{background:#fff;border-color:#bbb}
body.light #meds .mdChips button.sel{background:#7a4d00;color:#fff;border-color:#7a4d00}
body.cb #meds .mdTag.new{background:#56b4e9}
body.cb #meds .mdTag.pend{background:#e69f00}
body.light #meds .mdBox{background:#fff;border-color:#d6d6e6}
body.light #meds .mdBox h4{color:#7a4d00}
body.light #meds .mdChips button{background:#f3f3fa;border-color:#d0d0e0}
body.light #meds #mdIn{background:#fff;border-color:#bbb}
body.light #meds .mdAlert{background:#ffebee}
body.cb #meds .mdAlert{border-left-color:#0072b2;background:#0072b222}
body.t-bigtap #meds .mdChips button{min-height:52px}
@media print{body.mdPrinting *{visibility:hidden!important}
 body.mdPrinting .mdPrintMe,body.mdPrinting .mdPrintMe *{visibility:visible!important}
 body.mdPrinting .mdPrintMe{position:absolute;left:0;top:0;width:100%}
 body.mdPrinting .mdPrintMe .mdTools{display:none!important}
 body.mdPrinting .mdPrintMe .mdBox{background:#fff;color:#000;border-color:#999;break-inside:avoid}
 body.mdPrinting .mdPrintMe .mdBox h4{color:#000}
 body.mdPrinting .mdPrintMe .mdBox.hid .mdBody{filter:none}}
'''

JS = r'''
(()=>{
 const $m=id=>document.getElementById(id); if(!$m("meds")) return;
 const LS={get:(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
 const F=MED_FIELDS, OTHER="💊 Other", PEND="📥 From your notes: needs filling";
 const ALL=(()=>{ const m=new Map(); [...MEDS_BASE,...MEDS_EXTRA].forEach(e=>{ if(e&&e.n) m.set(e.n.toLowerCase(),e); }); return [...m.values()]; })();
 const CATS=[...new Set(ALL.map(e=>e.cat||OTHER))];
 const norm=s=>String(s||"").toLowerCase().replace(/[®™()]/g," ").replace(/[^a-z0-9\- ]+/g," ").replace(/\s+/g," ").trim();
 const KEY=new Map(); ALL.forEach(e=>{ [e.n,e.p,...(e.k||[])].forEach(x=>{ if(x) KEY.set(norm(x),e); }); });
 const NOT=new Set(["nystatin","cholesterol","sterol"]);
 const lev=(a,b)=>{ if(Math.abs(a.length-b.length)>2) return 9; const d=[...Array(b.length+1).keys()]; for(let i=1;i<=a.length;i++){ let p=d[0]; d[0]=i; for(let j=1;j<=b.length;j++){ const t=d[j]; d[j]=Math.min(d[j]+1,d[j-1]+1,p+(a[i-1]===b[j-1]?0:1)); p=t; } } return d[b.length]; };
 const aiGet=()=>LS.get("ppxMedAI",{});
 function find(q,strict){
  const n=norm(q).replace(/^-/,""); if(!n||NOT.has(n)) return null;
  if(KEY.has(n)) return {e:KEY.get(n),via:"name"};
  const ai=aiGet(); if(ai[n]) return {e:ai[n],via:"ai"};
  const sfx=ALL.find(e=>(e.s||[]).some(s=>n.endsWith(s)&&n.length>s.length+1)); if(sfx) return {e:sfx,via:"suffix"};
  if(strict) return null;
  const part=[...KEY.keys()].find(k=>n.length>=4&&(k.startsWith(n)||(k.includes(n)&&n.length>=5))); if(part) return {e:KEY.get(part),via:"partial"};
  let best=null,bd=3; KEY.forEach((e,k)=>{ const d=lev(n,k); if(d<bd&&n.length>=4){ bd=d; best=e; } }); if(best) return {e:best,via:"spelling"};
  return null;
 }
 const el=(tag,cls,txt)=>{ const x=document.createElement(tag); if(cls) x.className=cls; if(txt!=null) x.textContent=txt; return x; };
 let hide=false, sample=null, curCat="all", busy=false;

 // ── the running library: one card per drug or class, filed by category ──
 // ppxMedLib (synced): { key: {n, ref?:builtInName, cat, d:"YYYY-MM-DD", src:"search"|"notes", pending?:true} }
 const today=()=>new Date().toISOString().slice(0,10);
 const lib=()=>LS.get("ppxMedLib",{});
 const entryOf=c=>c.ref?ALL.find(e=>e.n===c.ref):(aiGet()[norm(c.ai||c.n)]||null);
 function addCard(name,e,src){
  const L=lib(), k=norm(name); if(!k) return;
  const old=L[k];
  const nice=e&&!e.ai&&norm(e.n)===k?e.n:String(name).slice(0,80);
  const card={n:old&&!old.pending?old.n:nice, cat:(e&&e.cat)||(old&&!old.pending&&old.cat)||(e?OTHER:PEND), d:old?old.d:today(), src:old?old.src:src};
  if(e&&!e.ai) card.ref=e.n; else if(e&&e.ai) card.ai=norm(e.n);
  if(!e) card.pending=true;
  L[k]=card;
  const keys=Object.keys(L); if(keys.length>400) keys.sort((a,b)=>(L[a].d<L[b].d?-1:1)).slice(0,keys.length-400).forEach(x=>delete L[x]);
  LS.set("ppxMedLib",L); return card;
 }
 function removeCard(k){ const L=lib(); delete L[k]; LS.set("ppxMedLib",L); drawLib(); }
 const isNew=c=>c.d&&(Date.now()-new Date(c.d).getTime())<3*864e5;

 function plainText(e,typed){ const L=[`MEDICATION: ${typed&&norm(typed)!==norm(e.n)?typed+" ("+e.n+")":e.n}`]; if(e.alert) L.push("ALERT: "+e.alert);
  F.forEach(([k,lab])=>{ const v=e[k]; if(!v||(Array.isArray(v)&&!v.length)) return; L.push("\n"+lab.replace(/^\S+\s/,"").toUpperCase()); (Array.isArray(v)?v:[v]).forEach(x=>L.push("• "+x)); }); return L.join("\n"); }

 // One filled template as a DOM node.
 function cardNode(e,typed,via,opts={}){
  const card=el("div","card"+(e.ai?" mdAi":"")); const head=el("div","mdHead"); const left=el("div");
  const showTyped=typed&&norm(typed)!==norm(e.n);
  left.append(el("div","mdName",showTyped?typed:e.n));
  const sub=[]; if(showTyped) sub.push((e.ai?"":"Class: ")+e.n+(via==="spelling"?` (closest match to “${typed}”)`:""));
  if(e.cat) sub.push(e.cat);
  if(e.p&&!e.ai&&norm(e.p)!==norm(typed||"")) sub.push("Prototype: "+e.p);
  if(e.examples&&e.examples.length) sub.push("Examples: "+e.examples.join(", "));
  if(sub.length) left.append(el("div","mdSub",sub.join(" · "))); head.append(left); card.append(head);
  if(e.alert) card.append(el("div","mdAlert","🚨 "+e.alert));
  const grid=el("div","mdGrid");
  F.forEach(([k,lab])=>{ const v=e[k]; if(!v||(Array.isArray(v)&&!v.length)) return;
   const box=el("div","mdBox"+(["cls","act"].includes(k)?" wide":"")+(hide?" hid":"")); box.append(el("h4",null,lab));
   const body=el("div","mdBody"); if(Array.isArray(v)){ const ul=el("ul"); v.forEach(x=>ul.append(el("li",null,x))); body.append(ul); } else body.append(el("div",null,v));
   box.append(body); box.onclick=()=>box.classList.remove("hid"); grid.append(box); });
  card.append(grid);
  const tools=el("div","mdTools");
  const b=(t,f)=>{ const x=el("button","btn",t); x.type="button"; x.onclick=f; tools.append(x); return x; };
  b("📋 Copy",async ev=>{ const t=plainText(e,typed); try{ await navigator.clipboard.writeText(t); ev.target.textContent="✅ Copied"; }catch(_){ const ta=el("textarea"); ta.value=t; document.body.append(ta); ta.select(); try{document.execCommand("copy"); ev.target.textContent="✅ Copied";}catch(__){} ta.remove(); } });
  b("🖨️ Print",()=>{ document.body.classList.add("mdPrinting"); card.classList.add("mdPrintMe"); try{ window.print(); }catch(_){} setTimeout(()=>{ document.body.classList.remove("mdPrinting"); card.classList.remove("mdPrintMe"); },500); });
  if(sample&&!e.ai&&showTyped) b(`✨ Make one just for ${typed}`,()=>ask(typed,true));
  if(sample&&e.ai) b("🔄 Ask Claude again",()=>ask(e.q||e.n,true));
  if(opts.key) b("🗑️ Remove card",()=>removeCard(opts.key));
  card.append(tools);
  card.append(el("div","mdSrc",e.ai?"✨ Written by Claude. Check it against your ATI book or drug guide.":"Built-in study notes. Check details with your ATI book or a drug guide."));
  return card;
 }
 function show(node){ const out=$m("mdOut"); out.textContent=""; if(node) out.append(node); }

 function lookup(q){ q=String(q||"").trim(); if(!q) return; const r=find(q);
  if(r){ addCard(q,r.e,"search"); show(cardNode(r.e,q,r.via,{key:norm(q)})); drawLib(); }
  else miss(q); }
 function miss(q){ const card=el("div","card");
  card.append(el("div","big",`🤔 “${q}” isn't in the built-in list`));
  if(sample){ card.append(el("p",null,"Claude can fill in the whole template and save the card.")); const go=el("button","btn primary","✨ Ask Claude to fill it in"); go.type="button"; go.onclick=()=>ask(q,false); card.append(go); }
  else card.append(el("p","muted","Try the class name (like “beta blockers”) or a common drug in that class. Built-in classes are listed at the bottom."));
  show(card); }

 async function ask(q,force,quiet){
  q=String(q).slice(0,80).trim(); if(!q||!sample) return null; const n=norm(q), ai=aiGet();
  if(!force&&ai[n]){ addCard(q,ai[n],"search"); if(!quiet){ show(cardNode(ai[n],q,"ai",{key:n})); drawLib(); } return ai[n]; }
  let msg=null; if(!quiet){ const card=el("div","card"); msg=el("div","big","✨ Claude is filling in the template for “"+q+"”…"); card.append(msg); show(card); }
  const prompt=`You fill in a nursing student's medication study template (the layout used for ATI-style review). The student typed: """${q}"""
Write short, accurate study notes in your own words (don't quote textbooks). Use plain language a nursing student can study from.
Return ONLY a JSON object with these keys:
"name": the medication or class name, properly spelled (generic name for a drug),
"isClass": true if it is a class,
"cat": exactly one of ${JSON.stringify([...CATS.filter(c=>c!==OTHER),OTHER])},
"examples": for a class, 2-4 common drugs in it; for a drug, [its class],
"alert": "" or a short note if it is a high-alert medication or has a boxed warning,
"cls": category/class,
"act": expected pharmacological action, 1-2 sentences,
"use": therapeutic uses,
"comp": complications/adverse effects (most serious first),
"admin": medication administration (routes, timing, what to check before giving, key lab ranges, antidote if any),
"contra": contraindications and precautions,
"inter": drug/food/herbal interactions,
"nurse": nursing interventions,
"edu": client education,
"eval": evaluation of medication effectiveness.
All keys except name, isClass, cat, cls, act and alert are arrays of 2-6 short bullet strings.
If the text is not a real medication or medication class, return {"error":"short reason"}.`;
  try{
   let v=null; try{ v=sample.json?await sample.json(prompt):null; }catch(e){ if(e&&e.code) throw e; }
   if(!v){ const r=await sample(prompt); const t=(r&&r.text)||""; const m=t.match(/\{[\s\S]*\}/); v=m?JSON.parse(m[0]):null; }
   if(!v||typeof v!=="object") throw {message:"No answer"};
   if(v.error){ if(msg) msg.textContent="🤔 "+String(v.error).slice(0,200); const L=lib(); if(L[n]&&L[n].pending){ L[n].bad=true; LS.set("ppxMedLib",L); } return null; }
   const s=x=>String(x==null?"":x).slice(0,400), arr=x=>(Array.isArray(x)?x:(x?[x]:[])).slice(0,8).map(s).filter(Boolean);
   const e={n:s(v.name||q).slice(0,80),q,ai:true,cat:CATS.includes(v.cat)||v.cat===OTHER?v.cat:OTHER,examples:arr(v.examples).slice(0,4),alert:s(v.alert),cls:s(v.cls),act:s(v.act)};
   ["use","comp","admin","contra","inter","nurse","edu","eval"].forEach(k=>e[k]=arr(v[k]));
   const A=aiGet(); A[n]=e; A[norm(e.n)]=e; const keys=Object.keys(A); if(keys.length>300) keys.slice(0,keys.length-300).forEach(k=>delete A[k]);
   LS.set("ppxMedAI",A); addCard(q,e,"search");
   if(!quiet){ show(cardNode(e,q,"ai",{key:n})); drawLib(); fillList(); }
   return e;
  }catch(err){
   const t=err&&err.code==="rate_limited"?"⏳ Claude is busy. Try again in a minute.":err&&err.code==="not_granted"?"Claude isn't available on this page.":"😕 That didn't work. Try again, or try the class name.";
   if(msg) msg.textContent=t; if(err&&err.code==="not_granted"){ sample=null; drawLib(); }
   if(quiet) throw err; return null;
  }
 }

 // ── drugs in the notes/slides → cards ──
 function scanNotes(){
  const roots=[...document.querySelectorAll("#notes,#guides,#cheat,#trap,#hacks")]; if(!roots.length) return 0;
  const found=new Map();
  // 1) drugs marked up in the notes (rx markup): every one gets a card, filled or waiting for Claude
  roots.forEach(r=>r.querySelectorAll(".rxn,.rxc").forEach(n=>{ n.textContent.replace(/[()]/g,"").split(/,|\/| and | or /).forEach(x=>{ x=x.trim(); if(x.length>2&&x.length<40&&!/^\d/.test(x)) found.set(norm(x),x); }); }));
  // 2) any built-in drug or class name, or a safe drug suffix, written in plain text
  const text=" "+roots.map(r=>r.textContent).join(" ").toLowerCase()+" ";
  KEY.forEach((e,k)=>{ if(k.length>3&&new RegExp("[^a-z]"+k.replace(/[-]/g,"\\-")+"[^a-z]").test(text)) found.set(k,k); });
  const SCAN=["pril","sartan","olol","dipine","prazole","statin","xaban","parin","azepam","azolam","cillin"];
  (text.match(/[a-z]{5,}/g)||[]).forEach(w=>{ if(!NOT.has(w)&&SCAN.some(s=>w.endsWith(s)&&w.length>s.length+2)) found.set(w,w); });
  const L=lib(); let added=0;
  MEDS_EXTRA.forEach(e=>{ if(e.slides&&!L[norm(e.n)]){ addCard(e.n,e,"notes"); added++; } });
  found.forEach((raw,k)=>{ if(L[k]||lib()[k]) return; const r=find(raw,true); addCard(raw,r?r.e:null,"notes"); added++; });
  return added;
 }

 // ── drawing the library (like 🔤 Terms: category chips, filter, 🆕) ──
 function drawLib(){
  const L=lib(), keys=Object.keys(L); $m("mdCount").textContent=keys.length?`(${keys.length})`:"";
  const count={}; let nNew=0; keys.forEach(k=>{ const c=L[k]; count[c.cat]=(count[c.cat]||0)+1; if(isNew(c)) nNew++; });
  const order=[...CATS,OTHER,PEND].filter((c,i,a)=>a.indexOf(c)===i&&count[c]);
  Object.keys(count).forEach(c=>{ if(!order.includes(c)) order.push(c); });
  if(curCat!=="all"&&curCat!=="new"&&!count[curCat]) curCat="all";
  const bar=$m("mdCats"); bar.textContent="";
  const chip=(id,label)=>{ const c=el("button",curCat===id?"sel":null,label); c.type="button"; c.setAttribute("aria-pressed",curCat===id); c.onclick=()=>{ curCat=id; drawLib(); }; bar.append(c); };
  chip("all",`All (${keys.length})`); if(nNew) chip("new",`🆕 New (${nNew})`); order.forEach(c=>chip(c,`${c} (${count[c]})`));
  const f=norm($m("mdFilter").value);
  const box=$m("mdLib"); box.textContent="";
  if(!keys.length){ box.append(el("p","muted","No cards yet. Search a drug above, or open 📖 Study Notes: drugs in your notes are added here.")); }
  const pend=keys.filter(k=>L[k].pending&&!L[k].bad);
  const fa=$m("mdFillAll"); fa.textContent="";
  if(pend.length&&sample){ const b=el("button","btn primary",`✨ Fill all ${pend.length} card${pend.length>1?"s":""} from your notes`); b.type="button"; b.onclick=()=>fillAll(pend,b); fa.append(b); }
  else if(pend.length) fa.append(el("p","muted",`${pend.length} drug${pend.length>1?"s":""} from your notes need Claude to fill in (open this arcade in Claude to do it).`));
  order.forEach(cat=>{
   if(curCat!=="all"&&curCat!=="new"&&curCat!==cat) return;
   const ks=keys.filter(k=>L[k].cat===cat&&(curCat!=="new"||isNew(L[k]))&&(!f||k.includes(f)||norm(L[k].ref||"").includes(f))).sort((a,b)=>L[a].n.localeCompare(L[b].n));
   if(!ks.length) return;
   box.append(el("div","mdCat",`${cat} · ${ks.length}`));
   ks.forEach(k=>{ const c=L[k]; const d=el("details","mdItem"); const s=el("summary");
    s.append(el("b",null,c.n)); if(c.ref&&norm(c.ref)!==k) s.append(el("span","mdTag",c.ref));
    if(c.pending) s.append(el("span","mdTag pend",c.bad?"not a drug?":"needs filling")); else if(isNew(c)) s.append(el("span","mdTag new","🆕"));
    if(c.src==="notes") s.append(el("span","mdTag","📖 notes"));
    d.append(s);
    d.addEventListener("toggle",()=>{ if(!d.open||d.dataset.done) return; d.dataset.done=1; const e=entryOf(c);
     if(e) d.append(cardNode(e,c.n,"name",{key:k}));
     else { const w=el("div","card"); w.append(el("p",null,c.bad?"Claude didn't recognize this as a medication.":"This drug was found in your notes but isn't in the built-in list."));
      if(sample){ const g=el("button","btn primary","✨ Fill it in with Claude"); g.type="button"; g.onclick=()=>ask(c.n,true); w.append(g); }
      const rm=el("button","btn","🗑️ Remove"); rm.type="button"; rm.onclick=()=>removeCard(k); w.append(rm); d.append(w); } });
    box.append(d); });
  });
 }
 async function fillAll(keys,btn){
  if(busy) return; busy=true; const L=lib(); let done=0;
  for(const k of keys.slice(0,40)){
   btn.textContent=`✨ Filling ${done+1} of ${Math.min(keys.length,40)}…`; btn.disabled=true;
   try{ await ask(L[k].n,true,true); }catch(err){ if(err&&(err.code==="rate_limited"||err.code==="not_granted")) break; }
   done++;
  }
  busy=false; drawLib(); fillList();
 }
 function fillList(){ const dl=$m("mdList"); dl.textContent=""; const names=new Set(); ALL.forEach(e=>{ names.add(e.n); (e.k||[]).forEach(k=>names.add(k)); });
  Object.values(lib()).forEach(c=>names.add(c.n));
  [...names].sort((a,b)=>a.localeCompare(b)).forEach(x=>{ const o=el("option"); o.value=x; dl.append(o); }); }

 // Show/hide this tab from the tab bar itself, so it also works on pages whose tab list predates it.
 { const nav=$m("nav"); if(nav) nav.addEventListener("click",ev=>{ const t=ev.target.closest("button[data-t]"); if(t) $m("meds").classList.toggle("hidden",t.dataset.t!=="meds"); }); }
 $m("mdForm").addEventListener("submit",ev=>{ ev.preventDefault(); lookup($m("mdIn").value); });
 $m("mdFilter").addEventListener("input",drawLib);
 $m("mdHide").onclick=ev=>{ hide=!hide; ev.target.textContent=hide?"👀 Show answers":"🙈 Practice: hide answers"; ev.target.setAttribute("aria-pressed",hide);
  document.querySelectorAll("#meds .mdBox").forEach(b=>b.classList.toggle("hid",hide)); };
 const all=$m("mdAll"); ALL.forEach(e=>{ const c=el("button",null,e.n); c.type="button"; c.onclick=()=>{ $m("mdIn").value=e.n; lookup(e.n); window.scrollTo(0,0); }; all.append(c); });
 // Scan the notes when the tab opens, not at page load, so loading never writes synced data.
 drawLib(); fillList();
 // Cards synced from another device, or notes that render later.
 window.addEventListener("storage",ev=>{ if(ev.key==="ppxMedLib"||ev.key==="ppxMedAI") drawLib(); });
 const nb=document.querySelector('#nav button[data-t="meds"]'); if(nb) nb.addEventListener("click",()=>{ if(scanNotes()){ drawLib(); fillList(); } });
 if(!$m("meds").classList.contains("hidden")&&scanNotes()) drawLib();
 try{ if(window.claude&&claude.use) claude.use("sample").then(s=>{ sample=s||null; drawLib(); }).catch(()=>{}); }catch(e){}
 window.__meds={find,lookup,ask:q=>ask(q,true),scanNotes,lib,list:ALL};
})();
'''


def data(ctx):
    import os
    extra = list(((ctx.get('profile') or {}).get('meds') or {}).get('extra') or [])
    path = os.path.join(ctx.get('work') or '', 'meds', 'meds.json')
    if os.path.exists(path):
        try:
            extra += json.load(open(path, encoding='utf-8'))
        except ValueError as e:
            print('note: meds/meds.json skipped:', e)
    extra = [e for e in extra if isinstance(e, dict) and e.get('n')]
    js = lambda v: json.dumps(v, ensure_ascii=False).replace('</', '<\\/')
    return ('const MED_FIELDS=' + js(FIELDS) + ';\nconst MEDS_BASE=' + js(MEDS_BASE)
            + ';\nconst MEDS_EXTRA=' + js(extra) + ';\n')
