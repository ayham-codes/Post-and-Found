/* MarketMind single-page frontend (vanilla JS, no build step). */
const S = { token: localStorage.getItem("mm_token"), user: JSON.parse(localStorage.getItem("mm_user") || "null"),
            brands: [], brandId: Number(localStorage.getItem("mm_brand")) || null, view: "dashboard" };
const $ = (q, el = document) => el.querySelector(q);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const DAYS = ["", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const pct = (p) => `${Math.round(p * 100)}%`;
const lbl = (p) => (p >= 0.65 ? "High" : p >= 0.45 ? "Medium" : "Low");

async function api(path, opts = {}) {
  const res = await fetch(path, { ...opts, headers: { "Content-Type": "application/json",
    ...(S.token ? { Authorization: `Bearer ${S.token}` } : {}) }, body: opts.body ? JSON.stringify(opts.body) : undefined });
  if (res.status === 401 && S.token) { logout(); throw new Error("Session expired"); }
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(Array.isArray(data.detail) ? data.detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join("; ") : data.detail || res.statusText);
  return data;
}
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.remove("hidden"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.add("hidden"), 3200); }
function busy(btn, on) { btn.disabled = on; if (on) { btn._t = btn.innerHTML; btn.innerHTML = '<span class="spinner"></span> Working…'; } else btn.innerHTML = btn._t; }
const formData = (f) => Object.fromEntries(new FormData(f).entries());

/* ---------------- auth ---------------- */
let authMode = "login";
document.querySelectorAll("[data-auth]").forEach((b) => b.onclick = () => {
  authMode = b.dataset.auth; document.querySelectorAll("[data-auth]").forEach((x) => x.classList.toggle("active", x === b));
  $(".reg-only").classList.toggle("hidden", authMode !== "register"); $("#authBtn").textContent = authMode === "login" ? "Log in" : "Create account";
});
$("#authForm").onsubmit = async (e) => {
  e.preventDefault(); $("#authErr").textContent = "";
  try {
    const r = await api(`/api/auth/${authMode}`, { method: "POST", body: formData(e.target) });
    S.token = r.token; S.user = r.user; localStorage.setItem("mm_token", r.token); localStorage.setItem("mm_user", JSON.stringify(r.user)); boot();
  } catch (err) { $("#authErr").textContent = err.message; }
};
function logout() { api("/api/auth/logout", { method: "POST" }).catch(() => {}); localStorage.clear(); Object.assign(S, { token: null, user: null, brandId: null }); boot(); }
$("#logoutBtn").onclick = logout;

/* ---------------- shell ---------------- */
document.querySelectorAll("[data-view]").forEach((a) => a.onclick = () => go(a.dataset.view));
$("#brandSelect").onchange = (e) => { S.brandId = Number(e.target.value); localStorage.setItem("mm_brand", S.brandId); go(S.view); };
async function loadBrands() {
  S.brands = await api("/api/brands");
  if (!S.brands.find((b) => b.id === S.brandId)) S.brandId = S.brands[0]?.id || null;
  $("#brandSelect").innerHTML = S.brands.map((b) => `<option value="${b.id}" ${b.id === S.brandId ? "selected" : ""}>${esc(b.name)}</option>`).join("") || "<option>No brands yet</option>";
}
const brand = () => S.brands.find((b) => b.id === S.brandId);
function needBrand() { if (brand()) return false; $("#main").innerHTML = `<h1>Welcome 👋</h1><p class="sub">Start by creating your first brand profile.</p>`; views.brands(true); return true; }

async function boot() {
  const authed = !!S.token;
  $("#auth").classList.toggle("hidden", authed); $("#app").classList.toggle("hidden", !authed);
  if (!authed) return;
  $("#userName").textContent = S.user.full_name;
  document.querySelectorAll(".admin-only").forEach((el) => el.classList.toggle("hidden", S.user.role !== "admin"));
  await loadBrands(); go(S.user.role === "admin" && !S.brands.length ? "admin" : S.view);
}
function go(view) {
  S.view = view; document.querySelectorAll("[data-view]").forEach((a) => a.classList.toggle("active", a.dataset.view === view));
  views[view]().catch?.((e) => toast(e.message));
}

/* ---------------- views ---------------- */
const views = {};

views.dashboard = async () => {
  if (needBrand()) return;
  const d = await api(`/api/brands/${S.brandId}/dashboard`);
  const st = d.posts_by_status, max = Math.max(1, ...Object.values(st));
  $("#main").innerHTML = `<h1>${esc(brand().name)} — Dashboard</h1><p class="sub">${esc(brand().industry)} · ${esc(brand().location)}</p>
  <div class="grid g4">
    <div class="card"><div class="kpi">${Object.values(st).reduce((a, b) => a + b, 0)}</div><div class="kpi-label">Total posts</div></div>
    <div class="card"><div class="kpi">${d.kpis.total_reach.toLocaleString()}</div><div class="kpi-label">Reach (logged results)</div></div>
    <div class="card"><div class="kpi">${(d.kpis.avg_engagement_rate * 100).toFixed(2)}%</div><div class="kpi-label">Avg engagement rate</div></div>
    <div class="card"><div class="kpi" style="color:${d.flagged_posts ? "var(--warn)" : "var(--ok)"}">${d.flagged_posts}</div><div class="kpi-label">Posts needing review</div></div>
  </div>
  <div class="grid g2">
    <div class="card"><h2>Posts by status</h2><div class="bars">${Object.entries(st).map(([k, v]) => `<div class="bar"><span>${k}</span><div style="width:${(v / max) * 70}%"></div><b>${v}</b></div>`).join("") || '<p class="muted">No posts yet.</p>'}</div></div>
    <div class="card"><h2>Upcoming schedule</h2><table><tr><th>When</th><th>Format</th><th>Pillar</th><th>Prediction</th></tr>
      ${d.upcoming.map((u) => `<tr><td>${new Date(u.scheduled_at).toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })}</td><td>${u.post_type}</td><td>${u.objective}</td><td><span class="pill ${lbl(u.predicted_high_prob)}">${pct(u.predicted_high_prob)}</span></td></tr>`).join("") || '<tr><td colspan="4" class="muted">Nothing scheduled — try the Campaign Planner.</td></tr>'}</table></div>
  </div>
  <div class="card"><h2>Predicted vs. actual (logged results)</h2><table><tr><th>Post</th><th>Format</th><th>Predicted high-engagement chance</th><th>Reach</th><th>Interactions</th><th>Engagement rate</th></tr>
    ${d.results.map((r) => `<tr><td>#${r.id}</td><td>${r.post_type}</td><td>${pct(r.predicted_high_prob || 0)}</td><td>${r.reach}</td><td>${r.likes + r.comments + r.shares}</td><td>${(r.engagement_rate * 100).toFixed(2)}%</td></tr>`).join("") || '<tr><td colspan="6" class="muted">Log real results from the Content Library after publishing.</td></tr>'}</table></div>`;
};

views.studio = async () => {
  if (needBrand()) return;
  $("#main").innerHTML = `<h1>AI Content Studio</h1><p class="sub">Generate a bilingual post for <b>${esc(brand().name)}</b>. Every draft is checked by guardrails and must be approved by you.</p>
  <div class="grid g2"><form class="card" id="genForm">
    <div class="row"><label>Platform<select name="platform"><option>facebook</option><option>instagram</option><option>x</option><option>linkedin</option><option>tiktok</option></select></label>
    <label>Format<select name="post_type"><option>Photo</option><option>Video</option><option>Status</option><option>Link</option></select></label></div>
    <label>Objective<select name="objective"><option value="product">Product showcase</option><option value="promotion">Promotion / offer</option><option value="awareness">Brand awareness</option></select></label>
    <label>Topic / offer details<textarea name="topic" required placeholder="e.g. our new mango cheesecake, available this weekend only"></textarea></label>
    <label>Topic in Arabic (optional)<input class="rtl" name="topic_ar" placeholder="مثال: تشيز كيك المانجو الجديد"></label>
    <label>Extra instructions (optional)<input name="extra" placeholder="e.g. mention free delivery in Nasr City"></label>
    <button class="primary" id="genBtn">✨ Generate post</button></form>
    <div id="genOut" class="card"><p class="muted">Your generated post will appear here.</p></div></div>`;
  $("#genForm").onsubmit = async (e) => {
    e.preventDefault(); const btn = $("#genBtn"); busy(btn, true);
    try {
      const body = { ...formData(e.target), brand_id: S.brandId }; if (!body.extra) delete body.extra; if (!body.topic_ar) delete body.topic_ar;
      const r = await api("/api/content/generate", { method: "POST", body }); renderGenerated(r);
    } catch (err) { toast(err.message); } finally { busy(btn, false); }
  };
};
function renderGenerated({ content: c, rationale, best_slots }) {
  $("#genOut").innerHTML = `<h2>Draft #${c.id} <span class="pill">${c.generator === "claude" ? "AI (Claude)" : "Template (offline)"}</span></h2>
    ${c.guardrail_flags.map((f) => `<div class="flag ${f.severity}">⚠️ ${esc(f.message)}</div>`).join("")}
    <div class="small muted">English</div><div class="caption">${esc(c.caption_en)}</div>
    <div class="small muted">العربية</div><div class="caption rtl">${esc(c.caption_ar)}</div>
    <div class="tags">${c.hashtags.map((h) => `<span>${esc(h)}</span>`).join("")}</div>
    <p class="small"><b>Visual idea:</b> ${esc(c.image_prompt)}</p>${rationale ? `<p class="small muted"><b>Why:</b> ${esc(rationale)}</p>` : ""}
    <h2 style="margin-top:16px">Best times to publish</h2>
    <table>${best_slots.map((s) => `<tr><td>${s.weekday_name} ${String(s.hour).padStart(2, "0")}:00</td><td><span class="pill ${s.label}">${pct(s.probability_high)}</span></td></tr>`).join("")}</table>
    <div class="row" style="margin-top:14px"><button class="primary" onclick="approve(${c.id})">Approve</button><button onclick="go('library')">Edit in library</button></div>`;
}
window.approve = async (id) => { try { await api(`/api/contents/${id}`, { method: "PATCH", body: { status: "approved" } }); toast("Approved ✔"); } catch (e) { toast(e.message); } };

views.predictor = async () => {
  const now = new Date();
  $("#main").innerHTML = `<h1>Engagement Predictor</h1><p class="sub">Estimate the chance that a post achieves an above-median engagement rate, and get actionable tips.</p>
  <div class="grid g2"><form class="card" id="pForm">
    <div class="row"><label>Format<select name="post_type"><option>Photo</option><option>Video</option><option>Status</option><option>Link</option></select></label>
    <label>Objective<select name="objective"><option value="product">Product showcase</option><option value="promotion">Promotion / offer</option><option value="awareness">Brand awareness</option></select></label></div>
    <div class="row"><label>Month<input name="month" type="number" min="1" max="12" value="${now.getMonth() + 1}"></label>
    <label>Day<select name="weekday">${DAYS.slice(1).map((d, i) => `<option value="${i + 1}" ${i === now.getDay() ? "selected" : ""}>${d}</option>`).join("")}</select></label>
    <label>Hour<input name="hour" type="number" min="0" max="23" value="20"></label></div>
    <label><input type="checkbox" name="paid" style="width:auto"> Paid boost</label>
    <button class="primary">Predict</button></form><div class="card" id="pOut"><p class="muted">Prediction appears here.</p></div></div>
  <div class="notice">Model: gradient-boosted trees trained on 499 real brand posts (UCI Facebook Metrics dataset). Predictions are guidance, not guarantees.</div>`;
  $("#pForm").onsubmit = async (e) => {
    e.preventDefault(); const f = formData(e.target);
    const body = { post_type: f.post_type, objective: f.objective, month: +f.month, weekday: +f.weekday, hour: +f.hour, paid: !!f.paid };
    try {
      const r = await api("/api/predict", { method: "POST", body });
      $("#pOut").innerHTML = `<div class="big-prob">${pct(r.probability_high)}</div><span class="pill ${r.label}">${r.label} engagement expected</span>
      <div class="gauge" style="margin:14px 0"><div style="width:${pct(r.probability_high)}"></div></div><p>${esc(r.explanation)}</p>
      <h2>How to improve</h2>${r.tips.length ? `<ul>${r.tips.map((t) => `<li>${esc(t.change)} → <b>${pct(t.new_probability)}</b> (+${Math.round(t.uplift * 100)} pts)</li>`).join("")}</ul>` : '<p class="muted">This setup is already near the best option.</p>'}
      <p class="small muted">${esc(r.disclaimer)}</p>`;
    } catch (err) { toast(err.message); }
  };
};

views.planner = async () => {
  if (needBrand()) return;
  const start = new Date(Date.now() + 864e5).toISOString().slice(0, 10);
  $("#main").innerHTML = `<h1>Campaign Planner</h1><p class="sub">Build a complete multi-week content calendar with AI-written posts and predicted best slots.</p>
  <form class="card" id="cForm"><div class="row"><label>Campaign name<input name="name" required value="Ramadan Specials"></label>
    <label>Objective<select name="objective"><option value="promotion">Promotion / sales</option><option value="product">Product launch</option><option value="awareness">Brand awareness</option></select></label>
    <label>Focus product/service<input name="focus" required value="${esc(brand().industry)} offers"></label></div>
    <div class="row"><label>Start date<input type="date" name="start_date" value="${start}"></label><label>Weeks<input type="number" name="weeks" min="1" max="8" value="2"></label>
    <label>Posts / week<input type="number" name="posts_per_week" min="1" max="7" value="3"></label><label>Boost budget (EGP)<input type="number" name="budget_egp" min="0" value="1000"></label>
    <label>Platform<select name="platform"><option>facebook</option><option>instagram</option></select></label></div>
    <button class="primary" id="cBtn">🗓️ Generate campaign</button></form><div id="cOut"></div>`;
  $("#cForm").onsubmit = async (e) => {
    e.preventDefault(); const f = formData(e.target), btn = $("#cBtn"); busy(btn, true);
    try {
      const r = await api("/api/campaigns", { method: "POST", body: { ...f, brand_id: S.brandId, weeks: +f.weeks, posts_per_week: +f.posts_per_week, budget_egp: +f.budget_egp } });
      $("#cOut").innerHTML = `<div class="grid g4"><div class="card"><div class="kpi">${r.summary.total_posts}</div><div class="kpi-label">Posts planned</div></div>
      <div class="card"><div class="kpi">${r.summary.boosted_posts}</div><div class="kpi-label">Boosted (${r.summary.boost_budget_per_post_egp} EGP each)</div></div>
      <div class="card"><div class="kpi">${pct(r.summary.avg_probability_high)}</div><div class="kpi-label">Avg predicted high-engagement</div></div>
      <div class="card"><div class="kpi-label">Content mix</div>${Object.entries(r.summary.content_mix).map(([k, v]) => `<div>${k}: <b>${v}</b></div>`).join("")}</div></div>
      <div class="card"><h2>Content calendar</h2><table><tr><th>When</th><th>Format</th><th>Pillar</th><th>Caption (EN / AR)</th><th>Pred.</th><th>Boost</th></tr>
      ${r.posts.map((p) => `<tr><td>${new Date(p.datetime).toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })}</td><td>${p.post_type}</td><td>${p.objective}</td>
        <td>${esc(p.caption_en)}<div class="rtl small muted">${esc(p.caption_ar)}</div>${p.guardrail_flags.length ? `<span class="pill Low">${p.guardrail_flags.length} flag(s)</span>` : ""}</td>
        <td><span class="pill ${lbl(p.probability_high)}">${pct(p.probability_high)}</span></td><td>${p.boost_budget_egp ? p.boost_budget_egp + " EGP" : "—"}</td></tr>`).join("")}</table>
      <p class="small muted">All posts were saved as drafts in the Content Library for your review.</p></div>`;
      toast("Campaign created ✔");
    } catch (err) { toast(err.message); } finally { busy(btn, false); }
  };
};

views.library = async () => {
  if (needBrand()) return;
  const items = await api(`/api/brands/${S.brandId}/contents`);
  $("#main").innerHTML = `<h1>Content Library</h1><p class="sub">Review, edit, approve, schedule and log real results. Nothing is published without your approval.</p>
  <div class="card"><table><tr><th>#</th><th>Content</th><th>Status</th><th>Schedule</th><th>Pred.</th><th></th></tr>
  ${items.map((c) => `<tr><td>${c.id}<div class="small muted">${c.generator}</div></td>
    <td><b>${c.post_type} · ${c.objective} · ${c.platform}</b><div>${esc(c.caption_en).slice(0, 140)}…</div><div class="rtl small muted">${esc(c.caption_ar).slice(0, 120)}…</div>
      ${c.guardrail_flags.map((f) => `<div class="flag ${f.severity}">⚠️ ${esc(f.message)}</div>`).join("")}</td>
    <td><span class="pill ${c.status}">${c.status}</span></td><td class="small">${c.scheduled_at ? new Date(c.scheduled_at).toLocaleString() : "—"}${c.paid ? "<br>💰 boosted" : ""}</td>
    <td>${c.predicted_high_prob != null ? `<span class="pill ${lbl(c.predicted_high_prob)}">${pct(c.predicted_high_prob)}</span>` : "—"}</td>
    <td><button class="link" onclick="editContent(${c.id})">Edit</button><br><button class="link" onclick="setStatus(${c.id},'approved')">Approve</button><br>
      <button class="link" onclick="logResults(${c.id})">Log results</button><br><button class="link danger" onclick="delContent(${c.id})">Delete</button></td></tr>`).join("") || '<tr><td colspan="6" class="muted">No content yet.</td></tr>'}</table></div><div id="editBox"></div>`;
  window._items = items;
};
window.setStatus = async (id, status) => { try { await api(`/api/contents/${id}`, { method: "PATCH", body: { status } }); toast(`Marked ${status}`); views.library(); } catch (e) { toast(e.message); } };
window.delContent = async (id) => { if (!confirm("Delete this post?")) return; await api(`/api/contents/${id}`, { method: "DELETE" }); views.library(); };
window.editContent = (id) => {
  const c = window._items.find((x) => x.id === id);
  $("#editBox").innerHTML = `<form class="card" id="eForm"><h2>Edit post #${id}</h2><label>English caption<textarea name="caption_en">${esc(c.caption_en)}</textarea></label>
  <label>Arabic caption<textarea class="rtl" name="caption_ar">${esc(c.caption_ar)}</textarea></label><label>Hashtags (space separated)<input name="hashtags" value="${esc(c.hashtags.join(" "))}"></label>
  <div class="row"><label>Schedule at<input type="datetime-local" name="scheduled_at" value="${(c.scheduled_at || "").slice(0, 16)}"></label><label><input type="checkbox" name="paid" style="width:auto" ${c.paid ? "checked" : ""}> Paid boost</label></div>
  <button class="primary">Save (re-runs guardrails & prediction)</button></form>`;
  $("#editBox").scrollIntoView({ behavior: "smooth" });
  $("#eForm").onsubmit = async (e) => {
    e.preventDefault(); const f = formData(e.target);
    const body = { caption_en: f.caption_en, caption_ar: f.caption_ar, hashtags: f.hashtags.split(/\s+/).filter(Boolean), paid: !!f.paid };
    if (f.scheduled_at) body.scheduled_at = f.scheduled_at + ":00";
    try { await api(`/api/contents/${id}`, { method: "PATCH", body }); toast("Saved ✔"); views.library(); } catch (err) { toast(err.message); }
  };
};
window.logResults = (id) => {
  $("#editBox").innerHTML = `<form class="card" id="rForm"><h2>Log real results for post #${id}</h2><div class="row">
  ${["reach", "likes", "comments", "shares"].map((k) => `<label>${k}<input type="number" min="0" name="${k}" value="0"></label>`).join("")}</div><button class="primary">Save results</button></form>`;
  $("#editBox").scrollIntoView({ behavior: "smooth" });
  $("#rForm").onsubmit = async (e) => {
    e.preventDefault(); const f = formData(e.target);
    await api(`/api/contents/${id}/performance`, { method: "POST", body: Object.fromEntries(Object.entries(f).map(([k, v]) => [k, +v])) });
    toast("Results saved ✔"); views.library();
  };
};

views.brands = async (embedded = false) => {
  const html = `<div class="card"><h2>Create a brand profile</h2><form id="bForm">
    <div class="row"><label>Business name<input name="name" required></label><label>Industry<input name="industry" required placeholder="Bakery, clinic, fashion…"></label><label>City<input name="location" value="Cairo, Egypt"></label></div>
    <label>Description<textarea name="description" required minlength="10" placeholder="What do you sell? What makes you different?"></textarea></label>
    <div class="row"><label>Target audience<input name="target_audience" required placeholder="Young families in Nasr City"></label><label>Tone of voice<input name="tone" required value="Friendly, warm, family-oriented"></label></div>
    <div class="row"><label>Languages<select name="languages"><option value="ar,en">Arabic + English</option><option value="ar">Arabic only</option><option value="en">English only</option></select></label>
    <label>Monthly marketing budget (EGP)<input type="number" name="monthly_budget_egp" min="0" value="3000"></label></div><button class="primary">Save brand</button></form></div>`;
  if (embedded) { $("#main").insertAdjacentHTML("beforeend", html); }
  else {
    $("#main").innerHTML = `<h1>Brand Profiles</h1><p class="sub">The AI uses these details to write in your voice.</p>
    <div class="card"><table><tr><th>Name</th><th>Industry</th><th>Audience</th><th>Tone</th><th></th></tr>${S.brands.map((b) => `<tr><td><b>${esc(b.name)}</b></td><td>${esc(b.industry)}</td><td>${esc(b.target_audience)}</td><td>${esc(b.tone)}</td><td><button class="link danger" onclick="delBrand(${b.id})">Delete</button></td></tr>`).join("") || '<tr><td colspan="5" class="muted">No brands yet.</td></tr>'}</table></div>${html}`;
  }
  $("#bForm").onsubmit = async (e) => {
    e.preventDefault(); const f = formData(e.target); f.monthly_budget_egp = +f.monthly_budget_egp;
    try { const b = await api("/api/brands", { method: "POST", body: f }); S.brandId = b.id; localStorage.setItem("mm_brand", b.id); await loadBrands(); toast("Brand saved ✔"); go("studio"); } catch (err) { toast(err.message); }
  };
};
window.delBrand = async (id) => { if (!confirm("Delete brand and all its content?")) return; await api(`/api/brands/${id}`, { method: "DELETE" }); await loadBrands(); views.brands(); };

views.admin = async () => {
  const [st, users, audit, model] = await Promise.all([api("/api/admin/stats"), api("/api/admin/users"), api("/api/admin/audit?limit=15"), api("/api/admin/model")]);
  $("#main").innerHTML = `<h1>Admin Panel</h1><p class="sub">Platform health, users, AI model card and audit trail.</p>
  <div class="grid g4">${Object.entries(st).map(([k, v]) => `<div class="card"><div class="kpi">${v}</div><div class="kpi-label">${k.replace(/_/g, " ")}</div></div>`).join("")}</div>
  <div class="grid g2"><div class="card"><h2>Users</h2><table><tr><th>User</th><th>Role</th><th>Brands</th><th>Status</th></tr>${users.map((u) => `<tr><td>${esc(u.full_name)}<div class="small muted">${esc(u.email)}</div></td><td>${u.role}</td><td>${u.brands}</td>
    <td>${u.id === S.user.id ? "you" : `<button class="link ${u.is_active ? "danger" : ""}" onclick="toggleUser(${u.id},${!u.is_active})">${u.is_active ? "Disable" : "Enable"}</button>`}</td></tr>`).join("")}</table></div>
  <div class="card"><h2>AI model card</h2><table><tr><td>Model</td><td><b>${model.model_name}</b></td></tr><tr><td>Target</td><td>${esc(model.target)}</td></tr><tr><td>Training rows</td><td>${model.trained_rows}</td></tr>
    <tr><td>Test ROC-AUC</td><td>${model.test_metrics.roc_auc.toFixed(3)}</td></tr><tr><td>Test F1</td><td>${model.test_metrics.f1.toFixed(3)}</td></tr><tr><td>Dataset</td><td>${esc(model.dataset)}</td></tr></table></div></div>
  <div class="card"><h2>Recent audit log</h2><table><tr><th>Time (UTC)</th><th>User</th><th>Action</th><th>Detail</th></tr>${audit.map((a) => `<tr><td class="small">${a.created_at}</td><td>${a.user_id ?? "—"}</td><td>${a.action}</td><td class="small">${esc(a.detail)}</td></tr>`).join("")}</table></div>`;
};
window.toggleUser = async (id, active) => { await api(`/api/admin/users/${id}`, { method: "PATCH", body: { is_active: active } }); views.admin(); };

boot();
