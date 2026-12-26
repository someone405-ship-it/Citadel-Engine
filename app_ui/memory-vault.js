/* Citadel Memory Vault (2.1.0) — toolkit project memory records. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function post(path, body) {
    return fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-mv-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Memory Vault</h2><div class="ce2-sub">Toolkit memory — decisions, facts and project state</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-mv-close">Close</button></div>' +
      '<div class="ce2-body"><form id="ce-mv-form"><div class="ce2-row">' +
      '<label class="ce2-label">Key <input id="ce-mv-key" class="ce2-input" required placeholder="arena-boss-rule"></label>' +
      '<label class="ce2-label">Kind <select id="ce-mv-kind" class="ce2-input"><option>decision</option><option>fact</option><option>bug</option><option>note</option></select></label></div>' +
      '<label class="ce2-label">Value <textarea id="ce-mv-value" class="ce2-input" rows="3" required placeholder="What should be remembered?"></textarea></label>' +
      '<div class="ce2-row"><button type="submit" class="ce2-btn primary">Save memory</button><span class="ce2-sub" id="ce-mv-status"></span></div></form>' +
      '<div class="ce2-label">Records <span id="ce-mv-count"></span></div><div class="ce2-grid" id="ce-mv-list"></div></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-mv-close').addEventListener('click', close);
    document.getElementById('ce-mv-form').addEventListener('submit', function (e) {
      e.preventDefault();
      post('/api/toolkit/memory/save', {
        key: document.getElementById('ce-mv-key').value,
        value: document.getElementById('ce-mv-value').value,
        kind: document.getElementById('ce-mv-kind').value
      }).then(function (d) {
        document.getElementById('ce-mv-status').textContent = d.ok === false ? (d.error || 'Save failed') : 'Saved.';
        if (d.ok !== false) { document.dispatchEvent(new CustomEvent('citadel:save', { detail: { kind: 'vault' } })); load(); }
      }).catch(function (err) { document.getElementById('ce-mv-status').textContent = String(err); });
    });
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-mv-fab')) return;
    var fab = el('button', 'ce2-fab', '🗂'); fab.id = 'ce-mv-fab'; fab.type = 'button';
    fab.title = 'Memory Vault'; fab.setAttribute('aria-label', 'Open Memory Vault'); fab.style.bottom = '156px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var list = document.getElementById('ce-mv-list');
    return fetch('/api/toolkit/memory', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
      var records = d.records || [];
      document.getElementById('ce-mv-count').textContent = '(' + records.length + ')';
      list.innerHTML = '';
      if (!records.length) { list.appendChild(el('div', 'ce2-sub', 'No memory records yet.')); return; }
      records.forEach(function (rec) {
        var c = el('div', 'ce2-card');
        c.appendChild(el('div', 'g', rec.kind || 'memory'));
        c.appendChild(el('div', 't', rec.key || rec.id || '(record)'));
        c.appendChild(el('div', 'd', typeof rec.value === 'string' ? rec.value : JSON.stringify(rec.value || '')));
        var del = el('button', 'ce2-btn', 'Delete'); del.type = 'button'; del.style.marginTop = '8px';
        del.addEventListener('click', function () { post('/api/toolkit/memory/delete', { id: rec.id || rec.key }).then(load); });
        c.appendChild(del); list.appendChild(c);
      });
    }).catch(function (e) { list.innerHTML = ''; list.appendChild(el('div', 'ce2-sub', 'Load failed: ' + e)); });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelMemoryVault = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
