/* Citadel Unified Modules (2.1.0) — services + Luau toolkit modules. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  var root = null, modules = [];
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-um-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Unified Modules</h2><div class="ce2-sub">Castle · Sculta · OpenSidian · Luau toolkit</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-um-refresh">Refresh</button><button type="button" class="ce2-btn" id="ce-um-close">Close</button></div><div class="ce2-body"><div class="ce2-grid" id="ce-um-services"></div><div class="ce2-label">Luau modules (click Copy for source)</div><div class="ce2-grid" id="ce-um-modules"></div></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-um-close').addEventListener('click', close);
    document.getElementById('ce-um-refresh').addEventListener('click', load);
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-um-fab')) return;
    var fab = el('button', 'ce2-fab', '🧩'); fab.id = 'ce-um-fab'; fab.type = 'button';
    fab.title = 'Unified Modules'; fab.setAttribute('aria-label', 'Open Unified Modules'); fab.style.bottom = '248px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var svc = document.getElementById('ce-um-services');
    var mods = document.getElementById('ce-um-modules');
    svc.innerHTML = ''; mods.innerHTML = '';
    svc.appendChild(el('div', 'ce2-sub', 'Loading services…'));
    return Promise.all([
      fetch('/api/unified/status', { cache: 'no-store' }).then(function (r) { return r.json(); }).catch(function () { return {}; }),
      fetch('/api/toolkit/modules', { cache: 'no-store' }).then(function (r) { return r.json(); }).catch(function () { return {}; })
    ]).then(function (r) {
      svc.innerHTML = '';
      [['Castle', r[0].castle], ['Sculta', r[0].sculta], ['OpenSidian', r[0].opensidian]].forEach(function (kv) {
        var c = el('div', 'ce2-card');
        c.appendChild(el('div', 't', kv[0]));
        c.appendChild(el('div', 'd', JSON.stringify(kv[1] || {}).slice(0, 220)));
        svc.appendChild(c);
      });
      modules = r[1].modules || [];
      mods.innerHTML = '';
      if (!modules.length) { mods.appendChild(el('div', 'ce2-sub', 'No Luau modules returned.')); return; }
      modules.forEach(function (m) {
        var c = el('div', 'ce2-card');
        c.appendChild(el('div', 'g', m.category || 'module'));
        c.appendChild(el('div', 't', m.name || m.id));
        c.appendChild(el('div', 'd', m.description || ''));
        var b = el('button', 'ce2-btn', 'Copy source'); b.type = 'button'; b.style.marginTop = '8px';
        b.addEventListener('click', function () {
          if (navigator.clipboard && m.code) navigator.clipboard.writeText(m.code);
          b.textContent = 'Copied ✓'; setTimeout(function () { b.textContent = 'Copy source'; }, 1500);
        });
        c.appendChild(b); mods.appendChild(c);
      });
    });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelUnifiedModules = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
