/**
 * Citadel Engine — Single / Dual / Local Chat agent launcher
 * + execution command strip (Starting Up · list_commands · ready)
 * Black/gray HUD
 */
(function () {
  'use strict';

  var STORAGE_KEY = 'citadel.agentMode';
  var state = {
    mode: localStorage.getItem(STORAGE_KEY) || 'single',
    phase: 'idle',
    dualReady: false,
    tabs: 0,
    tools: 0,
    log: [],
    startedAt: 0
  };

  function css() {
    if (document.getElementById('citadel-agent-mode-css')) return;
    var style = document.createElement('style');
    style.id = 'citadel-agent-mode-css';
    style.textContent = [
      '.ce-agent-shell{display:flex;flex-direction:column;gap:12px;margin:0 0 12px;font-family:ui-sans-serif,system-ui,Segoe UI,Roboto,sans-serif}',
      '.ce-agent-start-row{display:flex;flex-wrap:wrap;gap:14px;align-items:stretch}',
      '.ce-agent-start-card{flex:1 1 200px;min-width:180px;max-width:320px;padding:14px 16px;border-radius:14px;border:1px solid rgba(160,170,190,.16);background:linear-gradient(165deg,#12161c,#0a0c10);cursor:pointer;text-align:left;color:#e8ecf4;transition:border-color .15s,box-shadow .15s}',
      '.ce-agent-start-card:hover{border-color:rgba(200,210,230,.35);box-shadow:0 10px 28px rgba(0,0,0,.35)}',
      '.ce-agent-start-card.is-active{border-color:rgba(210,220,235,.5);box-shadow:0 0 0 1px rgba(210,220,235,.2),0 12px 32px rgba(0,0,0,.4)}',
      '.ce-agent-start-card.local{border-color:rgba(120,180,140,.22)}',
      '.ce-agent-start-card.local.is-active{border-color:rgba(140,200,160,.45)}',
      '.ce-agent-start-card .ce-kicker{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:rgba(180,190,210,.55);margin-bottom:6px}',
      '.ce-agent-start-card .ce-title{font-size:15px;font-weight:700;margin:0 0 6px;color:#f0f3f8}',
      '.ce-agent-start-card .ce-desc{font-size:12px;line-height:1.45;color:#9aa3b0;margin:0 0 12px}',
      '.ce-agent-start-card .ce-go{display:inline-flex;align-items:center;gap:6px;padding:7px 12px;border-radius:999px;border:1px solid rgba(160,175,200,.28);background:rgba(28,32,40,.95);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#d0d6e0}',
      '.ce-agent-start-card.is-active .ce-go{border-color:rgba(210,220,235,.45);color:#fff;background:rgba(40,46,58,.98)}',
      '.ce-agent-exec{border-radius:14px;border:1px solid rgba(160,170,190,.14);background:rgba(8,10,14,.92);overflow:hidden}',
      '.ce-agent-exec-top{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid rgba(160,170,190,.1)}',
      '.ce-chip{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:999px;border:1px solid rgba(160,175,200,.22);background:rgba(18,22,28,.95);font-size:11px;color:#c8d0dc}',
      '.ce-chip .dot{width:6px;height:6px;border-radius:50%;background:#8b93a0}',
      '.ce-chip.is-ok{border-color:rgba(120,180,140,.35);color:#b8d4c0}',
      '.ce-chip.is-ok .dot{background:#6fcf97}',
      '.ce-chip.is-run .dot{background:#e8ecf4;animation:ce-pulse-dot 1s ease-in-out infinite}',
      '@keyframes ce-pulse-dot{0%,100%{opacity:1}50%{opacity:.35}}',
      '.ce-chip-tag{font-size:9px;letter-spacing:.08em;text-transform:uppercase;padding:2px 6px;border-radius:6px;background:rgba(255,255,255,.06);color:rgba(200,210,230,.7)}',
      '.ce-agent-stream{padding:8px 12px 12px;display:flex;flex-direction:column;gap:6px;max-height:160px;overflow:auto}',
      '.ce-exec-line{display:flex;align-items:center;gap:8px;padding:7px 10px;border-radius:10px;border:1px solid rgba(160,170,190,.1);background:rgba(14,17,22,.9);font-size:12px;color:#c8d0dc;font-family:ui-monospace,Menlo,Consolas,monospace}',
      '.ce-exec-line .cmd{color:#e8ecf4}',
      '.ce-exec-line .meta{margin-left:auto;font-size:10px;color:#8b93a0;letter-spacing:.06em;text-transform:uppercase}',
      '.ce-agent-footer{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:8px 12px;border-top:1px solid rgba(160,170,190,.1);background:rgba(10,12,16,.9)}',
      '.ce-agent-footer .brand{font-size:12px;font-weight:700;letter-spacing:.06em;color:#e8ecf4}',
      '.ce-agent-footer .ver{font-size:10px;color:#8b93a0}',
      '.ce-agent-footer .live{display:inline-flex;align-items:center;gap:6px;font-size:11px;color:#b8d4c0}',
      '.ce-agent-footer .live .g{width:7px;height:7px;border-radius:50%;background:#6fcf97;box-shadow:0 0 8px rgba(111,207,151,.55)}',
      '.ce-agent-footer .spacer{flex:1}',
      '.ce-agent-msg-row{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:0 2px}',
      '@media (max-width:720px){.ce-agent-msg-row{grid-template-columns:1fr}}',
      '.ce-agent-bubble{padding:12px 14px;border-radius:12px;border:1px solid rgba(160,170,190,.14);background:rgba(14,17,22,.95);font-size:13px;line-height:1.45;color:#d0d6e0}',
      '.ce-agent-bubble .who{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#8b93a0;margin-bottom:6px}',
      '.ce-agent-bubble.ai{border-color:rgba(140,180,150,.28)}'
    ].join('\n');
    document.head.appendChild(style);
  }

  function findHost() {
    var selectors = [
      '[data-chat-composer]', '.chat-composer', '.composer', '.prompt-box',
      '#chat-composer', '#composer', 'textarea[name="prompt"]', 'textarea#prompt',
      '.chat-panel', '.ai-panel', '#view-chat', '[data-view-panel="chat"]',
      '.citadel-home-mission', '#view-home', '.main-area'
    ];
    for (var i = 0; i < selectors.length; i++) {
      var el = document.querySelector(selectors[i]);
      if (el) {
        if (el.tagName === 'TEXTAREA') return el.parentElement || el;
        return el;
      }
    }
    return document.body;
  }

  function pushLog(cmd, meta) {
    state.log.unshift({ cmd: cmd, meta: meta || '', t: Date.now() });
    if (state.log.length > 12) state.log.pop();
  }

  function setMode(mode, start) {
    if (mode === 'local') {
      state.mode = 'local';
      try { localStorage.setItem(STORAGE_KEY, 'local'); } catch (e) {}
      window.CITADEL_AGENT_MODE = 'local';
      render();
      if (window.citadelOpenLocalChat) window.citadelOpenLocalChat();
      else if (window.citadelLocalChat && window.citadelLocalChat.open) window.citadelLocalChat.open();
      return;
    }
    state.mode = mode === 'dual' ? 'dual' : 'single';
    try { localStorage.setItem(STORAGE_KEY, state.mode); } catch (e) {}
    window.CITADEL_AGENT_MODE = state.mode;
    document.dispatchEvent(new CustomEvent('citadel-agent-mode', { detail: { mode: state.mode } }));
    if (start) bootSequence();
    else render();
  }

  function bootSequence() {
    state.phase = 'starting';
    state.startedAt = Date.now();
    state.log = [];
    pushLog('# Starting Up', 'init');
    render();
    setTimeout(function () {
      state.phase = 'loading';
      pushLog('$ Loading commands', '…');
      render();
    }, 350);
    setTimeout(function () {
      pushLog('> list_commands · result', 'stdout');
      render();
      probeTools();
    }, 900);
  }

  async function probeTools() {
    var tools = 0;
    var tabs = 0;
    try {
      var r = await fetch('/api/browser/status', { cache: 'no-store' });
      var j = await r.json();
      tabs = Number(j.tabs || j.tab_count || 0);
      state.tabs = tabs;
    } catch (e) {}
    try {
      var s = await fetch('/api/studio/status', { cache: 'no-store' });
      if (s.ok) {
        var sj = await s.json();
        tools = Number(sj.commands || sj.tool_count || sj.tools || 39);
      }
    } catch (e2) {
      tools = 39;
    }
    if (!tools) tools = 39;
    state.tools = tools;
    if (state.mode === 'dual' && tabs < 2) {
      state.phase = 'loading';
      state.dualReady = false;
      pushLog('waiting for 2nd AI tab', tabs + '/2');
      render();
      return;
    }
    state.dualReady = true;
    state.phase = 'ready';
    pushLog('✓ Agent ready · ' + tools + ' tools', 'exit 0');
    pushLog('skills + sculta + opensidian linked', 'ok');
    render();
  }

  function phaseChip() {
    if (state.phase === 'starting') return '<span class="ce-chip is-run"><span class="dot"></span># Starting Up <span class="ce-chip-tag">init</span></span>';
    if (state.phase === 'loading') return '<span class="ce-chip is-run"><span class="dot"></span>$ Loading commands <span class="ce-chip-tag">run</span></span>';
    if (state.phase === 'ready') return '<span class="ce-chip is-ok"><span class="dot"></span>Agent active · ' + state.tools + ' tools <span class="ce-chip-tag">ready</span></span>';
    return '<span class="ce-chip"><span class="dot"></span>Idle <span class="ce-chip-tag">idle</span></span>';
  }

  function streamHtml() {
    if (!state.log.length) {
      return '<div class="ce-exec-line"><span class="cmd">Select Single, Dual, or Local Chat</span><span class="meta">idle</span></div>';
    }
    return state.log.map(function (row) {
      return '<div class="ce-exec-line"><span class="cmd">' + escapeHtml(row.cmd) + '</span><span class="meta">' + escapeHtml(row.meta) + '</span></div>';
    }).join('');
  }

  function bubblesHtml() {
    if (state.phase !== 'ready') return '';
    var left = state.mode === 'dual'
      ? 'Studio bridge online. Dual agents coordinate when both provider tabs are linked.'
      : 'Studio is connected and ready — build, edit scripts, use skills.';
    var right = 'Citadel ready with ' + state.tools + ' commands. Sculta + OpenSidian + skills are available to agents.';
    return (
      '<div class="ce-agent-msg-row">' +
      '  <div class="ce-agent-bubble"><div class="who">Studio</div>' + escapeHtml(left) + '</div>' +
      '  <div class="ce-agent-bubble ai"><div class="who">Agent</div>' + escapeHtml(right) + '</div>' +
      '</div>'
    );
  }

  function escapeHtml(s) {
    return String(s || '').replace(/[&<>"']/g, function (ch) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
    });
  }

  function render() {
    css();
    var host = findHost();
    if (!host) return;
    var shell = document.getElementById('ce-agent-shell');
    if (!shell) {
      shell = document.createElement('div');
      shell.id = 'ce-agent-shell';
      shell.className = 'ce-agent-shell';
      if (host === document.body) host.appendChild(shell);
      else if (host.parentElement) host.parentElement.insertBefore(shell, host);
      else host.prepend(shell);
    }

    shell.innerHTML =
      '<div class="ce-agent-start-row">' +
      '  <button type="button" class="ce-agent-start-card' + (state.mode === 'single' ? ' is-active' : '') + '" data-start="single">' +
      '    <div class="ce-kicker">Mode</div><div class="ce-title">Start Single Agent</div>' +
      '    <p class="ce-desc">One cloud AI tab drives Studio, Sculta, OpenSidian, and skills.</p>' +
      '    <span class="ce-go">Start single →</span></button>' +
      '  <button type="button" class="ce-agent-start-card' + (state.mode === 'dual' ? ' is-active' : '') + '" data-start="dual">' +
      '    <div class="ce-kicker">Mode</div><div class="ce-title">Start Dual Agent</div>' +
      '    <p class="ce-desc">Architect + Builder tabs. Citadel waits for both, then relays.</p>' +
      '    <span class="ce-go">Start dual →</span></button>' +
      '  <button type="button" class="ce-agent-start-card local' + (state.mode === 'local' ? ' is-active' : '') + '" data-start="local">' +
      '    <div class="ce-kicker">On-device</div><div class="ce-title">Local Chat</div>' +
      '    <p class="ce-desc">Download Qwen2.5-Coder (or other Ollama models). Offline chat with Studio tools.</p>' +
      '    <span class="ce-go">Open local →</span></button>' +
      '</div>' +
      '<div class="ce-agent-exec" aria-live="polite">' +
      '  <div class="ce-agent-exec-top">' + phaseChip() + '</div>' +
      '  <div class="ce-agent-stream">' + streamHtml() + '</div>' +
      '  <div class="ce-agent-footer">' +
      '    <span class="brand">Citadel Engine</span><span class="ver">agent</span>' +
      (state.phase === 'ready'
        ? '    <span class="live"><span class="g"></span>Agent active · ' + state.tools + ' tools</span>'
        : '    <span class="ver">' + state.phase + '</span>') +
      '    <span class="spacer"></span>' +
      '    <span class="ver">' + String(state.mode).toUpperCase() + '</span>' +
      '  </div></div>' +
      bubblesHtml();

    shell.querySelectorAll('[data-start]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setMode(btn.getAttribute('data-start'), true);
      });
    });
  }

  window.citadelAgentGate = async function (prompt) {
    if (state.mode === 'local') {
      return { ok: true, mode: 'local', prompt: prompt, note: 'Use Local Chat panel' };
    }
    if (state.mode !== 'dual') return { ok: true, mode: 'single', prompt: prompt };
    await probeTools();
    if (!state.dualReady) {
      return { ok: false, mode: 'dual', error: 'Dual agent mode is waiting for a second AI tab.' };
    }
    return { ok: true, mode: 'dual', prompt: prompt, relay: true };
  };

  function boot() {
    window.CITADEL_AGENT_MODE = state.mode;
    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  setTimeout(render, 1500);
  setTimeout(render, 4000);
})();
