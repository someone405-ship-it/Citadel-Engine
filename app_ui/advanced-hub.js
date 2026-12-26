/**
 * Citadel Engine — Advanced Hub
 * Single panel that surfaces every major feature, health checks, and quick launchers.
 */
(function () {
  'use strict';

  function css() {
    if (document.getElementById('ce-adv-hub-css')) return;
    var s = document.createElement('style');
    s.id = 'ce-adv-hub-css';
    s.textContent = [
      '.ce-adv-fab{position:fixed;right:18px;bottom:88px;z-index:11050;border:0;border-radius:999px;padding:12px 16px;cursor:pointer;font-weight:700;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#f0f3f8;background:linear-gradient(135deg,#2a303c,#12161c);border:1px solid rgba(200,210,230,.28);box-shadow:0 12px 32px rgba(0,0,0,.45)}',
      '.ce-adv-root{position:fixed;inset:0;z-index:12050;display:none;align-items:center;justify-content:center;background:rgba(0,0,0,.55);backdrop-filter:blur(8px)}',
      '.ce-adv-root.is-open{display:flex}',
      '.ce-adv-panel{width:min(980px,96vw);height:min(820px,94vh);display:flex;flex-direction:column;border-radius:16px;border:1px solid rgba(160,170,190,.18);background:linear-gradient(165deg,#12161c,#0a0c10);color:#e8ecf4;overflow:hidden;font-family:ui-sans-serif,system-ui,Segoe UI,Roboto,sans-serif}',
      '.ce-adv-head{display:flex;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid rgba(160,170,190,.12)}',
      '.ce-adv-head h2{margin:0;font-size:15px}',
      '.ce-adv-head .sub{font-size:11px;color:#8b93a0}',
      '.ce-adv-head .sp{flex:1}',
      '.ce-adv-x,.ce-adv-btn{border:0;border-radius:8px;padding:7px 12px;cursor:pointer;background:rgba(255,255,255,.06);color:#d0d6e0;font-size:12px}',
      '.ce-adv-btn.primary{background:rgba(40,46,58,.98);border:1px solid rgba(210,220,235,.25);color:#fff}',
      '.ce-adv-body{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:14px}',
      '.ce-adv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}',
      '.ce-adv-card{padding:12px;border-radius:12px;border:1px solid rgba(160,170,190,.14);background:rgba(14,17,22,.95)}',
      '.ce-adv-card .g{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#8b93a0}',
      '.ce-adv-card .t{font-size:13px;font-weight:700;margin:4px 0;color:#f0f3f8}',
      '.ce-adv-card .d{font-size:12px;color:#9aa3b0;line-height:1.4}',
      '.ce-adv-card .st{display:inline-block;margin-top:8px;font-size:10px;padding:2px 8px;border-radius:999px;background:rgba(80,140,100,.15);color:#b8d4c0}',
      '.ce-adv-health{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;white-space:pre-wrap;padding:12px;border-radius:12px;border:1px solid rgba(160,170,190,.12);background:rgba(0,0,0,.35);color:#c8d0dc}',
      '.ce-adv-actions{display:flex;flex-wrap:wrap;gap:8px}'
    ].join('\n');
    document.head.appendChild(s);
  }

  function ensure() {
    css();
    if (document.getElementById('ce-adv-root')) return;
    var fab = document.createElement('button');
    fab.className = 'ce-adv-fab';
    fab.type = 'button';
    fab.textContent = 'Advanced Hub';
    fab.onclick = open;
    document.body.appendChild(fab);

    var root = document.createElement('div');
    root.id = 'ce-adv-root';
    root.className = 'ce-adv-root';
    root.innerHTML =
      '<div class="ce-adv-panel">' +
      '<div class="ce-adv-head"><div><h2>Advanced Hub</h2><div class="sub">Every surface · health · launchers · training</div></div>' +
      '<div class="sp"></div>' +
      '<button type="button" class="ce-adv-btn" id="ce-adv-refresh">Refresh</button>' +
      '<button type="button" class="ce-adv-x" id="ce-adv-close">Close</button></div>' +
      '<div class="ce-adv-body">' +
      '<div class="ce-adv-actions" id="ce-adv-actions"></div>' +
      '<div class="ce-adv-grid" id="ce-adv-grid"></div>' +
      '<div class="ce-adv-health" id="ce-adv-health">Loading diagnostics…</div>' +
      '</div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-adv-close').onclick = close;
    document.getElementById('ce-adv-refresh').onclick = load;
  }

  function open() {
    ensure();
    document.getElementById('ce-adv-root').classList.add('is-open');
    load();
  }
  function close() {
    var r = document.getElementById('ce-adv-root');
    if (r) r.classList.remove('is-open');
  }
  window.citadelOpenAdvancedHub = open;

  function actions() {
    var box = document.getElementById('ce-adv-actions');
    if (!box) return;
    box.innerHTML = '';
    function btn(label, fn, primary) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'ce-adv-btn' + (primary ? ' primary' : '');
      b.textContent = label;
      b.onclick = fn;
      box.appendChild(b);
    }
    btn('Local Chat', function () {
      if (window.citadelOpenLocalChat) window.citadelOpenLocalChat();
    }, true);
    btn('Single Agent', function () {
      document.dispatchEvent(new CustomEvent('citadel-agent-mode', { detail: { mode: 'single' } }));
      try { localStorage.setItem('citadel.agentMode', 'single'); } catch (e) {}
    });
    btn('Dual Agent', function () {
      document.dispatchEvent(new CustomEvent('citadel-agent-mode', { detail: { mode: 'dual' } }));
      try { localStorage.setItem('citadel.agentMode', 'dual'); } catch (e) {}
    });
    btn('Train memory', async function () {
      try {
        var r = await fetch('/api/local/train', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
        var j = await r.json();
        alert(j.ok ? ('Trained: ' + (j.title || j.path || 'ok')) : (j.error || 'Train failed'));
        load();
      } catch (e) { alert(String(e)); }
    });
    btn('Ping systems', load);
    btn('🏆 Badges', function () { if (window.CitadelBadges) window.CitadelBadges.openCase(); });
    btn('🔊 Sound on/off', function (e) { if (window.CitadelSounds) { var on = window.CitadelSounds.toggle(); if (e && e.target) e.target.textContent = on ? '🔊 Sound on' : '🔇 Sound off'; } });
    btn('📸 Studio snapshot', function () { if (window.CitadelAiPreview) { window.CitadelAiPreview.open(); setTimeout(function () { if (window.CitadelAiPreview.snapshot) window.CitadelAiPreview.snapshot(); }, 900); } });
    btn('🎓 Welcome tour', function () { if (window.CitadelTour) window.CitadelTour.open(); });
    btn('❄ Snow theme', function () { document.body.classList.toggle('ce-snow'); if (document.body.classList.contains('ce-snow')) document.dispatchEvent(new CustomEvent('citadel:snow', { detail: {} })); });
    btn('⬆ Check updates', function () {
      fetch('/api/update/check', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
        alert(d.ok ? ('Citadel ' + d.current + ' → latest ' + d.latest + (d.has_update ? '\n\nA new version is available:\n' + d.url : '\n\nYou are up to date.')) : ('Update check: ' + (d.error || 'unavailable offline')));
      }).catch(function (e) { alert('Update check failed: ' + e); });
    });
    [['⚒ Forge','CitadelForge'],['▦ Dashboard','CitadelDashboard'],['🎮 Templates','CitadelGameTemplates'],['🧠 Knowledge','CitadelKnowledgeVault'],['🗂 Memory','CitadelMemoryVault'],['♥ Skill Health','CitadelSkillHealth'],['🧩 Modules','CitadelUnifiedModules'],['🩺 Doctor','CitadelConnectionDoctor'],['◆ OpenCode','CitadelOpenCode'],['👁 AI Preview','CitadelAiPreview'],['🎙 Voice Studio','CitadelVoiceStudio']].forEach(function (kv) {
      btn(kv[0], function () { if (window[kv[1]]) window[kv[1]].open(); });
    });
  }

  async function load() {
    ensure();
    actions();
    var grid = document.getElementById('ce-adv-grid');
    var health = document.getElementById('ce-adv-health');
    try {
      var cap = await (await fetch('/api/capabilities', { cache: 'no-store' })).json();
      var surfaces = cap.surfaces || [];
      grid.innerHTML = surfaces.map(function (s) {
        return '<div class="ce-adv-card"><div class="g">' + (s.group || '') + '</div>' +
          '<div class="t">' + (s.name || s.id) + '</div>' +
          '<div class="d">' + (s.desc || '') + '</div>' +
          '<span class="st">' + (s.status || 'ready') + '</span></div>';
      }).join('');
    } catch (e) {
      grid.innerHTML = '<div class="ce-adv-card"><div class="t">Capabilities API offline</div><div class="d">Restart Citadel after pulling 1.3.0</div></div>';
    }
    try {
      var ping = await (await fetch('/api/diagnostics/ping', { cache: 'no-store' })).json();
      health.textContent = JSON.stringify(ping, null, 2);
    } catch (e2) {
      health.textContent = 'Diagnostics unavailable: ' + e2;
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensure);
  else ensure();
  setTimeout(ensure, 2000);
})();
