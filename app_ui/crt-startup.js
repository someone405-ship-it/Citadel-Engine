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
      try {
        splash.style.display = 'none';
        splash.style.pointerEvents = 'none';
        splash.setAttribute('hidden', '');
      } catch (e) {}
    }
    try {
      document.documentElement.setAttribute('data-booting', '0');
      document.documentElement.removeAttribute('data-booting');
    } catch (e) {}
  }

  function finish(root) {
    if (finished) return;
    finished = true;
    if (root) {
      try {
        root.setAttribute('data-phase', 'done');
        root.classList.add('crt-exit');
        window.setTimeout(function () {
          try { root.remove(); } catch (e) {}
        }, 420);
      } catch (e) {
        try { root.remove(); } catch (e2) {}
      }
    }
    hideLegacySplash();
    try {
      document.documentElement.removeAttribute('data-crt-booting');
      document.body.classList.add('crt-ready');
    } catch (e) {}
    try {
      window.dispatchEvent(new CustomEvent('citadel:crt-startup-complete'));
    } catch (e) {}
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
      '  <video id="crt-video" class="crt-video" playsinline preload="auto" muted></video>' +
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
    video.muted = true; // autoplay policies: start muted, unmute if allowed

    var safety = window.setTimeout(function () { finish(root); }, 12000);

    function done() {
      window.clearTimeout(safety);
      finish(root);
    }

    video.addEventListener('ended', done);
    video.addEventListener('error', function () {
      // Missing file or bad codec — open UI quickly instead of hanging on black
      window.setTimeout(done, 250);
    });

    var playPromise = video.play();
    if (playPromise && typeof playPromise.catch === 'function') {
      playPromise.then(function () {
        try {
          video.muted = false;
          video.volume = 0.85;
        } catch (e) {}
      }).catch(function () {
        // still try muted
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
