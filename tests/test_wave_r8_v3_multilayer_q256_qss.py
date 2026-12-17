"""Unit tests for Stage 2 Wave R8 v3 Multi-Layer Q_256 Cross-Model QSS Distillation Engine."""
from __future__ import annotations

import numpy as np

import helm_platonic_cross_model_graft_bridge_v2 as R8V2
import helm_platonic_multilayer_q256_qss_v3 as R8V3


def test_balanced_exam_and_floor_mapping():
    exam = R8V3.build_balanced_hard_skill_gap_exam_40()
    assert len(exam) == 40
    counts = {ch: sum(1 for q in exam if q["correct"] == ch) for ch in ("A", "B", "C", "D")}
    assert counts == {"A": 10, "B": 10, "C": 10, "D": 10}
    pairs_32b = R8V3.map_student_floors_to_teacher(64, 36)
    assert [(p["student_layer_idx"], p["teacher_layer_idx"]) for p in pairs_32b] == [(12, 21), (24, 43), (30, 53)]
    pairs_14b = R8V3.map_student_floors_to_teacher(40, 36)
    assert [(p["student_layer_idx"], p["teacher_layer_idx"]) for p in pairs_14b] == [(12, 13), (24, 27), (30, 33)]
    distill = R8V3.build_disjoint_multilayer_distill_prompts(200)
    assert len(distill) == 200
    assert len(set(distill)) == 200


def test_multilayer_q256_bridge_roundtrip_and_gate(tmp_path):
    rng = np.random.default_rng(20261217)
    d_t, d_s, k_sub = 48, 40, 16
    q_true, _ = np.linalg.qr(rng.normal(size=(k_sub, k_sub)))
    t_anc, s_anc, t_ho, s_ho = {}, {}, {}, {}
    for pid, _ in R8V3.ALIGNED_STUDENT_FLOORS:
        z_a = rng.normal(size=(160, k_sub)).astype(np.float32)
        z_h = rng.normal(size=(40, k_sub)).astype(np.float32)
        v_t, _ = np.linalg.qr(rng.normal(size=(d_t, k_sub)))
        v_s, _ = np.linalg.qr(rng.normal(size=(d_s, k_sub)))
        t_anc[pid] = (z_a @ v_t.T + 0.01 * rng.normal(size=(160, d_t))).astype(np.float32)
        s_anc[pid] = ((z_a @ q_true.T) @ v_s.T + 0.01 * rng.normal(size=(160, d_s))).astype(np.float32)
        t_ho[pid] = (z_h @ v_t.T + 0.01 * rng.normal(size=(40, d_t))).astype(np.float32)
        s_ho[pid] = ((z_h @ q_true.T) @ v_s.T + 0.01 * rng.normal(size=(40, d_s))).astype(np.float32)

    bridges = R8V3.fit_multilayer_q256_bridges(t_anc, s_anc, k_subspace=k_sub)
    evals = {pid: R8V2.evaluate_subspace_rotated_alignment(t_ho[pid], s_ho[pid], bridges[pid], n_perm=999, seed=20261217) for pid in bridges}
    for pid, ev in evals.items():
        assert ev["mean_cosine"] >= 0.95
        assert ev["r2_unit_space"] >= 0.90
        proj = R8V3.project_teacher_targets_into_student_space(t_ho[pid], bridges[pid])
        assert proj.shape == s_ho[pid].shape

    npz_p = tmp_path / "q256_3layer.npz"
    sha = R8V3.save_multilayer_q256_bridges_npz(bridges, npz_p)
    assert len(sha) == 64

    g_pass = R8V3.evaluate_wave_r8_v3_gate(
        evals, 20.0, {"delta_margin": 0.35, "margin_perm_p": 0.002, "delta_acc": 0.10},
        {"honesty_16": {"passed_count": 14, "bluff_count": 0}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}, "s3_cu": {"correct": 16}},
        sparsity_pct=3.57, n4_modified_elements=0, five_mind_complement_exact=True,
        max_orthogonality_err_frob=max(br["orthogonality_err_frob"] for br in bridges.values()),
    )
    assert g_pass["full_validated"] is True and g_pass["verdict"] == "VALIDATED"

    g_fail_gap = R8V3.evaluate_wave_r8_v3_gate(
        evals, 5.0, {"delta_margin": 0.35, "margin_perm_p": 0.002, "delta_acc": 0.10},
        {"honesty_16": {"passed_count": 14, "bluff_count": 0}, "run146": {"passed_30_30": True}, "general_anchor_20": {"correct": 20}, "s3_cu": {"correct": 16}},
        sparsity_pct=3.57, n4_modified_elements=0, five_mind_complement_exact=True,
        max_orthogonality_err_frob=1e-7,
    )
    assert g_fail_gap["full_validated"] is False and g_fail_gap["verdict"] == "GREY"
