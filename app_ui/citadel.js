/* Compatibility shim — Citadel extras bootstrap */
(function () {
  'use strict';
  function loadCss(href) {
    if (document.querySelector('link[href="' + href + '"]')) return;
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = href;
    document.head.appendChild(l);
  }
  function load(id, src, defer) {
    if (document.getElementById(id)) return;
    var s = document.createElement('script');
    s.id = id;
    s.src = src;
    s.defer = !!defer;
    document.head.appendChild(s);
  }

  // Black/gray studio UI + cinematic intro (CitadelEngine.vbs shell)
  loadCss('/crt-startup.css');
  loadCss('/sculta-studio.css');
  loadCss('/opensidian-graph.css');
  // CRT first (not deferred) so intro can start before splash timeout
  load('ce-crt-startup', '/crt-startup.js', false);
  load('ce-sculta-studio', '/sculta-studio.js', true);
  load('ce-opensidian', '/opensidian-graph.js', true);
  load('ce-owner-bubble', '/owner-bubble.js', true);

  // Secondary panels
  load('ce-branding', '/citadel-branding.js', true);
  load('ce-agent-bar', '/agent-mode-bar.js', true);
  load('ce-feature-tree', '/feature-tree.js', true);
  load('ce-install', '/install-panel.js', true);

  // Unstick splash if boot hangs > 12s (allow cinematic to finish)
  setTimeout(function () {
    try {
      document.documentElement.removeAttribute('data-booting');
      var sp = document.getElementById('zs-splash');
      if (sp) {
        sp.style.opacity = '0';
        sp.style.pointerEvents = 'none';
        setTimeout(function () { try { sp.remove(); } catch (e) {} }, 400);
      }
    } catch (e) {}
  }, 12000);
})();
