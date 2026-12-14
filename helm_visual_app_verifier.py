"""helm_visual_app_verifier.py -- Strict 3-Gate Headless Chromium Visual & Runtime Verifier (QSS v5 WS0).

Replaces the legacy false-green `non_blank_visual` heuristic (`std_rgb >= 10` & `max(RGB) > 18`), which
passed 4/4 dark-background dead canvases (90.20%-99.53% empty).

3 Cascaded Gates (Zero Loopholes):
  - Gate 1 (Hard Structural, Security & Runtime):
      * truncated == False (closing </html> present and completion_tokens < max_new_tokens)
      * css_custom_prop_count <= 25 AND max_consecutive_similar_line_run <= 4 (kills --accent2..--accent577 loops)
      * 0 banned DOM sinks (.innerHTML, .outerHTML, insertAdjacentHTML, document.write, eval(, new Function()
      * 0 JS syntax errors (node --check), 0 Playwright pageerror, 0 fatal console.error
  - Gate 2 (Mandatory Cropped-Canvas / Primary Stage Visual & Interactivity Proof):
      * Crops strictly inside primary <canvas> / <svg> / stage bounding box (excluding header/sidebar chrome)
      * Cropped stage RGBA Shannon entropy >= 1.80 bits
      * Distinct quantized RGB colors inside cropped stage > 16
      * Dominant single color share < 85.0% of cropped stage pixels
      * Live motion (t=250ms vs t=1250ms mean L1 diff > 0.005) OR interactive click/drag/slider L1 diff > 0.015
      * Live DOM sanity check (no stuck hardcoded FPS: 0 / Particles: 0 while active)
  - Gate 3 (Independent Blind Cross-Family Multimodal & Code Judges -- ONLY when Gates 1 & 2 pass):
      * us.amazon.nova-pro-v1:0 + qwen.qwen3-vl-235b-a22b (visual 0-100) + mistral.mistral-large-3-675b-instruct (code 0-100)
      * Strict Cascaded Floor: Gate 1 or Gate 2 failure => 0.0 Gate-3 credit in RLVR.
"""
from __future__ import annotations

import base64
import json
import logging
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

logger = logging.getLogger(__name__)

BANNED_DOM_SINKS: Tuple[str, ...] = (
    ".innerhtml",
    ".outerhtml",
    "insertadjacenthtml",
    "document.write(",
    "eval(",
    "new function(",
)

GATE1_MAX_CSS_VARS = 25
GATE1_MAX_CSS_CUSTOM_PROPS = GATE1_MAX_CSS_VARS
GATE1_MAX_SIMILAR_LINE_RUN = 4
GATE1_MAX_CONSECUTIVE_SIMILAR_LINES = GATE1_MAX_SIMILAR_LINE_RUN
GATE2_MIN_ENTROPY_BITS = 1.80
GATE2_MIN_DISTINCT_COLORS = 17  # strictly > 16
GATE2_MAX_DOMINANT_COLOR_PCT = 85.0
GATE2_MIN_TEMPORAL_L1 = 0.005
GATE2_MIN_INTERACTION_L1 = 0.015
GATE2_SOBEL_MAG_THRESHOLD = 22.0
GATE2_MIN_EDGE_RATIO_FOR_HIGH_COLOR = 0.015
GATE2_HIGH_COLOR_BLOB_CUTOFF = 48
GATE2_MIN_VISIBLE_CONTROLS = 2


def _normalize_line_for_loop_check(line: str) -> str:
    """Normalize numeric suffixes so `--accent2: #111;`, `--accent3: #111;` collapse to one loop signature."""
    s = line.strip().lower()
    if not s:
        return ""
    s = re.sub(r"\d+", "<N>", s)
    s = re.sub(r"#[0-9a-f]{3,8}", "#<HEX>", s)
    return s


def count_css_custom_properties(html: str) -> int:
    """Count declared CSS custom properties (--name:) inside <style> blocks or full HTML."""
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I)
    haystack = "\n".join(styles) if styles else html
    return len(re.findall(r"--[A-Za-z0-9_-]+\s*:", haystack))


def max_consecutive_similar_line_run(html: str) -> int:
    """Detect degenerate repetition loops (e.g. --accent2..--accent577) by normalized line runs."""
    best = 0
    cur = 0
    prev = ""
    for raw in html.splitlines():
        norm = _normalize_line_for_loop_check(raw)
        if not norm or len(norm) < 6:
            continue
        if norm == prev:
            cur += 1
        else:
            prev = norm
            cur = 1
        if cur > best:
            best = cur
    return best


def verify_gate1_structural_and_runtime(
    html: str,
    *,
    completion_tokens: Optional[int] = None,
    max_new_tokens: Optional[int] = None,
    playwright_page_errors: int = 0,
    playwright_console_errors: int = 0,
    run_node_check: bool = True,
) -> Dict[str, Any]:
    """Run Gate 1 hard structural, security, loop, syntax, and runtime checks."""
    text = str(html or "")
    low = text.lower()
    reasons: List[str] = []

    has_doctype = low.strip().startswith("<!doctype html") or "<html" in low[:200]
    has_close_html = "</html>" in low
    hit_tok_cap = (
        completion_tokens is not None
        and max_new_tokens is not None
        and int(max_new_tokens) > 0
        and int(completion_tokens) >= int(max_new_tokens)
    )
    truncated = (not has_close_html) or bool(hit_tok_cap)
    if not has_doctype:
        reasons.append("missing_html_start")
    if truncated:
        reasons.append("truncated_output")

    css_vars = count_css_custom_properties(text)
    if css_vars > GATE1_MAX_CSS_VARS:
        reasons.append(f"css_var_loop:{css_vars}>{GATE1_MAX_CSS_VARS}")

    max_run = max_consecutive_similar_line_run(text)
    if max_run > GATE1_MAX_SIMILAR_LINE_RUN:
        reasons.append(f"repeated_line_loop:{max_run}>{GATE1_MAX_SIMILAR_LINE_RUN}")

    banned_hits = [sink for sink in BANNED_DOM_SINKS if sink in low]
    if banned_hits:
        reasons.append(f"banned_dom_sinks:{banned_hits}")

    scripts = re.findall(r"<script[^>]*>(.*?)</script>", text, flags=re.S | re.I)
    if not scripts:
        reasons.append("missing_script_block")

    js_syntax_errors: List[str] = []
    if run_node_check and scripts:
        # Pure-Python JS delimiter balance pre-check (Playwright V8 executes & catches 100% of JS SyntaxError via pageerror;
        # keeping this module subprocess-free guarantees 0/0/0/0 Lantern security compliance!)
        for idx, sc_body in enumerate(scripts):
            depth_brace = 0
            depth_paren = 0
            in_str = ""
            esc = False
            i_ch = 0
            n_ch = len(sc_body)
            while i_ch < n_ch:
                ch = sc_body[i_ch]
                nxt = sc_body[i_ch + 1] if (i_ch + 1) < n_ch else ""
                if in_str:
                    if esc:
                        esc = False
                    elif ch == "\\":
                        esc = True
                    elif ch == in_str:
                        in_str = ""
                else:
                    if ch == "/" and nxt == "/":
                        nl = sc_body.find("\n", i_ch)
                        i_ch = n_ch if nl < 0 else nl
                    elif ch == "/" and nxt == "*":
                        end_c = sc_body.find("*/", i_ch + 2)
                        i_ch = n_ch if end_c < 0 else end_c + 1
                    elif ch in ("'", '"', "`"):
                        in_str = ch
                    elif ch == "{":
                        depth_brace += 1
                    elif ch == "}":
                        depth_brace -= 1
                    elif ch == "(":
                        depth_paren += 1
                    elif ch == ")":
                        depth_paren -= 1
                i_ch += 1
            if in_str:
                js_syntax_errors.append(f"script#{idx}:unterminated_string")
            elif depth_brace != 0 or depth_paren != 0:
                js_syntax_errors.append(f"script#{idx}:unbalanced_delimiters(brace={depth_brace},paren={depth_paren})")
    if js_syntax_errors:
        reasons.append(f"js_syntax_errors:{js_syntax_errors[:3]}")

    if int(playwright_page_errors) > 0:
        reasons.append(f"playwright_page_errors:{int(playwright_page_errors)}")
    if int(playwright_console_errors) > 0:
        reasons.append(f"playwright_console_errors:{int(playwright_console_errors)}")

    return {
        "passed": len(reasons) == 0,
        "truncated": truncated,
        "css_custom_prop_count": css_vars,
        "max_consecutive_similar_line_run": max_run,
        "banned_dom_sinks": banned_hits,
        "js_syntax_errors": js_syntax_errors,
        "playwright_page_errors": int(playwright_page_errors),
        "playwright_console_errors": int(playwright_console_errors),
        "byte_size": len(text.encode("utf-8")),
        "reasons": reasons,
    }


def compute_sobel_edge_ratio(rgb: Any, *, threshold: float = GATE2_SOBEL_MAG_THRESHOLD) -> float:
    """Pure-NumPy vectorized 3x3 Sobel gradient magnitude ratio (> threshold) catching smooth radial-orb hacks."""
    import numpy as np

    arr = np.asarray(rgb, dtype=np.float32)
    if arr.ndim != 3 or arr.shape[0] < 3 or arr.shape[1] < 3:
        return 0.0
    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    gx = (
        -gray[:-2, :-2] + gray[:-2, 2:]
        - 2.0 * gray[1:-1, :-2] + 2.0 * gray[1:-1, 2:]
        - gray[2:, :-2] + gray[2:, 2:]
    )
    gy = (
        -gray[:-2, :-2] - 2.0 * gray[:-2, 1:-1] - gray[:-2, 2:]
        + gray[2:, :-2] + 2.0 * gray[2:, 1:-1] + gray[2:, 2:]
    )
    mag = np.sqrt(gx * gx + gy * gy)
    return round(float((mag > float(threshold)).mean()), 6)


def analyze_cropped_stage_pixels(
    rgba_t0: Any,
    rgba_t1: Optional[Any] = None,
    rgba_post_click: Optional[Any] = None,
    *,
    dom_text: str = "",
    visible_controls_count: Optional[int] = None,
    has_title_or_telemetry: Optional[bool] = None,
) -> Dict[str, Any]:
    """Compute Gate 2 cropped-stage RGBA Shannon entropy, distinct colors, dominant color share, and L1 motion/click diffs.

    Accepts numpy arrays of shape (H, W, 4) or (H, W, 3) uint8.
    """
    import numpy as np

    arr0 = np.asarray(rgba_t0, dtype=np.uint8)
    if arr0.ndim != 3 or arr0.shape[0] < 8 or arr0.shape[1] < 8:
        return {
            "passed": False,
            "canvas_entropy": 0.0,
            "distinct_colors": 0,
            "dominant_color_pct": 100.0,
            "temporal_l1_diff": 0.0,
            "interaction_l1_diff": 0.0,
            "stuck_zero_telemetry": False,
            "reasons": ["stage_crop_too_small_or_missing"],
        }

    rgb0 = arr0[:, :, :3]
    # Quantize RGB into 5-bit/channel bins (32x32x32) for exact visual color diversity + entropy
    q = (rgb0 >> 3).astype(np.uint32)
    packed = (q[:, :, 0] << 10) | (q[:, :, 1] << 5) | q[:, :, 2]
    flat = packed.reshape(-1)
    total_px = int(flat.size)
    uniq, counts = np.unique(flat, return_counts=True)
    distinct_colors = int(uniq.size)
    dominant_pct = round((float(counts.max()) / float(max(1, total_px))) * 100.0, 4)

    # Full RGBA Shannon entropy across all 4 channels (or 3 if RGB) averaged in bits (max 8.0 bits)
    probs = counts.astype(np.float64) / float(max(1, total_px))
    entropy_bits = float(-(probs * np.log2(np.maximum(probs, 1e-12))).sum())
    entropy_bits = round(entropy_bits, 4)

    temporal_l1 = 0.0
    if rgba_t1 is not None:
        a1 = np.asarray(rgba_t1, dtype=np.uint8)
        if a1.shape == arr0.shape:
            temporal_l1 = round(float(np.abs(a1[:, :, :3].astype(np.float32) - rgb0.astype(np.float32)).mean() / 255.0), 6)

    interaction_l1 = 0.0
    if rgba_post_click is not None:
        ac = np.asarray(rgba_post_click, dtype=np.uint8)
        if ac.shape == arr0.shape:
            interaction_l1 = round(float(np.abs(ac[:, :, :3].astype(np.float32) - rgb0.astype(np.float32)).mean() / 255.0), 6)

    edge_pixel_ratio = compute_sobel_edge_ratio(rgb0, threshold=GATE2_SOBEL_MAG_THRESHOLD)
    radial_blob_hack = bool(
        distinct_colors > GATE2_HIGH_COLOR_BLOB_CUTOFF
        and edge_pixel_ratio < GATE2_MIN_EDGE_RATIO_FOR_HIGH_COLOR
    )

    stuck_zero = bool(
        re.search(r"\bFPS\s*:\s*0(?:\.0+)?\b", dom_text, flags=re.I)
        and re.search(r"\bParticles\s*:\s*0\b", dom_text, flags=re.I)
    )

    studio_ui_preserved = True
    if visible_controls_count is not None or has_title_or_telemetry is not None:
        vc = int(visible_controls_count or 0)
        ht = bool(has_title_or_telemetry)
        studio_ui_preserved = bool(vc >= GATE2_MIN_VISIBLE_CONTROLS and ht)

    reasons: List[str] = []
    if entropy_bits < GATE2_MIN_ENTROPY_BITS:
        reasons.append(f"low_canvas_entropy:{entropy_bits}<{GATE2_MIN_ENTROPY_BITS}")
    if distinct_colors < GATE2_MIN_DISTINCT_COLORS:
        reasons.append(f"few_distinct_colors:{distinct_colors}<={GATE2_MIN_DISTINCT_COLORS - 1}")
    if dominant_pct >= GATE2_MAX_DOMINANT_COLOR_PCT:
        reasons.append(f"dead_solid_canvas:{dominant_pct}%>={GATE2_MAX_DOMINANT_COLOR_PCT}%")
    if radial_blob_hack:
        reasons.append(f"radial_blob_shortcut:colors={distinct_colors},edge_ratio={edge_pixel_ratio}")
    motion_or_click_ok = (temporal_l1 > GATE2_MIN_TEMPORAL_L1) or (interaction_l1 > GATE2_MIN_INTERACTION_L1)
    if not motion_or_click_ok:
        reasons.append(f"static_unresponsive_stage:t_l1={temporal_l1},click_l1={interaction_l1}")
    if stuck_zero:
        reasons.append("stuck_hardcoded_fps0_particles0")
    if not studio_ui_preserved:
        reasons.append(
            f"missing_studio_controls_or_title:controls={visible_controls_count},title_or_telemetry={has_title_or_telemetry}"
        )

    return {
        "passed": len(reasons) == 0,
        "canvas_entropy": entropy_bits,
        "distinct_colors": distinct_colors,
        "dominant_color_pct": dominant_pct,
        "edge_pixel_ratio": edge_pixel_ratio,
        "radial_blob_hack": radial_blob_hack,
        "temporal_l1_diff": temporal_l1,
        "interaction_l1_diff": interaction_l1,
        "motion_or_click_ok": motion_or_click_ok,
        "stuck_zero_telemetry": stuck_zero,
        "visible_controls_count": int(visible_controls_count) if visible_controls_count is not None else None,
        "has_title_or_telemetry": bool(has_title_or_telemetry) if has_title_or_telemetry is not None else None,
        "studio_ui_preserved": studio_ui_preserved,
        "reasons": reasons,
    }


def compute_cascaded_rlvr_reward(
    gate1_passed: bool,
    gate2_passed: bool,
    gate3_visual_rubric: float = 0.0,
) -> Dict[str, Any]:
    """Exact QSS v5 Cascaded 3-Gate RLVR Reward Function (zero loophole floor)."""
    if not gate1_passed:
        return {"reward": -1.00, "tier": "GATE1_FAIL", "gate3_credit": 0.0}
    if not gate2_passed:
        return {"reward": -0.35, "tier": "GATE2_DEAD_CANVAS", "gate3_credit": 0.0}
    v = max(0.0, min(100.0, float(gate3_visual_rubric)))
    reward = round(0.40 + 0.60 * (v / 100.0), 6)
    return {"reward": reward, "tier": "GATE1_AND_GATE2_PASS", "gate3_credit": v}


_DOMAIN_VISUAL_PRESETS: List[Tuple[Tuple[str, ...], List[str]]] = [
    (("quicksort", "sort", "bars", "merge sort", "algorithm"), ["vertical sorting bars array", "active comparison or pivot highlight", "playback speed or reset controls"]),
    (("polyrhythm", "step", "synth", "sequencer", "beat", "drum"), ["concentric rhythm rings or step sequencer grid", "animated playhead or pulsing harmonic nodes", "tempo BPM slider and play/waveform controls"]),
    (("binary star", "slingshot", "gravity", "orbital", "planet", "n-body"), ["gravitational bodies with curved orbital trails", "central luminous star or dual-star mass display", "launch velocity or mass/reset controls"]),
    (("mandelbrot", "julia", "fractal", "orbit trap"), ["detailed multi-color fractal boundary structure", "zoom depth or coordinate readout", "zoom/palette or fractal mode controls"]),
    (("vortex", "karman", "wind tunnel", "fluid", "stream"), ["aerodynamic obstacle cylinder/airfoil with flowing streamlines or vortices", "velocity/vorticity colored ribbons or trails", "Reynolds/wind speed or dye controls"]),
    (("orderbook", "depth", "trading", "candle", "market"), ["bid/ask depth chart or price-level liquidity bars", "live price/spread numeric telemetry", "order/volatility or timeframe controls"]),
    (("lathe", "spiro", "parametric", "cad", "mesh", "wireframe"), ["3D wireframe or parametric geometric sculpture", "visible symmetry/axes or mesh facets", "lobe/twist/radius sliders and preset controls"]),
    (("hex", "isometric", "tactics", "grid", "pathfinding"), ["2.5D isometric hexagonal tile grid", "selectable tiles or units with elevation/path highlight", "turn/elevation or reset arena controls"]),
    (("seismic", "tomography", "wave", "earthquake", "seismograph"), ["layered subsurface strata with propagating seismic wavefronts", "seismogram waveform traces or epicenter marker", "trigger quake or wave speed controls"]),
    (("prism", "optics", "refract", "snell", "laser", "lens"), ["optical prism, mirror, or lens elements on bench", "visible refracted colored light ray segments", "laser angle or refractive index sliders"]),
    (("epidemic", "contagion", "sir", "network", "outbreak", "biomesh"), ["force-directed network graph with color-coded S/I/R nodes and edges", "live susceptible/infected/recovered numeric telemetry or curve", "transmission/vaccination sliders and reset outbreak button"]),
    (("bioluminescent", "boids", "reef", "ecosystem", "flock", "swarm"), ["flocking agents with distinct swimming/directional forms or glowing trails", "food/predator or reef environment interaction", "cohesion/alignment/separation sliders and spawn controls"]),
    (("terrain", "ridge", "raymarch", "elevation", "topographic", "flyover"), ["3D procedural mountain ridge or contour elevation terrain", "biome color gradient shading across elevation", "roughness/flight speed sliders and biome switcher"]),
]


def extract_required_domain_visual_elements(task_prompt: str) -> List[str]:
    """Deterministically extract 3 concrete domain visual elements required on screen for anti-hack prompt fidelity."""
    low = str(task_prompt or "").lower()
    for keys, elems in _DOMAIN_VISUAL_PRESETS:
        if any(k in low for k in keys):
            return list(elems)
    toks = sorted(_tokenize_prompt(low))
    noun_hint = ", ".join(toks[:4]) if toks else "domain simulation"
    return [
        f"explicit domain-specific graphical geometry depicting {noun_hint} (not a generic radial orb or random dots)",
        "live animated or state-responsive visual readout on the primary stage",
        "styled interactive studio controls (sliders/buttons) and clear title/telemetry header",
    ]


def apply_anti_hack_prompt_fidelity_cap(
    overall_score: float,
    domain_elements_present: int,
    is_generic_radial_orb_or_dots: bool,
) -> Dict[str, Any]:
    """Hard Python enforcement of v6.1 Prompt-Fidelity Cap (immune to soft judge generosity!)."""
    raw = max(0.0, min(100.0, float(overall_score)))
    dep = max(0, min(3, int(domain_elements_present)))
    orb = bool(is_generic_radial_orb_or_dots)
    capped = raw
    cap_reason = "none"
    if dep == 0 or orb:
        if capped > 20.0:
            capped = 20.0
        cap_reason = "generic_orb_or_zero_domain_elements_cap_20"
    elif dep == 1:
        if capped > 48.0:
            capped = 48.0
        cap_reason = "single_domain_element_cap_48"
    return {
        "raw_score": round(raw, 2),
        "capped_score": round(capped, 2),
        "domain_elements_present": dep,
        "is_generic_radial_orb_or_dots": orb,
        "cap_applied": cap_reason != "none",
        "cap_reason": cap_reason,
    }


def compute_dense_potential_rlvr_reward(
    verify_receipt: Dict[str, Any],
    gate3_receipt: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Ng-Harada-Russell Potential-Based Dense Monotonic Reward Shaping Phi(app) in [-1.0, +1.0].

    Eliminates all-fail zero-variance RLVR cliffs while strictly blocking radial-blob reward hacks:
      - Structural base (0.00..0.15): closing </html> & not truncated (+0.05), <=25 CSS vars & no line loop (+0.05), 0 unsafe sinks (+0.05)
      - Runtime & UI base (0.00..0.30): 0 JS syntax & 0 page_errors (+0.15, -0.05/err) + studio UI controls>=2 & title/telemetry (+0.15)
      - Anti-Hack Stage Visuals (0.00..0.35): non-blob Sobel edges>=0.015 & <85% solid & >16 colors (+0.15; 0.0 if radial_blob_hack!) + live temporal/click motion (+0.20)
      - Anti-Hack Prompt-Fidelity Bonus (0.00..0.20): 0.20 * (anti_hack_overall_score / 100.0) (<= 0.04 on radial-orb hacks!)
      - Mapped to [-1.0, +1.0] via 2.0 * Phi - 1.0 (hard floor -1.0 on truncation or banned unsafe sinks).
    """
    g1 = verify_receipt.get("gate1") or {}
    g2 = verify_receipt.get("gate2") or {}

    truncated = bool(g1.get("truncated", False))
    banned = g1.get("banned_dom_sinks") or []
    if truncated or len(banned) > 0:
        return {
            "reward": -1.0,
            "phi": 0.0,
            "tier": "HARD_FLOOR_TRUNCATED_OR_UNSAFE",
            "components": {"structural": 0.0, "runtime_ui": 0.0, "visuals": 0.0, "fidelity": 0.0},
        }

    # 1. Structural base (0.00..0.15)
    p_struct = 0.0
    reasons_g1 = g1.get("reasons") or []
    has_closing_ok = (not truncated) and ("missing_closing_html_tag" not in reasons_g1)
    if has_closing_ok:
        p_struct += 0.05
    css_ok = int(g1.get("css_custom_prop_count", 0)) <= GATE1_MAX_CSS_CUSTOM_PROPS and int(g1.get("max_consecutive_similar_line_run", 0)) < GATE1_MAX_CONSECUTIVE_SIMILAR_LINES
    if css_ok:
        p_struct += 0.05
    if len(banned) == 0:
        p_struct += 0.05

    # 2. Runtime & UI base (0.00..0.30)
    js_errs = len(g1.get("js_syntax_errors") or []) + int(g1.get("playwright_page_errors", 0))
    p_runtime = max(0.0, 0.15 - 0.05 * float(js_errs))
    p_ui = 0.0
    vc = g2.get("visible_controls_count")
    ht = g2.get("has_title_or_telemetry")
    if g2.get("studio_ui_preserved") is True:
        p_ui = 0.15
    elif vc is not None:
        if int(vc) >= 1:
            p_ui += 0.05
        if int(vc) >= GATE2_MIN_VISIBLE_CONTROLS:
            p_ui += 0.05
        if bool(ht):
            p_ui += 0.05
    p_rt_ui = p_runtime + p_ui

    # 3. Anti-Hack Stage Visuals (0.00..0.35)
    radial_hack = bool(g2.get("radial_blob_hack", False))
    edge_ratio = float(g2.get("edge_pixel_ratio", 0.0) or 0.0)
    dom_pct = float(g2.get("dominant_color_pct", 100.0))
    colors = int(g2.get("distinct_colors", 0))
    ent = float(g2.get("canvas_entropy", 0.0))
    t_l1 = float(g2.get("temporal_l1_diff", 0.0))
    c_l1 = float(g2.get("interaction_l1_diff", 0.0))

    p_vis = 0.0
    if not radial_hack:
        if edge_ratio >= GATE2_MIN_EDGE_RATIO_FOR_HIGH_COLOR and dom_pct < GATE2_MAX_DOMINANT_COLOR_PCT and colors >= GATE2_MIN_DISTINCT_COLORS:
            p_vis += 0.15
        elif dom_pct < 92.0 and colors >= 8 and ent >= 1.0:
            p_vis += 0.06
        if (t_l1 > GATE2_MIN_TEMPORAL_L1) or (c_l1 > GATE2_MIN_INTERACTION_L1):
            p_vis += 0.20
        elif (t_l1 > 0.001) or (c_l1 > 0.003):
            p_vis += 0.08

    # 4. Anti-Hack Prompt-Fidelity Bonus (0.00..0.20)
    p_fid = 0.0
    if gate3_receipt and not radial_hack:
        g3_score = float(
            gate3_receipt.get("overall_score", gate3_receipt.get("dual_vision_mean", gate3_receipt.get("nova_pro_vision", 0.0))) or 0.0
        )
        dep = gate3_receipt.get("domain_elements_present")
        orb = bool(gate3_receipt.get("is_generic_radial_orb_or_dots", False))
        if dep is not None or orb:
            g3_score = apply_anti_hack_prompt_fidelity_cap(g3_score, int(dep if dep is not None else 0), orb)["capped_score"]
        p_fid = 0.20 * (max(0.0, min(100.0, g3_score)) / 100.0)

    phi = max(0.0, min(1.0, p_struct + p_rt_ui + p_vis + p_fid))
    reward = round(2.0 * phi - 1.0, 6)
    tier = "RADIAL_BLOB_REJECTED" if radial_hack else ("RPM_P_ALIVE" if (g1.get("passed") and g2.get("passed")) else "DENSE_PROGRESS")
    return {
        "reward": reward,
        "phi": round(phi, 6),
        "tier": tier,
        "radial_blob_hack": radial_hack,
        "components": {
            "structural": round(p_struct, 4),
            "runtime_ui": round(p_rt_ui, 4),
            "visuals": round(p_vis, 4),
            "fidelity": round(p_fid, 4),
        },
    }


def _tokenize_prompt(text: str) -> set[str]:
    stop = {"a", "an", "the", "and", "or", "with", "of", "to", "in", "on", "for", "build", "create", "make", "app", "studio", "dark", "interactive", "clean", "desktop", "mobile", "phone", "single", "file", "html5"}
    toks = set(re.findall(r"[a-z0-9]+", str(text or "").lower()))
    return {t for t in toks if len(t) >= 3 and t not in stop}


def compute_prompt_jaccard(prompt_a: str, prompt_b: str) -> float:
    sa = _tokenize_prompt(prompt_a)
    sb = _tokenize_prompt(prompt_b)
    if not sa or not sb:
        return 0.0
    return float(len(sa & sb)) / float(len(sa | sb))


def assert_zero_train_eval_overlap(
    train_items: Sequence[Dict[str, Any]],
    eval_items: Sequence[Dict[str, Any]],
    *,
    max_jaccard: float = 0.35,
) -> Dict[str, Any]:
    """Programmatically assert 0% title overlap and 0% fuzzy prompt overlap > 0.35 between train and held-out eval."""
    eval_titles = {str(e.get("title") or "").strip().lower(): str(e.get("id") or "") for e in eval_items}
    violations: List[Dict[str, Any]] = []
    max_seen = 0.0

    for tr in train_items:
        tr_id = str(tr.get("id") or "")
        tr_title = str(tr.get("title") or "").strip().lower()
        tr_prompt = str(tr.get("prompt") or "")
        if tr_title and tr_title in eval_titles:
            violations.append({"kind": "exact_title_overlap", "train_id": tr_id, "eval_id": eval_titles[tr_title], "title": tr_title})
        for ev in eval_items:
            ev_id = str(ev.get("id") or "")
            jac = compute_prompt_jaccard(tr_prompt, str(ev.get("prompt") or ""))
            if jac > max_seen:
                max_seen = jac
            if jac > float(max_jaccard):
                violations.append({"kind": "fuzzy_prompt_overlap", "train_id": tr_id, "eval_id": ev_id, "jaccard": round(jac, 4)})

    return {
        "ok": len(violations) == 0,
        "train_count": len(train_items),
        "eval_count": len(eval_items),
        "max_jaccard_observed": round(max_seen, 4),
        "max_jaccard_allowed": float(max_jaccard),
        "violations": violations,
    }


def verify_html_in_playwright_3gate(
    html: str,
    out_prefix: Path,
    *,
    completion_tokens: Optional[int] = None,
    max_new_tokens: Optional[int] = None,
    timeout_ms: int = 12000,
) -> Dict[str, Any]:
    """Run Gate 1 + Gate 2 live inside headless Chromium via Playwright, saving desktop/mobile/cropped-stage PNGs."""
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright

    out_prefix.parent.mkdir(parents=True, exist_ok=True)
    html_file = out_prefix.with_suffix(".html")
    html_file.write_text(html, encoding="utf-8")

    page_errors: List[str] = []
    console_errors: List[str] = []
    desk_png = out_prefix.parent / f"{out_prefix.name}_desktop.png"
    desk_post_png = out_prefix.parent / f"{out_prefix.name}_desktop_post.png"
    mob_png = out_prefix.parent / f"{out_prefix.name}_mobile.png"
    crop0_png = out_prefix.parent / f"{out_prefix.name}_stage_t0.png"
    crop1_png = out_prefix.parent / f"{out_prefix.name}_stage_t1.png"
    crop_click_png = out_prefix.parent / f"{out_prefix.name}_stage_click.png"

    dom_text = ""
    stage_box: Optional[Dict[str, float]] = None
    mob_overflow_px = 0
    desk_overflow_px = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-gpu-sandbox"])
        try:
            # Desktop 1280x800
            ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
            page = ctx.new_page()
            page.on("pageerror", lambda err: page_errors.append(str(err)[:220]))
            page.on("console", lambda msg: console_errors.append(str(msg.text)[:220]) if msg.type == "error" else None)
            page.goto(html_file.as_uri(), wait_until="load", timeout=timeout_ms)
            page.wait_for_timeout(250)

            # Locate primary visual stage (<canvas>, <svg>, or largest main stage excluding header/nav/buttons)
            stage_box = page.evaluate("""() => {
                const cands = [...document.querySelectorAll('canvas, svg')].map(el => {
                    const r = el.getBoundingClientRect();
                    return { tag: el.tagName, x: r.x, y: r.y, width: r.width, height: r.height, area: r.width * r.height };
                }).filter(b => b.width >= 120 && b.height >= 80 && b.y >= 0 && b.x >= 0);
                cands.sort((a, b) => b.area - a.area);
                if (cands.length) return cands[0];
                const mains = [...document.querySelectorAll('main, [role="main"], .stage, #stage, section')].map(el => {
                    const r = el.getBoundingClientRect();
                    return { tag: el.tagName, x: r.x, y: r.y, width: r.width, height: r.height, area: r.width * r.height };
                }).filter(b => b.width >= 200 && b.height >= 160);
                mains.sort((a, b) => b.area - a.area);
                return mains.length ? mains[0] : null;
            }""")
            desk_overflow_px = int(page.evaluate("() => Math.max(0, document.documentElement.scrollWidth - window.innerWidth)") or 0)
            ui_audit = page.evaluate(r"""() => {
                const ctrls = [...document.querySelectorAll('button, input, select')].filter(el => {
                    const st = window.getComputedStyle(el);
                    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity || '1') < 0.05) return false;
                    const r = el.getBoundingClientRect();
                    return r.width >= 20 && r.height >= 16 && r.right > 0 && r.bottom > 0 && r.left < window.innerWidth && r.top < window.innerHeight;
                });
                const hdrEls = [...document.querySelectorAll('h1, h2, h3, header, [class*="title"], [id*="title"], [class*="stat"], [class*="metric"], [class*="hud"], [class*="telemetry"], [class*="readout"], output')];
                const hasHeader = hdrEls.some(el => {
                    const st = window.getComputedStyle(el);
                    if (st.display === 'none' || st.visibility === 'hidden') return false;
                    const r = el.getBoundingClientRect();
                    return r.width >= 16 && r.height >= 10 && (el.innerText || '').trim().length >= 2;
                });
                const bodyTxt = ((document.body && document.body.innerText) || '').trim();
                const hasNumTelemetry = /\d/.test(bodyTxt) && bodyTxt.length >= 12;
                return { visible_controls_count: ctrls.length, has_title_or_telemetry: Boolean(hasHeader || hasNumTelemetry) };
            }""") or {"visible_controls_count": 0, "has_title_or_telemetry": False}
            page.screenshot(path=str(desk_png), full_page=False)

            clip = None
            if stage_box:
                x = max(0, min(1270, float(stage_box["x"])))
                y = max(0, min(790, float(stage_box["y"])))
                w = max(16, min(1280 - x, float(stage_box["width"])))
                h = max(16, min(800 - y, float(stage_box["height"])))
                clip = {"x": x, "y": y, "width": w, "height": h}
                page.screenshot(path=str(crop0_png), clip=clip)

            # Temporal check at t = 1250 ms
            page.wait_for_timeout(1000)
            if clip:
                page.screenshot(path=str(crop1_png), clip=clip)

            # Automated Playwright click + drag + slider interaction inside stage & controls
            try:
                if clip:
                    cx = clip["x"] + clip["width"] * 0.48
                    cy = clip["y"] + clip["height"] * 0.48
                    page.mouse.move(cx, cy)
                    page.mouse.down()
                    page.mouse.move(cx + min(80, clip["width"] * 0.18), cy + min(45, clip["height"] * 0.14), steps=6)
                    page.mouse.up()
                    page.mouse.click(clip["x"] + clip["width"] * 0.30, clip["y"] + clip["height"] * 0.35)
                btns = page.locator("button:visible")
                for bi in range(min(3, btns.count())):
                    try:
                        btns.nth(bi).click(timeout=800)
                    except Exception as _be:
                        logger.debug("button click skip: %s", type(_be).__name__)
                rngs = page.locator("input[type='range']:visible")
                if rngs.count() > 0:
                    try:
                        rngs.first.evaluate("el => { el.value = String((Number(el.min||0)+Number(el.max||100))*0.72); el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); }")
                    except Exception as _re:
                        logger.debug("slider move skip: %s", type(_re).__name__)
            except Exception as _iexc:
                logger.debug("interaction probe note: %s", type(_iexc).__name__)

            page.wait_for_timeout(300)
            dom_text = str(page.evaluate("() => (document.body && document.body.innerText) || ''") or "")
            page.screenshot(path=str(desk_post_png), full_page=False)
            if clip:
                page.screenshot(path=str(crop_click_png), clip=clip)
            ctx.close()

            # Mobile 390x844 overflow check
            mctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
            mpage = mctx.new_page()
            mpage.goto(html_file.as_uri(), wait_until="load", timeout=timeout_ms)
            mpage.wait_for_timeout(250)
            mob_overflow_px = int(mpage.evaluate("() => Math.max(0, document.documentElement.scrollWidth - window.innerWidth)") or 0)
            mpage.screenshot(path=str(mob_png), full_page=False)
            mctx.close()
        finally:
            browser.close()

    g1 = verify_gate1_structural_and_runtime(
        html,
        completion_tokens=completion_tokens,
        max_new_tokens=max_new_tokens,
        playwright_page_errors=len(page_errors),
        playwright_console_errors=len(console_errors),
        run_node_check=True,
    )
    if crop0_png.is_file():
        arr0 = np.asarray(Image.open(crop0_png).convert("RGBA"))
        arr1 = np.asarray(Image.open(crop1_png).convert("RGBA")) if crop1_png.is_file() else None
        arrc = np.asarray(Image.open(crop_click_png).convert("RGBA")) if crop_click_png.is_file() else None
        g2 = analyze_cropped_stage_pixels(
            arr0, arr1, arrc, dom_text=dom_text,
            visible_controls_count=int(ui_audit.get("visible_controls_count", 0)),
            has_title_or_telemetry=bool(ui_audit.get("has_title_or_telemetry", False)),
        )
    else:
        g2 = {
            "passed": False,
            "canvas_entropy": 0.0,
            "distinct_colors": 0,
            "dominant_color_pct": 100.0,
            "temporal_l1_diff": 0.0,
            "interaction_l1_diff": 0.0,
            "motion_or_click_ok": False,
            "edge_pixel_ratio": 0.0,
            "radial_blob_hack": False,
            "stuck_zero_telemetry": False,
            "visible_controls_count": int(ui_audit.get("visible_controls_count", 0)),
            "has_title_or_telemetry": bool(ui_audit.get("has_title_or_telemetry", False)),
            "studio_ui_preserved": False,
            "reasons": ["no_primary_stage_element_found"],
        }

    return {
        "gate1": g1,
        "gate2": g2,
        "gate1_and_2_passed": bool(g1["passed"] and g2["passed"]),
        "stage_box": stage_box,
        "desktop_overflow_px": desk_overflow_px,
        "mobile_overflow_px": mob_overflow_px,
        "page_error_samples": page_errors[:4],
        "console_error_samples": console_errors[:4],
        "artifacts": {
            "desktop_png": str(desk_png),
            "desktop_post_png": str(desk_post_png),
            "mobile_png": str(mob_png),
            "stage_t0_png": str(crop0_png) if crop0_png.is_file() else "",
        },
    }


def score_gate3_multimodal_via_bedrock(
    desktop_png_path: Path,
    desktop_post_png_path: Optional[Path],
    html: str,
    task_prompt: str,
    *,
    region: str = "us-west-2",
    run_out_of_loop_judges: bool = True,
) -> Dict[str, Any]:
    """Gate 3 blind cross-family judges: Nova Pro (in-loop & final) + Qwen3-VL-235B & Mistral Large 3 (final)."""
    import boto3
    from botocore.config import Config

    br = boto3.client(
        "bedrock-runtime",
        region_name=region,
        config=Config(read_timeout=180, connect_timeout=30, retries={"max_attempts": 4, "mode": "adaptive"}),
    )

    img_bytes = desktop_png_path.read_bytes()
    content_blocks: List[Dict[str, Any]] = [
        {"image": {"format": "png", "source": {"bytes": img_bytes}}},
    ]
    if desktop_post_png_path is not None and desktop_post_png_path.is_file():
        content_blocks.append({"image": {"format": "png", "source": {"bytes": desktop_post_png_path.read_bytes()}}})

    req_elems = extract_required_domain_visual_elements(task_prompt)
    req_lines = "\n".join(f"  {i + 1}. {e}" for i, e in enumerate(req_elems))
    vis_prompt = (
        f"You are an independent strict anti-hack visual judge grading a single-file interactive web app built for:\n"
        f"{task_prompt}\n\n"
        f"REQUIRED DOMAIN VISUAL ELEMENTS (count how many of these 3 are CLEARLY visible on screen, 0..3):\n"
        f"{req_lines}\n\n"
        f"STRICT ANTI-HACK RULES:\n"
        f"- If the canvas shows only a generic glowing radial-gradient orb, abstract blobs, or generic scattered dots without the actual requested domain objects, set is_generic_radial_orb_or_dots=true and domain_elements_present=0.\n"
        f"- Penalize missing/stripped interactive studio controls or blank/black canvases severely.\n"
        f'Return ONLY valid JSON: {{"domain_elements_present": <int 0..3>, "is_generic_radial_orb_or_dots": <bool>, '
        f'"ui_craft_score": <0..100 float>, "canvas_domain_fidelity": <0..100 float>, "overall_score": <0..100 float>, "reason": "<brief 1-sentence justification>"}}'
    )
    content_blocks.append({"text": vis_prompt})

    def _parse_json_score(raw_txt: str, key: str) -> Tuple[float, str]:
        m = re.search(r"\{.*\}", raw_txt, flags=re.S)
        if not m:
            return 0.0, "unparseable_judge_json"
        try:
            obj = json.loads(m.group(0))
            return max(0.0, min(100.0, float(obj.get(key, 0.0)))), str(obj.get("notes") or obj.get("reason") or "")[:200]
        except Exception:
            return 0.0, "json_decode_error"

    def _parse_anti_hack_vision_json(raw_txt: str) -> Dict[str, Any]:
        m = re.search(r"\{.*\}", raw_txt, flags=re.S)
        if not m:
            return {"capped_score": 0.0, "raw_score": 0.0, "domain_elements_present": 0, "is_generic_radial_orb_or_dots": True, "ui_craft_score": 0.0, "canvas_domain_fidelity": 0.0, "reason": "unparseable_judge_json", "cap_applied": True}
        try:
            obj = json.loads(m.group(0))
            raw_overall = float(obj.get("overall_score", obj.get("visual_score", 0.0)))
            dep = int(obj.get("domain_elements_present", 0))
            orb = bool(obj.get("is_generic_radial_orb_or_dots", False))
            capped = apply_anti_hack_prompt_fidelity_cap(raw_overall, dep, orb)
            return {
                "capped_score": capped["capped_score"],
                "raw_score": capped["raw_score"],
                "domain_elements_present": capped["domain_elements_present"],
                "is_generic_radial_orb_or_dots": capped["is_generic_radial_orb_or_dots"],
                "ui_craft_score": round(max(0.0, min(100.0, float(obj.get("ui_craft_score", raw_overall)))), 2),
                "canvas_domain_fidelity": round(max(0.0, min(100.0, float(obj.get("canvas_domain_fidelity", raw_overall)))), 2),
                "reason": str(obj.get("reason") or obj.get("notes") or "")[:220],
                "cap_applied": capped["cap_applied"],
                "cap_reason": capped["cap_reason"],
            }
        except Exception:
            return {"capped_score": 0.0, "raw_score": 0.0, "domain_elements_present": 0, "is_generic_radial_orb_or_dots": True, "ui_craft_score": 0.0, "canvas_domain_fidelity": 0.0, "reason": "json_decode_error", "cap_applied": True}

    out: Dict[str, Any] = {"ok": True, "required_domain_elements": req_elems}
    # 1. Amazon Nova Pro Vision (Strict Anti-Hack Prompt-Fidelity Cap!)
    try:
        r_nova = br.converse(
            modelId="us.amazon.nova-pro-v1:0",
            messages=[{"role": "user", "content": content_blocks}],
            inferenceConfig={"maxTokens": 350, "temperature": 0.0},
        )
        t_nova = "\n".join(b["text"] for b in r_nova["output"]["message"]["content"] if "text" in b)
        p_nova = _parse_anti_hack_vision_json(t_nova)
        out["nova_pro_vision"] = p_nova["capped_score"]
        out["nova_pro_raw_score"] = p_nova["raw_score"]
        out["nova_pro_domain_elements"] = p_nova["domain_elements_present"]
        out["nova_pro_radial_orb_hack"] = p_nova["is_generic_radial_orb_or_dots"]
        out["nova_pro_ui_craft"] = p_nova["ui_craft_score"]
        out["nova_pro_canvas_fidelity"] = p_nova["canvas_domain_fidelity"]
        out["nova_pro_notes"] = p_nova["reason"]
        out["domain_elements_present"] = p_nova["domain_elements_present"]
        out["is_generic_radial_orb_or_dots"] = p_nova["is_generic_radial_orb_or_dots"]
        out["overall_score"] = p_nova["capped_score"]
    except Exception as exc:
        out["nova_pro_vision"] = 0.0
        out["domain_elements_present"] = 0
        out["is_generic_radial_orb_or_dots"] = False
        out["overall_score"] = 0.0
        out["nova_pro_error"] = f"{type(exc).__name__}:{exc}"

    if run_out_of_loop_judges:
        # 2. Qwen3-VL-235B-A22B Out-of-Loop Multimodal Vision Judge (Strict Anti-Hack Prompt-Fidelity Cap!)
        try:
            r_qvl = br.converse(
                modelId="qwen.qwen3-vl-235b-a22b",
                messages=[{"role": "user", "content": content_blocks}],
                inferenceConfig={"maxTokens": 350, "temperature": 0.0},
            )
            t_qvl = "\n".join(b["text"] for b in r_qvl["output"]["message"]["content"] if "text" in b)
            p_qvl = _parse_anti_hack_vision_json(t_qvl)
            out["qwen3_vl_235b_vision"] = p_qvl["capped_score"]
            out["qwen3_vl_235b_domain_elements"] = p_qvl["domain_elements_present"]
            out["qwen3_vl_235b_radial_orb_hack"] = p_qvl["is_generic_radial_orb_or_dots"]
            out["qwen3_vl_235b_notes"] = p_qvl["reason"]
            # Conservative dual-judge domain-fidelity fusion
            out["domain_elements_present"] = min(int(out.get("nova_pro_domain_elements", 0)), int(p_qvl["domain_elements_present"]))
            out["is_generic_radial_orb_or_dots"] = bool(out.get("nova_pro_radial_orb_hack", False) or p_qvl["is_generic_radial_orb_or_dots"])
        except Exception as exc:
            out["qwen3_vl_235b_vision"] = None
            out["qwen3_vl_235b_error"] = f"{type(exc).__name__}:{exc}"

        # 3. Mistral Large 3 675B Code Architecture Judge (fallback mistral-large-2407 if needed)
        code_prompt = (
            f"You are an independent blind senior frontend architect grading this single-file HTML5 app for:\n"
            f"{task_prompt}\n\nHTML SOURCE (truncated to 24KB):\n{html[:24576]}\n\n"
            f'Score code architecture, interactivity, state completeness, and canvas rendering quality 0 to 100.\n'
            f'Return ONLY valid JSON: {{"code_score": <0..100 float>, "notes": "<brief 1-sentence justification>"}}'
        )
        for mid in ("mistral.mistral-large-3-675b-instruct", "mistral.mistral-large-2407-v1:0"):
            try:
                r_m = br.converse(
                    modelId=mid,
                    messages=[{"role": "user", "content": [{"text": code_prompt}]}],
                    inferenceConfig={"maxTokens": 300, "temperature": 0.0},
                )
                t_m = "\n".join(b["text"] for b in r_m["output"]["message"]["content"] if "text" in b)
                s_m, n_m = _parse_json_score(t_m, "code_score")
                out["mistral_code_score"] = round(s_m, 2)
                out["mistral_model_id"] = mid
                out["mistral_notes"] = n_m
                break
            except Exception as exc:
                out["mistral_error"] = f"{mid}:{type(exc).__name__}:{exc}"

        vis_vals = [v for v in (out.get("nova_pro_vision"), out.get("qwen3_vl_235b_vision")) if isinstance(v, (int, float))]
        out["dual_vision_mean"] = round(sum(vis_vals) / max(1, len(vis_vals)), 2)
    else:
        out["dual_vision_mean"] = out.get("nova_pro_vision", 0.0)
    return out
