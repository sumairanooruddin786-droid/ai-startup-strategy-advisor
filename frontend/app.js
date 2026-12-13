const $ = id => document.getElementById(id);
const AGENTS = {validation: "Idea Validation", market: "Market Research", competition: "Competitor Analysis",
  business: "Business Model", finance: "Financial Planning", pitch: "Investor Pitch"};
const KEY = "ventureroom.sessions";
let session = null, busy = false;

const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
const save = () => {
  const all = [session, ...load().filter(s => s.id !== session.id)].slice(0, 8);
  try { localStorage.setItem(KEY, JSON.stringify(all)); } catch { $("status").textContent = "History could not be saved."; }
};
const el = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
const label = k => k.replace(/_/g, " ").replace(/^\w/, c => c.toUpperCase());

function table(rows) {
  const t = el("table"), head = t.insertRow();
  Object.keys(rows[0]).forEach(k => head.append(el("th", label(k))));
  rows.forEach(r => { const tr = t.insertRow(); Object.values(r).forEach(v => tr.append(el("td", v))); });
  return t;
}
function chart(rows) {
  const box = el("div", undefined, "chart");
  const max = Math.max(1, ...rows.flatMap(r => [r.revenue, r.expenses]));
  rows.forEach(r => {
    const col = el("div");
    col.title = `Month ${r.month}: revenue $${r.revenue}, expenses $${r.expenses}`;
    [r.revenue, r.expenses].forEach(v => { const bar = el("i"); bar.style.height = `${v / max * 100}%`; col.append(bar); });
    box.append(col);
  });
  return box;
}
function section(name, data) {
  const card = el("article");
  card.append(el("h3", AGENTS[name]));
  for (const [key, value] of Object.entries(data)) {
    card.append(el("h4", label(key)));
    if (key === "forecast") {
      const more = el("details");
      more.append(el("summary", "Show monthly table"), table(value));
      card.append(el("p", "24 months: violet is revenue, orange is expenses."), chart(value), more);
    } else if (Array.isArray(value) && typeof value[0] === "object") card.append(table(value));
    else if (Array.isArray(value)) { const ul = el("ul"); value.forEach(v => ul.append(el("li", v))); card.append(ul); }
    else card.append(el("p", value === null ? "Not reached" : value));
  }
  return card;
}

function render() {
  const results = session ? session.results : {};
  const next = Object.keys(AGENTS).find(n => !results[n]);
  $("intro").hidden = !!session;
  $("team").replaceChildren(...Object.entries(AGENTS).map(([name, title]) =>
    el("li", title, results[name] ? "done" : busy && name === next ? "active" : "")));
  $("report").replaceChildren(...Object.keys(AGENTS).filter(n => results[n]).map(n => section(n, results[n])));
  $("approval").hidden = !session || busy || next !== "pitch" || session.approved;
  $("retry").hidden = !session || busy || !next || (next === "pitch" && !session.approved);
  $("pdf").hidden = !session || !!next;
  $("new").disabled = busy;
  $("history").replaceChildren(...load().map(s => {
    const li = el("li"), b = el("button", s.idea.slice(0, 60));
    b.disabled = busy;
    b.onclick = () => { session = s; $("status").textContent = ""; render(); };
    li.append(b); return li;
  }));
}

async function api(path) {
  const res = await fetch(path, {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({idea: session.idea, results: session.results, approved: session.approved, notes: session.notes})});
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : "Request failed. Please try again.");
  }
  return res;
}

async function run() {
  busy = true;
  try {
    for (;;) {
      $("status").textContent = "An adviser is working…";
      render();
      const data = await (await api("/api/step")).json();
      session.results = data.results;
      save();
      if (!data.next) { $("status").textContent = "Your strategy is ready."; break; }
      if (data.awaiting_approval) { $("status").textContent = "Paused for your approval."; break; }
    }
  } catch (error) { $("status").textContent = error.message; }
  busy = false;
  render();
}

$("start").onclick = () => {
  const idea = $("idea").value.trim();
  if (idea.length < 20) { $("status").textContent = "Describe your idea in at least 20 characters."; return; }
  session = {id: Date.now(), idea, results: {}, approved: false, notes: ""};
  save(); run();
};
$("approve").onclick = () => { session.approved = true; session.notes = $("notes").value; save(); run(); };
$("retry").onclick = run;
$("new").onclick = () => { session = null; $("status").textContent = ""; $("notes").value = ""; render(); };
$("pdf").onclick = async () => {
  try {
    const link = el("a");
    link.href = URL.createObjectURL(await (await api("/api/pdf")).blob());
    link.download = "startup_strategy.pdf";
    link.click();
  } catch (error) { $("status").textContent = error.message; }
};
render();
