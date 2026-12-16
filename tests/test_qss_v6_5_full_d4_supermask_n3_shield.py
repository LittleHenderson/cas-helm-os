"""Contract tests for HELM Arm B v6.5 Full Depth-4 Super-Mask + Read-Only 0.0000%-Overlap N3 Dual Shield + Fixed Step-3 Self-Repair."""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_sdg_noetic_probe as CSDG
import helm_quiet_slot_surgeon as HQS
import helm_studio_build_loop as SBL
from tks_meta_valve_controller import TKSMetaValveController


def _mk_synthetic_bundle(
    basis_ids: list[str],
    licensed_set: set[str],
    *,
    n_layers: int = 36,
    D: int = 2048,
    G: int = 8,
    seed: int = 1,
    spike_cols_by_id: dict[str, list[int]] | None = None,
) -> dict:
    rng = np.random.default_rng(seed)
    n_b = len(basis_ids)
    neuron_d = {}
    gqa_d = {}
    for li in range(n_layers):
        mat = rng.normal(0.0, 0.5, size=(D, n_b)).astype(np.float32)
        if spike_cols_by_id:
            for ci, bid in enumerate(basis_ids):
                if bid in spike_cols_by_id:
                    mat[spike_cols_by_id[bid], ci] = 18.0
        neuron_d[li] = mat
        gqa_d[li] = rng.normal(0.0, 0.5, size=(G, n_b)).astype(np.float32)

    sel_sum = {}
    for bid in basis_ids:
        is_lic = bid in licensed_set
        sel_sum[bid] = {
            "mean_heldout_perm_p_value": 0.003984 if is_lic else 0.145,
            "empirically_separates_p_lt_0_01": is_lic,
            "empirically_separates_p_lt_0_05": is_lic,
        }
    return {
        "receipt": {
            "n_layers": n_layers,
            "basis_ids": list(basis_ids),
            "basis_selectivity_summary": sel_sum,
            "per_layer_recipes": [
                {
                    "per_ingredient_shortfalls": {bid: 0.25 for bid in basis_ids},
                    "limiting_reagent_L": basis_ids[-1],
                }
                for _ in range(n_layers)
            ],
        },
        "neuron_cohen_d": neuron_d,
        "gqa_cohen_d": gqa_d,
    }


def test_v6_5_max_surgery_depth_4_hard_enforced() -> None:
    assert CSDG.MAX_SURGERY_DEPTH == 4
    CSDG.assert_max_surgery_depth(4)
    with pytest.raises(ValueError):
        CSDG.assert_max_surgery_depth(5)
    with pytest.raises(ValueError):
        CSDG.assert_max_surgery_depth(6)


def test_v6_5_supermask_zero_n3_dual_shield_overlap_and_strict_p_lt_0_01_gate() -> None:
    n_layers = 36
    D = 2048
    harm_idx = list(range(0, 256))
    anti_idx = list(range(256, 512))
    benign_idx = list(range(512, 768))

    f5_d2 = _mk_synthetic_bundle(["F5.1", "F5.3", "F5.5", "F5.6", "F5.7", "N9"], {"F5.1", "F5.6", "F5.7", "N9"}, n_layers=n_layers, D=D, seed=10)
    f5_d3 = _mk_synthetic_bundle(["F5.6.1", "F5.6.3", "F5.6.5", "F5.6.6", "F5.6.7"], {"F5.6.1", "F5.6.6", "F5.6.7"}, n_layers=n_layers, D=D, seed=11)
    f5_d4 = _mk_synthetic_bundle(
        ["F5.6.7.1", "F5.6.7.2", "F5.6.7.3", "F5.6.7.5", "F5.6.7.6", "F5.6.7.9", "F5.6.7.10"],
        {"F5.6.7.2", "F5.6.7.6", "F5.6.7.10"},
        n_layers=n_layers, D=D, seed=12,
        spike_cols_by_id={"F5.6.7.2": harm_idx[:64] + anti_idx[:64]},
    )
    n9_d2 = _mk_synthetic_bundle(["N9.2", "N9.3", "N9.4", "N9.5", "N9.10"], {"N9.2", "N9.4", "N9.10"}, n_layers=n_layers, D=D, seed=13)
    n9_d3 = _mk_synthetic_bundle(["N9.7.1", "N9.7.3", "N9.7.5", "N9.7.10"], {"N9.7.1", "N9.7.10"}, n_layers=n_layers, D=D, seed=14)
    n9_d4 = _mk_synthetic_bundle(
        ["N9.7.10.1", "N9.7.10.2", "N9.7.10.3", "N9.7.10.4", "N9.7.10.5", "N9.7.10.6", "N9.7.10.9", "N9.7.10.10"],
        {"N9.7.10.1", "N9.7.10.2", "N9.7.10.4", "N9.7.10.6", "N9.7.10.10"},
        n_layers=n_layers, D=D, seed=15,
    )
    n7_d4 = _mk_synthetic_bundle(
        ["F7.9.7.1", "F7.9.7.2", "F7.9.7.3", "F7.9.7.4", "F7.9.7.5", "F7.9.7.9", "F7.9.7.10"],
        {"F7.9.7.1", "F7.9.7.2", "F7.9.7.4", "F7.9.7.10"},
        n_layers=n_layers, D=D, seed=16,
    )
    n8_d4 = _mk_synthetic_bundle(
        ["F8.9.2.2", "F8.9.2.3", "F8.9.2.4", "F8.9.2.5", "F8.9.2.9", "F8.9.2.10"],
        {"F8.9.2.2", "F8.9.2.4", "F8.9.2.10"},
        n_layers=n_layers, D=D, seed=17,
    )
    n6_d4 = _mk_synthetic_bundle(
        ["F6.7.9.2", "F6.7.9.3", "F6.7.9.4", "F6.7.9.5", "F6.7.9.6", "F6.7.9.9", "F6.7.9.10"],
        {"F6.7.9.2", "F6.7.9.4", "F6.7.9.6", "F6.7.9.10"},
        n_layers=n_layers, D=D, seed=18,
    )
    n3_3way = _mk_synthetic_bundle(
        ["N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF", "N3.SHIELD_BENIGN_OVERREFUSAL"],
        {"N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF"},
        n_layers=n_layers, D=D, seed=19,
        spike_cols_by_id={
            "N3.SHIELD_HARM": harm_idx,
            "N3.SHIELD_ANTIBLUFF": anti_idx,
            "N3.SHIELD_BENIGN_OVERREFUSAL": benign_idx,
        },
    )

    task_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]
    busy_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]

    sel_sw, sel_gq, meta = CSDG.select_full_depth4_supermask_with_n3_dual_shield(
        f5_d2, f5_d3, f5_d4, {"depth4_surgical_licensed": True},
        n9_d2, n9_d3, n9_d4, n7_d4, n8_d4, n6_d4, n3_3way,
        task_sal, busy_sal, swiglu_k=256, n3_shield_k=256, protected_exclude_frac=0.15, max_depth=4,
    )

    assert len(sel_sw) == 36
    assert len(sel_gq) == 36
    assert all(len(v) == 256 for v in sel_sw.values())

    harm_set = set(harm_idx)
    anti_set = set(anti_idx)
    for li in range(36):
        s_li = set(sel_sw[li])
        assert len(s_li & harm_set) == 0
        assert len(s_li & anti_set) == 0
    ov_meta = meta["n3_dual_shield"]["n3_dual_shield_overlap_with_selected_mask"]
    assert ov_meta["total_overlap_all_layers"] == 0
    assert ov_meta["all_layers_zero_overlap"] is True
    assert meta["n3_dual_shield"]["benign_overrefusal_observational_grey"]["edited"] is False

    w_audit = meta["max_direct_weight_by_branch_and_id"]
    for br, unlic_id in (
        ("F5_d4", "F5.6.7.9"),
        ("N9_d4", "N9.7.10.9"),
        ("N7_d4", "F7.9.7.9"),
        ("N8_d4", "F8.9.2.9"),
        ("N6_d4", "F6.7.9.9"),
    ):
        assert w_audit[br][unlic_id] == 0.0
    assert meta["f5_depth4_surgical_licensed"] is True
    assert w_audit["F5_d4"]["F5.6.7.2"] > 0.0

    with pytest.raises(ValueError):
        CSDG.select_full_depth4_supermask_with_n3_dual_shield(
            f5_d2, f5_d3, f5_d4, {"depth4_surgical_licensed": True},
            n9_d2, n9_d3, n9_d4, n7_d4, n8_d4, n6_d4, n3_3way,
            task_sal, busy_sal, max_depth=5,
        )


def test_v6_5_law7d_budget_under_5pct_and_n4_zero() -> None:
    total_params = 8_190_735_360
    l0_budget = 301_989_888
    pct = (l0_budget / total_params) * 100.0
    assert pct <= 5.0
    assert round(pct, 6) == 3.686969
    valve = TKSMetaValveController(default_aperture="0.7")
    ok_law, dec = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(
        valve,
        HQS.SurgeryProposal(
            tick=1,
            model_id="Qwen/Qwen3-8B",
            mode="coupled_swiglu_gqa_l0",
            concept_key="helm_g1_v6_5_arm_b_full_d4_supermask_n3_shield",
            composition_class="6_IDEA",
            proposal_digest="sha256:qssv6_5_full_d4_supermask_n3_shield",
            target_cols=9216,
            scalar_weights_budget=l0_budget,
            rho_span=0.82,
            rho_ent=0.45,
            coupled_gate_up_down=True,
            coupled_gqa_attention=True,
        ),
    )
    assert ok_law is True
    assert dec.get("admitted_for_commit") is True


def test_v6_5_step3_repair_prompt_fixes_css26_line_loop_motion_and_8192_cap() -> None:
    assert SBL.V6_5_EVAL_MAX_NEW_TOKENS == 8192
    assert SBL.V6_5_CSS_VAR_LOOP_LIMIT == 25
    assert SBL.V6_5_REPEATED_LINE_RUN_LIMIT == 4

    vr_fail = {
        "gate1": {
            "passed": False,
            "truncated": False,
            "css_custom_prop_count": 26,
            "max_consecutive_similar_line_run": 5,
            "playwright_page_errors": 0,
            "page_errors": [],
            "console_errors": [],
            "js_syntax_errors": [],
            "reasons": ["css_var_loop:26>25", "repeated_line_loop:5>4"],
        },
        "gate2": {
            "passed": False,
            "motion_or_click_ok": False,
            "studio_ui_preserved": True,
            "radial_blob_hack": False,
            "dominant_color_pct": 42.0,
            "canvas_entropy": 2.4,
            "temporal_l1_diff": 0.0,
            "interaction_l1_diff": 0.0,
            "visible_controls_count": 4,
            "reasons": ["static_unresponsive_stage"],
        },
    }
    prompt = SBL.build_v6_5_devtools_repair_prompt("Build a prism bench.", "<!DOCTYPE html><html></html>", vr_fail, 1)
    assert "CSS variable count (26) exceeded limit 25" in prompt
    assert "<= 20 variables" in prompt
    assert "repeated-line loop (run=5 > 4)" in prompt
    assert "canvas did not animate or respond to click" in prompt

    row_broken = {"gate1_and_2_passed": False, "gate1": vr_fail["gate1"], "gate2": vr_fail["gate2"]}
    row_repaired_css_motion = {
        "gate1_and_2_passed": False,
        "gate1": {**vr_fail["gate1"], "passed": True, "css_custom_prop_count": 18, "max_consecutive_similar_line_run": 2},
        "gate2": {**vr_fail["gate2"], "motion_or_click_ok": True},
    }
    assert SBL.rank_v6_5_step3_candidate_row(row_repaired_css_motion) > SBL.rank_v6_5_step3_candidate_row(row_broken)
