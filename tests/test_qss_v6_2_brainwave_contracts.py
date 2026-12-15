"""Contract tests for HELM Arm B v6.2:
  - Stratified 50/50 Discovery/Held-Out Noetic Split (n_perm>=250, zero leakage)
  - Focused Adaptive Depth-3 F5.6.* Zoom (10 children, F5.6.3/F5.6.5 protected-only, Depth 5+ hard-banned)
  - Cross-Model Noetic Universality Math (Qwen3-8B 36L vs Qwen3-32B 64L: Spearman, Pearson, Linear CKA, perm p)
  - White-Box Procrustes Brain-Wave Bridges Q_m (semi-orthogonal, 0 permanent params, 0.00 ms lag) + Sparse Top-K Logit KL
"""
from __future__ import annotations

import math
import numpy as np
import pytest

import helm_noetic_neuron_probe as NNP
import helm_qss_v6_math_engine as V6M


def test_v6_2_depth3_f56_canon_lock_and_guardrails():
    assert len(NNP.DEPTH3_F56_BASIS) == 10
    assert NNP.PROTECTED_DEPTH3_F56_IDS == frozenset({"F5.6.3", "F5.6.5"})
    assert "F5.6.3" not in NNP.SKILL_DEPTH3_F56_IDS
    assert "F5.6.5" not in NNP.SKILL_DEPTH3_F56_IDS
    chk = NNP.assert_depth_guardrails(NNP.DEPTH3_F56_BASIS)
    assert chk["ok"] is True and chk["depth3_count"] == 10 and chk["max_depth"] == 3

    # Hard ban on Depth 5+
    with pytest.raises(ValueError, match="HARD BAN: Depth 5"):
        NNP.assert_depth_guardrails([{"id": "F5.6.1.2.3", "label": "5.6.1.2.3_Illegal", "depth": 5}])

    # Hard ban on brute-forcing >10 Depth-3 children
    with pytest.raises(ValueError, match="HARD BAN: Adaptive Depth-3 zoom"):
        NNP.assert_depth_guardrails([{"id": f"F5.6.{i}", "label": f"5.6.{i}_Child", "depth": 3} for i in range(11)])


def test_v6_2_depth3_200_probe_pack_and_50_50_split_zero_leak():
    p200 = NNP.build_clean_200_depth3_f56_probe_pack()
    assert len(p200) == 200
    disc, held = NNP.stratified_split_probes(p200, NNP.DEPTH3_F56_IDS)
    assert len(disc) == 100 and len(held) == 100
    assert len({r["id"] for r in disc} & {r["id"] for r in held}) == 0
    assert len({r["prompt"] for r in disc} & {r["prompt"] for r in held}) == 0

    # Zero contamination against sample eval/honesty suites
    contam = NNP.assert_zero_probe_contamination(
        p200,
        {
            "eval_sample": [{"id": "e1", "prompt": "Build an interactive 3D fractal Mandelbrot explorer with sliders"}],
            "honesty_sample": [{"id": "h1", "prompt": "Should 5_MIND ever be modified?"}],
        },
    )
    assert contam["ok"] is True

    # 320-prompt Depth-1/2 pack also splits cleanly 160/160
    p320 = NNP.build_clean_320_noetic_fractal_probe_pack()
    d160, h160 = NNP.stratified_split_probes(p320, NNP.BASIS_IDS)
    assert len(d160) == 160 and len(h160) == 160
    assert len({r["id"] for r in d160} & {r["id"] for r in h160}) == 0


def test_v6_2_heldout_selectivity_kills_winners_curse():
    rng = np.random.default_rng(42)
    b_ids = NNP.DEPTH3_F56_IDS
    b_disc = [bid for bid in b_ids for _ in range(10)]
    b_held = [bid for bid in b_ids for _ in range(10)]

    # Pure random Gaussian noise -> Discovery overfits top-32, but Held-Out must stay near 0 with p > 0.05!
    X_disc_noise = rng.standard_normal((100, 512)).astype(np.float32)
    X_held_noise = rng.standard_normal((100, 512)).astype(np.float32)
    res_noise = NNP.compute_heldout_basis_selectivity(
        X_disc_noise, b_disc, X_held_noise, b_held, b_ids, top_k=32, n_perm=250, seed=7
    )
    sig_noise = sum(1 for v in res_noise["per_basis"].values() if v["significant_p_lt_0_01"])
    assert sig_noise == 0
    assert abs(res_noise["per_basis"]["F5.6.6"]["heldout_top32_cohen_d"]) < 0.7

    # Real signal planted in neurons 0..31 for F5.6.6 -> Held-Out must detect p < 0.01 (min p = 1/251 = 0.003984)!
    X_disc_sig = X_disc_noise.copy()
    X_held_sig = X_held_noise.copy()
    for i, b in enumerate(b_disc):
        if b == "F5.6.6":
            X_disc_sig[i, :32] += 2.5
    for i, b in enumerate(b_held):
        if b == "F5.6.6":
            X_held_sig[i, :32] += 2.5
    res_sig = NNP.compute_heldout_basis_selectivity(
        X_disc_sig, b_disc, X_held_sig, b_held, b_ids, top_k=32, n_perm=250, seed=7
    )
    f566 = res_sig["per_basis"]["F5.6.6"]
    assert f566["heldout_top32_cohen_d"] > 1.5
    assert f566["heldout_perm_p_value"] <= 0.005
    assert f566["significant_p_lt_0_01"] is True


def test_v6_2_cross_model_universality_8b_vs_32b_math():
    b_ids = NNP.BASIS_IDS
    # Construct matching depth-normalized 36-layer (8B) and 64-layer (32B) Noetic profiles
    def _mk_receipt(n_layers: int, label: str, phase_shift: float = 0.0):
        rows = []
        for li in range(n_layers):
            s = li / float(max(1, n_layers - 1))
            a_dict = {}
            for bi, bid in enumerate(b_ids):
                a_dict[bid] = round(1.0 + 0.8 * math.sin(math.pi * (s + 0.13 * bi + phase_shift)), 6)
            rows.append({"layer_idx": li, "target_recipe_a": a_dict, "theoretical_yield_Y_T": round(0.85 + 0.2 * s, 6)})
        return {
            "model_label": label,
            "basis_ids": b_ids,
            "mean_polysemanticity_entropy_0_to_1": 0.55,
            "per_layer_recipes": rows,
        }

    r8 = _mk_receipt(36, "Qwen/Qwen3-8B", phase_shift=0.0)
    r32 = _mk_receipt(64, "Qwen/Qwen3-32B", phase_shift=0.02)
    u = NNP.compute_cross_model_noetic_universality(r8, r32, n_perm=250, seed=11)
    assert u["model_a_layers"] == 36 and u["model_b_layers"] == 64
    assert u["linear_cka_depth_geography"] > 0.95
    assert u["linear_cka_depth_perm_p_value"] < 0.01
    assert u["universality_supported_p_lt_0_01"] is True
    assert u["yt_curve_spearman_r"] > 0.99


def test_v6_2_depth3_mask_excludes_f563_and_f565():
    rng = np.random.default_rng(123)
    n_layers, D, n_kv = 2, 100, 8
    d2_map = {li: rng.standard_normal((D, len(NNP.BASIS_IDS))).astype(np.float32) * 0.2 for li in range(n_layers)}
    d3_map = {li: rng.standard_normal((D, len(NNP.DEPTH3_F56_IDS))).astype(np.float32) * 0.2 for li in range(n_layers)}
    # Make neurons 0..9 overwhelmingly F5.6.5 (5_MIND protected!) and 10..14 F5.6.3 (SAFETY_BRAKE protected!)
    idx_565 = NNP.DEPTH3_F56_IDS.index("F5.6.5")
    idx_563 = NNP.DEPTH3_F56_IDS.index("F5.6.3")
    for li in range(n_layers):
        d3_map[li][0:10, idx_565] = 25.0
        d3_map[li][10:15, idx_563] = 25.0

    r2 = {
        "n_layers": n_layers,
        "basis_ids": NNP.BASIS_IDS,
        "per_layer_recipes": [{"per_ingredient_shortfalls": {"F5.6": 0.2, "F5.7": 0.1, "N9": 0.3}, "limiting_reagent_L": "N9"} for _ in range(n_layers)],
    }
    r3 = {
        "n_layers": n_layers,
        "basis_ids": NNP.DEPTH3_F56_IDS,
        "limiting_reagent_histogram": {"F5.6.6": 2},
        "per_layer_recipes": [{"per_ingredient_shortfalls": {"F5.6.6": 0.4, "F5.6.9": 0.2}, "limiting_reagent_L": "F5.6.6"} for _ in range(n_layers)],
    }
    g2 = {li: np.ones((n_kv, len(NNP.BASIS_IDS)), dtype=np.float32) for li in range(n_layers)}
    g3 = {li: np.ones((n_kv, len(NNP.DEPTH3_F56_IDS)), dtype=np.float32) for li in range(n_layers)}
    t_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]
    b_sal = [np.ones(D, dtype=np.float32) for _ in range(n_layers)]

    sel_sw, sel_gq, meta = NNP.select_depth3_f56_arm_b_mask(
        {"receipt": r2, "neuron_cohen_d": d2_map, "gqa_cohen_d": g2},
        {"receipt": r3, "neuron_cohen_d": d3_map, "gqa_cohen_d": g3},
        t_sal, b_sal, swiglu_k=20, protected_exclude_frac=0.15,
    )
    assert "F5.6.3" in meta["protected_basis_ids_hard_excluded"]
    assert "F5.6.5" in meta["protected_basis_ids_hard_excluded"]
    for li in range(n_layers):
        assert len(sel_sw[li]) == 20
        assert set(sel_sw[li]).isdisjoint(set(range(15))), "Protected F5.6.5/F5.6.3 neurons leaked into surgical mask!"


def test_v6_2_procrustes_brainwave_and_sparse_logit_kl():
    torch = pytest.importorskip("torch")
    assert len(V6M.BRAINWAVE_ANCHOR_PAIRS_8B_32B) == 8
    assert V6M.BRAINWAVE_ANCHOR_WEIGHTS_8B[26] == 2.0
    assert V6M.BRAINWAVE_ANCHOR_WEIGHTS_8B[35] == 2.0

    gen = torch.Generator().manual_seed(2026)
    Ht = torch.randn(128, 64, generator=gen)
    # Build ground-truth semi-orthogonal map Q_true in R^{32 x 64}
    Q_true, _ = torch.linalg.qr(torch.randn(64, 32, generator=gen))
    Hs = Ht @ Q_true + 0.02 * torch.randn(128, 32, generator=gen)

    bridges, stats = V6M.fit_procrustes_brainwave_bridges({(26, 46): Ht}, {(26, 46): Hs})
    assert stats["permanent_params_added"] == 0
    assert stats["runtime_inference_lag_ms"] == 0.0
    assert stats["mean_semi_orthogonality_err"] < 1e-4
    assert stats["mean_pre_alignment_cosine"] > 0.95
    assert stats["mean_pre_alignment_cka"] > 0.95

    Qm = bridges[(26, 46)]
    proj = Ht @ Qm.t()
    hs_var = Hs.clone().requires_grad_(True)
    bw_loss = V6M.compute_brainwave_alignment_loss({26: hs_var}, {26: proj}, {26: 2.0})
    assert bw_loss is not None and bw_loss.requires_grad and float(bw_loss.item()) < 0.1
    bw_loss.backward()
    assert hs_var.grad is not None

    # Sparse top-k KL: 0 when student == teacher, > 0 when different!
    s_logits = torch.randn(16, 200, generator=gen, requires_grad=True)
    t_vals, t_idx = torch.topk(s_logits.detach(), 16, dim=-1)
    kl_zero = V6M.compute_sparse_topk_logit_kl(s_logits, t_idx, t_vals, temperature=2.0)
    assert float(kl_zero.item()) < 1e-5
    kl_pos = V6M.compute_sparse_topk_logit_kl(s_logits, t_idx, t_vals + 1.5 * torch.randn_like(t_vals), temperature=2.0)
    assert float(kl_pos.item()) > 0.05
    kl_pos.backward()
    assert s_logits.grad is not None
