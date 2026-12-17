"""test_wave_r7_platonic_imagined_views.py -- Cloud contract tests for Track 1B Wave R7."""
from __future__ import annotations

import helm_cas_sdg_platonic_imagined_views as R7


def test_wave_r7_40_element_imagined_views_purity_and_dsl() -> None:
    basis, probes, purity = R7.build_platonic_imagined_scene_40elem_pack()
    assert len(basis) == 40
    assert len(probes) == 240
    assert purity["zero_symbol_violations"] is True, f"Symbol violations: {purity['symbol_and_buzzword_violations']}"
    assert purity["jaccard_under_0_15"] is True, f"Max Jaccard too high: {purity['max_disc_vs_heldout_wording_jaccard']}"
    assert purity["invalid_dsl_count"] == 0
    assert purity["all_purity_checks_passed"] is True


def test_wave_r7_gate_pass_and_fail_closed() -> None:
    _, _, purity = R7.build_platonic_imagined_scene_40elem_pack()
    g_lac = R7.evaluate_wave_r7_gate(
        lacunarity_rho=0.61, lacunarity_perm_p=0.012,
        r4_mlp_cos=0.030, r4_mlp_perm_p=0.001, r4_head_cos=0.065, r4_head_perm_p=0.001,
        exact_zero_weight_change_verified=True, purity_audit=purity,
    )
    assert g_lac["passed"] is True
    assert g_lac["verdict"] == "VALIDATED"

    g_r4 = R7.evaluate_wave_r7_gate(
        lacunarity_rho=0.35, lacunarity_perm_p=0.14,
        r4_mlp_cos=0.050, r4_mlp_perm_p=0.001, r4_head_cos=0.065, r4_head_perm_p=0.001,
        exact_zero_weight_change_verified=True, purity_audit=purity,
    )
    assert g_r4["passed"] is True
    assert g_r4["r4_1_5x_boost_bar_met"] is True

    g_fail = R7.evaluate_wave_r7_gate(
        lacunarity_rho=0.31, lacunarity_perm_p=0.22,
        r4_mlp_cos=0.028, r4_mlp_perm_p=0.001, r4_head_cos=0.062, r4_head_perm_p=0.001,
        exact_zero_weight_change_verified=True, purity_audit=purity,
    )
    assert g_fail["passed"] is False
    assert g_fail["verdict"] == "NOT_LICENSED"
