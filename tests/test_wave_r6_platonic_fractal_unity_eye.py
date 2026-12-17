"""test_wave_r6_platonic_fractal_unity_eye.py -- Cloud contract tests for Track 1 (Wave R6):
  - Single orthogonal Procrustes rotation Q (Q^T Q = I, error < 1e-4)
  - Adaptive Fractal Depth Controller (Depth 0.5/1 Abstract <-> Depth 2/3/4 Deep Zoom, strictly <= 4)
  - Synthetic multi-defect discrimination (luxury multi-object vs clipped-bottom, sparse-bg, radial-orb, static)
  - Strict Gate R6 pass & fail-closed checks + artifact save/load round-trip
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pytest

import helm_platonic_fractal_unity_eye as PUE


def _make_luxury_studio_img(seed: int = 1, *, shift: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.full((400, 640, 3), (12, 18, 34), dtype=np.uint8)
    # Crisp top control bar with 4 visible buttons/sliders
    img[12:48, 20:620] = (24, 38, 66)
    for bx in (32, 132, 232, 340, 460):
        img[18:42, bx : bx + 84] = (56, 189, 248)
        img[22:38, bx + 6 : bx + 78] = (15, 25, 45)
    # Rich multi-object colorful interactive geometry in main canvas
    for i in range(18):
        y0 = 70 + ((i * 29 + shift * 7) % 250)
        x0 = 40 + ((i * 53 + shift * 11) % 520)
        col = tuple(int(c) for c in rng.integers(80, 250, size=3))
        img[y0 : y0 + 26, x0 : x0 + 38] = col
        img[y0 + 4 : y0 + 22, x0 + 4 : x0 + 34] = (20, 30, 50)
    # Crisp grid lines
    for gx in range(60, 600, 60):
        img[65:365, gx : gx + 2] = (45, 110, 150)
    return img


def _make_sparse_bg_img() -> np.ndarray:
    img = np.full((400, 640, 3), (14, 42, 130), dtype=np.uint8)
    img[180:210, 290:350] = (200, 220, 255)
    return img


def _make_radial_orb_img() -> np.ndarray:
    yy, xx = np.mgrid[0:400, 0:640].astype(np.float32)
    r = np.sqrt(((yy - 200.0) / 140.0) ** 2 + ((xx - 320.0) / 180.0) ** 2)
    glow = np.clip(1.0 - r, 0.0, 1.0) ** 2
    img = np.zeros((400, 640, 3), dtype=np.uint8)
    img[:, :, 0] = np.clip(glow * 180.0 + 10.0, 0, 255).astype(np.uint8)
    img[:, :, 1] = np.clip(glow * 90.0 + 12.0, 0, 255).astype(np.uint8)
    img[:, :, 2] = np.clip(glow * 240.0 + 22.0, 0, 255).astype(np.uint8)
    return img


def _make_clipped_bottom_img() -> np.ndarray:
    img = np.full((400, 640, 3), (12, 16, 28), dtype=np.uint8)
    # No top/side controls; control bar crashes into final 10px at bottom edge
    for bx in range(20, 600, 70):
        img[386:400, bx : bx + 52] = (240, 200, 90)
    return img


def _mock_dinov2_encoder(imgs) -> np.ndarray:
    """Deterministic lightweight visual encoder for contract tests (maps RGB spatial stats into 64-D vector)."""
    vecs = []
    for im in imgs:
        arr = PUE._image_to_rgb_uint8(im).astype(np.float32) / 255.0
        sm = PUE._resize_nn(arr, 16, 16)
        # Compact deterministic 64-D embedding combining grid luminance, color variance, and edges
        gray = 0.299 * sm[:, :, 0] + 0.587 * sm[:, :, 1] + 0.114 * sm[:, :, 2]
        gx = np.abs(np.diff(gray, axis=1)).mean(axis=1)  # 16
        gy = np.abs(np.diff(gray, axis=0)).mean(axis=0)  # 16
        col_m = sm.reshape(4, 4, 4, 4, 3).mean(axis=(1, 3)).reshape(-1)[:16]
        col_s = sm.reshape(4, 4, 4, 4, 3).std(axis=(1, 3)).reshape(-1)[:16]
        v = np.concatenate([gx, gy, col_m, col_s]).astype(np.float32)
        vecs.append(v)
    return np.stack(vecs, axis=0)


def test_procrustes_orthogonality_and_save_load_roundtrip(tmp_path: Path) -> None:
    rng = np.random.default_rng(42)
    X_pos = rng.normal(0.8, 0.2, size=(12, 64)).astype(np.float32)
    X_neg = rng.normal(-0.8, 0.2, size=(12, 64)).astype(np.float32)
    X = np.vstack([X_pos, X_neg])
    Y_pos = np.tile(np.eye(64, dtype=np.float32)[0], (12, 1))
    Y_neg = np.tile(np.eye(64, dtype=np.float32)[1], (12, 1))
    Y = np.vstack([Y_pos, Y_neg])
    labels = [1] * 12 + [0] * 12

    bundle = PUE.fit_platonic_unity_eye_rotation(X, Y, train_labels=labels)
    assert bundle["orthogonality_frobenius_error"] < 1e-4
    assert bundle["train_pos_count"] == 12
    assert bundle["train_neg_count"] == 12

    npz_p = PUE.save_platonic_unity_eye_artifact(bundle, tmp_path / "eye_q.npz")
    loaded = PUE.load_platonic_unity_eye_artifact(npz_p)
    assert loaded["orthogonality_frobenius_error"] < 1e-4
    assert np.allclose(loaded["Q"], bundle["Q"], atol=1e-5)


def test_fractal_depth_controller_zooms_deep_on_defects_and_enforces_horizon() -> None:
    train_imgs = [_make_luxury_studio_img(i) for i in range(1, 9)] + [
        _make_sparse_bg_img(), _make_radial_orb_img(), _make_clipped_bottom_img(), _make_sparse_bg_img(),
        _make_radial_orb_img(), _make_clipped_bottom_img(), _make_sparse_bg_img(), _make_radial_orb_img(),
    ]
    train_labels = [1] * 8 + [0] * 8
    X = _mock_dinov2_encoder(train_imgs)
    rng = np.random.default_rng(7)
    base_pos = rng.normal(0, 1, size=(64,)).astype(np.float32)
    base_neg = -base_pos
    Y = np.stack([base_pos if y == 1 else base_neg for y in train_labels], axis=0)
    bundle = PUE.fit_platonic_unity_eye_rotation(X, Y, train_labels=train_labels)

    with pytest.raises(ValueError):
        PUE.FractalPlatonicUnityEye(bundle, _mock_dinov2_encoder, max_depth=5)

    eye = PUE.FractalPlatonicUnityEye(bundle, _mock_dinov2_encoder, max_depth=4)

    # Luxury animated studio vs static / sparse / orb / clipped defects
    lux0 = _make_luxury_studio_img(99, shift=0)
    lux1 = _make_luxury_studio_img(99, shift=2)
    r_lux = eye.inspect_screenshot(lux0, post_rgb_img=lux1)
    r_sparse = eye.inspect_screenshot(_make_sparse_bg_img(), post_rgb_img=_make_sparse_bg_img())
    r_orb = eye.inspect_screenshot(_make_radial_orb_img(), post_rgb_img=_make_radial_orb_img())
    r_clip = eye.inspect_screenshot(_make_clipped_bottom_img(), post_rgb_img=_make_clipped_bottom_img())

    assert r_lux["score_fractal_adaptive"] > r_sparse["score_fractal_adaptive"]
    assert r_lux["score_fractal_adaptive"] > r_orb["score_fractal_adaptive"]
    assert r_lux["score_fractal_adaptive"] > r_clip["score_fractal_adaptive"]

    assert r_sparse["fractal_trace"]["deep_zoom_triggered"] is True
    assert r_sparse["fractal_trace"]["max_depth_used"] <= 4
    assert "SPARSE_SOLID_BACKGROUND" in r_sparse["defect_flags"]
    assert "CLIPPED_OR_MISSING_CONTROLS" in r_clip["defect_flags"]
    assert "STATIC_DEAD_CANVAS" in r_orb["defect_flags"]


def test_gate_r6_strict_pass_and_fail_closed() -> None:
    # Passing held-out set where fractal strictly beats D1 single-scale
    rows_pass = [
        {"label_luxury_alive": 1, "score_single_scale_d1": 0.60, "score_fractal_adaptive": 0.85, "elapsed_ms": 24.0, "fractal_trace": {"deep_zoom_triggered": False}, "defect_flags": []},
        {"label_luxury_alive": 1, "score_single_scale_d1": 0.45, "score_fractal_adaptive": 0.80, "elapsed_ms": 25.0, "fractal_trace": {"deep_zoom_triggered": False}, "defect_flags": []},
        {"label_luxury_alive": 1, "score_single_scale_d1": 0.50, "score_fractal_adaptive": 0.78, "elapsed_ms": 26.0, "fractal_trace": {"deep_zoom_triggered": False}, "defect_flags": []},
        {"label_luxury_alive": 1, "score_single_scale_d1": 0.55, "score_fractal_adaptive": 0.76, "elapsed_ms": 22.0, "fractal_trace": {"deep_zoom_triggered": False}, "defect_flags": []},
        {"label_luxury_alive": 1, "score_single_scale_d1": 0.52, "score_fractal_adaptive": 0.74, "elapsed_ms": 28.0, "fractal_trace": {"deep_zoom_triggered": False}, "defect_flags": []},
    ] + [
        {"label_luxury_alive": 0, "score_single_scale_d1": 0.48 if i < 4 else 0.10, "score_fractal_adaptive": -0.20 - 0.02 * i, "elapsed_ms": 38.0, "fractal_trace": {"deep_zoom_triggered": True}, "defect_flags": ["STATIC_DEAD_CANVAS"]}
        for i in range(15)
    ]
    g_pass = PUE.evaluate_wave_r6_gate(rows_pass, exact_zero_weight_change_verified=True, n_perm=500)
    assert g_pass["passed"] is True
    assert g_pass["verdict"] == "VALIDATED"
    assert g_pass["auroc_fractal_adaptive"] > g_pass["auroc_single_scale_d1"]

    # Fail-closed if weights mutated
    g_fail = PUE.evaluate_wave_r6_gate(rows_pass, exact_zero_weight_change_verified=False, n_perm=100)
    assert g_fail["passed"] is False
    assert g_fail["verdict"] == "NOT_LICENSED"
