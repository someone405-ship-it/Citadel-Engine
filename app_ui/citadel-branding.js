// Citadel Engine branding + agent-mode bootstrap
window.CITADEL_BRAND = { name: 'Citadel Engine', version: '1.0.0' };

// Load dual/single agent bar (above chat). Safe if file is missing.
(function loadAgentBar() {
  if (document.getElementById('citadel-agent-mode-bar-script')) return;
  var s = document.createElement('script');
  s.id = 'citadel-agent-mode-bar-script';
  s.src = '/agent-mode-bar.js';
  s.async = true;
  s.onerror = function () {
    /* optional asset */
  };
  document.head.appendChild(s);
})();
