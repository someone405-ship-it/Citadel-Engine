/* Citadel Engine — cinematic video startup (user-supplied intro).
   Plays /media/citadel-cinematic-intro.mp4, then reveals the main UI. */
(function () {
  'use strict';

  var ROOT_ID = 'crt-startup';
  var VIDEO_SRC = '/media/citadel-cinematic-intro.mp4';
  var finished = false;

  function prefersReducedMotion() {
    try {
      return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    } catch (e) {
      return false;
    }
  }

  function hideLegacySplash() {
    var splash = document.getElementById('zs-splash');
    if (splash) {
      splash.classList.add('is-hidden', 'zs-splash-done', 'is-done');
      splash.style.display = 'none';
      splash.setAttribute('hidden', '');
    }
    try {
      document.documentElement.removeAttribute('data-booting');
      document.documentElement.setAttribute('data-booting', '0');
    } catch (e) {}
  }

  function finish(root) {
    if (finished) return;
    finished = true;
    if (root) {
      root.setAttribute('data-phase', 'done');
      root.classList.add('crt-exit');
      window.setTimeout(function () {
        try { root.remove(); } catch (e) {}
      }, 420);
    }
    hideLegacySplash();
    try {
      document.documentElement.removeAttribute('data-crt-booting');
      document.body.classList.add('crt-ready');
    } catch (e) {}
    window.dispatchEvent(new CustomEvent('citadel:crt-startup-complete'));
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
      '<div class="crt-video-wrap">' +
      '  <video id="crt-video" class="crt-video" playsinline preload="auto" ' +
      '    muted autoplay></video>' +
      '  <div class="crt-skip-hint">Click or press Esc to skip</div>' +
      '</div>';
    document.body.appendChild(root);
    return root;
  }

  function wireVideo(root) {
    var video = root.querySelector('#crt-video');
    if (!video) {
      finish(root);
      return;
    }
    video.src = VIDEO_SRC;
    video.muted = false;
    try { video.volume = 0.85; } catch (e) {}

    var safety = window.setTimeout(function () { finish(root); }, 20000);

    function done() {
      window.clearTimeout(safety);
      finish(root);
    }

    video.addEventListener('ended', done);
    video.addEventListener('error', function () {
      window.setTimeout(done, 600);
    });

    var playPromise = video.play();
    if (playPromise && typeof playPromise.catch === 'function') {
      playPromise.catch(function () {
        video.muted = true;
        video.play().catch(function () { done(); });
      });
    }
  }

  function skipIfRequested() {
    try {
      if (localStorage.getItem('citadel.skipStartup') === '1') return true;
    } catch (e) {}
    return false;
  }

  function boot() {
    hideLegacySplash();
    if (skipIfRequested() || prefersReducedMotion()) {
      finish(null);
      return;
    }
    document.documentElement.setAttribute('data-crt-booting', '1');
    var root = ensureNode();
    root.setAttribute('data-phase', 'play');
    wireVideo(root);

    function onSkip() {
      var v = document.getElementById('crt-video');
      if (v) {
        try { v.pause(); } catch (e) {}
      }
      finish(root);
    }
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' || ev.key === 'Enter' || ev.key === ' ') {
        if (!finished) onSkip();
      }
    });
    root.addEventListener('click', function () {
      if (!finished) onSkip();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
