let page = 1;
const perPage = 10;
let editingId = null;
let modal;

document.addEventListener("DOMContentLoaded", () => {
  modal = new bootstrap.Modal(document.getElementById("crimeModal"));

  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.add("hidden"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab).classList.remove("hidden");
    });
  });

  document.getElementById("uploadForm").addEventListener("submit", uploadDataset);
  document.getElementById("newBtn").addEventListener("click", newRecord);
  document.getElementById("saveBtn").addEventListener("click", saveRecord);
  document.getElementById("prevBtn").addEventListener("click", () => { if (page > 1) { page--; loadCrimes(); }});
  document.getElementById("nextBtn").addEventListener("click", () => { page++; loadCrimes(); });
  document.getElementById("searchBtn").addEventListener("click", () => { page = 1; loadCrimes(); });

  loadCrimes();
});

async function loadCrimes() {
  const search = document.getElementById("searchBox").value.trim();
  const res = await fetch(`/api/crimes?page=${page}&per_page=${perPage}&search=${encodeURIComponent(search)}`);
  const data = await res.json();

  if (!res.ok) {
    message("crudMsg", data.error || "Unable to load records", "danger");
    return;
  }

  const body = document.getElementById("crimeBody");
  body.innerHTML = "";

  data.data.forEach(r => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.id}</td>
      <td>${esc(r.case_number)}</td>
      <td>${esc(r.date || "")}</td>
      <td>${esc(r.primary_type || "")}</td>
      <td>${r.arrest ? "Yes" : "No"}</td>
      <td>${r.domestic ? "Yes" : "No"}</td>
      <td>
        <button class="btn btn-sm btn-outline-primary me-1" onclick='editRecord(${JSON.stringify(r)})'>Edit</button>
        <button class="btn btn-sm btn-outline-danger" onclick='deleteRecord(${r.id})'>Delete</button>
      </td>`;
    body.appendChild(tr);
  });

  document.getElementById("pageInfo").textContent = `Page ${data.page} / ${data.pages} · ${data.total} records`;
  document.getElementById("prevBtn").disabled = data.page <= 1;
  document.getElementById("nextBtn").disabled = data.page >= data.pages;
}

async function uploadDataset(e) {
  e.preventDefault();
  const form = e.target;
  const fd = new FormData(form);

  const res = await fetch("/api/upload", {method:"POST", body:fd});
  const data = await res.json();

  if (!res.ok) {
    message("uploadMsg", data.error || "Upload failed", "danger");
    return;
  }

  message("uploadMsg",
    `Upload successful — ${data.rows_received} received, ${data.inserted} inserted, ${data.updated} updated.`,
    "success"
  );
  form.reset();
  page = 1;
  await loadCrimes();
}

function newRecord() {
  editingId = null;
  document.getElementById("modalTitle").textContent = "Create Crime Record";
  document.getElementById("crimeForm").reset();
  document.getElementById("formError").textContent = "";
  modal.show();
}

function editRecord(r) {
  editingId = r.id;
  document.getElementById("modalTitle").textContent = `Edit Crime #${r.id}`;

  ["case_number","date","primary_type","block","description","location_desc","iucr_code","beat_num","district_code","community_code"]
    .forEach(k => document.getElementById(k).value = r[k] ?? "");

  document.getElementById("arrest").checked = !!r.arrest;
  document.getElementById("domestic").checked = !!r.domestic;
  document.getElementById("formError").textContent = "";
  modal.show();
}

async function saveRecord() {
  const payload = {
    case_number: value("case_number"),
    date: value("date"),
    primary_type: value("primary_type"),
    block: value("block"),
    description: value("description"),
    location_desc: value("location_desc"),
    iucr_code: number("iucr_code"),
    beat_num: number("beat_num"),
    district_code: number("district_code"),
    community_code: number("community_code"),
    arrest: document.getElementById("arrest").checked,
    domestic: document.getElementById("domestic").checked
  };

  const url = editingId ? `/api/crimes/${editingId}` : "/api/crimes";
  const method = editingId ? "PUT" : "POST";

  const res = await fetch(url, {
    method,
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify(payload)
  });

  const data = await res.json();

  if (!res.ok) {
    document.getElementById("formError").textContent = data.error || "Save failed";
    return;
  }

  modal.hide();
  message("crudMsg", editingId ? "Record updated successfully." : "Record created successfully.", "success");
  loadCrimes();
}

async function deleteRecord(id) {
  if (!confirm(`Delete record ${id}?`)) return;

  const res = await fetch(`/api/crimes/${id}`, {method:"DELETE"});
  const data = await res.json();

  if (!res.ok) {
    message("crudMsg", data.error || "Delete failed", "danger");
    return;
  }

  message("crudMsg", "Record deleted successfully.", "success");
  loadCrimes();
}

function value(id) { return document.getElementById(id).value.trim(); }
function number(id) { const x = value(id); return x === "" ? null : Number(x); }

function message(id, text, type) {
  document.getElementById(id).innerHTML = `<div class="alert alert-${type}">${esc(text)}</div>`;
}

function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, c =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"})[c]
  );
}
