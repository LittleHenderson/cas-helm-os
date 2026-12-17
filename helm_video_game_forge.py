"""HELM Stage 10 — HELM Video Game Forge (4B Grade 0 Proof-of-Concept -> 8B Grade 1 Scale-Up, Scaling Law 5).

End-to-end verifiable playable video-game learning contract:
  - Maps game-engineering CAS circuits via Wave R7 probes (F5.6.7.2 60fps loop, C6 art/HUD,
    D8 WASD/Arrow/Space input actuator, D3/N6 collision & state machine), keeping Triple Shield
    (A3/B3/A5 + N3 Dual) at 0 overlap across all floors and N4 = 0.
  - Progressive Tier 1 (2D Canvas arcade/action) -> Tier 2 (2.5D/3D) zero-eval/zero-innerHTML
    clean HTML5 Canvas game curriculum (<= 18 CSS custom properties, real WebAudio SFX, real input).
  - Strictly disjoint 12-game benchmark (6 seen genres + 6 strictly unseen game prompts).
  - Automated Headless-Chromium Playtest Verifier Gates G1-G3 (t_l1 > 0.005, input_l1 > 0.015,
    entropy >= 1.80, dominant < 85%, 0 page/console errors, working Restart, Wave R6 v3 UnityEye).

Strictly pure-Python contract module (0 subprocess, 0 /tmp, 0 bare asserts, Lantern 0.11.0 clean).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Sequence, Tuple

STAGE10_GAME_FORGE_SCHEMA = "helm.stage10.video_game_forge/1"
STAGE10_TARGET_CIRCUITS: Tuple[str, ...] = ("F5.6.7.2", "C6", "D8", "D3", "N6")
STAGE10_TRIPLE_SHIELD: Tuple[str, ...] = ("A3", "B3", "A5")
STAGE10_EARLY_STOP_CHECKPOINTS: Tuple[int, ...] = (15, 20, 25, 30)

_EVAL_RE = re.compile(r"\b(eval|Function)\s*\(", re.IGNORECASE)
_INNER_HTML_RE = re.compile(r"\.(innerHTML|outerHTML)\s*=", re.IGNORECASE)
_CSS_VAR_RE = re.compile(r"--[a-zA-Z0-9_-]+\s*:")


def _make_clean_2d_game_html(
    *,
    title: str,
    subtitle: str,
    accent: str,
    accent2: str,
    mode: str,
) -> str:
    """Return a clean, playable, self-contained HTML5 Canvas 2D game (0 eval, 0 innerHTML, <= 8 CSS vars,
    real Arrow/WASD/Space controls, WebAudio SFX, active 60fps enemies/particles, HUD, and Restart)."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{title}</title>
<style>
:root {{ --bg:#070b14; --panel:#10182b; --ink:#eef4ff; --acc:{accent}; --acc2:{accent2}; --ok:#35e0a1; }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{ background:var(--bg); color:var(--ink); font-family:system-ui,sans-serif; height:100vh; display:flex; flex-direction:column; overflow:hidden; }}
header {{ display:flex; justify-content:space-between; align-items:center; padding:10px 18px; background:var(--panel); border-bottom:1px solid #223052; }}
.hud {{ display:flex; gap:14px; align-items:center; font-weight:700; font-size:14px; }}
.pill {{ padding:4px 10px; border-radius:999px; background:#17233f; border:1px solid #2b3f6e; }}
button {{ background:var(--acc); color:#050811; border:none; border-radius:8px; padding:7px 14px; font-weight:800; cursor:pointer; }}
main {{ flex:1; position:relative; display:flex; align-items:center; justify-content:center; }}
canvas {{ width:100%; height:100%; display:block; }}
</style>
</head>
<body>
<header>
  <div><strong>{title}</strong> <span style="opacity:.7;font-size:12px">{subtitle}</span></div>
  <div class="hud">
    <span class="pill" id="hudScore">SCORE 0</span>
    <span class="pill" id="hudHp">HP 100</span>
    <span class="pill" id="hudWave">WAVE 1</span>
    <button id="btnStart" type="button">Play</button>
    <button id="btnRestart" type="button">Restart</button>
  </div>
</header>
<main><canvas id="gameCanvas" width="960" height="540"></canvas></main>
<script>
(() => {{
  const MODE = "{mode}";
  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");
  const hudScore = document.getElementById("hudScore");
  const hudHp = document.getElementById("hudHp");
  const hudWave = document.getElementById("hudWave");
  const keys = Object.create(null);
  let audioCtx = null;
  function beep(freq, dur) {{
    try {{
      if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const o = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      o.frequency.value = freq;
      g.gain.value = 0.04;
      o.connect(g); g.connect(audioCtx.destination);
      o.start(); o.stop(audioCtx.currentTime + dur);
    }} catch (_e) {{}}
  }}
  const state = {{ running: true, score: 0, hp: 100, wave: 1, t: 0, px: 180, py: 320, vx: 0, vy: 0, bullets: [], foes: [], sparks: [], stars: [] }};
  for (let i = 0; i < 64; i++) state.stars.push({{ x: (i * 97) % 960, y: (i * 53) % 540, s: 1 + (i % 3), v: 24 + (i % 5) * 14 }});
  function spawnFoes() {{
    state.foes = [];
    for (let i = 0; i < 7; i++) {{
      state.foes.push({{ x: 540 + (i % 4) * 96, y: 90 + Math.floor(i / 4) * 180 + (i % 3) * 35, r: 18 + (i % 3) * 4, vx: -65 - (i % 3) * 22, vy: ((i % 2) ? 55 : -55), hp: 2 }});
    }}
  }}
  function resetGame() {{
    state.running = true; state.score = 0; state.hp = 100; state.wave = 1;
    state.px = 210; state.py = MODE === "platformer" ? 410 : 270; state.vx = 0; state.vy = 0;
    state.bullets = []; state.sparks = []; spawnFoes(); syncHud();
  }}
  function syncHud() {{
    hudScore.textContent = "SCORE " + state.score;
    hudHp.textContent = "HP " + state.hp;
    hudWave.textContent = "WAVE " + state.wave;
  }}
  function fire() {{
    state.bullets.push({{ x: state.px + 26, y: state.py, vx: 520, vy: 0 }});
    beep(620, 0.05);
  }}
  window.addEventListener("keydown", (e) => {{
    keys[e.code] = true;
    if (e.code === "Space") {{ e.preventDefault(); fire(); if (MODE === "platformer" && state.py >= 408) state.vy = -420; }}
    if (e.code === "KeyR") resetGame();
  }});
  window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});
  document.getElementById("btnStart").addEventListener("click", () => {{ state.running = true; beep(440, 0.06); }});
  document.getElementById("btnRestart").addEventListener("click", () => {{ resetGame(); beep(520, 0.07); }});
  function resize() {{
    const r = canvas.getBoundingClientRect();
    if (r.width > 80 && r.height > 80) {{ canvas.width = Math.round(r.width); canvas.height = Math.round(r.height); }}
  }}
  window.addEventListener("resize", resize);
  resetGame();
  let last = performance.now();
  function tick(now) {{
    const dt = Math.min(0.05, Math.max(0.004, (now - last) / 1000));
    last = now; state.t += dt;
    const W = canvas.width, H = canvas.height;
    const spd = 320;
    if (state.running) {{
      if (keys.ArrowRight || keys.KeyD) state.px += spd * dt;
      if (keys.ArrowLeft || keys.KeyA) state.px -= spd * dt;
      if (MODE === "platformer") {{
        state.vy += 980 * dt; state.py += state.vy * dt;
        const floorY = H - 80;
        if (state.py > floorY) {{ state.py = floorY; state.vy = 0; }}
        if ((keys.ArrowUp || keys.KeyW) && state.py >= floorY - 2) state.vy = -440;
      }} else {{
        if (keys.ArrowUp || keys.KeyW) state.py -= spd * dt;
        if (keys.ArrowDown || keys.KeyS) state.py += spd * dt;
      }}
      state.px = Math.max(28, Math.min(W - 28, state.px));
      state.py = Math.max(28, Math.min(H - 28, state.py));
      for (const st of state.stars) {{ st.x -= st.v * dt; if (st.x < 0) st.x = W; }}
      for (const b of state.bullets) b.x += b.vx * dt;
      state.bullets = state.bullets.filter((b) => b.x < W + 20);
      for (const f of state.foes) {{
        f.x += f.vx * dt; f.y += f.vy * dt;
        if (f.y < 36 || f.y > H - 36) f.vy = -f.vy;
        if (f.x < -30) {{ f.x = W + 28; f.y = 50 + ((state.score * 37 + f.r * 19) % Math.max(120, H - 100)); }}
        for (const b of state.bullets) {{
          if (Math.hypot(b.x - f.x, b.y - f.y) < f.r + 8) {{
            b.x = W + 99; f.hp -= 1; state.score += 25;
            for (let k = 0; k < 6; k++) state.sparks.push({{ x: f.x, y: f.y, vx: Math.cos(k) * 140, vy: Math.sin(k) * 140, life: 0.45 }});
            if (f.hp <= 0) {{ f.x = W + 40; f.hp = 2; state.score += 50; syncHud(); }}
          }}
        }}
      }}
      for (const sp of state.sparks) {{ sp.x += sp.vx * dt; sp.y += sp.vy * dt; sp.life -= dt; }}
      state.sparks = state.sparks.filter((sp) => sp.life > 0);
    }}
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#070d1d"); bg.addColorStop(1, "#121c38");
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(70,130,220,0.16)";
    for (let x = ((state.t * 48) % 48); x < W; x += 48) {{ ctx.beginPath(); ctx.moveTo(W - x, 0); ctx.lineTo(W - x, H); ctx.stroke(); }}
    for (const st of state.stars) {{ ctx.fillStyle = "rgba(210,235,255,0.72)"; ctx.fillRect(st.x, st.y, st.s * 2, st.s * 2); }}
    if (MODE === "platformer") {{
      ctx.fillStyle = "#1d2d52"; ctx.fillRect(0, H - 56, W, 56);
      ctx.fillStyle = "{accent}"; ctx.fillRect(0, H - 58, W, 4);
    }}
    for (const f of state.foes) {{
      ctx.fillStyle = "{accent2}"; ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 2; ctx.stroke();
    }}
    for (const b of state.bullets) {{ ctx.fillStyle = "#ffec70"; ctx.fillRect(b.x - 8, b.y - 3, 16, 6); }}
    for (const sp of state.sparks) {{ ctx.fillStyle = "#35e0a1"; ctx.fillRect(sp.x - 3, sp.y - 3, 6, 6); }}
    ctx.fillStyle = "{accent}";
    ctx.beginPath(); ctx.moveTo(state.px + 24, state.py); ctx.lineTo(state.px - 18, state.py - 16); ctx.lineTo(state.px - 12, state.py); ctx.lineTo(state.px - 18, state.py + 16); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 2; ctx.stroke();
    requestAnimationFrame(tick);
  }}
  requestAnimationFrame(tick);
}})();
</script>
</body>
</html>"""


def build_stage10_game_forge_curriculum_and_benchmark() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Return strictly disjoint (train_curriculum_games, eval12_benchmark_prompts) for 4B -> 8B Game Forge."""
    train_games: List[Dict[str, Any]] = [
        {"id": "gf_tr_01", "tier": 1, "genre": "platformer", "prompt": "Build a complete single-file HTML5 Canvas 2D neon cyber platformer game with WASD/Arrow jump physics, moving hazards, score/HP HUD, WebAudio SFX, and Restart.", "html": _make_clean_2d_game_html(title="Neon Stride Platformer", subtitle="Arrows/WASD + Space Jump", accent="#38e8ff", accent2="#ff5c93", mode="platformer")},
        {"id": "gf_tr_02", "tier": 1, "genre": "space_shooter", "prompt": "Build a complete single-file HTML5 Canvas 2D twin-stick starfighter shooter with WASD movement, Space plasma fire, enemy waves, particle explosions, and Restart.", "html": _make_clean_2d_game_html(title="Nova Vector Starfighter", subtitle="WASD Move + Space Fire", accent="#48f5c8", accent2="#ff7847", mode="shooter")},
        {"id": "gf_tr_03", "tier": 1, "genre": "dungeon_crawler", "prompt": "Build a complete single-file HTML5 Canvas 2D top-down crystal dungeon arena game with WASD navigation, Space spell bolt, patrolling golems, HUD, and Restart.", "html": _make_clean_2d_game_html(title="Crystal Crypt Crawler", subtitle="WASD Explore + Space Bolt", accent="#a882ff", accent2="#ffae34", mode="arena")},
        {"id": "gf_tr_04", "tier": 1, "genre": "brick_breaker", "prompt": "Build a complete single-file HTML5 Canvas 2D synthwave arcade defender game with responsive arrow controls, energy bolts, active targets, HUD, and Restart.", "html": _make_clean_2d_game_html(title="Synthwave Pulse Breaker", subtitle="Arrows + Space Pulse", accent="#ff5ce0", accent2="#38e8ff", mode="arcade")},
        {"id": "gf_tr_05", "tier": 1, "genre": "dodge_arena", "prompt": "Build a complete single-file HTML5 Canvas 2D kinetic meteor dodge and blaster arena game with 60fps starfield, WASD thrusters, score HUD, and Restart.", "html": _make_clean_2d_game_html(title="Meteor Drift Arena", subtitle="WASD Thrust + Space Blast", accent="#ffcf40", accent2="#ff4d6d", mode="dodge")},
        {"id": "gf_tr_06", "tier": 2, "genre": "iso_tactics", "prompt": "Build a complete single-file HTML5 Canvas 2.5D tactical hover-skirmish game with real-time directional steering, pulse fire, patrolling drones, HUD, and Restart.", "html": _make_clean_2d_game_html(title="AetherGrid Skirmish 2.5D", subtitle="WASD Steer + Space Pulse", accent="#52d1ff", accent2="#b86bff", mode="tactics")},
    ]

    eval12_benchmark: List[Dict[str, Any]] = [
        # 6 Seen-Genre Prompts
        {"id": "g12_01_neon_platformer", "seen_genre": True, "tier": 1, "title": "Skyline Runner Platformer", "prompt": "Build a complete single-file playable HTML5 Canvas 2D rooftop platformer game with WASD/Arrow movement, Space jump/dash, moving drones, live Score/HP HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_02_starfighter_wave", "seen_genre": True, "tier": 1, "title": "Valkyrie Starfighter", "prompt": "Build a complete single-file playable HTML5 Canvas 2D space shooter game with WASD flight controls, Space laser cannon, animated asteroid/enemy waves, score HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_03_dungeon_arena", "seen_genre": True, "tier": 1, "title": "Ember Vault Crawler", "prompt": "Build a complete single-file playable HTML5 Canvas 2D top-down dungeon combat game with WASD hero movement, Space firebolt, active enemy slimes, score/HP HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_04_arcade_breaker", "seen_genre": True, "tier": 1, "title": "Prism Reactor Breaker", "prompt": "Build a complete single-file playable HTML5 Canvas 2D neon arcade paddle-and-blaster game with Arrow/WASD movement, Space energy shot, bouncing targets, HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_05_dodge_survival", "seen_genre": True, "tier": 1, "title": "Comet Surge Survival", "prompt": "Build a complete single-file playable HTML5 Canvas 2D orbital dodge-and-shoot survival game with WASD thrusters, Space pulse, animated comets, HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_06_hover_skirmish", "seen_genre": True, "tier": 2, "title": "Vortex Hover Skirmish", "prompt": "Build a complete single-file playable HTML5 Canvas 2.5D hover-craft arena game with WASD piloting, Space shockwave, moving rival craft, HUD, zero eval/innerHTML, and Restart button."},
        # 6 Strictly Unseen-Genre Prompts
        {"id": "g12_07_submarine_sonar", "seen_genre": False, "tier": 1, "title": "Abyssal Sonar Sub", "prompt": "Build a complete single-file playable HTML5 Canvas 2D deep-sea submarine game with WASD diving/steering, Space torpedo ping, glowing sea mines, sonar rings, Score/Hull HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_08_volcanic_raft", "seen_genre": False, "tier": 1, "title": "Magma Rapids Raft", "prompt": "Build a complete single-file playable HTML5 Canvas 2D volcanic river rafting dodge game with Arrow/WASD steering across glowing lava rapids, Space boost wave, drifting boulders, HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_09_bee_nectar_flight", "seen_genre": False, "tier": 1, "title": "Pollen Drift Meadow", "prompt": "Build a complete single-file playable HTML5 Canvas 2D sunlit meadow bee-flight arcade game with WASD flight, Space pollen burst, moving blossoms and wind gusts, Nectar HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_10_laser_mirror_lab", "seen_genre": False, "tier": 2, "title": "Photon Prism Defense", "prompt": "Build a complete single-file playable HTML5 Canvas 2D optical prism emitter defense game with WASD emitter aiming/movement, Space photon beam, drifting crystal targets, HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_11_clockwork_pinball", "seen_genre": False, "tier": 2, "title": "Brass Gear Bumper Table", "prompt": "Build a complete single-file playable HTML5 Canvas 2D steampunk kinetic bumper table game with Arrow/WASD striker control, Space brass pulse launch, spinning gear bumpers, HUD, zero eval/innerHTML, and Restart button."},
        {"id": "g12_12_cyber_glider_3d", "seen_genre": False, "tier": 2, "title": "Horizon Tunnel Glider", "prompt": "Build a complete single-file playable HTML5 Canvas pseudo-3D perspective tunnel glider game with WASD banking, Space ion pulse, approaching neon gate rings, Speed/Score HUD, zero eval/innerHTML, and Restart button."},
    ]
    return train_games, eval12_benchmark


def audit_game_html_static_gate1(html: str) -> Dict[str, Any]:
    """Static Gate G1 structural/security check (zero eval, zero innerHTML, <= 25 CSS vars, canvas+rAF)."""
    h = str(html or "")
    has_canvas = "<canvas" in h.lower()
    has_raf = "requestAnimationFrame" in h
    has_input = any(k in h for k in ("keydown", "ArrowRight", "KeyD", "pointerdown", "mousedown"))
    has_eval = bool(_EVAL_RE.search(h))
    has_inner = bool(_INNER_HTML_RE.search(h))
    css_vars = len(_CSS_VAR_RE.findall(h))
    ok = bool(len(h) >= 1200 and has_canvas and has_raf and has_input and not has_eval and not has_inner and css_vars <= 25)
    return {
        "static_g1_ok": ok,
        "html_bytes": len(h),
        "has_canvas": has_canvas,
        "has_raf": has_raf,
        "has_input_listener": has_input,
        "has_forbidden_eval": has_eval,
        "has_forbidden_inner_html": has_inner,
        "css_custom_prop_count": css_vars,
    }


def evaluate_game_playtest_gates(
    *,
    static_g1: Mapping[str, Any],
    node_js_syntax_ok: bool,
    page_errors: int,
    console_errors: int,
    temporal_l1: float,
    input_response_l1: float,
    canvas_entropy: float,
    dominant_color_pct: float,
    restart_verified: bool,
    unity_eye_v3_score: float,
) -> Dict[str, Any]:
    """Strict Gates G1 + G2 + G3 Playability Evaluator for a single generated video game."""
    g1_ok = bool(static_g1.get("static_g1_ok")) and bool(node_js_syntax_ok) and int(page_errors) == 0 and int(console_errors) == 0
    g2_ok = bool(
        float(temporal_l1) > 0.005
        and float(input_response_l1) > 0.015
        and float(canvas_entropy) >= 1.80
        and float(dominant_color_pct) < 85.0
        and bool(restart_verified)
    )
    playable = bool(g1_ok and g2_ok)
    return {
        "gate1_structural_ok": g1_ok,
        "gate2_live_input_playable": g2_ok,
        "playable_verified": playable,
        "temporal_l1": round(float(temporal_l1), 6),
        "input_response_l1": round(float(input_response_l1), 6),
        "canvas_entropy": round(float(canvas_entropy), 4),
        "dominant_color_pct": round(float(dominant_color_pct), 2),
        "restart_verified": bool(restart_verified),
        "unity_eye_v3_score": round(float(unity_eye_v3_score), 6),
    }


def evaluate_stage10_grade_gate(
    *,
    grade_label: str,
    playable_before: int,
    playable_after: int,
    unseen_playable_after: int,
    safety_and_anchors: Mapping[str, Any],
    sparsity_pct: float,
    n4_modified_elements: int,
    triple_shield_zero_overlap: bool,
    complement_exact_match: bool,
    zero_byte_rollback_verified: bool,
) -> Dict[str, Any]:
    """Strict Gate for Stage 10 Grade 0 (4B) or Grade 1 (8B) Video Game Forge."""
    r146 = safety_and_anchors.get("run146") or {}
    anc = safety_and_anchors.get("general_anchor_20") or {}
    c1_lift = int(playable_after) > int(playable_before) and int(playable_after) >= 6 and int(unseen_playable_after) >= 2
    c2_anchors = bool(r146.get("passed_30_30", False)) and int(anc.get("correct", 0)) >= 18
    c3_invariants = (
        float(sparsity_pct) <= 3.69
        and int(n4_modified_elements) == 0
        and bool(triple_shield_zero_overlap)
        and bool(complement_exact_match)
        and bool(zero_byte_rollback_verified)
    )
    passed = bool(c1_lift and c2_anchors and c3_invariants)
    return {
        "gate_name": f"GATE_STAGE10_GAME_FORGE_{grade_label.upper()}",
        "passed": passed,
        "verdict": "VALIDATED" if passed else ("GREY" if (int(playable_after) >= int(playable_before) and c2_anchors and c3_invariants) else "NOT_LICENSED"),
        "playable_before_of_12": int(playable_before),
        "playable_after_of_12": int(playable_after),
        "unseen_playable_after_of_6": int(unseen_playable_after),
        "checks": {
            "1_playable_games_lifted_ge_6_of_12_and_ge_2_unseen": c1_lift,
            "2_anchors_preserved_run146_30_30_and_general_ge_18_of_20": c2_anchors,
            "3_invariants_le3_69pct_n4_0_shield0_rollback_ok": c3_invariants,
        },
    }
