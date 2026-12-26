/* Citadel Dashboard (2.1.0) — live KPI strip + status panel. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(p) { return fetch(p, { cache: 'no-store' }).then(function (r) { return r.json(); }); }

  function kpis(status, health, engines) {
    var skills = status && status.skills ? (status.skills.total || status.skills.count || '—') : '—';
    return [
      { l: 'Bridge', v: status && status.bridge && status.bridge.online ? 'Online' : 'Starting' },
      { l: 'Studio tools', v: status && status.tools ? status.tools.length : '—' },
      { l: 'Skills', v: skills },
      { l: 'Engines detected', v: engines ? engines.filter(function (e) { return e.available; }).length + '/' + engines.length : '—' },
      { l: 'Health', v: health ? health.status : '—' },
      { l: 'AI tokens today', v: (window.CitadelUsage ? window.CitadelUsage.today().toLocaleString() : '—') },
      { l: 'Version', v: (status && status.bridge && status.bridge.version) || '2.2.0' }
    ];
  }

  function renderStrip(items) {
    var host = document.getElementById('view-home') || document.querySelector('.app-shell main, #view-home');
    if (!host || document.getElementById('ce-dash-strip')) return;
    var strip = el('div'); strip.id = 'ce-dash-strip';
    items.forEach(function (k) {
      var c = el('div', 'ce-dash-kpi'); c.appendChild(el('div', 'v', k.v)); c.appendChild(el('div', 'l', k.l)); strip.appendChild(c);
    });
    host.insertBefore(strip, host.firstChild);
  }

  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-dashboard-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Dashboard</h2><div class="ce2-sub">Live bridge · studio · engines · health</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-dash-refresh">Refresh</button><button type="button" class="ce2-btn" id="ce-dash-close">Close</button></div><div class="ce2-body"><div class="ce2-grid" id="ce-dash-grid"></div><pre class="ce2-pre" id="ce-dash-raw">Loading…</pre></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-dash-close').addEventListener('click', close);
    document.getElementById('ce-dash-refresh').addEventListener('click', load);
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-dashboard-fab')) return;
    var fab = el('button', 'ce2-fab', '▦'); fab.id = 'ce-dashboard-fab'; fab.type = 'button';
    fab.title = 'Citadel Dashboard'; fab.setAttribute('aria-label', 'Open Dashboard'); fab.style.bottom = '18px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var grid = document.getElementById('ce-dash-grid'), raw = document.getElementById('ce-dash-raw');
    raw.textContent = 'Loading status…';
    return Promise.all([
      api('/api/status').catch(function () { return null; }),
      api('/api/health/deep?network=1').catch(function () { return null; }),
      api('/api/engines').then(function (d) { return d.engines || []; }).catch(function () { return null; })
    ]).then(function (r) {
      var items = kpis(r[0], r[1], r[2]);
      grid.innerHTML = '';
      items.forEach(function (k) {
        var c = el('div', 'ce2-card'); c.appendChild(el('div', 'g', k.l)); c.appendChild(el('div', 't', k.v)); grid.appendChild(c);
      });
      raw.textContent = JSON.stringify({ status: r[0] && { bridge: r[0].bridge, studio: r[0].studio }, health: r[1] }, null, 2);
      renderStrip(items);
      renderUsageChart(grid);
      fetch('/api/forge/daily', { cache: 'no-store' }).then(function (d) { return d.json(); }).then(function (daily) {
        if (daily && daily.quest) renderStrip([{ l: '🎲 Daily Challenge', v: daily.quest.title }]);
      }).catch(function () {});
    });
  }
  function renderUsageChart(grid) {
    try {
      var card = el('div', 'ce2-card');
      card.appendChild(el('div', 'g', 'AI usage — last 7 days'));
      var canvas = document.createElement('canvas');
      canvas.width = 220; canvas.height = 64; canvas.className = 'ce-usage-chart';
      var vals = [];
      for (var i = 6; i >= 0; i--) {
        var d = new Date(Date.now() - i * 86400000);
        var key = 'citadel.usage.' + d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
        vals.push(parseInt(localStorage.getItem(key) || '0', 10) || 0);
      }
      var ctx = canvas.getContext && canvas.getContext('2d');
      if (ctx) {
        var max = Math.max(1, Math.max.apply(null, vals));
        vals.forEach(function (v, i) {
          var h = Math.max(2, (v / max) * 52);
          ctx.fillStyle = i === 6 ? '#38e0c0' : '#5b8cff';
          ctx.fillRect(8 + i * 30, 60 - h, 20, h);
        });
      }
      card.appendChild(canvas);
      card.appendChild(el('div', 'd', '≈ tokens/day — today highlighted'));
      grid.appendChild(card);
    } catch (e) {}
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelDashboard = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
  setTimeout(function () { load().catch(function () {}); }, 3500);
})();
