/* Citadel Connection Doctor (2.1.0) — bridge/Studio + deep health. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-doc-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Connection Doctor</h2><div class="ce2-sub">MCP servers · bridge · deep health</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-doc-refresh">Refresh MCP</button><button type="button" class="ce2-btn" id="ce-doc-close">Close</button></div><div class="ce2-body"><div class="ce2-grid" id="ce-doc-grid"></div><div class="ce2-label">Recommendations</div><div id="ce-doc-recs"></div><pre class="ce2-pre" id="ce-doc-raw">Loading…</pre></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-doc-close').addEventListener('click', close);
    document.getElementById('ce-doc-refresh').addEventListener('click', function () {
      fetch('/api/doctor/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' })
        .then(function (r) { return r.json(); }).then(load).catch(load);
    });
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-doc-fab')) return;
    var fab = el('button', 'ce2-fab', '🩺'); fab.id = 'ce-doc-fab'; fab.type = 'button';
    fab.title = 'Connection Doctor'; fab.setAttribute('aria-label', 'Open Connection Doctor'); fab.style.bottom = '294px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var grid = document.getElementById('ce-doc-grid');
    var raw = document.getElementById('ce-doc-raw');
    raw.textContent = 'Diagnosing…';
    return Promise.all([
      fetch('/api/doctor', { cache: 'no-store' }).then(function (r) { return r.json(); }).catch(function (e) { return { error: String(e) }; }),
      fetch('/api/health/deep?network=1', { cache: 'no-store' }).then(function (r) { return r.json(); }).catch(function () { return null; })
    ]).then(function (r) {
      var doc = r[0], health = r[1];
      grid.innerHTML = '';
      var cards = [
        { t: 'Bridge', d: doc.bridge ? ('ready=' + doc.bridge.ready + ' tabs=' + (doc.bridge.connectedTabs || 0)) : 'n/a', s: doc.bridge && doc.bridge.ready ? '' : 'warn' },
        { t: 'Studio', d: doc.studio ? JSON.stringify(doc.studio) : 'n/a', s: '' },
        { t: 'MCP tools', d: doc.toolCount != null ? String(doc.toolCount) : 'n/a', s: doc.toolCount ? '' : 'warn' },
        { t: 'Deep health', d: health ? health.status : 'n/a', s: health && health.status === 'fail' ? 'fail' : health && health.status === 'warn' ? 'warn' : '' }
      ];
      cards.forEach(function (c0) {
        var c = el('div', 'ce2-card');
        c.appendChild(el('div', 't', c0.t)); c.appendChild(el('div', 'd', c0.d || ''));
        if (c0.s) c.appendChild(el('span', 'ce2-pill ' + c0.s, c0.s.toUpperCase()));
        grid.appendChild(c);
      });
      var recs = document.getElementById('ce-doc-recs'); recs.innerHTML = '';
      (doc.recommendations || []).forEach(function (rec) { recs.appendChild(el('div', 'ce2-sub', '• ' + rec)); });
      raw.textContent = JSON.stringify({ doctor: doc, health: health }, null, 2);
    });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelConnectionDoctor = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
