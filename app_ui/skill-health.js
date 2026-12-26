/* Citadel Skill Health (2.1.0) — audits the skills library. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  var root = null;
  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-sh-root'; root.setAttribute('hidden', '');
    root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>Skill Health</h2><div class="ce2-sub">Library audit — duplicates, missing frontmatter, size</div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-sh-refresh">Re-scan</button><button type="button" class="ce2-btn" id="ce-sh-close">Close</button></div><div class="ce2-body"><div id="ce-sh-summary" class="ce2-chips"></div><div class="ce2-grid" id="ce-sh-cats"></div><pre class="ce2-pre" id="ce-sh-issues">Loading…</pre></div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-sh-close').addEventListener('click', close);
    document.getElementById('ce-sh-refresh').addEventListener('click', load);
    return root;
  }
  function ensureFab() {
    if (document.getElementById('ce-sh-fab')) return;
    var fab = el('button', 'ce2-fab', '♥'); fab.id = 'ce-sh-fab'; fab.type = 'button';
    fab.title = 'Skill Health'; fab.setAttribute('aria-label', 'Open Skill Health'); fab.style.bottom = '202px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }
  function load() {
    ensureRoot();
    var pre = document.getElementById('ce-sh-issues');
    pre.textContent = 'Scanning library… (5200+ skills, may take a moment)';
    return fetch('/api/skills/health', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
      var s = d.summary || {};
      var sum = document.getElementById('ce-sh-summary'); sum.innerHTML = '';
      ['total', 'enabled', 'errors', 'warnings', 'info'].forEach(function (k) {
        sum.appendChild(el('span', 'ce2-chip', k + ': ' + (s[k] != null ? s[k] : '—')));
      });
      sum.appendChild(el('span', 'ce2-pill ' + (d.status === 'fail' ? 'fail' : d.status === 'warn' ? 'warn' : ''), 'status: ' + (d.status || 'ok')));
      var cats = document.getElementById('ce-sh-cats'); cats.innerHTML = '';
      Object.keys(d.categories || {}).sort().forEach(function (k) {
        var c = el('div', 'ce2-card'); c.appendChild(el('div', 't', k)); c.appendChild(el('div', 'd', d.categories[k] + ' skills')); cats.appendChild(c);
      });
      var issues = d.issues || [];
      pre.textContent = issues.length
        ? issues.map(function (i) { return '[' + i.severity + '] ' + i.file + ' — ' + i.message; }).join('\n')
        : 'No issues.';
    }).catch(function (e) { pre.textContent = 'Skill health failed: ' + e; });
  }
  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); load(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelSkillHealth = { ready: true, open: open, close: close, refresh: load };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
