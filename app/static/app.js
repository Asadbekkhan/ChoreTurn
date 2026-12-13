let householdId = null;
let state = null;

const setupCard = document.getElementById("setup-card");
const dashboard = document.getElementById("dashboard");
const setupForm = document.getElementById("setup-form");
const setupError = document.getElementById("setup-error");

function lines(value) {
  return value.split("\n").map(x => x.trim()).filter(Boolean);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: {"Content-Type": "application/json"},
    ...options
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }

  return data;
}

setupForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  setupError.classList.add("hidden");

  const payload = {
    name: document.getElementById("household-name").value.trim(),
    members: lines(document.getElementById("members").value),
    chores: lines(document.getElementById("chores").value)
  };

  try {
    state = await api("/api/households", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    householdId = state.id;
    saveHouseholdId(householdId);
    setupCard.classList.add("hidden");
    dashboard.classList.remove("hidden");
    render();
  } catch (error) {
    setupError.textContent = error.message;
    setupError.classList.remove("hidden");
  }
});

document.getElementById("rotate-button").addEventListener("click", async () => {
  try {
    state = await api(`/api/households/${householdId}/rotate`, {
      method: "POST"
    });
    render();
  } catch (error) {
    alert(error.message);
  }
});

async function completeAssignment(id) {
  try {
    await api(`/api/assignments/${id}/complete`, { method: "POST" });
    state = await api(`/api/households/${householdId}`);
    render();
  } catch (error) {
    alert(error.message);
  }
}

function render() {
  document.getElementById("household-title").textContent = state.name;
  document.getElementById("week-label").textContent =
    `Week ${state.current_week + 1}`;

  document.getElementById("member-check").textContent =
    `Members: ${state.members.length}`;

  document.getElementById("chore-check").textContent =
    `Chores: ${state.chores.length}`;

  document.getElementById("week-check").textContent =
    `Current week: ${state.current_week + 1}`;

  const grid = document.getElementById("assignment-grid");
  grid.innerHTML = "";

  let incomplete = 0;

  state.assignments.forEach(assignment => {
    const article = document.createElement("article");
    article.className = `assignment ${assignment.completed ? "completed" : ""}`;

    if (!assignment.completed) incomplete++;

    article.innerHTML = `
      <div class="member">${escapeHtml(assignment.member)}</div>
      <div class="chore">${escapeHtml(assignment.chore)}</div>
      <div class="status">
        ${assignment.completed ? "✓ Completed" : "Not completed"}
      </div>
      ${
        assignment.completed
          ? ""
          : `<button style="margin-top:16px" onclick="completeAssignment(${assignment.id})">
               Mark as Done
             </button>`
      }
    `;

    grid.appendChild(article);
  });

  const reminder = document.getElementById("reminder");
  reminder.textContent = incomplete > 0
    ? `🔔 Reminder: ${incomplete} current chore assignment${incomplete === 1 ? "" : "s"} still need completion.`
    : "✓ All current chores are completed.";
  reminder.classList.remove("hidden");
}

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

// Keep the dashboard after a page refresh: remember the household ID in this browser
// and reload its state from the API on startup.
const STORAGE_KEY = "choreturn.householdId";

function saveHouseholdId(id) {
  try { localStorage.setItem(STORAGE_KEY, String(id)); } catch (e) { /* storage unavailable */ }
}

function loadHouseholdId() {
  try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
}

async function restoreHousehold() {
  const savedId = loadHouseholdId();
  if (!savedId) return;
  try {
    state = await api(`/api/households/${savedId}`);
    householdId = state.id;
    setupCard.classList.add("hidden");
    dashboard.classList.remove("hidden");
    render();
  } catch (error) {
    // Household no longer exists (e.g. database was reset): show the setup form.
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) { /* ignore */ }
  }
}

restoreHousehold();
