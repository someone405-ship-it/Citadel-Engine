/**
 * Citadel Engine — Local Chat
 * Effort: Low / Medium / High / XHigh / Max
 * Run modes: Once / Continuous / Debug / Research
 * Self-train memory + polyglot tools + Grok-style thinking
 */
(function () {
  'use strict';

  var state = {
    open: false,
    model: localStorage.getItem('citadel.localModel') || 'qwen2.5-coder:1.5b',
    effort: localStorage.getItem('citadel.localEffort') || 'medium',
    runMode: localStorage.getItem('citadel.localRunMode') || 'once',
    messages: [],
    status: null,
    thinking: false,
    thinkSecs: 0,
    thinkTimer: null,
    busy: false
  };

  var EFFORTS = [
    { id: 'low', label: 'Low' },
    { id: 'medium', label: 'Medium' },
    { id: 'high', label: 'High' },
    { id: 'xhigh', label: 'XHigh' },
    { id: 'max', label: 'Max' }
  ];
  var RUNS = [
    { id: 'once', label: 'Once' },
    { id: 'continuous', label: 'Continuous' },
    { id: 'debug', label: 'Debug' },
    { id: 'research', label: 'Research' }
  ];

  function css() {
    if (document.getElementById('ce-local-chat-css')) return;
    var s = document.createElement('style');
    s.id = 'ce-local-chat-css';
    s.textContent = [
      '.ce-local-root{position:fixed;inset:0;z-index:12000;display:none;align-items:center;justify-content:center;background:rgba(0,0,0,.55);backdrop-filter:blur(8px)}',
      '.ce-local-root.is-open{display:flex}',
      '.ce-local-panel{width:min(960px,96vw);height:min(820px,94vh);display:flex;flex-direction:column;border-radius:16px;border:1px solid rgba(160,170,190,.18);background:linear-gradient(165deg,#12161c,#0a0c10);box-shadow:0 24px 80px rgba(0,0,0,.55);color:#e8ecf4;font-family:ui-sans-serif,system-ui,Segoe UI,Roboto,sans-serif;overflow:hidden}',
      '.ce-local-head{display:flex;align-items:center;gap:12px;padding:14px 16px;border-bottom:1px solid rgba(160,170,190,.12)}',
      '.ce-local-head h2{margin:0;font-size:15px;letter-spacing:.04em}',
      '.ce-local-head .sub{font-size:11px;color:#8b93a0}',
      '.ce-local-head .sp{flex:1}',
      '.ce-local-x{border:0;background:rgba(255,255,255,.06);color:#c8d0dc;border-radius:8px;padding:6px 10px;cursor:pointer}',
      '.ce-local-body{flex:1;display:grid;grid-template-columns:250px 1fr;min-height:0}',
      '@media (max-width:720px){.ce-local-body{grid-template-columns:1fr}}',
      '.ce-local-side{border-right:1px solid rgba(160,170,190,.1);padding:12px;overflow:auto;background:rgba(0,0,0,.2)}',
      '.ce-local-side h3{margin:12px 0 8px;font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:#8b93a0}',
      '.ce-local-side h3:first-child{margin-top:0}',
      '.ce-model-card,.ce-chip-btn{width:100%;text-align:left;margin:0 0 6px;padding:8px 10px;border-radius:10px;border:1px solid rgba(160,170,190,.14);background:rgba(18,22,28,.9);color:#d0d6e0;cursor:pointer;font-size:12px}',
      '.ce-model-card.is-on,.ce-chip-btn.is-on{border-color:rgba(210,220,235,.45);box-shadow:0 0 0 1px rgba(210,220,235,.12)}',
      '.ce-model-card .n{font-weight:700;color:#f0f3f8}',
      '.ce-model-card .m{font-size:11px;color:#8b93a0;margin-top:3px}',
      '.ce-model-card .badge{display:inline-block;margin-top:6px;font-size:9px;letter-spacing:.08em;text-transform:uppercase;padding:2px 6px;border-radius:6px;background:rgba(255,255,255,.06)}',
      '.ce-model-card .badge.ok{color:#b8d4c0;background:rgba(80,140,100,.15)}',
      '.ce-model-card .badge.miss{color:#c9b896;background:rgba(160,130,60,.12)}',
      '.ce-chip-row{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}',
      '.ce-chip-row .ce-chip-btn{width:auto;padding:5px 10px;border-radius:999px;font-size:11px}',
      '.ce-local-main{display:flex;flex-direction:column;min-height:0}',
      '.ce-local-status{padding:8px 14px;font-size:11px;color:#9aa3b0;border-bottom:1px solid rgba(160,170,190,.08)}',
      '.ce-local-status.ok{color:#b8d4c0}',
      '.ce-local-status.bad{color:#d4a0a0}',
      '.ce-local-msgs{flex:1;overflow:auto;padding:14px;display:flex;flex-direction:column;gap:10px}',
      '.ce-lc-msg{max-width:92%;padding:10px 12px;border-radius:12px;font-size:13px;line-height:1.45;white-space:pre-wrap}',
      '.ce-lc-msg.user{align-self:flex-end;background:rgba(40,46,58,.95);border:1px solid rgba(180,190,210,.2)}',
      '.ce-lc-msg.bot{align-self:flex-start;background:rgba(14,17,22,.95);border:1px solid rgba(160,170,190,.14)}',
      '.ce-think{align-self:flex-start;width:min(100%,560px);border-radius:12px;border:1px solid rgba(160,170,190,.16);background:rgba(8,10,14,.95);overflow:hidden}',
      '.ce-think-head{display:flex;align-items:center;gap:10px;padding:10px 12px;cursor:pointer}',
      '.ce-think-spin{width:16px;height:16px;border-radius:50%;border:2px solid rgba(200,210,220,.2);border-top-color:#e8ecf4;animation:ce-spin .8s linear infinite}',
      '@keyframes ce-spin{to{transform:rotate(360deg)}}',
      '.ce-think-title{font-size:13px;color:#e8ecf4}',
      '.ce-think-title span{color:#8b93a0}',
      '.ce-think-tap{margin-left:auto;font-size:10px;letter-spacing:.08em;text-transform:uppercase;color:#8b93a0}',
      '.ce-think-body{display:none;padding:0 12px 12px;max-height:200px;overflow:auto}',
      '.ce-think.is-open .ce-think-body{display:block}',
      '.ce-think-line{font-size:12px;line-height:1.35;color:rgba(180,220,210,.55);font-family:ui-monospace,Menlo,Consolas,monospace;margin:3px 0}',
      '.ce-think-line.current{color:#c8fff0;font-weight:600}',
      '.ce-local-tools{padding:6px 14px;display:flex;flex-wrap:wrap;gap:6px;border-top:1px solid rgba(160,170,190,.08)}',
      '.ce-local-tools span{font-size:10px;padding:3px 8px;border-radius:999px;border:1px solid rgba(160,170,190,.16);color:#9aa3b0}',
      '.ce-local-foot{display:flex;flex-wrap:wrap;gap:8px;padding:12px;border-top:1px solid rgba(160,170,190,.12)}',
      '.ce-local-foot input{flex:1 1 220px;border-radius:10px;border:1px solid rgba(160,170,190,.2);background:rgba(0,0,0,.35);color:#e8ecf4;padding:10px 12px;font-size:13px}',
      '.ce-local-foot button{border:0;border-radius:10px;padding:10px 14px;cursor:pointer;font-weight:600;font-size:12px}',
      '.ce-local-send{background:linear-gradient(135deg,#3a404c,#1c2028);color:#fff;border:1px solid rgba(210,220,235,.3)!important}',
      '.ce-local-pull,.ce-local-train{background:rgba(28,32,40,.95);color:#d0d6e0;border:1px solid rgba(160,175,200,.25)!important}'
    ].join('\n');
    document.head.appendChild(s);
  }

  function el(html) {
    var d = document.createElement('div');
    d.innerHTML = html.trim();
    return d.firstChild;
  }

  function ensure() {
    css();
    if (document.getElementById('ce-local-root')) return;
    var root = el(
      '<div class="ce-local-root" id="ce-local-root" role="dialog" aria-label="Local Chat">' +
      '<div class="ce-local-panel">' +
      '<div class="ce-local-head"><div><h2>Local Chat</h2><div class="sub">Effort · Continuous · Self-train · Polyglot · Studio tools</div></div>' +
      '<div class="sp"></div><button type="button" class="ce-local-x" id="ce-local-close">Close</button></div>' +
      '<div class="ce-local-body"><aside class="ce-local-side" id="ce-local-side"></aside>' +
      '<div class="ce-local-main">' +
      '<div class="ce-local-status" id="ce-local-status">Checking Ollama…</div>' +
      '<div class="ce-local-msgs" id="ce-local-msgs"></div>' +
      '<div class="ce-local-tools" id="ce-local-tools"></div>' +
      '<div class="ce-local-foot">' +
      '<input id="ce-local-input" placeholder="Build, debug, research… Continuous keeps going until [[DONE]]" />' +
      '<button type="button" class="ce-local-pull" id="ce-local-pull">Pull</button>' +
      '<button type="button" class="ce-local-train" id="ce-local-train">Train from run</button>' +
      '<button type="button" class="ce-local-send" id="ce-local-send">Send</button>' +
      '</div></div></div></div></div>'
    );
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-local-close').onclick = close;
    document.getElementById('ce-local-send').onclick = send;
    document.getElementById('ce-local-pull').onclick = pull;
    document.getElementById('ce-local-train').onclick = train;
    document.getElementById('ce-local-input').addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
    });
  }

  function open() {
    ensure();
    state.open = true;
    document.getElementById('ce-local-root').classList.add('is-open');
    refreshStatus();
  }
  function close() {
    state.open = false;
    var r = document.getElementById('ce-local-root');
    if (r) r.classList.remove('is-open');
  }
  window.citadelOpenLocalChat = open;
  window.citadelLocalChat = { open: open, close: close };

  async function refreshStatus() {
    var st = document.getElementById('ce-local-status');
    try {
      var res = await fetch('/api/local/status', { cache: 'no-store' });
      var data = await res.json();
      state.status = data;
      renderSide(data);
      renderTools(data.tools || []);
      if (!data.ollama_reachable) {
        st.className = 'ce-local-status bad';
        st.textContent = 'Ollama not running. Install ollama.com, start it, Pull a model.';
      } else if (data.pull && data.pull.active) {
        st.className = 'ce-local-status';
        st.textContent = 'Downloading ' + (data.pull.model || '') + '…';
        setTimeout(refreshStatus, 2000);
      } else {
        var ok = (data.catalog || []).some(function (c) { return c.id === state.model && c.installed; });
        st.className = ok ? 'ce-local-status ok' : 'ce-local-status';
        st.textContent = (ok ? 'Ready · ' : 'Need Pull · ') + state.model +
          ' · effort ' + state.effort + ' · mode ' + state.runMode +
          ' · learned ' + ((data.memory && data.memory.skills && data.memory.skills.length) || 0);
      }
    } catch (e) {
      st.className = 'ce-local-status bad';
      st.textContent = 'Local API offline — restart Citadel after update.';
    }
  }

  function renderSide(data) {
    var side = document.getElementById('ce-local-side');
    if (!side) return;
    var catalog = (data && data.catalog) || [];
    var html = '<h3>Models</h3>';
    html += catalog.map(function (c) {
      var on = c.id === state.model ? ' is-on' : '';
      var badge = c.installed ? '<span class="badge ok">Installed</span>' : '<span class="badge miss">Not downloaded</span>';
      return '<button type="button" class="ce-model-card' + on + '" data-model="' + c.id + '">' +
        '<div class="n">' + c.name + '</div><div class="m">' + (c.desc || '') + '</div>' + badge + '</button>';
    }).join('');

    html += '<h3>Effort (Claude-style)</h3><div class="ce-chip-row">';
    html += EFFORTS.map(function (e) {
      return '<button type="button" class="ce-chip-btn' + (state.effort === e.id ? ' is-on' : '') + '" data-effort="' + e.id + '">' + e.label + '</button>';
    }).join('');
    html += '</div>';

    html += '<h3>Run mode</h3><div class="ce-chip-row">';
    html += RUNS.map(function (e) {
      return '<button type="button" class="ce-chip-btn' + (state.runMode === e.id ? ' is-on' : '') + '" data-run="' + e.id + '">' + e.label + '</button>';
    }).join('');
    html += '</div>';

    html += '<h3>Learned skills</h3>';
    var skills = (data.memory && data.memory.skills) || [];
    if (!skills.length) html += '<div class="m" style="color:#8b93a0;font-size:11px">None yet — use Continuous/Max then Train from run.</div>';
    else html += skills.slice(0, 8).map(function (s) {
      return '<div class="m" style="font-size:11px;margin-bottom:4px">• ' + (s.title || s.id) + '</div>';
    }).join('');

    side.innerHTML = html;
    side.querySelectorAll('[data-model]').forEach(function (btn) {
      btn.onclick = function () {
        state.model = btn.getAttribute('data-model');
        try { localStorage.setItem('citadel.localModel', state.model); } catch (e) {}
        renderSide(state.status || data);
        refreshStatus();
      };
    });
    side.querySelectorAll('[data-effort]').forEach(function (btn) {
      btn.onclick = function () {
        state.effort = btn.getAttribute('data-effort');
        try { localStorage.setItem('citadel.localEffort', state.effort); } catch (e) {}
        renderSide(state.status || data);
        refreshStatus();
      };
    });
    side.querySelectorAll('[data-run]').forEach(function (btn) {
      btn.onclick = function () {
        state.runMode = btn.getAttribute('data-run');
        try { localStorage.setItem('citadel.localRunMode', state.runMode); } catch (e) {}
        renderSide(state.status || data);
        refreshStatus();
      };
    });
  }

  function renderTools(tools) {
    var box = document.getElementById('ce-local-tools');
    if (!box) return;
    box.innerHTML = (tools || []).map(function (t) {
      return '<span title="' + (t.desc || '') + '">' + t.id + '</span>';
    }).join('');
  }

  function addMsg(role, text) {
    var box = document.getElementById('ce-local-msgs');
    if (!box) return;
    var div = document.createElement('div');
    div.className = 'ce-lc-msg ' + (role === 'user' ? 'user' : 'bot');
    div.textContent = text;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  function startThinking() {
    state.thinking = true;
    state.thinkSecs = 0;
    var box = document.getElementById('ce-local-msgs');
    var wrap = document.createElement('div');
    wrap.className = 'ce-think is-open';
    wrap.id = 'ce-think-live';
    wrap.innerHTML =
      '<div class="ce-think-head"><div class="ce-think-spin"></div>' +
      '<div class="ce-think-title">Thinking for <span id="ce-think-secs">0</span>s · ' + state.effort + ' / ' + state.runMode + '</div>' +
      '<div class="ce-think-tap">Tap</div></div><div class="ce-think-body" id="ce-think-body"></div>';
    box.appendChild(wrap);
    wrap.querySelector('.ce-think-head').onclick = function () { wrap.classList.toggle('is-open'); };
    var lines = ['Loading weights', 'Recalling skills', 'Planning', 'Acting', 'Reflecting'];
    var body = document.getElementById('ce-think-body');
    lines.forEach(function (line, i) {
      var p = document.createElement('p');
      p.className = 'ce-think-line' + (i === 0 ? ' current' : '');
      p.textContent = line;
      body.appendChild(p);
    });
    clearInterval(state.thinkTimer);
    state.thinkTimer = setInterval(function () {
      state.thinkSecs += 1;
      var el = document.getElementById('ce-think-secs');
      if (el) el.textContent = String(state.thinkSecs);
      var nodes = body.querySelectorAll('.ce-think-line');
      var idx = state.thinkSecs % nodes.length;
      nodes.forEach(function (n, i) { n.className = 'ce-think-line' + (i === idx ? ' current' : ''); });
    }, 1000);
    box.scrollTop = box.scrollHeight;
  }

  function stopThinking(extra) {
    clearInterval(state.thinkTimer);
    state.thinking = false;
    var wrap = document.getElementById('ce-think-live');
    if (!wrap) return;
    wrap.id = '';
    var spin = wrap.querySelector('.ce-think-spin');
    if (spin) spin.style.animation = 'none';
    var title = wrap.querySelector('.ce-think-title');
    if (title) title.innerHTML = 'Thought for <span>' + state.thinkSecs + '</span>s';
    if (extra && extra.length) {
      var body = wrap.querySelector('.ce-think-body');
      extra.forEach(function (line) {
        var p = document.createElement('p');
        p.className = 'ce-think-line';
        p.textContent = line;
        body.appendChild(p);
      });
    }
  }

  async function pull() {
    try {
      await fetch('/api/local/pull', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ model: state.model }) });
      refreshStatus();
      setTimeout(refreshStatus, 2500);
    } catch (e) { addMsg('bot', 'Pull failed: ' + e); }
  }

  async function train() {
    try {
      var res = await fetch('/api/local/train', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' });
      var data = await res.json();
      if (data.skipped) addMsg('bot', 'Train skipped — session too small to learn from.');
      else if (!data.ok) addMsg('bot', data.error || 'Train failed');
      else addMsg('bot', 'Learned skill saved: ' + (data.title || data.path || 'ok'));
      refreshStatus();
    } catch (e) { addMsg('bot', 'Train error: ' + e); }
  }

  async function send() {
    if (state.busy) return;
    var input = document.getElementById('ce-local-input');
    var text = (input && input.value || '').trim();
    if (!text) return;
    input.value = '';
    state.messages.push({ role: 'user', content: text });
    addMsg('user', text);
    state.busy = true;
    startThinking();
    try {
      var res = await fetch('/api/local/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: state.model,
          messages: state.messages,
          effort: state.effort,
          run_mode: state.runMode
        })
      });
      var data = await res.json();
      stopThinking(data.thinking || []);
      if (!data.ok) {
        addMsg('bot', data.error || 'Local chat failed');
        if (data.need_pull) refreshStatus();
      } else {
        var content = (data.message && data.message.content) || '';
        state.messages.push({ role: 'assistant', content: content });
        addMsg('bot', content || '(empty)');
        document.dispatchEvent(new CustomEvent('citadel:usage', { detail: { tokens: Math.round(((content || '').length + text.length) / 4), kind: 'local' } }));
        document.dispatchEvent(new CustomEvent('citadel:task-done', { detail: { label: 'Local model replied', secs: state.thinkSecs || 0 } }));
        if (data.tools && data.tools.length) {
          addMsg('bot', 'Tools: ' + data.tools.map(function (t) { return t.tool; }).join(', '));
        }
        if (data.stopped) addMsg('bot', 'Continuous mode stopped with [[DONE]].');
      }
    } catch (e) {
      stopThinking([]);
      addMsg('bot', 'Error: ' + e);
    }
    state.busy = false;
  }
})();
