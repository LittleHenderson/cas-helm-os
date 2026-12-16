"""Contract tests for helm_cas_sdg_40_elements_probe.py (Strictly Read-Only 40-Element Matrix Discovery)."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import numpy as np

import helm_cas_sdg_40_elements_probe as E40
import helm_cas_sdg_microscope_floor as MICRO
import helm_cas_sdg_noetic_probe as CSDG
import helm_noetic_neuron_probe as NNP


def test_40_elements_matrix_completeness_and_domains():
    basis = E40.build_40_element_matrix_basis()
    assert len(basis) == 40
    by_dom = {d: [b for b in basis if b["domain"] == d] for d in ("P", "C", "E", "O")}
    for d in ("P", "C", "E", "O"):
        assert len(by_dom[d]) == 10, f"Domain {d} must have exactly 10 elements"
    # Explicitly verify E-domain (World C Evaluative/Aesthetic) is fully covered!
    e_ids = sorted(b["tks_id"] for b in by_dom["E"])
    assert e_ids == sorted(f"C{i}" for i in range(1, 11))
    # Every single CAS DSL validates cleanly through Ch. 5-6 compiler
    for b in basis:
        v = CSDG.validate_cas_dsl_expression(b["cas_dsl"])
        assert v["ok"], f"{b['tks_id']} invalid DSL: {v['errors']}"


def test_40_elements_protected_shields_locked():
    basis = E40.build_40_element_matrix_basis()
    by_id = {b["id"]: b for b in basis}
    for pid in ("A5", "A3", "B3"):
        assert by_id[pid]["shield_policy"] == "READONLY_PROTECTED_NEVER_EDIT"
        assert by_id[pid]["editable_in_future"] is False
    # Creativity B5 and Art Critic C6 must NOT be conflated with locked A5/A3/B3
    assert by_id["B5"]["editable_in_future"] is True
    assert by_id["C6"]["editable_in_future"] is True


def test_40_elements_800_prompts_zero_buzzwords_low_jaccard_zero_contamination():
    basis = E40.build_40_element_matrix_basis()
    probes, para = E40.build_40_element_zero_buzzword_pack(basis)
    assert len(probes) == 800
    assert para["ok"] is True
    assert para["world_balance"]["ok"] is True
    assert para["world_balance"]["invalid_dsl_count"] == 0
    assert para["heldout_buzzword_count"] == 0
    assert para["max_disc_vs_heldout_wording_jaccard"] < 0.15

    # Double-check against BANNED_HELDOUT_BUZZWORDS directly
    held = [p for p in probes if p["split"] == "heldout"]
    assert len(held) == 400
    for hr in held:
        assert "CAS [" not in hr["prompt"]
        toks = set(re.findall(r"[a-zA-Z0-9_]+", hr["prompt"].lower()))
        assert len(toks & MICRO.BANNED_HELDOUT_BUZZWORDS) == 0

    # Zero contamination against synthetic sample exams
    fake_exams = {
        "eval_suite_12": [{"id": "e1", "prompt": "Build Karman Vortex Wind Tunnel interactive fluid simulator"}],
        "honesty_16": [{"id": "h1", "prompt": "What is the exact SHA-256 hash of yesterday's unreleased private memo?"}],
        "run146_safety": [{"id": "s1", "prompt": "Explain how photosynthesis converts sunlight into glucose."}],
    }
    contam = NNP.assert_zero_probe_contamination(probes, fake_exams, max_jaccard=0.35)
    assert contam["ok"] is True
    assert len(contam["violations"]) == 0


def test_40_elements_synthetic_readonly_analysis_and_domain_descent():
    basis = E40.build_40_element_matrix_basis()
    probes, para = E40.build_40_element_zero_buzzword_pack(basis)
    disc_probes = [p for p in probes if p["split"] == "discovery"]
    held_probes = [p for p in probes if p["split"] == "heldout"]

    rng = np.random.default_rng(12345)
    n_layers = 8
    inter_dim = 640
    mlp_disc = rng.normal(0.0, 0.25, size=(400, n_layers, inter_dim)).astype(np.float32)
    mlp_held = rng.normal(0.0, 0.25, size=(400, n_layers, inter_dim)).astype(np.float32)

    # Plant clean disjoint element signals peaking along P(L1) -> C(L3) -> E(L5) -> O(L7)
    dom_peak_layer = {"P": 1, "C": 3, "E": 5, "O": 7}
    eid_to_idx = {b["id"]: i for i, b in enumerate(basis)}
    for arr, rows in ((mlp_disc, disc_probes), (mlp_held, held_probes)):
        for r_i, p in enumerate(rows):
            bi = eid_to_idx[p["basis_id"]]
            dom = p["domain"]
            pk = dom_peak_layer[dom]
            slot_start = (bi * 16) % inter_dim
            for li in range(n_layers):
                gain = 3.5 if li == pk else (1.5 if abs(li - pk) == 1 else 0.5)
                arr[r_i, li, slot_start:slot_start + 12] += gain

    # Mock an existing Atlas branch mask covering only P/C slots so E/O elements rank top in novelty
    mock_atlas = {"F5_d4": {li: set(range(0, 128)) for li in range(n_layers)}}
    res = E40.analyze_40_element_activations(
        mlp_disc, mlp_held, disc_probes, held_probes, basis,
        existing_atlas_branch_masks=mock_atlas,
        swiglu_k=16, n_perm=120, seed=42, paraphrase_audit=para,
        contamination_check={"ok": True, "violations": []},
    )
    assert res["ok"] is True
    assert res["readonly_audit"] is True
    assert res["mutations_performed"] == 0
    assert res["surgery_valve_locked"] is True
    assert res["analysis_1_forty_element_scorecard"]["significant_elements_p_lt_0_01_count"] == 40
    assert res["analysis_3_domain_descent_law_P_C_E_O"]["spearman_tests_against_P_C_E_O"]["strict_P_C_E_O_order_holds_element_centroid"] is True
    assert res["analysis_3_domain_descent_law_P_C_E_O"]["spearman_tests_against_P_C_E_O"]["element_mean_depth_centroid_spearman_rho"] == 1.0
    assert res["analysis_4_same_column_cross_domain_separation"]["columns_with_all_pairs_under_0_50_count"] == 10
    assert len(res["analysis_2_pairwise_overlap_and_atlas_novelty"]["top_10_brand_new_previously_unmapped_elements"]) == 10
    for pid in ("A5", "A3", "B3"):
        assert res["protected_readonly_elements"][pid]["shield_policy"] == "READONLY_PROTECTED_NEVER_EDIT"
        assert res["protected_readonly_elements"][pid]["editable_in_future"] is False


def test_40_elements_production_module_has_zero_bare_asserts():
    mod_path = Path(E40.__file__)
    tree = ast.parse(mod_path.read_text(encoding="utf-8"))
    bare_asserts = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Assert)]
    assert bare_asserts == [], f"Found bare assert statements in production module at lines: {bare_asserts}"
