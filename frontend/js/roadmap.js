requireAuth();

let allMilestones = [];
let currentFilter = "all";

const TYPE_ICONS = { learn: "📚", build: "🔨", practice: "🎯", apply: "🚀" };
const TYPE_LABELS = { learn: "Learn", build: "Build", practice: "Practice", apply: "Apply" };

async function loadRoadmap() {
  try {
    const data = await getRoadmap();

    if (!data.roadmap) {
      document.getElementById("loading").classList.add("hidden");
      document.getElementById("no-roadmap").classList.remove("hidden");
      return;
    }

    allMilestones = data.milestones || [];

    document.getElementById("loading").classList.add("hidden");
    document.getElementById("roadmap-content").classList.remove("hidden");

    // Header
    document.getElementById("roadmap-title").textContent = data.roadmap.title || "Your Roadmap";
    document.getElementById("roadmap-desc").textContent = data.roadmap.description || "";
    document.getElementById("rm-progress-fill").style.width = `${data.roadmap.progress_percent}%`;
    document.getElementById("rm-completed").textContent =
      `${data.roadmap.completed_milestones} of ${data.roadmap.total_milestones} completed`;
    document.getElementById("rm-pct").textContent = `${data.roadmap.progress_percent}%`;

    // Load XP badge
    loadXPBadge();

    renderMilestones("all");

  } catch(e) {
    document.getElementById("loading").innerHTML = `
      <div style="text-align:center;padding:80px">
        <div style="font-size:2rem">⚠️</div>
        <p>Failed to load roadmap: ${e.message}</p>
        <button class="btn btn-primary mt-16" onclick="location.reload()">Retry</button>
      </div>`;
  }
}

async function loadXPBadge() {
  try {
    const xp = await getXPSummary();
    document.getElementById("xp-badge").textContent = `✨ ${xp.total_xp} XP`;
  } catch(e) {}
}

function filterMilestones(type, el) {
  currentFilter = type;
  document.querySelectorAll(".filter-tab").forEach(t => t.classList.remove("active"));
  el.classList.add("active");
  renderMilestones(type);
}

function renderMilestones(filter) {
  let filtered = allMilestones;
  if (filter === "pending") filtered = allMilestones.filter(m => !m.completed);
  else if (filter !== "all") filtered = allMilestones.filter(m => m.type === filter);

  if (filtered.length === 0) {
    document.getElementById("milestones-container").innerHTML = `
      <div style="text-align:center;padding:48px;color:var(--text-muted)">
        <div style="font-size:2rem;margin-bottom:8px">🎉</div>
        <p>No milestones in this category</p>
      </div>`;
    return;
  }

  // Group by week
  const byWeek = {};
  filtered.forEach(m => {
    const w = m.week_number || 1;
    if (!byWeek[w]) byWeek[w] = [];
    byWeek[w].push(m);
  });

  const container = document.getElementById("milestones-container");
  container.innerHTML = Object.keys(byWeek).sort((a, b) => a - b).map(week => `
    <div class="week-section">
      <div class="week-label">Week ${week}</div>
      ${byWeek[week].map(m => renderMilestoneCard(m)).join("")}
    </div>
  `).join("");
}

function renderMilestoneCard(m) {
  const typeClass = `type-${m.type || "learn"}`;
  const typeLabel = TYPE_LABELS[m.type] || "Learn";
  const typeIcon  = TYPE_ICONS[m.type] || "📚";
  const isCompleted = m.completed;

  return `
    <div class="milestone-card ${isCompleted ? "completed" : ""}"
      id="milestone-${m.id}"
      onclick="toggleMilestone(${m.id}, ${isCompleted})">
      <div class="milestone-check">${isCompleted ? "✓" : ""}</div>
      <div class="milestone-body">
        <div class="milestone-title">${m.title}</div>
        ${m.description ? `<div class="milestone-desc">${m.description}</div>` : ""}
        <div class="milestone-meta">
          <span class="type-badge ${typeClass}">${typeIcon} ${typeLabel}</span>
          <span class="xp-pill">+${m.xp_reward} XP</span>
          ${isCompleted ? `<span style="font-size:0.78rem;color:var(--success);font-weight:600">✓ Completed</span>` : ""}
        </div>
      </div>
    </div>
  `;
}

async function toggleMilestone(id, isCompleted) {
  const card = document.getElementById(`milestone-${id}`);
  const milestone = allMilestones.find(m => m.id === id);
  if (!milestone) return;

  try {
    if (isCompleted) {
      await uncompleteMilestone(id);
      milestone.completed = false;
      showToast(`Milestone unmarked ↩️`);
    } else {
      const result = await completeMilestone(id);
      milestone.completed = true;
      showToast(`+${result.xp_earned} XP earned! 🎉`);
    }
    renderMilestones(currentFilter);
    refreshProgress();
  } catch(e) {
    showToast(`Error: ${e.message}`, true);
  }
}

async function refreshProgress() {
  try {
    const data = await getRoadmap();
    if (data.roadmap) {
      document.getElementById("rm-progress-fill").style.width = `${data.roadmap.progress_percent}%`;
      document.getElementById("rm-completed").textContent =
        `${data.roadmap.completed_milestones} of ${data.roadmap.total_milestones} completed`;
      document.getElementById("rm-pct").textContent = `${data.roadmap.progress_percent}%`;
    }
    loadXPBadge();
  } catch(e) {}
}

function showToast(msg, isError = false) {
  const toast = document.getElementById("complete-toast");
  toast.textContent = msg;
  toast.style.background = isError ? "var(--danger)" : "var(--success)";
  toast.style.opacity = "1";
  setTimeout(() => { toast.style.opacity = "0"; }, 2800);
}

loadRoadmap();