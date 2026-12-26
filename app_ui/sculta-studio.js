/* Citadel Engine — Sculta Live 3D Studio
   Orbit viewport for AI-built geometry (OBJ-style meshes + procedural presets).
   Black/gray Citadel HUD — inspired by live-build layouts, not a 1:1 copy. */
(function () {
  'use strict';

  var overlay = null;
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
    original: { label: 'Original',      base: [200, 200, 200], alpha: 1 },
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
    if (empty) empty.hidden = !!state.mesh || !!glbRoot;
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

  /* ── Rendering: WebGL scene via three.js (vendored in /vendor/three) ── */
  var THREE = null;
  var OrbitControlsCtor = null;
  var renderer = null;
  var scene = null;
  var camera = null;
  var controls = null;
  var canvas = null;
  var modelGroup = null;
  var modelMesh = null;
  var modelEdges = null;
  var materialCache = {};
  var loopId = 0;
  var loadPromise = null;
  var glbRoot = null;
  var GLTFLoaderCtor = null;
  var DEFAULT_CAM = { pos: [6.2, 4.6, 7.4], target: [0, 0.8, 0] };

  var MATERIAL_STYLE = {
    steel:    { metal: 0.75, rough: 0.32 },
    gunmetal: { metal: 0.8,  rough: 0.42 },
    carbon:   { metal: 0.35, rough: 0.55 },
    checker:  { metal: 0.1,  rough: 0.6 },
    grid:     { metal: 0.55, rough: 0.5 },
    hazard:   { metal: 0.25, rough: 0.7 },
    matte:    { metal: 0.0,  rough: 0.9 },
    xray:     { metal: 0.0,  rough: 0.4 }
  };

  function loadThree() {
    if (!loadPromise) {
      loadPromise = Promise.all([
        import('/vendor/three/three.module.js'),
        import('/vendor/three/OrbitControls.js'),
        import('/vendor/three/GLTFLoader.js')
      ]).then(function (mods) {
        THREE = mods[0];
        OrbitControlsCtor = mods[1].OrbitControls;
        GLTFLoaderCtor = mods[2].GLTFLoader;
        return true;
      }).catch(function (err) {
        loadPromise = null;
        log('3D engine failed to load: ' + (err && err.message ? err.message : err));
        return false;
      });
    }
    return loadPromise;
  }

  function getMaterial(name) {
    if (materialCache[name]) return materialCache[name];
    var def = MATERIALS[name] || MATERIALS.steel;
    var style = MATERIAL_STYLE[name] || MATERIAL_STYLE.steel;
    var pattern = textureCanvas(name);
    var map = null;
    if (pattern) {
      map = new THREE.CanvasTexture(pattern);
      map.wrapS = THREE.RepeatWrapping;
      map.wrapT = THREE.RepeatWrapping;
      map.colorSpace = THREE.SRGBColorSpace;
      map.anisotropy = 4;
    }
    var isX = name === 'xray';
    var mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(def.base[0] / 255, def.base[1] / 255, def.base[2] / 255),
      map: map,
      metalness: style.metal,
      roughness: style.rough,
      transparent: isX,
      opacity: isX ? 0.3 : 1,
      depthWrite: !isX,
      side: isX ? THREE.DoubleSide : THREE.FrontSide,
      flatShading: true
    });
    materialCache[name] = mat;
    return mat;
  }

  /* Build a non-indexed BufferGeometry with box-projected UVs so the
     procedural textures wrap across every face of the AI-built model. */
  function buildGeometry(m) {
    var faces = m.faces, verts = m.verts;
    var pos = new Float32Array(faces.length * 9);
    var uv = new Float32Array(faces.length * 6);
    var k = 0, u = 0;
    faces.forEach(function (f) {
      var a = verts[f[0]], b = verts[f[1]], c = verts[f[2]];
      var e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
      var e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      var n = [
        Math.abs(e1[1] * e2[2] - e1[2] * e2[1]),
        Math.abs(e1[2] * e2[0] - e1[0] * e2[2]),
        Math.abs(e1[0] * e2[1] - e1[1] * e2[0])
      ];
      var axis = (n[0] >= n[1] && n[0] >= n[2]) ? 0 : (n[1] >= n[2] ? 1 : 2);
      [a, b, c].forEach(function (v) {
        pos[k++] = v[0]; pos[k++] = v[1]; pos[k++] = v[2];
        var s = axis === 0 ? v[2] : v[0];
        var t = axis === 2 ? v[1] : v[2];
        uv[u++] = s * 0.5;
        uv[u++] = t * 0.5;
      });
    });
    var g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.computeVertexNormals();
    g.computeBoundingBox();
    g.computeBoundingSphere();
    return g;
  }

  function clearModel() {
    glbRoot = null;
    if (!modelGroup) return;
    while (modelGroup.children.length) {
      var child = modelGroup.children[0];
      modelGroup.remove(child);
      if (child.geometry) child.geometry.dispose();
      if (child.material && child.material.isLineBasicMaterial) child.material.dispose();
    }
    modelMesh = null;
    modelEdges = null;
  }

  function applyModel(refit) {
    if (!THREE || !modelGroup) return;
    clearModel();
    if (!state.mesh) return;
    var geo = buildGeometry(state.mesh);
    var finish = state.texture === 'original' ? 'steel' : state.texture;
    var mesh = new THREE.Mesh(geo, getMaterial(finish));
    mesh.material.wireframe = state.wireframe;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    modelGroup.add(mesh);
    modelMesh = mesh;
    modelEdges = new THREE.LineSegments(
      new THREE.EdgesGeometry(geo, 28),
      new THREE.LineBasicMaterial({ color: 0xc8d0dc, transparent: true, opacity: 0.32 })
    );
    modelGroup.add(modelEdges);
    // Sit the model on the floor grid.
    modelGroup.position.y = -geo.boundingBox.min.y;
    if (refit) fitToModel();
  }

  function applyMaterial() {
    if (glbRoot) { applyGlbMaterial(); return; }
    if (!modelMesh) return;
    modelMesh.material = getMaterial(state.texture === 'original' ? 'steel' : state.texture);
    modelMesh.material.wireframe = state.wireframe;
  }

  function applyGlbMaterial() {
    if (!glbRoot) return;
    glbRoot.traverse(function (o) {
      if (!o.isMesh) return;
      if (!o.userData.sculptaOriginal) o.userData.sculptaOriginal = o.material;
      if (state.texture === 'original') {
        o.material = o.userData.sculptaOriginal;
      } else {
        o.material = getMaterial(state.texture);
      }
      o.material.wireframe = state.wireframe;
      o.castShadow = true;
      o.receiveShadow = true;
    });
  }

  function syncTextureButtons() {
    var label = (MATERIALS[state.texture] || {}).label;
    document.querySelectorAll('.sculta-texture-btn').forEach(function (b) {
      b.classList.toggle('is-on', b.textContent === label);
    });
  }

  function fitToModel() {
    if (!camera || !modelGroup || !THREE) return;
    var box = new THREE.Box3().setFromObject(modelGroup);
    if (box.isEmpty()) return;
    var sphere = box.getBoundingSphere(new THREE.Sphere());
    var radius = Math.max(sphere.radius, 0.5);
    var dir = new THREE.Vector3(0.62, 0.45, 0.78).normalize();
    controls.target.copy(sphere.center);
    camera.position.copy(sphere.center).addScaledVector(dir, radius * 3.1);
    controls.update();
  }

  function resetCamera() {
    if (modelMesh || glbRoot) { fitToModel(); return; }
    camera.position.set(DEFAULT_CAM.pos[0], DEFAULT_CAM.pos[1], DEFAULT_CAM.pos[2]);
    controls.target.set(DEFAULT_CAM.target[0], DEFAULT_CAM.target[1], DEFAULT_CAM.target[2]);
    controls.update();
  }

  function dolly(factor) {
    if (!camera) return;
    var offset = camera.position.clone().sub(controls.target);
    var len = Math.max(controls.minDistance, Math.min(controls.maxDistance, offset.length() * factor));
    offset.setLength(len);
    camera.position.copy(controls.target).add(offset);
    controls.update();
  }

  function initScene() {
    renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setClearColor(0x07090d, 1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x07090d, 16, 40);

    camera = new THREE.PerspectiveCamera(42, 1, 0.05, 200);
    camera.position.set(DEFAULT_CAM.pos[0], DEFAULT_CAM.pos[1], DEFAULT_CAM.pos[2]);

    controls = new OrbitControlsCtor(camera, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 2;
    controls.maxDistance = 30;
    controls.screenSpacePanning = true;
    controls.autoRotate = state.autoRotate;
    controls.autoRotateSpeed = 1.2;
    controls.target.set(DEFAULT_CAM.target[0], DEFAULT_CAM.target[1], DEFAULT_CAM.target[2]);
    controls.listenToKeyEvents(canvas);
    controls.update();

    scene.add(new THREE.HemisphereLight(0xdfe7f2, 0x0b0d12, 0.85));
    var key = new THREE.DirectionalLight(0xffffff, 1.7);
    key.position.set(5, 9, 6);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.left = -8;
    key.shadow.camera.right = 8;
    key.shadow.camera.top = 8;
    key.shadow.camera.bottom = -8;
    scene.add(key);
    var rim = new THREE.DirectionalLight(0x9fb4d8, 0.8);
    rim.position.set(-6, 4, -5);
    scene.add(rim);

    var floor = new THREE.Mesh(
      new THREE.CircleGeometry(14, 72),
      new THREE.MeshStandardMaterial({ color: 0x0d0f14, roughness: 0.95, metalness: 0 })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    scene.add(floor);

    var grid = new THREE.GridHelper(20, 40, 0x3a414d, 0x1c2029);
    grid.position.y = 0.002;
    scene.add(grid);

    modelGroup = new THREE.Group();
    scene.add(modelGroup);
  }

  function resizeRenderer() {
    var w = canvas.clientWidth;
    var h = canvas.clientHeight;
    if (!w || !h) return;
    var pr = renderer.getPixelRatio();
    if (canvas.width !== Math.floor(w * pr) || canvas.height !== Math.floor(h * pr)) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
  }

  function loop() {
    loopId = requestAnimationFrame(loop);
    resizeRenderer();
    controls.autoRotate = state.autoRotate;
    controls.update();
    renderer.render(scene, camera);
  }

  function startLoop() { if (!loopId) loop(); }
  function stopLoop() { cancelAnimationFrame(loopId); loopId = 0; }

  function renderExportsActive(name) {
    document.querySelectorAll('.sculta-export-row').forEach(function (row) {
      row.classList.toggle('is-active', row.dataset.name === name);
    });
  }

  function setMesh(mesh, name) {
    state.mesh = mesh;
    state.name = name;
    state.verts = mesh.verts.length;
    state.tris = mesh.faces.length;
    state.parts = mesh.parts || 1;
    updateStats();
    log('Loaded model · ' + name);
    renderExportsActive(name);
    if (THREE && renderer) applyModel(true);
  }

  var ICON_IN = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>';
  var ICON_OUT = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M5 12h14"/></svg>';
  var ICON_FIT = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>';

  function ensureOverlay() {
    if (overlay) return overlay;
    overlay = document.createElement('div');
    overlay.id = 'sculta-studio-overlay';
    overlay.className = 'sculta-studio-overlay';
    overlay.hidden = true;
    overlay.innerHTML =
      '<div class="sculta-studio-shell" role="dialog" aria-label="Sculta Live 3D Studio">' +
      '  <div class="sculta-studio-top">' +
      '    <div class="sculta-studio-brand"><img class="sculta-studio-logo" src="/citadel-app-icon.png" alt="Citadel Engine" width="34" height="34" /><div><h2>Sculta Live 3D Studio</h2><p class="sub">Citadel Engine · agent geometry viewport</p></div></div>' +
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
      '      <canvas id="sculta-viewport" tabindex="0" aria-label="3D viewport: drag to orbit, scroll to zoom, right-drag to pan"></canvas>' +
      '      <div class="sculta-viewport-empty" id="sculta-viewport-empty">Ask an agent to build geometry, or use a Quick Live Build preset.</div>' +
      '      <div class="sculta-viewport-zoom">' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="in" aria-label="Zoom in">' + ICON_IN + '</button>' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="out" aria-label="Zoom out">' + ICON_OUT + '</button>' +
      '        <button type="button" class="sculta-zoom-btn" data-sculta-zoom="fit" aria-label="Fit model">' + ICON_FIT + '</button>' +
      '      </div>' +
      '      <div class="sculta-viewport-hint">Drag to orbit · Scroll to zoom · Right-drag or Shift-drag to pan · Arrow keys pan</div>' +
      '    </div>' +
      '    <aside class="sculta-side">' +
      '      <div class="sculta-card"><h4>Model Stats</h4><div class="sculta-stats" id="sculta-model-name">No model</div><div class="sculta-stats" id="sculta-model-stats">0 parts · 0 verts · 0 tris</div></div>' +
      '      <div class="sculta-card"><h4>Import Model</h4><div class="sculta-import"><button type="button" class="sculta-texture-btn" id="sculta-import-btn">Open .glb model</button><input type="file" id="sculta-file" accept=".glb,.gltf" hidden /></div><p class="sculta-card-note">Open the model.glb from a Sculta build, or drop it onto the viewport.</p></div>' +
      '      <div class="sculta-card"><h4>Material / Texture</h4><div class="sculta-textures" id="sculta-textures"></div><p class="sculta-card-note">Give the AI-built model a surface finish. Applied live in the 3D viewport.</p></div>' +
      '      <div class="sculta-card"><h4>Live Build Log</h4><div class="sculta-log" id="sculta-live-log">Ready. Sculta MCP viewport online.</div></div>' +
      '      <div class="sculta-card"><h4>Recent Exports</h4><div class="sculta-exports" id="sculta-exports"></div></div>' +
      '      <div class="sculta-card"><h4>Quick Live Build</h4><div class="sculta-quick" id="sculta-quick"></div></div>' +
      '    </aside>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(overlay);
    canvas = document.getElementById('sculta-viewport');
    bindOverlay();
    return overlay;
  }

  function bindOverlay() {
    canvas.addEventListener('pointerdown', function () { canvas.focus(); });
    canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });

    overlay.querySelectorAll('[data-sculta-act]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var act = btn.getAttribute('data-sculta-act');
        if (act === 'close') close();
        if (act === 'wire') {
          state.wireframe = !state.wireframe;
          btn.classList.toggle('is-on', state.wireframe);
          applyMaterial();
          log(state.wireframe ? 'Wireframe on' : 'Shaded mode');
        }
        if (act === 'spin') {
          state.autoRotate = !state.autoRotate;
          btn.classList.toggle('is-on', state.autoRotate);
          log(state.autoRotate ? 'Auto-rotate on' : 'Auto-rotate off');
        }
        if (act === 'reset') {
          if (renderer) resetCamera();
          log('Camera reset');
        }
        if (act === 'idle') log('Idle. Waiting for agent build');
      });
    });

    overlay.querySelectorAll('[data-sculta-zoom]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var z = btn.getAttribute('data-sculta-zoom');
        if (!renderer) return;
        if (z === 'in') dolly(0.8);
        if (z === 'out') dolly(1.25);
        if (z === 'fit') resetCamera();
        log('Zoom ' + z);
      });
    });

    var fileInput = document.getElementById('sculta-file');
    document.getElementById('sculta-import-btn').addEventListener('click', function () { fileInput.click(); });
    fileInput.addEventListener('change', function () {
      if (fileInput.files && fileInput.files[0]) loadGLB(fileInput.files[0]);
      fileInput.value = '';
    });
    var wrap = canvas.parentNode;
    wrap.addEventListener('dragover', function (e) { e.preventDefault(); wrap.classList.add('is-dragover'); });
    wrap.addEventListener('dragleave', function () { wrap.classList.remove('is-dragover'); });
    wrap.addEventListener('drop', function (e) {
      e.preventDefault();
      wrap.classList.remove('is-dragover');
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) loadGLB(e.dataTransfer.files[0]);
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
        applyMaterial();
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
      applyModel(false);
      renderExportsActive(null);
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
  }

  function glbStats(root) {
    var parts = 0, verts = 0, tris = 0;
    root.traverse(function (o) {
      if (!o.isMesh) return;
      parts++;
      var g = o.geometry;
      var pc = g.attributes.position ? g.attributes.position.count : 0;
      verts += pc;
      tris += g.index ? g.index.count / 3 : pc / 3;
    });
    return { parts: parts, verts: verts, tris: Math.round(tris) };
  }

  function loadGLB(file) {
    if (!file) return;
    if (!/\.(glb|gltf)$/i.test(file.name)) {
      log('Only .glb or .gltf models can be imported');
      return;
    }
    ensureOverlay();
    overlay.hidden = false;
    loadThree().then(function (ok) {
      if (!ok) return;
      if (!renderer) initScene();
      var url = URL.createObjectURL(file);
      new GLTFLoaderCtor().load(url, function (gltf) {
        URL.revokeObjectURL(url);
        clearModel();
        glbRoot = gltf.scene;
        modelGroup.position.set(0, 0, 0);
        modelGroup.add(glbRoot);
        var box = new THREE.Box3().setFromObject(glbRoot);
        modelGroup.position.y = -box.min.y;
        state.mesh = null;
        state.name = file.name;
        var st = glbStats(glbRoot);
        state.parts = st.parts;
        state.verts = st.verts;
        state.tris = st.tris;
        state.texture = 'original';
        syncTextureButtons();
        applyGlbMaterial();
        renderExportsActive(null);
        updateStats();
        fitToModel();
        log('Imported model · ' + file.name + ' · ' + st.parts + ' parts');
        startLoop();
      }, undefined, function (err) {
        URL.revokeObjectURL(url);
        log('Could not open model: ' + (err && err.message ? err.message : err));
      });
    });
  }

  function open() {
    ensureOverlay();
    overlay.hidden = false;
    log('Studio opened');
    updateStats();
    loadThree().then(function (ok) {
      if (!overlay || overlay.hidden) return;
      var empty = document.getElementById('sculta-viewport-empty');
      if (!ok) {
        if (empty) {
          empty.hidden = false;
          empty.textContent = '3D engine could not load. Check the vendored three.js files in /vendor/three.';
        }
        return;
      }
      if (!renderer) initScene();
      if (!glbRoot) applyModel(false);
      if (modelMesh || glbRoot) fitToModel();
      startLoop();
    });
  }

  function close() {
    if (overlay) overlay.hidden = true;
    stopLoop();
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
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.engine-open[data-engine="sculta"]');
    if (t) {
      e.preventDefault();
      open();
    }
  });
})();
