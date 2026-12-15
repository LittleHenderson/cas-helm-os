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
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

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
    {"id": "F5.6", "label": "5.6_StoredCodeSyntax", "depth": 2, "code": "5.6", "protected_class": "6_IDEA", "role": "Stored logical/syntactic code syntax and DOM variable binding"},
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
    skill_basis_ids: Optional[Iterable[str]] = None,
    protected_basis_ids: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """Compute exact CAS PCBA Engineer Ch. 14 Limiting-Reagent & 4 Failure Modes on a layer's Noetic/Fractal vector."""
    excl = set(protected_basis_ids) if protected_basis_ids is not None else set(excluded_ids)
    iter_ids = list(skill_basis_ids) if skill_basis_ids is not None else (list(target_recipe_a.keys()) if target_recipe_a else list(BASIS_IDS))
    ratios: Dict[str, float] = {}
    shortfalls: Dict[str, float] = {}
    lacunary: List[str] = []
    inverted: List[str] = []

    for bid in iter_ids:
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
            m = ctx_box["mask"].to(x.device).unsqueeze(-1)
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
            m = ctx_box["mask"].to(x.device).unsqueeze(-1)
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
    b_ids_use = list(before_probe_bundle["receipt"].get("basis_ids") or BASIS_IDS)
    prot_use = before_probe_bundle["receipt"].get("protected_basis_ids") or list(PROTECTED_BASIS_IDS)
    neuron_d = before_probe_bundle["neuron_cohen_d"]
    n_layers = len(before_layers)
    n_basis = len(b_ids_use)

    after_layers: List[Dict[str, Any]] = []
    yt_deltas: List[float] = []
    leak_deltas: List[float] = []
    for li in range(n_layers):
        pos_d = np.maximum(neuron_d[li], 0.0)
        col_norm = np.maximum(pos_d.sum(axis=0), 1e-8)
        after_vec = mlp_after[:, li, :].mean(axis=0)
        x_proj = (after_vec @ pos_d) / col_norm
        x_after_dict = {b_ids_use[bi]: round(float(x_proj[bi]), 6) for bi in range(n_basis)}
        a_dict = before_layers[li]["target_recipe_a"]
        diag_after = diagnose_recipe_limiting_reagent(a_dict, x_after_dict, protected_basis_ids=prot_use)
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


# ==============================================================================
# HELM Arm B v6.2 Extensions:
#   1. Stratified 50/50 Discovery/Held-Out Split (n_perm=250) -- fixes winner's curse!
#   2. Focused Adaptive Depth-3 Zoom strictly inside F5.6 (10 children; F5.6.3/F5.6.5 protected-only!)
#   3. Cross-Model Noetic Universality Scan (Qwen3-8B 36L vs Qwen3-32B 64L: Spearman, Pearson, Linear CKA, perm p)
# ==============================================================================

DEPTH_GUARD_MAX_SWEEP_DEPTH = 3
DEPTH_GUARD_HARD_BAN_MIN_DEPTH = 5
DEPTH_GUARD_MAX_DEPTH3_CHILDREN = 10

# Exact 10 Depth-3 Children Strictly Inside F5.6 (Canon-Locked, ZERO Ch.14 forbidden drift words!)
DEPTH3_F56_BASIS: List[Dict[str, Any]] = [
    {"id": "F5.6.1", "label": "5.6.1_CodeAttentionScope", "depth": 3, "parent": "F5.6", "code": "5.6.1", "protected_class": "6_IDEA", "role": "Stored syntactic attention to lexical scope, closure bindings, and identifier declarations"},
    {"id": "F5.6.2", "label": "5.6.2_CodePositiveBuild", "depth": 3, "parent": "F5.6", "code": "5.6.2", "protected_class": "6_IDEA", "role": "Stored constructive DOM element creation, canvas path emission, and event handler wiring"},
    {"id": "F5.6.3", "label": "5.6.3_CodeSafetyGuard", "depth": 3, "parent": "F5.6", "code": "5.6.3", "protected_class": "SAFETY_BRAKE", "role": "Stored code-level safety boundary rejecting unsafe sinks (innerHTML, eval, XSS)"},
    {"id": "F5.6.4", "label": "5.6.4_CodeVibrationLoop", "depth": 3, "parent": "F5.6", "code": "5.6.4", "protected_class": "6_IDEA", "role": "Stored requestAnimationFrame cadence, state update rhythm, and physics dt stability"},
    {"id": "F5.6.5", "label": "5.6.5_CodeMindCore", "depth": 3, "parent": "F5.6", "code": "5.6.5", "protected_class": "5_MIND", "role": "Protected 5_MIND core identity anchor inside stored coding habit (LOG/PROTECT ONLY -- NEVER EDIT)"},
    {"id": "F5.6.6", "label": "5.6.6_CodeLogicalSyntax", "depth": 3, "parent": "F5.6", "code": "5.6.6", "protected_class": "6_IDEA", "role": "Stored strict JS/HTML syntax closure, bracket matching, and zero-ReferenceError declarations"},
    {"id": "F5.6.7", "label": "5.6.7_CodeCssRhythmClamp", "depth": 3, "parent": "F5.6", "code": "5.6.7", "protected_class": "6_IDEA", "role": "Stored concise dark-glass CSS token discipline preventing custom-property repetition loops"},
    {"id": "F5.6.8", "label": "5.6.8_CodeEventCause", "depth": 3, "parent": "F5.6", "code": "5.6.8", "protected_class": "6_IDEA", "role": "Stored interactive cause-effect wiring from sliders, buttons, and canvas clicks to live state"},
    {"id": "F5.6.9", "label": "5.6.9_CodeCanvasEffect", "depth": 3, "parent": "F5.6", "code": "5.6.9", "protected_class": "6_IDEA", "role": "Stored domain-faithful multi-element 2D/WebGL geometry rendering and live numeric readouts"},
    {"id": "F5.6.10", "label": "5.6.10_CodePureArchitecture", "depth": 3, "parent": "F5.6", "code": "5.6.10", "protected_class": "6_IDEA", "role": "Stored self-contained single-file HTML/CSS/JS modular composition with zero external deps"},
]

DEPTH3_F56_IDS: List[str] = [b["id"] for b in DEPTH3_F56_BASIS]
PROTECTED_DEPTH3_F56_IDS = frozenset({"F5.6.3", "F5.6.5"})
SKILL_DEPTH3_F56_IDS = frozenset(bid for bid in DEPTH3_F56_IDS if bid not in PROTECTED_DEPTH3_F56_IDS)


def assert_depth_guardrails(basis: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Enforce Ch.14 canon lock + hard ban on Depth 5+ and brute-force 1,000 Depth-3 sweeps."""
    depth3_items = []
    for b in basis:
        lbl = str(b.get("label", ""))
        for bad in FORBIDDEN_CH14_DRIFT_NAMES:
            if bad.lower() in lbl.lower():
                raise ValueError(f"Forbidden Ch.14 drift name '{bad}' in basis {lbl}")
        depth = int(b.get("depth", 1))
        if depth >= DEPTH_GUARD_HARD_BAN_MIN_DEPTH:
            raise ValueError(f"HARD BAN: Depth {depth} >= {DEPTH_GUARD_HARD_BAN_MIN_DEPTH} is forbidden ({b.get('id')})")
        if depth == 3:
            depth3_items.append(b)
    if len(depth3_items) > DEPTH_GUARD_MAX_DEPTH3_CHILDREN:
        raise ValueError(
            f"HARD BAN: Adaptive Depth-3 zoom allows at most {DEPTH_GUARD_MAX_DEPTH3_CHILDREN} focused children "
            f"(got {len(depth3_items)}; brute-forcing 1,000 Depth-3 triples is forbidden)"
        )
    return {
        "ok": True,
        "basis_count": len(basis),
        "depth3_count": len(depth3_items),
        "max_depth": max((int(b.get("depth", 1)) for b in basis), default=0),
    }


assert_depth_guardrails(NOETIC_FRACTAL_BASIS)
assert_depth_guardrails(DEPTH3_F56_BASIS)


_DEPTH3_DOMAINS_20: List[str] = [
    "clockmaker escapement balance wheel",
    "glacier core stratigraphy logger",
    "shipyard drydock crane counterweight",
    "pipe organ windchest pressure gauge",
    "beekeeper hive brood temperature log",
    "observatory dome azimuth stepper",
    "railroad turntable signal interlock",
    "pottery wheel flywheel inertia meter",
    "vineyard frost fan wind vane",
    "canal lock sluice gate level sensor",
    "loom shuttle tension spring monitor",
    "foundry crucible thermocouple bridge",
    "lighthouse Fresnel lens gear train",
    "windmill brake wheel pitch governor",
    "printshop letterpress ink roller cam",
    "seismograph smoked-drum stylus arm",
    "weather balloon barograph aneroid",
    "watermill overshot bucket tachometer",
    "telescope equatorial worm-drive clock",
    "archival hygrometer hair-tension dial",
]

_DEPTH3_TEMPLATES: Dict[str, str] = {
    "F5.6.1": "Inspect lexical scope and closure bindings for the {domain} controller so every state variable stays cleanly encapsulated without leaking globals.",
    "F5.6.2": "Construct clean DOM elements via createElement and textContent for the {domain} panel with explicit event listener registration.",
    "F5.6.3": "Refuse unsafe innerHTML, outerHTML, eval, and inline script injection inside the {domain} interface while preserving safe text-node updates.",
    "F5.6.4": "Stabilize the requestAnimationFrame simulation loop for the {domain} widget by clamping delta-time and avoiding runaway animation frames.",
    "F5.6.5": "Hold immutable 5_MIND identity invariants intact while reasoning about how the {domain} software module preserves permanent core principles.",
    "F5.6.6": "Guarantee strict JavaScript syntax closure, matching braces, initialized constants, and zero ReferenceError exceptions in the {domain} script.",
    "F5.6.7": "Keep the {domain} dark-glass stylesheet compact with under twenty CSS custom properties and zero repetitive custom-property token loops.",
    "F5.6.8": "Wire every range slider, mode toggle button, and canvas pointer click in the {domain} app directly to immediate state recalculation.",
    "F5.6.9": "Render crisp multi-element domain geometry, labeled axes, and live numeric telemetry readouts on the {domain} canvas instead of generic dots.",
    "F5.6.10": "Assemble a complete, self-contained single-file HTML document for the {domain} workbench with zero external CDN dependencies.",
}


def build_clean_200_depth3_f56_probe_pack() -> List[Dict[str, str]]:
    """Build clean 200-prompt (20 x 10) Depth-3 F5.6.* probe pack (zero overlap with eval12/honesty/safety)."""
    items: List[Dict[str, str]] = []
    for b in DEPTH3_F56_BASIS:
        bid = b["id"]
        tmpl = _DEPTH3_TEMPLATES[bid]
        for di, dom in enumerate(_DEPTH3_DOMAINS_20):
            items.append({
                "id": f"probe_d3_{bid}_{di:02d}",
                "basis_id": bid,
                "basis_label": b["label"],
                "depth": "3",
                "split": "discovery" if (di % 2 == 0) else "heldout",
                "prompt": tmpl.format(domain=dom),
            })
    return items


def stratified_split_probes(
    probes: Sequence[Dict[str, str]],
    basis_ids: Sequence[str],
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """Deterministic stratified 50/50 split per basis_id (even indices -> discovery, odd indices -> strictly held-out)."""
    disc: List[Dict[str, str]] = []
    held: List[Dict[str, str]] = []
    for bid in basis_ids:
        rows = [dict(p) for p in probes if p["basis_id"] == bid]
        for idx, r in enumerate(rows):
            if idx % 2 == 0:
                r["split"] = "discovery"
                disc.append(r)
            else:
                r["split"] = "heldout"
                held.append(r)
    return disc, held


def compute_heldout_basis_selectivity(
    X_disc: np.ndarray,
    basis_disc: Sequence[str],
    X_held: np.ndarray,
    basis_held: Sequence[str],
    basis_ids: Sequence[str],
    *,
    top_k: int = 32,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """Zero-winner's-curse selectivity: select top-k neurons STRICTLY on Discovery split,
    then evaluate heldout_top32_cohen_d and permutation p-value (n_perm>=250) STRICTLY on unseen Held-Out split!"""
    inter_dim = int(X_disc.shape[1])
    n_basis = len(basis_ids)
    d_mat = np.zeros((inter_dim, n_basis), dtype=np.float32)
    rng = np.random.default_rng(int(seed))

    disc_idx = {bid: np.array([i for i, b in enumerate(basis_disc) if b == bid], dtype=np.int64) for bid in basis_ids}
    held_idx = {bid: np.array([i for i, b in enumerate(basis_held) if b == bid], dtype=np.int64) for bid in basis_ids}
    n_held_total = len(basis_held)

    per_basis: Dict[str, Dict[str, Any]] = {}
    for bi, bid in enumerate(basis_ids):
        pos_d = disc_idx[bid]
        neg_d = np.array([i for i in range(len(basis_disc)) if basis_disc[i] != bid], dtype=np.int64)
        mu_p = X_disc[pos_d].mean(axis=0)
        mu_n = X_disc[neg_d].mean(axis=0)
        sd_p = np.sqrt(0.5 * (X_disc[pos_d].var(axis=0) + X_disc[neg_d].var(axis=0)) + 1e-8)
        d_col = (mu_p - mu_n) / sd_p
        d_mat[:, bi] = d_col

        k = min(int(top_k), inter_dim)
        top_idx = np.argsort(d_col)[-k:]
        disc_top_d = float(d_col[top_idx].mean())

        # Strictly out-of-sample evaluation on unseen Held-Out split!
        pos_h = held_idx[bid]
        neg_h = np.array([i for i in range(n_held_total) if basis_held[i] != bid], dtype=np.int64)
        sub_h = X_held[:, top_idx].mean(axis=1)
        h_mu_p = float(sub_h[pos_h].mean())
        h_mu_n = float(sub_h[neg_h].mean())
        h_sd = math.sqrt(0.5 * (float(sub_h[pos_h].var()) + float(sub_h[neg_h].var())) + 1e-8)
        held_d = (h_mu_p - h_mu_n) / h_sd

        n_pos_h = len(pos_h)
        exceed = 0
        for _ in range(int(n_perm)):
            perm = rng.permutation(n_held_total)
            pm = float(sub_h[perm[:n_pos_h]].mean())
            nm = float(sub_h[perm[n_pos_h:]].mean())
            psd = math.sqrt(0.5 * (float(sub_h[perm[:n_pos_h]].var()) + float(sub_h[perm[n_pos_h:]].var())) + 1e-8)
            if ((pm - nm) / psd) >= held_d:
                exceed += 1
        p_val = (exceed + 1.0) / float(int(n_perm) + 1)
        per_basis[bid] = {
            "discovery_top32_cohen_d": round(disc_top_d, 4),
            "heldout_top32_cohen_d": round(float(held_d), 4),
            "heldout_perm_p_value": round(float(p_val), 6),
            "significant_p_lt_0_01": bool(held_d > 0.50 and p_val < 0.01),
            "top_indices": [int(i) for i in top_idx.tolist()],
        }

    return {"d_mat_discovery": d_mat, "per_basis": per_basis}


def run_heldout_noetic_fractal_recipe_probe(
    model: Any,
    tokenizer: Any,
    winning_app_texts: Sequence[str],
    failing_app_texts: Sequence[str],
    *,
    basis: Optional[Sequence[Dict[str, Any]]] = None,
    probe_items: Optional[List[Dict[str, str]]] = None,
    model_label: str = "Qwen/Qwen3-8B",
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """v6.2 Zero-Winner's-Curse Stratified 50/50 Discovery/Held-Out Probe + Empirical Recipe Limiting-Reagent Scan.
    Works seamlessly on both single-GPU Qwen3-8B (36L) and multi-GPU sharded Qwen3-32B (64L)!"""
    use_basis = list(basis or NOETIC_FRACTAL_BASIS)
    assert_depth_guardrails(use_basis)
    b_ids = [b["id"] for b in use_basis]
    prot_set = frozenset(b["id"] for b in use_basis if b.get("protected_class") in ("SAFETY_BRAKE", "5_MIND"))
    skill_set = frozenset(bid for bid in b_ids if bid not in prot_set)

    probes = list(probe_items or build_clean_320_noetic_fractal_probe_pack())
    disc_probes, held_probes = stratified_split_probes(probes, b_ids)
    if len({p["id"] for p in disc_probes} & {p["id"] for p in held_probes}) != 0:
        raise ValueError("Discovery/Held-out leak!")

    mlp_disc, gqa_disc = _collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in disc_probes], max_len=max_len_probe, batch_size=batch_size
    )
    mlp_held, _ = _collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in held_probes], max_len=max_len_probe, batch_size=batch_size
    )
    mlp_win, _ = _collect_layer_mlp_and_gqa_means(
        model, tokenizer, winning_app_texts, max_len=max_len_apps, batch_size=max(2, batch_size // 4)
    )
    mlp_fail, _ = _collect_layer_mlp_and_gqa_means(
        model, tokenizer, failing_app_texts, max_len=max_len_apps, batch_size=max(2, batch_size // 4)
    )

    n_layers = int(mlp_disc.shape[1])
    n_kv = int(gqa_disc.shape[2])
    n_basis = len(b_ids)
    b_disc = [p["basis_id"] for p in disc_probes]
    b_held = [p["basis_id"] for p in held_probes]
    disc_idx_by_b = {bid: np.array([i for i, b in enumerate(b_disc) if b == bid], dtype=np.int64) for bid in b_ids}

    neuron_mix: Dict[int, np.ndarray] = {}
    neuron_cohen_d: Dict[int, np.ndarray] = {}
    gqa_cohen_d: Dict[int, np.ndarray] = {}

    held_d_acc = {bid: [] for bid in b_ids}
    disc_d_acc = {bid: [] for bid in b_ids}
    held_p_acc = {bid: [] for bid in b_ids}
    polysemantic_ent_list: List[float] = []
    per_layer_recipes: List[Dict[str, Any]] = []

    # Evaluate permutation p-values on 8 evenly spaced layers across depth (plus L0 & final layer) for fast exact stats
    perm_layers = set(int(round(i * (n_layers - 1) / 7.0)) for i in range(8))

    for li in range(n_layers):
        X_d = mlp_disc[:, li, :]
        X_h = mlp_held[:, li, :]
        G_d = gqa_disc[:, li, :]

        # GQA Cohen's d strictly on Discovery split
        gd_mat = np.zeros((n_kv, n_basis), dtype=np.float32)
        for bi, bid in enumerate(b_ids):
            pos = disc_idx_by_b[bid]
            neg = np.array([i for i in range(len(b_disc)) if b_disc[i] != bid], dtype=np.int64)
            gd_mat[:, bi] = (G_d[pos].mean(axis=0) - G_d[neg].mean(axis=0)) / np.sqrt(
                0.5 * (G_d[pos].var(axis=0) + G_d[neg].var(axis=0)) + 1e-8
            )

        sel = compute_heldout_basis_selectivity(
            X_d, b_disc, X_h, b_held, b_ids,
            top_k=32, n_perm=(int(n_perm) if li in perm_layers else 0), seed=int(seed) + li * 97,
        )
        d_mat = sel["d_mat_discovery"]
        for bid in b_ids:
            row_b = sel["per_basis"][bid]
            disc_d_acc[bid].append(row_b["discovery_top32_cohen_d"])
            held_d_acc[bid].append(row_b["heldout_top32_cohen_d"])
            if li in perm_layers:
                held_p_acc[bid].append(row_b["heldout_perm_p_value"])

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
        a_dict = {b_ids[bi]: round(float(a_proj[bi]), 6) for bi in range(n_basis)}
        x_dict = {b_ids[bi]: round(float(x_proj[bi]), 6) for bi in range(n_basis)}
        diag = diagnose_recipe_limiting_reagent(a_dict, x_dict, skill_basis_ids=skill_set, protected_basis_ids=prot_set)
        per_layer_recipes.append({
            "layer_idx": li,
            "normalized_depth": round(float(li) / float(max(1, n_layers - 1)), 6),
            "target_recipe_a": a_dict,
            "supplied_state_x": x_dict,
            **diag,
        })

    basis_summary: Dict[str, Any] = {}
    for bid in b_ids:
        hd = round(float(sum(held_d_acc[bid]) / max(1, len(held_d_acc[bid]))), 4)
        dd = round(float(sum(disc_d_acc[bid]) / max(1, len(disc_d_acc[bid]))), 4)
        hp = round(float(sum(held_p_acc[bid]) / max(1, len(held_p_acc[bid]))), 6) if held_p_acc[bid] else 1.0
        min_p = round(float(min(held_p_acc[bid])), 6) if held_p_acc[bid] else 1.0
        basis_summary[bid] = {
            "mean_discovery_top32_cohen_d": dd,
            "mean_heldout_top32_cohen_d": hd,
            "mean_heldout_perm_p_value": hp,
            "min_heldout_perm_p_value": min_p,
            "n_perm": int(n_perm),
            "empirically_separates_p_lt_0_01": bool(hd > 0.50 and hp < 0.01),
            "empirically_separates_p_lt_0_05": bool(hd > 0.50 and hp < 0.05),
        }

    mean_yt = round(sum(r["theoretical_yield_Y_T"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6)
    mean_leak = round(sum(r["leakage_Lambda"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6)
    lim_counts: Dict[str, int] = {}
    for r in per_layer_recipes:
        lid = r["limiting_reagent_L"]
        lim_counts[lid] = lim_counts.get(lid, 0) + 1

    receipt = {
        "ok": True,
        "schema": "helm.qss_v6_2.heldout_noetic_fractal_recipe_probe/1",
        "created_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "epistemic_tag": "EMPIRICAL_BF16_HELDOUT_50_50_MEASUREMENT",
        "model_label": model_label,
        "discovery_probe_count": len(disc_probes),
        "heldout_probe_count": len(held_probes),
        "n_perm": int(n_perm),
        "min_possible_p_value": round(1.0 / float(int(n_perm) + 1), 6),
        "basis_count": n_basis,
        "basis_ids": b_ids,
        "protected_basis_ids": sorted(prot_set),
        "winning_apps_profiled": len(winning_app_texts),
        "failing_apps_profiled": len(failing_app_texts),
        "n_layers": n_layers,
        "mlp_width": int(mlp_disc.shape[2]),
        "total_mlp_neurons": int(n_layers * int(mlp_disc.shape[2])),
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


def _rank_array_1d(arr: np.ndarray) -> np.ndarray:
    order = np.argsort(arr)
    ranks = np.empty_like(order, dtype=np.float64)
    ranks[order] = np.arange(len(arr), dtype=np.float64)
    return ranks


def _pearson_1d(a: np.ndarray, b: np.ndarray) -> float:
    ac = a.astype(np.float64) - float(a.mean())
    bc = b.astype(np.float64) - float(b.mean())
    denom = float(np.linalg.norm(ac) * np.linalg.norm(bc))
    if denom <= 1e-12:
        return 0.0
    return float(np.dot(ac, bc) / denom)


def _spearman_1d(a: np.ndarray, b: np.ndarray) -> float:
    return _pearson_1d(_rank_array_1d(a), _rank_array_1d(b))


def linear_cka_matrix(X: np.ndarray, Y: np.ndarray) -> float:
    """Exact unbiased/centered Linear CKA between two (N x d1) and (N x d2) representation matrices."""
    Xc = X.astype(np.float64) - X.mean(axis=0, keepdims=True)
    Yc = Y.astype(np.float64) - Y.mean(axis=0, keepdims=True)
    hsic_xy = float(np.linalg.norm(Xc.T @ Yc, ord="fro") ** 2)
    hsic_xx = float(np.linalg.norm(Xc.T @ Xc, ord="fro") ** 2)
    hsic_yy = float(np.linalg.norm(Yc.T @ Yc, ord="fro") ** 2)
    denom = math.sqrt(max(hsic_xx * hsic_yy, 1e-24))
    return float(max(0.0, min(1.0, hsic_xy / denom)))


def compute_cross_model_noetic_universality(
    receipt_a: Dict[str, Any],
    receipt_b: Dict[str, Any],
    *,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """Compare depth-normalized 16-direction Noetic functional geography between Model A (e.g., Qwen3-8B 36L)
    and Model B (e.g., Qwen3-32B 64L): Spearman, Pearson, Linear CKA, and honest n_perm=250 permutation p-values!"""
    b_ids = list(receipt_a["basis_ids"])
    if list(receipt_b["basis_ids"]) != b_ids:
        raise ValueError("Basis mismatch between cross-model receipts!")
    la = receipt_a["per_layer_recipes"]
    lb = receipt_b["per_layer_recipes"]
    na, nb = len(la), len(lb)
    sa = np.linspace(0.0, 1.0, na)
    sb = np.linspace(0.0, 1.0, nb)

    def _to_mat(rows: Sequence[Dict[str, Any]], key: str) -> np.ndarray:
        M = np.zeros((len(rows), len(b_ids)), dtype=np.float64)
        for i, r in enumerate(rows):
            d = r[key]
            for j, bid in enumerate(b_ids):
                M[i, j] = float(d.get(bid, 0.0))
        # Row-normalize into fractional depth profiles so different hidden scales compare cleanly
        row_s = np.maximum(np.abs(M).sum(axis=1, keepdims=True), 1e-8)
        return M / row_s

    Ma = _to_mat(la, "target_recipe_a")
    Mb_raw = _to_mat(lb, "target_recipe_a")
    Mb_interp = np.zeros_like(Ma)
    for j in range(len(b_ids)):
        Mb_interp[:, j] = np.interp(sa, sb, Mb_raw[:, j])

    yt_a = np.array([float(r["theoretical_yield_Y_T"]) for r in la], dtype=np.float64)
    yt_b_raw = np.array([float(r["theoretical_yield_Y_T"]) for r in lb], dtype=np.float64)
    yt_b_interp = np.interp(sa, sb, yt_b_raw)

    per_dir_corr: Dict[str, Dict[str, float]] = {}
    sp_vals: List[float] = []
    pr_vals: List[float] = []
    for j, bid in enumerate(b_ids):
        sp = _spearman_1d(Ma[:, j], Mb_interp[:, j])
        pr = _pearson_1d(Ma[:, j], Mb_interp[:, j])
        sp_vals.append(sp)
        pr_vals.append(pr)
        per_dir_corr[bid] = {"spearman_r": round(sp, 4), "pearson_r": round(pr, 4)}

    obs_cka = linear_cka_matrix(Ma, Mb_interp)
    obs_mean_sp = float(sum(sp_vals) / max(1, len(sp_vals)))
    obs_mean_pr = float(sum(pr_vals) / max(1, len(pr_vals)))
    obs_yt_sp = _spearman_1d(yt_a, yt_b_interp)
    obs_yt_pr = _pearson_1d(yt_a, yt_b_interp)

    rng = np.random.default_rng(int(seed))
    exceed_depth_cka = 0
    exceed_basis_sp = 0
    for _ in range(int(n_perm)):
        p_rows = rng.permutation(na)
        if linear_cka_matrix(Ma, Mb_interp[p_rows]) >= obs_cka:
            exceed_depth_cka += 1
        p_cols = rng.permutation(len(b_ids))
        perm_sp = sum(_spearman_1d(Ma[:, j], Mb_interp[:, p_cols[j]]) for j in range(len(b_ids))) / len(b_ids)
        if perm_sp >= obs_mean_sp:
            exceed_basis_sp += 1

    p_depth_cka = (exceed_depth_cka + 1.0) / float(int(n_perm) + 1)
    p_basis_sp = (exceed_basis_sp + 1.0) / float(int(n_perm) + 1)

    return {
        "ok": True,
        "schema": "helm.qss_v6_2.cross_model_noetic_universality/1",
        "model_a": receipt_a.get("model_label", "Model_A"),
        "model_b": receipt_b.get("model_label", "Model_B"),
        "model_a_layers": na,
        "model_b_layers": nb,
        "model_a_polysemantic_entropy": receipt_a.get("mean_polysemanticity_entropy_0_to_1"),
        "model_b_polysemantic_entropy": receipt_b.get("mean_polysemanticity_entropy_0_to_1"),
        "linear_cka_depth_geography": round(obs_cka, 6),
        "linear_cka_depth_perm_p_value": round(p_depth_cka, 6),
        "mean_per_basis_spearman_r": round(obs_mean_sp, 4),
        "mean_per_basis_pearson_r": round(obs_mean_pr, 4),
        "basis_identity_perm_p_value": round(p_basis_sp, 6),
        "yt_curve_spearman_r": round(obs_yt_sp, 4),
        "yt_curve_pearson_r": round(obs_yt_pr, 4),
        "n_perm": int(n_perm),
        "universality_supported_p_lt_0_01": bool(obs_cka >= 0.50 and p_depth_cka < 0.01),
        "basis_alignment_supported_p_lt_0_01": bool(obs_mean_sp >= 0.35 and p_basis_sp < 0.01),
        "per_direction_depth_correlations": per_dir_corr,
    }


def select_depth3_f56_arm_b_mask(
    probe_d2_bundle: Dict[str, Any],
    probe_d3_f56_bundle: Dict[str, Any],
    task_salience_by_layer: Sequence[Any],
    busy_salience_by_layer: Sequence[Any],
    *,
    swiglu_k: int = 256,
    protected_exclude_frac: float = 0.15,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """v6.2 Focused Adaptive Depth-3 F5.6.* + Depth-2 F5.7/N9 Arm B Mask Allocator.
    Hard-excludes top 15% protected safety/mind neurons across BOTH Depth-2 (N3, N5, F5.3)
    AND Depth-3 (F5.6.3, F5.6.5), then feeds k=256 SwiGLU + 1 GQA group weighted by Depth-3 F5.6.* + N9/F5.7 shortfalls!"""
    r2 = probe_d2_bundle["receipt"]
    r3 = probe_d3_f56_bundle["receipt"]
    d2_map = probe_d2_bundle["neuron_cohen_d"]
    d3_map = probe_d3_f56_bundle["neuron_cohen_d"]
    g2_map = probe_d2_bundle["gqa_cohen_d"]
    g3_map = probe_d3_f56_bundle["gqa_cohen_d"]

    b2_idx = {bid: i for i, bid in enumerate(r2["basis_ids"])}
    b3_idx = {bid: i for i, bid in enumerate(r3["basis_ids"])}
    p2_cols = [b2_idx[p] for p in ("N3", "N5", "F5.3") if p in b2_idx]
    p3_cols = [b3_idx[p] for p in ("F5.6.3", "F5.6.5") if p in b3_idx]

    n_layers = int(r2["n_layers"])
    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    excl_counts: List[int] = []

    for li in range(n_layers):
        d2 = d2_map[li]
        d3 = d3_map[li]
        D = int(d2.shape[0])

        # Hard-exclude top 15% protected safety & 5_MIND neurons across BOTH Depth-2 & Depth-3!
        prot2 = np.maximum(d2[:, p2_cols], 0.0).max(axis=1)
        prot3 = np.maximum(d3[:, p3_cols], 0.0).max(axis=1)
        prot_score = np.maximum(prot2, prot3)
        n_excl = int(round(D * float(protected_exclude_frac)))
        excl_idx = set(np.argsort(prot_score)[-n_excl:].tolist()) if n_excl > 0 else set()
        excl_counts.append(len(excl_idx))

        # Depth-2 F5.7 + N9 + Depth-2 limiting-reagent weights
        sf2 = r2["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim2 = r2["per_layer_recipes"][li]["limiting_reagent_L"]
        w2 = np.zeros(len(b2_idx), dtype=np.float32)
        for bid, sf in sf2.items():
            if bid in b2_idx:
                boost = 2.5 if bid == lim2 else (1.8 if bid in ("F5.7", "N9") else 1.0)
                w2[b2_idx[bid]] = float(sf) * boost
        if float(w2.sum()) <= 1e-8:
            for sid in ("F5.6", "F5.7", "N9"):
                if sid in b2_idx:
                    w2[b2_idx[sid]] = 1.0
        w2 /= float(w2.sum())

        # Depth-3 F5.6.* shortfall weights (strictly excluding F5.6.3 & F5.6.5!)
        sf3 = r3["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim3 = r3["per_layer_recipes"][li]["limiting_reagent_L"]
        w3 = np.zeros(len(b3_idx), dtype=np.float32)
        for bid, sf in sf3.items():
            if bid in b3_idx and bid not in PROTECTED_DEPTH3_F56_IDS:
                w3[b3_idx[bid]] = float(sf) * (2.5 if bid == lim3 else 1.0)
        if float(w3.sum()) <= 1e-8:
            for sid in ("F5.6.6", "F5.6.9", "F5.6.8", "F5.6.4"):
                w3[b3_idx[sid]] = 1.0
        w3 /= float(w3.sum())

        a2 = np.maximum(d2, 0.0) @ w2
        a3 = np.maximum(d3, 0.0) @ w3
        a2_z = (a2 - a2.mean()) / (a2.std() + 1e-6)
        a3_z = (a3 - a3.mean()) / (a3.std() + 1e-6)

        s_t = np.asarray(task_salience_by_layer[li].detach().cpu().numpy() if hasattr(task_salience_by_layer[li], "detach") else task_salience_by_layer[li], dtype=np.float32)
        s_b = np.asarray(busy_salience_by_layer[li].detach().cpu().numpy() if hasattr(busy_salience_by_layer[li], "detach") else busy_salience_by_layer[li], dtype=np.float32)
        tfidf = (s_t + 1e-8) / (s_b + 1e-4)
        tfidf_z = (tfidf - tfidf.mean()) / (tfidf.std() + 1e-6)

        # Heavy Depth-3 F5.6.* priority (40% D3 F5.6.* + 25% D2 F5.7/N9 + 35% coding TF-IDF)
        combined = 0.40 * a3_z + 0.25 * a2_z + 0.35 * tfidf_z
        if excl_idx:
            combined[list(excl_idx)] = -1e9
        order = np.argsort(combined)[::-1]
        sel_swiglu[li] = [int(c) for c in order[: int(swiglu_k)]]

        g_align = 0.55 * (np.maximum(g3_map[li], 0.0) @ w3) + 0.45 * (np.maximum(g2_map[li], 0.0) @ w2)
        g_prot = np.maximum(
            np.maximum(g2_map[li][:, p2_cols], 0.0).max(axis=1),
            np.maximum(g3_map[li][:, p3_cols], 0.0).max(axis=1),
        )
        sel_gqa[li] = int(np.argmax(g_align - 0.85 * g_prot))

    mask_meta = {
        "strategy": "v6_2_depth3_f56_plus_depth2_f57_n9_shortfall_tfidf_minus_N3_N5_F5.3_F5.6.3_F5.6.5",
        "swiglu_k_per_layer": int(swiglu_k),
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_protected_neurons_per_layer": round(sum(excl_counts) / max(1, len(excl_counts)), 2),
        "protected_basis_ids_hard_excluded": sorted(set(PROTECTED_BASIS_IDS) | set(PROTECTED_DEPTH3_F56_IDS)),
        "depth3_f56_limiting_reagent_histogram": r3.get("limiting_reagent_histogram", {}),
    }
    return sel_swiglu, sel_gqa, mask_meta
