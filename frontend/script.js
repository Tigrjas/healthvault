// ─────────────────────────────────────────────
//  HELPERS
// ─────────────────────────────────────────────

function calcAge(dob) {
  if (!dob) return "—";
  const birth = new Date(dob);
  const today = new Date();
  let age = today.getFullYear() - birth.getFullYear();
  const notYetThisYear =
    today.getMonth() < birth.getMonth() ||
    (today.getMonth() === birth.getMonth() && today.getDate() < birth.getDate());
  if (notYetThisYear) age--;
  return age;
}

function badgeClass(status) {
  const map = {
    Active:     "badge-green",
    Managed:    "badge-green",
    Supplement: "badge-blue",
    Chronic:    "badge-yellow",
    Resolved:   "badge-green",
    Cancelled:  "badge-red",
  };
  return map[status] || "badge-blue";
}

function formatDate(str) {
  if (!str) return "—";
  const [y, m, d] = str.split("-");
  const months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  return `${months[parseInt(m) - 1]} ${parseInt(d)}, ${y}`;
}


// ─────────────────────────────────────────────
//  RENDER FUNCTIONS
// ─────────────────────────────────────────────

function renderProfile(p) {
  document.getElementById("avatar").textContent       = p.name ? p.name[0].toUpperCase() : "?";
  document.getElementById("profile-name").textContent = p.name || "—";
  document.getElementById("meta-age").textContent     = calcAge(p.dob);
  document.getElementById("meta-blood").textContent   = p.bloodType || "—";
  document.getElementById("meta-insurance").textContent = p.insurance || "—";
  document.getElementById("meta-emergency").textContent =
    p.ecName && p.ecPhone ? `${p.ecName} · ${p.ecPhone}` : p.ecName || "—";
}

function renderStats(conditions, medications, appointments) {
  document.getElementById("stat-conditions").textContent   = conditions.length;
  document.getElementById("stat-medications").textContent  = medications.length;
  document.getElementById("stat-appointments").textContent = appointments.length;
}

function renderAppointments(appointments) {
  const el = document.getElementById("appointments-list");
  if (appointments.length === 0) {
    el.innerHTML = `<p class="empty">No appointments added yet.</p>`;
    return;
  }
  el.innerHTML = appointments.map((a) => `
    <div class="row">
      <div>
        <div class="name">${a.title}</div>
        <div class="detail">${a.doctor || ""} ${a.specialty ? "· " + a.specialty : ""}</div>
      </div>
      <div style="display:flex; align-items:center; gap:16px;">
        <div style="text-align:right">
          <div style="font-size:13px; color:#3b82f6; font-weight:500;">${formatDate(a.date)}</div>
          <div class="detail">${a.time || ""}</div>
        </div>
        <button class="btn-icon" onclick="deleteItem('appointments', ${a.id})">✕</button>
      </div>
    </div>`).join("");
}

function renderConditions(conditions) {
  const el = document.getElementById("conditions-list");
  if (conditions.length === 0) {
    el.innerHTML = `<p class="empty">No conditions added yet.</p>`;
    return;
  }
  el.innerHTML = conditions.map((c) => `
    <div class="row">
      <div>
        <div class="name">${c.name}</div>
        <div class="detail">Diagnosed ${c.diagnosed || "—"}</div>
      </div>
      <div style="display:flex; align-items:center; gap:10px;">
        <span class="badge ${badgeClass(c.status)}">${c.status}</span>
        <button class="btn-icon" onclick="deleteItem('conditions', ${c.id})">✕</button>
      </div>
    </div>`).join("");
}

function renderMedications(medications) {
  const el = document.getElementById("medications-list");
  if (medications.length === 0) {
    el.innerHTML = `<p class="empty">No medications added yet.</p>`;
    return;
  }
  el.innerHTML = medications.map((m) => `
    <div class="row">
      <div>
        <div class="name">${m.name}</div>
        <div class="detail">${m.detail || ""}</div>
      </div>
      <div style="display:flex; align-items:center; gap:10px;">
        <span class="badge ${badgeClass(m.status)}">${m.status}</span>
        <button class="btn-icon" onclick="deleteItem('medications', ${m.id})">✕</button>
      </div>
    </div>`).join("");
}


// ─────────────────────────────────────────────
//  LOAD ALL DATA FROM SERVER
//  Called on page load and after every change.
// ─────────────────────────────────────────────

async function loadAll() {
  // Fire all 4 requests at the same time instead of one after another
  const [profile, appointments, conditions, medications] = await Promise.all([
    api.get("/profile"),
    api.get("/appointments"),
    api.get("/conditions"),
    api.get("/medications"),
  ]);

  renderProfile(profile);
  renderStats(conditions, medications, appointments);
  renderAppointments(appointments);
  renderConditions(conditions);
  renderMedications(medications);
}


// ─────────────────────────────────────────────
//  DELETE
// ─────────────────────────────────────────────

async function deleteItem(section, id) {
  await api.delete(`/${section}/${id}`);
  loadAll();  // reload everything from server
}


// ─────────────────────────────────────────────
//  MODAL
// ─────────────────────────────────────────────

function openModal(html) {
  document.getElementById("modal-body").innerHTML = html;
  document.getElementById("modal-overlay").style.display = "flex";
}

function closeModal() {
  document.getElementById("modal-overlay").style.display = "none";
}

document.getElementById("modal-overlay").addEventListener("click", function(e) {
  if (e.target === this) closeModal();
});


// ─────────────────────────────────────────────
//  EDIT PROFILE
// ─────────────────────────────────────────────

async function openEditProfile() {
  // Fetch the latest profile data to pre-fill the form
  const p = await api.get("/profile");

  openModal(`
    <h2 class="modal-title">Edit Profile</h2>
    <div class="form-field">
      <label>Full Name</label>
      <input id="f-name" value="${p.name || ""}" />
    </div>
    <div class="form-field">
      <label>Date of Birth</label>
      <input id="f-dob" type="date" value="${p.dob || ""}" />
    </div>
    <div class="form-row">
      <div class="form-field">
        <label>Blood Type</label>
        <select id="f-blood">
          ${["—","A+","A-","B+","B-","AB+","AB-","O+","O-"]
            .map((t) => `<option ${p.bloodType === t ? "selected" : ""}>${t}</option>`)
            .join("")}
        </select>
      </div>
      <div class="form-field">
        <label>Insurance</label>
        <input id="f-insurance" value="${p.insurance || ""}" />
      </div>
    </div>
    <div class="form-row">
      <div class="form-field">
        <label>Emergency Contact</label>
        <input id="f-ec-name" value="${p.ecName || ""}" />
      </div>
      <div class="form-field">
        <label>Emergency Phone</label>
        <input id="f-ec-phone" value="${p.ecPhone || ""}" />
      </div>
    </div>
    <div class="form-actions">
      <button class="btn-cancel" onclick="closeModal()">Cancel</button>
      <button class="btn-save" onclick="saveProfile()">Save</button>
    </div>
  `);
}

async function saveProfile() {
  await api.put("/profile", {
    name:      document.getElementById("f-name").value,
    dob:       document.getElementById("f-dob").value,
    bloodType: document.getElementById("f-blood").value,
    insurance: document.getElementById("f-insurance").value,
    ecName:    document.getElementById("f-ec-name").value,
    ecPhone:   document.getElementById("f-ec-phone").value,
  });
  closeModal();
  loadAll();
}


// ─────────────────────────────────────────────
//  ADD APPOINTMENT
// ─────────────────────────────────────────────

function openAddAppointment() {
  openModal(`
    <h2 class="modal-title">Add Appointment</h2>
    <div class="form-field">
      <label>Title</label>
      <input id="f-title" placeholder="e.g. Annual Physical" />
    </div>
    <div class="form-row">
      <div class="form-field">
        <label>Doctor</label>
        <input id="f-doctor" placeholder="e.g. Dr. Patel" />
      </div>
      <div class="form-field">
        <label>Specialty</label>
        <input id="f-specialty" placeholder="e.g. General Practice" />
      </div>
    </div>
    <div class="form-row">
      <div class="form-field">
        <label>Date</label>
        <input id="f-date" type="date" />
      </div>
      <div class="form-field">
        <label>Time</label>
        <input id="f-time" placeholder="e.g. 10:00 AM" />
      </div>
    </div>
    <div class="form-actions">
      <button class="btn-cancel" onclick="closeModal()">Cancel</button>
      <button class="btn-save" onclick="saveAppointment()">Add</button>
    </div>
  `);
}

async function saveAppointment() {
  const title = document.getElementById("f-title").value.trim();
  if (!title) { alert("Title is required."); return; }
  await api.post("/appointments", {
    title,
    doctor:    document.getElementById("f-doctor").value.trim(),
    specialty: document.getElementById("f-specialty").value.trim(),
    date:      document.getElementById("f-date").value,
    time:      document.getElementById("f-time").value.trim(),
  });
  closeModal();
  loadAll();
}


// ─────────────────────────────────────────────
//  ADD CONDITION
// ─────────────────────────────────────────────

function openAddCondition() {
  openModal(`
    <h2 class="modal-title">Add Condition</h2>
    <div class="form-field">
      <label>Condition Name</label>
      <input id="f-name" placeholder="e.g. Hypertension" />
    </div>
    <div class="form-row">
      <div class="form-field">
        <label>Diagnosed</label>
        <input id="f-diagnosed" placeholder="e.g. Jan 2022" />
      </div>
      <div class="form-field">
        <label>Status</label>
        <select id="f-status">
          <option>Active</option>
          <option>Chronic</option>
          <option>Managed</option>
          <option>Resolved</option>
        </select>
      </div>
    </div>
    <div class="form-actions">
      <button class="btn-cancel" onclick="closeModal()">Cancel</button>
      <button class="btn-save" onclick="saveCondition()">Add</button>
    </div>
  `);
}

async function saveCondition() {
  const name = document.getElementById("f-name").value.trim();
  if (!name) { alert("Name is required."); return; }
  await api.post("/conditions", {
    name,
    diagnosed: document.getElementById("f-diagnosed").value.trim(),
    status:    document.getElementById("f-status").value,
  });
  closeModal();
  loadAll();
}


// ─────────────────────────────────────────────
//  ADD MEDICATION
// ─────────────────────────────────────────────

function openAddMedication() {
  openModal(`
    <h2 class="modal-title">Add Medication</h2>
    <div class="form-field">
      <label>Medication Name</label>
      <input id="f-name" placeholder="e.g. Lisinopril" />
    </div>
    <div class="form-field">
      <label>Details</label>
      <input id="f-detail" placeholder="e.g. 10mg · Once daily · Dr. Patel" />
    </div>
    <div class="form-field">
      <label>Status</label>
      <select id="f-status">
        <option>Active</option>
        <option>Supplement</option>
        <option>Discontinued</option>
      </select>
    </div>
    <div class="form-actions">
      <button class="btn-cancel" onclick="closeModal()">Cancel</button>
      <button class="btn-save" onclick="saveMedication()">Add</button>
    </div>
  `);
}

async function saveMedication() {
  const name = document.getElementById("f-name").value.trim();
  if (!name) { alert("Name is required."); return; }
  await api.post("/medications", {
    name,
    detail: document.getElementById("f-detail").value.trim(),
    status: document.getElementById("f-status").value,
  });
  closeModal();
  loadAll();
}


// ─────────────────────────────────────────────
//  INIT
// ─────────────────────────────────────────────
loadAll();
