/* Citadel Welcome Tour (2.2.0) — 5-step first-run walkthrough with live
   Studio detection. Original code; replay anytime via CitadelTour.open()
   (Advanced Hub button). */
(function () {
  'use strict';
  var KEY = 'citadel.tour.done.v1';
  var idx = 0, root = null;

  var STEPS = [
    { title: 'Welcome to Citadel Engine', body: 'One command center for Roblox Studio: browser agents, local models, OpenCode, Sculta 3D and your OpenSidian vault. This tour takes 30 seconds.' },
    { title: 'Connect Roblox Studio', body: 'Citadel waits for Studio so agents only run when the place is ready.', action: 'waitStudio', cta: '⏳ Wait for Studio MCP now' },
    { title: 'Try the Forge', body: 'Need a palette, quest, loot table or difficulty curve? Forge generates it deterministically from a seed — same seed, same result, every time.', action: 'openForge', cta: 'Open the Forge' },
    { title: 'Watch the AI build', body: 'AI Preview shows live what agents are making in Sculta (the built-in 3D builder), how vault notes and script modules connect, and what each one is for.', action: 'openPreview', cta: 'Open AI Preview' },
    { title: 'Connect OpenCode', body: 'Run a local OpenCode agent against Citadel + Studio MCP with Build / Plan / Ask modes and a Think slider. Install both MCP servers into opencode.json in one click.', action: 'openOpencode', cta: 'Open OpenCode panel' }
  ];

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce-tour-backdrop'); root.id = 'ce-tour-root'; root.setAttribute('hidden', '');
    root.innerHTML =
      '<div class="ce-tour-card" role="dialog" aria-label="Welcome tour">' +
      '<div class="ce-tour-head"><span class="ce-tour-badge">CITADEL TOUR</span><span class="ce-tour-step" id="ce-tour-step"></span></div>' +
      '<h3 id="ce-tour-title"></h3><p id="ce-tour-body"></p>' +
      '<div id="ce-tour-status" class="ce2-sub"></div>' +
      '<div class="ce-tour-dots" id="ce-tour-dots"></div>' +
      '<div class="ce-tour-actions">' +
      '<button type="button" class="ce2-btn" id="ce-tour-skip">Skip tour</button><div class="ce2-sp"></div>' +
      '<button type="button" class="ce2-btn" id="ce-tour-cta" hidden></button>' +
      '<button type="button" class="ce2-btn" id="ce-tour-back">Back</button>' +
      '<button type="button" class="ce2-btn primary" id="ce-tour-next">Next</button></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) finish(); });
    document.getElementById('ce-tour-skip').addEventListener('click', finish);
    document.getElementById('ce-tour-back').addEventListener('click', function () { show(idx - 1); });
    document.getElementById('ce-tour-next').addEventListener('click', function () {
      if (idx >= STEPS.length - 1) finish(); else show(idx + 1);
    });
    document.getElementById('ce-tour-cta').addEventListener('click', runAction);
    return root;
  }

  function runAction() {
    var step = STEPS[idx], status = document.getElementById('ce-tour-status');
    if (!step.action) return;
    if (step.action === 'waitStudio') {
      status.textContent = 'Waiting for Studio MCP (up to 3 min) — open Roblox Studio on a place…';
      fetch('/api/studio/wait', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ timeout: 180 }) })
        .then(function (r) { return r.json(); })
        .then(function (d) { status.textContent = d.ok ? '✓ Studio MCP is connected.' : ('Still waiting. ' + (d.hint || '')); })
        .catch(function (e) { status.textContent = 'Wait failed: ' + e; });
    } else if (step.action === 'openForge' && window.CitadelForge) { window.CitadelForge.open(); }
    else if (step.action === 'openPreview' && window.CitadelAiPreview) { window.CitadelAiPreview.open(); }
    else if (step.action === 'openOpencode' && window.CitadelOpenCode) { window.CitadelOpenCode.open(); }
  }

  function show(i) {
    idx = Math.max(0, Math.min(STEPS.length - 1, i));
    var step = STEPS[idx];
    document.getElementById('ce-tour-title').textContent = step.title;
    document.getElementById('ce-tour-body').textContent = step.body;
    document.getElementById('ce-tour-step').textContent = (idx + 1) + ' / ' + STEPS.length;
    document.getElementById('ce-tour-status').textContent = '';
    document.getElementById('ce-tour-back').disabled = idx === 0;
    document.getElementById('ce-tour-next').textContent = idx === STEPS.length - 1 ? 'Finish' : 'Next';
    var cta = document.getElementById('ce-tour-cta');
    if (step.cta) { cta.removeAttribute('hidden'); cta.textContent = step.cta; } else cta.setAttribute('hidden', '');
    var dots = document.getElementById('ce-tour-dots'); dots.innerHTML = '';
    STEPS.forEach(function (_, i) { dots.appendChild(el('span', 'ce-tour-dot' + (i === idx ? ' on' : ''), '')); });
  }

  function open() { ensureRoot(); root.removeAttribute('hidden'); show(0); }
  function finish() {
    document.dispatchEvent(new CustomEvent('citadel:tour', { detail: {} }));
    if (root) root.setAttribute('hidden', '');
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
  }
  function maybeAutoStart() {
    var done = false;
    try { done = localStorage.getItem(KEY) === '1'; } catch (e) {}
    if (done) return;
    // Wait until boot splash lifted so the tour never fights the splash.
    var tries = 0;
    var t = setInterval(function () {
      tries++;
      var booting = document.documentElement.getAttribute('data-booting');
      if (!booting || tries > 20) { clearInterval(t); open(); }
    }, 600);
  }

  window.CitadelTour = { ready: true, open: open, finish: finish };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(maybeAutoStart, 2500); });
  else setTimeout(maybeAutoStart, 2500);
})();
