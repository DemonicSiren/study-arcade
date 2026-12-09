import json
from playwright.sync_api import sync_playwright
STORE={}
STUB="""
window.claude={use:async(n)=>{ if(n==='user') return {id:async()=>'u1'};
 if(n==='db') return {collection:(p)=>({doc:(d)=>{const key=p+'/'+d; return {
   get:async()=>{const v=await window.__dbget(key); return {exists:v!=null, data:()=>v?JSON.parse(v):undefined, metadata:{fromCache:false}};},
   set:async(o)=>{await window.__dbset(key,JSON.stringify(o));} };}})};
 return null; }};
"""
with sync_playwright() as p:
    b=p.chromium.launch()
    def dev(name):
        c=b.new_context(viewport={"width":390,"height":844}); c.add_init_script(STUB)
        c.expose_function("__dbget",lambda k: STORE.get(k)); c.expose_function("__dbset",lambda k,v: STORE.__setitem__(k,v))
        pg=c.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.goto("file://'+__import__('os').path.join(__import__('os').environ.get('ARCADE_WORK','.'),'site','index.html')+'"); pg.wait_for_timeout(800); return pg,errs
    A,ea=dev("A")
    A.click('#nav button[data-t="settings"]'); A.locator('#stTheme button[data-v="l-sage"]').click()
    A.click('#nav button[data-t="sprint"]'); A.click("#sprintGo")
    for i in range(3): A.keyboard.press("1"); A.keyboard.press("Enter")
    A.click('#nav button[data-t="notes"]'); A.locator("#notes details.note input[type=checkbox]").first.check()
    A.wait_for_timeout(2500); print("A:",A.inner_text("#myProgSync"), "| store keys:",list(STORE))
    pa=A.inner_text("#myProgGrid").replace("\n"," ")
    B,eb=dev("B"); B.wait_for_timeout(1500)
    print("B theme:",B.evaluate("document.body.className")); print("A grid:",pa); print("B grid:",B.inner_text("#myProgGrid").replace("\n"," ")); print("B sync:",B.inner_text("#myProgSync"))
    print(ea,eb)
