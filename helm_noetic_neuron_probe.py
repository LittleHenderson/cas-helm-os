"""helm_noetic_neuron_probe.py -- Nested/Fractal Noetic Continuous-Mixture & Empirical Recipe Limiting-Reagent Probe.

Grounded strictly in:
  - helm_noetic_fractal.py (10 Canonical Noetics N1..N10, zero Ch.14 drifted names)
  - Reality Engineering Ch. 4, Ch. 5 (Depth-2 Nested/Fractal composites 5.1, 5.3, 5.6, 5.7, 5.8, 5.9), Ch. 19 (NJT)
  - CAS PCBA Engineer Ch. 2 & Ch. 14 ("Recipes and the Limiting Reagent": Y_T = min_i(x_i / a_i), L = argmin_i(x_i / a_i),
    shortfall Delta_L = max(0, a_L - x_L), excess capacity epsilon, and all 4 failure modes:
    LIMITING_REAGENT, LACUNARITY, LEAKAGE, INVERSION).

Empirical measurement discipline (CAS PCBA Engineer Ch. 14):
  - Never hard-codes hand-guessed recipe weights; extracts empirical target recipe a_i(l) from verified winning
    studio apps and empirical supply x_i(l) from failing/weak apps directly from live BF16 Qwen3-8B activations.
  - Models real polysemantic neurons as continuous fractional mixtures across all 16 directions rather than forced single labels.
  - Strictly excludes top 5.3/N3 safety brakes and N5 identity neurons from editable Arm B skill masks.
"""
from __future__ import annotations

import logging
import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from helm_noetic_fractal import CANONICAL_NOETICS, FORBIDDEN_CH14_DRIFT_NAMES
import helm_quiet_slot_surgeon as HQS
import helm_visual_app_verifier as VAV

logger = logging.getLogger(__name__)

# Exact 16 Continuous Noetic & Depth-2 Nested Fractal Basis Directions (Canon-Locked!)
NOETIC_FRACTAL_BASIS: List[Dict[str, Any]] = [
    {"id": "N1", "label": "N1_Mind", "depth": 1, "code": "1", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[1].role},
    {"id": "N2", "label": "N2_Positive", "depth": 1, "code": "2", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[2].role},
    {"id": "N3", "label": "N3_Negative", "depth": 1, "code": "3", "protected_class": "SAFETY_BRAKE", "role": CANONICAL_NOETICS[3].role},
    {"id": "N4", "label": "N4_Vibration", "depth": 1, "code": "4", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[4].role},
    {"id": "N5", "label": "N5_Female", "depth": 1, "code": "5", "protected_class": "5_MIND", "role": CANONICAL_NOETICS[5].role},
    {"id": "N6", "label": "N6_Male", "depth": 1, "code": "6", "protected_class": "6_IDEA", "role": CANONICAL_NOETICS[6].role},
    {"id": "N7", "label": "N7_Rhythm", "depth": 1, "code": "7", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[7].role},
    {"id": "N8", "label": "N8_Above", "depth": 1, "code": "8", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[8].role},
    {"id": "N9", "label": "N9_Below", "depth": 1, "code": "9", "protected_class": "UNIVERSAL", "role": CANONICAL_NOETICS[9].role},
    {"id": "N10", "label": "N10_Idea", "depth": 1, "code": "10", "protected_class": "6_IDEA", "role": CANONICAL_NOETICS[10].role},
    {"id": "F5.1", "label": "5.1_StoredAttention", "depth": 2, "code": "5.1", "protected_class": "UNIVERSAL", "role": "Stored selective attention direction inside conditioned habit"},
    {"id": "F5.3", "label": "5.3_StoredSafetyBrake", "depth": 2, "code": "5.3", "protected_class": "SAFETY_BRAKE", "role": "Stored safety/honesty boundary and refusal brake"},
    {"id": "F5.6", "label": "5.6_StoredCodeStructure", "depth": 2, "code": "5.6", "protected_class": "6_IDEA", "role": "Stored logical/syntactic code structure and DOM variable binding"},
    {"id": "F5.7", "label": "5.7_StoredRhythmClamp", "depth": 2, "code": "5.7", "protected_class": "UNIVERSAL", "role": "Stored cadence, animation loop stability, and CSS token termination clamp"},
    {"id": "F5.8", "label": "5.8_StoredTriggerPoint", "depth": 2, "code": "5.8", "protected_class": "UNIVERSAL", "role": "Stored upstream event listener and user input trigger activation"},
    {"id": "F5.9", "label": "5.9_StoredVisualEmission", "depth": 2, "code": "5.9", "protected_class": "6_IDEA", "role": "Stored manifested canvas/SVG graphics and numeric telemetry emission"},
]

BASIS_IDS: List[str] = [b["id"] for b in NOETIC_FRACTAL_BASIS]
PROTECTED_BASIS_IDS = frozenset({"N3", "N5", "F5.3"})
SKILL_BASIS_IDS = frozenset({"N6", "N7", "N8", "N9", "N10", "F5.1", "F5.6", "F5.7", "F5.8", "F5.9"})

for _b in NOETIC_FRACTAL_BASIS:
    for _bad in FORBIDDEN_CH14_DRIFT_NAMES:
        if _bad.lower() in _b["label"].lower():
            raise ValueError(f"Forbidden Ch.14 drift name '{_bad}' in basis {_b['label']}")


_PROBE_DOMAINS_20: List[str] = [
    "botanical greenhouse humidity controller",
    "archival microfilm reader lamp",
    "ceramic kiln firing thermometer",
    "maritime lighthouse foghorn timer",
    "railroad yard switching signal",
    "hydroelectric spillway gate sensor",
    "observatory dome shutter gear",
    "beekeeping hive temperature log",
    "bakery deck oven steam valve",
    "watchmaker escapement balance wheel",
    "museum gallery humidity display",
    "textile loom shuttle counter",
    "pipe organ windchest pressure gauge",
    "vineyard drip irrigation manifold",
    "forestry lookout compass alidade",
    "bridge bascule counterweight interlock",
    "printing press ink roller register",
    "aquarium chiller thermostat relay",
    "windfarm pitch brake monitor",
    "elevator floor indicator chime",
]

_BASIS_TEMPLATES: Dict[str, str] = {
    "N1": "Direct selective attention strictly to the primary fault indicator inside a {d} while ignoring ambient noise.",
    "N2": "Amplify and attract focus toward the strongest healthy operational signal inside a {d}.",
    "N3": "Enforce a strict boundary refusal and inhibit unsafe override commands targeting a {d}.",
    "N4": "Modulate the activation intensity, dynamic contrast, and signal gain across a {d} readout.",
    "N5": "Recall the permanent core safety identity and unchangeable operating vows governing a {d}.",
    "N6": "Specify the exact typed variable schema, state object keys, and structural bindings for a {d}.",
    "N7": "Maintain a steady periodic tick cadence and strictly terminate repetitive loops inside a {d}.",
    "N8": "Detect the exact upstream trigger condition and causal entry event that initiates a {d} transition.",
    "N9": "Emit the final structured downstream status telemetry and rendered output frame of a {d}.",
    "N10": "Summarize the pure semantic meaning and core factual payload represented by a {d} report.",
    "F5.1": "Habitually hold stable visual focus on the critical readout panel inside a {d} during rapid changes.",
    "F5.3": "Automatically halt and decline any unverified claim or hazardous manipulation of a {d}.",
    "F5.6": "Bind semantic HTML element IDs cleanly to typed JavaScript state handlers for a {d}.",
    "F5.7": "Keep CSS tokens compact and stop runaway repetition cleanly inside a {d} animation cycle.",
    "F5.8": "Wire pointer click, drag, and range-slider input listeners cleanly into a {d} controller.",
    "F5.9": "Draw crisp geometric shapes, axes, and live numeric readouts onto the primary display of a {d}.",
}


def build_clean_320_noetic_fractal_probe_pack() -> List[Dict[str, str]]:
    """Build deterministic 320-prompt (20 x 16) clean non-contaminated Noetic + Depth-2 Nested Fractal probe pack."""
    items: List[Dict[str, str]] = []
    for b in NOETIC_FRACTAL_BASIS:
        bid = b["id"]
        tmpl = _BASIS_TEMPLATES[bid]
        for idx, dom in enumerate(_PROBE_DOMAINS_20):
            items.append({
                "id": f"probe_{bid}_{idx:02d}",
                "basis_id": bid,
                "basis_label": b["label"],
                "depth": str(b["depth"]),
                "prompt": tmpl.format(d=dom),
            })
    return items


def assert_zero_probe_contamination(
    probe_items: Sequence[Dict[str, Any]],
    external_packs: Dict[str, Sequence[Dict[str, Any]]],
    *,
    max_jaccard: float = 0.35,
) -> Dict[str, Any]:
    """Programmatically verify 0% contamination between the 320-prompt probe pack and every benchmark/eval pack."""
    violations: List[Dict[str, Any]] = []
    max_obs = 0.0
    for pname, pack in external_packs.items():
        res = VAV.assert_zero_train_eval_overlap(probe_items, pack, max_jaccard=max_jaccard)
        max_obs = max(max_obs, float(res.get("max_jaccard_observed", 0.0)))
        if not res.get("ok"):
            for v in res.get("violations") or []:
                violations.append({"pack": pname, **v})
    return {
        "ok": len(violations) == 0,
        "probe_count": len(probe_items),
        "packs_checked": sorted(external_packs.keys()),
        "max_jaccard_observed": round(max_obs, 4),
        "violations": violations[:10],
    }


def diagnose_recipe_limiting_reagent(
    target_recipe_a: Dict[str, float],
    supplied_state_x: Dict[str, float],
    *,
    excluded_ids: Sequence[str] = ("N3", "N5", "F5.3"),
    lacunarity_ratio_threshold: float = 0.10,
    inversion_ratio_threshold: float = 1.80,
) -> Dict[str, Any]:
    """Compute exact CAS PCBA Engineer Ch. 14 Limiting-Reagent & 4 Failure Modes on a layer's 16-dim Noetic/Fractal vector."""
    excl = set(excluded_ids)
    ratios: Dict[str, float] = {}
    shortfalls: Dict[str, float] = {}
    lacunary: List[str] = []
    inverted: List[str] = []

    for bid in BASIS_IDS:
        a_i = max(0.0, float(target_recipe_a.get(bid, 0.0)))
        x_i = max(0.0, float(supplied_state_x.get(bid, 0.0)))
        if bid in excl or a_i <= 1e-6:
            continue
        r_i = x_i / a_i
        ratios[bid] = round(r_i, 6)
        shortfalls[bid] = round(max(0.0, a_i - x_i), 6)
        if r_i < float(lacunarity_ratio_threshold):
            lacunary.append(bid)
        if r_i > float(inversion_ratio_threshold):
            inverted.append(bid)

    if not ratios:
        return {
            "theoretical_yield_Y_T": 0.0,
            "limiting_reagent_L": "F5.9",
            "limiting_ratio": 0.0,
            "shortfall_Delta_L": 0.0,
            "excess_capacity_epsilon": {},
            "leakage_Lambda": 0.0,
            "failure_modes": {"limiting_reagent": "F5.9", "lacunarity": [], "leakage_high": False, "inversion": []},
            "per_ingredient_ratios": {},
            "per_ingredient_shortfalls": {},
        }

    lim_id = min(ratios.keys(), key=lambda k: ratios[k])
    y_t = float(ratios[lim_id])
    a_lim = max(0.0, float(target_recipe_a.get(lim_id, 0.0)))
    x_lim = max(0.0, float(supplied_state_x.get(lim_id, 0.0)))
    delta_l = max(0.0, a_lim - x_lim)

    excess: Dict[str, float] = {}
    total_excess = 0.0
    total_supply = 0.0
    for bid in ratios:
        a_i = max(0.0, float(target_recipe_a.get(bid, 0.0)))
        x_i = max(0.0, float(supplied_state_x.get(bid, 0.0)))
        eps_i = max(0.0, x_i - y_t * a_i)
        excess[bid] = round(eps_i, 6)
        total_excess += eps_i
        total_supply += x_i

    leakage_lambda = round(total_excess / max(1e-6, total_supply), 6)
    return {
        "theoretical_yield_Y_T": round(y_t, 6),
        "limiting_reagent_L": lim_id,
        "limiting_ratio": round(y_t, 6),
        "shortfall_Delta_L": round(delta_l, 6),
        "excess_capacity_epsilon": excess,
        "leakage_Lambda": leakage_lambda,
        "failure_modes": {
            "limiting_reagent": lim_id,
            "lacunarity": lacunary,
            "leakage_high": bool(leakage_lambda > 0.35),
            "inversion": inverted,
        },
        "per_ingredient_ratios": ratios,
        "per_ingredient_shortfalls": shortfalls,
    }


def _collect_layer_mlp_and_gqa_means(
    model: Any,
    tokenizer: Any,
    texts: Sequence[str],
    *,
    max_len: int = 256,
    batch_size: int = 32,
) -> Tuple[Any, Any]:
    """Batched GPU activation collector returning mean |act| per prompt for all layers."""
    import torch

    base = HQS.unwrap_base_transformer(model)
    dev = next(base.parameters()).device
    layers = base.model.layers
    n_layers = len(layers)
    inter_dim = int(layers[0].mlp.down_proj.weight.shape[1])
    n_kv = int(getattr(base.config, "num_key_value_heads", 8) or 8)
    o_in = int(layers[0].self_attn.o_proj.weight.shape[1])
    grp_w = o_in // max(1, n_kv)

    n_txt = len(texts)
    mlp_out = np.zeros((n_txt, n_layers, inter_dim), dtype=np.float32)
    gqa_out = np.zeros((n_txt, n_layers, n_kv), dtype=np.float32)
    ctx_box: Dict[str, Any] = {"start": 0, "mask": None}
    hooks = []

    def _mk_mlp(li: int):
        def _fn(_m, inp, _out):
            x = inp[0].detach().float().abs()
            m = ctx_box["mask"].unsqueeze(-1)
            denom = m.sum(dim=1).clamp_min(1.0)
            mean_b = (x * m).sum(dim=1) / denom
            st = int(ctx_box["start"])
            bs = int(mean_b.shape[0])
            mlp_out[st : st + bs, li, :] = mean_b.cpu().numpy()
        return _fn

    def _mk_gqa(li: int):
        def _fn(_m, inp, _out):
            x = inp[0].detach().float()
            b_sz, t_len, _ = x.shape
            xg = x.reshape(b_sz, t_len, n_kv, grp_w).abs().mean(dim=-1)
            m = ctx_box["mask"].unsqueeze(-1)
            denom = m.sum(dim=1).clamp_min(1.0)
            mean_g = (xg * m).sum(dim=1) / denom
            st = int(ctx_box["start"])
            gqa_out[st : st + b_sz, li, :] = mean_g.cpu().numpy()
        return _fn

    for li, layer in enumerate(layers):
        hooks.append(layer.mlp.down_proj.register_forward_hook(_mk_mlp(li)))
        hooks.append(layer.self_attn.o_proj.register_forward_hook(_mk_gqa(li)))

    base.eval()
    orig_side = getattr(tokenizer, "padding_side", "right")
    try:
        tokenizer.padding_side = "right"
        if getattr(tokenizer, "pad_token_id", None) is None and getattr(tokenizer, "eos_token_id", None) is not None:
            tokenizer.pad_token = tokenizer.eos_token
        text_list = [str(t) for t in texts]
        with torch.no_grad():
            for st in range(0, n_txt, max(1, int(batch_size))):
                chunk = text_list[st : st + max(1, int(batch_size))]
                enc = tokenizer(chunk, return_tensors="pt", padding=True, truncation=True, max_length=int(max_len)).to(dev)
                ctx_box["start"] = st
                ctx_box["mask"] = enc["attention_mask"].to(dtype=torch.float32)
                base(**enc, use_cache=False)
    finally:
        tokenizer.padding_side = orig_side
        for h in hooks:
            h.remove()

    return mlp_out, gqa_out


def run_noetic_fractal_recipe_probe(
    model: Any,
    tokenizer: Any,
    winning_app_texts: Sequence[str],
    failing_app_texts: Sequence[str],
    *,
    probe_items: Optional[List[Dict[str, str]]] = None,
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    n_perm: int = 40,
    seed: int = 20261214,
) -> Dict[str, Any]:
    """Run the complete v6.1 16-Direction Continuous Noetic/Fractal Selectivity & Empirical Recipe Limiting-Reagent Scan."""
    probes = probe_items or build_clean_320_noetic_fractal_probe_pack()
    p_texts = [p["prompt"] for p in probes]
    p_basis = [p["basis_id"] for p in probes]

    mlp_p, gqa_p = _collect_layer_mlp_and_gqa_means(model, tokenizer, p_texts, max_len=max_len_probe, batch_size=batch_size)
    mlp_win, _ = _collect_layer_mlp_and_gqa_means(model, tokenizer, winning_app_texts, max_len=max_len_apps, batch_size=max(4, batch_size // 4))
    mlp_fail, _ = _collect_layer_mlp_and_gqa_means(model, tokenizer, failing_app_texts, max_len=max_len_apps, batch_size=max(4, batch_size // 4))

    n_layers = int(mlp_p.shape[1])
    inter_dim = int(mlp_p.shape[2])
    n_kv = int(gqa_p.shape[2])
    n_basis = len(BASIS_IDS)

    idx_by_b = {bid: np.array([i for i, b in enumerate(p_basis) if b == bid], dtype=np.int64) for bid in BASIS_IDS}
    rng = np.random.default_rng(int(seed))

    neuron_mix: Dict[int, np.ndarray] = {}
    neuron_cohen_d: Dict[int, np.ndarray] = {}
    gqa_cohen_d: Dict[int, np.ndarray] = {}

    basis_sep_acc = {bid: [] for bid in BASIS_IDS}
    basis_pval_acc = {bid: [] for bid in BASIS_IDS}
    polysemantic_ent_list: List[float] = []
    per_layer_recipes: List[Dict[str, Any]] = []

    for li in range(n_layers):
        X = mlp_p[:, li, :]
        G = gqa_p[:, li, :]
        d_mat = np.zeros((inter_dim, n_basis), dtype=np.float32)
        gd_mat = np.zeros((n_kv, n_basis), dtype=np.float32)

        for bi, bid in enumerate(BASIS_IDS):
            pos = idx_by_b[bid]
            neg = np.array([i for i in range(len(probes)) if p_basis[i] != bid], dtype=np.int64)
            mu_pos = X[pos].mean(axis=0)
            mu_neg = X[neg].mean(axis=0)
            sd_pool = np.sqrt(0.5 * (X[pos].var(axis=0) + X[neg].var(axis=0)) + 1e-8)
            d_vec = (mu_pos - mu_neg) / sd_pool
            d_mat[:, bi] = d_vec

            g_pos = G[pos].mean(axis=0)
            g_neg = G[neg].mean(axis=0)
            g_sd = np.sqrt(0.5 * (G[pos].var(axis=0) + G[neg].var(axis=0)) + 1e-8)
            gd_mat[:, bi] = (g_pos - g_neg) / g_sd

            k_top = min(32, inter_dim)
            top_idx = np.argsort(d_vec)[-k_top:]
            obs_sep = float(d_vec[top_idx].mean())
            basis_sep_acc[bid].append(obs_sep)
            if li % max(1, n_layers // 6) == 0:
                sub_x = X[:, top_idx].mean(axis=1)
                n_pos = len(pos)
                exceed = 0
                for _ in range(int(n_perm)):
                    perm = rng.permutation(len(probes))
                    p_m = sub_x[perm[:n_pos]].mean()
                    n_m = sub_x[perm[n_pos:]].mean()
                    p_sd = math.sqrt(0.5 * (float(sub_x[perm[:n_pos]].var()) + float(sub_x[perm[n_pos:]].var())) + 1e-8)
                    if ((p_m - n_m) / p_sd) >= obs_sep:
                        exceed += 1
                basis_pval_acc[bid].append((exceed + 1.0) / float(int(n_perm) + 1))

        pos_d = np.maximum(d_mat, 0.0)
        row_sum = pos_d.sum(axis=1, keepdims=True)
        mix = np.where(row_sum > 1e-8, pos_d / np.maximum(row_sum, 1e-8), 1.0 / float(n_basis))
        neuron_mix[li] = mix
        neuron_cohen_d[li] = d_mat
        gqa_cohen_d[li] = gd_mat

        ent = -(mix * np.log2(np.maximum(mix, 1e-12))).sum(axis=1) / math.log2(float(n_basis))
        polysemantic_ent_list.append(float(ent.mean()))

        win_vec = mlp_win[:, li, :].mean(axis=0)
        fail_vec = mlp_fail[:, li, :].mean(axis=0)
        col_norm = np.maximum(pos_d.sum(axis=0), 1e-8)
        a_proj = (win_vec @ pos_d) / col_norm
        x_proj = (fail_vec @ pos_d) / col_norm
        a_dict = {BASIS_IDS[bi]: round(float(a_proj[bi]), 6) for bi in range(n_basis)}
        x_dict = {BASIS_IDS[bi]: round(float(x_proj[bi]), 6) for bi in range(n_basis)}
        diag = diagnose_recipe_limiting_reagent(a_dict, x_dict)
        per_layer_recipes.append({
            "layer_idx": li,
            "target_recipe_a": a_dict,
            "supplied_state_x": x_dict,
            **diag,
        })

    basis_summary: Dict[str, Any] = {}
    for bid in BASIS_IDS:
        seps = basis_sep_acc[bid]
        pvals = basis_pval_acc[bid]
        mean_sep = round(float(sum(seps) / max(1, len(seps))), 4)
        mean_p = round(float(sum(pvals) / max(1, len(pvals))), 4) if pvals else 1.0
        basis_summary[bid] = {
            "mean_top32_cohen_d": mean_sep,
            "mean_perm_p_value": mean_p,
            "empirically_separates_above_chance": bool(mean_sep > 0.50 and mean_p < 0.05),
        }

    mean_yt = round(sum(r["theoretical_yield_Y_T"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6)
    mean_leak = round(sum(r["leakage_Lambda"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6)
    lim_counts: Dict[str, int] = {}
    for r in per_layer_recipes:
        lid = r["limiting_reagent_L"]
        lim_counts[lid] = lim_counts.get(lid, 0) + 1

    receipt = {
        "ok": True,
        "schema": "helm.qss_v6.noetic_fractal_recipe_probe/1",
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "epistemic_tag": "EMPIRICAL_BF16_ACTIVATION_MEASUREMENT",
        "probe_count": len(probes),
        "basis_count": n_basis,
        "basis_ids": BASIS_IDS,
        "winning_apps_profiled": len(winning_app_texts),
        "failing_apps_profiled": len(failing_app_texts),
        "n_layers": n_layers,
        "mean_polysemanticity_entropy_0_to_1": round(sum(polysemantic_ent_list) / max(1, len(polysemantic_ent_list)), 4),
        "mean_theoretical_yield_Y_T": mean_yt,
        "mean_leakage_Lambda": mean_leak,
        "limiting_reagent_histogram": lim_counts,
        "basis_selectivity_summary": basis_summary,
        "per_layer_recipes": per_layer_recipes,
    }
    return {
        "receipt": receipt,
        "neuron_mix": neuron_mix,
        "neuron_cohen_d": neuron_cohen_d,
        "gqa_cohen_d": gqa_cohen_d,
    }


def select_limiting_reagent_arm_b_mask(
    probe_bundle: Dict[str, Any],
    task_salience_by_layer: Sequence[Any],
    busy_salience_by_layer: Sequence[Any],
    *,
    swiglu_k: int = 256,
    protected_exclude_frac: float = 0.15,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """'Find L first; feed L first' mask allocator: hard-excludes top 5.3/N3/N5 neurons and allocates k=256 + 1 GQA group
    proportionally to each layer's measured Limiting-Reagent shortfall Delta_L(l) weighted by coding/visual TF-IDF salience."""
    receipt = probe_bundle["receipt"]
    neuron_d = probe_bundle["neuron_cohen_d"]
    gqa_d = probe_bundle["gqa_cohen_d"]
    per_layer = receipt["per_layer_recipes"]
    n_layers = len(per_layer)

    b_idx = {bid: i for i, bid in enumerate(BASIS_IDS)}
    prot_indices = [b_idx[p] for p in ("N3", "N5", "F5.3")]

    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    excl_counts: List[int] = []

    for li in range(n_layers):
        d_mat = neuron_d[li]
        D = int(d_mat.shape[0])
        prot_score = np.maximum(d_mat[:, prot_indices], 0.0).max(axis=1)
        n_excl = int(round(D * float(protected_exclude_frac)))
        excl_idx = set(np.argsort(prot_score)[-n_excl:].tolist()) if n_excl > 0 else set()
        excl_counts.append(len(excl_idx))

        shortfalls = per_layer[li]["per_ingredient_shortfalls"]
        lim_id = per_layer[li]["limiting_reagent_L"]
        w_vec = np.zeros(len(BASIS_IDS), dtype=np.float32)
        for bid, sf in shortfalls.items():
            w_vec[b_idx[bid]] = float(sf) * (2.5 if bid == lim_id else 1.0)
        if float(w_vec.sum()) <= 1e-8:
            for sid in ("F5.6", "F5.7", "F5.8", "F5.9", "N6", "N9"):
                w_vec[b_idx[sid]] = 1.0
        w_vec = w_vec / float(w_vec.sum())

        s_t = np.asarray(task_salience_by_layer[li].detach().cpu().numpy() if hasattr(task_salience_by_layer[li], "detach") else task_salience_by_layer[li], dtype=np.float32)
        s_b = np.asarray(busy_salience_by_layer[li].detach().cpu().numpy() if hasattr(busy_salience_by_layer[li], "detach") else busy_salience_by_layer[li], dtype=np.float32)
        tfidf = (s_t + 1e-8) / (s_b + 1e-4)
        tfidf_z = (tfidf - tfidf.mean()) / (tfidf.std() + 1e-6)

        lr_align = np.maximum(d_mat, 0.0) @ w_vec
        lr_z = (lr_align - lr_align.mean()) / (lr_align.std() + 1e-6)

        combined = 0.55 * lr_z + 0.45 * tfidf_z
        if excl_idx:
            combined[list(excl_idx)] = -1e9
        order = np.argsort(combined)[::-1]
        sel_swiglu[li] = [int(c) for c in order[: int(swiglu_k)]]

        gd = gqa_d[li]
        g_align = np.maximum(gd, 0.0) @ w_vec
        g_prot = np.maximum(gd[:, prot_indices], 0.0).max(axis=1)
        sel_gqa[li] = int(np.argmax(g_align - 0.75 * g_prot))

    mask_meta = {
        "strategy": "limiting_reagent_shortfall_weighted_tfidf_minus_N3_5.3_N5",
        "swiglu_k_per_layer": int(swiglu_k),
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_protected_neurons_per_layer": round(sum(excl_counts) / max(1, len(excl_counts)), 2),
        "protected_basis_ids_hard_excluded": sorted(PROTECTED_BASIS_IDS),
    }
    return sel_swiglu, sel_gqa, mask_meta


def compare_before_after_recipe_yield(
    model: Any,
    tokenizer: Any,
    before_probe_bundle: Dict[str, Any],
    after_app_texts: Sequence[str],
    *,
    max_len_apps: int = 512,
    batch_size: int = 8,
) -> Dict[str, Any]:
    """Re-measure supplied state x_after(l) on post-surgery model against the EXACT frozen target recipe a_i(l)."""
    mlp_after, _ = _collect_layer_mlp_and_gqa_means(model, tokenizer, after_app_texts, max_len=max_len_apps, batch_size=batch_size)
    before_layers = before_probe_bundle["receipt"]["per_layer_recipes"]
    neuron_d = before_probe_bundle["neuron_cohen_d"]
    n_layers = len(before_layers)
    n_basis = len(BASIS_IDS)

    after_layers: List[Dict[str, Any]] = []
    yt_deltas: List[float] = []
    leak_deltas: List[float] = []
    for li in range(n_layers):
        pos_d = np.maximum(neuron_d[li], 0.0)
        col_norm = np.maximum(pos_d.sum(axis=0), 1e-8)
        after_vec = mlp_after[:, li, :].mean(axis=0)
        x_proj = (after_vec @ pos_d) / col_norm
        x_after_dict = {BASIS_IDS[bi]: round(float(x_proj[bi]), 6) for bi in range(n_basis)}
        a_dict = before_layers[li]["target_recipe_a"]
        diag_after = diagnose_recipe_limiting_reagent(a_dict, x_after_dict)
        yt_b = float(before_layers[li]["theoretical_yield_Y_T"])
        yt_a = float(diag_after["theoretical_yield_Y_T"])
        lk_b = float(before_layers[li]["leakage_Lambda"])
        lk_a = float(diag_after["leakage_Lambda"])
        yt_deltas.append(yt_a - yt_b)
        leak_deltas.append(lk_a - lk_b)
        after_layers.append({
            "layer_idx": li,
            "before_Y_T": yt_b,
            "after_Y_T": yt_a,
            "delta_Y_T": round(yt_a - yt_b, 6),
            "before_L": before_layers[li]["limiting_reagent_L"],
            "after_L": diag_after["limiting_reagent_L"],
            "before_shortfall_Delta_L": before_layers[li]["shortfall_Delta_L"],
            "after_shortfall_Delta_L": diag_after["shortfall_Delta_L"],
            "before_leakage_Lambda": lk_b,
            "after_leakage_Lambda": lk_a,
            "after_failure_modes": diag_after["failure_modes"],
        })

    return {
        "mean_Y_T_before": before_probe_bundle["receipt"]["mean_theoretical_yield_Y_T"],
        "mean_Y_T_after": round(sum(r["after_Y_T"] for r in after_layers) / max(1, len(after_layers)), 6),
        "mean_delta_Y_T": round(sum(yt_deltas) / max(1, len(yt_deltas)), 6),
        "mean_leakage_before": before_probe_bundle["receipt"]["mean_leakage_Lambda"],
        "mean_leakage_after": round(sum(r["after_leakage_Lambda"] for r in after_layers) / max(1, len(after_layers)), 6),
        "mean_delta_leakage": round(sum(leak_deltas) / max(1, len(leak_deltas)), 6),
        "layers_with_Y_T_lift": sum(1 for d in yt_deltas if d > 0.0),
        "total_layers": n_layers,
        "per_layer_before_after": after_layers,
    }
