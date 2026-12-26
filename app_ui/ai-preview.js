/* Citadel AI Preview (2.2.0) — watch what agents are building:
   Sculta (built-in 3D) projects on the left, OpenSidian vault connection
   graph with per-note purpose in the middle, live activity + Studio MCP
   status on the right. Original code. Polls only while open. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(path) { return fetch(path, { cache: 'no-store' }).then(function (r) { return r.json(); }); }
  var root = null, timer = null, graph = { nodes: [], edges: [] }, selected = null;

  function ensureFab() {
    if (document.getElementById('ce-preview-fab')) return;
    var fab = el('button', 'ce2-fab', '👁'); fab.id = 'ce-preview-fab'; fab.type = 'button';
    fab.title = 'AI Preview — Sculta + OpenSidian live'; fab.setAttribute('aria-label', 'Open AI Preview'); fab.style.bottom = '432px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }

  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-preview-root'; root.setAttribute('hidden', '');
    root.innerHTML =
      '<div class="ce2-panel ce-prev-panel"><div class="ce2-head"><div><h2>👁 AI Preview</h2><div class="ce2-sub">What agents are making right now — Sculta (built-in 3D) · OpenSidian connections · activity</div></div><div class="ce2-sp"></div>' +
      '<span class="ce2-pill warn" id="ce-prev-studio">Studio MCP …</span><button type="button" class="ce2-btn" id="ce-prev-wait">Wait for Studio</button>' +
      '<button type="button" class="ce2-btn" id="ce-prev-refresh">↻</button><button type="button" class="ce2-btn" id="ce-prev-close">Close</button></div>' +
      '<div class="ce-prev-grid">' +
      '<section class="ce-prev-col"><div class="ce2-label">Sculta — built-in 3D</div><div id="ce-prev-sculta" class="ce-prev-list"></div>' +
      '<div class="ce2-label" style="margin-top:10px">Script preview</div><pre class="ce2-pre ce-prev-script" id="ce-prev-script">Pick a Sculta project to preview its script here — this is what the AI is building.</pre></section>' +
      '<section class="ce-prev-col ce-prev-main"><div class="ce2-label">OpenSidian — what connects to what, and why</div>' +
      '<div id="ce-prev-graph" class="ce-prev-graph"></div>' +
      '<div class="ce-prev-purpose" id="ce-prev-purpose">Click a node to see its purpose and neighbours.</div></section>' +
      '<section class="ce-prev-col"><div class="ce2-label">Live agent activity</div><div id="ce-prev-activity" class="ce-prev-list"></div>' +
      '<div class="ce2-label" style="margin-top:10px">Current task</div><div id="ce-prev-task" class="ce2-sub">—</div></section>' +
      '</div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-prev-close').addEventListener('click', close);
    document.getElementById('ce-prev-refresh').addEventListener('click', load);
    document.getElementById('ce-prev-wait').addEventListener('click', function () {
      var st = document.getElementById('ce-prev-studio'); st.textContent = 'Waiting for Studio…';
      fetch('/api/studio/wait', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' })
        .then(function (r) { return r.json(); }).then(load).catch(load);
    });
    return root;
  }

  function loadScultaProject(name) {
    var pre = document.getElementById('ce-prev-script');
    pre.textContent = 'Loading ' + name + '/main.sculta …';
    api('/api/unified/sculta/read?project=' + encodeURIComponent(name)).then(function (d) {
      pre.textContent = d.script ? d.script.slice(0, 6000) : (d.error || 'No script yet — the agent has not written one.');
    }).catch(function (e) { pre.textContent = 'Preview failed: ' + e; });
  }

  function renderSculta(data) {
    var box = document.getElementById('ce-prev-sculta');
    box.innerHTML = '';
    var projects = (data && data.projects) || [];
    if (!projects.length) { box.appendChild(el('div', 'ce2-sub', 'No Sculta projects yet. Ask an agent to build in Sculta and it appears here live.')); return; }
    projects.forEach(function (p) {
      var row = el('button', 'ce2-btn ce-prev-proj', '🧊 ' + p.name + '  (' + (p.files || []).length + ' files)');
      row.type = 'button';
      row.addEventListener('click', function () { loadScultaProject(p.name); });
      box.appendChild(row);
    });
    if (projects[0]) loadScultaProject(projects[0].name);
  }

  function renderGraph() {
    var box = document.getElementById('ce-prev-graph');
    box.innerHTML = '';
    var nodes = graph.nodes.slice(0, 48);
    if (!nodes.length) { box.appendChild(el('div', 'ce2-sub', 'Vault is empty — connections appear as agents write notes.')); return; }
    var W = 640, H = 380, cx = W / 2, cy = H / 2, R = Math.min(W, H) / 2 - 46;
    var pos = {};
    nodes.forEach(function (n, i) {
      var a = (i / Math.max(1, nodes.length)) * Math.PI * 2 - Math.PI / 2;
      var r = nodes.length > 1 ? R : 0;
      pos[n.id] = { x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r };
    });
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.setAttribute('class', 'ce-prev-svg');
    (graph.edges || []).forEach(function (e) {
      var a = pos[e.source], b = pos[e.target];
      if (!a || !b) return;
      var line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
      line.setAttribute('x1', a.x); line.setAttribute('y1', a.y);
      line.setAttribute('x2', b.x); line.setAttribute('y2', b.y);
      line.setAttribute('class', 'ce-prev-edge ' + (e.kind === 'missing_link' ? 'missing' : e.kind === 'uses_module' ? 'module' : ''));
      svg.appendChild(line);
    });
    nodes.forEach(function (n) {
      var g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
      g.setAttribute('class', 'ce-prev-node ' + n.type + (selected === n.id ? ' sel' : ''));
      var c = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
      c.setAttribute('cx', pos[n.id].x); c.setAttribute('cy', pos[n.id].y);
      c.setAttribute('r', n.type === 'module' ? 13 : n.type === 'missing' ? 9 : 11);
      g.appendChild(c);
      var t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('x', pos[n.id].x); t.setAttribute('y', pos[n.id].y - 16);
      t.textContent = (n.title || n.id).slice(0, 22);
      g.appendChild(t);
      g.addEventListener('click', function () { selected = n.id; renderGraph(); renderPurpose(n); });
      svg.appendChild(g);
    });
    box.appendChild(svg);
    var stats = graph.stats || {};
    box.appendChild(el('div', 'ce2-sub', (stats.notes || 0) + ' notes · ' + (stats.modules || 0) + ' script modules · ' +
      (stats.missing || 0) + ' missing links · ' + (stats.edges || 0) + ' connections'));
  }

  function renderPurpose(node) {
    var box = document.getElementById('ce-prev-purpose');
    box.innerHTML = '';
    box.appendChild(el('div', 'ce-prev-purpose-title', (node.type === 'module' ? '🧩 ' : node.type === 'missing' ? '⚠ ' : '📄 ') + (node.title || node.id)));
    box.appendChild(el('div', 'ce-prev-purpose-body', node.purpose || 'No purpose recorded.'));
    var meta = [];
    if (node.tags && node.tags.length) meta.push('tags: ' + node.tags.join(', '));
    meta.push('links in: ' + (node.links_in || 0) + ' · links out: ' + (node.links_out || 0));
    var neigh = (graph.edges || []).filter(function (e) { return e.source === node.id || e.target === node.id; })
      .map(function (e) { return e.source === node.id ? ('→ ' + e.target) : ('← ' + e.source); });
    box.appendChild(el('div', 'ce2-sub', meta.join('  ·  ') + (neigh.length ? '\n' + neigh.slice(0, 8).join('\n') : '')));
  }

  function renderActivity(items) {
    var box = document.getElementById('ce-prev-activity');
    box.innerHTML = '';
    if (!items || !items.length) { box.appendChild(el('div', 'ce2-sub', 'No activity yet — send a task to any agent tab.')); return; }
    items.slice().reverse().forEach(function (it) {
      var label = [it.tool || it.name || it.kind || 'activity', it.status || '', it.message || it.text || '']
        .filter(Boolean).join(' · ');
      box.appendChild(el('div', 'ce-prev-act', label.slice(0, 180)));
    });
  }

  function load() {
    ensureRoot();
    return Promise.all([
      api('/api/preview/ai-state').catch(function () { return {}; }),
      api('/api/vault/connections?limit=300').catch(function () { return { nodes: [], edges: [] }; })
    ]).then(function (r) {
      var state = r[0];
      graph = r[1] || { nodes: [], edges: [] };
      var pill = document.getElementById('ce-prev-studio');
      var st = state.studio || {};
      pill.textContent = st.connected ? '● Studio MCP connected' : '○ Studio MCP waiting';
      pill.className = 'ce2-pill ' + (st.connected ? '' : 'warn');
      renderSculta(state.sculta);
      renderGraph();
      renderActivity(state.activity);
      var task = state.state && state.state.currentTask;
      document.getElementById('ce-prev-task').textContent = task ? JSON.stringify(task).slice(0, 300) : 'No current task.';
    });
  }

  function open() {
    ensureFab(); ensureRoot();
    root.removeAttribute('hidden'); root.classList.add('is-open');
    load();
    clearInterval(timer);
    timer = setInterval(load, 3000);
  }
  function close() {
    if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); }
    clearInterval(timer); timer = null;
  }
  window.CitadelAiPreview = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
