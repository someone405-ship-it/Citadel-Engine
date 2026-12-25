/* Citadel Engine - desktop window mode selector (Settings).
   Lets the user pick how the app opens its window without needing a
   separate runtime. Citadel Engine never requires the Microsoft Edge
   WebView2 Runtime: the native window uses the Chromium bundled with
   PyQt6-WebEngine and the fallback is the default browser. */
(function () {
  'use strict';

  var SELECT_ID = 'set-window-mode';
  var NOTE_ID = 'set-window-mode-note';
  var LABELS = {
    auto: 'Auto (native window, else browser)',
    qt: 'Native window (bundled Chromium)',
    browser: 'Default browser',
    none: 'Headless (no window)'
  };

  function el() {
    return document.getElementById(SELECT_ID);
  }

  function note() {
    return document.getElementById(NOTE_ID);
  }

  function setNote(text) {
    var n = note();
    if (n) n.textContent = text;
  }

  function apply(data) {
    var select = el();
    if (!select) return;
    var info = (data && data.window) || data || {};
    var available = info.availableModes || [];
    var current = (data && data.configuredMode) ||
                  (data && data.settings && data.settings.windowMode) ||
                  info.mode || 'auto';

    Array.prototype.forEach.call(select.options, function (option) {
      var value = option.value;
      option.textContent = LABELS[value] || value;
      option.disabled = value === 'qt' && available.indexOf('qt') === -1;
    });

    if (current && current !== 'auto' && available.indexOf(current) === -1 && current !== 'none') {
      current = 'auto';
    }
    select.value = current;

    if (info.embeddedAvailable) {
      setNote('Native window ready. No WebView2 runtime involved.');
    } else {
      setNote('Native window needs the optional PyQt6-WebEngine package. ' +
              'Your default browser always works - and never needs WebView2.');
    }
  }

  async function load() {
    try {
      var res = await fetch('/api/window/mode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: '{}'
      });
      var data = await res.json();
      apply(data);
    } catch (e) {
      setNote('Could not read the window mode.');
    }
  }

  async function save(mode) {
    try {
      var res = await fetch('/api/window/mode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode: mode })
      });
      var data = await res.json();
      if (data && data.ok) {
        apply(data);
        setNote('Window mode saved. Restart Citadel Engine to apply it.');
      } else {
        setNote((data && data.error) || 'Could not save the window mode.');
      }
    } catch (e) {
      setNote('Could not save the window mode.');
    }
  }

  function boot() {
    var select = el();
    if (!select || select.dataset.ceBound === '1') return;
    select.dataset.ceBound = '1';
    select.addEventListener('change', function () {
      save(select.value);
    });
    load();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
  setTimeout(boot, 1200);
})();
