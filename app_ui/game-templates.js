/* Citadel Game Templates (2.1.0) — starter-place hub. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-templates-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Game Templates</h2><div class="ce2-sub">Starter .rbxl places — review scripts inside Studio before publishing</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-tpl-refresh">Refresh</button><button type="button" class="ce2-btn" id="ce-tpl-close">Close</button></div><div class="ce2-body"><input id="ce-tpl-search" class="ce2-input" type="search" placeholder="Search templates by title, genre or focus…"><div class="ce2-grid" id="ce-tpl-grid"></div></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-tpl-close').addEventListener('click', close);
    document.getElementById('ce-tpl-refresh').addEventListener('click', load);
    document.getElementById('ce-tpl-search').addEventListener('input', load);
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-templates-fab')) return;
    var fab = el('button', 'ce2-fab', '🎮'); fab.id = 'ce-templates-fab'; fab.type = 'button';
    fab.title = 'Game Templates'; fab.setAttribute('aria-label', 'Open Game Templates'); fab.style.bottom = '64px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function openPlace(t) {
    return fetch('/api/templates/open', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id: t.id }) })
      .then(function (r) { return r.json(); })
      .then(function (d) { if (window.showToast) window.showToast(d.message || d.error || 'Opening…'); if (d.ok !== false && !d.error) document.dispatchEvent(new CustomEvent('citadel:template', { detail: { id: t.id } })); })
      .catch(function (e) { if (window.showToast) window.showToast(String(e)); });
  }
  function load() {
    ensureRoot();
    var grid = document.getElementById('ce-tpl-grid');
    grid.innerHTML = '';
    grid.appendChild(el('div', 'ce2-sub', 'Loading templates…'));
    return fetch('/api/templates', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
      var q = ((document.getElementById('ce-tpl-search') || {}).value || '').toLowerCase();
      var items = (d.templates || []).filter(function (x) { return !q || ((x.title || '') + ' ' + (x.genre || '') + ' ' + ((x.focus || []).join(' '))).toLowerCase().includes(q); });
      grid.innerHTML = '';
      if (!items.length) { grid.appendChild(el('div', 'ce2-sub', 'No templates found in game-templates/catalog.json.')); return; }
      items.forEach(function (t) {
        var c = el('article', 'ce2-card');
        c.appendChild(el('div', 'g', (t.icon || '◆') + ' ' + (t.badge || t.genre || '')));
        c.appendChild(el('div', 't', t.title || t.id));
        c.appendChild(el('div', 'd', t.summary || ''));
        var chips = el('div', 'ce2-chips'); chips.style.marginTop = '8px';
        (t.focus || []).forEach(function (f) { chips.appendChild(el('span', 'ce2-chip', f)); });
        c.appendChild(chips);
        var btn = el('button', 'ce2-pill', t.available ? 'OPEN IN STUDIO' : 'FILE MISSING');
        btn.type = 'button'; btn.disabled = !t.available;
        if (!t.available) btn.className = 'ce2-pill fail';
        btn.addEventListener('click', function () { openPlace(t); });
        c.appendChild(btn);
        grid.appendChild(c);
      });
    }).catch(function (e) { grid.innerHTML = ''; grid.appendChild(el('div', 'ce2-sub', 'Templates failed: ' + e)); });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelGameTemplates = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
