"""Deterministic unit & contract tests for Wave R6 v3 (4-Border Scale-Aware UnityEye + 2-Gate Bar)."""
from __future__ import annotations

import numpy as np

import helm_platonic_fractal_unity_eye_v2 as R6V2
import helm_platonic_fractal_unity_eye_v3 as R6V3


def test_wave_r6_v3_4border_extraction_finds_left_or_top_dock():
    # Image with crisp left-side dock (rich pixels on left 25%, dark elsewhere)
    img = np.full((80, 120, 3), 12, dtype=np.uint8)
    rng = np.random.default_rng(7)
    img[:, :28, :] = rng.integers(50, 240, size=(80, 28, 3), dtype=np.uint8)
    crops = R6V3.extract_scale_aware_concert_crops_v3(img, img)
    assert len(crops["d3_dock_edges"]) == 4
    assert crops["d3_border_names"] == ("top", "bottom", "left", "right")
    best_i = R6V3.select_richest_border_index(crops["d3_dock_edges"])
    assert crops["d3_border_names"][best_i] == "left"


def test_wave_r6_v3_two_gate_bar_and_float_order_safety():
    rows = []
    # 16 alive items: 9 luxury (>=80) + 7 weak/orb (<60), plus 20 non-alive items (2 invisible timeout excluded from Gate A)
    for i in range(36):
        is_lux = i < 9
        is_alive = i < 16
        is_inv_to = (i in (34, 35))
        rows.append({
            "id": f"u_{i}",
            "source": "block2_step3" if i < 12 else ("v6_7_step3" if i < 24 else "v6_8_step3"),
            "label_luxury_alive": 1 if is_lux else 0,
            "alive": is_alive,
            "dual_vision_mean": 94.0 if is_lux else (25.0 if is_alive else 0.0),
            "blind_visual_score": 94.0 if is_lux else (25.0 if is_alive else 0.0),
            "invisible_js_timeout_crash": is_inv_to,
            # Glossy dead headers trick D1 on i=9,10,11 while fractal_v3 separates cleanly!
            "d1_single_scale_score": 0.45 if is_lux else (0.70 if i in (9, 10, 11) else -0.25),
            "fractal_v3_score": 0.78 if is_lux else (-0.15 if is_alive else -0.55),
            "zoom_mean_d234": 0.48 if is_lux else -0.22,
            "elapsed_ms": 88.5,
        })
    g = R6V3.evaluate_wave_r6_v3_two_gate(
        rows, exact_zero_weight_change_verified=True, max_orthogonality_err_frob=1e-6, n_perm=200,
    )
    assert g["both_gates_validated"] is True
    assert g["verdict"] == "VALIDATED"
    assert g["gate_a_pure_visual_aesthetic"]["passed"] is True
    assert g["gate_a_pure_visual_aesthetic"]["auroc_fractal_v3"] == 1.0
    assert g["gate_b_alive_p3_real_job"]["passed"] is True
    assert g["gate_b_alive_p3_real_job"]["auroc_alive_p3_fractal_v3"] == 1.0
    assert g["continuity_raw_logs"]["all_n_items"] == 36
    assert g["continuity_raw_logs"]["legacy_24_n_items"] == 24


def test_load_unity_eye_v3_artifact_and_step3_critique(tmp_path):
    rng = np.random.default_rng(20261217)
    vis = {dk: rng.normal(size=(16, 32)).astype(np.float32) for dk, _, _ in R6V3.DEPTH_SPECS_V3}
    txt = {dk: rng.normal(size=(16, 32)).astype(np.float32) for dk, _, _ in R6V3.DEPTH_SPECS_V3}
    labels = [1] * 8 + [0] * 8
    pack = R6V2.fit_scale_aware_depth_lenses(vis, txt, labels)
    npz_p = tmp_path / "eye_v3_test.npz"
    sha = R6V2.save_scale_aware_unity_eye_v2_artifact(pack, npz_p)
    loaded = R6V3.load_scale_aware_unity_eye_v3_artifact(npz_p, expected_sha256=sha)
    assert loaded["artifact_sha256"] == sha
    assert set(loaded["lenses"].keys()) == {dk for dk, _, _ in R6V3.DEPTH_SPECS_V3}
    brief = R6V3.build_v6_9_unity_eye_step3_critique(
        {"fractal_v3_score": -0.42, "d3_best_active_border": "top", "depth_scores": {"d1_macro": -0.3, "d3_dock_edges": 0.4, "d4_canvas_motion": -0.9}, "dual_polarity": {"n3_reasons": ["D4_CANVAS_MOTION_DEFECT"]}, "cropped_stage_pixels": {"cropped_frozen_stage": True, "temporal_l1_diff": 0.0}},
        {"playwright_page_errors": 0, "banned_dom_sinks": ["eval("]},
        {"visible_controls_count": 1, "studio_ui_preserved": False, "dominant_color_pct": 92.0, "canvas_entropy": 0.4, "distinct_colors": 10, "motion_or_click_ok": False, "temporal_l1_diff": 0.0},
    )
    assert "UnityEye v3 Scan" in brief
    assert "eval" in brief
    assert "requestAnimationFrame" in brief
    assert len(brief.splitlines()) <= 2
