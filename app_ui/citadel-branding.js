// Citadel Engine branding bootstrap
window.CITADEL_BRAND = { name: 'Citadel Engine', version: '1.2.4' };

(function () {
  'use strict';
  try {
    var ver = document.getElementById('brand-ver');
    if (ver) ver.textContent = 'V1.2.4';
    document.title = 'Citadel Engine';
  } catch (e) {}

  function load(id, src) {
    if (document.getElementById(id)) return;
    var s = document.createElement('script');
    s.id = id;
    s.src = src;
    s.async = true;
    s.onerror = function () {};
    document.head.appendChild(s);
  }

  // Prefer citadel.js primary load; these are safe no-ops if already present
  load('ce-agent-bar', '/agent-mode-bar.js');
  load('ce-feature-tree', '/feature-tree.js');
  load('ce-install', '/install-panel.js');
})();
