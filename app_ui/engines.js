(() => {
  'use strict';
  const grid = document.getElementById('engine-grid');
  if (!grid) return;
  const search = document.getElementById('engines-search');
  const count = document.getElementById('engines-count');
  const refresh = document.getElementById('engines-refresh');
  let engines = [];
  const glyphs = {roblox:'R',sculta:'S',opensidian:'O',unity:'U',unreal:'UE',godot:'G',blender:'B',gamemaker:'GM',o3de:'3D',maya:'M',houdini:'H',cinema4d:'C4',vscode:'</>',ollama:'AI'};
  const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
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
      const nav = document.querySelector(`[data-view="${id === 'opensidian' ? 'obsidian' : id === 'sculta' ? 'sculta' : 'home'}"]`);
      if (nav) nav.click();
      return;
    }
    if (!engine.available) {
      const env = ({unity:'LUMA_UNITY',unreal:'LUMA_UNREAL',godot:'LUMA_GODOT',blender:'LUMA_BLENDER',gamemaker:'LUMA_GAMEMAKER',o3de:'LUMA_O3DE',roblox:'LUMA_ROBLOX_STUDIO',maya:'LUMA_MAYA',houdini:'LUMA_HOUDINI',cinema4d:'LUMA_C4D',vscode:'LUMA_VSCODE',ollama:'LUMA_OLLAMA_URL'})[id];
      window.alert(`${engine.name} was not detected. Set ${env} to the full executable path, then restart Citadel Engine and refresh discovery.`);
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
