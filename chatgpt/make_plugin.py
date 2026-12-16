"""Build the ChatGPT version of the plugin from the same source as the Claude one.
Usage: python3 chatgpt/make_plugin.py [folder]   ->  <folder>/plugin/ and <folder>/study-arcade-chatgpt.zip
(default folder: study-arcade-chatgpt in the system temp folder, which keeps Windows paths short)
Every edit below must match its source text, so a change to the Claude version that this script
doesn't know about stops the build instead of shipping wrong instructions."""
import json, os, re, shutil, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
if os.name == 'nt' and not HERE.startswith('\\\\'): HERE = '\\\\?\\' + HERE  # allow Windows paths over 260 characters
ROOT = os.path.dirname(HERE)
DEST = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'study-arcade-chatgpt')
OUT = os.path.join(DEST, 'plugin'); ZIP = os.path.join(DEST, 'study-arcade-chatgpt.zip')
REPO = 'https://github.com/DemonicSiren/study-arcade'
SK = 'skills/study-arcade/'; REF = SK + 'references/'; KIT = REF + 'build-kit/'


def rd(p): return open(os.path.join(OUT, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(OUT, p), 'w', encoding='utf-8', newline='\n').write(s)


def edit(path, pairs):
    s = rd(path)
    for old, new in pairs:
        if s.count(old) != 1: sys.exit(f'{path}: expected 1 match, found {s.count(old)}: {old[:90]!r}')
        s = s.replace(old, new)
    wr(path, s)


def swap_line(path, start, new, drop_children=False):
    """Replace the one line starting with `start` (and its more-indented lines)."""
    L = rd(path).split('\n'); hit = [i for i, l in enumerate(L) if l.startswith(start)]
    if len(hit) != 1: sys.exit(f'{path}: expected 1 line, found {len(hit)}: {start[:90]!r}')
    i = hit[0]; j = i + 1; ind = len(L[i]) - len(L[i].lstrip())
    if drop_children:
        while j < len(L) and L[j].strip() and len(L[j]) - len(L[j].lstrip()) > ind: j += 1
    L[i:j] = [new] if new is not None else []
    wr(path, '\n'.join(L))


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, 'skills'), os.path.join(OUT, 'skills'), ignore=shutil.ignore_patterns('__pycache__', '*.pyc', 'site', 'build', 'shot_*'))
    shutil.copytree(os.path.join(HERE, 'assets'), os.path.join(OUT, 'assets'))
    shutil.copy(os.path.join(ROOT, 'LICENSE.md'), OUT); shutil.copy(os.path.join(HERE, 'README.md'), OUT)
    shutil.copy(os.path.join(HERE, 'sources.md'), os.path.join(OUT, REF, 'sources.md'))

    # ----- SKILL.md -----
    edit(SK + 'SKILL.md', [
        ('running glossary, themes, account-synced progress)', 'running glossary, themes, saved progress)'),
        ('Includes 72 accessibility', 'Includes 71 accessibility'),
        ('per exam and publish it as an artifact.', 'per exam and give it to the student as a downloadable `.html` file. Make the page with the build kit in `references/build-kit/`; never hand-write a smaller page instead.'),
        ("or runs `/study-arcade:start`, gets the **guided start**", 'gets the **guided start**'),
        ('its setup falls back to two AskUserQuestion calls:', 'its setup falls back to two short rounds. Ask each round in chat as a numbered list with lettered choices, so the student can answer like "1A, 2C". Wait for the answer before the next round:'),
        ('**Call 1, the course** (≤4 questions', '**Round 1, the course** (≤4 questions'),
        ('**Call 2, how they learn** (see `learning-tools.md`): two select-all-that-apply questions', '**Round 2, how they learn** (see `learning-tools.md`): select-all-that-apply questions'),
        (' Ask that one in plain chat if the question tool has no text field.', ''),
        ('2. **Parallel helpers:** one per chapter or system group.', '2. **Content, one chapter or system group at a time.** If you can run subagents, give each one a chapter; otherwise do the chapters in order yourself and save each file before starting the next. "Helper" in these files means whoever is writing that chapter.'),
        ('works in its OWN scratch folder.', 'works in its OWN scratch folder. Long exams may take several replies: say which chapters are done and carry on from the saved files.'),
        ('   - Run `ARCADE_WORK=<work> python3 build_final.py`.', '   - Copy `references/build-kit/` into a writable folder first if the plugin folder is read-only. It needs Python 3 and Pillow, plus python-pptx for reading slides. Never install over an error silently: if Python can\'t run here, tell the student and offer the notes and questions in chat.\n   - Run `ARCADE_WORK=<work> python3 build_final.py`.'),
        ('with `test_all_tabs.py`: every', 'with `test_all_tabs.py` if Playwright and Chromium are available: every'),
        (' Test sync with `test_sync_two_devices.py`.', ' If they aren\'t, say the page was built but not opened, and ask the student to check it.'),
        ("5. **Publish:** declare `{db:{}, user:{}, sample:{}, tts:{}, downloads:true}` first (`sample` lets 💊 Med Cards and 🎬 Study Studio ask Claude; `tts` narrates Studio lessons; `downloads` lets 💾 save buttons work) (add `room:{}` if the student wants 👥 Study buddy and ⚔️ Quiz battle with classmates), then publish. Add `dictation:{}` if the student wants 🎤 speech-to-text or 💬 live captions (computers only). Also save the profile library with the arcade.",
         "5. **Deliver:** give the student three download links: the arcade (the `.html` file in `<work>/site/`, renamed for the exam), `study-arcade-profiles.json` and the updated `glossary.json`. Ask them to keep the last two, or add them to their ChatGPT Project, for the next exam.\n   - Tell them progress saves in the browser they open the page in, and that ⚙️ Settings → 🧹 Reset and backup moves it to another device.\n   - **Phone or shared link:** a downloaded page may not run fully on a phone. If ChatGPT Sites is available and the student wants a link, offer to publish the finished file unchanged as a private Site. Publish only after they say yes, and warn them not to make teacher questions or classmates' guides public."),
        ("save the master as `glossary.json` in the student's private arcade.", 'give the student the master as `glossary.json` with every arcade.'),
        ("That's 72 tools", "That's 71 tools"),
        ("narrated video lessons and two-host audio chats from the notes or the student's own material; ⚡ Quick lesson needs no AI.", "⚡ Quick lesson turns the notes or the student's own material into a narrated video lesson. (Its AI-written video and audio lessons need a live AI connection that a downloaded page doesn't have.)"),
        ("- **☁️ Sync:** settings and progress follow the viewer's Claude account in each arcade. 📤/📥 settings codes carry them between arcades.", '- **💾 Save & carry over:** settings and progress are saved in the browser. 📤/📥 settings codes carry settings between arcades and devices; the progress backup file carries scores.'),
    ])

    edit(SK + 'SKILL.md', [("The artifact page frame blocks the microphone on every device, so never tell a student to look for a mic setting. Point them to their phone's recorder and 🎙️ Lectures → 📁 Add recordings. Record and 📝 Transcribe do work when the arcade's `.html` file is opened in a computer's browser, so offer the file if they want those.", "🎙️ Record and 📝 Transcribe work when the student opens the downloaded `.html` file in a computer's browser. On a phone, or where a page can't use the microphone, point them to the phone's own recorder and 🎙️ Lectures → 📁 Add recordings.")])

    # ----- guided start -----
    edit(REF + 'onboarding.md', [
        ("says they're new, runs `/study-arcade:start`, or seems", "says they're new, or seems"),
        ('"your study page", not "artifact"; never', '"your study page"; never'),
        ('Never more than 4 choices.', 'Never more than 4 choices. Ask in chat as a numbered list with lettered choices, then wait for the answer.'),
        ('Then one AskUserQuestion, "How do you want to start?":', 'Then ask one question, "How do you want to start?":'),
        ('build the demo (below), give the link, then', 'build the demo (below), give the file, then'),
        ('Publish it as a private artifact titled "[Sample] Study Arcade demo" with `{db:{}, user:{}}`, and say:', 'Give it as a download named `Sample Study Arcade demo.html`, and say:'),
        ('**Round A, confirm (one AskUserQuestion, up to 4 questions):**', '**Round A, confirm (up to 4 questions in one message):**'),
        ('the date as free text via Other, or', 'the date, or'),
        ('**Round B, how you learn (one AskUserQuestion):**', '**Round B, how you learn (one message):**'),
        ('Free text via Other; "Skip" is fine.', '"Skip" is fine.'),
        ('You can leave this chat open and come back."', 'Long exams may take several replies, so say *continue* if I stop."'),
        ('⬜ Check on phone size · ⬜ Publish', '⬜ Check the page · ⬜ Your download'),
        ('glossary → build → test → publish.', 'glossary → build → test → download links.'),
        ('> 🎉 **Your arcade is ready:** <link>\n> 1. Open it.', '> 🎉 **Your arcade is ready:** <download link>\n> 1. Download it and open it in your browser.'),
        (' (or `/study-arcade:update`). Your settings, scores and glossary carry over.', ', and add your `study-arcade-profiles.json` and `glossary.json`. Your settings and glossary carry over.'),
        ('"What can this do?" or `/study-arcade:help`: answer', '"What can this do?": answer')])

    # ----- reference files -----
    edit(REF + 'customize.md', [
        ("in the student's Claude Project.", "in the student's ChatGPT Project."),
        ("3. `study-arcade-profiles.json` inside the student's latest arcade artifact.", '3. The `STUDYPROFILE-…` code from their latest arcade (⚙️ Settings → 📋 Arcade profile). Ask for it if they have made one before.'),
        ('With no Project, save it as a file inside the arcade artifact.', 'Files here may not last after the chat, so always give the student the updated library as a download too.'),
        ('(one AskUserQuestion call)', '(one numbered list in chat)'),
        (' If the question tool has no free-text field, ask that one in plain chat.', ''),
        ('their own saved (and synced) settings win', 'their own saved settings win'),
    ])
    edit(REF + 'glossary-README.md', [("save the updated master as `glossary.json` inside the student's private arcade artifact, so", 'give the student the updated master as a `glossary.json` download, so')])
    edit(REF + 'starter-settings.md', [('☁️ Sync & carry over', '💾 Save & carry over'), (' Synced account data still wins once it loads.', " The student's own saved settings still win.")])
    edit(REF + 'learning-tools.md', [
        ('11 groups and 72 tools', '11 groups and 71 tools'), ('their choices sync with their settings', 'their choices save with their settings'),
        ('(second AskUserQuestion call in first-time setup)', '(second round of first-time setup, asked in chat)'),
        (' (`kind: "text"`; if the question tool has no free-text field, ask this in plain chat). Placeholder:', ' (free text). Example answer:')])
    swap_line(REF + 'learning-tools.md', '| `buddy` |', None)
    edit(REF + 'features.md', [
        ('(needs the `sample` capability; the button hides without it); drugs from the notes wait in 📥 "needs filling" with a ✨ Fill all button (up to 40 at a time).', '(only in a page with a live AI connection; the button hides in a downloaded page). Drugs from the notes wait in 📥 "needs filling", so write cards for them in `<work>/meds/meds.json` before building.'),
        ('🎬 Video lesson (Claude writes', '🎬 Video lesson (hidden in a downloaded page; the AI writes'),
        ('In an artifact the frame blocks the microphone and the model download, so Record and Transcribe are hidden and the tab says why.', 'If the page is shown inside a frame that blocks the microphone, Record is hidden and the tab says why.'),
        ('(artifact CSP blocks iframes/embeds;', '(no iframes or embeds;'), ('11 collapsible groups, 72 tools', '11 collapsible groups, 71 tools'),
        ("Tell the student's the themes sync to the student's account (see ☁️ Sync).", 'Themes save in the browser (see 💾 Save & carry over).')])
    swap_line(REF + 'features.md', '  - **☁️ Sync & carry over:**', '  - **💾 Save & carry over:** settings and progress are saved in localStorage, so they stay in one browser. 📤 "Copy my settings code" (`STUDYARCADE-` + base64 JSON) and 📥 "Paste a settings code" carry the look and tools to another arcade or device. 🧹 Reset and backup downloads and restores progress as a .json file. When the student gives you their settings code, put it in `look.settings_code` so new arcades start with it.', True)
    swap_line(REF + 'features.md', '  - **📊 Progress & scores per account, per arcade:**', '  - **📊 Progress & scores per arcade:** every progress key is saved in localStorage with its own key suffix. A 📊 My progress card at the top of Game Plan shows XP, best quiz, best/last mock, notes done x/y, cards mastered, weak spots, timeline blocks and game records.', True)

    # ----- text inside the page -----
    edit(KIT + 'settings_ext.py', [
        ('Changes apply right away and follow your Claude account (see ☁️ Sync at the bottom).', 'Changes apply right away and save in this browser (see 💾 Save &amp; carry over at the bottom).'),
        ('☁️ Sync &amp; carry over', '💾 Save &amp; carry over'), ('Checking your account…', 'Saved in this browser.'),
        ('follow your Claude account to any device where you open <b>this</b> arcade. Each arcade keeps its own progress. To bring them into a <b>different</b> arcade, copy your settings code here and paste it into the other arcade\'s Settings (or send it to Claude so new arcades start with it).',
         'save in this browser, on this device. Each arcade keeps its own. To use your look and tools in <b>another</b> arcade or device, copy your settings code here and paste it there (or send it to ChatGPT so new arcades start with it). To move your <b>scores and progress</b>, use 🧹 Reset and backup below.'),
        ('📱 Saved on this device (account sync not available here).', '💾 Saved in this browser.'),
    ])
    edit(KIT + 'lecture_ext.py', [(' Or ask Claude for this arcade as a file and open it on a computer: 📝 Transcribe works there.', ' Or open the downloaded .html file on a computer: 📝 Transcribe works there.'), ('The artifact page frame refuses', 'Some page frames refuse')])
    edit(KIT + 'write_ext.py', [('The artifact page frame refuses', 'Some page frames refuse')])
    edit(KIT + 'sync_ext.py', [('msg("📱 Progress saved on this device"); return;', 'msg("💾 Progress saved in this browser"); return;')])
    edit(KIT + 'reports_ext.py', [
        ("live in this browser's storage on this device, and (if you are signed in to Claude) in two private records on your account, one for settings and one for progress. Nobody else can see them.", "live only in this browser's storage on this device. Download a backup first if you may want them again."),
        ('Your version shows in every quiz on this account.', 'Your version shows in every quiz in this browser.')])
    edit(KIT + 'tools_a11y_ext.py', [('Your choices save to your account with your other settings.', 'Your choices save in this browser with your other settings.')])
    edit(KIT + 'studio_ext.py', [
        ("🎬 and 🎧 need Claude, which isn't available in this view. ⚡ Quick lesson still works.", "🎬 and 🎧 need a live AI connection, which a downloaded page doesn't have. ⚡ Quick lesson works here."),
        ("Claude isn't available here. Try ⚡ Quick lesson.", "That isn't available here. Try ⚡ Quick lesson.")])
    edit(KIT + 'medcard_ext.py', [(' need Claude to fill in (open this arcade in Claude to do it).', " aren't filled in yet. Ask ChatGPT to add them to your arcade.")])
    edit(KIT + 'tour_ext.py', [('Your settings and scores follow your Claude account.', 'Your settings and scores save in this browser.')])
    edit(KIT + 'watch_ext.py', [("The arcade link must be shared publicly, because the watch can't sign in to Claude.", 'The watch needs a public web link to the arcade; a downloaded file won\'t open there.')])
    edit(KIT + 'extras_ext.py', [('✅ Saved (it syncs with your progress).', '✅ Saved with your progress.')])
    swap_line(KIT + 'extras_ext.py', '    "focus": [("buddy"', None)
    edit(KIT + 'build_final.py', [('(artifacts are capped at 16 MB)', '(keeps the download small enough for phones)')])
    edit(KIT + 'extract_slide_images.py', [('the 16 MB artifact cap', 'the 15.5 MB size limit')])

    # ----- everything else that says Claude -----
    left = []
    for d, _, fs in os.walk(os.path.join(OUT, 'skills')):
        for f in fs:
            p = os.path.relpath(os.path.join(d, f), OUT)
            if f == 'glossary.json' or f.endswith('.svg'): continue
            s = rd(p); n = re.sub(r'\bClaude\b', 'ChatGPT', s)
            if f.endswith('.py'): n = re.sub(r'artifact (capability|"downloads")', r'host \1', n)
            if n != s: wr(p, n)
            for i, l in enumerate(n.split('\n'), 1):
                t = re.sub(r'window\.claude|claude\.use|claude\.ai/share', '', l)
                if re.search(r'claude|AskUserQuestion|artifact|72 (tools|accessibility)', t, re.I): left.append(f'{p}:{i}: {l[:140]}')
    if left: sys.exit('Claude-only text left over:\n' + '\n'.join(left))

    # ----- manifest -----
    src = json.load(open(os.path.join(ROOT, '.claude-plugin', 'plugin.json'), encoding='utf-8'))
    desc = ('Turns lecture slides, teacher practice questions and study guides into one interactive, accessibility-first study page: notes, practice and mock exams, '
            'flashcards, games, a growing glossary, 71 learning tools and 20 themes. Profile-based for any course; nursing presets included.')
    wr('plugin.json', json.dumps({
        '$schema': 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json', 'name': 'study-arcade', 'version': src['version'], 'description': desc,
        'author': {'name': src['author']['name']}, 'homepage': REPO, 'repository': REPO, 'license': src['license'], 'keywords': src['keywords'],
        'extensions': {'com.openai': {'interface': {
            'displayName': 'Study Arcade', 'shortDescription': 'Turn slides into a study page',
            'longDescription': desc + ' Upload your course files, answer a few questions about how you learn, and get a page you can download and study from. Progress is saved in your browser.',
            'developerName': src['author']['name'], 'category': 'Education', 'capabilities': ['Read', 'Write'],
            'websiteURL': REPO, 'supportURL': REPO + '/issues', 'privacyPolicyURL': REPO + '#-privacy', 'termsOfServiceURL': REPO + '/blob/main/LICENSE.md',
            'defaultPrompt': ['Make a study arcade for my next exam.', 'Set up my study arcade profile.', 'Add a study arcade profile for another class.'],
            'brandColor': '#4B2FB8', 'brandColorDark': '#A996FF', 'composerIcon': './assets/icon.svg', 'logo': './assets/logo.svg'},
            'onboardingSkill': './skills/study-arcade/SKILL.md'}}}, ensure_ascii=False, indent=2) + '\n')

    # ----- zip (plugin.json at the top level) -----
    if os.path.exists(ZIP): os.remove(ZIP)
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(OUT):
            for f in sorted(fs):
                full = os.path.join(d, f); z.write(full, os.path.relpath(full, OUT).replace(os.sep, '/'))
        n = len(z.namelist())
    print(f'OK {ZIP} ({n} files, {os.path.getsize(ZIP) / 1e6:.2f} MB)')


if __name__ == '__main__': main()
