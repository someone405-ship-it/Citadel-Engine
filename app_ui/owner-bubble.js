/* Citadel Engine — floating owner shout-out bubble
   Credits original creator @jason_d3v + Discord server. */
(function () {
  'use strict';

  var OWNER = '@jason_d3v';
  var DISCORD = 'https://discord.gg/mSx6RJv4Rx';
  var STORAGE_KEY = 'citadel.ownerBubble.collapsed';

  function openUrl(url) {
    try {
      if (window.api && typeof window.api === 'function') {
        window.api('/api/open_url', { url: url });
        return;
      }
    } catch (e) {}
    try {
      fetch('/api/open_url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: url })
      }).catch(function () {
        window.open(url, '_blank', 'noopener,noreferrer');
      });
    } catch (e2) {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  }

  function fixTypos() {
    try {
      document.querySelectorAll('.citadel-owner-credit strong, .citadel-owner-banner strong').forEach(function (el) {
        if (el.textContent && el.textContent.indexOf('shou-out') !== -1) {
          el.innerHTML = el.innerHTML.replace(/shou-out/gi, 'shout-out');
        }
      });
    } catch (e) {}
  }

  function ensureSidebarShoutout() {
    var bottom = document.querySelector('.side-bottom');
    if (!bottom) return;
    var existing = bottom.querySelector('.owner-shoutout');
    if (!existing) {
      var box = document.createElement('div');
      box.className = 'owner-shoutout';
      box.innerHTML =
        '<span class="owner-shoutout-tag">ORIGINAL CREATOR</span>' +
        '<strong>' + OWNER + '</strong>' +
        '<small>Respect to the original project creator</small>';
      bottom.insertBefore(box, bottom.firstChild);
    }
    var row = bottom.querySelector('.social-row');
    if (row && !row.querySelector('[data-url*="discord.gg"]')) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'social-btn';
      btn.setAttribute('data-url', DISCORD);
      btn.textContent = 'Discord';
      row.appendChild(btn);
    }
  }

  function mountBubble() {
    if (document.getElementById('ce-owner-bubble')) return;
    var collapsed = false;
    try { collapsed = localStorage.getItem(STORAGE_KEY) === '1'; } catch (e) {}

    var root = document.createElement('div');
    root.id = 'ce-owner-bubble';
    root.className = 'ce-owner-bubble' + (collapsed ? ' is-collapsed' : '');
    root.setAttribute('role', 'complementary');
    root.setAttribute('aria-label', 'Original creator shout-out');

    root.innerHTML =
      '<button type="button" class="ce-owner-bubble-fab" id="ce-owner-bubble-toggle" title="Original creator">' +
      '  <span class="ce-owner-bubble-fab-dot" aria-hidden="true"></span>' +
      '  <span class="ce-owner-bubble-fab-label">@</span>' +
      '</button>' +
      '<div class="ce-owner-bubble-card">' +
      '  <button type="button" class="ce-owner-bubble-close" id="ce-owner-bubble-close" aria-label="Collapse">×</button>' +
      '  <div class="ce-owner-bubble-brand"><img class="ce-owner-bubble-logo" src="/citadel-engine-icon.png" alt="Citadel Engine" width="30" height="30" /><span>Citadel Engine</span></div>' +
      '  <div class="ce-owner-bubble-kicker">Shout-out</div>' +
      '  <div class="ce-owner-bubble-title">Original creator</div>' +
      '  <div class="ce-owner-bubble-handle">' + OWNER + '</div>' +
      '  <p class="ce-owner-bubble-body">Respect to the original project creator. Community lives on Discord.</p>' +
      '  <div class="ce-owner-bubble-actions">' +
      '    <button type="button" class="ce-owner-bubble-btn primary" data-ce-discord>Join Discord</button>' +
      '    <button type="button" class="ce-owner-bubble-btn" data-ce-copy>Copy @</button>' +
      '  </div>' +
      '</div>';

    document.body.appendChild(root);

    function setCollapsed(v) {
      collapsed = !!v;
      root.classList.toggle('is-collapsed', collapsed);
      try { localStorage.setItem(STORAGE_KEY, collapsed ? '1' : '0'); } catch (e) {}
    }

    document.getElementById('ce-owner-bubble-toggle').addEventListener('click', function () {
      setCollapsed(false);
    });
    document.getElementById('ce-owner-bubble-close').addEventListener('click', function () {
      setCollapsed(true);
    });
    root.querySelector('[data-ce-discord]').addEventListener('click', function () {
      openUrl(DISCORD);
    });
    root.querySelector('[data-ce-copy]').addEventListener('click', function () {
      try { navigator.clipboard.writeText(OWNER); } catch (e) {}
      if (typeof window.showToast === 'function') window.showToast('Copied ' + OWNER);
    });

    try {
      if (localStorage.getItem('citadel.ownerBubble.seen') !== '1') {
        setCollapsed(false);
        localStorage.setItem('citadel.ownerBubble.seen', '1');
        setTimeout(function () { setCollapsed(true); }, 8000);
      }
    } catch (e) {}
  }

  function boot() {
    fixTypos();
    ensureSidebarShoutout();
    mountBubble();
    setTimeout(fixTypos, 1500);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
  window.CitadelOwnerBubble = { open: function () {
    var el = document.getElementById('ce-owner-bubble');
    if (el) el.classList.remove('is-collapsed');
  } };
})();
