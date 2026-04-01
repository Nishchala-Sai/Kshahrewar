const BASE_URL = "http://127.0.0.1:8000";

function getToken() {
  return localStorage.getItem("token");
}

function setToken(token) {
  localStorage.setItem("token", token);
}

function clearAuth() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  window.location.href = "/index.html";
}

function getUser() {
  const u = localStorage.getItem("user");
  return u ? JSON.parse(u) : null;
}

function setUser(user) {
  localStorage.setItem("user", JSON.stringify(user));
}

// ── Core fetch wrapper ──
async function api(method, path, body = null, useToken = true) {
  const params = new URLSearchParams();
  if (useToken && getToken()) params.append("token", getToken());

  const url = `${BASE_URL}${path}${params.toString() ? "?" + params.toString() : ""}`;

  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(url, opts);
  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.detail || "Something went wrong");
  }
  return data;
}

// ── Auth ──
async function signup(name, email, password) {
  return api("POST", "/auth/signup", { name, email, password }, false);
}

async function login(email, password) {
  return api("POST", "/auth/login", { email, password }, false);
}

async function completeOnboarding(data) {
  return api("PUT", "/auth/onboarding", data);
}

async function getMe() {
  return api("GET", "/auth/me");
}

// ── Dashboard ──
async function getDashboard() {
  return api("GET", "/dashboard/me");
}

// ── Roadmap ──
async function getRoadmap() {
  return api("GET", "/roadmap/me");
}

async function completeMilestone(id, notes = "") {
  return api("POST", `/roadmap/complete/${id}`, { notes });
}

async function uncompleteMilestone(id) {
  return api("DELETE", `/roadmap/uncomplete/${id}`);
}

// ── Opportunities ──
async function getOpportunities() {
  return api("GET", "/opportunities/recommended");
}

async function actionOpportunity(id, action) {
  return api("POST", `/opportunities/${id}/action`, { action });
}

async function getSavedOpportunities() {
  return api("GET", "/opportunities/saved");
}

// ── Resources ──
async function getResources() {
  return api("GET", "/resources/me");
}

// ── XP ──
async function getXPSummary() {
  return api("GET", "/xp/summary");
}

async function logPomodoro() {
  return api("POST", "/xp/log-pomodoro");
}

// ── Chat ──
async function sendChatMessage(messages) {
  return api("POST", "/chat/message", { messages });
}

// ── Guard: redirect to login if not authenticated ──
function requireAuth() {
  if (!getToken()) {
    window.location.href = "/index.html";
  }
}