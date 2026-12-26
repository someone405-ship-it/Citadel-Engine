/* Citadel Voice Studio (2.4.0) — built-in speech studio.
   Speak (TTS engines + character presets + describe-a-voice), Record
   (microphone), Import (your own files), Parts library and a live log of
   every action naming the part — including what AI agents did via MCP.
   Original code. */
(function () {
  'use strict';
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(path, body) {
    var opts = { cache: 'no-store', headers: { 'Content-Type': 'application/json' } };
    if (body) { opts.method = 'POST'; opts.body = JSON.stringify(body); }
    return fetch(path, opts).then(function (r) { return r.json(); });
  }
  var root = null, enginesData = null, recorder = null, recChunks = [], recTimer = null, recStart = 0;

  function ensureFab() {
    if (document.getElementById('ce-voice-fab')) return;
    var fab = el('button', 'ce2-fab', '🎙'); fab.id = 'ce-voice-fab'; fab.type = 'button';
    fab.title = 'Voice Studio — make audio (AI + you)'; fab.setAttribute('aria-label', 'Open Voice Studio'); fab.style.bottom = '478px';
    fab.addEventListener('click', open); document.body.appendChild(fab);
  }

  function ensureRoot() {
    if (root) return root;
    root = el('div', 'ce2-root'); root.id = 'ce-voice-root'; root.setAttribute('hidden', '');
    root.innerHTML =
      '<div class="ce2-panel ce-voice-panel"><div class="ce2-head"><div><h2>🎙 Voice Studio</h2><div class="ce2-sub" id="ce-vs-statusline">Checking engines…</div></div><div class="ce2-sp"></div>' +
      '<button type="button" class="ce2-btn" id="ce-vs-refresh">↻</button><button type="button" class="ce2-btn" id="ce-vs-close">Close</button></div>' +
      '<div class="ce2-body">' +
      '<div class="ce2-row"><label class="ce2-label">Character preset <select id="ce-vs-preset" class="ce2-input"></select></label>' +
      '<label class="ce2-label">Engine <select id="ce-vs-engine" class="ce2-input"><option value="auto">Auto (best available)</option><option value="piper">Piper (offline)</option><option value="edge">Edge TTS (online)</option><option value="system">System voice</option></select></label>' +
      '<label class="ce2-label">Voice <select id="ce-vs-voice" class="ce2-input"></select></label></div>' +
      '<div class="ce2-row"><label class="ce2-label">✨ Describe a voice <input id="ce-vs-design" class="ce2-input" placeholder="e.g. fast squeaky goblin, deep warm narrator…"></label>' +
      '<button type="button" class="ce2-btn" id="ce-vs-designbtn">Design voice</button><span class="ce2-sub" id="ce-vs-designout"></span></div>' +
      '<div class="ce2-row"><label class="ce2-label">Rate <input id="ce-vs-rate" class="ce2-input" type="range" min="0.5" max="1.8" step="0.05" value="1"></label><span class="ce2-sub" id="ce-vs-rateval">1.00×</span>' +
      '<label class="ce2-label">Pitch <input id="ce-vs-pitch" class="ce2-input" type="range" min="-30" max="40" step="1" value="0"></label><span class="ce2-sub" id="ce-vs-pitchval">0</span>' +
      '<label class="ce2-label">Part name <input id="ce-vs-name" class="ce2-input" placeholder="auto from text…"></label>' +
      '<label class="ce2-row" style="text-transform:none"><input id="ce-vs-batch" type="checkbox"> One part per line (batch narration)</label></div>' +
      '<label class="ce2-label">Text to speak <textarea id="ce-vs-text" class="ce2-input ce-rainbow" rows="3" placeholder="Type what the voice should say…"></textarea></label>' +
      '<div class="ce2-row"><button type="button" class="ce2-btn primary" id="ce-vs-generate">🎙 Generate audio</button>' +
      '<span class="ce2-sub" id="ce-vs-genstatus"></span></div>' +
      '<div id="ce-vs-thinking" class="ce-think-live" hidden><div class="ce-think-head"><div class="ce-think-spin"></div><div class="ce-think-title" id="ce-vs-think-title">Speaking…</div></div></div>' +
      '<div class="ce2-label">Make your own audio</div>' +
      '<div class="ce2-row"><button type="button" class="ce2-btn" id="ce-vs-rec">🎤 Record</button>' +
      '<button type="button" class="ce2-btn" id="ce-vs-recstop" hidden>⏹ Stop & save</button>' +
      '<span class="ce2-sub" id="ce-vs-recstatus">Microphone recording saves straight into the parts library.</span>' +
      '<label class="ce2-btn" for="ce-vs-import">📥 Import audio file</label><input type="file" id="ce-vs-import" accept="audio/*,.wav,.mp3,.ogg,.m4a,.webm" hidden></div>' +
      '<div class="ce2-label">Parts library — click ▶ to play</div><div class="ce2-grid" id="ce-vs-parts"></div>' +
      '<div class="ce2-label">Activity log — every action, named parts (you + AI agents)</div>' +
      '<div class="ce-vs-log" id="ce-vs-log">Loading log…</div>' +
      '<div class="ce2-sub">AI agents (OpenCode, browser tabs, MCP) use this same studio via citadel_voice_generate — their parts and names appear here automatically.</div>' +
      '</div></div>';
    document.body.appendChild(root);
    root.addEventListener('click', function (e) { if (e.target === root) close(); });
    document.getElementById('ce-vs-close').addEventListener('click', close);
    document.getElementById('ce-vs-refresh').addEventListener('click', loadAll);
    document.getElementById('ce-vs-preset').addEventListener('change', onPreset);
    document.getElementById('ce-vs-engine').addEventListener('change', fillVoices);
    document.getElementById('ce-vs-generate').addEventListener('click', generate);
    document.getElementById('ce-vs-designbtn').addEventListener('click', designVoice);
    document.getElementById('ce-vs-rate').addEventListener('input', function () { document.getElementById('ce-vs-rateval').textContent = Number(this.value).toFixed(2) + '×'; });
    document.getElementById('ce-vs-pitch').addEventListener('input', function () { document.getElementById('ce-vs-pitchval').textContent = this.value; });
    document.getElementById('ce-vs-rec').addEventListener('click', startRec);
    document.getElementById('ce-vs-recstop').addEventListener('click', stopRec);
    document.getElementById('ce-vs-import').addEventListener('change', function () {
      var f = this.files && this.files[0]; if (f) importFile(f); this.value = '';
    });
    return root;
  }

  function onPreset() {
    var id = this.value;
    var preset = enginesData && enginesData.presets.find(function (p) { return p.id === id; });
    if (preset) {
      document.getElementById('ce-vs-rate').value = preset.rate || 1;
      document.getElementById('ce-vs-pitch').value = preset.pitch || 0;
      document.getElementById('ce-vs-rateval').textContent = Number(preset.rate || 1).toFixed(2) + '×';
      document.getElementById('ce-vs-pitchval').textContent = preset.pitch || 0;
    }
    fillVoices();
  }

  function fillVoices() {
    var sel = document.getElementById('ce-vs-voice');
    var engine = document.getElementById('ce-vs-engine').value;
    var preset = enginesData && enginesData.presets.find(function (p) { return p.id === document.getElementById('ce-vs-preset').value; });
    sel.innerHTML = '';
    function opt(v, label) { var o = document.createElement('option'); o.value = v; o.textContent = label; sel.appendChild(o); }
    opt('', 'Preset default');
    if ((engine === 'piper' || engine === 'auto') && enginesData) {
      enginesData.piper_voices.filter(function (v) { return v.ready; }).forEach(function (v) { opt(v.id, 'Piper · ' + v.id); });
    }
    if ((engine === 'edge' || engine === 'auto') && preset) opt(preset.edge, 'Edge · ' + preset.edge);
    if (engine === 'system' && preset) opt(preset.system, 'System · ' + preset.system);
  }

  function setStatus(text) { document.getElementById('ce-vs-statusline').textContent = text; }

  function loadEngines() {
    return api('/api/voice/engines').then(function (d) {
      enginesData = d;
      var bits = (d.engines || []).map(function (e) { return (e.available ? '● ' : '○ ') + e.name.split(' ')[0]; });
      setStatus('Engines: ' + bits.join(' · ') + (d.auto_engine ? ' · auto = ' + d.auto_engine : ' · none available — see hints below') + (d.hint ? ' · ' + d.hint : ''));
      var psel = document.getElementById('ce-vs-preset');
      if (!psel.options.length) {
        (d.presets || []).forEach(function (p) { var o = document.createElement('option'); o.value = p.id; o.textContent = p.name; psel.appendChild(o); });
      }
      fillVoices();
      return d;
    }).catch(function (e) { setStatus('Engine check failed: ' + e); });
  }

  function designVoice() {
    var desc = document.getElementById('ce-vs-design').value.trim();
    if (!desc) return;
    api('/api/voice/design', { description: desc }).then(function (d) {
      if (d.preset) {
        document.getElementById('ce-vs-preset').value = d.preset.id;
        document.getElementById('ce-vs-preset').dispatchEvent(new Event('change'));
        document.getElementById('ce-vs-designout').textContent = '→ ' + d.preset.name + ' (' + (d.matched || '') + ')';
        logLine('✨ Voice designed from “' + desc + '” → ' + d.preset.name);
      }
    }).catch(function (e) { document.getElementById('ce-vs-designout').textContent = 'Design failed: ' + e; });
  }

  function logLine(text) {
    var box = document.getElementById('ce-vs-log');
    if (box.querySelector('.ce2-sub')) box.innerHTML = '';
    var row = el('div', 'ce-vs-logrow', text);
    box.insertBefore(row, box.firstChild);
  }

  function loadLog() {
    return api('/api/voice/log?limit=40').then(function (d) {
      var box = document.getElementById('ce-vs-log');
      box.innerHTML = '';
      var logs = d.logs || [];
      if (!logs.length) { box.appendChild(el('div', 'ce2-sub', 'No voice activity yet — generate, record or import something.')); return; }
      logs.forEach(function (e0) {
var dt = null;
        if (e0.at) { var n = Number(e0.at); dt = isNaN(n) ? new Date(e0.at) : new Date(n < 1e12 ? n * 1000 : n); }
        var when = (dt && !isNaN(dt.getTime())) ? dt.toLocaleTimeString() : '';
        box.appendChild(el('div', 'ce-vs-logrow', (when ? when + ' · ' : '') + (e0.message || '')));
      });
    }).catch(function () {});
  }

  function loadParts() {
    return api('/api/voice/parts').then(function (d) {
      var grid = document.getElementById('ce-vs-parts');
      grid.innerHTML = '';
      var parts = d.parts || [];
      if (!parts.length) { grid.appendChild(el('div', 'ce2-sub', 'No audio parts yet.')); return; }
      parts.forEach(function (p) {
        var card = el('div', 'ce2-card');
        card.appendChild(el('div', 't', '🔊 ' + p.name));
        var meta = [p.engine + (p.voice ? ' · ' + p.voice : ''), p.source || '',
          p.durationSec ? p.durationSec + 's' : '', Math.round((p.bytes || 0) / 1024) + ' KB'].filter(Boolean).join(' · ');
        card.appendChild(el('div', 'd', meta + (p.textPreview ? '\n“' + p.textPreview + '”' : '')));
        var audio = document.createElement('audio');
        audio.controls = true; audio.preload = 'none';
        audio.src = '/api/voice/file?name=' + encodeURIComponent(p.file);
        audio.className = 'ce-vs-audio';
        card.appendChild(audio);
        var row = el('div', 'ce2-row'); row.style.marginTop = '8px';
        var tagSel = document.createElement('select'); tagSel.className = 'ce2-input';
        (d.tags || []).forEach(function (tg) {
          var o = document.createElement('option'); o.value = tg; o.textContent = tg;
          if (tg === p.tag) o.selected = true;
          tagSel.appendChild(o);
        });
        tagSel.addEventListener('change', function () {
          api('/api/voice/tag', { file: p.file, tag: tagSel.value, actor: 'user' })
            .then(function (r) { if (r.log) logLine(r.log.message); }).catch(function () {});
        });
        var ren = el('button', 'ce2-btn', 'Rename'); ren.type = 'button';
        ren.addEventListener('click', function () {
          var nn = prompt('New part name:', p.name);
          if (!nn) return;
          api('/api/voice/rename', { file: p.file, new: nn, actor: 'user' }).then(function (r) {
            if (r.log) logLine(r.log.message); loadParts();
          }).catch(function (e) { alert('Rename failed: ' + e); });
        });
        var del = el('button', 'ce2-btn', 'Delete'); del.type = 'button';
        del.addEventListener('click', function () {
          if (!confirm('Delete part “' + p.name + '”?')) return;
          api('/api/voice/delete', { file: p.file, actor: 'user' }).then(function (r) {
            if (r.log) logLine(r.log.message); loadParts();
          }).catch(function (e) { alert('Delete failed: ' + e); });
        });
        row.appendChild(tagSel); row.appendChild(ren); row.appendChild(del);
        card.appendChild(row);
        grid.appendChild(card);
      });
    }).catch(function (e) {
      document.getElementById('ce-vs-parts').innerHTML = '';
      document.getElementById('ce-vs-parts').appendChild(el('div', 'ce2-sub', 'Parts failed: ' + e));
    });
  }

  function loadAll() { ensureRoot(); return loadEngines().then(function () { return Promise.all([loadParts(), loadLog()]); }); }

  function generate() {
    var text = document.getElementById('ce-vs-text').value.trim();
    var batch = document.getElementById('ce-vs-batch').checked;
    var name = document.getElementById('ce-vs-name').value.trim();
    if (!text) { document.getElementById('ce-vs-genstatus').textContent = 'Type some text first.'; return; }
    var payload = {
      engine: document.getElementById('ce-vs-engine').value,
      voice: document.getElementById('ce-vs-voice').value,
      preset: document.getElementById('ce-vs-preset').value,
      rate: Number(document.getElementById('ce-vs-rate').value),
      pitch: Number(document.getElementById('ce-vs-pitch').value),
      name: name, actor: 'user'
    };
    if (batch) payload.lines = text.split('\n').map(function (s) { return s.trim(); }).filter(Boolean);
    else payload.text = text;
    var think = document.getElementById('ce-vs-thinking');
    think.removeAttribute('hidden');
    var t0 = Date.now();
    var tick = setInterval(function () {
      document.getElementById('ce-vs-think-title').textContent = 'Speaking… ' + Math.floor((Date.now() - t0) / 1000) + 's';
    }, 500);
    document.getElementById('ce-vs-genstatus').textContent = 'Generating…';
    api('/api/voice/generate', payload).then(function (d) {
      clearInterval(tick); think.setAttribute('hidden', '');
      if (d.ok === false || d.error) {
        document.getElementById('ce-vs-genstatus').textContent = 'Failed: ' + (d.error || '');
        logLine('🎙 Generation failed — ' + (d.error || ''));
        return;
      }
      if (d.log) logLine(d.log.message);
      document.getElementById('ce-vs-genstatus').textContent = d.batch
        ? ('✓ ' + d.count + ' parts generated')
        : ('✓ Part “' + d.part + '” ready — press ▶ below');
      document.dispatchEvent(new CustomEvent('citadel:voice', { detail: { part: d.part } }));
      document.dispatchEvent(new CustomEvent('citadel:task-done', { detail: { label: 'Voice part ready', secs: Math.round((Date.now() - t0) / 1000) } }));
      loadParts(); loadLog();
    }).catch(function (e) {
      clearInterval(tick); think.setAttribute('hidden', '');
      document.getElementById('ce-vs-genstatus').textContent = 'Failed: ' + e;
    });
  }

  function fileToDataUrl(file, cb) {
    var r = new FileReader();
    r.onload = function () { cb(String(r.result)); };
    r.readAsDataURL(file);
  }

  function startRec() {
    var status = document.getElementById('ce-vs-recstatus');
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      status.textContent = 'Microphone API unavailable in this browser.';
      return;
    }
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
      recChunks = [];
      recorder = new MediaRecorder(stream);
      recorder.ondataavailable = function (e) { if (e.data && e.data.size) recChunks.push(e.data); };
      recorder.onstop = function () {
        stream.getTracks().forEach(function (tr) { tr.stop(); });
        clearInterval(recTimer);
        document.getElementById('ce-vs-rec').removeAttribute('hidden');
        document.getElementById('ce-vs-recstop').setAttribute('hidden', '');
        var blob = new Blob(recChunks, { type: recorder.mimeType || 'audio/webm' });
        fileToDataUrl(blob, function (dataUrl) {
          var name = document.getElementById('ce-vs-name').value.trim() || ('Recording-' + new Date().toISOString().slice(11, 19).replace(/[:]/g, ''));
          api('/api/voice/record', { name: name, data: dataUrl, actor: 'user' }).then(function (d) {
            if (d.log) logLine(d.log.message);
            status.textContent = d.ok ? ('✓ Saved recording “' + d.part + '”') : ('Save failed: ' + (d.error || ''));
            loadParts(); loadLog();
          }).catch(function (e) { status.textContent = 'Save failed: ' + e; });
        });
      };
      recorder.start();
      recStart = Date.now();
      document.getElementById('ce-vs-rec').setAttribute('hidden', '');
      document.getElementById('ce-vs-recstop').removeAttribute('hidden');
      status.textContent = '🔴 Recording… 0s';
      recTimer = setInterval(function () {
        status.textContent = '🔴 Recording… ' + Math.floor((Date.now() - recStart) / 1000) + 's';
      }, 500);
    }).catch(function (e) { status.textContent = 'Microphone blocked: ' + e; });
  }
  function stopRec() { if (recorder && recorder.state !== 'inactive') recorder.stop(); }

  function importFile(file) {
    var status = document.getElementById('ce-vs-recstatus');
    fileToDataUrl(file, function (dataUrl) {
      api('/api/voice/import', { name: file.name, data: dataUrl, actor: 'user' }).then(function (d) {
        if (d.log) logLine(d.log.message);
        status.textContent = d.ok ? ('✓ Imported “' + d.part + '”') : ('Import failed: ' + (d.error || ''));
        loadParts(); loadLog();
      }).catch(function (e) { status.textContent = 'Import failed: ' + e; });
    });
  }

  function open() { ensureFab(); ensureRoot(); root.removeAttribute('hidden'); root.classList.add('is-open'); loadAll(); }
  function close() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } if (recorder && recorder.state !== 'inactive') stopRec(); }
  window.CitadelVoiceStudio = { ready: true, open: open, close: close, refresh: loadAll };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureFab); else ensureFab();
})();
