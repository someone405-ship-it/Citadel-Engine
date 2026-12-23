/**
 * Citadel Engine — agent mode bar (Single / Dual)
 * Injects above the main chat composer. Dual mode coordinates two AI tabs:
 * waits until both are connected, then relays prompts between them.
 */
(function () {
  'use strict';

  const STORAGE_KEY = 'citadel.agentMode';
  const state = {
    mode: localStorage.getItem(STORAGE_KEY) || 'single',
    dualReady: false,
    tabs: [],
    lastRelay: 0,
  };

  function css() {
    if (document.getElementById('citadel-agent-mode-css')) return;
    const style = document.createElement('style');
    style.id = 'citadel-agent-mode-css';
    style.textContent = `
      .ce-agent-bar {
        display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
        padding: 10px 12px; margin: 0 0 8px 0;
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(99,102,241,.18), rgba(14,165,233,.10));
        border: 1px solid rgba(148,163,184,.28);
        backdrop-filter: blur(12px);
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      }
      .ce-agent-bar .ce-label {
        font-size: 11px; letter-spacing: .08em; text-transform: uppercase;
        color: rgba(226,232,240,.85); font-weight: 600;
      }
      .ce-agent-toggle {
        display: inline-flex; padding: 3px; border-radius: 999px;
        background: rgba(15,23,42,.55); border: 1px solid rgba(148,163,184,.25);
      }
      .ce-agent-toggle button {
        border: 0; cursor: pointer; border-radius: 999px;
        padding: 6px 12px; font-size: 12px; font-weight: 600;
        color: rgba(203,213,225,.95); background: transparent;
      }
      .ce-agent-toggle button.is-active {
        background: linear-gradient(135deg, #6366f1, #0ea5e9);
        color: #fff; box-shadow: 0 4px 14px rgba(99,102,241,.35);
      }
      .ce-agent-status {
        font-size: 12px; color: rgba(148,163,184,.95);
        margin-left: auto;
      }
      .ce-agent-status.ok { color: #34d399; }
      .ce-agent-status.wait { color: #fbbf24; }
      .ce-agent-meta {
        width: 100%; font-size: 11px; color: rgba(148,163,184,.8);
      }
    `;
    document.head.appendChild(style);
  }

  function findComposerHost() {
    const selectors = [
      '[data-chat-composer]',
      '.chat-composer',
      '.composer',
      '.prompt-box',
      '#chat-composer',
      '#composer',
      'textarea[name="prompt"]',
      'textarea#prompt',
      'textarea',
    ];
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (!el) continue;
      if (el.tagName === 'TEXTAREA') return el.parentElement || el;
      return el;
    }
    // Mission Control / home AI panel fallbacks
    return document.querySelector('.chat-panel, .ai-panel, #view-chat, [data-view-panel="chat"]');
  }

  function setMode(mode) {
    state.mode = mode === 'dual' ? 'dual' : 'single';
    localStorage.setItem(STORAGE_KEY, state.mode);
    window.CITADEL_AGENT_MODE = state.mode;
    document.dispatchEvent(new CustomEvent('citadel-agent-mode', { detail: { mode: state.mode } }));
    render();
    refreshStatus();
  }

  function render() {
    css();
    let bar = document.getElementById('ce-agent-bar');
    const host = findComposerHost();
    if (!host) return;
    if (!bar) {
      bar = document.createElement('div');
      bar.id = 'ce-agent-bar';
      bar.className = 'ce-agent-bar';
      bar.innerHTML = `
        <span class="ce-label">Agent mode</span>
        <div class="ce-agent-toggle" role="group" aria-label="Agent mode">
          <button type="button" data-mode="single">Single agent</button>
          <button type="button" data-mode="dual">Dual agent</button>
        </div>
        <span class="ce-agent-status" id="ce-agent-status">…</span>
        <div class="ce-agent-meta" id="ce-agent-meta">Single: one AI tab. Dual: two tabs cooperate — Citadel waits for both, then relays.</div>
      `;
      host.parentElement ? host.parentElement.insertBefore(bar, host) : host.prepend(bar);
      bar.querySelectorAll('button[data-mode]').forEach((btn) => {
        btn.addEventListener('click', () => setMode(btn.getAttribute('data-mode')));
      });
    }
    bar.querySelectorAll('button[data-mode]').forEach((btn) => {
      btn.classList.toggle('is-active', btn.getAttribute('data-mode') === state.mode);
    });
  }

  async function refreshStatus() {
    const statusEl = document.getElementById('ce-agent-status');
    const metaEl = document.getElementById('ce-agent-meta');
    if (!statusEl) return;
    if (state.mode === 'single') {
      statusEl.className = 'ce-agent-status ok';
      statusEl.textContent = 'Single · ready';
      if (metaEl) metaEl.textContent = 'Prompts go to the active AI tab only.';
      state.dualReady = true;
      return;
    }
    try {
      const res = await fetch('/api/diagnostics', { cache: 'no-store' });
      const data = await res.json().catch(() => ({}));
      // Fallbacks if diagnostics shape differs
      let tabs = 0;
      try {
        const br = await fetch('/api/browser/status', { cache: 'no-store' });
        const bj = await br.json();
        tabs = Number(bj.tabs || bj.tab_count || 0);
        state.tabs = bj.tab_titles || [];
      } catch (_) {
        tabs = 0;
      }
      if (tabs >= 2) {
        state.dualReady = true;
        statusEl.className = 'ce-agent-status ok';
        statusEl.textContent = `Dual · ${tabs} tabs linked`;
        if (metaEl) metaEl.textContent = 'Both tabs present. Send a prompt — agents will call each other through Citadel.';
      } else {
        state.dualReady = false;
        statusEl.className = 'ce-agent-status wait';
        statusEl.textContent = `Dual · waiting (${tabs}/2 tabs)`;
        if (metaEl) metaEl.textContent = 'Open two AI provider tabs (Connections / Mission Control), then send. Citadel holds until both are live.';
      }
      void data;
    } catch (err) {
      statusEl.className = 'ce-agent-status wait';
      statusEl.textContent = 'Dual · checking…';
    }
  }

  // Public helper used by chat send paths if they check window.CITADEL_AGENT_MODE
  window.citadelAgentGate = async function citadelAgentGate(prompt) {
    if (state.mode !== 'dual') return { ok: true, mode: 'single', prompt };
    await refreshStatus();
    if (!state.dualReady) {
      return {
        ok: false,
        mode: 'dual',
        error: 'Dual agent mode is waiting for a second AI tab. Open another provider tab, then retry.',
      };
    }
    return {
      ok: true,
      mode: 'dual',
      prompt,
      relay: true,
      note: 'Relay to peer tab after primary responds.',
    };
  };

  function boot() {
    window.CITADEL_AGENT_MODE = state.mode;
    render();
    refreshStatus();
    setInterval(refreshStatus, 4000);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
  // Re-try injection if composer mounts late
  setTimeout(render, 1500);
  setTimeout(render, 4000);
})();
