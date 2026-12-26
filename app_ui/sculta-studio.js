/* Citadel Engine — Sculta Live 3D Studio
   Orbit viewport for AI-built geometry (OBJ-style meshes + procedural presets).
   Black/gray Citadel HUD — inspired by live-build layouts, not a 1:1 copy. */
(function () {
  'use strict';

  var overlay = null;
  var canvas = null;
  var ctx = null;
  var state = {
    yaw: 0.6,
    pitch: 0.35,
    distance: 8,
    panX: 0,
    panY: 0,
    dragging: false,
    panning: false,
    lastX: 0,
    lastY: 0,
    autoRotate: true,
    wireframe: false,
    texture: 'steel',
    mesh: null,
    name: 'empty',
    verts: 0,
    tris: 0,
    parts: 0,
    log: []
  };

  /* ── Procedural materials / textures ───────────────────────────────
     Each material paints faces with a generated canvas pattern so the
     AI-built model can be given a real surface finish in the viewport. */
  function makePatternCanvas(size, painter) {
    var c = document.createElement('canvas');
    c.width = c.height = size;
    painter(c.getContext('2d'), size);
    return c;
  }

  var TEXTURE_CANVASES = {};
  function textureCanvas(name) {
    if (TEXTURE_CANVASES[name]) return TEXTURE_CANVASES[name];
    var c = null;
    if (name === 'checker') {
      c = makePatternCanvas(48, function (g, s) {
        g.fillStyle = '#2a2f38'; g.fillRect(0, 0, s, s);
        g.fillStyle = '#c8d0dc';
        g.fillRect(0, 0, s / 2, s / 2);
        g.fillRect(s / 2, s / 2, s / 2, s / 2);
      });
    } else if (name === 'carbon') {
      c = makePatternCanvas(32, function (g, s) {
        g.fillStyle = '#101216'; g.fillRect(0, 0, s, s);
        g.fillStyle = '#23272f';
        g.fillRect(0, 0, s / 2, s / 2);
        g.fillRect(s / 2, s / 2, s / 2, s / 2);
        g.fillStyle = 'rgba(200,210,230,0.14)';
        g.fillRect(0, 0, s / 2, 2);
        g.fillRect(s / 2, s / 2, s / 2, 2);
      });
    } else if (name === 'grid') {
      c = makePatternCanvas(32, function (g, s) {
        g.fillStyle = '#14171c'; g.fillRect(0, 0, s, s);
        g.strokeStyle = 'rgba(200,210,230,0.5)';
        g.lineWidth = 1;
        g.strokeRect(0.5, 0.5, s - 1, s - 1);
      });
    } else if (name === 'hazard') {
      c = makePatternCanvas(48, function (g, s) {
        g.fillStyle = '#1a1d22'; g.fillRect(0, 0, s, s);
        g.fillStyle = 'rgba(200,210,230,0.55)';
        for (var i = -s; i < s * 2; i += 16) {
          g.beginPath();
          g.moveTo(i, s); g.lineTo(i + 8, s); g.lineTo(i + 8 + s, 0); g.lineTo(i + s, 0);
          g.closePath(); g.fill();
        }
      });
    } else if (name === 'steel') {
      c = makePatternCanvas(64, function (g, s) {
        g.fillStyle = '#3a414d'; g.fillRect(0, 0, s, s);
        for (var i = 0; i < 90; i++) {
          var y = Math.random() * s;
          g.strokeStyle = 'rgba(' + (Math.random() > 0.5 ? '220,228,240' : '10,12,16') + ',' + (0.04 + Math.random() * 0.1) + ')';
          g.beginPath(); g.moveTo(0, y); g.lineTo(s, y); g.stroke();
        }
      });
    } else if (name === 'gunmetal') {
      c = makePatternCanvas(48, function (g, s) {
        g.fillStyle = '#22262e'; g.fillRect(0, 0, s, s);
        for (var i = 0; i < 60; i++) {
          var y = Math.random() * s;
          g.strokeStyle = 'rgba(200,210,230,' + (0.03 + Math.random() * 0.07) + ')';
          g.beginPath(); g.moveTo(0, y); g.lineTo(s, y); g.stroke();
        }
      });
    }
    if (c) TEXTURE_CANVASES[name] = c;
    return c;
  }

  var MATERIALS = {
    steel:    { label: 'Brushed Steel', base: [150, 160, 175], alpha: 0.92 },
    gunmetal: { label: 'Gunmetal',      base: [70, 76, 88],    alpha: 0.94 },
    carbon:   { label: 'Carbon Fiber',  base: [40, 44, 52],    alpha: 0.95 },
    checker:  { label: 'Checker',       base: [200, 208, 220], alpha: 0.9 },
    grid:     { label: 'Grid Plate',    base: [90, 98, 112],   alpha: 0.92 },
    hazard:   { label: 'Hazard',        base: [120, 126, 138], alpha: 0.92 },
    matte:    { label: 'Matte Gray',    base: [140, 150, 165], alpha: 0.85 },
    xray:     { label: 'X-Ray',         base: [160, 180, 210], alpha: 0.28 }
  };

  function log(msg) {
    state.log.unshift('[' + new Date().toLocaleTimeString() + '] ' + msg);
    if (state.log.length > 40) state.log.pop();
    var el = document.getElementById('sculta-live-log');
    if (el) el.textContent = state.log.join('\n');
  }

  function updateStats() {
    var el = document.getElementById('sculta-model-stats');
    if (el) {
      el.textContent = state.parts + ' parts · ' + state.verts + ' verts · ' + state.tris + ' tris';
    }
    var title = document.getElementById('sculta-model-name');
    if (title) title.textContent = state.name || 'No model';
    var empty = document.getElementById('sculta-viewport-empty');
    if (empty) empty.hidden = !!state.mesh && state.mesh.length > 0;
  }

  function makeBox(s) {
    s = s || 1;
    var h = s / 2;
    var verts = [
      [-h,-h,-h],[h,-h,-h],[h,h,-h],[-h,h,-h],
      [-h,-h,h],[h,-h,h],[h,h,h],[-h,h,h]
    ];
    var faces = [
      [0,1,2],[0,2,3],[4,6,5],[4,7,6],
      [0,4,5],[0,5,1],[1,5,6],[1,6,2],
      [2,6,7],[2,7,3],[3,7,4],[3,4,0]
    ];
    return { verts: verts, faces: faces, parts: 1 };
  }

  function makePillar() {
    var verts = [];
    var faces = [];
    var segs = 10;
    var r = 0.35;
    var h = 2.2;
    for (var i = 0; i < segs; i++) {
      var a = (i / segs) * Math.PI * 2;
      verts.push([Math.cos(a) * r, -h / 2, Math.sin(a) * r]);
      verts.push([Math.cos(a) * r, h / 2, Math.sin(a) * r]);
    }
    for (var i = 0; i < segs; i++) {
      var a = i * 2;
      var b = ((i + 1) % segs) * 2;
      faces.push([a, b, b + 1]);
      faces.push([a, b + 1, a + 1]);
    }
    // base + capital slabs
    var box = makeBox(1.1);
    var offsetY = function (m, y) {
      return {
        verts: m.verts.map(function (v) { return [v[0], v[1] + y, v[2]]; }),
        faces: m.faces.map(function (f) { return f.slice(); }),
        parts: 1
      };
    };
    var base = offsetY(box, -h / 2 - 0.2);
    var cap = offsetY(box, h / 2 + 0.2);
    var bv = verts.length;
    base.verts.forEach(function (v) { verts.push(v); });
    base.faces.forEach(function (f) { faces.push([f[0] + bv, f[1] + bv, f[2] + bv]); });
    var cv = verts.length;
    cap.verts.forEach(function (v) { verts.push(v); });
    cap.faces.forEach(function (f) { faces.push([f[0] + cv, f[1] + cv, f[2] + cv]); });
    return { verts: verts, faces: faces, parts: 3 };
  }

  function makeWall() {
    var w = 3, h = 1.6, d = 0.28;
    var verts = [
      [-w/2,0,-d/2],[w/2,0,-d/2],[w/2,h,-d/2],[-w/2,h,-d/2],
      [-w/2,0,d/2],[w/2,0,d/2],[w/2,h,d/2],[-w/2,h,d/2]
    ];
    var faces = [
      [0,1,2],[0,2,3],[4,6,5],[4,7,6],
      [0,4,5],[0,5,1],[1,5,6],[1,6,2],
      [2,6,7],[2,7,3],[3,7,4],[3,4,0]
    ];
    // battlements
    for (var i = 0; i < 5; i++) {
      var x0 = -w/2 + i * (w / 5) + 0.1;
      var x1 = x0 + w / 5 - 0.2;
      var y0 = h;
      var y1 = h + 0.35;
      var base = verts.length;
      verts.push([x0,y0,-d/2],[x1,y0,-d/2],[x1,y1,-d/2],[x0,y1,-d/2],
                 [x0,y0,d/2],[x1,y0,d/2],[x1,y1,d/2],[x0,y1,d/2]);
      faces.push([base,base+1,base+2],[base,base+2,base+3],
                 [base+4,base+6,base+5],[base+4,base+7,base+6],
                 [base,base+4,base+5],[base,base+5,base+1],
                 [base+1,base+5,base+6],[base+1,base+6,base+2],
                 [base+2,base+6,base+7],[base+2,base+7,base+3],
                 [base+3,base+7,base+4],[base+3,base+4,base]);
    }
    return { verts: verts, faces: faces, parts: 6 };
  }

  function makeTurret() {
    var body = makePillar();
    var barrel = makeBox(0.25);
    barrel.verts = barrel.verts.map(function (v) {
      return [v[0] * 0.5 + 0.9, v[1] * 0.35 + 0.6, v[2] * 2.2];
    });
    var off = body.verts.length;
    body.verts = body.verts.concat(barrel.verts);
    body.faces = body.faces.concat(barrel.faces.map(function (f) {
      return [f[0] + off, f[1] + off, f[2] + off];
    }));
    body.parts = 4;
    return body;
  }

  function makeCrate() {
    var m = makeBox(1.4);
    m.parts = 1;
    return m;
  }

  function makeSword() {
    var verts = [
      [0, 1.6, 0], [0.12, 0.2, 0.04], [-0.12, 0.2, 0.04], [0.12, 0.2, -0.04], [-0.12, 0.2, -0.04],
      [0.35, 0.15, 0.05], [-0.35, 0.15, 0.05], [0.35, 0.15, -0.05], [-0.35, 0.15, -0.05],
      [0.08, -0.9, 0.06], [-0.08, -0.9, 0.06], [0.08, -0.9, -0.06], [-0.08, -0.9, -0.06]
    ];
    var faces = [
      [0,1,2],[0,3,1],[0,4,3],[0,2,4],
      [1,5,6],[1,6,2],[3,7,5],[3,5,1],[4,8,7],[4,7,3],[2,6,8],[2,8,4],
      [9,10,11],[9,11,12],[5,9,10],[5,10,6],[7,11,9],[7,9,5],[8,12,11],[8,11,7],[6,10,12],[6,12,8]
    ];
    return { verts: verts, faces: faces, parts: 3 };
  }

  var PRESETS = {
    crate: { name: 'scifi_crate.obj', build: makeCrate },
    sword: { name: 'agent_sword.obj', build: makeSword },
    wall: { name: 'castle_wall.obj', build: makeWall },
    pillar: { name: 'temple_pillar.obj', build: makePillar },
    turret: { name: 'mech_turret.obj', build: makeTurret }
  };

  function setMesh(mesh, name) {
    state.mesh = mesh;
    state.name = name;
    state.verts = mesh.verts.length;
    state.tris = mesh.faces.length;
    state.parts = mesh.parts || 1;
    updateStats();
    log('Loaded model · ' + name);
    renderExportsActive(name);
  }

  function project(v) {
    var x = v[0], y = v[1], z = v[2];
    var cy = Math.cos(state.yaw), sy = Math.sin(state.yaw);
    var cp = Math.cos(state.pitch), sp = Math.sin(state.pitch);
    var x1 = x * cy + z * sy;
    var z1 = -x * sy + z * cy;
    var y1 = y * cp - z1 * sp;
    var z2 = y * sp + z1 * cp;
    var dist = state.distance;
    var f = 420 / (dist + z2 + 4);
    return {
      x: canvas.width / 2 + x1 * f + state.panX,
      y: canvas.height / 2 - y1 * f + state.panY,
      z: z2
    };
  }

  function drawGrid() {
    ctx.strokeStyle = 'rgba(120,140,170,0.18)';
    ctx.lineWidth = 1;
    for (var i = -5; i <= 5; i++) {
      var a = project([i, 0, -5]);
      var b = project([i, 0, 5]);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      var c = project([-5, 0, i]);
      var d = project([5, 0, i]);
      ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(d.x, d.y); ctx.stroke();
    }
    // axes
    var o = project([0,0,0]);
    var ox = project([1.2,0,0]), oy = project([0,1.2,0]), oz = project([0,0,1.2]);
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#c06060'; ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(ox.x,ox.y); ctx.stroke();
    ctx.strokeStyle = '#60c080'; ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(oy.x,oy.y); ctx.stroke();
    ctx.strokeStyle = '#6090c0'; ctx.beginPath(); ctx.moveTo(o.x,o.y); ctx.lineTo(oz.x,oz.y); ctx.stroke();
  }

  function drawMesh() {
    if (!state.mesh) return;
    var projected = state.mesh.verts.map(project);
    var faces = state.mesh.faces.slice().sort(function (fa, fb) {
      var za = (projected[fa[0]].z + projected[fa[1]].z + projected[fa[2]].z) / 3;
      var zb = (projected[fb[0]].z + projected[fb[1]].z + projected[fb[2]].z) / 3;
      return za - zb;
    });
    var mat = MATERIALS[state.texture] || MATERIALS.steel;
    var patternCanvas = textureCanvas(state.texture);
    var pattern = patternCanvas ? ctx.createPattern(patternCanvas, 'repeat') : null;
    faces.forEach(function (f) {
      var a = projected[f[0]], b = projected[f[1]], c = projected[f[2]];
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.lineTo(c.x, c.y);
      ctx.closePath();
      if (!state.wireframe) {
        var depth = (a.z + b.z + c.z) / 3;
        var shade = Math.max(0.18, Math.min(0.75, 0.45 - depth * 0.08));
        // Base material color with depth shading
        ctx.fillStyle = 'rgba(' +
          Math.floor(mat.base[0] * (0.55 + shade * 0.7)) + ',' +
          Math.floor(mat.base[1] * (0.55 + shade * 0.7)) + ',' +
          Math.floor(mat.base[2] * (0.55 + shade * 0.7)) + ',' + mat.alpha + ')';
        ctx.fill();
        // Procedural texture overlay, clipped to the face
        if (pattern) {
          ctx.save();
          ctx.clip();
          ctx.globalAlpha = 0.55;
          ctx.fillStyle = pattern;
          ctx.fillRect(
            Math.min(a.x, b.x, c.x), Math.min(a.y, b.y, c.y),
            Math.max(a.x, b.x, c.x) - Math.min(a.x, b.x, c.x),
            Math.max(a.y, b.y, c.y) - Math.min(a.y, b.y, c.y)
          );
          ctx.restore();
        }
      }
      ctx.strokeStyle = 'rgba(210,220,235,0.35)';
      ctx.lineWidth = 1;
      ctx.stroke();
    });
  }

  function frame() {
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
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    // stars
    ctx.fillStyle = 'rgba(200,210,230,0.25)';
    for (var i = 0; i < 40; i++) {
      var sx = (i * 97) % canvas.width;
      var sy = (i * 53) % canvas.height;
      ctx.fillRect(sx, sy, 1.5, 1.5);
    }
    if (state.autoRotate && !state.dragging) state.yaw += 0.006;
    drawGrid();
    drawMesh();
    requestAnimationFrame(frame);
  }

  function ensureOverlay() {
    if (overlay) return overlay;
    overlay = document.createElement('div');
    overlay.id = 'sculta-studio-overlay';
    overlay.className = 'sculta-studio-overlay';
    overlay.hidden = true;
    overlay.innerHTML =
      '<div class="sculta-studio-shell" role="dialog" aria-label="Sculta Live 3D Studio">' +
      '  <div class="sculta-studio-top">' +
      '    <div class="sculta-studio-brand"><img class="sculta-studio-logo" src="/citadel-engine-icon.png" alt="Citadel Engine" width="34" height="34" /><div><h2>Sculta Live 3D Studio</h2><p class="sub">Citadel Engine · agent geometry viewport</p></div></div>' +
      '    <div class="sculta-studio-actions">' +
      '      <button type="button" class="sculta-chip" data-sculta-act="idle">Idle</button>' +
      '      <button type="button" class="sculta-chip" data-sculta-act="wire">Wireframe</button>' +
      '      <button type="button" class="sculta-chip is-on" data-sculta-act="spin">Auto-Rotate</button>' +
      '      <button type="button" class="sculta-chip" data-sculta-act="reset">Reset Camera</button>' +
      '      <button type="button" class="sculta-chip sculta-chip-close" data-sculta-act="close">Close</button>' +
      '    </div>' +
      '  </div>' +
      '  <div class="sculta-studio-body">' +
      '    <div class="sculta-viewport-wrap">' +
      '      <canvas id="sculta-viewport" tabindex="0" aria-label="3D viewport — drag to orbit, scroll to zoom, right-drag to pan"></canvas>' +
      '      <div class="sculta-viewport-empty" id="sculta-viewport-empty">Ask an agent to build geometry, or use a Quick Live Build preset.</div>' +
      '      <div class="sculta-viewport-zoom">' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="in" aria-label="Zoom in">+</button>' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="out" aria-label="Zoom out">−</button>' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="fit" aria-label="Fit view">⌂</button>' +
      '      </div>' +
      '      <div class="sculta-viewport-hint">Drag to orbit · Scroll / pinch to zoom · Right-drag to pan · Arrow keys to rotate</div>' +
      '    </div>' +
      '    <aside class="sculta-side">' +
      '      <div class="sculta-card"><h4>Model Stats</h4><div class="sculta-stats" id="sculta-model-name">No model</div><div class="sculta-stats" id="sculta-model-stats">0 parts · 0 verts · 0 tris</div></div>' +
      '      <div class="sculta-card"><h4>Material / Texture</h4><div class="sculta-textures" id="sculta-textures"></div><p class="sculta-card-note">Give the AI-built model a surface finish — applied live in the viewport.</p></div>' +
      '      <div class="sculta-card"><h4>Live Build Log</h4><div class="sculta-log" id="sculta-live-log">Ready — Sculta MCP viewport online.</div></div>' +
      '      <div class="sculta-card"><h4>Recent Exports</h4><div class="sculta-exports" id="sculta-exports"></div></div>' +
      '      <div class="sculta-card"><h4>Quick Live Build</h4><div class="sculta-quick" id="sculta-quick"></div></div>' +
      '    </aside>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(overlay);

    canvas = document.getElementById('sculta-viewport');
    ctx = canvas.getContext('2d');

    var pointers = {};
    var pinchDist = 0;
    function pointerDist() {
      var pts = Object.keys(pointers).map(function (k) { return pointers[k]; });
      if (pts.length < 2) return 0;
      var dx = pts[0].x - pts[1].x, dy = pts[0].y - pts[1].y;
      return Math.sqrt(dx * dx + dy * dy);
    }
    canvas.addEventListener('pointerdown', function (e) {
      pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
      canvas.setPointerCapture(e.pointerId);
      state.panning = e.button === 2 || e.shiftKey;
      state.dragging = true;
      state.lastX = e.clientX;
      state.lastY = e.clientY;
      pinchDist = pointerDist();
      canvas.focus();
    });
    canvas.addEventListener('pointermove', function (e) {
      if (pointers[e.pointerId]) pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (Object.keys(pointers).length === 2) {
        var d = pointerDist();
        if (pinchDist > 0 && d > 0) {
          state.distance = Math.max(3, Math.min(20, state.distance * (pinchDist / d)));
        }
        pinchDist = d;
        return;
      }
      if (!state.dragging) return;
      var dx = e.clientX - state.lastX;
      var dy = e.clientY - state.lastY;
      state.lastX = e.clientX;
      state.lastY = e.clientY;
      if (state.panning) {
        state.panX += dx;
        state.panY += dy;
      } else {
        state.yaw += dx * 0.01;
        state.pitch = Math.max(-1.2, Math.min(1.2, state.pitch + dy * 0.01));
      }
    });
    function endPointer(e) {
      delete pointers[e.pointerId];
      if (Object.keys(pointers).length === 0) {
        state.dragging = false;
        state.panning = false;
      }
    }
    canvas.addEventListener('pointerup', endPointer);
    canvas.addEventListener('pointercancel', endPointer);
    canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    canvas.addEventListener('wheel', function (e) {
      e.preventDefault();
      state.distance = Math.max(3, Math.min(20, state.distance + e.deltaY * 0.01));
    }, { passive: false });
    canvas.addEventListener('keydown', function (e) {
      var step = 0.12;
      if (e.key === 'ArrowLeft') { state.yaw -= step; e.preventDefault(); }
      else if (e.key === 'ArrowRight') { state.yaw += step; e.preventDefault(); }
      else if (e.key === 'ArrowUp') { state.pitch = Math.max(-1.2, state.pitch - step); e.preventDefault(); }
      else if (e.key === 'ArrowDown') { state.pitch = Math.min(1.2, state.pitch + step); e.preventDefault(); }
      else if (e.key === '+' || e.key === '=') { state.distance = Math.max(3, state.distance - 0.6); e.preventDefault(); }
      else if (e.key === '-') { state.distance = Math.min(20, state.distance + 0.6); e.preventDefault(); }
    });

    overlay.querySelectorAll('[data-sculta-zoom]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var z = btn.getAttribute('data-sculta-zoom');
        if (z === 'in') state.distance = Math.max(3, state.distance - 1.2);
        if (z === 'out') state.distance = Math.min(20, state.distance + 1.2);
        if (z === 'fit') { state.distance = 8; state.panX = 0; state.panY = 0; }
        log('Zoom ' + z);
      });
    });

    overlay.querySelectorAll('[data-sculta-act]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var act = btn.getAttribute('data-sculta-act');
        if (act === 'close') close();
        if (act === 'wire') {
          state.wireframe = !state.wireframe;
          btn.classList.toggle('is-on', state.wireframe);
          log(state.wireframe ? 'Wireframe on' : 'Shaded mode');
        }
        if (act === 'spin') {
          state.autoRotate = !state.autoRotate;
          btn.classList.toggle('is-on', state.autoRotate);
        }
        if (act === 'reset') {
          state.yaw = 0.6; state.pitch = 0.35; state.distance = 8;
          state.panX = 0; state.panY = 0;
          log('Camera reset');
        }
        if (act === 'idle') log('Idle — waiting for agent build');
      });
    });

    var textures = document.getElementById('sculta-textures');
    Object.keys(MATERIALS).forEach(function (key) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'sculta-texture-btn' + (key === state.texture ? ' is-on' : '');
      b.textContent = MATERIALS[key].label;
      b.addEventListener('click', function () {
        state.texture = key;
        textures.querySelectorAll('.sculta-texture-btn').forEach(function (x) { x.classList.remove('is-on'); });
        b.classList.add('is-on');
        log('Material applied · ' + MATERIALS[key].label);
      });
      textures.appendChild(b);
    });

    var quick = document.getElementById('sculta-quick');
    Object.keys(PRESETS).forEach(function (key) {
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = key;
      b.addEventListener('click', function () {
        var p = PRESETS[key];
        setMesh(p.build(), p.name);
      });
      quick.appendChild(b);
    });
    var clear = document.createElement('button');
    clear.type = 'button';
    clear.textContent = 'Clear';
    clear.addEventListener('click', function () {
      state.mesh = null;
      state.name = 'empty';
      state.verts = state.tris = state.parts = 0;
      updateStats();
      log('Scene cleared');
    });
    quick.appendChild(clear);

    var exports = document.getElementById('sculta-exports');
    Object.keys(PRESETS).forEach(function (key) {
      var row = document.createElement('div');
      row.className = 'sculta-export-row';
      row.dataset.name = PRESETS[key].name;
      row.innerHTML = '<span>' + PRESETS[key].name + '</span><span>' + (key === 'turret' ? '4 KB' : '2 KB') + '</span>';
      row.addEventListener('click', function () {
        setMesh(PRESETS[key].build(), PRESETS[key].name);
      });
      exports.appendChild(row);
    });

    requestAnimationFrame(frame);
    return overlay;
  }

  function renderExportsActive(name) {
    document.querySelectorAll('.sculta-export-row').forEach(function (row) {
      row.classList.toggle('is-active', row.dataset.name === name);
    });
  }

  function open() {
    ensureOverlay();
    overlay.hidden = false;
    log('Studio opened');
    updateStats();
  }

  function close() {
    if (overlay) overlay.hidden = true;
  }

  function wireButtons() {
    document.querySelectorAll('#citadel-open-workspace, #unified-sculta-open-3d, [data-open-sculta], .engine-open[data-engine="sculta"]').forEach(function (btn) {
      if (btn.dataset.scultaBound) return;
      btn.dataset.scultaBound = '1';
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        open();
      });
    });
  }

  window.CitadelScultaStudio = { open: open, close: close, setMesh: setMesh, log: log };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', wireButtons);
  } else {
    wireButtons();
  }
  // Re-bind when engine grid re-renders
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.engine-open[data-engine="sculta"]');
    if (t) {
      e.preventDefault();
      open();
    }
  });
})();
