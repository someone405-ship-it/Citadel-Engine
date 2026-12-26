/* Citadel Engine — cinematic intro overlay (2.1.0 rewrite, original code).
   Plays /media/citadel-cinematic-intro.mp4 ONLY when the file really exists;
   otherwise (the common case) it finishes instantly instead of holding a
   black screen. Hard cap 6s. Click / Esc / Enter / Space / Skip button exit.
   Respects localStorage citadel.skipStartup=1 and prefers-reduced-motion. */
(function () {
  'use strict';
  var ROOT_ID = 'crt-startup';
  var VIDEO_SRC = '/media/citadel-cinematic-intro.mp4';
  var MAX_MS = 6000;
  var finished = false;

  function reducedMotion() {
    try { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
    catch (e) { return false; }
  }
  function skipSaved() {
    try { return localStorage.getItem('citadel.skipStartup') === '1'; } catch (e) { return false; }
  }
  function revealUi() {
    var splash = document.getElementById('ce-splash');
    if (splash) {
      splash.classList.add('is-done');
      try { splash.hidden = true; splash.style.display = 'none'; } catch (e) {}
    }
    try {
      document.documentElement.removeAttribute('data-booting');
      document.documentElement.removeAttribute('data-crt-booting');
      document.body.classList.add('crt-ready');
    } catch (e) {}
  }
  function finish(root) {
    if (finished) return;
    finished = true;
    if (root) {
      try {
        root.setAttribute('data-phase', 'done');
        root.classList.add('crt-exit');
        window.setTimeout(function () { try { root.remove(); } catch (e) {} }, 420);
      } catch (e) { try { root.remove(); } catch (e2) {} }
    }
    revealUi();
    try { window.dispatchEvent(new CustomEvent('citadel:crt-startup-complete')); } catch (e) {}
  }

  function boot() {
    revealUi(); // never trap the user behind the splash if anything below fails
    if (skipSaved() || reducedMotion()) { finish(null); return; }

    // Probe first: a missing intro (404) must cost ~0 ms, not a black screen.
    var probe = new XMLHttpRequest();
    probe.open('HEAD', VIDEO_SRC, true);
    probe.timeout = 1200;
    probe.onreadystatechange = function () {
      if (probe.readyState !== 4) return;
      var type = '';
      try { type = probe.getResponseHeader('Content-Type') || ''; } catch (e) {}
      if (probe.status >= 200 && probe.status < 300 && type.indexOf('video') !== -1) playIntro();
      else finish(null);
    };
    probe.onerror = function () { finish(null); };
    probe.ontimeout = function () { finish(null); };
    try { probe.send(); } catch (e) { finish(null); }
  }

  function playIntro() {
    var root = document.createElement('div');
    root.id = ROOT_ID; root.className = 'crt-startup';
    root.setAttribute('role', 'status'); root.setAttribute('aria-label', 'Citadel Engine starting');
    root.innerHTML =
      '<div class="crt-video-wrap"><video id="crt-video" class="crt-video" playsinline preload="auto" muted></video>' +
      '<button type="button" class="crt-skip" id="crt-skip">Skip intro</button>' +
      '<div class="crt-skip-hint">Click, Esc or Space to skip</div></div>';
    document.body.appendChild(root);
    document.documentElement.setAttribute('data-crt-booting', '1');
    var video = root.querySelector('#crt-video');
    var safety = window.setTimeout(function () { finish(root); }, MAX_MS);
    function done() { window.clearTimeout(safety); finish(root); }
    video.addEventListener('ended', done);
    video.addEventListener('error', done);
    root.addEventListener('click', done);
    document.addEventListener('keydown', function onKey(ev) {
      if (ev.key === 'Escape' || ev.key === 'Enter' || ev.key === ' ') {
        document.removeEventListener('keydown', onKey); done();
      }
    });
    video.src = VIDEO_SRC;
    var p = video.play();
    if (p && p.catch) p.catch(function () {
      video.muted = true;
      video.play().catch(done);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  window.CitadelCrtStartup = { finish: function () { finish(document.getElementById(ROOT_ID)); } };
})();
