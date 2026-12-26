/* Citadel thinking/usage layer (2.2.0) — original code.
   - Records approximate token usage events (citadel:usage) into
     localStorage per day, shown on the Dashboard strip.
   - Shows a "Task completed" banner when an agent finishes
     (citadel:task-done), auto-dismissing.
   - Upgrades the existing local-chat thinking lines with richer labels. */
(function () {
  'use strict';

  function todayKey() {
    var d = new Date();
    return 'citadel.usage.' + d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function addUsage(tokens) {
    var n = Math.max(0, Math.round(Number(tokens) || 0));
    if (!n) return;
    try {
      var k = todayKey();
      var cur = parseInt(localStorage.getItem(k) || '0', 10) || 0;
      localStorage.setItem(k, String(cur + n));
    } catch (e) {}
  }
  document.addEventListener('citadel:usage', function (e) {
    if (e.detail) addUsage(e.detail.tokens);
  });

  var bannerTimer = null;
  function showDoneBanner(label, secs) {
    var old = document.getElementById('ce-done-banner');
    if (old) old.remove();
    var b = document.createElement('div');
    b.id = 'ce-done-banner'; b.className = 'ce-done-banner';
    b.textContent = '✓ ' + (label || 'Task completed') + (secs ? ' · ' + secs + 's' : '');
    document.body.appendChild(b);
    requestAnimationFrame(function () { b.classList.add('show'); });
    clearTimeout(bannerTimer);
    bannerTimer = setTimeout(function () {
      b.classList.remove('show');
      setTimeout(function () { try { b.remove(); } catch (e) {} }, 450);
    }, 4200);
  }
  document.addEventListener('citadel:task-done', function (e) {
    var d = e.detail || {};
    showDoneBanner(d.label, d.secs);
  });

  // Richer local-chat thinking labels (existing lines get upgraded in place).
  var relabel = function () {
    var body = document.getElementById('ce-think-body');
    if (!body || body.dataset.ceRelabeled) return;
    body.dataset.ceRelabeled = '1';
    var labels = ['🧠 Loading the local model', '📚 Recalling matching skills', '🗺 Planning the steps', '🛠 Acting on tools', '🔍 Reflecting on the result'];
    body.querySelectorAll('.ce-think-line').forEach(function (node, i) {
      if (labels[i]) node.textContent = labels[i];
    });
  };
  var obs = new MutationObserver(function () { relabel(); });
  function watch() {
    var start = document.getElementById('ce-local-msgs');
    if (start) obs.observe(start, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watch); else watch();
  setTimeout(watch, 3000);

  window.CitadelUsage = {
    today: function () { try { return parseInt(localStorage.getItem(todayKey()) || '0', 10) || 0; } catch (e) { return 0; } },
    add: addUsage, todayKey: todayKey
  };
})();
