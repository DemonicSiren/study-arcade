import json,os
import os; D=os.path.join(os.environ.get('ARCADE_WORK', os.getcwd()), 'build') + '/'
CP=[]
for q in json.load(open(D+'CP.json')):
    if len(q.get('o',[]))!=4: continue
    q=dict(q); q['cp']=q.pop('mode'); tip=q.pop('tip','')
    if tip: q['e']=q['e']+(' 🧠 <b>'+tip+'</b>')
    q['src']='cp'; CP.append(q)
DATA='const CPQ='+json.dumps(CP,ensure_ascii=False)+';\n'
SECTION='''<section id="cpq" class="hidden">
  <div class="card">
    <h2 class="chh">🩺 Nurse Challenge</h2>
    <p class="muted">The two question styles your tests use a lot. <b>🔍 Pathophysiology Detective</b> asks <b>WHY</b>: the mechanism behind a finding. <b>🩺 Clinical Nurse Challenge</b> gives you a <b>patient scenario</b> and asks what it is, what's most concerning, or what you do <b>FIRST</b>. Built from your slides and teacher's questions for the topics on your exam. These are also mixed into ⚡ Sprint and 📝 Practice Exam.</p>
    <div class="row" id="cpMode"><button class="btn sel" data-m="patho">🔍 Pathophysiology Detective</button><button class="btn" data-m="clinical">🩺 Clinical Nurse Challenge</button><button class="btn" data-m="both">🎯 Both mixed</button></div>
    <p class="muted" id="cpHow" style="margin:6px 0"></p>
    <div class="row" id="cpqCh"></div>
    <div id="cpqSetup"><div id="cpqTopics"></div></div>
    <div id="cpqArea"></div>
  </div>
</section>
'''
JS=r'''
const CPV=[]; let cpMode="patho";
const CPHOW={patho:"🔍 Read the finding, then ask yourself: <b>what's broken, and how does that cause this?</b> Pick the cause → effect chain, not just a fact.",clinical:"🩺 Read the scenario twice. Circle the <b>key finding</b>, name the problem, then pick what's <b>most dangerous / FIRST</b> (ABCs, safety, perfusion).",both:"🎯 Mixed: just like the real test, styles come in random order."};
function cpFill(){ CPV.length=0; CPQ.filter(q=>cpMode==="both"||q.cp===cpMode).forEach(q=>CPV.push(q)); $("cpHow").innerHTML=CPHOW[cpMode]; }
cpFill(); topicTab("cpq",CPV,"🩺 Nurse Challenge");
$("cpMode").onclick=e=>{const b=e.target.closest("button"); if(!b) return; cpMode=b.dataset.m; [...$("cpMode").children].forEach(x=>x.classList.toggle("sel",x===b)); cpFill(); const s=$("cpqCh").querySelector(".sel")||$("cpqCh").querySelector("button"); s&&s.click(); };
'''
