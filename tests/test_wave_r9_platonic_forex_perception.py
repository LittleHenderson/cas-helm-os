"""Deterministic unit & contract tests for Wave R9 (Platonic Forex Chart Perception)."""
from __future__ import annotations

import numpy as np
import pytest

import helm_platonic_forex_chart_perception as R9


def test_wave_r9_chronological_split_has_zero_lookahead():
    tr, te, audit = R9.generate_chronological_forex_microstructure_dataset(n_train=64, n_test=48, seed=20261217)
    assert len(tr) == 64 and len(te) == 48
    assert audit["strict_chronological_no_lookahead"] is True
    assert audit["zero_id_overlap"] is True
    assert audit["t_train_max_unix"] < audit["t_test_min_unix"]
    assert R9.ADVISORY_ONLY is True
    assert R9.LIVE_ORDER_EXECUTION_ENABLED is False
    assert len(tr[0]["candles"]) == 32
    assert len(tr[0]["bid_depth_8"]) == 8 and len(tr[0]["ask_depth_8"]) == 8


def test_wave_r9_pil_chart_rendering_when_pillow_available():
    pytest.importorskip("PIL")
    tr, _, _ = R9.generate_chronological_forex_microstructure_dataset(n_train=32, n_test=32, seed=20261217)
    img = R9.render_forex_microstructure_chart(tr[0], size=224)
    assert img.size == (224, 224)
    arr = np.asarray(img)
    assert arr.shape == (224, 224, 3)
    assert int(arr.std()) > 5


def test_wave_r9_orthogonal_rotation_and_gate_honesty():
    rng = np.random.default_rng(42)
    n_tr, n_te = 80, 64
    y_tr = np.array([i % 4 for i in range(n_tr)], dtype=np.int64)
    y_te = np.array([i % 4 for i in range(n_te)], dtype=np.int64)

    cls_v = rng.normal(0.0, 1.0, size=(4, 768)).astype(np.float32)
    cls_c = rng.normal(0.0, 1.0, size=(4, 56)).astype(np.float32)
    X_tr = cls_v[y_tr] + rng.normal(0.0, 0.25, size=(n_tr, 768)).astype(np.float32)
    Y_tr = cls_c[y_tr] + rng.normal(0.0, 0.20, size=(n_tr, 56)).astype(np.float32)
    X_te = cls_v[y_te] + rng.normal(0.0, 0.25, size=(n_te, 768)).astype(np.float32)

    pack = R9.fit_platonic_forex_rotation_and_prototypes(X_tr, Y_tr, y_tr)
    assert pack["orthogonality_err_frob"] < 1e-5
    v_probs, z_te = R9.predict_from_rotated_space(X_te, pack)
    assert v_probs.shape == (n_te, 4)
    assert z_te.shape == (n_te, 56)

    t_probs_weak = rng.uniform(0.2, 0.3, size=(n_te, 4)).astype(np.float32)
    t_probs_weak /= t_probs_weak.sum(axis=1, keepdims=True)
    g_pass = R9.evaluate_wave_r9_gate(
        y_te, v_probs, t_probs_weak,
        exact_zero_weight_change_verified=True,
        orthogonality_err_frob=pack["orthogonality_err_frob"],
        strict_chronological_no_lookahead=True,
        forex_valve_nonregression_verified=True,
        n_perm=200,
    )
    assert g_pass["passed"] is True
    assert g_pass["verdict"] == "VALIDATED"

    g_fail = R9.evaluate_wave_r9_gate(
        y_te, v_probs, t_probs_weak,
        exact_zero_weight_change_verified=False,
        orthogonality_err_frob=pack["orthogonality_err_frob"],
        strict_chronological_no_lookahead=True,
        forex_valve_nonregression_verified=True,
        n_perm=100,
    )
    assert g_fail["passed"] is False
    assert R9.verify_forex_meta_valve_nonregression_contract()["nonregression_verified"] is True
