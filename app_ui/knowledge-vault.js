/* Citadel Knowledge Vault (2.1.0) — local facts fed into chat prompts. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(body) {
    var opts = { cache: 'no-store', headers: { 'Content-Type': 'application/json' } };
    if (body) { opts.method = 'POST'; opts.body = JSON.stringify(body); }
    return fetch('/api/chat/knowledge', opts).then(function (r) { return r.json(); });
  }
  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-kv-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Knowledge Vault</h2><div class="ce2-sub">Local facts retrieved into prompts (not model training)</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-kv-close">Close</button></div>' +
      '<div class="ce2-body"><form id="ce-kv-form">' +
      '<label class="ce2-label">Title <input id="ce-kv-title" class="ce2-input" required maxlength="140" placeholder="e.g. Boss arena layout rule"></label>' +
      '<label class="ce2-label">Fact <textarea id="ce-kv-content" class="ce2-input" rows="4" required maxlength="24000" placeholder="Write facts the connected model should remember…"></textarea></label>' +
      '<label class="ce2-label">Tags (comma separated) <input id="ce-kv-tags" class="ce2-input" placeholder="roblox, architecture"></label>' +
      '<div class="ce2-row"><button type="submit" class="ce2-btn primary">Save knowledge</button><span class="ce2-sub" id="ce-kv-status"></span></div></form>' +
      '<div class="ce2-label">Saved knowledge <span id="ce-kv-count"></span></div><div class="ce2-grid" id="ce-kv-list"></div></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-kv-close').addEventListener('click', close);
    document.getElementById('ce-kv-form').addEventListener('submit', function (e) {
      e.preventDefault();
      var tags = document.getElementById('ce-kv-tags').value.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
      api({ action: 'save', title: document.getElementById('ce-kv-title').value, content: document.getElementById('ce-kv-content').value, tags: tags })
        .then(function (d) {
          document.getElementById('ce-kv-status').textContent = d.ok === false ? (d.error || 'Save failed') : 'Saved.';
          if (d.ok !== false) { document.dispatchEvent(new CustomEvent('citadel:save', { detail: { kind: 'vault' } })); load(); }
        }).catch(function (err) { document.getElementById('ce-kv-status').textContent = String(err); });
    });
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-kv-fab')) return;
    var fab = el('button', 'ce2-fab', '🧠'); fab.id = 'ce-kv-fab'; fab.type = 'button';
    fab.title = 'Knowledge Vault'; fab.setAttribute('aria-label', 'Open Knowledge Vault'); fab.style.bottom = '110px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var list = document.getElementById('ce-kv-list');
    return api().then(function (d) {
      var items = d.items || [];
      document.getElementById('ce-kv-count').textContent = '(' + items.length + ')';
      list.innerHTML = '';
      if (!items.length) { list.appendChild(el('div', 'ce2-sub', 'No knowledge entries yet.')); return; }
      items.forEach(function (it) {
        var c = el('div', 'ce2-card');
        c.appendChild(el('div', 't', it.title || '(untitled)'));
        c.appendChild(el('div', 'd', it.content || ''));
        var row = el('div', 'ce2-row'); row.style.marginTop = '8px';
        var tog = el('button', 'ce2-btn', it.enabled === false ? 'Enable' : 'Disable');
        tog.type = 'button';
        tog.addEventListener('click', function () { api({ action: 'toggle', id: it.id }).then(load); });
        var del = el('button', 'ce2-btn', 'Delete'); del.type = 'button';
        del.addEventListener('click', function () { api({ action: 'delete', id: it.id }).then(load); });
        row.appendChild(tog); row.appendChild(del);
        if (it.tags && it.tags.length) row.appendChild(el('span', 'ce2-chip', it.tags.join(', ')));
        c.appendChild(row); list.appendChild(c);
      });
    }).catch(function (e) { list.innerHTML = ''; list.appendChild(el('div', 'ce2-sub', 'Load failed: ' + e)); });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelKnowledgeVault = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
