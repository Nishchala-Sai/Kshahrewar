requireAuth();

const AFFIRMATIONS = [
  "Every expert was once a beginner. Keep going!",
  "Your consistency today is your success tomorrow.",
  "Small progress is still progress. You've got this!",
  "The best time to start was yesterday. The second best time is now.",
  "You are building something great — one day at a time.",
  "Believe in the process. Your hard work will pay off.",
  "Every line of code, every page read — it all adds up.",
  "You're not behind. You're exactly where you need to be.",
];

// Timer state
let timerInterval = null;
let isRunning = false;
let currentMode = "work";
let currentSeconds = 25 * 60;
let totalSeconds = 25 * 60;
let sessionCount = 1;
let sessionsTodayCount = 0;

const DURATIONS = { work: 25, short: 5, long: 15 };
const MODE_LABELS = { work: "Work Session", short: "Short Break 😌", long: "Long Break ☕" };
const RING_CIRCUMFERENCE = 603.19;

// On load
document.addEventListener("DOMContentLoaded", () => {
  requireAuth();
  showAffirmation();
  loadXPStats();
  updateDisplay();
});

function showAffirmation() {
  const idx = new Date().getDate() % AFFIRMATIONS.length;
  document.getElementById("affirmation-text").textContent = AFFIRMATIONS[idx];
}

async function loadXPStats() {
  try {
    const data = await getXPSummary();
    document.getElementById("xp-badge").textContent   = `✨ ${data.total_xp} XP`;
    document.getElementById("xp-display").textContent = data.total_xp.toLocaleString();
    document.getElementById("streak-display").textContent = data.streak_days;

    const logList = document.getElementById("xp-log-list");
    if (data.recent_activity && data.recent_activity.length > 0) {
      logList.innerHTML = data.recent_activity.slice(0, 6).map(e => `
        <div class="xp-entry">
          <span style="color:var(--text)">${e.reason}</span>
          <span class="xp-amount">+${e.amount}</span>
        </div>
      `).join("");
    }
  } catch(e) {}
}

function setMode(mode, el) {
  if (isRunning) { stopTimer(); }
  currentMode = mode;
  document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
  el.classList.add("active");

  const minutes = parseInt(document.getElementById(
    mode === "work" ? "work-duration" : mode === "short" ? "short-duration" : "long-duration"
  ).value);

  totalSeconds = minutes * 60;
  currentSeconds = totalSeconds;
  document.getElementById("mode-label").textContent = MODE_LABELS[mode];
  updateDisplay();
}

function updateDurations() {
  // Recalculate current timer if not running
  if (!isRunning) {
    const mode = currentMode;
    const key = mode === "work" ? "work-duration" : mode === "short" ? "short-duration" : "long-duration";
    const minutes = parseInt(document.getElementById(key).value) || 1;
    totalSeconds = minutes * 60;
    currentSeconds = totalSeconds;
    updateDisplay();
  }
}

function toggleTimer() {
  if (isRunning) stopTimer();
  else startTimer();
}

function startTimer() {
  isRunning = true;
  document.getElementById("start-btn").textContent = "⏸";
  timerInterval = setInterval(tick, 1000);
}

function stopTimer() {
  isRunning = false;
  document.getElementById("start-btn").textContent = "▶";
  clearInterval(timerInterval);
  timerInterval = null;
}

function resetTimer() {
  stopTimer();
  currentSeconds = totalSeconds;
  updateDisplay();
}

function skipSession() {
  stopTimer();
  onSessionEnd(false);
}

function tick() {
  currentSeconds--;
  updateDisplay();
  if (currentSeconds <= 0) {
    stopTimer();
    onSessionEnd(true);
  }
}

function updateDisplay() {
  const m = Math.floor(currentSeconds / 60);
  const s = currentSeconds % 60;
  document.getElementById("timer-display").textContent =
    `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;

  // Ring progress
  const progress = currentSeconds / totalSeconds;
  const offset = RING_CIRCUMFERENCE * (1 - progress);
  document.getElementById("ring-fill").style.strokeDashoffset = offset;

  // Mode color
  const ringFill = document.getElementById("ring-fill");
  if (currentMode === "work")  ringFill.style.stroke = "#6C63FF";
  else if (currentMode === "short") ringFill.style.stroke = "#00C9A7";
  else ringFill.style.stroke = "#f59e0b";

  document.getElementById("session-label").textContent = `Session ${sessionCount}`;
  document.title = currentSeconds > 0
    ? `${String(m).padStart(2,"0")}:${String(s).padStart(2,"0")} — Kshahrewar`
    : "Kshahrewar — Study Room";
}

async function onSessionEnd(completed) {
  let xpEarned = 0;
  let overlayIcon = "🎉";
  let overlayTitle = "";
  let overlayMsg = "";

  if (currentMode === "work" && completed) {
    sessionCount++;
    sessionsTodayCount++;
    document.getElementById("sessions-today").textContent = sessionsTodayCount;

    // Award XP
    try {
      await logPomodoro();
      xpEarned = 30;
    } catch(e) {}

    overlayIcon = "🎉";
    overlayTitle = "Focus Session Complete!";
    overlayMsg = `You earned +${xpEarned} XP. ${sessionsTodayCount} sessions completed today!`;

    // Auto switch to break
    const isLongBreak = sessionCount % 4 === 0;
    const breakMode = isLongBreak ? "long" : "short";
    const breakBtn = document.querySelectorAll(".mode-btn")[isLongBreak ? 2 : 1];
    setTimeout(() => setMode(breakMode, breakBtn), 500);

    loadXPStats();
  } else if (currentMode !== "work" && completed) {
    overlayIcon = "☀️";
    overlayTitle = "Break Over!";
    overlayMsg = "Time to get back to focus mode. You're doing great!";
    const workBtn = document.querySelectorAll(".mode-btn")[0];
    setTimeout(() => setMode("work", workBtn), 500);
  } else {
    return; // skipped, no overlay
  }

  document.getElementById("overlay-icon").textContent = overlayIcon;
  document.getElementById("overlay-title").textContent = overlayTitle;
  document.getElementById("overlay-msg").textContent = overlayMsg;
  document.getElementById("session-overlay").classList.add("show");

  // Play notification sound (browser bell)
  try {
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.frequency.value = 880;
    osc.type = "sine";
    gain.gain.setValueAtTime(0.3, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.8);
    osc.start(); osc.stop(ctx.currentTime + 0.8);
  } catch(e) {}
}

function dismissOverlay() {
  document.getElementById("session-overlay").classList.remove("show");
}