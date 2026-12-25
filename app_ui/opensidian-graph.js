/* Citadel Engine — OpenSidian Studio
   Shows which scripts/systems connect to which, what each does,
   with small ? help buttons. Black/gray HUD. */
(function () {
  'use strict';

  var overlay = null;
  var canvas = null;
  var ctx = null;
  var selected = null;
  var tipEl = null;

  var nodes = [
    { id: 'app_py', label: 'app.py', kind: 'script', role: 'Desktop HTTP shell', blurb: 'Main local server. Serves the UI, APIs, and static files for CitadelEngine.vbs.' },
    { id: 'bridge', label: 'bridge.py', kind: 'script', role: 'Agent bridge', blurb: 'Talks to AI providers and routes tool calls between the UI and backend skills.' },
    { id: 'studio_mcp', label: 'studio_access / MCP', kind: 'script', role: 'Roblox Studio MCP', blurb: 'MCP tools that read and write Roblox Studio (instances, scripts, selection).' },
    { id: 'citadel_kit', label: 'citadel_kit.py', kind: 'script', role: 'Luau audit kit', blurb: 'Audits and scaffolds Luau modules for safer Roblox project changes.' },
    { id: 'sculta_js', label: 'sculta-studio.js', kind: 'script', role: 'Live 3D viewport', blurb: 'In-app 3D studio: orbit, wireframe, and AI/quick-build geometry preview.' },
    { id: 'opensidian_js', label: 'opensidian-graph.js', kind: 'script', role: 'This graph UI', blurb: 'Draws the connection map and explains what each script links to.' },
    { id: 'crt', label: 'crt-startup.js', kind: 'script', role: 'Boot animation', blurb: 'Plays the cinematic intro video, then reveals the main shell.' },
    { id: 'direct_browser', label: 'direct_browser.py', kind: 'script', role: 'Browser CDP', blurb: 'Launches and controls a browser via Chrome DevTools Protocol (no extension).' },
    { id: 'providers', label: 'citadel_providers.py', kind: 'script', role: 'Provider registry', blurb: 'Registers Claude, ChatGPT, Gemini and other model endpoints for the bridge.' },
    { id: 'engines', label: 'engines.js / registry', kind: 'script', role: 'Engine cards', blurb: 'Discovers Sculta, OpenSidian, Roblox, Unity… and opens the right workspace.' },
    { id: 'vbs', label: 'CitadelEngine.vbs', kind: 'launcher', role: 'Windows launcher', blurb: 'Starts pythonw with no console window and boots the desktop UI.' },
    { id: 'roblox', label: 'Roblox Studio', kind: 'external', role: 'Target editor', blurb: 'External app that receives builds, scripts, and selection changes from MCP.' }
  ];

  var EDGE_HELP = {
    serves: 'HTTP serves UI assets and APIs to the browser shell.',
    boots: 'Launcher starts the Python process that runs the shell.',
    routes: 'Forwards chat/tool requests between UI and providers.',
    uses: 'Calls into this module for a specific capability.',
    audits: 'Runs Luau checks before applying Studio changes.',
    pushes: 'Sends geometry or scripts toward Roblox Studio.',
    opens: 'UI button / nav opens this in-app studio overlay.',
    plays: 'Startup sequence plays media then hands off to main UI.',
    controls: 'CDP automation drives browser tabs for providers.',
    registers: 'Adds model endpoints the bridge can call.',
    maps: 'Shows links between scripts for debugging connectivity.'
  };

  var edges = [
    { from: 'vbs', to: 'app_py', kind: 'boots' },
    { from: 'app_py', to: 'crt', kind: 'serves' },
    { from: 'app_py', to: 'sculta_js', kind: 'serves' },
    { from: 'app_py', to: 'opensidian_js', kind: 'serves' },
    { from: 'app_py', to: 'engines', kind: 'serves' },
    { from: 'app_py', to: 'bridge', kind: 'uses' },
    { from: 'bridge', to: 'providers', kind: 'routes' },
    { from: 'bridge', to: 'studio_mcp', kind: 'uses' },
    { from: 'bridge', to: 'direct_browser', kind: 'uses' },
    { from: 'studio_mcp', to: 'roblox', kind: 'pushes' },
    { from: 'studio_mcp', to: 'citadel_kit', kind: 'audits' },
    { from: 'sculta_js', to: 'roblox', kind: 'pushes' },
    { from: 'engines', to: 'sculta_js', kind: 'opens' },
    { from: 'engines', to: 'opensidian_js', kind: 'opens' },
    { from: 'crt', to: 'engines', kind: 'plays' },
    { from: 'direct_browser', to: 'providers', kind: 'controls' },
    { from: 'providers', to: 'bridge', kind: 'registers' },
    { from: 'opensidian_js', to: 'app_py', kind: 'maps' }
  ];

  var velocities = {};
  nodes.forEach(function (n, i) {
    var a = (i / nodes.length) * Math.PI * 2;
    n.x = Math.cos(a) * 200;
    n.y = Math.sin(a) * 150;
    velocities[n.id] = { vx: 0, vy: 0 };
  });

  function nodeById(id) { return nodes.find(function (n) { return n.id === id; }); }
  function colorFor(kind) {
    if (kind === 'launcher') return '#c8cdd6';
    if (kind === 'external') return '#9aa3b0';
    return '#7a8494';
  }
  function simulate() {
    var i, j, a, b, dx, dy, dist, f;
    for (i = 0; i < nodes.length; i++) {
      for (j = i + 1; j < nodes.length; j++) {
        a = nodes[i]; b = nodes[j];
        dx = a.x - b.x; dy = a.y - b.y;
        dist = Math.sqrt(dx * dx + dy * dy) || 1;
        f = 1400 / (dist * dist);
        velocities[a.id].vx += (dx / dist) * f;
        velocities[a.id].vy += (dy / dist) * f;
        velocities[b.id].vx -= (dx / dist) * f;
        velocities[b.id].vy -= (dy / dist) * f;
      }
    }
    edges.forEach(function (e) {
      a = nodeById(e.from); b = nodeById(e.to);
      if (!a || !b) return;
      dx = b.x - a.x; dy = b.y - a.y;
      dist = Math.sqrt(dx * dx + dy * dy) || 1;
      f = (dist - 150) * 0.018;
      velocities[a.id].vx += (dx / dist) * f;
      velocities[a.id].vy += (dy / dist) * f;
      velocities[b.id].vx -= (dx / dist) * f;
      velocities[b.id].vy -= (dy / dist) * f;
    });
    nodes.forEach(function (n) {
      var v = velocities[n.id];
      v.vx += -n.x * 0.002; v.vy += -n.y * 0.002;
      v.vx *= 0.84; v.vy *= 0.84;
      n.x += v.vx; n.y += v.vy;
    });
  }
  function isConnected(a, b) {
    if (!a || !b) return false;
    return edges.some(function (e) {
      return (e.from === a.id && e.to === b.id) || (e.to === a.id && e.from === b.id);
    });
  }
  function connectionsOf(node) {
    return edges.filter(function (e) {
      return e.from === node.id || e.to === node.id;
    }).map(function (e) {
      var otherId = e.from === node.id ? e.to : e.from;
      var dir = e.from === node.id ? 'out' : 'in';
      return { edge: e, other: nodeById(otherId), dir: dir };
    });
  }
  function draw() {
    if (!canvas || !ctx) return;
    var dpr = window.devicePixelRatio || 1;
    var rect = canvas.getBoundingClientRect();
    var w = Math.max(1, Math.floor(rect.width * dpr));
    var h = Math.max(1, Math.floor(rect.height * dpr));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#07090d';
    ctx.fillRect(0, 0, w, h);
    var cx = w / 2, cy = h / 2;
    simulate();
    edges.forEach(function (e) {
      var a = nodeById(e.from), b = nodeById(e.to);
      if (!a || !b) return;
      var active = selected && (selected.id === a.id || selected.id === b.id);
      ctx.strokeStyle = active ? 'rgba(220,225,235,0.55)' : 'rgba(140,150,165,0.2)';
      ctx.lineWidth = active ? 2 : 1;
      ctx.beginPath();
      ctx.moveTo(cx + a.x, cy + a.y);
      ctx.lineTo(cx + b.x, cy + b.y);
      ctx.stroke();
    });
    nodes.forEach(function (n) {
      var x = cx + n.x, y = cy + n.y;
      var r = selected && selected.id === n.id ? 15 : 11;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = colorFor(n.kind);
      ctx.globalAlpha = selected && selected.id !== n.id && !isConnected(selected, n) ? 0.32 : 0.95;
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.strokeStyle = 'rgba(230,235,245,0.32)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = '#d8dee8';
      ctx.font = '11px Segoe UI, system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(n.label, x, y + r + 14);
    });
    requestAnimationFrame(draw);
  }
  function hideTip() { if (tipEl) tipEl.hidden = true; }
  function showTip(anchor, text) {
    if (!tipEl) return;
    tipEl.textContent = text;
    tipEl.hidden = false;
    var r = anchor.getBoundingClientRect();
    var left = Math.min(window.innerWidth - 280, Math.max(12, r.left));
    var top = r.bottom + 8;
    if (top + 80 > window.innerHeight) top = Math.max(12, r.top - 80);
    tipEl.style.left = left + 'px';
    tipEl.style.top = top + 'px';
  }
  function escapeHtml(s) {
    return String(s || '').replace(/[&<>"']/g, function (ch) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
    });
  }
  function escapeAttr(s) { return escapeHtml(s).replace(/\n/g, ' '); }
  function short(s, n) { s = String(s || ''); return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function selectNode(node) {
    selected = node;
    var title = document.getElementById('opensidian-selected-title');
    var meta = document.getElementById('opensidian-selected-meta');
    var list = document.getElementById('opensidian-links');
    if (!title || !meta || !list) return;
    if (!node) {
      title.textContent = 'Nothing selected';
      meta.textContent = 'Click a node to see which scripts connect and what they do.';
      list.innerHTML = '';
      return;
    }
    title.innerHTML = '<span>' + node.label + '</span><button type="button" class="opensidian-q" data-tip="' + escapeAttr(node.blurb) + '" title="What is this?">?</button>';
    meta.textContent = node.role + ' · ' + node.kind + ' · ' + connectionsOf(node).length + ' links';
    list.innerHTML = connectionsOf(node).map(function (c) {
      var help = EDGE_HELP[c.edge.kind] || 'Linked connection.';
      var arrow = c.dir === 'out' ? '→' : '←';
      return '<div class="opensidian-link-row" data-node="' + c.other.id + '">' +
        '<div class="opensidian-link-main">' +
        '<span class="opensidian-link-arrow">' + arrow + '</span>' +
        '<span class="opensidian-link-name">' + c.other.label + '</span>' +
        '<span class="kind">' + c.edge.kind + '</span>' +
        '<button type="button" class="opensidian-q" data-tip="' + escapeAttr(help + ' Target: ' + c.other.blurb) + '" title="What does this link do?">?</button>' +
        '</div>' +
        '<div class="opensidian-link-desc">' + escapeHtml(c.other.role) + ' — ' + escapeHtml(short(c.other.blurb, 72)) + '</div>' +
        '</div>';
    }).join('') || '<div class="opensidian-selected-meta">No links.</div>';
    list.querySelectorAll('[data-node]').forEach(function (row) {
      row.addEventListener('click', function (ev) {
        if (ev.target.closest && ev.target.closest('.opensidian-q')) return;
        selectNode(nodeById(row.getAttribute('data-node')));
      });
    });
    wireTips(title.parentElement || title);
    wireTips(list);
  }
  function wireTips(root) {
    if (!root) return;
    root.querySelectorAll('.opensidian-q').forEach(function (btn) {
      if (btn.dataset.tipBound) return;
      btn.dataset.tipBound = '1';
      btn.addEventListener('click', function (e) {
        e.preventDefault(); e.stopPropagation();
        showTip(btn, btn.getAttribute('data-tip') || '');
      });
      btn.addEventListener('mouseenter', function () { showTip(btn, btn.getAttribute('data-tip') || ''); });
      btn.addEventListener('mouseleave', hideTip);
    });
  }
  function hitTest(clientX, clientY) {
    var rect = canvas.getBoundingClientRect();
    var x = (clientX - rect.left) * (canvas.width / rect.width);
    var y = (clientY - rect.top) * (canvas.height / rect.height);
    var cx = canvas.width / 2, cy = canvas.height / 2;
    var dpr = window.devicePixelRatio || 1;
    for (var i = nodes.length - 1; i >= 0; i--) {
      var n = nodes[i];
      var dx = x - (cx + n.x);
      var dy = y - (cy + n.y);
      if (dx * dx + dy * dy < 18 * 18 * dpr * dpr) return n;
    }
    return null;
  }
  function ensure() {
    if (overlay) return overlay;
    overlay = document.createElement('div');
    overlay.id = 'opensidian-overlay';
    overlay.className = 'opensidian-overlay';
    overlay.hidden = true;
    overlay.innerHTML =
      '<div class="opensidian-shell" role="dialog" aria-label="OpenSidian Studio">' +
      '  <div class="opensidian-top">' +
      '    <div><h2>OpenSidian Studio</h2><p class="sub">Citadel Engine · script links &amp; what they do</p></div>' +
      '    <div class="opensidian-top-actions">' +
      '      <button type="button" class="opensidian-chip" id="opensidian-fit">Fit</button>' +
      '      <button type="button" class="opensidian-chip" id="opensidian-relayout">Relayout</button>' +
      '      <button type="button" class="opensidian-chip opensidian-close" id="opensidian-close">Close</button>' +
      '    </div>' +
      '  </div>' +
      '  <div class="opensidian-body">' +
      '    <div class="opensidian-graph-wrap"><canvas id="opensidian-graph"></canvas></div>' +
      '    <aside class="opensidian-side">' +
      '      <div class="opensidian-card"><h4>Selected</h4>' +
      '        <div class="opensidian-selected-title" id="opensidian-selected-title">Nothing selected</div>' +
      '        <div class="opensidian-selected-meta" id="opensidian-selected-meta">Click a node to see connections.</div>' +
      '      </div>' +
      '      <div class="opensidian-card"><h4>Connections</h4><div class="opensidian-links" id="opensidian-links"></div></div>' +
      '      <div class="opensidian-card"><h4>Legend</h4>' +
      '        <div class="opensidian-legend">' +
      '          <span class="n-script">Script</span>' +
      '          <span class="n-launcher">Launcher</span>' +
      '          <span class="n-external">External</span>' +
      '        </div>' +
      '        <p class="opensidian-help-note">Tap <strong>?</strong> next to any item for a short explanation.</p>' +
      '      </div>' +
      '    </aside>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(overlay);
    tipEl = document.createElement('div');
    tipEl.className = 'opensidian-tooltip';
    tipEl.hidden = true;
    document.body.appendChild(tipEl);
    canvas = document.getElementById('opensidian-graph');
    ctx = canvas.getContext('2d');
    document.getElementById('opensidian-close').addEventListener('click', close);
    document.getElementById('opensidian-relayout').addEventListener('click', function () {
      nodes.forEach(function (n, i) {
        var a = (i / nodes.length) * Math.PI * 2 + Math.random() * 0.2;
        n.x = Math.cos(a) * 200; n.y = Math.sin(a) * 150;
        velocities[n.id] = { vx: 0, vy: 0 };
      });
    });
    document.getElementById('opensidian-fit').addEventListener('click', function () {
      nodes.forEach(function (n) { n.x *= 0.92; n.y *= 0.92; });
    });
    canvas.addEventListener('click', function (e) { selectNode(hitTest(e.clientX, e.clientY)); });
    document.addEventListener('click', function (e) {
      if (!e.target.closest || !e.target.closest('.opensidian-q')) hideTip();
    });
    requestAnimationFrame(draw);
    return overlay;
  }
  function open() { ensure(); overlay.hidden = false; selectNode(nodeById('app_py')); }
  function close() { hideTip(); if (overlay) overlay.hidden = true; }
  window.CitadelOpenSidian = { open: open, close: close };
  function wire() {
    var btn = document.getElementById('citadel-open-obsidian');
    if (btn && !btn.dataset.opensidianBound) {
      btn.dataset.opensidianBound = '1';
      btn.addEventListener('click', function (e) { e.preventDefault(); open(); });
    }
    var launch = document.getElementById('unified-opensidian-launch');
    if (launch && !launch.dataset.opensidianBound) {
      launch.dataset.opensidianBound = '1';
      launch.addEventListener('click', function (e) { e.preventDefault(); open(); });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.engine-open[data-engine="opensidian"]');
    if (t) { e.preventDefault(); open(); }
  });
})();
