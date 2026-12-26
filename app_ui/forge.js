/* Citadel Forge (2.1.0) — seeded procedural generators UI.
   Original Citadel Engine code. Talks to /api/forge/catalog + /api/forge/generate. */
(function () {
  'use strict';
  var FAB_BOTTOM = 340;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function api(path, body) {
    var opts = { cache: 'no-store', headers: { 'Content-Type': 'application/json' } };
    if (body) { opts.method = 'POST'; opts.body = JSON.stringify(body); }
    return fetch(path, opts).then(function (r) { return r.json(); });
  }

  var root = null, catalog = [], history = [];

  function ensureFab() {
    if (document.getElementById('ce-forge-fab')) return;
    var fab = el('button', 'ce2-fab', '⚒');
    fab.id = 'ce-forge-fab'; fab.type = 'button';
    fab.title = 'Citadel Forge — procedural generators';
    fab.setAttribute('aria-label', 'Open Citadel Forge');
    fab.style.bottom = FAB_BOTTOM + 'px';
    fab.addEventListener('click', open);
    document.body.appendChild(fab);
  }

  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-forge-root'; root.setAttribute('hidden', '');
    root.innerHTML =
      '<div class="ce2-panel" role="dialog" aria-label="Citadel Forge">' +
      '<div class="ce2-head"><div><h2>Citadel Forge</h2><div class="ce2-sub">Seeded generators · same seed, same result</div></div>' +
      '<div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-forge-copy">Copy result</button>' +
      '<button type="button" class="ce2-btn" id="ce-forge-close">Close</button></div>' +
      '<div class="ce2-body">' +
      '<label class="ce2-label">Generator <select id="ce-forge-kind" class="ce2-input"></select></label>' +
      '<div class="ce2-row"><label class="ce2-label">Seed <input id="ce-forge-seed" class="ce2-input" value="42" inputmode="numeric"></label>' +
      '<button type="button" class="ce2-btn" id="ce-forge-random">🎲 Random seed</button>' +
      '<button type="button" class="ce2-btn primary" id="ce-forge-go">Generate</button><button type="button" class="ce2-btn" id="ce-forge-daily">🎲 Daily Challenge</button><button type="button" class="ce2-btn" id="ce-forge-vault">Save to Vault</button></div>' +
      '<label class="ce2-label">Params (JSON, optional) <textarea id="ce-forge-params" class="ce2-input" rows="2" placeholder=\'{"difficulty":3}\'></textarea></label>' +
      '<div id="ce-forge-desc" class="ce2-sub"></div>' +
      '<div id="ce-forge-swatches" class="ce2-swatches"></div>' +
      '<pre class="ce2-pre" id="ce-forge-out">Pick a generator and press Generate.</pre>' +
      '<div class="ce2-label">History</div><div id="ce-forge-history" class="ce2-sub">—</div>' +
      '</div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-forge-close').addEventListener('click', close);
    document.getElementById('ce-forge-go').addEventListener('click', generate);
    document.getElementById('ce-forge-daily').addEventListener('click', daily);
    document.getElementById('ce-forge-vault').addEventListener('click', saveToVault);
    document.getElementById('ce-forge-random').addEventListener('click', function () {
      document.getElementById('ce-forge-seed').value = String(Math.floor(Math.random() * 1000000));
    });
    document.getElementById('ce-forge-copy').addEventListener('click', function () {
      var txt = document.getElementById('ce-forge-out').textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(txt);
    });
    document.getElementById('ce-forge-kind').addEventListener('change', function () {
      var g = catalog.filter(function (c) { return c.kind === this.value; })[0];
      document.getElementById('ce-forge-desc').textContent = g ? (g.desc + ' · params: ' + (g.params || []).join(', ')) : '';
    });
    loadCatalog();
    return root;
  }

  function loadCatalog() {
    return api('/api/forge/catalog').then(function (d) {
      catalog = d.generators || [];
      var sel = document.getElementById('ce-forge-kind');
      sel.innerHTML = catalog.map(function (g) {
        return '<option value="' + esc(g.kind) + '">' + esc(g.name) + '</option>';
      }).join('');
      if (catalog[0]) document.getElementById('ce-forge-desc').textContent = catalog[0].desc;
    }).catch(function (e) {
      document.getElementById('ce-forge-out').textContent = 'Catalog failed: ' + e;
    });
  }

  function renderSwatches(result) {
    var box = document.getElementById('ce-forge-swatches');
    box.innerHTML = '';
    if (!result || result.kind !== 'palette' || !result.swatches) return;
    result.swatches.forEach(function (s) {
      var chip = el('div', 'ce2-swatch');
      var block = el('div', 'ce2-swatch-block'); block.style.background = s.hex;
      chip.appendChild(block);
      chip.appendChild(el('div', 'ce2-swatch-name', s.role + ' ' + s.hex));
      box.appendChild(chip);
    });
    if (result.usage) box.appendChild(el('div', 'ce2-sub', result.usage));
  }

  function generate() {
    var kind = document.getElementById('ce-forge-kind').value;
    var seedRaw = document.getElementById('ce-forge-seed').value.trim();
    var seed = /^-?\d+$/.test(seedRaw) ? parseInt(seedRaw, 10) : (seedRaw || 1);
    var params = {};
    var raw = document.getElementById('ce-forge-params').value.trim();
    if (raw) {
      try { params = JSON.parse(raw); }
      catch (e) {
        document.getElementById('ce-forge-out').textContent = 'Params JSON error: ' + e.message;
        return;
      }
    }
    var out = document.getElementById('ce-forge-out');
    out.textContent = 'Forging…';
    api('/api/forge/generate', { kind: kind, seed: seed, params: params }).then(function (d) {
      out.textContent = JSON.stringify(d, null, 2);
      document.dispatchEvent(new CustomEvent('citadel:forge', { detail: { kind: kind } }));
      renderSwatches(d);
      history.unshift(kind + ' seed=' + seed);
      document.getElementById('ce-forge-history').textContent = history.slice(0, 5).join(' · ') || '—';
    }).catch(function (e) { out.textContent = 'Generate failed: ' + e; });
  }

  function daily() {
    var out = document.getElementById('ce-forge-out');
    out.textContent = 'Rolling today\'s challenge…';
    api('/api/forge/daily').then(function (d) {
      out.textContent = JSON.stringify(d, null, 2);
      renderSwatches(d.palette);
      document.dispatchEvent(new CustomEvent('citadel:daily', { detail: { date: d.date } }));
    }).catch(function (e) { out.textContent = 'Daily challenge failed: ' + e; });
  }
  function saveToVault() {
    var txt = document.getElementById('ce-forge-out').textContent;
    var stamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, '-');
    fetch('/api/citadel/vault/write', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path: 'Notes/Forge-' + stamp + '.md', content: '# Forge output\n\n```json\n' + txt.slice(0, 20000) + '\n```\n' }) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        document.getElementById('ce-forge-history').textContent = d.ok === false ? ('Vault save failed: ' + (d.error || '')) : 'Saved to vault: ' + (d.path || 'Notes/Forge-' + stamp + '.md');
        if (d.ok !== false) document.dispatchEvent(new CustomEvent('citadel:save', { detail: { kind: 'forge-vault' } }));
      }).catch(function (e) { document.getElementById('ce-forge-history').textContent = 'Vault save failed: ' + e; });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }

  window.CitadelForge = { ready: true, open: open, close: close, generate: generate };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab);
  else ensureFab();
})();
