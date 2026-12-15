"""🧩 My own tabs and link buttons (add-on).

⚙️ Settings › 🧩 My tabs & links lets a student add their own buttons to the tab bar:
- 🔗 Link button: opens a website (school portal, a video playlist, a drug guide…) in a new tab.
- 📄 My own tab: a page in the arcade with their notes, a list of links and, if they
  like, the website shown right inside the tab (works only for sites that allow it).
Saved in ppxTabs as {list:[…]} (synced to the account, so the buttons follow them to every device).
Buttons sit before 🔤 Terms and work with 🗂️ My tabs (reorder, hide, start tab).
Profile: `custom_tabs` (same shape as ppxTabs) gives an arcade starting buttons.
"""
import json

SETTINGS_CARD = '''
    <div class="card" id="ctCard"><div class="big">🧩 My tabs &amp; links</div>
      <p class="muted" style="margin:6px 0">Add your own buttons to the tab bar: a link to any website, or your own tab with notes and links. They follow your account to every device.</p>
      <div id="ctList"></div>
      <form id="ctForm" autocomplete="off" novalidate>
        <div class="ctRow"><label>Icon <input id="ctE" maxlength="4" value="🔗" aria-label="Icon (an emoji)"></label>
          <label style="flex:1">Name <input id="ctN" maxlength="30" placeholder="e.g. School portal" required></label></div>
        <div class="ctRow" role="radiogroup" aria-label="Kind of button">
          <label class="ctPick"><input type="radio" name="ctK" value="link" checked> 🔗 Link button (opens a website)</label>
          <label class="ctPick"><input type="radio" name="ctK" value="page"> 📄 My own tab</label></div>
        <label class="ctFull">Website <input id="ctU" type="text" inputmode="url" autocapitalize="off" spellcheck="false" placeholder="https://…"></label>
        <div id="ctPageBits" class="hidden">
          <label class="ctPick"><input type="checkbox" id="ctEm"> Show the website inside the tab (only some sites allow this)</label>
          <label class="ctFull">My notes <textarea id="ctNotes" rows="4" placeholder="Anything you want on this tab"></textarea></label>
          <label class="ctFull">More links, one per line: <span class="muted">Name | https://…</span> <textarea id="ctLinks" rows="3" placeholder="Drug guide | https://…"></textarea></label>
        </div>
        <div class="row"><button class="btn primary" id="ctSave" type="submit">➕ Add to my tabs</button>
          <button class="btn hidden" id="ctCancel" type="button">Cancel</button><span id="ctMsg" class="muted" role="status"></span></div>
      </form>
    </div>
'''

CSS = r'''
#ctCard .ctRow{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
#ctCard label{display:flex;flex-direction:column;gap:4px;font-size:.9rem}
#ctCard label.ctPick{flex-direction:row;align-items:center;gap:8px;min-height:44px;cursor:pointer}
#ctCard label.ctFull{margin:8px 0}
#ctCard input:not([type=radio]):not([type=checkbox]),#ctCard textarea{min-height:44px;padding:8px 10px;border-radius:10px;border:1px solid #555;background:#151628;color:inherit;font:inherit;box-sizing:border-box;width:100%}
#ctCard #ctE{width:64px;text-align:center;font-size:1.2rem}
#ctCard .ctItem{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:6px 0;border-bottom:1px solid #2c2f5c}
#ctCard .ctItem .xn{flex:1 1 100%;font-weight:600}
#ctCard .ctItem .btn{min-height:44px}
.ctSec .ctNotes{white-space:pre-wrap;line-height:1.55}
.ctSec .ctLinks{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.ctSec .ctLinks a{min-height:44px;display:inline-flex;align-items:center}
.ctSec iframe{width:100%;height:70vh;border:1px solid #2c2f5c;border-radius:12px;background:#fff;margin-top:10px}
body.light #ctCard input:not([type=radio]):not([type=checkbox]),body.light #ctCard textarea{background:#fff;border-color:#bbb}
body.light #ctCard .ctItem{border-color:#e0e0ee}
body.light .ctSec iframe{border-color:#d6d6e6}
'''

JS = r'''
(()=>{
 const $c=id=>document.getElementById(id), nav=$c("nav"); if(!nav) return;
 const LS={get:(k,d)=>{try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
 const el=(tag,cls,txt)=>{ const x=document.createElement(tag); if(cls) x.className=cls; if(txt!=null) x.textContent=txt; return x; };
 const okUrl=u=>/^https?:\/\/[^\s<>"']+\.[^\s<>"']+/i.test(String(u||"").trim());
 const fixUrl=u=>{ u=String(u||"").trim(); if(u&&!/^[a-z]+:/i.test(u)) u="https://"+u; return okUrl(u)?u:""; };
 // stored as {list:[…]}: account sync treats a bare array as an unordered set, and the order matters here
 const tabs=()=>{ let t=LS.get("ppxTabs",null); t=Array.isArray(t)?t:(t&&Array.isArray(t.list))?t.list:(CT_DEFAULTS||[]).map(x=>Object.assign({},x)); return t.filter(x=>x&&x.id&&x.n).slice(0,24); };
 const save=t=>{ LS.set("ppxTabs",{list:t}); draw(); };
 const firstSec=document.querySelector("section#terms")||document.querySelector("section#settings");
 const host=firstSec?firstSec.parentNode:document.body;
 const before=()=>nav.querySelector('button[data-t="terms"]')||nav.querySelector('button[data-t="settings"]');
 let editing=null;

 // ── tab bar + sections ──
 function draw(){
  const T=tabs(), active=(nav.querySelector("button.on")||{}).dataset;
  nav.querySelectorAll("[data-ct]").forEach(b=>{ if(!T.some(t=>t.id===b.dataset.ct)) b.remove(); });
  document.querySelectorAll("section.ctSec").forEach(s=>{ if(!T.some(t=>"ct-"+t.id===s.id)) s.remove(); });
  T.forEach(t=>{
   const tid="ct-"+t.id; let b=nav.querySelector(`[data-ct="${t.id}"]`);
   if(!b){ b=el("button"); b.dataset.ct=t.id; b.dataset.t=tid; const ref=before(); ref?nav.insertBefore(b,ref):nav.append(b); }
   b.textContent=(t.e?t.e+" ":"")+t.n+(t.type==="link"?" ↗":"");
   b.title=t.type==="link"?"Opens "+t.url:t.n;
   if(t.type==="link"){ b.dataset.ctLink=t.url; return; } delete b.dataset.ctLink;
   let s=$c(tid); if(!s){ s=el("section","hidden ctSec"); s.id=tid; host.insertBefore(s,firstSec||null); }
   s.textContent="";
   const c=el("div","card"); c.append(el("div","big",(t.e?t.e+" ":"")+t.n));
   if(t.notes){ const p=el("div","ctNotes"); linkify(p,t.notes); c.append(p); }
   const L=[...(t.url?[{l:"Open "+hostOf(t.url)+" ↗",u:t.url}]:[]),...(t.links||[])];
   if(L.length){ const box=el("div","ctLinks"); L.forEach(x=>{ const a=el("a","btn",x.l); a.href=x.u; a.target="_blank"; a.rel="noopener noreferrer"; box.append(a); }); c.append(box); }
   const ed=el("button","btn","✏️ Edit this tab"); ed.type="button"; ed.style.marginTop="10px"; ed.onclick=()=>{ openSettings(); edit(t.id); }; c.append(ed);
   s.append(c);
   if(t.url&&t.embed){ const f=el("iframe"); f.src=t.url; f.title=t.n; f.loading="lazy"; f.referrerPolicy="no-referrer";
    f.setAttribute("sandbox","allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox");
    s.append(f); s.append(el("p","muted","Blank box? That website doesn't allow being shown inside other pages. Use the Open button above.")); }
  });
  // follow the list's order, then the order the student chose in 🗂️ My tabs
  T.forEach(t=>{ const x=nav.querySelector(`[data-ct="${t.id}"]`), ref=before(); if(x) ref?nav.insertBefore(x,ref):nav.append(x); });
  if(window.__xx&&__xx.tabsApply) try{ __xx.tabsApply(); }catch(e){}
  if(active&&active.t&&active.t.startsWith("ct-")&&!$c(active.t)){ const p=nav.querySelector('button[data-t="plan"]'); if(p) p.click(); }
  list();
 }
 const hostOf=u=>{ try{ return new URL(u).hostname.replace(/^www\./,""); }catch(e){ return "website"; } };
 function linkify(box,text){ String(text).split(/(https?:\/\/[^\s<>"']+)/g).forEach((part,i)=>{ if(i%2&&okUrl(part)){ const a=el("a",null,part); a.href=part; a.target="_blank"; a.rel="noopener noreferrer"; box.append(a); } else box.append(document.createTextNode(part)); }); }

 // Link buttons open the site; they never switch the page's tab. Capture runs before the tab switcher.
 nav.addEventListener("click",ev=>{ const b=ev.target.closest("button[data-ct-link]"); if(!b) return;
  ev.stopPropagation(); ev.preventDefault(); const u=b.dataset.ctLink; if(okUrl(u)){ const w=window.open(u,"_blank","noopener,noreferrer"); if(!w){ const a=el("a"); a.href=u; a.target="_blank"; a.rel="noopener noreferrer"; document.body.append(a); a.click(); a.remove(); } } },true);
 // Show/hide our own sections from the tab bar.
 nav.addEventListener("click",ev=>{ const b=ev.target.closest("button[data-t]"); if(!b||b.dataset.ctLink) return; const t=b.dataset.t;
  document.querySelectorAll("section.ctSec").forEach(s=>s.classList.toggle("hidden",s.id!==t)); if(t.startsWith("ct-")) window.scrollTo(0,0); });

 // ── Settings card ──
 function openSettings(){ const s=nav.querySelector('button[data-t="settings"]'); if(s) s.click(); setTimeout(()=>{ const c=$c("ctCard"); if(c) c.scrollIntoView({block:"start"}); },30); }
 const kind=()=>(document.querySelector('#ctForm input[name="ctK"]:checked')||{}).value||"link";
 function syncForm(){ $c("ctPageBits").classList.toggle("hidden",kind()!=="page"); $c("ctU").required=kind()==="link"; }
 function list(){ const box=$c("ctList"); if(!box) return; box.textContent=""; const T=tabs();
  if(!T.length){ box.append(el("p","muted","No buttons yet. Add one below.")); return; }
  T.forEach((t,i)=>{ const r=el("div","ctItem"); r.append(el("span","xn",(t.e?t.e+" ":"")+t.n+(t.type==="link"?"  ↗ "+hostOf(t.url):"  📄 tab")));
   const b=(txt,lab,f,dis)=>{ const x=el("button","btn",txt); x.type="button"; x.setAttribute("aria-label",lab+" "+t.n); x.disabled=!!dis; x.onclick=f; r.append(x); };
   b("↑","Move up",()=>{ const A=tabs(); [A[i-1],A[i]]=[A[i],A[i-1]]; save(A); },i===0);
   b("↓","Move down",()=>{ const A=tabs(); [A[i+1],A[i]]=[A[i],A[i+1]]; save(A); },i===T.length-1);
   b("✏️","Edit",()=>edit(t.id));
   b("🗑️","Delete",()=>{ if(confirm(`Delete “${t.n}”?`)) save(tabs().filter(x=>x.id!==t.id)); });
   box.append(r); }); }
 function edit(id){ const t=tabs().find(x=>x.id===id); if(!t) return; editing=id;
  $c("ctE").value=t.e||""; $c("ctN").value=t.n; $c("ctU").value=t.url||"";
  document.querySelector(`#ctForm input[name="ctK"][value="${t.type==="page"?"page":"link"}"]`).checked=true;
  $c("ctEm").checked=!!t.embed; $c("ctNotes").value=t.notes||""; $c("ctLinks").value=(t.links||[]).map(x=>x.l+" | "+x.u).join("\n");
  $c("ctSave").textContent="💾 Save changes"; $c("ctCancel").classList.remove("hidden"); syncForm(); $c("ctN").focus(); }
 function reset(){ editing=null; $c("ctForm").reset(); $c("ctE").value="🔗"; $c("ctSave").textContent="➕ Add to my tabs"; $c("ctCancel").classList.add("hidden"); syncForm(); }
 if($c("ctForm")){
  $c("ctForm").addEventListener("change",syncForm); syncForm();
  $c("ctCancel").onclick=()=>{ reset(); $c("ctMsg").textContent=""; };
  $c("ctForm").addEventListener("submit",ev=>{ ev.preventDefault(); const msg=$c("ctMsg");
   const n=$c("ctN").value.trim().slice(0,30), k=kind(), raw=$c("ctU").value.trim(), u=fixUrl(raw);
   if(!n){ msg.textContent="Give it a name."; return; }
   if(k==="link"&&!u){ msg.textContent="Add a website address that starts with https://"; return; }
   if(raw&&!u){ msg.textContent="That website address doesn't look right."; return; }
   const links=[]; let bad=0; $c("ctLinks").value.split(/\n/).forEach(line=>{ line=line.trim(); if(!line) return; const p=line.split("|"); const uu=fixUrl(p.length>1?p.slice(1).join("|"):p[0]); if(!uu){ bad++; return; } links.push({l:(p.length>1?p[0].trim():hostOf(uu)).slice(0,40)||hostOf(uu),u:uu}); });
   const T=tabs(); const t={id:editing||("t"+Date.now().toString(36)),e:[...$c("ctE").value.trim()].slice(0,2).join(""),n,type:k,url:u};
   if(k==="page"){ t.embed=!!(u&&$c("ctEm").checked); t.notes=$c("ctNotes").value.slice(0,4000); t.links=links.slice(0,20); }
   const i=T.findIndex(x=>x.id===t.id); if(i>=0) T[i]=t; else { if(T.length>=24){ msg.textContent="That's the limit of 24 buttons."; return; } T.push(t); }
   save(T); msg.textContent=(i>=0?"✅ Saved":"✅ Added")+(bad?` (skipped ${bad} link line${bad>1?"s":""} without a website)`:"")+". Look for it in the tab bar."; reset(); });
 }
 window.addEventListener("storage",ev=>{ if(ev.key==="ppxTabs") draw(); });
 draw();
 window.__ctabs={tabs,draw};
})();
'''


def data(ctx):
    d = (ctx.get('profile') or {}).get('custom_tabs') or []
    d = [x for x in d if isinstance(x, dict) and x.get('id') and x.get('n')]
    return 'const CT_DEFAULTS=' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + ';\n'
