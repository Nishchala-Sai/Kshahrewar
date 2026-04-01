requireAuth();

let radarChart = null;

async function loadDashboard() {
  try {
    const data = await getDashboard();

    document.getElementById("loading").classList.add("hidden");
    document.getElementById("dashboard-content").classList.remove("hidden");

    // Welcome banner
    document.getElementById("welcome-name").textContent = `Welcome back, ${data.user.name}! 👋`;
    document.getElementById("welcome-goal").textContent = data.goal
      ? `Goal: ${data.goal}`
      : "Complete onboarding to set your goal";

    const meta = document.getElementById("welcome-meta");
    meta.innerHTML = [
      data.user.branch ? `🎓 ${data.user.branch}` : null,
      data.user.semester ? `📅 Semester ${data.user.semester}` : null,
      data.goal ? `🎯 ${data.goal}` : null,
    ].filter(Boolean).map(t => `<span>${t}</span>`).join("");

    // Affirmation
    document.getElementById("affirmation-text").textContent = `💭 "${data.affirmation}"`;

    // Stats
    document.getElementById("stat-xp").textContent = data.total_xp.toLocaleString();
    document.getElementById("stat-streak").textContent = data.streak_days;
    document.getElementById("stat-milestones").textContent = `${data.completed_milestones}/${data.total_milestones}`;
    document.getElementById("stat-progress").textContent = `${data.progress_percent}%`;
    document.getElementById("xp-badge").textContent = `✨ ${data.total_xp} XP`;

    // Avatar
    const avatar = document.getElementById("user-avatar");
    avatar.textContent = data.user.name ? data.user.name[0].toUpperCase() : "?";

    // Today's focus
    document.getElementById("today-focus").textContent = data.today_focus;
    document.getElementById("progress-fill").style.width = `${data.progress_percent}%`;
    document.getElementById("progress-label").textContent = `${data.progress_percent}% of roadmap complete`;

    // Radar chart
    if (data.skills && data.skills.length > 0) {
      renderRadar(data.skills);
    } else {
      document.getElementById("radar-chart").classList.add("hidden");
      document.getElementById("no-skills-msg").classList.remove("hidden");
    }

    // Opportunities
    loadOpportunities();

  } catch(e) {
    document.getElementById("loading").innerHTML = `
      <div style="text-align:center;padding:80px">
        <div style="font-size:2rem">⚠️</div>
        <p style="margin-top:8px">Failed to load dashboard: ${e.message}</p>
        <button class="btn btn-primary mt-16" onclick="location.reload()">Retry</button>
      </div>`;
  }
}

function renderRadar(skills) {
  const topSkills = skills.slice(0, 6);
  const labels = topSkills.map(s => s.name);
  const values = topSkills.map(s => (s.proficiency / 3) * 100);

  const ctx = document.getElementById("radar-chart").getContext("2d");
  if (radarChart) radarChart.destroy();

  radarChart = new Chart(ctx, {
    type: "radar",
    data: {
      labels,
      datasets: [{
        label: "Your Skills",
        data: values,
        backgroundColor: "rgba(108,99,255,0.15)",
        borderColor: "#6C63FF",
        borderWidth: 2,
        pointBackgroundColor: "#6C63FF",
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true,
      scales: {
        r: {
          min: 0, max: 100,
          ticks: { display: false },
          grid: { color: "#e5e7eb" },
          pointLabels: { font: { size: 11 }, color: "#1a1a2e" }
        }
      },
      plugins: { legend: { display: false } }
    }
  });
}

async function loadOpportunities() {
  try {
    const data = await getOpportunities();
    const list = document.getElementById("opp-list");

    if (!data.opportunities || data.opportunities.length === 0) {
      list.innerHTML = `<div class="no-data"><div class="no-data-icon">💼</div><p>No opportunities yet. Add skills to get matched!</p></div>`;
      return;
    }

    const top3 = data.opportunities.slice(0, 3);
    list.innerHTML = top3.map(opp => {
      const matchClass = opp.match_percent >= 70 ? "match-high" : opp.match_percent >= 40 ? "match-med" : "match-low";
      const typeColors = { internship: "badge-blue", job: "badge-green", hackathon: "badge-amber", competition: "badge-purple" };
      const badgeClass = typeColors[opp.type?.toLowerCase()] || "badge-purple";
      return `
        <div class="opp-card">
          <div class="match-circle ${matchClass}">${opp.match_percent}%</div>
          <div style="flex:1;min-width:0">
            <div style="font-weight:600;font-size:0.95rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${opp.title}</div>
            <div style="font-size:0.85rem;color:var(--text-muted);margin-top:2px">${opp.company || "Various"}</div>
            <div style="margin-top:6px">
              <span class="badge ${badgeClass}">${opp.type || "Opportunity"}</span>
              ${opp.deadline ? `<span style="font-size:0.78rem;color:var(--text-muted);margin-left:8px">📅 ${opp.deadline}</span>` : ""}
            </div>
          </div>
          <a href="/opportunities.html" class="btn btn-sm btn-outline">View</a>
        </div>
      `;
    }).join("");
  } catch(e) {
    document.getElementById("opp-list").innerHTML = `<p style="color:var(--text-muted);text-align:center;padding:20px">Could not load opportunities</p>`;
  }
}

loadDashboard();