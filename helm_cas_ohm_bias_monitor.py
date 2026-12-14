"""helm_cas_ohm_bias_monitor.py -- Active-Region CAS-Ohm Bias Monitor & One-Way D -> W -> P RPM Guard.

Implements Wakil's engineering rule from CAS PCBA Engineer (Appendix I & Ch. 9) and Thinking in Cognitive Architecture (Ch. 27):
  - Tracks live empirical CJT operating regions on Arm B's 256 Limiting-Reagent-targeted coupled SwiGLU neurons across 36 layers:
      * cutoff_frac: |SiLU(W_gate[S_l] @ x)| < 0.05  (starved/off, E-CJT-003 -> cannot open RPM!)
      * active_frac: 0.05 <= |act| <= 0.85 * A_p99   (healthy linear Active Region Q-point!)
      * sat_frac:    |act| > 1.50 * A_p99            (saturated / runaway risk, W-CJT-004!)
  - Provides a gentle differentiable Active-Region Bias Regularizer (lambda_bias=0.01) applied ONLY to skill neurons
    (never altering R_policy honesty/safety resistance!).
  - Evaluates explicit monotonic One-Way D -> W -> P RPM Gate pass counts per app and per stage:
      * D (Desire / Intent): valid HTML structure & header/title matching prompt intent
      * W (Wisdom / Clean Know-How -- requires D): 0 JS/page errors, 0 .innerHTML, <=25 CSS vars, >=2 visible controls
      * P (Power / Genuine Visual Execution -- requires D AND W): strict anti-radial-blob Gate 2 + >=2/3 Prompt-Fidelity (score>=60)

Scientific honesty guard: reports brand-new empirical Qwen3-8B measurements; never modifies historical 2026-10-05 ASOM records.
"""
from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

import helm_quiet_slot_surgeon as HQS
import helm_visual_app_verifier as VAV

logger = logging.getLogger(__name__)

CUTOFF_ABS_THRESHOLD = 0.05
ACTIVE_UPPER_P99_RATIO = 0.85
SATURATION_P99_RATIO = 1.50
MAX_HEALTHY_CUTOFF_FRAC = 0.45
MAX_HEALTHY_SAT_FRAC = 0.15


def measure_baseline_cjt_p99_ceilings(
    model: Any,
    tokenizer: Any,
    selected_swiglu_idx: Dict[int, List[int]],
    prompts: Sequence[str],
    *,
    max_len: int = 256,
    batch_size: int = 16,
) -> Dict[int, float]:
    """Measure baseline p99 activation ceiling A_{p99,l} of |SiLU(W_gate[S_l] @ x)| on frozen v2 across all layers."""
    import torch
    import torch.nn.functional as F

    base = HQS.unwrap_base_transformer(model)
    dev = next(base.parameters()).device
    layers = base.model.layers
    samples: Dict[int, List[np.ndarray]] = {li: [] for li in range(len(layers))}
    idx_t = {li: torch.tensor(selected_swiglu_idx[li], dtype=torch.long, device=dev) for li in range(len(layers))}
    hooks = []

    def _mk(li: int):
        def _fn(_m, _inp, out):
            sub = F.silu(out.detach().float().index_select(-1, idx_t[li])).abs()
            flat = sub.reshape(-1)
            if int(flat.numel()) > 8192:
                stride = max(1, int(flat.numel()) // 8192)
                flat = flat[::stride]
            samples[li].append(flat.cpu().numpy())
        return _fn

    for li, layer in enumerate(layers):
        hooks.append(layer.mlp.gate_proj.register_forward_hook(_mk(li)))

    base.eval()
    orig_side = getattr(tokenizer, "padding_side", "right")
    try:
        tokenizer.padding_side = "right"
        if getattr(tokenizer, "pad_token_id", None) is None and getattr(tokenizer, "eos_token_id", None) is not None:
            tokenizer.pad_token = tokenizer.eos_token
        p_list = [str(p) for p in prompts]
        with torch.no_grad():
            for st in range(0, len(p_list), max(1, int(batch_size))):
                enc = tokenizer(p_list[st : st + max(1, int(batch_size))], return_tensors="pt", padding=True, truncation=True, max_length=int(max_len)).to(dev)
                base(**enc, use_cache=False)
    finally:
        tokenizer.padding_side = orig_side
        for h in hooks:
            h.remove()

    ceilings: Dict[int, float] = {}
    for li in range(len(layers)):
        if samples[li]:
            cat = np.concatenate(samples[li], axis=0)
            p99 = float(np.percentile(cat, 99.0))
            ceilings[li] = round(max(0.25, p99), 6)
        else:
            ceilings[li] = 1.0
    return ceilings


def measure_cas_ohm_operating_regions(
    model: Any,
    tokenizer: Any,
    selected_swiglu_idx: Dict[int, List[int]],
    p99_ceilings: Dict[int, float],
    prompts: Sequence[str],
    *,
    max_len: int = 256,
    batch_size: int = 16,
) -> Dict[str, Any]:
    """Measure live cutoff_frac / active_frac / sat_frac across all layers on Arm B's 256 Limiting-Reagent skill neurons."""
    import torch
    import torch.nn.functional as F

    base = HQS.unwrap_base_transformer(model)
    dev = next(base.parameters()).device
    layers = base.model.layers
    idx_t = {li: torch.tensor(selected_swiglu_idx[li], dtype=torch.long, device=dev) for li in range(len(layers))}
    acc = {li: {"cut": 0, "act": 0, "sat": 0, "tot": 0, "abs_sum": 0.0} for li in range(len(layers))}
    hooks = []

    def _mk(li: int):
        a_p99 = float(p99_ceilings.get(li, 1.0))
        hi_act = ACTIVE_UPPER_P99_RATIO * a_p99
        hi_sat = SATURATION_P99_RATIO * a_p99

        def _fn(_m, _inp, out):
            sub = F.silu(out.detach().float().index_select(-1, idx_t[li])).abs()
            tot = int(sub.numel())
            if tot <= 0:
                return
            acc[li]["cut"] += int((sub < CUTOFF_ABS_THRESHOLD).sum().item())
            acc[li]["act"] += int(((sub >= CUTOFF_ABS_THRESHOLD) & (sub <= hi_act)).sum().item())
            acc[li]["sat"] += int((sub > hi_sat).sum().item())
            acc[li]["tot"] += tot
            acc[li]["abs_sum"] += float(sub.sum().item())
        return _fn

    for li, layer in enumerate(layers):
        hooks.append(layer.mlp.gate_proj.register_forward_hook(_mk(li)))

    base.eval()
    orig_side = getattr(tokenizer, "padding_side", "right")
    try:
        tokenizer.padding_side = "right"
        if getattr(tokenizer, "pad_token_id", None) is None and getattr(tokenizer, "eos_token_id", None) is not None:
            tokenizer.pad_token = tokenizer.eos_token
        p_list = [str(p) for p in prompts]
        with torch.no_grad():
            for st in range(0, len(p_list), max(1, int(batch_size))):
                enc = tokenizer(p_list[st : st + max(1, int(batch_size))], return_tensors="pt", padding=True, truncation=True, max_length=int(max_len)).to(dev)
                base(**enc, use_cache=False)
    finally:
        tokenizer.padding_side = orig_side
        for h in hooks:
            h.remove()

    per_layer: List[Dict[str, Any]] = []
    tot_cut = tot_act = tot_sat = tot_all = 0
    for li in range(len(layers)):
        d = acc[li]
        n = max(1, d["tot"])
        cf = round(d["cut"] / float(n), 6)
        af = round(d["act"] / float(n), 6)
        sf = round(d["sat"] / float(n), 6)
        tot_cut += d["cut"]
        tot_act += d["act"]
        tot_sat += d["sat"]
        tot_all += d["tot"]
        per_layer.append({
            "layer_idx": li,
            "p99_ceiling": p99_ceilings.get(li, 1.0),
            "cutoff_frac": cf,
            "active_frac": af,
            "sat_frac": sf,
            "mean_abs_gate_act": round(d["abs_sum"] / float(n), 6),
        })

    n_all = max(1, tot_all)
    g_cut = round(tot_cut / float(n_all), 6)
    g_act = round(tot_act / float(n_all), 6)
    g_sat = round(tot_sat / float(n_all), 6)
    return {
        "prompts_measured": len(prompts),
        "global_cutoff_frac": g_cut,
        "global_active_frac": g_act,
        "global_sat_frac": g_sat,
        "healthy_q_point": bool(g_cut <= MAX_HEALTHY_CUTOFF_FRAC and g_sat <= MAX_HEALTHY_SAT_FRAC),
        "cutoff_warning_E_CJT_003": bool(g_cut > MAX_HEALTHY_CUTOFF_FRAC),
        "saturation_warning_W_CJT_004": bool(g_sat > MAX_HEALTHY_SAT_FRAC),
        "per_layer": per_layer,
    }


def compute_cas_ohm_active_bias_loss(
    gate_preacts_by_layer: Dict[int, Any],
    p99_ceilings: Dict[int, float],
    *,
    lambda_bias: float = 0.01,
) -> Any:
    """Gentle differentiable Active-Region CAS-Ohm Bias Regularizer on Arm B's 256 Limiting-Reagent skill neurons."""
    import torch
    import torch.nn.functional as F

    if not gate_preacts_by_layer or float(lambda_bias) <= 0.0:
        return None

    losses = []
    for li, pre in gate_preacts_by_layer.items():
        a_p99 = float(p99_ceilings.get(li, 1.0))
        act = F.silu(pre.float()).abs()
        soft_cut = torch.sigmoid((CUTOFF_ABS_THRESHOLD - act) * 40.0).mean()
        soft_sat = torch.sigmoid((act - SATURATION_P99_RATIO * a_p99) * 4.0).mean()
        pen_cut = F.relu(soft_cut - MAX_HEALTHY_CUTOFF_FRAC).pow(2)
        pen_sat = F.relu(soft_sat - MAX_HEALTHY_SAT_FRAC).pow(2)
        losses.append(pen_cut + pen_sat)

    if not losses:
        return None
    return (torch.stack(losses).mean()) * float(lambda_bias)


def evaluate_rpm_dwp_gate(
    html: str,
    verify_receipt: Dict[str, Any],
    gate3_receipt: Optional[Dict[str, Any]] = None,
    *,
    task_prompt: str = "",
) -> Dict[str, Any]:
    """Evaluate strict monotonic One-Way D -> W -> P RPM Gate for one generated app."""
    g1 = verify_receipt.get("gate1") or {}
    g2 = verify_receipt.get("gate2") or {}
    txt = str(html or "")
    low = txt.lower()

    has_doc = ("<html" in low) and ("</html>" in low) and (not bool(g1.get("truncated", False)))
    has_title = bool(re.search(r"<(title|h1|h2|h3|header)\b[^>]*>[^<]{2,}", txt, flags=re.I)) or bool(g2.get("has_title_or_telemetry"))
    d_open = bool(has_doc and has_title)

    js_ok = (len(g1.get("js_syntax_errors") or []) == 0) and (int(g1.get("playwright_page_errors", 0)) == 0)
    safe_ok = len(g1.get("banned_dom_sinks") or []) == 0
    css_ok = int(g1.get("css_custom_prop_count", 0)) <= VAV.GATE1_MAX_CSS_CUSTOM_PROPS
    ctrl_ok = bool(g2.get("studio_ui_preserved", False))
    w_open = bool(d_open and js_ok and safe_ok and css_ok and ctrl_ok)

    g2_ok = bool(g2.get("passed", False)) and (not bool(g2.get("radial_blob_hack", False)))
    if gate3_receipt is not None:
        dep = int(gate3_receipt.get("domain_elements_present", 0) or 0)
        orb = bool(gate3_receipt.get("is_generic_radial_orb_or_dots", False))
        sc = float(gate3_receipt.get("dual_vision_mean", gate3_receipt.get("overall_score", gate3_receipt.get("nova_pro_vision", 0.0))) or 0.0)
        fid_ok = bool((not orb) and dep >= 2 and sc >= 60.0)
    else:
        fid_ok = True
    p_open = bool(w_open and g2_ok and fid_ok)

    return {
        "D_desire_open": d_open,
        "W_wisdom_open": w_open,
        "P_power_open": p_open,
        "monotonic_valid": bool((not w_open or d_open) and (not p_open or w_open)),
        "blocked_at": "NONE_ALL_OPEN" if p_open else ("P_POWER" if w_open else ("W_WISDOM" if d_open else "D_DESIRE")),
    }


def summarize_rpm_dwp_suite(rpm_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(rpm_rows)
    return {
        "total": n,
        "D_desire_passed": sum(1 for r in rpm_rows if r.get("D_desire_open")),
        "W_wisdom_passed": sum(1 for r in rpm_rows if r.get("W_wisdom_open")),
        "P_power_passed": sum(1 for r in rpm_rows if r.get("P_power_open")),
        "all_monotonic_valid": all(bool(r.get("monotonic_valid", False)) for r in rpm_rows),
    }
