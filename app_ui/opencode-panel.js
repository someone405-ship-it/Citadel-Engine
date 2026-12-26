/* Citadel OpenCode panel (2.2.0) — chat with a local `opencode serve`
   agent, manage the server, install Citadel+Studio MCP into opencode.json,
   and wait for Roblox Studio MCP. Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(path, body) {
    var opts = { cache: 'no-store', headers: { 'Content-Type': 'application/json' } };
    if (body) { opts.method = 'POST'; opts.body = JSON.stringify(body); }
    return fetch(path, opts).then(function (r) { return r.json(); });
  }
  var root = null, sessionId = '', attached = [], aborter = null, thinkTimer = null, thinkStart = 0;

  function ensureFab() {
    if (document.getElementById('ce-opencode-fab')) return;
    var fab = el('button', 'ce2-fab', '◆'); fab.id = 'ce-opencode-fab'; fab.type = 'button';
    fab.title = 'OpenCode AI'; fab.setAttribute('aria-label', 'Open OpenCode panel'); fab.style.bottom = '386px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }

  var MODE_HINTS = {
    build: '[Build mode: make the change in Roblox Studio / Sculta / vault as asked, verify it, then report exactly what you changed.]',
    plan: '[Plan mode: do not edit anything. Inspect, then reply with a step-by-step plan.]',
    ask: '[Ask mode: answer the question only; do not run tools or edit anything.]'
  };
  var THINK_HINTS = {
    low: '[Keep it brief.]', medium: '[Think it through carefully.]',
    high: '[Reason deeply: check hierarchy, scripts and skills before acting.]',
    max: '[Maximum reasoning: explore thoroughly, verify with playtest/console output, double-check.]'
  };

  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-opencode-root'; root.setAttribute('hidden', '');
    root.innerHTML =
      '<div class="ce2-panel"><div class="ce2-head"><div><h2>◆ OpenCode AI</h2><div class="ce2-sub" id="ce-oc-statusline">Checking server…</div></div><div class="ce2-sp"></div>' +
      '<button type="button" class="ce2-btn" id="ce-oc-start">Start server</button><button type="button" class="ce2-btn" id="ce-oc-stop">Stop</button>' +
      '<button type="button" class="ce2-btn" id="ce-oc-refresh">↻</button><button type="button" class="ce2-btn" id="ce-oc-close">Close</button></div>' +
      '<div class="ce2-body">' +
      '<div class="ce2-row"><label class="ce2-label">Mode <select id="ce-oc-mode" class="ce2-input"><option value="build">Build</option><option value="plan">Plan</option><option value="ask">Ask</option></select></label>' +
      '<label class="ce2-label">Think <select id="ce-oc-think" class="ce2-input"><option value="low">Low</option><option value="medium" selected>Medium</option><option value="high">High</option><option value="max">Max</option></select></label>' +
      '<label class="ce2-label">Session <select id="ce-oc-sessions" class="ce2-input"></select></label>' +
      '<button type="button" class="ce2-btn" id="ce-oc-newsession">+ New session</button></div>' +
      '<label class="ce2-label">Message <textarea id="ce-oc-input" class="ce2-input ce-rainbow" rows="3" placeholder="e.g. Build a wave spawner in ServerScriptService, then playtest it"></textarea></label>' +
      '<div class="ce2-row"><label class="ce2-btn" for="ce-oc-file">📷 Attach image</label><input type="file" id="ce-oc-file" accept="image/*" hidden>' +
      '<span class="ce2-sub" id="ce-oc-attached">Paste or drop an image to attach it as context.</span><div class="ce2-sp"></div>' +
      '<button type="button" class="ce2-btn primary" id="ce-oc-send">Send to OpenCode</button>' +
      '<button type="button" class="ce2-btn" id="ce-oc-cancel" hidden>Cancel</button></div>' +
      '<div id="ce-oc-thinking" class="ce-think-live" hidden><div class="ce-think-head"><div class="ce-think-spin"></div><div class="ce-think-title" id="ce-oc-think-title">Thinking…</div></div><div class="ce-think-steps" id="ce-oc-think-steps"></div></div>' +
      '<pre class="ce2-pre" id="ce-oc-out">Start the OpenCode server (or run `opencode serve`), create a session, then send a message. With Citadel MCP installed, OpenCode can also use the vault, Sculta and workspace tools.</pre>' +
      '<div class="ce2-row"><span class="ce2-sub" id="ce-oc-usage"></span><div class="ce2-sp"></div>' +
      '<button type="button" class="ce2-btn" id="ce-oc-waitstudio">⏳ Wait for Roblox Studio MCP</button></div>' +
      '<div class="ce2-label">opencode.json — Citadel + Roblox Studio MCP (merge-safe install, keeps your other servers)</div>' +
      '<pre class="ce2-pre" id="ce-oc-mcp">Loading config snippet…</pre>' +
      '<div class="ce2-row"><button type="button" class="ce2-btn" id="ce-oc-copymcp">Copy snippet</button>' +
      '<button type="button" class="ce2-btn primary" id="ce-oc-installmcp">Install into my opencode.json</button><span class="ce2-sub" id="ce-oc-mcpstatus"></span></div>' +
      '</div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-oc-close').addEventListener('click', close);
    document.getElementById('ce-oc-refresh').addEventListener('click', refresh);
    document.getElementById('ce-oc-start').addEventListener('click', function () {
      setStatus('Starting OpenCode server…');
      api('/api/opencode/start', {}).then(function (d) { renderStatus(d); }).catch(function (e) { setStatus('Start failed: ' + e); });
    });
    document.getElementById('ce-oc-stop').addEventListener('click', function () {
      api('/api/opencode/stop', {}).then(renderStatus).catch(function (e) { setStatus('Stop failed: ' + e); });
    });
    document.getElementById('ce-oc-newsession').addEventListener('click', function () {
      api('/api/opencode/session', { title: 'Citadel Studio session' }).then(function (d) {
        if (d.id) { sessionId = d.id; refresh(); out('New session: ' + d.id); } else out(JSON.stringify(d, null, 2));
      }).catch(function (e) { out('Session failed (is the server running?): ' + e); });
    });
    document.getElementById('ce-oc-sessions').addEventListener('change', function () { sessionId = this.value; });
    document.getElementById('ce-oc-send').addEventListener('click', send);
    document.getElementById('ce-oc-cancel').addEventListener('click', function () { if (aborter) aborter.abort(); });
    document.getElementById('ce-oc-file').addEventListener('change', function () {
      var f = this.files && this.files[0]; if (f) attachFile(f);
    });
    document.getElementById('ce-oc-input').addEventListener('paste', function (e) {
      var items = (e.clipboardData || {}).files;
      if (items && items[0]) { e.preventDefault(); attachFile(items[0]); }
    });
    document.getElementById('ce-oc-waitstudio').addEventListener('click', waitStudio);
    document.getElementById('ce-oc-copymcp').addEventListener('click', function () {
      if (navigator.clipboard) navigator.clipboard.writeText(document.getElementById('ce-oc-mcp').textContent);
    });
    document.getElementById('ce-oc-installmcp').addEventListener('click', function () {
      var st = document.getElementById('ce-oc-mcpstatus'); st.textContent = 'Installing…';
      api('/api/opencode/install-mcp', {}).then(function (d) {
        st.textContent = d.ok ? ('Installed → ' + (d.written || []).join(' · ') + ' — restart OpenCode.') : ('Failed: ' + (d.error || ''));
      }).catch(function (e) { st.textContent = 'Failed: ' + e; });
    });
    return root;
  }

  function out(text) { document.getElementById('ce-oc-out').textContent = text; }
  function setStatus(text) { document.getElementById('ce-oc-statusline').textContent = text; }

  function renderStatus(d) {
    if (!d || d.error) { setStatus('OpenCode: ' + ((d && d.error) || 'unreachable')); return; }
    var bits = [];
    bits.push(d.server_healthy ? ('● server healthy' + (d.server_version ? ' v' + d.server_version : '')) : '○ server offline');
    bits.push(d.binary_found ? ('binary: ' + d.binary) : 'binary not found — install OpenCode');
    bits.push(d.server_url);
    setStatus(bits.join(' · '));
    var sel = document.getElementById('ce-oc-sessions');
    var cur = sessionId;
    sel.innerHTML = '';
    (d.sessions || []).forEach(function (s) {
      var o = document.createElement('option'); o.value = s.id; o.textContent = s.title || s.id; sel.appendChild(o);
    });
    if (cur) sel.value = cur; else if (d.sessions && d.sessions[0]) { sessionId = d.sessions[0].id; sel.value = sessionId; }
  }
  function refresh() {
    ensureRoot();
    return api('/api/opencode/status').then(renderStatus).catch(function (e) { setStatus('Status failed: ' + e); });
  }

  function attachFile(file) {
    if (!file || !/^image\//.test(file.type)) return;
    var reader = new FileReader();
    reader.onload = function () {
      attached = [{ name: file.name, mime: file.type, data_url: String(reader.result) }];
      document.getElementById('ce-oc-attached').textContent = '📷 ' + file.name + ' attached — remove by sending.';
    };
    reader.readAsDataURL(file);
  }

  var THINK_LINES = ['Contacting OpenCode', 'Loading Citadel + Studio MCP tools', 'Reading plan', 'Letting the agent work', 'Verifying in Studio'];
  function startThinking() {
    var box = document.getElementById('ce-oc-thinking');
    box.removeAttribute('hidden');
    var steps = document.getElementById('ce-oc-think-steps');
    steps.innerHTML = THINK_LINES.map(function (l, i) { return '<div class="ce-think-step' + (i === 0 ? ' current' : '') + '">▸ ' + l + '</div>'; }).join('');
    document.getElementById('ce-oc-cancel').removeAttribute('hidden');
    thinkStart = Date.now();
    clearInterval(thinkTimer);
    thinkTimer = setInterval(function () {
      var secs = Math.floor((Date.now() - thinkStart) / 1000);
      document.getElementById('ce-oc-think-title').textContent = 'OpenCode is thinking… ' + secs + 's';
      var nodes = steps.querySelectorAll('.ce-think-step');
      var idx = Math.min(nodes.length - 1, Math.floor(secs / 6));
      nodes.forEach(function (n, i) { n.className = 'ce-think-step' + (i === idx ? ' current' : i < idx ? ' done' : ''); });
    }, 500);
  }
  function stopThinking(ok) {
    clearInterval(thinkTimer);
    var secs = Math.max(1, Math.round((Date.now() - thinkStart) / 1000));
    document.getElementById('ce-oc-thinking').setAttribute('hidden', '');
    document.getElementById('ce-oc-cancel').setAttribute('hidden', '');
    if (ok) {
      document.dispatchEvent(new CustomEvent('citadel:task-done', { detail: { secs: secs, label: 'OpenCode replied' } }));
    }
  }

  function send() {
    ensureRoot();
    var text = document.getElementById('ce-oc-input').value.trim();
    if (!text && !attached.length) return;
    if (!sessionId) { out('Create or pick a session first (server must be running).'); return; }
    var mode = document.getElementById('ce-oc-mode').value;
    var think = document.getElementById('ce-oc-think').value;
    var full = (MODE_HINTS[mode] || '') + ' ' + (THINK_HINTS[think] || '') + '\n\n' + text;
    aborter = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    startThinking();
    out('Sent → OpenCode session ' + sessionId + ' …');
    var opts = { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sessionId: sessionId, text: full, images: attached }) };
    if (aborter) opts.signal = aborter.signal;
    fetch('/api/opencode/message', opts).then(function (r) { return r.json(); }).then(function (d) {
      stopThinking(d.ok);
      attached = [];
      document.getElementById('ce-oc-attached').textContent = 'Paste or drop an image to attach it as context.';
      if (d.ok === false || d.error) { out('OpenCode error: ' + (d.error || 'unknown')); return; }
      var est = Math.round(((d.text || '').length + full.length) / 4);
      document.dispatchEvent(new CustomEvent('citadel:usage', { detail: { tokens: est, kind: 'opencode' } }));
      document.getElementById('ce-oc-usage').textContent = '≈' + est + ' tokens this reply · ' + (d.cost != null ? ('cost ' + d.cost) : '');
      out(d.text || '(empty reply)');
      refresh();
    }).catch(function (e) {
      stopThinking(false);
      out(e && e.name === 'AbortError' ? 'Cancelled.' : ('Send failed: ' + e));
    });
  }

  function waitStudio() {
    var btn = document.getElementById('ce-oc-waitstudio');
    btn.textContent = '⏳ Waiting for Studio MCP… (open Roblox Studio)';
    btn.disabled = true;
    api('/api/studio/wait', { timeout: 180 }).then(function (d) {
      btn.textContent = d.ok ? '✓ Studio MCP connected' : '⏳ Wait for Roblox Studio MCP';
      out(d.ok ? ('Studio MCP ready after ' + d.waited_s + 's (' + d.checks + ' checks). Agents can drive the place now.')
               : ('Still no Studio after ' + d.waited_s + 's. ' + (d.hint || 'Open Studio on a place and enable "Studio as MCP server" in Assistant → Manage MCP Servers.')));
    }).catch(function (e) {
      btn.disabled = false; btn.textContent = '⏳ Wait for Roblox Studio MCP'; out('Wait failed: ' + e);
    }).then(function () { btn.disabled = false; });
  }

  function loadMcpSnippet() {
    api('/api/opencode/mcp-config').then(function (d) {
      document.getElementById('ce-oc-mcp').textContent = JSON.stringify(d.config || {}, null, 2);
    }).catch(function (e) { document.getElementById('ce-oc-mcp').textContent = 'Snippet unavailable: ' + e; });
  }

  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); refresh(); loadMcpSnippet(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }
  window.CitadelOpenCode = { ready: true, open: open, close: close, refresh: refresh };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
