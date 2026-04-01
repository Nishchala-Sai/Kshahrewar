requireAuth();

let allOpportunities = [];
let savedOpportunities = [];
let savedIds = new Set();
let appliedIds = new Set();
let activeTab = "recommended";
let activeTypeFilter = "all";

async function loadOpportunities() {
  try {
    const [recData, savedData] = await Promise.all([
      getOpportunities(),
      getSavedOpportunities()
    ]);

    allOpportunities = recData.opportunities || [];
    savedOpportunities = savedData.opportunities || [];

    savedData.opportunities.forEach(o => {
      if (o.action === "saved" || o.action === "applied") savedIds.add(o.id);
      if (o.action === "applied") appliedIds.add(o.id);
    });

    document.getElementById("loading").classList.add("hidden");
    document.getElementById("rec-count").textContent = allOpportunities.length;
    document.getElementById("saved-count").textContent = savedOpportunities.length;

    loadXPBadge();
    applyFilters();

  } catch(e) {
    document.getElementById("loading").innerHTML = `
      <div class="empty-state">
        <div class="icon">⚠️</div>
        <p>Failed to load opportunities: ${e.message}</p>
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

function switchTab(tab, el) {
  activeTab = tab;
  document.querySelectorAll(".opp-tab").forEach(t => t.classList.remove("active"));
  el.classList.add("active");
  document.getElementById("filter-section").style.display = tab === "recommended" ? "" : "none";

  if (tab === "recommended") applyFilters();
  else renderSaved();
}

function setTypeFilter(type, el) {
  activeTypeFilter = type;
  document.querySelectorAll(".type-chip").forEach(c => c.classList.remove("active"));
  el.classList.add("active");
  applyFilters();
}

function applyFilters() {
  const query = document.getElementById("search-input").value.toLowerCase();
  let filtered = allOpportunities;

  if (activeTypeFilter !== "all") {
    filtered = filtered.filter(o => o.type?.toLowerCase() === activeTypeFilter);
  }
  if (query) {
    filtered = filtered.filter(o =>
      o.title?.toLowerCase().includes(query) ||
      o.company?.toLowerCase().includes(query) ||
      o.description?.toLowerCase().includes(query)
    );
  }

  renderOpportunities(filtered);
}

function renderOpportunities(opps) {
  const grid = document.getElementById("opp-grid");

  if (opps.length === 0) {
    grid.innerHTML = `
      <div class="empty-state">
        <div class="icon">🔍</div>
        <p>No opportunities match your filters</p>
        <p style="font-size:0.85rem;margin-top:4px">Try adding more skills to get better matches</p>
      </div>`;
    return;
  }

  grid.innerHTML = opps.map(opp => renderOppCard(opp)).join("");
}

function renderSaved() {
  const grid = document.getElementById("opp-grid");
  if (savedOpportunities.length === 0) {
    grid.innerHTML = `
      <div class="empty-state">
        <div class="icon">🔖</div>
        <p>No saved opportunities yet</p>
        <p style="font-size:0.85rem;margin-top:4px">Save opportunities from the Recommended tab</p>
      </div>`;
    return;
  }
  grid.innerHTML = savedOpportunities.map(opp => renderOppCard(opp, true)).join("");
}

function renderOppCard(opp, isSaved = false) {
  const matchClass = opp.match_percent >= 70 ? "match-high" : opp.match_percent >= 40 ? "match-med" : "match-low";
  const typeColors = { internship: "badge-blue", job: "badge-green", hackathon: "badge-amber", competition: "badge-purple" };
  const badgeClass = typeColors[opp.type?.toLowerCase()] || "badge-purple";
  const isApplied  = appliedIds.has(opp.id);
  const isSavedAlready = savedIds.has(opp.id);

  return `
    <div class="opp-full-card" id="opp-card-${opp.id}">
      <div class="opp-top">
        ${opp.match_percent !== undefined ? `
          <div class="opp-match-circle ${matchClass}">${opp.match_percent}%<br><span style="font-size:0.65rem;font-weight:400">match</span></div>
        ` : ""}
        <div class="opp-info">
          <div class="opp-title">${opp.title}</div>
          <div class="opp-company">${opp.company || "Various"}</div>
          <div class="opp-tags">
            <span class="badge ${badgeClass}">${opp.type || "Opportunity"}</span>
            ${opp.deadline ? `<span style="font-size:0.8rem;color:var(--text-muted)">📅 ${opp.deadline}</span>` : ""}
            ${isApplied ? `<span class="badge badge-green">✓ Applied</span>` : ""}
            ${isSavedAlready && !isApplied ? `<span class="badge badge-purple">🔖 Saved</span>` : ""}
          </div>
        </div>
      </div>
      ${opp.description ? `<div class="opp-desc">${opp.description}</div>` : ""}
      <div class="opp-actions">
        ${opp.external_url ? `
          <a href="${opp.external_url}" target="_blank" class="btn btn-primary btn-sm">Apply Now →</a>
        ` : `<button class="btn btn-primary btn-sm" disabled>Apply</button>`}
        ${!isApplied ? `
          <button class="btn btn-sm btn-secondary" onclick="handleAction(${opp.id}, 'saved')">
            ${isSavedAlready ? "✓ Saved" : "🔖 Save"}
          </button>
          <button class="btn btn-sm btn-outline" onclick="handleAction(${opp.id}, 'applied')">
            Mark Applied
          </button>
        ` : ""}
      </div>
    </div>
  `;
}

async function handleAction(id, action) {
  try {
    await actionOpportunity(id, action);
    if (action === "saved") savedIds.add(id);
    if (action === "applied") { appliedIds.add(id); savedIds.add(id); }

    // Refresh saved list count
    const savedData = await getSavedOpportunities();
    savedOpportunities = savedData.opportunities || [];
    document.getElementById("saved-count").textContent = savedOpportunities.length;

    if (activeTab === "recommended") applyFilters();
    else renderSaved();
  } catch(e) {
    alert(`Error: ${e.message}`);
  }
}

loadOpportunities();