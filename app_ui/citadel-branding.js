// Citadel Engine branding bootstrap
(function () {
  'use strict';

  // The VERSION file is the single source of truth. The literal below is only
  // a placeholder for the few milliseconds before /api/status answers.
  var FALLBACK_VERSION = '2.0.1';

  window.CITADEL_BRAND = { name: 'Citadel Engine', version: FALLBACK_VERSION };

  function paint(version) {
    if (!version) return;
    window.CITADEL_BRAND.version = version;
    var ver = document.getElementById('brand-ver');
    if (ver) ver.textContent = 'V' + version;
  }

  try {
    paint(FALLBACK_VERSION);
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

  // index.html already declares these modules. Loading them again here would
  // execute every panel twice, so each one is only pulled in when it is
  // missing.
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

  function syncVersion() {
    if (typeof fetch !== 'function') return;
    fetch('/api/status', { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (data) { paint(data && data.version); })
      .catch(function () {});
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', syncVersion);
  } else {
    syncVersion();
  }
})();
