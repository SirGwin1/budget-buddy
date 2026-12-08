const CURRENCY = "USD"; // change to your currency code, e.g. "NGN"
const $ = (sel) => document.querySelector(sel);
const money = (n) => new Intl.NumberFormat(undefined, { style: "currency", currency: CURRENCY }).format(n);

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function filterQuery() {
  const params = new URLSearchParams();
  if ($("#f-category").value) params.set("category", $("#f-category").value);
  if ($("#f-month").value) params.set("month", $("#f-month").value);
  const text = params.toString();
  return text ? `?${text}` : "";
}

async function api(path, options) {
  const res = await fetch(path, options);
  if (res.status === 204) return null;
  const data = await res.json();
  if (!res.ok) {
    const detail = Array.isArray(data.detail) ? data.detail[0] : null;
    throw new Error(detail ? `${detail.loc.at(-1)}: ${detail.msg}` : data.detail || "Request failed");
  }
  return data;
}

async function loadCategories() {
  const categories = await api("/api/categories");
  for (const name of categories) {
    $("#category").append(new Option(name, name));
    $("#f-category").append(new Option(name, name));
  }
}

async function refresh() {
  const query = filterQuery();
  const [expenses, summary] = await Promise.all([api(`/api/expenses${query}`), api(`/api/summary${query}`)]);
  $("#export").href = `/api/export.csv${query}`;
  renderStats(summary);
  renderRows(expenses);
  renderBars(summary);
}

function renderStats(s) {
  const stats = $("#stats");
  stats.replaceChildren();
  const items = [
    ["Total spent", money(s.total)],
    ["Expenses", s.count],
    ["Average", money(s.average)],
    ["Most common", s.most_common_category || "none yet"],
  ];
  for (const [label, value] of items) {
    const col = el("div", undefined, "col-6 col-md-3");
    const card = el("div", undefined, "card h-100");
    const body = el("div", undefined, "card-body");
    body.append(el("div", label, "text-secondary small"), el("div", value, "fs-5 fw-semibold"));
    card.append(body);
    col.append(card);
    stats.append(col);
  }
}

function renderRows(expenses) {
  const rows = $("#rows");
  rows.replaceChildren();
  if (!expenses.length) {
    const tr = el("tr");
    const td = el("td", "No expenses match. Add one above.", "text-center text-secondary py-4");
    td.colSpan = 5;
    tr.append(td);
    rows.append(tr);
    return;
  }
  for (const e of expenses) {
    const tr = el("tr");
    const del = el("button", "Delete", "btn btn-sm btn-outline-danger");
    del.type = "button";
    del.addEventListener("click", async () => {
      await api(`/api/expenses/${e.id}`, { method: "DELETE" });
      refresh();
    });
    const last = el("td", undefined, "text-end");
    last.append(del);
    tr.append(el("td", e.spent_on), el("td", e.title), el("td", e.category), el("td", money(e.amount), "text-end"), last);
    rows.append(tr);
  }
}

function renderBars(s) {
  const bars = $("#bars");
  bars.replaceChildren();
  const entries = Object.entries(s.by_category);
  if (!entries.length) {
    bars.append(el("p", "Nothing to chart yet.", "text-secondary mb-0"));
    return;
  }
  for (const [name, value] of entries) {
    const pct = Math.round((value / s.total) * 100);
    const wrap = el("div", undefined, "mb-3");
    const head = el("div", undefined, "d-flex justify-content-between small");
    head.append(el("span", name), el("span", `${money(value)} (${pct}%)`));
    const track = el("div", undefined, "progress");
    track.setAttribute("role", "progressbar");
    track.setAttribute("aria-label", name);
    track.setAttribute("aria-valuenow", pct);
    const fill = el("div", undefined, "progress-bar");
    fill.style.width = `${pct}%`;
    track.append(fill);
    wrap.append(head, track);
    bars.append(wrap);
  }
}

$("#add-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#form-error").textContent = "";
  try {
    await api("/api/expenses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: $("#title").value,
        amount: Number($("#amount").value),
        category: $("#category").value,
        spent_on: $("#spent_on").value,
      }),
    });
    $("#title").value = "";
    $("#amount").value = "";
    $("#title").focus();
    refresh();
  } catch (err) {
    $("#form-error").textContent = err.message;
  }
});

$("#f-category").addEventListener("change", refresh);
$("#f-month").addEventListener("change", refresh);
$("#clear").addEventListener("click", () => {
  $("#f-category").value = "";
  $("#f-month").value = "";
  refresh();
});

(async () => {
  $("#spent_on").value = new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD in local time
  await loadCategories();
  refresh();
})();
