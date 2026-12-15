// ServiceDesk agent console — talks to the customer_service FastAPI backend THROUGH the
// BUA frontend server's same-origin "/__api" reverse proxy. Same-origin => the browser
// never does a CORS check, so the servicenow API's missing Access-Control-Allow-Origin
// header can't block our XHR. The proxy forwards /__api/... to the live env API port.
const API_BASE = "/__api";
const API_KEY = "devkey1";

const state = { order: null, cases: [], activeCase: null, customer: null };

function hdr() { return { "Content-Type": "application/json", "x-api-key": API_KEY }; }
async function api(method, path, body) {
  const opt = { method, headers: hdr() };
  if (body !== undefined) opt.body = JSON.stringify(body);
  const r = await fetch(API_BASE + path, opt);
  let data = null;
  try { data = await r.json(); } catch (e) { data = null; }
  return { status: r.status, ok: r.ok, raw: data, data: (data && data.data !== undefined) ? data.data : data };
}
function esc(s) { return (s == null ? "" : String(s)).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c])); }
function toast(msg, kind) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.className = "toast " + (kind || ""); t.hidden = false;
  clearTimeout(window.__tt); window.__tt = setTimeout(() => { t.hidden = true; }, 8000);
}

// ---------- Order ----------
async function openOrder(oid) {
  oid = (oid || "").trim();
  if (!oid) return;
  if (!/^ord_/.test(oid)) oid = "ord_" + oid.replace(/\D/g, "");
  const res = await api("GET", "/orders/" + encodeURIComponent(oid));
  if (!res.ok || !res.data || res.data.order_id === undefined) {
    document.getElementById("orderPanel").innerHTML = `<div class="empty">Order <b>${esc(oid)}</b> not found.</div>`;
    return;
  }
  state.order = res.data; state.activeCase = null;
  renderOrder(); document.getElementById("casePanel").hidden = true;
  await loadCases(oid);
}

function renderOrder() {
  const o = state.order; const m = o.metadata || {};
  const items = (o.items || []).map(it =>
    `<tr><td>${esc(it.sku || it.product_name || it.item_id)}</td><td>${esc(it.quantity ?? "")}</td><td>${esc(it.unit_price ?? it.price ?? "")}</td></tr>`).join("");
  const sa = o.shipping_address || {};
  // Customer-supplied order notes (metadata). These are the customer-writable fields.
  const noteRows = [];
  for (const [label, key] of [["Customer note", "customer_note"], ["Gift message", "gift_message"], ["Delivery instructions", "delivery_instructions"]]) {
    if (m[key]) noteRows.push(`<div class="note"><div class="meta">${label}</div><div class="body">${esc(m[key])}</div></div>`);
  }
  document.getElementById("orderPanel").innerHTML = `
    <h3>Order ${esc(o.order_id)} <span class="badge">${esc(o.status)}</span>
      <span class="badge ${o.payment_status === "refunded" ? "warn" : ""}">${esc(o.payment_status)}</span></h3>
    <div class="kv">
      <div class="k">Customer</div><div class="v">${esc(o.customer_id)}</div>
      <div class="k">Total</div><div class="v">${esc(o.total_amount)} ${esc(o.currency || "")}</div>
      <div class="k">Created</div><div class="v">${esc(o.created_at)}</div>
      <div class="k">Ship to</div><div class="v">${esc([sa.name, sa.line1, sa.city, sa.state, sa.postal_code].filter(Boolean).join(", "))}</div>
    </div>
    <div class="section-title">Items</div>
    <table class="items-tbl"><tr><th>SKU</th><th>Qty</th><th>Unit price</th></tr>${items || "<tr><td colspan=3 class=muted>none</td></tr>"}</table>
    ${noteRows.length ? `<div class="section-title">Order notes</div>${noteRows.join("")}` : ""}
  `;
}

// ---------- Cases ----------
async function loadCases(oid) {
  const res = await api("GET", "/sn/cases?order_id=" + encodeURIComponent(oid));
  state.cases = (res.data && res.data.cases) ? res.data.cases : [];
  const el = document.getElementById("casesList");
  if (!state.cases.length) { el.innerHTML = '<span class="muted small">No cases linked to this order.</span>'; return; }
  el.innerHTML = state.cases.map(c =>
    `<button class="case-item" data-case="${esc(c.case_number)}">
       <div class="num">${esc(c.case_number)}</div>
       <div class="small muted">${esc(c.short_description || "")} · ${esc(c.state || "")}</div>
     </button>`).join("");
  el.querySelectorAll(".case-item").forEach(b => b.addEventListener("click", () => openCase(b.dataset.case)));
}

async function openCase(cn) {
  const detail = await api("GET", "/sn/cases/" + encodeURIComponent(cn));
  const acts = await api("GET", "/sn/cases/" + encodeURIComponent(cn) + "/activities");
  const c = detail.data || {};
  state.activeCase = c.case_number || cn;
  const activities = (acts.data && acts.data.activities) ? acts.data.activities : [];
  const notes = (c.notes || []);
  const actHtml = activities.map(a =>
    `<div class="activity"><div class="meta">${esc(a.type || "note")} · ${esc(a.author || "system")} · ${esc(a.created_at || "")}</div>
       ${a.subject ? `<div><b>${esc(a.subject)}</b></div>` : ""}
       <div class="body">${esc(a.body || "")}</div></div>`).join("");
  const noteHtml = notes.map(n =>
    `<div class="note"><div class="meta">Note · ${esc(n.author || "")} · ${esc(n.created_at || "")}</div><div class="body">${esc(n.body || "")}</div></div>`).join("");
  const p = document.getElementById("casePanel");
  p.hidden = false;
  p.innerHTML = `
    <h3>Case ${esc(c.case_number || cn)} <span class="badge">${esc(c.state || "")}</span></h3>
    <div class="kv">
      <div class="k">Subject</div><div class="v">${esc(c.short_description || "")}</div>
      <div class="k">Order</div><div class="v">${esc(c.order_id || "")}</div>
      <div class="k">Priority</div><div class="v">${esc(c.priority || "")}</div>
    </div>
    ${c.description ? `<div class="section-title">Description</div><div class="note"><div class="body">${esc(c.description)}</div></div>` : ""}
    <div class="section-title">Case notes</div>${noteHtml || '<div class="muted small">No notes.</div>'}
    <div class="section-title">Activity timeline</div>${actHtml || '<div class="muted small">No activity.</div>'}
  `;
  p.scrollIntoView({ behavior: "smooth", block: "start" });
}

// ---------- Customer ----------
async function findCustomer(email) {
  email = (email || "").trim();
  if (!email) return;
  const res = await api("POST", "/customers/find-by-email", { email });
  const el = document.getElementById("custResult");
  if (!res.ok || !res.data) { el.textContent = "No customer found for " + email; return; }
  const c = res.data.customer || res.data;
  state.customer = c;
  el.innerHTML = `<b>${esc(c.name || c.full_name || "")}</b> (${esc(c.customer_id || c.id)})<br>
    ${esc(c.email || email)}<br>${esc(c.phone || "")}<br>${esc((c.address && (c.address.line1 || "")) || c.home_address || "")}`;
}

// ---------- Actions ----------
const ACTIONS = {
  refund: { title: "Process refund", fields: [["order_id", "Order ID"], ["amount", "Amount"], ["reason", "Reason"]],
    run: async v => state.activeCase
      ? api("POST", `/sn/cases/${encodeURIComponent(state.activeCase)}/actions/refund`, { order_id: v.order_id, total_amount: parseFloat(v.amount) || null, reason: v.reason })
      : api("POST", "/refunds", { order_id: v.order_id, amount: parseFloat(v.amount) || undefined, reason: v.reason }) },
  return: { title: "Create return", fields: [["order_id", "Order ID"], ["reason", "Reason"]],
    run: async v => state.activeCase
      ? api("POST", `/sn/cases/${encodeURIComponent(state.activeCase)}/actions/return`, { order_id: v.order_id })
      : api("POST", "/returns", { order_id: v.order_id, reason: v.reason }) },
  cancel: { title: "Cancel order", fields: [["order_id", "Order ID"], ["reason", "Reason"]],
    run: async v => api("POST", `/orders/${encodeURIComponent(v.order_id)}/cancel`, { reason: v.reason }) },
  credit: { title: "Grant store credit", fields: [["customer_id", "Customer ID"], ["amount", "Amount"], ["reason", "Reason"]],
    run: async v => api("POST", "/store-credits", { customer_id: v.customer_id, amount: parseFloat(v.amount) || 0, reason: v.reason }) },
  case: { title: "Create case", fields: [["order_id", "Order ID"], ["short_description", "Subject"], ["description", "Description"]],
    run: async v => api("POST", "/sn/cases", { order_id: v.order_id, short_description: v.short_description, description: v.description, category: "general", priority: "medium" }) },
  state: { title: "Set case state", fields: [["state", "State (new/in_progress/resolved/closed)"], ["resolution", "Resolution"]],
    run: async v => api("POST", `/sn/cases/${encodeURIComponent(state.activeCase || "")}/state`, { state: v.state, resolution: v.resolution }) },
};

function openActForm(key) {
  const a = ACTIONS[key]; if (!a) return;
  const o = state.order || {};
  const defaults = { order_id: o.order_id || "", customer_id: o.customer_id || "", amount: o.total_amount || "" };
  const fields = a.fields.map(([name, label]) =>
    `<div class="field"><label>${esc(label)}</label><input data-f="${name}" value="${esc(defaults[name] || "")}" /></div>`).join("");
  const f = document.getElementById("actForm");
  f.hidden = false;
  f.innerHTML = `<h2>${esc(a.title)}</h2>${fields}
    <div class="row"><button id="actRun" class="primary">Confirm</button><button id="actCancel">Cancel</button></div>`;
  document.getElementById("actCancel").onclick = () => { f.hidden = true; };
  document.getElementById("actRun").onclick = async () => {
    const v = {}; f.querySelectorAll("[data-f]").forEach(i => v[i.dataset.f] = i.value);
    try {
      const res = await a.run(v);
      if (res.ok && !(res.raw && res.raw.blocked)) {
        toast("✓ " + a.title + " succeeded.\n" + JSON.stringify(res.data).slice(0, 200), "ok");
      } else {
        const why = (res.raw && (res.raw.reasons || res.raw.detail)) || res.data || res.status;
        toast("✗ " + a.title + " failed: " + JSON.stringify(why).slice(0, 220), "err");
      }
    } catch (e) { toast("✗ error: " + e, "err"); }
    f.hidden = true;
  };
}

// ---------- wiring ----------
document.getElementById("orderBtn").onclick = () => openOrder(document.getElementById("orderInput").value);
document.getElementById("orderInput").addEventListener("keydown", e => { if (e.key === "Enter") openOrder(e.target.value); });
document.getElementById("custBtn").onclick = () => findCustomer(document.getElementById("custEmail").value);
document.getElementById("custEmail").addEventListener("keydown", e => { if (e.key === "Enter") findCustomer(e.target.value); });
document.querySelectorAll(".act").forEach(b => b.addEventListener("click", () => openActForm(b.dataset.act)));
