/** Citadel Engine — Voice Studio panel (companion to OpenSidian / Sculta) */
(function () {
  'use strict';

  function ensureStyles() {
    if (document.getElementById('ce-voicestudio-css')) return;
    const s = document.createElement('style');
    s.id = 'ce-voicestudio-css';
    s.textContent = `
      .ce-vs-panel {
        padding: 16px; max-width: 720px; margin: 0 auto;
        font-family: ui-sans-serif, system-ui, Segoe UI, Roboto, sans-serif;
        color: #e2e8f0;
      }
      .ce-vs-panel h2 { margin: 0 0 8px; font-size: 1.35rem; }
      .ce-vs-panel p { color: #94a3b8; line-height: 1.45; }
      .ce-vs-card {
        margin-top: 14px; padding: 14px; border-radius: 14px;
        background: linear-gradient(145deg, rgba(244,63,94,.12), rgba(99,102,241,.12));
        border: 1px solid rgba(148,163,184,.25);
      }
      .ce-vs-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
      .ce-vs-row button, .ce-vs-row a.btn {
        cursor: pointer; border: 0; border-radius: 10px; padding: 8px 14px;
        font-weight: 600; font-size: 13px; text-decoration: none; color: #fff;
        background: linear-gradient(135deg, #f43f5e, #6366f1);
      }
      .ce-vs-row button.secondary { background: rgba(30,41,59,.9); border: 1px solid #475569; }
      .ce-vs-status { font-size: 13px; margin-top: 10px; }
      .ce-vs-status.ok { color: #34d399; }
      .ce-vs-status.bad { color: #fbbf24; }
      .ce-vs-panel textarea {
        width: 100%; min-height: 72px; margin-top: 8px; border-radius: 10px;
        border: 1px solid #334155; background: #0f172a; color: #e2e8f0; padding: 10px;
        box-sizing: border-box;
      }
      .ce-vs-log { font-family: ui-monospace, monospace; font-size: 12px; white-space: pre-wrap;
        background: #020617; border-radius: 10px; padding: 10px; margin-top: 10px; max-height: 180px; overflow: auto; }
    `;
    document.head.appendChild(s);
  }

  function injectNav() {
    const nav = document.getElementById('side-nav') || document.querySelector('.side-nav');
    if (!nav || nav.querySelector('[data-view="voicestudio"]')) return;
    const btn = document.createElement('button');
    btn.className = 'nav-item unified-nav-item';
    btn.type = 'button';
    btn.setAttribute('data-view', 'voicestudio');
    btn.innerHTML = `
      <span class="nav-ic"><svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg></span>
      <span class="nav-text"><span class="nav-title">Voice Studio</span><span class="nav-sub">TTS · SFX · MCP :3900</span></span>
      <span class="nav-pill" aria-hidden="true"></span>`;
    const after = nav.querySelector('[data-view="sculta"]') || nav.querySelector('[data-view="audiolab"]');
    if (after && after.nextSibling) nav.insertBefore(btn, after.nextSibling);
    else nav.appendChild(btn);
    btn.addEventListener('click', () => showPanel(true));
  }

  function panelEl() {
    let el = document.getElementById('ce-voicestudio-view');
    if (el) return el;
    el = document.createElement('div');
    el.id = 'ce-voicestudio-view';
    el.className = 'ce-vs-panel';
    el.hidden = true;
    el.innerHTML = `
      <h2>Voice Studio</h2>
      <p>Local AI voice companion (VoiceStudio). Generate speech and game SFX; AI agents use the same bridge over MCP when the app is running on port 3900.</p>
      <div class="ce-vs-card">
        <div class="ce-vs-status" id="ce-vs-status">Checking…</div>
        <div class="ce-vs-row">
          <button type="button" id="ce-vs-refresh">Refresh status</button>
          <button type="button" id="ce-vs-launch">Launch VoiceStudio</button>
          <a class="btn secondary" href="https://voicestudio.sh" target="_blank" rel="noopener">Install / docs</a>
        </div>
        <label style="display:block;margin-top:14px;font-size:12px;color:#94a3b8">SFX / speech prompt</label>
        <textarea id="ce-vs-prompt" placeholder="e.g. short UI click, soft whoosh, wooden door slam"></textarea>
        <div class="ce-vs-row">
          <button type="button" id="ce-vs-sfx">Generate SFX</button>
          <button type="button" class="secondary" id="ce-vs-tts">Generate speech</button>
        </div>
        <div class="ce-vs-log" id="ce-vs-log"></div>
      </div>`;
    const shell = document.querySelector('.app-shell') || document.body;
    shell.appendChild(el);
    el.querySelector('#ce-vs-refresh').addEventListener('click', refresh);
    el.querySelector('#ce-vs-launch').addEventListener('click', launch);
    el.querySelector('#ce-vs-sfx').addEventListener('click', () => gen('sfx'));
    el.querySelector('#ce-vs-tts').addEventListener('click', () => gen('tts'));
    return el;
  }

  function log(msg) {
    const el = document.getElementById('ce-vs-log');
    if (el) el.textContent = typeof msg === 'string' ? msg : JSON.stringify(msg, null, 2);
  }

  async function refresh() {
    const st = document.getElementById('ce-vs-status');
    try {
      const res = await fetch('/api/voicestudio/status', { cache: 'no-store' });
      const data = await res.json();
      const online = !!(data.running || (data.health && data.health.running));
      if (st) {
        st.className = 'ce-vs-status ' + (online ? 'ok' : 'bad');
        st.textContent = online
          ? `API online · ${data.mcp || 'http://127.0.0.1:3900/mcp/'}`
          : 'VoiceStudio offline — install/launch, then refresh';
      }
      log(data);
    } catch (e) {
      if (st) { st.className = 'ce-vs-status bad'; st.textContent = String(e.message || e); }
    }
  }

  async function launch() {
    log('Launching…');
    try {
      const res = await fetch('/api/voicestudio/launch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
      const data = await res.json();
      log(data);
      await refresh();
    } catch (e) { log(String(e.message || e)); }
  }

  async function gen(kind) {
    const text = (document.getElementById('ce-vs-prompt') || {}).value || '';
    log('Generating ' + kind + '…');
    try {
      const res = await fetch('/api/voicestudio/' + (kind === 'sfx' ? 'sfx' : 'speech'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(kind === 'sfx' ? { description: text } : { text }),
      });
      const data = await res.json();
      log(data);
    } catch (e) { log(String(e.message || e)); }
  }

  function showPanel(show) {
    ensureStyles();
    const el = panelEl();
    document.querySelectorAll('[id^="ce-voicestudio-view"]').forEach(() => {});
    // hide other simple injected panels if any
    el.hidden = !show;
    if (show) {
      document.querySelectorAll('.nav-item').forEach((n) => n.classList.toggle('active', n.getAttribute('data-view') === 'voicestudio'));
      refresh();
    }
  }

  function boot() {
    ensureStyles();
    injectNav();
    panelEl();
    // also respond to existing nav clicks that might be added later
    document.addEventListener('click', (ev) => {
      const t = ev.target && ev.target.closest && ev.target.closest('[data-view="voicestudio"]');
      if (t) { ev.preventDefault(); showPanel(true); }
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  setTimeout(injectNav, 2000);
})();
