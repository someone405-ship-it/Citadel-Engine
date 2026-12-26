/* Citadel Engine — AI tab bar above the chatbox
   Tabs: AI Chat · Sculta 3D · OpenSidian · Agent Ops · Mission Control.
   Sculta 3D / OpenSidian open their live overlays so the user can watch
   what the AI is building. Black / gray HUD. */
(function () {
  'use strict';

  var bar = null;
  var statusEl = null;
  var tabs = [];

  function setView(name) {
    try {
      if (window.ZSWorkspace && typeof window.ZSWorkspace.setView === 'function') {
        window.ZSWorkspace.setView(name);
        return;
      }
    } catch (e) {}
    var nav = document.querySelector('.nav-item[data-view="' + name + '"]');
    if (nav) { nav.click(); return; }
    var view = document.getElementById('view-' + name);
    if (view) {
      document.querySelectorAll('.view').forEach(function (v) { v.classList.remove('active'); });
      view.classList.add('active');
    }
  }

  function setActive(name) {
    tabs.forEach(function (t) {
      t.classList.toggle('is-active', t.getAttribute('data-ai-tab') === name);
    });
  }

  function setStatus(text) {
    if (statusEl) statusEl.textContent = text;
  }

  function openSculta() {
    try {
      if (window.CitadelScultaStudio && window.CitadelScultaStudio.open) {
        window.CitadelScultaStudio.open();
        setStatus('SCULTA 3D · LIVE VIEWPORT');
        return;
      }
    } catch (e) {}
    setView('sculta');
    setStatus('SCULTA STUDIO · WORKSPACE');
  }

  function openOpenSidian() {
    try {
      if (window.CitadelOpenSidian && window.CitadelOpenSidian.open) {
        window.CitadelOpenSidian.open();
        setStatus('OPENSIDIAN · CONNECTION GRAPH');
        return;
      }
    } catch (e) {}
    setView('obsidian');
    setStatus('OPENSIDIAN STUDIO · VAULT');
  }

  function wire() {
    bar = document.getElementById('ai-tabbar');
    if (!bar || bar.dataset.aiTabBound) return;
    bar.dataset.aiTabBound = '1';
    statusEl = document.getElementById('ai-tabbar-status');
    tabs = Array.prototype.slice.call(bar.querySelectorAll('.ai-tab'));

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('data-ai-tab');
        if (target === 'sculta-3d') { openSculta(); return; }
        if (target === 'opensidian') { openOpenSidian(); return; }
        setView(target);
        setActive(target);
        setStatus(
          target === 'chat' ? 'AI CHAT · READY' :
          target === 'castle' ? 'AGENT OPS · AI OPERATIONS' :
          target === 'citadel' ? 'MISSION CONTROL · DUAL AI' : target.toUpperCase()
        );
      });
    });

    // Keep the tab highlight in sync with sidebar navigation.
    document.querySelectorAll('.nav-item[data-view]').forEach(function (nav) {
      nav.addEventListener('click', function () {
        var v = nav.getAttribute('data-view');
        if (v === 'chat' || v === 'castle' || v === 'citadel') {
          setActive(v);
          setStatus(v === 'chat' ? 'AI CHAT · READY' : v.toUpperCase());
        }
      });
    });

    setActive('chat');
    setStatus('AI CHAT · READY');
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', wire);
  } else {
    wire();
  }
  // app.js re-renders the sidebar via React — re-bind on a delay too.
  setTimeout(wire, 1200);
})();
