/* Citadel UI sounds (2.3.0) — tiny WebAudio synth, no audio assets.
   Original code. Every sound is generated; nothing is downloaded.
   Toggle lives in Advanced Hub (localStorage citadel.sound). */
(function () {
  'use strict';
  var ctx = null, lastClick = 0;

  function enabled() {
    try { return localStorage.getItem('citadel.sound') !== '0'; } catch (e) { return true; }
  }
  function ac() {
    if (!enabled()) return null;
    try {
      if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
      if (ctx.state === 'suspended') ctx.resume();
      return ctx;
    } catch (e) { return null; }
  }
  function tone(freq, t0, dur, type, gain) {
    var a = ac(); if (!a) return;
    var o = a.createOscillator(), g = a.createGain();
    o.type = type || 'sine'; o.frequency.value = freq;
    var start = a.currentTime + (t0 || 0);
    g.gain.setValueAtTime(0.0001, start);
    g.gain.exponentialRampToValueAtTime(gain || 0.12, start + 0.015);
    g.gain.exponentialRampToValueAtTime(0.0001, start + (dur || 0.18));
    o.connect(g); g.connect(a.destination);
    o.start(start); o.stop(start + (dur || 0.18) + 0.05);
  }
  function click() { tone(660, 0, 0.07, 'triangle', 0.06); }
  function chime() { tone(880, 0, 0.22, 'sine', 0.1); tone(1318, 0.09, 0.3, 'sine', 0.09); }
  function sparkle() { [1046, 1318, 1568].forEach(function (f, i) { tone(f, i * 0.06, 0.16, 'triangle', 0.08); }); }
  function fanfare() { [523, 659, 784, 1046].forEach(function (f, i) { tone(f, i * 0.09, 0.34, 'triangle', 0.11); }); }

  document.addEventListener('pointerdown', function () { ac(); }, { passive: true });
  document.addEventListener('click', function (e) {
    var now = Date.now();
    if (now - lastClick < 120) return;
    if (e.target && e.target.closest && e.target.closest('.ce2-fab, .ce2-btn, .ce-prev-proj')) {
      lastClick = now; click();
    }
  });
  document.addEventListener('citadel:task-done', function () { chime(); });
  document.addEventListener('citadel:badge', function () { fanfare(); });
  document.addEventListener('citadel:forge', function () { sparkle(); });

  window.CitadelSounds = {
    ready: true, click: click, chime: chime, sparkle: sparkle, fanfare: fanfare,
    enabled: enabled,
    toggle: function () {
      var next = enabled() ? '0' : '1';
      try { localStorage.setItem('citadel.sound', next); } catch (e) {}
      if (next === '1') chime();
      return next === '1';
    }
  };
})();
