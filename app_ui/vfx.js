/* Citadel VFX (2.1.0) — lightweight animated aurora canvas.
   Original code. Respects prefers-reduced-motion, pauses when the tab is
   hidden, and never blocks boot: if anything throws, the UI is unaffected. */
(function () {
  'use strict';
  try {
    var c = document.getElementById('bg-matrix');
    if (!c || !c.getContext) { window.CitadelVfx = { ready: false }; return; }
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var ctx = c.getContext('2d');
    if (!ctx) { window.CitadelVfx = { ready: false }; return; }
    var W = 0, H = 0, raf = null, t0 = performance.now();
    var orbs = [
      { x: 0.22, y: 0.30, r: 0.34, hue: 222, sp: 0.11 },
      { x: 0.78, y: 0.18, r: 0.28, hue: 268, sp: 0.07 },
      { x: 0.62, y: 0.82, r: 0.30, hue: 190, sp: 0.09 }
    ];
    function resize() {
      W = c.width = Math.max(1, Math.floor(window.innerWidth * 0.5));
      H = c.height = Math.max(1, Math.floor(window.innerHeight * 0.5));
      if (reduced) draw(0);
    }
    function draw(now) {
      var t = (now - t0) / 1000;
      ctx.clearRect(0, 0, W, H);
      ctx.globalCompositeOperation = 'lighter';
      orbs.forEach(function (o, i) {
        var x = (o.x + Math.sin(t * o.sp + i * 2.1) * 0.05) * W;
        var y = (o.y + Math.cos(t * o.sp * 0.8 + i) * 0.05) * H;
        var r = o.r * Math.max(W, H);
        var g = ctx.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, 'hsla(' + o.hue + ',85%,65%,0.20)');
        g.addColorStop(1, 'hsla(' + o.hue + ',85%,65%,0)');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      });
      ctx.globalCompositeOperation = 'source-over';
    }
    function frame(now) { draw(now || performance.now()); raf = requestAnimationFrame(frame); }
    function start() { if (!raf && !reduced && !document.hidden) raf = requestAnimationFrame(frame); }
    function stop() { if (raf) cancelAnimationFrame(raf); raf = null; }
    resize();
    window.addEventListener('resize', resize);
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) stop(); else { t0 = performance.now(); start(); }
    });
    start();
    window.CitadelVfx = { ready: true, stop: stop, start: start };
  } catch (e) {
    window.CitadelVfx = { ready: false };
  }
})();
