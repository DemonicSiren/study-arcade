# 🎙️ Lectures tab: record in class, add recordings, transcribe on the device, add or paste a transcript.
# Recordings and transcripts stay in this browser (IndexedDB "ppLec-<ARCADE_ID>"); they are never uploaded or synced.
# The artifact page frame refuses the microphone (getUserMedia AND SpeechRecognition) on every device, so there the tab hides
# Record and points to the device's own recorder. The frame also blocks the speech-model download, so on-device
# transcription only runs when the page is opened as a file or on a site of its own.
# Built-in transcripts: optional <work>/out/T<unit>.json = {"title": "...", "sections": [{"h": "...", "items": [["0:12", "text"], ...]}]}
import json, os

NAV = '<button data-t="lec">🎙️ Lectures</button>'
SECTION = r'''<section id="lec" class="hidden">
  <div class="card"><div class="big">🎙️ Lectures</div>
    <p class="muted">Record or add a lecture, play it back, pin the important spots, and keep its transcript beside it. Everything here stays in this browser on this device.</p>
    <div class="row">
      <button class="btn primary hidden" id="lcRec">🎙️ Record</button>
      <button class="btn hidden" id="lcStop">⏹ Stop and save</button>
      <button class="btn hidden" id="lcCap">💬 Live captions</button>
      <input type="file" id="lcFile" class="lcFile" accept="audio/*,video/mp4,video/quicktime,.m4a,.mp3,.wav,.aac,.ogg,.webm,.mp4,.mov" multiple><label class="btn" for="lcFile">📁 Add recordings</label>
      <button class="btn" id="lcNewT">📝 Add a transcript</button>
      <span id="lcClock" class="lcClock hidden">0:00</span>
    </div>
    <div id="lcMsg" class="muted" role="status" aria-live="polite" style="margin-top:8px"></div>
    <div id="lcMic" class="lcNote hidden"></div>
    <p class="muted" style="margin:8px 0 0;font-size:.88rem">Ask before you record. Your teacher, school or state may need to give permission.</p>
    <details style="margin-top:8px"><summary><b>📱 Recording on an iPhone or iPad</b></summary><ol>
      <li>Record the class with Apple's <b>Voice Memos</b> app. It keeps going when the screen locks.</li>
      <li>Open the recording's <b>•••</b> menu, choose <b>Save to Files</b>, then come back and tap <b>📁 Add recordings</b>.</li>
      <li>Many iPhones and iPads can also write the transcript. If Voice Memos shows <b>View Transcript</b> or <b>Copy Transcript</b>, copy the text and tap <b>📝 Add a transcript</b> here.</li></ol></details>
  </div>
  <div id="lcList"></div>
  <div id="lcBuilt"></div>
</section>
'''

CSS = r'''
.lcFile{position:absolute;width:1px;height:1px;opacity:0;overflow:hidden}.lcFile:focus-visible+label{outline:3px solid var(--accent);outline-offset:2px}
#lec label.btn{cursor:pointer;display:inline-flex;align-items:center}
.lcClock{font-variant-numeric:tabular-nums;font-weight:700;align-self:center}
.lcNote{background:#ffd54f1f;border-left:4px solid var(--accent);padding:9px 11px;border-radius:8px;margin-top:8px}
#lcRec.on{background:#b3123a;color:#fff;border-color:#b3123a}
.lcItem audio{width:100%;margin:8px 0}.lcItem input[type=text],.lcItem select,.lcItem textarea{font-size:1rem;min-height:44px;padding:9px;border-radius:9px;border:1px solid #777;background:var(--bg);color:var(--ink);font-family:inherit;max-width:100%}
.lcItem textarea{width:100%;min-height:130px}.lcItem .lcName{flex:1;min-width:min(100%,220px);font-weight:700}.lcItem>div:not(:empty){margin-top:8px}
.lcT{max-height:380px;overflow:auto;border:1px solid #7777;border-radius:10px;padding:6px;margin-top:8px}
.lcSeg{display:flex;gap:8px;padding:4px;border-radius:7px}.lcSeg.hidden{display:none}.lcSeg.now{background:#ffd54f33}.lcSeg p{margin:0;flex:1;min-width:0;overflow-wrap:anywhere;align-self:center}
.lcAt{flex:none;min-width:58px;min-height:44px;border:0;background:none;color:var(--blue);font:inherit;font-variant-numeric:tabular-nums;cursor:pointer;text-decoration:underline}
.lcPin{display:flex;gap:8px;align-items:center;margin:4px 0}.lcPin input{flex:1;min-width:0}
.lcBar{height:10px;border-radius:9px;background:#7775;overflow:hidden;margin:6px 0}.lcBar i{display:block;height:100%;width:0;background:var(--good)}
body.light .lcItem input[type=text],body.light .lcItem select,body.light .lcItem textarea{background:#fff;border-color:#8a88a0}
body.light .lcAt{color:#0b4fa8}body.light .lcNote{background:#fff4cc}body.cb .lcNote{border-left-color:#0072b2}
'''


def data(ctx):
    built = []
    for c in ctx['SYS']:
        p = os.path.join(ctx['work'], 'out', f'T{c}.json')
        if not os.path.exists(p): continue
        d = json.load(open(p, encoding='utf-8'))
        if not isinstance(d, dict) or not isinstance(d.get('sections'), list):
            print(f'note: T{c}.json is not {{"title", "sections"}}, so its transcript was left out'); continue
        built.append({'c': c, 'title': d.get('title') or 'Lecture transcript', 'sections': d['sections']})
    return 'const LECT=' + json.dumps(built, ensure_ascii=False).replace('</', '<\\/') + ';\n'


JS = r'''
(()=>{ const el=(t,a,...k)=>{ const e=document.createElement(t); Object.entries(a||{}).forEach(([n,v])=>{ if(n==="text") e.textContent=v; else if(n.startsWith("on")) e[n]=v; else if(v!=null&&v!==false) e.setAttribute(n,v===true?"":v); }); e.append(...k.filter(x=>x!=null)); return e; };
 const clk=s=>{ s=Math.max(0,Math.floor(s||0)); const h=Math.floor(s/3600), m=Math.floor(s/60)%60, x=String(s%60).padStart(2,"0"); return h?h+":"+String(m).padStart(2,"0")+":"+x:m+":"+x; };
 const secs=t=>Math.floor(String(t).replace(",",".").split(":").reduce((a,v)=>a*60+(+v||0),0));
 const day=t=>new Date(t).toLocaleString([], {month:"short",day:"numeric",hour:"numeric",minute:"2-digit"});
 const msg=t=>{ $("lcMsg").textContent=t; };
 const hosted=()=>!!(window.claude&&window.claude.use);
 const framed=(()=>{ try{ return window.self!==window.top; }catch(_){ return true; } })();
 const policy=()=>{ try{ const p=document.permissionsPolicy||document.featurePolicy; return p&&p.allowsFeature?p.allowsFeature("microphone"):null; }catch(_){ return null; } };
 const NOMIC="The site showing this page blocks the microphone on every device, so it isn't a setting on your phone, tablet or computer. Record with your device's own recorder, then tap 📁 Add recordings.";
 const why=e=>{ const n=e&&e.name||"";
   if(n==="NotFoundError"||n==="OverconstrainedError") return "No microphone was found. Plug one in or check that it's switched on, then try again.";
   if(n==="NotReadableError"||n==="AbortError") return "Another app is using the microphone, or it stopped. Close calls and recording apps, then try again.";
   if(n==="NotAllowedError"||n==="SecurityError") return framed?"The microphone was refused. This page is shown inside another site, which can block it whatever your device settings say. Open the page in its own browser tab, or record with your device's own recorder and tap 📁 Add recordings."
     :"The browser said no to the microphone. Allow it for this page (the icon beside the address, or Settings → Apps → Safari → Microphone on iPhone and iPad), reload, and try again.";
   return "The microphone didn't start. Record with your device's own recorder, then tap 📁 Add recordings."; };

 // ----- storage (IndexedDB; stays in memory only when the browser refuses it) -----
 const DBN="ppLec-"+(typeof ARCADE_ID!=="undefined"?ARCADE_ID:"arcade"); let dbp=null, job=null; const R=[]; // R: {id,name,c,at,blob,segs,pins}
 const opened=()=>dbp||(dbp=new Promise((ok,no)=>{ let q; try{ q=indexedDB.open(DBN,1); }catch(e){ no(e); return; }
   q.onupgradeneeded=()=>{ q.result.createObjectStore("rec",{keyPath:"id"}); q.result.createObjectStore("part",{keyPath:["id","n"]}); }; q.onsuccess=()=>ok(q.result); q.onerror=()=>no(q.error); }));
 const tx=async(s,m,f)=>{ const d=await opened(); return new Promise((ok,no)=>{ const t=d.transaction(s,m); const q=f(t.objectStore(s)); t.oncomplete=()=>ok(q&&q.result); t.onerror=t.onabort=()=>no(t.error); }); };
 const save=r=>tx("rec","readwrite",s=>s.put({id:r.id,name:r.name,c:r.c,at:r.at,blob:r.blob||null,segs:r.segs||[],pins:r.pins||[]})).then(()=>true,()=>{ msg("⚠️ This browser couldn't save that (storage may be full or blocked). It will be gone when you close the page, so keep your original file."); return false; });
 const later={}; const saveSoon=r=>{ clearTimeout(later[r.id]); later[r.id]=setTimeout(()=>{ if(R.includes(r)) save(r); },500); };
 const range=id=>IDBKeyRange.bound([id,0],[id,1e9]);
 const dropParts=id=>tx("part","readwrite",s=>s.delete(range(id))).catch(()=>{});
 window.__lecWipe=()=>new Promise(ok=>{ const go=()=>{ try{ const q=indexedDB.deleteDatabase(DBN); q.onsuccess=q.onerror=q.onblocked=()=>ok(); }catch(_){ ok(); } }; if(dbp) dbp.then(d=>{ d.close(); go(); },go); else go(); });
 const add=async o=>{ const r=Object.assign({id:Date.now()+"-"+Math.random().toString(36).slice(2,6),name:"Lecture",c:"",at:Date.now(),blob:null,segs:[],pins:[]},o); R.unshift(r); const ok=await save(r); draw(); return ok; };

 // ----- recording -----
 let mr=null, cur=null, t0=0, el0=0, tick=null, lock=null, dict=null, capOn=null;
 const ran=()=>el0+(t0?Date.now()-t0:0);
 const ui=()=>{ const live=!!mr||!!capOn; $("lcStop").classList.toggle("hidden",!live); $("lcClock").classList.toggle("hidden",!live); $("lcRec").classList.toggle("on",!!mr&&mr.state==="recording");
   $("lcRec").textContent=!mr?"🎙️ Record":mr.state==="paused"?"▶ Resume":"⏸ Pause"; $("lcCap").disabled=live; $("lcRec").disabled=!!capOn; };
 const clock=on=>{ clearInterval(tick); $("lcClock").textContent="0:00"; if(on) tick=setInterval(()=>{ $("lcClock").textContent=clk(ran()/1000); },500); };
 const wake=async()=>{ try{ lock=await navigator.wakeLock.request("screen"); }catch(_){} };
 const unwake=()=>{ try{ lock&&lock.release(); }catch(_){} lock=null; };
 document.addEventListener("visibilitychange",()=>{ if(!document.hidden&&(mr||capOn)) wake(); });
 const note=t=>{ $("lcMic").textContent=t||""; $("lcMic").classList.toggle("hidden",!t); };
 if(hosted()||policy()===false) note(NOMIC);
 else if(navigator.mediaDevices&&navigator.mediaDevices.getUserMedia&&typeof MediaRecorder!=="undefined") $("lcRec").classList.remove("hidden");
 else note("This browser can't record from this page. Record with your device's own recorder, then tap 📁 Add recordings.");
 $("lcRec").onclick=async()=>{ if(mr){ if(mr.state==="recording"){ mr.pause(); el0=ran(); t0=0; msg("Paused."); } else if(mr.state==="paused"){ mr.resume(); t0=Date.now(); msg("🔴 Recording."); } ui(); return; }
   $("lcRec").disabled=true; note(""); msg("Asking for the microphone…"); let stream=null, rec=null;
   try{ stream=await navigator.mediaDevices.getUserMedia({audio:true});
     const type=["audio/mp4","audio/webm;codecs=opus","audio/webm","audio/ogg"].find(t=>{ try{ return MediaRecorder.isTypeSupported(t); }catch(_){ return false; } });
     rec=new MediaRecorder(stream,Object.assign({audioBitsPerSecond:48000},type?{mimeType:type}:{})); }
   catch(e){ if(stream) stream.getTracks().forEach(t=>t.stop()); msg(""); note(why(e)); ui(); return; }
   mr=rec; const me=cur={id:"r"+Date.now(),n:0,buf:[],type:rec.mimeType||"audio/mp4"};
   rec.ondataavailable=e=>{ if(!e.data||!e.data.size) return; me.buf.push(e.data); const n=me.n++; tx("part","readwrite",s=>s.put({id:me.id,n,b:e.data,type:me.type,t:Date.now()})).catch(()=>{}); };
   rec.onerror=()=>msg("⚠️ The recording hit a problem. Tap ⏹ Stop and save to keep what you have.");
   rec.onstop=async()=>{ stream.getTracks().forEach(t=>t.stop()); clock(false); unwake(); const b=new Blob(me.buf,{type:me.type}); mr=null; t0=0; el0=0; ui();
     if(!b.size){ cur=null; msg("Nothing was recorded. Check the microphone and try again."); return; }
     if(await add({name:"Recording "+day(Date.now()),blob:b})){ await dropParts(me.id); msg("✅ Saved on this device."); } cur=null; };
   stream.getAudioTracks().forEach(t=>{ t.onmute=()=>{ if(mr===rec) msg("⚠️ The microphone went quiet. A call, another app or a locked screen can pause it."); }; t.onunmute=()=>{ if(mr===rec) msg("🔴 Recording."); }; t.onended=()=>{ if(mr===rec&&rec.state!=="inactive") rec.stop(); }; });
   el0=0; t0=Date.now(); rec.start(3000); clock(true); wake(); msg("🔴 Recording. Keep this page open and the screen on."); ui(); };
 $("lcStop").onclick=async()=>{ if(capOn){ const c=capOn; try{ await dict.stop(); }catch(_){} endCap(c); } else if(mr&&mr.state!=="inactive") mr.stop(); };
 addEventListener("beforeunload",e=>{ if(mr||job){ e.preventDefault(); e.returnValue=""; } });

 // ----- live captions (the host's own dictation; only some computers offer it) -----
 function endCap(c){ if(!c||capOn!==c) return; capOn=null; clock(false); unwake(); t0=0; el0=0; ui(); if(c.segs.length){ add({name:"Live captions "+day(Date.now()),segs:c.segs}); msg("✅ Captions saved on this device."); } else msg("No words were heard."); }
 if(hosted()) (async()=>{ try{ dict=await claude.use("dictation"); }catch(_){} if(!dict||!dict.onFinal){ dict=null; return; } $("lcCap").classList.remove("hidden"); note("This page can't record sound here, but 💬 Live captions can write down what it hears on this computer. To keep the audio too, record with another app and tap 📁 Add recordings.");
   dict.onPartial(({text})=>{ if(capOn) msg("💬 "+text); }); dict.onFinal(({text})=>{ if(capOn&&text) capOn.segs.push([Math.round(ran()/1000),text.trim()]); });
   dict.onState(({state})=>{ if(state==="idle"&&capOn) endCap(capOn); }); })();
 $("lcCap").onclick=()=>{ if(!dict||capOn) return; let p; try{ p=dict.start(); }catch(e){ p=Promise.reject(e); }
   Promise.resolve(p).then(()=>{ capOn={segs:[]}; el0=0; t0=Date.now(); clock(true); wake(); ui(); msg("💬 Listening. Keep this page in front."); },e=>msg(e&&e.code==="not_granted"?"Live captions need your OK to use the microphone.":"Live captions didn't start. Try again, or add a recording.")); };

 // ----- adding files and transcripts -----
 $("lcFile").onchange=async e=>{ const fs=[...e.target.files]; e.target.value=""; let n=0, bad=""; for(const f of fs){ if(!/^(audio|video)\//.test(f.type)&&!/\.(m4a|mp3|wav|aac|ogg|webm|mp4|mov)$/i.test(f.name)){ bad="⚠️ "+f.name+" isn't an audio or video file. "; continue; } msg("Saving "+f.name+"…"); if(await add({name:f.name.replace(/\.[^.]+$/,""),blob:f})) n++; }
   if(n||bad) msg(bad+(n?"✅ Added "+n+" recording"+(n>1?"s":"")+". Saved on this device.":"")); };
 function parse(t){ t=String(t).replace(/\r/g,"").replace(/^﻿/,""); const out=[];
   if(/-->/.test(t)){ t.split(/\n\s*\n/).forEach(b=>{ const L=b.split("\n"), i=L.findIndex(l=>l.includes("-->")); if(i<0) return; const x=L.slice(i+1).join(" ").replace(/<[^>]+>/g,"").trim(); if(x) out.push([secs(L[i].split("-->")[0].trim()),x]); }); return out; }
   t.split("\n").forEach(l=>{ l=l.trim(); if(!l) return; const m=l.match(/^[\[(]?(\d{1,2}(?::\d{2}){1,2})(?:[.,]\d+)?[\])]?(?:\s*[-–:]\s*|\s+|$)(.*)$/); if(m){ out.push([secs(m[1]),m[2].trim()]); return; } const p=out[out.length-1]; if(p&&p[0]!=null&&!p[1]) p[1]=l; else out.push([null,l]); });
   return out.filter(x=>x[1]); }
 $("lcNewT").onclick=()=>{ if(job){ msg("Let the transcription finish or stop it first."); return; } R.unshift({id:"t"+Date.now(),name:"Lecture transcript",c:"",at:Date.now(),blob:null,segs:[],pins:[],edit:true}); draw(); const t=document.querySelector("#lcList textarea"); if(t) t.focus(); };

 // ----- transcribe on this device (Whisper, English) -----
 // a classic worker: a module worker made from a blob does not start on file:// pages
 const WK=`let pipe=null; onmessage=async e=>{ const d=e.data; try{
   if(d.load){ const T=await import("https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2"); T.env.allowLocalModels=false; if(d.nocache) T.env.useBrowserCache=false;
     const got={}; pipe=await T.pipeline("automatic-speech-recognition",d.load,{dtype:"q8",device:"wasm",progress_callback:p=>{ if(p.status==="progress"&&p.total){ got[p.file]=[p.loaded,p.total]; const v=Object.values(got); postMessage({dl:v.reduce((a,x)=>a+x[0],0),of:v.reduce((a,x)=>a+x[1],0)}); } }}); postMessage({ready:1}); return; }
   const r=await pipe(d.pcm); postMessage({text:(r.text||"").trim()}); }catch(x){ postMessage({err:String(x&&x.message||x)}); } };`;
 // cut at the quietest moment in the last 6 of every 28 seconds, so words aren't split
 const cutAt=(a,from)=>{ const SR=16000, max=from+28*SR; if(max>=a.length) return a.length; let best=max, lo=Infinity; for(let i=max-6*SR;i<max;i+=1600){ let s=0; for(let j=i;j<i+1600;j+=4) s+=Math.abs(a[j]); if(s<=lo){ lo=s; best=i+800; } } return best; };
 const peak=a=>{ let m=0; for(let i=0;i<a.length;i+=8){ const v=Math.abs(a[i]); if(v>m) m=v; } return m; };
 async function transcribe(r,model,box){ if(job){ msg("One transcription at a time. Let the other one finish or stop it first."); return; }
   const me=job={r,stop:false}; const bar=el("i"), say=el("div",{class:"muted"}), stop=el("button",{class:"btn",text:"⏹ Stop"}); box.replaceChildren(say,el("div",{class:"lcBar"},bar),el("div",{class:"row"},stop)); let w=null, url=null, wait=null;
   const ask=m=>new Promise((ok,no)=>{ wait={ok,no}; if(me.stop){ no(new Error("stopped")); return; } w.postMessage(m,m.pcm?[m.pcm.buffer]:[]); });
   stop.onclick=()=>{ me.stop=true; if(wait) wait.no(new Error("stopped")); };
   const old=r.segs; let out=[];
   try{ say.textContent="Reading the recording…"; const ab=await r.blob.arrayBuffer(); const OC=window.OfflineAudioContext||window.webkitOfflineAudioContext; const buf=await new OC(1,1,16000).decodeAudioData(ab).catch(()=>{ throw new Error("decode"); });
     let pcm=buf.getChannelData(0); if(buf.numberOfChannels>1){ const b=buf.getChannelData(1); pcm=pcm.map((v,i)=>(v+b[i])/2); }
     url=URL.createObjectURL(new Blob([WK],{type:"text/javascript"})); w=new Worker(url); w.onerror=e=>{ if(wait) wait.no(new Error(e.message||"worker")); };
     w.onmessage=e=>{ const d=e.data; if(d.dl){ bar.style.width=(100*d.dl/d.of)+"%"; say.textContent="Getting the speech model: "+Math.round(d.dl/1e6)+" MB"; } else if(d.err) wait.no(new Error(d.err)); else wait.ok(d); };
     say.textContent="Getting the speech model…"; await ask({load:model,nocache:location.protocol!=="https:"}); let at=0, n=0; const began=Date.now(); bar.style.width="0%"; say.textContent="Listening…";
     while(at<pcm.length){ const to=cutAt(pcm,at), part=pcm.slice(at,to); if(part.length>3200&&peak(part)>.004){ const d=await ask({pcm:part}); if(d.text&&!/^[\[(][^\])]*[\])]$/.test(d.text)) out.push([Math.floor(at/16000),d.text]); }
       at=to; const f=at/pcm.length, left=(Date.now()-began)/f*(1-f)/60000; bar.style.width=(100*f)+"%"; say.textContent=Math.round(100*f)+"% done"+(f<1?", about "+(left<1?"a minute":Math.ceil(left)+" minutes")+" left. Keep this page open.":""); if(++n%10===0){ r.segs=out.slice(); save(r); } }
     if(out.length){ r.segs=out; await save(r); msg("✅ Transcript ready. Check names, drugs and numbers against your slides."); } else msg("No speech was found in that recording."); }
   catch(e){ const m=String(e&&e.message||e); r.segs=out.length?out:old; if(out.length) save(r); if(m!=="stopped") console.warn("transcribe: "+m);
     msg(m==="stopped"?(out.length?"Stopped. The part that was done is saved.":"Stopped."):m==="decode"?"⚠️ This browser can't read that file's sound. Try an .m4a, .mp3 or .wav copy.":"⚠️ Transcribing didn't work here. It needs the internet and enough memory, so try a computer with Chrome or Edge, or add a transcript instead."); }
   finally{ if(w) w.terminate(); if(url) URL.revokeObjectURL(url); job=null; draw(); } }

 // ----- the list -----
 const urls=new Map(); const urlOf=r=>{ if(!urls.has(r.id)) urls.set(r.id,URL.createObjectURL(r.blob)); return urls.get(r.id); };
 const asText=r=>r.segs.map(([t,x])=>(t==null?"":"["+clk(t)+"] ")+x).join("\n");
 const copy=async(t,m)=>{ try{ await navigator.clipboard.writeText(t); msg(m); }catch(_){ msg("⚠️ Copying was blocked. Tap ✏️ Edit transcript, then select and copy the text."); } };
 const btn=(text,onclick,o)=>el("button",Object.assign({class:"btn",text,onclick},o));
 const forChat=r=>"Compare this lecture transcript to my study arcade's notes"+(r.c?" for "+CHN[r.c]:"")+". Show me the differences first, then add what I pick as lecture notes, questions and flashcards. Words may be misheard, so check them against my slides.\n\nLecture: "+r.name+(r.pins.length?"\n\nSpots I pinned:\n"+r.pins.map(p=>"["+clk(p[0])+"] "+p[1]).join("\n"):"")+"\n\nTranscript:\n"+asText(r);
 function saveFile(r){ const x=(r.blob.name||"").match(/\.\w+$/), k=r.blob.type; const a=el("a",{href:urlOf(r),download:(r.name||"lecture").replace(/[\\/:*?"<>|]/g,"-")+(x?x[0]:/mp4/.test(k)?".m4a":/ogg/.test(k)?".ogg":".webm")}); document.body.append(a); a.click(); a.remove(); }
 function item(r){ const c=el("div",{class:"card lcItem","data-rec":r.id}); let au=null;
   const name=el("input",{type:"text",class:"lcName","aria-label":"Lecture name"}); name.value=r.name; name.oninput=()=>{ r.name=name.value; saveSoon(r); };
   const un=el("select",{"aria-label":"Unit"},el("option",{value:"",text:"Any unit"}),...CH.map(x=>el("option",{value:x,text:CHN[x]}))); un.value=String(r.c||""); un.onchange=()=>{ r.c=un.value; save(r); };
   let arm=0; const del=btn("🗑️ Delete",()=>{ if(!arm){ arm=1; del.textContent="⚠️ Tap again to delete"; setTimeout(()=>{ arm=0; del.textContent="🗑️ Delete"; },4000); return; }
     clearTimeout(later[r.id]); R.splice(R.indexOf(r),1); if(urls.has(r.id)){ URL.revokeObjectURL(urls.get(r.id)); urls.delete(r.id); } tx("rec","readwrite",s=>s.delete(r.id)).catch(()=>{}); draw(); msg("Deleted."); });
   c.append(el("div",{class:"row"},name,un));
   if(r.blob){ au=el("audio",{controls:true,preload:"metadata",src:urlOf(r)}); au.onerror=()=>msg("⚠️ This browser can't play “"+r.name+"”. The file is still saved here."); c.append(au);
     // browser recordings carry no length, which breaks skipping: jump to the far end once so the player works it out
     au.addEventListener("loadedmetadata",()=>{ if(au.duration!==Infinity) return; au.addEventListener("durationchange",()=>{ au.currentTime=0; },{once:true}); au.currentTime=1e7; },{once:true});
     const sp=el("select",{"aria-label":"Speed"},...["0.75","1","1.25","1.5","2"].map(v=>el("option",{value:v,text:v+"×"}))); sp.value="1"; sp.onchange=()=>{ au.playbackRate=+sp.value; };
     c.append(el("div",{class:"row"},btn("⏪ 15 s",()=>{ au.currentTime=Math.max(0,au.currentTime-15); }),btn("15 s ⏩",()=>{ au.currentTime+=15; }),sp,
       btn("📌 Pin this spot",()=>{ r.pins.push([Math.floor(au.currentTime),""]); r.pins.sort((a,b)=>a[0]-b[0]); save(r); pins(); }), hosted()?null:btn("⬇️ Save the file",()=>saveFile(r)))); }
   const seek=t=>{ if(au&&t!=null){ au.currentTime=t; au.play().catch(()=>{}); } };
   const pb=el("div"); const pins=()=>pb.replaceChildren(...r.pins.map(p=>{ const i=el("input",{type:"text",placeholder:"What was said here?","aria-label":"Note at "+clk(p[0])}); i.value=p[1]; i.oninput=()=>{ p[1]=i.value; saveSoon(r); };
     return el("div",{class:"lcPin"},el("button",{class:"lcAt",text:clk(p[0]),"aria-label":"Play from "+clk(p[0]),onclick:()=>seek(p[0])}),i,btn("✕",()=>{ r.pins.splice(r.pins.indexOf(p),1); save(r); pins(); },{"aria-label":"Remove this pin"})); })); pins(); c.append(pb);
   const tb=el("div"); c.append(tb);
   if(r.edit){ const ta=el("textarea",{"aria-label":"Transcript",placeholder:"Paste the transcript here. Times like 12:30 at the start of a line are kept."}); ta.value=asText(r);
     const f=el("input",{type:"file",class:"lcFile",id:"lcf"+r.id,accept:".txt,.vtt,.srt,.md,text/plain"}); f.onchange=async()=>{ if(f.files[0]) ta.value=await f.files[0].text(); };
     tb.append(ta,el("div",{class:"row",style:"margin-top:6px"},btn("💾 Save transcript",async()=>{ const s=parse(ta.value); if(!s.length){ msg("Paste or choose a transcript first."); return; } r.segs=s; r.edit=false; if(await save(r)) msg("✅ Transcript saved on this device."); draw(); },{class:"btn primary"}),
       f,el("label",{class:"btn",for:"lcf"+r.id,text:"📄 Open a .txt, .vtt or .srt file"}),btn("Cancel",()=>{ r.edit=false; if(!r.blob&&!r.segs.length) R.splice(R.indexOf(r),1); draw(); })));
     return c; }
   const row=el("div",{class:"row"}); tb.append(row);
   if(r.blob&&!hosted()) row.append(btn(r.segs.length?"🔁 Transcribe again":"📝 Transcribe",()=>{ if(job){ msg("One transcription at a time. Let the other one finish or stop it first."); return; } const go=m=>transcribe(r,m,tb);
     tb.replaceChildren(el("p",{class:"muted",text:"This runs on your device, and the recording isn't uploaded. It downloads a speech model first. English only. A full lecture can take a while, so a plugged-in computer works best."}),
       el("div",{class:"row"},btn("🎯 More accurate (about 80 MB)",()=>go("onnx-community/whisper-base.en"),{class:"btn primary"}),btn("⚡ Faster (about 45 MB)",()=>go("onnx-community/whisper-tiny.en")),btn("Cancel",()=>draw()))); },{class:r.segs.length?"btn":"btn primary"}));
   row.append(btn(r.segs.length?"✏️ Edit transcript":"📝 Add its transcript",()=>{ r.edit=true; draw(); }));
   if(r.segs.length) row.append(btn("📋 Copy",()=>copy(asText(r),"✅ Transcript copied.")),btn("✨ Copy for Claude",()=>copy(forChat(r),"✅ Copied. Paste it to Claude where you made this arcade.")));
   row.append(del);
   if(r.blob&&hosted()&&!r.segs.length) tb.append(el("p",{class:"muted",style:"margin:6px 0 0;font-size:.88rem",text:"This page can't turn a recording into text here. Use the transcript from Voice Memos or another app, then tap 📝 Add its transcript. Or ask Claude for this arcade as a file and open it on a computer: 📝 Transcribe works there."}));
   if(r.segs.length){ const q=el("input",{type:"text",placeholder:"🔎 Search this transcript","aria-label":"Search this transcript",style:"width:100%;margin-top:8px"}); const L=el("div",{class:"lcT",tabindex:"0",role:"region","aria-label":"Transcript"});
     const S=r.segs.map(([t,x])=>{ const e=el("div",{class:"lcSeg"},t==null?null:au?el("button",{class:"lcAt",text:clk(t),"aria-label":"Play from "+clk(t),onclick:()=>seek(t)}):el("span",{class:"muted",text:clk(t)}),el("p",{text:x})); L.append(e); return e; });
     q.oninput=()=>{ const v=q.value.toLowerCase().trim(); S.forEach((e,i)=>e.classList.toggle("hidden",!!v&&!r.segs[i][1].toLowerCase().includes(v))); }; tb.append(q,L);
     if(au) au.ontimeupdate=()=>{ let k=-1; r.segs.forEach(([t],i)=>{ if(t!=null&&t<=au.currentTime) k=i; }); S.forEach((e,i)=>e.classList.toggle("now",i===k)); }; }
   return c; }
 function draw(){ if(job) return; const L=$("lcList"); L.querySelectorAll("audio").forEach(a=>a.pause()); L.replaceChildren(...R.map(item)); }

 // ----- transcripts built into the arcade (timestamps in the notes jump here) -----
 if(typeof LECT!=="undefined") LECT.forEach(l=>{ const c=el("div",{class:"card"},el("div",{class:"big",text:"📜 "+l.title}),el("p",{class:"muted",text:(CHN[l.c]||"")+" · If the lecture and the slides disagree, go with the slides."}));
   l.sections.forEach(s=>{ const d=el("details",{class:"note"},el("summary",{text:s.h||"Lecture"})); (s.items||[]).forEach(([t,x])=>d.append(el("p",{id:"lec"+l.c+"-"+t},el("span",{class:"muted",text:t+" "}),x))); c.append(d); }); $("lcBuilt").append(c); });

 // ----- load, and bring back a recording that was cut off -----
 (async()=>{ try{ (await tx("rec","readonly",s=>s.getAll())).sort((a,b)=>b.at-a.at).forEach(r=>{ if(!R.some(x=>x.id===r.id)) R.push(r); }); draw();
     const ids=[...new Set((await tx("part","readonly",s=>s.getAllKeys())).map(k=>k[0]))];
     for(const id of ids){ if(cur&&cur.id===id) continue; const p=await tx("part","readonly",s=>s.getAll(range(id))); if(!p.length||Date.now()-p[p.length-1].t<20000) continue; if(p.reduce((a,x)=>a+x.b.size,0)<2000){ dropParts(id); continue; } // only a file header: no sound yet
       const at=+id.slice(1);
       if(await add({name:"Recovered recording "+day(at),at,blob:new Blob(p.map(x=>x.b),{type:p[0].type})})){ await dropParts(id); msg("✅ Brought back a recording that was cut off."); } } }
   catch(_){} })();
 window.__lec={R,parse,why};
})();
'''
