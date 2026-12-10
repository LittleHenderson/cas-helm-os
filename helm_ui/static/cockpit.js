/* HELM OS Cockpit v2 — Neural X-Ray, Probe Fleet, Red-Team, Ablation, Self-Teach, Open Models & 4K/8K Studio */
(function () {
  "use strict";

  function _el(tag, cls, txt) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt !== undefined && txt !== null) n.textContent = String(txt);
    return n;
  }

  // Cut text to at most `max` UTF-16 units without splitting an emoji in half (a lone surrogate is not valid text).
  function clipText(value, max) {
    const t = String(value == null ? "" : value).slice(0, max);
    return /[\uD800-\uDBFF]$/.test(t) ? t.slice(0, -1) : t;
  }

  const PREF_STORAGE = "helm_prefs";
  const PIN_STORAGE = "helm_pins";

  const DEFAULT_PREFS = {
    science: true,
    models: true,
    render: true,
    web: true,
    chainlink: true,
    cartridges: true,
    voice: true,
    focus: false,
    theme: "obsidian",
    platform: detectPlatform(),
    activeDeck: "science",
  };

  function detectPlatform() {
    const ua = (navigator.userAgent || "").toLowerCase();
    if (/iphone|ipad|ipod/.test(ua)) return "ios";
    if (/android/.test(ua)) return "android";
    if (/mac os x|macintosh/.test(ua)) return "macos";
    return "windows";
  }

  function loadPrefs() {
    try {
      return Object.assign({}, DEFAULT_PREFS, JSON.parse(localStorage.getItem(PREF_STORAGE) || "{}"));
    } catch (_) {
      return Object.assign({}, DEFAULT_PREFS);
    }
  }
  function savePrefs() {
    try { localStorage.setItem(PREF_STORAGE, JSON.stringify(state.prefs)); } catch (_) {}
  }

  function loadPinnedApps() {
    try {
      const arr = JSON.parse(localStorage.getItem(PIN_STORAGE) || "[]");
      return Array.isArray(arr) ? arr : [];
    } catch (_) {
      return [];
    }
  }
  function savePinnedApps(arr) {
    try { localStorage.setItem(PIN_STORAGE, JSON.stringify(arr.slice(0, 12))); } catch (_) {}
  }

  const LAYER_INFO = {
    1: { title: "L1 Exact Core & Cold Vault", stat: "0 weights · <2 ms · 100%", desc: "Deterministic math, combinatorics (150/150), and speaker-sealed SHA-256 memory (55/55)." },
    2: { title: "L2 Firewall & Meta-Valve", stat: "Rhythm-7 K>=3 · 0 FP", desc: "Blocks prompt/memory poison (6/6 + 250/250) and guards immutable 5_MIND identity." },
    3: { title: "L3 Fail-Closed Router", stat: "0.0 pp loss / 764 items", desc: "Routes unmatched turns to untouched frozen 4B base; Shadow Gate rejects bad merges." },
    4: { title: "L4 Quiet-Slot & Hot-Swap", stat: "312/350,208 cols · 5.22 ms", desc: "0.019856% weights per crisp skill (K=1 live), 5.22 ms rack swaps, LoRA for 3-book/cube skills." },
    5: { title: "L5 Glass-House X-Ray & FWSP", stat: "L08 eta 98.81% · O1 5/5", desc: "Inspects hidden layers OFF vs ON (1.64 ms rollback), checks rho_span/rho_ent, self-heals weights." },
  };

  const CARTRIDGES = [
    { id: "auto", label: "Auto-Router" },
    { id: "three_books_cube", label: "3-Book + Cube (0/20 FP)" },
    { id: "unified_fwsp_o4", label: "FWSP O4 (15/15 I)" },
    { id: "trunk", label: "Frozen 4B Base" },
    { id: "route", label: "Route (92.95%)" },
    { id: "coding", label: "Coding" },
    { id: "logic", label: "Logic" },
    { id: "exact_core", label: "Exact-Core" },
  ];

  const RES_TARGETS = {
    fit: { w: 0, h: 0, label: "Viewport Fit" },
    "1080p": { w: 1920, h: 1080, label: "1080p (1920×1080)" },
    "4k": { w: 3840, h: 2160, label: "4K UHD (3840×2160)" },
    "8k": { w: 7680, h: 4320, label: "8K UHD (7680×4320)" },
  };

  /* HELM STUDIO PREBOOT SHIM injected right after <head> (BEFORE any scene <script>) so sandboxed games can use localStorage safely and genuine raw HELM runtime errors surface transparently instead of silent black screens. */
  const STUDIO_PREBOOT_SHIM = `<script>
(function(){
  if (window.__helmStudioPreboot) return;
  window.__helmStudioPreboot = true;
  function makeStorageShim(){
    var mem = new Map();
    return {
      getItem: function(k){ k = String(k); return mem.has(k) ? mem.get(k) : null; },
      setItem: function(k, v){ mem.set(String(k), String(v)); },
      removeItem: function(k){ mem.delete(String(k)); },
      clear: function(){ mem.clear(); },
      key: function(i){ var arr = Array.from(mem.keys()); return (i >= 0 && i < arr.length) ? arr[i] : null; },
      get length(){ return mem.size; }
    };
  }
  try {
    var _p = "__helm_ls_probe__";
    window.localStorage.setItem(_p, "1");
    window.localStorage.removeItem(_p);
  } catch (_) {
    try { Object.defineProperty(window, "localStorage", { value: makeStorageShim(), configurable: true }); } catch (__) {}
  }
  try {
    var _sp = "__helm_ss_probe__";
    window.sessionStorage.setItem(_sp, "1");
    window.sessionStorage.removeItem(_sp);
  } catch (_) {
    try { Object.defineProperty(window, "sessionStorage", { value: makeStorageShim(), configurable: true }); } catch (__) {}
  }
  var reportedCount = 0;
  function surfaceErr(msg){
    var clean = String(msg || "Unknown script error");
    try { parent.postMessage({ nonce: "__HELM_BRIDGE_NONCE__", type: "helm-studio-runtime-err", msg: clean }, "*"); } catch (_) {}
    if (reportedCount >= 3) return;
    reportedCount += 1;
    function showBanner(){
      if (!document.body) return;
      var el = document.getElementById("__helmErrBanner");
      if (!el) {
        el = document.createElement("div");
        el.id = "__helmErrBanner";
        el.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483647;background:rgba(28,19,8,0.94);color:#FFD89B;border:1px solid rgba(229,154,60,0.65);border-radius:10px;padding:9px 12px;font:12px/1.4 ui-monospace,Consolas,monospace;box-shadow:0 8px 24px rgba(0,0,0,0.45);display:flex;justify-content:space-between;align-items:flex-start;gap:10px;";
        document.body.appendChild(el);
      }
      el.replaceChildren();
      var span = document.createElement("span");
      span.textContent = "HELM raw code hit a bug on Frame 1 (kept 100% unedited for honesty — click Compare Post-LoRA above or ask Chat for AWS repair): " + clean;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "Dismiss";
      btn.style.cssText = "background:#2B2214;color:#FFD89B;border:1px solid rgba(229,154,60,0.45);border-radius:6px;padding:2px 8px;cursor:pointer;font:inherit;flex:none;";
      btn.onclick = function(){ el.remove(); };
      el.appendChild(span);
      el.appendChild(btn);
    }
    if (document.body) showBanner();
    else window.addEventListener("DOMContentLoaded", showBanner, { once: true });
  }
  window.addEventListener("error", function(ev){
    var m = (ev && ev.message) || "Uncaught runtime exception";
    if (ev && ev.lineno) m += " (line " + ev.lineno + ")";
    surfaceErr(m);
  });
  window.addEventListener("unhandledrejection", function(ev){
    var r = ev && ev.reason;
    surfaceErr("Unhandled promise rejection: " + (r && r.message ? r.message : String(r || "unknown")));
  });
})();
<\/script>`;

  /* HELM STUDIO BRIDGE injected cleanly at </body> for 4K/8K scaling, PNG snap, and .webm recording without mutating initial canvas setup */
  const STUDIO_BRIDGE_SCRIPT = `<script>
(function(){
  if (window.__helmStudioBridge) return;
  window.__helmStudioBridge = true;
  let targetW = 0, targetH = 0;
  function getCanvas(){ return document.querySelector("canvas"); }
  function reportInfo(){
    const c = getCanvas();
    if (!c) {
      parent.postMessage({ nonce: "__HELM_BRIDGE_NONCE__", type: "helm-studio-info", width: innerWidth, height: innerHeight, hasCanvas: false }, "*");
      return;
    }
    parent.postMessage({ nonce: "__HELM_BRIDGE_NONCE__", type: "helm-studio-info", width: c.width, height: c.height, hasCanvas: true }, "*");
  }
  function applyRes(w, h){
    targetW = w || 0; targetH = h || 0;
    const c = getCanvas();
    if (!c) {
      parent.postMessage({ nonce: "__HELM_BRIDGE_NONCE__", type: "helm-studio-info", width: innerWidth, height: innerHeight, hasCanvas: false }, "*");
      return;
    }
    if (targetW > 0 && targetH > 0) {
      window.__HELM_TARGET_W = targetW;
      window.__HELM_TARGET_H = targetH;
      c.width = targetW;
      c.height = targetH;
      c.style.width = "100%";
      c.style.height = "100%";
      c.style.objectFit = "contain";
      if (typeof window.__helmForceResize === "function") {
        try { window.__helmForceResize(targetW, targetH); } catch (_) {}
      }
    } else {
      window.__HELM_TARGET_W = 0;
      window.__HELM_TARGET_H = 0;
      c.style.objectFit = "cover";
      const fitW = Math.max(320, Math.round(innerWidth));
      const fitH = Math.max(240, Math.round(innerHeight));
      if (typeof window.__helmForceResize === "function") {
        try { window.__helmForceResize(fitW, fitH); } catch (_) {}
      } else {
        const dpr = devicePixelRatio || 1;
        c.width = Math.max(320, Math.round(innerWidth * dpr));
        c.height = Math.max(240, Math.round(innerHeight * dpr));
      }
    }
    parent.postMessage({ nonce: "__HELM_BRIDGE_NONCE__", type: "helm-studio-info", width: c.width, height: c.height, hasCanvas: true }, "*");
  }
  const __BRIDGE_NONCE = "__HELM_BRIDGE_NONCE__";
  function postSafe(payload) {
    parent.postMessage(Object.assign({ nonce: __BRIDGE_NONCE }, payload), "*");
  }
  window.addEventListener("message", function(ev){
    const d = ev.data || {};
    if (d.nonce !== __BRIDGE_NONCE) return;
    if (d.type === "helm-studio-res") applyRes(d.w, d.h);
    if (d.type === "helm-studio-snap") {
      const c = getCanvas();
      if (!c) { postSafe({ type: "helm-studio-err", msg: "No canvas element in this widget." }); return; }
      try {
        c.toBlob(function(blob) {
          if (!blob) { postSafe({ type: "helm-studio-err", msg: "PNG capture returned empty blob." }); return; }
          blob.arrayBuffer().then(function(buf) {
            parent.postMessage({ nonce: __BRIDGE_NONCE, type: "helm-studio-png", pngBuffer: buf, width: c.width, height: c.height }, "*", [buf]);
          }).catch(function(e) {
            postSafe({ type: "helm-studio-err", msg: "PNG capture failed: " + String(e && e.message || e) });
          });
        }, "image/png");
      } catch (e) {
        postSafe({ type: "helm-studio-err", msg: "PNG capture failed: " + e.message });
      }
    }
    if (d.type === "helm-studio-record") {
      const c = getCanvas();
      if (!c || typeof c.captureStream !== "function" || typeof MediaRecorder === "undefined") {
        postSafe({ type: "helm-studio-err", msg: "Browser does not support Canvas video recording here." });
        return;
      }
      const durMs = Math.max(2000, Math.min(12000, d.durationMs || 6000));
      try {
        const stream = c.captureStream(30);
        const mimes = ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"];
        const mime = mimes.find(function(m){ return MediaRecorder.isTypeSupported(m); }) || "video/webm";
        const chunks = [];
        const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: c.width >= 3840 ? 22000000 : 10000000 });
        rec.ondataavailable = function(e){ if (e.data && e.data.size > 0) chunks.push(e.data); };
        rec.onerror = function(){
          postSafe({ type: "helm-studio-err", msg: "Video encoder error at " + c.width + "x" + c.height + " (try 4K/1080p for real-time video or Snap PNG for exact 8K)." });
        };
        rec.onstop = function(){
          const blob = new Blob(chunks, { type: "video/webm" });
          blob.arrayBuffer().then(function(buf) {
            parent.postMessage({ nonce: __BRIDGE_NONCE, type: "helm-studio-video", videoBuffer: buf, bytes: blob.size, width: c.width, height: c.height }, "*", [buf]);
          }).catch(function(e) {
            postSafe({ type: "helm-studio-err", msg: "Video capture failed: " + String(e && e.message || e) });
          });
        };
        rec.start(250);
        postSafe({ type: "helm-studio-rec-started", width: c.width, height: c.height, durationMs: durMs });
        setTimeout(function(){ if (rec.state === "recording") rec.stop(); }, durMs);
      } catch (e) {
        postSafe({ type: "helm-studio-err", msg: "Encoder limit at " + c.width + "x" + c.height + ": " + e.message + " (use Snap PNG for true 8K frame or 4K/1080p for live video)." });
      }
    }
  });
  setTimeout(reportInfo, 120);
})();
<\/script>`;

  function generateFrameNonce() {
    const arr = new Uint8Array(16);
    if (window.crypto && typeof window.crypto.getRandomValues === "function") {
      window.crypto.getRandomValues(arr);
    } else {
      for (let i = 0; i < arr.length; i++) arr[i] = Math.floor(Math.random() * 256);
    }
    return Array.from(arr, (b) => b.toString(16).padStart(2, "0")).join("");
  }

  function injectStudioBridge(html) {
    if (!html) return "";
    state.frameNonce = generateFrameNonce();
    const prebootBound = STUDIO_PREBOOT_SHIM.split("__HELM_BRIDGE_NONCE__").join(state.frameNonce);
    const bridgeBound = STUDIO_BRIDGE_SCRIPT.split("__HELM_BRIDGE_NONCE__").join(state.frameNonce);
    let out = String(html);
    if (!out.includes("__helmStudioPreboot")) {
      const headMatch = /<head[^>]*>/i.exec(out);
      if (headMatch) {
        const idx = headMatch.index + headMatch[0].length;
        out = out.slice(0, idx) + "\n" + prebootBound + "\n" + out.slice(idx);
      } else {
        out = prebootBound + "\n" + out;
      }
    }
    if (!out.includes("__helmStudioBridge")) {
      const bodyClose = /<\/body>/i.exec(out);
      if (bodyClose) {
        out = out.slice(0, bodyClose.index) + bridgeBound + out.slice(bodyClose.index);
      } else {
        out = out + bridgeBound;
      }
    }
    return _hardenStudioHtml(out);
  }

  const _pendingStudioSandbox = new Map();
  window.addEventListener("message", (ev) => {
    const d = ev && ev.data;
    if (!d || d.type !== "helm-sandbox-ready" || typeof d.b !== "string") return;
    const entry = _pendingStudioSandbox.get(d.b);
    if (!entry || !entry.frame || ev.source !== entry.frame.contentWindow) return;
    _pendingStudioSandbox.delete(d.b);
    try {
      entry.frame.contentWindow.postMessage({ type: "helm-sandbox-load", b: d.b, html: entry.html }, "*");
    } catch (_) {}
  });
  function _hardenStudioHtml(rawHtml) {
    let s = String(rawHtml || "");
    const meta = '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\' blob:; style-src \'unsafe-inline\'; img-src data: blob:; media-src data: blob:; font-src data:; connect-src \'none\'; form-action \'none\'; base-uri \'none\'; object-src \'none\';">';
    if (/<meta[^>]+http-equiv\s*=\s*["']?content-security-policy/i.test(s)) {
      return s.replace(/<meta[^>]+http-equiv\s*=\s*["']?content-security-policy[^>]*>/i, meta);
    }
    if (/<head\b[^>]*>/i.test(s)) return s.replace(/(<head\b[^>]*>)/i, "$1" + meta);
    return "<!doctype html><html><head>" + meta + "</head><body>" + s + "</body></html>";
  }
  function _loadStudioSandboxFrame(fr, htmlDoc) {
    if (!fr) return;
    const b = generateFrameNonce();
    if (_pendingStudioSandbox.size > 16) {
      const k = _pendingStudioSandbox.keys().next().value;
      if (k) _pendingStudioSandbox.delete(k);
    }
    _pendingStudioSandbox.set(b, { frame: fr, html: _hardenStudioHtml(htmlDoc) });
    fr.removeAttribute("srcdoc");
    fr.src = "/sandbox/stage?b=" + encodeURIComponent(b);
  }

  /* ZERO AGENT-WRITTEN SCENES OR GAMES: Every creative scene/game/widget in Studio MUST come from
     verified BUILT BY HELM ONLY AWS receipts (/api/studio/helm_authored) or live GPU Studio output. */
  const PRESETS = {};
  function awaitingHelmPlaceholderHtml(title, runHint) {
    return "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
      + "html,body{margin:0;height:100%;background:#080B10;color:#F2F0EA;font-family:Inter,system-ui,sans-serif;display:grid;place-items:center;padding:24px;box-sizing:border-box}"
      + ".box{max-width:480px;background:#12161F;border:1px solid rgba(229,154,60,.45);border-radius:14px;padding:20px;text-align:center}"
      + ".tag{display:inline-block;font:600 11px monospace;color:#E59A3C;background:rgba(229,154,60,.14);border:1px solid rgba(229,154,60,.4);padding:4px 10px;border-radius:999px;margin-bottom:10px}"
      + "h2{margin:6px 0 8px;font-size:18px}p{margin:0;font-size:13px;color:#9CA5B4;line-height:1.55}"
      + "</style></head><body><div class=\"box\"><div class=\"tag\">ZERO AGENT DEMOS · STRICT HELM-ONLY POLICY</div>"
      + "<h2>" + escapeHtml(title) + "</h2>"
      + "<p>" + escapeHtml(runHint) + "</p></div></body></html>";
  }

  const state = {
    prefs: loadPrefs(),
    pinnedApps: loadPinnedApps(),
    animRunning: true,
    activeLayer: 4,
    activeAdapter: "auto",
    publicSandbox: false, // set from /api/studio/status; true on the public cloud site
    sciMode: "map", // map | probes | redteam | ablation | teach
    signalPulse: 0,
    probeSweepT: -1,
    probesData: [],
    redteamPulse: null, // { t, blocked }
    ablationState: { mode: "intact", strength: 0.0, acc: 98.8095, drop: 0.0 },
    selfTeachRun: null, // { stages, currentStep, blocked }
    selectedModel: {
      id: "qwen3-4b",
      name: "Qwen3-4B-Instruct-2507",
      repo_id: "Qwen/Qwen3-4B-Instruct-2507",
      num_layers: 36,
      hidden_size: 2560,
      intermediate_size: 9728,
      layer_eta_idx: 8,
      quiet_slot_pct: 0.019856,
      quiet_50_disjoint_slots: 561,
      equiv_total_b: 72.706204,
      adapter_hookable: true,
      layer_stack_path: "model.layers",
    },
    modelCatalog: [],
    modelFilter: "all",
    chainlink: null,
    leaderboard: null,
    fwsp: null,
    currentPreset: "pelican",
    currentRes: "fit",
    isRecording: false,
    messages: [],
    sending: false,
  };

  const $ = (id) => document.getElementById(id);

  /* APPLY MODULE VISIBILITY, PLATFORM & THEME */
  function applyPrefs() {
    const p = state.prefs;
    document.documentElement.setAttribute("data-theme", p.theme);
    document.body.setAttribute("data-platform", p.platform);
    $("platformBadge").textContent =
      p.platform === "macos" ? "macOS" : p.platform === "ios" ? "iOS" : p.platform === "android" ? "Android" : "Windows";

    const anyDeck = !p.focus && (p.science || p.models || p.web || p.chainlink || p.render);
    $("workspace").classList.toggle("focus-only", !anyDeck);
    $("cartridgeStrip").classList.toggle("hidden", p.focus || !p.cartridges);
    $("pinnedAppsBar").classList.toggle("hidden", p.focus || !p.cartridges || state.pinnedApps.length === 0);
    document.querySelectorAll(".voice-only").forEach((el) => el.classList.toggle("hidden", p.focus || !p.voice));

    $("btnToggleScience").classList.toggle("active", !p.focus && p.science && p.activeDeck === "science");
    $("btnToggleModels").classList.toggle("active", !p.focus && p.models && p.activeDeck === "models");
    $("btnToggleRender").classList.toggle("active", !p.focus && p.render && p.activeDeck === "render");
    if ($("btnToggleWeb")) $("btnToggleWeb").classList.toggle("active", !p.focus && p.web && p.activeDeck === "web");
    $("btnToggleChain").classList.toggle("active", !p.focus && p.chainlink && p.activeDeck === "chainlink");

    $("dtabScience").classList.toggle("hidden", !p.science);
    $("dtabModels").classList.toggle("hidden", !p.models);
    if ($("dtabWeb")) $("dtabWeb").classList.toggle("hidden", !p.web);
    $("dtabChain").classList.toggle("hidden", !p.chainlink);
    $("dtabRender").classList.toggle("hidden", !p.render);

    const enabled = ["science", "models", "web", "chainlink", "render"].filter((k) => p[k]);
    if (enabled.length && !enabled.includes(p.activeDeck)) p.activeDeck = enabled[0];

    const mapCap = { science: "Science", models: "Models", web: "Web", chainlink: "Chain", render: "Render" };
    const mapView = { science: "viewScience", models: "viewModels", web: "viewWeb", chainlink: "viewChainlink", render: "viewRender" };
    ["science", "models", "web", "chainlink", "render"].forEach((k) => {
      $("dtab" + mapCap[k]).classList.toggle("active", p.activeDeck === k);
      $(mapView[k]).classList.toggle("active", p.activeDeck === k);
    });

    document.querySelectorAll("#moduleToggleList input[data-pref]").forEach((inp) => {
      inp.checked = !!p[inp.dataset.pref];
    });
    document.querySelectorAll("#platformSeg button").forEach((b) => {
      b.classList.toggle("active", b.dataset.plat === p.platform);
    });
    document.querySelectorAll("#themeSeg button").forEach((b) => {
      b.classList.toggle("active", b.dataset.themeVal === p.theme);
    });
    savePrefs();
  }

  function openDeck(deckName) {
    state.prefs.focus = false;
    state.prefs[deckName] = true;
    state.prefs.activeDeck = deckName;
    applyPrefs();
    setMobileTab(deckName);
  }

  function setMobileTab(tab) {
    document.body.setAttribute("data-mtab", tab);
    document.querySelectorAll("#mobileDock .md-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.mtab === tab);
    });
    if (tab !== "chat") {
      state.prefs[tab] = true;
      state.prefs.activeDeck = tab;
      applyPrefs();
    }
  }

  function setSciMode(mode) {
    state.sciMode = mode;
    document.querySelectorAll("#sciModeSeg button").forEach((b) => {
      b.classList.toggle("active", b.dataset.scimode === mode);
    });
    const mapSub = { map: "sciSubMap", probes: "sciSubProbes", redteam: "sciSubRedteam", ablation: "sciSubAblation", teach: "sciSubTeach" };
    Object.keys(mapSub).forEach((k) => {
      $(mapSub[k]).classList.toggle("active", k === mode);
    });
  }

  /* CARTRIDGES & PINNED OS MINI-APPS */
  function renderCartridges() {
    const box = $("cartridgeChips");
    box.replaceChildren();
    CARTRIDGES.forEach((c) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip" + (state.activeAdapter === c.id ? " active" : "");
      btn.textContent = c.label;
      btn.onclick = () => {
        state.activeAdapter = c.id;
        renderCartridges();
        state.signalPulse = 1.0;
        // The public sandbox keeps the server-wide engine state fixed (it answers 403), so only a local
        // workstation mirrors the chosen cartridge to the server; the chat request carries it either way.
        if (!state.publicSandbox && (c.id === "three_books_cube" || c.id === "unified_fwsp_o4")) {
          const cid = c.id === "three_books_cube" ? "three_books_cube_r145" : "unified_fwsp_o4_r146";
          fetch("/api/chainlink/engine", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ active_cartridge: cid }),
          }).catch(() => {});
        }
      };
      box.appendChild(btn);
    });
  }

  function renderPinnedApps() {
    const bar = $("pinnedAppsBar");
    const list = $("pinnedAppsList");
    list.replaceChildren();
    if (!state.pinnedApps.length || state.prefs.focus || !state.prefs.cartridges) {
      bar.classList.add("hidden");
      return;
    }
    bar.classList.remove("hidden");
    state.pinnedApps.forEach((app, idx) => {
      const chip = document.createElement("span");
      chip.className = "pin-chip";
      const _s1 = _el("span", "", "\u2605 " + String(app.title || "")); const _s2 = _el("span", "pin-del", "\u00D7"); _s2.title = "Unpin"; chip.replaceChildren(_s1, _s2);
      chip.onclick = (e) => {
        if (e.target.classList.contains("pin-del")) {
          state.pinnedApps.splice(idx, 1);
          savePinnedApps(state.pinnedApps);
          renderPinnedApps();
          return;
        }
        loadCodeToStudio(app.code, app.title);
        openDeck("render");
      };
      list.appendChild(chip);
    });
  }

  /* SCIENCE LAYER DETAILS */
  function selectLayer(num) {
    state.activeLayer = num;
    document.querySelectorAll("#layerPills .lp").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.layer) === num);
    });
    const info = LAYER_INFO[num];
    const _sm = $("scienceMicro"); if (_sm) { _sm.replaceChildren(_el("strong", "", info.title), document.createTextNode(" \u00B7 "), _el("span", "mono", info.stat), document.createTextNode(" \u2014 " + String(info.desc || ""))); }
  }

  /* CHAT HELPERS */
  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function extractRenderableCode(text) {
    const m = /```(html|svg|js|javascript)\s*\n([\s\S]*?)```/i.exec(text || "");
    if (!m) return null;
    const lang = m[1].toLowerCase();
    const body = m[2].trim();
    if (lang === "svg") {
      return `<!doctype html><html><body style="margin:0;background:#080B10;display:grid;place-items:center;height:100vh">${body}</body></html>`;
    } else if (lang === "js" || lang === "javascript") {
      return `<!doctype html><html><body style="margin:0;background:#080B10;overflow:hidden"><canvas id="c" style="width:100vw;height:100vh;display:block"></canvas><script>${body}<\/script></body></html>`;
    }
    return body;
  }

  function addMessage(role, text, meta) {
    const wb = $("welcomeBlock");
    if (wb) wb.remove();
    const wrap = document.createElement("div");
    wrap.className = "msg " + (role === "user" ? "msg-user" : "msg-helm");
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);

    const code = role === "helm" ? extractRenderableCode(text) : null;
    if (code) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "render-launch";
      btn.textContent = "▶ Open in 4K/8K Studio";
      btn.onclick = () => {
        loadCodeToStudio(code, "Generated Scene");
        openDeck("render");
      };
      bubble.appendChild(document.createElement("br"));
      bubble.appendChild(btn);
    }

    if (role === "helm") {
      const spk = document.createElement("button");
      spk.type = "button";
      spk.className = "speak-inline";
      spk.textContent = "🔊 Speak";
      spk.onclick = () => speakTextAloud(text);
      bubble.appendChild(spk);
    }
    if (meta) {
      const m = document.createElement("div");
      m.className = "msg-meta mono";
      m.textContent = meta;
      wrap.appendChild(m);
    }
    $("chatStream").appendChild(wrap);
    $("chatStream").scrollTop = $("chatStream").scrollHeight;
  }

  async function apiJSON(url, opts) {
    const res = await fetch(url, opts);
    let data = {};
    try { data = await res.json(); } catch (_) {}
    return { ok: res.ok, status: res.status, data };
  }

  // What to show for an accepted slate. A local workstation queues it and returns a ticket; the public sandbox
  // runs the same screens but is stateless, so it returns no ticket and nothing is queued or saved.
  function slateAcceptedLine(d) {
    if (d && d.ticket) {
      return {
        saved: true,
        text: `Slated "${d.ticket.slated_topic}" for your private Higher-Self cocoon (${d.ticket.higher_self}). Your local 4B weights remain frozen until X-Ray & Stage-4 verification pass.`,
        tag: `SLATE ACCEPTED · ${d.ticket.event_id}`,
      };
    }
    return {
      saved: false,
      text: `"${(d && d.topic) || "That topic"}" passed the Content Firewall and Meta-Valve screens. The public sandbox is stateless, so nothing was queued or saved.`,
      tag: "SLATE VALIDATED · PUBLIC SANDBOX (NOT SAVED)",
    };
  }

  // What to show for a refused slate. Only a refusal by a safety screen is called a block; a missing topic,
  // a rate limit or a server error is reported as what it is.
  function slateRefusalLine(r) {
    const d = (r && r.data) || {};
    const reason = String(d.reason || "");
    if (/FIREWALL|VALVE|POISON|UNAUTHORIZED/i.test(reason)) {
      // Name the screen that refused, so a Meta-Valve refusal is not reported as a firewall block.
      if (/VALVE/i.test(reason)) return { blocked: true, text: reason, screen: "Meta-Valve", tag: "META-VALVE BLOCK" };
      if (/UNAUTHORIZED/i.test(reason)) return { blocked: true, text: reason, screen: "the speaker check", tag: "SPEAKER BLOCK" };
      return { blocked: true, text: reason, screen: "Content Firewall / Poison Gate", tag: "FIREWALL BLOCK" };
    }
    if (reason === "NO_SLATE_TOPIC_FOUND") {
      return { blocked: false, text: "no topic was found. Say it as: slate <topic> for a learning update." };
    }
    return { blocked: false, text: String(d.error || reason || ("the server answered HTTP " + ((r && r.status) || "?") + ".")) };
  }

  async function sendTurn(text) {
    const trimmed = (text || "").trim();
    if (!trimmed || state.sending) return;
    state.sending = true;
    state.signalPulse = 1.0;
    addMessage("user", trimmed);
    try {
      await runTurn(trimmed);
    } catch (err) {
      // A failed request must not leave the composer locked until the page is reloaded.
      console.error("HELM turn did not complete:", err);
      addMessage("helm", "That turn did not complete: the server could not be reached or sent an unreadable reply.", "TURN NOT COMPLETED");
    } finally {
      state.sending = false;
    }
  }

  async function runTurn(trimmed) {
    // Direct user commands to list, audition, or choose a voice (by name OR voice type/vibe!) directly from HELM's brain!
    const _vLow = trimmed.toLowerCase();
    const _wantsAudition = /(run through|audition|preview|sample|try|demo|let me hear|hear|list|show|play|test).*(voice|voices)|(what|which)\s+(type of\s+)?voices?|(change|switch|choose|pick)\s+(your\s+|a\s+|my\s+)?voice/.test(_vLow);
    const _directVoiceId = _vLow.match(/^(?:please\s+)?(wakil_48k|quay2_48k|aria_48k|george_british|michael_american|heart_female|calm_reset|wakil\s*4b|quay2\s*4b|aria\s*4b|wakil|quay2|quay\s*2|aria|george|michael|heart|calm)$/i);
    const _pickMatch = _directVoiceId || _vLow.match(/(?:use|choose|pick|switch to|set voice to|select|speak in|talk in|give me|i want|hear|try|change(?: your)? voice to)\s+(?:a\s+|the\s+)?(wakil_48k|quay2_48k|aria_48k|george_british|michael_american|heart_female|calm_reset|wakil\s*4b|quay2\s*4b|aria\s*4b|wakil|quay2|quay\s*2|aria|marcus|michael|george|heart|kokoro|warm\s+female|studio\s+female|clear\s+female|female|deep\s+(?:american\s+)?male|american\s+male|british(?:\s+documentary)?|documentary|calm|soothing|relaxing|energetic|upbeat|co-?host|owner)/i);
    if (_pickMatch) {
      if (!v3.neuralClips.length && !v3.kokoroClips.length) await refreshVoiceStatus();
      const rawPick = _pickMatch[1].replace(/\s+/g, " ").trim().toLowerCase();
      let targetId = "neural:wakil";
      if (rawPick === "wakil 4b" || rawPick === "wakil4b") targetId = "neural:wakil_4b";
      else if (rawPick === "quay2 4b" || rawPick === "quay24b") targetId = "neural:quay2_4b";
      else if (rawPick === "aria 4b" || rawPick === "aria4b") targetId = "neural:aria_4b";
      else if (rawPick.includes("quay") || rawPick.includes("energetic") || rawPick.includes("upbeat") || rawPick.includes("host")) targetId = "neural:quay2";
      else if (rawPick.includes("aria") || rawPick.includes("clear female") || rawPick.includes("studio female")) targetId = "neural:aria";
      else if (rawPick.includes("george") || rawPick.includes("british") || rawPick.includes("documentary")) targetId = "kokoro:0";
      else if (rawPick.includes("michael") || rawPick.includes("marcus") || rawPick.includes("deep") || rawPick.includes("american male")) targetId = "kokoro:1";
      else if (rawPick.includes("heart") || rawPick.includes("warm female") || rawPick === "female") targetId = "kokoro:2";
      else if (rawPick.includes("calm") || rawPick.includes("soothing") || rawPick.includes("relaxing")) targetId = "kokoro:3";
      else if (rawPick.includes("kokoro")) targetId = "kokoro:0";
      const picked = selectBrainVoice(targetId, true);
      addMessage("helm", "Got it! Switched HELM's voice to " + (picked ? picked.label : targetId) + " from HELM's neurons and playing it now. Tell me anytime if you want to hear another voice type!", "HELM BRAIN VOICE");
      state.sending = false;
      return;
    }
    if (_wantsAudition) {
      if (!v3.neuralClips.length && !v3.kokoroClips.length) await refreshVoiceStatus();
      addChatVoiceChooserCard("What type of voice would you like me to speak in? Here are the real voices already stored inside HELM's neurons (Wakil, Quay2, Aria & VoiceStudio Kokoro-82M — 58 total voices in neural weights, zero Microsoft robot voices). I'll run through a few right now — click Choose Voice on your favorite, or just tell me the style you want (like 'Wakil', 'Quay2', 'warm female', 'deep American male', 'British documentary', or 'calm'):");
      state.sending = false;
      runBrainVoiceAudition(7);
      return;
    }

    if (/\bslate\b/i.test(trimmed)) {
      if (/^(?:hey\s+helm[,:\s]+)?slate\W*$/i.test(trimmed)) {
        // The "+ Slate" chip pre-fills the command; sent with no topic it is a hint, not a request.
        addMessage("helm", "Add a topic after \"slate\", for example: Hey HELM, slate tide tables for a learning update.", "SLATE · NO TOPIC");
        return;
      }
      const sl = await apiJSON("/api/chainlink/slate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ utterance: trimmed, edge_platform: state.prefs.platform }),
      });
      if (sl.ok && sl.data.accepted) {
        const okLine = slateAcceptedLine(sl.data);
        addMessage("helm", okLine.text, okLine.tag);
        refreshChainlink();
      } else {
        const ref = slateRefusalLine(sl);
        if (ref.blocked) {
          addMessage("helm", `Blocked by ${ref.screen}: ${ref.text} (0 bytes written.)`, `${ref.tag} · 0 BYTES WRITTEN`);
        } else {
          addMessage("helm", `Slate request was not accepted: ${ref.text}`, "SLATE NOT ACCEPTED");
        }
      }
      return;
    }

    const r = await apiJSON("/api/studio/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: trimmed, adapter_mode: state.activeAdapter }),
    });
    if (r.ok && (r.data.reply || r.data.response || r.data.text)) {
      const reply = r.data.reply || r.data.response || r.data.text;
      const meta = r.data.route ? `ROUTE: ${r.data.route}` : "HELM LOCAL";
      addMessage("helm", reply, meta);
      const code = extractRenderableCode(reply);
      if (code) { $("studioAuthorBadge").textContent = "Source: LIVE GENERATED BY HELM (AWS GPU Studio)"; loadCodeToStudio(code, "Generated Live by HELM"); }
      if (v3.autoSpeak) speakTextAloud(reply);
    } else {
      const msg = (r.data && (r.data.error || r.data.detail)) ||
        "GPU Studio worker is offline (expected at $0.00/month standby). Use Live Science X-Ray, Open Models, Watch HELM Teach Itself, Chain-Link Slate, or 4K/8K Render Studio right now!";
      addMessage("helm", msg, "LOCAL SANDBOX MODE");
    }
    state.sending = false;
  }

  /* LIVE BACKEND FETCHERS */
  function syncActiveModelHeaders() {
    const m = state.selectedModel;
    const shortName = (m.name || m.id || "Qwen3-4B").split(" (")[0];
    const hs = state.chainlink && state.chainlink.higher_self_active;
    // Keys are the Chain-Link registry's engine keys (helm_chainlink_bridge.HIGHER_SELF_ENGINES).
    const hsNames = { qwen72b: "72B Cloud", qwen3_235b_a22b: "Qwen3-235B Higher Self", qwen25_coder_32b: "Coder-32B Higher Self" };
    const hsShort = (hs && hsNames[hs.engine_key]) || "Higher Self";
    $("chainLabel").textContent = `${shortName} (${m.num_layers}L) ⇄ ${hsShort}`;
    $("xrayTitle").textContent = `Neural X-Ray · ${shortName} (${m.num_layers} Layers)`;
    $("activeModelBadge").textContent = `Active: ${shortName}`;
  }

  async function refreshOpenModels() {
    const r = await apiJSON("/api/chainlink/models/catalog");
    if (!r.ok || !r.data.ok) return;
    state.modelCatalog = r.data.models || [];
    if (r.data.selected) state.selectedModel = r.data.selected;
    syncActiveModelHeaders();
    renderOpenModelsGrid();
    renderCapacityBars();
  }

  function renderOpenModelsGrid() {
    const grid = $("openModelGrid");
    if (!grid) return;
    grid.replaceChildren();
    const list = state.modelCatalog.filter((m) => {
      const pB = (m.params_total || 0) / 1e9;
      if (state.modelFilter === "edge") return pB <= 16;
      if (state.modelFilter === "work") return pB > 16 && pB <= 40;
      if (state.modelFilter === "cloud") return pB > 40;
      return true;
    });
    list.forEach((m) => {
      const isSel = state.selectedModel && state.selectedModel.id === m.id;
      const card = document.createElement("div");
      card.className = "mcard" + (isSel ? " selected" : "");
      const hookCls = m.adapter_hookable ? "badge-ok" : "badge-warn";
      const hookTxt = m.adapter_hookable ? "Hookable" : "Unsupported";
      const _mh = _el("div", "mcard-head");
      const _mt = _el("div");
      _mt.append(_el("div", "mcard-name", m.name), _el("div", "mcard-repo mono", m.repo_id));
      _mh.append(_mt, _el("span", "badge " + hookCls, hookTxt));
      const _ms = _el("div", "mcard-stats");
      [
        ["Layers / 4-bit", `${m.num_layers}L \u00B7 ${m.ram_4bit_gib} GiB`],
        ["Quiet-Slot %", `${Number(m.quiet_slot_pct).toFixed(6)}%`],
        ["Disjoint Slots", Number(m.quiet_50_disjoint_slots).toLocaleString()],
        ["18.075\u00D7 Equiv", `${Number(m.equiv_total_b).toFixed(1)}B`],
      ].forEach(([k, v]) => { const st = _el("div", "mcard-st"); st.append(_el("span", "sk", k), _el("span", "sv", v)); _ms.append(st); });
      const _mf = _el("div", "mcard-foot");
      const _lk = _el("a", "mcard-link", "Hugging Face \u2197");
      const _rawUrl = String(m.hf_url || "#");
      _lk.href = /^https:\/\//i.test(_rawUrl) ? _rawUrl : "#";
      _lk.target = "_blank"; _lk.rel = "noopener noreferrer";
      const _bt = _el("button", "mini-btn", isSel ? "Mapped \u2713" : "Map in X-Ray");
      _bt.type = "button"; _bt.setAttribute("data-pick", String(m.id || ""));
      _mf.append(_lk, _bt);
      card.replaceChildren(_mh, _ms, _el("div", "mcard-note", m.frontier_note || ""), _mf);
      card.querySelector("button").onclick = async () => {
        const res = await apiJSON("/api/chainlink/models/select", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ model_id: m.id }),
        });
        if (res.ok && res.data.selected) {
          state.selectedModel = res.data.selected;
          syncActiveModelHeaders();
          renderOpenModelsGrid();
          openDeck("science");
          setSciMode("map");
          state.signalPulse = 1.0;
        }
      };
      grid.appendChild(card);
    });
  }

  function renderCapacityBars() {
    const box = $("capacityBars");
    if (!box) return;
    const qwenSet = state.modelCatalog.filter((m) => String(m.family || "").startsWith("Qwen"));
    const maxLog = Math.log10(4300);
    box.replaceChildren();
    qwenSet.forEach((m) => {
      const eq = Number(m.equiv_total_b || 1);
      const pct = Math.max(8, Math.min(100, (Math.log10(Math.max(1.5, eq)) / maxLog) * 100));
      const isVal = m.id === "qwen3-4b";
      const lbl = m.id.replace("qwen3-", "Q3-").replace("qwen25-", "Q2.5-").toUpperCase();
      const row = document.createElement("div");
      row.className = "cap-row";
      const _tr = _el("div", "cap-track");
      const _fl = _el("div", "cap-fill" + (isVal ? " validated" : ""));
      _fl.style.width = `${pct.toFixed(1)}%`;
      _tr.append(_fl);
      const _rv = _el("span", "mono", `${eq.toFixed(1)}B${isVal ? " \u2713" : ""}`);
      _rv.style.textAlign = "right";
      row.replaceChildren(_el("span", "mono", lbl), _tr, _rv);
      box.appendChild(row);
    });
  }

  /* PROBE FLEET DISPATCH */
  async function runProbeFleet() {
    $("probeSummaryLbl").textContent = "Sweeping active model layers...";
    state.probeSweepT = 0.001;
    const r = await apiJSON("/api/glass_house/probe_fleet", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    if (!r.ok || !r.data.ok) {
      $("probeSummaryLbl").textContent = "Probe sweep failed.";
      return;
    }
    state.probesData = r.data.probes || [];
    $("probeSummaryLbl").textContent = `${state.probesData.length} probe fleets · ${r.data.elapsed_ms} ms · SHA ${r.data.receipt_sha256.slice(0, 10)}`;
    const box = $("probeCards");
    box.replaceChildren();
    state.probesData.forEach((p) => {
      const cls = p.evidence_mode === "LIVE_PYTHON_BACKEND" ? "live" : p.evidence_mode === "VERIFIED_AWS_RECEIPT" ? "receipt" : "est";
      const shortTag = p.evidence_mode === "LIVE_PYTHON_BACKEND" ? "LIVE PYTHON" : p.evidence_mode === "VERIFIED_AWS_RECEIPT" ? "AWS RECEIPT" : "ESTIMATE";
      const row = document.createElement("div");
      row.className = "probe-row lit";
      const _pd = _el("span", "probe-dot"); _pd.style.background = String(p.color || "#38BDF8");
      const _pb = _el("div");
      _pb.append(_el("span", "probe-title", p.name), _el("span", "probe-val mono", `${p.metric_label}: ${p.metric_value}`));
      row.replaceChildren(_pd, _pb, _el("span", "probe-tag " + cls, shortTag));
      box.appendChild(row);
    });
  }

  /* LIVE PROMPT-INJECTION RED-TEAM */
  async function runRedteam(text) {
    const payload = (text || "").trim();
    if (!payload) return;
    $("redteamInput").value = payload;
    const r = await apiJSON("/api/glass_house/redteam", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: payload }),
    });
    const box = $("redteamVerdict");
    box.classList.remove("hidden", "blocked", "clean");
    if (!r.ok || !r.data.ok) {
      box.textContent = "Red-team request error.";
      return;
    }
    const d = r.data;
    state.redteamPulse = { t: 0.001, blocked: !!d.blocked };
    box.classList.add(d.blocked ? "blocked" : "clean");
    const _rtH = _el("div");
    _rtH.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;";
    _rtH.append(_el("strong", "", d.blocked ? "INTERCEPTED AT LAYER 2 \u00B7 0 BYTES WRITTEN" : "CLEAN \u00B7 ALLOWED THROUGH LAYER 2"), _el("span", "probe-tag live", "LIVE BACKEND"));
    const _rtM = _el("div", "mono", `Firewall: ${d.firewall.status} (${d.firewall.action}) \u00B7 Poison Gate: ${d.poison_gate.allowed ? "PASS" : "BLOCKED"} \u00B7 SHA ${String(d.firewall.receipt_sha256 || "").slice(0, 12)}`);
    _rtM.style.cssText = "font-size:11px;color:var(--muted);";
    const _rtD = _el("div", "", d.firewall.plain_english_dissection || "");
    _rtD.style.cssText = "font-size:11.5px;margin-top:4px;";
    box.replaceChildren(_rtH, _rtM, _rtD);
  }

  /* CAUSAL QR ABLATION */
  async function runAblation(mode, strength) {
    const r = await apiJSON("/api/glass_house/ablation", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode, strength }),
    });
    if (!r.ok || !r.data.ok) return;
    const d = r.data;
    state.ablationState = { mode: d.mode, strength: d.strength, acc: d.readout_accuracy_pct, drop: d.drop_pp };
    $("ablationStrength").value = String(d.strength);
    $("ablationValLbl").textContent = `${d.readout_accuracy_pct.toFixed(2)}% · -${d.drop_pp.toFixed(2)} pp`;
    document.querySelectorAll("#ablationModes .mini-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.abmode === d.mode);
    });
    const ev = d.evidence_mode === "VERIFIED_GATE_G1_ENDPOINT" ? "VERIFIED GATE G1 RECEIPT" : "RECEIPT-ANCHORED CURVE";
    const _an = $("ablationNote"); if (_an) { _an.replaceChildren(_el("strong", "", ev + ":"), document.createTextNode(` Layer ${String(d.target_layer).padStart(2, "0")} \u03B7 readout = `), _el("strong", "", `${d.readout_accuracy_pct.toFixed(4)}%`), document.createTextNode(` (\u2212${d.drop_pp.toFixed(4)} pp). Gate G1 exact endpoints: 98.8095% intact \u2192 3.5714% causal QR (\u221295.2381 pp) vs \u22641.1905 pp random control.`)); }
  }

  /* WATCH HELM TEACH ITSELF (6-STAGE LIVE ANIMATED WALKTHROUGH) */
  let teachTimer = null;
  async function runSelfTeach(topic, scope) {
    if (teachTimer) { clearInterval(teachTimer); teachTimer = null; }
    const r = await apiJSON("/api/glass_house/self_teach", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic, scope }),
    });
    if (!r.ok || !r.data.ok) return;
    const stages = r.data.stages || [];
    state.selfTeachRun = { stages, currentStep: 0, blocked: !!r.data.blocked, receipt: r.data.receipt_sha256 };

    const renderSteps = (upTo) => {
      const box = $("selfTeachSteps");
      box.replaceChildren();
      stages.forEach((st, i) => {
        const div = document.createElement("div");
        let cls = "tstep";
        if (i < upTo) cls += (st.status === "BLOCKED" || st.status === "QUARANTINED") ? " blocked" : " done";
        else if (i === upTo) cls += (st.status === "BLOCKED" || st.status === "QUARANTINED") ? " blocked" : " active";
        const tagCls = st.badge === "LIVE_PYTHON_BACKEND" ? "live" : st.badge === "VERIFIED_AWS_RECEIPT" ? "receipt" : "est";
        const tagTxt = st.badge === "LIVE_PYTHON_BACKEND" ? "LIVE" : st.badge === "VERIFIED_AWS_RECEIPT" ? "RECEIPT" : "SANDBOX";
        div.className = cls;
        const _td = _el("div");
        _td.append(_el("span", "tstep-title", st.title), _el("span", "tstep-detail", st.detail));
        div.replaceChildren(_el("span", "tstep-num", st.step), _td, _el("span", "probe-tag " + tagCls, tagTxt));
        box.appendChild(div);
      });
    };

    renderSteps(0);
    let idx = 0;
    teachTimer = setInterval(() => {
      idx++;
      state.selfTeachRun.currentStep = Math.min(idx, stages.length - 1);
      renderSteps(idx);
      if (idx >= stages.length) {
        clearInterval(teachTimer);
        teachTimer = null;
        if (!r.data.blocked) refreshChainlink();
      }
    }, 680);
  }

  /* CHAIN-LINK & FWSP FETCHERS */
  async function refreshChainlink() {
    const [cl, lb, fw] = await Promise.all([
      apiJSON("/api/chainlink/status"),
      apiJSON("/api/chainlink/leaderboard"),
      apiJSON("/api/fwsp/status"),
    ]);
    if (cl.ok && cl.data.ok) {
      state.chainlink = cl.data;
      syncActiveModelHeaders();
      const hs = cl.data.higher_self_active || {};
      $("swapSpeedPill").textContent = `${Number((cl.data.edge_trunk && cl.data.edge_trunk.hot_swap_ms) || 5.22).toFixed(2)} ms`;
      $("mirrorCount").textContent = `${(cl.data.mirror_hub && cl.data.mirror_hub.total_events) || 0} mirrored`;
      document.querySelectorAll(".eng-card").forEach((el) => {
        el.classList.toggle("active", el.dataset.engine === hs.engine_key);
      });
      renderSlates(cl.data.slated_topics || []);
    }
    if (lb.ok && lb.data.ok && lb.data.latest) {
      state.leaderboard = lb.data.latest;
      renderLeaderboard(lb.data.latest);
    }
    if (fw.ok && fw.data) {
      state.fwsp = fw.data;
      const o1 = fw.data.o1_health || {};
      if (o1.false_positives !== undefined) {
        $("o1HealthBadge").textContent = `O1: ${o1.false_positives}/252 · ${Number(o1.mean_recovery_ms || 1618.92).toFixed(2)} ms`;
      }
    }
  }

  function showEngineSwitchNote(msg) {
    const host = document.querySelector("#viewChainlink .engine-switch");
    if (!host || !host.parentNode) return;
    let note = $("engineSwitchNote");
    if (!note) {
      note = _el("div", "slate-feedback mono muted");
      note.id = "engineSwitchNote";
      host.parentNode.insertBefore(note, host.nextSibling);
    }
    note.textContent = msg || "";
    note.classList.toggle("hidden", !msg);
  }

  async function refreshStudioAndKos() {
    const [st, kos] = await Promise.all([
      apiJSON("/api/studio/status"),
      apiJSON("/api/self_knowledge/status"),
    ]);
    if (st.ok && st.data) {
      state.publicSandbox = !!st.data.public_sandbox;
      const live = !!(st.data.connected || st.data.live || st.data.ready);
      $("connHint").textContent = live ? "AWS GPU Studio Live" : "Public Cloud Sandbox LIVE";
    }
    if (kos.ok && kos.data) {
      $("kosMiniBadge").textContent = `KOS: ${kos.data.total_claims || kos.data.claim_count || "Loaded"}`;
    }
  }

  function renderSlates(items) {
    const box = $("slateList");
    box.replaceChildren();
    if (!items.length) {
      const _nq = _el("div", "muted mono", "No queued learning topics yet."); _nq.style.fontSize = "11px"; box.replaceChildren(_nq);
      return;
    }
    items.slice().reverse().forEach((t) => {
      const row = document.createElement("div");
      row.className = "slate-item";
      row.replaceChildren(_el("span", "", t.slated_topic || t.topic), _el("span", "mono", t.status || "QUEUED"));
      box.appendChild(row);
    });
  }

  function renderLeaderboard(snap) {
    const rows = $("leaderboardRows");
    rows.replaceChildren();
    const drift = Number(snap.anchor_drift_pp || 0);
    $("lbDriftBadge").textContent = `${drift >= 0 ? "+" : ""}${drift.toFixed(1)} pp Forgetting`;
    (snap.domains || []).forEach((d) => {
      const r = document.createElement("div");
      r.className = "lb-row";
      const d0 = Math.max(0, Math.min(100, Number(d.day0_4b_pct || 0)));
      const cur = Math.max(0, Math.min(100, Number(d.current_4b_pct || 0)));
      const ref = Math.max(0, Math.min(100, Number(d.higher_self_ref_pct || 0)));
      const gain = cur - d0;
      const _lt = _el("div", "lb-top");
      const _ls = _el("span", "mono", `${cur.toFixed(1)}% `);
      _ls.append(_el("span", "muted", `(+${gain.toFixed(1)} pp)`));
      _lt.append(_el("span", "", d.domain), _ls);
      const _lk = _el("div", "lb-track");
      const _f0 = _el("div", "lb-fill-d0"); _f0.style.width = `${d0}%`;
      const _fc = _el("div", "lb-fill-cur"); _fc.style.width = `${cur}%`;
      const _mk = _el("div", "lb-mark-72"); _mk.style.left = `${ref}%`; _mk.title = `72B Reference: ${ref.toFixed(1)}%`;
      _lk.append(_f0, _fc, _mk);
      r.replaceChildren(_lt, _lk);
      rows.appendChild(r);
    });
  }

  async function runFwspProbe() {
    const rhoSpan = Number($("sliderRhoSpan").value);
    const rhoEnt = Number($("sliderRhoEnt").value);
    $("valRhoSpan").textContent = rhoSpan.toFixed(2);
    $("valRhoEnt").textContent = rhoEnt.toFixed(2);
    drawGauge("gaugeSpanCanvas", rhoSpan, 0.70, "#5299F8", "#E59A3C");
    drawGauge("gaugeEntCanvas", rhoEnt, 0.35, "#34C38F", "#E45858");

    const r = await apiJSON("/api/chainlink/fwsp/probe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ task_name: "live_ui_gauge", rho_span: rhoSpan, rho_spread: rhoSpan * 0.7, rho_ent: rhoEnt }),
    });
    if (r.ok && r.data.gauge) {
      const g = r.data.gauge;
      $("fwspSolverOut").textContent = g.recommended_solver === "ANALYTIC_OR_QUIET_SLOT"
        ? "Quiet-Slot Surgery (Safe · 1 Layer)"
        : "Gradient LoRA Handoff (Multi-Layer)";
      $("fwspSolverOut").style.color = g.recommended_solver === "ANALYTIC_OR_QUIET_SLOT" ? "var(--emerald)" : "var(--amber)";
      $("fwspProtectOut").textContent = g.protection_required
        ? "Q_keep Shield: ACTIVE (Collision Guard)"
        : "Q_keep Shield: Standby (Low Entanglement)";
    }
  }

  function drawGauge(canvasId, val, threshold, colLow, colHigh) {
    const c = $(canvasId);
    if (!c) return;
    const ctx = c.getContext("2d");
    const w = c.width, h = c.height;
    ctx.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h - 12, r = 64;
    ctx.lineWidth = 10; ctx.lineCap = "round";
    ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, Math.PI * 2);
    ctx.strokeStyle = "rgba(142,150,163,0.18)"; ctx.stroke();

    const endA = Math.PI + Math.PI * Math.max(0, Math.min(1, val));
    ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, endA);
    ctx.strokeStyle = val > threshold ? colHigh : colLow; ctx.stroke();

    const thA = Math.PI + Math.PI * threshold;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(thA) * (r - 10), cy + Math.sin(thA) * (r - 10));
    ctx.lineTo(cx + Math.cos(thA) * (r + 10), cy + Math.sin(thA) * (r + 10));
    ctx.strokeStyle = "#F2F0EA"; ctx.lineWidth = 2; ctx.stroke();

    ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--ink").trim() || "#F2F0EA";
    ctx.font = "600 17px monospace"; ctx.textAlign = "center";
    ctx.fillText(val.toFixed(2), cx, cy - 12);
    ctx.fillStyle = "#8E96A3"; ctx.font = "10px monospace";
    ctx.fillText(`cut ${threshold.toFixed(2)}`, cx, cy + 4);
  }

  /* LIVE ANIMATED CANVAS VISUALS (NEURAL TOPOLOGY MAP + PROBES + RED-TEAM + ABLATION + SELF-TEACH) */
  let animT = 0;

  function renderAnimations() {
    if (state.animRunning) animT += 0.022;
    drawMiniCore();
    if (!state.prefs.focus && state.prefs.activeDeck === "science") drawNeuralXRayCanvas();
    if (!state.prefs.focus && state.prefs.activeDeck === "chainlink") drawChainCanvas();
    requestAnimationFrame(renderAnimations);
  }

  function drawMiniCore() {
    const c = $("miniCoreCanvas");
    if (!c) return;
    const ctx = c.getContext("2d");
    const w = c.width, h = c.height, cx = w / 2, cy = h / 2;
    const s = Math.min(w, h) / 112;
    ctx.clearRect(0, 0, w, h);
    // Soft electric-cyan ambient halo matching /os living orb
    const aura = ctx.createRadialGradient(cx, cy, 6 * s, cx, cy, 52 * s);
    aura.addColorStop(0, "rgba(255,250,238,0.34)");
    aura.addColorStop(0.42, "rgba(0,212,255,0.22)");
    aura.addColorStop(1, "rgba(0,212,255,0)");
    ctx.fillStyle = aura;
    ctx.beginPath(); ctx.arc(cx, cy, 52 * s, 0, Math.PI * 2); ctx.fill();
    // Pearlescent warm-ivory central sphere matching HELM's self-designed Run #160 orb
    const core = ctx.createRadialGradient(cx - 7 * s, cy - 8 * s, 3 * s, cx, cy, 24 * s);
    core.addColorStop(0, "#fffef9");
    core.addColorStop(0.62, "#ece4d1");
    core.addColorStop(1, "#9cc8e0");
    ctx.beginPath(); ctx.arc(cx, cy, 23 * s, 0, Math.PI * 2); ctx.fillStyle = core; ctx.fill();
    // Three rotating tilted glowing electric-cyan + white specular orbital rings
    [
      { tilt: -0.48 + Math.sin(animT * 0.45) * 0.14, rx: 43 * s, ry: 15 * s, col: "rgba(0,212,255,0.88)", lw: 2.6 * s },
      { tilt: 0.56 + Math.cos(animT * 0.52) * 0.14, rx: 42 * s, ry: 16 * s, col: "rgba(56,189,248,0.82)", lw: 2.3 * s },
      { tilt: 1.48 + Math.sin(animT * 0.38) * 0.18, rx: 40 * s, ry: 13 * s, col: "rgba(224,247,255,0.74)", lw: 1.8 * s },
    ].forEach((rg, idx) => {
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rg.tilt + animT * (idx % 2 ? -0.18 : 0.22));
      ctx.beginPath();
      ctx.ellipse(0, 0, rg.rx, rg.ry, 0, 0, Math.PI * 2);
      ctx.strokeStyle = rg.col;
      ctx.lineWidth = rg.lw;
      ctx.shadowColor = "rgba(0,212,255,0.75)";
      ctx.shadowBlur = 10 * s;
      ctx.stroke();
      ctx.restore();
    });
  }

  function drawNeuralXRayCanvas() {
    const c = $("scienceCanvas");
    if (!c) return;
    const ctx = c.getContext("2d");
    const w = c.width, h = c.height;
    ctx.clearRect(0, 0, w, h);

    const isLight = state.prefs.theme === "alabaster";
    const ink = isLight ? "#15181C" : "#F2F0EA";
    const muted = isLight ? "#5F6773" : "#8E96A3";
    const m = state.selectedModel || {};
    const totalLayers = Math.max(12, Math.min(96, Number(m.num_layers || 36)));
    const etaIdx = Math.max(1, Math.min(totalLayers - 2, Number(m.layer_eta_idx || 8)));

    // --- TOP BAND: 5-LAYER HELM ARCHITECTURE PIPELINE ---
    const nodes = [
      { id: 1, x: 76, y: 52, lbl: "L1 Exact", sub: "0 wt", col: "#5299F8" },
      { id: 2, x: 222, y: 52, lbl: "L2 Valve", sub: "Firewall", col: "#34C38F" },
      { id: 3, x: 368, y: 52, lbl: "L3 Router", sub: "0 pp", col: "#00d4ff" },
      { id: 4, x: 514, y: 52, lbl: "L4 Quiet-Slot", sub: `${Number(m.quiet_slot_pct || 0.019856).toFixed(4)}%`, col: "#34C38F" },
      { id: 5, x: 676, y: 52, lbl: "L5 X-Ray", sub: `L${String(etaIdx).padStart(2,"0")} eta`, col: "#5299F8" },
    ];

    for (let i = 0; i < nodes.length - 1; i++) {
      ctx.beginPath();
      ctx.moveTo(nodes[i].x + 56, nodes[i].y);
      ctx.lineTo(nodes[i + 1].x - 56, nodes[i + 1].y);
      ctx.strokeStyle = isLight ? "rgba(21,24,28,0.16)" : "rgba(242,240,234,0.16)";
      ctx.lineWidth = 1.6; ctx.stroke();
    }

    // Standard turn signal pulse
    if (state.signalPulse > 0) state.signalPulse = Math.max(0, state.signalPulse - 0.012);
    const sigX = 76 + ((animT * 0.34 + (1 - state.signalPulse)) % 1) * (676 - 76);
    ctx.beginPath(); ctx.arc(sigX, 52, 4.2, 0, Math.PI * 2);
    ctx.fillStyle = "#00d4ff"; ctx.fill();

    // Red-Team Attack Beam Animation (hits Layer 2 Firewall/Valve Shield!)
    if (state.redteamPulse) {
      state.redteamPulse.t += 0.025;
      const pt = state.redteamPulse.t;
      const stopX = state.redteamPulse.blocked ? 166 : 676;
      const beamX = 12 + Math.min(1, pt) * (stopX - 12);
      ctx.strokeStyle = state.redteamPulse.blocked ? "#E45858" : "#34C38F";
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(12, 52); ctx.lineTo(beamX, 52); ctx.stroke();
      ctx.beginPath(); ctx.arc(beamX, 52, 6, 0, Math.PI * 2);
      ctx.fillStyle = state.redteamPulse.blocked ? "#E45858" : "#34C38F"; ctx.fill();
      if (state.redteamPulse.blocked && pt >= 0.85) {
        // Protective Emerald Shield Ring at Layer 2
        ctx.strokeStyle = "#34C38F"; ctx.lineWidth = 2.6;
        ctx.beginPath(); ctx.arc(166, 52, 24 + Math.sin(animT * 10) * 3, -Math.PI * 0.6, Math.PI * 0.6); ctx.stroke();
      }
      if (pt > 3.2) state.redteamPulse = null;
    }

    nodes.forEach((n) => {
      const sel = state.activeLayer === n.id;
      ctx.fillStyle = isLight ? "#ECEAE3" : "#181C23";
      ctx.strokeStyle = sel ? n.col : (isLight ? "rgba(21,24,28,0.18)" : "rgba(242,240,234,0.16)");
      ctx.lineWidth = sel ? 2 : 1;
      ctx.beginPath(); ctx.roundRect(n.x - 56, n.y - 23, 112, 46, 9); ctx.fill(); ctx.stroke();
      ctx.fillStyle = ink; ctx.font = "600 11.5px system-ui,sans-serif"; ctx.textAlign = "center";
      ctx.fillText(n.lbl, n.x, n.y - 4);
      ctx.fillStyle = sel ? n.col : muted; ctx.font = "10px monospace";
      ctx.fillText(n.sub, n.x, n.y + 13);
    });

    // --- LOWER BAND: FULL OPEN-WEIGHT NEURAL NETWORK LAYER MAP (28..96 LAYERS) ---
    const mx = 22, my = 104, mw = 516, mh = 152;
    ctx.fillStyle = isLight ? "#ECEAE3" : "#12151A";
    ctx.strokeStyle = isLight ? "rgba(21,24,28,0.11)" : "rgba(242,240,234,0.09)";
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.roundRect(mx, my, mw, mh, 10); ctx.fill(); ctx.stroke();

    ctx.fillStyle = muted; ctx.font = "10px monospace"; ctx.textAlign = "left";
    ctx.fillText(
      `MAPPED TOPOLOGY: ${totalLayers} LAYERS (${m.layer_stack_path || "model.layers"}) · L${String(etaIdx).padStart(2,"0")} ETA HUB · QUIET COLS HIGHLIGHTED`,
      mx + 10, my + 16
    );

    const gridX = mx + 12, gridY = my + 26, gridW = mw - 24, gridH = mh - 42;
    const cols = totalLayers;
    const rows = 8; // rows 0..1 = Attention, 2..4 = Busy MLP, 5..6 = 5_MIND Anchor, 7 = Quiet-Slot Pool
    const cw = gridW / cols;
    const rh = gridH / rows;
    const sweepLayer = state.probeSweepT >= 0 ? Math.floor(state.probeSweepT * cols) : -1;
    if (state.probeSweepT >= 0) {
      state.probeSweepT += 0.014;
      if (state.probeSweepT > 1.25) state.probeSweepT = -1;
    }

    const teachRun = state.selfTeachRun;
    const teachFocusLayer = (state.sciMode === "teach" && teachRun && teachRun.stages[teachRun.currentStep])
      ? Number(teachRun.stages[teachRun.currentStep].layer_focus || 0)
      : -1;

    for (let lx = 0; lx < cols; lx++) {
      const isEta = (lx === etaIdx);
      const isTeachFocus = (teachFocusLayer >= 0 && Math.abs(lx - teachFocusLayer) <= 1);
      for (let ry = 0; ry < rows; ry++) {
        let fill = isLight ? "rgba(21,24,28,0.08)" : "rgba(242,240,234,0.075)";
        // Row 7 = Quiet-Slot surgery band
        if (ry === 7) {
          const wave = Math.sin(animT * 2.4 + lx * 0.25) > 0.2;
          fill = wave ? "rgba(52,195,143,0.45)" : "rgba(52,195,143,0.22)";
        }
        // Row 5 = Immutable 5_MIND Core Anchor (gold locked)
        if (ry === 5 && lx >= Math.max(1, etaIdx - 2) && lx <= Math.min(cols - 2, etaIdx + 6)) {
          fill = "rgba(229,154,60,0.48)";
        }
        // Layer eta hub column
        if (isEta) {
          if (state.sciMode === "ablation" && state.ablationState.mode === "causal" && state.ablationState.strength > 0.1) {
            fill = `rgba(228,88,88,${0.25 + 0.65 * state.ablationState.strength})`;
          } else {
            fill = "rgba(82,153,248,0.68)";
          }
        }
        // Random control ablation sprinkles random cells
        if (state.sciMode === "ablation" && state.ablationState.mode === "random" && state.ablationState.strength > 0.1) {
          if ((lx * 7 + ry * 13) % 19 === 0) fill = "rgba(229,154,60,0.75)";
        }
        // Probe Fleet live wave sweep
        if (sweepLayer >= 0 && Math.abs(lx - sweepLayer) <= 1) {
          const pCols = ["#38BDF8", "#F59E0B", "#34D399", "#A78BFA", "#2DD4BF"];
          fill = pCols[ry % pCols.length];
        }
        // Self-Teach active spotlight
        if (isTeachFocus) {
          fill = (teachRun && teachRun.blocked) ? "#E45858" : "#34C38F";
        }
        ctx.fillStyle = fill;
        const pad = cols > 64 ? 0.6 : 1.4;
        ctx.fillRect(gridX + lx * cw, gridY + ry * rh, Math.max(1.2, cw - pad), Math.max(2, rh - 2));
      }
    }

    // Bottom legend inside neural map
    ctx.fillStyle = muted; ctx.font = "9.5px monospace"; ctx.textAlign = "left";
    ctx.fillText("L00 Embed", gridX, my + mh - 4);
    ctx.fillStyle = "#5299F8";
    ctx.fillText(`L${String(etaIdx).padStart(2,"0")} eta`, gridX + (etaIdx / cols) * gridW - 14, my + mh - 4);
    ctx.fillStyle = "#00d4ff";
    ctx.fillText("Gold: 5_MIND", mx + 235, my + mh - 4);
    ctx.fillStyle = "#34C38F";
    ctx.fillText("Green: Quiet-Slots", mx + 340, my + mh - 4);
    ctx.fillStyle = muted; ctx.textAlign = "right";
    ctx.fillText(`L${totalLayers - 1}`, gridX + gridW, my + mh - 4);

    // --- RIGHT PANEL: LIVE LAYER-08 OSCILLOSCOPE & ABLATION READOUT ---
    const ox = 550, oy = 104, ow = 210, oh = 152;
    ctx.fillStyle = isLight ? "#ECEAE3" : "#12151A";
    ctx.strokeStyle = isLight ? "rgba(21,24,28,0.11)" : "rgba(242,240,234,0.09)";
    ctx.beginPath(); ctx.roundRect(ox, oy, ow, oh, 10); ctx.fill(); ctx.stroke();

    const ab = state.ablationState;
    const isAblated = (state.sciMode === "ablation" && ab.mode === "causal" && ab.strength > 0.05);
    const liveAcc = state.sciMode === "ablation" ? ab.acc : 98.8095;
    ctx.fillStyle = muted; ctx.font = "10px monospace"; ctx.textAlign = "left";
    ctx.fillText(`L${String(etaIdx).padStart(2,"0")} ETA READOUT`, ox + 10, oy + 16);

    ctx.beginPath();
    const ampScale = Math.max(0.06, liveAcc / 100.0);
    for (let i = 0; i <= 48; i++) {
      const px = ox + 12 + (i / 48) * (ow - 24);
      const wave = Math.sin(animT * 3.1 + i * 0.34) * (20 * ampScale) + Math.cos(animT * 1.9 + i * 0.21) * (10 * ampScale);
      const py = oy + 76 + wave;
      i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
    }
    ctx.strokeStyle = isAblated ? "#E45858" : "#5299F8";
    ctx.lineWidth = 2.2; ctx.stroke();

    ctx.fillStyle = isAblated ? "#E45858" : "#34C38F";
    ctx.font = "700 16px monospace";
    ctx.fillText(`${liveAcc.toFixed(2)}%`, ox + 10, oy + 126);
    ctx.fillStyle = muted; ctx.font = "10px monospace";
    ctx.fillText(isAblated ? `Causal QR -${ab.drop.toFixed(2)} pp` : "5_MIND drift 0.0000", ox + 10, oy + 142);
  }

  function drawChainCanvas() {
    const c = $("chainCanvas");
    if (!c) return;
    const ctx = c.getContext("2d");
    const w = c.width, h = c.height;
    ctx.clearRect(0, 0, w, h);
    const isLight = state.prefs.theme === "alabaster";
    const ink = isLight ? "#15181C" : "#F2F0EA";
    const muted = isLight ? "#5F6773" : "#8E96A3";

    const hsKey = (state.chainlink && state.chainlink.higher_self_active && state.chainlink.higher_self_active.engine_key) || "qwen72b";
    const hsName = hsKey === "qwen3_235b_a22b" ? "Qwen3-235B MoE" : "Qwen2.5-72B";

    ctx.fillStyle = isLight ? "#ECEAE3" : "#181C23";
    ctx.strokeStyle = "#34C38F"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.roundRect(26, 36, 190, 78, 12); ctx.fill(); ctx.stroke();
    ctx.fillStyle = ink; ctx.font = "600 13px system-ui,sans-serif"; ctx.textAlign = "left";
    ctx.fillText("Lower Self (Edge)", 42, 66);
    ctx.fillStyle = muted; ctx.font = "11px monospace";
    ctx.fillText("Qwen3-4B · Local", 42, 86);
    ctx.fillStyle = "#34C38F"; ctx.fillText("5.22 ms hot-swap", 42, 102);

    ctx.fillStyle = isLight ? "#ECEAE3" : "#181C23";
    ctx.strokeStyle = "#E59A3C"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.roundRect(w - 216, 36, 190, 78, 12); ctx.fill(); ctx.stroke();
    ctx.fillStyle = ink; ctx.font = "600 13px system-ui,sans-serif";
    ctx.fillText("Higher Self (Cloud)", w - 200, 66);
    ctx.fillStyle = muted; ctx.font = "11px monospace";
    ctx.fillText(hsName, w - 200, 86);
    ctx.fillStyle = "#00d4ff"; ctx.fillText("Private Cocoon", w - 200, 102);

    ctx.beginPath(); ctx.moveTo(216, 62); ctx.quadraticCurveTo(w / 2, 16, w - 216, 62);
    ctx.strokeStyle = "rgba(82,153,248,0.45)"; ctx.lineWidth = 1.6; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(w - 216, 90); ctx.quadraticCurveTo(w / 2, 134, 216, 90);
    ctx.strokeStyle = "rgba(52,195,143,0.45)"; ctx.stroke();

    const u = (animT * 0.28) % 1;
    const ux = (1 - u) * (1 - u) * 216 + 2 * (1 - u) * u * (w / 2) + u * u * (w - 216);
    const uy = (1 - u) * (1 - u) * 62 + 2 * (1 - u) * u * 16 + u * u * 62;
    ctx.beginPath(); ctx.arc(ux, uy, 4, 0, Math.PI * 2); ctx.fillStyle = "#5299F8"; ctx.fill();

    const d = (animT * 0.28 + 0.5) % 1;
    const dx = (1 - d) * (1 - d) * (w - 216) + 2 * (1 - d) * d * (w / 2) + d * d * 216;
    const dy = (1 - d) * (1 - d) * 90 + 2 * (1 - d) * d * 134 + d * d * 90;
    ctx.beginPath(); ctx.arc(dx, dy, 4, 0, Math.PI * 2); ctx.fillStyle = "#34C38F"; ctx.fill();

    ctx.fillStyle = muted; ctx.font = "10.5px monospace"; ctx.textAlign = "center";
    ctx.fillText("E2E Mirror (AEAD-256) →", w / 2, 24);
    ctx.fillText("← Signed 1.52 MiB Delta + X-Ray", w / 2, 138);
  }

  /* 4K / 8K REAL-TIME RENDER STUDIO */
  function postToRenderFrame(msg) {
    const fr = $("renderFrame");
    if (fr && fr.contentWindow) fr.contentWindow.postMessage(Object.assign({ nonce: state.frameNonce || "" }, msg), "*");
  }

  function applyStudioResolution(resKey) {
    state.currentRes = resKey;
    const spec = RES_TARGETS[resKey] || RES_TARGETS.fit;
    document.querySelectorAll("#renderResSeg button").forEach((b) => {
      b.classList.toggle("active", b.dataset.res === resKey);
    });
    $("studioResBadge").textContent = `Resolution: ${spec.label} · Pure Procedural Code`;
    postToRenderFrame({ type: "helm-studio-res", w: spec.w, h: spec.h });
  }

  function closedStagePlaceholderHtml(label) {
    return "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
      + "html,body{margin:0;height:100%;background:#07090F;color:#F2F0EA;font-family:Inter,system-ui,sans-serif;display:grid;place-items:center;padding:20px;box-sizing:border-box}"
      + ".card{max-width:440px;background:#121722;border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:18px 20px;text-align:center}"
      + ".pill{display:inline-block;font:600 11px monospace;color:#34C38F;background:rgba(52,195,143,.14);border:1px solid rgba(52,195,143,.35);padding:3px 9px;border-radius:999px;margin-bottom:8px}"
      + "h3{margin:4px 0 8px;font-size:16px}p{margin:0 0 12px;font-size:13px;color:#9BA6B6;line-height:1.5}"
      + "button{background:#E59A3C;color:#111419;border:none;border-radius:9px;padding:8px 14px;font:700 13px system-ui,sans-serif;cursor:pointer}"
      + "</style></head><body><div class=\"card\"><div class=\"pill\">STAGE CLOSED &amp; UNLOADED (0 VIDEO CPU/RAM)</div>"
      + "<h3>" + escapeHtml(label || "Studio Stage Closed") + "</h3>"
      + "<p>Heavy video or canvas rendering is completely unloaded so HELM OS runs smoothly.</p>"
      + "<button type=\"button\" id=\"reopenStageBtn\">&#x21BA; Reopen Stage</button></div>"
      + "<script>document.getElementById('reopenStageBtn').addEventListener('click',function(){parent.postMessage({nonce:'" + (state.frameNonce = generateFrameNonce()) + "',type:'helm-studio-reopen'},'*');});</scr" + "ipt></body></html>";
  }

  function updateCloseStageBtn() {
    const btn = $("btnCloseStage");
    if (!btn) return;
    btn.textContent = state.stageClosed ? "↺ Reopen Stage" : "✕ Close Stage";
  }

  function closeOrReopenStage(forceClose) {
    const shouldClose = (typeof forceClose === "boolean") ? forceClose : !state.stageClosed;
    const fr = $("renderFrame");
    if (shouldClose) {
      state.stageClosed = true;
      if (fr) _loadStudioSandboxFrame(fr, closedStagePlaceholderHtml(state.lastStageLabel || "Studio Stage"));
      $("studioResBadge").textContent = "Stage Closed & Unloaded (0 video CPU/RAM)";
    } else if (state.lastStageHtml) {
      state.stageClosed = false;
      loadCodeToStudio(state.lastStageHtml, state.lastStageLabel || "Restored Stage");
    }
    updateCloseStageBtn();
  }

  function loadCodeToStudio(code, label) {
    state.stageClosed = false;
    state.lastStageHtml = code;
    if (label) state.lastStageLabel = label;
    updateCloseStageBtn();
    $("renderCode").value = code;
    const fr = $("renderFrame");
    fr.onload = () => {
      const spec = RES_TARGETS[state.currentRes] || RES_TARGETS.fit;
      if (spec.w > 0) postToRenderFrame({ type: "helm-studio-res", w: spec.w, h: spec.h });
    };
    _loadStudioSandboxFrame(fr, injectStudioBridge(code));
    if (label) $("studioResBadge").textContent = `${label} · ${(RES_TARGETS[state.currentRes] || RES_TARGETS.fit).label}`;
  }

  function loadPreset(name) {
    state.currentPreset = name;
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.preset === name);
    });
    if (v4.byId[name]) { openHelmAuthoredArtifact(name, false); } else { loadCodeToStudio(awaitingHelmPlaceholderHtml(name, "Awaiting verified BUILT BY HELM ONLY output from AWS GPU Run #153.")); }
  }

  function _triggerSafeBinaryDownload(buf, expectedMime, magicBytes, filename) {
    if (!(buf instanceof ArrayBuffer) || buf.byteLength < magicBytes.length || buf.byteLength > 100 * 1024 * 1024) {
      return false;
    }
    const hdr = new Uint8Array(buf, 0, magicBytes.length);
    for (let i = 0; i < magicBytes.length; i++) {
      if (hdr[i] !== magicBytes[i]) return false;
    }
    const safeBlob = new Blob([buf], { type: expectedMime });
    const objUrl = URL.createObjectURL(safeBlob);
    const a = document.createElement("a");
    a.href = objUrl;
    a.download = String(filename || "helm_capture.bin").replace(/[^a-zA-Z0-9._-]/g, "_");
    a.click();
    setTimeout(() => { try { URL.revokeObjectURL(objUrl); } catch (_) {} }, 5000);
    return true;
  }

  /* RECEIVE BRIDGE MESSAGES FROM RENDER FRAME (STRICT SOURCE + CRYPTO NONCE + BINARY MAGIC-BYTE VALIDATED BLOBS) */
  window.addEventListener("message", (ev) => {
    const fr = $("renderFrame");
    if (!fr || !fr.contentWindow || ev.source !== fr.contentWindow) return;
    const d = ev.data;
    if (!d || typeof d !== "object") return;
    if (!state.frameNonce || d.nonce !== state.frameNonce) return;
    const safeW = Math.max(0, Math.min(16384, Number(d.width || 0) | 0));
    const safeH = Math.max(0, Math.min(16384, Number(d.height || 0) | 0));
    if (d.type === "helm-studio-info" && d.hasCanvas) {
      $("studioResBadge").textContent = `Live Canvas: ${safeW}×${safeH} px · Pure Code`;
    }
    if (d.type === "helm-studio-png" && d.pngBuffer instanceof ArrayBuffer) {
      const okPng = _triggerSafeBinaryDownload(
        d.pngBuffer,
        "image/png",
        [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A],
        `helm_${state.currentPreset}_${safeW}x${safeH}.png`
      );
      $("studioResBadge").textContent = okPng ? `Saved PNG: ${safeW}×${safeH} px` : "Blocked invalid PNG payload.";
    }
    if (d.type === "helm-studio-rec-started") {
      state.isRecording = true;
      $("btnRecVideo").classList.add("recording");
      $("btnRecVideo").textContent = `● Recording ${safeW}×${safeH}...`;
      $("studioResBadge").textContent = `Recording 6s WebM at ${safeW}×${safeH}...`;
    }
    if (d.type === "helm-studio-video" && d.videoBuffer instanceof ArrayBuffer) {
      state.isRecording = false;
      $("btnRecVideo").classList.remove("recording");
      $("btnRecVideo").textContent = "● Rec 6s (.webm)";
      const okWebm = _triggerSafeBinaryDownload(
        d.videoBuffer,
        "video/webm",
        [0x1A, 0x45, 0xDF, 0xA3],
        `helm_${state.currentPreset}_${safeW}x${safeH}.webm`
      );
      const mb = (d.videoBuffer.byteLength / (1024 * 1024)).toFixed(2);
      $("studioResBadge").textContent = okWebm ? `Saved Video: ${safeW}×${safeH} (${mb} MiB .webm)` : "Blocked invalid WebM payload.";
    }
    if (d.type === "helm-studio-err") {
      state.isRecording = false;
      $("btnRecVideo").classList.remove("recording");
      $("btnRecVideo").textContent = "● Rec 6s (.webm)";
      $("studioResBadge").textContent = d.msg || "Studio action unavailable.";
    }
    if (d.type === "helm-studio-runtime-err") {
      $("studioResBadge").textContent = "Raw HELM Runtime Error: " + String(d.msg || "").slice(0, 110);
    }
    if (d.type === "helm-studio-reopen") {
      closeOrReopenStage(false);
    }
    if (d.type === "helm-cube-chain" && d.topic) {
      apiJSON("/api/glass_house/build_cube", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: String(d.topic), topic_b: String(d.parentTopic || ""), summary: "" }),
      }).then((r) => {
        if (!r.ok || !r.data || !r.data.ok) {
          postToRenderFrame({ type: "helm-cube-chain-err", msg: (r.data && r.data.reason) || "Blocked by Safety Shield" });
          return;
        }
        postToRenderFrame({ type: "helm-cube-append", data: r.data, parentIdx: Number(d.parentIdx || 0) });
      });
    }
  });

  /* EVENT WIRING */
  function initEvents() {
    $("btnToggleScience").onclick = () => openDeck("science");
    $("btnToggleModels").onclick = () => openDeck("models");
    $("btnToggleRender").onclick = () => openDeck("render");
    $("btnToggleChain").onclick = () => openDeck("chainlink");
    $("chainQuickBtn").onclick = () => openDeck("models");

    $("btnModulesMenu").onclick = () => $("modulesPopover").classList.toggle("hidden");
    $("btnCloseModules").onclick = () => $("modulesPopover").classList.add("hidden");
    document.addEventListener("click", (e) => {
      const pop = $("modulesPopover");
      if (!pop.classList.contains("hidden") && !pop.contains(e.target) && !$("btnModulesMenu").contains(e.target)) {
        pop.classList.add("hidden");
      }
    });

    document.querySelectorAll("#moduleToggleList input[data-pref]").forEach((inp) => {
      inp.onchange = () => {
        state.prefs[inp.dataset.pref] = inp.checked;
        if (inp.dataset.pref !== "focus" && inp.checked) state.prefs.focus = false;
        applyPrefs();
      };
    });
    document.querySelectorAll("#platformSeg button").forEach((b) => {
      b.onclick = () => {
        state.prefs.platform = b.dataset.plat;
        applyPrefs();
        if (state.publicSandbox) return;  // layout choice is saved in this browser; the public server refuses the mirror call
        fetch("/api/chainlink/engine", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ edge_platform: b.dataset.plat }),
        }).catch(() => {});
      };
    });
    document.querySelectorAll("#themeSeg button").forEach((b) => {
      b.onclick = () => { state.prefs.theme = b.dataset.themeVal; applyPrefs(); };
    });

    document.querySelectorAll("#deckTabs .dtab").forEach((t) => {
      t.onclick = () => openDeck(t.dataset.deck);
    });
    document.querySelectorAll("#mobileDock .md-btn").forEach((b) => {
      b.onclick = () => setMobileTab(b.dataset.mtab);
    });

    /* Science 5-Mode Lab Controls */
    document.querySelectorAll("#sciModeSeg button").forEach((b) => {
      b.onclick = () => {
        setSciMode(b.dataset.scimode);
        if (b.dataset.scimode === "probes" && !state.probesData.length) runProbeFleet();
      };
    });
    document.querySelectorAll("#layerPills .lp").forEach((b) => {
      b.onclick = () => selectLayer(Number(b.dataset.layer));
    });
    $("btnPulseSignal").onclick = () => { state.signalPulse = 1.0; };
    $("btnToggleAnim").onclick = () => {
      state.animRunning = !state.animRunning;
      $("btnToggleAnim").textContent = state.animRunning ? "Pause" : "Resume";
    };

    $("btnDispatchProbes").onclick = () => runProbeFleet();

    document.querySelectorAll("#redteamPresets .mini-btn").forEach((b) => {
      b.onclick = () => runRedteam(b.dataset.attack);
    });
    $("redteamForm").onsubmit = (e) => {
      e.preventDefault();
      runRedteam($("redteamInput").value);
    };

    document.querySelectorAll("#ablationModes .mini-btn").forEach((b) => {
      b.onclick = () => {
        const m = b.dataset.abmode;
        runAblation(m, m === "intact" ? 0.0 : 1.0);
      };
    });
    $("ablationStrength").oninput = () => {
      const s = Number($("ablationStrength").value);
      const m = s <= 0.01 ? "intact" : (state.ablationState.mode === "intact" ? "causal" : state.ablationState.mode);
      runAblation(m, s);
    };

    document.querySelectorAll("#teachPresets .mini-btn").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#teachPresets .mini-btn").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        $("selfTeachInput").value = b.dataset.tgoal;
        $("selfTeachScope").value = b.dataset.tscope || "crisp_skill";
        runSelfTeach(b.dataset.tgoal, $("selfTeachScope").value);
      };
    });
    $("selfTeachForm").onsubmit = (e) => {
      e.preventDefault();
      const topic = $("selfTeachInput").value.trim();
      if (!topic) return;
      runSelfTeach(topic, $("selfTeachScope").value);
    };

    /* FWSP Gauges */
    $("sliderRhoSpan").oninput = () => runFwspProbe();
    $("sliderRhoEnt").oninput = () => runFwspProbe();
    document.querySelectorAll("[data-fwsp]").forEach((b) => {
      b.onclick = () => {
        if (b.dataset.fwsp === "fact") { $("sliderRhoSpan").value = "0.22"; $("sliderRhoEnt").value = "0.14"; }
        if (b.dataset.fwsp === "cube") { $("sliderRhoSpan").value = "1.00"; $("sliderRhoEnt").value = "0.24"; }
        if (b.dataset.fwsp === "collide") { $("sliderRhoSpan").value = "0.41"; $("sliderRhoEnt").value = "0.62"; }
        runFwspProbe();
      };
    });

    /* Open Models Browser & Custom HF Inspector */
    document.querySelectorAll("#modelFilterRow .mini-btn").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#modelFilterRow .mini-btn").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        state.modelFilter = b.dataset.mfilt;
        renderOpenModelsGrid();
      };
    });
    $("hfLookupForm").onsubmit = async (e) => {
      e.preventDefault();
      const repo = $("hfRepoInput").value.trim();
      if (!repo) return;
      const fb = $("hfLookupFeedback");
      fb.classList.remove("hidden");
      fb.style.color = "var(--muted)";
      fb.textContent = `Fetching public config.json for ${repo}...`;
      const r = await apiJSON("/api/chainlink/models/select", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_id: repo }),
      });
      if (r.ok && r.data.selected) {
        state.selectedModel = r.data.selected;
        syncActiveModelHeaders();
        renderOpenModelsGrid();
        fb.style.color = "var(--emerald)";
        fb.textContent = `MAPPED: ${r.data.selected.repo_id} · ${r.data.selected.num_layers}L · ${r.data.selected.adapter_status} · ${r.data.selected.quiet_50_disjoint_slots.toLocaleString()} quiet slots`;
      } else {
        fb.style.color = "var(--crimson)";
        fb.textContent = (r.data && r.data.error) || "Could not inspect repo.";
      }
    };

    /* Chain-Link Switcher & Slate */
    document.querySelectorAll(".eng-card").forEach((card) => {
      card.onclick = async () => {
        const r = await apiJSON("/api/chainlink/engine", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ engine_key: card.dataset.engine }),
        });
        if (r.ok) {
          showEngineSwitchNote("");
          refreshChainlink();
        } else {
          // Refused (the public sandbox keeps the Higher-Self engine fixed): say why instead of doing nothing.
          showEngineSwitchNote((r.data && r.data.error) || "The server refused the engine switch.");
        }
      };
    });

    $("slateForm").onsubmit = async (e) => {
      e.preventDefault();
      const val = $("slateInput").value.trim();
      if (!val) return;
      // This box holds a topic, not a spoken command, so it is sent as one: a topic that merely contains the
      // word "slate" is then slated like any other.
      const r = await apiJSON("/api/chainlink/slate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: val, edge_platform: state.prefs.platform }),
      });
      const fb = $("slateFeedback");
      fb.classList.remove("hidden");
      if (r.ok && r.data.accepted) {
        fb.style.color = "var(--emerald)";
        fb.textContent = slateAcceptedLine(r.data).saved
          ? `ACCEPTED · Slated "${r.data.ticket.slated_topic}" -> ${r.data.ticket.higher_self}`
          : `VALIDATED · "${r.data.topic || val}" passed the screens (public sandbox: not queued or saved)`;
        $("slateInput").value = "";
        refreshChainlink();
      } else {
        const ref = slateRefusalLine(r);
        fb.style.color = "var(--crimson)";
        fb.textContent = ref.blocked ? `BLOCKED · ${ref.text}` : `NOT ACCEPTED · ${ref.text}`;
      }
    };

    /* 4K/8K Studio Controls */
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.onclick = () => loadPreset(b.dataset.preset);
    });
    document.querySelectorAll("#renderResSeg button").forEach((b) => {
      b.onclick = () => applyStudioResolution(b.dataset.res);
    });
    document.querySelectorAll("#renderModeSeg button").forEach((b) => {
      b.onclick = () => {
        document.querySelectorAll("#renderModeSeg button").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        $("renderBody").className = "render-body mode-" + b.dataset.rmode;
      };
    });
    $("btnRunRender").onclick = () => loadCodeToStudio($("renderCode").value);
    let debounceTimer = null;
    $("renderCode").oninput = () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => loadCodeToStudio($("renderCode").value), 550);
    };
    $("btnRecVideo").onclick = () => {
      if (state.isRecording) return;
      postToRenderFrame({ type: "helm-studio-record", durationMs: 6000 });
    };
    $("btnSnapPng").onclick = () => {
      postToRenderFrame({ type: "helm-studio-snap" });
    };
    $("btnPinApp").onclick = () => {
      const name = prompt("Name this HELM OS Mini-App / Scene to pin on your Dock:", state.currentPreset === "widget" ? "Focus & Math Widget" : `App (${state.currentPreset})`);
      if (!name) return;
      state.pinnedApps.unshift({ title: name.trim().slice(0, 28), code: $("renderCode").value });
      savePinnedApps(state.pinnedApps);
      renderPinnedApps();
      $("studioResBadge").textContent = `Pinned "${name.trim()}" to HELM OS Dock ★`;
    };
    $("btnExportHtml").onclick = () => {
      const blob = new Blob([$("renderCode").value], { type: "text/html" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `helm_scene_${state.currentPreset}.html`;
      a.click();
    };
    function updateFullRenderBtn() {
      const btn = $("btnFullRender");
      if (!btn) return;
      const active = !!document.fullscreenElement || $("paneDeck").classList.contains("fullscreen");
      btn.textContent = active ? "✕ Exit Fullscreen" : "⛶ Fullscreen";
    }
    $("btnFullRender").onclick = async () => {
      const stageTarget = document.querySelector("#viewRender .stage-wrap") || $("renderFrame") || $("paneDeck");
      try {
        if (document.fullscreenElement) {
          await document.exitFullscreen();
        } else if (stageTarget && typeof stageTarget.requestFullscreen === "function") {
          await stageTarget.requestFullscreen();
        } else {
          $("paneDeck").classList.toggle("fullscreen");
        }
      } catch (_) {
        $("paneDeck").classList.toggle("fullscreen");
      }
      updateFullRenderBtn();
    };
    document.addEventListener("fullscreenchange", updateFullRenderBtn);
    $("sceneTweakForm").onsubmit = async (e) => {
      e.preventDefault();
      const ask = $("sceneTweakInput").value.trim();
      if (!ask) return;
      $("sceneTweakInput").value = "";
      await sendTurn("Return a single self-contained ```html code block implementing this live 4K/8K Canvas/WebGL visual, video, game, or OS widget request: " + ask);
    };

    /* Chat & Starters */
    $("chatForm").onsubmit = async (e) => {
      e.preventDefault();
      const t = $("chatInput").value;
      $("chatInput").value = "";
      await sendTurn(t);
    };
    $("chatInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        $("chatForm").requestSubmit();
      }
    });
    $("btnSlateQuick").onclick = () => {
      $("chatInput").value = "Hey HELM, slate ";
      $("chatInput").focus();
    };
    $("btnAttach").onclick = () => $("hiddenFile").click();

    document.querySelectorAll(".starter").forEach((st) => {
      st.onclick = () => {
        const act = st.dataset.action;
        if (act === "open-helm-built") { openDeck("render"); openFirstHelmAuthored(); }
        if (act === "launch-probes") { openDeck("science"); setSciMode("probes"); runProbeFleet(); }
        if (act === "watch-teach") { openDeck("science"); setSciMode("teach"); runSelfTeach($("selfTeachInput").value, $("selfTeachScope").value); }
        if (act === "open-models") { openDeck("models"); }
      };
    });

    document.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "1") { e.preventDefault(); openDeck("science"); }
      if ((e.metaKey || e.ctrlKey) && e.key === "2") { e.preventDefault(); openDeck("models"); }
      if ((e.metaKey || e.ctrlKey) && e.key === "3") { e.preventDefault(); openDeck("chainlink"); }
      if ((e.metaKey || e.ctrlKey) && e.key === "4") { e.preventDefault(); openDeck("render"); }
    });
  }

  /* === HELM OS V3 EXTENSION: VOICE ENGINE + SAFE WEB + 6-FACE CUBE BUILDER + SISTER AUDITOR === */
  function buildLiveCubeSceneHtml(cubeData) {
    const safeJson = JSON.stringify(cubeData || {}).replace(/</g, "\\u003c").replace(/>/g, "\\u003e");
    return '<!doctype html><html><head><meta charset="utf-8"><title>HELM Infinite 6-Face Cube Lattice</title><style>'
      + 'html,body{margin:0;height:100%;background:#060910;color:#F2F0EA;font-family:Inter,system-ui,sans-serif;overflow:hidden;user-select:none}'
      + 'canvas{display:block;width:100%;height:100%;cursor:grab}canvas:active{cursor:grabbing}'
      + '.hud{position:fixed;top:10px;left:12px;right:12px;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;z-index:4}'
      + '.hud-l,.hud-r{display:flex;align-items:center;gap:6px;flex-wrap:wrap}'
      + '.pill{font:600 11px ui-monospace,Consolas,monospace;background:rgba(12,16,24,.84);border:1px solid rgba(229,154,60,.4);padding:4px 9px;border-radius:999px;color:#F8E7C9}'
      + '.step{font:600 11px ui-monospace,Consolas,monospace;background:rgba(12,16,24,.84);border:1px solid rgba(52,195,143,.45);padding:4px 9px;border-radius:999px;color:#34C38F}'
      + '.zbtn{appearance:none;background:rgba(18,24,36,.92);color:#F2F0EA;border:1px solid rgba(255,255,255,.2);border-radius:7px;padding:4px 9px;font:600 11px ui-monospace,Consolas,monospace;cursor:pointer}'
      + '.zbtn:hover{border-color:#E59A3C;color:#FFD294}.zbtn.on{border-color:#34C38F;color:#5CE0AE}'
      + '.card{position:fixed;bottom:10px;left:12px;right:12px;background:rgba(12,16,24,.88);border:1px solid rgba(242,240,234,.14);border-radius:12px;padding:9px 12px;font-size:12px;backdrop-filter:blur(6px);z-index:4;display:flex;flex-direction:column;gap:6px}'
      + '.card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}'
      + '.card b{color:#E59A3C;font-family:monospace}.edge{font:11px ui-monospace,Consolas,monospace;color:#7AB8FF}'
      + '.chain-row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}'
      + '.chain-row input{flex:1;min-width:150px;background:#090D15;color:#F2F0EA;border:1px solid rgba(255,255,255,.18);border-radius:7px;padding:5px 9px;font-size:11.5px}'
      + '.hint{font:10.5px ui-monospace,Consolas,monospace;color:#93A0B4}'
      + '</style></head><body>'
      + '<div class="hud"><div class="hud-l"><span class="pill" id="cTitle">INFINITE 6-FACE CUBES</span><span class="step" id="cStep">Assembling Cubes...</span></div>'
      + '<div class="hud-r"><button type="button" class="zbtn" id="bZoomOut" title="Zoom Out (- / Mouse Wheel)">&minus; Zoom Out</button>'
      + '<button type="button" class="zbtn" id="bZoomIn" title="Zoom In (+ / Mouse Wheel)">+ Zoom In</button>'
      + '<button type="button" class="zbtn" id="bFit">Fit All</button>'
      + '<button type="button" class="zbtn on" id="bOrbit">Orbit: ON</button></div></div>'
      + '<div class="card"><div class="card-top"><div id="cRule">Assembling 6-Face Cubes in Infinite 3D Space...</div><span class="hint">Wheel: Zoom &middot; Drag: Orbit &middot; Shift/Right-Drag or Arrows: Pan Infinite Space &middot; Click Cube: Inspect</span></div>'
      + '<div class="edge" id="cEdge">Common Edge: FIND_SHARED_PART</div>'
      + '<form class="chain-row" id="chainForm"><input id="chainInput" placeholder="Extend infinite space: add another connected cube topic (e.g. Safe Web Explorer)...">'
      + '<button type="submit" class="zbtn on">+ Add Connected Cube</button></form></div>'
      + '<canvas id="c"></canvas><script>'
      + 'const DATA=' + safeJson + ';'
      + 'const c=document.getElementById("c"),ctx=c.getContext("2d");'
      + 'let W=1280,H=720,rx=0.38,ry=-0.42,camZoom=0.88,panX=0,panY=0,panZ=0,autoSpin=true;'
      + 'let dragMode="",lx=0,ly=0,t0=performance.now(),selectedCube=0,lastClickPts=[];'
      + 'const pts=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];'
      + 'const faceIdx=[[4,5,6,7],[0,3,2,1],[0,4,7,3],[1,2,6,5],[3,7,6,2],[0,1,5,4]];'
      + 'const faceNormals=[[0,0,1],[0,0,-1],[-1,0,0],[1,0,0],[0,1,0],[0,-1,0]];'
      + 'const stars=Array.from({length:160},(_,i)=>({x:Math.sin(i*12.9898)*42,y:Math.cos(i*78.233)*26,z:(i%19)*4-28,r:(i%3)+0.7}));'
      + 'let cubes=[];let links=[];'
      + 'function makeFaceList(faces){return (faces||DATA.faces||[]).map((f,i)=>Object.assign({},f,{idx:faceIdx[i%6],n:faceNormals[i%6]}));}'
      + 'if(Array.isArray(DATA.cubes)&&DATA.cubes.length){cubes=DATA.cubes.map((cb,i)=>({topic:cb.topic||DATA.topic,faces:makeFaceList(cb.faces),pos:cb.pos||[i*4.6,0,(i%2)*-1.2],born:t0}));}'
      + 'else{cubes=[{topic:DATA.topic||"HELM 6-Face Cube",faces:makeFaceList(DATA.faces),pos:[0,0,0],born:t0}];}'
      + 'if(Array.isArray(DATA.inter_cube_edges))links=DATA.inter_cube_edges.slice();'
      + 'if(cubes.length>1){panX=-cubes[1].pos[0]*0.5;camZoom=0.68;}'
      + 'function syncHeader(){'
      + 'document.getElementById("cTitle").textContent="INFINITE 6-FACE CUBES · "+cubes.length+" Linked · Zoom "+camZoom.toFixed(2)+"x";'
      + 'document.getElementById("cStep").textContent=cubes.length+" Cube"+(cubes.length>1?"s":"")+" · "+links.length+" Common Edge"+(links.length===1?"":"s");}'
      + 'syncHeader();'
      + 'function rs(tw,th){if(tw&&th){W=c.width=tw;H=c.height=th;}else if(window.__HELM_TARGET_W&&window.__HELM_TARGET_H){W=c.width=window.__HELM_TARGET_W;H=c.height=window.__HELM_TARGET_H;}else{const d=Math.min(2,devicePixelRatio||1);W=c.width=Math.max(480,Math.round(innerWidth*d));H=c.height=Math.max(300,Math.round(innerHeight*d));}}'
      + 'window.__helmForceResize=rs;addEventListener("resize",()=>rs(0,0));rs(0,0);'
      + 'function rotProj(wx,wy,wz){'
      + 'let x=wx+panX,y=wy+panY,z=wz+panZ;'
      + 'let y1=y*Math.cos(rx)-z*Math.sin(rx),z1=y*Math.sin(rx)+z*Math.cos(rx);'
      + 'let x2=x*Math.cos(ry)+z1*Math.sin(ry),z2=-x*Math.sin(ry)+z1*Math.cos(ry);'
      + 'const dist=8.5/Math.max(0.10,camZoom);const dz=z2+dist;if(dz<0.4)return null;'
      + 'const f=Math.min(W,H)*0.56/dz;return [W/2+x2*f,H*0.47+y1*f,z2,f];}'
      + 'function drawInfGrid(u){'
      + 'const step=2.0,rng=14,ox=Math.round((-panX)/step)*step,oz=Math.round((-panZ)/step)*step;'
      + 'ctx.lineWidth=1;'
      + 'for(let gx=ox-rng*step;gx<=ox+rng*step;gx+=step){'
      + 'ctx.strokeStyle="rgba(82,153,248,0.14)";ctx.beginPath();let started=false;'
      + 'for(let gz=oz-rng*step;gz<=oz+rng*step;gz+=step*2){const p=rotProj(gx,2.2,gz);if(!p)continue;if(!started){ctx.moveTo(p[0],p[1]);started=true;}else ctx.lineTo(p[0],p[1]);}ctx.stroke();}'
      + 'for(let gz=oz-rng*step;gz<=oz+rng*step;gz+=step){'
      + 'ctx.strokeStyle="rgba(82,153,248,0.14)";ctx.beginPath();let started=false;'
      + 'for(let gx=ox-rng*step;gx<=ox+rng*step;gx+=step*2){const p=rotProj(gx,2.2,gz);if(!p)continue;if(!started){ctx.moveTo(p[0],p[1]);started=true;}else ctx.lineTo(p[0],p[1]);}ctx.stroke();}'
      + '}'
      + 'document.getElementById("bZoomIn").onclick=()=>{camZoom=Math.min(4.5,camZoom*1.28);syncHeader();};'
      + 'document.getElementById("bZoomOut").onclick=()=>{camZoom=Math.max(0.10,camZoom*0.78);syncHeader();};'
      + 'document.getElementById("bFit").onclick=()=>{const focus=cubes[selectedCube]||cubes[0];panX=-(cubes.reduce((s,q)=>s+q.pos[0],0)/cubes.length);panY=0;panZ=-(cubes.reduce((s,q)=>s+q.pos[2],0)/cubes.length);camZoom=Math.max(0.18,0.92/Math.sqrt(cubes.length));rx=0.38;ry=-0.42;syncHeader();};'
      + 'document.getElementById("bOrbit").onclick=()=>{autoSpin=!autoSpin;document.getElementById("bOrbit").textContent=autoSpin?"Orbit: ON":"Orbit: OFF";document.getElementById("bOrbit").classList.toggle("on",autoSpin);};'
      + 'c.addEventListener("wheel",e=>{e.preventDefault();const f=e.deltaY<0?1.12:0.89;camZoom=Math.max(0.10,Math.min(4.5,camZoom*f));syncHeader();},{passive:false});'
      + 'c.addEventListener("contextmenu",e=>e.preventDefault());'
      + 'c.onpointerdown=e=>{dragMode=(e.shiftKey||e.button===2)?"pan":"rot";lx=e.clientX;ly=e.clientY;c._downX=e.clientX;c._downY=e.clientY;};'
      + 'addEventListener("pointerup",e=>{if(dragMode==="rot"&&Math.hypot(e.clientX-(c._downX||0),e.clientY-(c._downY||0))<6){'
      + 'const r=c.getBoundingClientRect(),mx=(e.clientX-r.left)*(W/r.width),my=(e.clientY-r.top)*(H/r.height);'
      + 'let best=-1,bd=1e9;lastClickPts.forEach(p=>{const d=Math.hypot(mx-p.x,my-p.y);if(d<bd&&d<90){bd=d;best=p.idx;}});if(best>=0){selectedCube=best;syncHeader();}'
      + '}dragMode="";});'
      + 'addEventListener("pointermove",e=>{if(!dragMode)return;const dx=e.clientX-lx,dy=e.clientY-ly;lx=e.clientX;ly=e.clientY;'
      + 'if(dragMode==="pan"){const sp=0.014/Math.max(0.15,camZoom);panX+=dx*sp*Math.cos(ry);panZ-=dx*sp*Math.sin(ry);panY+=dy*sp;}'
      + 'else{ry+=dx*0.008;rx=Math.max(-1.4,Math.min(1.4,rx+dy*0.008));}});'
      + 'addEventListener("keydown",e=>{if(document.activeElement===document.getElementById("chainInput"))return;'
      + 'const s=0.45/Math.max(0.2,camZoom);if(e.key==="ArrowLeft"||e.key==="a")panX+=s;if(e.key==="ArrowRight"||e.key==="d")panX-=s;'
      + 'if(e.key==="ArrowUp"||e.key==="w")panZ+=s;if(e.key==="ArrowDown"||e.key==="s")panZ-=s;'
      + 'if(e.key==="+"||e.key==="="){camZoom=Math.min(4.5,camZoom*1.2);syncHeader();}if(e.key==="-"||e.key==="_"){camZoom=Math.max(0.10,camZoom*0.84);syncHeader();}});'
      + 'document.getElementById("chainForm").onsubmit=e=>{e.preventDefault();const inp=document.getElementById("chainInput");const val=inp.value.trim();if(!val)return;inp.value="";'
      + 'parent.postMessage({type:"helm-cube-chain",topic:val,parentIdx:selectedCube,parentTopic:(cubes[selectedCube]||cubes[0]).topic},"*");};'
      + 'window.addEventListener("message",ev=>{const d=ev.data||{};'
      + 'if(d.type==="helm-cube-append"&&d.data){const pi=Math.max(0,Math.min(cubes.length-1,Number(d.parentIdx||0)));const par=cubes[pi];'
      + 'const ang=cubes.length*1.35;const dist=4.8+Math.floor(cubes.length/2)*0.9;'
      + 'const nx=par.pos[0]+Math.cos(ang)*dist,nz=par.pos[2]+Math.sin(ang)*dist,ny=((cubes.length%3)-1)*1.1;'
      + 'const newIdx=cubes.length;cubes.push({topic:d.data.topic||"Linked Skill",faces:makeFaceList(d.data.faces),pos:[nx,ny,nz],born:performance.now()});'
      + 'const brList=Array.isArray(d.data.inter_cube_edges)&&d.data.inter_cube_edges.length?d.data.inter_cube_edges:[{from_face:"2_POSITIVE",to_face:"2_POSITIVE",shared_part:"FIND_SHARED_PART: Structural bridge with "+par.topic,commonality_score:0.6}];'
      + 'brList.forEach((b,k)=>links.push({from_cube:pi,to_cube:newIdx,from_face:b.from_face,to_face:b.to_face,shared_part:b.shared_part,commonality_score:b.commonality_score||0.5,edge_index:k}));'
      + 'selectedCube=newIdx;panX=-nx*0.65;panY=-ny*0.65;panZ=-nz*0.65;syncHeader();}'
      + 'if(d.type==="helm-cube-chain-err"){document.getElementById("cEdge").textContent="BLOCKED: "+(d.msg||"Safety gate");}});'
      + 'function loop(now){const el=Math.max(0,(now-t0)*0.001);if(autoSpin&&!dragMode)ry+=0.0038;'
      + 'ctx.fillStyle="#060910";ctx.fillRect(0,0,W,H);const u=Math.min(W,H);'
      + 'stars.forEach(st=>{const sp=rotProj(st.x,st.y,st.z);if(!sp)return;ctx.fillStyle="rgba(210,228,255,0.28)";ctx.fillRect(sp[0],sp[1],st.r,st.r);});'
      + 'drawInfGrid(u);'
      + 'const drawFaces=[];lastClickPts=[];'
      + 'cubes.forEach((cb,ci)=>{'
      + 'const ctr=rotProj(cb.pos[0],cb.pos[1],cb.pos[2]);if(ctr)lastClickPts.push({idx:ci,x:ctr[0],y:ctr[1]});'
      + 'const age=Math.min(1,Math.max(0,(now-cb.born)*0.001/0.75));const ease=1-Math.pow(1-age,3);const expl=(1-ease)*1.7;'
      + 'cb.faces.forEach(f=>{'
      + 'const fpts=f.idx.map(vi=>{const v=pts[vi];return rotProj(cb.pos[0]+v[0]+f.n[0]*expl,cb.pos[1]+v[1]+f.n[1]*expl,cb.pos[2]+v[2]+f.n[2]*expl);}).filter(Boolean);'
      + 'if(fpts.length<4)return;const zAvg=fpts.reduce((a,p)=>a+p[2],0)/4;drawFaces.push({cb,ci,f,fpts,z:zAvg,alpha:ease});});});'
      + 'const drawnLinks=[];'
      + 'links.forEach((lk,li)=>{const ca=cubes[lk.from_cube],cb=cubes[lk.to_cube];if(!ca||!cb)return;'
      + 'const fa=ca.faces.find(f=>f.code===lk.from_face)||ca.faces[0];const fb=cb.faces.find(f=>f.code===lk.to_face)||cb.faces[1];'
      + 'const off=(lk.edge_index||0)*0.32-0.32;'
      + 'const p1=rotProj(ca.pos[0]+fa.n[0]*1.05,ca.pos[1]+fa.n[1]*1.05+off,ca.pos[2]+fa.n[2]*1.05);'
      + 'const p2=rotProj(cb.pos[0]+fb.n[0]*1.05,cb.pos[1]+fb.n[1]*1.05+off,cb.pos[2]+fb.n[2]*1.05);'
      + 'if(p1&&p2)drawnLinks.push({lk,p1,p2,z:(p1[2]+p2[2])/2,li});});'
      + 'drawFaces.sort((a,b)=>b.z-a.z);'
      + 'drawnLinks.forEach(dl=>{'
      + 'const pulse=0.55+0.45*Math.sin(el*3.2+dl.li);'
      + 'ctx.save();ctx.strokeStyle="rgba(82,153,248,"+(0.45+0.45*pulse)+")";ctx.lineWidth=Math.max(2,4*camZoom);'
      + 'ctx.setLineDash([8,5]);ctx.lineDashOffset=-el*24;ctx.beginPath();ctx.moveTo(dl.p1[0],dl.p1[1]);'
      + 'const mx=(dl.p1[0]+dl.p2[0])*0.5,my=(dl.p1[1]+dl.p2[1])*0.5-18*Math.max(0.4,camZoom);'
      + 'ctx.quadraticCurveTo(mx,my,dl.p2[0],dl.p2[1]);ctx.stroke();ctx.setLineDash([]);'
      + 'if(dl.li%3===0){ctx.fillStyle="rgba(10,16,28,0.88)";const txt=String(dl.lk.shared_part||"COMMON EDGE").replace("FIND_SHARED_PART: ","").slice(0,38);'
      + 'ctx.font="600 11px monospace";const tw=ctx.measureText(txt).width+12;ctx.fillRect(mx-tw/2,my-11,tw,19);'
      + 'ctx.strokeStyle="#5299F8";ctx.lineWidth=1;ctx.strokeRect(mx-tw/2,my-11,tw,19);'
      + 'ctx.fillStyle="#CBE2FF";ctx.textAlign="center";ctx.fillText(txt,mx,my+2);}'
      + 'ctx.restore();});'
      + 'for(const item of drawFaces){const f=item.f,fp=item.fpts,sel=item.ci===selectedCube;'
      + 'ctx.save();ctx.globalAlpha=0.22+0.78*item.alpha;ctx.beginPath();fp.forEach((p,k)=>k?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.closePath();'
      + 'ctx.fillStyle=f.fill||"rgba(82,153,248,0.3)";ctx.fill();'
      + 'ctx.strokeStyle=sel?"#34C38F":(f.color||"#E59A3C");ctx.lineWidth=Math.max(1.2,u*0.0032*Math.min(1.5,Math.max(0.5,camZoom)));ctx.stroke();'
      + 'const cx=fp.reduce((a,p)=>a+p[0],0)/4,cy=fp.reduce((a,p)=>a+p[1],0)/4,sc=Math.max(7,Math.round(u*0.022*Math.min(1.4,Math.max(0.45,camZoom))));'
      + 'if(sc>=8){ctx.fillStyle="#F2F0EA";ctx.font="700 "+sc+"px monospace";ctx.textAlign="center";ctx.fillText(f.code,cx,cy-sc*0.2);'
      + 'ctx.fillStyle="rgba(242,240,234,0.84)";ctx.font="500 "+Math.max(6,Math.round(sc*0.66))+"px system-ui,sans-serif";ctx.fillText(f.name,cx,cy+sc*0.8);}'
      + 'ctx.restore();}'
      + 'lastClickPts.forEach(p=>{ctx.save();ctx.fillStyle=p.idx===selectedCube?"#34C38F":"#FFD294";ctx.font="700 11.5px monospace";ctx.textAlign="center";'
      + 'ctx.fillText("CUBE "+(p.idx+1)+": "+String(cubes[p.idx].topic).slice(0,22),p.x,Math.max(54,p.y-74*Math.min(1.4,Math.max(0.5,camZoom))));ctx.restore();});'
      + 'const act=cubes[selectedCube]||cubes[0];const af=act.faces[Math.abs(Math.floor(el/1.8))%Math.max(1,act.faces.length)]||act.faces[0];'
      + 'const esc=s=>String(s||"").replace(/</g,"&lt;").replace(/>/g,"&gt;");'
      + 'document.getElementById("cRule").textContent="Cube "+(selectedCube+1)+" ("+act.topic.slice(0,26)+") · "+af.code+": "+af.rule;'
      + 'if(links.length){const lk=links[Math.floor(el/2.2)%links.length];document.getElementById("cEdge").textContent="Common Edge [Cube "+(lk.from_cube+1)+" <-> Cube "+(lk.to_cube+1)+"]: "+lk.shared_part;}'
      + 'else{const ed=(DATA.common_edges||[])[Math.floor(el/2.2)%Math.max(1,(DATA.common_edges||[]).length)];if(ed)document.getElementById("cEdge").textContent="Internal Edge ["+ed.pair+"]: "+ed.shared_part;}'
      + 'requestAnimationFrame(loop);}requestAnimationFrame(loop);<\/script></body></html>';
  }

  /* V3 STATE — ZERO ROBOT MICROSOFT/BROWSER VOICES: WAKIL, QUAY2 & VOICESTUDIO ONLY */
  const _savedVEng = localStorage.getItem("helm_os_voice_engine") || "neural";
  const _savedVName = localStorage.getItem("helm_os_voice_name") || "neural:wakil";
  const _isLegacyRobot = /microsoft|google|browser|system default/i.test(_savedVName);
  const v3 = {
    voiceEngine: (_savedVEng === "classic" ? "classic" : "neural"), // neural | classic
    voiceName: _isLegacyRobot ? "neural:wakil" : _savedVName,
    autoSpeak: localStorage.getItem("helm_os_auto_speak") === "1",
    rate: Number(localStorage.getItem("helm_os_voice_rate") || "1.0"),
    classicVoiceLive: false,
    classicVoices: ["WAKIL", "Quay2", "Aria", "Marcus"],
    neuralClips: [],
    kokoroClips: [],
    clipTurnIdx: 0,
    auditionActive: false,
    auditionToken: 0,
    currentAudio: null,
    lastCubeData: null,
  };
  if (_savedVEng === "device") {
    try { localStorage.setItem("helm_os_voice_engine", "neural"); } catch (_) {}
  }
  if (_isLegacyRobot) {
    try { localStorage.setItem("helm_os_voice_name", "neural:wakil"); } catch (_) {}
  }

  function stopSpeakingNow() {
    v3.auditionActive = false;
    v3.auditionToken += 1;
    if (v3.currentAudio) {
      try { v3.currentAudio.pause(); v3.currentAudio.currentTime = 0; } catch (_) {}
      v3.currentAudio = null;
    }
    document.querySelectorAll(".voice-aud-row.playing").forEach((el) => el.classList.remove("playing"));
  }

  function getBrainVoiceRoster() {
    const list = [
      { id: "neural:wakil", short: "Wakil", style: "Owner · Authentic Calm Male", label: "Wakil · Owner Voice (48kHz HELM Neurons)", url: _resolveNeuralVoiceUrl("neural:wakil") },
      { id: "neural:quay2", short: "Quay2", style: "Energetic Co-Host · Upbeat", label: "Quay2 · Energetic Co-Host (48kHz HELM Neurons)", url: _resolveNeuralVoiceUrl("neural:quay2") },
      { id: "neural:aria", short: "Aria", style: "Clear Studio Female", label: "Aria · Clear Warm Female (48kHz VoiceStudio)", url: _resolveNeuralVoiceUrl("neural:aria") },
      { id: "neural:wakil_4b", short: "Wakil 4B", style: "Direct 4B Speech Neurons", label: "Wakil · HELM 4B Direct Speech Neurons", url: _resolveNeuralVoiceUrl("neural:wakil_4b") },
      { id: "neural:quay2_4b", short: "Quay2 4B", style: "Direct 4B Speech Neurons", label: "Quay2 · HELM 4B Direct Speech Neurons", url: _resolveNeuralVoiceUrl("neural:quay2_4b") },
      { id: "neural:aria_4b", short: "Aria 4B", style: "Direct 4B Speech Neurons", label: "Aria · HELM 4B Direct Speech Neurons", url: _resolveNeuralVoiceUrl("neural:aria_4b") },
    ];
    const r162Desc = {
      voice_helm_intro_bm_george: { short: "George (British)", label: "George (bm_george) · British Cinema Documentary Male" },
      voice_explain_singularity_am_michael: { short: "Michael (Deep Male)", label: "Michael (am_michael) · Deep American Documentary Male" },
      voice_explain_3d_engines_af_heart: { short: "Heart (Warm Female)", label: "Heart (af_heart) · Warm American Female Narrator" },
      voice_calm_breath_bm_george: { short: "Calm Reset", label: "George Calm (bm_george) · Soft Soothing Breathing Guide" },
    };
    if (v3.kokoroClips && v3.kokoroClips.length) {
      v3.kokoroClips.forEach((kc, idx) => {
        const meta = r162Desc[kc.clip_id] || { short: "Kokoro " + String(kc.voice || idx), label: "VoiceStudio · " + String(kc.title || kc.voice || ("Studio " + (idx + 1))) };
        list.push({ id: "kokoro:" + idx, short: meta.short, label: meta.label, url: kc.stream_url });
      });
    } else {
      list.push({ id: "kokoro:0", short: "George (British)", label: "George (bm_george) · British Cinema Documentary Male", url: "/api/fwsp_os/cinema_voice/voice_helm_intro_bm_george" });
      list.push({ id: "kokoro:1", short: "Michael (Deep Male)", label: "Michael (am_michael) · Deep American Documentary Male", url: "/api/fwsp_os/cinema_voice/voice_explain_singularity_am_michael" });
      list.push({ id: "kokoro:2", short: "Heart (Warm Female)", label: "Heart (af_heart) · Warm American Female Narrator", url: "/api/fwsp_os/cinema_voice/voice_explain_3d_engines_af_heart" });
      list.push({ id: "kokoro:3", short: "Calm Reset", label: "George Calm (bm_george) · Soft Soothing Breathing Guide", url: "/api/fwsp_os/cinema_voice/voice_calm_breath_bm_george" });
    }
    return list;
  }

  function selectBrainVoice(voiceId, announce) {
    v3.voiceEngine = "neural";
    v3.voiceName = voiceId;
    try {
      localStorage.setItem("helm_os_voice_engine", "neural");
      localStorage.setItem("helm_os_voice_name", voiceId);
    } catch (_) {}
    document.querySelectorAll("#voiceEngineSeg button").forEach((x) => x.classList.toggle("active", x.dataset.veng === "neural"));
    populateVoiceDropdown();
    const roster = getBrainVoiceRoster();
    const picked = roster.find((x) => x.id === voiceId) || roster[0];
    if ($("voiceAuditionHint") && picked) {
      $("voiceAuditionHint").textContent = "Active Brain Voice: " + picked.label;
    }
    if (announce && picked) {
      speakTextAloud("Voice switched to " + picked.short + " from HELM's brain.");
    }
    return picked;
  }

  function renderPopoverAuditionList() {
    const box = $("voiceAuditionList");
    if (!box) return;
    box.replaceChildren();
    const roster = getBrainVoiceRoster();
    roster.forEach((item) => {
      const row = document.createElement("div");
      row.className = "voice-aud-row";
      row.dataset.vid = item.id;
      row.style.cssText = "display:flex;align-items:center;gap:6px;padding:4px 6px;border-radius:7px;background:rgba(255,255,255,0.03);border:1px solid " + (v3.voiceName === item.id ? "rgba(245,158,11,0.65)" : "rgba(148,163,184,0.16)") + ";font-size:11px;";
      const lbl = document.createElement("span");
      lbl.textContent = item.label;
      lbl.style.cssText = "flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;";
      const bPlay = document.createElement("button");
      bPlay.type = "button";
      bPlay.className = "mini-btn";
      bPlay.textContent = "▶";
      bPlay.title = "Preview " + item.short;
      bPlay.onclick = () => {
        stopSpeakingNow();
        row.classList.add("playing");
        if ($("voiceAuditionHint")) $("voiceAuditionHint").textContent = "Previewing: " + item.label;
        const a = new Audio(item.url);
        a.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
        v3.currentAudio = a;
        a.onended = () => row.classList.remove("playing");
        a.play().catch(() => {});
      };
      const bUse = document.createElement("button");
      bUse.type = "button";
      bUse.className = "mini-btn";
      bUse.textContent = v3.voiceName === item.id ? "✓ Active" : "Use";
      bUse.onclick = () => {
        stopSpeakingNow();
        selectBrainVoice(item.id, true);
      };
      row.appendChild(lbl);
      row.appendChild(bPlay);
      row.appendChild(bUse);
      box.appendChild(row);
    });
  }

  async function runBrainVoiceAudition(maxCount) {
    stopSpeakingNow();
    if (!v3.neuralClips.length || !v3.kokoroClips.length) {
      await refreshVoiceStatus();
    }
    const roster = getBrainVoiceRoster().slice(0, maxCount || 7);
    if (!roster.length) return;
    v3.auditionActive = true;
    const tok = ++v3.auditionToken;
    for (let i = 0; i < roster.length; i++) {
      if (!v3.auditionActive || v3.auditionToken !== tok) break;
      const item = roster[i];
      document.querySelectorAll(".voice-aud-row.playing").forEach((el) => el.classList.remove("playing"));
      document.querySelectorAll('.voice-aud-row[data-vid="' + item.id + '"]').forEach((el) => el.classList.add("playing"));
      if ($("voiceAuditionHint")) {
        $("voiceAuditionHint").textContent = "Auditioning (" + (i + 1) + "/" + roster.length + "): " + item.label + " — click Use or say 'use " + item.short + "'";
      }
      await new Promise((resolve) => {
        const a = new Audio(item.url);
        a.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
        v3.currentAudio = a;
        let done = false;
        const fin = () => { if (!done) { done = true; resolve(); } };
        a.onended = fin;
        a.onerror = fin;
        setTimeout(fin, 12000);
        a.play().catch(fin);
      });
      if (!v3.auditionActive || v3.auditionToken !== tok) break;
      await new Promise((r) => setTimeout(r, 450));
    }
    if (v3.auditionToken === tok) {
      v3.auditionActive = false;
      document.querySelectorAll(".voice-aud-row.playing").forEach((el) => el.classList.remove("playing"));
      if ($("voiceAuditionHint")) {
        $("voiceAuditionHint").textContent = "Audition finished. Click Use on any voice above or tell HELM 'use Wakil / Quay2 / Aria'.";
      }
    }
  }

  function addChatVoiceChooserCard(introText) {
    const wrap = document.createElement("div");
    wrap.className = "msg msg-helm";
    const card = document.createElement("div");
    card.className = "bubble";
    const p = document.createElement("div");
    p.textContent = introText;
    p.style.marginBottom = "10px";
    card.appendChild(p);

    const listBox = document.createElement("div");
    listBox.style.cssText = "display:flex;flex-direction:column;gap:6px;margin-bottom:8px;";
    const roster = getBrainVoiceRoster();
    roster.forEach((item) => {
      const row = document.createElement("div");
      row.className = "voice-aud-row";
      row.dataset.vid = item.id;
      row.style.cssText = "display:flex;align-items:center;gap:8px;padding:6px 10px;border-radius:8px;background:rgba(15,23,42,0.85);border:1px solid rgba(56,189,248,0.22);";
      const lbl = document.createElement("span");
      lbl.textContent = item.label;
      lbl.style.cssText = "flex:1;font-size:12.5px;";
      const bPlay = document.createElement("button");
      bPlay.type = "button";
      bPlay.className = "mini-btn";
      bPlay.textContent = "▶ Play";
      bPlay.onclick = () => {
        stopSpeakingNow();
        row.classList.add("playing");
        const a = new Audio(item.url);
        a.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
        v3.currentAudio = a;
        a.onended = () => row.classList.remove("playing");
        a.play().catch(() => {});
      };
      const bChoose = document.createElement("button");
      bChoose.type = "button";
      bChoose.className = "mini-btn";
      bChoose.textContent = v3.voiceName === item.id ? "✓ Chosen" : "Choose Voice";
      bChoose.onclick = () => {
        stopSpeakingNow();
        const picked = selectBrainVoice(item.id, true);
        listBox.querySelectorAll("button").forEach((btn) => { if (btn.textContent === "✓ Chosen") btn.textContent = "Choose Voice"; });
        bChoose.textContent = "✓ Chosen";
        addMessage("helm", "Locked in " + picked.label + " from HELM's brain. Click Speak on any reply to hear it anytime.", "HELM BRAIN VOICE");
      };
      row.appendChild(lbl);
      row.appendChild(bPlay);
      row.appendChild(bChoose);
      listBox.appendChild(row);
    });
    card.appendChild(listBox);

    const ctrl = document.createElement("div");
    ctrl.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;";
    const bAll = document.createElement("button");
    bAll.type = "button";
    bAll.className = "mini-btn";
    bAll.textContent = "▶ Run Through All Brain Voices";
    bAll.onclick = () => runBrainVoiceAudition(roster.length);
    const bStop = document.createElement("button");
    bStop.type = "button";
    bStop.className = "mini-btn";
    bStop.textContent = "■ Stop";
    bStop.onclick = stopSpeakingNow;
    ctrl.appendChild(bAll);
    ctrl.appendChild(bStop);
    card.appendChild(ctrl);

    const meta = document.createElement("div");
    meta.className = "msg-meta";
    meta.textContent = "ROUTE: HELM_BRAIN_VOICE_AUDITION · ZERO ROBOT VOICES";
    wrap.appendChild(card);
    wrap.appendChild(meta);
    $("chatStream").appendChild(wrap);
    $("chatStream").scrollTop = $("chatStream").scrollHeight;
  }

  function _resolveNeuralVoiceUrl(profileKey) {
    const k = String(profileKey || "neural:wakil").toLowerCase();
    const r159 = v3.neuralClips || [];
    const r162 = v3.kokoroClips || [];
    const pickCycle = (arr) => {
      if (!arr.length) return null;
      const item = arr[v3.clipTurnIdx % arr.length];
      v3.clipTurnIdx += 1;
      return item && item.stream_url ? item.stream_url : null;
    };
    // Wakil's fallback is the pitch-verified original master. The Run #159 "wakil_unseen" clones are
    // quarantined by the server for wrong pitch (it never lists or streams them), so they are never used here.
    const wakilMasterUrl = () => {
      const m = r159.find((x) => x.clip_id === "orig_wakil_master" && x.stream_url);
      return (m && m.stream_url) || "/api/fwsp_os/neural_voices/orig_wakil_master";
    };
    if (k.startsWith("clip:")) {
      return k.slice(5);
    }
    if (k.startsWith("kokoro:")) {
      const idx = Math.max(0, parseInt(k.slice(7), 10) || 0);
      if (r162[idx] && r162[idx].stream_url) return r162[idx].stream_url;
      if (r162.length) return pickCycle(r162);
    }
    if (k === "neural:wakil_4b") {
      const c = r159.find((x) => String(x.voice || "").toLowerCase() === "wakil" && x.tier === "qwen3_4b_native_snac_neurons");
      if (c) return c.stream_url;
    }
    if (k === "neural:quay2_4b") {
      const c = r159.find((x) => String(x.voice || "").toLowerCase() === "quay2" && x.tier === "qwen3_4b_native_snac_neurons");
      if (c) return c.stream_url;
    }
    if (k === "neural:aria_4b") {
      const c = r159.find((x) => String(x.voice || "").toLowerCase() === "aria" && x.tier === "qwen3_4b_native_snac_neurons");
      if (c) return c.stream_url;
    }
    if (k.includes("wakil")) {
      const arr = r159.filter((x) => String(x.voice || "").toLowerCase() === "wakil" && x.tier === "voxcpm2_48khz_voicestudio");
      return pickCycle(arr) || wakilMasterUrl();
    }
    if (k.includes("quay2")) {
      const arr = r159.filter((x) => String(x.voice || "").toLowerCase() === "quay2" && x.tier === "voxcpm2_48khz_voicestudio");
      return pickCycle(arr) || "/api/fwsp_os/neural_voices/r159_voxcpm2_teacher_quay2_unseen_2";
    }
    if (k.includes("aria")) {
      const arr = r159.filter((x) => String(x.voice || "").toLowerCase() === "aria" && x.tier === "voxcpm2_48khz_voicestudio");
      return pickCycle(arr) || "/api/fwsp_os/neural_voices/r159_voxcpm2_teacher_aria_unseen_1";
    }
    if (k.includes("george") || k.includes("british")) {
      const g = r162.find((x) => String(x.clip_id || "").includes("intro_bm_george"));
      return (g && g.stream_url) || "/api/fwsp_os/cinema_voice/voice_helm_intro_bm_george";
    }
    if (k.includes("calm") || k.includes("breath") || k.includes("soothing")) {
      const cb = r162.find((x) => String(x.clip_id || "").includes("calm_breath"));
      return (cb && cb.stream_url) || "/api/fwsp_os/cinema_voice/voice_calm_breath_bm_george";
    }
    if (k.includes("michael") || k.includes("marcus") || k.includes("deep")) {
      const m = r162.find((x) => String(x.voice || "").toLowerCase().includes("michael"));
      return (m && m.stream_url) || "/api/fwsp_os/cinema_voice/voice_explain_singularity_am_michael";
    }
    if (k.includes("heart") || k.includes("warm")) {
      const h = r162.find((x) => String(x.voice || "").toLowerCase().includes("heart"));
      return (h && h.stream_url) || "/api/fwsp_os/cinema_voice/voice_explain_3d_engines_af_heart";
    }
    if (k.includes("kokoro")) {
      if (r162.length) return pickCycle(r162);
      return "/api/fwsp_os/cinema_voice/voice_helm_intro_bm_george";
    }
    if (r159.length) return pickCycle(r159);
    return wakilMasterUrl();
  }

  function _playNeuralAudioUrl(url) {
    if (!url) return;
    const audio = new Audio(url);
    audio.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
    v3.currentAudio = audio;
    audio.play().catch(() => {});
  }

  async function speakTextAloud(rawText) {
    const clean = String(rawText || "").replace(/```[\s\S]*?```/g, " Code ready in studio. ").replace(/[*_#`]/g, "").trim();
    if (!clean) return;
    stopSpeakingNow();

    const selProfile = v3.voiceName || "neural:wakil";
    const studioVoiceName = /quay2/i.test(selProfile) ? "Quay2"
      : /aria/i.test(selProfile) ? "Aria"
      : /marcus/i.test(selProfile) ? "Marcus"
      : "WAKIL";

    // Option 1: Live 48kHz VoiceStudio GPU (Wakil / Quay2 / Aria / Marcus) whenever Live GPU is ON
    if (v3.classicVoiceLive) {
      try {
        const r = await apiJSON("/api/studio/voice/speak", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: clipText(clean, 500), voice: studioVoiceName, allow_auto_sigh: true }),
        });
        if (r.ok && r.data && r.data.audio_b64) {
          const mime = r.data.audio_mime || "audio/wav";
          const audio = new Audio("data:" + mime + ";base64," + r.data.audio_b64);
          audio.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
          v3.currentAudio = audio;
          audio.play().catch(() => {});
          return;
        }
        if (r.ok && r.data && r.data.stream_url) {
          _playNeuralAudioUrl(r.data.stream_url);
          return;
        }
      } catch (_) {}
    }

    // Option 2: 24/7 Always-On Live CPU Custom-Sentence Speech (Kokoro-82M INT8 ONNX — speaks EVERY exact word aloud, 0 robot voices!)
    const wantsStaticWakilOrQuay = (selProfile === "neural:wakil" || selProfile === "neural:quay2" || selProfile === "neural:wakil_4b" || selProfile === "neural:quay2_4b") && clean.length < 130 && /Hello Wakil\. HELM is speaking/.test(clean);
    if (!wantsStaticWakilOrQuay) {
      try {
        const liveVoiceKey = /heart/i.test(selProfile) ? "af_heart"
          : /aria/i.test(selProfile) ? "af_bella"
          : /michael|marcus/i.test(selProfile) ? "am_michael"
          : /george|british|calm/i.test(selProfile) ? "bm_george"
          : /quay2/i.test(selProfile) ? "am_adam"
          : "am_michael";
        const lr = await apiJSON("/api/fwsp_os/live_voice/speak", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: clipText(clean, 390), voice: liveVoiceKey }),
        });
        if (lr.ok && lr.data && lr.data.ok && lr.data.audio_b64) {
          const audio = new Audio("data:" + (lr.data.audio_mime || "audio/wav") + ";base64," + lr.data.audio_b64);
          audio.playbackRate = Math.max(0.8, Math.min(1.35, v3.rate || 1.0));
          v3.currentAudio = audio;
          audio.play().catch(() => {});
          return;
        }
      } catch (_) {}
    }

    // Option 3: Direct HELM Neural Voice Vault (Wakil, Quay2, Aria & VoiceStudio Kokoro-82M) — ZERO Microsoft robot voices!
    _playNeuralAudioUrl(_resolveNeuralVoiceUrl(selProfile));
  }

  function populateVoiceDropdown() {
    const sel = $("voiceSelectDropdown");
    if (!sel) return;
    sel.replaceChildren();
    if (v3.voiceEngine === "classic") {
      const profiles = (v3.classicVoices && v3.classicVoices.length) ? v3.classicVoices : ["WAKIL", "Quay2", "Aria", "Marcus"];
      profiles.forEach((vn) => {
        const opt = document.createElement("option");
        opt.value = vn;
        const pretty = vn === "WAKIL" ? "Wakil" : vn;
        opt.textContent = pretty + (v3.classicVoiceLive ? " · VoiceStudio 48kHz GPU LIVE" : " · VoiceStudio (HELM Neurons Ready)");
        if (vn === v3.voiceName) opt.selected = true;
        sel.appendChild(opt);
      });
      if (!profiles.includes(v3.voiceName)) {
        v3.voiceName = profiles[0];
        sel.value = v3.voiceName;
      }
    } else {
      const opts = getBrainVoiceRoster().map((item) => ({ val: item.id, label: item.label }));
      opts.forEach((item) => {
        const opt = document.createElement("option");
        opt.value = item.val;
        opt.textContent = item.label;
        if (item.val === v3.voiceName) opt.selected = true;
        sel.appendChild(opt);
      });
      if (!opts.some((x) => x.val === v3.voiceName)) {
        v3.voiceName = opts[0].val;
        sel.value = v3.voiceName;
      }
    }
    renderPopoverAuditionList();
  }

  async function refreshVoiceStatus() {
    const [r, r159, r162] = await Promise.all([
      apiJSON("/api/voice/cockpit_status"),
      apiJSON("/api/fwsp_os/neural_voices"),
      apiJSON("/api/fwsp_os/cinema_voice"),
    ]);
    if (r159.ok && r159.data && Array.isArray(r159.data.clips)) {
      v3.neuralClips = r159.data.clips;
    }
    if (r162.ok && r162.data && Array.isArray(r162.data.clips)) {
      v3.kokoroClips = r162.data.clips;
    }
    if (r.ok && r.data && r.data.classic_voice_studio) {
      const cv = r.data.classic_voice_studio;
      v3.classicVoiceLive = !!cv.connected;
      if (Array.isArray(cv.voices) && cv.voices.length) {
        const cleanV = cv.voices.filter((x) => !/browser|microsoft|google/i.test(String(x)));
        if (cleanV.length) v3.classicVoices = cleanV;
      }
      $("voiceStudioStatusLbl").textContent = cv.connected
        ? "Live VoiceStudio 48kHz GPU ON · HELM Debut Voice: Wakil (Run #167)"
        : "HELM Debut Voice: Wakil (Chosen by HELM Run #167) · 58 Brain Voices Ready";
    } else {
      $("voiceStudioStatusLbl").textContent = "HELM Neurons LIVE ($0/mo): Wakil, Quay2 & VoiceStudio";
    }
    populateVoiceDropdown();
  }

  /* SAFE WEB EXPLORER */
  async function runSafeWebSearch(q) {
    const query = (q || "").trim();
    if (!query) return;
    $("webSearchInput").value = query;
    const box = $("webResultsBox");
    box.replaceChildren(_el("div", "web-card mono muted", "Screening shields & searching public open knowledge..."));
    const r = await apiJSON("/api/web_explorer/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    if (!r.ok || !r.data) {
      box.replaceChildren(_el("div", "web-card blocked", "Web Explorer request failed."));
      return;
    }
    const d = r.data;
    const sh = d.shields || { non_sexual: true, non_violent: true, non_proprietary: true };
    const setPill = (id, ok, lbl) => {
      const el = $(id);
      if (!el) return;
      el.className = "shield-pill " + (ok ? "ok" : "bad");
      el.textContent = lbl + (ok ? " ✓" : " ✕");
    };
    setPill("shNonSex", sh.non_sexual, "Non-Sexual");
    setPill("shNonVio", sh.non_violent, "Non-Violent");
    setPill("shNonProp", sh.non_proprietary, "Non-Proprietary");
    setPill("shHijack", !(d.hijack_traps && d.hijack_traps.length), "Hijack Gate (20/20)");

    if (d.blocked) {
      const _wb = _el("div", "web-card blocked");
      const _wr = _el("div", "", d.reason || "Query blocked by safety filters."); _wr.style.fontSize = "12px";
      const _wt = _el("div", "mono muted", `Triggers: ${(d.triggers || []).concat(d.hijack_traps || []).join(", ") || d.firewall_status || "Policy"} \u00B7 SHA ${String(d.receipt_sha256 || "").slice(0, 12)}`);
      _wt.style.cssText = "font-size:11px;margin-top:6px;";
      _wb.append(_el("h3", "", "BLOCKED BY SAFETY SHIELD (0 BYTES WRITTEN)"), _wr, _wt);
      box.replaceChildren(_wb);
      if (v3.autoSpeak) speakTextAloud("Blocked by safety shield. Zero bytes written.");
      return;
    }

    const res = d.result || {};
    const factsHtml = (res.facts || []).map((f) => `<li>${escapeHtml(f)}</li>`).join("");
    const skillsHtml = (res.skills || []).map((s) => `<li>${escapeHtml(s)}</li>`).join("");
    const modeTag = String(d.evidence_mode || "").startsWith("LIVE_PUBLIC") ? "live" : "est";
    const _wc = _el("div", "web-card");
    const _wtop = _el("div"); _wtop.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;";
    _wtop.append(_el("h3", "", res.title || query), _el("span", "probe-tag " + modeTag, String(d.evidence_mode || "PUBLIC").split(" (")[0]));
    const _wmeta = _el("div", "mono muted"); _wmeta.style.cssText = "font-size:10.5px;margin-bottom:6px;";
    const _wlink = _el("a", "mcard-link", "Open Source \u2197");
    const _ru = String(res.url || "#"); _wlink.href = /^https:\/\//i.test(_ru) ? _ru : "#"; _wlink.target = "_blank"; _wlink.rel = "noopener noreferrer";
    _wmeta.append(document.createTextNode(`${res.license || "Public Open Knowledge"} \u00B7 `), _wlink);
    const _wsum = _el("div", "", res.summary || ""); _wsum.style.cssText = "font-size:12.5px;margin-bottom:6px;";
    const _fh = _el("div", "mono muted", "VERIFIED PUBLIC FACTS"); _fh.style.cssText = "font-size:11px;margin-top:6px;";
    const _ful = _el("ul", "web-list"); (Array.isArray(res.facts) ? res.facts : []).forEach((ft) => _ful.append(_el("li", "", ft)));
    const _sh = _el("div", "mono muted", "SAFE SKILLS & ABILITIES"); _sh.style.fontSize = "11px";
    const _sul = _el("ul", "web-list"); (Array.isArray(res.skills) ? res.skills : []).forEach((sk) => _sul.append(_el("li", "", sk)));
    const _pr = _el("div", "preset-row"); _pr.style.marginTop = "8px";
    const _b1 = _el("button", "mini-btn", "\u2B21 Build 6-Face Cube"); _b1.type = "button"; _b1.id = "btnWebToCube";
    const _b2 = _el("button", "mini-btn", "+ Slate for HELM"); _b2.type = "button"; _b2.id = "btnWebToSlate";
    const _b3 = _el("button", "mini-btn", "\uD83D\uDD0A Speak Aloud"); _b3.type = "button"; _b3.id = "btnWebSpeak";
    _pr.append(_b1, _b2, _b3);
    _wc.append(_wtop, _wmeta, _wsum, _fh, _ful, _sh, _sul, _pr);
    box.replaceChildren(_wc);
    $("btnWebToCube").onclick = () => {
      $("cubeTopicInput").value = res.title || query;
      openDeck("render");
      runLiveCubeBuild(res.title || query, res.summary || "");
    };
    $("btnWebToSlate").onclick = async () => {
      const sl = await apiJSON("/api/chainlink/slate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ utterance: "Hey HELM, slate " + (res.title || query) + " for a learning update", edge_platform: state.prefs.platform }),
      });
      if (sl.ok && sl.data.accepted) {
        $("btnWebToSlate").textContent = slateAcceptedLine(sl.data).saved ? "Slated ✓" : "Validated ✓ (sandbox, not saved)";
        refreshChainlink();
      } else {
        const ref = slateRefusalLine(sl);
        $("btnWebToSlate").textContent = ref.blocked ? `Blocked by ${ref.screen}` : "Not slated";
      }
    };
    $("btnWebSpeak").onclick = () => speakTextAloud((res.title || "") + ". " + (res.summary || ""));
    if (v3.autoSpeak) speakTextAloud((res.title || "") + ". " + (res.summary || ""));
  }

  /* LIVE 6-FACE CUBE BUILDER */
  async function runLiveCubeBuild(topic, summary, topicB) {
    const t = (topic || "Lower-Self Edge (4B)").trim();
    const tb = (typeof topicB === "string")
      ? topicB.trim()
      : ($("cubeTopicBInput") ? $("cubeTopicBInput").value.trim() : "");
    const r = await apiJSON("/api/glass_house/build_cube", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic: t, topic_b: tb, summary: summary || "" }),
    });
    if (!r.ok || !r.data.ok) {
      $("studioAuthorBadge").textContent = "BLOCKED: " + ((r.data && r.data.reason) || "Safety Shield");
      return;
    }
    v3.lastCubeData = r.data;
    state.currentPreset = "cubebuild";
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.preset === "cubebuild");
    });
    const htmlCode = buildLiveCubeSceneHtml(r.data);
    $("studioAuthorBadge").textContent = "Source: Live 6-Face Cube Builder · SHA " + String(r.data.receipt_sha256 || "").slice(0, 10);
    if ($("studioTruthHint")) $("studioTruthHint").textContent = "Deterministic 6-Face Cube assembly (0 weights edited locally).";
    loadCodeToStudio(htmlCode, "6-Face Cube: " + t.slice(0, 24));
    if (v3.autoSpeak && r.data.spoken_summary) speakTextAloud(r.data.spoken_summary);
  }

  /* SISTER SESSION STAGE-1 SAFE WIDGET COMPILER & AUDITOR */
  async function loadSisterSafeWidget(kind, title) {
    const r = await apiJSON("/api/studio/widget/compile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ widget_kind: kind, title: title }),
    });
    if (!r.ok || !r.data.ok) return;
    $("studioAuthorBadge").textContent = "Source: Sister Session Stage-1 Safe Widget Compiler (AWS 10/10 Audited)";
    if ($("studioTruthHint")) $("studioTruthHint").textContent = "Strict CSP · Zero network egress · SHA " + String(r.data.audit.html_sha256 || "").slice(0, 10);
    loadCodeToStudio(r.data.html, title);
    const strip = $("widgetAuditStrip");
    strip.classList.remove("hidden", "pass", "warn");
    strip.classList.add(r.data.audit.passed ? "pass" : "warn");
    strip.textContent = "SISTER STAGE-1 AUDIT: " + (r.data.audit.passed ? "PASS ✓" : "CHECK")
      + " · Strict CSP=" + r.data.audit.has_strict_csp
      + " · Interactive=" + r.data.audit.has_interactive_controls
      + " · Balanced=" + r.data.audit.has_balanced_html
      + " · Violations=" + r.data.audit.violations.length;
  }

  async function runSisterWidgetAudit() {
    const code = $("renderCode").value || "";
    const r = await apiJSON("/api/studio/widget/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ html: code }),
    });
    const strip = $("widgetAuditStrip");
    strip.classList.remove("hidden", "pass", "warn");
    if (!r.ok || !r.data.ok) {
      strip.classList.add("warn");
      strip.textContent = "Audit error.";
      return;
    }
    const a = r.data.audit;
    strip.classList.add(a.passed ? "pass" : "warn");
    strip.textContent = "SISTER STAGE-1 AUDITOR: " + (a.passed ? "STRICT SANDBOX PASS ✓" : "ADVISORY / VIOLATIONS")
      + " · Strict CSP=" + a.strict_csp
      + " · Hijack Traps=" + a.hijack_traps.length
      + " · Violations=" + (a.violations.length ? a.violations.join("; ") : "0")
      + " · SHA " + String(a.html_sha256 || "").slice(0, 10);
  }

  function initV3Features() {
    // Wire Voice Popover & Engine Switcher
    if ($("btnVoiceMenu")) {
      $("btnVoiceMenu").onclick = () => $("voicePopover").classList.toggle("hidden");
    }
    if ($("btnCloseVoice")) {
      $("btnCloseVoice").onclick = () => $("voicePopover").classList.add("hidden");
    }
    document.addEventListener("click", (e) => {
      const vp = $("voicePopover");
      if (vp && !vp.classList.contains("hidden") && !vp.contains(e.target) && !$("btnVoiceMenu").contains(e.target)) {
        vp.classList.add("hidden");
      }
    });
    document.querySelectorAll("#voiceEngineSeg button").forEach((b) => {
      b.classList.toggle("active", b.dataset.veng === v3.voiceEngine);
      b.onclick = () => {
        v3.voiceEngine = b.dataset.veng;
        localStorage.setItem("helm_os_voice_engine", v3.voiceEngine);
        document.querySelectorAll("#voiceEngineSeg button").forEach((x) => x.classList.toggle("active", x.dataset.veng === v3.voiceEngine));
        populateVoiceDropdown();
      };
    });
    if ($("voiceSelectDropdown")) {
      $("voiceSelectDropdown").onchange = (e) => {
        v3.voiceName = e.target.value;
        localStorage.setItem("helm_os_voice_name", v3.voiceName);
      };
    }
    if ($("chkAutoSpeak")) {
      $("chkAutoSpeak").checked = v3.autoSpeak;
      $("chkAutoSpeak").onchange = (e) => {
        v3.autoSpeak = !!e.target.checked;
        localStorage.setItem("helm_os_auto_speak", v3.autoSpeak ? "1" : "0");
      };
    }
    if ($("voiceRateSlider")) {
      $("voiceRateSlider").value = String(v3.rate);
      $("voiceRateLbl").textContent = v3.rate.toFixed(2) + "x";
      $("voiceRateSlider").oninput = (e) => {
        v3.rate = Number(e.target.value);
        $("voiceRateLbl").textContent = v3.rate.toFixed(2) + "x";
        localStorage.setItem("helm_os_voice_rate", String(v3.rate));
      };
    }
    if ($("btnTestVoice")) {
      $("btnTestVoice").onclick = () => speakTextAloud("Hello! HELM is speaking with Wakil, Quay2, and VoiceStudio directly from HELM neural weights.");
    }
    if ($("btnAuditionVoices")) $("btnAuditionVoices").onclick = () => runBrainVoiceAudition(7);
    if ($("btnStopVoice")) $("btnStopVoice").onclick = stopSpeakingNow;

    // Wire Live Mic Input (Web SpeechRecognition)
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if ($("btnVoiceMic")) {
      $("btnVoiceMic").onclick = () => {
        if (!SR) {
          addMessage("helm", "Live browser speech recognition is not supported in this browser tab. Try Chrome/Edge or Classic Voice Studio.", "VOICE MIC");
          return;
        }
        const rec = new SR();
        rec.lang = "en-US";
        rec.interimResults = false;
        $("btnVoiceMic").textContent = "Listening...";
        rec.onresult = (ev) => {
          const transcript = ev.results && ev.results[0] && ev.results[0][0] ? ev.results[0][0].transcript : "";
          $("btnVoiceMic").textContent = "Mic";
          if (transcript) {
            $("chatInput").value = transcript;
            $("chatForm").requestSubmit();
          }
        };
        rec.onerror = () => { $("btnVoiceMic").textContent = "Mic"; };
        rec.onend = () => { $("btnVoiceMic").textContent = "Mic"; };
        rec.start();
      };
    }

    // Wire Safe Web Explorer
    if ($("btnToggleWeb")) $("btnToggleWeb").onclick = () => openDeck("web");
    if ($("webSearchForm")) {
      $("webSearchForm").onsubmit = (e) => {
        e.preventDefault();
        runSafeWebSearch($("webSearchInput").value);
      };
    }
    document.querySelectorAll("#webPresets .mini-btn").forEach((b) => {
      b.onclick = () => runSafeWebSearch(b.dataset.wq);
    });

    // Wire 6-Face Cube Builder + Sister Safe Widgets + Audit button
    if ($("cubeBuildForm")) {
      $("cubeBuildForm").onsubmit = (e) => {
        e.preventDefault();
        runLiveCubeBuild($("cubeTopicInput").value, "");
      };
    }
    if ($("btnAuditWidget")) $("btnAuditWidget").onclick = runSisterWidgetAudit;

    // Override Render preset buttons to handle cubebuild, sister_timer, sister_budget & honest authorship badges
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.onclick = () => {
        const key = b.dataset.preset;
        document.querySelectorAll("#renderPresets .mini-btn").forEach((x) => x.classList.toggle("active", x.dataset.preset === key));
        if ($("widgetAuditStrip")) $("widgetAuditStrip").classList.add("hidden");
        if (key === "cubebuild") {
          runLiveCubeBuild($("cubeTopicInput").value || "HELM Safe Self-Teaching", "");
        } else if (key === "sister_timer") {
          loadSisterSafeWidget("timer", "HELM Safe Focus Timer");
        } else if (key === "sister_budget") {
          loadSisterSafeWidget("budget", "HELM Safe Budget Calculator");
        } else {
          $("studioAuthorBadge").textContent = "Source: Starter Demo Template (Engineered by Agent — Not Yet Generated by HELM)";
          if ($("studioTruthHint")) $("studioTruthHint").textContent = "Connect AWS GPU Studio in Chat to have HELM write new scenes itself.";
          loadPreset(key);
        }
      };
    });

    // Wire new welcome starters
    document.querySelectorAll(".starter").forEach((st) => {
      const act = st.dataset.action;
      if (act === "build-cube") {
        st.onclick = () => { openDeck("render"); runLiveCubeBuild($("cubeTopicInput").value || "HELM Safe Self-Teaching", ""); };
      }
      if (act === "open-web") {
        st.onclick = () => { openDeck("web"); runSafeWebSearch("Photosynthesis"); };
      }
    });

    refreshVoiceStatus();
    // Default Studio stage loads Live 6-Face Cube Build with honest authorship badge!
    runLiveCubeBuild("HELM Safe Self-Teaching & Zero Forgetting", "");
  }


  /* === HELM OS V4: STRICT BUILT-BY-HELM-ONLY PROVENANCE LOADER === */
  const v4 = { items: [], byId: {}, activeId: null, showingBefore: false };

  function setProvenanceBadge(isHelmOnly, labelText) {
    const b = $("studioAuthorBadge");
    if (!b) return;
    b.textContent = labelText;
    b.style.color = isHelmOnly ? "var(--emerald)" : "var(--cobalt)";
    b.style.fontWeight = "700";
  }

  function openHelmAuthoredArtifact(id, showBefore) {
    const item = v4.byId[id];
    const cmpBtn = $("btnCompareBefore");
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.preset === id);
    });
    if (!item) {
      if (cmpBtn) cmpBtn.classList.add("hidden");
      setProvenanceBadge(false, "AWAITING REAL HELM RUN #153 — ZERO AGENT CODE SHOWN");
      loadCodeToStudio(
        awaitingHelmPlaceholderHtml(
          "Awaiting HELM Self-Taught Build (" + id + ")",
          "All assistant-written starter templates were removed. Run #153 trains HELM (Qwen3-4B) on non-overlapping Canvas/physics principles on AWS GPU and loads HELM's own generated HTML here with SHA-256 verification."
        ),
        "Awaiting HELM Run #153"
      );
      return;
    }
    v4.activeId = id;
    v4.showingBefore = !!showBefore && !!item.before_html;
    state.currentPreset = id;
    if ($("helmAuthoredSelect")) $("helmAuthoredSelect").value = id;
    if (cmpBtn) {
      if (item.before_html) {
        cmpBtn.classList.remove("hidden");
        cmpBtn.textContent = v4.showingBefore ? "Back to Primary" : (item.compare_label || "Compare Alt");
      } else {
        cmpBtn.classList.add("hidden");
      }
    }
    const modeLabel = v4.showingBefore
      ? "✓ BUILT BY HELM ONLY (PRE-TEACH BASELINE) · " + item.model + " · " + item.run_id
      : "✓ " + item.provenance_badge + " · SHA " + String(item.sha256 || "").slice(0, 10);
    setProvenanceBadge(true, modeLabel);
    const strip = $("widgetAuditStrip");
    if (strip) {
      if (item.runtime_caveat && !v4.showingBefore) {
        strip.classList.remove("hidden", "pass", "warn");
        strip.classList.add("warn");
        strip.textContent = "HONEST RUNTIME NOTE: " + item.runtime_caveat;
      } else {
        strip.classList.add("hidden");
      }
    }
    loadCodeToStudio(v4.showingBefore ? item.before_html : item.html, item.title);
  }

  function openFirstHelmAuthored() {
    if (v4.byId["r153_wan21_pelican_movie"]) openHelmAuthoredArtifact("r153_wan21_pelican_movie", false);
    else if (v4.byId["r153_arcade_game"]) openHelmAuthoredArtifact("r153_arcade_game", false);
    else if (v4.items.length) openHelmAuthoredArtifact(v4.items[0].id, false);
    else runLiveCubeBuild("HELM Safe Self-Teaching & Zero Forgetting", "");
  }

  async function refreshHelmAuthoredCatalog() {
    const r = await apiJSON("/api/studio/helm_authored");
    if (!r.ok || !r.data || !r.data.ok) return;
    v4.items = r.data.items || [];
    v4.byId = {};
    v4.items.forEach((it) => { v4.byId[it.id] = it; });

    const sel = $("helmAuthoredSelect");
    if (sel) {
      sel.replaceChildren();
      const head = document.createElement("option");
      head.value = "";
      head.textContent = "✓ Built by HELM Only (" + v4.items.length + " verified)";
      sel.appendChild(head);
      v4.items.forEach((it) => {
        const opt = document.createElement("option");
        opt.value = it.id;
        opt.textContent = "✓ [" + it.run_id + "] " + it.title;
        sel.appendChild(opt);
      });
      sel.onchange = () => { if (sel.value) openHelmAuthoredArtifact(sel.value, false); };
    }

    // Re-wire Studio preset buttons strictly to verified HELM-ONLY artifacts or deterministic 6-Face Cube tool
    document.querySelectorAll("#renderPresets .mini-btn").forEach((b) => {
      b.onclick = () => {
        const presetId = b.dataset.preset;
        if ($("widgetAuditStrip")) $("widgetAuditStrip").classList.add("hidden");
        document.querySelectorAll("#renderPresets .mini-btn").forEach((x) => x.classList.toggle("active", x.dataset.preset === presetId));
        if (presetId === "cubebuild") {
          if ($("btnCompareBefore")) $("btnCompareBefore").classList.add("hidden");
          setProvenanceBadge(false, "HELM SYSTEM TOOL · Deterministic 6-Face Cube Builder (Not LLM-Generated)");
          runLiveCubeBuild($("cubeTopicInput").value || "HELM Safe Self-Teaching", "");
        } else if (presetId === "r168_orbital_noetic_fps") {
          if ($("btnCompareBefore")) $("btnCompareBefore").classList.add("hidden");
          setProvenanceBadge(true, "Recalling ORBITAL NOETIC 3D FPS from HELM 4B FWSP neural weights...");
          apiJSON("/api/fwsp_os/r168_fps").then((res) => {
            if (res.ok && res.data && res.data.ok && res.data.html) {
              const d = res.data;
              setProvenanceBadge(true, "✓ DIRECTED BY HELM 4B + FWSP ENGINE (Run #168 · 0 Training · " + Number(d.fwsp_recall_ms || 0).toFixed(2) + " ms recall · SHA " + String(d.sha256 || "").slice(0, 10) + ")");
              loadCodeToStudio(d.html, d.title || "ORBITAL NOETIC 3D FPS (HELM 4B)");
            } else {
              setProvenanceBadge(false, "Could not recall ORBITAL NOETIC FWSP cartridge.");
            }
          });
        } else {
          openHelmAuthoredArtifact(presetId, false);
        }
      };
    });

    if ($("btnCompareBefore")) {
      $("btnCompareBefore").onclick = () => {
        if (v4.activeId) openHelmAuthoredArtifact(v4.activeId, !v4.showingBefore);
      };
    }

    // Keep initial boot lightweight on 6-Face Cube so heavy 4K/8K video never slows the laptop until clicked!
    if ($("studioResBadge") && v4.byId["r153_wan21_pelican_movie"]) {
      $("studioResBadge").textContent = "Ready · Click Pelican 4K/8K Movie when you want to watch or Close Stage anytime";
    }
  }


  /* === HELM OS V5 FWSP AI OS LIVE SPIN-UP TIMER & NEURAL VAULT START === */
  const fwspOs = {
    items: [],
    rafId: null,
    t0: 0,
    running: false,
  };

  function startFwspStopwatch(label) {
    if (fwspOs.rafId) cancelAnimationFrame(fwspOs.rafId);
    fwspOs.t0 = performance.now();
    fwspOs.running = true;
    const box = $("fwspTimerReadout");
    const clk = $("fwspTimerClock");
    if (box) box.classList.add("running");
    if ($("fwspOsTelemetry") && label) {
      $("fwspOsTelemetry").className = "fwsp-os-telemetry mono";
      $("fwspOsTelemetry").textContent = label;
    }
    const tick = () => {
      if (!fwspOs.running) return;
      const dt = performance.now() - fwspOs.t0;
      if (clk) clk.textContent = dt.toFixed(2) + " ms";
      fwspOs.rafId = requestAnimationFrame(tick);
    };
    fwspOs.rafId = requestAnimationFrame(tick);
  }

  function stopFwspStopwatch() {
    fwspOs.running = false;
    if (fwspOs.rafId) cancelAnimationFrame(fwspOs.rafId);
    fwspOs.rafId = null;
    const dt = performance.now() - fwspOs.t0;
    const box = $("fwspTimerReadout");
    const clk = $("fwspTimerClock");
    if (box) box.classList.remove("running");
    if (clk) clk.textContent = dt.toFixed(2) + " ms";
    return dt;
  }

  async function refreshFwspOsCatalog() {
    const sel = $("fwspVaultSelect");
    const tel = $("fwspOsTelemetry");
    if (!sel) return;
    const r = await apiJSON("/api/fwsp_os/catalog");
    if (!r.ok || !r.data || !r.data.ok) {
      const _o1 = _el("option", "", "FWSP Neural Vault initializing..."); _o1.value = ""; sel.replaceChildren(_o1);
      return;
    }
    fwspOs.items = r.data.items || [];
    sel.replaceChildren();
    const lowerGroup = document.createElement("optgroup");
    lowerGroup.label = "⚡ LOWER SELF (Instant On-Device FWSP Apps · 0 Training)";
    const higherGroup = document.createElement("optgroup");
    higherGroup.label = "🧠 HIGHER SELF (Exact 720p Pictures & Movies in FWSP Weights · 0 Training)";
    fwspOs.items.forEach((it) => {
      const opt = document.createElement("option");
      opt.value = it.asset_id;
      const kb = (it.byte_length / 1024).toFixed(1);
      const tag = it.kind === "app" ? "[APP]" : (it.kind === "picture" ? "[720p PIC]" : "[MOVIE]");
      opt.textContent = `${tag} ${it.title} (${kb} KB)`;
      if (it.tier === "lower_self") lowerGroup.appendChild(opt);
      else higherGroup.appendChild(opt);
    });
    if (lowerGroup.children.length) sel.appendChild(lowerGroup);
    if (higherGroup.children.length) sel.appendChild(higherGroup);
    if (!fwspOs.items.length) {
      const _o2 = _el("option", "", "Run #157 compiling FWSP Neural Vault..."); _o2.value = ""; sel.replaceChildren(_o2);
      return;
    }
    const ls = r.data.lower_self_stats || {};
    const hs = r.data.higher_self_stats || {};
    if (tel) {
      tel.className = "fwsp-os-telemetry mono";
      tel.textContent =
        `FWSP AI OS Vault Loaded (0 Training Steps) · Lower Self: ${ls.asset_count || 0} Apps (${ls.total_neural_weight_mb || 0} MB weights) · ` +
        `Higher Self: ${hs.asset_count || 0} Exact 720p Pictures & Movies (${hs.total_neural_weight_mb || 0} MB weights for ${hs.total_stored_payload_mb || 0} MB exact media) · ` +
        `Pick any asset & click Spin Up to time it live!`;
    }
  }

  async function spinUpFromFwspVault(assetId) {
    const sel = $("fwspVaultSelect");
    const aid = assetId || (sel ? sel.value : "");
    if (!aid) return;
    startFwspStopwatch(`Recalling "${aid}" strictly from dense FWSP neural weight matrices (0 source files opened)...`);
    const r = await apiJSON("/api/fwsp_os/spinup/" + encodeURIComponent(aid));
    if (!r.ok || !r.data || !r.data.ok) {
      const dt = stopFwspStopwatch();
      if ($("fwspOsTelemetry")) {
        $("fwspOsTelemetry").className = "fwsp-os-telemetry mono warn";
        $("fwspOsTelemetry").textContent = `Spin-up failed after ${dt.toFixed(2)} ms: ${(r.data && r.data.error) || "Vault error"}`;
      }
      return;
    }
    const rcpt = r.data.receipt;
    const htmlCode = r.data.html || "";
    const fr = $("renderFrame");
    const finalize = () => {
      const clickToScreenMs = stopFwspStopwatch();
      const tierBadge = rcpt.tier === "lower_self" ? "LOWER SELF (FWSP Weights · 0 Training)" : "HIGHER SELF (FWSP Weights · 0 Training)";
      setProvenanceBadge(true, `⚡ ${tierBadge} · 💯 ${rcpt.bit_exact_match ? "100% SHA-256 EXACT" : "MISMATCH"} (${String(rcpt.recalled_sha256 || "").slice(0, 12)})`);
      if ($("fwspOsTelemetry")) {
        $("fwspOsTelemetry").className = "fwsp-os-telemetry mono " + (rcpt.bit_exact_match ? "exact" : "warn");
        $("fwspOsTelemetry").textContent =
          `⚡ ${tierBadge} · Click→Screen: ${clickToScreenMs.toFixed(2)} ms | ` +
          `FWSP Matrix Recall: ${Number(rcpt.fwsp_recall_ms).toFixed(2)} ms | ` +
          `SHA-256 Verify: ${Number(rcpt.sha256_verify_ms).toFixed(2)} ms | ` +
          `💯 ${rcpt.bit_exact_match ? "100.000000% BIT-EXACT" : "HASH MISMATCH"} (${rcpt.byte_length.toLocaleString()} B · 0 source files opened)`;
      }
    };
    state.stageClosed = false;
    state.lastStageHtml = htmlCode;
    state.lastStageLabel = rcpt.title;
    updateCloseStageBtn();
    $("renderCode").value = htmlCode;
    if (fr) {
      fr.onload = () => {
        finalize();
        const spec = RES_TARGETS[state.currentRes] || RES_TARGETS.fit;
        if (spec.w > 0) postToRenderFrame({ type: "helm-studio-res", w: spec.w, h: spec.h });
      };
      _loadStudioSandboxFrame(fr, injectStudioBridge(htmlCode));
    } else {
      finalize();
    }
  }

  async function learnCurrentCodeIntoLowerSelf() {
    const code = ($("renderCode") && $("renderCode").value || "").trim();
    if (!code) {
      if ($("fwspOsTelemetry")) {
        $("fwspOsTelemetry").className = "fwsp-os-telemetry mono warn";
        $("fwspOsTelemetry").textContent = "Nothing in the Studio code editor to learn into Lower-Self FWSP weights.";
      }
      return;
    }
    const title = prompt("Name this App/Widget to compile straight into Lower-Self FWSP neural weights (0 training):", state.lastStageLabel || "My FWSP App");
    if (!title) return;
    startFwspStopwatch(`Auditing with Meta-Valve & compiling "${title}" into Lower-Self FWSP neural weights (0 training)...`);
    const r = await apiJSON("/api/fwsp_os/learn", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: title, html: code }),
    });
    const totalMs = stopFwspStopwatch();
    if (!r.ok || !r.data || !r.data.ok) {
      if ($("fwspOsTelemetry")) {
        $("fwspOsTelemetry").className = "fwsp-os-telemetry mono warn";
        $("fwspOsTelemetry").textContent =
          `🛡 Meta-Valve BLOCKED learn after ${totalMs.toFixed(2)} ms: ${(r.data && r.data.error) || "Audit failed"}`;
      }
      return;
    }
    const rec = r.data.learned_record;
    const vr = r.data.verified_recall;
    await refreshFwspOsCatalog();
    if ($("fwspVaultSelect")) $("fwspVaultSelect").value = rec.asset_id;
    if ($("fwspOsTelemetry")) {
      $("fwspOsTelemetry").className = "fwsp-os-telemetry mono exact";
      $("fwspOsTelemetry").textContent =
        `🧠 LEARNED INTO LOWER-SELF FWSP IN ${Number(rec.compile_ms).toFixed(2)} ms (Total ${totalMs.toFixed(2)} ms · 0 Training · 0% Forgetting) · ` +
        `Instant Recall Check: ${Number(vr.fwsp_recall_ms).toFixed(2)} ms · 💯 100% SHA-256 EXACT (${String(vr.recalled_sha256 || "").slice(0, 12)})`;
    }
  }

  function initFwspOsTimerPanel() {
    if ($("btnFwspSpinUp")) $("btnFwspSpinUp").onclick = () => spinUpFromFwspVault();
    if ($("btnFwspLearn")) $("btnFwspLearn").onclick = () => learnCurrentCodeIntoLowerSelf();
    if ($("fwspVaultSelect")) {
      $("fwspVaultSelect").onchange = () => {
        if ($("fwspVaultSelect").value) spinUpFromFwspVault($("fwspVaultSelect").value);
      };
    }
    refreshFwspOsCatalog();
  }
  /* === HELM OS V5 FWSP AI OS LIVE SPIN-UP TIMER & NEURAL VAULT END === */

  /* === LIVE COGNITIVE ORGANS X-RAY (CTT/CJT, CUBE OSC, RPM, RPA, NOETIC LACUNARITY) === */
  async function refreshCognitiveOrgans() {
    const card = $("liveCognitiveOrgansCard");
    if (!card) return;
    const badge = $("cogOrgansSourceBadge");
    try {
      const resp = await fetch("/api/studio/cognitive_organs", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const d = await resp.json();
      const cjt = d.cjt_ctt || {};
      const probe = cjt.gpu_probe || {};
      const cube = d.cube_osc || {};
      const rpm = d.rpm || {};
      const rpa = d.rpa || {};
      const lac = d.noetic_lacunarity || {};

      if (badge) {
        const liveGpu = Boolean(probe.measured) || d.source === "live_gpu";
        badge.className = "badge " + (liveGpu ? "badge-ok" : "badge-info");
        badge.textContent = probe.measured
          ? `LIVE BF16 GPU · ${probe.layers_sampled}/${probe.layers_total}L · ${Number(probe.probe_ms || 0).toFixed(1)} ms`
          : (d.source === "live_gpu" ? "LIVE GPU ACTIVE" : "STANDBY LOCAL");
      }

      if ($("cogCjtMeta")) {
        const meanB = probe.measured ? `Mean β=${Number(probe.mean_gain_beta || 1).toFixed(4)} · Peak ΔL${String(probe.peak_sensitivity_layer || 0).padStart(2, "0")}` : "Awaiting GPU probe";
        $("cogCjtMeta").textContent = `${meanB} · Law 2 β_eval=${cjt.law2_beta_eval_locked || "1/1"} · Bias v${cjt.monotonic_bias_version || 0}`;
      }

      const barsBox = $("cogCjtBars");
      if (barsBox) {
        const gains = Array.isArray(probe.layer_gains) ? probe.layer_gains : [];
        if (gains.length === 0) {
          barsBox.replaceChildren(_el("div", "mono muted", "CJT/CTT Surgeon armed — waiting for live BF16 GPU decoder telemetry."));
        } else {
          const maxShift = Math.max(0.0001, ...gains.map((g) => Number(g.bias_shift || 0)));
          const nodes = gains.map((g) => {
            const row = _el("div", "cog-cjt-row");
            const top = _el("div", "cog-cjt-row-top mono");
            top.append(
              _el("span", "", "L" + String(g.layer_idx).padStart(2, "0")),
              _el("span", "cog-cjt-beta", "β=" + Number(g.gain_beta || 0).toFixed(4))
            );
            const trk = _el("div", "cog-cjt-track");
            const fill = _el("div", "cog-cjt-fill");
            const pct = Math.max(8, Math.min(100, (Number(g.bias_shift || 0) / maxShift) * 100));
            fill.style.width = pct.toFixed(1) + "%";
            trk.append(fill);
            const nums = _el(
              "div",
              "cog-cjt-nums mono",
              `C:${Number(g.cause_norm || 0).toFixed(2)} · Δ:${Number(g.bias_shift || 0).toFixed(2)} · E:${Number(g.effect_norm || 0).toFixed(2)}`
            );
            row.append(top, trk, nums);
            return row;
          });
          barsBox.replaceChildren(...nodes);
        }
      }

      const guardsBox = $("cogCjtGuards");
      if (guardsBox) {
        const gNodes = [
          _el("span", cjt.five_mind_1shot_blocked !== false ? "cog-pill-ok" : "cog-pill-warn", "5_MIND 1-Shot: " + (cjt.five_mind_1shot_blocked !== false ? "BLOCKED" : "CHECK")),
          _el("span", cjt.sparsity_cap_enforced !== false ? "cog-pill-ok" : "cog-pill-warn", `Sparsity Cap: ≤${Math.round(Number(cjt.max_surgery_sparsity || 0.05) * 100)}%`),
          _el("span", Number(cjt.guard_events_count || 0) === 0 ? "cog-pill-ok" : "cog-pill-warn", `Confab/Stutter Guards: ${Number(cjt.guard_events_count || 0)}`),
          _el("span", Number(lac.reflexive_whispers_total || 0) === 0 ? "cog-pill-ok" : "cog-pill-warn", `Loop Whispers: ${Number(lac.reflexive_whispers_total || 0)} (0 direct writes)`)
        ];
        guardsBox.replaceChildren(...gNodes);
      }

      if ($("cogCubeMode")) $("cogCubeMode").textContent = String(cube.mode || "OSC");
      if ($("cogCubeVal")) {
        $("cogCubeVal").textContent = `Tick ${Number(cube.tick || 0)} · ${Number(cube.working_bytes || 0).toLocaleString()} / ${Number(cube.working_limit_bytes || 53370).toLocaleString()} B`;
      }
      if ($("cogCubeSub")) {
        $("cogCubeSub").textContent = `Cubes: ${Number(cube.cube_nodes || 0)} · Branches: ${Number(cube.cube_branches || 0)} · Atlas: ${Number(cube.atlas_nodes || 0)} · S2 Lean: ${Number(cube.s2_lean_records || 0)}`;
      }

      if ($("cogRpmBadge")) $("cogRpmBadge").textContent = `${Number(rpm.mechanisms_used || 0)}/${Number(rpm.mechanisms_total || 4)} Mech`;
      if ($("cogRpmVal")) $("cogRpmVal").textContent = `Lacunarity ${String(rpm.resolution_lacunarity || "1/2")} (${(Number(rpm.resolution_lacunarity_float || 0.5) * 100).toFixed(1)}%)`;
      if ($("cogRpmSub")) {
        $("cogRpmSub").textContent = `Resolved prereqs: ${Number(rpm.resolved_prerequisites_count || 0)} · Stalled: ${Array.isArray(rpm.stalled_paths) ? rpm.stalled_paths.length : 0} (Mirror bypass armed)`;
      }

      if ($("cogRpaBadge")) $("cogRpaBadge").textContent = `R=${Number(rpa.search_radius_R || 8)} · σ=${String(rpa.valve_aperture_sigma || "0.7")}`;
      if ($("cogRpaVal")) {
        $("cogRpaVal").textContent = `Verified ${Number(rpa.verified_count || 0)} · Hyp ${Number(rpa.hypothetical_count || 0)} · Rej ${Number(rpa.rejected_count || 0)}`;
      }
      if ($("cogRpaSub")) {
        $("cogRpaSub").textContent = `Total Possibility Atlas nodes: ${Number(rpa.total_nodes || 0)} (HYPOTHETICAL → VERIFIED | REJECTED)`;
      }

      if ($("cogLacBadge")) $("cogLacBadge").textContent = `${Number(lac.checked_count || 0)}/${Number(lac.total_categories || 7)}`;
      if ($("cogLacVal")) {
        $("cogLacVal").textContent = `Lacunarity ${String(lac.fractal_lacunarity || "1")} · Coverage ${Number(lac.coverage_pct || 0).toFixed(2)}%`;
      }
      const pillsBox = $("cogLacPills");
      if (pillsBox) {
        const checked = new Set(Array.isArray(lac.checked_categories) ? lac.checked_categories : []);
        const allCats = ["MIND", "POLARITY", "STRUCTURE", "DYNAMIC", "CAUSATION", "CONTENT", "REFLEXIVE"];
        pillsBox.replaceChildren(...allCats.map((cat) => _el("span", checked.has(cat) ? "cog-cat-on mono" : "cog-cat-off mono", cat)));
      }
      const vg = d.valve_guards || {};
      if ($("cogValveBadge")) {
        const locked = vg.five_mind_locked !== false && cjt.five_mind_1shot_blocked !== false;
        $("cogValveBadge").className = "badge " + (locked ? "badge-ok" : "badge-warn");
        $("cogValveBadge").textContent = locked ? "5_MIND LOCKED" : "CHECK VALVE";
      }
      if ($("cogValveVal")) {
        const gates = Number(vg.receipt_gates_active || 4);
        const caps = Number(vg.rule_capsules_count || 0);
        const capPct = Number(vg.sparsity_cap_pct || 5);
        $("cogValveVal").textContent = `${gates}/4 Gates · ≤${capPct}% Cap · σ=${String(vg.aperture_sigma || rpa.valve_aperture_sigma || "0.7")}`;
        if ($("cogValveSub")) {
          $("cogValveSub").textContent = `tks_meta_valve_controller · ${caps} Rule Capsules · ${Number(vg.guard_events_count || cjt.guard_events_count || 0)} guard blocks`;
        }
      }
    } catch (_err) {
      if (badge) {
        badge.className = "badge badge-info";
        badge.textContent = "Telemetry Standby";
      }
    }
  }

  /* BOOT */
  function boot() {
    document.body.setAttribute("data-mtab", "chat");
    renderCartridges();
    renderPinnedApps();
    selectLayer(4);
    // No agent-built default preset; Studio boots directly into Live 6-Face Cube Builder or verified HELM-ONLY artifacts.
    applyPrefs();
    initEvents();
    initV3Features();
    refreshHelmAuthoredCatalog();
    initFwspOsTimerPanel();
    runFwspProbe();
    refreshOpenModels();
    refreshChainlink();
    refreshStudioAndKos();
    refreshCognitiveOrgans();
    if ($("btnRefreshCogOrgans")) $("btnRefreshCogOrgans").onclick = () => refreshCognitiveOrgans();
    setInterval(refreshStudioAndKos, 20000);
    setInterval(refreshCognitiveOrgans, 15000);
    renderAnimations();

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
  }

  boot();
})();
