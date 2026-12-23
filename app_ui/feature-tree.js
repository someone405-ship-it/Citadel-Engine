/** Citadel Engine — OpenSidian-linked feature tree (what was added + connections) */
(function () {
  'use strict';

  function css() {
    if (document.getElementById('ce-feature-tree-css')) return;
    const s = document.createElement('style');
    s.id = 'ce-feature-tree-css';
    s.textContent = `
      .ce-ft-panel { padding: 16px; max-width: 820px; margin: 0 auto; color: #e2e8f0;
        font-family: ui-sans-serif, system-ui, Segoe UI, Roboto, sans-serif; }
      .ce-ft-panel h2 { margin: 0 0 6px; font-size: 1.3rem; }
      .ce-ft-panel p { color: #94a3b8; line-height: 1.45; }
      .ce-ft-card { margin-top: 12px; padding: 14px; border-radius: 14px;
        background: linear-gradient(145deg, rgba(99,102,241,.14), rgba(16,185,129,.10));
        border: 1px solid rgba(148,163,184,.28); }
      .ce-ft-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
      .ce-ft-row input, .ce-ft-row select {
        flex: 1; min-width: 120px; border-radius: 10px; border: 1px solid #334155;
        background: #0f172a; color: #e2e8f0; padding: 8px 10px; }
      .ce-ft-row button {
        cursor: pointer; border: 0; border-radius: 10px; padding: 8px 14px;
        font-weight: 600; font-size: 13px; color: #fff;
        background: linear-gradient(135deg, #6366f1, #10b981); }
      .ce-ft-tree {
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 12px; white-space: pre; background: #020617; border-radius: 10px;
        padding: 12px; margin-top: 12px; max-height: 320px; overflow: auto; color: #a7f3d0; }
      .ce-ft-meta { font-size: 12px; color: #94a3b8; margin-top: 8px; }
    `;
    document.head.appendChild(s);
  }

  function injectNav() {
    const nav = document.getElementById('side-nav') || document.querySelector('.side-nav');
    if (!nav || nav.querySelector('[data-view="featuretree"]')) return;
    const btn = document.createElement('button');
    btn.className = 'nav-item unified-nav-item';
    btn.type = 'button';
    btn.setAttribute('data-view', 'featuretree');
    btn.innerHTML = `
      <span class="nav-ic"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v6"/><circle cx="12" cy="12" r="3"/><path d="M6.5 18a6 6 0 0 1 11 0"/><path d="M4 12h4M16 12h4"/></svg></span>
      <span class="nav-text"><span class="nav-title">Feature Tree</span><span class="nav-sub">ADDED · LINKS · OPENSIDIAN</span></span>
      <span class="nav-pill" aria-hidden="true"></span>`;
    const after = nav.querySelector('[data-view="obsidian"]') || nav.querySelector('[data-view="sculta"]');
    if (after && after.nextSibling) nav.insertBefore(btn, after.nextSibling);
    else nav.appendChild(btn);
    btn.addEventListener('click', () => show(true));
  }

  function panel() {
    let el = document.getElementById('ce-feature-tree-view');
    if (el) return el;
    el = document.createElement('div');
    el.id = 'ce-feature-tree-view';
    el.className = 'ce-ft-panel';
    el.hidden = true;
    el.innerHTML = `
      <h2>Feature Tree</h2>
      <p>Track what was added to the game, how systems connect, and sync to OpenSidian (<code>Systems-Map.md</code> + feature notes with <code>[[links]]</code> for Graph view).</p>
      <div class="ce-ft-card">
        <div class="ce-ft-row">
          <input id="ce-ft-name" placeholder="Feature name (e.g. Combat, Inventory)" />
          <select id="ce-ft-cat">
            <option value="system">system</option>
            <option value="ui">ui</option>
            <option value="data">data</option>
            <option value="audio">audio</option>
            <option value="world">world</option>
            <option value="net">net</option>
          </select>
          <button type="button" id="ce-ft-add">Add feature</button>
        </div>
        <div class="ce-ft-row">
          <input id="ce-ft-from" placeholder="From feature (name or id)" />
          <input id="ce-ft-to" placeholder="To feature (name or id)" />
          <select id="ce-ft-rel">
            <option value="depends_on">depends_on</option>
            <option value="uses">uses</option>
            <option value="feeds">feeds</option>
            <option value="triggers">triggers</option>
          </select>
          <button type="button" id="ce-ft-link">Connect</button>
        </div>
        <div class="ce-ft-row">
          <button type="button" id="ce-ft-refresh">Refresh</button>
          <button type="button" id="ce-ft-sync">Sync to OpenSidian</button>
        </div>
        <div class="ce-ft-meta" id="ce-ft-meta">—</div>
        <div class="ce-ft-tree" id="ce-ft-tree">Loading…</div>
      </div>`;
    (document.querySelector('.app-shell') || document.body).appendChild(el);
    el.querySelector('#ce-ft-add').addEventListener('click', addFeature);
    el.querySelector('#ce-ft-link').addEventListener('click', connect);
    el.querySelector('#ce-ft-refresh').addEventListener('click', load);
    el.querySelector('#ce-ft-sync').addEventListener('click', sync);
    return el;
  }

  function renderTree(data) {
    const tree = data.tree || [];
    const edges = data.edges || [];
    const byId = {};
    (data.features || []).forEach((f) => { byId[f.id] = f; });
    const lines = ['Game / Experience'];
    function walk(node, prefix, last) {
      const branch = last ? '└── ' : '├── ';
      lines.push(prefix + branch + node.name + ' [' + (node.category || 'system') + ' · ' + (node.status || 'added') + ']');
      const kids = node.children || [];
      const next = prefix + (last ? '    ' : '│   ');
      kids.forEach((k, i) => walk(k, next, i === kids.length - 1));
    }
    tree.forEach((n, i) => walk(n, '', i === tree.length - 1));
    if (edges.length) {
      lines.push('', 'Connections');
      edges.forEach((e) => {
        const a = (byId[e.from] || {}).name || e.from;
        const b = (byId[e.to] || {}).name || e.to;
        lines.push('  ' + a + ' —' + (e.relation || 'depends_on') + '→ ' + b);
      });
    }
    return lines.join('\n');
  }

  async function load() {
    const treeEl = document.getElementById('ce-ft-tree');
    const meta = document.getElementById('ce-ft-meta');
    try {
      const res = await fetch('/api/feature-tree', { cache: 'no-store' });
      const data = await res.json();
      if (treeEl) treeEl.textContent = data.ok === false ? (data.error || 'Error') : renderTree(data);
      if (meta) meta.textContent = (data.feature_count || 0) + ' features · ' + (data.edge_count || 0) + ' links · vault: ' + (data.vault_note || 'Systems-Map.md');
    } catch (e) {
      if (treeEl) treeEl.textContent = String(e.message || e);
    }
  }

  async function addFeature() {
    const name = (document.getElementById('ce-ft-name') || {}).value || '';
    const category = (document.getElementById('ce-ft-cat') || {}).value || 'system';
    await fetch('/api/feature-tree/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, category, status: 'added', added_by: 'user' }),
    });
    load();
  }

  async function connect() {
    const from = (document.getElementById('ce-ft-from') || {}).value || '';
    const to = (document.getElementById('ce-ft-to') || {}).value || '';
    const relation = (document.getElementById('ce-ft-rel') || {}).value || 'depends_on';
    await fetch('/api/feature-tree/connect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from, to, relation }),
    });
    load();
  }

  async function sync() {
    await fetch('/api/feature-tree/sync-vault', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
    load();
  }

  function show(on) {
    css();
    const el = panel();
    el.hidden = !on;
    if (on) {
      document.querySelectorAll('.nav-item').forEach((n) => n.classList.toggle('active', n.getAttribute('data-view') === 'featuretree'));
      load();
    }
  }

  function boot() {
    css();
    injectNav();
    panel();
    document.addEventListener('click', (ev) => {
      const t = ev.target && ev.target.closest && ev.target.closest('[data-view="featuretree"]');
      if (t) { ev.preventDefault(); show(true); }
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  setTimeout(injectNav, 2000);
})();
