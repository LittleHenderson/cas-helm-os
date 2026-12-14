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
from typing import Any, Callable, Dict, List, Optional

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
