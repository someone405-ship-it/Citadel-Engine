/** Citadel hotkeys: Ctrl+Shift+H Advanced Hub, Ctrl+Shift+L Local Chat */
(function () {
  document.addEventListener('keydown', function (e) {
    if (!(e.ctrlKey && e.shiftKey)) return;
    var k = (e.key || '').toLowerCase();
    if (k === 'h') {
      e.preventDefault();
      if (window.citadelOpenAdvancedHub) window.citadelOpenAdvancedHub();
    } else if (k === 'l') {
      e.preventDefault();
      if (window.citadelOpenLocalChat) window.citadelOpenLocalChat();
    }
  });
})();
