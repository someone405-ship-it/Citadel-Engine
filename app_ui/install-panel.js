/** Citadel Engine — Install / Uninstall (Windows Start Menu + Apps list) */
(function () {
  'use strict';

  function css() {
    if (document.getElementById('ce-install-css')) return;
    const s = document.createElement('style');
    s.id = 'ce-install-css';
    s.textContent = `
      .ce-install-bar {
        display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
        padding: 8px 12px; margin: 0 0 8px;
        border-radius: 12px;
        background: rgba(15,23,42,.65);
        border: 1px solid rgba(148,163,184,.25);
        font-family: ui-sans-serif, system-ui, Segoe UI, Roboto, sans-serif;
        font-size: 12px; color: #cbd5e1;
      }
      .ce-install-bar button {
        border: 0; cursor: pointer; border-radius: 999px;
        padding: 6px 12px; font-weight: 600; font-size: 12px; color: #fff;
      }
      .ce-install-bar .ce-in { background: linear-gradient(135deg,#6366f1,#0ea5e9); }
      .ce-install-bar .ce-out { background: rgba(239,68,68,.85); }
      .ce-install-bar .ok { color: #34d399; }
      .ce-install-bar .bad { color: #fbbf24; }
    `;
    document.head.appendChild(s);
  }

  function host() {
    return document.querySelector('.side-nav') || document.querySelector('.app-shell') || document.body;
  }

  async function refresh(statusEl) {
    try {
      const r = await fetch('/api/windows-install/status', { cache: 'no-store' });
      const j = await r.json();
      if (!statusEl) return;
      if (!j.supported) {
        statusEl.className = 'bad';
        statusEl.textContent = 'Install is Windows-only';
        return j;
      }
      statusEl.className = j.installed ? 'ok' : 'bad';
      statusEl.textContent = j.installed
        ? 'Installed · Start Menu + Apps list'
        : 'Not installed in Windows Apps list';
      return j;
    } catch (e) {
      if (statusEl) { statusEl.className = 'bad'; statusEl.textContent = String(e.message || e); }
      return null;
    }
  }

  function boot() {
    css();
    if (document.getElementById('ce-install-bar')) return;
    const bar = document.createElement('div');
    bar.id = 'ce-install-bar';
    bar.className = 'ce-install-bar';
    bar.innerHTML = `
      <strong>Windows app</strong>
      <button type="button" class="ce-in" id="ce-btn-install">Install</button>
      <button type="button" class="ce-out" id="ce-btn-uninstall">Uninstall</button>
      <span id="ce-install-status">…</span>`;
    const nav = document.querySelector('.side-nav');
    if (nav) nav.prepend(bar);
    else host().prepend(bar);

    const statusEl = document.getElementById('ce-install-status');
    document.getElementById('ce-btn-install').addEventListener('click', async () => {
      statusEl.textContent = 'Installing…';
      await fetch('/api/windows-install/install', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
      await refresh(statusEl);
    });
    document.getElementById('ce-btn-uninstall').addEventListener('click', async () => {
      statusEl.textContent = 'Removing…';
      await fetch('/api/windows-install/uninstall', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
      await refresh(statusEl);
    });
    refresh(statusEl);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  setTimeout(boot, 1500);
})();
