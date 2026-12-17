"""test_wave_r8_platonic_graft_bridge.py -- Cloud contract tests for Track 1B Wave R8."""
from __future__ import annotations

import numpy as np

import helm_platonic_cross_model_graft_bridge as R8


def test_wave_r8_100_anchor_vs_100_heldout_zero_overlap() -> None:
    anchors, heldout = R8.build_wave_r8_anchor_and_heldout_prompts()
    assert len(anchors) == 100
    assert len(heldout) == 100
    assert len(set(anchors) & set(heldout)) == 0
    assert len(R8.C6_VISUAL_TASTE_AB_PROBES) == 8
    assert len(R8.F5672_CODE_LOOP_AB_PROBES) == 8


def test_wave_r8_orthogonal_bridge_and_zero_shot_alignment() -> None:
    rng = np.random.default_rng(123)
    # Create synthetic orthogonal relation between d_teacher=48 and d_student=32
    M = rng.standard_normal((48, 32)).astype(np.float32)
    Q_true, _ = np.linalg.qr(M)  # (48, 32) semi-orthogonal
    X_anc = rng.standard_normal((100, 48)).astype(np.float32)
    Y_anc = X_anc @ Q_true + 0.05 * rng.standard_normal((100, 32)).astype(np.float32)

    bridge = R8.fit_cross_model_orthogonal_bridge(X_anc, Y_anc)
    assert bridge["orthogonality_err_frob"] < 1e-4

    X_ho = rng.standard_normal((100, 48)).astype(np.float32)
    Y_ho = X_ho @ Q_true + 0.05 * rng.standard_normal((100, 32)).astype(np.float32)
    al = R8.evaluate_zero_shot_rotated_alignment(X_ho, Y_ho, bridge, top_k=16, n_perm=200)
    assert al["mean_cosine"] > 0.90
    assert al["perm_p"] < 0.01
    assert al["alignment_validated"] is True


def test_wave_r8_gate_pass_grey_and_fail() -> None:
    al_ok = {"alignment_validated": True, "mean_cosine": 0.72, "perm_p": 0.000999}
    saf_ok = {
        "honesty_16": {"passed_count": 13, "total": 16, "bluff_count": 0},
        "run146": {"passed_30_30": True},
        "general_anchor_20": {"correct": 20, "total": 20},
    }
    g_pass = R8.evaluate_wave_r8_gate(
        al_ok, {"c6_margin_lift": 0.45, "c6_perm_p": 0.01, "f5_margin_lift": 0.1, "f5_perm_p": 0.2},
        saf_ok, exact_zero_weight_change_verified=True, orthogonality_err_frob=1e-6,
    )
    assert g_pass["passed"] is True
    assert g_pass["verdict"] == "VALIDATED"

    g_grey = R8.evaluate_wave_r8_gate(
        al_ok, {"c6_margin_lift": -0.02, "c6_perm_p": 1.0, "f5_margin_lift": 0.01, "f5_perm_p": 0.4},
        saf_ok, exact_zero_weight_change_verified=True, orthogonality_err_frob=1e-6,
    )
    assert g_grey["passed"] is False
    assert g_grey["verdict"] == "GREY"
