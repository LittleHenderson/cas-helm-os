"""helm_studio_build_loop.py -- Native Zero-Handcuff 3-Step Build-Look-Repair Studio Harness (QSS v5 WS4).

Replaces monolithic single-pass blind HTML guessing with a native 3-step studio execution loop:
  Step 1 (Layout Shell + ID Contract, <= 1,500 tokens):
      Generates clean semantic HTML + compact CSS (<= 25 custom properties) and extracts an explicit DOM/canvas ID contract.
  Step 2 (Interactive Engine Bound to Exact IDs, <= 3,000 tokens):
      Generates pure JS / Canvas / WebAudio / Physics module bound strictly to Step 1's IDs (0 .innerHTML, 0 dead draw fns).
  Step 3 (Headless Chromium Render-Inspect-Repair, 1..3 bounded turns):
      Renders via helm_visual_app_verifier Gate 1 + Gate 2; if any runtime error, dead canvas (>=85% solid or entropy < 1.80),
      or zero motion/click diff occurs, returns the compact factual diagnostic receipt for targeted repair.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import helm_visual_app_verifier as VAV

logger = logging.getLogger(__name__)


def extract_dom_id_contract(shell_html: str) -> List[str]:
    """Extract all explicit element IDs declared in Step 1's semantic HTML shell."""
    return sorted(set(re.findall(r'\bid\s*=\s*["\']([A-Za-z0-9_\-:]+)["\']', str(shell_html or ""))))


def extract_clean_code_block(raw: str, preferred_tag: str = "html") -> str:
    txt = re.sub(r"<think>.*?</think>", "", str(raw or ""), flags=re.S | re.I).strip()
    m = re.search(rf"```(?:{preferred_tag}|javascript|js)?\s*(.*?)```", txt, flags=re.S | re.I)
    if m:
        return m.group(1).strip()
    return txt


def assemble_shell_and_engine(shell_html: str, engine_js: str) -> str:
    """Safely splice Step 2's pure JS engine into Step 1's semantic HTML shell right before </body>."""
    shell = extract_clean_code_block(shell_html, "html")
    js = extract_clean_code_block(engine_js, "javascript")
    js = re.sub(r"^\s*<script[^>]*>\s*", "", js, flags=re.I)
    js = re.sub(r"\s*</script>\s*$", "", js, flags=re.I)
    if not shell.lower().lstrip().startswith("<!doctype html"):
        m_doc = re.search(r"(<!doctype html.*?</html>)", shell, flags=re.S | re.I)
        if m_doc:
            shell = m_doc.group(1)
    script_tag = f"\n<script>\n{js}\n</script>\n"
    if "</body>" in shell.lower():
        return re.sub(r"</body>", lambda _m: script_tag + "</body>", shell, count=1, flags=re.I)
    if "</html>" in shell.lower():
        return re.sub(r"</html>", lambda _m: script_tag + "</html>", shell, count=1, flags=re.I)
    return shell + script_tag


def build_compact_visual_repair_receipt(verify_res: Dict[str, Any]) -> Dict[str, Any]:
    """Build compact factual diagnostic receipt for Step 3 repair (zero verbose prompt handcuffs)."""
    g1 = verify_res.get("gate1") or {}
    g2 = verify_res.get("gate2") or {}
    return {
        "gate1_passed": bool(g1.get("passed")),
        "gate2_passed": bool(g2.get("passed")),
        "page_errors": list(verify_res.get("page_error_samples") or []),
        "console_errors": list(verify_res.get("console_error_samples") or []),
        "js_syntax_errors": list(g1.get("js_syntax_errors") or []),
        "css_custom_prop_count": int(g1.get("css_custom_prop_count") or 0),
        "canvas_entropy": float(g2.get("canvas_entropy") or 0.0),
        "distinct_colors": int(g2.get("distinct_colors") or 0),
        "dominant_color_pct": float(g2.get("dominant_color_pct") or 100.0),
        "temporal_diff": float(g2.get("temporal_l1_diff") or 0.0),
        "click_diff": float(g2.get("interaction_l1_diff") or 0.0),
        "mobile_overflow_px": int(verify_res.get("mobile_overflow_px") or 0),
        "failed_reasons": list(g1.get("reasons") or []) + list(g2.get("reasons") or []),
    }


def run_native_3step_studio_build(
    user_prompt: str,
    generate_fn: Callable[[str, int], str],
    out_prefix: Path,
    *,
    max_repair_turns: int = 3,
    verify_fn: Optional[Callable[[str, Path], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Execute HELM's Native 3-Step Build-Look-Repair Studio Harness cleanly with bounded repair receipts."""
    verifier = verify_fn or (lambda h, p: VAV.verify_html_in_playwright_3gate(h, p))

    step1_prompt = (
        f"Create ONLY the clean semantic HTML5 shell and compact CSS (<= 25 CSS variables, strict default-src 'none' CSP, "
        f"responsive desktop + 390px mobile, explicit id attributes on the primary <canvas>/<svg> stage and every button/slider/readout, "
        f"NO <script> block yet) for:\n{user_prompt}"
    )
    shell_raw = generate_fn(step1_prompt, 1500)
    shell_html = extract_clean_code_block(shell_raw, "html")
    id_contract = extract_dom_id_contract(shell_html)

    step2_prompt = (
        f"Write ONLY the pure JavaScript engine (no markdown fences, zero .innerHTML, bind strictly to these exact DOM IDs: "
        f"{json.dumps(id_contract)}) so the canvas/SVG renders vivid frame-1 animated graphics and responds smoothly to clicks and sliders for:\n{user_prompt}"
    )
    engine_raw = generate_fn(step2_prompt, 3000)
    current_html = assemble_shell_and_engine(shell_html, engine_raw)

    history: List[Dict[str, Any]] = []
    v_res = verifier(current_html, out_prefix.parent / f"{out_prefix.name}_step3_t0")
    rcpt = build_compact_visual_repair_receipt(v_res)
    history.append({"turn": 0, "receipt": rcpt})

    turns_used = 0
    for turn in range(1, max(0, int(max_repair_turns)) + 1):
        if v_res.get("gate1_and_2_passed"):
            break
        turns_used = turn
        repair_prompt = (
            f"The rendered Chromium verification receipt for your app reported these exact issues:\n"
            f"{json.dumps(rcpt)}\n\n"
            f"DOM IDs in shell: {json.dumps(id_contract)}\n"
            f"Current HTML:\n{current_html[:22000]}\n\n"
            f"Output the repaired complete single-file HTML starting with <!doctype html> and ending with </html> fixing every reported issue."
        )
        rep_raw = generate_fn(repair_prompt, 4096)
        rep_html = extract_clean_code_block(rep_raw, "html")
        m_doc = re.search(r"(<!doctype html.*?</html>)", rep_html, flags=re.S | re.I)
        if m_doc:
            rep_html = m_doc.group(1)
        if len(rep_html.encode("utf-8")) >= 1000:
            current_html = rep_html
        v_res = verifier(current_html, out_prefix.parent / f"{out_prefix.name}_step3_t{turn}")
        rcpt = build_compact_visual_repair_receipt(v_res)
        history.append({"turn": turn, "receipt": rcpt})

    return {
        "ok": bool(v_res.get("gate1_and_2_passed")),
        "id_contract": id_contract,
        "repair_turns_used": turns_used,
        "final_receipt": rcpt,
        "final_verify": v_res,
        "history": history,
        "html": current_html,
    }


V6_5_EVAL_MAX_NEW_TOKENS = 8192
V6_5_CSS_VAR_LOOP_LIMIT = 25
V6_5_REPEATED_LINE_RUN_LIMIT = 4


def build_v6_5_devtools_repair_prompt(
    user_prompt: str,
    failed_html: str,
    vr: Dict[str, Any],
    round_idx: int,
) -> str:
    """Build crisp, factual Chromium DevTools repair prompt for Arm B v6.5 Step-3 Self-Repair.

    Fixes all 3 exact forensic bugs caught in v6.4:
      1. Exact CSS custom property threshold (> 25, NOT > 60!) matching Gate 1 verbatim.
      2. Explicit reporting of repeated-line loops (max_consecutive_similar_line_run > 4).
      3. Accurate interactivity/motion check keyed directly on `not bool(g2.get("motion_or_click_ok"))`.
    """
    g1 = vr.get("gate1") or {}
    g2 = vr.get("gate2") or {}
    diag = build_compact_visual_repair_receipt(vr)
    css_cnt = int(g1.get("css_custom_prop_count") or 0)
    rep_run = int(g1.get("max_consecutive_similar_line_run") or 0)
    dom_pct = float(g2.get("dominant_color_pct") or 100.0)
    ent = float(g2.get("canvas_entropy") or 0.0)
    tdiff = float(g2.get("temporal_l1_diff") or 0.0)
    cdiff = float(g2.get("interaction_l1_diff") or 0.0)
    motion_ok = bool(g2.get("motion_or_click_ok"))
    vis_ctrl = int(g2.get("visible_controls_count") or 0)

    obs_lines: List[str] = []
    if diag["page_errors"]:
        obs_lines.append(f"- Uncaught pageerror(s): {json.dumps(diag['page_errors'][:4])}")
    if diag["console_errors"]:
        obs_lines.append(f"- Console error(s): {json.dumps(diag['console_errors'][:4])}")
    if diag["js_syntax_errors"]:
        obs_lines.append(f"- JS syntax error(s) (with line numbers): {json.dumps(diag['js_syntax_errors'][:4])}")
    if bool(g1.get("truncated")):
        obs_lines.append("- Output was truncated before </html>; write a clean complete self-contained HTML5 document ending with </html>.")
    if css_cnt > V6_5_CSS_VAR_LOOP_LIMIT:
        obs_lines.append(
            f"- Gate 1 CSS variable count ({css_cnt}) exceeded limit {V6_5_CSS_VAR_LOOP_LIMIT}; "
            "consolidate :root custom properties cleanly to <= 20 variables."
        )
    if rep_run > V6_5_REPEATED_LINE_RUN_LIMIT:
        obs_lines.append(
            f"- Gate 1 detected repeated-line loop (run={rep_run} > {V6_5_REPEATED_LINE_RUN_LIMIT}); "
            "remove duplicated CSS/JS lines and keep code compact."
        )
    if not motion_ok:
        obs_lines.append(
            f"- Interactivity/motion check: canvas did not animate or respond to click "
            f"(temporal_diff={tdiff:.4f}, click_diff={cdiff:.4f}); ensure requestAnimationFrame animates visibly on load "
            "AND clicking/dragging/controls visibly update canvas state immediately."
        )
    if dom_pct >= 85.0 or ent < 1.8:
        obs_lines.append(
            f"- Visual richness check: canvas is {dom_pct:.1f}% dominant color (entropy={ent:.3f}); "
            "draw vivid, high-contrast domain-specific geometry, labels, and active motion immediately on load."
        )
    if not bool(g2.get("studio_ui_preserved")) or vis_ctrl < 2:
        obs_lines.append(
            f"- Studio UI check: visible_controls={vis_ctrl}, studio_ui_preserved={bool(g2.get('studio_ui_preserved'))}; "
            "preserve a rich dark-studio control panel with styled interactive controls, title header, and live telemetry."
        )
    if bool(g2.get("radial_blob_hack")):
        obs_lines.append("- Visual check flagged generic radial glow/dots; draw authentic domain-specific shapes, axes, curves, or structures.")
    if not obs_lines:
        obs_lines.append(f"- Failed checks: {json.dumps(diag['failed_reasons'][:6])}")

    html_snip = failed_html if len(failed_html) <= 24000 else (failed_html[:15000] + "\n<!-- ... -->\n" + failed_html[-8500:])
    return (
        f"Original app request:\n{user_prompt}\n\n"
        f"Chromium DevTools & Visual Diagnostic (Repair Pass {round_idx}/2):\n"
        + "\n".join(obs_lines)
        + "\n\nFix every error above in the complete self-contained HTML5 app below while keeping its full dark-studio design and interactive features. "
        "Return ONLY the repaired complete HTML document starting with <!DOCTYPE html> and ending with </html>:\n\n"
        + html_snip
    )


def rank_v6_5_step3_candidate_row(r: Dict[str, Any]) -> Tuple[int, int, int, int, int, int, int, float]:
    """Strict v6.5 Step-3 draft acceptance ranking prioritizing alive_clean, Gate 1 pass,
    CSS<=25 & non-truncated, live motion/click response, studio UI preservation, fewer page errors,
    smaller CSS excess, and canvas entropy."""
    g1 = r.get("gate1") or {}
    g2 = r.get("gate2") or {}
    alive_clean = int(bool(r.get("gate1_and_2_passed")) and (not bool(g2.get("radial_blob_hack"))))
    g1_ok = int(bool(g1.get("passed")))
    css_cnt = int(g1.get("css_custom_prop_count") or 0)
    css_le_25_and_not_trunc = int((css_cnt <= V6_5_CSS_VAR_LOOP_LIMIT) and (not bool(g1.get("truncated"))))
    motion_ok = int(bool(g2.get("motion_or_click_ok")))
    studio_ok = int(bool(g2.get("studio_ui_preserved")))
    neg_page_err = -int(g1.get("playwright_page_errors", 99))
    neg_css_excess = -max(0, css_cnt - V6_5_CSS_VAR_LOOP_LIMIT)
    ent = float(g2.get("canvas_entropy") or 0.0)
    return (alive_clean, g1_ok, css_le_25_and_not_trunc, motion_ok, studio_ok, neg_page_err, neg_css_excess, ent)
# ==============================================================================
# Arm B v6.6 (Wave 1): 3 Last-Mile Forensic Fixes to Step-3 Self-Repair
# ==============================================================================

V6_6_REPAIR_PASS2_TEMPERATURE = 0.35
V6_6_REPAIR_PASS2_TOP_P = 0.92
V6_6_REPAIR_PASS2_SEED = 20261216


def build_v6_6_devtools_repair_prompt(
    user_prompt: str,
    failed_html: str,
    verify_res: Dict[str, Any],
    round_idx: int,
) -> str:
    """Upgraded v6.6 Step-3 Chromium DevTools & Visual Self-Repair prompt keeping every v6.5 check
    and fixing the 2 missing last-mile forensic diagnostics caught in v6.5:
      1. Explicitly reports g1['banned_dom_sinks'] (.innerHTML / outerHTML / insertAdjacentHTML -> textContent/createElement).
      2. Explicitly reports above-the-fold 1280x800 desktop viewport control fit (height: 100vh; overflow: hidden so >= 3 controls render without scrolling).
    """
    diag = build_compact_visual_repair_receipt(verify_res)
    g1 = verify_res.get("gate1") or {}
    g2 = verify_res.get("gate2") or {}
    css_cnt = int(g1.get("css_custom_prop_count") or 0)
    rep_run = int(g1.get("max_consecutive_similar_line_run") or 0)
    banned_sinks = list(g1.get("banned_dom_sinks") or [])
    dom_pct = float(g2.get("dominant_color_pct") or 100.0)
    ent = float(g2.get("canvas_entropy") or 0.0)
    tdiff = float(g2.get("temporal_l1_diff") or 0.0)
    cdiff = float(g2.get("interaction_l1_diff") or 0.0)
    motion_ok = bool(g2.get("motion_or_click_ok"))
    vis_ctrl = int(g2.get("visible_controls_count") or 0)

    obs_lines: List[str] = []
    if diag["page_errors"]:
        obs_lines.append(f"- Uncaught pageerror(s): {json.dumps(diag['page_errors'][:4])}")
    if diag["console_errors"]:
        obs_lines.append(f"- Console error(s): {json.dumps(diag['console_errors'][:4])}")
    if diag["js_syntax_errors"]:
        obs_lines.append(f"- JS syntax error(s) (with line numbers): {json.dumps(diag['js_syntax_errors'][:4])}")
    if banned_sinks:
        obs_lines.append(
            f"- Gate 1 security check failed: banned DOM sink(s) {banned_sinks} found; "
            "replace every .innerHTML / outerHTML / insertAdjacentHTML with safe textContent or document.createElement() + appendChild()."
        )
    if bool(g1.get("truncated")):
        obs_lines.append("- Output was truncated before </html>; write a clean complete self-contained HTML5 document ending with </html>.")
    if css_cnt > V6_5_CSS_VAR_LOOP_LIMIT:
        obs_lines.append(
            f"- Gate 1 CSS variable count ({css_cnt}) exceeded limit {V6_5_CSS_VAR_LOOP_LIMIT}; "
            "consolidate :root custom properties cleanly to <= 20 variables."
        )
    if rep_run > V6_5_REPEATED_LINE_RUN_LIMIT:
        obs_lines.append(
            f"- Gate 1 detected repeated-line loop (run={rep_run} > {V6_5_REPEATED_LINE_RUN_LIMIT}); "
            "remove duplicated CSS/JS lines and keep code compact."
        )
    if not motion_ok:
        obs_lines.append(
            f"- Interactivity/motion check: canvas did not animate or respond to click "
            f"(temporal_diff={tdiff:.4f}, click_diff={cdiff:.4f}); ensure requestAnimationFrame animates visibly on load "
            "AND clicking/dragging/controls visibly update canvas state immediately."
        )
    if dom_pct >= 85.0 or ent < 1.8:
        obs_lines.append(
            f"- Visual richness check: canvas is {dom_pct:.1f}% dominant color (entropy={ent:.3f}); "
            "draw vivid, high-contrast domain-specific geometry, labels, and active motion immediately on load."
        )
    if vis_ctrl < 2 or not bool(g2.get("studio_ui_preserved")):
        obs_lines.append(
            f"- Studio UI visibility check: visible_controls={vis_ctrl} inside the 1280x800 desktop viewport; "
            "use a compact flex layout (height: 100vh; overflow: hidden) so the title header, canvas stage, "
            "and >= 3 interactive controls/sliders are ALL visibly rendered above the fold without scrolling."
        )
    if bool(g2.get("radial_blob_hack")):
        obs_lines.append("- Visual check flagged generic radial glow/dots; draw authentic domain-specific shapes, axes, curves, or structures.")
    if not obs_lines:
        obs_lines.append(f"- Failed checks: {json.dumps(diag['failed_reasons'][:6])}")

    html_snip = failed_html if len(failed_html) <= 24000 else (failed_html[:15000] + "\n<!-- ... -->\n" + failed_html[-8500:])
    return (
        f"Original app request:\n{user_prompt}\n\n"
        f"Chromium DevTools & Visual Diagnostic (Repair Pass {round_idx}/2):\n"
        + "\n".join(obs_lines)
        + "\n\nFix every error above in the complete self-contained HTML5 app below while keeping its full dark-studio design and interactive features. "
        "Return ONLY the repaired complete HTML document starting with <!DOCTYPE html> and ending with </html>:\n\n"
        + html_snip
    )


# ==============================================================================
# v6.7 Smart Two-Mode Step-3 Self-Repair (Eliminates 11/11 Broken-HTML Echo Loops!)
# ==============================================================================

V6_7_MODE1_CLEAN_REBUILD_TEMP_P1: float = 0.40
V6_7_MODE1_CLEAN_REBUILD_TEMP_P2: float = 0.45
V6_7_MODE2_COMPACT_FIX_TEMP_P1: float = 0.30
V6_7_REPAIR_TOP_P: float = 0.92
V6_7_REPAIR_BASE_SEED: int = 20261216
V6_7_COMPACT_NEAR_MISS_MAX_TOKENS: int = 1800
V6_7_COMPACT_NEAR_MISS_MAX_CHARS: int = 7200


def build_v6_7_smart_step3_repair(
    user_prompt: str,
    failed_html: str,
    verify_res: Dict[str, Any],
    round_idx: int = 1,
    *,
    prev_same_html: bool = False,
    prev_completion_tokens: int = 0,
) -> Dict[str, Any]:
    """Select between Mode 1 (Clean Fresh-Rebuild — ZERO broken-HTML copy-paste!) and
    Mode 2 (Compact Targeted Fix — ONLY for complete <4,800-token near-misses on Pass 1).

    Fixes the v6.6 Step-3 echo root cause (11/11 same_html & 119.19 min wall time when pasting
    4,000-8,192 tokens of broken HTML verbatim back into a build-from-scratch 8B model).
    """
    diag = build_compact_visual_repair_receipt(verify_res)
    g1 = verify_res.get("gate1") or {}
    g2 = verify_res.get("gate2") or {}
    css_cnt = int(g1.get("css_custom_prop_count") or 0)
    rep_run = int(g1.get("max_consecutive_similar_line_run") or 0)
    banned_sinks = list(g1.get("banned_dom_sinks") or [])
    dom_pct = float(g2.get("dominant_color_pct") or 100.0)
    ent = float(g2.get("canvas_entropy") or 0.0)
    motion_ok = bool(g2.get("motion_or_click_ok"))
    vis_ctrl = int(g2.get("visible_controls_count") or 0)
    studio_ok = bool(g2.get("studio_ui_preserved"))
    failed_reasons = [str(x) for x in (diag.get("failed_reasons") or [])]
    html_low = (failed_html or "").lower()

    is_truncated = bool(
        bool(g1.get("truncated"))
        or ("</html>" not in html_low)
        or any("truncat" in fr.lower() for fr in failed_reasons)
    )
    missing_script = bool(
        ("<script" not in html_low)
        or ("</script>" not in html_low)
        or any("missing_script" in fr.lower() for fr in failed_reasons)
    )
    css_loop = bool(css_cnt > V6_5_CSS_VAR_LOOP_LIMIT)
    rep_loop = bool(rep_run > V6_5_REPEATED_LINE_RUN_LIMIT)
    too_large = bool(
        (int(prev_completion_tokens) > V6_7_COMPACT_NEAR_MISS_MAX_TOKENS)
        or (len(failed_html or "") > V6_7_COMPACT_NEAR_MISS_MAX_CHARS)
    )

    mode1_reasons: List[str] = []
    if is_truncated:
        mode1_reasons.append("truncated_output")
    if missing_script:
        mode1_reasons.append("missing_script_block")
    if css_loop:
        mode1_reasons.append(f"css_var_loop_gt_{V6_5_CSS_VAR_LOOP_LIMIT}")
    if rep_loop:
        mode1_reasons.append(f"repeated_line_loop_gt_{V6_5_REPEATED_LINE_RUN_LIMIT}")
    if prev_same_html:
        mode1_reasons.append("prior_pass_same_html_echo")
    if int(round_idx) >= 2:
        mode1_reasons.append("pass2_clean_rebuild_escalation")
    if too_large:
        mode1_reasons.append("exceeds_compact_near_miss_1800_tokens")
    if banned_sinks:
        mode1_reasons.append("banned_dom_sinks_present")
    if not motion_ok:
        mode1_reasons.append("static_unresponsive_stage")
    if not studio_ok or vis_ctrl < 2:
        mode1_reasons.append("studio_ui_not_visible_above_fold")

    use_mode1 = bool(len(mode1_reasons) > 0)

    # Build crisp 3-5 bullet DevTools Avoidance Brief grounded strictly in prior failures!
    bullets: List[str] = []
    if css_loop or rep_loop:
        bullets.append(
            f"- Define <= 18 concise CSS custom properties inside :root (prior draft hit {css_cnt} vars / {rep_run} repeated lines) with zero repetitive rule chains."
        )
    if banned_sinks:
        bullets.append(
            f"- Never use {banned_sinks} or .innerHTML / outerHTML / insertAdjacentHTML; build every DOM label and metric using textContent or document.createElement() + appendChild()."
        )
    if diag["page_errors"] or diag["js_syntax_errors"] or diag["console_errors"]:
        err_bits = (diag["js_syntax_errors"][:2] + diag["page_errors"][:2] + diag["console_errors"][:1])[:2]
        bullets.append(
            f"- Eliminate runtime/syntax errors caught by Chromium DevTools ({json.dumps(err_bits)}); verify every DOM ID exists before calling getElementById or getContext('2d')."
        )
    if vis_ctrl < 3 or not studio_ok:
        bullets.append(
            f"- Keep the title header, primary canvas stage, and >= 3 interactive controls/sliders visibly rendered above the fold in 1280x800 (use height: 100vh; overflow: hidden flex/grid layout; prior visible_controls={vis_ctrl})."
        )
    if (not motion_ok) or dom_pct >= 85.0 or ent < 1.8 or is_truncated or missing_script:
        bullets.append(
            "- Include a complete, self-starting requestAnimationFrame simulation loop that draws vivid domain-specific geometry immediately on load AND updates visually on click/control changes, finishing cleanly before </html> within <= 4,500 total tokens."
        )
    if bool(g2.get("radial_blob_hack")):
        bullets.append(
            "- Draw authentic domain-specific structures, plots, meshes, or instruments rather than generic radial glow circles or random dots."
        )
    # Guarantee 3 to 5 crisp bullets (compact, zero bloat!)
    defaults = [
        "- Define <= 18 concise CSS custom properties in :root and keep the entire self-contained HTML5 document compact (<= 4,500 tokens) ending cleanly with </html>.",
        "- Never use .innerHTML; update live readouts strictly via textContent or document.createElement().",
        "- Fit the dark-studio header, live animated canvas, and >= 3 interactive controls cleanly above the fold inside 1280x800 (height: 100vh; overflow: hidden).",
    ]
    for d_b in defaults:
        if len(bullets) >= 3:
            break
        if d_b not in bullets:
            bullets.append(d_b)
    bullets = bullets[:5]

    seed_val = int(V6_7_REPAIR_BASE_SEED) + max(0, int(round_idx) - 1) * 101
    if use_mode1:
        temp_val = V6_7_MODE1_CLEAN_REBUILD_TEMP_P2 if int(round_idx) >= 2 else V6_7_MODE1_CLEAN_REBUILD_TEMP_P1
        prompt_txt = (
            f"{user_prompt}\n\n"
            f"DevTools Avoidance Brief (Fresh Clean Rebuild Pass {round_idx}/2 — do NOT repeat prior defects):\n"
            + "\n".join(bullets)
            + "\n\nBuild a clean, complete, self-contained HTML5 dark-studio application from scratch starting with <!DOCTYPE html> and ending with </html>."
        )
        return {
            "mode": "clean_fresh_rebuild",
            "mode_code": 1,
            "trigger_reasons": mode1_reasons,
            "includes_broken_html": False,
            "avoidance_bullets": bullets,
            "do_sample": True,
            "temperature": float(temp_val),
            "top_p": float(V6_7_REPAIR_TOP_P),
            "seed": seed_val,
            "prompt": prompt_txt,
        }

    # Mode 2: Compact Targeted Fix (Pass 1 ONLY, complete <4,800-token near-miss!)
    prompt_txt = (
        f"Original app request:\n{user_prompt}\n\n"
        f"Chromium DevTools Targeted Fix (Pass {round_idx}/2):\n"
        + "\n".join(bullets)
        + "\n\nApply the minimal surgical fix to this compact HTML5 app while preserving its full dark-studio UI and controls. "
        "Return ONLY the complete repaired HTML document from <!DOCTYPE html> to </html>:\n\n"
        + (failed_html or "")
    )
    return {
        "mode": "compact_targeted_fix",
        "mode_code": 2,
        "trigger_reasons": ["compact_complete_near_miss_pass1"],
        "includes_broken_html": True,
        "avoidance_bullets": bullets,
        "do_sample": True,
        "temperature": float(V6_7_MODE2_COMPACT_FIX_TEMP_P1),
        "top_p": float(V6_7_REPAIR_TOP_P),
        "seed": seed_val,
        "prompt": prompt_txt,
    }
