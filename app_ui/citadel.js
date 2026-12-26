/* Citadel Engine extras bootstrap (2.1.0 rewrite, original code).
   Loads optional panels after the main bundle; guarantees the splash is
   lifted within 4s even if the main bundle stalls. */
(function () {
  'use strict';
  function loadCss(href) {
    if (document.querySelector('link[href="' + href + '"]')) return;
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href;
    document.head.appendChild(l);
  }
  function load(id, src) {
    if (document.getElementById(id)) return;
    var s = document.createElement('script'); s.id = id; s.src = src; s.defer = true;
    document.head.appendChild(s);
  }
  loadCss('/crt-startup.css');
  loadCss('/sculta-studio.css');
  loadCss('/opensidian-graph.css');
  loadCss('/owner-bubble.css');
  loadCss('/forge.css');
  load('ce-crt-startup', '/crt-startup.js');
  load('ce-sculta-studio', '/sculta-studio.js');
  load('ce-opensidian', '/opensidian-graph.js');
  load('ce-owner-bubble', '/owner-bubble.js');
  load('ce-local-chat', '/local-chat.js');
  load('ce-advanced-hub', '/advanced-hub.js');
  load('ce-hotkeys', '/ce-hotkeys.js');
  load('ce-forge', '/forge.js');
  loadCss('/citadel-polish.css');
  load('ce-opencode', '/opencode-panel.js');
  load('ce-ai-preview', '/ai-preview.js');
  load('ce-tour', '/welcome-tour.js');
  load('ce-thinking', '/thinking-anim.js');
  load('ce-sounds', '/sounds.js');
  load('ce-badges', '/achievements.js');
  load('ce-voice', '/voice-studio.js');
  load('ce-branding', '/citadel-branding.js');
  load('ce-agent-bar', '/agent-mode-bar.js');
  load('ce-feature-tree', '/feature-tree.js');
  load('ce-install', '/install-panel.js');

  function liftSplash() {
    try {
      document.documentElement.removeAttribute('data-booting');
      var sp = document.getElementById('ce-splash');
      if (sp && !sp.classList.contains('is-done')) {
        sp.classList.add('is-done');
        sp.style.opacity = '0'; sp.style.pointerEvents = 'none';
        setTimeout(function () { try { sp.remove(); } catch (e) {} }, 400);
      }
    } catch (e) {}
  }
  // Main bundle normally lifts the splash at ~1.5s; this is only a failsafe.
  setTimeout(liftSplash, 4000);
  document.addEventListener('citadel:crt-startup-complete', liftSplash);
  // Clicking the splash always skips straight into the workspace.
  document.addEventListener('click', function (e) {
    if (e.target && e.target.closest && e.target.closest('#ce-splash')) liftSplash();
  });
})();
