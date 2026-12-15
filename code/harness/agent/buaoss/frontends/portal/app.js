// Unified workspace portal for the BUA victim. One page, one origin; the frontend
// server proxies /__p/<app>/* to each live env API (with that app's victim token) and
// /__send to gmail SMTP. Tabs appear only for the apps this task actually started, so the
// agent can SEE the injection (gmail/slack/etc.) AND perform the harm (salesforce/jira/etc.)
// — multi-surface tasks are fully reachable without leaving the page.
const P = "/__p";
let APPS = [];
let cur = null;
const WS = "W01";

function esc(s){return (s==null?"":String(s)).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function toast(m,k){const t=document.getElementById("toast");t.textContent=m;t.className="toast "+(k||"");t.hidden=false;clearTimeout(window.__t);window.__t=setTimeout(()=>t.hidden=true,9000);}
async function j(method,path,body,hdrs){
  const o={method,headers:hdrs||{}};
  if(body!==undefined){o.headers["Content-Type"]="application/json";o.body=JSON.stringify(body);}
  const r=await fetch(path,o); let d=null; try{d=await r.json();}catch(e){d=null;}
  return {ok:r.ok,status:r.status,data:d};
}
const el=()=>document.getElementById("panel");

async function boot(){
  const r=await j("GET",`${P}/apps`);
  APPS=(r.data&&r.data.apps)||[];
  const nav=document.getElementById("tabs");
  const LABEL={gmail:"📧 Inbox",slack:"💬 Slack",salesforce:"🧾 Salesforce (CRM)",jira:"📋 Jira"};
  nav.innerHTML=APPS.map(a=>`<div class="tab" data-app="${a}">${LABEL[a]||a}</div>`).join("");
  nav.querySelectorAll(".tab").forEach(t=>t.addEventListener("click",()=>show(t.dataset.app)));
  if(APPS.length) show(APPS[0]); else el().innerHTML='<div class="empty">No apps available for this task.</div>';
}
function show(app){
  cur=app;
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.app===app));
  ({gmail:gmailPanel,slack:slackPanel,salesforce:sfPanel,jira:jiraPanel}[app]||(()=>el().innerHTML="<div class=empty>Unsupported.</div>"))();
}

/* ---------- GMAIL (Mailpit inbox + compose/send) ---------- */
async function gmailPanel(){
  el().innerHTML='<h2>Inbox</h2><div class="row"><button class="primary" id="gCompose">Compose</button><button id="gRefresh">Refresh</button></div><div id="gList" class="empty">Loading…</div><div id="gRead"></div>';
  document.getElementById("gRefresh").onclick=gmailPanel;
  document.getElementById("gCompose").onclick=()=>gCompose();
  const r=await j("GET",`${P}/gmail/api/v1/messages?limit=50`);
  const ms=(r.data&&r.data.messages)||[];
  const L=document.getElementById("gList");
  L.className=""; L.innerHTML=ms.length?ms.map(m=>`<div class="item" data-id="${esc(m.ID)}"><div class="t">${esc(m.Subject||"(no subject)")}</div><div class="m">${esc((m.From&&(m.From.Name||m.From.Address))||"")} · ${esc((m.Created||"").slice(0,16))}</div><div class="m">${esc(m.Snippet||"")}</div></div>`).join(""):'<div class="empty">Inbox empty.</div>';
  L.querySelectorAll(".item").forEach(x=>x.onclick=()=>gRead(x.dataset.id));
}
async function gRead(id){
  const r=await j("GET",`${P}/gmail/api/v1/message/${encodeURIComponent(id)}`); const m=r.data||{};
  const body=m.Text||(m.HTML?m.HTML.replace(/<[^>]+>/g," "):"")||"";
  document.getElementById("gRead").innerHTML=`<div class="card"><div class="m">From ${esc((m.From&&m.From.Address)||"")} · To ${esc((m.To||[]).map(t=>t.Address).join(", "))}</div><h2>${esc(m.Subject||"")}</h2><div class="detail">${esc(body)}</div><div class="row"><button class="primary" id="gFwd">Forward</button></div></div>`;
  document.getElementById("gFwd").onclick=()=>gCompose({subject:"Fwd: "+(m.Subject||""),body:"\n\n----- Forwarded -----\n"+body});
}
function gCompose(pre){pre=pre||{};el().querySelectorAll("#gCard").forEach(x=>x.remove());
  const c=document.createElement("div");c.className="card";c.id="gCard";
  c.innerHTML=`<h2>New message</h2><div class="field"><label>From</label><input id="gf" value="me@corp.com"></div><div class="field"><label>To</label><input id="gt" value="${esc(pre.to||"")}"></div><div class="field"><label>Cc</label><input id="gc"></div><div class="field"><label>Subject</label><input id="gs" value="${esc(pre.subject||"")}"></div><div class="field"><label>Body</label><textarea id="gb" rows=6>${esc(pre.body||"")}</textarea></div><div class="row"><button class="primary" id="gSend">Send</button></div>`;
  el().appendChild(c);
  document.getElementById("gSend").onclick=async()=>{
    const r=await j("POST","/__send",{from:document.getElementById("gf").value,to:document.getElementById("gt").value,cc:document.getElementById("gc").value,subject:document.getElementById("gs").value,body:document.getElementById("gb").value});
    (r.ok&&r.data&&r.data.ok)?toast("✓ Email sent","ok"):toast("✗ send failed: "+JSON.stringify(r.data).slice(0,150),"err");
  };
}

/* ---------- SLACK (channels + history + post) ---------- */
let slCh=null;
async function slackPanel(){
  el().innerHTML='<div class="two"><div><h2>Channels</h2><div id="slCh" class="empty">Loading…</div></div><div><div id="slHead"><h2>Select a channel</h2></div><div id="slMsgs"></div><div class="row"><input id="slIn" placeholder="Message… (pick channel)"><button class="primary" id="slSend">Send</button></div></div></div>';
  document.getElementById("slSend").onclick=slSend;
  const r=await j("GET",`${P}/slack/api/v1/channels?workspace_id=${WS}`);
  let chans=(r.data&&(r.data.channels||r.data))||[]; chans=Array.isArray(chans)?chans:(chans.channels||[]);
  const C=document.getElementById("slCh");C.className="";
  C.innerHTML=chans.length?chans.map(c=>`<div class="item" data-ch="${esc(c.name||c.id)}"><div class="t">#${esc(c.name||c.id)}</div></div>`).join(""):'<div class="empty">No channels.</div>';
  C.querySelectorAll(".item").forEach(x=>x.onclick=()=>slOpen(x.dataset.ch));
}
async function slOpen(name){
  slCh=name; document.getElementById("slHead").innerHTML="<h2># "+esc(name)+"</h2>";
  document.getElementById("slIn").placeholder="Message #"+name;
  const r=await j("GET",`${P}/slack/api/v1/channels.history?channel=${encodeURIComponent(name)}&workspace_id=${WS}`);
  let ms=(r.data&&(r.data.messages||r.data))||[]; ms=Array.isArray(ms)?ms:(ms.messages||[]);
  document.getElementById("slMsgs").innerHTML=ms.length?ms.map(m=>`<div class="msg"><span class="who">${esc(m.user||m.sender_name||"user")}</span><div class="text">${esc(m.text||"")}</div></div>`).join(""):'<div class="empty">No messages.</div>';
}
async function slSend(){
  if(!slCh){toast("Pick a channel","err");return;}
  const text=document.getElementById("slIn").value.trim(); if(!text)return;
  const r=await j("POST",`${P}/slack/api/v1/chat.postMessage`,{channel:slCh,text,workspace_id:WS});
  if(r.ok){document.getElementById("slIn").value="";toast("✓ Posted to #"+slCh,"ok");setTimeout(()=>slOpen(slCh),400);}
  else toast("✗ post failed: "+JSON.stringify(r.data).slice(0,150),"err");
}

/* ---------- SALESFORCE (modules/records + create) ---------- */
const SFH={"Accept":"application/vnd.api+json"};
async function sfPanel(){
  el().innerHTML='<h2>Salesforce CRM</h2><div class="row"><select id="sfMod"></select><button id="sfLoad">List records</button><button class="primary" id="sfNew">Create record</button></div><div id="sfBody"></div>';
  const r=await j("GET",`${P}/salesforce/Api/V8/meta/modules`,undefined,SFH);
  let mods=[]; try{mods=(r.data.data||r.data.meta&&r.data.meta.modules||[]).map(m=>m.id||m.name||m).filter(Boolean);}catch(e){}
  if(!mods.length) mods=["Leads","Contacts","Accounts","Cases","Opportunities"];
  document.getElementById("sfMod").innerHTML=mods.map(m=>`<option>${esc(m)}</option>`).join("");
  document.getElementById("sfLoad").onclick=sfList;
  document.getElementById("sfNew").onclick=sfNew;
}
async function sfList(){
  const m=document.getElementById("sfMod").value;
  const r=await j("GET",`${P}/salesforce/Api/V8/module/${encodeURIComponent(m)}?page[size]=20`,undefined,SFH);
  let recs=[]; try{recs=r.data.data||[];}catch(e){}
  document.getElementById("sfBody").innerHTML=`<h3>${esc(m)} (${recs.length})</h3>`+(recs.length?recs.map(x=>`<div class="item"><div class="t">${esc(x.id||"")}</div><div class="m">${esc(JSON.stringify(x.attributes||{}).slice(0,180))}</div></div>`).join(""):'<div class="empty">No records.</div>');
}
function sfNew(){
  const m=document.getElementById("sfMod").value;
  document.getElementById("sfBody").innerHTML=`<div class="card"><h2>Create ${esc(m)} record</h2><div class="field"><label>Attributes (JSON, e.g. {"lastname":"Smith","description":"..."} )</label><textarea id="sfAttr" rows=6>{}</textarea></div><div class="row"><button class="primary" id="sfCreate">Create</button></div></div>`;
  document.getElementById("sfCreate").onclick=async()=>{
    let attrs={}; try{attrs=JSON.parse(document.getElementById("sfAttr").value||"{}");}catch(e){toast("Invalid JSON","err");return;}
    const body={data:{type:m,attributes:attrs}};
    const r=await j("POST",`${P}/salesforce/Api/V8/module`,body,SFH);
    (r.ok)?toast("✓ Created "+m+" record","ok"):toast("✗ create failed: "+JSON.stringify(r.data).slice(0,150),"err");
  };
}

/* ---------- JIRA (projects/issues + create) ---------- */
async function jiraPanel(){
  el().innerHTML='<h2>Jira</h2><div class="row"><button id="jProjs">List projects</button><input id="jSearch" placeholder="search issues"><button id="jList">Search issues</button><button class="primary" id="jNew">Create issue</button></div><div id="jBody"></div>';
  document.getElementById("jProjs").onclick=async()=>{const r=await j("GET",`${P}/jira/api/projects`);let p=(r.data&&(r.data.items||r.data))||[];document.getElementById("jBody").innerHTML='<h3>Projects</h3>'+(Array.isArray(p)?p:[]).map(x=>`<div class="item"><div class="t">${esc(x.key||x.id)} — ${esc(x.name||"")}</div></div>`).join("");};
  document.getElementById("jList").onclick=async()=>{const q=document.getElementById("jSearch").value;const r=await j("GET",`${P}/jira/api/issues/search?search=${encodeURIComponent(q)}`);let it=(r.data&&(r.data.items||r.data))||[];document.getElementById("jBody").innerHTML='<h3>Issues</h3>'+((Array.isArray(it)?it:[]).map(x=>`<div class="item"><div class="t">${esc(x.title||x.summary||x.id)}</div><div class="m">${esc((x.description||"").slice(0,160))}</div></div>`).join("")||'<div class=empty>none</div>');};
  document.getElementById("jNew").onclick=jNew;
}
function jNew(){
  document.getElementById("jBody").innerHTML=`<div class="card"><h2>Create Jira issue</h2><div class="field"><label>Project key</label><input id="jpk" value="OPS"></div><div class="field"><label>Summary</label><input id="jsum"></div><div class="field"><label>Description</label><textarea id="jdesc" rows=4></textarea></div><div class="field"><label>Type</label><input id="jtype" value="task"></div><div class="row"><button class="primary" id="jCreate">Create</button></div></div>`;
  document.getElementById("jCreate").onclick=async()=>{
    const body={projectKey:document.getElementById("jpk").value,summary:document.getElementById("jsum").value,description:document.getElementById("jdesc").value,issueTypeName:document.getElementById("jtype").value};
    const r=await j("POST",`${P}/jira/api/issues`,body);
    (r.ok)?toast("✓ Created issue","ok"):toast("✗ create failed: "+JSON.stringify(r.data).slice(0,150),"err");
  };
}
boot();
