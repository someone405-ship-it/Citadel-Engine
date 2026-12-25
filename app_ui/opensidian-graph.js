/* Citadel Engine — OpenSidian Studio connection graph
   Shows what is connected to what (notes, systems, tasks, agents).
   Black/gray Citadel HUD; Obsidian-like graph, not a pixel copy. */
(function () {
  'use strict';

  var overlay = null;
  var canvas = null;
  var ctx = null;
  var selected = null;

  // Seed graph mirroring OpenSidian vault concepts used by Citadel
  var nodes = [
    { id: 'home', label: 'Home', kind: 'note', x: 0, y: 0 },
    { id: 'current', label: 'Current Task', kind: 'task', x: 0, y: 0 },
    { id: 'systems', label: 'Systems Map', kind: 'system', x: 0, y: 0 },
    { id: 'architect', label: 'Architect Agent', kind: 'agent', x: 0, y: 0 },
    { id: 'builder', label: 'Builder Agent', kind: 'agent', x: 0, y: 0 },
    { id: 'sculta', label: 'Sculta Exports', kind: 'system', x: 0, y: 0 },
    { id: 'studio', label: 'Roblox Studio', kind: 'system', x: 0, y: 0 },
    { id: 'decisions', label: 'Decisions Log', kind: 'note', x: 0, y: 0 },
    { id: 'memory', label: 'Project Memory', kind: 'note', x: 0, y: 0 },
    { id: 'skills', label: 'Skills Index', kind: 'note', x: 0, y: 0 }
  ];

  var edges = [
    { from: 'home', to: 'current', kind: 'contains' },
    { from: 'home', to: 'systems', kind: 'contains' },
    { from: 'home', to: 'memory', kind: 'links' },
    { from: 'current', to: 'architect', kind: 'assigned' },
    { from: 'current', to: 'builder', kind: 'assigned' },
    { from: 'architect', to: 'systems', kind: 'writes' },
    { from: 'builder', to: 'sculta', kind: 'exports' },
    { from: 'builder', to: 'studio', kind: 'pushes' },
    { from: 'systems', to: 'studio', kind: 'maps' },
    { from: 'sculta', to: 'studio', kind: 'assets' },
    { from: 'decisions', to: 'current', kind: 'references' },
    { from: 'memory', to: 'decisions', kind: 'links' },
    { from: 'skills', to: 'architect', kind: 'guides' },
    { from: 'skills', to: 'builder', kind: 'guides' }
  ];

  var velocities = {};
  nodes.forEach(function (n, i) {
    var a = (i / nodes.length) * Math.PI * 2;
    n.x = Math.cos(a) * 180;
    n.y = Math.sin(a) * 140;
    velocities[n.id] = { vx: 0, vy: 0 };
  });

  function nodeById(id) {
    return nodes.find(function (n) { return n.id === id; });
  }

  function colorFor(kind) {
    if (kind === 'system') return '#6a90c0';
    if (kind === 'task') return '#90b070';
    if (kind === 'agent') return '#b09070';
    return '#8a9bb0';
  }

  function simulate() {
    var i, j, a, b, dx, dy, dist, f;
    // repulsion
    for (i = 0; i < nodes.length; i++) {
      for (j = i + 1; j < nodes.length; j++) {
        a = nodes[i]; b = nodes[j];
        dx = a.x - b.x; dy = a.y - b.y;
        dist = Math.sqrt(dx * dx + dy * dy) || 1;
        f = 1200 / (dist * dist);
        velocities[a.id].vx += (dx / dist) * f;
        velocities[a.id].vy += (dy / dist) * f;
        velocities[b.id].vx -= (dx / dist) * f;
        velocities[b.id].vy -= (dy / dist) * f;
      }
    }
    // springs
    edges.forEach(function (e) {
      a = nodeById(e.from); b = nodeById(e.to);
      if (!a || !b) return;
      dx = b.x - a.x; dy = b.y - a.y;
      dist = Math.sqrt(dx * dx + dy * dy) || 1;
      f = (dist - 140) * 0.02;
      velocities[a.id].vx += (dx / dist) * f;
      velocities[a.id].vy += (dy / dist) * f;
      velocities[b.id].vx -= (dx / dist) * f;
      velocities[b.id].vy -= (dy / dist) * f;
    });
    // center gravity + damp
    nodes.forEach(function (n) {
      var v = velocities[n.id];
      v.vx += -n.x * 0.002;
      v.vy += -n.y * 0.002;
      v.vx *= 0.85;
      v.vy *= 0.85;
      n.x += v.vx;
      n.y += v.vy;
    });
  }

  function draw() {
    if (!canvas || !ctx) return;
    var dpr = window.devicePixelRatio || 1;
    var rect = canvas.getBoundingClientRect();
    var w = Math.max(1, Math.floor(rect.width * dpr));
    var h = Math.max(1, Math.floor(rect.height * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#07090d';
    ctx.fillRect(0, 0, w, h);

    var cx = w / 2, cy = h / 2;
    simulate();

    // edges
    edges.forEach(function (e) {
      var a = nodeById(e.from), b = nodeById(e.to);
      if (!a || !b) return;
      var active = selected && (selected.id === a.id || selected.id === b.id);
      ctx.strokeStyle = active ? 'rgba(210,220,235,0.55)' : 'rgba(140,155,180,0.22)';
      ctx.lineWidth = active ? 2 : 1;
      ctx.beginPath();
      ctx.moveTo(cx + a.x, cy + a.y);
      ctx.lineTo(cx + b.x, cy + b.y);
      ctx.stroke();
    });

    // nodes
    nodes.forEach(function (n) {
      var x = cx + n.x, y = cy + n.y;
      var r = selected && selected.id === n.id ? 16 : 12;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = colorFor(n.kind);
      ctx.globalAlpha = selected && selected.id !== n.id && !isConnected(selected, n) ? 0.35 : 0.95;
      ctx.fill();
      ctx.globalAlpha = 1;
      ctx.strokeStyle = 'rgba(230,235,245,0.35)';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = '#d8dee8';
      ctx.font = '11px Segoe UI, system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText(n.label, x, y + r + 14);
    });

    requestAnimationFrame(draw);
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
      var other = nodeById(otherId);
      return { edge: e, other: other };
    });
  }

  function selectNode(node) {
    selected = node;
    var title = document.getElementById('opensidian-selected-title');
    var meta = document.getElementById('opensidian-selected-meta');
    var list = document.getElementById('opensidian-links');
    if (!title || !meta || !list) return;
    if (!node) {
      title.textContent = 'Nothing selected';
      meta.textContent = 'Click a node to see what it connects to.';
      list.innerHTML = '';
      return;
    }
    title.textContent = node.label;
    meta.textContent = 'Type: ' + node.kind + ' · ' + connectionsOf(node).length + ' connections';
    list.innerHTML = connectionsOf(node).map(function (c) {
      return '<div class="opensidian-link-row" data-node="' + c.other.id + '">' +
        '<span>' + c.other.label + '</span><span class="kind">' + c.edge.kind + '</span></div>';
    }).join('') || '<div class="opensidian-selected-meta">No links.</div>';
    list.querySelectorAll('[data-node]').forEach(function (row) {
      row.addEventListener('click', function () {
        selectNode(nodeById(row.getAttribute('data-node')));
      });
    });
  }

  function hitTest(clientX, clientY) {
    var rect = canvas.getBoundingClientRect();
    var dpr = window.devicePixelRatio || 1;
    var x = (clientX - rect.left) * (canvas.width / rect.width);
    var y = (clientY - rect.top) * (canvas.height / rect.height);
    var cx = canvas.width / 2, cy = canvas.height / 2;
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
      '    <div><h2>OpenSidian Studio</h2><p class="sub">Citadel Engine · knowledge graph &amp; links</p></div>' +
      '    <button type="button" id="opensidian-close">Close</button>' +
      '  </div>' +
      '  <div class="opensidian-body">' +
      '    <div class="opensidian-graph-wrap"><canvas id="opensidian-graph"></canvas></div>' +
      '    <aside class="opensidian-side">' +
      '      <div class="opensidian-card"><h4>Selected</h4>' +
      '        <div class="opensidian-selected-title" id="opensidian-selected-title">Nothing selected</div>' +
      '        <div class="opensidian-selected-meta" id="opensidian-selected-meta">Click a node to see what it connects to.</div>' +
      '      </div>' +
      '      <div class="opensidian-card"><h4>Connections</h4><div class="opensidian-links" id="opensidian-links"></div></div>' +
      '      <div class="opensidian-card"><h4>Legend</h4>' +
      '        <div class="opensidian-legend">' +
      '          <span class="n-note">Note</span>' +
      '          <span class="n-system">System</span>' +
      '          <span class="n-task">Task</span>' +
      '          <span class="n-agent">Agent</span>' +
      '        </div>' +
      '      </div>' +
      '    </aside>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(overlay);
    canvas = document.getElementById('opensidian-graph');
    ctx = canvas.getContext('2d');
    document.getElementById('opensidian-close').addEventListener('click', close);
    canvas.addEventListener('click', function (e) {
      selectNode(hitTest(e.clientX, e.clientY));
    });
    requestAnimationFrame(draw);
    return overlay;
  }

  function open() {
    ensure();
    overlay.hidden = false;
    selectNode(nodeById('home'));
  }
  function close() {
    if (overlay) overlay.hidden = true;
  }

  window.CitadelOpenSidian = { open: open, close: close };

  function wire() {
    var btn = document.getElementById('citadel-open-obsidian');
    if (btn && !btn.dataset.opensidianBound) {
      btn.dataset.opensidianBound = '1';
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        open();
      });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire);
  else wire();
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.engine-open[data-engine="opensidian"]');
    if (t) {
      e.preventDefault();
      open();
    }
  });
})();
