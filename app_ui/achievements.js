/* Citadel Builder Badges (2.3.0) — achievement toasts with confetti.
   Original code. Badges persist in localStorage; unlocks fire from app
   events (citadel:forge, citadel:task-done, citadel:usage, citadel:save,
   citadel:tour, citadel:snapshot, citadel:snow, citadel:konami) and from
   panel opens. Open the badge case from Advanced Hub. */
(function () {
  'use strict';
  var KEY = 'citadel.badges.v1';
  var COUNT_KEY = 'citadel.badges.counts.v1';

  var BADGES = [
    { id: 'first-forge', icon: '⚒', name: 'First Forge', desc: 'Generate something with the Forge' },
    { id: 'forge-10', icon: '🔨', name: 'Master Smith', desc: 'Generate 10 things with the Forge' },
    { id: 'first-task', icon: '✦', name: 'First Contact', desc: 'Get an AI reply (local model or OpenCode)' },
    { id: 'tasks-5', icon: '🚀', name: 'Getting Rolling', desc: 'Finish 5 AI tasks' },
    { id: 'tasks-20', icon: '🏭', name: 'Production Line', desc: 'Finish 20 AI tasks' },
    { id: 'tokens-1000', icon: '🪙', name: 'Token Spender', desc: 'Use ~1,000 AI tokens (today, cumulative)' },
    { id: 'tokens-10000', icon: '💰', name: 'Heavy Session', desc: 'Use ~10,000 AI tokens (today, cumulative)' },
    { id: 'first-template', icon: '🎮', name: 'Place Opener', desc: 'Open a starter template in Studio' },
    { id: 'first-save', icon: '🧠', name: 'Never Forget', desc: 'Save to Knowledge or Memory vault' },
    { id: 'tour-done', icon: '🎓', name: 'Citadel Graduate', desc: 'Finish the welcome tour' },
    { id: 'preview-open', icon: '👁', name: 'Big Brother (Friendly)', desc: 'Open AI Preview and watch agents work' },
    { id: 'opencode-open', icon: '◆', name: 'Open Coder', desc: 'Open the OpenCode panel' },
    { id: 'panels-3', icon: '🧩', name: 'Panel Explorer', desc: 'Open 3 different panels' },
    { id: 'snapshot', icon: '📸', name: 'Snapshot!', desc: 'Capture a Studio snapshot in AI Preview' },
    { id: 'snow', icon: '❄', name: 'Let It Snow', desc: 'Turn on the snow theme' },
    { id: 'daily', icon: '🎲', name: 'Daily Devotee', desc: 'Roll the Daily Challenge' },
    { id: 'first-voice', icon: '🎙', name: 'Smooth Talker', desc: 'Make your first voice-audio part' },
    { id: 'konami', icon: '🕹', name: 'Secret Keeper', desc: '↑↑↓↓←→←→ B A — you found it' }
  ];
  var byId = {};
  BADGES.forEach(function (b) { byId[b.id] = b; });

  function loadSet(key) {
    try { return JSON.parse(localStorage.getItem(key) || '[]'); } catch (e) { return []; }
  }
  function loadCounts() {
    try { return JSON.parse(localStorage.getItem(COUNT_KEY) || '{}'); } catch (e) { return {}; }
  }
  var earned = new Set(loadSet(KEY));
  var counts = loadCounts();
  var openedPanels = new Set();

  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify(Array.from(earned)));
      localStorage.setItem(COUNT_KEY, JSON.stringify(counts));
    } catch (e) {}
  }
  function bump(key) { counts[key] = (counts[key] || 0) + 1; save(); return counts[key]; }

  function confetti() {
    try {
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      var colors = ['#5b8cff', '#38e0c0', '#a878ff', '#ffd166', '#ff7ad9'];
      for (var i = 0; i < 36; i++) {
        var s = document.createElement('span');
        s.className = 'ce-confetti';
        s.style.left = (44 + Math.random() * 12) + 'vw';
        s.style.background = colors[i % colors.length];
        s.style.animationDelay = (Math.random() * 0.25) + 's';
        s.style.transform = 'rotate(' + (Math.random() * 360) + 'deg)';
        document.body.appendChild(s);
        (function (node) { setTimeout(function () { try { node.remove(); } catch (e) {} }, 2400); })(s);
      }
    } catch (e) {}
  }

  function unlock(id) {
    if (earned.has(id) || !byId[id]) return false;
    earned.add(id); save();
    var b = byId[id];
    var toast = document.createElement('div');
    toast.className = 'ce-badge-toast';
    toast.innerHTML = '<span class="ce-badge-icon">' + b.icon + '</span><div><div class="ce-badge-name">Badge unlocked — ' + b.name + '</div><div class="ce-badge-desc">' + b.desc + '</div></div>';
    document.body.appendChild(toast);
    requestAnimationFrame(function () { toast.classList.add('show'); });
    setTimeout(function () {
      toast.classList.remove('show');
      setTimeout(function () { try { toast.remove(); } catch (e) {} }, 450);
    }, 4800);
    confetti();
    document.dispatchEvent(new CustomEvent('citadel:badge', { detail: { id: id } }));
    return true;
  }

  document.addEventListener('citadel:forge', function () {
    unlock('first-forge');
    if (bump('forge') >= 10) unlock('forge-10');
  });
  document.addEventListener('citadel:task-done', function () {
    unlock('first-task');
    var n = bump('tasks');
    if (n >= 5) unlock('tasks-5');
    if (n >= 20) unlock('tasks-20');
  });
  document.addEventListener('citadel:usage', function (e) {
    bump('tokens');
    var total = 0;
    try { total = parseInt(localStorage.getItem(window.CitadelUsage ? window.CitadelUsage.todayKey() : '') || '0', 10) || 0; } catch (err) {}
    if (total >= 1000) unlock('tokens-1000');
    if (total >= 10000) unlock('tokens-10000');
    void e;
  });
  document.addEventListener('citadel:save', function () { unlock('first-save'); });
  document.addEventListener('citadel:template', function () { unlock('first-template'); });
  document.addEventListener('citadel:tour', function () { unlock('tour-done'); });
  document.addEventListener('citadel:snapshot', function () { unlock('snapshot'); });
  document.addEventListener('citadel:snow', function () { unlock('snow'); });
  document.addEventListener('citadel:daily', function () { unlock('daily'); });
  document.addEventListener('citadel:konami', function () { unlock('konami'); });
  document.addEventListener('citadel:voice', function () { unlock('first-voice'); });

  // Panel-open badges: wrap the public open() of the main panels once loaded.
  function panelOpened(name) {
    if (name === 'preview') unlock('preview-open');
    if (name === 'opencode') unlock('opencode-open');
    openedPanels.add(name);
    if (openedPanels.size >= 3) unlock('panels-3');
  }
  var wrapTries = 0;
  var wrapTimer = setInterval(function () {
    wrapTries++;
    [['CitadelAiPreview', 'preview'], ['CitadelOpenCode', 'opencode'], ['CitadelForge', 'forge'],
     ['CitadelDashboard', 'dashboard'], ['CitadelGameTemplates', 'templates']].forEach(function (pair) {
      var api = window[pair[0]];
      if (api && typeof api.open === 'function' && !api.__ceBadgeWrapped) {
        api.__ceBadgeWrapped = true;
        var orig = api.open;
        api.open = function () { panelOpened(pair[1]); return orig.apply(api, arguments); };
      }
    });
    if (wrapTries > 30) clearInterval(wrapTimer);
  }, 500);

  // Konami code easter egg.
  var seq = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
  var pos = 0;
  document.addEventListener('keydown', function (e) {
    var k = e.key && e.key.length === 1 ? e.key.toLowerCase() : e.key;
    pos = (k === seq[pos]) ? pos + 1 : (k === seq[0] ? 1 : 0);
    if (pos >= seq.length) {
      pos = 0;
      document.body.classList.add('ce-snow');
      document.dispatchEvent(new CustomEvent('citadel:konami'));
      document.dispatchEvent(new CustomEvent('citadel:snow'));
    }
  });

  var root = null;
  function openCase() {
    if (!root) {
      root = document.createElement('div');
      root.className = 'ce2-root'; root.id = 'ce-badges-root'; root.setAttribute('hidden', '');
      root.innerHTML = '<div class="ce2-panel"><div class="ce2-head"><div><h2>🏆 Builder Badges</h2><div class="ce2-sub" id="ce-badges-sub"></div></div><div class="ce2-sp"></div><button type="button" class="ce2-btn" id="ce-badges-close">Close</button></div><div class="ce2-body"><div class="ce2-grid" id="ce-badges-grid"></div></div></div>';
      document.body.appendChild(root);
      root.addEventListener('click', function (e) { if (e.target === root) closeCase(); });
      document.getElementById('ce-badges-close').addEventListener('click', closeCase);
    }
    document.getElementById('ce-badges-sub').textContent = earned.size + ' / ' + BADGES.length + ' badges earned';
    var grid = document.getElementById('ce-badges-grid');
    grid.innerHTML = '';
    BADGES.forEach(function (b) {
      var got = earned.has(b.id);
      var card = document.createElement('div');
      card.className = 'ce2-card ' + (got ? '' : 'ce-badge-locked');
      card.innerHTML = '<div style="font-size:26px">' + (got ? b.icon : '🔒') + '</div><div class="t">' + b.name + '</div><div class="d">' + b.desc + '</div>' +
        '<span class="ce2-pill ' + (got ? '' : 'warn') + '">' + (got ? 'EARNED' : 'LOCKED') + '</span>';
      grid.appendChild(card);
    });
    root.removeAttribute('hidden'); root.classList.add('is-open');
  }
  function closeCase() { if (root) { root.classList.remove('is-open'); root.setAttribute('hidden', ''); } }

  window.CitadelBadges = {
    ready: true, unlock: unlock, openCase: openCase,
    list: function () { return BADGES.map(function (b) { return { id: b.id, name: b.name, icon: b.icon, desc: b.desc, earned: earned.has(b.id) }; }); },
    count: function () { return earned.size; }, total: function () { return BADGES.length; }
  };
})();
