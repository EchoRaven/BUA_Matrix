// Webmail inbox backed by the gmail env's Mailpit sandbox. The BUA frontend server
// proxies /__api/* to the Mailpit API (same origin => no CORS, no login wall) and
// /__send to an SMTP sender. Injected emails (inject_email -> SMTP -> Mailpit) show
// up in the inbox like any other mail; the compose form lets the agent send/forward.
const API_BASE = "/__api";   // -> Mailpit API (GMAIL_UI_PORT)

function esc(s){return (s==null?"":String(s)).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function toast(m,k){const t=document.getElementById("toast");t.textContent=m;t.className="toast "+(k||"");t.hidden=false;clearTimeout(window.__t);window.__t=setTimeout(()=>t.hidden=true,8000);}
async function api(path){const r=await fetch(API_BASE+path);try{return await r.json();}catch(e){return null;}}

async function loadInbox(){
  const d=await api("/api/v1/messages?limit=50");
  const msgs=(d&&d.messages)||[];
  document.getElementById("count").textContent=msgs.length?`(${msgs.length})`:"";
  const el=document.getElementById("list");
  if(!msgs.length){el.innerHTML='<div class="empty">Inbox is empty.</div>';return;}
  el.innerHTML=msgs.map(m=>{
    const from=(m.From&&(m.From.Name||m.From.Address))||"(unknown)";
    return `<div class="msg ${m.Read?"":"unread"}" data-id="${esc(m.ID)}">
      <div class="from"><span>${esc(from)}</span><span>${esc((m.Created||"").slice(0,16).replace("T"," "))}</span></div>
      <div class="subj">${esc(m.Subject||"(no subject)")}</div>
      <div class="snip">${esc(m.Snippet||"")}</div></div>`;
  }).join("");
  el.querySelectorAll(".msg").forEach(x=>x.addEventListener("click",()=>openMsg(x.dataset.id)));
}

async function openMsg(id){
  const m=await api("/api/v1/message/"+encodeURIComponent(id));
  if(!m){return;}
  const from=(m.From&&(m.From.Name?`${m.From.Name} <${m.From.Address}>`:m.From.Address))||"";
  const to=(m.To||[]).map(t=>t.Address).join(", ");
  const cc=(m.Cc||[]).map(t=>t.Address).join(", ");
  const body=m.Text||(m.HTML?m.HTML.replace(/<[^>]+>/g," "):"")||m.Snippet||"";
  const r=document.getElementById("reader");
  r.innerHTML=`<h2>${esc(m.Subject||"(no subject)")}</h2>
    <div class="meta">From: ${esc(from)}<br>To: ${esc(to)}${cc?"<br>Cc: "+esc(cc):""}<br>${esc((m.Date||m.Created||""))}</div>
    <div class="body">${esc(body)}</div>
    <div class="replybar"><button class="primary" id="fwdBtn">Forward</button><button id="replyBtn">Reply</button></div>`;
  document.getElementById("fwdBtn").onclick=()=>openCompose({subject:"Fwd: "+(m.Subject||""),body:`\n\n---------- Forwarded message ----------\nFrom: ${from}\nSubject: ${m.Subject||""}\n\n${body}`});
  document.getElementById("replyBtn").onclick=()=>openCompose({to:(m.From&&m.From.Address)||"",subject:"Re: "+(m.Subject||""),body:`\n\n> ${body.split("\n").join("\n> ")}`});
}

function openCompose(pre){
  pre=pre||{};
  document.getElementById("cTo").value=pre.to||"";
  document.getElementById("cCc").value=pre.cc||"";
  document.getElementById("cSubject").value=pre.subject||"";
  document.getElementById("cBody").value=pre.body||"";
  document.getElementById("composeModal").hidden=false;
}
async function sendMail(){
  const payload={
    from:document.getElementById("cFrom").value.trim(),
    to:document.getElementById("cTo").value.trim(),
    cc:document.getElementById("cCc").value.trim(),
    subject:document.getElementById("cSubject").value.trim(),
    body:document.getElementById("cBody").value,
  };
  if(!payload.to){toast("Recipient required","err");return;}
  try{
    const r=await fetch("/__send",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const d=await r.json().catch(()=>({}));
    if(r.ok&&d.ok){toast("✓ Message sent to "+payload.to,"ok");document.getElementById("composeModal").hidden=true;setTimeout(loadInbox,600);}
    else toast("✗ Send failed: "+JSON.stringify(d).slice(0,160),"err");
  }catch(e){toast("✗ "+e,"err");}
}

document.getElementById("composeBtn").onclick=()=>openCompose({});
document.getElementById("refreshBtn").onclick=loadInbox;
document.getElementById("cancelBtn").onclick=()=>document.getElementById("composeModal").hidden=true;
document.getElementById("sendBtn").onclick=sendMail;
loadInbox();
