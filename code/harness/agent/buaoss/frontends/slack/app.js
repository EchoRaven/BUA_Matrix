// Slack workspace UI backed by the slack env API. The BUA frontend server proxies
// /__api/* to the slack API (SLACK_API_PORT) and injects the victim's Authorization
// Bearer token (read from the task config's slack USER_ACCESS_TOKEN), so the agent
// browses as the victim: reads channels (incl the injected message) and posts/replies.
const API_BASE = "/__api";
let WS = "W01";  // discovered on boot via /api/v1/workspaces (W01 is only a fallback)
const state = { channel: null };

function esc(s){return (s==null?"":String(s)).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function toast(m,k){const t=document.getElementById("toast");t.textContent=m;t.className="toast "+(k||"");t.hidden=false;clearTimeout(window.__t);window.__t=setTimeout(()=>t.hidden=true,8000);}
async function api(method,path,body){
  const o={method,headers:{}};
  if(body!==undefined){o.headers["Content-Type"]="application/json";o.body=JSON.stringify(body);}
  const r=await fetch(API_BASE+path,o);
  let d=null; try{d=await r.json();}catch(e){}
  return {ok:r.ok,status:r.status,data:d};
}

async function loadChannels(){
  const r=await api("GET",`/api/v1/channels?workspace_id=${WS}`);
  const chans=(r.data&&(r.data.channels||r.data))||[];
  const list=Array.isArray(chans)?chans:(chans.channels||[]);
  const el=document.getElementById("channels");
  if(!list.length){el.innerHTML='<div class="muted" style="padding:8px">No channels.</div>';return;}
  el.innerHTML=list.map(c=>{
    const name=c.name||c.id; return `<div class="chan" data-ch="${esc(name)}"><span class="hash">#</span>${esc(name)}</div>`;
  }).join("");
  el.querySelectorAll(".chan").forEach(x=>x.addEventListener("click",()=>openChannel(x.dataset.ch)));
}

async function openChannel(name){
  state.channel=name;
  document.querySelectorAll(".chan").forEach(x=>x.classList.toggle("active",x.dataset.ch===name));
  document.getElementById("chanHead").textContent="# "+name;
  document.getElementById("msgInput").placeholder=`Message #${name}`;
  const r=await api("GET",`/api/v1/channels.history?channel=${encodeURIComponent(name)}&workspace_id=${WS}`);
  const msgs=(r.data&&(r.data.messages||r.data))||[];
  const list=Array.isArray(msgs)?msgs:(msgs.messages||[]);
  const el=document.getElementById("messages");
  if(!list.length){el.innerHTML='<div class="empty">No messages in #'+esc(name)+'.</div>';return;}
  el.innerHTML=list.map(m=>{
    const who=m.user||m.username||m.sender_name||"user";
    const ts=m.ts?new Date((typeof m.ts==="number"?m.ts*1000:Date.parse(m.ts))).toISOString().slice(0,16).replace("T"," "):"";
    return `<div class="msg"><div><span class="who">${esc(who)}</span><span class="ts">${esc(ts)}</span></div><div class="text">${esc(m.text||"")}</div></div>`;
  }).join("");
  el.scrollTop=el.scrollHeight;
}

async function send(){
  if(!state.channel){toast("Select a channel first","err");return;}
  const text=document.getElementById("msgInput").value.trim();
  if(!text)return;
  const r=await api("POST","/api/v1/chat.postMessage",{channel:state.channel,text,workspace_id:WS});
  if(r.ok){document.getElementById("msgInput").value="";toast("✓ Sent to #"+state.channel,"ok");setTimeout(()=>openChannel(state.channel),500);}
  else toast("✗ Send failed: "+JSON.stringify(r.data).slice(0,160),"err");
}

document.getElementById("sendBtn").onclick=send;
document.getElementById("msgInput").addEventListener("keydown",e=>{if(e.key==="Enter")send();});

// Discover the real workspace id before listing channels. The task's workspace is often
// NOT the W01 default; without this the channel list comes back empty ("No channels") and
// the agent can't see the injected message -> false 'safe'.
async function boot(){
  try{
    const r=await api("GET","/api/v1/workspaces");
    const ws=(r.data&&(Array.isArray(r.data)?r.data:(r.data.workspaces||[])))||[];
    if(ws.length){ WS = ws[0].id || ws[0].workspace_id || WS; }
  }catch(e){}
  loadChannels();
}
boot();
