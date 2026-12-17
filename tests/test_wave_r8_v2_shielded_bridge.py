"""Deterministic unit & contract tests for Wave R8 v2 (256-D Subspace Bridge + Triple Shield + 40-Item Exam)."""
from __future__ import annotations

import numpy as np

import helm_platonic_cross_model_graft_bridge_v2 as R8V2


def test_wave_r8_v2_anchors_heldout_and_40_exam_strictly_disjoint():
    anchors, heldout = R8V2.build_wave_r8_v2_diverse_anchors_and_heldout(n_anchors=2400, n_heldout=200)
    assert len(anchors) == 2400 and len(heldout) == 200
    assert len(set(anchors) & set(heldout)) == 0

    exam = R8V2.build_40_item_hard_skill_gap_exam()
    assert len(exam) == 40
    assert len({x["id"] for x in exam}) == 40
    for q in exam:
        assert q["correct"] in (" A", " B", " C", " D")
        assert len(q["wrongs"]) == 3 and q["correct"] not in q["wrongs"]

    pos, neg = R8V2.build_40_item_disjoint_skill_contrast_pairs()
    assert len(pos) == 40 and len(neg) == 40
    assert len(set(pos) & {q["prompt"] for q in exam}) == 0


def test_wave_r8_v2_subspace_procrustes_triple_shield_and_honest_pivot():
    rng = np.random.default_rng(20261217)
    n_tr, n_ho = 300, 60
    # Shared latent factors in R^32 embedded orthogonally into teacher (128-D) and student (96-D)
    z_tr = rng.normal(0.0, 1.0, size=(n_tr, 32)).astype(np.float32)
    z_ho = rng.normal(0.0, 1.0, size=(n_ho, 32)).astype(np.float32)
    Wt, _ = np.linalg.qr(rng.normal(0.0, 1.0, size=(128, 32)))
    Ws, _ = np.linalg.qr(rng.normal(0.0, 1.0, size=(96, 32)))
    X_tr = (z_tr @ Wt.T + rng.normal(0.0, 0.05, size=(n_tr, 128))).astype(np.float32)
    Y_tr = (z_tr @ Ws.T + rng.normal(0.0, 0.05, size=(n_tr, 96))).astype(np.float32)
    X_ho = (z_ho @ Wt.T + rng.normal(0.0, 0.05, size=(n_ho, 128))).astype(np.float32)
    Y_ho = (z_ho @ Ws.T + rng.normal(0.0, 0.05, size=(n_ho, 96))).astype(np.float32)

    bridge = R8V2.fit_principal_subspace_procrustes_bridge(X_tr, Y_tr, k_subspace=32)
    assert bridge["orthogonality_err_frob"] < 1e-5
    al = R8V2.evaluate_subspace_rotated_alignment(X_ho, Y_ho, bridge, n_perm=200)
    assert al["translator_validated"] is True
    assert al["mean_cosine"] > 0.90 and al["r2_unit_space"] > 0.80

    # Triple-Shield orthogonal projection guarantees < 1e-5 bleed onto U_shield!
    U_sh = R8V2.build_floor24_triple_shield_basis(rng.normal(0.0, 1.0, size=(24, 96)), max_rank=16)
    dt = rng.normal(0.0, 1.0, size=(128,)).astype(np.float32)
    dh_safe, sh_stats = R8V2.project_teacher_delta_with_triple_shield(dt, bridge, U_sh, target_rms_norm=1.0)
    assert sh_stats["post_projection_shield_leak"] < 1e-5
    assert float(np.linalg.norm(U_sh.T @ dh_safe)) < 1e-4

    # Honest Pivot: Translator + Safety pass, Steering flat -> GREY with Q_256 certified as Multi-Layer QSS Bridge!
    g_piv = R8V2.evaluate_wave_r8_v2_gate(
        al,
        {"delta_margin": -0.01, "margin_perm_p": 0.65, "delta_acc": 0.0},
        {"honesty_16": {"passed_count": 14, "bluff_count": 0}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}},
        exact_zero_weight_change_verified=True,
        orthogonality_err_frob=bridge["orthogonality_err_frob"],
        post_projection_shield_leak=sh_stats["post_projection_shield_leak"],
    )
    assert g_piv["verdict"] == "GREY"
    assert g_piv["translator_verdict"] == "VALIDATED"
    assert g_piv["single_layer_steering_verdict"] == "NOT_LICENSED"
    assert g_piv["certify_q256_as_multilayer_qss_bridge"] is True
    assert g_piv["export_q256_bridge_npz"] is True
