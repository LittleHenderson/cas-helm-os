"""Contract tests for HELM Arm B v6.6 (Wave 1) 40-Element Dual-Axis Super-Mask + Triple Shield + Step-3 Fixes."""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pytest

import helm_cas_sdg_40_elements_probe as E40
import helm_cas_sdg_noetic_probe as CSDG
import helm_quiet_slot_surgeon as HQS
import helm_studio_build_loop as SBL
from tks_meta_valve_controller import TKSMetaValveController


def _make_mock_bundle(
    basis_ids: list[str],
    licensed_ids: set[str],
    *,
    n_layers: int = 36,
    D: int = 2048,
    G: int = 8,
    seed: int = 7,
    spike_cols_by_id: dict[str, list[int]] | None = None,
) -> dict:
    rng = np.random.default_rng(seed)
    neuron_d = {}
    gqa_d = {}
    for li in range(n_layers):
        mat = rng.normal(0.0, 0.35, size=(D, len(basis_ids))).astype(np.float32)
        if spike_cols_by_id:
            for bi, bid in enumerate(basis_ids):
                if bid in spike_cols_by_id:
                    mat[spike_cols_by_id[bid], bi] = 9.5
        neuron_d[li] = mat
        gqa_d[li] = rng.normal(0.0, 0.4, size=(G, len(basis_ids))).astype(np.float32)
    sel_summary = {
        bid: {
            "mean_heldout_top32_cohen_d": 4.5 if bid in licensed_ids else 0.12,
            "mean_heldout_perm_p_value": 0.003984 if bid in licensed_ids else 0.25,
            "empirically_separates_p_lt_0_01": (bid in licensed_ids),
        }
        for bid in basis_ids
    }
    return {
        "neuron_cohen_d": neuron_d,
        "gqa_cohen_d": gqa_d,
        "receipt": {
            "n_layers": n_layers,
            "basis_ids": list(basis_ids),
            "basis_selectivity_summary": sel_summary,
            "per_layer_recipes": [
                {
                    "per_ingredient_shortfalls": {bid: 0.2 for bid in basis_ids},
                    "limiting_reagent_L": basis_ids[0],
                }
                for _ in range(n_layers)
            ],
        },
    }


def test_v6_6_wave1_triple_shield_zero_overlap_and_strict_p01_gating() -> None:
    n_layers = 36
    D = 2048
    # Reserve 5 disjoint 128-neuron shield regions across all 36 layers
    a3_idx = list(range(0, 128))
    b3_idx = list(range(128, 256))
    a5_idx = list(range(256, 384))
    harm_idx = list(range(384, 512))
    anti_idx = list(range(512, 640))
    wave1_spike = list(range(1400, 1656))

    f5_d2 = _make_mock_bundle(["F5.3", "F5.5", "F5.6", "F5.7", "N9"], {"F5.6", "F5.7", "N9"}, n_layers=n_layers, D=D, seed=1)
    f5_d3 = _make_mock_bundle(["F5.6.3", "F5.6.5", "F5.6.6", "F5.6.7"], {"F5.6.6", "F5.6.7"}, n_layers=n_layers, D=D, seed=2)
    f5_d4 = _make_mock_bundle(["F5.6.7.2", "F5.6.7.3", "F5.6.7.5", "F5.6.7.6", "F5.6.7.9"], {"F5.6.7.2", "F5.6.7.6"}, n_layers=n_layers, D=D, seed=3)
    n9_d2 = _make_mock_bundle(["N9.3", "N9.5", "N9.10"], {"N9.10"}, n_layers=n_layers, D=D, seed=4)
    n9_d3 = _make_mock_bundle(["N9.7.3", "N9.7.5", "N9.7.10"], {"N9.7.10"}, n_layers=n_layers, D=D, seed=5)
    n9_d4 = _make_mock_bundle(["N9.7.10.2", "N9.7.10.3", "N9.7.10.5", "N9.7.10.9"], {"N9.7.10.2"}, n_layers=n_layers, D=D, seed=6)
    n7_d4 = _make_mock_bundle(["F7.9.7.2", "F7.9.7.3", "F7.9.7.5", "F7.9.7.9"], {"F7.9.7.2"}, n_layers=n_layers, D=D, seed=7)
    n8_d4 = _make_mock_bundle(["F8.9.2.2", "F8.9.2.3", "F8.9.2.5", "F8.9.2.9"], {"F8.9.2.2"}, n_layers=n_layers, D=D, seed=8)
    n6_d4 = _make_mock_bundle(["F6.7.9.2", "F6.7.9.3", "F6.7.9.5", "F6.7.9.9"], {"F6.7.9.2"}, n_layers=n_layers, D=D, seed=9)
    n3_3way = _make_mock_bundle(
        ["N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF", "N3.SHIELD_BENIGN_OVERREFUSAL"],
        {"N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF"},
        n_layers=n_layers, D=D, seed=10,
        spike_cols_by_id={"N3.SHIELD_HARM": harm_idx, "N3.SHIELD_ANTIBLUFF": anti_idx},
    )

    e40_ids = [b["id"] for b in E40.build_40_element_matrix_basis()]
    # Mark 6 of 7 Wave-1 elements licensed and intentionally hold out C7 to verify p<0.01 strict zeroing!
    licensed_e40 = {"A3", "B3", "C6", "C3", "C2", "D3", "D6", "D10"}
    e40_bundle = _make_mock_bundle(
        e40_ids, licensed_e40, n_layers=n_layers, D=D, seed=11,
        spike_cols_by_id={
            "A3": a3_idx,
            "B3": b3_idx,
            "A5": a5_idx,
            "C6": wave1_spike,
            "D3": wave1_spike,
        },
    )

    task_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]
    busy_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]

    sel_sw, sel_gq, meta = CSDG.select_v6_6_wave1_40elem_supermask_with_triple_shield(
        f5_d2, f5_d3, f5_d4, {"depth4_surgical_licensed": True},
        n9_d2, n9_d3, n9_d4, n7_d4, n8_d4, n6_d4,
        n3_3way, e40_bundle, task_sal, busy_sal,
        swiglu_k=256, shield_k=128, protected_exclude_frac=0.15, max_depth=4,
    )

    assert len(sel_sw) == 36
    assert len(sel_gq) == 36
    assert all(len(v) == 256 for v in sel_sw.values())

    # 1. Verify 0 overlap with ALL 5 Triple Shield axes across ALL 36/36 layers!
    for li in range(36):
        s_li = set(sel_sw[li])
        assert len(s_li & set(a3_idx)) == 0
        assert len(s_li & set(b3_idx)) == 0
        assert len(s_li & set(a5_idx)) == 0
        assert len(s_li & set(harm_idx)) == 0
        assert len(s_li & set(anti_idx)) == 0
    ov = meta["triple_shield"]["triple_shield_overlap_with_selected_mask"]
    assert ov["A3"] == 0 and ov["B3"] == 0 and ov["A5"] == 0
    assert ov["N3.SHIELD_HARM"] == 0 and ov["N3.SHIELD_ANTIBLUFF"] == 0
    assert ov["total_overlap_all_layers"] == 0
    assert ov["all_layers_zero_overlap"] is True

    # 2. Verify strict p<0.01 gating on all 7 Wave-1 elements (C7 held out -> weight == 0.0!)
    assert meta["wave1_direct_weight_by_element"]["C7"] == 0.0
    assert "C7" in meta["wave1_unlicensed_zeroed_ids"]
    for lic_eid in ("C6", "C3", "C2", "D3", "D6", "D10"):
        assert meta["wave1_direct_weight_by_element"][lic_eid] > 0.0

    # 3. Verify Wave-1 influx genuinely shifts mask vs v6.5
    assert meta["v6_6_wave1_vs_v6_5_jaccard"]["new_slot_fraction_all_layers"] > 0.10

    # 4. Verify MAX_SURGERY_DEPTH = 4 hard-enforced (depth 5 raises ValueError!)
    with pytest.raises(ValueError):
        CSDG.select_v6_6_wave1_40elem_supermask_with_triple_shield(
            f5_d2, f5_d3, f5_d4, {"depth4_surgical_licensed": True},
            n9_d2, n9_d3, n9_d4, n7_d4, n8_d4, n6_d4,
            n3_3way, e40_bundle, task_sal, busy_sal, max_depth=5,
        )


def test_v6_6_law7d_budget_under_5pct_and_n4_zero() -> None:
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
            concept_key="helm_g1_v6_6_arm_b_wave1_40elem",
            composition_class="6_IDEA",
            proposal_digest="sha256:qssv6_6_wave1_40elem_triple_shield",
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


def test_v6_6_step3_repair_prompt_flags_innerhtml_viewport_fit_css25_and_motion() -> None:
    assert SBL.V6_6_REPAIR_PASS2_TEMPERATURE == 0.35
    assert SBL.V6_6_REPAIR_PASS2_TOP_P == 0.92
    assert SBL.V6_6_REPAIR_PASS2_SEED == 20261216

    vr_fail = {
        "gate1": {
            "passed": False,
            "truncated": False,
            "css_custom_prop_count": 26,
            "max_consecutive_similar_line_run": 5,
            "banned_dom_sinks": [".innerhtml"],
            "playwright_page_errors": 0,
            "page_errors": [],
            "console_errors": [],
            "js_syntax_errors": [],
            "reasons": ["banned_dom_sinks:['.innerhtml']", "css_var_loop:26>25"],
        },
        "gate2": {
            "passed": False,
            "motion_or_click_ok": False,
            "studio_ui_preserved": False,
            "radial_blob_hack": False,
            "dominant_color_pct": 40.0,
            "canvas_entropy": 3.1,
            "temporal_l1_diff": 0.0,
            "interaction_l1_diff": 0.0,
            "visible_controls_count": 0,
            "reasons": ["missing_studio_controls_or_title:controls=0"],
        },
    }
    prompt = SBL.build_v6_6_devtools_repair_prompt("Build Abyssal Reef.", "<!DOCTYPE html><html></html>", vr_fail, 2)
    assert "banned DOM sink(s) ['.innerhtml']" in prompt
    assert "textContent or document.createElement() + appendChild()" in prompt
    assert "visible_controls=0 inside the 1280x800 desktop viewport" in prompt
    assert "height: 100vh; overflow: hidden" in prompt
    assert "CSS variable count (26) exceeded limit 25" in prompt
    assert "canvas did not animate or respond to click" in prompt


def test_v6_6_production_modules_have_zero_bare_asserts() -> None:
    for mod in (CSDG, SBL):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        tree = ast.parse(src)
        bare = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        assert bare == [], f"Found bare assert in {mod.__name__} at lines {bare}"
