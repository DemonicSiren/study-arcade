"""Deeper click-through of every enabled tab and all games (tests/run_tests.py is the main suite).

Usage: ARCADE_WORK=<work folder> python test_all_tabs.py
Reads the enabled tabs from <work>/profile.json, sets exam dates relative to today,
and writes screenshots into <work>/.
"""
import datetime, json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

WORK = Path(os.environ.get('ARCADE_WORK', '.')).resolve()
prof = json.loads((WORK / 'profile.json').read_text(encoding='utf-8')) if (WORK / 'profile.json').exists() else {}
ALL = ["plan", "notes", "guides", "sprint", "test", "cpq", "ncx", "weak", "mock", "trap", "cheat", "flash", "hacks", "games"]
TABS = [t for t in ALL if (prof.get('tabs') or {}).get(t, True)]
day = lambda n: (datetime.date.today() + datetime.timedelta(days=n)).isoformat()

with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    pg.goto((WORK / 'site' / 'index.html').as_uri())
    for t in TABS:
        pg.click(f'#nav button[data-t="{t}"]'); assert pg.is_visible("#" + t), t
    on = lambda t: t in TABS
    if on("plan"):
        pg.click('#nav button[data-t="plan"]')
        for n in (1, 13, 6):
            pg.fill("#tlDate", day(n)); pg.dispatch_event("#tlDate", "change"); print(f"exam in {n} days: {pg.locator('#tl .tlday').count()} plan days")
        go = pg.locator('#tl button[data-sc^="nch"]')
        if go.count() and on("notes"): go.first.click(); print("go ->", pg.evaluate("activeTab"))
    if on("notes"): pg.click('#nav button[data-t="notes"]'); print("notes", pg.locator("#notes details").count())
    if on("guides"):
        pg.click('#nav button[data-t="guides"]'); print("guides", pg.locator("#guides details.gsec").count())
        if pg.locator('#guides button[data-gq]').count(): pg.locator('#guides button[data-gq]').first.click(); pg.keyboard.press("1")
    if on("test"): pg.click('#nav button[data-t="test"]'); pg.click("#testGo"); pg.keyboard.press("1"); pg.keyboard.press("Enter")
    if on("sprint"): pg.click('#nav button[data-t="sprint"]'); pg.locator('#sprintCh button').nth(1).click(); pg.click("#sprintGo")
    if on("flash"): pg.click('#nav button[data-t="flash"]'); print(pg.inner_text("#flashCount"))
    for tab in ["ncx", "cpq"]:
        if not on(tab): continue
        pg.click(f'#nav button[data-t="{tab}"]'); sp = pg.locator(f'#{tab}Topics button[data-sp]')
        if sp.count(): sp.first.click(); pg.keyboard.press("1")
    if on("mock"): pg.click('#nav button[data-t="mock"]'); pg.uncheck("#mockBreath"); pg.click("#mockGo")
    if on("weak"): pg.click('#nav button[data-t="weak"]')
    if on("trap"):
        pg.click('#nav button[data-t="trap"]')
        if pg.locator('#trapGo button').count(): pg.locator('#trapGo button').first.click()
    if on("games"):
        pg.click('#nav button[data-t="games"]'); n = pg.locator("#gMenu .gcard").count(); print("games", n)
        for i in range(n):
            pg.click('#nav button[data-t="games"]'); pg.evaluate("gMenu()"); g = pg.locator("#gMenu .gcard").nth(i); gid = g.get_attribute("data-g"); g.click(); pg.wait_for_timeout(300)
            if gid in ("sort", "laundry", "tidy", "slots") and pg.locator("#gArea .gcard").count(): pg.locator("#gArea .gcard").first.click()
            if gid == "blast": pg.keyboard.press("1")
            print("  ", gid, pg.inner_text("#gArea")[:60].replace("\n", " | "))
    pg.set_viewport_size({"width": 390, "height": 900})
    for t in ("plan", "notes", "guides"):
        if on(t): pg.click(f'#nav button[data-t="{t}"]'); pg.screenshot(path=str(WORK / f"m_{t}.png"))
    print("errors", errs); b.close()
    sys.exit(1 if errs else 0)
