/* Citadel Engine runtime glue: UI liveness heartbeat + help video.
 *
 * The desktop launcher keeps the engine alive only while this page is open. A
 * browser app-mode window can hand its process off to an already-running
 * browser, so closing the window is not always visible to the launcher. This
 * page therefore reports in on an interval while visible; when the pings stop,
 * the launcher knows the window was closed and shuts the engine down instead of
 * running invisibly in the background.
 *
 * The help video is optional. If no file is bundled under /media/, the Help
 * button is hidden instead of showing a broken player.
 */
(function () {
  'use strict';

  var HEARTBEAT_PATH = '/api/ui/heartbeat';
  var HEARTBEAT_INTERVAL_MS = 5000;

  function sendHeartbeat() {
    if (document.visibilityState === 'hidden') return;
    try {
      fetch(HEARTBEAT_PATH, { method: 'GET', cache: 'no-store', keepalive: true })
        .catch(function () { /* server may already be shutting down */ });
    } catch (error) { /* networking unavailable; retry on next tick */ }
  }

  function startHeartbeat() {
    sendHeartbeat();
    window.setInterval(sendHeartbeat, HEARTBEAT_INTERVAL_MS);
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'visible') sendHeartbeat();
    });
  }

  var HELP_CANDIDATES = [
    '/media/help-video.mp4',
    '/media/help-video.webm',
    '/media/help.mp4',
    '/media/tutorial.mp4',
    '/help-video.mp4'
  ];

  function resolveHelpVideo() {
    return HELP_CANDIDATES.reduce(function (chain, url) {
      return chain.then(function (found) {
        if (found) return found;
        return fetch(url, { method: 'HEAD', cache: 'no-store' })
          .then(function (response) { return response.ok ? url : null; })
          .catch(function () { return null; });
      });
    }, Promise.resolve(null));
  }

  function openHelpVideo(dialog, url) {
    var video = dialog.querySelector('video');
    if (!video) return;
    var source = video.querySelector('source');
    if (source) {
      if (source.getAttribute('src') !== url) source.setAttribute('src', url);
    } else {
      source = document.createElement('source');
      source.setAttribute('src', url);
      source.setAttribute('type', url.indexOf('.webm') !== -1 ? 'video/webm' : 'video/mp4');
      video.appendChild(source);
    }
    try { video.load(); } catch (error) { /* ignore unsupported load */ }
  }

  function startHelpVideo() {
    var dialog = document.getElementById('citadel-help-video');
    if (!dialog) return;
    var openButton = document.getElementById('btn-open-help-video');
    var closeButton = document.getElementById('btn-close-help-video');
    var errorBox = document.getElementById('citadel-help-video-error');

    function showError(message) {
      if (errorBox) {
        errorBox.textContent = message;
        errorBox.style.display = 'block';
      }
    }

    resolveHelpVideo().then(function (url) {
      if (!url) {
        // No tutorial bundled in this build: hide the entry point entirely so the
        // user never sees a player that cannot play anything.
        if (openButton) openButton.style.display = 'none';
        return;
      }
      if (openButton) {
        openButton.style.display = 'inline-flex';
        openButton.addEventListener('click', function () {
          if (errorBox) errorBox.style.display = 'none';
          openHelpVideo(dialog, url);
          try { dialog.showModal(); } catch (error) { dialog.setAttribute('open', ''); }
        });
      }
      dialog.addEventListener('click', function (event) {
        if (event.target === dialog) dialog.close();
      });
    });

    if (closeButton) {
      closeButton.addEventListener('click', function () {
        try { dialog.close(); } catch (error) { dialog.removeAttribute('open'); }
        var video = dialog.querySelector('video');
        if (video) video.pause();
      });
    }

    var video = dialog.querySelector('video');
    if (video) {
      video.addEventListener('error', function () {
        showError('The help video could not be loaded. Reinstall Citadel Engine to restore it.');
      });
      video.addEventListener('loadedmetadata', function () {
        if (errorBox) errorBox.style.display = 'none';
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      startHeartbeat();
      startHelpVideo();
    });
  } else {
    startHeartbeat();
    startHelpVideo();
  }
})();
