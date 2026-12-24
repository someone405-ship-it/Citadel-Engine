// Citadel Engine branding bootstrap
window.CITADEL_BRAND = { name: 'Citadel Engine', version: '1.0.0' };

function _ceLoadScript(id, src) {
  if (document.getElementById(id)) return;
  var s = document.createElement('script');
  s.id = id;
  s.src = src;
  s.async = true;
  s.onerror = function () {};
  document.head.appendChild(s);
}

_ceLoadScript('citadel-agent-mode-bar-script', '/agent-mode-bar.js');
_ceLoadScript('citadel-feature-tree-script', '/feature-tree.js');
_ceLoadScript('citadel-install-panel-script', '/install-panel.js');
