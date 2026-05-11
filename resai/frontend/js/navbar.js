// Inject navbar into page
function injectNavbar(activePage) {
  const nav = document.getElementById('mainNav');
  if (!nav) return;
  nav.innerHTML = `
    <nav class="navbar">
      <a class="navbar-brand" href="/">🛡️ ResAI</a>
      <ul class="navbar-nav">
        <li><a href="/" ${activePage==='home'?'class="active"':''}>Home</a></li>
        <li><a href="/analyze.html" ${activePage==='analyze'?'class="active"':''}>Text Analyzer</a></li>
        <li><a href="/email.html" ${activePage==='email'?'class="active"':''}>Email Scanner</a></li>
        <li><a href="/dashboard.html" ${activePage==='dashboard'?'class="active"':''}>Dashboard</a></li>
        <li><a href="/reports.html" ${activePage==='reports'?'class="active"':''}>Reports</a></li>
        <li><a href="/about.html" ${activePage==='about'?'class="active"':''}>About</a></li>
        <li><button class="theme-toggle" id="themeToggle">☀️ Light</button></li>
        <li id="navAuth"></li>
      </ul>
    </nav>`;
  initTheme();
  initNavbar();
}
