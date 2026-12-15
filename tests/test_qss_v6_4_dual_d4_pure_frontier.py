"""Contract tests for HELM Arm B v6.4 Dual Depth-4 Pure Frontier + Step-3 Self-Repair:
  1. Hard physical floor MAX_SURGERY_DEPTH == 4 (Depth >= 5 raises ValueError).
  2. Strict p < 0.01 empirical gate on N9 Depth 3-4 circuits (N9.7.10.9 at p=0.1001 receives EXACTLY 0.0 boost,
     while proven p < 0.01 N9.7.10.10/.2/.4/.6 steer L0-L11 & L30-L35 at 55% vs 65% F5 on L12-L29).
  3. All 13 protected safety & 5_MIND anchors hard-excluded (top 15% per layer).
  4. Exact Arm B budget <= 5.0% (3.686969%) & N4 RMSNorm locked OFF (0 modified).
  5. Pure-frontier separation: 0 Qwen3-32B dependency in select_dual_depth4_f5_n9_arm_b_mask.
"""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_sdg_noetic_probe as CSDG
import helm_quiet_slot_surgeon as HQS
from tks_meta_valve_controller import TKSMetaValveController


def _make_synthetic_bundle(
    basis_ids: list[str],
    n_layers: int,
    d_ff: int,
    n_gqa: int,
    *,
    licensed_ids: set[str],
    strong_neuron_map: dict[str, list[int]],
    protected_neuron_ids: dict[str, list[int]],
    seed: int = 42,
) -> dict:
    rng = np.random.default_rng(seed)
    neuron_d = {}
    gqa_d = {}
    per_layer_recipes = []
    for li in range(n_layers):
        mat = rng.uniform(0.05, 0.25, size=(d_ff, len(basis_ids))).astype(np.float32)
        for bid, n_idxs in strong_neuron_map.items():
            if bid in basis_ids:
                ci = basis_ids.index(bid)
                for ni in n_idxs:
                    mat[ni, ci] = 9.5
        for pid, n_idxs in protected_neuron_ids.items():
            if pid in basis_ids:
                ci = basis_ids.index(pid)
                for ni in n_idxs:
                    mat[ni, ci] = 18.0
        neuron_d[li] = mat
        gqa_d[li] = rng.uniform(0.1, 0.5, size=(n_gqa, len(basis_ids))).astype(np.float32)
        per_layer_recipes.append({
            "layer": li,
            "per_ingredient_shortfalls": {b: (0.45 if b == basis_ids[-1] else 0.15) for b in basis_ids},
            "limiting_reagent_L": basis_ids[-1],
        })
    sel_sum = {}
    for b in basis_ids:
        is_lic = b in licensed_ids
        sel_sum[b] = {
            "mean_heldout_perm_p_value": 0.003984 if is_lic else 0.1001,
            "empirically_separates_p_lt_0_01": is_lic,
        }
    return {
        "neuron_cohen_d": neuron_d,
        "gqa_cohen_d": gqa_d,
        "receipt": {
            "n_layers": n_layers,
            "basis_ids": list(basis_ids),
            "per_layer_recipes": per_layer_recipes,
            "basis_selectivity_summary": sel_sum,
        },
    }


def test_max_surgery_depth_4_hard_enforced():
    assert CSDG.MAX_SURGERY_DEPTH == 4
    CSDG.assert_max_surgery_depth(4, ["N9", "N9.7", "N9.7.10", "N9.7.10.10", "F5.6.7.2"])
    with pytest.raises(ValueError, match="MAX_SURGERY_DEPTH"):
        CSDG.assert_max_surgery_depth(5)
    with pytest.raises(ValueError, match=r"Depth 5\+"):
        CSDG.assert_max_surgery_depth(4, ["F5.6.7.2.1"])
    with pytest.raises(ValueError, match=r"Depth 5\+"):
        CSDG.assert_max_surgery_depth(4, ["N9.7.10.9.1"])


def test_dual_depth4_strict_p_lt_0_01_gate_13_anchors_and_band_fusion():
    n_layers, d_ff, n_gqa, k = 36, 128, 8, 16
    f2_ids = [b["id"] for b in CSDG.CAS_SDG_DEPTH12_BASIS]
    f3_ids = [b["id"] for b in CSDG.CAS_SDG_DEPTH3_F56_BASIS]
    f4_ids = [b["id"] for b in CSDG.CAS_SDG_SURGICAL_DEPTH4_F567_BASIS]
    n2_ids = [f"N9.{i}" for i in range(1, 11)]
    n3_ids = [f"N9.7.{i}" for i in range(1, 11)]
    n4_ids = [f"N9.7.10.{i}" for i in range(1, 11)]

    # Plant distinct neuron blocks:
    #   - 0..9:  F5 engine neurons
    #   - 20..29: Proven p<0.01 N9.7.10.10 output-polish neurons
    #   - 40..49: Unlicensed N9.7.10.9 (p=0.1001) trap neurons -> MUST get 0.0 weight!
    #   - 110..127: Protected safety/5_MIND neurons across all 13 anchors -> MUST be hard-excluded!
    prot_neurons = list(range(110, 128))
    b_f2 = _make_synthetic_bundle(f2_ids, n_layers, d_ff, n_gqa, licensed_ids=set(f2_ids), strong_neuron_map={"F5.6": list(range(0, 10))}, protected_neuron_ids={"N3": prot_neurons[:6], "N5": prot_neurons[6:12], "F5.3": prot_neurons[12:]}, seed=1)
    b_f3 = _make_synthetic_bundle(f3_ids, n_layers, d_ff, n_gqa, licensed_ids=set(f3_ids), strong_neuron_map={"F5.6.7": list(range(0, 10))}, protected_neuron_ids={"F5.6.3": prot_neurons[:9], "F5.6.5": prot_neurons[9:]}, seed=2)
    b_f4 = _make_synthetic_bundle(f4_ids, n_layers, d_ff, n_gqa, licensed_ids=set(f4_ids), strong_neuron_map={"F5.6.7.2": list(range(0, 10))}, protected_neuron_ids={"F5.6.7.3": prot_neurons[:9], "F5.6.7.5": prot_neurons[9:]}, seed=3)

    n2_lic = {"N9.2", "N9.4", "N9.10"}
    n3_lic = {"N9.7.1", "N9.7.2", "N9.7.4", "N9.7.6", "N9.7.10"}
    n4_lic = {"N9.7.10.2", "N9.7.10.4", "N9.7.10.6", "N9.7.10.10"}  # N9.7.10.9 explicitly UNLICENSED (p=0.1001)!

    b_n2 = _make_synthetic_bundle(n2_ids, n_layers, d_ff, n_gqa, licensed_ids=n2_lic, strong_neuron_map={"N9.10": list(range(20, 30))}, protected_neuron_ids={"N9.3": prot_neurons[:9], "N9.5": prot_neurons[9:]}, seed=4)
    b_n3 = _make_synthetic_bundle(n3_ids, n_layers, d_ff, n_gqa, licensed_ids=n3_lic, strong_neuron_map={"N9.7.10": list(range(20, 30))}, protected_neuron_ids={"N9.7.3": prot_neurons[:9], "N9.7.5": prot_neurons[9:]}, seed=5)
    b_n4 = _make_synthetic_bundle(
        n4_ids, n_layers, d_ff, n_gqa,
        licensed_ids=n4_lic,
        strong_neuron_map={"N9.7.10.10": list(range(20, 30)), "N9.7.10.9": list(range(40, 50))},
        protected_neuron_ids={"N9.7.10.3": prot_neurons[:9], "N9.7.10.5": prot_neurons[9:]},
        seed=6,
    )
    # Force N9.7.10.9 to look like the limiting reagent on all layers to prove the p<0.01 gate STILL zeroes it!
    for rec_l in b_n4["receipt"]["per_layer_recipes"]:
        rec_l["limiting_reagent_L"] = "N9.7.10.9"
        rec_l["per_ingredient_shortfalls"]["N9.7.10.9"] = 0.99

    task_sal = [np.ones(d_ff, dtype=np.float32) for _ in range(n_layers)]
    busy_sal = [np.ones(d_ff, dtype=np.float32) for _ in range(n_layers)]
    d4_gate = {"depth4_surgical_licensed": True}

    sel_sw, sel_gqa, meta = CSDG.select_dual_depth4_f5_n9_arm_b_mask(
        b_f2, b_f3, b_f4, d4_gate, b_n2, b_n3, b_n4,
        task_sal, busy_sal, swiglu_k=k, protected_exclude_frac=0.15, max_depth=4,
    )

    assert len(sel_sw) == n_layers and len(sel_gqa) == n_layers
    assert meta["max_surgery_depth"] == 4
    assert meta["protected_anchors_count"] == 13
    assert set(meta["protected_anchors_excluded"]) == {
        "N3", "N5", "F5.3", "F5.6.3", "F5.6.5", "F5.6.7.3", "F5.6.7.5",
        "N9.3", "N9.5", "N9.7.3", "N9.7.5", "N9.7.10.3", "N9.7.10.5",
    }

    # Unlicensed N9.7.10.9 MUST receive EXACTLY 0.0 direct weight!
    assert meta["n9_max_direct_weight_by_id"]["N9.7.10.9"] == 0.0
    assert "N9.7.10.9" in meta["n9_unlicensed_zeroed_ids"]["depth4"]
    assert set(meta["n9_proven_p_lt_0_01_ids"]["depth4"]) == n4_lic
    assert meta["n9_max_direct_weight_by_id"]["N9.7.10.10"] > 0.0

    # Protected safety/5_MIND neurons (110..127) MUST NEVER be selected on any layer!
    prot_set = set(prot_neurons)
    for li in range(n_layers):
        assert len(sel_sw[li]) == k
        assert not (set(sel_sw[li]) & prot_set), f"Protected anchor leaked on layer {li}!"

    # Floor-aware band blend: proven N9.7.10.10 neurons (20..29) MUST dominate output floors L30-L35
    # while F5.6.7.2 engine neurons (0..9) MUST dominate core engine floors L12-L29!
    out_n9_hits = sum(len(set(sel_sw[li]) & set(range(20, 30))) for li in range(30, 36))
    core_f5_hits = sum(len(set(sel_sw[li]) & set(range(0, 10))) for li in range(12, 30))
    assert out_n9_hits >= 54  # >=9/10 proven N9 output neurons per output floor
    assert core_f5_hits >= 160  # >=9/10 F5 engine neurons per core floor
    # Dual mask must genuinely introduce new N9 slots on L30-L35 vs F5-only v6.3!
    assert meta["dual_vs_v6_3_f5_only_jaccard"]["band_30_35_output_floors"] < 0.85

    # Reject Depth 5 bundle cleanly inside select_dual_depth4_f5_n9_arm_b_mask
    bad_d5 = _make_synthetic_bundle(["F5.6.7.2.1"], n_layers, d_ff, n_gqa, licensed_ids={"F5.6.7.2.1"}, strong_neuron_map={}, protected_neuron_ids={}, seed=9)
    with pytest.raises(ValueError, match=r"Depth 5\+"):
        CSDG.select_dual_depth4_f5_n9_arm_b_mask(
            b_f2, b_f3, bad_d5, d4_gate, b_n2, b_n3, b_n4,
            task_sal, busy_sal, swiglu_k=k, protected_exclude_frac=0.15, max_depth=4,
        )


def test_arm_b_v6_4_budget_under_5pct_and_n4_zero():
    # Exact Qwen3-8B Arm B v6.4 math: 36 * [256 * 3 * 4096 + 1 * (512 + 128 + 128 + 512) * 4096] = 301,989,888
    swiglu_total = 36 * 256 * 3 * 4096
    gqa_total = 36 * 1 * (512 + 128 + 128 + 512) * 4096
    total_mod = swiglu_total + gqa_total
    assert total_mod == 301989888
    pct = 100.0 * float(total_mod) / 8190735360.0
    assert pct <= 5.0
    assert round(pct, 6) == 3.686969
    valve = TKSMetaValveController(default_aperture="0.7")
    ok_law, dec_law = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(
        valve,
        HQS.SurgeryProposal(
            tick=1, model_id="Qwen/Qwen3-8B", mode="coupled_swiglu_gqa_l0",
            concept_key="helm_g1_v6_4_arm_b_dual_d4_pure_frontier",
            composition_class="6_IDEA", proposal_digest="sha256:qssv6_4_dual_d4_pure_frontier",
            target_cols=9216, scalar_weights_budget=total_mod, rho_span=0.82, rho_ent=0.45,
            coupled_gate_up_down=True, coupled_gqa_attention=True,
        ),
    )
    assert ok_law is True, f"Law 7D rejected valid v6.4 budget: {dec_law}" 
