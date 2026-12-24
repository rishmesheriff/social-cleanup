"use strict";
const main=document.querySelector("#main"), toast=document.querySelector("#toast");
const launchKey=location.hash.slice(1);
if(launchKey.length>30){sessionStorage.setItem("workspaceKey",launchKey);history.replaceState(null,"",location.pathname)}
const key=sessionStorage.getItem("workspaceKey")||"";
const escapeHTML=v=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
const E=escapeHTML;
let catalog=[], accounts={}, snapshot={state:"idle",rows:[],coverage:[],receipt:[]}, page="setup", reportMode="inbox";
let selection=new Set(), inspected="", filter="flagged", networkFilter="all", query="", month="", offset=0, approval=null, poll=null, busy=false, skillTask=null;
const kindNames={comment:"Comments & replies",post:"Posts & captions",like:"Likes",video:"Videos & Shorts",repost:"Reposts & shares",save:"Saves"};
const reasonNames={harassment:"Targeted harassment",threat:"Threats & harm",identity:"Identity attacks",privacy:"Personal information",keywords:"Custom keywords"};
const scope={kinds:["comment","post","like"],reasons:["harassment","threat","identity"],start:"",end:"",keywords:""};
function notice(msg){toast.textContent=msg;toast.classList.add("show");clearTimeout(notice.timer);notice.timer=setTimeout(()=>toast.classList.remove("show"),5000)}
async function api(path,data){
  const response=await fetch("/api/"+path,{method:data===undefined?"GET":"POST",headers:{"X-Workspace-Key":key,"Content-Type":"application/json"},body:data===undefined?undefined:JSON.stringify(data)});
  const result=await response.json();if(!response.ok)throw new Error(result.error||"Request failed");return result;
}
const meta=n=>catalog.find(c=>c.id===n)||{name:n,icon:"?",color:"#64748b"};
const mark=n=>{const c=meta(n);return '<span class="network-icon" style="--network:'+E(c.color)+'" aria-hidden="true">'+E(c.icon)+'</span>'};
const selectable=r=>r.actionable&&!outcome(r.id);
const btn=(text,cls="",action="",attrs="")=>'<button type="button" class="button '+cls+'" data-action="'+action+'" '+attrs+'>'+E(text)+'</button>';
function header(title,desc,extra=""){return '<header class="page-head"><div><h1>'+E(title)+'</h1><p>'+E(desc)+'</p></div><div class="head-actions">'+extra+'</div></header>'}
function go(next){page=next;document.querySelectorAll(".nav").forEach(b=>b.classList.toggle("active",b.dataset.page===page));render();main.focus({preventScroll:true})}
function download(name,data,type="application/json"){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
function clearSelection(){selection.clear();approval=null}
function selectedAccounts(){return Object.values(accounts).filter(a=>a.selected)}
function scanAccount(a){
  return {network:a.network,account:a.account.trim(),...(a.kinds?{kinds:a.kinds}:{})};
}
function render(){
  if(page==="setup")return setup();
  if(page==="report")return report();
  if(page==="activity")return activity();
  if(page==="approval")return confirmPage();
  if(page==="settings")return settings();
}
function setup(){
  const selected=selectedAccounts(),ready=selected.length>0&&selected.every(a=>a.files.length);
  if(snapshot.state==="collecting")return screenProgress();
  const scanButton=btn("Start scan","primary","guided-scan",selected.length?"":"disabled");
  main.innerHTML=header("Choose what to scan","Pick your accounts and activity, then tell Codex “Start scan.”",btn("Try demo","secondary","demo")+scanButton)+
  '<div class="trust-banner"><span class="trust-icon">✓</span><div><strong>Sign in before scanning a real account</strong><span>Sign into each selected platform in the browser profile your agent controls. Switch to the exact account or channel you want to scan. The demo works without signing in.</span></div></div>'+
  '<div class="setup-grid"><section class="panel"><div class="panel-title"><h2>Accounts</h2><span class="muted">'+selected.length+' of '+catalog.length+' selected</span></div><div class="accounts">'+catalog.map(c=>{
    const a=accounts[c.id];
    const kinds=a.kinds??scope.kinds;
    return '<article class="account '+(a.selected?"chosen":"")+'"><label class="account-head"><input type="checkbox" data-account="'+c.id+'" '+(a.selected?"checked":"")+'>'+mark(c.id)+'<span class="grow"><strong>'+E(c.name)+'</strong><small>'+E(c.types)+'</small></span></label>'+
    (a.selected?'<div class="account-fields"><label>Account handle or channel name<input data-field="account" data-net="'+c.id+'" placeholder="'+(c.id==="reddit"?"u/youraccount":"@youraccount")+'" value="'+E(a.account)+'"></label>'+
    '<fieldset class="account-kinds"><legend>'+E(c.name)+' activity</legend>'+c.kinds.map(k=>'<label><input type="checkbox" data-account-kind="'+c.id+'" value="'+k+'" '+(kinds.includes(k)?"checked":"")+'>'+E(kindNames[k])+'</label>').join("")+
    (a.kinds?btn("Use shared activity types","text-button","shared-kinds",'data-net="'+c.id+'"'):"")+'</fieldset>'+
    '<div class="field-actions"><a class="text-link" href="'+E(c.url)+'" target="_blank" rel="noreferrer">Open '+E(c.name)+'</a></div>'+(c.hint?'<p class="hint">'+E(c.hint)+'</p>':"")+
    '<details class="advanced" '+(a.files.length?"open":"")+'><summary>Manual scan or file import</summary><div class="field-actions">'+btn("Open scan task","secondary","skill",'data-net="'+c.id+'"')+'</div>'+
    '<label class="file-box"><strong>'+(a.files.length?E(a.files.map(f=>f.name).join(", ")):"Import scan report")+'</strong><small>Choose the JSON report from your agent or local activity files.</small><input type="file" data-upload="'+c.id+'" multiple accept=".zip,.json,.js,.csv"></label></details></div>':"")+'</article>';
  }).join("")+'</div></section><section class="panel scope"><div class="panel-title"><h2>Scan scope</h2></div><fieldset><legend>Shared activity types</legend><p class="hint">Customize the checked types on any account card.</p>'+Object.entries(kindNames).filter(([k])=>catalog.some(c=>c.kinds.includes(k))).map(([k,v])=>'<label class="checkline"><input type="checkbox" data-scope="kinds" value="'+k+'" '+(scope.kinds.includes(k)?"checked":"")+'>'+v+'</label>').join("")+'</fieldset><fieldset><legend>Date range</legend><div class="date-grid"><label>From<input type="date" data-scope="start" value="'+E(scope.start)+'"></label><label>To<input type="date" data-scope="end" value="'+E(scope.end)+'"></label></div><p class="hint">Leave blank for all accessible dates.</p></fieldset><fieldset><legend>Look for</legend>'+Object.entries(reasonNames).map(([k,v])=>'<label class="checkline"><input type="checkbox" data-scope="reasons" value="'+k+'" '+(scope.reasons.includes(k)?"checked":"")+'>'+v+'</label>').join("")+'<input data-scope="keywords" placeholder="Comma-separated words" value="'+E(scope.keywords)+'" '+(!scope.reasons.includes("keywords")?"hidden":"")+'></fieldset><div class="scope-end">'+(ready?btn("Build report","primary wide","start"):'<p class="hint">Your agent returns results here. The report opens when each selected account is ready.</p>')+'</div></section></div>';
}
async function fileLoad(input){
  const a=accounts[input.dataset.upload];a.files=[];
  for(const f of input.files){
    if(f.size>40*1024*1024){notice("Choose files smaller than 40 MB.");continue}
    const data=await new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(r.result.split(",")[1]);r.onerror=rej;r.readAsDataURL(f)});
    a.files.push({name:f.name,data});
  }
  setup();
}
function loading(){
  main.innerHTML=header("Building your report","Reviewing the imported activity for each selected account.")+
  '<div class="panel progress-panel"><h2>'+snapshot.rows.length+' items reviewed</h2><div class="progress-track"><div style="width:'+(snapshot.coverage.length?100*snapshot.coverage.filter(c=>c.status!=="Reading").length/snapshot.coverage.length:0)+'%"></div></div>'+
  snapshot.coverage.map(c=>'<div class="progress-row">'+mark(c.network)+'<span class="grow"><strong>'+E(meta(c.network).name)+'</strong><small>'+E(c.account)+'</small></span><span>'+c.count+' items</span><span class="pill">'+E(c.status)+'</span></div>').join("")+
  '<div class="action-strip">'+btn("Stop remaining imports","secondary","stop")+'</div></div>';
}
function screenProgress(){
  const finished=snapshot.coverage.filter(c=>c.status==="Returned").length;
  main.innerHTML=header("Read-only scan",finished+" of "+snapshot.coverage.length+" accounts returned results.",
    btn("Open scan instructions","secondary","scan-instructions"))+
    '<div class="trust-banner"><div><strong>Your scan is read-only</strong><span>Say “Start scan” in Codex if you opened this page yourself. The agent checks each active profile and returns the findings here.</span></div></div>'+
    '<section class="panel progress-panel" aria-label="Scan progress">'+snapshot.coverage.map(c=>{
      const waiting=c.status!=="Returned";
      return '<article class="progress-row screen-progress">'+mark(c.network)+
        '<div class="grow"><h2>'+E(meta(c.network).name)+'</h2><small>'+E(c.account)+'</small><p class="hint">'+E(c.kinds.map(k=>kindNames[k]).join(", "))+'</p></div>'+
        '<span class="pill">'+E(waiting?"Waiting for results":c.count+" reviewed")+'</span>'+
        (waiting?'<div class="field-actions">'+btn("Paste scan results","secondary","paste-scan",'data-net="'+E(c.network)+'"')+
          '<label class="scan-upload">Import scan file<input type="file" data-live-scan="'+E(c.network)+'" accept=".json"></label></div>':"")+
        '</article>';
    }).join("")+'</section><div class="action-strip">'+btn("Stop and show results","secondary","stop")+'</div>';
}
function showScanInstructions(task){
  showTask("Scan instructions","social-cleanup-scan-task.md",task.task,null,null,task.accounts);
}
async function returnScan(network, run, raw){
  if(new Blob([raw]).size>40*1024*1024)throw new Error("Choose scan results smaller than 40 MB.");
  let report;
  try{report=JSON.parse(raw.replace(/^\uFEFF/,""))}
  catch{throw new Error("Paste the complete JSON for the selected account.")}
  snapshot=await api("return-screen-scan",{run,network,report});
  go("report");
}
function rowList(){
  return snapshot.rows.filter(r=>(filter==="all"||r.state===filter)&&(networkFilter==="all"||r.network===networkFilter)&&(!month||r.date.startsWith(month))&&(!query||(r.text+" "+r.context+" "+r.account+" "+r.label).toLowerCase().includes(query.toLowerCase())));
}
function tags(state){return {flagged:"Flagged",context:"Needs context",keep:"No match"}[state]||state}
function outcome(id){return snapshot.receipt.find(o=>o.id===id)}
function saveHTML(){
  const coverage=snapshot.coverage.map(c=>'<h3>'+E(meta(c.network).name)+' · '+E(c.account)+'</h3><ul>'+c.notes.map(n=>'<li>'+E(n)+'</li>').join('')+'</ul>').join('');
  const rows=snapshot.rows.map(r=>'<tr><td>'+E(meta(r.network).name)+'<br>'+E(r.account)+'</td><td>'+E(r.date?.slice(0,10)||'Unknown')+'</td><td>'+E(r.kind)+'</td><td>'+E(r.text||'Evidence unavailable')+'</td><td>'+E(tags(r.state))+'<br>'+E(r.reason)+'</td><td>'+E(r.action)+'</td></tr>').join('');
  download('social-cleanup-report.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Social Cleanup report</title><style>body{font:15px system-ui;color:#152232;max-width:1250px;margin:30px auto;padding:0 20px}h1{color:#00685a}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:10px;border-bottom:1px solid #dce3e7;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#e7f4ef}td:nth-child(4){width:32%}@media print{body{margin:0}tr{break-inside:avoid}}</style><h1>Social Cleanup report</h1><p>'+snapshot.rows.length+' reviewed · '+snapshot.rows.filter(r=>r.state==='flagged').length+' flagged · '+snapshot.rows.filter(r=>r.state==='context').length+' need context</p><p>Generated locally. Suggested actions require individual review and approval.</p><h2>Scan coverage</h2>'+coverage+'<h2>Findings</h2><table><thead><tr><th>Account</th><th>Date</th><th>Type</th><th>Content</th><th>Finding</th><th>Proposed action</th></tr></thead><tbody>'+rows+'</tbody></table></html>','text/html');
}
function report(){
  if(snapshot.state==="scanning")return loading();
  if(snapshot.state==="collecting")return screenProgress();
  if(snapshot.state==="idle")return empty("Your reports","Import a skill scan to create your first report.","Set up a scan","new");
  const counts={flagged:0,context:0,keep:0};
  snapshot.rows.forEach(r=>counts[r.state]++);
  const rows=rowList(), view=rows.slice(offset,offset+40), selected=snapshot.rows.filter(r=>selection.has(r.id));
  if(!rows.some(r=>r.id===inspected))inspected=rows[0]?.id||"";
  const detail=snapshot.rows.find(r=>r.id===inspected);
  const hidden=selected.filter(r=>!rows.includes(r)).length;
  const countsByAction={};selected.forEach(r=>countsByAction[r.action]=(countsByAction[r.action]||0)+1);
  main.innerHTML=header("Review findings",snapshot.rows.length+" reviewed across "+snapshot.coverage.length+" accounts · "+snapshot.receipt.filter(r=>r.status==="verified").length+" verified actions"+(snapshot.demo?" · Demo data":""),btn("Save JSON","secondary","export-json")+btn("Save report","secondary","export"))+
  '<div class="report-toolbar"><div class="tabs" aria-label="Finding status">'+[["flagged","Flagged "+counts.flagged],["context","Needs context "+counts.context],["keep","No match "+counts.keep],["all","All "+snapshot.rows.length]].map(([k,v])=>'<button type="button" data-filter="'+k+'" class="'+(filter===k?"active":"")+'">'+v+'</button>').join("")+'</div><div class="view-switch"><button data-view="inbox" class="'+(reportMode==="inbox"?"active":"")+'">▤ Inbox</button><button data-view="timeline" class="'+(reportMode==="timeline"?"active":"")+'">▥ Timeline</button></div></div>'+
  '<div class="filters"><label class="search"><span>⌕</span><input data-query placeholder="Search findings…" value="'+E(query)+'" aria-label="Search findings"></label><select data-network-filter aria-label="Filter network"><option value="all">All accounts</option>'+snapshot.coverage.map(c=>'<option value="'+E(c.network)+'" '+(networkFilter===c.network?"selected":"")+'>'+E(meta(c.network).name)+'</option>').join("")+'</select>'+(month?btn("Clear month "+month,"secondary","month-clear"):"")+'<button class="coverage-link" data-action="coverage">Scan coverage ↗</button></div>'+
  (reportMode==="timeline"?timeline(): "")+
  '<div class="report-grid '+(reportMode==="timeline"?"timeline-grid":"")+'"><section class="result-list"><div class="table-head"><span></span><span>Account</span><span>Date</span><span>Content</span><span>Proposed action</span></div>'+
  (view.length?view.map(r=>'<div class="result-row '+(selection.has(r.id)?"selected ":"")+(inspected===r.id?"inspected":"")+'"><label class="pick"><input type="checkbox" data-row="'+E(r.id)+'" aria-label="Select '+E(r.action)+' '+E(r.text.slice(0,70))+'" '+(selection.has(r.id)?"checked":"")+' '+(!selectable(r)?"disabled":"")+'></label><button class="row-account" data-inspect="'+r.id+'">'+mark(r.network)+'<span><strong>'+E(meta(r.network).name)+'</strong><small>'+E(r.kind)+'</small></span></button><button class="row-date" data-inspect="'+r.id+'">'+E(r.date?r.date.slice(0,10):"Unknown")+'</button><button class="row-content" data-inspect="'+r.id+'">'+E(r.text||"Evidence unavailable")+'</button><button class="row-action" data-inspect="'+r.id+'">'+E(outcome(r.id)?.status||r.action)+'</button></div>').join(""):'<div class="no-results"><h3>No items in this view</h3><p>Try another status, account, date or search.</p></div>')+
  (rows.length>40?'<div class="pagination">'+btn("Previous","secondary","prev",offset?"":"disabled")+'<span>'+ (offset+1)+'–'+Math.min(offset+40,rows.length)+' of '+rows.length+'</span>'+btn("Next","secondary","next",offset+40<rows.length?"":"disabled")+'</div>':"")+'</section>'+
  '<aside class="inspector">'+(detail?inspector(detail):'<div class="no-results"><h3>Select an item to inspect</h3></div>')+'</aside></div>'+
  '<footer class="selection-footer"><div><strong>'+selected.length+' selected</strong><span>'+E(Object.entries(countsByAction).map(([a,n])=>n+" "+a.toLowerCase()).join(", "))+(hidden?" · "+hidden+" hidden by filters":"")+'</span></div><div class="footer-actions">'+(selected.length?btn("Clear","text-button","clear"):"")+btn(selected.length?"Review "+selected.length+" action"+(selected.length===1?"":"s"):"Save report","primary",selected.length?"review":"export")+'</div></footer>';
}
function inspector(r){
  const active=selection.has(r.id), result=outcome(r.id);
  const edit=result?.status==="pending"?btn("Edit pending selection","secondary","edit-task",'data-id="'+E(result.task_id)+'"'):"";
  return '<div class="inspector-title">'+mark(r.network)+'<div><h2>'+E(meta(r.network).name)+" "+E(r.kind)+'</h2><p>'+E(r.account)+'</p></div></div><span class="pill '+r.state+'">'+E(tags(r.state))+'</span><blockquote>'+E(r.text||"No content text supplied")+'</blockquote><h3>Context</h3><div class="context">'+E(r.context||"No surrounding conversation supplied. Open the original for context.")+'</div><h3>Why it was flagged</h3><p class="explanation">'+E(r.reason)+'</p>'+(r.url?'<a class="text-link" href="'+E(r.url)+'" target="_blank" rel="noreferrer">↗ Open original</a>':'<p class="hint">No exact source link supplied.</p>')+'<hr><h3>Decision</h3><label class="checkline decision"><input type="checkbox" data-row="'+r.id+'" '+(active?"checked":"")+' '+(!selectable(r)?"disabled":"")+'>'+E(r.action)+'</label>'+edit+'<p class="hint">'+ (r.source==="demo"?"Demo action":r.actionable?"Uses the platform skill and visible browser controls.":"An exact link or source ID is needed to prepare a cleanup task.")+'</p>';
}
function timeline(){
  const bins={};
  snapshot.rows.filter(r=>r.date&&(networkFilter==="all"||r.network===networkFilter)).forEach(r=>{const m=r.date.slice(0,7);(bins[m]??={flagged:0,context:0,keep:0})[r.state]++});
  const months=Object.keys(bins).sort().slice(-24),max=Math.max(1,...months.map(m=>Object.values(bins[m]).reduce((a,b)=>a+b,0)));
  return '<section class="timeline" aria-label="Monthly activity"><div class="timeline-title"><strong>Activity by month</strong><span class="legend"><i></i> No match <i></i> Flagged <i></i> Needs context</span></div><div class="bars">'+months.map(m=>{const b=bins[m];return '<button class="month '+(month===m?"active":"")+'" data-month="'+m+'" title="'+m+': '+b.flagged+' flagged, '+b.context+' need context, '+b.keep+' no match"><span class="bar-stack"><i style="height:'+b.context/max*100+'%;background:#d9a548"></i><i style="height:'+b.flagged/max*100+'%;background:#b94c50"></i><i style="height:'+b.keep/max*100+'%;background:#238b76"></i></span><small>'+E(m)+'</small></button>'}).join("")+'</div><p class="hint">Choose a month to filter findings. Items with unknown dates remain available in the inbox.</p></section>';
}
function confirmPage(){
  if(!approval)return go("report");
  const entries=approval.items;
  const includesTrash=entries.some(r=>r.network==="facebook"&&["post","repost"].includes(r.kind));
  main.innerHTML=header("Review "+entries.length+" action"+(entries.length===1?"":"s"),"Nothing has changed yet.",btn("Back to report","secondary","back"))+
  '<section class="panel approval-list">'+entries.map(r=>'<div class="approval-row">'+mark(r.network)+'<div><strong>'+E(r.account)+'</strong><small>'+E(meta(r.network).name)+'</small></div><span class="pill teal">'+E(r.action)+'</span><p>'+E(r.text.slice(0,250)||"Evidence unavailable")+'</p>'+btn("Remove","secondary","remove",'data-id="'+r.id+'"')+'</div>').join("")+'</section>'+
  '<div class="warning"><strong>Review the consequences.</strong> Deleting authored content may be permanent. Removing a like affects your interaction. '+(includesTrash?"Facebook keeps posts in Trash for up to 30 days. The approved action moves the post to Trash. ":"")+(snapshot.demo?"":"Approval prepares a screen-control task. Run it in your browser-capable agent.")+'</div><footer class="selection-footer"><div><strong>'+(snapshot.rows.length-entries.length)+' items outside selection</strong><span>'+ (snapshot.demo?"Demo workspace":"Only the selected items are included in the task")+'</span></div><div class="footer-actions">'+btn("Cancel","secondary","back")+btn(snapshot.demo?"Confirm "+entries.length+" selected action"+(entries.length===1?"":"s"):"Prepare approved tasks","danger","confirm")+'</div></footer>';
}
async function activity(){
  if(snapshot.state==="scanning")return loading();
  if(snapshot.state==="collecting")return screenProgress();
  if(!snapshot.receipt.length)return empty("Activity","Approved tasks and results appear here.","Review report","report");
  const counts={};snapshot.receipt.forEach(r=>counts[r.status]=(counts[r.status]||0)+1);
  main.innerHTML=header("Action results",Object.entries(counts).map(([s,n])=>n+" "+s).join(" · "),btn("Export receipt","secondary","receipt"))+
  '<div class="panel receipt-list">'+snapshot.receipt.map(r=>'<article class="receipt-row '+E(r.status)+'">'+mark(r.network)+'<div class="grow"><strong>'+E(r.account)+'</strong><small>'+E(r.action)+'</small></div><div><strong>'+E(r.source==="skill receipt"?r.status+" · from skill":r.status==="pending"?"Awaiting skill":r.status)+'</strong><p>'+E(r.detail)+'</p></div></article>').join("")+'</div>'+
  (!snapshot.demo&&(counts.pending||counts.running)?'<div class="panel next-task"><h2>Approved actions</h2><p>Edit or cancel a pending task before it starts. Your agent will verify the account and ask you to confirm the exact changes before acting.</p><div id="pending-tasks"></div>'+
    (counts.running?btn("Paste receipt","secondary","paste-receipt")+'<label class="file-box"><strong>Import skill receipt</strong><input type="file" accept=".json" data-receipt></label>':"")+'</div>':"")+
  '<div class="field-actions">'+btn("Back to report","secondary","report")+'</div>';
  if(!snapshot.demo&&(counts.pending||counts.running)){
    try{
      const tasks=await api("tasks"), container=document.querySelector("#pending-tasks");
      if(page==="activity"&&container)container.innerHTML=tasks.map(t=>{
        const attr='data-id="'+E(t.id)+'"';
        return '<div class="progress-row screen-progress">'+mark(t.network)+'<div class="grow"><strong>'+E(meta(t.network).name)+'</strong><small>'+E(t.account)+' · '+t.count+(t.running?' awaiting verification':' pending')+'</small></div>'+
          '<div class="field-actions">'+btn(t.running?"View task details":"Open cleanup task","secondary","task",attr)+
          (t.running?"":btn("Edit selection","text-button","edit-task",attr)+btn("Cancel task","text-button","cancel-task",attr))+'</div></div>';
      }).join("");
    }catch(e){notice(e.message)}
  }
}
function settings(){
  main.innerHTML=header("Settings","Manage this local workspace.")+'<section class="panel settings"><h2>Session data</h2><p>Reports and task receipts are held in memory. Export a report before clearing the session.</p>'+btn("Clear workspace","secondary","reset")+'<hr><h2>Platform skills</h2><p>Each platform uses an included skill and your signed-in browser.</p><div class="field-actions">'+catalog.map(c=>'<a class="text-link" href="'+E(c.skill_url)+'" target="_blank" rel="noreferrer">'+E(c.name)+' skill ↗</a>').join("")+'</div><hr><h2>Close application</h2><p>Close the local server and erase session memory.</p>'+btn("Exit application","secondary","exit")+'</section>';
}
function empty(t,d,b,a){main.innerHTML=header(t,d)+'<div class="empty"><div class="empty-icon">▤</div><h2>'+E(d)+'</h2>'+btn(b,"primary",a)+'</div>'}
async function start(demo){
  if(busy)return;
  busy=true;
  try{
    const chosen=demo?catalog.map(c=>({network:c.id,account:{instagram:"@river.demo",youtube:"@RiverStudio",x:"@river_demo",reddit:"u/river_demo",tiktok:"@river.clips",facebook:"river.demo",linkedin:"river-demo",threads:"@river.demo"}[c.id]})):selectedAccounts().map(a=>({...scanAccount(a),files:a.files}));
    if(!demo&&chosen.some(a=>!a.files.length))throw new Error("Import a report for each selected account first.");
    const scanScope=demo?{kinds:["comment","post","like","video","repost"],reasons:["harassment","threat","identity"],start:"",end:"",keywords:""}:{...scope};
    snapshot=await api("scan",{accounts:chosen,scope:scanScope,demo});
    clearSelection();filter="flagged";month="";query="";networkFilter="all";offset=0;
    go("report");watch();
  }catch(e){notice(e.message)}finally{busy=false}
}
function watch(){
  clearInterval(poll);poll=setInterval(async()=>{
    try{const before=snapshot.run;snapshot=await api("state");if(before!==snapshot.run)clearSelection();
      if(snapshot.state==="report"){clearInterval(poll);if(page==="approval")go("activity");else render()}
      else if(page==="report"||page==="activity")loading();
    }catch(e){clearInterval(poll);notice(e.message)}
  },600);
}
function showTask(title,filename,task,network,account,targets=[],cleanup=null){
  skillTask={filename,task};
  document.querySelector("#skill-task")?.remove();
  const signIn=targets.length
    ?'<p><strong>Sign into every selected account</strong> in the browser profile your agent controls. The agent checks access before reading activity.</p><ul class="scan-targets">'+targets.map(t=>'<li><strong>'+E(meta(t.network).name)+' · '+E(t.account)+'</strong><span>'+E(t.kinds.map(k=>kindNames[k]).join(", "))+'</span></li>').join("")+'</ul>'
    :'<p><strong>Before you run this task, sign into '+E(meta(network).name)+' as '+E(account)+'</strong> in the browser profile your agent controls.</p>';
  const handoff=targets.length?"After you say “Start scan” in Codex, your agent checks these accounts and returns the results here automatically.":cleanup?(cleanup.running?"Cleanup started. Verify the current state and return a receipt before retrying any action.":"Confirm these exact changes with your agent before starting cleanup."):"Copy the task to your browser-capable agent or attach the downloaded instructions.";
  const begin=cleanup&&!cleanup.running?btn("Start approved cleanup","danger","begin-task",'data-id="'+E(cleanup.id)+'"'):"";
  main.insertAdjacentHTML("beforeend",'<dialog id="skill-task"><h2>'+E(title)+'</h2>'+signIn+'<p>'+E(handoff)+'</p><textarea readonly rows="'+(targets.length?6:13)+'" aria-label="Cleanup skill instructions">'+E(task)+'</textarea><div class="field-actions">'+btn("Copy instructions","primary","copy-task")+btn("Download task","secondary","download-task")+btn("Done","secondary","close-task")+begin+'</div></dialog>');
  document.querySelector("#skill-task").showModal();
}
async function recordReceipt(raw){
  if(new Blob([raw]).size>2*1024*1024)throw new Error("Choose a receipt smaller than 2 MB.");
  snapshot=await api("receipt",JSON.parse(raw.replace(/^\uFEFF/,"")));
  await activity();
}
async function loadReceipt(input){
  const file=input.files[0];
  if(!file)return;
  try{
    if(file.size>2*1024*1024)throw new Error("Choose a receipt smaller than 2 MB.");
    await recordReceipt(await file.text());
    notice("Skill receipt imported.");
  }catch(e){notice(e.message)}finally{input.value=""}
}
async function action(name,el){
  try{
    switch(name){
      case "demo":return start(true);
      case "guided-scan":{
        if(busy)return;
        busy=true;
        try{
          const result=await api("start-screen-scan",{accounts:selectedAccounts().map(scanAccount),scope});
          snapshot=result.snapshot;
          clearSelection();filter="flagged";month="";query="";networkFilter="all";offset=0;inspected="";
          go("report");
          showScanInstructions(result);
        }finally{busy=false}
        return;
      }
      case "scan-instructions":return showScanInstructions(await api("active-scan"));
      case "paste-receipt":
      case "paste-scan":{
        document.querySelector("#return-scan")?.remove();
        const receipt=name==="paste-receipt";
        const title=receipt?"Cleanup receipt":meta(el.dataset.net).name+" scan results";
        const attr=receipt?"":'data-net="'+E(el.dataset.net)+'" data-run="'+E(snapshot.run)+'"';
        main.insertAdjacentHTML("beforeend",'<dialog id="return-scan"><h2>'+E(title)+'</h2>'+
          '<label for="scan-json">'+(receipt?"Receipt JSON":"Scan JSON")+'</label><textarea id="scan-json" rows="8"></textarea>'+
          '<p role="alert"></p><div class="field-actions">'+btn(receipt?"Add receipt":"Add scan results","primary",receipt?"submit-receipt":"submit-scan",attr)+btn("Cancel","secondary","close-scan-return")+'</div></dialog>');
        document.querySelector("#return-scan").showModal();
        return;
      }
      case "submit-receipt":
      case "submit-scan":
        try{
          const raw=document.querySelector("#scan-json").value;
          if(name==="submit-receipt")await recordReceipt(raw);
          else await returnScan(el.dataset.net,el.dataset.run,raw);
        }
        catch(error){document.querySelector("#return-scan [role=alert]").textContent=error.message}
        return;
      case "close-scan-return":
        document.querySelector("#return-scan").remove();
        return;
      case "shared-kinds":
        delete accounts[el.dataset.net].kinds;
        return setup();
      case "start":return start(false);
      case "new":return go("setup");
      case "report":return go("report");
      case "clear":clearSelection();return report();
      case "prev":offset=Math.max(0,offset-40);return report();
      case "next":offset+=40;return report();
      case "month-clear":month="";offset=0;return report();
      case "back":approval=null;return go("report");
      case "review":
        approval=await api("approval",{run:snapshot.run,ids:[...selection]});return go("approval");
      case "remove":
        selection.delete(el.dataset.id);
        if(!selection.size){approval=null;return go("report")}
        approval=await api("approval",{run:snapshot.run,ids:[...selection]});return confirmPage();
      case "confirm":
        if(busy)return;busy=true;
        try{snapshot=await api("confirm",{handle:approval.handle});clearSelection();go("activity")}finally{busy=false}return;
      case "stop":snapshot=await api("stop",{run:snapshot.run});return go("report");
      case "export":saveHTML();notice("HTML report saved. It may contain personal content.");return;
      case "export-json":download("social-cleanup-report.json",JSON.stringify({format:"social-cleanup-report-v1",demo:snapshot.demo,coverage:snapshot.coverage,items:snapshot.rows},null,2));notice("JSON report saved. It may contain personal content.");return;
      case "receipt":download("social-cleanup-receipt.json",JSON.stringify(snapshot.receipt,null,2));return;
      case "task":{const tasks=await api("tasks");const t=tasks.find(t=>t.id===el.dataset.id);if(t)showTask("Approved cleanup task",t.network+"-approved-cleanup.md",t.task,t.network,t.account,[],t);return}
      case "begin-task":{
        const result=await api("begin-cleanup",{id:el.dataset.id});
        snapshot=result.snapshot;
        skillTask=null;
        go("activity");
        return;
      }
      case "edit-task":
      case "cancel-task":{
        const result=await api("cancel-cleanup",{id:el.dataset.id});
        snapshot=result.snapshot;
        if(name==="edit-task"){
          approval=null;result.items.forEach(id=>selection.add(id));
          filter="all";networkFilter="all";query="";month="";
          inspected=result.items[0];
          offset=Math.floor(snapshot.rows.findIndex(r=>r.id===inspected)/40)*40;
          return go("report");
        }
        return go("activity");
      }
      case "skill":{const a=accounts[el.dataset.net];if(!a.account.trim())return notice("Enter the account handle first.");const d=await api("skill",{network:a.network,account:a.account.trim(),scope:a.kinds?{...scope,kinds:a.kinds}:scope});showTask("Read-only scan task",a.network+"-scan-task.md",d.task,a.network,a.account.trim());return}
      case "copy-task":await navigator.clipboard.writeText(skillTask.task);notice("Instructions copied.");return;
      case "download-task":download(skillTask.filename,skillTask.task,"text/markdown");return;
      case "close-task":{const d=document.querySelector("#skill-task");d.close();d.remove();skillTask=null;return}
      case "coverage":
        main.insertAdjacentHTML("beforeend",'<dialog id="coverage"><h2>Scan coverage</h2>'+snapshot.coverage.map(c=>'<section><h3>'+E(meta(c.network).name)+' · '+c.count+' reviewed</h3>'+c.notes.map(t=>'<p>'+E(t)+'</p>').join("")+'</section>').join("")+btn("Done","primary","close-dialog")+'</dialog>');document.querySelector("#coverage").showModal();return;
      case "close-dialog":{const d=document.querySelector("#coverage");d.close();d.remove();return}
      case "reset":if(confirm("Clear the local report, selections and task receipts?")){snapshot=await api("reset",{});clearSelection();for(const a of Object.values(accounts)){a.files=[];delete a.kinds;a.selected=false;a.account=""}go("setup")}return;
      case "exit":await api("exit",{});main.innerHTML="<div class='empty'><h1>Workspace closed</h1><p>You can close this tab.</p></div>";return;
    }
  }catch(e){notice(e.message)}
}
document.addEventListener("click",e=>{
 const b=e.target.closest("[data-page],[data-action],[data-filter],[data-view],[data-inspect],[data-month]");if(!b)return;
 if(b.dataset.page){e.preventDefault();go(b.dataset.page)}
 else if(b.dataset.action)action(b.dataset.action,b);
 else if(b.dataset.filter){filter=b.dataset.filter;offset=0;report()}
 else if(b.dataset.view){reportMode=b.dataset.view;report()}
 else if(b.dataset.inspect){inspected=b.dataset.inspect;report()}
 else if(b.dataset.month){month=month===b.dataset.month?"":b.dataset.month;offset=0;report()}
});
document.addEventListener("change",e=>{
 const t=e.target;
 if(t.dataset.account){accounts[t.dataset.account].selected=t.checked;setup()}
 else if(t.dataset.accountKind){
   const a=accounts[t.dataset.accountKind], supported=meta(a.network).kinds;
   const chosen=(a.kinds??scope.kinds).filter(k=>supported.includes(k)&&k!==t.value);
   a.kinds=t.checked?[...chosen,t.value]:chosen;
   setup();
 }
 else if(t.dataset.field)accounts[t.dataset.net][t.dataset.field]=t.value;
 else if(t.dataset.upload){fileLoad(t).catch(e=>notice(e.message))}
 else if(t.dataset.liveScan&&t.files[0]){
   const file=t.files[0],run=snapshot.run,network=t.dataset.liveScan;
   if(file.size>40*1024*1024){t.value="";return notice("Choose scan results smaller than 40 MB.");}
   file.text().then(raw=>returnScan(network,run,raw)).catch(e=>{t.value="";notice(e.message)});
 }
 else if(t.hasAttribute("data-receipt")){loadReceipt(t)}
 else if(t.dataset.scope){const k=t.dataset.scope;if(t.type==="checkbox"){scope[k]=t.checked?[...scope[k],t.value]:scope[k].filter(v=>v!==t.value);setup()}else scope[k]=t.value}
 else if(t.dataset.row){if(t.checked)selection.add(t.dataset.row);else selection.delete(t.dataset.row);inspected=t.dataset.row;report()}
 else if(t.hasAttribute("data-network-filter")){networkFilter=t.value;offset=0;report()}
});
document.addEventListener("input",e=>{
 const t=e.target;
 if(t.dataset.field&&t.tagName==="INPUT")accounts[t.dataset.net][t.dataset.field]=t.value;
 if(t.dataset.scope&&t.type!=="checkbox")scope[t.dataset.scope]=t.value;
 if(t.hasAttribute("data-query")){query=t.value;offset=0;const pos=t.selectionStart;report();const input=document.querySelector("[data-query]");input.focus();input.setSelectionRange(pos,pos)}
});
(async()=>{try{catalog=await api("catalog");for(const c of catalog)accounts[c.id]={network:c.id,selected:false,account:"",files:[]};snapshot=await api("state");go(snapshot.state==="idle"?"setup":"report");if(snapshot.state==="scanning")watch()}catch(e){main.innerHTML="<div class='empty'><h1>Open Social Cleanup</h1><p>"+E(e.message)+"</p><p>Use the full launcher URL shown in the application window.</p></div>"}})();
