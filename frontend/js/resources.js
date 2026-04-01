requireAuth();

let allResources = []; // flat list with skill name attached
let currentTypeFilter = "all";
let currentSearch = "";

const TYPE_ICONS = {
  video: "🎥",
  course: "🎓",
  article: "📖",
  "problem-set": "💡",
};

const SKILL_NAMES = {}; // skill_id -> name (populated from API response keys if available)

async function loadResources() {
  try {
    const data = await getResources();
    const grouped = data.resources || {};

    allResources = [];
    Object.entries(grouped).forEach(([skillId, resources]) => {
      resources.forEach(r => {
        allResources.push({ ...r, skillId });
      });
    });

    document.getElementById("loading").classList.add("hidden");

    loadXPBadge();

    if (allResources.length === 0) {
      document.getElementById("resources-container").innerHTML = `
        <div class="empty-state">
          <div class="icon">📚</div>
          <p>No resources found yet</p>
          <p style="font-size:0.85rem;margin-top:4px">Add skills with lower proficiency to get targeted resources</p>
        </div>`;
      return;
    }

    renderResources();

  } catch(e) {
    document.getElementById("loading").innerHTML = `
      <div class="empty-state">
        <div class="icon">⚠️</div>
        <p>Failed to load resources: ${e.message}</p>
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

function filterByType(type, el) {
  currentTypeFilter = type;
  document.querySelectorAll(".res-type-chip").forEach(c => c.classList.remove("active"));
  el.classList.add("active");
  renderResources();
}

function filterResources(query) {
  currentSearch = query.toLowerCase();
  renderResources();
}

function renderResources() {
  let filtered = allResources;

  if (currentTypeFilter !== "all") {
    filtered = filtered.filter(r => r.type === currentTypeFilter);
  }
  if (currentSearch) {
    filtered = filtered.filter(r =>
      r.title?.toLowerCase().includes(currentSearch) ||
      r.source?.toLowerCase().includes(currentSearch)
    );
  }

  const container = document.getElementById("resources-container");

  if (filtered.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="icon">🔍</div>
        <p>No resources match your filters</p>
      </div>`;
    return;
  }

  // Group by skill
  const bySkill = {};
  filtered.forEach(r => {
    if (!bySkill[r.skillId]) bySkill[r.skillId] = [];
    bySkill[r.skillId].push(r);
  });

  container.innerHTML = Object.entries(bySkill).map(([skillId, resources]) => `
    <div class="skill-section">
      <div class="skill-section-header">
        <h3>Skill ${skillId}</h3>
        <span class="skill-count">${resources.length} resource${resources.length !== 1 ? "s" : ""}</span>
      </div>
      <div class="resources-grid">
        ${resources.map(r => renderResourceCard(r)).join("")}
      </div>
    </div>
  `).join("");
}

function renderResourceCard(r) {
  const icon  = TYPE_ICONS[r.type] || "📄";
  const typeClass = `res-type-${r.type || "article"}`;
  return `
    <a class="resource-card" href="${r.url}" target="_blank" rel="noopener noreferrer">
      <div class="res-type-icon ${typeClass}">${icon}</div>
      <div class="res-title">${r.title}</div>
      <div class="res-meta">
        <span class="res-source">${r.source || "Resource"}</span>
        ${r.is_free ? `<span class="free-badge">Free</span>` : ""}
      </div>
    </a>
  `;
}

loadResources();