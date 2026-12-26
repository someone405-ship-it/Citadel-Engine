(() => {
  'use strict';

  // Ensure cinematic + studio overlays are available in the VBS shell
  (function loadCitadelStudios() {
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
    loadChain(['/crt-startup.js', '/sculta-studio.js', '/opensidian-graph.js'], 0);
  })();

  const grid = document.getElementById('engine-grid');
  if (!grid) return;
  const search = document.getElementById('engines-search');
  const count = document.getElementById('engines-count');
  const refresh = document.getElementById('engines-refresh');
  let engines = [];
  const glyphs = {forge:'⚒',opencode:'◆',voicestudio:'🎙',defold:'D',construct:'C3',bevy:'Bv',roblox:'R',sculta:'S',opensidian:'O',unity:'U',unreal:'UE',godot:'G',blender:'B',gamemaker:'GM',o3de:'3D',maya:'M',houdini:'H',cinema4d:'C4',vscode:'</>',ollama:'AI'};
  const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));

  function openIntegrated(id) {
    if (id === 'sculta' && window.CitadelScultaStudio && typeof window.CitadelScultaStudio.open === 'function') {
      window.CitadelScultaStudio.open();
      return true;
    }
    if (id === 'voicestudio' && window.CitadelVoiceStudio && typeof window.CitadelVoiceStudio.open === 'function') {
      window.CitadelVoiceStudio.open();
      return true;
    }
    if (id === 'opencode' && window.CitadelOpenCode && typeof window.CitadelOpenCode.open === 'function') {
      window.CitadelOpenCode.open();
      return true;
    }
    if (id === 'forge' && window.CitadelForge && typeof window.CitadelForge.open === 'function') {
      window.CitadelForge.open();
      return true;
    }
    if (id === 'opensidian' && window.CitadelOpenSidian && typeof window.CitadelOpenSidian.open === 'function') {
      window.CitadelOpenSidian.open();
      return true;
    }
    return false;
  }

  function render() {
    const q = (search.value || '').trim().toLowerCase();
    const visible = engines.filter(e => `${e.name} ${e.description} ${e.capability}`.toLowerCase().includes(q));
    count.textContent = `${visible.length} / ${engines.length} ENGINES`;
    grid.innerHTML = visible.map(e => `<article class="engine-card"><div class="engine-card-top"><span class="engine-glyph">${escapeHtml(glyphs[e.id] || '•')}</span><span class="engine-state ${e.available ? 'is-ready' : 'is-missing'}">${e.kind === 'integrated' ? 'INTEGRATED' : e.available ? 'DETECTED' : 'NOT FOUND'}</span></div><h3>${escapeHtml(e.name)}</h3><p>${escapeHtml(e.description)}</p><div class="engine-meta"><span>${escapeHtml(e.capability)}</span>${e.available && e.executable ? `<span title="${escapeHtml(e.executable)}">PATH VERIFIED</span>` : ''}</div><button class="btn-${e.kind === 'integrated' ? 'outline' : 'primary'} sm engine-open" data-engine="${escapeHtml(e.id)}" type="button">${e.kind === 'integrated' ? 'OPEN WORKSPACE' : e.available ? 'LAUNCH EDITOR' : 'SETUP REQUIRED'}</button></article>`).join('') || '<div class="empty-state">No matching engines.</div>';
    grid.querySelectorAll('[data-engine]').forEach(button => button.addEventListener('click', () => activate(button.dataset.engine)));
  }

  async function load() {
    refresh.disabled = true; refresh.textContent = 'SCANNING…';
    try {
      const response = await fetch('/api/engines', {cache:'no-store'});
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Engine discovery failed.');
      engines = data.engines || []; render();
    } catch (error) {
      grid.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
      count.textContent = 'DISCOVERY ERROR';
    } finally { refresh.disabled = false; refresh.textContent = 'REFRESH DISCOVERY'; }
  }

  async function activate(id) {
    const engine = engines.find(item => item.id === id);
    if (!engine) return;
    if (engine.kind === 'integrated') {
      if (openIntegrated(id)) return;
      // retry after short delay if scripts still loading
      setTimeout(function () {
        if (openIntegrated(id)) return;
        const nav = document.querySelector(`[data-view="${id === 'opensidian' ? 'obsidian' : id === 'sculta' ? 'sculta' : 'home'}"]`);
        if (nav) nav.click();
      }, 400);
      return;
    }
    if (engine.kind === 'service' && id === 'opencode' && window.CitadelOpenCode) { window.CitadelOpenCode.open(); return; }
    if (!engine.available) {
      const env = ({unity:'CITADEL_UNITY',forge:'(integrated)',defold:'CITADEL_DEFOLD',construct:'CITADEL_CONSTRUCT',bevy:'CITADEL_BEVY',unreal:'CITADEL_UNREAL',godot:'CITADEL_GODOT',blender:'CITADEL_BLENDER',gamemaker:'CITADEL_GAMEMAKER',o3de:'CITADEL_O3DE',roblox:'CITADEL_ROBLOX_STUDIO',maya:'CITADEL_MAYA',houdini:'CITADEL_HOUDINI',cinema4d:'CITADEL_C4D',vscode:'CITADEL_VSCODE',ollama:'CITADEL_OLLAMA_URL'})[id];
      window.alert(`${engine.name} was not detected. Set ${env || 'the engine path env'} to the full executable path, then restart Citadel Engine and refresh discovery.`);
      return;
    }
    const button = grid.querySelector(`[data-engine="${id}"]`);
    if (button) { button.disabled = true; button.textContent = 'LAUNCHING…'; }
    try {
      const response = await fetch('/api/engines/launch', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({engine:id})});
      const data = await response.json();
      if (!response.ok || !data.ok) throw new Error(data.error || 'Launch failed.');
      if (typeof window.showToast === 'function') window.showToast(`${engine.name} launch requested.`);
    } catch (error) { window.alert(error.message); }
    finally { if (button) { button.disabled = false; button.textContent = 'LAUNCH EDITOR'; } }
  }

  search.addEventListener('input', render);
  refresh.addEventListener('click', load);
  load();
})();
