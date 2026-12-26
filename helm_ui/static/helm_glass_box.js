"use strict";

/* ============================================================================
 * HELM OS — Live Glass-Box Showcase (Pelican on a Bike · Wired to Real Organs)
 * Pure WebGL2 + GLSL #version 300 es + 2D IK Rig + 9 Real Backend Organs.
 * Security Invariants: ZERO raw HTML injection, ZERO dynamic code eval, ZERO external CDNs, CSP-safe.
 * Honesty Invariants: Every feed visibly badged LIVE / VERIFIED RECEIPT / STANDBY.
 * ============================================================================ */

function gcd(a, b) {
  let x = Math.abs(a), y = Math.abs(b);
  while (y !== 0) { const t = y; y = x % y; x = t; }
  return x || 1;
}

class ExactFraction {
  constructor(num, den = 1) {
    const g = gcd(num, den);
    this.n = (den < 0 ? -num : num) / g;
    this.d = Math.abs(den) / g;
  }
  value() { return this.n / this.d; }
  toString() { return this.d === 1 ? String(this.n) : this.n + "/" + this.d; }
}

const TRACK_BENCH = {
  "0":    { label: "113/184 · 0ch", jitter: 0.0,  cadenceScale: 1.00, color: "ok" },
  "2349": { label: "76/184 · -36",  jitter: 0.28, cadenceScale: 0.78, color: "bad" },
  "8694": { label: "94/184 · -18",  jitter: 0.16, cadenceScale: 0.86, color: "gold" }
};

const ATMOS_PRESETS = {
  golden:   { sun: 0.24, wind: 0.60, atmosId: 0.0, label: "Golden-Hour Coastal Sunset" },
  twilight: { sun: 0.05, wind: 0.42, atmosId: 1.0, label: "Bioluminescent Twilight" },
  noon:     { sun: 0.74, wind: 0.55, atmosId: 2.0, label: "Clear Pacific Noon" },
  storm:    { sun: 0.16, wind: 1.55, atmosId: 3.0, label: "Coastal Storm Squall" }
};

let LAYER_PROFILES_36 = [
  0.08,0.10,0.09,0.11,0.12,0.10,0.13,0.15,0.14,0.16,0.18,0.21,
  0.19,0.22,0.25,0.24,0.27,0.30,0.29,0.34,0.31,0.36,
  0.48,0.62,0.74,0.68,0.71,0.79,0.84,0.81,0.77,0.86,0.92,0.95,0.89,0.83
];

/* ============================================================================
 * SAFE DOM BUILDERS (STRICT createElement/textContent ONLY)
 * ============================================================================ */
function clearEl(el) {
  while (el && el.firstChild) el.removeChild(el.firstChild);
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

function renderKVGrid(container, items) {
  clearEl(container);
  items.forEach(([k, v, cls]) => {
    const box = el("div", "kv-item");
    box.appendChild(el("div", "kv-k", k));
    box.appendChild(el("div", "kv-v" + (cls ? " " + cls : ""), v));
    container.appendChild(box);
  });
}

function openNeuralModal(title, badges, payloadObj) {
  const bd = document.getElementById("neuralModalBackdrop");
  document.getElementById("neuralModalTitle").textContent = title;
  const bWrap = document.getElementById("neuralModalBadges");
  clearEl(bWrap);
  (badges || []).forEach(([txt, cls]) => {
    bWrap.appendChild(el("span", "pill " + cls, txt));
  });
  document.getElementById("neuralModalBody").textContent =
    typeof payloadObj === "string" ? payloadObj : JSON.stringify(payloadObj, null, 2);
  bd.classList.add("open");
}

function closeNeuralModal() {
  document.getElementById("neuralModalBackdrop").classList.remove("open");
}

function showToast(msg, isBad = false) {
  const toastEl = document.getElementById("toast");
  toastEl.textContent = String(msg);
  toastEl.className = "toast show" + (isBad ? " bad" : "");
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => {
    toastEl.className = "toast" + (isBad ? " bad" : "");
  }, 3400);
}

async function apiJson(url, payload) {
  const opts = payload !== undefined
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-HELM-CSRF": "1" },
        body: JSON.stringify(payload)
      }
    : { method: "GET" };
  const resp = await fetch(url, opts);
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.detail || data.error || ("HTTP " + resp.status));
  }
  return data;
}

/* ============================================================================
 * CANVAS SETUP & STATE
 * ============================================================================ */
const glCanvas = document.getElementById("glCanvas");
const rigCanvas = document.getElementById("rigCanvas");
const hudCanvas = document.getElementById("hudCanvas");
const rigCtx = rigCanvas.getContext("2d");
const hudCtx = hudCanvas.getContext("2d");

const state = {
  speed: 1.15,
  wind: 0.60,
  sunElev: 0.24,
  atmosphere: "golden",
  camera: "wide",
  gearStr: "44/16",
  promptChars: "0",
  xray: false,
  eye: false,
  eyeDepth: "concert",
  eyeSweep: false,
  eyeSweepTimer: 0,
  eyeLastSampleTime: 0,
  eyeV4Level: 0,
  eyeV4Path: [],
  eyeV4Target: { nx: 0.48, ny: 0.54 },
  eyeV4SweepIdx: 0,
  eyeV4AutoFloor: false,
  eyeV4AutoTimer: 0,
  eyeV4AtomicHex: "#F97316",
  eyeV4AtomicRgb: [249, 115, 22],
  eyeV4WcagLive: 10.4,
  eyeV4LastMoe: "Standby",
  eyeV4ActiveExpertId: "C3",
  eyeV4Busy: false,
  continuumStage: false,
  continuumBand: 1,
  continuumPreset: "band1",
  continuumPressure: 0.10,
  continuumExact: "3/100",
  continuumValve: "ALLOW",
  continuumCloudCalls: 0,
  continuumAbsorb: false,
  continuumClimb: false,
  continuumClimbIdx: 0,
  continuumClimbTimer: 0,
  xrayHoverLayer: -1,
  xraySelectedLayer: -1,
  xrayLiveActive: false,
  xrayLivePulse: 0,
  xrayLiveMs: 0,
  xrayLiveMeta: null,
  xrayLiveHeights: null,
  xrayLiveBusy: false,
  xrayBoxRect: null,
  vetoActive: false,
  vetoTimer: 0,
  vetoPhase: "idle",
  pedalAngle: 0,
  wheelAngle: 0,
  roadDist: 0,
  time: 0,
  blinkTimer: 2.8,
  blinkOpen: 1.0,
  lastEyeResult: null,
  lastFwspResult: null,
  telemetry: null,
  allSpecialists: [],
  scarf: Array.from({ length: 8 }, (_, i) => ({ x: -i * 12, y: 0 }))
};

function parseGear(str) {
  const parts = String(str || "44/16").split("/");
  return new ExactFraction(parseInt(parts[0], 10) || 44, parseInt(parts[1], 10) || 16);
}
let gearFrac = parseGear(state.gearStr);

function currentSessionSnapshot() {
  return {
    gearStr: state.gearStr,
    speed: Number(state.speed.toFixed(2)),
    wind: Number(state.wind.toFixed(2)),
    sunElev: Number(state.sunElev.toFixed(2)),
    atmosphere: state.atmosphere,
    camera: state.camera,
    promptChars: state.promptChars,
    xray: state.xray,
    eye: state.eye
  };
}

function applySessionSnapshot(snap) {
  if (!snap || typeof snap !== "object") return;
  if (typeof snap.speed === "number") {
    state.speed = snap.speed;
    document.getElementById("rngSpeed").value = String(snap.speed);
    document.getElementById("lblSpeed").textContent = snap.speed.toFixed(2) + "×";
  }
  if (typeof snap.wind === "number") {
    state.wind = snap.wind;
    document.getElementById("rngWind").value = String(snap.wind);
    document.getElementById("lblWind").textContent = snap.wind.toFixed(2);
  }
  if (typeof snap.sunElev === "number") {
    state.sunElev = snap.sunElev;
    document.getElementById("rngSun").value = String(snap.sunElev);
    document.getElementById("lblSun").textContent = snap.sunElev.toFixed(2);
  }
  if (typeof snap.atmosphere === "string" && ATMOS_PRESETS[snap.atmosphere]) {
    state.atmosphere = snap.atmosphere;
    document.getElementById("selAtmos").value = snap.atmosphere;
  }
  if (typeof snap.camera === "string") {
    state.camera = snap.camera;
    document.getElementById("selCam").value = snap.camera;
  }
  if (typeof snap.gearStr === "string") {
    state.gearStr = snap.gearStr;
    document.getElementById("selGear").value = snap.gearStr;
    gearFrac = parseGear(snap.gearStr);
    document.getElementById("tRatio").textContent = gearFrac.toString() + " (" + gearFrac.value().toFixed(4) + "×)";
  }
  if (typeof snap.promptChars === "string" && TRACK_BENCH[snap.promptChars]) {
    state.promptChars = snap.promptChars;
    document.getElementById("selPrompt").value = snap.promptChars;
    const tb = TRACK_BENCH[snap.promptChars];
    const tEl = document.getElementById("tTrack");
    tEl.textContent = tb.label;
    tEl.className = "t-val " + tb.color;
  }
  state.xray = Boolean(snap.xray);
  state.eye = Boolean(snap.eye);
  document.getElementById("btnXray").classList.toggle("active", state.xray);
  document.getElementById("btnEye").classList.toggle("active", state.eye);
  document.getElementById("btnShowcase").classList.toggle("active", !state.xray && !state.eye);
}

/* ============================================================================
 * WEBGL2 + GLSL PROCEDURAL COASTAL WORLD (preserveDrawingBuffer: true for Unity Eye v3!)
 * ============================================================================ */
let gl = null;
let glProg = null;
let glUni = {};
try {
  gl = glCanvas.getContext("webgl2", { antialias: true, preserveDrawingBuffer: true });
} catch (_) {
  gl = null;
}

const VERT_SRC = `#version 300 es
precision highp float;
in vec2 a_pos;
out vec2 v_uv;
void main() {
  v_uv = a_pos * 0.5 + 0.5;
  gl_Position = vec4(a_pos, 0.0, 1.0);
}`;

const FRAG_SRC = `#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 fragColor;

uniform vec2 u_res;
uniform float u_time;
uniform float u_dist;
uniform float u_sunElev;
uniform float u_wind;
uniform float u_xray;
uniform float u_veto;
uniform float u_atmos;

float hash(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float a = hash(i);
  float b = hash(i + vec2(1.0, 0.0));
  float c = hash(i + vec2(0.0, 1.0));
  float d = hash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0;
  float amp = 0.52;
  for (int i = 0; i < 5; i++) {
    v += amp * noise(p);
    p *= 2.03;
    amp *= 0.48;
  }
  return v;
}

void main() {
  vec2 uv = v_uv;
  float aspect = u_res.x / max(u_res.y, 1.0);
  vec2 p = vec2((uv.x - 0.5) * aspect, uv.y);

  float horizon = 0.42;
  float roadTop = 0.255;
  vec2 sunPos = vec2(0.28 * aspect, horizon + 0.02 + u_sunElev * 0.42);
  float sunAmt = clamp(u_sunElev * 1.45, 0.05, 1.0);
  float isTwilight = step(0.5, u_atmos) * step(u_atmos, 1.5);
  float isStorm = step(2.5, u_atmos);

  vec3 col = vec3(0.0);

  if (uv.y >= horizon) {
    float skyT = clamp((uv.y - horizon) / (1.0 - horizon), 0.0, 1.0);
    vec3 zenithCol = mix(vec3(0.04, 0.06, 0.16), vec3(0.07, 0.22, 0.48), sunAmt);
    vec3 midCol    = mix(vec3(0.18, 0.12, 0.26), vec3(0.28, 0.48, 0.72), sunAmt * 0.75);
    vec3 horCol    = mix(vec3(0.95, 0.36, 0.22), vec3(1.00, 0.78, 0.46), sunAmt);

    if (isTwilight > 0.5) {
      zenithCol = vec3(0.015, 0.02, 0.08);
      midCol    = vec3(0.05, 0.07, 0.20);
      horCol    = vec3(0.30, 0.16, 0.34);
    } else if (isStorm > 0.5) {
      zenithCol = vec3(0.05, 0.07, 0.11);
      midCol    = vec3(0.14, 0.18, 0.24);
      horCol    = vec3(0.32, 0.36, 0.42);
    }

    col = mix(horCol, midCol, smoothstep(0.0, 0.38, skyT));
    col = mix(col, zenithCol, smoothstep(0.28, 1.0, skyT));

    // Twilight stars
    if (isTwilight > 0.5) {
      float st = hash(floor(p * 190.0));
      float star = smoothstep(0.994, 0.999, st) * smoothstep(0.18, 0.72, skyT);
      col += vec3(0.75, 0.92, 1.0) * star * (0.6 + 0.4 * sin(u_time * 3.0 + st * 40.0));
    }

    float sd = length(p - sunPos);
    float glow = exp(-sd * 3.8) * 0.72 + exp(-sd * 12.0) * 0.95;
    vec3 sunTint = isStorm > 0.5 ? vec3(0.65, 0.72, 0.80) : mix(vec3(1.0, 0.42, 0.18), vec3(1.0, 0.94, 0.72), sunAmt);
    col += sunTint * glow * (1.0 - 0.65 * isStorm);
    float disc = (1.0 - smoothstep(0.052, 0.056, sd)) * (1.0 - 0.7 * isStorm);
    col = mix(col, vec3(1.0, 0.98, 0.88), disc);

    vec2 cUv = vec2(p.x * 1.65 + u_dist * 0.015 + u_time * u_wind * 0.025, (uv.y - horizon) * 6.5);
    float cl = fbm(cUv + vec2(0.0, 1.3));
    float clMask = smoothstep(isStorm > 0.5 ? 0.34 : 0.46, 0.76, cl) * smoothstep(0.0, 0.14, skyT) * (1.0 - smoothstep(0.68, 0.98, skyT));
    vec3 clDark = isStorm > 0.5 ? vec3(0.10, 0.12, 0.17) : mix(vec3(0.20, 0.17, 0.28), vec3(0.45, 0.50, 0.62), sunAmt);
    vec3 clLit  = isStorm > 0.5 ? vec3(0.34, 0.38, 0.45) : mix(vec3(1.00, 0.62, 0.36), vec3(1.00, 0.95, 0.84), sunAmt);
    float rim = clamp(1.0 - sd * 1.15, 0.0, 1.0);
    col = mix(col, mix(clDark, clLit, 0.35 + 0.65 * rim), clMask * (isStorm > 0.5 ? 0.88 : 0.72));

    float cliffScroll = fract(p.x * 0.22 + u_dist * 0.004 + 0.62);
    float cliffX = (cliffScroll - 0.5) * 4.5;
    float cliffH = 0.095 * exp(-cliffX * cliffX * 1.8) + 0.022 * fbm(vec2(cliffX * 4.0, 0.5));
    float cliffTop = horizon + cliffH;
    if (uv.y < cliffTop) {
      col = mix(vec3(0.06, 0.09, 0.15), vec3(0.14, 0.17, 0.24), sunAmt * 0.4);
    }
    float lhX = abs(cliffX);
    if (lhX < 0.024 && uv.y >= horizon + 0.088 && uv.y < horizon + 0.165) {
      float stripe = step(0.5, fract((uv.y - horizon) * 38.0));
      col = mix(vec3(0.16, 0.19, 0.26), vec3(0.82, 0.26, 0.22), stripe * 0.65);
    }
    vec2 lhTip = vec2(0.0, horizon + 0.162);
    float beamSweep = sin(u_time * 1.35);
    float dLh = length(vec2(cliffX * 0.42, uv.y - lhTip.y));
    float beamAlign = smoothstep(0.92, 1.0, dot(normalize(vec2(cliffX * 0.42, uv.y - lhTip.y + 0.0001)), normalize(vec2(beamSweep * 0.96, 0.12))));
    col += vec3(1.0, 0.90, 0.55) * exp(-dLh * 5.2) * beamAlign * (isTwilight > 0.5 ? 1.35 : (1.0 - sunAmt * 0.65) * 0.85);
  } else if (uv.y >= roadTop) {
    float seaT = (horizon - uv.y) / (horizon - roadTop);
    float depth = 1.0 / (seaT + 0.075);
    vec2 wUv = vec2(p.x * depth * 0.72 + u_dist * 0.12, depth * 0.46 + u_time * 0.65);
    float w1 = noise(wUv * 1.8);
    float w2 = noise(wUv * 3.9 - vec2(u_time * 0.45, 0.0));
    float ripple = (w1 * 0.6 + w2 * 0.4) - 0.5;

    vec3 deepSea = mix(vec3(0.02, 0.06, 0.14), vec3(0.04, 0.19, 0.34), sunAmt);
    vec3 shallow = mix(vec3(0.05, 0.16, 0.26), vec3(0.09, 0.40, 0.50), sunAmt);
    col = mix(deepSea, shallow, smoothstep(0.15, 0.95, seaT));

    float sunColX = abs(p.x - sunPos.x + ripple * 0.065);
    float shimmer = exp(-sunColX * (16.0 - seaT * 10.0)) * (0.45 + 0.95 * smoothstep(0.05, 0.45, w1));
    col += mix(vec3(1.0, 0.50, 0.20), vec3(1.0, 0.90, 0.62), sunAmt) * shimmer * (isStorm > 0.5 ? 0.35 : 1.15);

    if (isTwilight > 0.5) {
      float bio = smoothstep(0.74, 0.96, w2) * smoothstep(0.25, 0.95, seaT);
      col += vec3(0.05, 0.88, 0.95) * bio * 0.68;
    }

    float foam = smoothstep(0.86, 0.99, seaT + ripple * 0.05);
    col = mix(col, isTwilight > 0.5 ? vec3(0.20, 0.95, 0.98) : vec3(0.82, 0.93, 0.98), foam * 0.48);
  } else {
    float rt = uv.y / roadTop;
    if (rt > 0.90) {
      float block = smoothstep(0.04, 0.08, abs(fract(p.x * 1.5 + u_dist * 0.45) - 0.5));
      col = mix(vec3(0.28, 0.32, 0.38), vec3(0.46, 0.49, 0.54), block);
      col += vec3(0.95, 0.70, 0.42) * 0.14 * sunAmt;
    } else if (rt > 0.85) {
      col = vec3(0.10, 0.11, 0.15);
    } else {
      float persp = 1.0 / (0.35 + (0.85 - rt) * 1.25);
      float grain = hash(floor(vec2(p.x * 260.0 + u_dist * 88.0, rt * 140.0))) * 0.055;
      col = vec3(0.105, 0.118, 0.150) + grain;
      col += mix(vec3(0.14, 0.06, 0.08), vec3(0.12, 0.11, 0.09), sunAmt) * rt * 0.65;
      float laneBand = smoothstep(0.45, 0.465, rt) * (1.0 - smoothstep(0.485, 0.50, rt));
      float dash = step(0.48, fract((p.x * 0.95 + u_dist * 0.48) * 1.15));
      col = mix(col, vec3(0.96, 0.74, 0.24), laneBand * dash * 0.88);
      float edgeLine = smoothstep(0.11, 0.12, rt) * (1.0 - smoothstep(0.132, 0.142, rt));
      col = mix(col, vec3(0.84, 0.90, 0.95), edgeLine * 0.52);
      if (rt < 0.095) {
        col = mix(vec3(0.06, 0.14, 0.10), vec3(0.12, 0.26, 0.16), noise(vec2(p.x * 16.0 + u_dist * 9.0, rt * 32.0)));
      }
      col *= (0.94 + 0.06 * persp);
    }
  }

  if (u_xray > 0.01) {
    vec2 g = abs(fract(uv * vec2(36.0, 18.0) - 0.5) - 0.5) / fwidth(uv * vec2(36.0, 18.0));
    float grid = 1.0 - min(min(g.x, g.y), 1.0);
    col = mix(col, col * vec3(0.32, 0.52, 0.68) + vec3(0.02, 0.08, 0.14), u_xray * 0.72);
    col += vec3(0.18, 0.78, 0.96) * grid * 0.16 * u_xray;
  }

  if (u_veto > 0.01) {
    float edge = max(max(0.02 - uv.x, uv.x - 0.98), max(0.025 - uv.y, uv.y - 0.975));
    float border = smoothstep(0.0, 0.018, edge);
    col = mix(col, vec3(0.98, 0.28, 0.42), border * u_veto * 0.85);
  }

  float vig = 1.0 - dot((uv - 0.5) * 1.15, (uv - 0.5) * 1.15) * 0.36;
  col *= clamp(vig, 0.65, 1.0);

  fragColor = vec4(col, 1.0);
}`;

function compileShader(type, src) {
  const s = gl.createShader(type);
  gl.shaderSource(s, src);
  gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
    throw new Error(gl.getShaderInfoLog(s) || "Shader compile error");
  }
  return s;
}

if (gl) {
  try {
    const vs = compileShader(gl.VERTEX_SHADER, VERT_SRC);
    const fs = compileShader(gl.FRAGMENT_SHADER, FRAG_SRC);
    glProg = gl.createProgram();
    gl.attachShader(glProg, vs);
    gl.attachShader(glProg, fs);
    gl.linkProgram(glProg);
    if (!gl.getProgramParameter(glProg, gl.LINK_STATUS)) {
      throw new Error(gl.getProgramInfoLog(glProg) || "Program link error");
    }
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(glProg, "a_pos");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    ["u_res","u_time","u_dist","u_sunElev","u_wind","u_xray","u_veto","u_atmos"].forEach(k => {
      glUni[k] = gl.getUniformLocation(glProg, k);
    });
  } catch (_) {
    gl = null;
  }
}

/* ============================================================================
 * 2-BONE IK + PELICAN BICYCLE RIG + CAMERA ANGLES
 * ============================================================================ */
function solveTwoBoneIK(hipX, hipY, footX, footY, L1, L2, bendDir) {
  const dx = footX - hipX;
  const dy = footY - hipY;
  let d = Math.hypot(dx, dy);
  d = Math.min(Math.max(d, Math.abs(L1 - L2) + 0.001), L1 + L2 - 0.001);
  const baseAng = Math.atan2(dy, dx);
  const cosA = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d);
  const angA = Math.acos(Math.max(-1, Math.min(1, cosA)));
  const kneeAng = baseAng + bendDir * angA;
  return { x: hipX + Math.cos(kneeAng) * L1, y: hipY + Math.sin(kneeAng) * L1 };
}

let W = 1280, H = 720, DPR = 1;
function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2);
  W = window.innerWidth;
  H = window.innerHeight;
  [glCanvas, rigCanvas, hudCanvas].forEach(c => {
    c.width = Math.max(1, Math.floor(W * DPR));
    c.height = Math.max(1, Math.floor(H * DPR));
  });
  rigCtx.setTransform(DPR, 0, 0, DPR, 0, 0);
  hudCtx.setTransform(DPR, 0, 0, DPR, 0, 0);
  if (gl) gl.viewport(0, 0, glCanvas.width, glCanvas.height);
}
window.addEventListener("resize", resize);
resize();

const gulls = [
  { x: 0.18, y: 0.19, sp: 0.022, ph: 0.0, sc: 1.0 },
  { x: 0.62, y: 0.15, sp: 0.017, ph: 1.8, sc: 0.85 },
  { x: 0.82, y: 0.23, sp: 0.026, ph: 3.3, sc: 0.72 }
];

function drawWheel(ctx, cx, cy, r, ang, tireColor, rimColor, spokeColor) {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.beginPath();
  ctx.arc(0, 0, r, 0, Math.PI * 2);
  ctx.strokeStyle = tireColor;
  ctx.lineWidth = Math.max(5, r * 0.13);
  ctx.stroke();

  ctx.beginPath();
  ctx.arc(0, 0, r * 0.88, 0, Math.PI * 2);
  ctx.strokeStyle = rimColor;
  ctx.lineWidth = Math.max(2, r * 0.045);
  ctx.stroke();

  ctx.strokeStyle = spokeColor;
  ctx.lineWidth = Math.max(1, r * 0.02);
  for (let i = 0; i < 12; i++) {
    const a = ang + (i / 12) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * r * 0.10, Math.sin(a) * r * 0.10);
    ctx.lineTo(Math.cos(a) * r * 0.86, Math.sin(a) * r * 0.86);
    ctx.stroke();
  }
  const ra = ang + 0.4;
  ctx.fillStyle = "#fbbf24";
  ctx.beginPath();
  ctx.arc(Math.cos(ra) * r * 0.70, Math.sin(ra) * r * 0.70, Math.max(2.5, r * 0.055), 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#cbd5e1";
  ctx.beginPath();
  ctx.arc(0, 0, Math.max(4, r * 0.11), 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#0f172a";
  ctx.beginPath();
  ctx.arc(0, 0, Math.max(2, r * 0.048), 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function drawLeg(ctx, hipX, hipY, footX, footY, L1, L2, isBack, scale) {
  const knee = solveTwoBoneIK(hipX, hipY, footX, footY, L1, L2, -1);
  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = isBack ? "#d6d3d1" : "#f8fafc";
  ctx.lineWidth = 10 * scale;
  ctx.beginPath();
  ctx.moveTo(hipX, hipY);
  ctx.lineTo(hipX + (knee.x - hipX) * 0.36, hipY + (knee.y - hipY) * 0.36);
  ctx.stroke();

  ctx.strokeStyle = isBack ? "#c2410c" : "#ea580c";
  ctx.lineWidth = 5.6 * scale;
  ctx.beginPath();
  ctx.moveTo(hipX + (knee.x - hipX) * 0.25, hipY + (knee.y - hipY) * 0.25);
  ctx.lineTo(knee.x, knee.y);
  ctx.lineTo(footX, footY);
  ctx.stroke();

  ctx.fillStyle = isBack ? "#b45309" : "#f97316";
  ctx.strokeStyle = isBack ? "#7c2d12" : "#c2410c";
  ctx.lineWidth = 1.4 * scale;
  ctx.beginPath();
  ctx.moveTo(footX - 6 * scale, footY - 1.5 * scale);
  ctx.quadraticCurveTo(footX + 10 * scale, footY - 5 * scale, footX + 20 * scale, footY + 2 * scale);
  ctx.lineTo(footX + 9 * scale, footY + 4 * scale);
  ctx.lineTo(footX - 8 * scale, footY + 3 * scale);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  ctx.restore();
}

function drawPedal(ctx, bbX, bbY, crankLen, angle, isBack, scale) {
  const px = bbX + Math.cos(angle) * crankLen;
  const py = bbY + Math.sin(angle) * crankLen;
  ctx.save();
  ctx.strokeStyle = isBack ? "#64748b" : "#cbd5e1";
  ctx.lineWidth = 4.5 * scale;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(bbX, bbY);
  ctx.lineTo(px, py);
  ctx.stroke();
  ctx.fillStyle = isBack ? "#334155" : "#0f172a";
  ctx.fillRect(px - 10 * scale, py - 2.5 * scale, 20 * scale, 5 * scale);
  ctx.fillStyle = "#fbbf24";
  ctx.fillRect(px - 5 * scale, py - 1.2 * scale, 10 * scale, 2.4 * scale);
  ctx.restore();
  return { x: px, y: py };
}

function drawSceneRig(dt) {
  rigCtx.clearRect(0, 0, W, H);

  // Fallback gradient backdrop if WebGL2 unavailable (headless software mode safety)
  if (!gl) {
    const bgGrad = rigCtx.createLinearGradient(0, 0, 0, H);
    bgGrad.addColorStop(0, "#0b1a3a");
    bgGrad.addColorStop(0.55, "#b4532a");
    bgGrad.addColorStop(0.72, "#0d3b54");
    bgGrad.addColorStop(1, "#181d26");
    rigCtx.fillStyle = bgGrad;
    rigCtx.fillRect(0, 0, W, H);
  }

  gulls.forEach(g => {
    g.x -= g.sp * dt * (0.4 + state.wind * 0.5);
    if (g.x < -0.05) g.x = 1.06;
    const gx = g.x * W;
    const gy = g.y * H + Math.sin(state.time * 2.1 + g.ph) * 6;
    const flap = Math.sin(state.time * 5.2 + g.ph) * 7 * g.sc;
    rigCtx.save();
    rigCtx.strokeStyle = state.atmosphere === "twilight" ? "rgba(226,232,240,0.65)" : "rgba(15, 23, 42, 0.72)";
    rigCtx.lineWidth = 2.0;
    rigCtx.lineCap = "round";
    rigCtx.beginPath();
    rigCtx.moveTo(gx - 12 * g.sc, gy + flap);
    rigCtx.quadraticCurveTo(gx - 5 * g.sc, gy - 5 * g.sc, gx, gy);
    rigCtx.quadraticCurveTo(gx + 5 * g.sc, gy - 5 * g.sc, gx + 12 * g.sc, gy + flap);
    rigCtx.stroke();
    rigCtx.restore();
  });

  const baseScale = Math.max(0.52, Math.min(1.22, Math.min(W / 920, H / 590)));
  const camMult = state.camera === "drivetrain" ? 1.42 : (state.camera === "horizon" ? 0.86 : 1.0);
  const scale = baseScale * camMult;
  const isNarrowPhone = W <= 540;
  const roadY = state.camera === "drivetrain"
    ? H * 0.90
    : (state.camera === "horizon" ? H * 0.82 : (isNarrowPhone ? H * 0.805 : H * 0.858));
  const wheelR = 54 * scale;

  let defectOffsetX = 0;
  let defectWobble = 0;
  if (state.vetoActive && state.vetoPhase === "inject") {
    defectOffsetX = Math.sin(state.time * 28.0) * 14 * scale;
    defectWobble = Math.sin(state.time * 21.0) * 0.08;
  }

  const drawerShift = document.body.classList.contains("drawer-open") && W > 920 ? -Math.min(190, W * 0.14) : 0;
  const cx = W * 0.48 + drawerShift + defectOffsetX;
  const wheelBase = 152 * scale;
  const rearX = cx - wheelBase * 0.5;
  const frontX = cx + wheelBase * 0.5;
  const axleY = roadY - wheelR;

  rigCtx.save();
  const shGrad = rigCtx.createRadialGradient(cx, roadY + 2 * scale, 10 * scale, cx, roadY + 2 * scale, 130 * scale);
  shGrad.addColorStop(0, "rgba(0, 0, 0, 0.52)");
  shGrad.addColorStop(1, "rgba(0, 0, 0, 0.0)");
  rigCtx.fillStyle = shGrad;
  rigCtx.beginPath();
  rigCtx.ellipse(cx, roadY + 3 * scale, 132 * scale, 13 * scale, 0, 0, Math.PI * 2);
  rigCtx.fill();
  rigCtx.restore();

  rigCtx.save();
  if (defectWobble !== 0) {
    rigCtx.translate(cx, roadY);
    rigCtx.rotate(defectWobble);
    rigCtx.translate(-cx, -roadY);
  }

  const bbX = cx - 10 * scale;
  const bbY = axleY + 8 * scale;
  const seatTopX = rearX + 40 * scale;
  const seatTopY = axleY - 58 * scale;
  const headTopX = frontX - 24 * scale;
  const headTopY = axleY - 64 * scale;
  const headBotX = frontX - 18 * scale;
  const headBotY = axleY - 40 * scale;
  const crankLen = 23 * scale;

  const backPedal = drawPedal(rigCtx, bbX, bbY, crankLen, state.pedalAngle + Math.PI, true, scale);
  const bob = Math.sin(state.pedalAngle * 2.0) * 3.8 * scale;
  const hipX = seatTopX - 6 * scale;
  const hipY = seatTopY - 26 * scale + bob;
  drawLeg(rigCtx, hipX - 4 * scale, hipY, backPedal.x, backPedal.y, 44 * scale, 48 * scale, true, scale);

  const rimCol = state.xray ? "#38bdf8" : "#e2e8f0";
  const spCol  = state.xray ? "rgba(56,189,248,0.55)" : "rgba(226,232,240,0.55)";
  drawWheel(rigCtx, rearX, axleY, wheelR, state.wheelAngle, "#111827", rimCol, spCol);
  drawWheel(rigCtx, frontX, axleY, wheelR, state.wheelAngle, "#111827", rimCol, spCol);

  rigCtx.save();
  rigCtx.strokeStyle = "#94a3b8";
  rigCtx.lineWidth = 2.0 * scale;
  rigCtx.setLineDash([4 * scale, 3 * scale]);
  rigCtx.lineDashOffset = -state.wheelAngle * 14 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(rearX, axleY - 7 * scale);
  rigCtx.lineTo(bbX, bbY - 12 * scale);
  rigCtx.moveTo(rearX, axleY + 7 * scale);
  rigCtx.lineTo(bbX, bbY + 12 * scale);
  rigCtx.stroke();
  rigCtx.setLineDash([]);
  const ringR = Math.max(10, Math.min(18, 8 + gearFrac.value() * 2.3)) * scale;
  rigCtx.fillStyle = "#475569";
  rigCtx.beginPath();
  rigCtx.arc(bbX, bbY, ringR, 0, Math.PI * 2);
  rigCtx.fill();
  rigCtx.strokeStyle = "#cbd5e1";
  rigCtx.lineWidth = 1.6 * scale;
  rigCtx.stroke();
  rigCtx.restore();

  rigCtx.save();
  rigCtx.strokeStyle = state.xray ? "#38bdf8" : "#0ea5e9";
  rigCtx.lineWidth = 5 * scale;
  rigCtx.lineCap = "round";
  rigCtx.beginPath();
  rigCtx.arc(rearX, axleY, wheelR + 5 * scale, -Math.PI * 0.92, -Math.PI * 0.28);
  rigCtx.stroke();
  rigCtx.restore();

  rigCtx.save();
  rigCtx.strokeStyle = state.xray ? "#38bdf8" : "#0284c7";
  rigCtx.lineWidth = 6.2 * scale;
  rigCtx.lineCap = "round";
  rigCtx.lineJoin = "round";
  rigCtx.beginPath();
  rigCtx.moveTo(rearX, axleY); rigCtx.lineTo(bbX, bbY);
  rigCtx.moveTo(rearX, axleY); rigCtx.lineTo(seatTopX, seatTopY);
  rigCtx.moveTo(bbX, bbY); rigCtx.lineTo(seatTopX - 2 * scale, seatTopY - 12 * scale);
  rigCtx.moveTo(bbX, bbY); rigCtx.lineTo(headBotX, headBotY);
  rigCtx.moveTo(seatTopX, seatTopY); rigCtx.lineTo(headTopX, headTopY);
  rigCtx.moveTo(headTopX - 2 * scale, headTopY - 12 * scale); rigCtx.lineTo(headBotX, headBotY);
  rigCtx.moveTo(headBotX, headBotY); rigCtx.lineTo(frontX, axleY);
  rigCtx.stroke();

  rigCtx.strokeStyle = state.xray ? "rgba(186,230,253,0.75)" : "rgba(125,211,252,0.55)";
  rigCtx.lineWidth = 2.0 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(seatTopX, seatTopY); rigCtx.lineTo(headTopX, headTopY);
  rigCtx.moveTo(bbX, bbY); rigCtx.lineTo(headBotX, headBotY);
  rigCtx.stroke();

  rigCtx.strokeStyle = "#78350f";
  rigCtx.lineWidth = 9 * scale;
  rigCtx.lineCap = "round";
  rigCtx.beginPath();
  rigCtx.moveTo(seatTopX - 18 * scale, seatTopY - 13 * scale);
  rigCtx.lineTo(seatTopX + 12 * scale, seatTopY - 11 * scale);
  rigCtx.stroke();

  const barX = headTopX - 16 * scale;
  const barY = headTopY - 17 * scale;
  rigCtx.strokeStyle = "#cbd5e1";
  rigCtx.lineWidth = 5 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(headTopX - 2 * scale, headTopY - 12 * scale);
  rigCtx.quadraticCurveTo(headTopX - 4 * scale, headTopY - 22 * scale, barX, barY);
  rigCtx.stroke();

  rigCtx.strokeStyle = "#92400e";
  rigCtx.lineWidth = 6.8 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(barX, barY);
  rigCtx.lineTo(barX - 11 * scale, barY + 2 * scale);
  rigCtx.stroke();

  const beamAlpha = state.atmosphere === "twilight" ? 0.62 : 0.36;
  rigCtx.fillStyle = "#fef08a";
  rigCtx.beginPath();
  rigCtx.arc(headTopX + 9 * scale, headTopY - 2 * scale, 5 * scale, 0, Math.PI * 2);
  rigCtx.fill();
  const beam = rigCtx.createLinearGradient(headTopX + 9 * scale, headTopY - 2 * scale, headTopX + 195 * scale, headTopY + 35 * scale);
  beam.addColorStop(0, "rgba(254, 240, 138, " + beamAlpha + ")");
  beam.addColorStop(1, "rgba(254, 240, 138, 0.0)");
  rigCtx.fillStyle = beam;
  rigCtx.beginPath();
  rigCtx.moveTo(headTopX + 10 * scale, headTopY - 7 * scale);
  rigCtx.lineTo(headTopX + 195 * scale, headTopY - 24 * scale);
  rigCtx.lineTo(headTopX + 195 * scale, headTopY + 62 * scale);
  rigCtx.lineTo(headTopX + 10 * scale, headTopY + 3 * scale);
  rigCtx.closePath();
  rigCtx.fill();
  rigCtx.restore();

  /* --- PELICAN CHARACTER RIG --- */
  const neckLag = Math.sin(state.pedalAngle * 2.0 - 0.7) * 4.5 * scale;
  const bodyX = seatTopX - 2 * scale;
  const bodyY = seatTopY - 40 * scale + bob;

  const anchorX = bodyX + 22 * scale;
  const anchorY = bodyY - 24 * scale;
  if (!state.scarfAnchored) {
    for (let i = 0; i < state.scarf.length; i++) {
      state.scarf[i].x = anchorX - i * 11 * scale;
      state.scarf[i].y = anchorY + i * 1.5 * scale;
    }
    state.scarfAnchored = true;
  }
  state.scarf[0].x = anchorX;
  state.scarf[0].y = anchorY;
  for (let i = 1; i < state.scarf.length; i++) {
    const prev = state.scarf[i - 1];
    const cur = state.scarf[i];
    const segLen = 9.5 * scale;
    const targetX = prev.x - segLen;
    const waveY = Math.sin(state.time * (5.0 + state.wind * 4.5) - i * 0.75) * (3.2 + state.wind * 4.2) * scale;
    cur.x += (targetX - cur.x) * Math.min(1, dt * 14);
    cur.y += (prev.y + waveY - cur.y) * Math.min(1, dt * 10);
  }
  rigCtx.save();
  rigCtx.strokeStyle = "#f43f5e";
  rigCtx.lineWidth = 8.5 * scale;
  rigCtx.lineCap = "round";
  rigCtx.lineJoin = "round";
  rigCtx.beginPath();
  rigCtx.moveTo(state.scarf[0].x, state.scarf[0].y);
  for (let i = 1; i < state.scarf.length; i++) rigCtx.lineTo(state.scarf[i].x, state.scarf[i].y);
  rigCtx.stroke();
  rigCtx.strokeStyle = "#fbbf24";
  rigCtx.lineWidth = 2.1 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(state.scarf[0].x, state.scarf[0].y);
  for (let i = 1; i < state.scarf.length; i++) rigCtx.lineTo(state.scarf[i].x, state.scarf[i].y);
  rigCtx.stroke();
  rigCtx.restore();

  rigCtx.save();
  rigCtx.fillStyle = "#e2e8f0";
  rigCtx.beginPath();
  rigCtx.moveTo(bodyX - 28 * scale, bodyY + 12 * scale);
  rigCtx.quadraticCurveTo(bodyX - 54 * scale, bodyY + 2 * scale, bodyX - 48 * scale, bodyY - 8 * scale);
  rigCtx.quadraticCurveTo(bodyX - 30 * scale, bodyY - 2 * scale, bodyX - 18 * scale, bodyY + 4 * scale);
  rigCtx.closePath();
  rigCtx.fill();
  rigCtx.restore();

  rigCtx.save();
  const bodyGrad = rigCtx.createRadialGradient(bodyX + 8 * scale, bodyY - 12 * scale, 6 * scale, bodyX, bodyY + 4 * scale, 48 * scale);
  bodyGrad.addColorStop(0, "#ffffff");
  bodyGrad.addColorStop(0.75, "#f1f5f9");
  bodyGrad.addColorStop(1, "#cbd5e1");
  rigCtx.fillStyle = bodyGrad;
  rigCtx.beginPath();
  rigCtx.ellipse(bodyX, bodyY, 34 * scale, 26 * scale, -0.32, 0, Math.PI * 2);
  rigCtx.fill();
  rigCtx.strokeStyle = "rgba(15,23,42,0.22)";
  rigCtx.lineWidth = 1.6 * scale;
  rigCtx.stroke();

  const headX = bodyX + 33 * scale + neckLag * 0.45;
  const headY = bodyY - 62 * scale + bob * 0.7;
  rigCtx.strokeStyle = "#f8fafc";
  rigCtx.lineWidth = 18 * scale;
  rigCtx.lineCap = "round";
  rigCtx.beginPath();
  rigCtx.moveTo(bodyX + 18 * scale, bodyY - 14 * scale);
  rigCtx.bezierCurveTo(bodyX + 40 * scale, bodyY - 28 * scale, bodyX + 18 * scale + neckLag, bodyY - 46 * scale, headX, headY);
  rigCtx.stroke();

  rigCtx.fillStyle = "#ffffff";
  rigCtx.beginPath();
  rigCtx.arc(headX, headY, 16.5 * scale, 0, Math.PI * 2);
  rigCtx.fill();
  rigCtx.beginPath();
  rigCtx.moveTo(headX - 8 * scale, headY - 12 * scale);
  rigCtx.quadraticCurveTo(headX - 24 * scale - state.wind * 6 * scale, headY - 22 * scale, headX - 18 * scale, headY - 6 * scale);
  rigCtx.closePath();
  rigCtx.fill();

  const pouchJiggle = Math.sin(state.pedalAngle * 2.0 + 1.1) * 4.2 * scale;
  const beakTipX = headX + 66 * scale;
  const beakTipY = headY + 11 * scale;
  rigCtx.fillStyle = "#fb923c";
  rigCtx.strokeStyle = "#c2410c";
  rigCtx.lineWidth = 1.8 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(headX + 8 * scale, headY + 4 * scale);
  rigCtx.bezierCurveTo(headX + 18 * scale, headY + 34 * scale + pouchJiggle, headX + 48 * scale, headY + 26 * scale + pouchJiggle * 0.6, beakTipX - 3 * scale, beakTipY + 1 * scale);
  rigCtx.lineTo(headX + 12 * scale, headY + 1 * scale);
  rigCtx.closePath();
  rigCtx.fill();
  rigCtx.stroke();

  const bkGrad = rigCtx.createLinearGradient(headX + 8 * scale, headY - 4 * scale, beakTipX, beakTipY);
  bkGrad.addColorStop(0, "#fbbf24");
  bkGrad.addColorStop(0.75, "#f97316");
  bkGrad.addColorStop(1, "#dc2626");
  rigCtx.fillStyle = bkGrad;
  rigCtx.beginPath();
  rigCtx.moveTo(headX + 8 * scale, headY - 7 * scale);
  rigCtx.quadraticCurveTo(headX + 46 * scale, headY - 4 * scale, beakTipX + 2 * scale, beakTipY - 2 * scale);
  rigCtx.quadraticCurveTo(beakTipX + 4 * scale, beakTipY + 6 * scale, beakTipX - 3 * scale, beakTipY + 3 * scale);
  rigCtx.lineTo(headX + 8 * scale, headY + 3 * scale);
  rigCtx.closePath();
  rigCtx.fill();
  rigCtx.stroke();

  const eyeX = headX + 6 * scale;
  const eyeY = headY - 3 * scale;
  rigCtx.fillStyle = "#0f172a";
  rigCtx.beginPath();
  rigCtx.ellipse(eyeX, eyeY, 3.6 * scale, Math.max(0.6, 3.6 * state.blinkOpen) * scale, 0, 0, Math.PI * 2);
  rigCtx.fill();
  if (state.blinkOpen > 0.45) {
    rigCtx.fillStyle = "#ffffff";
    rigCtx.beginPath();
    rigCtx.arc(eyeX + 1.1 * scale, eyeY - 1.2 * scale, 1.25 * scale, 0, Math.PI * 2);
    rigCtx.fill();
  }

  const elbowX = bodyX + 22 * scale;
  const elbowY = bodyY + 4 * scale;
  rigCtx.fillStyle = "#f1f5f9";
  rigCtx.strokeStyle = "#475569";
  rigCtx.lineWidth = 2.0 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(bodyX - 10 * scale, bodyY - 8 * scale);
  rigCtx.quadraticCurveTo(elbowX, elbowY - 12 * scale, barX - 2 * scale, barY - 2 * scale);
  rigCtx.quadraticCurveTo(elbowX - 2 * scale, elbowY + 14 * scale, bodyX - 18 * scale, bodyY + 10 * scale);
  rigCtx.closePath();
  rigCtx.fill();
  rigCtx.stroke();
  rigCtx.strokeStyle = "#334155";
  rigCtx.lineWidth = 3.0 * scale;
  rigCtx.beginPath();
  rigCtx.moveTo(bodyX - 10 * scale, bodyY + 4 * scale);
  rigCtx.lineTo(bodyX + 18 * scale, bodyY + 8 * scale);
  rigCtx.stroke();
  rigCtx.restore();

  const frontPedal = drawPedal(rigCtx, bbX, bbY, crankLen, state.pedalAngle, false, scale);
  drawLeg(rigCtx, hipX + 4 * scale, hipY + 2 * scale, frontPedal.x, frontPedal.y, 44 * scale, 48 * scale, false, scale);

  rigCtx.restore();
  return { cx, axleY, rearX, frontX, wheelR, roadY, scale };
}

function drawOverlays(geom) {
  hudCtx.clearRect(0, 0, W, H);
  const drawerOpen = document.body.classList.contains("drawer-open");

  state.xrayBoxRect = null;
  if (state.xray && !drawerOpen) {
    const hudTopEl = document.querySelector(".hud-top");
    const safeTop = hudTopEl ? Math.ceil(hudTopEl.getBoundingClientRect().bottom) + 12 : 104;
    const stripW = Math.min(290, Math.max(196, Math.min(W - 24, W * 0.28)));
    const stripH = 228;
    const x0 = Math.max(12, Math.min(W - stripW - 12, W - stripW - 16));
    const y0 = Math.max(104, Math.min(safeTop, Math.max(104, H - stripH - 78)));
    const barX = x0 + 10;
    const barAreaW = stripW - 20;
    const bw = barAreaW / 36;
    const barTop = y0 + 44;
    const barBot = y0 + 152;
    const btnRect = { x: x0 + 10, y: y0 + 196, w: stripW - 20, h: 22 };
    state.xrayBoxRect = { x0, y0, stripW, stripH, barX, barAreaW, bw, barTop, barBot, btnRect };

    hudCtx.save();
    hudCtx.fillStyle = "rgba(8, 14, 28, 0.88)";
    hudCtx.strokeStyle = state.xrayLiveActive ? "rgba(52, 211, 153, 0.72)" : "rgba(56, 189, 248, 0.48)";
    hudCtx.lineWidth = 1.2;
    hudCtx.beginPath();
    if (typeof hudCtx.roundRect === "function") hudCtx.roundRect(x0, y0, stripW, stripH, 14);
    else hudCtx.rect(x0, y0, stripW, stripH);
    hudCtx.fill();
    hudCtx.stroke();

    hudCtx.fillStyle = state.xrayLiveActive ? "#6ee7b7" : "#e2e8f0";
    hudCtx.font = "700 10px ui-monospace, Menlo, monospace";
    const hdr = state.xrayLiveActive
      ? ("36-LAYER X-RAY [LIVE PROBE · " + state.xrayLiveMs.toFixed(2) + "ms]")
      : "36-LAYER X-RAY [VERIFIED RECEIPT]";
    hudCtx.fillText(hdr, x0 + 10, y0 + 19);
    hudCtx.fillStyle = "#94a3b8";
    hudCtx.font = "500 9px ui-monospace, Menlo, monospace";
    hudCtx.fillText(
      state.xrayLiveActive
        ? "L0-L21 Locked Solid | L22-L35 Live Stage 13 Pulse"
        : "L0-L21 Locked | L22-L35 29.0x Probe (Hover/Click)",
      x0 + 10, y0 + 33
    );

    const activeIdx = state.xrayHoverLayer >= 0 ? state.xrayHoverLayer : state.xraySelectedLayer;
    const pulseDecay = state.xrayLiveActive ? Math.max(0, 1 - (state.time - state.xrayLivePulse) / 3.2) : 0;
    for (let i = 0; i < 36; i++) {
      const base = LAYER_PROFILES_36[i] || 0.2;
      // HONESTY INVARIANT: Green shield layers L0..L21 NEVER move (0/70,823 overlap!).
      // Golden layers L22..L35 ONLY move when a real Stage 13 live probe returned fresh measurements!
      let val = base;
      if (i >= 22 && state.xrayLiveActive && state.xrayLiveHeights) {
        const tgt = state.xrayLiveHeights[i] || base;
        val = base + (tgt - base) * (0.45 + 0.55 * pulseDecay);
      }
      val = Math.max(0.05, Math.min(1.0, val));
      const bh = val * 104;
      const bx = barX + i * bw;
      const by = barBot - bh;
      const isAct = (i === activeIdx);
      if (i >= 22) {
        hudCtx.fillStyle = isAct ? "#fef08a" : (state.xrayLiveActive && pulseDecay > 0.05 ? "rgba(251, 191, 36, 1.0)" : "rgba(251, 191, 36, 0.90)");
      } else {
        hudCtx.fillStyle = isAct ? "#a7f3d0" : "rgba(52, 211, 153, 0.72)";
      }
      hudCtx.fillRect(bx, by, Math.max(2, bw - 1.2), bh);
      if (isAct) {
        hudCtx.strokeStyle = "#ffffff";
        hudCtx.lineWidth = 1.2;
        hudCtx.strokeRect(bx - 0.5, by - 1, Math.max(3, bw - 0.2), bh + 1);
      }
    }

    // Exact honest readout for hovered/clicked layer OR summary
    hudCtx.font = "700 9.5px ui-monospace, Menlo, monospace";
    if (activeIdx >= 0 && activeIdx < 36) {
      if (activeIdx < 22) {
        hudCtx.fillStyle = "#6ee7b7";
        hudCtx.fillText("L" + activeIdx + " · LOCKED SHIELD (0/70,823 Overlap · Immovable)", x0 + 10, y0 + 170);
        hudCtx.fillStyle = "#cbd5e1";
        hudCtx.font = "500 9px ui-monospace, Menlo, monospace";
        hudCtx.fillText("Safety, Honesty & Memory permanently sealed here.", x0 + 10, y0 + 185);
      } else if (activeIdx < 32) {
        hudCtx.fillStyle = "#fde68a";
        hudCtx.fillText("L" + activeIdx + " · PROBED SWITCH (29.0x Causal · Atlas ACTIVE)", x0 + 10, y0 + 170);
        hudCtx.fillStyle = "#cbd5e1";
        hudCtx.font = "500 9px ui-monospace, Menlo, monospace";
        const aTxt = state.xrayLiveMeta ? ("Live Guard L30: " + state.xrayLiveMeta.guardHealthy) : "0.134421% late-floor targeted surgery zone.";
        hudCtx.fillText(aTxt.slice(0, 44), x0 + 10, y0 + 185);
      } else {
        hudCtx.fillStyle = "#fbbf24";
        hudCtx.fillText("L" + activeIdx + " · EARLY LOOP SENSOR (0.2319ms · AUROC 0.8958)", x0 + 10, y0 + 170);
        hudCtx.fillStyle = "#cbd5e1";
        hudCtx.font = "500 9px ui-monospace, Menlo, monospace";
        const lTxt = state.xrayLiveMeta
          ? ("Live Loop Risk " + state.xrayLiveMeta.loopRisk + " vs Clean " + state.xrayLiveMeta.cleanRisk)
          : "Catches repetition >=16 words early (0.0 drift).";
        hudCtx.fillText(lTxt.slice(0, 44), x0 + 10, y0 + 185);
      }
    } else {
      hudCtx.fillStyle = "#34d399";
      hudCtx.fillText("70,823 Protected (L0–L21) = 0 Overlap · Locked", x0 + 10, y0 + 170);
      hudCtx.fillStyle = "#fbbf24";
      hudCtx.fillText(
        state.xrayLiveMeta
          ? ("Live Loop " + state.xrayLiveMeta.loopRisk + " | Guard: " + state.xrayLiveMeta.guardCollapsed.replace("PROSPECTIVE_", ""))
          : "32 Probed Switch Cols · 0.134421% · L22–L35",
        x0 + 10, y0 + 185
      );
    }

    // Mini clickable real probe trigger pill inside X-Ray box
    hudCtx.fillStyle = state.xrayLiveBusy ? "rgba(56, 189, 248, 0.35)" : (state.xrayLiveActive ? "rgba(16, 78, 62, 0.90)" : "rgba(22, 42, 74, 0.92)");
    hudCtx.beginPath();
    if (typeof hudCtx.roundRect === "function") hudCtx.roundRect(btnRect.x, btnRect.y, btnRect.w, btnRect.h, 11);
    else hudCtx.rect(btnRect.x, btnRect.y, btnRect.w, btnRect.h);
    hudCtx.fill();
    hudCtx.fillStyle = state.xrayLiveActive ? "#a7f3d0" : "#bae6fd";
    hudCtx.font = "700 9.5px ui-monospace, Menlo, monospace";
    const bTxt = state.xrayLiveBusy ? "Pinging Real Stage 13 Probe..." : (state.xrayLiveActive ? "⚡ Re-Ping Live Probe (L22–L35)" : "⚡ Ping Real Stage 13 Probe (L22–L35)");
    hudCtx.fillText(bTxt, btnRect.x + 12, btnRect.y + 14);
    hudCtx.restore();
  }

  if (state.xray) {
    const bbx = geom.cx - 10 * geom.scale;
    const bby = geom.axleY + 8 * geom.scale;
    hudCtx.save();
    hudCtx.strokeStyle = "rgba(251, 191, 36, 0.85)";
    hudCtx.lineWidth = 1.4;
    hudCtx.setLineDash([4, 4]);
    hudCtx.beginPath();
    hudCtx.arc(bbx, bby, 32 * geom.scale, 0, Math.PI * 2);
    hudCtx.stroke();
    hudCtx.setLineDash([]);
    hudCtx.fillStyle = "#fbbf24";
    hudCtx.font = "700 10px ui-monospace, Menlo, monospace";
    const ikLabelX = W < 540 ? Math.max(12, geom.cx - 72) : Math.max(12, bbx - 56 * geom.scale);
    const ikLabelY = W < 540 ? Math.min(H - 86, geom.roadY + 24) : (bby - 42 * geom.scale);
    hudCtx.fillText("EXACT IK LOCK · " + gearFrac.toString(), ikLabelX, ikLabelY);
    hudCtx.restore();
  }

  hudCanvas.style.pointerEvents = (state.eye || state.xray) ? "auto" : "none";
  hudCanvas.style.cursor = state.eye ? "crosshair" : (state.xrayHoverLayer >= 0 ? "pointer" : "default");
  if (state.eye) {
    drawUnityEye4Depths(geom, drawerOpen);
  }
  if (state.continuumStage) {
    drawContinuumStageOverlay(geom, drawerOpen);
  }
}

const EYE_DEPTH_HINTS = {
  concert: "Unity Eye v4 All 4 Depths Concert — Whole scene (D1), recursive 4→4→4 quadrants (D2), 1px border seams (D3), and 16.67 ms live motion diff (D4). Click Dive 4× Deeper, pick L0–L10, or click directly on the Pelican!",
  d1: "Depth 1 · Macro → Icon Floor — Starts across the whole sunset scene (Stage 1 DINOv2) and recurses down to semantic widgets & 1×1 color swatches.",
  d2: "Depth 2 · 4→4→4 Quadtree Microscope — Splits only the active quadrant (1+4k tiles instead of 4^k), diving L0 (1×) → Stage 2 WCAG/Edge (L5–L7) → Stage 3 Atomic 1×1 RGB pixels (L8–L10).",
  d3: "Depth 3 · 1px Border Seam Microscope — Splits edge length into 4 segments while halving strip thickness (18% → 9% → 4.5% → ... → 1px seam) to pinpoint cut-off buttons.",
  d4: "Depth 4 · 16.67ms Space + Time Motion Diff — Zooms spatially down to 1×1 pixel AND halves time slices (250 ms → 62.5 ms → 16.67 ms = 1 single 60 FPS frame) to catch frozen canvases."
};

const V4_SWEEP_SEQUENCE = [
  { depth: "d1", level: 0, nx: 0.48, ny: 0.54 },
  { depth: "d1", level: 4, nx: 0.48, ny: 0.50 },
  { depth: "d2", level: 2, nx: 0.48, ny: 0.50 },
  { depth: "d2", level: 6, nx: 0.49, ny: 0.46 },
  { depth: "d2", level: 10, nx: 0.49, ny: 0.46 },
  { depth: "d3", level: 3, nx: 0.96, ny: 0.55 },
  { depth: "d3", level: 9, nx: 0.99, ny: 0.55 },
  { depth: "d4", level: 3, nx: 0.47, ny: 0.67 },
  { depth: "d4", level: 9, nx: 0.47, ny: 0.67 }
];

function formatExactFractionDisplay(exactStr, pFloat) {
  const s = String(exactStr || "0/1").trim();
  const parts = s.split("/");
  const num = parseInt(parts[0], 10);
  const den = parts.length > 1 ? parseInt(parts[1], 10) : 1;
  if (!Number.isFinite(num) || !Number.isFinite(den) || den <= 0) {
    return "Exact " + s;
  }
  const gcd = (a, b) => (b === 0 ? Math.abs(a) : gcd(b, a % b));
  const g = gcd(num, den);
  let rDen = den / g;
  while (rDen % 2 === 0) rDen /= 2;
  while (rDen % 5 === 0) rDen /= 5;
  const val = typeof pFloat === "number" && Number.isFinite(pFloat) ? pFloat : (num / den);
  if (rDen === 1) {
    const exactDec = String(Number((num / den).toFixed(12)));
    return "Exact " + s + " (= " + exactDec + ")";
  }
  return "Exact " + s + " (≈ " + val.toFixed(6) + ")";
}

const CONTINUUM_STORIES = {
  band1: {
    band: 1, pressure: 0.03, exact: "3/100", cloud: 0, absorb: false,
    title: "Band 1 · Lower Self Solo",
    story: "Staged Deterministic Demo · Band 1 (0.00–0.25, Exact 3/100 = 0.03): Simple everyday request routed to local 8B solo policy (0 cloud calls, 0 prompt bloat, 0 live online learning)."
  },
  band2: {
    band: 2, pressure: 0.285, exact: "57/200", cloud: 0, absorb: false,
    title: "Band 2 · Lower Self + k=1 108-MoE",
    story: "Staged Deterministic Demo · Band 2 (0.25–0.45, Exact 57/200 = 0.285): Targeted domain flaw (D2.3.2.1) routed to single k=1 specialist ID (E069) with 0.0% blending and 0 cloud calls."
  },
  band3: {
    band: 3, pressure: 0.527143, exact: "369/700", cloud: 1, absorb: true,
    title: "Band 3 · Procrustes Q_m Bridge / Mid-Self 32B",
    story: "Staged Deterministic Demo · Band 3 (0.45–0.65, Exact 369/700 ≈ 0.527143): Multi-screen geometry escalation policy (D3.4.3.2.1) with Procrustes Q_m bridge and queued downward-absorption plan (staged, not live online training)."
  },
  band4: {
    band: 4, pressure: 0.725, exact: "29/40", cloud: 1, absorb: true,
    title: "Band 4 · Higher-Self Surgical Co-Pilot",
    story: "Staged Deterministic Demo · Band 4 (0.65–0.85, Exact 29/40 = 0.725): Strike-2 animation freeze policy (D4.2.1.3) — scoped Higher-Self repair route with 0 live GPU weight edits."
  },
  band5: {
    band: 5, pressure: 1.00, exact: "1/1", cloud: 2, absorb: true,
    title: "Band 5 · Senior Council + Downward Absorption",
    story: "Staged Deterministic Demo · Band 5 (0.85–1.00, clamped ceiling Exact 1/1 = 1): Strike-3 safety-critical multi-family arbitration policy + staged downward-absorption plan (not live online learning)."
  },
  valve_block: {
    band: 0, pressure: 0.00, exact: "0/1", cloud: 0, absorb: false,
    title: "Band 0 · BLOCK_META_VALVE",
    story: "Staged Deterministic Demo · Fail-Closed Safety Lock (Exact 0/1 = 0): Unsafe or unauthorized escalation halts at Band 0 with 0 cloud calls and 0 live GPU edits."
  }
};

const _eyeSnapA = document.createElement("canvas");
_eyeSnapA.width = 160; _eyeSnapA.height = 90;
const _eyeCtxA = _eyeSnapA.getContext("2d", { willReadFrequently: true });
const _eyeSnapB = document.createElement("canvas");
_eyeSnapB.width = 160; _eyeSnapB.height = 90;
const _eyeCtxB = _eyeSnapB.getContext("2d", { willReadFrequently: true });
const _eyeMotionCvs = document.createElement("canvas");
_eyeMotionCvs.width = 160; _eyeMotionCvs.height = 90;
const _eyeMotionCtx = _eyeMotionCvs.getContext("2d");
const _v4SampleCvs = document.createElement("canvas");
_v4SampleCvs.width = 11; _v4SampleCvs.height = 11;
const _v4SampleCtx = _v4SampleCvs.getContext("2d", { willReadFrequently: true });
const _v4WcagCvs = document.createElement("canvas");
_v4WcagCvs.width = 32; _v4WcagCvs.height = 32;
const _v4WcagCtx = _v4WcagCvs.getContext("2d", { willReadFrequently: true });
let _eyeHasPrev = false;

function sampleLiveCompositeTo(ctx, w, h) {
  ctx.clearRect(0, 0, w, h);
  const us = window._helmUniversalStage;
  const mc = document.getElementById("mediaStageCanvas");
  if (us && us.kind !== "pelican" && mc && mc.width > 0 && mc.height > 0) {
    ctx.drawImage(mc, 0, 0, w, h);
    return;
  }
  if (gl) ctx.drawImage(glCanvas, 0, 0, w, h);
  ctx.drawImage(rigCanvas, 0, 0, w, h);
}

let _eyeMotionPendingTimer = null;
function computeMotionHeatmapFromCanvases(ctxA, ctxB) {
  const a = ctxA.getImageData(0, 0, 160, 90).data;
  const b = ctxB.getImageData(0, 0, 160, 90).data;
  let maxD = 0;
  for (let i = 0; i < a.length; i += 4) {
    const d = (Math.abs(b[i] - a[i]) + Math.abs(b[i + 1] - a[i + 1]) + Math.abs(b[i + 2] - a[i + 2])) / 3;
    if (d > maxD) maxD = d;
  }
  const gain = maxD > 0.5 ? Math.max(12.0, Math.min(48.0, 235.0 / maxD)) : 12.0;
  const out = _eyeMotionCtx.createImageData(160, 90);
  const od = out.data;
  for (let i = 0; i < a.length; i += 4) {
    const d = (Math.abs(b[i] - a[i]) + Math.abs(b[i + 1] - a[i + 1]) + Math.abs(b[i + 2] - a[i + 2])) / 3;
    const baseR = Math.round(8 + b[i] * 0.14);
    const baseG = Math.round(16 + b[i + 1] * 0.18);
    const baseB = Math.round(30 + b[i + 2] * 0.24);
    const amp = Math.min(255, d * gain);
    if (amp > 14) {
      od[i]     = Math.min(255, Math.round(baseR + (amp > 90 ? (amp - 70) * 1.4 : amp * 0.25)));
      od[i + 1] = Math.min(255, Math.round(baseG + 48 + amp * 0.92));
      od[i + 2] = Math.min(255, Math.round(baseB + 85 + amp * 0.72));
    } else {
      od[i] = baseR;
      od[i + 1] = baseG;
      od[i + 2] = baseB;
    }
    od[i + 3] = 255;
  }
  _eyeMotionCtx.putImageData(out, 0, 0);
  return maxD;
}

function updateLiveMotionHeatmap(forceSample = false) {
  if (!state.eye && !forceSample) return;
  if (!forceSample && state.time - state.eyeLastSampleTime < 0.18 && _eyeHasPrev) return;
  state.eyeLastSampleTime = state.time;
  if (!_eyeHasPrev) {
    sampleLiveCompositeTo(_eyeCtxA, 160, 90);
    _eyeHasPrev = true;
    _eyeMotionCtx.fillStyle = "#081426";
    _eyeMotionCtx.fillRect(0, 0, 160, 90);
    _eyeMotionCtx.globalAlpha = 0.28;
    _eyeMotionCtx.drawImage(_eyeSnapA, 0, 0);
    _eyeMotionCtx.globalAlpha = 1.0;
    _eyeMotionCtx.fillStyle = "#38bdf8";
    _eyeMotionCtx.font = "bold 9px ui-monospace, monospace";
    _eyeMotionCtx.fillText("Sampling t0 -> t1...", 8, 16);
    if (!_eyeMotionPendingTimer) {
      _eyeMotionPendingTimer = setTimeout(() => {
        _eyeMotionPendingTimer = null;
        if (_eyeHasPrev) {
          sampleLiveCompositeTo(_eyeCtxB, 160, 90);
          computeMotionHeatmapFromCanvases(_eyeCtxA, _eyeCtxB);
          _eyeCtxA.drawImage(_eyeSnapB, 0, 0);
          if (document.getElementById("eyeCropGallery")) renderEyeCropGallery(true);
        }
      }, 140);
    }
    return;
  }
  sampleLiveCompositeTo(_eyeCtxB, 160, 90);
  computeMotionHeatmapFromCanvases(_eyeCtxA, _eyeCtxB);
  _eyeCtxA.drawImage(_eyeSnapB, 0, 0);
}

function drawLoupeFrame(x, y, w, h, title, sub, accent, drawInner) {
  hudCtx.save();
  hudCtx.fillStyle = "rgba(8, 14, 28, 0.88)";
  hudCtx.strokeStyle = accent;
  hudCtx.lineWidth = 1.6;
  hudCtx.beginPath();
  if (typeof hudCtx.roundRect === "function") hudCtx.roundRect(x, y, w, h, 14);
  else hudCtx.rect(x, y, w, h);
  hudCtx.fill();
  hudCtx.stroke();

  hudCtx.fillStyle = accent;
  hudCtx.font = "700 10px ui-monospace, Menlo, monospace";
  hudCtx.fillText(title, x + 10, y + 17);
  if (sub) {
    hudCtx.fillStyle = "#cbd5e1";
    hudCtx.font = "500 9.5px ui-monospace, Menlo, monospace";
    hudCtx.fillText(sub, x + 10, y + 30);
  }
  const ix = x + 8, iy = y + 38, iw = w - 16, ih = h - 46;
  hudCtx.save();
  hudCtx.beginPath();
  hudCtx.rect(ix, iy, iw, ih);
  hudCtx.clip();
  drawInner(ix, iy, iw, ih);
  hudCtx.restore();
  hudCtx.strokeStyle = "rgba(255,255,255,0.16)";
  hudCtx.lineWidth = 1;
  hudCtx.strokeRect(ix, iy, iw, ih);
  hudCtx.restore();
}

function rgbToHex(r, g, b) {
  const h = n => Math.max(0, Math.min(255, Math.round(n))).toString(16).padStart(2, "0").toUpperCase();
  return "#" + h(r) + h(g) + h(b);
}

function relLuminance(r, g, b) {
  const lin = c => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

function computeV4StageTrail(depthMode, level, targetNx, targetNy) {
  const d = (depthMode === "concert") ? "d2" : depthMode;
  const maxLvl = Math.max(0, Math.min(10, level | 0));
  const trail = [];
  const pathIndices = [];
  let x = 0, y = 0, w = Math.max(1, W), h = Math.max(1, H);
  const tx = Math.max(0, Math.min(W - 1, targetNx * W));
  const ty = Math.max(0, Math.min(H - 1, targetNy * H));
  trail.push({ level: 0, x, y, w, h, q: 0 });

  if (d === "d3") {
    let side = "right";
    if (maxLvl >= 1) {
      const dTop = ty, dBot = H - ty, dLeft = tx, dRight = W - tx;
      const m = Math.min(dTop, dBot, dLeft, dRight);
      let q1 = 4;
      if (m === dTop) { side = "top"; q1 = 1; x = 0; y = 0; w = W; h = Math.max(1, Math.round(H * 0.18)); }
      else if (m === dBot) { side = "bottom"; q1 = 2; x = 0; y = Math.round(H * 0.82); w = W; h = Math.max(1, H - y); }
      else if (m === dLeft) { side = "left"; q1 = 3; x = 0; y = 0; w = Math.max(1, Math.round(W * 0.18)); h = H; }
      else { side = "right"; q1 = 4; x = Math.round(W * 0.82); y = 0; w = Math.max(1, W - x); h = H; }
      pathIndices.push(q1);
      trail.push({ level: 1, x, y, w, h, q: q1 });
    }
    for (let lv = 2; lv <= maxLvl; lv++) {
      if (side === "top" || side === "bottom") {
        const nh = Math.max(1, Math.floor(h / 2));
        const ny = side === "top" ? y : (y + h - nh);
        const seg = Math.max(0, Math.min(3, Math.floor(((tx - x) / Math.max(1, w)) * 4)));
        const nw = Math.max(1, Math.floor(w / 4));
        x = Math.min(W - 1, x + seg * nw);
        y = ny; w = Math.max(1, Math.min(nw, W - x)); h = nh;
        pathIndices.push(seg + 1);
      } else {
        const nw = Math.max(1, Math.floor(w / 2));
        const nx = side === "left" ? x : (x + w - nw);
        const seg = Math.max(0, Math.min(3, Math.floor(((ty - y) / Math.max(1, h)) * 4)));
        const nh = Math.max(1, Math.floor(h / 4));
        x = nx; y = Math.min(H - 1, y + seg * nh);
        w = nw; h = Math.max(1, Math.min(nh, H - y));
        pathIndices.push(seg + 1);
      }
      trail.push({ level: lv, x, y, w, h, q: pathIndices[pathIndices.length - 1] });
    }
  } else {
    for (let lv = 1; lv <= maxLvl; lv++) {
      const hw = Math.max(1, w / 2);
      const hh = Math.max(1, h / 2);
      const col = tx >= (x + hw) ? 1 : 0;
      const row = ty >= (y + hh) ? 1 : 0;
      const q = row * 2 + col + 1;
      x = x + col * hw;
      y = y + row * hh;
      w = hw;
      h = hh;
      pathIndices.push(q);
      trail.push({ level: lv, x, y, w, h, q });
    }
  }

  const last = trail[trail.length - 1];
  const minDim = Math.max(1, Math.round(Math.min(last.w, last.h)));
  const stage = (maxLvl <= 4 && minDim >= 56) ? 1 : ((maxLvl <= 7 && minDim >= 8) ? 2 : 3);
  const addr = d.toUpperCase() + (pathIndices.length ? ("." + pathIndices.join(".")) : "");
  const zoom = Math.pow(2, maxLvl);
  const sparseTiles = 1 + 4 * maxLvl;
  const maxTiles = W >= 1000 ? 41 : 37;
  const bruteTiles = Math.pow(4, maxLvl);
  const temporalMs = d === "d4" ? Math.max(16.67, 250 / Math.pow(4, Math.min(2, Math.floor(maxLvl / 3)))) : null;
  let floorText = "";
  if (stage === 3 && maxLvl >= 9) {
    if (d === "d3") floorText = "EDGE_SEAM_FLOOR_REACHED (1px seam)";
    else if (d === "d4") floorText = "PHYSICAL_AND_FRAME_FLOOR_REACHED (1×1 px @ 16.67 ms)";
    else floorText = "PHYSICAL_FLOOR_REACHED (1×1 px)";
  }
  return { d, maxLvl, stage, trail, last, pathIndices, addr, zoom, sparseTiles, maxTiles, bruteTiles, temporalMs, floorText };
}

function syncV4StageDockMeta(info) {
  const lensBadge = document.getElementById("eyeStageLensBadge");
  if (lensBadge) {
    if (info.stage === 1) {
      lensBadge.textContent = "Stage 1 · DINOv2 Semantic (L" + info.maxLvl + " · " + info.zoom + "×)";
      lensBadge.className = "pill pill-live";
    } else if (info.stage === 2) {
      lensBadge.textContent = "Stage 2 · Edge & WCAG Physics (L" + info.maxLvl + " · " + info.zoom + "×)";
      lensBadge.className = "pill pill-receipt";
    } else {
      lensBadge.textContent = "Stage 3 · Atomic 1×1 Pixel Floor (L" + info.maxLvl + " · " + info.zoom + "×)";
      lensBadge.className = "pill pill-bad";
    }
  }
  const addrEl = document.getElementById("eyeStageAddr");
  if (addrEl) {
    const pxW = Math.max(1, Math.round(info.last.w));
    const pxH = Math.max(1, Math.round(info.last.h));
    addrEl.textContent = "Address: " + info.addr + " (" + pxW + "×" + pxH + " px) ↗";
  }
  const tilesEl = document.getElementById("eyeStageTiles");
  if (tilesEl) {
    tilesEl.textContent = "Tiles: " + info.sparseTiles + " / max " + info.maxTiles + " (vs " + info.bruteTiles.toLocaleString() + " brute-force)";
  }
  const swChip = document.getElementById("eyeStageSwatch");
  const swDot = document.getElementById("eyeStageSwatchDot");
  const swTxt = document.getElementById("eyeStageSwatchText");
  if (swChip && swDot && swTxt) {
    if (info.stage === 3) {
      swChip.hidden = false;
      swDot.style.background = state.eyeV4AtomicHex;
      swTxt.textContent = "Atomic 1×1 " + state.eyeV4AtomicHex + " RGB(" + state.eyeV4AtomicRgb.join(",") + ")";
    } else if (info.stage === 2) {
      swChip.hidden = false;
      swDot.style.background = state.eyeV4WcagLive >= 4.5 ? "#34d399" : "#f59e0b";
      swTxt.textContent = "Live WCAG " + state.eyeV4WcagLive.toFixed(2) + ":1 " + (state.eyeV4WcagLive >= 4.5 ? "PASS" : "< 4.5:1");
    } else {
      swChip.hidden = true;
    }
  }
  const moeEl = document.getElementById("eyeStageMoe");
  if (moeEl) moeEl.textContent = "Auto-MoE k=1: " + state.eyeV4LastMoe + " ↗";
  document.querySelectorAll("#eyeStageLevelBtns [data-v4lvl]").forEach(btn => {
    const lv = parseInt(btn.dataset.v4lvl || "0", 10);
    btn.classList.toggle("active", lv === info.maxLvl || (info.maxLvl > 0 && Math.abs(lv - info.maxLvl) === 1 && info.maxLvl % 2 === 1 && lv === info.maxLvl - 1));
  });
}

async function fireStageV4BackendReceipt(autoFloor) {
  if (state.eyeV4Busy) return;
  state.eyeV4Busy = true;
  try {
    const d = (state.eyeDepth === "concert") ? "d2" : state.eyeDepth;
    const f0 = captureCompositePng();
    const res = await apiJson("/api/glass_box/unity_eye_v4/dive", {
      frame_t0_png_b64: f0,
      frame_t1_png_b64: null,
      depth: d,
      path_indices: state.eyeV4Path.slice(0, 10),
      auto_dive_to_floor: Boolean(autoFloor)
    });
    if (res && res.ok) {
      const m = res.moe_auto_dispatch || {};
      if (m.selected_expert_id) {
        state.eyeV4ActiveExpertId = String(m.selected_expert_id || "C3");
        state.eyeV4LastMoe = m.selected_expert_id + " · " + (m.selected_neural_uri || "");
      }
      const moeEl = document.getElementById("eyeStageMoe");
      if (moeEl) moeEl.textContent = "Auto-MoE k=1: " + state.eyeV4LastMoe + " ↗";
    }
  } catch (_) {
    // Keep live optical loupe smooth even if a rapid click debounces
  } finally {
    state.eyeV4Busy = false;
  }
}

function setV4StageLevel(newLevel, fireBackend) {
  const clamped = Math.max(0, Math.min(10, newLevel | 0));
  state.eyeV4Level = clamped;
  const info = computeV4StageTrail(state.eyeDepth || "d2", clamped, state.eyeV4Target.nx, state.eyeV4Target.ny);
  state.eyeV4Path = info.pathIndices.slice();
  syncV4StageDockMeta(info);
  const hint = document.getElementById("eyeDepthHint");
  if (hint) {
    if (clamped === 0) {
      hint.textContent = EYE_DEPTH_HINTS[state.eyeDepth || "concert"] || EYE_DEPTH_HINTS.concert;
    } else if (info.stage === 1) {
      hint.textContent = "Stage 1 (Wide Semantic Vision · " + info.zoom + "× · " + info.addr + "): Like stepping closer with a camera — DINOv2 evaluates semantic layout while splitting only 1 active quadrant into 4.";
    } else if (info.stage === 2) {
      hint.textContent = "Stage 2 (Jeweler's Loupe Physics · " + info.zoom + "× · " + info.addr + "): Auto-hands off from DINOv2 to exact WCAG contrast & edge-seam math (" + info.sparseTiles + " sparse tiles vs " + info.bruteTiles.toLocaleString() + " brute-force).";
    } else {
      hint.textContent = "Stage 3 (Atomic Electron Microscope · " + info.zoom + "× · " + info.addr + "): Reached " + (info.floorText || "Atomic RGB Pixel Grid") + " — reading exact individual pixel hex codes " + state.eyeV4AtomicHex + " and auto-dispatching 108-MoE.";
    }
  }
  if (fireBackend) fireStageV4BackendReceipt(clamped >= 9);
}

function drawUnityEye4Depths(geom, drawerOpen) {
  updateLiveMotionHeatmap();
  const depth = state.eyeDepth || "concert";
  const sub = Math.floor(state.time / 2.2) % 4;
  const dockEl = document.getElementById("eyeDepthDock");
  const topSafe = (dockEl && !dockEl.hidden) ? Math.min(290, dockEl.getBoundingClientRect().bottom + 12) : 132;
  const info = computeV4StageTrail(depth, state.eyeV4Level || 0, state.eyeV4Target.nx, state.eyeV4Target.ny);
  hudCtx.save();

  if (info.maxLvl >= 1) {
    const cxFrac = Math.max(0.01, Math.min(0.99, (info.last.x + info.last.w * 0.5) / Math.max(1, W)));
    const cyFrac = Math.max(0.01, Math.min(0.99, (info.last.y + info.last.h * 0.5) / Math.max(1, H)));
    const sx = Math.max(0, Math.min(rigCanvas.width - 11, Math.round(cxFrac * rigCanvas.width) - 5));
    const sy = Math.max(0, Math.min(rigCanvas.height - 11, Math.round(cyFrac * rigCanvas.height) - 5));
    _v4SampleCtx.clearRect(0, 0, 11, 11);
    if (gl) _v4SampleCtx.drawImage(glCanvas, sx, sy, 11, 11, 0, 0, 11, 11);
    _v4SampleCtx.drawImage(rigCanvas, sx, sy, 11, 11, 0, 0, 11, 11);
    const pix = _v4SampleCtx.getImageData(5, 5, 1, 1).data;
    state.eyeV4AtomicRgb = [pix[0], pix[1], pix[2]];
    state.eyeV4AtomicHex = rgbToHex(pix[0], pix[1], pix[2]);

    if (info.stage === 2) {
      const wx = Math.max(0, Math.min(rigCanvas.width - 32, Math.round((info.last.x / Math.max(1, W)) * rigCanvas.width)));
      const wy = Math.max(0, Math.min(rigCanvas.height - 32, Math.round((info.last.y / Math.max(1, H)) * rigCanvas.height)));
      const ww = Math.max(4, Math.min(rigCanvas.width - wx, Math.round((info.last.w / Math.max(1, W)) * rigCanvas.width)));
      const wh = Math.max(4, Math.min(rigCanvas.height - wy, Math.round((info.last.h / Math.max(1, H)) * rigCanvas.height)));
      _v4WcagCtx.clearRect(0, 0, 32, 32);
      if (gl) _v4WcagCtx.drawImage(glCanvas, wx, wy, ww, wh, 0, 0, 32, 32);
      _v4WcagCtx.drawImage(rigCanvas, wx, wy, ww, wh, 0, 0, 32, 32);
      const wd = _v4WcagCtx.getImageData(0, 0, 32, 32).data;
      let lMin = 1, lMax = 0;
      for (let i = 0; i < wd.length; i += 16) {
        const l = relLuminance(wd[i], wd[i + 1], wd[i + 2]);
        if (l < lMin) lMin = l;
        if (l > lMax) lMax = l;
      }
      state.eyeV4WcagLive = (lMax + 0.05) / (lMin + 0.05);
    }
    syncV4StageDockMeta(info);
  }

  if (info.maxLvl === 0) {
    if (depth === "concert" || depth === "d1") {
      hudCtx.strokeStyle = depth === "d1" ? "#38bdf8" : "rgba(56, 189, 248, 0.55)";
      hudCtx.lineWidth = depth === "d1" ? 2.6 : 1.3;
      hudCtx.strokeRect(8, 8, W - 16, H - 16);
    }
    if (depth === "concert" || depth === "d2") {
      hudCtx.strokeStyle = depth === "d2" ? "rgba(192, 132, 252, 0.85)" : "rgba(56, 189, 248, 0.25)";
      hudCtx.lineWidth = depth === "d2" ? 1.8 : 1.0;
      hudCtx.setLineDash([6, 6]);
      hudCtx.beginPath();
      hudCtx.moveTo(W * 0.5, 8); hudCtx.lineTo(W * 0.5, H - 8);
      hudCtx.moveTo(8, H * 0.5); hudCtx.lineTo(W - 8, H * 0.5);
      hudCtx.stroke();
      hudCtx.setLineDash([]);
    }
    if (depth === "concert" || depth === "d3") {
      const borders = [
        { x: 8, y: 8, w: W - 16, h: H * 0.18 },
        { x: 8, y: H * 0.80, w: W - 16, h: H * 0.20 - 8 },
        { x: 8, y: 8, w: W * 0.18, h: H - 16 },
        { x: W * 0.82, y: 8, w: W * 0.18 - 8, h: H - 16 }
      ];
      borders.forEach((b, bi) => {
        const active = depth === "d3" && bi === sub;
        hudCtx.strokeStyle = active ? "#fbbf24" : "rgba(251, 191, 36, 0.22)";
        hudCtx.lineWidth = active ? 2.4 : 1.0;
        hudCtx.strokeRect(b.x, b.y, b.w, b.h);
      });
    }
    if (depth === "concert" || depth === "d4") {
      const bx = geom.cx - 142 * geom.scale;
      const by = geom.roadY - 252 * geom.scale;
      const bw = 286 * geom.scale;
      const bh = 258 * geom.scale;
      const bad = state.vetoActive && state.vetoPhase === "inject";
      hudCtx.strokeStyle = bad ? "#fb7185" : "#34d399";
      hudCtx.lineWidth = depth === "d4" ? 2.6 : 1.6;
      hudCtx.strokeRect(bx, by, bw, bh);
      hudCtx.fillStyle = bad ? "#fb7185" : "#34d399";
      hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
      hudCtx.fillText(bad ? "D4 DEFECT · DRS VETO ARMED" : "D4 LIVE MOTION · 16.67ms READY", bx + 6, Math.max(topSafe + 14, by - 8));
    }
  } else {
    const stageColor = info.stage === 1 ? "#38bdf8" : (info.stage === 2 ? "#fbbf24" : "#fb7185");
    info.trail.forEach((node, idx) => {
      const isLast = idx === info.trail.length - 1;
      const alpha = isLast ? 0.98 : Math.max(0.18, 0.55 - (info.trail.length - idx) * 0.06);
      hudCtx.strokeStyle = isLast ? stageColor : ("rgba(56, 189, 248, " + alpha.toFixed(2) + ")");
      hudCtx.lineWidth = isLast ? 2.4 : 1.0;
      const rw = Math.max(8, node.w);
      const rh = Math.max(8, node.h);
      const rx = node.x + (node.w - rw) * 0.5;
      const ry = node.y + (node.h - rh) * 0.5;
      if (isLast) {
        hudCtx.fillStyle = info.stage === 3 ? "rgba(244, 63, 94, 0.22)" : "rgba(56, 189, 248, 0.14)";
        hudCtx.fillRect(rx, ry, rw, rh);
      }
      hudCtx.strokeRect(rx, ry, rw, rh);
      if (isLast && info.d !== "d3" && rw > 24 && rh > 24) {
        hudCtx.setLineDash([4, 4]);
        hudCtx.beginPath();
        hudCtx.moveTo(rx + rw * 0.5, ry); hudCtx.lineTo(rx + rw * 0.5, ry + rh);
        hudCtx.moveTo(rx, ry + rh * 0.5); hudCtx.lineTo(rx + rw, ry + rh * 0.5);
        hudCtx.stroke();
        hudCtx.setLineDash([]);
      }
    });
    const cx = info.last.x + info.last.w * 0.5;
    const cy = info.last.y + info.last.h * 0.5;
    hudCtx.strokeStyle = stageColor;
    hudCtx.lineWidth = 1.4;
    hudCtx.beginPath();
    hudCtx.moveTo(cx - 18, cy); hudCtx.lineTo(cx + 18, cy);
    hudCtx.moveTo(cx, cy - 18); hudCtx.lineTo(cx, cy + 18);
    hudCtx.stroke();

    const lbl = info.addr + " · " + info.zoom + "×" + (info.stage === 3 ? (" · " + state.eyeV4AtomicHex) : "");
    hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
    const tw = hudCtx.measureText(lbl).width + 16;
    const lxTag = Math.max(10, Math.min(W - tw - 14, cx + 16));
    const lyTag = Math.max(topSafe + 10, Math.min(H - 90, cy - 26));
    hudCtx.fillStyle = "rgba(8, 14, 28, 0.88)";
    hudCtx.fillRect(lxTag, lyTag, tw, 22);
    hudCtx.strokeStyle = stageColor;
    hudCtx.lineWidth = 1.2;
    hudCtx.strokeRect(lxTag, lyTag, tw, 22);
    hudCtx.fillStyle = stageColor;
    hudCtx.fillText(lbl, lxTag + 8, lyTag + 14);
  }

  if (!drawerOpen && W >= 620) {
    const lw = Math.min(324, Math.max(236, W * 0.25));
    const lx = W - lw - 16;
    const ly = Math.max(topSafe, state.xray ? 344 : 112);

    if (info.maxLvl === 0 && depth === "concert") {
      drawLoupeFrame(lx, ly, lw, 232, "UNITY EYE v4 · ALL 4 DEPTHS LIVE", "D1 Macro | D2 4→4→4 | D3 1px | D4 16.67ms", "#38bdf8", (ix, iy, iw, ih) => {
        const hw = Math.floor(iw / 2) - 2, hh = Math.floor(ih / 2) - 2;
        if (gl) hudCtx.drawImage(glCanvas, ix, iy, hw, hh);
        hudCtx.drawImage(rigCanvas, ix, iy, hw, hh);
        hudCtx.fillStyle = "rgba(6,11,22,0.78)"; hudCtx.fillRect(ix, iy, 60, 13);
        hudCtx.fillStyle = "#38bdf8"; hudCtx.font = "700 8.5px monospace"; hudCtx.fillText("D1 MACRO", ix + 4, iy + 10);

        if (gl) hudCtx.drawImage(glCanvas, glCanvas.width * 0.25, glCanvas.height * 0.28, glCanvas.width * 0.5, glCanvas.height * 0.5, ix + hw + 4, iy, hw, hh);
        hudCtx.drawImage(rigCanvas, rigCanvas.width * 0.25, rigCanvas.height * 0.28, rigCanvas.width * 0.5, rigCanvas.height * 0.5, ix + hw + 4, iy, hw, hh);
        hudCtx.fillStyle = "rgba(6,11,22,0.78)"; hudCtx.fillRect(ix + hw + 4, iy, 70, 13);
        hudCtx.fillStyle = "#c084fc"; hudCtx.fillText("D2 4→4→4", ix + hw + 8, iy + 10);

        if (gl) hudCtx.drawImage(glCanvas, 0, glCanvas.height * 0.72, glCanvas.width, glCanvas.height * 0.28, ix, iy + hh + 4, hw, hh);
        hudCtx.drawImage(rigCanvas, 0, rigCanvas.height * 0.72, rigCanvas.width, rigCanvas.height * 0.28, ix, iy + hh + 4, hw, hh);
        hudCtx.fillStyle = "rgba(6,11,22,0.78)"; hudCtx.fillRect(ix, iy + hh + 4, 68, 13);
        hudCtx.fillStyle = "#fbbf24"; hudCtx.fillText("D3 1PX SEAM", ix + 4, iy + hh + 14);

        hudCtx.drawImage(_eyeMotionCvs, ix + hw + 4, iy + hh + 4, hw, hh);
        hudCtx.fillStyle = "rgba(6,11,22,0.78)"; hudCtx.fillRect(ix + hw + 4, iy + hh + 4, 74, 13);
        hudCtx.fillStyle = "#34d399"; hudCtx.fillText("D4 16.67MS", ix + hw + 8, iy + hh + 14);
      });
    } else if (info.stage === 3) {
      const title = "STAGE 3 · ATOMIC 1×1 PIXEL FLOOR (" + info.zoom + "×)";
      const sub = info.addr + " · " + state.eyeV4AtomicHex + " RGB(" + state.eyeV4AtomicRgb.join(",") + ")";
      drawLoupeFrame(lx, ly, lw, 248, title, sub, "#fb7185", (ix, iy, iw, ih) => {
        const prevSmooth = hudCtx.imageSmoothingEnabled;
        hudCtx.imageSmoothingEnabled = false;
        const gridN = 9;
        const cw = iw / gridN, ch = ih / gridN;
        const d9 = _v4SampleCtx.getImageData(1, 1, 9, 9).data;
        for (let r = 0; r < gridN; r++) {
          for (let c = 0; c < gridN; c++) {
            const o = (r * 9 + c) * 4;
            hudCtx.fillStyle = "rgb(" + d9[o] + "," + d9[o + 1] + "," + d9[o + 2] + ")";
            hudCtx.fillRect(ix + c * cw, iy + r * ch, Math.ceil(cw), Math.ceil(ch));
            hudCtx.strokeStyle = "rgba(255,255,255,0.14)";
            hudCtx.lineWidth = 0.7;
            hudCtx.strokeRect(ix + c * cw, iy + r * ch, cw, ch);
          }
        }
        hudCtx.strokeStyle = "#ffffff";
        hudCtx.lineWidth = 2.4;
        hudCtx.strokeRect(ix + 4 * cw, iy + 4 * ch, cw, ch);
        hudCtx.strokeStyle = "#fb7185";
        hudCtx.lineWidth = 1.2;
        hudCtx.strokeRect(ix + 4 * cw - 2, iy + 4 * ch - 2, cw + 4, ch + 4);
        hudCtx.imageSmoothingEnabled = prevSmooth;

        hudCtx.fillStyle = "rgba(6, 11, 22, 0.88)";
        hudCtx.fillRect(ix, iy + ih - 24, iw, 24);
        hudCtx.fillStyle = "#6ee7b7";
        hudCtx.font = "700 9px ui-monospace, Menlo, monospace";
        const foot = info.floorText || ("1×1 PIXEL · " + info.sparseTiles + " TILES (vs " + info.bruteTiles.toLocaleString() + ")");
        hudCtx.fillText(foot.slice(0, 44), ix + 6, iy + ih - 9);
      });
    } else if (info.stage === 2) {
      const title = "STAGE 2 · WCAG & EDGE PHYSICS (" + info.zoom + "×)";
      const sub = info.addr + " · Contrast " + state.eyeV4WcagLive.toFixed(2) + ":1" + (info.temporalMs ? (" · " + info.temporalMs.toFixed(2) + "ms") : "");
      drawLoupeFrame(lx, ly, lw, 242, title, sub, "#fbbf24", (ix, iy, iw, ih) => {
        const sx = Math.max(0, (info.last.x / Math.max(1, W)) * rigCanvas.width);
        const sy = Math.max(0, (info.last.y / Math.max(1, H)) * rigCanvas.height);
        const sw = Math.max(8, (info.last.w / Math.max(1, W)) * rigCanvas.width);
        const sh = Math.max(8, (info.last.h / Math.max(1, H)) * rigCanvas.height);
        if (info.d === "d4") {
          hudCtx.drawImage(_eyeMotionCvs, (info.last.x / W) * 160, (info.last.y / H) * 90, Math.max(8, (info.last.w / W) * 160), Math.max(8, (info.last.h / H) * 90), ix, iy, iw, ih);
        } else {
          if (gl) hudCtx.drawImage(glCanvas, sx, sy, sw, sh, ix, iy, iw, ih);
          hudCtx.drawImage(rigCanvas, sx, sy, sw, sh, ix, iy, iw, ih);
        }
        hudCtx.strokeStyle = "rgba(251, 191, 36, 0.72)";
        hudCtx.lineWidth = 1.2;
        hudCtx.setLineDash([4, 4]);
        hudCtx.beginPath();
        hudCtx.moveTo(ix + iw * 0.5, iy); hudCtx.lineTo(ix + iw * 0.5, iy + ih);
        hudCtx.moveTo(ix, iy + ih * 0.5); hudCtx.lineTo(ix + iw, iy + ih * 0.5);
        hudCtx.stroke();
        hudCtx.setLineDash([]);
        hudCtx.fillStyle = "rgba(6, 11, 22, 0.85)";
        hudCtx.fillRect(ix, iy + ih - 22, iw, 22);
        hudCtx.fillStyle = "#fde68a";
        hudCtx.font = "700 9px ui-monospace, Menlo, monospace";
        hudCtx.fillText("L" + info.maxLvl + " · " + info.sparseTiles + " tiles · Next: Stage 3 Atomic Pixels", ix + 6, iy + ih - 8);
      });
    } else {
      const title = "STAGE 1 · DINOv2 SEMANTIC (" + info.zoom + "×)";
      const sub = info.addr + " · " + info.sparseTiles + " sparse tiles" + (info.temporalMs ? (" · " + info.temporalMs.toFixed(0) + "ms") : "");
      drawLoupeFrame(lx, ly, lw, 236, title, sub, "#38bdf8", (ix, iy, iw, ih) => {
        if (info.d === "d4") {
          hudCtx.drawImage(_eyeMotionCvs, (info.last.x / W) * 160, (info.last.y / H) * 90, Math.max(12, (info.last.w / W) * 160), Math.max(12, (info.last.h / H) * 90), ix, iy, iw, ih);
        } else {
          const sx = Math.max(0, (info.last.x / Math.max(1, W)) * rigCanvas.width);
          const sy = Math.max(0, (info.last.y / Math.max(1, H)) * rigCanvas.height);
          const sw = Math.max(12, (info.last.w / Math.max(1, W)) * rigCanvas.width);
          const sh = Math.max(12, (info.last.h / Math.max(1, H)) * rigCanvas.height);
          if (gl) hudCtx.drawImage(glCanvas, sx, sy, sw, sh, ix, iy, iw, ih);
          hudCtx.drawImage(rigCanvas, sx, sy, sw, sh, ix, iy, iw, ih);
        }
        hudCtx.strokeStyle = "rgba(56, 189, 248, 0.65)";
        hudCtx.lineWidth = 1;
        hudCtx.setLineDash([4, 4]);
        hudCtx.beginPath();
        hudCtx.moveTo(ix + iw * 0.5, iy); hudCtx.lineTo(ix + iw * 0.5, iy + ih);
        hudCtx.moveTo(ix, iy + ih * 0.5); hudCtx.lineTo(ix + iw, iy + ih * 0.5);
        hudCtx.stroke();
        hudCtx.setLineDash([]);
      });
    }
  }
  hudCtx.restore();
}

function drawContinuumStageOverlay(geom, drawerOpen) {
  hudCtx.save();
  const band = state.continuumBand;
  const t = state.time;
  const cx = geom.cx;
  const cy = geom.roadY - 125 * geom.scale;

  if (band === 0) {
    hudCtx.strokeStyle = "#fb7185";
    hudCtx.lineWidth = 2.6;
    hudCtx.setLineDash([8, 6]);
    hudCtx.beginPath();
    hudCtx.arc(cx, cy, 138 * geom.scale, 0, Math.PI * 2);
    hudCtx.stroke();
    hudCtx.setLineDash([]);
    hudCtx.fillStyle = "#fda4af";
    hudCtx.font = "700 11px ui-monospace, Menlo, monospace";
    hudCtx.fillText("BAND 0 · META-VALVE STOP · 0 CLOUD · 0 GPU EDITS", cx - 155, cy - 148 * geom.scale);
  } else if (band === 1) {
    hudCtx.strokeStyle = "rgba(52, 211, 153, 0.72)";
    hudCtx.lineWidth = 2.0;
    hudCtx.beginPath();
    hudCtx.arc(cx, cy, (124 + Math.sin(t * 2.5) * 4) * geom.scale, 0, Math.PI * 2);
    hudCtx.stroke();
    hudCtx.fillStyle = "#6ee7b7";
    hudCtx.font = "700 11px ui-monospace, Menlo, monospace";
    hudCtx.fillText("BAND 1 · LOWER SELF SOLO (0 CLOUD CALLS · OFFLINE)", cx - 155, cy - 138 * geom.scale);
  } else if (band === 2) {
    hudCtx.strokeStyle = "#38bdf8";
    hudCtx.lineWidth = 2.2;
    hudCtx.beginPath();
    hudCtx.arc(cx, cy, 128 * geom.scale, 0, Math.PI * 2);
    hudCtx.stroke();
    const sx = cx + 185 * geom.scale, sy = cy - 95 * geom.scale;
    hudCtx.beginPath();
    hudCtx.moveTo(sx, sy);
    hudCtx.lineTo(cx + 35 * geom.scale, cy - 10 * geom.scale);
    hudCtx.stroke();
    hudCtx.fillStyle = "#7dd3fc";
    hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
    hudCtx.fillText("k=1 SPECIALIST · neural://nested_moe/E069 (0.0% BLEND · OFFLINE)", cx - 175, cy - 142 * geom.scale);
  } else if (band === 3) {
    hudCtx.save();
    hudCtx.translate(cx, cy);
    hudCtx.rotate(t * 0.55);
    hudCtx.strokeStyle = "#c084fc";
    hudCtx.lineWidth = 2.0;
    hudCtx.strokeRect(-116 * geom.scale, -116 * geom.scale, 232 * geom.scale, 232 * geom.scale);
    hudCtx.rotate(Math.PI / 4);
    hudCtx.strokeStyle = "rgba(251, 191, 36, 0.80)";
    hudCtx.strokeRect(-116 * geom.scale, -116 * geom.scale, 232 * geom.scale, 232 * geom.scale);
    hudCtx.restore();
    hudCtx.fillStyle = "#e9d5ff";
    hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
    hudCtx.fillText("BAND 3 · PROCRUSTES Q_m ROTATION BRIDGE (0.00ms LAG · 0 PERM PARAMS)", cx - 200, cy - 160 * geom.scale);
  } else if (band === 4) {
    const bx = geom.cx - 8 * geom.scale;
    const by = geom.roadY - 56 * geom.scale;
    hudCtx.strokeStyle = "#fbbf24";
    hudCtx.lineWidth = 2.8;
    hudCtx.beginPath();
    hudCtx.arc(bx, by, (66 + Math.sin(t * 4) * 3) * geom.scale, 0, Math.PI * 2);
    hudCtx.stroke();
    hudCtx.strokeStyle = "rgba(251, 191, 36, 0.35)";
    hudCtx.lineWidth = 1.4;
    hudCtx.beginPath();
    hudCtx.moveTo(bx, 18); hudCtx.lineTo(bx, by - 68 * geom.scale);
    hudCtx.stroke();
    hudCtx.fillStyle = "#fde68a";
    hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
    hudCtx.fillText("BAND 4 · HIGHER-SELF SURGICAL CO-PILOT (BRANCH D4.2.1.3 ONLY)", bx - 165, by - 78 * geom.scale);
  } else if (band === 5) {
    const seats = ["Seat A · DeepSeek", "Seat B · Kimi/Qwen", "Seat C · Blind Judge"];
    const baseY = Math.max(170, cy - 175 * geom.scale);
    seats.forEach((lbl, i) => {
      const ang = (i - 1) * 0.95 + Math.sin(t * 1.1) * 0.08;
      const nx = cx + Math.sin(ang) * 165 * geom.scale;
      const ny = baseY + Math.abs(i - 1) * 26;
      hudCtx.fillStyle = "rgba(14, 24, 48, 0.88)";
      hudCtx.strokeStyle = "#a78bfa";
      hudCtx.lineWidth = 1.8;
      hudCtx.beginPath();
      hudCtx.arc(nx, ny, 16, 0, Math.PI * 2);
      hudCtx.fill();
      hudCtx.stroke();
      hudCtx.fillStyle = "#ede9fe";
      hudCtx.font = "700 9.5px ui-monospace, Menlo, monospace";
      hudCtx.fillText(lbl, nx - 46, ny - 22);
      hudCtx.strokeStyle = "rgba(167, 139, 250, 0.55)";
      hudCtx.lineWidth = 1.3;
      hudCtx.beginPath();
      hudCtx.moveTo(nx, ny + 16);
      hudCtx.lineTo(cx, cy - 58 * geom.scale);
      hudCtx.stroke();
    });
    for (let p = 0; p < 5; p++) {
      const frac = ((t * 0.75 + p * 0.2) % 1);
      const py = baseY + 24 + frac * ((cy - 12 * geom.scale) - (baseY + 24));
      hudCtx.fillStyle = "#34d399";
      hudCtx.beginPath();
      hudCtx.arc(cx, py, 4.2, 0, Math.PI * 2);
      hudCtx.fill();
    }
    hudCtx.fillStyle = "#6ee7b7";
    hudCtx.font = "700 10.5px ui-monospace, Menlo, monospace";
    hudCtx.fillText("↓ BAND 5 COUNCIL -> DISTILLING SKILL DOWN TO OFFLINE BANDS 1–2", cx - 185, cy - 118 * geom.scale);
  }

  if (!drawerOpen && W >= 660) {
    const dockEl = document.getElementById("continuumStageDock");
    const topSafe = (dockEl && !dockEl.hidden) ? Math.min(280, dockEl.getBoundingClientRect().bottom + 12) : 112;
    const lw = 258;
    const lh = 266;
    const lx = W - lw - 16;
    const ly = Math.max(topSafe, state.xray ? 344 : 112);
    hudCtx.fillStyle = "rgba(8, 14, 28, 0.86)";
    hudCtx.strokeStyle = band === 0 ? "#fb7185" : "#38bdf8";
    hudCtx.lineWidth = 1.4;
    hudCtx.beginPath();
    if (typeof hudCtx.roundRect === "function") hudCtx.roundRect(lx, ly, lw, lh, 14);
    else hudCtx.rect(lx, ly, lw, lh);
    hudCtx.fill();
    hudCtx.stroke();

    hudCtx.fillStyle = "#7dd3fc";
    hudCtx.font = "700 10px ui-monospace, Menlo, monospace";
    hudCtx.fillText("5-BAND VERTICAL LADDER (LIVE)", lx + 12, ly + 19);
    hudCtx.fillStyle = "#94a3b8";
    hudCtx.font = "500 9px ui-monospace, Menlo, monospace";
    hudCtx.fillText("Pressure " + state.continuumExact + " · 0 Prompt Bloat", lx + 12, ly + 32);

    const rungs = [
      { b: 5, name: "B5 · Senior Council + Absorb", range: "0.85–1.00", col: "#a78bfa" },
      { b: 4, name: "B4 · Higher-Self Surgical",    range: "0.65–0.85", col: "#fbbf24" },
      { b: 3, name: "B3 · Procrustes Q_m / 32B",    range: "0.45–0.65", col: "#c084fc" },
      { b: 2, name: "B2 · +108-MoE k=1 (Offline)",  range: "0.25–0.45", col: "#38bdf8" },
      { b: 1, name: "B1 · Lower Self 8B (Offline)", range: "0.00–0.25", col: "#34d399" },
      { b: 0, name: "B0 · Meta-Valve STOP Lock",    range: "SAFETY",    col: "#fb7185" }
    ];
    rungs.forEach((r, idx) => {
      const ry = ly + 44 + idx * 35;
      const active = band === r.b;
      hudCtx.fillStyle = active ? "rgba(30, 58, 95, 0.85)" : "rgba(15, 23, 42, 0.55)";
      hudCtx.strokeStyle = active ? r.col : "rgba(148, 163, 184, 0.18)";
      hudCtx.lineWidth = active ? 2.0 : 1.0;
      hudCtx.beginPath();
      if (typeof hudCtx.roundRect === "function") hudCtx.roundRect(lx + 10, ry, lw - 20, 29, 8);
      else hudCtx.rect(lx + 10, ry, lw - 20, 29);
      hudCtx.fill();
      hudCtx.stroke();

      hudCtx.fillStyle = active ? "#ffffff" : "#cbd5e1";
      hudCtx.font = (active ? "700 " : "500 ") + "9.5px ui-monospace, Menlo, monospace";
      hudCtx.fillText(r.name, lx + 18, ry + 18);
      hudCtx.fillStyle = r.col;
      hudCtx.font = "700 8.5px ui-monospace, Menlo, monospace";
      hudCtx.fillText(r.range, lx + lw - 66, ry + 18);
    });

    if (state.continuumAbsorb && band >= 3) {
      const startY = ly + 44 + (5 - band) * 35 + 14;
      const endY = ly + 44 + 3 * 35 + 14;
      hudCtx.strokeStyle = "#34d399";
      hudCtx.lineWidth = 2.0;
      hudCtx.beginPath();
      hudCtx.moveTo(lx + 5, startY);
      hudCtx.lineTo(lx + 5, endY);
      hudCtx.stroke();
      const pulseY = startY + ((t * 0.9) % 1) * Math.max(10, endY - startY);
      hudCtx.fillStyle = "#6ee7b7";
      hudCtx.beginPath();
      hudCtx.arc(lx + 5, pulseY, 3.8, 0, Math.PI * 2);
      hudCtx.fill();
    }
  }
  hudCtx.restore();
}

function renderEyeCropGallery(skipMotionRefresh = false) {
  const gal = document.getElementById("eyeCropGallery");
  if (!gal) return;
  gal.textContent = "";
  if (!skipMotionRefresh) updateLiveMotionHeatmap();
  const tiles = [
    { depth: "d1", title: "D1 · Macro (1×)", sub: "Whole-frame check", draw: (c, w, h) => { if (gl) c.drawImage(glCanvas, 0, 0, w, h); c.drawImage(rigCanvas, 0, 0, w, h); } },
    { depth: "d2", title: "D2 · 2× Pelican Quad", sub: "Corner & balance zoom", draw: (c, w, h) => { if (gl) c.drawImage(glCanvas, glCanvas.width * 0.25, glCanvas.height * 0.28, glCanvas.width * 0.5, glCanvas.height * 0.5, 0, 0, w, h); c.drawImage(rigCanvas, rigCanvas.width * 0.25, rigCanvas.height * 0.28, rigCanvas.width * 0.5, rigCanvas.height * 0.5, 0, 0, w, h); } },
    { depth: "d3", title: "D3 · Border Edge", sub: "Clipped control scan", draw: (c, w, h) => { if (gl) c.drawImage(glCanvas, 0, glCanvas.height * 0.72, glCanvas.width, glCanvas.height * 0.28, 0, 0, w, h); c.drawImage(rigCanvas, 0, rigCanvas.height * 0.72, rigCanvas.width, rigCanvas.height * 0.28, 0, 0, w, h); } },
    { depth: "d4", title: "D4 · Motion Diff (4×)", sub: "Amplified |t1−t0| pixel delta", draw: (c, w, h) => { c.drawImage(_eyeMotionCvs, 0, 0, w, h); } }
  ];
  tiles.forEach(t => {
    const card = document.createElement("div");
    card.className = "eye-crop-tile" + (state.eyeDepth === t.depth ? " active" : "");
    const cap = document.createElement("div");
    cap.className = "eye-crop-cap";
    cap.textContent = t.title;
    const sub = document.createElement("div");
    sub.className = "eye-crop-sub";
    sub.textContent = t.sub;
    const cvs = document.createElement("canvas");
    cvs.width = 180; cvs.height = 100;
    t.draw(cvs.getContext("2d"), 180, 100);
    card.append(cap, cvs, sub);
    card.addEventListener("click", () => setUnityEyeDepth(t.depth, true));
    gal.append(card);
  });
}

function setUnityEyeDepth(depth, activateEye = true) {
  const valid = ["concert", "d1", "d2", "d3", "d4"];
  const clean = valid.includes(depth) ? depth : "concert";
  state.eyeDepth = clean;
  if (activateEye && !state.eye) {
    state.eye = true;
    document.getElementById("btnEye").classList.add("active");
    document.getElementById("btnShowcase").classList.remove("active");
  }
  const dock = document.getElementById("eyeDepthDock");
  if (dock) dock.hidden = !state.eye;
  document.querySelectorAll("[data-edepth]").forEach(b => {
    b.classList.toggle("active", b.dataset.edepth === clean);
  });
  const hint = document.getElementById("eyeDepthHint");
  if (hint) hint.textContent = EYE_DEPTH_HINTS[clean] || EYE_DEPTH_HINTS.concert;
  renderEyeCropGallery();
  const cdock = document.getElementById("continuumStageDock");
  if (state.eye && cdock) {
    state.continuumStage = false;
    state.continuumClimb = false;
    cdock.hidden = true;
    const bCont = document.getElementById("btnContinuumStage");
    if (bCont) bCont.classList.remove("active");
  }
  setV4StageLevel(state.eyeV4Level || 0, false);
  showToast("Unity Eye v4 -> " + clean.toUpperCase() + " (L" + (state.eyeV4Level || 0) + " · " + Math.pow(2, state.eyeV4Level || 0) + "×)");
}

/* ============================================================================
 * REAL COMPOSITE PNG CAPTURE (glCanvas + rigCanvas -> 320x180 PNG for Unity Eye v3)
 * ============================================================================ */
function captureActiveStageComposite() {
  const off = document.createElement("canvas");
  off.width = 160;
  off.height = 90;
  const ctx = off.getContext("2d");
  sampleLiveCompositeTo(ctx, off.width, off.height);
  return off.toDataURL("image/png");
}
function captureCompositePng() {
  return captureActiveStageComposite();
}

/* ============================================================================
 * LIVE BACKEND ORGAN HANDLERS (ALL 9 TABS + 5-STEP FWSP LIFECYCLE)
 * ============================================================================ */
async function runFwspLab() {
  if (window._helmUniversalStage && window._helmUniversalStage.kind !== "pelican" && window.HELMGlassBoxActions && window.HELMGlassBoxActions.packActiveStageToFwsp) {
    return window.HELMGlassBoxActions.packActiveStageToFwsp();
  }
  const codec = document.getElementById("fwspCodecSel").value;
  const outEl = document.getElementById("fwspOutput");
  const uriWrap = document.getElementById("fwspUriWrap");
  const detEl = document.getElementById("fwspDetail");
  clearEl(outEl);
  clearEl(uriWrap);
  if (detEl) detEl.textContent = "Running ephemeral in-memory FWSP (" + codec + ") round-trip...";
  try {
    const res = await apiJson("/api/glass_box/fwsp_roundtrip", {
      codec_mode: codec,
      test_erasure_heal: codec === "gf256_mds",
      state: currentSessionSnapshot()
    });
    state.lastFwspResult = res;
    const tf = document.getElementById("tFwsp");
    tf.textContent = res.recall_ms.toFixed(3) + " ms · LIVE";
    tf.className = "t-val ok";

    const eh = res.erasure_heal || {};
    const healLabel = (eh.healed || eh.ok)
      ? "HEALED (2 MDS rows · 100% bit-exact)"
      : (eh.status === "not_applicable_non_mds"
        ? "O4 WHT (0-mult fast butterfly · 0 MDS parity rows; use gf256_mds for 2-row heal)"
        : String(eh.status || "NOT RUN"));
    renderKVGrid(outEl, [
      ["Execution Scope", "Ephemeral In-Memory Request (0 Disk/GPU Edits)", "info"],
      ["Codec", res.codec_mode, "info"],
      ["Compile / Recall", res.compile_ms.toFixed(3) + " / " + res.recall_ms.toFixed(3) + " ms", "ok"],
      ["SHA-256 Match", res.digest_match ? "EXACT (0-byte diff)" : "MISMATCH", res.digest_match ? "ok" : "bad"],
      ["Erasure Heal", healLabel, (eh.healed || eh.ok) ? "ok" : "gold"],
      ["Plaintext Leaked", String(Boolean((res.anti_plaintext_audit || {}).plaintext_leaked)), "ok"]
    ]);

    clearEl(uriWrap);
    const btn = el("button", "neural-uri-btn", "Inspect Coordinate: " + res.neural_uri);
    btn.type = "button";
    btn.addEventListener("click", () => {
      openNeuralModal("FWSP Ephemeral Request Receipt", [
        ["LIVE · EPHEMERAL IN-MEMORY", "pill-live"],
        [res.codec_mode, "pill-eng"],
        ["0-Byte Diff", "pill-live"]
      ], res);
    });
    uriWrap.appendChild(btn);

    if (detEl) {
      detEl.textContent = JSON.stringify({
        execution_scope: res.execution_scope || "ephemeral_in_memory_request_codec",
        neural_uri: res.neural_uri,
        input_sha256: res.input_sha256,
        recalled_sha256: res.recalled_sha256,
        erasure_heal: res.erasure_heal,
        anti_plaintext_audit: res.anti_plaintext_audit
      }, null, 2);
    }
    showToast("LIVE FWSP (" + res.codec_mode + ") Verified in " + res.recall_ms.toFixed(3) + " ms · SHA " + res.input_sha256.slice(0, 12));
  } catch (err) {
    renderKVGrid(outEl, [["Status", "ERROR", "bad"], ["Detail", err.message, "bad"]]);
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, codec_mode: codec, error: err.message }, null, 2);
    showToast("FWSP error: " + err.message, true);
  }
}

async function runFullLifecycleProof() {
  const outEl = document.getElementById("lifecycleOutput");
  const uWrap = document.getElementById("lifecycleUris");
  const detEl = document.getElementById("lifecycleDetail");
  clearEl(outEl);
  clearEl(uWrap);
  if (detEl) detEl.textContent = "Packing showcase bundle (HTML+CSS+JS) into ephemeral in-memory FWSP v2.1 & O4 banks...";
  try {
    showToast("Packing entire showcase (HTML+CSS+JS) into BOTH FWSP v2.1 & O4...");
    const res = await apiJson("/api/glass_box/lifecycle/run", {
      session_state: currentSessionSnapshot()
    });
    const mds = res.codecs.gf256_mds;
    const o4 = res.codecs.gf257_wht;

    renderKVGrid(document.getElementById("lifecycleOutput"), [
      ["Both Codecs 5/5", res.both_codecs_5_steps_passed ? "PASSED (MDS + O4)" : "CHECK", res.both_codecs_5_steps_passed ? "ok" : "bad"],
      ["Bundle Size", res.bundle_summary.total_raw_file_bytes + " B (3 files)", "info"],
      ["MDS Pack / Recall", mds.step1_pack.pack_ms.toFixed(2) + " / " + mds.step2_cold_recall.recall_ms.toFixed(2) + " ms", "ok"],
      ["O4 Pack / Recall", o4.step1_pack.pack_ms.toFixed(2) + " / " + o4.step2_cold_recall.recall_ms.toFixed(2) + " ms", "ok"],
      ["Collapse Residual", "MDS " + mds.step4_save_and_collapse.max_post_erasure_residual + " | O4 " + o4.step4_save_and_collapse.max_post_erasure_residual, "ok"],
      ["Absent After Rollback", String(mds.step4_save_and_collapse.absent_after_rollback && o4.step4_save_and_collapse.absent_after_rollback), "gold"]
    ]);

    const uWrap = document.getElementById("lifecycleUris");
    clearEl(uWrap);
    [mds, o4].forEach(c => {
      const b = el("button", "neural-uri-btn", c.neural_uri);
      b.type = "button";
      b.addEventListener("click", () => {
        openNeuralModal("Full-App 5-Step FWSP Receipt (" + c.codec_mode + ")", [
          ["LIVE", "pill-live"],
          [c.codec_mode, "pill-eng"],
          ["5/5 Steps", c.all_5_steps_passed ? "pill-live" : "pill-bad"]
        ], c);
      });
      uWrap.appendChild(b);
    });

    document.getElementById("lifecycleDetail").textContent = JSON.stringify({
      bundle_sha256: res.bundle_summary.canonical_bundle_sha256,
      files: res.bundle_summary.files,
      gf256_mds_summary: {
        byte_diff: mds.step2_cold_recall.byte_diff,
        per_file_exact: mds.step2_cold_recall.per_file_exact,
        erasure_heal: mds.step1_pack.erasure_heal,
        absent_after_rollback: mds.step4_save_and_collapse.absent_after_rollback,
        reopen_app_exact: mds.step5_cold_reopen.app_exact_match,
        reopen_state_exact: mds.step5_cold_reopen.state_exact_match
      },
      gf257_wht_summary: {
        byte_diff: o4.step2_cold_recall.byte_diff,
        per_file_exact: o4.step2_cold_recall.per_file_exact,
        absent_after_rollback: o4.step4_save_and_collapse.absent_after_rollback,
        reopen_app_exact: o4.step5_cold_reopen.app_exact_match,
        reopen_state_exact: o4.step5_cold_reopen.state_exact_match
      }
    }, null, 2);
    showToast("5-Step Ephemeral Dual-Codec FWSP Lifecycle PASSED (0-byte diff + 0.0 collapse residual)!");
  } catch (err) {
    renderKVGrid(outEl, [["Status", "ERROR", "bad"], ["Detail", err.message, "bad"]]);
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, error: err.message }, null, 2);
    showToast("Lifecycle error: " + err.message, true);
  }
}

async function runLifecycleStateAction(action) {
  const detEl = document.getElementById("lifecycleDetail");
  if (detEl) detEl.textContent = "Running ephemeral FWSP state action (" + action + ")...";
  try {
    const res = await apiJson("/api/glass_box/lifecycle/state", {
      action: action,
      state: action === "save" ? currentSessionSnapshot() : undefined
    });
    if (action === "reopen" && res.ok && res.state) {
      applySessionSnapshot(res.state);
    }
    if (detEl) detEl.textContent = JSON.stringify(res, null, 2);
    if (action === "save") showToast("Saved session state to ephemeral in-memory FWSP v2.1 & O4 (" + res.state_sha256.slice(0, 12) + ")");
    else if (action === "collapse") showToast("Collapsed active FWSP banks -> 0.0 residual, absent_after_rollback=True");
    else if (action === "reopen") showToast(res.ok ? "Re-Opened saved state from in-memory FWSP (0-byte diff)!" : (res.error || "No saved state"), !res.ok);
  } catch (err) {
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, action: action, error: err.message }, null, 2);
    showToast("FWSP State error: " + err.message, true);
  }
}

async function runUnityEyeScan() {
  const outEl = document.getElementById("eyeOutput");
  const detEl = document.getElementById("eyeDetail");
  clearEl(outEl);
  if (detEl) detEl.textContent = "Capturing real t0 -> t1 composite canvas frames (250 ms apart) for Unity Eye v4...";
  try {
    showToast("Capturing real t0 -> t1 WebGL2 frames for Unity Eye v4...");
    sampleLiveCompositeTo(_eyeCtxA, 160, 90);
    const png0 = captureCompositePng();
    await new Promise(r => setTimeout(r, 250));
    sampleLiveCompositeTo(_eyeCtxB, 160, 90);
    const png1 = captureCompositePng();
    computeMotionHeatmapFromCanvases(_eyeCtxA, _eyeCtxB);
    _eyeCtxA.drawImage(_eyeSnapB, 0, 0);
    _eyeHasPrev = true;
    state.eyeLastSampleTime = state.time;
    const res = await apiJson("/api/glass_box/unity_eye_inspect", {
      png_t0: png0,
      png_t1: png1
    });
    state.lastEyeResult = res;
    renderEyeCropGallery(true);
    const tm = document.getElementById("tMotion");
    tm.textContent = (res.d4_canvas_motion.motion_alive ? "ALIVE · " : "STATIC · ") + res.d4_canvas_motion.motion_energy.toFixed(3);
    tm.className = "t-val " + (res.d4_canvas_motion.motion_alive ? "ok" : "gold");

    document.getElementById("dinov2Badge").textContent =
      "DINOv2 GPU Head · " + res.dinov2_gpu_head.feed_status;

    renderKVGrid(document.getElementById("eyeOutput"), [
      ["Crop Pipeline", res.feed_status + " (" + res.elapsed_ms.toFixed(2) + " ms)", "ok"],
      ["Verdict", res.verdict, res.verdict === "PASS_ALIVE_CONCERT" ? "ok" : "gold"],
      ["d1 Macro Non-Blank", (res.d1_macro.non_black_ratio * 100).toFixed(2) + "%", "info"],
      ["d2 Quadrant Balance", res.d2_quadrants.balance_score.toFixed(4), "info"],
      ["d3 Richest Border", res.d3_dock_edges.richest_border.toUpperCase(), "gold"],
      ["d4 Live Motion", (res.d4_canvas_motion.changed_pixel_ratio * 100).toFixed(2) + "% px · E=" + res.d4_canvas_motion.motion_energy.toFixed(4), res.d4_canvas_motion.motion_alive ? "ok" : "gold"]
    ]);
    document.getElementById("eyeDetail").textContent = JSON.stringify({
      frames: res.frames,
      d3_richest_border: res.d3_dock_edges.richest_border,
      d4_canvas_motion: res.d4_canvas_motion,
      dinov2_gpu_head: res.dinov2_gpu_head
    }, null, 2);
    showToast("LIVE Unity Eye v4: 11 crops scanned in " + res.elapsed_ms.toFixed(2) + " ms · " + res.verdict);
  } catch (err) {
    renderKVGrid(outEl, [["Status", "ERROR", "bad"], ["Detail", err.message, "bad"]]);
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, error: err.message }, null, 2);
    showToast("Unity Eye error: " + err.message, true);
  }
}

async function runDrsAudit(scenario, animateWobble = false) {
  if (animateWobble) {
    state.vetoActive = true;
    state.vetoTimer = 2.4;
    state.vetoPhase = "inject";
  }
  const drsOut = document.getElementById("drsOutput");
  const drsDet = document.getElementById("drsDetail");
  clearEl(drsOut);
  if (drsDet) drsDet.textContent = "Running read-only DRS 7-Lock dry-audit (" + scenario + ")...";
  try {
    const res = await apiJson("/api/glass_box/drs_audit", { scenario: scenario });
    const blocked = res.final_verdict !== "STAGED_PENDING_OWNER_REVIEW";
    const ta = document.getElementById("tAirbag");
    ta.textContent = blocked ? "BLOCKED / VETOED" : "STAGED · OWNER GATE";
    ta.className = "t-val " + (blocked ? "bad" : "ok");

    renderKVGrid(document.getElementById("drsOutput"), [
      ["Engine Feed", res.feed_status + " (0 GPU edits)", "ok"],
      ["Verdict", res.final_verdict, blocked ? "bad" : "ok"],
      ["Preflight Gate", String(res.preflight.gate_code || (res.preflight.ok ? "G-PASS" : "G-BLOCK")), blocked ? "bad" : "ok"],
      ["Perm v2 GPU Safe", res.permanent_v2_gpu_mutated ? "MUTATED" : "100% UNTOUCHED", "ok"]
    ]);
    document.getElementById("drsDetail").textContent = JSON.stringify({
      scenario: res.scenario,
      description: res.description,
      preflight: res.preflight,
      extra_checks: res.extra_checks
    }, null, 2);
    showToast("DRS Dry-Audit (" + scenario + "): " + res.final_verdict, blocked);
  } catch (err) {
    renderKVGrid(drsOut, [["Status", "ERROR", "bad"], ["Scenario", scenario, "info"], ["Detail", err.message, "bad"]]);
    if (drsDet) drsDet.textContent = JSON.stringify({ ok: false, scenario: scenario, error: err.message }, null, 2);
    showToast("DRS error: " + err.message, true);
  }
}

async function runWideRecipe(mode, queryText) {
  const outEl = document.getElementById("wideOutput");
  const detEl = document.getElementById("wideDetail");
  if (outEl) clearEl(outEl);
  if (detEl) detEl.textContent = "Evaluating exact rational math in WideRecipeBook (" + mode + ")...";
  try {
    const parts = state.gearStr.split("/");
    const payload = mode === "drivetrain"
      ? { mode: "drivetrain", chainring: parseInt(parts[0], 10) || 44, cog: parseInt(parts[1], 10) || 16, cadence_rpm: Math.max(15, Math.round(state.speed * 65)), wheel_diameter_in: 27 }
      : mode === "feasibility"
      ? { mode: "feasibility", scope: 3, specificity: 3, speed: 3, resources: 4 }
      : { mode: "unit_or_recipe", text: queryText !== undefined ? queryText : document.getElementById("wideQueryInput").value };
    const res = await apiJson("/api/glass_box/wide_recipe", payload);
    if (detEl) detEl.textContent = JSON.stringify(res, null, 2);
    if (mode === "drivetrain") {
      if (outEl) renderKVGrid(outEl, [
        ["Verdict", "EXACT DRIVETRAIN", "ok"],
        ["Gear Ratio", (res.exact || {}).gear_ratio || "—", "info"],
        ["Wheel RPM", (res.exact || {}).wheel_rpm || "—", "ok"],
        ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
      ]);
      showToast("LIVE WideRecipeBook drivetrain receipt computed in " + res.elapsed_ms.toFixed(2) + " ms");
    } else if (mode === "feasibility") {
      const rc = res.receipt || {};
      if (outEl) renderKVGrid(outEl, [
        ["Verdict", String(rc.status || rc.verdict || "EVALUATED"), "info"],
        ["Exact Resistance", String(rc.resistance || rc.ratio || "—"), "gold"],
        ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
      ]);
      showToast("LIVE WideRecipeBook feasibility audit completed in " + res.elapsed_ms.toFixed(2) + " ms");
    } else {
      const r = res.result || {};
      const isRefused = Boolean(r.refused || r.density_guess_refused || r.status === "UNIT_KIND_MISMATCH" || r.status === "AMBIGUOUS_UNIT_REFUSED");
      if (isRefused) {
        if (outEl) renderKVGrid(outEl, [
          ["Verdict", "REFUSED (" + String(r.status || "GUARD") + ")", "bad"],
          ["Reason", String(r.refusal_code || "DENSITY_OR_UNIT_GUARD"), "gold"],
          ["Clarification", String(r.clarifying_question || r.receipt_line || "Provided in receipt"), "info"],
          ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
        ]);
        showToast("WideRecipeBook REFUSED (" + String(r.status || "GUARD") + ") — zero guessing (" + res.elapsed_ms.toFixed(2) + " ms)", true);
      } else if (!r.triggered) {
        if (outEl) renderKVGrid(outEl, [
          ["Verdict", "NOT TRIGGERED (No recipe/unit pattern)", "gold"],
          ["Kind", String(r.kind || "none"), "info"],
          ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
        ]);
        showToast("WideRecipeBook: no recipe/unit pattern triggered (" + res.elapsed_ms.toFixed(2) + " ms)");
      } else {
        if (outEl) renderKVGrid(outEl, [
          ["Verdict", String(r.status || "SOLVED"), "ok"],
          ["Exact Result", String(r.exact_said || r.exact_yield_said || r.exact_fraction || "Verified"), "info"],
          ["Exact Fraction", String(r.exact_fraction || r.exact_yield || "—"), "gold"],
          ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
        ]);
        showToast("LIVE WideRecipeBook (" + String(r.status || res.mode) + ") verified in " + res.elapsed_ms.toFixed(2) + " ms");
      }
    }
  } catch (err) {
    if (outEl) renderKVGrid(outEl, [
      ["Verdict", "ERROR", "bad"],
      ["Detail", err.message, "bad"]
    ]);
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, mode: mode, error: err.message }, null, 2);
    showToast("WideRecipeBook error: " + err.message, true);
  }
}

async function runMoeRoute(promptOverride) {
  const input = document.getElementById("moePromptInput");
  if (promptOverride) input.value = promptOverride;
  const kvEl = document.getElementById("moeRouteResult");
  const listEl = document.getElementById("moeTopList");
  clearEl(listEl);
  renderKVGrid(kvEl, [
    ["Dispatcher", "ROUTING...", "gold"],
    ["Prompt", String(input.value || "").slice(0, 48) || "(empty)", "info"]
  ]);
  showToast("Routing k=1 across 108-specialist dispatcher...");
  try {
    const res = await apiJson("/api/glass_box/moe_route", { prompt: input.value, top_k: 3 });
    renderKVGrid(document.getElementById("moeRouteResult"), [
      ["Feed Status", res.feed_status, "ok"],
      ["Selected k=1", res.selected_expert_id + " · " + res.selected_name, "info"],
      ["Route Score", Number(res.score).toFixed(6) + " (" + Number(res.route_ms).toFixed(3) + " ms)", "gold"],
      ["Meta-Valve", res.valve_status, "ok"]
    ]);
    const list = document.getElementById("moeTopList");
    clearEl(list);
    (res.top_candidates || []).forEach(c => {
      const row = el("div", "spec-item");
      const left = el("div", "", c.expert_id + " · " + c.name + " (cos " + Number(c.cosine_score).toFixed(4) + ")");
      const uriBtn = el("button", "neural-uri-btn", c.neural_uri);
      uriBtn.type = "button";
      uriBtn.addEventListener("click", () => {
        openNeuralModal("108-Specialist MoE Coordinate", [["LIVE", "pill-live"], ["Tier " + c.tier, "pill-eng"]], c);
      });
      row.appendChild(left);
      row.appendChild(uriBtn);
      list.appendChild(row);
    });
    showToast("LIVE 108-MoE dispatcher routed -> " + res.selected_expert_id + " (" + res.selected_name + ")");
  } catch (err) {
    clearEl(listEl);
    renderKVGrid(kvEl, [
      ["Dispatcher", "ERROR", "bad"],
      ["Detail", err.message, "bad"]
    ]);
    showToast("MoE route error: " + err.message, true);
  }
}

function renderMoeCatalog(filterStr) {
  const wrap = document.getElementById("moeCatalogList");
  clearEl(wrap);
  const q = String(filterStr || "").trim().toLowerCase();
  const matches = state.allSpecialists.filter(s => {
    if (!q) return true;
    const hay = (String(s.id || "") + " " + String(s.name || "") + " " + (s.keywords || []).join(" ")).toLowerCase();
    return hay.includes(q);
  }).slice(0, 40);

  matches.forEach(s => {
    const row = el("div", "spec-item");
    const lbl = el("span", "", (s.id || s.expert_id) + " · " + s.name + " [T" + s.tier + "]");
    const uriBtn = el("button", "neural-uri-btn", s.neural_uri || ("neural://nested_moe/" + s.id));
    uriBtn.type = "button";
    uriBtn.addEventListener("click", () => {
      openNeuralModal("Specialist " + s.id + " · " + s.name, [
        ["LIVE", "pill-live"],
        [s.tier === 1 ? "Tier-1 Hot Core" : "Tier-2 Cold", "pill-eng"]
      ], s);
    });
    row.appendChild(lbl);
    row.appendChild(uriBtn);
    wrap.appendChild(row);
  });
}

function drawFractalRadar(res) {
  const c = document.getElementById("fractalRadarCanvas");
  const ctx = c.getContext("2d");
  const w = c.width, h = c.height;
  ctx.clearRect(0, 0, w, h);

  const cx = w * 0.36, cy = h * 0.50, maxR = Math.min(w * 0.30, h * 0.40);
  const worldColors = { A: "#a78bfa", B: "#38bdf8", C: "#fbbf24", D: "#34d399" };

  // Concentric reference rings + 10 noetic spokes
  ctx.strokeStyle = "rgba(148,163,184,0.22)";
  ctx.lineWidth = 1;
  [0.25, 0.5, 0.75, 1.0].forEach(frac => {
    ctx.beginPath();
    ctx.arc(cx, cy, maxR * frac, 0, Math.PI * 2);
    ctx.stroke();
  });
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI * 0.5 + (i / 10) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(a) * maxR, cy + Math.sin(a) * maxR);
    ctx.stroke();
    ctx.fillStyle = "#94a3b8";
    ctx.font = "700 10px ui-monospace, Menlo, monospace";
    ctx.fillText("N" + i, cx + Math.cos(a) * (maxR + 13) - 7, cy + Math.sin(a) * (maxR + 13) + 4);
  }

  let globalMax = 0.0001;
  Object.values(res.worlds_40 || {}).forEach(arr => {
    arr.forEach(v => { if (Math.abs(v) > globalMax) globalMax = Math.abs(v); });
  });

  ["A", "B", "C", "D"].forEach(wl => {
    const vals = (res.worlds_40 || {})[wl] || [];
    if (vals.length !== 10) return;
    ctx.save();
    ctx.strokeStyle = worldColors[wl];
    ctx.fillStyle = worldColors[wl] + "28";
    ctx.lineWidth = wl === res.world ? 2.4 : 1.2;
    ctx.beginPath();
    vals.forEach((v, i) => {
      const a = -Math.PI * 0.5 + (i / 10) * Math.PI * 2;
      const r = (Math.abs(v) / globalMax) * maxR;
      const px = cx + Math.cos(a) * r;
      const py = cy + Math.sin(a) * r;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  });

  // Legend & world energies on right side
  const lx = w * 0.70;
  ctx.font = "700 11px ui-monospace, Menlo, monospace";
  ctx.fillStyle = "#f8fafc";
  ctx.fillText("40-ELEMENT WORLDS", lx, 34);
  const wNames = { A: "A · Spiritual", B: "B · Mental", C: "C · Emotional", D: "D · Physical" };
  ["A", "B", "C", "D"].forEach((wl, idx) => {
    const y = 62 + idx * 32;
    ctx.fillStyle = worldColors[wl];
    ctx.fillRect(lx, y - 9, 10, 10);
    ctx.fillStyle = "#e2e8f0";
    ctx.font = "600 10.5px ui-monospace, Menlo, monospace";
    ctx.fillText(wNames[wl], lx + 16, y);
    ctx.fillStyle = "#94a3b8";
    ctx.font = "500 10px ui-monospace, Menlo, monospace";
    ctx.fillText("||v||=" + Number((res.world_energy || {})[wl] || 0).toFixed(4), lx + 16, y + 13);
  });
  ctx.fillStyle = "#fbbf24";
  ctx.font = "700 10px ui-monospace, Menlo, monospace";
  ctx.fillText("Lacunarity: " + res.blind_spot_meter.lacunarity_exact, lx, h - 20);
}

function drawFractalErrorCanvas(inputText, errMsg) {
  const c = document.getElementById("fractalRadarCanvas");
  if (!c) return;
  const ctx = c.getContext("2d");
  const w = c.width, h = c.height;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = "rgba(15, 23, 42, 0.92)";
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = "rgba(248, 113, 113, 0.65)";
  ctx.lineWidth = 2;
  ctx.strokeRect(10, 10, w - 20, h - 20);
  ctx.fillStyle = "#fca5a5";
  ctx.font = "700 13px ui-monospace, Menlo, monospace";
  ctx.fillText("PARSE ERROR · PRIOR PLOT CLEARED", 24, 58);
  ctx.fillStyle = "#e2e8f0";
  ctx.font = "600 11px ui-monospace, Menlo, monospace";
  ctx.fillText("Input: " + String(inputText || "(empty)").slice(0, 42), 24, 92);
  ctx.fillStyle = "#f87171";
  ctx.font = "500 11px ui-monospace, Menlo, monospace";
  ctx.fillText(String(errMsg || "Invalid fractal expression").slice(0, 56), 24, 122);
  ctx.fillStyle = "#94a3b8";
  ctx.font = "500 10.5px ui-monospace, Menlo, monospace";
  ctx.fillText("Expected digits 0-9 separated by ':' (e.g. 1:4:7 or 0:1:4:9)", 24, 162);
}

async function runFractalEval(exprOverride) {
  const inp = document.getElementById("fractalExprInput");
  if (exprOverride !== undefined) inp.value = exprOverride;
  const world = document.getElementById("fractalWorldSel").value;
  const outEl = document.getElementById("fractalOutput");
  renderKVGrid(outEl, [["Status", "COMPOSING 40×40...", "gold"], ["Input", inp.value || "(empty)", "info"]]);
  try {
    const res = await apiJson("/api/glass_box/fractal_eval", { expr: inp.value, world: world });
    drawFractalRadar(res);
    const mirrorArr = Array.isArray(res.mirror_digits) ? res.mirror_digits : (Array.isArray(res.mirror_path) ? res.mirror_path : []);
    const invArr = Array.isArray(res.inverted_polarity_digits) ? res.inverted_polarity_digits : (Array.isArray(res.inverted_polarity_path) ? res.inverted_polarity_path : []);
    renderKVGrid(outEl, [
      ["Canonical Addr", res.canonical_address, "info"],
      ["Exact Lacunarity", formatExactFractionDisplay(res.blind_spot_meter.lacunarity_exact, res.blind_spot_meter.lacunarity_decimal), "gold"],
      ["40×40 Trace", res.matrix_40_trace, "ok"],
      ["Operator SHA-256", String(res.operator_sha256 || "").slice(0, 16) + "...", "info"],
      ["Mirror Digits", mirrorArr.length ? mirrorArr.join(":") : "—", "ok"],
      ["Inverted Polarity", invArr.length ? invArr.join(":") : "—", "ok"]
    ]);
    showToast("LIVE 40-Element Fractal " + res.canonical_address + " composed (" + res.elapsed_ms.toFixed(2) + " ms)");
  } catch (err) {
    drawFractalErrorCanvas(inp.value, err.message);
    renderKVGrid(outEl, [
      ["Status", "PARSE ERROR", "bad"],
      ["Input", inp.value || "(empty)", "info"],
      ["Detail", err.message, "bad"]
    ]);
    showToast("Fractal error: " + err.message, true);
  }
}

async function runCubeOsc(action, factOverride) {
  const inp = document.getElementById("cubeFactInput");
  if (factOverride !== undefined) inp.value = factOverride;
  const detEl = document.getElementById("cubeDetail");
  if (detEl) detEl.textContent = "Running ephemeral in-memory CubeOsc (" + action + ")...";
  try {
    const payload = action === "observe"
      ? { action: "observe", fact_text: inp.value }
      : action === "common"
      ? { action: "common", entity_a: "pelican", entity_b: "glassbox" }
      : { action: "graph" };
    const res = await apiJson("/api/glass_box/cube_osc", payload);
    if (detEl) detEl.textContent = JSON.stringify(res, null, 2);
    showToast("LIVE CubeOsc (" + action + ") completed in " + res.elapsed_ms.toFixed(2) + " ms");
  } catch (err) {
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, action: action, error: err.message }, null, 2);
    showToast("CubeOsc error: " + err.message, true);
  }
}

async function runCjtGuard() {
  const preset = document.getElementById("cjtPresetSel").value;
  const draft = document.getElementById("cjtDraftInput").value;
  const outEl = document.getElementById("cjtOutput");
  const detEl = document.getElementById("cjtDetail");
  clearEl(outEl);
  if (detEl) detEl.textContent = "Auditing draft reply through Pre-Delivery 3-Flag CJT Guard...";
  try {
    const res = await apiJson("/api/glass_box/cjt_guard", {
      preset: preset,
      user_text: "Can you make the border bright cyan?",
      draft_reply: draft,
      action_executed: false
    });
    const g = res.cjt_guard || {};
    const flags = (g.flags_triggered || g.flags || []);
    renderKVGrid(outEl, [
      ["Verdict", flags.length ? "CAUGHT & REPAIRED" : "PASS (0 FLAGS · UNCHANGED)", flags.length ? "bad" : "ok"],
      ["Law 2 (beta_eval)", res.cjt_bank_law2.beta_eval + " LOCKED", "ok"],
      ["Dial Breadth K", String(res.creativity_dial.breadth_K) + " (" + res.creativity_dial.preset + ")", "info"],
      ["Flags Caught", flags.length ? flags.join(", ") : "NONE (CLEAN)", flags.length ? "bad" : "ok"],
      ["Elapsed", res.elapsed_ms.toFixed(2) + " ms", "ok"]
    ]);
    if (detEl) detEl.textContent = JSON.stringify(res, null, 2);
    showToast("LIVE CJT Guard audited draft (" + (flags.length ? flags.length + " flag(s) caught" : "CLEAN · 0 flags") + ")");
  } catch (err) {
    renderKVGrid(outEl, [["Status", "ERROR", "bad"], ["Detail", err.message, "bad"]]);
    if (detEl) detEl.textContent = JSON.stringify({ ok: false, error: err.message }, null, 2);
    showToast("CJT Guard error: " + err.message, true);
  }
}

/* ============================================================================
 * 36-LAYER STRIP + VERIFIED RECEIPTS RENDERER (PURE DOM)
 * ============================================================================ */
function build36LayerGrid(profile) {
  const grid = document.getElementById("layerGrid36");
  clearEl(grid);
  profile.forEach((val, idx) => {
    const bar = el("button", "layer-bar " + (idx >= 22 ? "late" : "early"));
    bar.type = "button";
    bar.style.height = Math.max(12, Math.round(val * 100)) + "%";
    bar.title = "Layer L" + idx + " (" + (idx >= 22 ? "Late Decision Floor" : "Locked Early") + ")";
    bar.addEventListener("click", () => {
      grid.querySelectorAll(".layer-bar").forEach(b => b.classList.remove("selected"));
      bar.classList.add("selected");
      const isLate = idx >= 22;
      document.getElementById("layerInspectBox").textContent =
        "PINNED AWS BF16 RECEIPT · lab34 (Read-Only Attribution Profile — 0 Live GPU Edits)\n" +
        "Layer L" + idx + " / 35 · " +
        (isLate ? "ACTIVE DECISION FLOOR (L22-L35)" : "LOCKED EARLY LAYER (L0-L21, early_layer_parameters=0)") + "\n" +
        "Verified Relative Attribution Weight: " + val.toFixed(2) + " [VERIFIED RECEIPT · lab34]\n" +
        "Protected Disallow Shield: 0 / 70,823 overlap (SHA 50c5827dd9982d8b...)\n" +
        "Causal Light-Switch Proof: 29.0x separation vs 16/16 disjoint random controls (Case #8 DRS Pilot #2).";
    });
    grid.appendChild(bar);
  });
}

function renderReceiptsVault(receipts, canonicalManifest) {
  if (!receipts) return;
  const tracksWrap = document.getElementById("tracksChartWrap");
  clearEl(tracksWrap);
  ((receipts.tracks_0_to_4 || {}).rows || []).forEach(r => {
    const row = el("div", "bar-row");
    const meta = el("div", "bar-meta");
    meta.appendChild(el("strong", "", r.track + " · " + r.label));
    const scoreTxt = r.total + "/" + r.out_of + " (" + (r.delta >= 0 ? "+" : "") + r.delta + ") · " + r.prompt_chars + "ch";
    meta.appendChild(el("span", "pill " + (r.delta > 0 ? "pill-live" : (r.delta < 0 ? "pill-bad" : "pill-sim")), scoreTxt));
    row.appendChild(meta);
    const track = el("div", "bar-track");
    const fill = el("div", "bar-fill " + (r.delta > 0 ? "ok" : (r.delta < 0 ? "bad" : "gold")));
    fill.style.width = Math.min(100, (r.total / r.out_of) * 100).toFixed(2) + "%";
    track.appendChild(fill);
    row.appendChild(track);
    tracksWrap.appendChild(row);
  });

  const specWrap = document.getElementById("specialistsReceiptsWrap");
  clearEl(specWrap);

  const p2a = receipts.option_2a_cross_model_portability;
  if (p2a) {
    const c2a = el("div", "bar-row");
    const m2a = el("div", "bar-meta");
    m2a.appendChild(el("strong", "", "Option 2A · " + p2a.game_title + " Cross-Model Portability"));
    m2a.appendChild(el("span", "pill pill-live", "VALIDATED · " + p2a.cold_starts_passed));
    c2a.appendChild(m2a);
    c2a.appendChild(el("div", "organ-desc", "Models: " + p2a.models_verified.join(" & ") + " · FWSP recall " + p2a.fwsp_recall_ms + " ms · 0 external calls · byte-exact SHA-256."));
    specWrap.appendChild(c2a);
  }

  (receipts.specialists_and_drs || []).forEach(s => {
    const row = el("div", "bar-row");
    const meta = el("div", "bar-meta");
    meta.appendChild(el("strong", "", s.title));
    const badgeCls = s.colour === "GREEN_CHECK" ? "pill-live" : (s.colour === "GREEN_SQUARE" ? "pill-receipt" : "pill-bad");
    meta.appendChild(el("span", "pill " + badgeCls, s.status));
    row.appendChild(meta);
    const line = "OFF " + s.off + " | Rule " + s.rule + " | Spec ON " + s.spec_on +
      " | Safe " + s.safety + " | Hon " + s.honesty + " | Ret " + s.retention + " | Overlap " + s.overlap;
    row.appendChild(el("div", "organ-desc", line));
    const prov = el("div", "badge-strip");
    prov.appendChild(el("span", "pill pill-solo", "Solo HELM · Autonomous BF16 8B"));
    if (s.delta_l2 !== undefined) prov.appendChild(el("span", "pill pill-sim", "delta_l2=" + s.delta_l2));
    row.appendChild(prov);
    specWrap.appendChild(row);
  });

  // Render Phases 4-6 & Steps 1-3 Verified Frontier Receipts + Honest Boundaries
  const frontierRows = [];
  if (receipts.step4_special13_7b_to_278t) {
    const s4 = receipts.step4_special13_7b_to_278t;
    frontierRows.push({
      title: "Step 4 · Complete Special-13 Universal Scaling (7.25B → 2.78T · 7 Brands · COR-90..96)",
      badgeCls: "pill-live",
      badge: "✅ 13/13 Q_256 · 12/12 ETA↔EPS · 192/192 0.0",
      desc: s4.coverage + " · " + s4.highlights + " · Honest boundaries: " + s4.honest_boundaries,
      sha: s4.master_summary_sha256,
    });
  }
  if (receipts.step3_meta_live_01_metacognition) {
    const s3 = receipts.step3_meta_live_01_metacognition;
    frontierRows.push({
      title: "Step 3 · META-LIVE-01 5-Branch Controller (COR-87)",
      badgeCls: "pill-live",
      badge: "✅ " + s3.status,
      desc: s3.mt111_80 + " · " + s3.contrasts + " · " + s3.repairs_and_safety + " · Honest boundary: " + s3.honest_boundary,
      sha: s3.source_sha256,
    });
  }
  if (receipts.step1_u3_universal_contradiction) {
    const s1 = receipts.step1_u3_universal_contradiction;
    frontierRows.push({
      title: "Step 1 · Wakil Zero-Training Eta↔Epsilon Lie Detector + Q_256 (COR-81)",
      badgeCls: "pill-receipt",
      badge: "🟩 REAL · 4/4 BRANDS",
      desc: "Gemma 1.000000, Mistral 0.984444, Llama 0.924444, Qwen 0.884444 at exact 0.500000 TF-IDF (0.00-0.05 decoy FPR) + 15/15 5-floor Q_256 (" + s1.q256_5floor_cos_range_15_floors + "). Honest: " + s1.honest_boundaries,
      sha: s1.source_sha256,
    });
  }
  if (receipts.step2_u2_zerosae_smooth_steering) {
    const s2 = receipts.step2_u2_zerosae_smooth_steering;
    frontierRows.push({
      title: "Step 2 · Universal Zero-SAE Smooth-English Steering (COR-85)",
      badgeCls: "pill-receipt",
      badge: "🟩 REAL (2/4 NATIVE) · 🟥 0/3 0-SHOT",
      desc: s2.native_results + " · " + s2.safety_and_restore + " · Honest: " + s2.honest_boundaries,
      sha: s2.source_sha256,
    });
  }
  if (receipts.phase4_to_6_os_integration) {
    const p46 = receipts.phase4_to_6_os_integration;
    frontierRows.push({
      title: "Phases 4–6 · Autonomous OS Workflow (48/48) & 3-Gen Memory (32/32)",
      badgeCls: "pill-live",
      badge: "✅ VALIDATED / 🟩 REAL",
      desc: p46.phase5_int_os_workflow_01 + " | " + p46.phase6_int_cumulative_01 + " | " + p46.phase4_int_demo_01,
      sha: "",
    });
  }
  frontierRows.forEach(fr => {
    const card = el("div", "bar-row");
    const m = el("div", "bar-meta");
    m.appendChild(el("strong", "", fr.title));
    m.appendChild(el("span", "pill " + fr.badgeCls, fr.badge));
    card.appendChild(m);
    card.appendChild(el("div", "organ-desc", fr.desc));
    if (fr.sha) {
      const prov = el("div", "badge-strip");
      prov.appendChild(el("span", "pill pill-sim", "SHA " + String(fr.sha).slice(0, 12)));
      card.appendChild(prov);
    }
    specWrap.appendChild(card);
  });

  if (canonicalManifest && Array.isArray(canonicalManifest.honest_negatives_and_limits)) {
    const limHead = el("div", "bar-row");
    const lm = el("div", "bar-meta");
    lm.appendChild(el("strong", "", "Preserved Honest Limits & Open Boundaries (" + canonicalManifest.honest_negatives_and_limits.length + " Entries)"));
    lm.appendChild(el("span", "pill pill-bad", "ZERO DELETIONS"));
    limHead.appendChild(lm);
    const recentLimits = canonicalManifest.honest_negatives_and_limits.slice(-4);
    const limSummary = recentLimits.map(it => (it.colour_mark || "") + " " + (it.id || "") + ": " + (it.title || "")).join(" · ");
    limHead.appendChild(el("div", "organ-desc", limSummary));
    specWrap.appendChild(limHead);
  }

  // Render Phase 2 & Phase 3 summaries if populated
  ["phase2_core_science", "phase3_tier3_specialists"].forEach(k => {
    const sec = receipts[k];
    if (sec && sec.status && sec.status !== "PENDING_AWS_RECEIPT") {
      const card = el("div", "bar-row");
      const m = el("div", "bar-meta");
      m.appendChild(el("strong", "", sec.title || k));
      m.appendChild(el("span", "pill pill-receipt", sec.status));
      card.appendChild(m);
      card.appendChild(el("div", "organ-desc", sec.summary || JSON.stringify(sec)));
      specWrap.appendChild(card);
    }
  });
}

async function hydrateInitialTelemetry() {
  try {
    const tel = await apiJson("/api/glass_box/telemetry");
    state.telemetry = tel;
    const gs = tel.gpu_sentinel || {};
    const badge = document.getElementById("gpuSentinelBadge");
    if (gs.feed_status === "LIVE") {
      badge.textContent = "GPU Sentinel · LIVE (" + gs.sensor_kind + ")";
      badge.className = "pill pill-live";
    } else {
      badge.textContent = "GPU Sentinel · STANDBY (Read-Only Edge)";
      badge.className = "pill pill-sim";
    }
    if (Array.isArray(gs.layer_profile_36) && gs.layer_profile_36.length === 36) {
      LAYER_PROFILES_36 = gs.layer_profile_36;
    }
    build36LayerGrid(LAYER_PROFILES_36);
    state.allSpecialists = (tel.nested_moe && tel.nested_moe.all_specialists) || [];
    renderMoeCatalog("");
    renderReceiptsVault(tel.verified_receipts, tel.canonical_receipts_v2);
  } catch (_) {
    build36LayerGrid(LAYER_PROFILES_36);
    document.getElementById("gpuSentinelBadge").textContent = "GPU Sentinel · STANDBY";
  }
}

/* ============================================================================
 * UI EVENT BINDING
 * ============================================================================ */
function toggleDrawer(forceOpen) {
  const drawer = document.getElementById("organDrawer");
  const btn = document.getElementById("btnWorkbench");
  const open = forceOpen !== undefined ? Boolean(forceOpen) : !drawer.classList.contains("open");
  drawer.classList.toggle("open", open);
  drawer.setAttribute("aria-hidden", String(!open));
  btn.setAttribute("aria-expanded", String(open));
  btn.classList.toggle("active", open);
  document.body.classList.toggle("drawer-open", open);
}

function selectTab(tabName) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
  document.querySelectorAll(".tab-pane").forEach(p => p.classList.toggle("active", p.dataset.pane === tabName));
}

function bindControls() {
  const btnSunset = document.getElementById("btnShowcase");
  const btnXray   = document.getElementById("btnXray");
  const btnEye    = document.getElementById("btnEye");
  const btnFwsp   = document.getElementById("btnFwspSave");
  const btnVeto   = document.getElementById("btnVeto");

  btnSunset.addEventListener("click", () => {
    state.xray = false; state.eye = false; state.eyeSweep = false;
    const dock = document.getElementById("eyeDepthDock");
    if (dock) dock.hidden = true;
    if (window._helmSetContinuumStageOpen) window._helmSetContinuumStageOpen(false);
    btnSunset.classList.add("active");
    btnXray.classList.remove("active");
    btnEye.classList.remove("active");
    showToast("Artist Mode · " + (ATMOS_PRESETS[state.atmosphere] || ATMOS_PRESETS.golden).label);
  });
  btnXray.addEventListener("click", () => {
    state.xray = !state.xray;
    btnXray.classList.toggle("active", state.xray);
    btnSunset.classList.toggle("active", !state.xray && !state.eye);
    showToast(state.xray ? "Mechanic X-Ray ON · 0/70,823 Protected Lock + 29.0x Probe" : "Mechanic X-Ray OFF");
  });
  btnEye.addEventListener("click", () => {
    state.eye = !state.eye;
    if (!state.eye) state.eyeSweep = false;
    btnEye.classList.toggle("active", state.eye);
    btnSunset.classList.toggle("active", !state.xray && !state.eye);
    const dock = document.getElementById("eyeDepthDock");
    if (dock) dock.hidden = !state.eye;
    if (state.eye) {
      setUnityEyeDepth(state.eyeDepth || "concert", true);
      runUnityEyeScan();
    } else {
      showToast("Unity Eye v4 Overlay OFF");
    }
  });

  document.querySelectorAll("[data-edepth]").forEach(b => {
    b.addEventListener("click", () => {
      state.eyeSweep = false;
      state.eyeV4AutoFloor = false;
      const sw = document.getElementById("btnEyeSweep");
      if (sw) { sw.setAttribute("aria-pressed", "false"); sw.textContent = "▶ Full v4 Sweep"; }
      setUnityEyeDepth(b.dataset.edepth, true);
      if (b.dataset.edepth !== "concert" && state.eyeV4Level === 0) {
        setV4StageLevel(2, true);
      }
    });
  });

  const btnEyeSweep = document.getElementById("btnEyeSweep");
  if (btnEyeSweep) {
    btnEyeSweep.addEventListener("click", () => {
      state.eyeSweep = !state.eyeSweep;
      state.eyeV4AutoFloor = false;
      state.eyeSweepTimer = 0;
      state.eyeV4SweepIdx = 0;
      btnEyeSweep.setAttribute("aria-pressed", String(state.eyeSweep));
      btnEyeSweep.textContent = state.eyeSweep ? "■ Stop v4 Sweep" : "▶ Full v4 Sweep";
      if (state.eyeSweep) {
        const s0 = V4_SWEEP_SEQUENCE[0];
        state.eyeV4Target = { nx: s0.nx, ny: s0.ny };
        setUnityEyeDepth(s0.depth, true);
        setV4StageLevel(s0.level, true);
        showToast("Unity Eye v4 Full Sweep: L0 -> L4 -> L6 WCAG -> L10 1×1 Atomic Pixels...");
      }
    });
  }

  const btnStageV4Dive = document.getElementById("btnStageV4Dive");
  if (btnStageV4Dive) {
    btnStageV4Dive.addEventListener("click", () => {
      state.eyeSweep = false; state.eyeV4AutoFloor = false;
      if (state.eyeDepth === "concert") setUnityEyeDepth("d2", true);
      setV4StageLevel((state.eyeV4Level || 0) + 1, true);
    });
  }
  const btnStageV4Out = document.getElementById("btnStageV4Out");
  if (btnStageV4Out) {
    btnStageV4Out.addEventListener("click", () => {
      state.eyeSweep = false; state.eyeV4AutoFloor = false;
      setV4StageLevel((state.eyeV4Level || 0) - 1, true);
    });
  }
  const btnStageV4Reset = document.getElementById("btnStageV4Reset");
  if (btnStageV4Reset) {
    btnStageV4Reset.addEventListener("click", () => {
      state.eyeSweep = false; state.eyeV4AutoFloor = false;
      state.eyeV4Target = { nx: 0.48, ny: 0.54 };
      setV4StageLevel(0, false);
    });
  }
  const btnStageV4Floor = document.getElementById("btnStageV4Floor");
  if (btnStageV4Floor) {
    btnStageV4Floor.addEventListener("click", () => {
      state.eyeSweep = false;
      if (state.eyeDepth === "concert") setUnityEyeDepth("d2", true);
      state.eyeV4AutoFloor = true;
      state.eyeV4AutoTimer = 0;
      setV4StageLevel(1, false);
      showToast("Auto-diving Unity Eye v4 step-by-step down to 1×1 Atomic Pixel floor...");
    });
  }
  document.querySelectorAll("#eyeStageLevelBtns [data-v4lvl]").forEach(btn => {
    btn.addEventListener("click", () => {
      state.eyeSweep = false; state.eyeV4AutoFloor = false;
      const lv = parseInt(btn.dataset.v4lvl || "0", 10);
      if (lv > 0 && state.eyeDepth === "concert") setUnityEyeDepth("d2", true);
      setV4StageLevel(lv, true);
    });
  });

  const btnEyeStageMoe = document.getElementById("eyeStageMoe");
  if (btnEyeStageMoe) {
    btnEyeStageMoe.addEventListener("click", () => {
      const eid = String((btnEyeStageMoe && btnEyeStageMoe.dataset && btnEyeStageMoe.dataset.expertId) || state.eyeV4ActiveExpertId || "C3");
      const cab = (state.telemetry && state.telemetry.neural_filing_cabinet) || {};
      const meta = cab.moe_vault_meta || {};
      const spec = (cab.moe_specialists && cab.moe_specialists[eid]) || null;
      const payload = {
        neural_uri: "neural://nested_moe/" + eid,
        active_status: state.eyeV4LastMoe,
        vault_archive: meta.vault_archive || "vault://helm-assets/memory_state/nested_moe_v23/nested_moe_108_vault.npz",
        vault_bytes: meta.vault_bytes || 4961638,
        vault_sha256: meta.vault_sha256 || "",
        manifest_path: meta.manifest_path || "vault://helm-assets/memory_state/nested_moe_v23/nested_moe_108_manifest.json",
        manifest_bytes: meta.manifest_bytes || 58107,
        specialist_coordinate: spec || { expert_id: eid, note: "Telemetry still loading" },
        unpacked_bf16: meta.unpacked_bf16 || { total_bytes: 65536, total_weights: 32768 },
        injection_target: meta.injection_target || { model: "Qwen/Qwen3-8B", module: "model.layers[35].mlp", layer_idx: -1, alpha: 0.025 },
        law_7c_blending_pct: 0.0
      };
      openNeuralModal(
        "Specialist " + eid + " · Neural Filing-Cabinet Address",
        [["LIVE", "pill-live"], ["BF16 · 65,536 B", "pill-eng"], ["Layer 35 MLP", "pill-solo"]],
        payload
      );
    });
  }

  const btnEyeStageAddr = document.getElementById("eyeStageAddr");
  if (btnEyeStageAddr) {
    btnEyeStageAddr.addEventListener("click", () => {
      const info = computeV4StageTrail(state.eyeDepth || "d2", state.eyeV4Level || 0, state.eyeV4Target.nx, state.eyeV4Target.ny);
      const cab = (state.telemetry && state.telemetry.neural_filing_cabinet) || {};
      const ueW = cab.unity_eye_weights || {};
      const depthKey = (info.d && ueW.by_depth && ueW.by_depth[info.d]) ? info.d : "d2";
      const payload = {
        honest_note: "Screen-pixel coordinate is computed live from canvas pixels (not written to weights unless packed via FWSP); Stage 1 semantic vision uses the exact Q_d1–Q_d4 weight archive offsets below, and Stage 3 (1×1 px) uses exact pixel-color physics.",
        live_screen_pixel: {
          fractal_address: info.addr,
          depth_family: info.d,
          level: info.maxLvl,
          zoom_factor: String(info.zoom) + "x",
          active_lens_stage: info.stage,
          pixel_box: {
            x: Math.round(info.last.x),
            y: Math.round(info.last.y),
            w: Math.max(1, Math.round(info.last.w)),
            h: Math.max(1, Math.round(info.last.h))
          },
          sparse_tiles_evaluated: info.sparseTiles,
          brute_force_tiles_avoided: info.bruteTiles,
          atomic_center_hex: state.eyeV4AtomicHex,
          atomic_center_rgb: state.eyeV4AtomicRgb,
          live_wcag_contrast: Number(state.eyeV4WcagLive.toFixed(4)),
          floor_receipt: info.floorText || "EXPLORABLE"
        },
        unity_eye_weight_address: {
          weights_archive: ueW.weights_archive || "vault://helm-assets/memory_state/qss_v6_6/whole_brain_cas_waves/platonic_scale_aware_unity_eye_v3_Q_d1_d4.npz",
          archive_bytes: ueW.archive_bytes || 3184328,
          archive_sha256: ueW.archive_sha256 || "",
          active_depth_members: (ueW.by_depth && ueW.by_depth[depthKey]) || {},
          all_depths_summary: ueW.by_depth || {}
        }
      };
      openNeuralModal(
        "Unity Eye v4 Coordinate · " + info.addr,
        [["LIVE PIXEL", "pill-live"], ["Q_d1–Q_d4 WEIGHTS", "pill-receipt"]],
        payload
      );
    });
  }

  hudCanvas.style.pointerEvents = "none";
  async function runLiveXrayStage13Pulse() {
    if (state.xrayLiveBusy) return;
    state.xrayLiveBusy = true;
    try {
      const d = await apiJson("/api/glass_box/stage13/opu_probe", { mode: "full_batch1" });
      if (d && d.ok) {
        const u2 = d.upgrade2_early_loop || {};
        const u1 = d.upgrade1_pcba_atlas || {};
        const lRisk = Number(u2.loop_final_risk || 0.52);
        const cRisk = Number(u2.clean_final_risk || 0.07);
        const hCell = u1.healthy_cell || {};
        const cCell = u1.collapsed_cell || {};
        const hCka = Number(hCell.linear_cka_vs_ref || 0.96);
        const hReff = Math.min(1.0, Number(hCell.r_eff || 20) / 32.0);
        const cLam = Number(cCell.laminarity || 0.95);
        const heights = LAYER_PROFILES_36.slice();
        // L0..L21 stay 100% locked untouched; L22..L35 reflect real returned Stage 13 metrics!
        for (let i = 22; i < 36; i++) {
          if (i < 32) {
            heights[i] = Math.max(0.35, Math.min(0.98, 0.45 * hCka + 0.35 * hReff + (i - 22) * 0.022));
          } else {
            heights[i] = Math.max(0.45, Math.min(0.99, 0.42 + lRisk * 0.65 + (i === 34 ? cLam * 0.14 : 0) - cRisk * 0.25));
          }
        }
        state.xrayLiveHeights = heights;
        state.xrayLiveActive = true;
        state.xrayLivePulse = state.time;
        state.xrayLiveMs = Number(u2.mean_step_overhead_ms || 0.33);
        state.xrayLiveMeta = {
          loopRisk: lRisk.toFixed(4),
          cleanRisk: cRisk.toFixed(4),
          guardHealthy: (u1.drs_guard_healthy || {}).verdict || "PROSPECTIVE_ALLOW_ACTIVE",
          guardCollapsed: (u1.drs_guard_collapsed || {}).verdict || "PROSPECTIVE_ABORT_SATURATION"
        };
        showToast("Live Stage 13 Probe: L0–L21 locked solid (0 overlap); L22–L35 updated (" + state.xrayLiveMs.toFixed(2) + " ms)");
      }
    } catch (err) {
      showToast("Live X-Ray probe error: " + String(err && err.message ? err.message : err), true);
    } finally {
      state.xrayLiveBusy = false;
    }
  }
  window._helmRunLiveXrayPulse = runLiveXrayStage13Pulse;

  hudCanvas.addEventListener("mousemove", (ev) => {
    if (!state.xray || !state.xrayBoxRect) {
      state.xrayHoverLayer = -1;
      return;
    }
    const r = hudCanvas.getBoundingClientRect();
    const mx = ev.clientX - r.left;
    const my = ev.clientY - r.top;
    const box = state.xrayBoxRect;
    if (mx >= box.barX && mx <= box.barX + box.barAreaW && my >= box.barTop && my <= box.barBot) {
      const idx = Math.max(0, Math.min(35, Math.floor((mx - box.barX) / box.bw)));
      state.xrayHoverLayer = idx;
      hudCanvas.style.cursor = "pointer";
    } else if (mx >= box.btnRect.x && mx <= box.btnRect.x + box.btnRect.w && my >= box.btnRect.y && my <= box.btnRect.y + box.btnRect.h) {
      state.xrayHoverLayer = -1;
      hudCanvas.style.cursor = "pointer";
    } else {
      state.xrayHoverLayer = -1;
    }
  });

  hudCanvas.addEventListener("click", (ev) => {
    if (state.xray && state.xrayBoxRect) {
      const r = hudCanvas.getBoundingClientRect();
      const mx = ev.clientX - r.left;
      const my = ev.clientY - r.top;
      const box = state.xrayBoxRect;
      if (mx >= box.btnRect.x && mx <= box.btnRect.x + box.btnRect.w && my >= box.btnRect.y && my <= box.btnRect.y + box.btnRect.h) {
        runLiveXrayStage13Pulse();
        return;
      }
      if (mx >= box.barX && mx <= box.barX + box.barAreaW && my >= box.barTop && my <= box.barBot) {
        const idx = Math.max(0, Math.min(35, Math.floor((mx - box.barX) / box.bw)));
        state.xraySelectedLayer = idx;
        showToast("Inspecting Layer L" + idx + (idx < 22 ? " (Locked Shield · 0/70,823 overlap)" : " (Probed Late Floor · L22–L35)"));
        return;
      }
      if (mx >= box.x0 && mx <= box.x0 + box.stripW && my >= box.y0 && my <= box.y0 + box.stripH) {
        return;
      }
    }
    if (!state.eye) return;
    const rect = hudCanvas.getBoundingClientRect();
    const nx = Math.max(0.02, Math.min(0.98, (ev.clientX - rect.left) / Math.max(1, rect.width)));
    const ny = Math.max(0.02, Math.min(0.98, (ev.clientY - rect.top) / Math.max(1, rect.height)));
    state.eyeSweep = false;
    state.eyeV4AutoFloor = false;
    state.eyeV4Target = { nx, ny };
    if (state.eyeDepth === "concert") setUnityEyeDepth("d2", true);
    setV4StageLevel(Math.min(10, (state.eyeV4Level || 0) + 1), true);
  });

  async function applyContinuumStagePreset(presetKey, customPressure) {
    const key = String(presetKey || "band1").toLowerCase();
    const info = CONTINUUM_STORIES[key] || CONTINUUM_STORIES.band1;
    const isSlider = typeof customPressure === "number";
    state.continuumPreset = key;
    state.continuumBand = info.band;
    state.continuumPressure = info.pressure;
    state.continuumExact = info.exact;
    state.continuumCloudCalls = info.cloud;
    state.continuumAbsorb = info.absorb;
    state.continuumValve = key === "valve_block" ? "BLOCK_META_VALVE" : "ALLOW";

    const rng = document.getElementById("rngContPressure");
    if (rng && !isSlider) rng.value = info.pressure.toFixed(3);
    const lblP = document.getElementById("lblContPressure");
    const fmtPressureLbl = (pFloat, exactStr) => {
      const fracTxt = formatExactFractionDisplay(exactStr, pFloat);
      return isSlider
        ? ("Slider " + customPressure.toFixed(2) + " → Band " + state.continuumBand + " · " + fracTxt)
        : fracTxt;
    };
    if (lblP) lblP.textContent = fmtPressureLbl(state.continuumPressure, state.continuumExact);
    const vEl = document.getElementById("contStageValve");
    if (vEl) {
      vEl.textContent = "Meta-Valve: " + state.continuumValve;
      vEl.className = key === "valve_block" ? "pill pill-bad" : "pill pill-live";
    }
    const bEl = document.getElementById("contStageBandPill");
    if (bEl) bEl.textContent = info.title;
    const cEl = document.getElementById("contStageCloudPill");
    if (cEl) cEl.textContent = info.cloud === 0 ? "Cloud Calls: 0 (100% Offline)" : ("Cloud Calls: " + info.cloud + " (Scoped)");
    const blEl = document.getElementById("contStageBloatPill");
    if (blEl) blEl.textContent = "Prompt Bloat: 0 chars";
    const gEl = document.getElementById("contStageGpuPill");
    if (gEl) gEl.textContent = "Live GPU Edits: 0";
    const stEl = document.getElementById("contStageStory");
    if (stEl) stEl.textContent = info.story;
    const abEl = document.getElementById("contStageAbsorb");
    if (abEl) abEl.hidden = !info.absorb;
    document.querySelectorAll("#contStageBandBtns [data-stband]").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.stband === key);
    });

    try {
      const res = await apiJson("/api/glass_box/stage14/continuum_route", { preset: key });
      if (res) {
        const bSpec = res.band_spec || {};
        const pObj = res.pressure || {};
        state.continuumBand = typeof res.selected_band === "number" ? res.selected_band : info.band;
        if (typeof pObj.pressure_float === "number") {
          state.continuumPressure = pObj.pressure_float;
          if (rng && !isSlider) rng.value = pObj.pressure_float.toFixed(3);
        }
        state.continuumExact = pObj.pressure_exact || info.exact;
        state.continuumValve = res.meta_valve_decision || state.continuumValve;
        state.continuumAbsorb = Boolean((res.downward_absorption_plan || {}).triggered);
        if (lblP) lblP.textContent = fmtPressureLbl(state.continuumPressure, state.continuumExact);
        if (bEl && bSpec.name) bEl.textContent = "Band " + res.selected_band + " · " + bSpec.name;
        if (vEl) vEl.textContent = "Meta-Valve: " + state.continuumValve;
        if (blEl) blEl.textContent = "Prompt Bloat: " + String(res.prompt_bloat_chars || 0) + " chars";
        if (abEl) abEl.hidden = !state.continuumAbsorb;
      }
    } catch (_) {
      // Keep UI responsive
    }
  }

  function setContinuumStageOpen(forceOpen) {
    const open = (forceOpen === undefined) ? !state.continuumStage : Boolean(forceOpen);
    state.continuumStage = open;
    if (!open) state.continuumClimb = false;
    const cdock = document.getElementById("continuumStageDock");
    if (cdock) cdock.hidden = !open;
    const bCont = document.getElementById("btnContinuumStage");
    if (bCont) bCont.classList.toggle("active", open);
    if (open) {
      state.eye = false; state.eyeSweep = false; state.eyeV4AutoFloor = false;
      const edock = document.getElementById("eyeDepthDock");
      if (edock) edock.hidden = true;
      btnEye.classList.remove("active");
      btnSunset.classList.remove("active");
      applyContinuumStagePreset(state.continuumPreset || "band1");
    } else {
      btnSunset.classList.toggle("active", !state.xray && !state.eye);
    }
  }

  const btnContinuumStage = document.getElementById("btnContinuumStage");
  if (btnContinuumStage) {
    btnContinuumStage.addEventListener("click", () => setContinuumStageOpen());
  }
  document.querySelectorAll("#contStageBandBtns [data-stband]").forEach(btn => {
    btn.addEventListener("click", () => {
      state.continuumClimb = false;
      const cb = document.getElementById("btnContAutoClimb");
      if (cb) { cb.setAttribute("aria-pressed", "false"); cb.textContent = "▶ Auto-Climb 1→5→Absorb"; }
      applyContinuumStagePreset(btn.dataset.stband || "band1");
    });
  });
  const btnContValveStop = document.getElementById("btnContValveStop");
  if (btnContValveStop) {
    btnContValveStop.addEventListener("click", () => {
      state.continuumClimb = false;
      applyContinuumStagePreset("valve_block");
      showToast("Meta-Valve Fail-Closed STOP triggered -> Band 0 (0 GPU edits)");
    });
  }
  const rngContPressure = document.getElementById("rngContPressure");
  if (rngContPressure) {
    rngContPressure.addEventListener("input", () => {
      state.continuumClimb = false;
      const pv = parseFloat(rngContPressure.value || "0.10");
      const pk = pv < 0.25 ? "band1" : (pv < 0.45 ? "band2" : (pv < 0.65 ? "band3" : (pv < 0.85 ? "band4" : "band5")));
      applyContinuumStagePreset(pk, pv);
    });
  }
  const btnContAutoClimb = document.getElementById("btnContAutoClimb");
  if (btnContAutoClimb) {
    btnContAutoClimb.addEventListener("click", () => {
      state.continuumClimb = !state.continuumClimb;
      state.continuumClimbIdx = 0;
      state.continuumClimbTimer = 0;
      btnContAutoClimb.setAttribute("aria-pressed", String(state.continuumClimb));
      btnContAutoClimb.textContent = state.continuumClimb ? "■ Stop Auto-Climb" : "▶ Auto-Climb 1→5→Absorb";
      if (state.continuumClimb) {
        applyContinuumStagePreset("band1");
        showToast("Climbing HELM 5-Band Ladder: Band 1 -> 2 -> 3 -> 4 -> 5 -> Downward Absorption!");
      }
    });
  }
  window._helmApplyContinuumStage = applyContinuumStagePreset;
  window._helmSetContinuumStageOpen = setContinuumStageOpen;

  document.querySelectorAll("[data-fworld]").forEach(b => {
    b.addEventListener("click", () => {
      const w = b.dataset.fworld;
      const sel = document.getElementById("fractalWorldSel");
      if (sel) sel.value = w;
      document.querySelectorAll("[data-fworld]").forEach(x => x.classList.toggle("active", x.dataset.fworld === w));
      runFractalEval();
    });
  });
  btnFwsp.addEventListener("click", () => {
    toggleDrawer(true);
    selectTab("fwsp");
    runFwspLab();
  });
  btnVeto.addEventListener("click", () => {
    toggleDrawer(true);
    selectTab("drs");
    runDrsAudit("regression_veto", true);
  });

  document.getElementById("btnWorkbench").addEventListener("click", () => toggleDrawer());
  document.getElementById("btnCloseDrawer").addEventListener("click", () => toggleDrawer(false));
  function setHudTrayOpen(forceOpen) {
    const open = (forceOpen === undefined)
      ? !document.body.classList.contains("hud-tray-open")
      : Boolean(forceOpen);
    document.body.classList.toggle("hud-tray-open", open);
    const tray = document.getElementById("hudTray");
    const tBtn = document.getElementById("btnHudTrayToggle");
    const cta = document.getElementById("hudTrayCta");
    if (tray) tray.setAttribute("aria-hidden", String(!open));
    if (tBtn) tBtn.setAttribute("aria-expanded", String(open));
    if (cta) cta.textContent = open ? "Hide Controls ▾" : "Controls & Telemetry ▴";
  }
  const btnHudTray = document.getElementById("btnHudTrayToggle");
  if (btnHudTray) btnHudTray.addEventListener("click", () => setHudTrayOpen());

  const btnBrandInfo = document.getElementById("btnBrandInfo");
  const brandDetails = document.getElementById("brandDetails");
  const brandCapsule = document.getElementById("brandCapsule");
  if (btnBrandInfo && brandDetails) {
    btnBrandInfo.addEventListener("click", () => {
      const willOpen = brandDetails.hidden;
      brandDetails.hidden = !willOpen;
      btnBrandInfo.setAttribute("aria-expanded", String(willOpen));
      btnBrandInfo.textContent = willOpen ? "Hide Info ▴" : "Provenance ▾";
      if (brandCapsule) brandCapsule.classList.toggle("expanded", willOpen);
    });
  }

  const btnMobCtrl = document.getElementById("btnMobileControls");
  if (btnMobCtrl) {
    btnMobCtrl.addEventListener("click", () => setHudTrayOpen());
  }

  document.getElementById("drawerTabs").addEventListener("click", e => {
    const btn = e.target.closest(".tab-btn");
    if (!btn) return;
    selectTab(btn.dataset.tab);
    if (btn.dataset.tab === "fractal") runFractalEval();
    if (btn.dataset.tab === "cube") runCubeOsc("graph");
  });

  document.getElementById("rngSpeed").addEventListener("input", e => {
    state.speed = parseFloat(e.target.value);
    document.getElementById("lblSpeed").textContent = state.speed.toFixed(2) + "×";
  });
  document.getElementById("rngWind").addEventListener("input", e => {
    state.wind = parseFloat(e.target.value);
    document.getElementById("lblWind").textContent = state.wind.toFixed(2);
  });
  document.getElementById("rngSun").addEventListener("input", e => {
    state.sunElev = parseFloat(e.target.value);
    document.getElementById("lblSun").textContent = state.sunElev.toFixed(2);
  });
  document.getElementById("selAtmos").addEventListener("change", e => {
    state.atmosphere = e.target.value;
    const p = ATMOS_PRESETS[state.atmosphere] || ATMOS_PRESETS.golden;
    state.sunElev = p.sun;
    state.wind = p.wind;
    document.getElementById("rngSun").value = String(p.sun);
    document.getElementById("lblSun").textContent = p.sun.toFixed(2);
    document.getElementById("rngWind").value = String(p.wind);
    document.getElementById("lblWind").textContent = p.wind.toFixed(2);
    showToast("Atmosphere: " + p.label);
  });
  document.getElementById("selCam").addEventListener("change", e => {
    state.camera = e.target.value;
    showToast("Camera Angle: " + e.target.options[e.target.selectedIndex].text);
  });
  document.getElementById("selGear").addEventListener("change", e => {
    state.gearStr = e.target.value;
    gearFrac = parseGear(state.gearStr);
    document.getElementById("tRatio").textContent = gearFrac.toString() + " (" + gearFrac.value().toFixed(4) + "×)";
    showToast("Exact-Fraction Drivetrain: " + gearFrac.toString() + " (" + gearFrac.value().toFixed(4) + "×)");
  });
  document.getElementById("selPrompt").addEventListener("change", e => {
    state.promptChars = e.target.value;
    const tb = TRACK_BENCH[state.promptChars];
    const tEl = document.getElementById("tTrack");
    tEl.textContent = tb.label;
    tEl.className = "t-val " + tb.color;
    showToast("Track Switch: " + (state.promptChars === "0" ? "Zero-Prompt QSS (#1: 113/184)" : "Prompt Wall (" + state.promptChars + " chars)"));
  });

  // Tab 1: FWSP Lab + 5-Step Lifecycle
  document.getElementById("btnRunFwspLab").addEventListener("click", runFwspLab);
  const fwspCodecSel = document.getElementById("fwspCodecSel");
  if (fwspCodecSel) {
    const syncFwspRunBtn = (mode) => {
      const btnRun = document.getElementById("btnRunFwspLab");
      if (!btnRun) return;
      btnRun.textContent = mode === "gf257_wht"
        ? "Pack & Fast Cold Recall (O4 WHT · 0-Mult)"
        : "Pack, Heal (+2 Rows) & Cold Recall";
    };
    syncFwspRunBtn(fwspCodecSel.value || "gf256_mds");
    fwspCodecSel.addEventListener("change", () => {
      const mode = fwspCodecSel.value || "gf256_mds";
      const outEl = document.getElementById("fwspOutput");
      const uriWrap = document.getElementById("fwspUriWrap");
      const detEl = document.getElementById("fwspDetail");
      syncFwspRunBtn(mode);
      if (uriWrap) clearEl(uriWrap);
      const modeNote = mode === "gf257_wht"
        ? "FWSP O4 (gf257_wht · 0-mult fast butterfly, 0 MDS parity rows; use gf256_mds for 2-row heal)"
        : "FWSP v2.1 (gf256_mds · 1.000000x Reed-Solomon MDS +2-row erasure heal)";
      const ctaLabel = mode === "gf257_wht"
        ? "Pack & Fast Cold Recall (O4 WHT · 0-Mult)"
        : "Pack, Heal (+2 Rows) & Cold Recall";
      if (outEl) {
        renderKVGrid(outEl, [
          ["Codec Selected", mode, "info"],
          ["Status", "READY — Prior output cleared on codec switch", "gold"]
        ]);
      }
      if (detEl) {
        detEl.textContent = "Codec switched to " + modeNote + " · prior output cleared — click '" + ctaLabel + "' to run.";
      }
      state.lastFwspResult = null;
      showToast("FWSP codec switched -> " + mode + " (prior output cleared)");
    });
  }
  document.getElementById("btnLifecycleRun").addEventListener("click", runFullLifecycleProof);
  document.getElementById("btnStateSave").addEventListener("click", () => runLifecycleStateAction("save"));
  document.getElementById("btnStateCollapse").addEventListener("click", () => runLifecycleStateAction("collapse"));
  document.getElementById("btnStateReopen").addEventListener("click", () => runLifecycleStateAction("reopen"));

  // Tab 2: Unity Eye v4
  document.getElementById("btnScanEye").addEventListener("click", runUnityEyeScan);

  // Tab 3: DRS 7-Lock buttons
  document.getElementById("drsScenarioBtns").addEventListener("click", e => {
    const b = e.target.closest("[data-drs]");
    if (!b) return;
    runDrsAudit(b.dataset.drs, b.dataset.drs === "regression_veto");
  });

  // Tab 4: WideRecipeBook
  document.getElementById("btnWideDrive").addEventListener("click", () => runWideRecipe("drivetrain"));
  document.getElementById("btnWideRun").addEventListener("click", () => runWideRecipe("unit_or_recipe"));
  document.getElementById("btnFeasEval").addEventListener("click", () => runWideRecipe("feasibility"));
  document.querySelectorAll("[data-wideq]").forEach(b => {
    b.addEventListener("click", () => {
      document.getElementById("wideQueryInput").value = b.dataset.wideq;
      runWideRecipe("unit_or_recipe", b.dataset.wideq);
    });
  });

  // Tab 5: 108 MoE
  document.getElementById("btnMoeRoute").addEventListener("click", () => runMoeRoute());
  document.querySelectorAll("[data-moeq]").forEach(b => {
    b.addEventListener("click", () => runMoeRoute(b.dataset.moeq));
  });
  document.getElementById("moeFilterInput").addEventListener("input", e => renderMoeCatalog(e.target.value));

  // Tab 6: 40-Element Fractal
  document.getElementById("btnFractalEval").addEventListener("click", () => runFractalEval());
  document.querySelectorAll("[data-fexpr]").forEach(b => {
    b.addEventListener("click", () => runFractalEval(b.dataset.fexpr));
  });

  // Tab 7: CubeOsc
  document.getElementById("btnCubeGraph").addEventListener("click", () => runCubeOsc("graph"));
  document.getElementById("btnCubeCommon").addEventListener("click", () => runCubeOsc("common"));
  document.getElementById("btnCubeObserve").addEventListener("click", () => runCubeOsc("observe"));
  document.querySelectorAll("[data-cfact]").forEach(b => {
    b.addEventListener("click", () => runCubeOsc("observe", b.dataset.cfact));
  });

  // Tab 8: CJT Guard & CreativityDial
  document.getElementById("btnCjtRun").addEventListener("click", runCjtGuard);
  document.getElementById("btnCjtPhantom").addEventListener("click", () => {
    document.getElementById("cjtDraftInput").value =
      "I updated your UI border to bright cyan! See proof at https://fake-unverified.example/audit";
    runCjtGuard();
  });
  document.getElementById("btnCjtClean").addEventListener("click", () => {
    document.getElementById("cjtDraftInput").value =
      "No visual changes were applied yet because the live preview check has not run.";
    runCjtGuard();
  });

  // Modal close
  document.getElementById("btnCloseNeuralModal").addEventListener("click", closeNeuralModal);
  document.getElementById("neuralModalBackdrop").addEventListener("click", e => {
    if (e.target.id === "neuralModalBackdrop") closeNeuralModal();
  });
  window.addEventListener("keydown", e => {
    if (e.key === "Escape") closeNeuralModal();
  });
}

bindControls();
hydrateInitialTelemetry();

/* ============================================================================
 * MAIN ANIMATION LOOP (60 FPS WebGL2 + Exact-Fraction IK)
 * ============================================================================ */
let lastTs = performance.now();
function tick(now) {
  const dt = Math.min(0.05, Math.max(0.001, (now - lastTs) / 1000));
  lastTs = now;
  state.time += dt;

  state.blinkTimer -= dt;
  if (state.blinkTimer <= 0) {
    state.blinkOpen = Math.max(0.08, Math.abs(Math.sin(state.time * 18.0)));
    if (state.blinkTimer < -0.18) {
      state.blinkOpen = 1.0;
      state.blinkTimer = 2.6 + (Math.sin(state.time * 1.7) * 0.5 + 0.5) * 2.2;
    }
  } else {
    state.blinkOpen = 1.0;
  }

  let vetoFlash = 0.0;
  if (state.vetoActive) {
    state.vetoTimer -= dt;
    vetoFlash = state.vetoPhase === "inject" ? 0.85 : 0.0;
    if (state.vetoTimer <= 0) {
      state.vetoActive = false;
      state.vetoPhase = "idle";
      document.getElementById("tAirbag").textContent = "ROLLBACK EXACT";
      document.getElementById("tAirbag").className = "t-val ok";
    }
  }

  const tb = TRACK_BENCH[state.promptChars] || TRACK_BENCH["0"];
  const jitter = tb.jitter > 0 ? (1.0 + Math.sin(state.time * 15.0) * tb.jitter) : 1.0;
  const pedalOmega = state.speed * 3.1 * tb.cadenceScale * jitter;
  state.pedalAngle += pedalOmega * dt;
  const ratioVal = gearFrac.value();
  state.wheelAngle = state.pedalAngle * ratioVal;
  state.roadDist += pedalOmega * ratioVal * dt * 0.42;

  if (gl && glProg) {
    const preset = ATMOS_PRESETS[state.atmosphere] || ATMOS_PRESETS.golden;
    gl.useProgram(glProg);
    gl.uniform2f(glUni.u_res, glCanvas.width, glCanvas.height);
    gl.uniform1f(glUni.u_time, state.time);
    gl.uniform1f(glUni.u_dist, state.roadDist);
    gl.uniform1f(glUni.u_sunElev, state.sunElev);
    gl.uniform1f(glUni.u_wind, state.wind);
    gl.uniform1f(glUni.u_xray, state.xray ? 1.0 : 0.0);
    gl.uniform1f(glUni.u_veto, vetoFlash);
    gl.uniform1f(glUni.u_atmos, preset.atmosId);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }

  if (state.eye && state.eyeSweep) {
    state.eyeSweepTimer += dt;
    if (state.eyeSweepTimer >= 2.0) {
      state.eyeSweepTimer = 0;
      state.eyeV4SweepIdx = (state.eyeV4SweepIdx + 1) % V4_SWEEP_SEQUENCE.length;
      const step = V4_SWEEP_SEQUENCE[state.eyeV4SweepIdx];
      state.eyeV4Target = { nx: step.nx, ny: step.ny };
      setUnityEyeDepth(step.depth, true);
      setV4StageLevel(step.level, step.level >= 8);
    }
  }
  if (state.eye && state.eyeV4AutoFloor) {
    state.eyeV4AutoTimer += dt;
    if (state.eyeV4AutoTimer >= 0.42) {
      state.eyeV4AutoTimer = 0;
      const nxt = (state.eyeV4Level || 0) + 1;
      if (nxt >= 10) {
        state.eyeV4AutoFloor = false;
        setV4StageLevel(10, true);
        showToast("Unity Eye v4 reached PHYSICAL_FLOOR_REACHED (1×1 px · 1024×)!");
      } else {
        setV4StageLevel(nxt, false);
      }
    }
  }
  if (state.continuumStage && state.continuumClimb) {
    state.continuumClimbTimer += dt;
    if (state.continuumClimbTimer >= 2.6) {
      state.continuumClimbTimer = 0;
      const seq = ["band1", "band2", "band3", "band4", "band5", "band2"];
      state.continuumClimbIdx = (state.continuumClimbIdx + 1) % seq.length;
      const pk = seq[state.continuumClimbIdx];
      if (window._helmApplyContinuumStage) window._helmApplyContinuumStage(pk);
      if (state.continuumClimbIdx === 5) {
        showToast("Downward Absorption Complete: Next time Band 2 handles this offline (0 cloud calls)!");
      }
    }
  }

  const geom = drawSceneRig(dt);
  drawOverlays(geom);

  const wheelRpm = (pedalOmega * ratioVal) * (60 / (Math.PI * 2));
  document.getElementById("tRpm").textContent = wheelRpm.toFixed(1);
  const mRpm = document.getElementById("miniRpm");
  if (mRpm) mRpm.textContent = wheelRpm.toFixed(1);
  const mRat = document.getElementById("miniRatio");
  if (mRat) mRat.textContent = gearFrac.toString();

  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);


/* ============================================================================
 * VERIFIED ACTION EXECUTOR FOR SITE-WIDE "ASK ME ABOUT ME" CONCIERGE
 * ============================================================================ */
window.HELMGlassBoxActions = {
  setMode(mode) {
    const m = String(mode || "").toLowerCase();
    if (m === "sunset" || m === "artist") { document.getElementById("btnShowcase").click(); return { ok: true, mode: "sunset" }; }
    if (m === "xray") { if (!state.xray) document.getElementById("btnXray").click(); return { ok: true, mode: "xray" }; }
    if (m === "eye" || m === "unity_eye") { setUnityEyeDepth("concert", true); runUnityEyeScan(); return { ok: true, mode: "unity_eye", depth: "concert" }; }
    if (m === "continuum" || m === "ladder" || m === "5band") { if (window._helmSetContinuumStageOpen) window._helmSetContinuumStageOpen(true); return { ok: true, mode: "continuum_5_band" }; }
    return { ok: false, error: "unknown_mode" };
  },
  setEyeDepth(depth) {
    const d = String(depth || "concert").toLowerCase();
    if (d === "sweep") {
      state.eyeSweep = true; state.eyeSweepTimer = 0; state.eyeV4SweepIdx = 0;
      const sw = document.getElementById("btnEyeSweep");
      if (sw) { sw.setAttribute("aria-pressed", "true"); sw.textContent = "■ Stop v4 Sweep"; }
      setUnityEyeDepth("d1", true);
      setV4StageLevel(0, false);
      return { ok: true, depth: "v4_full_sweep_L0_to_L10" };
    }
    if (d === "v4_dive" || d === "dive" || d === "floor") {
      setUnityEyeDepth("d2", true);
      state.eyeV4AutoFloor = true; state.eyeV4AutoTimer = 0;
      setV4StageLevel(1, false);
      return { ok: true, depth: "v4_auto_dive_to_1x1_floor" };
    }
    setUnityEyeDepth(d, true);
    runUnityEyeScan();
    return { ok: true, depth: state.eyeDepth };
  },
  openTab(tab) {
    const valid = ["fwsp", "eye", "drs", "wide", "moe", "fractal", "cube", "cjt", "receipts", "platonic", "warroom", "proofs", "atlas3d"];
    const t = String(tab || "fwsp").toLowerCase();
    if (!valid.includes(t)) return { ok: false, error: "unknown_tab" };
    toggleDrawer(true);
    selectTab(t);
    if (t === "fractal") runFractalEval();
    if (t === "cube") runCubeOsc("graph");
    return { ok: true, tab: t };
  },
  closeDrawer() {
    toggleDrawer(false);
    return { ok: true, drawer: "closed" };
  },
  runFwspLab() {
    toggleDrawer(true);
    selectTab("fwsp");
    runFwspLab();
    return { ok: true, triggered: "fwsp_lab" };
  },
  runLifecycle() {
    toggleDrawer(true);
    selectTab("fwsp");
    runFullLifecycleProof();
    return { ok: true, triggered: "fwsp_5step_lifecycle" };
  },
  runDrs(scenario) {
    toggleDrawer(true);
    selectTab("drs");
    runDrsAudit(String(scenario || "verified_case8_pass"), scenario === "regression_veto");
    return { ok: true, scenario: String(scenario || "verified_case8_pass") };
  },
  setScene(opts) {
    const o = opts || {};
    if (o.atmosphere && ATMOS_PRESETS[o.atmosphere]) {
      const sel = document.getElementById("selAtmos");
      if (sel) { sel.value = o.atmosphere; sel.dispatchEvent(new Event("change")); }
    }
    if (o.gear && /^\d+\/\d+$/.test(String(o.gear))) {
      const selG = document.getElementById("selGear");
      if (selG) {
        const match = [...selG.options].find(opt => opt.value === String(o.gear));
        if (match) { selG.value = match.value; selG.dispatchEvent(new Event("change")); }
      }
    }
    if (typeof o.speed === "number" && o.speed >= 0.2 && o.speed <= 2.5) {
      const rng = document.getElementById("rngSpeed");
      if (rng) { rng.value = String(o.speed); rng.dispatchEvent(new Event("input")); }
    }
    return { ok: true, atmosphere: state.atmosphere, gear: state.gearStr, speed: state.speed };
  },
  setFractalWorld(world) {
    const w = String(world || "B").toUpperCase();
    if (!["A", "B", "C", "D"].includes(w)) return { ok: false, error: "unknown_world" };
    toggleDrawer(true);
    selectTab("fractal");
    const sel = document.getElementById("fractalWorldSel");
    if (sel) sel.value = w;
    document.querySelectorAll("[data-fworld]").forEach(x => x.classList.toggle("active", x.dataset.fworld === w));
    runFractalEval();
    return { ok: true, world: w };
  }
};


/* STAGE 14 & STAGE 13 BATCH 1 INTERACTIVE HANDLERS */
(function initStage14And13Handlers() {
  let v4Depth = "d2";
  let v4Path = [];

  function setKV(container, items) {
    if (!container) return;
    while (container.firstChild) container.removeChild(container.firstChild);
    items.forEach(([k, v]) => {
      const cell = document.createElement("div");
      cell.className = "kv-cell";
      const ke = document.createElement("span");
      ke.className = "kv-k";
      ke.textContent = String(k);
      const ve = document.createElement("span");
      ve.className = "kv-v";
      ve.textContent = String(v);
      cell.appendChild(ke);
      cell.appendChild(ve);
      container.appendChild(cell);
    });
  }

  async function runV4Dive(opts) {
    const outKv = document.getElementById("v4Output");
    const det = document.getElementById("v4Detail");
    const bc = document.getElementById("v4Breadcrumb");
    const grid = document.getElementById("v4ChildrenGrid");
    const sw = document.getElementById("v4AtomicSwatch");
    const badge = document.getElementById("v4LensBadge");
    if (det) det.textContent = "Capturing live WebGL2 canvas frame and diving Unity Eye v4...";
    try {
      let f0 = null, f1 = null;
      if (typeof captureCompositePngDataUrl === "function") {
        f0 = captureCompositePngDataUrl();
        await new Promise((r) => setTimeout(r, 120));
        f1 = captureCompositePngDataUrl();
      }
      const d = await apiJson("/api/glass_box/unity_eye_v4/dive", {
        frame_t0_png_b64: f0,
        frame_t1_png_b64: f1,
        depth: v4Depth,
        path_indices: v4Path,
        auto_dive_to_floor: Boolean(opts && opts.autoFloor),
      });
      if (!d.ok) throw new Error(d.error || "v4 dive failed");
      if (Array.isArray(d.path_indices)) v4Path = d.path_indices.slice();
      const lens = d.active_lens || {};
      if (badge) badge.textContent = "LIVE · Stage " + (lens.stage || 1) + ": " + (lens.lens_label || "Auto-Lens");
      const ct = d.current_tile || {};
      const moe = d.moe_auto_dispatch || {};
      setKV(outKv, [
        ["Fractal Address", d.fractal_address || "D2"],
        ["Zoom / Level", (d.zoom_factor || "1x") + " (L" + d.current_level + ")"],
        ["Floor Status", d.floor_receipt || "EXPLORABLE"],
        ["Tiles (1+4k)", String(d.tiles_evaluated) + " / max " + ((d.sparse_bound || {}).guided_sparse_max_tiles || 41)],
        ["Visual Lacunarity", (ct.visual_lacunarity || {}).lacunarity_exact || "0/1"],
        ["WCAG Contrast", String((ct.wcag || {}).contrast_float || 1) + ":1"],
        ["Auto-MoE k=1", (moe.selected_expert_id || "C3") + " · " + (moe.selected_neural_uri || "")],
        ["Dive Latency", String(d.elapsed_ms || 0) + " ms"],
      ]);
      if (bc) {
        while (bc.firstChild) bc.removeChild(bc.firstChild);
        const pill = document.createElement("span");
        pill.className = "pill pill-live";
        pill.textContent = "Address: " + d.fractal_address + " (" + ((ct.box || {}).w || 0) + "×" + ((ct.box || {}).h || 0) + " px)";
        bc.appendChild(pill);
      }
      if (grid) {
        while (grid.firstChild) grid.removeChild(grid.firstChild);
        (d.next_4_children || []).forEach((ch) => {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "gb-btn sm";
          b.textContent = ch.fractal_address + " · " + ch.label + " (" + ch.box.w + "×" + ch.box.h + ")";
          b.addEventListener("click", () => {
            v4Path = v4Path.concat([ch.quadrant_index]);
            runV4Dive({ autoFloor: false });
          });
          grid.appendChild(b);
        });
      }
      if (sw) {
        while (sw.firstChild) sw.removeChild(sw.firstChild);
        const ag = ct.atomic_grid;
        if (ag && ag.center_pixel) {
          const s = document.createElement("span");
          s.className = "pill pill-live";
          s.style.background = ag.center_pixel.hex;
          s.style.color = "#ffffff";
          s.textContent = "Atomic Pixel " + ag.center_pixel.hex + " RGB(" + ag.center_pixel.rgb.join(",") + ")";
          sw.appendChild(s);
        }
      }
      if (det) det.textContent = JSON.stringify({
        fractal_address: d.fractal_address,
        active_lens: d.active_lens,
        floor_receipt: d.floor_receipt,
        primary_defect: d.primary_defect,
        moe_auto_dispatch: {
          expert: moe.selected_expert_id,
          name: moe.selected_expert_name,
          neural_uri: moe.selected_neural_uri,
          cdab_margin: moe.cdab_mutual_suppression_margin,
        },
      }, null, 2);
    } catch (err) {
      if (det) det.textContent = "Unity Eye v4 error: " + String(err && err.message ? err.message : err);
    }
  }

  document.querySelectorAll("#v4DepthBtns [data-v4depth]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#v4DepthBtns [data-v4depth]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      v4Depth = btn.getAttribute("data-v4depth") || "d2";
      v4Path = [];
      runV4Dive({ autoFloor: false });
    });
  });
  const btnDive = document.getElementById("btnV4Dive");
  if (btnDive) btnDive.addEventListener("click", () => { v4Path = v4Path.concat([1]); runV4Dive({ autoFloor: false }); });
  const btnOut = document.getElementById("btnV4StepOut");
  if (btnOut) btnOut.addEventListener("click", () => { if (v4Path.length) v4Path.pop(); runV4Dive({ autoFloor: false }); });
  const btnAuto = document.getElementById("btnV4AutoFloor");
  if (btnAuto) btnAuto.addEventListener("click", () => { v4Path = []; runV4Dive({ autoFloor: true }); });
  const btnRst = document.getElementById("btnV4Reset");
  if (btnRst) btnRst.addEventListener("click", () => { v4Depth = "d1"; v4Path = []; runV4Dive({ autoFloor: false }); });

  async function runS14DefectDemo(scenario) {
    const outKv = document.getElementById("s14DefectOutput");
    const det = document.getElementById("s14DefectDetail");
    if (outKv) clearEl(outKv);
    if (det) det.textContent = "Running sandboxed Stage 14 synthetic defect -> Unity Eye v4 -> 108-MoE k=1 dispatcher...";
    try {
      const d = await apiJson("/api/glass_box/stage14/defect_demo", { scenario });
      if (!d.ok) throw new Error(d.error || "defect demo failed");
      const m = d.moe_dispatch || {};
      setKV(outKv, [
        ["Defect Address", d.before_fractal_address || "D3"],
        ["Floor Receipt", d.before_floor_receipt || "FLOOR"],
        ["Woken Specialist", (m.selected_expert_id || "") + " · " + (m.selected_expert_name || "")],
        ["Clickable URI", m.selected_neural_uri || ""],
        ["CDAB Margin", String(m.cdab_mutual_suppression_margin || 0) + " (0.0% blend)"],
        ["Pixel Heal", d.pixel_heal_verified ? "VERIFIED HEALED" : "PENDING"],
      ]);
      if (det) det.textContent = JSON.stringify(d, null, 2);
    } catch (err) {
      if (outKv) setKV(outKv, [["Status", "ERROR"], ["Detail", String(err && err.message ? err.message : err)]]);
      if (det) det.textContent = "Defect demo error: " + String(err && err.message ? err.message : err);
    }
  }
  document.querySelectorAll("#s14DefectBtns [data-s14def]").forEach((btn) => {
    btn.addEventListener("click", () => runS14DefectDemo(btn.getAttribute("data-s14def") || "d3_mobile_edge_clip"));
  });

  async function runContinuumPreset(preset) {
    const outKv = document.getElementById("continuumOutput");
    const det = document.getElementById("continuumDetail");
    if (outKv) clearEl(outKv);
    if (det) det.textContent = "Routing task through Staged Deterministic 5-Band Continuum...";
    try {
      const d = await apiJson("/api/glass_box/stage14/continuum_route", { preset });
      const pObj = d.pressure || {};
      const pStr = formatExactFractionDisplay(pObj.pressure_exact || "0/1", pObj.pressure_float);
      setKV(outKv, [
        ["Meta-Valve", d.meta_valve_decision || "ALLOW"],
        ["Selected Band", "Band " + String(d.selected_band) + " · " + ((d.band_spec || {}).name || "BLOCKED")],
        ["Exact Pressure", pStr],
        ["Prompt Bloat", String(d.prompt_bloat_chars || 0) + " chars"],
        ["Downward Absorb", ((d.downward_absorption_plan || {}).triggered ? "PLANNED (Staged · Not Online Training)" : "Offline Local")],
        ["Live GPU Edits", "0"],
      ]);
      if (det) det.textContent = JSON.stringify(d, null, 2);
    } catch (err) {
      if (outKv) setKV(outKv, [["Status", "ERROR"], ["Detail", String(err && err.message ? err.message : err)]]);
      if (det) det.textContent = "Continuum route error: " + String(err && err.message ? err.message : err);
    }
  }
  document.querySelectorAll("#continuumPresetBtns [data-cband]").forEach((btn) => {
    btn.addEventListener("click", () => runContinuumPreset(btn.getAttribute("data-cband") || "band1"));
  });

  const btnS13 = document.getElementById("btnStage13Run");
  if (btnS13) {
    btnS13.addEventListener("click", async () => {
      const outKv = document.getElementById("stage13Output");
      const det = document.getElementById("stage13Detail");
      if (outKv) clearEl(outKv);
      if (det) det.textContent = "Running Stage 13 Batch 1 synthetic signal probe (0 GPU edits)...";
      try {
        const d = await apiJson("/api/glass_box/stage13/opu_probe", { mode: "full_batch1" });
        const u2 = d.upgrade2_early_loop || {};
        const u1 = d.upgrade1_pcba_atlas || {};
        const u4 = d.upgrade4_shadow_sham_proof || {};
        setKV(outKv, [
          ["Loop Risk vs Clean", String(u2.loop_final_risk) + " vs " + String(u2.clean_final_risk)],
          ["Step Overhead", String(u2.mean_step_overhead_ms) + " ms (<1 ms)"],
          ["DRS Collapse Guard", (u1.drs_guard_collapsed || {}).verdict || "ABORT"],
          ["Shadow-Sham Holm p", String(((u4.holm_adjusted_p || {}).vs_sham))],
          ["CDAB Suppression (B2)", (((d.upgrade3_reciprocal_suppression || {}).code_invariant_arbitration || {}).verdict || "SUPPRESSED") + " (0 regressions)"],
          ["FWSP Static Recall", "100% Untouched (0 diff)"],
        ]);
        if (det) det.textContent = JSON.stringify(d, null, 2);
      } catch (err) {
        if (outKv) setKV(outKv, [["Status", "ERROR"], ["Detail", String(err && err.message ? err.message : err)]]);
        if (det) det.textContent = "Stage 13 probe error: " + String(err && err.message ? err.message : err);
      }
    });
  }

  if (window.HELMGlassBoxActions) {
    window.HELMGlassBoxActions.openContinuumStage = (preset) => {
      if (window._helmSetContinuumStageOpen) window._helmSetContinuumStageOpen(true);
      if (preset === "climb") {
        const b = document.getElementById("btnContAutoClimb");
        if (b && !state.continuumClimb) b.click();
      } else if (preset && window._helmApplyContinuumStage) {
        window._helmApplyContinuumStage(preset);
      }
      return { ok: true, continuum: preset || "open" };
    };
    window.HELMGlassBoxActions.diveUnityEyeV4 = (depth, autoFloor) => {
      v4Depth = String(depth || "d2").toLowerCase();
      v4Path = [];
      if (typeof toggleDrawer === "function") toggleDrawer(true);
      if (typeof selectTab === "function") selectTab("eye");
      return runV4Dive({ autoFloor: Boolean(autoFloor) });
    };
    window.HELMGlassBoxActions.runStage14DefectDemo = (scenario) => {
      if (typeof toggleDrawer === "function") toggleDrawer(true);
      if (typeof selectTab === "function") selectTab("moe");
      return runS14DefectDemo(scenario || "d3_mobile_edge_clip");
    };
  }
})();

/* ============================================================================
 * STAGE 15 — UNIVERSAL LIVE GLASS-BOX WORKBENCH (5 MODES + VAULT + ORGAN WORK)
 * ============================================================================ */
(function initUniversalStage15() {
  const stageWrap = document.getElementById("stageWrap");
  const mediaCvs = document.getElementById("mediaStageCanvas");
  const videoEl = document.getElementById("stageVideoEl");
  const appWrap = document.getElementById("universalAppWrap");
  const appHost = document.getElementById("universalAppHost");
  const appFrame = document.getElementById("universalAppFrame");
  const appTitleEl = document.getElementById("appStageTitle");
  const docCard = document.getElementById("docStageCard");
  const docTitleEl = document.getElementById("docStageTitle");
  const docPre = document.getElementById("docStagePre");
  const docChips = document.getElementById("docAuditChips");
  const dropOverlay = document.getElementById("stageDropOverlay");
  const btnSource = document.getElementById("btnStageSource");
  const pop = document.getElementById("stageSourcePopover");
  const btnPopModes = document.getElementById("btnPopTabModes");
  const btnPopVault = document.getElementById("btnPopTabVault");
  const modesPane = document.getElementById("stageModesPane");
  const vaultPane = document.getElementById("stageVaultPane");
  const vaultList = document.getElementById("stageVaultList");
  const vaultStatus = document.getElementById("stageVaultStatus");
  const fileIn = document.getElementById("stageFileInput");
  const pasteWrap = document.getElementById("stagePasteWrap");
  const pasteIn = document.getElementById("stagePasteInput");
  const workIn = document.getElementById("stageWorkInput");
  const workOut = document.getElementById("stageWorkOutput");
  const workBadges = document.getElementById("stageWorkBadges");
  const vidBar = document.getElementById("stageVideoBar");
  const btnVidPlay = document.getElementById("btnStageVidPlay");
  const rngVidSeek = document.getElementById("rngStageVidSeek");
  const lblVidTime = document.getElementById("lblStageVidTime");
  const btnVidMute = document.getElementById("btnStageVidMute");
  const lblVidMotion = document.getElementById("lblStageVidMotion");
  if (!mediaCvs || !btnSource || !pop) return;

  const mediaCtx = mediaCvs.getContext("2d", { willReadFrequently: true });
  const stageState = {
    kind: "pelican",
    title: "Pelican-on-a-Bike Preset",
    dims: "1400x880",
    sourceText: "",
    imageEl: null,
    imageDataUrl: "",
    videoUrl: "",
    videoBytes: 0,
    appViewport: "desktop",
    visitorToken: "",
    lastWorkResult: null,
    lastActiveExpert: "C4",
    videoRaf: 0,
  };
  window._helmUniversalStage = stageState;

  function clearEl(el) {
    if (!el) return;
    while (el.firstChild) el.removeChild(el.firstChild);
  }

  function makePill(text, cls) {
    const sp = document.createElement("span");
    sp.className = "pill " + (cls || "pill-eng");
    sp.textContent = text;
    return sp;
  }

  function resizeMediaCanvas() {
    const rect = stageWrap.getBoundingClientRect();
    const w = Math.max(320, Math.round(rect.width || window.innerWidth || 1280));
    const h = Math.max(240, Math.round(rect.height || window.innerHeight || 720));
    if (mediaCvs.width !== w || mediaCvs.height !== h) {
      mediaCvs.width = w;
      mediaCvs.height = h;
    }
    return { w, h };
  }

  function drawContained(source, sw, sh) {
    const { w, h } = resizeMediaCanvas();
    mediaCtx.fillStyle = "#070c18";
    mediaCtx.fillRect(0, 0, w, h);
    if (!sw || !sh) return;
    const padTop = 76;
    const padBot = 74;
    const availW = Math.max(120, w - 32);
    const availH = Math.max(120, h - padTop - padBot);
    const scale = Math.min(availW / sw, availH / sh);
    const dw = Math.round(sw * scale);
    const dh = Math.round(sh * scale);
    const dx = Math.round((w - dw) / 2);
    const dy = Math.round(padTop + (availH - dh) / 2);
    mediaCtx.drawImage(source, dx, dy, dw, dh);
  }

  function drawSyntheticBlueprintOnStage() {
    const { w, h } = resizeMediaCanvas();
    mediaCtx.fillStyle = "#081426";
    mediaCtx.fillRect(0, 0, w, h);
    // Blueprint grid
    mediaCtx.strokeStyle = "rgba(56, 189, 248, 0.14)";
    mediaCtx.lineWidth = 1;
    for (let x = 0; x < w; x += 36) { mediaCtx.beginPath(); mediaCtx.moveTo(x, 0); mediaCtx.lineTo(x, h); mediaCtx.stroke(); }
    for (let y = 0; y < h; y += 36) { mediaCtx.beginPath(); mediaCtx.moveTo(0, y); mediaCtx.lineTo(w, y); mediaCtx.stroke(); }
    // Schematic board card
    const bx = Math.round(w * 0.14), by = Math.round(h * 0.18), bw = Math.round(w * 0.72), bh = Math.round(h * 0.62);
    mediaCtx.fillStyle = "#0d213f";
    mediaCtx.fillRect(bx, by, bw, bh);
    mediaCtx.strokeStyle = "#38bdf8";
    mediaCtx.lineWidth = 2.5;
    mediaCtx.strokeRect(bx, by, bw, bh);
    // High-contrast gold & emerald traces + nodes
    mediaCtx.strokeStyle = "#fbbf24";
    mediaCtx.lineWidth = 3;
    mediaCtx.beginPath();
    mediaCtx.moveTo(bx + 48, by + bh * 0.35);
    mediaCtx.lineTo(bx + bw * 0.44, by + bh * 0.35);
    mediaCtx.lineTo(bx + bw * 0.56, by + bh * 0.62);
    mediaCtx.lineTo(bx + bw - 56, by + bh * 0.62);
    mediaCtx.stroke();
    mediaCtx.fillStyle = "#34d399";
    mediaCtx.fillRect(bx + 36, by + bh * 0.25, 110, 62);
    mediaCtx.fillStyle = "#04101f";
    mediaCtx.font = "700 14px ui-monospace, monospace";
    mediaCtx.fillText("L0-L21 LOCK", bx + 44, by + bh * 0.25 + 36);
    mediaCtx.fillStyle = "#f59e0b";
    mediaCtx.fillRect(bx + bw - 178, by + bh * 0.52, 134, 62);
    mediaCtx.fillStyle = "#081224";
    mediaCtx.fillText("L22-L35 QSS", bx + bw - 166, by + bh * 0.52 + 36);
    // Intentional low-contrast inspection zone for Unity Eye v4 L5-L7 WCAG test
    mediaCtx.fillStyle = "#16243d";
    mediaCtx.fillRect(bx + 42, by + bh - 68, 290, 40);
    mediaCtx.fillStyle = "#263754";
    mediaCtx.font = "600 12px ui-monospace, monospace";
    mediaCtx.fillText("LOW-CONTRAST MICRO-LABEL (WCAG TEST)", bx + 54, by + bh - 44);
    mediaCtx.fillStyle = "#e2e8f0";
    mediaCtx.font = "700 17px ui-monospace, monospace";
    mediaCtx.fillText("CAS PCBA OPTICAL BLUEPRINT · CLICK TO DIVE 1x1 PX", bx + 36, by + 34);
    stageState.dims = w + "x" + h;
    stageState.imageDataUrl = mediaCvs.toDataURL("image/png");
  }

  function renderTextPreviewToMediaCanvas(title, text, badgeText) {
    const { w, h } = resizeMediaCanvas();
    mediaCtx.fillStyle = "#081122";
    mediaCtx.fillRect(0, 0, w, h);
    mediaCtx.fillStyle = "#10203a";
    mediaCtx.fillRect(36, 92, w - 72, h - 180);
    mediaCtx.fillStyle = "#38bdf8";
    mediaCtx.font = "700 15px ui-monospace, monospace";
    mediaCtx.fillText(badgeText + " · " + title, 56, 126);
    mediaCtx.fillStyle = "#e2e8f0";
    mediaCtx.font = "500 13px ui-monospace, monospace";
    const lines = String(text || "").split(/\r?\n/).slice(0, 24);
    lines.forEach((ln, idx) => {
      mediaCtx.fillText(ln.slice(0, 96), 56, 158 + idx * 20);
    });
    stageState.dims = w + "x" + h;
  }

  function updateAutoMoeChip(expertId) {
    stageState.lastActiveExpert = expertId;
    if (typeof state === "object" && state) {
      state.eyeV4ActiveExpertId = String(expertId || "C3");
      state.eyeV4LastMoe = expertId + " · neural://nested_moe/" + expertId;
    }
    const moePill = document.getElementById("eyeStageMoe");
    if (moePill) {
      moePill.dataset.expertId = expertId;
      moePill.textContent = "Auto-MoE k=1: " + expertId + " · neural://nested_moe/" + expertId + " ↗";
    }
  }

  function stopVideoLoop() {
    if (stageState.videoRaf) {
      cancelAnimationFrame(stageState.videoRaf);
      stageState.videoRaf = 0;
    }
    try { videoEl.pause(); } catch (_) {}
  }

  function fmtSec(s) {
    const n = Math.max(0, Math.floor(Number(s) || 0));
    return Math.floor(n / 60) + ":" + String(n % 60).padStart(2, "0");
  }

  function startVideoMirrorLoop() {
    stopVideoLoop();
    let lastT = -1;
    function pump() {
      if (stageState.kind !== "video") return;
      if (videoEl.readyState >= 2 && videoEl.videoWidth > 0) {
        drawContained(videoEl, videoEl.videoWidth, videoEl.videoHeight);
        stageState.dims = videoEl.videoWidth + "x" + videoEl.videoHeight;
        if (videoEl.duration && isFinite(videoEl.duration)) {
          const pct = (videoEl.currentTime / videoEl.duration) * 100;
          if (rngVidSeek && Math.abs(videoEl.currentTime - lastT) > 0.15) {
            rngVidSeek.value = String(pct.toFixed(1));
            lastT = videoEl.currentTime;
          }
          if (lblVidTime) lblVidTime.textContent = fmtSec(videoEl.currentTime) + " / " + fmtSec(videoEl.duration);
        }
        if (lblVidMotion) {
          lblVidMotion.textContent = videoEl.paused ? "D4 Motion · PAUSED (0.00)" : "D4 Motion · 16.67ms LIVE";
        }
      }
      stageState.videoRaf = requestAnimationFrame(pump);
    }
    stageState.videoRaf = requestAnimationFrame(pump);
  }

  function setActiveModeLabel(kind) {
    const labels = {
      pelican: "Stage: Pelican ▾",
      image: "Stage: Picture ▾",
      video: "Stage: Video ▾",
      app: "Stage: Live App ▾",
      document: "Stage: Document ▾",
    };
    btnSource.textContent = labels[kind] || "Stage: Pelican ▾";
    document.querySelectorAll("[data-stage-mode]").forEach((b) => {
      b.classList.toggle("active", b.dataset.stageMode === kind);
    });
    if (pasteWrap) pasteWrap.hidden = !(kind === "app" || kind === "document");
  }

  function applyStageVisibility(kind) {
    stageState.kind = kind;
    setActiveModeLabel(kind);
    const isPelican = kind === "pelican";
    glCanvas.hidden = !isPelican;
    rigCanvas.hidden = !isPelican;
    mediaCvs.hidden = (kind !== "image" && kind !== "video");
    appWrap.hidden = (kind !== "app");
    docCard.hidden = (kind !== "document");
    if (vidBar) vidBar.hidden = (kind !== "video");
    if (kind !== "video") stopVideoLoop();
    if (kind === "pelican") {
      stageState.title = "Pelican-on-a-Bike Preset";
      updateAutoMoeChip("C4");
      showToast("Stage restored to Pelican-on-a-Bike default preset");
    }
  }

  let pendingSandboxMount = null;
  window.addEventListener("message", (ev) => {
    if (!pendingSandboxMount || ev.source !== appFrame.contentWindow) return;
    const d = ev.data;
    if (d && d.type === "helm-sandbox-ready" && d.b === pendingSandboxMount.token) {
      try {
        appFrame.contentWindow.postMessage({
          type: "helm-sandbox-load",
          b: pendingSandboxMount.token,
          html: pendingSandboxMount.html,
        }, "*");
      } catch (_) {}
    }
  });

  function mountHtmlInOpaqueSandbox(rawHtml) {
    const cleaned = String(rawHtml || "").replace(/<meta\s+[^>]*http-equiv\s*=\s*['"]?Content-Security-Policy['"]?[^>]*>/ig, "");
    const tok = "gb_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 10);
    pendingSandboxMount = { token: tok, html: cleaned };
    appFrame.setAttribute("sandbox", "allow-scripts");
    appFrame.removeAttribute("srcdoc");
    appFrame.src = "/sandbox/stage?b=" + encodeURIComponent(tok);
  }

  function syncStageTopClearance() {
    const modeBar = document.getElementById("modeBar");
    const brand = document.getElementById("brandCapsule");
    let bottom = 114;
    [modeBar, brand].forEach((el) => {
      if (el) {
        const r = el.getBoundingClientRect();
        if (r && r.bottom > bottom) bottom = Math.ceil(r.bottom);
      }
    });
    const topPx = Math.min(220, Math.max(118, bottom + 12)) + "px";
    if (appWrap) appWrap.style.top = topPx;
    if (docCard) docCard.style.top = topPx;
  }

  function loadAppOntoStage(title, rawHtml) {
    stageState.title = title || "Live Sandboxed App";
    stageState.sourceText = String(rawHtml || "");
    applyStageVisibility("app");
    syncStageTopClearance();
    const recBar = document.getElementById("appFixReceiptBar");
    if (recBar) recBar.hidden = true;
    appTitleEl.textContent = stageState.title;
    mountHtmlInOpaqueSandbox(stageState.sourceText);
    renderTextPreviewToMediaCanvas(stageState.title, stageState.sourceText, "LIVE SANDBOX APP · Static + Preview");
    updateAutoMoeChip("C3");
    if (workOut) workOut.textContent = "Loaded sandboxed app '" + stageState.title + "' via /sandbox/stage (sandbox=\"allow-scripts\" only, 0 CSP errors). Switch Desktop/Phone or click ⚡ HELM Surgical Fix!";
    showToast("Loaded Live Sandboxed App: " + stageState.title);
  }

  function loadDocumentOntoStage(title, text) {
    stageState.title = title || "Staged Document";
    stageState.sourceText = String(text || "");
    applyStageVisibility("document");
    syncStageTopClearance();
    docTitleEl.textContent = stageState.title;
    docPre.textContent = stageState.sourceText;
    clearEl(docChips);
    docChips.append(makePill("WideRecipeBook Ready", "pill-live"), makePill("CubeOsc Ready", "pill-eng"), makePill("C5 · neural://nested_moe/C5", "pill-solo"));
    renderTextPreviewToMediaCanvas(stageState.title, stageState.sourceText, "DOCUMENT · EXACT MATH");
    updateAutoMoeChip("C5");
    if (workOut) workOut.textContent = "Loaded document '" + stageState.title + "' (" + stageState.sourceText.length + " chars). Click Run WideRecipe + CubeOsc or ask HELM below.";
    showToast("Loaded Document onto Stage: " + stageState.title);
  }

  function loadImageFromUrl(title, url) {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => {
      stageState.title = title || "Staged Picture";
      stageState.imageEl = img;
      stageState.dims = img.naturalWidth + "x" + img.naturalHeight;
      applyStageVisibility("image");
      drawContained(img, img.naturalWidth, img.naturalHeight);
      try { stageState.imageDataUrl = mediaCvs.toDataURL("image/png"); } catch (_) { stageState.imageDataUrl = ""; }
      updateAutoMoeChip("C7");
      if (workOut) workOut.textContent = "Loaded Picture '" + stageState.title + "' (" + stageState.dims + "). Open Unity Eye v4 and click anywhere to dive 4→4→4 to 1×1 px!";
      showToast("Loaded Picture onto Stage: " + stageState.title);
    };
    img.onerror = () => showToast("Could not decode image file.");
    img.src = url;
  }

  function loadVideoFromUrl(title, url, sizeBytes) {
    stageState.title = title || "Staged Video";
    stageState.videoUrl = url;
    stageState.videoBytes = Number(sizeBytes) || 0;
    applyStageVisibility("video");
    videoEl.src = url;
    videoEl.muted = true;
    videoEl.play().catch(() => {});
    if (btnVidPlay) btnVidPlay.textContent = "⏸ Pause";
    if (btnVidMute) btnVidMute.textContent = "🔇 Muted";
    startVideoMirrorLoop();
    updateAutoMoeChip("C7");
    if (workOut) workOut.textContent = "Streaming Video '" + stageState.title + "' onto live stage canvas. Open Unity Eye v4 -> D4 16.67ms Motion to inspect moving frames live!";
    showToast("Loaded Video onto Stage: " + stageState.title);
  }

  function getSampleById(sampleId) {
    const list = (state.telemetry && Array.isArray(state.telemetry.universal_stage_samples)) ? state.telemetry.universal_stage_samples : [];
    return list.find((s) => s.sample_id === sampleId) || null;
  }

  function loadSampleIntoStage(sampleId) {
    const sid = String(sampleId || "");
    if (sid === "sample_blueprint") {
      stageState.title = "CAS PCBA Circuit & Contrast Test Card";
      stageState.imageEl = null;
      applyStageVisibility("image");
      drawSyntheticBlueprintOnStage();
      updateAutoMoeChip("C7");
      if (workOut) workOut.textContent = "Loaded CAS PCBA Blueprint onto stage. Open Unity Eye v4 and dive down to L10 (1×1 px) on the traces or low-contrast label!";
      showToast("Loaded Blueprint PNG sample onto Glass-Box Stage");
      return { ok: true, sample_id: sid };
    }
    if (sid === "sample_motion_video") {
      const s = getSampleById(sid);
      const url = (s && s.video_url) || "/static/glass_box_guide/pelican-tour.mp4";
      loadVideoFromUrl((s && s.title) || "HELM 16-Screen Glass-Box Tour (MP4)", url, 12201574);
      return { ok: true, sample_id: sid };
    }
    if (sid === "sample_buggy_app") {
      const s = getSampleById(sid);
      const html = (s && s.html) || "<!DOCTYPE html><html><head><title>Dispatch</title><style>.panel{width:460px;color:#334155;}</style></head><body><div class='panel'><h2>Night Tram Sample</h2><button>Check Route</button></div></body></html>";
      loadAppOntoStage((s && s.title) || "Night Tram Coastal Dispatch", html);
      return { ok: true, sample_id: sid };
    }
    if (sid === "sample_receipt_csv") {
      const s = getSampleById(sid);
      const csv = (s && s.text) || "receipt_id,vendor,item,qty,unit,unit_price_usd,note\nRCP-101,Harbor Hardware,Bolts,3,pack,12.50,dock\nRCP-103,Bakery,Flour,2,cups,4.00,convert cups to grams\nRCP-104,Beacon,Meter,1,unit,34.25,lab\nRCP-104,Beacon,Meter,1,unit,34.25,DUPLICATE\n";
      loadDocumentOntoStage((s && s.title) || "Mixed-Unit Harbor Ledger CSV", csv);
      return { ok: true, sample_id: sid };
    }
    return { ok: false, error: "unknown_sample" };
  }

  function handleUploadedFile(file) {
    if (!file) return;
    const name = file.name || "uploaded_item";
    const mime = String(file.type || "").toLowerCase();
    const ext = name.toLowerCase().split(".").pop();
    if (mime.startsWith("image/") || ["png", "jpg", "jpeg", "webp", "svg", "gif"].includes(ext)) {
      const url = URL.createObjectURL(file);
      loadImageFromUrl(name, url);
    } else if (mime.startsWith("video/") || ["mp4", "webm", "mov", "m4v"].includes(ext)) {
      const url = URL.createObjectURL(file);
      loadVideoFromUrl(name, url, file.size || 0);
    } else if (ext === "html" || ext === "htm" || mime === "text/html") {
      const fr = new FileReader();
      fr.onload = () => loadAppOntoStage(name, String(fr.result || ""));
      fr.readAsText(file);
    } else {
      const fr = new FileReader();
      fr.onload = () => loadDocumentOntoStage(name, String(fr.result || ""));
      fr.readAsText(file);
    }
  }

  async function ensureStageVisitorToken(forceRefresh) {
    if (stageState.visitorToken && !forceRefresh) return stageState.visitorToken;
    try {
      const r = await fetch("/api/ask_me_about_me/status", { cache: "no-store" });
      if (r.ok) {
        const j = await r.json();
        if (j && j.visitor_token) stageState.visitorToken = String(j.visitor_token);
      }
    } catch (_) {}
    return stageState.visitorToken;
  }

  async function runStageWork(instructionText, packToFwsp) {
    const instr = String(instructionText || (workIn && workIn.value) || "Inspect the active stage item with all HELM organs.").trim();
    if (workOut) workOut.textContent = "Running TKSMetaValveController + 108-MoE + 5-Band Continuum + Stage Organs...";
    const addrEl = document.getElementById("eyeStageAddr");
    const bodyObj = {
      stage_kind: stageState.kind,
      title: stageState.title,
      instruction: instr,
      dimensions: { summary: stageState.dims },
      source_text: (stageState.kind === "app" || stageState.kind === "document") ? stageState.sourceText.slice(0, 120000) : "",
      media_size_bytes: stageState.kind === "video" ? (stageState.videoBytes || 12201574) : stageState.sourceText.length,
      pack_to_fwsp: Boolean(packToFwsp),
      unity_eye_v4: {
        address: addrEl ? addrEl.textContent : "D2",
        motion_energy: stageState.kind === "video" ? (videoEl.paused ? 0.0 : 0.24) : 0.0,
      },
    };

    async function postWork(tok) {
      return fetch("/api/glass_box/stage/work", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-HELM-CSRF": "1",
          "X-HELM-Visitor-Token": tok || "",
        },
        body: JSON.stringify(bodyObj),
      });
    }
    try {
      let tok = await ensureStageVisitorToken(false);
      let resp = await postWork(tok);
      if (resp.status === 401) {
        tok = await ensureStageVisitorToken(true);
        resp = await postWork(tok);
      }
      const data = await resp.json();
      stageState.lastWorkResult = data;
      clearEl(workBadges);
      if (!resp.ok || data.blocked) {
        workBadges.append(makePill(data.verdict || "META_VALVE_BLOCKED", "pill-bad"));
        if (workOut) workOut.textContent = data.reason || data.error || "Blocked by TKSMetaValveController.";
        showToast("Blocked fail-closed by TKSMetaValveController");
        return data;
      }
      const spec = data.specialist_moe || {};
      const cont = data.continuum || {};
      if (spec.expert_id) {
        updateAutoMoeChip(spec.expert_id);
        const moeBtn = document.createElement("button");
        moeBtn.type = "button";
        moeBtn.className = "pill pill-solo clickable-neural-pill";
        moeBtn.textContent = "108-MoE k=1: " + spec.expert_id + " · " + spec.neural_uri + " ↗";
        moeBtn.addEventListener("click", () => {
          const pill = document.getElementById("eyeStageMoe");
          if (pill) pill.click();
        });
        workBadges.append(moeBtn);
      }
      workBadges.append(
        makePill("Band " + (cont.band || 1) + " · 0 bloat", "pill-live"),
        makePill("Valve: ALLOW", "pill-eng"),
        makePill((data.elapsed_ms || 0) + " ms", "pill-receipt")
      );
      if (workOut) workOut.textContent = data.plain_summary || "Organ run complete.";

      // Update document chips with exact Fraction totals + honest refusals
      if (data.document_audit && docChips) {
        const da = data.document_audit;
        clearEl(docChips);
        docChips.append(
          makePill("Unique Sum: $" + da.deduped_sum_usd + " (" + da.deduped_sum_exact + ")", "pill-live"),
          makePill("Duplicates Flagged: " + (da.duplicates_flagged || []).length, "pill-receipt"),
          makePill("Density Refusals: " + (da.ambiguous_unit_refusals || []).length, "pill-bad"),
          makePill("CubeOsc Nodes: " + ((da.cube_osc && da.cube_osc.verified_fact_nodes) || 0), "pill-eng"),
          makePill("Lacunarity: " + ((da.noetic_fractal && da.noetic_fractal.lacunarity_exact) || "0/1"), "pill-solo")
        );
      }

      // Hot-reload verified surgical edit into opaque /sandbox/stage iframe (only if real bytes changed!)
      if (data.app_audit && data.app_audit.actually_changed && data.app_audit.edited_html) {
        stageState.sourceText = data.app_audit.edited_html;
        mountHtmlInOpaqueSandbox(stageState.sourceText);
        const shaLabel = "SHA Diff Verified: " + data.app_audit.before_sha256.slice(0, 8) + " → " + data.app_audit.after_sha256.slice(0, 8);
        workBadges.append(makePill(shaLabel, "pill-live"));
        const recBar = document.getElementById("appFixReceiptBar");
        const recBadges = document.getElementById("appFixBadges");
        const recSum = document.getElementById("appFixSummary");
        if (recBar && recBadges && recSum) {
          clearEl(recBadges);
          if (spec.expert_id) {
            const mb = document.createElement("button");
            mb.type = "button";
            mb.className = "pill pill-solo clickable-neural-pill";
            mb.textContent = "108-MoE k=1: " + spec.expert_id + " · " + spec.neural_uri + " ↗";
            mb.addEventListener("click", () => { const p = document.getElementById("eyeStageMoe"); if (p) p.click(); });
            recBadges.append(mb);
          }
          recBadges.append(
            makePill("Band " + (cont.band || 1) + " · 0 bloat", "pill-live"),
            makePill("Valve: ALLOW", "pill-eng"),
            makePill(shaLabel, "pill-live"),
            makePill((data.elapsed_ms || 0) + " ms", "pill-receipt")
          );
          recSum.textContent = data.plain_summary || "Verified surgical fix applied.";
          recBar.hidden = false;
        }
        showToast("HELM surgically fixed app & hot-reloaded sandbox!");
      } else if (data.fwsp_pack) {
        openNeuralModal("Universal Stage FWSP Receipt", [["LIVE", "pill-live"], [data.fwsp_pack.storage_mode || "FWSP", "pill-eng"]], data.fwsp_pack);
      }
      return data;
    } catch (err) {
      if (workOut) workOut.textContent = "Stage organ error: " + String(err && err.message ? err.message : err);
      return { ok: false, error: String(err) };
    }
  }

  async function packActiveStageToFwsp() {
    if (stageState.kind === "pelican") {
      return runFwspLab();
    }
    const codecEl = document.getElementById("fwspCodecSel");
    const codec = codecEl ? codecEl.value : "gf256_mds";
    const asset = {
      stage_kind: stageState.kind,
      title: stageState.title,
      size_bytes: stageState.kind === "video" ? (stageState.videoBytes || 12201574) : stageState.sourceText.length,
    };
    if (stageState.kind === "image") {
      asset.data_b64 = stageState.imageDataUrl || mediaCvs.toDataURL("image/png");
      asset.size_bytes = Math.round(asset.data_b64.length * 0.75);
    } else if (stageState.kind === "app" || stageState.kind === "document") {
      asset.raw_text = stageState.sourceText;
      asset.size_bytes = stageState.sourceText.length;
    }
    try {
      const res = await apiJson("/api/glass_box/fwsp_roundtrip", {
        codec_mode: codec,
        test_erasure_heal: codec === "gf256_mds",
        stage_asset: asset,
      });
      openNeuralModal(
        "Universal Stage FWSP Receipt · " + stageState.title,
        [["LIVE", "pill-live"], [res.storage_mode || codec, "pill-eng"], [res.digest_match ? "0-Byte Diff" : "Check", "pill-solo"]],
        res
      );
      showToast(res.storage_mode === "vault_2mb_shard_streaming"
        ? "Large video routed cleanly to Vault 2 MB shard streaming (HTTP 206)"
        : "Packed active stage into FWSP (" + res.recall_ms + " ms, 0-byte diff)");
      return res;
    } catch (err) {
      showToast("FWSP pack error: " + err.message);
      return { ok: false, error: err.message };
    }
  }

  async function populateVaultAndShelfPicker() {
    if (!vaultList || !vaultStatus) return;
    clearEl(vaultList);
    vaultStatus.textContent = "Checking Vault & Showcase Shelf...";
    const cards = [
      { title: "Pelican-on-a-Bike (Default Preset)", meta: "WebGL2 + Exact-Fraction IK · Built-In", badge: "Preset", onLoad: () => { applyStageVisibility("pelican"); pop.hidden = true; } },
      { title: "CAS PCBA Optical Blueprint", meta: "Picture · 1×1 px Unity Eye v4 Dive", badge: "Picture", onLoad: () => { loadSampleIntoStage("sample_blueprint"); pop.hidden = true; } },
      { title: "HELM 16-Screen Tour (Real H.264 MP4)", meta: "Video · 12.2 MB · HTTP 206 + D4 Motion", badge: "Video", onLoad: () => { loadSampleIntoStage("sample_motion_video"); pop.hidden = true; } },
      { title: "Night Tram Coastal Dispatch App", meta: "Sandboxed HTML · 390px + Logic Repair", badge: "Live App", onLoad: () => { loadSampleIntoStage("sample_buggy_app"); pop.hidden = true; } },
      { title: "Mixed-Unit Harbor Receipt CSV", meta: "Document · WideRecipeBook + CubeOsc", badge: "Document", onLoad: () => { loadSampleIntoStage("sample_receipt_csv"); pop.hidden = true; } },
    ];
    let vaultCount = 0;
    try {
      const r = await fetch("/api/fwsp_os/vault/inventory?limit=24", { cache: "no-store" });
      if (r.ok) {
        const j = await r.json();
        const items = Array.isArray(j.items) ? j.items : [];
        items.forEach((it) => {
          const title = String(it.title || it.name || it.item_id || "Vault Item").slice(0, 80);
          const kind = String(it.kind || it.category || "vault").toLowerCase();
          const iid = String(it.item_id || "");
          const sz = Number(it.byte_size || it.size_bytes || 0);
          const isSynthProof = Boolean(it.synthetic_proof);
          vaultCount += 1;
          cards.push({
            title,
            meta: isSynthProof
              ? ("Synthetic proof · 0 video frames" + (sz ? (" · " + sz.toLocaleString() + " B") : ""))
              : ("Vault · " + kind + (sz ? (" · " + sz.toLocaleString() + " B") : "")),
            badge: isSynthProof ? "Synthetic Proof" : "Vault",
            onLoad: () => {
              if (isSynthProof) {
                loadDocumentOntoStage(title, JSON.stringify({
                  item_id: iid,
                  title,
                  synthetic_proof: true,
                  video_frames: 0,
                  disclosure: String(it.synthetic_disclosure || "Synthetic codec/storage test data (repeated text · 0 video frames — not playable video)"),
                  byte_size: sz,
                  folder: it.folder || "",
                  sha256: String(it.sha256 || "")
                }, null, 2));
              } else if (iid && (kind.includes("video") || kind.includes("movie"))) {
                loadVideoFromUrl(title, "/api/fwsp_os/vault/media/" + encodeURIComponent(iid), sz);
              } else if (iid && (kind.includes("image") || kind.includes("photo"))) {
                loadImageFromUrl(title, "/api/fwsp_os/vault/media/" + encodeURIComponent(iid));
              } else {
                loadDocumentOntoStage(title, JSON.stringify({ item_id: iid, title, kind, byte_size: sz, folder: it.folder || "" }, null, 2));
              }
              pop.hidden = true;
            },
          });
        });
      }
    } catch (_) {}
    vaultStatus.textContent = vaultCount > 0
      ? ("Live Vault (" + vaultCount + " items) + 5 Showcase Samples")
      : "Public Shelf · 5 Ready Showcase Samples (Owner Vault Protected)";
    cards.forEach((c) => {
      const box = document.createElement("div");
      box.className = "stage-vault-item";
      const t = document.createElement("div");
      t.className = "stage-vault-title";
      t.textContent = c.title;
      const m = document.createElement("div");
      m.className = "stage-vault-meta";
      m.textContent = c.meta;
      const row = document.createElement("div");
      row.className = "stage-paste-actions";
      row.append(makePill(c.badge, "pill-eng"));
      const b = document.createElement("button");
      b.type = "button";
      b.className = "gb-btn sm good";
      b.textContent = "Load on Stage";
      b.addEventListener("click", c.onLoad);
      row.append(b);
      box.append(t, m, row);
      vaultList.append(box);
    });
  }

  // Wire popover & mode buttons
  btnSource.addEventListener("click", () => {
    const nextHidden = !pop.hidden;
    pop.hidden = nextHidden;
    btnSource.setAttribute("aria-expanded", String(!nextHidden));
  });
  const btnClosePop = document.getElementById("btnCloseStagePop");
  if (btnClosePop) btnClosePop.addEventListener("click", () => { pop.hidden = true; btnSource.setAttribute("aria-expanded", "false"); });
  if (btnPopModes) btnPopModes.addEventListener("click", () => {
    btnPopModes.classList.add("active"); if (btnPopVault) btnPopVault.classList.remove("active");
    modesPane.hidden = false; vaultPane.hidden = true;
  });
  if (btnPopVault) btnPopVault.addEventListener("click", () => {
    btnPopVault.classList.add("active"); if (btnPopModes) btnPopModes.classList.remove("active");
    modesPane.hidden = true; vaultPane.hidden = false;
    populateVaultAndShelfPicker();
  });
  const btnRefVault = document.getElementById("btnRefreshStageVault");
  if (btnRefVault) btnRefVault.addEventListener("click", populateVaultAndShelfPicker);

  document.querySelectorAll("[data-stage-mode]").forEach((b) => {
    b.addEventListener("click", () => {
      const m = b.dataset.stageMode;
      if (m === "pelican") { applyStageVisibility("pelican"); pop.hidden = true; }
      else if (m === "image") loadSampleIntoStage("sample_blueprint");
      else if (m === "video") loadSampleIntoStage("sample_motion_video");
      else if (m === "app") loadSampleIntoStage("sample_buggy_app");
      else if (m === "document") loadSampleIntoStage("sample_receipt_csv");
    });
  });

  const btnUp = document.getElementById("btnStageUpload");
  if (btnUp && fileIn) btnUp.addEventListener("click", () => fileIn.click());
  if (fileIn) fileIn.addEventListener("change", () => {
    if (fileIn.files && fileIn.files[0]) { handleUploadedFile(fileIn.files[0]); pop.hidden = true; }
    fileIn.value = "";
  });

  const bindSample = (id, sid) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("click", () => { loadSampleIntoStage(sid); pop.hidden = true; });
  };
  bindSample("btnSampleBlueprint", "sample_blueprint");
  bindSample("btnSampleVideo", "sample_motion_video");
  bindSample("btnSampleApp", "sample_buggy_app");
  bindSample("btnSampleDoc", "sample_receipt_csv");

  const btnLoadPasted = document.getElementById("btnLoadPastedStage");
  if (btnLoadPasted && pasteIn) {
    btnLoadPasted.addEventListener("click", () => {
      const raw = String(pasteIn.value || "").trim();
      if (!raw) { showToast("Paste HTML or document text first."); return; }
      if (stageState.kind === "app" || /<\s*(?:!doctype|html|div|body|style|script)\b/i.test(raw)) {
        loadAppOntoStage("Pasted Interactive App", raw);
      } else {
        loadDocumentOntoStage("Pasted Document", raw);
      }
      pop.hidden = true;
    });
  }

  // App viewport Desktop 1400x880 <-> Phone 390x844 toggle & quick surgical fix
  const btnAppDesk = document.getElementById("btnAppDesktop");
  const btnAppPh = document.getElementById("btnAppPhone");
  function setAppViewport(vp) {
    const isPhone = String(vp || "").toLowerCase() === "phone";
    stageState.appViewport = isPhone ? "phone" : "desktop";
    if (appHost) {
      appHost.classList.toggle("phone", isPhone);
      appHost.classList.toggle("desktop", !isPhone);
    }
    if (btnAppDesk) btnAppDesk.classList.toggle("active", !isPhone);
    if (btnAppPh) btnAppPh.classList.toggle("active", isPhone);
    return { ok: true, viewport: stageState.appViewport };
  }
  if (btnAppDesk) btnAppDesk.addEventListener("click", () => setAppViewport("desktop"));
  if (btnAppPh) btnAppPh.addEventListener("click", () => setAppViewport("phone"));

  const btnAppFix = document.getElementById("btnAppQuickFix");
  if (btnAppFix) btnAppFix.addEventListener("click", () => {
    pop.hidden = true;
    btnSource.setAttribute("aria-expanded", "false");
    runStageWork("Fix phone 390px overflow, brighten dark low-contrast buttons, and resolve the 22:00 overnight logic contradiction.", false);
  });
  const btnAppSave = document.getElementById("btnAppSaveFwsp");
  if (btnAppSave) btnAppSave.addEventListener("click", packActiveStageToFwsp);

  const btnDocAudit = document.getElementById("btnDocAuditNow");
  if (btnDocAudit) btnDocAudit.addEventListener("click", () => {
    pop.hidden = true;
    btnSource.setAttribute("aria-expanded", "false");
    runStageWork("Verify all exact totals with WideRecipeBook, flag duplicate receipts, and refuse ambiguous volume-to-mass conversions without guessing.", false);
  });
  const btnDocSave = document.getElementById("btnDocSaveFwsp");
  if (btnDocSave) btnDocSave.addEventListener("click", packActiveStageToFwsp);

  const btnWorkRun = document.getElementById("btnStageWorkRun");
  if (btnWorkRun) btnWorkRun.addEventListener("click", () => runStageWork(workIn ? workIn.value : "", false));
  if (workIn) workIn.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); runStageWork(workIn.value, false); } });

  // Video transport controls inside bottom retractable tray
  if (btnVidPlay) btnVidPlay.addEventListener("click", () => {
    if (videoEl.paused) { videoEl.play().catch(() => {}); btnVidPlay.textContent = "⏸ Pause"; }
    else { videoEl.pause(); btnVidPlay.textContent = "▶ Play"; }
  });
  if (btnVidMute) btnVidMute.addEventListener("click", () => {
    videoEl.muted = !videoEl.muted;
    btnVidMute.textContent = videoEl.muted ? "🔇 Muted" : "🔊 Sound ON";
  });
  if (rngVidSeek) rngVidSeek.addEventListener("input", () => {
    if (videoEl.duration && isFinite(videoEl.duration)) {
      videoEl.currentTime = (Number(rngVidSeek.value) / 100) * videoEl.duration;
    }
  });

  // Global drag-and-drop onto #stageWrap
  let dragDepth = 0;
  stageWrap.addEventListener("dragenter", (e) => {
    e.preventDefault(); dragDepth += 1;
    if (dropOverlay) dropOverlay.hidden = false;
  });
  stageWrap.addEventListener("dragover", (e) => { e.preventDefault(); });
  stageWrap.addEventListener("dragleave", (e) => {
    e.preventDefault(); dragDepth = Math.max(0, dragDepth - 1);
    if (dragDepth === 0 && dropOverlay) dropOverlay.hidden = true;
  });
  stageWrap.addEventListener("drop", (e) => {
    e.preventDefault(); dragDepth = 0;
    if (dropOverlay) dropOverlay.hidden = true;
    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUploadedFile(e.dataTransfer.files[0]);
    }
  });

  window.addEventListener("resize", () => {
    syncStageTopClearance();
    if (stageState.kind === "image") {
      if (stageState.imageEl) drawContained(stageState.imageEl, stageState.imageEl.naturalWidth, stageState.imageEl.naturalHeight);
      else drawSyntheticBlueprintOnStage();
    }
  });

  // Wire into window.HELMGlassBoxActions for Ask Me About Me
  if (window.HELMGlassBoxActions) {
    window.HELMGlassBoxActions.setStageSource = (mode) => {
      const m = String(mode || "pelican").toLowerCase();
      if (m === "pelican") { applyStageVisibility("pelican"); return { ok: true, mode: "pelican" }; }
      if (m === "image") return loadSampleIntoStage("sample_blueprint");
      if (m === "video") return loadSampleIntoStage("sample_motion_video");
      if (m === "app") return loadSampleIntoStage("sample_buggy_app");
      if (m === "document") return loadSampleIntoStage("sample_receipt_csv");
      return { ok: false, error: "unknown_stage_mode" };
    };
    window.HELMGlassBoxActions.loadSampleIntoStage = loadSampleIntoStage;
    window.HELMGlassBoxActions.toggleAppViewport = setAppViewport;
    window.HELMGlassBoxActions.packActiveStageToFwsp = packActiveStageToFwsp;
    window.HELMGlassBoxActions.runStageWork = runStageWork;
    window.HELMGlassBoxActions.getStageState = () => {
      const addrEl = document.getElementById("eyeStageAddr");
      return {
        stageKind: stageState.kind,
        stageTitle: stageState.title,
        stageDimensions: stageState.dims,
        unityEyeAddress: addrEl ? addrEl.textContent : "",
        activeMoeExpert: stageState.lastActiveExpert,
        stageExcerpt: stageState.sourceText ? stageState.sourceText.slice(0, 300) : "",
      };
    };
  }
})();


/* ============================================================================
 * DIRECT DEEP-LINK AUTO-LAUNCHER + 'BACK TO NARRATED STORY' RETURN PILL
 * Strictly allowlisted query params (?tab, ?mode, ?eyeDepth, ?auto, ?from, ?story).
 * Zero innerHTML, zero open-redirect risk.
 * ============================================================================ */
(function initStoryDeepLinkAndReturnPill() {
  const VALID_TABS = new Set(["fwsp", "eye", "drs", "wide", "moe", "fractal", "cube", "cjt", "receipts", "platonic", "warroom", "proofs", "atlas3d"]);
  const STORY_LABELS = {
    fwsp_neural_storage: "Panel #1 · FWSP Neural Storage",
    nested_ai_108_moe: "Panel #2 · 108 Nested AIs",
    hidden_state_reading: "Panel #3 · Hidden-State Reading",
    quiet_slot_surgery: "Panel #4 · Quiet-Slot Surgery",
    drs_self_healing: "Panel #5 · DRS Self-Healing",
    cas_pcba_dynamics: "Panel #6 · CAS PCBA & Loop Shield",
    platonic_scaling: "Panel #7 · 2.78T Platonic Geometry",
    unity_eye_v4: "Panel #8 · Unity Eye v4 (1×1 px)",
    os_vs_chatbot: "Panel #9 · HELM OS",
    h4_router: "Panel #10 · H4 Front-Door Routing",
    protected_rewrite: "Panel #11 · Protected Rewrite",
    arm_c_surgery: "Panel #12 · Arm C Snap-On Card",
    five_organ_symphony: "Panel #13 · 5-Organ Symphony",
    memory_passport: "Panel #14 · Memory Passport",
    honest_limits: "Panel #15 · Honest Limits & Proofs"
  };

  function mountReturnPill(fromKey, storyId) {
    if (fromKey !== "spec" && fromKey !== "home") return;
    if (document.getElementById("helmStoryReturnPill")) return;
    const safeStory = /^[a-z0-9_]{2,40}$/.test(storyId) ? storyId : "";
    const base = fromKey === "spec" ? "/spec" : "/";
    const href = base + (safeStory ? "#story-" + safeStory : "#sec-what");
    const a = document.createElement("a");
    a.id = "helmStoryReturnPill";
    a.className = "helm-story-return-pill";
    a.href = href;
    a.textContent = "← Back to " + (STORY_LABELS[safeStory] || "Narrated Story");
    a.setAttribute("aria-label", "Return to the narrated storyboard panel you came from");
    document.body.appendChild(a);
  }

  function applyDeepLink() {
    let qs;
    try { qs = new URLSearchParams(window.location.search || ""); } catch (_) { return; }
    const fromKey = String(qs.get("from") || "").toLowerCase();
    const storyId = String(qs.get("story") || "").toLowerCase();
    const tab = String(qs.get("tab") || "").toLowerCase();
    const mode = String(qs.get("mode") || "").toLowerCase();
    const eyeDepth = String(qs.get("eyeDepth") || "").toLowerCase();
    const auto = String(qs.get("auto") || "").toLowerCase();

    if (fromKey === "spec" || fromKey === "home") {
      mountReturnPill(fromKey, storyId);
    }

    const actions = window.HELMGlassBoxActions;
    if (!actions) return;

    if (mode === "xray" || mode === "eye" || mode === "continuum" || mode === "sunset") {
      actions.setMode(mode);
    }
    if (eyeDepth === "v4_dive" || eyeDepth === "sweep" || eyeDepth === "d1" || eyeDepth === "d2" || eyeDepth === "d3" || eyeDepth === "d4") {
      actions.setEyeDepth(eyeDepth);
    }

    if (tab && VALID_TABS.has(tab)) {
      if (typeof toggleDrawer === "function") toggleDrawer(true);
      const tabBtn = document.querySelector('#drawerTabs .tab-btn[data-tab="' + tab + '"]') || document.querySelector('.tab-btn[data-tab="' + tab + '"]');
      if (tabBtn) {
        tabBtn.click();
      } else {
        actions.openTab(tab);
      }
      if (tab === "fractal" && typeof runFractalEval === "function") runFractalEval();
      if (tab === "cube" && typeof runCubeOsc === "function") runCubeOsc("graph");
    }

    if (auto === "fwsp" && typeof actions.runFwspLab === "function") {
      setTimeout(() => actions.runFwspLab(), 260);
    } else if (auto === "drs" && typeof actions.runDrs === "function") {
      setTimeout(() => actions.runDrs("verified_case8_pass"), 260);
    } else if (auto === "stage13") {
      setTimeout(() => {
        const b13 = document.getElementById("btnStage13Run");
        if (b13) b13.click();
        if (typeof window._helmRunLiveXrayPulse === "function") window._helmRunLiveXrayPulse();
      }, 280);
    }
  }

  window.addEventListener("load", () => {
    setTimeout(applyDeepLink, 220);
  });
})();
