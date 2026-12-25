/* Citadel Engine — ensure studio + cinematic assets load for VBS shell */
(function () {
  function addCss(href) {
    if (document.querySelector('link[href="' + href + '"]')) return;
    var l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = href;
    document.head.appendChild(l);
  }
  function loadChain(list, i) {
    if (i >= list.length) return;
    var src = list[i];
    if (document.querySelector('script[src="' + src + '"]')) return loadChain(list, i + 1);
    var s = document.createElement('script');
    s.src = src;
    s.onload = function () { loadChain(list, i + 1); };
    s.onerror = function () { loadChain(list, i + 1); };
    document.body.appendChild(s);
  }
  addCss('/crt-startup.css');
  addCss('/sculta-studio.css');
  addCss('/opensidian-graph.css');
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      loadChain(['/crt-startup.js', '/sculta-studio.js', '/opensidian-graph.js'], 0);
    });
  } else {
    loadChain(['/crt-startup.js', '/sculta-studio.js', '/opensidian-graph.js'], 0);
  }
})();
