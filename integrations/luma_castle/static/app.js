const state = {
  view: "chat",
  models: [], chats: [], skills: [], plugins: [], notes: [], prompts: [], tasks: [], modelHealth: {},
  authStatus: null, authMode: "login", account: null, analytics: null, audit: [], security: null, securityEvents: [], botProtection: null, turnstileWidgetId: null, turnstileToken: "", recoveryTurnstileWidgetId: null, recoveryTurnstileToken: "", workspacePrefs: {},
  activeChatId: null,
  activeMessages: [],
  activeSkillIds: [],
  skillSelectionInitialized: false,
  temperature: Number(localStorage.getItem("luma.temperature") || 0.7),
  maxTokens: Number(localStorage.getItem("luma.maxTokens") || 512),
  automaticFallback: localStorage.getItem("luma.automaticFallback") !== "false",
  busy: false,
  system: null, health: null,
};

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

async function api(path, options = {}) {
  const config = { method: options.method || "GET", credentials: "same-origin", headers: { ...(options.headers || {}) } };
  if (options.body !== undefined) {
    config.headers["Content-Type"] = "application/json";
    config.body = JSON.stringify(options.body);
  }
  const response = await fetch(path.startsWith("/api/") ? path : `/api${path}`, config);
  const isJson = (response.headers.get("content-type") || "").includes("application/json");
  const data = isJson ? await response.json() : await response.text();
  if (response.status === 401) {
    showLogin();
    throw new Error(data.detail || "Please sign in.");
  }
  if (!response.ok) throw new Error(data.detail || data.message || `Request failed (${response.status})`);
  return data;
}

function toast(message, type = "success") {
  const el = document.createElement("div");
  el.className = `toast ${type === "error" ? "error" : ""}`;
  el.textContent = message;
  $("#toastRoot").appendChild(el);
  setTimeout(() => el.remove(), 3700);
}

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
}

function formatMessage(text) {
  let escaped = escapeHTML(text);
  const blocks = [];
  escaped = escaped.replace(/```([\w+-]*)\n?([\s\S]*?)```/g, (_, lang, code) => {
    const index = blocks.length;
    blocks.push(`<pre><code>${code.trim()}</code></pre>`);
    return `@@CODE_${index}@@`;
  });
  escaped = escaped.replace(/`([^`]+)`/g, '<code>$1</code>');
  escaped = escaped.split(/\n{2,}/).map(part => `<p>${part.replace(/\n/g, "<br>")}</p>`).join("");
  return escaped.replace(/@@CODE_(\d+)@@/g, (_, index) => blocks[Number(index)] || "");
}

function dateLabel(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function setView(view) {
  state.view = view;
  $$(".view").forEach(el => el.classList.remove("active-view"));
  $(`#${view}View`)?.classList.add("active-view");
  $$(".nav-item").forEach(el => el.classList.toggle("active", el.dataset.view === view));
  const labels = {chat:"OPERATIONS",tasks:"TASK BOARD",skills:"SKILLS",prompts:"PLAYBOOKS",plugins:"INTEGRATIONS",models:"AGENTS",settings:"ANALYTICS",memory:"MEMORY",reports:"REPORTS",security:"SECURITY CENTER"};
  const currentSection = $("#currentSection");
  if (currentSection) currentSection.textContent = labels[view] || "OPERATIONS";
  $("#sidebar").classList.remove("open");
  if (view === "tasks") loadTasks();
  if (view === "skills") loadSkills();
  if (view === "plugins") loadPlugins();
  if (view === "models") { loadModels(); loadModelHealth(); }
  if (view === "prompts") loadPrompts();
  if (view === "memory") loadMemory();
  if (view === "reports") loadReports();
  if (view === "security") loadSecurity();
  if (view === "settings") { loadAccount(); loadWorkspaceSettings(); }
  updateDashboard();
}

function setAuthMode(mode) {
  if (mode === "register" && !state.authStatus?.setup_available) mode = "login";
  state.authMode = mode;
  const registering = mode === "register";
  $("#authTitle").textContent = registering ? "Initialize your workspace." : "Access the console.";
  $("#authSubtitle").textContent = registering ? "Create the one owner account for this private deployment." : "Authenticate to open your private intelligence workspace.";
  $("#authNameGroup").classList.toggle("hidden", !registering);
  $("#authEmailGroup").classList.toggle("hidden", !registering && !state.authStatus?.account_exists);
  $("#authPasswordConfirmGroup").classList.toggle("hidden", !registering);
  $("#authSetupKeyGroup").classList.toggle("hidden", !registering);
  $("#loginEmail").required = registering || Boolean(state.authStatus?.account_exists);
  $("#registerName").required = registering;
  $("#registerPasswordConfirm").required = registering;
  $("#setupKey").required = registering;
  $("#authTermsRow").classList.toggle("hidden", !registering);
  $("#authChallenge").classList.toggle("hidden", !state.botProtection?.turnstile_enabled);
  $("#authRegisterTab").classList.toggle("hidden", !state.authStatus?.setup_available);
  $("#authModeTabs").classList.toggle("hidden", !state.authStatus?.setup_available);
  $("#recoverOwnerAccess").classList.toggle("hidden", registering || !state.authStatus?.recovery_available);
  $$("[data-auth-mode]").forEach(button => button.classList.toggle("active", button.dataset.authMode === mode));
  $("#loginPassword").setAttribute("autocomplete", registering ? "new-password" : "current-password");
  $("#loginPassword").setAttribute("minlength", registering ? "14" : "1");
  $("#authSubmit").innerHTML = registering ? "Create private workspace <span>↗</span>" : "Unlock console <span>↗</span>";
}

function showLogin(status = state.authStatus) {
  if (status) state.authStatus = status;
  $("#appShell").classList.add("hidden");
  $("#loginGate").classList.remove("hidden");
  setAuthMode(state.authStatus?.setup_available ? "register" : "login");
}
function showApp() {
  $("#loginGate").classList.add("hidden");
  $("#appShell").classList.remove("hidden");
}

function safeDate(value) {
  const date = value ? new Date(value) : null;
  return date && !Number.isNaN(date.getTime()) ? date : null;
}

function renderActivity() {
  const bars = $("#activityBars");
  const trend = $("#sessionTrend");
  const now = new Date();
  const days = [];
  for (let offset = 6; offset >= 0; offset--) {
    const day = new Date(now.getFullYear(), now.getMonth(), now.getDate() - offset);
    days.push({ date: day, label: day.toLocaleDateString(undefined, { weekday: "short" }).slice(0, 2).toUpperCase(), count: 0 });
  }
  for (const chat of state.chats) {
    const date = safeDate(chat.created_at || chat.updated_at);
    if (!date) continue;
    const match = days.find(day => day.date.getFullYear() === date.getFullYear() && day.date.getMonth() === date.getMonth() && day.date.getDate() === date.getDate());
    if (match) match.count += 1;
  }
  const max = Math.max(1, ...days.map(day => day.count));
  bars.innerHTML = days.map((day, i) => `<div class="activity-bar-wrap" title="${day.count} session(s) · ${day.date.toLocaleDateString()}"><i class="activity-bar ${i === 6 ? "today" : ""}" style="height:${Math.max(4, day.count / max * 74)}px"></i><small>${day.label}</small></div>`).join("");
  if (trend) trend.innerHTML = days.map((day, i) => `<div class="trend-column" title="${day.count} session(s) · ${day.date.toLocaleDateString()}"><i class="trend-bar" style="height:${Math.max(3, day.count / max * 75)}px"></i><small>${day.label}</small></div>`).join("");
  const weekly = days.reduce((sum, day) => sum + day.count, 0);
  $("#activityTotal").textContent = `${weekly} THIS WEEK`;
  $("#sessionTrendTotal").textContent = `${weekly} SESSIONS`;
}

function renderAgents() {
  const root = $("#agentList");
  const enabled = state.models.filter(model => model.enabled);
  if (!enabled.length) {
    root.innerHTML = '<div class="agent-empty">No remote agents registered.<br>Connect a model Space to begin.</div>';
    return;
  }
  root.innerHTML = enabled.slice(0, 5).map((model, i) => {
    const health = state.modelHealth?.[model.id];
    const status = health ? (health.success ? "HEALTHY" : "DEGRADED") : "NOT TESTED";
    const tone = health ? (health.success ? "ok" : "warn") : "pending";
    const timing = health?.success ? `${(health.latency_ms / 1000).toFixed(2)}S LAST CHECK` : health ? "LAST CHECK FAILED" : "RUN AN ENDPOINT TEST";
    return `<button class="agent-row" type="button" data-agent="${escapeHTML(model.id)}" title="Manage ${escapeHTML(model.name)}">
      <span class="agent-top"><span class="agent-name"><i class="agent-symbol">${i % 2 ? "⌘" : "◉"}</i><span>${escapeHTML(model.name)}</span></span><span class="agent-state ${tone}">${status}</span></span>
      <span class="agent-desc">${escapeHTML(model.description || model.space_id)}</span>
      <span class="agent-registry-line ${tone}"><i></i><small>${escapeHTML(timing)}</small></span>
    </button>`;
  }).join("");
  $$('[data-agent]', root).forEach(button => button.addEventListener("click", () => setView("models")));
}

function openMemoryModal() {
  const ordered = [...state.chats].sort((a, b) => Number(Boolean(b.pinned)) - Number(Boolean(a.pinned)) || String(b.updated_at || "").localeCompare(String(a.updated_at || "")));
  const body = ordered.length ? ordered.map(chat => `<button class="memory-entry" data-memory-chat="${escapeHTML(chat.id)}" type="button"><span>${chat.pinned ? "◆" : "◦"}</span><strong>${escapeHTML(chat.title || "Untitled session")}</strong><small>${chat.pinned ? "PINNED" : `${Number(chat.message_count || 0)} MESSAGES`}</small></button>`).join("") : '<div class="empty-state">No conversations have been saved yet.</div>';
  openModal("Workspace memory", body, '<button class="btn btn-secondary" id="memoryModalClose">Close</button>');
  $("#memoryModalClose").onclick = closeModal;
  $$('[data-memory-chat]').forEach(button => button.onclick = async () => { const id = button.dataset.memoryChat; closeModal(); await openChat(id); });
}

function renderReferences() {
  const root = $("#semanticRefs");
  const selected = [...state.chats].sort((a, b) => Number(Boolean(b.pinned)) - Number(Boolean(a.pinned)) || String(b.updated_at || "").localeCompare(String(a.updated_at || ""))).slice(0, 4);
  $("#referenceCount").textContent = `${selected.length} ITEMS`;
  if (!selected.length) {
    root.innerHTML = '<div class="reference-empty">Saved and pinned sessions will appear here as your workspace grows.</div>';
    return;
  }
  root.innerHTML = selected.map(chat => `<button class="reference-item" type="button" data-reference-chat="${escapeHTML(chat.id)}"><span>${chat.pinned ? "◆" : "◦"}</span><div><strong>${escapeHTML(chat.title || "Untitled session")}</strong><small>${chat.pinned ? "PINNED REFERENCE" : `${Number(chat.message_count || 0)} MESSAGES`}</small></div><b>↗</b></button>`).join("");
  $$('[data-reference-chat]', root).forEach(button => button.addEventListener("click", () => openChat(button.dataset.referenceChat).catch(error => toast(error.message, "error"))));
}

function renderModelDistribution() {
  const root = $("#modelDistribution");
  const active = state.models.filter(model => model.enabled);
  $("#modelDistributionCount").textContent = String(active.length);
  $("#modelDistributionFoot").textContent = active.length ? `${active.length} ENABLED ENDPOINT${active.length === 1 ? "" : "S"}` : "NO ENDPOINTS";
  if (!active.length) {
    root.innerHTML = '<span class="empty-chart">Connect a cloud endpoint to begin.</span>';
    return;
  }
  root.innerHTML = active.slice(0, 3).map(model => `<div class="distribution-row"><span title="${escapeHTML(model.name)}">${escapeHTML(model.name.slice(0, 19))}</span><span class="endpoint-id">${escapeHTML(model.space_id)}</span><b>ENABLED</b></div>`).join("");
}

function updateDashboard() {
  if (!$("#workspaceIndex")) return;
  const healthOk = state.health?.status === "ok";
  const database = state.system?.database || "Unknown";
  const dbOk = state.health?.database_connected === true;
  const hasModels = state.models.some(model => model.enabled);
  const checks = [healthOk, dbOk, hasModels];
  const passedChecks = checks.filter(Boolean).length;
  const readiness = Math.round((passedChecks / checks.length) * 100);
  $("#workspaceIndex").textContent = healthOk ? String(readiness) : "—";
  $("#workspaceIndexUnit").textContent = healthOk ? "% READY" : "OFFLINE";
  $("#workspaceIndexCaption").textContent = healthOk ? `${passedChecks} of 3 configuration checks passed` : "Waiting for API diagnostics";
  $("#sessionCount").textContent = String(state.chats.length);
  $("#dashboardModelCount").textContent = String(state.models.filter(model => model.enabled).length);
  $("#skillMetric").textContent = String(state.skills.length);
  $("#pinnedCount").textContent = String(state.chats.filter(chat => chat.pinned).length);
  const totalMessages = state.chats.reduce((total, chat) => total + Number(chat.message_count || 0), 0);
  $("#messageCount").textContent = String(totalMessages);
  $("#activeSkillMetric").textContent = String(state.skills.filter(skill => skill.enabled && state.activeSkillIds.includes(skill.id)).length);
  $("#recallCount").textContent = String(state.chats.length);
  $("#recallPinned").textContent = String(state.chats.filter(chat => chat.pinned).length);
  $("#recallMessages").textContent = String(totalMessages);
  $("#recallStorage").textContent = String(database).toUpperCase().replace("POSTGRESQL", "POSTGRES");
  $("#diagnosticApi").textContent = healthOk ? "ONLINE" : "OFFLINE";
  $("#diagnosticApi").previousElementSibling.className = `diag-dot ${healthOk ? "ok" : "bad"}`;
  $("#diagnosticModels").textContent = hasModels ? `${state.models.filter(model => model.enabled).length} REGISTERED` : "NOT SET";
  $("#diagnosticModels").previousElementSibling.className = `diag-dot ${hasModels ? "ok" : "warn"}`;
  $("#diagnosticSkills").textContent = `${state.skills.length} LOADED`;
  $("#diagnosticSkills").previousElementSibling.className = "diag-dot ok";
  $("#diagnosticStorage").textContent = dbOk ? String(database).toUpperCase().replace("POSTGRESQL", "POSTGRES") : "UNKNOWN";
  $("#diagnosticStorage").previousElementSibling.className = `diag-dot ${dbOk ? "ok" : "pending"}`;
  $("#healthValue").textContent = healthOk ? String(readiness) : "—";
  $("#healthStatusText").textContent = healthOk ? (readiness === 100 ? "Workspace configured" : "Setup incomplete") : "API unavailable";
  $("#healthStatusDetail").textContent = healthOk ? `${passedChecks} of 3 checks: API, storage, model registration` : "Application and database checks";
  $("#storageTag").textContent = dbOk ? `${database.toUpperCase()} CONNECTED` : "STORAGE UNKNOWN";
  const readinessDegrees = readiness * 3.6;
  $("#apiHealthRing").style.background = healthOk ? `conic-gradient(var(--orange) 0deg ${readinessDegrees}deg, #17232c ${readinessDegrees}deg 360deg)` : "conic-gradient(var(--red) 0deg 45deg, #17232c 45deg 360deg)";
  $("#heroTimestamp").textContent = new Date().toLocaleString([], { weekday: "short", hour: "2-digit", minute: "2-digit" }).toUpperCase() + " · LOCAL SESSION";
  renderActivity(); renderAgents(); renderReferences(); renderModelDistribution();
}

function initOrbitalCore() {
  const canvas = $("#orbCanvas");
  if (!canvas || canvas.dataset.initialized) return;
  canvas.dataset.initialized = "true";
  const context = canvas.getContext("2d", { alpha: true });
  if (!context) return;
  const reducedMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  let width = 0, height = 0, frame = 0, raf = 0;
  const particles = [];
  const golden = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < 520; i++) {
    const y = 1 - (i / 519) * 2;
    const radius = Math.sqrt(Math.max(0, 1 - y * y));
    const angle = golden * i;
    particles.push({x: Math.cos(angle) * radius, y, z: Math.sin(angle) * radius, phase: Math.random() * Math.PI * 2, size: .55 + Math.random() * 1.45});
  }
  // Layered energy filaments reproduce the denser orange/cyan burst in the
  // LUMA reference while keeping the animation procedural and lightweight.
  const streaks = Array.from({length: 228}, (_, i) => ({
    angle: Math.random() * Math.PI * 2,
    reach: .68 + Math.random() * .58,
    color: i % 3 === 0 ? "orange" : i % 3 === 1 ? "teal" : "blue",
    width: .48 + Math.random() * 1.45,
    alpha: .14 + Math.random() * .38,
    phase: Math.random() * Math.PI * 2
  }));
  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 1.7);
    width = Math.max(1, rect.width); height = Math.max(1, rect.height);
    canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr);
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function draw() {
    frame += reducedMotion ? 0 : .006;
    context.clearRect(0, 0, width, height);
    const cx = width * .54, cy = height * .37;
    const radius = Math.min(width * .29, height * .43, 230);
    // The dashboard starts behind a hidden login gate. Keep the loop alive while
    // the canvas is zero-sized so the ResizeObserver can reveal the globe later.
    if (radius < 30) {
      if (!reducedMotion) raf = requestAnimationFrame(draw);
      return;
    }
    const glow = context.createRadialGradient(cx, cy, radius * .12, cx, cy, radius * 1.6);
    glow.addColorStop(0, "rgba(54,168,174,.22)"); glow.addColorStop(.42, "rgba(28,108,129,.15)"); glow.addColorStop(.78, "rgba(18,61,83,.07)"); glow.addColorStop(1, "rgba(5,12,20,0)");
    context.fillStyle = glow; context.beginPath(); context.arc(cx, cy, radius * 1.6, 0, Math.PI * 2); context.fill();
    const ca = Math.cos(frame * .65), sa = Math.sin(frame * .65), cb = Math.cos(frame * .29), sb = Math.sin(frame * .29);
    const projected = particles.map(p => {
      const x1 = p.x * ca - p.z * sa, z1 = p.x * sa + p.z * ca;
      const y1 = p.y * cb - z1 * sb, z2 = p.y * sb + z1 * cb;
      const perspective = 1 / (1.7 - z2 * .35);
      return {x: cx + x1 * radius * perspective, y: cy + y1 * radius * perspective, z:z2, size:p.size * perspective, alpha:.16 + (z2 + 1) * .28};
    });
    // Radial filaments build the high-energy neural sphere from native canvas strokes.
    streaks.forEach((s, i) => {
      const pulse = .72 + .28 * Math.sin(frame * 2 + s.phase);
      const inner = radius * (.17 + .13 * Math.sin(s.phase));
      const outer = radius * s.reach;
      const a = s.angle + frame * .025;
      const bend = Math.sin(a * 3 + frame + s.phase) * radius * .08;
      const x1 = cx + Math.cos(a) * inner, y1 = cy + Math.sin(a) * inner;
      const x2 = cx + Math.cos(a) * outer + Math.sin(a * 2) * bend;
      const y2 = cy + Math.sin(a) * outer + Math.cos(a * 2) * bend;
      context.beginPath(); context.moveTo(x1, y1); context.quadraticCurveTo(cx + Math.cos(a + .3) * radius * .75, cy + Math.sin(a - .2) * radius * .75, x2, y2);
      context.lineWidth = s.width; context.globalAlpha = s.alpha * pulse * (s.reach > .85 ? .7 : 1);
      context.strokeStyle = s.color === "orange" ? "#f49b4c" : s.color === "teal" ? "#6bdfd2" : "#6fa7bc";
      context.shadowBlur = s.color === "orange" ? 13 : 9; context.shadowColor = context.strokeStyle; context.stroke();
    });
    context.shadowBlur = 0;
    // Connect nearby projected nodes to form a mesh; depth controls opacity.
    for (let i = 0; i < projected.length; i += 2) {
      const a = projected[i];
      for (let j = i + 8; j < Math.min(i + 27, projected.length); j += 5) {
        const b = projected[j], dx = a.x - b.x, dy = a.y - b.y, dist = Math.hypot(dx, dy);
        if (dist < radius * .19) {
          context.beginPath(); context.moveTo(a.x, a.y); context.lineTo(b.x, b.y);
          context.globalAlpha = Math.max(0, (1 - dist / (radius * .19)) * .2) * Math.max(.25, (a.z + b.z + 2) / 3);
          context.strokeStyle = "#70c7cd"; context.lineWidth = .55; context.stroke();
        }
      }
    }
    projected.forEach((p, i) => {
      context.beginPath(); context.arc(p.x, p.y, Math.max(.35, p.size), 0, Math.PI * 2);
      context.globalAlpha = p.alpha; context.fillStyle = i % 13 === 0 ? "#ffbd79" : i % 7 === 0 ? "#77e4d7" : "#a1c9d5";
      context.shadowBlur = i % 9 === 0 ? 8 : 0; context.shadowColor = context.fillStyle; context.fill();
    });
    context.shadowBlur = 0; context.globalAlpha = 1;
    if (!reducedMotion) raf = requestAnimationFrame(draw);
  }
  resize(); draw();
  const observer = new ResizeObserver(() => {
    resize();
    if (width > 30 && height > 30) {
      if (raf) cancelAnimationFrame(raf);
      draw();
    } else if (reducedMotion) draw();
  });
  observer.observe(canvas);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && raf) cancelAnimationFrame(raf);
    else if (!document.hidden && !reducedMotion) { cancelAnimationFrame(raf); raf = requestAnimationFrame(draw); }
  });
}

async function initialize() {
  try {
    const status = await api("/auth/status");
    state.authStatus = status;
    configureBotProtection(status.bot_protection || {});
    if (status.required && !status.authenticated) return showLogin(status);
    showApp();
    await Promise.all([loadModels(), loadTasks(), loadSkills(), loadPlugins(), loadPrompts(), loadChats(), checkHealth(), loadAccount(), loadWorkspaceSettings(), loadModelHealth()]);
    setupSettings();
    const lastChat = localStorage.getItem("luma.activeChat");
    if (lastChat && state.chats.some(c => c.id === lastChat)) await openChat(lastChat);
    updateWelcome();
  } catch (error) {
    const auth = await api("/auth/status").catch(() => ({ required: true, authenticated: false }));
    state.authStatus = auth;
    configureBotProtection(auth.bot_protection || {});
    if (auth.required && !auth.authenticated) { showLogin(auth); return; }
    showApp();
    toast(error.message, "error");
  }
}

function renderTurnstileWidget(selector, onToken, onWidget) {
  const render = () => {
    if (!window.turnstile || !$(selector)) return;
    const id = window.turnstile.render(selector, {
      sitekey: state.botProtection?.turnstile_site_key, theme: "dark", action: "auth", appearance: "interaction-only",
      callback: token => onToken(token),
      "expired-callback": () => onToken(""),
      "error-callback": () => onToken("")
    });
    onWidget(id);
  };
  if (window.turnstile) return render();
  let script = document.querySelector('script[data-luma-turnstile="1"]');
  if (script) {
    script.addEventListener("load", render, {once:true});
    return;
  }
  script = document.createElement("script");
  script.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
  script.async = true; script.defer = true; script.dataset.lumaTurnstile = "1"; script.onload = render;
  document.head.appendChild(script);
}

function configureBotProtection(config) {
  state.botProtection = config || {};
  const challenge = $("#authChallenge");
  if (!challenge || !config.turnstile_enabled || !config.turnstile_site_key || state.authStatus?.authenticated) {
    if (challenge) challenge.classList.add("hidden");
    return;
  }
  challenge.classList.remove("hidden");
  if (state.turnstileWidgetId !== null) return;
  renderTurnstileWidget("#turnstileWidget", token => { state.turnstileToken = token; }, id => { state.turnstileWidgetId = id; });
}

function consumeHumanProof(source = "auth") {
  const recovery = source === "recovery";
  const widgetId = recovery ? state.recoveryTurnstileWidgetId : state.turnstileWidgetId;
  const token = recovery ? state.recoveryTurnstileToken : state.turnstileToken;
  const proof = {
    turnstile_token: token || "",
    website: recovery ? $("#recoveryWebsite")?.value || "" : $("#authWebsite")?.value || ""
  };
  if (recovery) state.recoveryTurnstileToken = ""; else state.turnstileToken = "";
  if (widgetId !== null && window.turnstile) {
    try { window.turnstile.reset(widgetId); } catch (_) {}
  }
  return proof;
}

async function loadSecurity() {
  try {
    const data = await api("/security/overview");
    state.security = data;
    const m = data.metrics || {}, p = data.protection || {};
    const items = [
      ["SECURITY EVENTS / 24H",m.security_events_24h ?? 0,"All recorded defense events"],
      ["FAILED SIGN-INS",m.failed_signins_24h ?? 0,"Last 24 hours"],
      ["BOT CHALLENGE BLOCKS",m.challenge_blocks_24h ?? 0,"Honeypot or Turnstile failures"],
      ["RATE LIMIT BLOCKS",m.rate_limits_24h ?? 0,"Shared database counters"]
    ];
    $("#securityMetrics").innerHTML = items.map(([label,value,detail]) => `<div class="overview-cell"><span>${label}</span><strong>${escapeHTML(value)}</strong><small>${escapeHTML(detail)}</small></div>`).join("");
    const defenses = [
      ["Cloudflare Turnstile",p.turnstile_enabled ? "CONFIGURED · SERVER VERIFIED" : (p.turnstile_required ? "REQUIRED · NOT CONFIGURED" : "NOT CONFIGURED · DEVELOPMENT"),p.turnstile_enabled],
      ["Shared rate limiting",p.shared_rate_limits ? "DATABASE-BACKED · MULTI-WORKER" : "UNAVAILABLE",p.shared_rate_limits],
      ["Honeypot screening",p.honeypot ? "ACTIVE ON AUTH FORMS" : "DISABLED",p.honeypot],
      ["Password-change throttle",p.password_change_limit || "NOT REPORTED",Boolean(p.password_change_limit)],
      ["Streaming request cap",p.streaming_body_limit ? `${p.api_body_limit_mb} MB API / ${p.restore_body_limit_mb} MB RESTORE` : "UNAVAILABLE",p.streaming_body_limit],
      ["Session lifetime",`${p.session_max_age_hours || 12} HOUR MAXIMUM AGE`,true],
      ["Persistent store",String(p.database || "unknown").toUpperCase(),p.database === "postgresql"]
    ];
    $("#securityControls").innerHTML = defenses.map(([name,value,ok]) => `<div class="security-control-row"><span class="status-dot ${ok ? "" : "warn"}"></span><span><strong>${escapeHTML(name)}</strong><small>${escapeHTML(value)}</small></span><b>${ok ? "ACTIVE" : "ACTION"}</b></div>`).join("");
    const turnstileOn = Boolean(p.turnstile_enabled);
    const postureReady = turnstileOn && p.shared_rate_limits && p.honeypot && p.streaming_body_limit;
    $("#securityPostureTitle").textContent = postureReady ? "Layered bot defense is active" : (p.turnstile_required ? "Production security configuration incomplete" : "Development defenses are active");
    $("#securityPostureSubtitle").textContent = turnstileOn ? "Turnstile is server-verified; persistent abuse limits, honeypot screening and streamed body caps are active." : (p.turnstile_required ? "Configure the Turnstile site key, secret and exact hostname before production startup." : "Turnstile is intentionally optional in development and mandatory in production.");
    $("#securityPostureBadge").textContent = postureReady ? "LAYERED DEFENSE" : (p.turnstile_required ? "ACTION REQUIRED" : "DEVELOPMENT MODE");
    state.securityEvents = data.events || [];
    renderSecurityEvents();
  } catch (error) { toast(error.message, "error"); }
}

function renderSecurityEvents() {
  const events = state.securityEvents || [];
  $("#securityEventFeed").innerHTML = events.length ? events.map(event => `<div class="security-event-row"><span class="audit-mark warn">!</span><div><strong>${escapeHTML(event.event_type.replaceAll("."," / "))}</strong><small>${escapeHTML(event.detail)} · ${escapeHTML(event.path)} · subject ${escapeHTML(event.subject)}</small></div><time>${escapeHTML(event.created_at ? new Date(event.created_at).toLocaleString() : "")}</time></div>`).join("") : '<div class="empty-state">No matching security events. An empty feed is not a vulnerability scan; it only means no matching event has been recorded.</div>';
}

async function filterSecurityEvents() {
  try {
    const eventType = $("#securityEventFilter").value;
    const suffix = eventType ? `&event_type=${encodeURIComponent(eventType)}` : "";
    const data = await api(`/security/events?limit=250${suffix}`);
    state.securityEvents = data.events || [];
    renderSecurityEvents();
  } catch (error) { toast(error.message, "error"); }
}

function exportSecurityEvents() {
  const payload = {
    product: "LUMA CASTLE",
    exported_at: new Date().toISOString(),
    note: "Client identifiers are redacted keyed hashes; this export is operational telemetry, not a complete WAF forensic log.",
    events: state.securityEvents || []
  };
  const url = URL.createObjectURL(new Blob([JSON.stringify(payload, null, 2)], {type:"application/json"}));
  const a = document.createElement("a");
  a.href = url;
  a.download = `luma-castle-security-${new Date().toISOString().slice(0,10)}.json`;
  a.click();
  URL.revokeObjectURL(url);
  toast("Redacted security event export downloaded.");
}

async function loadAccount() {
  try {
    state.account = await api("/auth/me");
    const name = state.account.display_name || "Workspace owner";
    $("#accountDisplayName").textContent = name;
    $("#accountEmail").textContent = state.account.email || "Legacy workspace-password access";
    $("#termsAcceptedStatus").textContent = state.account.terms_accepted_at
      ? `Accepted ${state.account.terms_version || "current terms"} · ${new Date(state.account.terms_accepted_at).toLocaleDateString()}`
      : "Terms acceptance was not recorded for this legacy password session.";
    const profileName = $("#settingsTop strong");
    if (profileName) profileName.textContent = name;
    const profileSmall = $("#settingsTop small");
    if (profileSmall) profileSmall.textContent = state.account.email ? state.account.email.toUpperCase() : "OWNER ACCESS";
  } catch (error) {
    state.account = null;
    if (error.message && !error.message.includes("Sign in")) toast(error.message, "error");
  }
}

async function openTermsModal() {
  try {
    const data = await api("/legal/terms");
    const sections = (data.sections || []).map(section => `<section class="legal-section"><h3>${escapeHTML(section.heading)}</h3><p>${escapeHTML(section.body)}</p></section>`).join("");
    openModal(`${data.title} · ${data.version}`, `<div class="legal-copy"><p class="form-note">Version ${escapeHTML(data.version)} · Applies to this private owner deployment.</p>${sections}</div>`, '<button class="btn btn-primary" id="legalClose">Close</button>');
    $("#legalClose").onclick = closeModal;
  } catch (error) { toast(error.message, "error"); }
}

async function loadWorkspaceSettings() {
  try {
    const data = await api("/settings");
    state.workspacePrefs = data.settings || {};
    const prefs = state.workspacePrefs;
    state.automaticFallback = prefs.automatic_fallback !== false;
    state.temperature = Number(prefs.temperature ?? state.temperature);
    state.maxTokens = Number(prefs.max_new_tokens ?? state.maxTokens);
    localStorage.setItem("luma.automaticFallback", String(state.automaticFallback));
    localStorage.setItem("luma.temperature", String(state.temperature));
    localStorage.setItem("luma.maxTokens", String(state.maxTokens));
    if ($("#settingsFallback")) $("#settingsFallback").checked = state.automaticFallback;
    if ($("#settingsConfirmDelete")) $("#settingsConfirmDelete").checked = prefs.confirm_destructive_actions !== false;
    if ($("#settingsTelemetry")) $("#settingsTelemetry").checked = prefs.show_telemetry !== false;
    if ($("#settingsMemoryContext")) $("#settingsMemoryContext").checked = prefs.include_memory_context === true;
    if ($("#settingsReduceMotion")) $("#settingsReduceMotion").checked = prefs.reduced_motion === true;
    setupSettings();
  } catch (error) {
    // Local settings remain a usable fallback when the API is temporarily unavailable.
  }
}

async function saveWorkspaceSettings() {
  const values = {
    automatic_fallback: $("#settingsFallback").checked,
    confirm_destructive_actions: $("#settingsConfirmDelete").checked,
    show_telemetry: $("#settingsTelemetry").checked,
    include_memory_context: $("#settingsMemoryContext").checked,
    reduced_motion: $("#settingsReduceMotion").checked,
    temperature: state.temperature,
    max_new_tokens: state.maxTokens,
  };
  try {
    const result = await api("/settings", { method: "PATCH", body: { values } });
    state.workspacePrefs = result.settings || values;
    state.automaticFallback = values.automatic_fallback;
    localStorage.setItem("luma.automaticFallback", String(state.automaticFallback));
    document.documentElement.classList.toggle("reduce-motion", values.reduced_motion);
    toast("Workspace preferences saved to persistent storage.");
  } catch (error) { toast(error.message, "error"); }
}

async function loadMemory(query = "") {
  try {
    const data = await api(`/notes?q=${encodeURIComponent(query)}`);
    state.notes = data.notes || [];
    renderMemory();
  } catch (error) { toast(error.message, "error"); }
}

function renderMemory() {
  const root = $("#notesGrid");
  if (!root) return;
  if (!state.notes.length) {
    root.innerHTML = '<div class="empty-state">No memory notes yet. Create a note to preserve decisions, setup details or project context.</div>';
  } else {
    root.innerHTML = state.notes.map(note => `<article class="note-card"><div class="note-card-head"><span class="mini-badge">MEMORY NOTE</span><small>${escapeHTML(note.updated_at ? new Date(note.updated_at).toLocaleDateString() : "JUST NOW")}</small></div><h3>${escapeHTML(note.title)}</h3><p>${escapeHTML(note.content.slice(0,420))}${note.content.length > 420 ? "…" : ""}</p><div class="note-actions"><button class="text-btn" data-edit-note="${escapeHTML(note.id)}">EDIT ↗</button><button class="text-btn" data-delete-note="${escapeHTML(note.id)}">DELETE</button></div></article>`).join("");
  }
  const sessions = $("#memorySessions");
  if (sessions) {
    const recent = [...state.chats].sort((a,b)=>Number(Boolean(b.pinned))-Number(Boolean(a.pinned)) || String(b.updated_at||"").localeCompare(String(a.updated_at||""))).slice(0,30);
    sessions.innerHTML = recent.length ? recent.map(chat => `<button class="memory-session-row" data-open-memory-chat="${escapeHTML(chat.id)}"><span>${chat.pinned ? "◆" : "◈"}</span><span><strong>${escapeHTML(chat.title || "Untitled session")}</strong><small>${Number(chat.message_count||0)} MESSAGES · ${escapeHTML(chat.model_id || "NO MODEL")}</small></span><b>↗</b></button>`).join("") : '<div class="empty-state">Saved conversations will appear here.</div>';
  }
  $$('[data-edit-note]').forEach(button => button.onclick = () => noteEditor(state.notes.find(note => note.id === button.dataset.editNote)));
  $$('[data-delete-note]').forEach(button => button.onclick = async () => {
    const note = state.notes.find(item => item.id === button.dataset.deleteNote);
    if (!note || !confirm(`Delete memory note “${note.title}”?`)) return;
    try { await api(`/notes/${note.id}`, {method:"DELETE"}); await loadMemory($("#notesSearch").value.trim()); toast("Memory note deleted."); }
    catch (error) { toast(error.message,"error"); }
  });
  $$('[data-open-memory-chat]').forEach(button => button.onclick = async () => { await openChat(button.dataset.openMemoryChat); setView("chat"); });
}

function noteEditor(note = null) {
  openModal(note ? "Edit memory note" : "Create memory note", `<div class="form-field"><label>NOTE TITLE</label><input id="memoryNoteTitle" maxlength="180" value="${escapeHTML(note?.title || "")}" placeholder="Decision, setup note or project context" /></div><div class="form-field"><label>NOTE CONTENT</label><textarea id="memoryNoteContent" maxlength="20000" rows="9" placeholder="Capture the details you want LUMA to retain in this workspace…">${escapeHTML(note?.content || "")}</textarea></div><div class="form-note">Notes are stored in the workspace database and included in workspace exports. They are not automatically inserted into model prompts.</div>`, '<button class="btn btn-secondary" id="noteCancel">Cancel</button><button class="btn btn-primary" id="noteSave">Save note</button>');
  $("#noteCancel").onclick = closeModal;
  $("#noteSave").onclick = async () => {
    const title = $("#memoryNoteTitle").value.trim();
    const content = $("#memoryNoteContent").value.trim();
    if (!title || !content) return toast("Enter both a title and note content.", "error");
    try {
      await api(note ? `/notes/${note.id}` : "/notes", {method:note?"PATCH":"POST", body:{title,content}});
      closeModal(); await loadMemory($("#notesSearch").value.trim()); toast(note ? "Memory note updated." : "Memory note saved.");
    } catch (error) { toast(error.message, "error"); }
  };
}

async function loadTasks(query = "") {
  try {
    const data = await api(`/tasks?q=${encodeURIComponent(query)}`);
    state.tasks = data.tasks || [];
    renderTasks();
  } catch (error) { toast(error.message, "error"); }
}

function renderTasks() {
  const root = $("#taskBoard");
  if (!root) return;
  const priorityFilter = $("#tasksPriority")?.value || "";
  const tasks = state.tasks.filter(task => !priorityFilter || task.priority === priorityFilter);
  const now = Date.now();
  const open = state.tasks.filter(task => task.status !== "done");
  const urgent = open.filter(task => ["critical", "high"].includes(task.priority));
  const overdue = open.filter(task => task.due_at && new Date(task.due_at).getTime() < now);
  const done = state.tasks.filter(task => task.status === "done");
  const overview = $("#taskOverview");
  if (overview) overview.innerHTML = [
    ["OPEN TASKS", open.length, "Work awaiting completion"],
    ["CRITICAL / HIGH", urgent.length, "Priority items"],
    ["COMPLETED", done.length, "Closed work items"],
    ["OVERDUE", overdue.length, "Due date has passed"],
  ].map(([label, count, detail]) => `<div class="overview-cell"><span>${label}</span><strong>${count}</strong><small>${detail}</small></div>`).join("");
  $("#taskCount").textContent = `${tasks.length} TASK${tasks.length === 1 ? "" : "S"}`;
  const columns = [
    ["backlog", "Backlog", "COLLECTED WORK"],
    ["in_progress", "In progress", "ACTIVE EXECUTION"],
    ["blocked", "Blocked", "NEEDS ATTENTION"],
    ["done", "Completed", "CLOSED WORK"],
  ];
  if (!tasks.length) {
    root.innerHTML = '<div class="empty-state task-empty">No tasks match this view. Create a task to start a focused execution queue.</div>';
    return;
  }
  root.innerHTML = columns.map(([status, title, caption]) => {
    const items = tasks.filter(task => task.status === status);
    return `<section class="task-column task-${status}"><header class="task-column-head"><div><span>${caption}</span><h2>${title}</h2></div><b>${items.length.toString().padStart(2, "0")}</b></header><div class="task-column-body">${items.length ? items.map(task => {
      const due = task.due_at ? new Date(task.due_at) : null;
      const isOverdue = due && due.getTime() < now && task.status !== "done";
      const dueLabel = due && !Number.isNaN(due.getTime()) ? due.toLocaleDateString(undefined, {month:"short",day:"numeric"}) : "NO DUE DATE";
      return `<article class="task-card" data-task-card="${escapeHTML(task.id)}"><div class="task-card-head"><span class="task-priority ${escapeHTML(task.priority)}">${escapeHTML(task.priority.toUpperCase())}</span><button class="task-menu" type="button" data-task-edit="${escapeHTML(task.id)}" aria-label="Edit task">···</button></div><h3>${escapeHTML(task.title)}</h3><p>${escapeHTML(task.description || "No description provided.")}</p><div class="task-card-foot"><span class="task-due ${isOverdue ? "overdue" : ""}">${isOverdue ? "OVERDUE · " : "DUE · "}${escapeHTML(dueLabel)}</span><select class="task-status-select" data-task-status="${escapeHTML(task.id)}" aria-label="Change task status"><option value="backlog" ${status === "backlog" ? "selected" : ""}>Backlog</option><option value="in_progress" ${status === "in_progress" ? "selected" : ""}>In progress</option><option value="blocked" ${status === "blocked" ? "selected" : ""}>Blocked</option><option value="done" ${status === "done" ? "selected" : ""}>Done</option></select></div><div class="task-card-actions"><button class="text-btn" type="button" data-task-edit="${escapeHTML(task.id)}">EDIT</button><button class="text-btn danger-text" type="button" data-task-delete="${escapeHTML(task.id)}">DELETE</button></div></article>`;
    }).join("") : '<div class="task-column-empty">No items in this lane.</div>'}</div></section>`;
  }).join("");
  $$('[data-task-edit]', root).forEach(button => button.onclick = () => {
    const task = state.tasks.find(item => item.id === button.dataset.taskEdit);
    if (task) taskEditor(task);
  });
  $$('[data-task-delete]', root).forEach(button => button.onclick = async () => {
    const task = state.tasks.find(item => item.id === button.dataset.taskDelete);
    if (!task || !confirm(`Delete task “${task.title}”?`)) return;
    try { await api(`/tasks/${task.id}`, {method:"DELETE"}); await loadTasks($("#tasksSearch").value.trim()); toast("Task deleted."); }
    catch (error) { toast(error.message, "error"); }
  });
  $$('[data-task-status]', root).forEach(select => select.onchange = async () => {
    try { await api(`/tasks/${select.dataset.taskStatus}`, {method:"PATCH", body:{status:select.value}}); await loadTasks($("#tasksSearch").value.trim()); toast("Task status updated."); }
    catch (error) { toast(error.message, "error"); }
  });
}

function localDateTimeValue(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

function taskEditor(task = null) {
  openModal(task ? "Edit execution task" : "Create execution task", `<div class="form-field"><label>TASK TITLE</label><input id="taskTitle" class="input" maxlength="180" value="${escapeHTML(task?.title || "")}" placeholder="e.g. Verify model failover behavior" /></div><div class="form-field"><label>DESCRIPTION / ACCEPTANCE CRITERIA</label><textarea id="taskDescription" class="input" rows="5" maxlength="5000" placeholder="Describe the intended outcome and how to verify completion…">${escapeHTML(task?.description || "")}</textarea></div><div class="task-editor-grid"><div class="form-field"><label>PRIORITY</label><select id="taskPriorityEdit" class="select"><option value="low">Low</option><option value="normal">Normal</option><option value="high">High</option><option value="critical">Critical</option></select></div><div class="form-field"><label>STATUS</label><select id="taskStatusEdit" class="select"><option value="backlog">Backlog</option><option value="in_progress">In progress</option><option value="blocked">Blocked</option><option value="done">Completed</option></select></div></div><div class="form-field"><label>DUE DATE · OPTIONAL</label><input id="taskDue" class="input" type="datetime-local" value="${escapeHTML(localDateTimeValue(task?.due_at))}" /></div><div class="form-note">Tasks are saved to the workspace database and included in workspace exports. No external action is triggered by saving.</div>`, '<button class="btn btn-secondary" id="taskCancel">Cancel</button><button class="btn btn-primary" id="taskSave">Save task</button>');
  $("#taskPriorityEdit").value = task?.priority || "normal";
  $("#taskStatusEdit").value = task?.status || "backlog";
  $("#taskCancel").onclick = closeModal;
  $("#taskSave").onclick = async () => {
    const title = $("#taskTitle").value.trim();
    if (!title) return toast("Enter a task title.", "error");
    const due = $("#taskDue").value ? new Date($("#taskDue").value).toISOString() : null;
    const body = {title, description:$("#taskDescription").value.trim(), priority:$("#taskPriorityEdit").value, status:$("#taskStatusEdit").value, due_at:due};
    try {
      await api(task ? `/tasks/${task.id}` : "/tasks", {method:task ? "PATCH" : "POST", body});
      closeModal(); await loadTasks($("#tasksSearch").value.trim()); toast(task ? "Task updated." : "Task created.");
    } catch (error) { toast(error.message, "error"); }
  };
}

async function loadReports() {
  try {
    const window = $("#analyticsWindow")?.value || "7d";
    const [analytics, audit] = await Promise.all([api(`/analytics?window=${encodeURIComponent(window)}`), api("/audit?limit=250")]);
    state.analytics = analytics; state.audit = audit.events || [];
    renderReports();
  } catch (error) { toast(error.message, "error"); }
}

function renderReports() {
  const data = state.analytics || {};
  const metrics = [
    ["INFERENCE CALLS", data.inference_calls ?? 0, `${data.window || "all time"} · ${data.successful_calls ?? 0} successful · ${data.failed_calls ?? 0} failed`],
    ["SUCCESS RATE", data.success_rate == null ? "—" : `${data.success_rate}%`, "Completed requests / total"],
    ["AVERAGE LATENCY", data.average_latency_ms == null ? "—" : `${(data.average_latency_ms/1000).toFixed(2)}s`, "Successful requests only"],
    ["ESTIMATED TOKENS", Number(data.estimated_tokens || 0).toLocaleString(), `Approximate · ${Number(data.messages ?? 0).toLocaleString()} messages stored`],
  ];
  $("#reportMetrics").innerHTML = metrics.map(([label,value,detail]) => `<div class="report-metric"><small>${label}</small><strong>${escapeHTML(value)}</strong><span>${escapeHTML(detail)}</span></div>`).join("");
  const models = data.models || [];
  $("#modelPerformance").innerHTML = models.length ? models.map(model => {
    const ratio = model.calls ? Math.round(model.success/model.calls*100) : 0;
    return `<div class="performance-row"><div><strong>${escapeHTML(model.name)}</strong><small>${model.calls} calls · ${model.failures} failures</small></div><div class="performance-meter"><i style="width:${ratio}%"></i></div><b>${model.calls ? ratio+"%" : "NO DATA"}</b><small>${model.average_latency_ms == null ? "—" : (model.average_latency_ms/1000).toFixed(2)+"s avg"}</small></div>`;
  }).join("") : '<div class="empty-state">Inference metrics will appear after the first real cloud model response.</div>';
  const auditQuery = $("#auditSearch")?.value.trim().toLowerCase() || "";
  const auditOutcome = $("#auditOutcome")?.value || "";
  const audit = (state.audit || []).filter(event => {
    const haystack = `${event.summary} ${event.event_type} ${event.actor}`.toLowerCase();
    return (!auditQuery || haystack.includes(auditQuery)) && (!auditOutcome || event.outcome === auditOutcome);
  });
  $("#auditList").innerHTML = audit.length ? audit.map(event => `<div class="audit-row"><span class="audit-mark ${event.outcome === "success" ? "ok" : "warn"}">${event.outcome === "success" ? "✓" : "!"}</span><div><strong>${escapeHTML(event.summary)}</strong><small>${escapeHTML(event.event_type)} · ${escapeHTML(event.actor)}</small></div><time>${escapeHTML(dateLabel(event.created_at))}</time></div>`).join("") : '<div class="empty-state">No events match these filters.</div>';
}

async function exportAudit() {
  try {
    const payload = {exported_at:new Date().toISOString(), app:"LUMA CASTLE", events:state.audit||[], analytics:state.analytics||{}};
    const url = URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:"application/json"}));
    const a=document.createElement("a"); a.href=url; a.download=`luma-castle-audit-${new Date().toISOString().slice(0,10)}.json`; a.click(); URL.revokeObjectURL(url);
    toast("Audit report exported.");
  } catch (error) { toast(error.message,"error"); }
}

async function openAuditModal() {
  try {
    const data = await api("/audit?limit=150");
    const body = (data.events||[]).map(event => `<div class="audit-row"><span class="audit-mark ${event.outcome === "success" ? "ok" : "warn"}">${event.outcome === "success" ? "✓" : "!"}</span><div><strong>${escapeHTML(event.summary)}</strong><small>${escapeHTML(event.event_type)} · ${escapeHTML(event.actor)}</small></div><time>${escapeHTML(event.created_at ? new Date(event.created_at).toLocaleString() : "")}</time></div>`).join("") || '<div class="empty-state">No audit events recorded.</div>';
    openModal("Security audit trail", body, '<button class="btn btn-secondary" id="auditClose">Close</button>');
    $("#auditClose").onclick=closeModal;
  } catch (error) { toast(error.message,"error"); }
}

async function checkHealth() {
  try {
    const [health, system] = await Promise.all([api("/health"), api("/system")]);
    state.health = health;
    state.system = system;
    const dbName = system.database || "Unknown";
    const isPostgres = String(dbName).toLowerCase().includes("postgres");
    $("#backendStatus").textContent = `API responding normally · ${health.version || "running"}.`;
    $("#databaseStatus").textContent = isPostgres ? "PostgreSQL connection ready." : "SQLite connection ready; use PostgreSQL for durable cloud storage.";
    $("#databaseLabel").textContent = isPostgres ? "POSTGRES" : "SQLITE";
    $("#storageEngineBadge").textContent = dbName.toUpperCase();
    $("#storageDescription").textContent = isPostgres ? "PostgreSQL database connected. Data is stored outside the web service filesystem." : "SQLite is suitable for local testing. Use PostgreSQL for persistent hosted history.";
  } catch (error) {
    state.health = { status: "error" };
    state.system = null;
    $("#backendStatus").textContent = error.message;
    $("#databaseStatus").textContent = "Storage diagnostics unavailable.";
    $("#databaseLabel").textContent = "UNKNOWN";
  }
  updateDashboard();
}

async function loadModels() {
  const data = await api("/models");
  state.models = data.models || [];
  const select = $("#modelSelect");
  const selected = select.value || localStorage.getItem("luma.model") || "";
  select.innerHTML = "";
  const enabled = state.models.filter(model => model.enabled);
  if (!enabled.length) {
    select.innerHTML = '<option value="">Add a model to begin</option>';
  } else {
    enabled.forEach(model => {
      const option = document.createElement("option");
      option.value = model.id;
      option.textContent = model.name;
      select.appendChild(option);
    });
    select.value = enabled.some(m => m.id === selected) ? selected : enabled[0].id;
    localStorage.setItem("luma.model", select.value);
  }
  $("#modelCount").textContent = String(enabled.length);
  $("#connectedMetric").textContent = String(enabled.length);
  $("#modelSetupNotice").classList.toggle("hidden", enabled.length > 0);
  $("#providerStatus").textContent = enabled.length ? `${enabled.length} enabled endpoint(s) configured.` : "No inference endpoint connected.";
  $("#providerLabel").textContent = enabled.length ? "REGISTERED" : "PENDING";
  renderModels();
  updateDashboard();
}

async function loadModelHealth() {
  try {
    const data = await api("/models/health");
    state.modelHealth = Object.fromEntries((data.health || []).map(item => [item.model_id, item]));
    renderAgents();
    renderModels();
  } catch { state.modelHealth = {}; }
}

async function loadPrompts(query = "", category = "") {
  try {
    const params = new URLSearchParams();
    if (query) params.set("q", query);
    if (category) params.set("category", category);
    const data = await api(`/prompts${params.size ? `?${params}` : ""}`);
    state.prompts = data.prompts || [];
    renderPrompts();
  } catch (error) { toast(error.message, "error"); }
}

function renderPrompts() {
  const root = $("#promptsGrid");
  if (!root) return;
  const list = state.prompts || [];
  $("#playbookCount").textContent = `${list.length} PLAYBOOK${list.length === 1 ? "" : "S"}`;
  if (!list.length) { root.innerHTML = '<div class="empty-state">No playbooks match your search. Create one manually or ask a model to draft one.</div>'; return; }
  root.innerHTML = list.map((item, index) => `<article class="playbook-card"><div class="playbook-card-head"><span class="playbook-index">${String(index + 1).padStart(2, "0")}</span><span class="mini-badge">${escapeHTML(item.category || "general").toUpperCase()}</span></div><h3>${escapeHTML(item.title)}</h3><p>${escapeHTML(item.description || "Reusable prompt workflow.")}</p><div class="playbook-preview">${escapeHTML(item.prompt.slice(0, 360))}${item.prompt.length > 360 ? "…" : ""}</div><div class="playbook-actions"><span class="form-note">${escapeHTML(item.source || "manual")}</span><button class="text-btn" data-edit-prompt="${escapeHTML(item.id)}">EDIT</button><button class="text-btn" data-use-prompt="${escapeHTML(item.id)}">USE ↗</button>${item.source === "built-in" ? "" : `<button class="text-btn danger-text" data-delete-prompt="${escapeHTML(item.id)}">DELETE</button>`}</div></article>`).join("");
  $$('[data-edit-prompt]', root).forEach(button => button.onclick = () => promptEditor(state.prompts.find(item => item.id === button.dataset.editPrompt)));
  $$('[data-use-prompt]', root).forEach(button => button.onclick = () => usePlaybook(button.dataset.usePrompt));
  $$('[data-delete-prompt]', root).forEach(button => button.onclick = async () => {
    const item = state.prompts.find(entry => entry.id === button.dataset.deletePrompt);
    if (!item || !confirm(`Delete playbook “${item.title}”?`)) return;
    try { await api(`/prompts/${item.id}`, {method:"DELETE"}); await loadPrompts($("#promptsSearch").value.trim(), $("#promptsCategory").value); toast("Playbook deleted."); }
    catch (error) { toast(error.message, "error"); }
  });
}

function promptEditor(item = null, draft = false) {
  openModal(item ? "Edit playbook" : draft ? "Review AI playbook draft" : "Create playbook", `<div class="form-field"><label>PLAYBOOK TITLE</label><input id="promptTitle" maxlength="140" value="${escapeHTML(item?.title || "")}" placeholder="e.g. Production incident triage" /></div><div class="form-field"><label>DESCRIPTION</label><input id="promptDescription" maxlength="300" value="${escapeHTML(item?.description || "")}" placeholder="When to use this playbook" /></div><div class="form-field"><label>CATEGORY</label><select id="promptCategory" class="select"><option value="general">General</option><option value="operations">Operations</option><option value="engineering">Engineering</option><option value="research">Research</option><option value="writing">Writing</option></select></div><div class="form-field"><label>PROMPT INSTRUCTIONS</label><textarea id="promptBody" class="code-area" maxlength="16000" rows="10" placeholder="Write clear, reusable instructions…">${escapeHTML(item?.prompt || "")}</textarea></div><div class="form-note">Playbooks are reusable prompt text. They are never executed as code or granted external permissions.</div>`, '<button class="btn btn-secondary" id="promptCancel">Cancel</button><button class="btn btn-primary" id="promptSave">Save playbook</button>');
  $("#promptCategory").value = item?.category || "general";
  $("#promptCancel").onclick = closeModal;
  $("#promptSave").onclick = async () => {
    const payload = {title:$("#promptTitle").value.trim(),description:$("#promptDescription").value.trim(),category:$("#promptCategory").value,prompt:$("#promptBody").value.trim(),source:draft?"ai-generated":item?.source||"manual"};
    if (!payload.title || !payload.prompt) return toast("A playbook title and prompt are required.", "error");
    try { await api(item ? `/prompts/${item.id}` : "/prompts", {method:item?"PATCH":"POST",body:payload}); closeModal(); await loadPrompts($("#promptsSearch").value.trim(), $("#promptsCategory").value); toast("Playbook saved."); }
    catch (error) { toast(error.message,"error"); }
  };
}

function usePlaybook(id) {
  const item = state.prompts.find(entry => entry.id === id);
  if (!item) return;
  newChat();
  $("#messageInput").value = item.prompt;
  autoResizeComposer();
  setView("chat");
  $("#messageInput").focus();
  toast(`Playbook loaded: ${item.title}. Review the prompt, then send it.`);
}

async function generatePromptPlaybook() {
  if (!$("#modelSelect").value) { toast("Connect a model before generating a playbook.","error"); setView("models"); return; }
  openModal("Draft a playbook with AI", '<div class="form-field"><label>WHAT SHOULD THIS PLAYBOOK HELP WITH?</label><textarea id="promptPurpose" rows="5" placeholder="Example: A Roblox Studio debugging workflow that checks client/server boundaries, replication, performance and safe testing steps."></textarea></div><div class="form-note">The model creates a reviewable text template only. It cannot run commands or perform actions by itself.</div>', '<button class="btn btn-secondary" id="promptGenCancel">Cancel</button><button class="btn btn-primary" id="promptGenStart">Generate draft ↗</button>');
  $("#promptGenCancel").onclick = closeModal;
  $("#promptGenStart").onclick = async () => {
    const purpose = $("#promptPurpose").value.trim();
    if (purpose.length < 5) return toast("Describe the playbook first.","error");
    const button = $("#promptGenStart"); button.disabled = true; button.textContent = "Generating…";
    try { const data = await api("/prompts/generate",{method:"POST",body:{purpose,model_id:$("#modelSelect").value}}); closeModal(); promptEditor(data.draft,true); }
    catch (error) { toast(error.message,"error"); button.disabled=false; button.textContent="Generate draft ↗"; }
  };
}

async function loadSkills() {
  const data = await api("/skills");
  state.skills = data.skills || [];
  if (!state.skillSelectionInitialized) {
    let savedSelection = null;
    try { savedSelection = JSON.parse(localStorage.getItem("luma.activeSkills") || "null"); } catch { savedSelection = null; }
    state.activeSkillIds = Array.isArray(savedSelection)
      ? savedSelection.filter(id => state.skills.some(skill => skill.id === id && skill.enabled))
      : state.skills.filter(skill => skill.enabled).map(skill => skill.id);
    state.skillSelectionInitialized = true;
  } else {
    state.activeSkillIds = state.activeSkillIds.filter(id => state.skills.some(skill => skill.id === id && skill.enabled));
  }
  localStorage.setItem("luma.activeSkills", JSON.stringify(state.activeSkillIds));
  $("#skillCount").textContent = String(state.skills.length);
  renderSkills();
  renderActiveSkills();
  updateDashboard();
}

async function loadPlugins() {
  const data = await api("/plugins");
  state.plugins = data.plugins || [];
  $("#pluginCount").textContent = String(state.plugins.length);
  renderPlugins();
  updateDashboard();
}

async function loadChats(query = "") {
  const data = await api(`/chats${query ? `?q=${encodeURIComponent(query)}` : ""}`);
  state.chats = data.chats || [];
  renderHistory();
  updateDashboard();
}

function renderHistory() {
  const root = $("#historyList");
  if (!state.chats.length) {
    root.innerHTML = '<div class="side-empty">No saved conversations yet.<br>Start a new session to begin.</div>';
    return;
  }
  root.innerHTML = "";
  for (const chat of state.chats) {
    const row = document.createElement("div");
    row.className = `history-item ${chat.id === state.activeChatId ? "active" : ""}`;
    row.innerHTML = `<span class="pin-mark">${chat.pinned ? "◆" : "◦"}</span><span class="history-name" title="${escapeHTML(chat.title)}">${escapeHTML(chat.title || "Untitled")}</span><button class="delete-history" title="Rename or delete">···</button>`;
    row.addEventListener("click", event => {
      if (event.target.closest(".delete-history")) {
        showChatActions(chat);
      } else {
        openChat(chat.id);
      }
    });
    root.appendChild(row);
  }
}

function showChatActions(chat) {
  openModal("Conversation options", `<div class="form-note">${escapeHTML(chat.title)}</div><button class="btn btn-secondary full" id="renameChatAction">Rename conversation</button><button class="btn btn-secondary full" id="pinChatAction">${chat.pinned ? "Unpin" : "Pin"} conversation</button><button class="btn btn-secondary full" id="exportChatAction">Export conversation as Markdown</button><button class="btn btn-danger full" id="deleteChatAction">Delete conversation</button>`);
  $("#renameChatAction").onclick = async () => {
    const title = await promptModal("Rename conversation", "Conversation name", chat.title);
    if (title?.trim()) {
      await api(`/chats/${chat.id}`, { method: "PATCH", body: { title: title.trim(), pinned: chat.pinned } });
      await loadChats(); closeModal(); toast("Conversation renamed.");
    }
  };
  $("#pinChatAction").onclick = async () => {
    await api(`/chats/${chat.id}`, { method: "PATCH", body: { title: chat.title, pinned: !chat.pinned } });
    await loadChats(); closeModal(); toast(chat.pinned ? "Conversation unpinned." : "Conversation pinned.");
  };
  $("#exportChatAction").onclick = async () => {
    try { const markdown = await api(`/chats/${chat.id}/export`); const url = URL.createObjectURL(new Blob([markdown],{type:"text/markdown"})); const a=document.createElement("a"); a.href=url; a.download=`luma-${chat.id.slice(0,8)}.md`; a.click(); URL.revokeObjectURL(url); toast("Conversation exported as Markdown."); closeModal(); }
    catch (error) { toast(error.message,"error"); }
  };
  $("#deleteChatAction").onclick = async () => {
    if (!confirm("Delete this conversation and all its messages?")) return;
    await api(`/chats/${chat.id}`, { method: "DELETE" });
    if (state.activeChatId === chat.id) newChat();
    await loadChats(); closeModal(); toast("Conversation deleted.");
  };
}

function renderMessages(messages) {
  state.activeMessages = messages || [];
  const list = $("#messageList");
  list.innerHTML = "";
  for (const message of state.activeMessages) {
    const row = document.createElement("article");
    row.className = `message-row ${message.role === "user" ? "user" : "assistant"}`;
    const label = message.role === "user" ? "YOU" : "LUMA";
    row.innerHTML = `<div class="message-avatar">${message.role === "user" ? "◉" : "O"}</div><div class="message-content"><div class="message-meta">${label}<time>${dateLabel(message.created_at)}</time></div><div class="message-text">${formatMessage(message.content)}</div><div class="message-actions"><button class="copy-message">Copy response</button></div></div>`;
    row.querySelector(".copy-message").onclick = async () => {
      try { await navigator.clipboard.writeText(message.content); toast("Message copied."); }
      catch { toast("Clipboard access is unavailable in this browser.", "error"); }
    };
    list.appendChild(row);
  }
  list.classList.toggle("hidden", !state.activeMessages.length);
  $("#welcomeState").classList.toggle("hidden", state.activeMessages.length > 0);
  list.scrollTop = list.scrollHeight;
  $("#composerSessionTitle").textContent = state.activeChatId ? "Active conversation" : "Start a new operation";
}

function updateWelcome() {
  const model = state.models.find(m => m.id === $("#modelSelect").value);
  const chat = state.chats.find(c => c.id === state.activeChatId);
  $("#chatSubtitle").textContent = model ? `${model.name} · Routed to ${model.space_id}.` : "Your cloud models, skills and memory — connected in one operational view.";
  $("#chatTitle").textContent = state.activeChatId ? (chat?.title || "Active operation") : "What changed in your workspace since we last spoke?";
  $("#heroSessionLabel").textContent = state.activeChatId ? "ACTIVE" : "NEW";
  $("#heroModelLabel").textContent = model ? model.name.toUpperCase() : "NOT CONFIGURED";
  $("#composerSessionTitle").textContent = state.activeChatId ? (chat?.title || "Active operation") : "Start a new operation";
  $("#composerModelStatus").textContent = model ? `ROUTED · ${model.id.toUpperCase()}` : "AWAITING MODEL CONFIGURATION";
}

async function openChat(chatId) {
  const data = await api(`/chats/${chatId}`);
  state.activeChatId = chatId;
  localStorage.setItem("luma.activeChat", chatId);
  if (data.chat.model_id && state.models.some(m => m.id === data.chat.model_id)) {
    $("#modelSelect").value = data.chat.model_id;
    localStorage.setItem("luma.model", data.chat.model_id);
  }
  renderMessages(data.chat.messages || []);
  updateWelcome();
  renderHistory();
  setView("chat");
}

async function newChat() {
  state.activeChatId = null;
  localStorage.removeItem("luma.activeChat");
  renderMessages([]);
  $("#chatTitle").textContent = "A clearer mind starts here.";
  updateWelcome();
  renderHistory();
  $("#messageInput").focus();
  setView("chat");
}

async function sendMessage(text) {
  const message = (text ?? $("#messageInput").value).trim();
  const modelId = $("#modelSelect").value;
  if (!message || state.busy) return;
  if (!modelId) { toast("Add a cloud model endpoint first.", "error"); setView("models"); return; }
  state.busy = true;
  $("#sendBtn").disabled = true;
  $("#messageInput").value = "";
  autoResizeComposer();
  $("#welcomeState").classList.add("hidden");
  $("#messageList").classList.remove("hidden");
  const optimistic = [...state.activeMessages, { role: "user", content: message, created_at: new Date().toISOString() }];
  renderMessages(optimistic);
  $("#thinkingIndicator").classList.remove("hidden");
  $("#connectionText").textContent = "INFERENCE REQUEST";
  try {
    const data = await api("/chat", { method: "POST", body: {
      conversation_id: state.activeChatId,
      message,
      model_id: modelId,
      skill_ids: state.activeSkillIds,
      temperature: state.temperature,
      max_new_tokens: state.maxTokens,
      automatic_fallback: state.automaticFallback,
    }});
    state.activeChatId = data.conversation.id;
    localStorage.setItem("luma.activeChat", state.activeChatId);
    renderMessages(data.conversation.messages || []);
    await loadChats();
    updateWelcome();
    $("#connectionText").textContent = "SYSTEM READY";
    $("#composerModelStatus").textContent = data.fallback_used ? `FALLBACK · ${data.model.name.toUpperCase()}` : `ROUTED · ${data.model.name.toUpperCase()}`;
    if (data.fallback_used) {
      $("#modelSelect").value = data.model.id;
      localStorage.setItem("luma.model", data.model.id);
      toast(`Primary model unavailable. Response generated by ${data.model.name}.`);
    }
    updateDashboard();
  } catch (error) {
    renderMessages(optimistic);
    toast(error.message, "error");
    $("#connectionText").textContent = "MODEL OFFLINE";
  } finally {
    state.busy = false;
    $("#sendBtn").disabled = false;
    $("#thinkingIndicator").classList.add("hidden");
  }
}

function renderActiveSkills() {
  const root = $("#activeSkills");
  const selected = state.skills.filter(s => s.enabled && state.activeSkillIds.includes(s.id));
  root.innerHTML = selected.map(skill => `<span class="skill-chip">⌘ ${escapeHTML(skill.name)}</span>`).join("");
}

function renderSkills() {
  const root = $("#skillsGrid");
  if (!state.skills.length) {
    root.innerHTML = '<div class="empty-state">No skills yet. Create one manually or ask your selected model to draft one.</div>';
    return;
  }
  root.innerHTML = state.skills.map(skill => `<article class="entity-card"><div class="entity-card-top"><div class="entity-icon">⌘</div><span class="mini-badge ${skill.enabled ? "" : "off"}">${skill.enabled ? "ENABLED" : "DISABLED"}</span></div><h3>${escapeHTML(skill.name)}</h3><p>${escapeHTML(skill.description || skill.content.slice(0,120))}</p><div class="entity-card-foot"><span class="form-note">${escapeHTML(skill.source)} · ${(skill.content || "").length} chars</span><div class="card-actions"><button class="text-btn" data-edit-skill="${escapeHTML(skill.id)}">Edit</button><button class="text-btn" data-delete-skill="${escapeHTML(skill.id)}">Delete</button><button class="toggle ${skill.enabled ? "on" : ""}" data-toggle-skill="${escapeHTML(skill.id)}" aria-label="Toggle skill"></button></div></div></article>`).join("");
  $$('[data-toggle-skill]', root).forEach(btn => btn.onclick = async () => {
    const skill = state.skills.find(s => s.id === btn.dataset.toggleSkill);
    await api(`/skills/${skill.id}`, { method: "PATCH", body: { enabled: !skill.enabled } });
    await loadSkills(); toast("Skill updated.");
  });
  $$('[data-edit-skill]', root).forEach(btn => btn.onclick = () => editSkill(state.skills.find(s => s.id === btn.dataset.editSkill)));
  $$('[data-delete-skill]', root).forEach(btn => btn.onclick = async () => {
    if (!confirm("Delete this skill?")) return;
    await api(`/skills/${btn.dataset.deleteSkill}`, { method: "DELETE" });
    state.activeSkillIds = state.activeSkillIds.filter(id => id !== btn.dataset.deleteSkill);
    await loadSkills(); toast("Skill deleted.");
  });
}

function renderPlugins() {
  const root = $("#pluginsGrid");
  if (!state.plugins.length) {
    root.innerHTML = '<div class="empty-state">No plugins found.</div>';
    return;
  }
  root.innerHTML = state.plugins.map(plugin => {
    const builtIn = plugin.kind === "builtin_tool";
    const statusClass = plugin.status === "draft" ? "draft" : plugin.enabled ? "" : "off";
    return `<article class="entity-card"><div class="entity-card-top"><div class="entity-icon">⬡</div><span class="mini-badge ${statusClass}">${escapeHTML(plugin.status === "draft" ? "REVIEW DRAFT" : plugin.enabled ? "ACTIVE" : "DISABLED")}</span></div><h3>${escapeHTML(plugin.name)}</h3><p>${escapeHTML(plugin.description)}</p><div class="entity-card-foot"><span class="form-note">${builtIn ? "BUILT-IN TOOL" : "CUSTOM MANIFEST"}</span><div class="card-actions">${builtIn ? `<button class="text-btn" data-run-plugin="${escapeHTML(plugin.id)}">Run</button>` : `<button class="text-btn" data-view-plugin="${escapeHTML(plugin.id)}">Inspect</button><button class="text-btn" data-delete-plugin="${escapeHTML(plugin.id)}">Delete</button>`}${builtIn ? `<button class="toggle ${plugin.enabled ? "on" : ""}" data-toggle-plugin="${escapeHTML(plugin.id)}" aria-label="Toggle plugin"></button>` : ""}</div></div></article>`;
  }).join("");
  $$('[data-toggle-plugin]', root).forEach(btn => btn.onclick = async () => {
    const plugin = state.plugins.find(p => p.id === btn.dataset.togglePlugin);
    await api(`/plugins/${plugin.id}`, { method: "PATCH", body: { enabled: !plugin.enabled } });
    await loadPlugins(); toast("Plugin status updated.");
  });
  $$('[data-run-plugin]', root).forEach(btn => btn.onclick = () => runPluginModal(btn.dataset.runPlugin));
  $$('[data-view-plugin]', root).forEach(btn => btn.onclick = () => inspectPlugin(btn.dataset.viewPlugin));
  $$('[data-delete-plugin]', root).forEach(btn => btn.onclick = async () => {
    if (!confirm("Delete this plugin draft?")) return;
    await api(`/plugins/${btn.dataset.deletePlugin}`, { method: "DELETE" });
    await loadPlugins(); toast("Plugin draft deleted.");
  });
}

function renderModels() {
  const root = $("#modelsList");
  if (!state.models.length) {
    root.innerHTML = '<div class="empty-state">No model endpoints connected.<br>Deploy the provided Hugging Face ZeroGPU Space template, then add its Space ID here.</div>';
    return;
  }
  root.innerHTML = state.models.map(model => {
    const health = state.modelHealth?.[model.id];
    const checkLabel = health ? (health.success ? `HEALTHY · ${(health.latency_ms/1000).toFixed(2)}s` : "LAST CHECK FAILED") : "NOT TESTED";
    return `<div class="model-row"><div class="model-icon">◉</div><div class="model-info"><h3>${escapeHTML(model.name)} ${model.enabled ? "" : "· Disabled"}</h3><p>${escapeHTML(model.space_id)} · ${escapeHTML(model.description || "Hugging Face Gradio Space")}</p><div class="model-id">ID: ${escapeHTML(model.id)} · ${escapeHTML(checkLabel)}</div></div><span class="entity-status ${model.enabled ? "" : "disabled"}">${model.enabled ? "REGISTERED" : "DISABLED"}</span><div class="model-actions"><button class="btn btn-secondary" data-model-test="${escapeHTML(model.id)}">Test endpoint</button><button class="toggle ${model.enabled ? "on" : ""}" data-model-toggle="${escapeHTML(model.id)}" aria-label="Toggle model"></button><button class="btn btn-danger" data-model-delete="${escapeHTML(model.id)}">Remove</button></div></div>`;
  }).join("");
  $$('[data-model-test]', root).forEach(btn => btn.onclick = async () => {
    const model = state.models.find(m => m.id === btn.dataset.modelTest);
    btn.disabled = true; btn.textContent = "Testing…";
    try {
      const result = await api(`/models/${model.id}/test`, { method: "POST", body: { include_api_details: false } });
      toast(result.endpoint?.chat_endpoint ? `${model.name}: /chat endpoint detected · ${result.latency_ms} ms.` : `${model.name}: Space responded, but /chat was not detected.`, result.endpoint?.chat_endpoint ? "success" : "error");
    } catch (error) { toast(error.message, "error"); }
    finally { await loadModelHealth(); btn.disabled = false; btn.textContent = "Test endpoint"; }
  });
  $$('[data-model-toggle]', root).forEach(btn => btn.onclick = async () => {
    const model = state.models.find(m => m.id === btn.dataset.modelToggle);
    await api(`/models/${model.id}`, { method: "PATCH", body: { enabled: !model.enabled } });
    await loadModels(); toast("Model endpoint updated.");
  });
  $$('[data-model-delete]', root).forEach(btn => btn.onclick = async () => {
    const model = state.models.find(m => m.id === btn.dataset.modelDelete);
    if (!confirm(`Remove ${model.name}?`)) return;
    await api(`/models/${model.id}`, { method: "DELETE" });
    await loadModels(); toast("Model endpoint removed.");
  });
}

function openModal(title, bodyHTML, footerHTML = "") {
  const root = $("#modalRoot");
  root.innerHTML = `<div class="modal-backdrop" id="modalBackdrop"><div class="modal" role="dialog" aria-modal="true"><div class="modal-head"><h2>${escapeHTML(title)}</h2><button class="icon-btn" id="modalClose" aria-label="Close dialog">×</button></div><div class="modal-body">${bodyHTML}</div>${footerHTML ? `<div class="modal-foot">${footerHTML}</div>` : ""}</div></div>`;
  $("#modalClose").onclick = closeModal;
  $("#modalBackdrop").addEventListener("click", event => { if (event.target.id === "modalBackdrop") closeModal(); });
}
function closeModal() {
  if (state.recoveryTurnstileWidgetId !== null && window.turnstile) {
    try { window.turnstile.remove(state.recoveryTurnstileWidgetId); } catch (_) {}
  }
  state.recoveryTurnstileWidgetId = null;
  state.recoveryTurnstileToken = "";
  $("#modalRoot").innerHTML = "";
}

function openOwnerRecovery() {
  const challenge = state.botProtection?.turnstile_enabled
    ? '<div id="recoveryChallenge" class="auth-challenge"><div id="recoveryTurnstileWidget"></div><small>Complete human verification to reset owner access</small></div>'
    : '';
  const trap = '<div class="auth-honeypot" aria-hidden="true"><label for="recoveryWebsite">Leave this field empty</label><input id="recoveryWebsite" name="website" type="text" tabindex="-1" autocomplete="off" /></div>';
  openModal("Recover owner access", `<div class="form-note">Use the OWNER_SETUP_KEY saved in your hosting environment. Recovery resets the owner password and revokes existing browser sessions.</div><div class="form-field"><label>OWNER RECOVERY KEY</label><input id="recoveryKey" class="input" type="password" autocomplete="off" /></div><div class="form-field"><label>NEW PASSWORD · 14+ CHARACTERS</label><input id="recoveryPassword" class="input" type="password" autocomplete="new-password" minlength="14" /></div><div class="form-field"><label>CONFIRM NEW PASSWORD</label><input id="recoveryPasswordConfirm" class="input" type="password" autocomplete="new-password" minlength="14" /></div>${trap}${challenge}`, '<button class="btn btn-secondary" id="recoveryCancel">Cancel</button><button class="btn btn-primary" id="recoverySubmit">Reset password</button>');
  if (state.botProtection?.turnstile_enabled && state.botProtection?.turnstile_site_key) {
    renderTurnstileWidget("#recoveryTurnstileWidget", token => { state.recoveryTurnstileToken = token; }, id => { state.recoveryTurnstileWidgetId = id; });
  }
  $("#recoveryCancel").onclick = closeModal;
  $("#recoverySubmit").onclick = async () => {
    const password = $("#recoveryPassword").value;
    if (password.length < 14) return toast("Choose a password with at least 14 characters.", "error");
    if (password !== $("#recoveryPasswordConfirm").value) return toast("Password confirmation does not match.", "error");
    const button = $("#recoverySubmit"); button.disabled = true;
    try {
      await api("/auth/recover-password", {method:"POST",body:{setup_key:$("#recoveryKey").value,new_password:password,password_confirm:$("#recoveryPasswordConfirm").value,...consumeHumanProof("recovery")}});
      closeModal(); $("#loginPassword").value = ""; toast("Password reset. Sign in with your new password.");
    } catch (error) { toast(error.message,"error"); button.disabled=false; }
  };
}

function promptModal(title, label, value = "") {
  return new Promise(resolve => {
    openModal(title, `<div class="form-field"><label>${escapeHTML(label)}</label><input id="promptModalValue" class="input" value="${escapeHTML(value)}" /></div>`, '<button class="btn btn-secondary" id="promptCancel">Cancel</button><button class="btn btn-primary" id="promptSave">Save</button>');
    $("#promptCancel").onclick = () => { closeModal(); resolve(null); };
    $("#promptSave").onclick = () => { const val = $("#promptModalValue").value; closeModal(); resolve(val); };
    $("#promptModalValue").focus();
  });
}

function skillEditor(skill = null, draft = false) {
  openModal(skill ? "Edit skill" : draft ? "Review AI skill draft" : "Create a skill", `
    <div class="form-field"><label>SKILL NAME</label><input id="skillName" maxlength="120" value="${escapeHTML(skill?.name || "")}" placeholder="e.g. Senior Python Engineer" /></div>
    <div class="form-field"><label>DESCRIPTION</label><input id="skillDescription" maxlength="300" value="${escapeHTML(skill?.description || "")}" placeholder="What this skill is designed to do" /></div>
    <div class="form-field"><label>INSTRUCTIONS / MARKDOWN</label><textarea id="skillContent" class="code-area" maxlength="12000" placeholder="Write clear reusable instructions...">${escapeHTML(skill?.content || "")}</textarea></div>
    <div class="form-note">Skills are instruction text only. They are added to the selected model's system prompt when enabled; they do not execute code.</div>
  `, '<button class="btn btn-secondary" id="skillCancel">Cancel</button><button class="btn btn-primary" id="skillSave">Save skill</button>');
  $("#skillCancel").onclick = closeModal;
  $("#skillSave").onclick = async () => {
    const payload = { name: $("#skillName").value.trim(), description: $("#skillDescription").value.trim(), content: $("#skillContent").value.trim(), enabled: skill?.enabled || false, source: draft ? "ai-generated" : skill?.source || "manual" };
    if (!payload.name || !payload.content) return toast("Skill name and instructions are required.", "error");
    try {
      if (skill) await api(`/skills/${skill.id}`, { method: "PATCH", body: payload });
      else await api("/skills", { method: "POST", body: payload });
      closeModal(); await loadSkills(); toast("Skill saved.");
    } catch (error) { toast(error.message, "error"); }
  };
}
function editSkill(skill) { skillEditor(skill); }

async function generateSkill() {
  if (!$("#modelSelect").value) { toast("Connect a model before generating a skill.", "error"); setView("models"); return; }
  openModal("Create a skill with AI", `<div class="form-field"><label>WHAT SHOULD THE SKILL DO?</label><textarea id="skillPurpose" placeholder="Example: Act as a senior Roblox Luau engineer. Audit scripts for security, performance and replication issues. Explain changes before suggesting them."></textarea></div><div class="form-note">The selected cloud model will write a reusable instruction draft. You can edit it before saving.</div>`, '<button class="btn btn-secondary" id="genSkillCancel">Cancel</button><button class="btn btn-primary" id="genSkillStart">Generate draft ↗</button>');
  $("#genSkillCancel").onclick = closeModal;
  $("#genSkillStart").onclick = async () => {
    const purpose = $("#skillPurpose").value.trim();
    if (purpose.length < 5) return toast("Describe the skill first.", "error");
    const btn = $("#genSkillStart"); btn.disabled = true; btn.textContent = "Generating…";
    try {
      const data = await api("/skills/generate", { method: "POST", body: { purpose, model_id: $("#modelSelect").value } });
      closeModal(); skillEditor({ ...data.draft, enabled: false }, true);
    } catch (error) { toast(error.message, "error"); btn.disabled = false; btn.textContent = "Generate draft ↗"; }
  };
}

async function generatePlugin() {
  if (!$("#modelSelect").value) { toast("Connect a model before generating a plugin.", "error"); setView("models"); return; }
  openModal("Design a plugin with AI", `<div class="form-field"><label>PLUGIN PURPOSE</label><textarea id="pluginPurpose" placeholder="Example: A plugin that connects to my project tracker and lets the AI create and list tasks, with read/write permissions clearly defined."></textarea></div><div class="form-note">The AI will create a manifest and implementation notes. Drafts are not executable and cannot be enabled until you review and implement them.</div>`, '<button class="btn btn-secondary" id="genPluginCancel">Cancel</button><button class="btn btn-primary" id="genPluginStart">Design plugin ↗</button>');
  $("#genPluginCancel").onclick = closeModal;
  $("#genPluginStart").onclick = async () => {
    const purpose = $("#pluginPurpose").value.trim();
    if (purpose.length < 5) return toast("Describe the plugin first.", "error");
    const btn = $("#genPluginStart"); btn.disabled = true; btn.textContent = "Designing…";
    try {
      const data = await api("/plugins/generate", { method: "POST", body: { purpose, model_id: $("#modelSelect").value } });
      closeModal(); await loadPlugins(); inspectPlugin(data.plugin.id); toast("Plugin draft created. Review its manifest before implementation.");
    } catch (error) { toast(error.message, "error"); btn.disabled = false; btn.textContent = "Design plugin ↗"; }
  };
}

function inspectPlugin(id) {
  const plugin = state.plugins.find(p => p.id === id);
  if (!plugin) return;
  openModal("Plugin manifest · review", `<div><div class="eyebrow">${escapeHTML(plugin.status.toUpperCase())} / ${escapeHTML(plugin.kind)}</div><h3>${escapeHTML(plugin.name)}</h3><p class="muted">${escapeHTML(plugin.description)}</p></div><div class="form-field"><label>MANIFEST JSON</label><textarea class="code-area" readonly>${escapeHTML(JSON.stringify(plugin.manifest, null, 2))}</textarea></div><div class="form-note">This is a non-executable manifest draft. Implement and review a trusted handler before enabling any external integration.</div>`, '<button class="btn btn-secondary" id="pluginReviewClose">Close</button>');
  $("#pluginReviewClose").onclick = closeModal;
}

function runPluginModal(pluginId) {
  const plugin = state.plugins.find(p => p.id === pluginId);
  if (!plugin) return;
  let fields = "";
  if (pluginId === "calculator") fields = '<div class="form-field"><label>ARITHMETIC EXPRESSION</label><input id="pluginExpression" placeholder="(42 * 3) / 2" /></div>';
  if (pluginId === "workspace-notes") fields = '<div class="form-field"><label>ACTION</label><select class="select" id="notesAction"><option value="list">List notes</option><option value="create">Create note</option></select></div><div id="noteInputs" class="hidden"><div class="form-field"><label>NOTE TITLE</label><input id="noteTitle" /></div><div class="form-field"><label>NOTE CONTENT</label><textarea id="noteContent"></textarea></div></div>';
  openModal(`Run · ${plugin.name}`, `${fields}<div id="pluginOutput" class="tool-result hidden"></div>`, '<button class="btn btn-secondary" id="pluginRunClose">Close</button><button class="btn btn-primary" id="pluginRunExecute">Run tool</button>');
  $("#pluginRunClose").onclick = closeModal;
  if (pluginId === "workspace-notes") $("#notesAction").onchange = () => $("#noteInputs").classList.toggle("hidden", $("#notesAction").value !== "create");
  $("#pluginRunExecute").onclick = async () => {
    let action = "now", input = {};
    if (pluginId === "calculator") { action = "evaluate"; input.expression = $("#pluginExpression").value; }
    if (pluginId === "workspace-notes") {
      action = $("#notesAction").value;
      if (action === "create") { input = { title: $("#noteTitle").value, content: $("#noteContent").value }; }
    }
    try {
      const data = await api(`/plugins/${pluginId}/run`, { method: "POST", body: { action, input } });
      const output = $("#pluginOutput"); output.classList.remove("hidden"); output.textContent = JSON.stringify(data.result, null, 2);
    } catch (error) { toast(error.message, "error"); }
  };
}

function addModelModal() {
  openModal("Connect a cloud model", `<div class="form-field"><label>MODEL ID</label><input id="modelId" placeholder="qwen-coder" /></div><div class="form-field"><label>DISPLAY NAME</label><input id="modelName" placeholder="Qwen Coder" /></div><div class="form-field"><label>HUGGING FACE SPACE ID</label><input id="modelSpace" placeholder="your-username/your-space" /></div><div class="form-field"><label>DESCRIPTION</label><input id="modelDescription" placeholder="Coding and debugging assistant" /></div><div class="form-note">Use the Space repository ID, not its full URL. Example: <code>username/space-name</code>. Private Spaces require HF_TOKEN to be configured on the backend.</div>`, '<button class="btn btn-secondary" id="addModelCancel">Cancel</button><button class="btn btn-primary" id="addModelSave">Connect model</button>');
  $("#addModelCancel").onclick = closeModal;
  $("#addModelSave").onclick = async () => {
    const payload = { id: $("#modelId").value.trim().toLowerCase(), name: $("#modelName").value.trim(), space_id: $("#modelSpace").value.trim(), description: $("#modelDescription").value.trim() };
    try {
      await api("/models", { method: "POST", body: payload });
      closeModal(); await loadModels(); toast("Model endpoint connected to the router.");
    } catch (error) { toast(error.message, "error"); }
  };
}

function setupSettings() {
  $("#temperatureRange").value = state.temperature;
  $("#temperatureValue").textContent = state.temperature.toFixed(1);
  $("#maxTokensSelect").value = String(state.maxTokens);
}
function openGenerationSettings() {
  openModal("Generation controls", `<div class="form-field"><label>TEMPERATURE · <span id="modalTempValue">${state.temperature.toFixed(1)}</span></label><input id="modalTemp" type="range" min="0" max="2" step="0.1" value="${state.temperature}" /></div><div class="form-field"><label>MAXIMUM OUTPUT TOKENS</label><select id="modalTokens" class="select"><option value="256">256</option><option value="512">512</option><option value="1024">1,024</option><option value="2048">2,048</option></select></div><label class="setting-row"><span><strong>Automatic model failover</strong><small>If the selected cloud endpoint fails, try other enabled models in order. A fallback is clearly identified.</small></span><input id="modalFallback" type="checkbox" ${state.automaticFallback ? "checked" : ""}></label><div class="form-note">Requests to each remote model are limited to 180 seconds. The selected model's own limits still apply.</div>`, '<button class="btn btn-secondary" id="genSettingsClose">Close</button><button class="btn btn-primary" id="genSettingsSave">Apply settings</button>');
  $("#modalTokens").value = String(state.maxTokens);
  $("#modalTemp").oninput = () => $("#modalTempValue").textContent = Number($("#modalTemp").value).toFixed(1);
  $("#genSettingsClose").onclick = closeModal;
  $("#genSettingsSave").onclick = () => {
    state.temperature = Number($("#modalTemp").value);
    state.maxTokens = Number($("#modalTokens").value);
    state.automaticFallback = $("#modalFallback").checked;
    localStorage.setItem("luma.automaticFallback", String(state.automaticFallback));
    localStorage.setItem("luma.temperature", state.temperature);
    localStorage.setItem("luma.maxTokens", state.maxTokens);
    setupSettings(); $("#tokenLabel").textContent = `${state.maxTokens} TOKENS`; closeModal();
    api("/settings", {method:"PATCH", body:{values:{temperature:state.temperature,max_new_tokens:state.maxTokens,automatic_fallback:state.automaticFallback}}}).catch(() => {});
    toast("Generation settings applied.");
  };
}

function openCommandPalette() {
  const commands = [
    ["New conversation", "Start a clean chat", "new-chat", "N"],
    ["Open Operations", "Return to the main command dashboard", "view:chat", "O"],
    ["Open Agents", "Manage cloud model endpoints", "view:models", "A"],
    ["Open Task Board", "Plan and track operational work", "view:tasks", "T"],
    ["Open Skills", "Manage reusable assistant skills", "view:skills", "S"],
    ["Open Playbooks", "Use reusable prompt workflows", "view:prompts", "P"],
    ["Open Memory", "Browse notes and saved sessions", "view:memory", "M"],
    ["Open Reports", "Review model telemetry and audit events", "view:reports", "R"],
    ["Open Settings", "Security, preferences and deployment", "view:settings", "⌘"],
    ["Export workspace", "Download chats, skills, models, tasks and notes", "export", "⇩"],
    ["Revoke all sessions", "Sign out every browser for this owner account", "revoke-all", "⌑"],
    ["Lock workspace", "End the current browser session", "logout", "↗"]
  ];
  openModal("Command palette", '<div class="command-search"><span>⌕</span><input id="commandSearch" class="input" placeholder="Search actions, pages and tools…" autocomplete="off" /></div><div id="commandResults" class="command-results"></div>', '<span class="command-hint">↑ ↓ navigate · ENTER select · ESC close</span>');
  const render = query => {
    const filtered = commands.filter(item => `${item[0]} ${item[1]}`.toLowerCase().includes(query.toLowerCase()));
    $("#commandResults").innerHTML = filtered.length ? filtered.map(item => `<button class="command-row" data-command="${item[2]}"><span class="command-row-icon">${item[3]}</span><span><strong>${escapeHTML(item[0])}</strong><small>${escapeHTML(item[1])}</small></span><b>↵</b></button>`).join("") : '<div class="empty-state">No matching commands.</div>';
    $$('[data-command]').forEach(button => button.onclick = () => runCommand(button.dataset.command));
  };
  render("");
  $("#commandSearch").addEventListener("input", () => render($("#commandSearch").value));
  $("#commandSearch").addEventListener("keydown", event => {
    if (event.key === "Enter") { event.preventDefault(); $("#commandResults [data-command]")?.click(); }
    if (event.key === "ArrowDown") { event.preventDefault(); $("#commandResults [data-command]")?.focus(); }
  });
  $("#commandSearch").focus();
}

function runCommand(command) {
  closeModal();
  if (command === "new-chat") return newChat();
  if (command.startsWith("view:")) return setView(command.slice(5));
  if (command === "export") return exportWorkspace();
  if (command === "revoke-all") return revokeAllSessions();
  if (command === "logout") return $("#logoutBtn").click();
}

function autoResizeComposer() {
  const input = $("#messageInput");
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 190)}px`;
}

async function revokeAllSessions() {
  if (!confirm("Revoke every signed-in browser session for this owner account? You will need to sign in again.")) return;
  try { await api("/auth/logout-all", {method:"POST",body:{}}); location.reload(); }
  catch (error) { toast(error.message, "error"); }
}

async function exportWorkspace() {
  try {
    const data = await api("/export");
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a"); anchor.href = url;
    anchor.download = `luma-castle-workspace-${new Date().toISOString().slice(0,10)}.json`;
    anchor.click(); URL.revokeObjectURL(url); toast("Workspace export downloaded.");
  } catch (error) { toast(error.message, "error"); }
}

async function createWorkspaceBackup() {
  const button = $("#createBackupBtn");
  if (button) { button.disabled = true; button.textContent = "Preparing…"; }
  try {
    const envelope = await api("/backup");
    const blob = new Blob([JSON.stringify(envelope, null, 2)], {type:"application/json"});
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `luma-castle-backup-${new Date().toISOString().slice(0,10)}.json`;
    document.body.appendChild(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    const size = (blob.size / 1024 / 1024).toFixed(2);
    $("#backupRestoreStatus").textContent = `Backup downloaded · ${size} MB · SHA-256 integrity digest included.`;
    toast("Full workspace backup downloaded.");
  } catch (error) { toast(error.message, "error"); }
  finally { if (button) { button.disabled = false; button.textContent = "Download backup"; } }
}

async function restoreWorkspaceBackup() {
  const input = $("#restoreBackupFile");
  const button = $("#restoreBackupBtn");
  const file = input?.files?.[0];
  if (!file) return toast("Choose a LUMA CASTLE backup JSON file first.", "error");
  if (file.size > 25 * 1024 * 1024) return toast("Backup file exceeds the 25 MB limit.", "error");
  const mode = $("#restoreBackupMode").value;
  button.disabled = true; button.textContent = "Validating…";
  try {
    let backup;
    try { backup = JSON.parse(await file.text()); }
    catch { throw new Error("This file is not valid JSON."); }
    const validation = await api("/restore/validate", {method:"POST", body:{backup, mode}});
    const counts = Object.entries(validation.counts || {}).filter(([,count]) => count > 0).map(([name,count]) => `${count} ${name.replaceAll("_", " ")}`).join(" · ");
    $("#backupRestoreStatus").textContent = `Backup validated · ${counts || "No content records found."}`;
    let confirmation = null;
    if (mode === "replace") {
      confirmation = window.prompt(`This will replace current conversations, models, skills, tasks, notes and workspace data. Owner login credentials remain unchanged.\n\nBackup preview: ${counts || "No content records found."}\n\nType REPLACE WORKSPACE to continue:`);
      if (confirmation !== "REPLACE WORKSPACE") throw new Error("Replace operation cancelled. No data was changed.");
    } else if (!window.confirm(`Merge this validated backup into your workspace? Existing records with matching IDs will be updated.\n\n${counts || "No content records found."}`)) {
      throw new Error("Restore cancelled. No data was changed.");
    }
    button.textContent = "Restoring…";
    const result = await api("/restore", {method:"POST", body:{backup, mode, confirmation}});
    $("#backupRestoreStatus").textContent = `Restore complete · ${result.mode} mode · ${counts || "No content records"}.`;
    input.value = "";
    toast("Workspace backup restored successfully.");
    await initialize();
  } catch (error) {
    $("#backupRestoreStatus").textContent = error.message;
    toast(error.message, "error");
  } finally { button.disabled = false; button.textContent = "Validate & restore"; }
}

// Navigation and core controls.
$$(".nav-item").forEach(button => button.addEventListener("click", () => setView(button.dataset.view)));
$("#settingsNav").onclick = () => setView("settings");
$("#settingsBtn").onclick = () => setView("settings");
$("#settingsTop").onclick = () => setView("settings");
$("#composerSettings").onclick = openGenerationSettings;
$("#heroNewChat").onclick = newChat;
$("#suggestNewSession").onclick = newChat;
$("#viewMemoryBtn").onclick = () => setView("memory");
$("#memoryNav").onclick = () => setView("memory");
$("#refreshDiagnostics").onclick = async () => { await checkHealth(); toast("Diagnostics refreshed."); };

$("#newChatBtn").onclick = newChat;
$("#refreshHistory").onclick = () => loadChats($("#historySearch").value.trim());
$("#historySearch").addEventListener("input", () => loadChats($("#historySearch").value.trim()).catch(e => toast(e.message, "error")));
$("#sendBtn").onclick = () => sendMessage();
$("#messageInput").addEventListener("input", autoResizeComposer);
$("#messageInput").addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendMessage(); }
});
$("#modelSelect").onchange = () => {
  localStorage.setItem("luma.model", $("#modelSelect").value);
  updateWelcome();
};
$$("[data-prompt]").forEach(button => button.onclick = () => { $("#messageInput").value = button.dataset.prompt; autoResizeComposer(); $("#messageInput").focus(); });
$("#chatSettingsBtn").onclick = openGenerationSettings;
$("#attachSkillBtn").onclick = () => {
  const body = state.skills.length ? state.skills.map(s => `<label class="setting-row"><span><strong>${escapeHTML(s.name)}</strong><small>${escapeHTML(s.description)}</small></span><input type="checkbox" data-select-skill="${escapeHTML(s.id)}" ${state.activeSkillIds.includes(s.id) && s.enabled ? "checked" : ""} ${s.enabled ? "" : "disabled"}></label>`).join("") : '<div class="empty-state">Create skills first in the Skills section.</div>';
  openModal("Choose active skills", body, '<button class="btn btn-secondary" id="skillSelectClose">Cancel</button><button class="btn btn-primary" id="skillSelectSave">Apply selection</button>');
  $("#skillSelectClose").onclick = closeModal;
  $("#skillSelectSave").onclick = () => {
    state.activeSkillIds = $$('[data-select-skill]:checked').map(el => el.dataset.selectSkill);
    localStorage.setItem("luma.activeSkills", JSON.stringify(state.activeSkillIds));
    renderActiveSkills(); closeModal(); toast(`${state.activeSkillIds.length} skill(s) selected for chat.`);
  };
};
$("#newTaskBtn").onclick = () => taskEditor();
$("#refreshTasksBtn").onclick = () => loadTasks($("#tasksSearch").value.trim());
$("#tasksSearch").addEventListener("input", () => loadTasks($("#tasksSearch").value.trim()));
$("#tasksPriority").onchange = renderTasks;
$("#newSkillBtn").onclick = () => skillEditor();
$("#aiSkillBtn").onclick = generateSkill;
$("#aiPluginBtn").onclick = generatePlugin;
$("#addModelBtn").onclick = addModelModal;
$("#exportBtn").onclick = exportWorkspace;
$("#settingsExportBtn").onclick = exportWorkspace;
$("#createBackupBtn").onclick = createWorkspaceBackup;
$("#restoreBackupBtn").onclick = restoreWorkspaceBackup;
$("#logoutBtn").onclick = async () => { await api("/auth/logout", { method: "POST", body: {} }); location.reload(); };
$("#logoutAllBtn").onclick = revokeAllSessions;
$("#mobileMenu").onclick = () => $("#sidebar").classList.add("open");
$("#sidebarClose").onclick = () => $("#sidebar").classList.remove("open");
$$("[data-go]").forEach(button => button.onclick = () => setView(button.dataset.go));
$("#temperatureRange").oninput = () => { state.temperature = Number($("#temperatureRange").value); $("#temperatureValue").textContent = state.temperature.toFixed(1); localStorage.setItem("luma.temperature", state.temperature); };
$("#maxTokensSelect").onchange = () => { state.maxTokens = Number($("#maxTokensSelect").value); localStorage.setItem("luma.maxTokens", state.maxTokens); $("#tokenLabel").textContent = `${state.maxTokens} TOKENS`; };
$("#tokenLabel").textContent = `${state.maxTokens} TOKENS`;
$("#loginForm").onsubmit = async event => {
  event.preventDefault();
  $("#loginError").textContent = "";
  const submit = $("#authSubmit");
  submit.disabled = true;
  try {
    if (state.authMode === "register") {
      if ($("#loginPassword").value !== $("#registerPasswordConfirm").value) throw new Error("Password confirmation does not match.");
      await api("/auth/register", {method:"POST", body:{
        email:$("#loginEmail").value.trim(), display_name:$("#registerName").value.trim(),
        password:$("#loginPassword").value, password_confirm:$("#registerPasswordConfirm").value, setup_key:$("#setupKey").value,
        accepted_terms:$("#acceptTerms").checked, ...consumeHumanProof()
      }});
      toast("Private owner account created. Welcome to LUMA CASTLE.");
    } else {
      await api("/auth/login", {method:"POST", body:{
        email:state.authStatus?.account_exists ? $("#loginEmail").value.trim() : null,
        password:$("#loginPassword").value, ...consumeHumanProof()
      }});
    }
    $("#loginPassword").value = ""; $("#setupKey").value = "";
    await initOrbitalCore(); await initialize();
  } catch (error) { $("#loginError").textContent = error.message; }
  finally { submit.disabled = false; }
};

$$('[data-auth-mode]').forEach(button => button.onclick = () => setAuthMode(button.dataset.authMode));
$("#openTermsAuth").onclick = openTermsModal;
$("#recoverOwnerAccess").onclick = openOwnerRecovery;
$("#openTermsFooter").onclick = openTermsModal;
$("#viewTermsBtn").onclick = openTermsModal;
$("#openAuditBtn").onclick = openAuditModal;
$("#refreshSecurityBtn").onclick = loadSecurity;
$("#securityEventFilter").onchange = filterSecurityEvents;
$("#exportSecurityEventsBtn").onclick = exportSecurityEvents;
$("#securityOpenSettings").onclick = () => setView("settings");
$("#saveWorkspaceSettings").onclick = saveWorkspaceSettings;
$("#changeOwnerPassword").onclick = async () => {
  const current = $("#currentOwnerPassword").value;
  const next = $("#newOwnerPassword").value;
  const confirmNext = $("#confirmOwnerPassword").value;
  if (next.length < 14) return toast("Choose a password with at least 14 characters.", "error");
  if (next !== confirmNext) return toast("New password confirmation does not match.", "error");
  try {
    await api("/auth/change-password", {method:"POST", body:{current_password:current,new_password:next}});
    $("#currentOwnerPassword").value = ""; $("#newOwnerPassword").value = ""; $("#confirmOwnerPassword").value = "";
    toast("Owner password changed successfully.");
    await loadReports();
  } catch (error) { toast(error.message, "error"); }
};
$("#newNoteBtn").onclick = () => noteEditor();
$("#notesSearch").addEventListener("input", () => loadMemory($("#notesSearch").value.trim()));
$("#refreshReportsBtn").onclick = loadReports;
$("#analyticsWindow").onchange = loadReports;
$("#exportAuditBtn").onclick = exportAudit;
$("#auditSearch").addEventListener("input", renderReports);
$("#auditOutcome").onchange = renderReports;
$("#memoryNav").onclick = () => setView("memory");
$("#viewMemoryBtn").onclick = () => setView("memory");
$("#newPromptBtn").onclick = () => promptEditor();
$("#aiPromptBtn").onclick = generatePromptPlaybook;
$("#promptsSearch").addEventListener("input", () => loadPrompts($("#promptsSearch").value.trim(), $("#promptsCategory").value));
$("#promptsCategory").onchange = () => loadPrompts($("#promptsSearch").value.trim(), $("#promptsCategory").value);


document.addEventListener("keydown", event => {
  if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") { event.preventDefault(); openCommandPalette(); }
  if ((event.metaKey || event.ctrlKey) && event.shiftKey && event.key.toLowerCase() === "n") { event.preventDefault(); newChat(); }
  if ((event.metaKey || event.ctrlKey) && event.shiftKey && event.key.toLowerCase() === "p") { event.preventDefault(); setView("prompts"); }
  if (event.key === "Escape") closeModal();
});
$("#commandPaletteBtn").onclick = openCommandPalette;

initOrbitalCore();
initialize();
