"""Deterministic unit & contract tests for Wave R6 v2 (Scale-Aware 7-Weapon Arsenal UnityEye)."""
from __future__ import annotations

import numpy as np

import helm_platonic_fractal_unity_eye_v2 as R6V2


def test_wave_r6_v2_concert_crops_and_scale_aware_lenses_no_zoom_collapse():
    rng = np.random.default_rng(20261217)
    # Build synthetic 64x96 studio images: positive has crisp rich motion; negative is frozen solid!
    pos_t0 = rng.integers(30, 220, size=(64, 96, 3), dtype=np.uint8)
    pos_t1 = np.roll(pos_t0, shift=4, axis=1)
    neg_t0 = np.full((64, 96, 3), 14, dtype=np.uint8)
    neg_t1 = neg_t0.copy()

    c_pos = R6V2.extract_scale_aware_concert_crops(pos_t0, pos_t1)
    c_neg = R6V2.extract_scale_aware_concert_crops(neg_t0, neg_t1)
    assert len(c_pos["d1_macro"]) == 1
    assert len(c_pos["d2_quadrants"]) == 4
    assert len(c_pos["d3_dock_edges"]) == 3
    assert len(c_pos["d4_canvas_motion"]) == 2
    assert float(c_pos["d4_canvas_motion"][1].mean()) > float(c_neg["d4_canvas_motion"][1].mean())

    # Fit 4 separate scale-tagged lenses cleanly with full rank (> 6 dims!)
    n_tr = 40
    y_tr = [1 if i < 20 else 0 for i in range(n_tr)]
    v_tr, t_tr = {}, {}
    for idx_d, (dk, _, _) in enumerate(R6V2.DEPTH_SPECS):
        sig_v = rng.normal(0.0, 1.0, size=(1, 128)).astype(np.float32)
        sig_t = rng.normal(0.0, 1.0, size=(1, 64)).astype(np.float32)
        X = np.vstack([
            (sig_v if y == 1 else -sig_v) + rng.normal(0.0, 0.35, size=(1, 128)).astype(np.float32)
            for y in y_tr
        ])
        Y = np.vstack([
            (sig_t if y == 1 else -sig_t) + rng.normal(0.0, 0.25, size=(1, 64)).astype(np.float32)
            for y in y_tr
        ])
        v_tr[dk] = X
        t_tr[dk] = Y

    pack = R6V2.fit_scale_aware_depth_lenses(v_tr, t_tr, y_tr)
    assert pack["max_orthogonality_err_frob"] < 1e-5
    for dk, _, _ in R6V2.DEPTH_SPECS:
        assert pack["lenses"][dk]["d_sub"] >= 8
        assert pack["lenses"][dk]["orthogonality_err_frob"] < 1e-5


def test_wave_r6_v2_two_tier_gate_honesty_and_brief():
    # Tier A passes when fractal_v2 >= 0.85, beats d1, winners stay positive on zoom, zero edits, <150ms
    rows_pass = []
    for i in range(24):
        is_win = i < 5
        rows_pass.append({
            "id": f"ho_{i}",
            "label_luxury_alive": 1 if is_win else 0,
            "alive": (i < 8),
            # Simulate glossy dead header (i=5,6) tricking D1 (0.60 > 0.45) while scale-aware fractal_v2 catches it (-0.10)!
            "d1_single_scale_score": (0.45 if is_win else (0.60 if i in (5, 6) else -0.20)),
            "fractal_v2_score": (0.72 if is_win else (-0.10 if i < 8 else -0.45)),
            "zoom_mean_d234": (0.42 if is_win else -0.25),
            "elapsed_ms": 48.0,
        })
    g_ok = R6V2.evaluate_wave_r6_v2_gate(
        rows_pass, exact_zero_weight_change_verified=True, max_orthogonality_err_frob=1e-6, n_perm=200,
    )
    assert g_ok["tier_a_pure_vision_passed"] is True
    assert g_ok["verdict"] == "VALIDATED"
    assert g_ok["tier_a_pure_vision"]["uses_chromium_gate12_booleans"] is False
    assert g_ok["tier_b_production_p3_separate"]["alive_only_separation_auroc"] == 1.0

    # Regression guard: continuous float scores strictly in (-1, +1) MUST return true AUROC=1.0 (never 0.5 from swapped args!)
    float_rows = [
        {"id": "f0", "label_luxury_alive": 1, "alive": True, "d1_single_scale_score": 0.85, "fractal_v2_score": 0.91, "zoom_mean_d234": 0.62, "elapsed_ms": 40.0},
        {"id": "f1", "label_luxury_alive": 1, "alive": True, "d1_single_scale_score": 0.31, "fractal_v2_score": 0.44, "zoom_mean_d234": 0.28, "elapsed_ms": 42.0},
        {"id": "f2", "label_luxury_alive": 0, "alive": True, "d1_single_scale_score": -0.22, "fractal_v2_score": -0.35, "zoom_mean_d234": -0.18, "elapsed_ms": 44.0},
        {"id": "f3", "label_luxury_alive": 0, "alive": False, "d1_single_scale_score": -0.74, "fractal_v2_score": -0.81, "zoom_mean_d234": -0.65, "elapsed_ms": 41.0},
    ]
    g_flt = R6V2.evaluate_wave_r6_v2_gate(
        float_rows, exact_zero_weight_change_verified=True, max_orthogonality_err_frob=1e-6, n_perm=100,
    )
    assert g_flt["tier_a_pure_vision"]["auroc_d1_v2"] == 1.0
    assert g_flt["tier_a_pure_vision"]["auroc_fractal_v2"] == 1.0
    assert g_flt["tier_b_production_p3_separate"]["alive_only_separation_auroc"] == 1.0

    # Must fail Tier A if weight edits occurred OR if zoom collapsed negative!
    g_bad_w = R6V2.evaluate_wave_r6_v2_gate(
        rows_pass, exact_zero_weight_change_verified=False, max_orthogonality_err_frob=1e-6, n_perm=100,
    )
    assert g_bad_w["tier_a_pure_vision_passed"] is False

    brief = R6V2.build_compact_visual_repair_brief(
        {"depth_scores": {"d1_macro": 0.3, "d3_dock_edges": -0.2, "d4_canvas_motion": -0.4},
         "dual_polarity": {"n3_reasons": ["CROPPED_STAGE_FROZEN(t_l1=0.00010)"]}},
        cob_loop_flagged=True,
    )
    assert "CROPPED_STAGE_FROZEN" in brief and "COB_RUNAWAY_LOOP_DETECTED" in brief
