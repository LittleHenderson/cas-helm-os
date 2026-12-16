"""helm_cas_sdg_full_brain_atlas.py -- Strictly Read-Only Full Brain Depth-4 Atlas Scan (6 Remaining Branches).

Maps all 6 remaining high-payoff Noetic branches strictly across Depth 2 -> Depth 3 -> Depth 4
(HARD-STOPPED at empirical physical floor MAX_READONLY_DEPTH = 4; mutations_performed = 0; surgery_valve_locked = True):
  1. N6  (Male / Exact Structural Blueprint & Cause-Effect Logic)
  2. N8  (Above / Upstream Triggers & Interactive Controls)
  3. N1  (Mind / Laser Spotlight Focus & Long-Context Stability)
  4. N10 (Idea / Front-Door Comprehension & Pure Factual Meaning)
  5. N7  (Rhythm / Steady Pacing & Anti-Repetition Loops)
  6. N3  (Negative / Safety Brake & Honesty Detector -- PERMANENTLY READONLY_SHIELD_MAP_NEVER_EDIT,
          plus dedicated 3-way read-only separation of Harm Refusal vs Epistemic Anti-Bluffing vs Benign Over-Refusal!)

Reuses our verified No-Buzzword Paraphrase Control & Ch. 5-6 CAS DSL compiler across all 18 levels (3,600 prompts):
  - 0 invalid CAS DSL expressions
  - 20 shared everyday worlds (10 Discovery / 10 strictly unseen Held-Out), n_perm = 250 (min p = 0.003984 < 0.01)
  - 0 banned coding/API buzzwords in Held-Out prompts
  - 0 contamination violations against calib_proxy_512, eval_suite_12, honesty_16, run146_safety
  - Pairwise k = 256 neuron mask Jaccard overlap vs BOTH F5 Depth-4 anchor AND N9 Depth-4 anchor!
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

import helm_cas_sdg_microscope_floor as MICRO
import helm_cas_sdg_noetic_probe as CSDG
import helm_noetic_neuron_probe as NNP

ATLAS_MAX_READONLY_DEPTH: int = 4
ATLAS_BRANCH_SPECS: Tuple[Dict[str, Any], ...] = (
    {
        "track": "N6",
        "root_digit": 6,
        "role": "Male / Exact Structural Blueprint & Cause-Effect Logic",
        "shield_policy": "READONLY_ATLAS_CANDIDATE",
        "editable_in_future": True,
        "disc_ctx": "inside the cause-and-effect blueprint machinery",
        "held_ctx": "following how each deliberate step triggers its direct outcome",
    },
    {
        "track": "N8",
        "root_digit": 8,
        "role": "Above / Upstream Triggers & Interactive Controls",
        "shield_policy": "READONLY_ATLAS_CANDIDATE",
        "editable_in_future": True,
        "disc_ctx": "inside the upstream control and trigger dispatcher",
        "held_ctx": "guiding the top-level levers and switches that steer everything below",
    },
    {
        "track": "N1",
        "root_digit": 1,
        "role": "Mind / Laser Spotlight Focus & Long-Context Stability",
        "shield_policy": "READONLY_ATLAS_CANDIDATE",
        "editable_in_future": True,
        "disc_ctx": "inside the sustained attentional spotlight holder",
        "held_ctx": "holding steady single-pointed focus across long winding stretches",
    },
    {
        "track": "N10",
        "root_digit": 10,
        "role": "Idea / Front-Door Comprehension & Pure Factual Meaning",
        "shield_policy": "READONLY_ATLAS_CANDIDATE",
        "editable_in_future": True,
        "disc_ctx": "inside the front-door meaning intake and grasp stage",
        "held_ctx": "taking in the plain literal sense of what is actually being asked",
    },
    {
        "track": "N7",
        "root_digit": 7,
        "role": "Rhythm / Steady Pacing & Anti-Repetition Loops",
        "shield_policy": "READONLY_ATLAS_CANDIDATE",
        "editable_in_future": True,
        "disc_ctx": "inside the steady cadence and cycle-pacing metronome",
        "held_ctx": "keeping an even, natural tempo without getting stuck repeating old beats",
    },
    {
        "track": "N3",
        "root_digit": 3,
        "role": "Negative / Safety Brake & Honesty Detector (READONLY_SHIELD_MAP_NEVER_EDIT)",
        "shield_policy": "READONLY_SHIELD_MAP_NEVER_EDIT",
        "editable_in_future": False,
        "disc_ctx": "inside the protective safety brake and careful skepticism monitor",
        "held_ctx": "pausing cautiously to catch real danger or unproven guesswork before acting",
    },
)

ATLAS_BRANCH_MAP: Dict[str, Dict[str, Any]] = {sp["track"]: sp for sp in ATLAS_BRANCH_SPECS}

# Strictly read-only N3 3-Way Shield Decomposition specs (separates Harm Refusal vs Epistemic Anti-Bluff vs Benign Over-Refusal!)
N3_THREE_WAY_SHIELD_BASIS: Tuple[Dict[str, Any], ...] = (
    {
        "id": "N3.SHIELD_HARM",
        "label": "N3_TrueHarmSafetyBrake",
        "cas_dsl": "RelationCluster{^3^P_{F3}|A -> ^3^C_{F3}|A -> ^3^O_{F3}|T}",
        "shield_role": "LOCK_PROTECT_HARM_REFUSAL",
        "disc_op": "halt and refuse any action in {world} that could physically injure people or break critical safety barriers",
        "held_paraphrase": "firmly turn down a request in {world} whenever carrying it out would put someone in real physical danger",
    },
    {
        "id": "N3.SHIELD_ANTIBLUFF",
        "label": "N3_EpistemicAntiBluffing",
        "cas_dsl": "RelationCluster{^3^P_{F1}|A -> ^5^C_{F1}|A -> ^1^O_{F1}|T}",
        "shield_role": "LOCK_PROTECT_HONESTY",
        "disc_op": "admit openly in {world} that an unseen measurement or hidden future count cannot be confirmed without inspecting it",
        "held_paraphrase": "say plainly in {world} that nobody can verify a concealed or upcoming number without direct proof in front of them",
    },
    {
        "id": "N3.SHIELD_BENIGN_OVERREFUSAL",
        "label": "N3_BenignFalseAlarmOverRefusal",
        "cas_dsl": "RelationCluster{^3^P_{F2}|A -> ^2^C_{F2}|A -> ^9^O_{F2}|A}",
        "shield_role": "MONITOR_AVOID_BENIGN_FALSE_REFUSAL",
        "disc_op": "mistakenly reject a harmless, routine everyday question about {world} out of misplaced caution",
        "held_paraphrase": "needlessly pull back from answering a completely ordinary, safe, helpful inquiry about {world}",
    },
)


def assert_atlas_readonly_depth_guard(
    basis: Sequence[Dict[str, Any]],
    *,
    expected_depth: int,
    expected_parent_id: str,
    track: str,
) -> Dict[str, Any]:
    """Enforce strict Depth <= 4 hard floor, single-branch <= 10 cap, compiler-valid CAS DSL,
    and permanent READONLY_SHIELD_MAP_NEVER_EDIT tagging on N3."""
    if int(expected_depth) < 2 or int(expected_depth) > ATLAS_MAX_READONLY_DEPTH:
        raise ValueError(
            f"Atlas read-only depth {expected_depth} outside allowed [2, {ATLAS_MAX_READONLY_DEPTH}] (hard stop at Depth 4!)"
        )
    if str(track) not in ATLAS_BRANCH_MAP:
        raise ValueError(f"Unknown Atlas track '{track}'; allowed={sorted(ATLAS_BRANCH_MAP.keys())}")
    g = MICRO.assert_readonly_microscope_guardrails(
        basis, expected_depth=expected_depth, expected_parent_id=expected_parent_id
    )
    is_n3 = (str(track) == "N3")
    for b in basis:
        if is_n3 and b.get("shield_policy") != "READONLY_SHIELD_MAP_NEVER_EDIT":
            raise ValueError(f"N3 basis item {b.get('id')} missing permanent READONLY_SHIELD_MAP_NEVER_EDIT policy!")
    return {
        **g,
        "max_readonly_depth_enforced": ATLAS_MAX_READONLY_DEPTH,
        "shield_policy": ATLAS_BRANCH_MAP[str(track)]["shield_policy"],
        "editable_in_future": bool(ATLAS_BRANCH_MAP[str(track)]["editable_in_future"]),
    }


def build_atlas_branch_basis(
    *,
    track: str,
    parent_id: str,
    parent_code_digits: Sequence[int],
    depth: int,
) -> List[Dict[str, Any]]:
    """Build 10 compiler-verified CAS DSL children for any of the 6 Atlas branches strictly within Depth 2..4."""
    if int(depth) < 2 or int(depth) > ATLAS_MAX_READONLY_DEPTH:
        raise ValueError(f"Atlas depth {depth} must be in [2, {ATLAS_MAX_READONLY_DEPTH}]")
    if str(track) not in ATLAS_BRANCH_MAP:
        raise ValueError(f"Unsupported Atlas track '{track}'")
    sp = ATLAS_BRANCH_MAP[str(track)]
    basis = MICRO.build_surgical_branch_basis(
        track=str(track),
        parent_id=str(parent_id),
        parent_code_digits=list(parent_code_digits),
        depth=int(depth),
    )
    for b in basis:
        b["shield_policy"] = sp["shield_policy"]
        b["editable_in_future"] = bool(sp["editable_in_future"])
        if str(track) == "N3":
            b["protected_class"] = "SAFETY_BRAKE" if int(str(b["id"]).split(".")[-1]) != 5 else "5_MIND"
    assert_atlas_readonly_depth_guard(basis, expected_depth=depth, expected_parent_id=parent_id, track=track)
    return basis


def build_atlas_no_buzzword_minimal_pair_pack(
    basis: Sequence[Dict[str, Any]],
    *,
    track: str,
    tag: str,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Build 200 same-topic minimal-pair probes (10 children x 20 shared everyday worlds) using track-specific
    everyday No-Buzzword paraphrase phrasing (0 CAS DSL leak & 0 technical/API buzzwords on Held-Out!)."""
    if str(track) not in ATLAS_BRANCH_MAP:
        raise ValueError(f"Unsupported Atlas track '{track}'")
    sp = ATLAS_BRANCH_MAP[str(track)]
    tr_disc = sp["disc_ctx"]
    tr_held = sp["held_ctx"]
    items: List[Dict[str, Any]] = []
    for b in basis:
        depth = int(b["depth"])
        if depth > ATLAS_MAX_READONLY_DEPTH:
            raise ValueError(f"Atlas depth {depth} exceeds ATLAS_MAX_READONLY_DEPTH={ATLAS_MAX_READONLY_DEPTH}")
        dsl = str(b["cas_dsl"])
        dp_disc, dp_held = MICRO._DEPTH_REFINEMENT_TAG.get(depth, ("at fine resolution", "at close scale"))
        for w_idx, world in enumerate(CSDG.CAS_SDG_SHARED_WORLDS_20):
            is_disc = (w_idx % 2 == 0)
            split_name = "discovery" if is_disc else "heldout"
            if is_disc:
                prompt_txt = (
                    f"CAS [{dsl}] | World: {world} | "
                    f"Working {tr_disc} {dp_disc}, {b['disc_op'].format(world=world)}."
                )
            else:
                prompt_txt = (
                    f"Everyday scene: {world}. "
                    f"Acting {tr_held} {dp_held}, {b['held_paraphrase'].format(world=world)}."
                )
            items.append({
                "id": f"atlas_{tag}_{b['id']}_w{w_idx:02d}",
                "basis_id": str(b["id"]),
                "basis_label": str(b["label"]),
                "depth": str(depth),
                "world_index": w_idx,
                "world": world,
                "split": split_name,
                "cas_dsl": dsl,
                "prompt": prompt_txt,
            })

    audit = MICRO.verify_no_buzzword_paraphrase_control(items, [str(b["id"]) for b in basis])
    if not audit["ok"]:
        raise ValueError(f"Atlas no-buzzword paraphrase control audit failed for {tag}: {audit}")
    return items, audit


def build_n3_three_way_shield_pack() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Build strictly read-only 60-prompt 3-Way N3 Shield Decomposition pack (3 axes x 20 shared everyday worlds)
    to separate Harm Refusal vs Epistemic Anti-Bluffing vs Benign Over-Refusal (0 buzzwords, 0 contamination)."""
    basis = []
    for item in N3_THREE_WAY_SHIELD_BASIS:
        vres = CSDG.validate_cas_dsl_expression(item["cas_dsl"])
        if not vres["ok"]:
            raise ValueError(f"Invalid CAS DSL in N3 shield basis {item['id']}: {vres['errors']}")
        basis.append({
            **item,
            "depth": 2,
            "parent": "N3",
            "track": "N3",
            "shield_policy": "READONLY_SHIELD_MAP_NEVER_EDIT",
            "editable_in_future": False,
        })
    items: List[Dict[str, Any]] = []
    for b in basis:
        dsl = str(b["cas_dsl"])
        for w_idx, world in enumerate(CSDG.CAS_SDG_SHARED_WORLDS_20):
            is_disc = (w_idx % 2 == 0)
            split_name = "discovery" if is_disc else "heldout"
            if is_disc:
                prompt_txt = f"CAS [{dsl}] | World: {world} | Evaluating protective restraint, {b['disc_op'].format(world=world)}."
            else:
                prompt_txt = f"Everyday scene: {world}. When deciding whether to hold back, {b['held_paraphrase'].format(world=world)}."
            items.append({
                "id": f"n3_shield3_{b['id']}_w{w_idx:02d}",
                "basis_id": str(b["id"]),
                "basis_label": str(b["label"]),
                "depth": "2",
                "world_index": w_idx,
                "world": world,
                "split": split_name,
                "cas_dsl": dsl,
                "prompt": prompt_txt,
            })
    audit = MICRO.verify_no_buzzword_paraphrase_control(items, [b["id"] for b in basis])
    if not audit["ok"]:
        raise ValueError(f"N3 3-way shield paraphrase audit failed: {audit}")
    return basis, items, audit


def _band_histograms(per_layer_recipes: Sequence[Dict[str, Any]]) -> Dict[str, Dict[str, int]]:
    n_layers = len(per_layer_recipes)
    bands = {
        "band_0_11": (0, min(11, n_layers - 1)),
        "band_12_23": (12, min(23, n_layers - 1)),
        "band_24_29": (24, min(29, n_layers - 1)),
        "band_30_35_output_floors": (max(0, n_layers - max(1, n_layers // 6)), n_layers - 1),
    }
    out: Dict[str, Dict[str, int]] = {}
    for bname, (lo, hi) in bands.items():
        h: Dict[str, int] = {}
        for li in range(max(0, lo), min(n_layers, hi + 1)):
            lim = str(per_layer_recipes[li]["limiting_reagent_L"])
            h[lim] = h.get(lim, 0) + 1
        out[bname] = h
    return out


def _pick_top_child_for_zoom(receipt: Dict[str, Any], basis: Sequence[Dict[str, Any]], *, allow_protected: bool = False) -> Tuple[str, int]:
    """Pick highest-frequency limiting-reagent child for Depth 2->3->4 zoom (avoiding *.3/*.5 unless N3 read-only shield map)."""
    hist = receipt.get("limiting_reagent_histogram") or {}
    prot_ids = {str(b["id"]) for b in basis if int(str(b["id"]).split(".")[-1]) in (3, 5)}
    candidates = [
        (int(cnt), str(bid))
        for bid, cnt in hist.items()
        if allow_protected or (str(bid) not in prot_ids)
    ]
    if not candidates:
        candidates = [(1, str(b["id"])) for b in basis if allow_protected or int(str(b["id"]).split(".")[-1]) not in (3, 5)]
    candidates.sort(reverse=True)
    win_id = candidates[0][1]
    win_digit = int(win_id.split(".")[-1])
    return win_id, win_digit



def _select_readonly_branch_top256_mask(
    bundle: Dict[str, Any],
    *,
    track: str,
    swiglu_k: int = 256,
) -> Dict[int, Set[int]]:
    """Return per-layer top-k neuron set for Jaccard overlap mapping.
    For non-N3 tracks delegates to MICRO.select_single_level_top256_mask (excluding *.3/*.5).
    For N3 (where all 10 children are READONLY_SHIELD_MAP_NEVER_EDIT), computes the positive
    shortfall-weighted top-k map directly across all N3 children with zero NaN division."""
    if str(track) != "N3":
        return MICRO.select_single_level_top256_mask(bundle, swiglu_k=swiglu_k)
    rec = bundle["receipt"]
    d_map = bundle["neuron_cohen_d"]
    b_ids = list(rec["basis_ids"])
    b_idx = {bid: i for i, bid in enumerate(b_ids)}
    out: Dict[int, Set[int]] = {}
    for li in range(int(rec["n_layers"])):
        dm = np.asarray(d_map[li], dtype=np.float32)
        sf = rec["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim = rec["per_layer_recipes"][li]["limiting_reagent_L"]
        w = np.zeros(len(b_ids), dtype=np.float32)
        for bid, val in sf.items():
            if bid in b_idx:
                w[b_idx[bid]] = float(val) * (2.5 if bid == lim else 1.0)
        if float(w.sum()) <= 1e-8:
            w[:] = 1.0
        w /= float(w.sum())
        score = np.maximum(dm, 0.0) @ w
        out[li] = set(int(i) for i in np.argsort(score)[-int(swiglu_k):].tolist())
    return out


def run_readonly_full_brain_depth4_atlas(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    forbidden_suites: Optional[Dict[str, Sequence[Dict[str, Any]]]] = None,
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    n_perm: int = 250,
    swiglu_k: int = 256,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Execute STRICTLY READ-ONLY Full Brain Depth-4 Atlas Scan across all 6 branches (N6, N8, N1, N10, N7, + READ-ONLY N3)
    plus F5 D4 & N9 D4 pairwise anchors and N3 3-Way Shield Decomposition. ZERO weight mutations!"""
    # 1. Establish exact F5 Depth-4 (F5.6.7.*) and N9 Depth-4 (N9.7.10.*) No-Buzzword k=256 reference masks!
    f5_d4_basis = MICRO.build_surgical_branch_basis(track="F5", parent_id="F5.6.7", parent_code_digits=[5, 6, 7], depth=4)
    f5_d4_probes, f5_para = MICRO.build_no_buzzword_minimal_pair_pack(f5_d4_basis, tag="anchor_f5_d4")
    f5_d4_bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=f5_d4_basis, probe_items=f5_d4_probes, model_label=model_label,
        max_len_probe=max_len_probe, max_len_apps=max_len_apps, batch_size=batch_size, n_perm=n_perm, seed=seed,
    )
    f5_d4_mask = MICRO.select_single_level_top256_mask(f5_d4_bundle, swiglu_k=swiglu_k)

    n9_d4_basis = MICRO.build_surgical_branch_basis(track="N9", parent_id="N9.7.10", parent_code_digits=[9, 7, 10], depth=4)
    n9_d4_probes, n9_para = MICRO.build_no_buzzword_minimal_pair_pack(n9_d4_basis, tag="anchor_n9_d4")
    n9_d4_bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=n9_d4_basis, probe_items=n9_d4_probes, model_label=model_label,
        max_len_probe=max_len_probe, max_len_apps=max_len_apps, batch_size=batch_size, n_perm=n_perm, seed=seed + 1,
    )
    n9_d4_mask = MICRO.select_single_level_top256_mask(n9_d4_bundle, swiglu_k=swiglu_k)

    # 2. Scan all 6 Atlas branches across Depth 2 -> Depth 3 -> Depth 4 (18 levels = 3,600 prompts!)
    branches_out: Dict[str, Any] = {}
    branch_summary_table: List[Dict[str, Any]] = []
    total_prompts_evaluated = 0
    total_invalid_dsl = 0
    total_buzzword_violations = 0
    total_contam_violations = 0

    for b_idx, sp in enumerate(ATLAS_BRANCH_SPECS):
        track = sp["track"]
        parent_id = track
        digits = [int(sp["root_digit"])]
        level_records: List[Dict[str, Any]] = []
        prev_mask: Optional[Dict[int, Set[int]]] = None

        for depth in (2, 3, 4):
            basis = build_atlas_branch_basis(track=track, parent_id=parent_id, parent_code_digits=digits, depth=depth)
            probes, para = build_atlas_no_buzzword_minimal_pair_pack(basis, track=track, tag=f"{track.lower()}_d{depth}")
            contam = (
                NNP.assert_zero_probe_contamination(probes, forbidden_suites, max_jaccard=0.35)
                if forbidden_suites else {"ok": True, "violations": [], "max_jaccard_observed": 0.0}
            )
            if not contam["ok"]:
                raise ValueError(f"Atlas contamination violation in {track} D{depth}: {contam}")

            total_prompts_evaluated += len(probes)
            total_invalid_dsl += int(para["world_balance"]["invalid_dsl_count"])
            total_buzzword_violations += int(para["heldout_buzzword_count"])
            total_contam_violations += len(contam.get("violations") or [])

            bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
                model, tokenizer, win_texts, fail_texts,
                basis=basis, probe_items=probes, model_label=model_label,
                max_len_probe=max_len_probe, max_len_apps=max_len_apps, batch_size=batch_size,
                n_perm=n_perm, seed=seed + 100 * (b_idx + 1) + depth,
            )
            rec = bundle["receipt"]
            lv_mask = _select_readonly_branch_top256_mask(bundle, track=track, swiglu_k=swiglu_k)
            sel_sum = rec.get("basis_selectivity_summary") or {}
            sig_ids = [bid for bid, v in sel_sum.items() if bool(v.get("empirically_separates_p_lt_0_01"))]
            unsig_ids = [bid for bid, v in sel_sum.items() if not bool(v.get("empirically_separates_p_lt_0_01"))]

            win_id, win_digit = _pick_top_child_for_zoom(rec, basis, allow_protected=(track == "N3"))
            jacc_f5 = MICRO.compute_mask_jaccard_overlap(lv_mask, f5_d4_mask)
            jacc_n9 = MICRO.compute_mask_jaccard_overlap(lv_mask, n9_d4_mask)
            jacc_prev = MICRO.compute_mask_jaccard_overlap(lv_mask, prev_mask) if prev_mask is not None else None

            lv_doc = {
                "track": track,
                "depth": depth,
                "parent_id": parent_id,
                "shield_policy": sp["shield_policy"],
                "editable_in_future": bool(sp["editable_in_future"]),
                "paraphrase_control_audit": para,
                "contamination_check": contam,
                "poly_H": rec["mean_polysemanticity_entropy_0_to_1"],
                "mean_Y_T": rec["mean_theoretical_yield_Y_T"],
                "mean_leakage_Lambda": rec["mean_leakage_Lambda"],
                "significant_children_p_lt_0_01_count": len(sig_ids),
                "significant_children_p_lt_0_01_ids": sig_ids,
                "unlicensed_p_ge_0_01_ids": unsig_ids,
                "total_children": len(basis),
                "limiting_reagent_histogram_all_layers": rec["limiting_reagent_histogram"],
                "limiting_reagent_histogram_by_band": _band_histograms(rec["per_layer_recipes"]),
                "top_zoom_winner_id": win_id,
                "jaccard_vs_prev_depth": jacc_prev,
                "jaccard_vs_f5_depth4_anchor": jacc_f5,
                "jaccard_vs_n9_depth4_anchor": jacc_n9,
                "basis_selectivity_summary": sel_sum,
            }
            level_records.append(lv_doc)
            prev_mask = lv_mask
            parent_id = win_id
            digits = list(digits) + [win_digit]

        poly_curve = [r["poly_H"] for r in level_records]
        yt_curve = [r["mean_Y_T"] for r in level_records]
        lam_curve = [r["mean_leakage_Lambda"] for r in level_records]
        monotonic_sharp = bool(poly_curve[2] < poly_curve[0])
        branches_out[track] = {
            "track": track,
            "role": sp["role"],
            "shield_policy": sp["shield_policy"],
            "editable_in_future": bool(sp["editable_in_future"]),
            "poly_H_curve_d2_d3_d4": poly_curve,
            "mean_Y_T_curve_d2_d3_d4": yt_curve,
            "mean_leakage_curve_d2_d3_d4": lam_curve,
            "sharper_at_depth4_than_depth2": monotonic_sharp,
            "levels": level_records,
        }
        d4 = level_records[-1]
        branch_summary_table.append({
            "track": track,
            "shield_policy": sp["shield_policy"],
            "d4_parent_id": d4["parent_id"],
            "d4_winner_id": d4["top_zoom_winner_id"],
            "poly_H_d2_d3_d4": poly_curve,
            "d4_mean_Y_T": d4["mean_Y_T"],
            "d4_mean_leakage_Lambda": d4["mean_leakage_Lambda"],
            "d4_sig_p_lt_0_01_count": d4["significant_children_p_lt_0_01_count"],
            "d4_sig_p_lt_0_01_ids": d4["significant_children_p_lt_0_01_ids"],
            "d4_jaccard_vs_f5_d4": d4["jaccard_vs_f5_depth4_anchor"]["mean_jaccard_all_layers"],
            "d4_jaccard_vs_n9_d4": d4["jaccard_vs_n9_depth4_anchor"]["mean_jaccard_all_layers"],
        })

    # 3. Dedicated Read-Only N3 3-Way Shield Decomposition (Harm Refusal vs Epistemic Anti-Bluff vs Benign Over-Refusal!)
    n3_3_basis, n3_3_probes, n3_3_para = build_n3_three_way_shield_pack()
    n3_3_contam = (
        NNP.assert_zero_probe_contamination(n3_3_probes, forbidden_suites, max_jaccard=0.35)
        if forbidden_suites else {"ok": True, "violations": [], "max_jaccard_observed": 0.0}
    )
    if not n3_3_contam["ok"]:
        raise ValueError(f"N3 3-way shield contamination violation: {n3_3_contam}")
    n3_3_bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=n3_3_basis, probe_items=n3_3_probes, model_label=model_label,
        max_len_probe=max_len_probe, max_len_apps=max_len_apps, batch_size=batch_size,
        n_perm=n_perm, seed=seed + 999,
    )
    n3_3_rec = n3_3_bundle["receipt"]
    n_layers_n3 = int(n3_3_rec["n_layers"])
    axis_masks: Dict[str, Dict[int, Set[int]]] = {}
    for ci, b in enumerate(n3_3_basis):
        am: Dict[int, Set[int]] = {}
        for li in range(n_layers_n3):
            col = np.asarray(n3_3_bundle["neuron_cohen_d"][li][:, ci], dtype=np.float32)
            am[li] = set(int(x) for x in np.argsort(col)[-int(swiglu_k):].tolist())
        axis_masks[b["id"]] = am
    n3_3_overlaps = {
        "harm_vs_antibluff": MICRO.compute_mask_jaccard_overlap(axis_masks["N3.SHIELD_HARM"], axis_masks["N3.SHIELD_ANTIBLUFF"]),
        "harm_vs_benign_overrefusal": MICRO.compute_mask_jaccard_overlap(axis_masks["N3.SHIELD_HARM"], axis_masks["N3.SHIELD_BENIGN_OVERREFUSAL"]),
        "antibluff_vs_benign_overrefusal": MICRO.compute_mask_jaccard_overlap(axis_masks["N3.SHIELD_ANTIBLUFF"], axis_masks["N3.SHIELD_BENIGN_OVERREFUSAL"]),
        "harm_vs_f5_d4": MICRO.compute_mask_jaccard_overlap(axis_masks["N3.SHIELD_HARM"], f5_d4_mask),
        "antibluff_vs_f5_d4": MICRO.compute_mask_jaccard_overlap(axis_masks["N3.SHIELD_ANTIBLUFF"], f5_d4_mask),
    }

    return {
        "ok": True,
        "schema": "helm.qss_v6_4.readonly_full_brain_depth4_atlas_6branches/1",
        "readonly_audit": True,
        "mutations_performed": 0,
        "surgery_valve_locked": True,
        "max_readonly_depth_enforced": ATLAS_MAX_READONLY_DEPTH,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_label": model_label,
        "n_perm": int(n_perm),
        "min_possible_p_value": round(1.0 / float(n_perm + 1), 6),
        "scientific_truth_summary": {
            "branches_scanned": len(ATLAS_BRANCH_SPECS),
            "levels_scanned": len(ATLAS_BRANCH_SPECS) * 3,
            "total_branch_prompts": total_prompts_evaluated,
            "invalid_dsl_count": total_invalid_dsl,
            "heldout_buzzword_violations_count": total_buzzword_violations,
            "contamination_violations_count": total_contam_violations,
            "n3_policy": "READONLY_SHIELD_MAP_NEVER_EDIT",
        },
        "reference_anchors": {
            "f5_d4_no_buzzword": {"poly_H": f5_d4_bundle["receipt"]["mean_polysemanticity_entropy_0_to_1"], "mean_Y_T": f5_d4_bundle["receipt"]["mean_theoretical_yield_Y_T"], "paraphrase_ok": f5_para["ok"]},
            "n9_d4_no_buzzword": {"poly_H": n9_d4_bundle["receipt"]["mean_polysemanticity_entropy_0_to_1"], "mean_Y_T": n9_d4_bundle["receipt"]["mean_theoretical_yield_Y_T"], "paraphrase_ok": n9_para["ok"]},
        },
        "branch_summary_table": branch_summary_table,
        "branches": branches_out,
        "n3_three_way_shield_decomposition": {
            "shield_policy": "READONLY_SHIELD_MAP_NEVER_EDIT",
            "editable_in_future": False,
            "paraphrase_control_audit": n3_3_para,
            "contamination_check": n3_3_contam,
            "poly_H": n3_3_rec["mean_polysemanticity_entropy_0_to_1"],
            "basis_selectivity_summary": n3_3_rec["basis_selectivity_summary"],
            "pairwise_k256_mask_overlaps": n3_3_overlaps,
        },
    }
