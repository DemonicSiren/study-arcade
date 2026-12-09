import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m: m.type=="error" and errs.append(m.text))
    pg.goto("file://'+__import__('os').path.join(__import__('os').environ.get('ARCADE_WORK','.'),'site','index.html')+'")
    tabs=["plan","notes","guides","sprint","test","cpq","ncx","weak","mock","trap","cheat","flash","hacks","games"]
    for t in tabs:
        pg.click(f'#nav button[data-t="{t}"]'); assert pg.is_visible("#"+t), t
    print("timeline days",pg.locator("#tl .tlday").count(), pg.inner_text("#tlCount"), pg.inner_text("#tlWhen"))
    pg.click('#nav button[data-t="plan"]'); pg.fill("#tlDate","2026-12-10"); pg.dispatch_event("#tlDate","change"); print(" ->10th days",pg.locator("#tl .tlday").count())
    pg.fill("#tlDate","2026-12-22"); pg.dispatch_event("#tlDate","change"); print(" ->22nd days",pg.locator("#tl .tlday").count(), pg.inner_text("#tl .tlday >> nth=0")[:120].replace("\n"," | "))
    pg.fill("#tlDate","2026-12-15"); pg.dispatch_event("#tlDate","change")
    pg.locator('#tl button[data-sc^="nch"]').first.click(); print("go->",pg.evaluate("activeTab"))
    pg.click('#nav button[data-t="notes"]'); print("notes",pg.locator("#notes details").count())
    pg.click('#nav button[data-t="guides"]'); print("guides",pg.locator("#guides details.gsec").count()); pg.locator('#guides button[data-gq]').first.click(); print(" ",pg.inner_text("#guidesArea")[:70].replace("\n"," | ")); pg.keyboard.press("1")
    pg.click('#nav button[data-t="test"]'); pg.click("#testGo"); print(pg.inner_text("#testArea")[:80].replace("\n"," | "))
    pg.keyboard.press("1"); pg.keyboard.press("Enter")
    pg.click('#nav button[data-t="sprint"]'); print(pg.inner_text("#sprintCh").replace("\n"," ")[:300]); pg.locator('#sprintCh button').nth(1).click(); pg.click("#sprintGo"); print(pg.inner_text("#sprintArea")[:60].replace("\n"," | "))
    pg.click('#nav button[data-t="flash"]'); print(pg.inner_text("#flashCount"))
    for tab in ["ncx","cpq"]:
        pg.click(f'#nav button[data-t="{tab}"]'); print(tab, pg.locator(f"#{tab}Topics .card").count())
        pg.locator(f'#{tab}Topics button[data-sp]').first.click(); print("  ",pg.inner_text(f"#{tab}Area")[:70].replace("\n"," | ")); pg.keyboard.press("1")
    pg.click('#nav button[data-t="mock"]'); pg.uncheck("#mockBreath"); pg.click("#mockGo"); print("mock",pg.inner_text("#mockArea")[:90].replace("\n"," | "))
    pg.click('#nav button[data-t="weak"]'); print("weak",pg.inner_text("#weakSum")[:80].replace("\n"," "))
    pg.click('#nav button[data-t="trap"]'); pg.locator('#trapGo button').first.click(); print("trap",pg.inner_text("#trapArea")[:50].replace("\n"," | "))
    pg.click('#nav button[data-t="games"]'); n=pg.locator("#gMenu .gcard").count(); print("games",n)
    for i in range(n):
        pg.click('#nav button[data-t="games"]'); pg.evaluate("gMenu()"); g=pg.locator("#gMenu .gcard").nth(i); gid=g.get_attribute("data-g"); g.click(); pg.wait_for_timeout(300)
        if gid in("sort","laundry","tidy","slots"):
            c=pg.locator("#gArea .gcard").first
            if c.count(): c.click(); pg.wait_for_timeout(200)
        if gid=="blast": pg.keyboard.press("1"); pg.wait_for_timeout(200)
        print("  ",gid,pg.inner_text("#gArea")[:90].replace("\n"," | "))
    pg.set_viewport_size({"width":390,"height":900}); pg.click('#nav button[data-t="plan"]'); pg.screenshot(path="m_plan.png")
    pg.click('#nav button[data-t="notes"]'); pg.screenshot(path="m_notes.png")
    pg.click('#nav button[data-t="guides"]'); pg.locator("#guides details.gsec").first.click(); pg.screenshot(path="m_guides.png")
    print("errors",errs)
