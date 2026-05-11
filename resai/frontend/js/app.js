const API = 'http://localhost:5000/api';

// Auth helpers
const auth = {
  getToken: () => localStorage.getItem('token'),
  getUser: () => JSON.parse(localStorage.getItem('user') || 'null'),
  isLoggedIn: () => !!localStorage.getItem('token'),
  logout: () => { localStorage.removeItem('token'); localStorage.removeItem('user'); window.location.href = '/login.html'; },
  headers: () => ({ 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('token')}` })
};

// API calls
async function apiCall(endpoint, options = {}) {
  const res = await fetch(`${API}${endpoint}`, {
    headers: auth.headers(),
    ...options
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Request failed');
  return data;
}

// Theme toggle
function initTheme() {
  const saved = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
  const btn = document.getElementById('themeToggle');
  if (btn) {
    btn.textContent = saved === 'dark' ? '☀️ Light' : '🌙 Dark';
    btn.onclick = () => {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      btn.textContent = next === 'dark' ? '☀️ Light' : '🌙 Dark';
    };
  }
}

// Update navbar based on auth state
function initNavbar() {
  const user = auth.getUser();
  const navAuth = document.getElementById('navAuth');
  if (!navAuth) return;
  if (user) {
    navAuth.innerHTML = `
      <span style="color:var(--text-muted);font-size:0.85rem">👤 ${user.username}</span>
      ${user.is_admin ? '<a href="admin.html">Admin</a>' : ''}
      <button class="btn btn-outline btn-sm" onclick="auth.logout()">Logout</button>`;
  } else {
    navAuth.innerHTML = `<a href="login.html" class="btn btn-primary btn-sm">Login</a>`;
  }
}

// Score color helper
function scoreColor(score) {
  if (score >= 0.6) return 'high';
  if (score >= 0.3) return 'medium';
  return 'low';
}

function riskBadge(level) {
  return `<span class="badge badge-${level.toLowerCase()}">${level}</span>`;
}

// Show alert
function showAlert(container, message, type = 'error') {
  container.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
  setTimeout(() => container.innerHTML = '', 4000);
}

document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initNavbar();
});
