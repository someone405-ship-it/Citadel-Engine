/* Citadel Engine — original CRT power-on controller.
   Does not embed or stream any third-party video. */
(function () {
  'use strict';

  var ROOT_ID = 'crt-startup';
  var PHASES = [
    { name: 'line', ms: 380 },
    { name: 'expand', ms: 560 },
    { name: 'stabilize', ms: 520 },
    { name: 'reveal', ms: 900 },
    { name: 'exit', ms: 420 }
  ];

  function prefersReducedMotion() {
    try {
      return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    } catch (e) {
      return false;
    }
  }

  function ensureNode() {
    var existing = document.getElementById(ROOT_ID);
    if (existing) return existing;
    var root = document.createElement('div');
    root.id = ROOT_ID;
    root.className = 'crt-startup';
    root.setAttribute('role', 'status');
    root.setAttribute('aria-live', 'polite');
    root.setAttribute('aria-label', 'Citadel Engine starting');
    root.innerHTML =
      '<div class="crt-screen">' +
      '  <div class="crt-bloom" aria-hidden="true"></div>' +
      '  <div class="crt-scanlines" aria-hidden="true"></div>' +
      '  <div class="crt-flicker" aria-hidden="true"></div>' +
      '  <div class="crt-identity">' +
      '    <img class="crt-logo" src="/citadel-engine-icon.png" alt="" width="96" height="96" />' +
      '    <p class="crt-wordmark">Citadel Engine</p>' +
      '    <p class="crt-sub">SYSTEM ONLINE</p>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(root);
    return root;
  }

  function finish(root) {
    root.setAttribute('data-phase', 'done');
    root.remove();
    try {
      document.documentElement.removeAttribute('data-crt-booting');
    } catch (e) {}
    window.dispatchEvent(new CustomEvent('citadel:crt-startup-complete'));
  }

  function runSequence(root) {
    if (prefersReducedMotion()) {
      root.setAttribute('data-phase', 'reveal');
      window.setTimeout(function () { finish(root); }, 350);
      return;
    }
    var i = 0;
    function next() {
      if (i >= PHASES.length) {
        finish(root);
        return;
      }
      var phase = PHASES[i++];
      root.setAttribute('data-phase', phase.name);
      window.setTimeout(next, phase.ms);
    }
    next();
  }

  function skipIfRequested() {
    try {
      if (localStorage.getItem('citadel.skipStartup') === '1') return true;
    } catch (e) {}
    return false;
  }

  function boot() {
    if (skipIfRequested()) {
      window.dispatchEvent(new CustomEvent('citadel:crt-startup-complete'));
      return;
    }
    document.documentElement.setAttribute('data-crt-booting', '1');
    var root = ensureNode();
    runSequence(root);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' || ev.key === 'Enter' || ev.key === ' ') {
      var root = document.getElementById(ROOT_ID);
      if (root && root.getAttribute('data-phase') !== 'done') finish(root);
    }
  });
  document.addEventListener('click', function () {
    var root = document.getElementById(ROOT_ID);
    if (root && root.getAttribute('data-phase') !== 'done') finish(root);
  }, { once: true });
})();
