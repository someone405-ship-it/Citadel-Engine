// Citadel Engine branding bootstrap
window.CITADEL_BRAND = { name: 'Citadel Engine', version: '2.4.0' };

(function () {
  'use strict';
  try {
    var ver = document.getElementById('brand-ver');
    if (ver) ver.textContent = 'V2.4.0';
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

  load('ce-agent-bar', '/agent-mode-bar.js');
  load('ce-feature-tree', '/feature-tree.js');
  load('ce-install', '/install-panel.js');
  load('ce-advanced-hub', '/advanced-hub.js');

  function liftHub() {
    var fab = document.querySelector('.ce-adv-fab');
    if (fab) fab.style.bottom = '148px';
  }
  setTimeout(liftHub, 800);
  setTimeout(liftHub, 2500);
})();
