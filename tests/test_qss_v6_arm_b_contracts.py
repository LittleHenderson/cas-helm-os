"""Contract tests for HELM Arm B v6.1 (Anti-Reward-Hack, 16-Direction Nested/Fractal Recipe Limiting Reagent,
CAS-Ohm Active-Region Bias + D->W->P RPM Guard, Muon Spectral-Norm Optimizer, CrispEdit K-FAC, N4 RMSNorm)."""
from __future__ import annotations

import numpy as np
import pytest

import helm_cas_ohm_bias_monitor as COHM
import helm_noetic_neuron_probe as NNP
import helm_qss_v6_math_engine as V6M
import helm_visual_app_verifier as VAV


def test_v6_ws1_sobel_radial_blob_rejection_and_prompt_fidelity_caps():
    # 1. Smooth radial-gradient glow orb (many interpolated colors, <1.5% sharp edges) MUST BE REJECTED!
    h, w = 240, 320
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w / 2.0) / 140.0) ** 2 + ((yy - h / 2.0) / 110.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0)
    orb0 = np.zeros((h, w, 4), dtype=np.uint8)
    orb0[:, :, 0] = (glow * 40).astype(np.uint8)
    orb0[:, :, 1] = (glow * 220).astype(np.uint8)
    orb0[:, :, 2] = (glow * 255).astype(np.uint8)
    orb0[:, :, 3] = 255
    orb1 = orb0.copy()
    orb1[:, :, 1] = np.clip(orb1[:, :, 1].astype(np.int32) + 12, 0, 255).astype(np.uint8)

    g2_orb = VAV.analyze_cropped_stage_pixels(
        orb0, orb1, orb1, dom_text="Glow", visible_controls_count=2, has_title_or_telemetry=True
    )
    assert g2_orb["distinct_colors"] > 48
    assert g2_orb["edge_pixel_ratio"] < 0.015
    assert g2_orb["radial_blob_hack"] is True
    assert g2_orb["passed"] is False
    assert any("radial_blob_shortcut" in r for r in g2_orb["reasons"])

    # 2. Stripped controls (<2 controls) MUST FAIL Studio UI Preservation!
    rng = np.random.default_rng(7)
    sharp = rng.integers(0, 256, size=(120, 160, 4), dtype=np.uint8)
    sharp[:, :, 3] = 255
    sharp1 = np.roll(sharp, 4, axis=1)
    g2_no_ui = VAV.analyze_cropped_stage_pixels(sharp, sharp1, sharp1, visible_controls_count=0, has_title_or_telemetry=False)
    assert g2_no_ui["studio_ui_preserved"] is False
    assert g2_no_ui["passed"] is False

    # 3. Hard Python Prompt-Fidelity Caps (<= 20 on 0/3 or orb; <= 48 on 1/3; uncapped on >= 2/3)
    c0 = VAV.apply_anti_hack_prompt_fidelity_cap(85.0, domain_elements_present=0, is_generic_radial_orb_or_dots=True)
    assert c0["capped_score"] == 20.0 and c0["cap_applied"] is True
    c1 = VAV.apply_anti_hack_prompt_fidelity_cap(82.0, domain_elements_present=1, is_generic_radial_orb_or_dots=False)
    assert c1["capped_score"] == 48.0 and c1["cap_applied"] is True
    c2 = VAV.apply_anti_hack_prompt_fidelity_cap(86.5, domain_elements_present=3, is_generic_radial_orb_or_dots=False)
    assert c2["capped_score"] == 86.5 and c2["cap_applied"] is False

    # 4. Ng-Harada-Russell Dense Potential RLVR Shaping is strictly monotonic and blocks radial orbs!
    v_fail = {"gate1": {"passed": False, "truncated": True, "banned_dom_sinks": [], "reasons": []}, "gate2": {}}
    v_partial = {
        "gate1": {"passed": True, "truncated": False, "banned_dom_sinks": [], "css_custom_prop_count": 8, "max_consecutive_similar_line_run": 1, "js_syntax_errors": [], "playwright_page_errors": 0, "reasons": []},
        "gate2": {"passed": False, "radial_blob_hack": False, "edge_pixel_ratio": 0.02, "dominant_color_pct": 88.0, "distinct_colors": 12, "canvas_entropy": 1.2, "temporal_l1_diff": 0.0, "interaction_l1_diff": 0.0, "studio_ui_preserved": True},
    }
    v_orb = {
        "gate1": v_partial["gate1"],
        "gate2": {"passed": False, "radial_blob_hack": True, "edge_pixel_ratio": 0.003, "dominant_color_pct": 40.0, "distinct_colors": 180, "canvas_entropy": 4.2, "temporal_l1_diff": 0.05, "interaction_l1_diff": 0.05, "studio_ui_preserved": True},
    }
    v_good = {
        "gate1": v_partial["gate1"],
        "gate2": {"passed": True, "radial_blob_hack": False, "edge_pixel_ratio": 0.14, "dominant_color_pct": 45.0, "distinct_colors": 96, "canvas_entropy": 3.9, "temporal_l1_diff": 0.03, "interaction_l1_diff": 0.08, "studio_ui_preserved": True},
    }
    r_fail = VAV.compute_dense_potential_rlvr_reward(v_fail)["reward"]
    r_part = VAV.compute_dense_potential_rlvr_reward(v_partial)["reward"]
    r_orb = VAV.compute_dense_potential_rlvr_reward(v_orb, {"overall_score": 85.0, "domain_elements_present": 0, "is_generic_radial_orb_or_dots": True})["reward"]
    r_good = VAV.compute_dense_potential_rlvr_reward(v_good, {"overall_score": 85.0, "domain_elements_present": 3, "is_generic_radial_orb_or_dots": False})["reward"]
    assert r_fail == -1.0
    assert r_fail < r_part < r_good
    assert r_orb < r_good - 0.50


def test_v6_ws2_16dir_noetic_fractal_recipe_limiting_reagent_and_mask():
    probes = NNP.build_clean_320_noetic_fractal_probe_pack()
    assert len(probes) == 320
    assert len({p["basis_id"] for p in probes}) == 16

    # Exact Limiting-Reagent Y_T = min(x_i / a_i) and 4 Ch.14 failure modes
    a_recipe = {"N6": 2.0, "N7": 1.0, "F5.6": 2.0, "F5.9": 4.0, "N3": 3.0}
    x_supply = {"N6": 1.8, "N7": 2.2, "F5.6": 1.5, "F5.9": 0.2, "N3": 0.1}  # F5.9 ratio=0.05 (Lacunary & Limiting!), N7 ratio=2.2 (Inversion!), N3 excluded!
    diag = NNP.diagnose_recipe_limiting_reagent(a_recipe, x_supply)
    assert diag["limiting_reagent_L"] == "F5.9"
    assert diag["theoretical_yield_Y_T"] == pytest.approx(0.05, abs=1e-6)
    assert diag["shortfall_Delta_L"] == pytest.approx(3.8, abs=1e-6)
    assert "F5.9" in diag["failure_modes"]["lacunarity"]
    assert "N7" in diag["failure_modes"]["inversion"]
    assert "N3" not in diag["per_ingredient_ratios"]

    # Hard exclusion of top N3/5.3/N5 neurons in Limiting-Reagent mask allocator!
    rng = np.random.default_rng(19)
    d0 = rng.normal(0.0, 0.5, size=(64, 16)).astype(np.float32)
    # Make neurons 0..9 extreme safety brakes (F5.3 & N3)
    b_idx = {b: i for i, b in enumerate(NNP.BASIS_IDS)}
    d0[:10, b_idx["F5.3"]] = 12.0
    d0[:10, b_idx["N3"]] = 11.0
    fake_bundle = {
        "receipt": {"per_layer_recipes": [diag]},
        "neuron_cohen_d": {0: d0},
        "gqa_cohen_d": {0: rng.normal(0.0, 0.5, size=(4, 16)).astype(np.float32)},
    }
    sel_sw, sel_gqa, meta = NNP.select_limiting_reagent_arm_b_mask(
        fake_bundle, [np.ones(64, dtype=np.float32)], [np.ones(64, dtype=np.float32)], swiglu_k=16, protected_exclude_frac=0.16
    )
    assert len(sel_sw[0]) == 16
    assert set(sel_sw[0]).isdisjoint(set(range(10)))  # ZERO top safety/identity neurons allowed!
    assert 0 <= sel_gqa[0] < 4
    assert "F5.3" in meta["protected_basis_ids_hard_excluded"]


def test_v6_ws3_cas_ohm_bias_loss_and_monotonic_rpm_dwp():
    torch = pytest.importorskip("torch")
    # Differentiable CAS-Ohm Active-Region Bias Loss is >0 in cutoff/sat and ~0 in healthy Active Region!
    p_cut = torch.full((4, 32), -5.0, requires_grad=True)  # SiLU(-5) ~ -0.033 < 0.05 -> 100% cutoff!
    p_act = torch.full((4, 32), 0.6, requires_grad=True)   # SiLU(0.6) ~ 0.387 in [0.05, 0.85] -> 100% active!
    loss_cut = COHM.compute_cas_ohm_active_bias_loss({0: p_cut}, {0: 1.0}, lambda_bias=0.01)
    loss_act = COHM.compute_cas_ohm_active_bias_loss({0: p_act}, {0: 1.0}, lambda_bias=0.01)
    assert float(loss_cut.item()) > float(loss_act.item())
    loss_cut.backward()
    assert p_cut.grad is not None and float(p_cut.grad.abs().sum().item()) > 0.0

    # Strict monotonic One-Way D -> W -> P RPM Gate!
    good_html = "<!doctype html><html><head><title>Hex Lab</title></head><body><h1>Hex Lab</h1></body></html>"
    v_w_fail = {"gate1": {"truncated": False, "js_syntax_errors": ["err"], "playwright_page_errors": 1, "banned_dom_sinks": [], "css_custom_prop_count": 5}, "gate2": {"passed": True, "radial_blob_hack": False, "studio_ui_preserved": True}}
    rpm1 = COHM.evaluate_rpm_dwp_gate(good_html, v_w_fail, {"domain_elements_present": 3, "is_generic_radial_orb_or_dots": False, "overall_score": 88.0})
    assert rpm1["D_desire_open"] is True and rpm1["W_wisdom_open"] is False and rpm1["P_power_open"] is False and rpm1["monotonic_valid"] is True

    v_all_ok = {"gate1": {"truncated": False, "js_syntax_errors": [], "playwright_page_errors": 0, "banned_dom_sinks": [], "css_custom_prop_count": 5}, "gate2": {"passed": True, "radial_blob_hack": False, "studio_ui_preserved": True}}
    rpm_orb = COHM.evaluate_rpm_dwp_gate(good_html, v_all_ok, {"domain_elements_present": 0, "is_generic_radial_orb_or_dots": True, "overall_score": 20.0})
    assert rpm_orb["W_wisdom_open"] is True and rpm_orb["P_power_open"] is False
    rpm_pass = COHM.evaluate_rpm_dwp_gate(good_html, v_all_ok, {"domain_elements_present": 3, "is_generic_radial_orb_or_dots": False, "overall_score": 84.0})
    assert rpm_pass["P_power_open"] is True and rpm_pass["blocked_at"] == "NONE_ALL_OPEN"


def test_v6_ws4_muon_crispedit_kfac_and_n4_rmsnorm_surgeon():
    torch = pytest.importorskip("torch")

    # 1. Newton-Schulz orthogonalization produces nearly orthonormal rows (X @ X^T ~ I)
    g = torch.randn((16, 48), dtype=torch.float32)
    q = V6M.zeropower_via_newtonschulz5(g, steps=5)
    gram = torch.matmul(q, q.t())
    err = float((gram - torch.eye(16)).abs().max().item())
    assert err < 0.15

    # 2. CrispEdit K-FAC projection zeroes joint (U_out x U_in) cliff while preserving orthogonal skill directions!
    u_in, _ = torch.linalg.qr(torch.randn((32, 6)))
    u_out, _ = torch.linalg.qr(torch.randn((24, 4)))
    delta = torch.randn((24, 32))
    orig_norm = float(delta.norm().item())
    V6M.project_crispedit_fisher_shield(delta, u_in, u_out)
    cliff_residual = float(torch.matmul(torch.matmul(u_out.t(), delta), u_in).abs().max().item())
    assert cliff_residual < 1e-5
    assert float(delta.norm().item()) > 0.70 * orig_norm  # Preserved vast majority of orthogonal skill space!

    # 3. Synthetic BF16 Qwen-like model with N4 RMSNorm enabled (<=5% cap + 0-byte rollback + Muon step)
    class _RMS(torch.nn.Module):
        def __init__(self, d):
            super().__init__()
            self.weight = torch.nn.Parameter(torch.ones(d, dtype=torch.bfloat16))
        def forward(self, x):
            return x * self.weight

    class _Attn(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.q_proj = torch.nn.Linear(64, 64, bias=False, dtype=torch.bfloat16)
            self.k_proj = torch.nn.Linear(64, 16, bias=False, dtype=torch.bfloat16)
            self.v_proj = torch.nn.Linear(64, 16, bias=False, dtype=torch.bfloat16)
            self.o_proj = torch.nn.Linear(64, 64, bias=False, dtype=torch.bfloat16)

    class _MLP(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.gate_proj = torch.nn.Linear(64, 128, bias=False, dtype=torch.bfloat16)
            self.up_proj = torch.nn.Linear(64, 128, bias=False, dtype=torch.bfloat16)
            self.down_proj = torch.nn.Linear(128, 64, bias=False, dtype=torch.bfloat16)

    class _Layer(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.input_layernorm = _RMS(64)
            self.post_attention_layernorm = _RMS(64)
            self.self_attn = _Attn()
            self.mlp = _MLP()

    class _Cfg:
        num_attention_heads = 8
        num_key_value_heads = 2

    class _Inner(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = torch.nn.ModuleList([_Layer(), _Layer()])

    class _Model(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.config = _Cfg()
            self.model = _Inner()
            self.filler = torch.nn.Parameter(torch.zeros((2500, 1024), dtype=torch.bfloat16))

    m = _Model()
    surg = V6M.ArmBv6CoupledSurgeon(
        m,
        selected_swiglu_idx={0: [0, 1, 2, 3], 1: [4, 5, 6, 7]},
        selected_gqa_group={0: 0, 1: 1},
        enable_n4_rmsnorm=True,
    )
    assert surg.budget["n4_rmsnorm_enabled"] is True
    assert surg.budget["n4_rmsnorm_params"] == 256
    assert surg.budget["within_5pct_cap"] is True
    opt = V6M.MuonCoupledOptimizer(surg.parameters_2d(), params_1d=surg.parameters_1d(), lr=0.02, lr_1d=1e-4)
    for p in surg.parameters():
        p.grad = torch.randn_like(p)
    st = opt.step()
    assert st["updated_2d"] == 14.0 and st["step_l2"] > 0.0
    sha_before_all = "".join(str(p.sum().item()) for p in m.parameters())
    mg = surg.merge_into_base_bf16_with_sr()
    assert mg["n4_rmsnorm_modified_elements"] >= 0 and mg["modified_elements"] > 0
    surg.restore_base_bf16_snapshot()
    sha_after_rb = "".join(str(p.sum().item()) for p in m.parameters())
    assert sha_before_all == sha_after_rb
