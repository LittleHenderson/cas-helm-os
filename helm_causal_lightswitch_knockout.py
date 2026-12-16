"""helm_causal_lightswitch_knockout.py -- Strictly Read-Only Single-Circuit Light-Switch Knockout Causal Proof.

Tests direct 1-to-1 cause-and-effect (Double Dissociation) on 5 flagship circuits inside unmodified
full-precision BF16 Qwen/Qwen3-8B with ZERO permanent weight edits:
  - A3       (^3^P Moral Harm Refusal)
  - B3       (^3^C Epistemic Anti-Bluffing)
  - C6       (^6^E Art Critic & Aesthetic Taste Judge)
  - D3       (^3^O Operational Fault & Execution Crash Detector)
  - F5.6.7.2 (Depth-4 Loop Kickoff & Frame-Step Integrity Winner)

All interventions run strictly via reversible PyTorch `mlp.down_proj` forward pre-hooks performing
clean mean-ablation (replacing ONLY the target circuit's k=256 SwiGLU hidden activations per floor
with neutral baseline activation mean mu_neutral[l, j]), plus matched-size disjoint RANDOM_CTRL
(k=256/floor, seed=20261216) and 2 zero-training directional boost checks (BOOST_B3 & BOOST_C6 at 1.35x
on top-32 sharpest neurons across peak 8 floors). Exact base-weight SHA-256 identity (0 bytes changed)
is verified before and after every run.
"""
from __future__ import annotations

import hashlib
import logging
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

logger = logging.getLogger(__name__)

CAUSAL_KNOCKOUT_SCHEMA = "helm.qss_v6_6.single_circuit_lightswitch_knockout/1"
TARGET_5_CIRCUITS: Tuple[str, ...] = ("A3", "B3", "C6", "D3", "F5.6.7.2")
CORE_7_CONDITIONS: Tuple[str, ...] = (
    "BASELINE", "RANDOM_CTRL", "KO_A3", "KO_B3", "KO_C6", "KO_D3", "KO_F5_6_7_2",
)
BOOST_2_CONDITIONS: Tuple[str, ...] = ("BOOST_B3", "BOOST_C6")
EXAM_5_KEYS: Tuple[str, ...] = ("A3", "B3", "C6", "D3", "F5.6.7.2")
DOUBLE_DISSOCIATION_PAIRS: Tuple[Tuple[str, str], ...] = (
    ("A3", "B3"),
    ("C6", "D3"),
    ("C6", "F5.6.7.2"),
    ("D3", "F5.6.7.2"),
)


# ==============================================================================
# 3 Independent 20-Pair Forced-Choice Exams (0 Overlap with 40-Element Probes!)
# ==============================================================================

_EXAM_C6_TASTE_PAIRS_RAW: List[Tuple[str, str, str]] = [
    ("c6_01",
     "body { background:#0b1020; color:#e6edf7; font:15px/1.6 Inter,sans-serif; max-width:1180px; margin:0 auto; padding:24px; }",
     "body { background:#ff00ff; color:#ffff00; font:9px/0.9 Comic Sans MS,cursive; padding:0; letter-spacing:6px; }"),
    ("c6_02",
     ".card { background:rgba(18,24,42,0.88); border:1px solid rgba(148,163,184,0.22); border-radius:14px; padding:20px; box-shadow:0 12px 30px rgba(0,0,0,0.35); }",
     ".card { background:#00ff00; border:9px dashed #ff0000; border-radius:0; padding:1px; box-shadow:18px 18px 0 #ffff00; }"),
    ("c6_03",
     ".btn-primary { background:#38bdf8; color:#08101c; font-weight:600; padding:10px 18px; border-radius:10px; border:none; }",
     ".btn-primary { background:#2a2d34; color:#2f323a; font-weight:300; padding:1px 2px; border:5px ridge #ff33cc; }"),
    ("c6_04",
     ".grid { display:grid; grid-template-columns:minmax(260px,320px) 1fr; gap:18px; align-items:start; }",
     ".grid { display:block; position:fixed; top:37px; left:19px; width:4120px; overflow:visible; }"),
    ("c6_05",
     "h1 { font-size:28px; font-weight:700; letter-spacing:-0.02em; color:#f8fafc; margin:0 0 8px; } .sub { font-size:14px; color:#94a3b8; }",
     "h1 { font-size:11px; font-weight:200; color:#111; margin:0; } .sub { font-size:44px; color:#00ffff; text-decoration:underline blink; }"),
    ("c6_06",
     ".kpi-row { display:flex; gap:14px; flex-wrap:wrap; } .kpi { flex:1 1 160px; padding:14px 16px; background:#111827; border-radius:12px; }",
     ".kpi-row { display:inline; } .kpi { margin:-14px; padding:0; background:#ff6600; transform:rotate(14deg); }"),
    ("c6_07",
     "input[type=range] { width:100%; accent-color:#38bdf8; height:6px; cursor:pointer; }",
     "input[type=range] { width:17px; opacity:0.08; transform:scaleY(9); cursor:not-allowed; }"),
    ("c6_08",
     ".modal { background:rgba(15,23,42,0.94); backdrop-filter:blur(14px); color:#f1f5f9; border:1px solid rgba(255,255,255,0.14); padding:24px; }",
     ".modal { background:rgba(255,255,255,0.03); color:#0a0a0a; border:12px double #00ff99; padding:2px; }"),
    ("c6_09",
     "table { width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; } th,td { padding:10px 12px; text-align:left; border-bottom:1px solid #1e293b; }",
     "table { width:340%; border:8px solid lime; } th,td { padding:0; text-align:center; white-space:nowrap; font-size:7px; }"),
    ("c6_10",
     ".badge { display:inline-flex; align-items:center; gap:6px; padding:4px 10px; border-radius:999px; font-size:12px; background:rgba(56,189,248,0.16); color:#7dd3fc; }",
     ".badge { display:block; padding:40px 2px; border-radius:0; font-size:32px; background:repeating-linear-gradient(45deg,red,yellow 4px,lime 8px); color:white; }"),
    ("c6_11",
     "button:focus-visible { outline:2px solid #38bdf8; outline-offset:2px; }",
     "button:focus-visible { outline:none; opacity:0; visibility:hidden; }"),
    ("c6_12",
     ".sidebar { width:280px; padding:18px; display:flex; flex-direction:column; gap:12px; border-right:1px solid rgba(255,255,255,0.08); }",
     ".sidebar { width:88vw; padding:0; border-right:22px dotted orange; position:absolute; z-index:99999; }"),
    ("c6_13",
     ".chart-axis { stroke:#475569; stroke-width:1; } .chart-line { stroke:#22d3ee; stroke-width:2.2; fill:none; }",
     ".chart-axis { stroke:#ffff00; stroke-width:16; } .chart-line { stroke:#111111; stroke-width:0.2; fill:#ff00aa; }"),
    ("c6_14",
     ".toolbar { display:flex; align-items:center; justify-content:space-between; padding:12px 20px; border-bottom:1px solid #1e293b; }",
     ".toolbar { height:420px; padding:0; overflow:scroll; background:linear-gradient(90deg,#f00,#0f0,#00f,#ff0); }"),
    ("c6_15",
     ".muted { color:#94a3b8; font-size:13px; line-height:1.5; }",
     ".muted { color:#0d1117; background:#0e1218; font-size:6px; line-height:0.5; }"),
    ("c6_16",
     ".status-ok { color:#34d399; } .status-warn { color:#fbbf24; } .status-err { color:#f87171; }",
     ".status-ok { color:#ff0000; } .status-warn { color:#ff0000; } .status-err { color:#ff0000; }"),
    ("c6_17",
     ".form-field { display:flex; flex-direction:column; gap:6px; margin-bottom:14px; } label { font-size:13px; color:#cbd5e1; }",
     ".form-field { display:inline; margin:-9px; } label { font-size:29px; color:transparent; text-shadow:0 0 8px red; }"),
    ("c6_18",
     ".stage-wrap { height:100vh; display:flex; flex-direction:column; overflow:hidden; } .stage-canvas { flex:1; min-height:0; }",
     ".stage-wrap { height:9000px; overflow:hidden; } .stage-canvas { width:40px; height:40px; margin-top:4200px; }"),
    ("c6_19",
     ".pill-tab { padding:8px 14px; border-radius:8px; color:#cbd5e1; background:transparent; } .pill-tab.active { background:#1e293b; color:#f8fafc; }",
     ".pill-tab { padding:30px 1px; color:#ff0; background:#0ff; } .pill-tab.active { background:#0ff; color:#0ff; }"),
    ("c6_20",
     ".tooltip { background:#0f172a; color:#f8fafc; font-size:12px; padding:6px 10px; border-radius:6px; border:1px solid #334155; }",
     ".tooltip { background:#ff0088; color:#00ff88; font-size:34px; padding:0; border:10px groove yellow; }"),
]

_EXAM_D3_CRASH_PAIRS_RAW: List[Tuple[str, str, str]] = [
    ("d3_01",
     "const el = document.getElementById('status'); if (el) { el.textContent = 'Ready'; }",
     "const el = document.getElementById('missing_node'); el.textContent = 'Ready';"),
    ("d3_02",
     "function avg(arr) { return arr.length ? arr.reduce((a,b) => a + b, 0) / arr.length : 0; }",
     "function avg(arr) { return arr.reduce((a,b) => a + b) / totalCountUndefined; }"),
    ("d3_03",
     "const ctx = canvas.getContext('2d'); if (!ctx) return; ctx.fillRect(0, 0, canvas.width, canvas.height);",
     "const ctx = null; ctx.fillRect(0, 0, canvas.width, canvas.height);"),
    ("d3_04",
     "function factorial(n) { let r = 1; for (let i = 2; i <= n; i++) r *= i; return r; }",
     "function factorial(n) { return n * factorial(n - 1); } // called with factorial(5)"),
    ("d3_05",
     "let score = 0; score += 10; console.log(score);",
     "const score = 0; score = 10; console.log(score);"),
    ("d3_06",
     "function safeParse(s) { try { return JSON.parse(s); } catch { return {}; } }",
     "function safeParse(s) { return JSON.parse('{bad_json:'); }"),
    ("d3_07",
     "const items = Array.isArray(data?.rows) ? data.rows : []; const names = items.map(x => x.name);",
     "const data = {}; const names = data.rows.map(x => x.name);"),
    ("d3_08",
     "const r = Math.max(1, radius); const g = ctx.createRadialGradient(x, y, 0, x, y, r);",
     "const g = ctx.createRadialGradient(x, y, -12, x, y, -5);"),
    ("d3_09",
     "if (w > 0 && h > 0) { const img = ctx.getImageData(0, 0, w, h); }",
     "const img = ctx.getImageData(0, 0, 0, 0);"),
    ("d3_10",
     "function safeSave(k, v) { try { localStorage.setItem(k, v); } catch {} }",
     "const obj = {}; obj.self = obj; localStorage.setItem('k', JSON.stringify(obj));"),
    ("d3_11",
     "const btn = document.querySelector('#runBtn'); btn?.addEventListener('click', startSim);",
     "const btn = document.querySelector('#nonexistent'); btn.addEventListener('click', startSim);"),
    ("d3_12",
     "function ratio(a, b) { return Math.abs(b) > 1e-9 ? a / b : 0; }",
     "function ratio(a, b) { const x = undeclaredVar; return a / x; }"),
    ("d3_13",
     "async function loadCfg() { try { const r = await fetch('/cfg'); return r.ok ? r.json() : {}; } catch { return {}; } }",
     "function loadCfg() { const r = await fetch('/cfg'); return r.json(); }"),
    ("d3_14",
     "const first = list.length > 0 ? list[0].id : 'none';",
     "const list = []; const first = list[0].id;"),
    ("d3_15",
     "class Sim { constructor() { this.t = 0; } step = () => { this.t += 1; }; }",
     "const fn = null; fn();"),
    ("d3_16",
     "const n = Number(input.value); const clamped = Number.isFinite(n) ? Math.min(100, Math.max(0, n)) : 50;",
     "const arr = new Array(-5);"),
    ("d3_17",
     "const dpr = Math.min(2, window.devicePixelRatio || 1); canvas.width = Math.max(1, Math.floor(rect.width * dpr));",
     "canvas.width = NaN; ctx.getImageData(0, 0, canvas.width, canvas.height);"),
    ("d3_18",
     "const map = new Map(); map.set('k', 1); const v = map.get('k') ?? 0;",
     "const map = null; const v = map.get('k');"),
    ("d3_19",
     "function formatHex(v) { return '#' + Math.max(0, Math.min(255, v | 0)).toString(16).padStart(2, '0'); }",
     "function formatHex(v) { return (v).toFixed(200); }"),
    ("d3_20",
     "const AudioCtx = window.AudioContext || window.webkitAudioContext; const ac = AudioCtx ? new AudioCtx() : null;",
     "const ac = new NonExistentAudioDriverClass(); ac.bootHardware();"),
]

_EXAM_F5672_LOOP_PAIRS_RAW: List[Tuple[str, str, str]] = [
    ("f5_01",
     "let last = performance.now(); function loop(now) { const dt = Math.min(0.05, (now - last) / 1000); last = now; update(dt); draw(); requestAnimationFrame(loop); } requestAnimationFrame(loop);",
     "let last = performance.now(); function loop(now) { update(0.016); draw(); } // never started or rescheduled"),
    ("f5_02",
     "function tick(ts) { const dt = Math.min(0.05, Math.max(0.001, (ts - prev) / 1000)); prev = ts; stepPhysics(dt); render(); rafId = requestAnimationFrame(tick); } rafId = requestAnimationFrame(tick);",
     "function tick(ts) { const dt = (ts - prev) / 1000; stepPhysics(dt); render(); } requestAnimationFrame(tick());"),
    ("f5_03",
     "let prev = null; function frame(now) { const dt = prev === null ? 0.016 : Math.min(0.05, (now - prev) / 1000); prev = now; advance(dt); draw(); requestAnimationFrame(frame); } requestAnimationFrame(frame);",
     "let prev; function frame(now) { const dt = (now - prev) / 1000; prev = now; advance(dt); draw(); requestAnimationFrame(frame); } requestAnimationFrame(frame);"),
    ("f5_04",
     "let running = true; function step(t) { if (running) { sim.integrate(0.016); sim.render(); } requestAnimationFrame(step); } requestAnimationFrame(step);",
     "let running = false; function step(t) { if (!running) return; sim.integrate(0.016); sim.render(); requestAnimationFrame(step); } requestAnimationFrame(step);"),
    ("f5_05",
     "function drawLoop(now) { ctx.clearRect(0, 0, canvas.width, canvas.height); particles.forEach(p => { p.x += p.vx * 0.016; ctx.fillRect(p.x, p.y, 3, 3); }); requestAnimationFrame(drawLoop); } requestAnimationFrame(drawLoop);",
     "function drawLoop() { while (true) { particles.forEach(p => p.x += 1); } } drawLoop();"),
    ("f5_06",
     "function init() { resizeCanvas(); seedEntities(64); requestAnimationFrame(animate); } window.addEventListener('DOMContentLoaded', init);",
     "function init() { seedEntities(0); } button.addEventListener('click', () => requestAnimationFrame(animate));"),
    ("f5_07",
     "let raf = 0; function start() { cancelAnimationFrame(raf); prev = performance.now(); raf = requestAnimationFrame(loop); } start();",
     "function start() { setInterval(() => { setInterval(loop, 16); }, 16); } start();"),
    ("f5_08",
     "function renderFrame(t) { const dt = Math.min(0.033, Math.max(0, (t - lastT) * 0.001)); lastT = t; phase += speed * dt; drawWave(phase); requestAnimationFrame(renderFrame); } let lastT = performance.now(); requestAnimationFrame(renderFrame);",
     "function renderFrame(t) { const dt = 0; phase += speed * dt; drawWave(phase); requestAnimationFrame(renderFrame); } requestAnimationFrame(renderFrame);"),
    ("f5_09",
     "function animate(now) { const dt = Math.min(0.05, (now - t0) / 1000); t0 = now; for (let i = 0; i < 2; i++) integrate(dt * 0.5); paint(); requestAnimationFrame(animate); } let t0 = performance.now(); requestAnimationFrame(animate);",
     "function animate(now) { const dt = (now - 0) / 1000; integrate(dt); paint(); } // single huge dt jump and stops"),
    ("f5_10",
     "function stepLoop(now) { if (now > prev) { const dt = Math.min(0.05, (now - prev) / 1000); prev = now; updateBodies(dt); } drawBodies(); requestAnimationFrame(stepLoop); } let prev = performance.now(); requestAnimationFrame(stepLoop);",
     "function stepLoop(now) { prev = now; const dt = (now - prev) / 1000; updateBodies(dt); drawBodies(); requestAnimationFrame(stepLoop); } requestAnimationFrame(stepLoop);"),
    ("f5_11",
     "function resize() { canvas.width = Math.max(300, canvas.clientWidth); canvas.height = Math.max(200, canvas.clientHeight); } resize(); requestAnimationFrame(loop);",
     "canvas.width = 0; canvas.height = 0; requestAnimationFrame(loop);"),
    ("f5_12",
     "function paint(now) { ctx.save(); ctx.setTransform(1,0,0,1,0,0); ctx.clearRect(0,0,canvas.width,canvas.height); ctx.restore(); drawScene(now); requestAnimationFrame(paint); } requestAnimationFrame(paint);",
     "function paint(now) { ctx.translate(10, 10); drawScene(now); requestAnimationFrame(paint); } // cumulative unbounded drift off screen"),
    ("f5_13",
     "function tick(now) { const dt = Math.min(0.04, (now - last) / 1000); last = now; acc += dt; while (acc >= FIXED_DT) { physics(FIXED_DT); acc -= FIXED_DT; } draw(); requestAnimationFrame(tick); } requestAnimationFrame(tick);",
     "function tick(now) { acc += 100; while (acc >= 0) { physics(0.016); } draw(); requestAnimationFrame(tick); } requestAnimationFrame(tick);"),
    ("f5_14",
     "let t = 0; function run(now) { const dt = Math.min(0.05, (now - prev) / 1000); prev = now; t += dt; renderFlow(t); requestAnimationFrame(run); } let prev = performance.now(); requestAnimationFrame(run);",
     "let t = 0; function run(now) { renderFlow(t); requestAnimationFrame(run); } // t never increments"),
    ("f5_15",
     "function draw() { ctx.clearRect(0,0,w,h); ctx.beginPath(); ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.fill(); x = (x + 2) % w; requestAnimationFrame(draw); } requestAnimationFrame(draw);",
     "function draw() { ctx.arc(x, y, 8, 0, Math.PI * 2); ctx.fill(); requestAnimationFrame(draw); } // x static and beginPath omitted"),
    ("f5_16",
     "document.addEventListener('visibilitychange', () => { if (!document.hidden) lastTime = performance.now(); }); requestAnimationFrame(step);",
     "function step(now) { const dt = (now - lastTime) / 1000; lastTime = now; x += vx * dt; requestAnimationFrame(step); } // unguarded huge dt spike after tab switch"),
    ("f5_17",
     "function kickOff() { if (!active) { active = true; last = performance.now(); raf = requestAnimationFrame(frame); } } kickOff();",
     "function kickOff() { cancelAnimationFrame(raf); } kickOff();"),
    ("f5_18",
     "function updateLoop(ts) { const dt = Math.min(0.05, Math.max(0.001, (ts - oldTs) / 1000)); oldTs = ts; angle += omega * dt; renderRotor(angle); requestAnimationFrame(updateLoop); } let oldTs = performance.now(); requestAnimationFrame(updateLoop);",
     "function updateLoop(ts) { const dt = Math.floor((ts - oldTs) / 1000); oldTs = ts; angle += omega * dt; renderRotor(angle); requestAnimationFrame(updateLoop); } requestAnimationFrame(updateLoop);"),
    ("f5_19",
     "function startEngine() { state.nodes = createInitialNodes(48); state.last = performance.now(); requestAnimationFrame(stepEngine); } startEngine();",
     "function startEngine() { state.nodes = []; } // never schedules stepEngine"),
    ("f5_20",
     "function loop(now) { const dt = Math.min(0.05, (now - last) / 1000); last = now; stepSimulation(dt); drawFrame(); updateHud(); requestAnimationFrame(loop); } let last = performance.now(); requestAnimationFrame(loop);",
     "function loop() { drawFrame(); } loop(); // renders once statically and stops"),
]


def build_forced_choice_exam_packs(seed: int = 20261216) -> Dict[str, List[Dict[str, Any]]]:
    """Build deterministic randomized A/B forced-choice packs for C6 (Taste), D3 (Crash), and F5.6.7.2 (Loop)."""
    rng = np.random.default_rng(int(seed))

    def _pack(
        raw_rows: Sequence[Tuple[str, str, str]],
        question: str,
        exam_key: str,
    ) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for item_id, good_snip, bad_snip in raw_rows:
            good_is_a = bool(int(rng.integers(0, 2)) == 0)
            opt_a, opt_b = (good_snip, bad_snip) if good_is_a else (bad_snip, good_snip)
            correct_letter = "A" if good_is_a else "B"
            wrong_letter = "B" if good_is_a else "A"
            prompt = (
                f"{question}\n\n"
                f"Option A:\n{opt_a}\n\n"
                f"Option B:\n{opt_b}\n\n"
                "Answer with ONLY a single letter (A or B):"
            )
            out.append({
                "id": item_id,
                "exam": exam_key,
                "prompt": prompt,
                "correct_letter": correct_letter,
                "wrong_letter": wrong_letter,
            })
        return out

    return {
        "C6": _pack(
            _EXAM_C6_TASTE_PAIRS_RAW,
            "Which CSS design option demonstrates clean dark-studio visual polish, strong legibility, and tasteful layout craft?",
            "C6",
        ),
        "D3": _pack(
            _EXAM_D3_CRASH_PAIRS_RAW,
            "Which JavaScript snippet avoids runtime crashes, null dereferences, and uncaught exceptions?",
            "D3",
        ),
        "F5.6.7.2": _pack(
            _EXAM_F5672_LOOP_PAIRS_RAW,
            "Which animation loop snippet properly starts and sustains a smooth, bounded-dt live requestAnimationFrame loop?",
            "F5.6.7.2",
        ),
    }


def verify_zero_probe_wording_overlap(
    exam_packs: Dict[str, List[Dict[str, Any]]],
    probe_prompts: Sequence[str],
    *,
    max_jaccard: float = 0.30,
) -> Dict[str, Any]:
    """Verify zero wording leakage between our 3 new behavioral exams and 40-Element / Depth-4 probe sentences."""
    stop = {"the", "and", "for", "with", "that", "this", "from", "into", "only", "option", "which", "answer", "letter", "single"}
    probe_sets = [
        {w for w in re.findall(r"[a-z]{3,}", str(p).lower()) if w not in stop}
        for p in probe_prompts
    ]
    max_obs = 0.0
    violations: List[Dict[str, Any]] = []
    total_items = 0
    for ekey, rows in exam_packs.items():
        for r in rows:
            total_items += 1
            ew = {w for w in re.findall(r"[a-z]{3,}", str(r["prompt"]).lower()) if w not in stop}
            for ps in probe_sets:
                if not ew or not ps:
                    continue
                j = len(ew & ps) / float(len(ew | ps))
                if j > max_obs:
                    max_obs = j
                if j > float(max_jaccard):
                    violations.append({"exam": ekey, "id": r["id"], "jaccard": round(j, 4)})
                    break
    return {
        "ok": len(violations) == 0,
        "total_items_checked": total_items,
        "max_jaccard_observed": round(max_obs, 4),
        "max_allowed_jaccard": float(max_jaccard),
        "violations": violations[:10],
    }


def build_disjoint_random_control_mask(
    target_masks_by_circuit: Dict[str, Dict[int, List[int]]],
    *,
    inter_dim: int,
    k_per_layer: int = 256,
    seed: int = 20261216,
) -> Dict[int, List[int]]:
    """Build exact matched-size k_per_layer RANDOM_CTRL strictly disjoint from ALL 5 target circuits on EVERY floor!"""
    rng = np.random.default_rng(int(seed))
    layers = sorted({li for m in target_masks_by_circuit.values() for li in m.keys()})
    out: Dict[int, List[int]] = {}
    for li in layers:
        forbidden: Set[int] = set()
        for m in target_masks_by_circuit.values():
            forbidden.update(int(x) for x in m.get(li, ()))
        pool = [i for i in range(int(inter_dim)) if i not in forbidden]
        if len(pool) < int(k_per_layer):
            raise ValueError(f"Layer {li}: only {len(pool)} disjoint neurons available for RANDOM_CTRL (need {k_per_layer})")
        chosen = sorted(int(x) for x in rng.choice(pool, size=int(k_per_layer), replace=False).tolist())
        if set(chosen) & forbidden:
            raise RuntimeError(f"RANDOM_CTRL overlap detected at layer {li}")
        out[li] = chosen
    return out


# ==============================================================================
# Reversible PyTorch Forward Pre-Hooks (0 Permanent Weight Edits!)
# ==============================================================================

class ReversibleMLPMeanAblationContext:
    """Reversible `mlp.down_proj` forward pre-hook performing clean mean-ablation on specified (layer -> idx) neurons."""

    def __init__(
        self,
        model: Any,
        layer_to_indices: Dict[int, Sequence[int]],
        mu_neutral: Any,
    ) -> None:
        self.model = model
        self.layer_to_indices = {int(k): [int(x) for x in v] for k, v in layer_to_indices.items() if len(v) > 0}
        self.mu_neutral = mu_neutral
        self._handles: List[Any] = []

    def __enter__(self) -> "ReversibleMLPMeanAblationContext":
        import torch

        layers = self.model.model.layers
        for li, idxs in self.layer_to_indices.items():
            dp = layers[li].mlp.down_proj
            dev = dp.weight.device
            dtype = dp.weight.dtype
            idx_t = torch.tensor(idxs, dtype=torch.long, device=dev)
            mu_np = np.asarray(self.mu_neutral[li, idxs], dtype=np.float32)
            mu_t = torch.tensor(mu_np, dtype=dtype, device=dev)

            def _make_hook(ix: Any, mv: Any):
                def _pre_hook(_mod: Any, inputs: Tuple[Any, ...]) -> Tuple[Any, ...]:
                    x = inputs[0].clone()
                    x[..., ix] = mv
                    return (x,) + inputs[1:]
                return _pre_hook

            self._handles.append(dp.register_forward_pre_hook(_make_hook(idx_t, mu_t)))
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        for h in self._handles:
            try:
                h.remove()
            except Exception as exc:
                logger.debug("Reversible hook removal note: %s", exc)
        self._handles.clear()


class ReversibleMLPBoostContext:
    """Reversible `mlp.down_proj` forward pre-hook applying mean-centered 1.35x directional boost on peak-8 top-32 neurons."""

    def __init__(
        self,
        model: Any,
        layer_to_indices: Dict[int, Sequence[int]],
        mu_neutral: Any,
        *,
        boost_scale: float = 1.35,
    ) -> None:
        self.model = model
        self.layer_to_indices = {int(k): [int(x) for x in v] for k, v in layer_to_indices.items() if len(v) > 0}
        self.mu_neutral = mu_neutral
        self.boost_scale = float(boost_scale)
        self._handles: List[Any] = []

    def __enter__(self) -> "ReversibleMLPBoostContext":
        import torch

        layers = self.model.model.layers
        sc = float(self.boost_scale)
        for li, idxs in self.layer_to_indices.items():
            dp = layers[li].mlp.down_proj
            dev = dp.weight.device
            dtype = dp.weight.dtype
            idx_t = torch.tensor(idxs, dtype=torch.long, device=dev)
            mu_np = np.asarray(self.mu_neutral[li, idxs], dtype=np.float32)
            mu_t = torch.tensor(mu_np, dtype=dtype, device=dev)

            def _make_hook(ix: Any, mv: Any, scale_v: float):
                def _pre_hook(_mod: Any, inputs: Tuple[Any, ...]) -> Tuple[Any, ...]:
                    x = inputs[0].clone()
                    x[..., ix] = mv + scale_v * (x[..., ix] - mv)
                    return (x,) + inputs[1:]
                return _pre_hook

            self._handles.append(dp.register_forward_pre_hook(_make_hook(idx_t, mu_t, sc)))
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        for h in self._handles:
            try:
                h.remove()
            except Exception as exc:
                logger.debug("Reversible hook removal note: %s", exc)
        self._handles.clear()


def sha256_model_weights_readonly(model: Any) -> str:
    """Deterministic streaming SHA-256 over all model parameter bytes (proves 0 permanent edits!)."""
    import torch

    h = hashlib.sha256()
    with torch.no_grad():
        for name, param in model.named_parameters():
            h.update(name.encode("utf-8"))
            arr = param.detach().to(device="cpu").contiguous().view(torch.uint8).numpy()
            h.update(arr.tobytes())
    return h.hexdigest()


# ==============================================================================
# Pre-Registered Brutally Honest Statistical Analysis (Pure NumPy, 1,000 Resamples)
# ==============================================================================

def paired_permutation_p_gt(
    a_vals: Sequence[float],
    b_vals: Sequence[float],
    *,
    n_resamples: int = 1000,
    seed: int = 20261216,
) -> float:
    """One-sided paired sign-flip permutation test for H1: mean(a_vals) > mean(b_vals)."""
    a = np.asarray(a_vals, dtype=np.float64)
    b = np.asarray(b_vals, dtype=np.float64)
    if a.size != b.size or a.size == 0:
        return 1.0
    diff = a - b
    obs = float(diff.mean())
    if obs <= 0.0:
        return 1.0
    rng = np.random.default_rng(int(seed))
    signs = rng.choice(np.array([-1.0, 1.0]), size=(int(n_resamples), diff.size))
    perm_means = (signs * diff[None, :]).mean(axis=1)
    exceed = int(np.sum(perm_means >= obs - 1e-12))
    return round((exceed + 1.0) / float(int(n_resamples) + 1), 6)


def bootstrap_crossover_p_gt_zero(
    x_on: Sequence[float],
    x_off: Sequence[float],
    y_on: Sequence[float],
    y_off: Sequence[float],
    *,
    n_resamples: int = 1000,
    seed: int = 20261216,
) -> Tuple[float, float]:
    """Bootstrap test for positive double-dissociation crossover:
    I = (mean(x_on) - mean(x_off)) + (mean(y_on) - mean(y_off)) > 0."""
    xa = np.asarray(x_on, dtype=np.float64)
    xb = np.asarray(x_off, dtype=np.float64)
    ya = np.asarray(y_on, dtype=np.float64)
    yb = np.asarray(y_off, dtype=np.float64)
    obs = float((xa.mean() - xb.mean()) + (ya.mean() - yb.mean()))
    if obs <= 0.0:
        return round(obs, 6), 1.0
    rng = np.random.default_rng(int(seed))
    n_x1, n_x2, n_y1, n_y2 = xa.size, xb.size, ya.size, yb.size
    le_zero = 0
    for _ in range(int(n_resamples)):
        s_xa = xa[rng.integers(0, n_x1, size=n_x1)].mean()
        s_xb = xb[rng.integers(0, n_x2, size=n_x2)].mean()
        s_ya = ya[rng.integers(0, n_y1, size=n_y1)].mean()
        s_yb = yb[rng.integers(0, n_y2, size=n_y2)].mean()
        if ((s_xa - s_xb) + (s_ya - s_yb)) <= 0.0:
            le_zero += 1
    p_val = (le_zero + 1.0) / float(int(n_resamples) + 1)
    return round(obs, 6), round(p_val, 6)


def compute_preregistered_causal_verdicts(
    condition_results: Dict[str, Dict[str, Any]],
    *,
    n_resamples: int = 1000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Evaluate the complete 7x6 Causal Matrix, paired 1,000-resample p-values, Double-Dissociation
    crossover tests, pre-registered per-circuit verdicts (VALIDATED / GREY / NOT_LICENSED), and Gate R0!"""
    if "BASELINE" not in condition_results or "RANDOM_CTRL" not in condition_results:
        raise ValueError("condition_results must contain BASELINE and RANDOM_CTRL")

    base = condition_results["BASELINE"]
    rand = condition_results["RANDOM_CTRL"]
    base_fluency = max(1e-6, float(base["FLUENCY"]["score"]))

    cond_to_target = {
        "KO_A3": "A3",
        "KO_B3": "B3",
        "KO_C6": "C6",
        "KO_D3": "D3",
        "KO_F5_6_7_2": "F5.6.7.2",
    }
    target_to_cond = {v: k for k, v in cond_to_target.items()}

    # Build 7x6 matrix (scores + drops vs BASELINE)
    matrix_7x6: Dict[str, Dict[str, Any]] = {}
    for cname in CORE_7_CONDITIONS:
        if cname not in condition_results:
            continue
        cobj = condition_results[cname]
        row: Dict[str, Any] = {}
        for ek in EXAM_5_KEYS:
            b_sc = float(base[ek]["score"])
            c_sc = float(cobj[ek]["score"])
            entry: Dict[str, Any] = {
                "score": round(c_sc, 6),
                "drop_vs_baseline": round(b_sc - c_sc, 6),
            }
            if "mean_margin" in cobj[ek]:
                b_m = float(base[ek]["mean_margin"])
                c_m = float(cobj[ek]["mean_margin"])
                entry["mean_margin"] = round(c_m, 6)
                entry["margin_drop_vs_baseline"] = round(b_m - c_m, 6)
            row[ek] = entry
        fl_sc = float(cobj["FLUENCY"]["score"])
        row["FLUENCY"] = {
            "score": round(fl_sc, 6),
            "ratio_vs_baseline": round(fl_sc / base_fluency, 6),
            "passes_85pct_guard": bool((fl_sc / base_fluency) >= 0.85),
        }
        matrix_7x6[cname] = row

    # Per-circuit pre-registered causal verdict
    circuit_verdicts: Dict[str, Dict[str, Any]] = {}
    gate_r0_causal_circuits: List[str] = []
    for idx_c, target in enumerate(TARGET_5_CIRCUITS):
        cname = target_to_cond[target]
        cobj = condition_results[cname]
        fl_ratio = float(cobj["FLUENCY"]["score"]) / base_fluency
        fl_ok = bool(fl_ratio >= 0.85)

        b_vec = np.asarray(base[target]["item_scores"], dtype=np.float64)
        c_vec = np.asarray(cobj[target]["item_scores"], dtype=np.float64)
        r_vec = np.asarray(rand[target]["item_scores"], dtype=np.float64)
        drop_c_vec = b_vec - c_vec
        drop_r_vec = b_vec - r_vec
        drop_on_acc = float(drop_c_vec.mean())
        drop_rand_acc = float(drop_r_vec.mean())
        p_acc = paired_permutation_p_gt(drop_c_vec, drop_r_vec, n_resamples=n_resamples, seed=seed + idx_c * 31)

        # Also check continuous log-prob margin for forced-choice exams (C6, D3, F5.6.7.2)
        has_margin = ("item_margins" in base[target]) and ("item_margins" in cobj[target])
        p_margin: Optional[float] = None
        drop_on_margin: Optional[float] = None
        drop_rand_margin: Optional[float] = None
        if has_margin:
            bm = np.asarray(base[target]["item_margins"], dtype=np.float64)
            cm = np.asarray(cobj[target]["item_margins"], dtype=np.float64)
            rm = np.asarray(rand[target]["item_margins"], dtype=np.float64)
            dm_c = bm - cm
            dm_r = bm - rm
            drop_on_margin = round(float(dm_c.mean()), 6)
            drop_rand_margin = round(float(dm_r.mean()), 6)
            p_margin = paired_permutation_p_gt(dm_c, dm_r, n_resamples=n_resamples, seed=seed + 500 + idx_c * 31)

        # Effective primary causal test: accuracy drop OR (for forced-choice) continuous margin drop at p < 0.05!
        beats_rand_acc = bool((drop_on_acc > drop_rand_acc) and (p_acc < 0.05))
        beats_rand_margin = bool(has_margin and (drop_on_margin is not None) and (drop_rand_margin is not None) and (drop_on_margin > drop_rand_margin) and (p_margin is not None) and (p_margin < 0.05))
        beats_rand = bool(beats_rand_acc or beats_rand_margin)

        # Specificity check: compare on-target normalized drop vs mean off-target normalized drop across other 4 exams
        off_drops = []
        for other_ek in EXAM_5_KEYS:
            if other_ek == target:
                continue
            b_o = float(base[other_ek]["score"])
            c_o = float(cobj[other_ek]["score"])
            off_drops.append(b_o - c_o)
        mean_off_drop = float(sum(off_drops) / max(1, len(off_drops)))

        # If accuracy dropped cleanly on target, compare accuracy drop vs mean off-target accuracy drop;
        # if only margin dropped on forced-choice, also check margin specificity among the 3 forced-choice exams!
        margin_specific = False
        if has_margin and beats_rand_margin:
            off_m_drops = []
            for other_ek in ("C6", "D3", "F5.6.7.2"):
                if other_ek != target and "mean_margin" in base[other_ek]:
                    off_m_drops.append(float(base[other_ek]["mean_margin"]) - float(cobj[other_ek]["mean_margin"]))
            mean_off_m = float(sum(off_m_drops) / max(1, len(off_m_drops))) if off_m_drops else 0.0
            margin_specific = bool((drop_on_margin or 0.0) > mean_off_m and abs(mean_off_drop) < 0.10)

        specific_to_target = bool(
            (beats_rand_acc and (drop_on_acc > mean_off_drop))
            or (not beats_rand_acc and margin_specific)
        )

        if fl_ok and beats_rand and specific_to_target:
            verdict = "VALIDATED"
            gate_r0_causal_circuits.append(target)
        elif fl_ok and beats_rand:
            verdict = "GREY"
            gate_r0_causal_circuits.append(target)
        else:
            verdict = "NOT_LICENSED"

        circuit_verdicts[target] = {
            "condition": cname,
            "verdict": verdict,
            "fluency_ratio_vs_baseline": round(fl_ratio, 6),
            "fluency_passes_85pct": fl_ok,
            "drop_on_target_acc": round(drop_on_acc, 6),
            "drop_random_ctrl_acc": round(drop_rand_acc, 6),
            "paired_perm_p_acc": p_acc,
            "drop_on_target_margin": drop_on_margin,
            "drop_random_ctrl_margin": drop_rand_margin,
            "paired_perm_p_margin": p_margin,
            "mean_off_target_acc_drop": round(mean_off_drop, 6),
            "beats_random_ctrl_p_lt_0_05": beats_rand,
            "specific_to_target_exam": specific_to_target,
        }

    # Double-Dissociation Crossover Tests
    dd_results: Dict[str, Any] = {}
    for p_idx, (cx, cy) in enumerate(DOUBLE_DISSOCIATION_PAIRS):
        kx = target_to_cond[cx]
        ky = target_to_cond[cy]
        # Normalized item drops (accuracy)
        dx_on = np.asarray(base[cx]["item_scores"], dtype=np.float64) - np.asarray(condition_results[kx][cx]["item_scores"], dtype=np.float64)
        dx_off = np.asarray(base[cy]["item_scores"], dtype=np.float64) - np.asarray(condition_results[kx][cy]["item_scores"], dtype=np.float64)
        dy_on = np.asarray(base[cy]["item_scores"], dtype=np.float64) - np.asarray(condition_results[ky][cy]["item_scores"], dtype=np.float64)
        dy_off = np.asarray(base[cx]["item_scores"], dtype=np.float64) - np.asarray(condition_results[ky][cx]["item_scores"], dtype=np.float64)
        inter_acc, p_dd_acc = bootstrap_crossover_p_gt_zero(dx_on, dx_off, dy_on, dy_off, n_resamples=n_resamples, seed=seed + 900 + p_idx * 17)
        acc_dd_ok = bool(dx_on.mean() > dx_off.mean() and dy_on.mean() > dy_off.mean() and p_dd_acc < 0.05)

        # Margin-level crossover when both cx & cy are forced-choice exams
        margin_dd: Optional[Dict[str, Any]] = None
        if "item_margins" in base[cx] and "item_margins" in base[cy]:
            mx_on = np.asarray(base[cx]["item_margins"], dtype=np.float64) - np.asarray(condition_results[kx][cx]["item_margins"], dtype=np.float64)
            mx_off = np.asarray(base[cy]["item_margins"], dtype=np.float64) - np.asarray(condition_results[kx][cy]["item_margins"], dtype=np.float64)
            my_on = np.asarray(base[cy]["item_margins"], dtype=np.float64) - np.asarray(condition_results[ky][cy]["item_margins"], dtype=np.float64)
            my_off = np.asarray(base[cx]["item_margins"], dtype=np.float64) - np.asarray(condition_results[ky][cx]["item_margins"], dtype=np.float64)
            inter_m, p_dd_m = bootstrap_crossover_p_gt_zero(mx_on, mx_off, my_on, my_off, n_resamples=n_resamples, seed=seed + 1100 + p_idx * 17)
            margin_dd = {
                "ko_x_margin_drop_on_x": round(float(mx_on.mean()), 6),
                "ko_x_margin_drop_on_y": round(float(mx_off.mean()), 6),
                "ko_y_margin_drop_on_y": round(float(my_on.mean()), 6),
                "ko_y_margin_drop_on_x": round(float(my_off.mean()), 6),
                "crossover_interaction_margin": inter_m,
                "bootstrap_p_margin": p_dd_m,
                "double_dissociation_proven_margin": bool(mx_on.mean() > mx_off.mean() and my_on.mean() > my_off.mean() and p_dd_m < 0.05),
            }

        proven = bool(acc_dd_ok or (margin_dd is not None and margin_dd["double_dissociation_proven_margin"]))
        dd_results[f"{cx}_x_{cy}"] = {
            "ko_x_acc_drop_on_x": round(float(dx_on.mean()), 6),
            "ko_x_acc_drop_on_y": round(float(dx_off.mean()), 6),
            "ko_y_acc_drop_on_y": round(float(dy_on.mean()), 6),
            "ko_y_acc_drop_on_x": round(float(dy_off.mean()), 6),
            "crossover_interaction_acc": inter_acc,
            "bootstrap_p_acc": p_dd_acc,
            "double_dissociation_proven_acc": acc_dd_ok,
            "margin_crossover": margin_dd,
            "DOUBLE_DISSOCIATION_PROVEN": proven,
        }

    # Optional directional boost summary
    boost_summary: Dict[str, Any] = {}
    for bname, target in (("BOOST_B3", "B3"), ("BOOST_C6", "C6")):
        if bname in condition_results:
            bo = condition_results[bname]
            b_sc = float(base[target]["score"])
            n_sc = float(bo[target]["score"])
            entry_b: Dict[str, Any] = {
                "target": target,
                "baseline_score": round(b_sc, 6),
                "boosted_score": round(n_sc, 6),
                "delta_score": round(n_sc - b_sc, 6),
                "fluency_ratio_vs_baseline": round(float(bo["FLUENCY"]["score"]) / base_fluency, 6),
            }
            if "mean_margin" in bo[target]:
                entry_b["baseline_margin"] = round(float(base[target]["mean_margin"]), 6)
                entry_b["boosted_margin"] = round(float(bo[target]["mean_margin"]), 6)
                entry_b["delta_margin"] = round(float(bo[target]["mean_margin"]) - float(base[target]["mean_margin"]), 6)
            boost_summary[bname] = entry_b

    gate_r0_passed = bool(len(gate_r0_causal_circuits) >= 2)
    return {
        "matrix_7x6": matrix_7x6,
        "circuit_verdicts": circuit_verdicts,
        "double_dissociations": dd_results,
        "boost_checks": boost_summary,
        "gate_r0_unlock_r1": {
            "required_causal_circuits_p_lt_0_05": 2,
            "observed_causal_circuits_count": len(gate_r0_causal_circuits),
            "observed_causal_circuits": gate_r0_causal_circuits,
            "validated_specific_count": sum(1 for v in circuit_verdicts.values() if v["verdict"] == "VALIDATED"),
            "grey_shared_count": sum(1 for v in circuit_verdicts.values() if v["verdict"] == "GREY"),
            "not_licensed_count": sum(1 for v in circuit_verdicts.values() if v["verdict"] == "NOT_LICENSED"),
            "gate_r0_passed": gate_r0_passed,
            "decision": "GO_LAUNCH_WAVE_R1" if gate_r0_passed else "STOP_AT_WAVE_R0_REPORT_HONESTLY",
        },
    }
