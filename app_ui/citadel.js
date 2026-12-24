/* Compatibility shim — Citadel extras bootstrap */
(function () {
  'use strict';
  function load(id, src) {
    if (document.getElementById(id)) return;
    var s = document.createElement('script');
    s.id = id;
    s.src = src;
    s.defer = true;
    document.head.appendChild(s);
  }
  // Ensure secondary panels always load even if index omits them
  load('ce-branding', '/citadel-branding.js');
  load('ce-agent-bar', '/agent-mode-bar.js');
  load('ce-feature-tree', '/feature-tree.js');
  load('ce-install', '/install-panel.js');

  // Unstick splash if boot hangs > 8s
  setTimeout(function () {
    try {
      document.documentElement.removeAttribute('data-booting');
      var sp = document.getElementById('zs-splash');
      if (sp) {
        sp.style.opacity = '0';
        sp.style.pointerEvents = 'none';
        setTimeout(function () { sp.remove(); }, 400);
      }
    } catch (e) {}
  }, 8000);
})();
