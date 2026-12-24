/* Lightweight VFX: matrix/aurora stay optional; never block UI */
(function () {
  'use strict';
  try {
    var c = document.getElementById('bg-matrix');
    if (!c || !c.getContext) return;
    var ctx = c.getContext('2d');
    if (!ctx) return;
    function resize() {
      c.width = window.innerWidth;
      c.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);
    // Soft static gradient only — avoid heavy animation loops that jank the UI
    ctx.fillStyle = 'rgba(5,5,8,0.35)';
    ctx.fillRect(0, 0, c.width, c.height);
  } catch (e) {}
})();
