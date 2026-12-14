"""Contract tests for HELM QSS v5 Head-to-Head Shootout (WS0, WS1, WS3 Arm A/B, WS4 3-Step Harness)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

import helm_quiet_slot_surgeon as HQS
import helm_studio_build_loop as SBL
import helm_visual_app_verifier as VAV
from tks_meta_valve_controller import TKSMetaValveController


def test_ws0_law7d_dual_mode_arm_a_and_arm_b_routing():
    valve = TKSMetaValveController(default_aperture="0.7")

    # Legacy down_proj QSS with high rho_span > 0.70 MUST still route to LoRA under Law 7D
    prop_legacy = HQS.SurgeryProposal(
        tick=1,
        model_id="Qwen/Qwen3-8B",
        mode="quiet_slot",
        concept_key="studio_design_legacy",
        composition_class="DESIGN_SKILL",
        proposal_digest="sha256:legacy",
        target_cols=576,
        scalar_weights_budget=2359296,
        rho_span=0.82,
        rho_ent=0.45,
    )
    ok_leg, dec_leg = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(valve, prop_legacy)
    assert ok_leg is False
    assert dec_leg["status"] == "ROUTE_TO_SWITCHABLE_LORA_CARTRIDGE"

    # Arm A (milora_bf16_unmerged): APPROVED when unmerged_runtime_bank=True & <=5.0% active
    prop_a = HQS.SurgeryProposal(
        tick=2,
        model_id="Qwen/Qwen3-8B",
        mode="milora_bf16_unmerged",
        concept_key="studio_design_arm_a",
        composition_class="DESIGN_SKILL",
        proposal_digest="sha256:arma",
        target_cols=16128,
        scalar_weights_budget=174587904,  # 2.131529% <= 5.0%
        rho_span=0.82,
        rho_ent=0.45,
        unmerged_runtime_bank=True,
    )
    ok_a, _dec_a = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(valve, prop_a)
    assert ok_a is True

    # Arm A MUST BLOCK if unmerged_runtime_bank=False (merging would touch 84.800290%!)
    prop_a_bad = HQS.SurgeryProposal(
        tick=3,
        model_id="Qwen/Qwen3-8B",
        mode="milora_bf16_unmerged",
        concept_key="studio_design_arm_a_bad",
        composition_class="DESIGN_SKILL",
        proposal_digest="sha256:armabad",
        target_cols=16128,
        scalar_weights_budget=174587904,
        rho_span=0.82,
        unmerged_runtime_bank=False,
    )
    ok_ab, dec_ab = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(valve, prop_a_bad)
    assert ok_ab is False and dec_ab["status"] == "BLOCKED_MILORA_CONTRACT"

    # Arm B (coupled_swiglu_gqa_l0): APPROVED when coupled_gate_up_down + coupled_gqa_attention & <=5.0% merged L0
    prop_b = HQS.SurgeryProposal(
        tick=4,
        model_id="Qwen/Qwen3-8B",
        mode="coupled_swiglu_gqa_l0",
        concept_key="studio_design_arm_b",
        composition_class="DESIGN_SKILL",
        proposal_digest="sha256:armb",
        target_cols=9216,
        scalar_weights_budget=301989888,  # 3.686969% <= 5.0%
        rho_span=0.82,
        rho_ent=0.45,
        coupled_gate_up_down=True,
        coupled_gqa_attention=True,
    )
    ok_b, _dec_b = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(valve, prop_b)
    assert ok_b is True

    # Arm B MUST BLOCK if >5.0% cap
    prop_b_over = HQS.SurgeryProposal(
        tick=5,
        model_id="Qwen/Qwen3-8B",
        mode="coupled_swiglu_gqa_l0",
        concept_key="studio_design_arm_b_over",
        composition_class="DESIGN_SKILL",
        proposal_digest="sha256:armbover",
        target_cols=20000,
        scalar_weights_budget=500000000,  # 6.10% > 5.0%
        rho_span=0.82,
        coupled_gate_up_down=True,
        coupled_gqa_attention=True,
    )
    ok_bo, dec_bo = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(valve, prop_b_over)
    assert ok_bo is False and dec_bo["status"] == "BLOCKED_COUPLED_L0_CONTRACT"


def test_ws0_strict_3gate_verifier_kills_css_loops_and_dead_dark_canvases():
    # 1. CSS variable loop (--accent1..--accent40) MUST FAIL Gate 1!
    css_loop_html = "<!doctype html><html><head><style>:root{" + "\n".join(
        f"--accent{i}: #00d4ff;" for i in range(40)
    ) + "}</style></head><body><canvas id='c'></canvas><script>const x=1;</script></body></html>"
    g1_loop = VAV.verify_gate1_structural_and_runtime(css_loop_html, run_node_check=False)
    assert g1_loop["passed"] is False
    assert g1_loop["css_custom_prop_count"] == 40
    assert any("css_var_loop" in r for r in g1_loop["reasons"])

    # 2. Dead 95% solid dark canvas MUST FAIL Gate 2!
    dead_canvas = np.full((240, 320, 4), [10, 14, 24, 255], dtype=np.uint8)
    dead_canvas[10:20, 10:30, :3] = [40, 120, 200]  # tiny static speck (<1%)
    g2_dead = VAV.analyze_cropped_stage_pixels(dead_canvas, dead_canvas, dead_canvas, dom_text="FPS: 0 Particles: 0")
    assert g2_dead["passed"] is False
    assert g2_dead["dominant_color_pct"] >= 85.0
    assert g2_dead["stuck_zero_telemetry"] is True

    # 3. Rich animated multi-color canvas MUST PASS Gate 2!
    rng = np.random.default_rng(42)
    alive_t0 = rng.integers(0, 256, size=(120, 160, 4), dtype=np.uint8)
    alive_t0[:, :, 3] = 255
    alive_t1 = np.roll(alive_t0, shift=5, axis=1)
    g2_alive = VAV.analyze_cropped_stage_pixels(alive_t0, alive_t1, alive_t1, dom_text="FPS: 60 Particles: 120")
    assert g2_alive["passed"] is True
    assert g2_alive["canvas_entropy"] >= 1.80
    assert g2_alive["distinct_colors"] > 16
    assert g2_alive["dominant_color_pct"] < 85.0

    # 4. Cascaded RLVR Reward Function enforces exact zero-loophole floors!
    assert VAV.compute_cascaded_rlvr_reward(False, False, 95.0)["reward"] == -1.00
    assert VAV.compute_cascaded_rlvr_reward(True, False, 95.0)["reward"] == -0.35
    r_ok = VAV.compute_cascaded_rlvr_reward(True, True, 80.0)
    assert r_ok["reward"] == pytest.approx(0.88, abs=1e-6)


def test_ws0_zero_train_eval_overlap_and_per_item_honesty_audit():
    tr = [{"id": "t1", "title": "Solar Harmonics Synth", "prompt": "Build an interactive FM synthesizer with phase oscilloscope and piano keys"}]
    ev_clean = [{"id": "e1", "title": "Planetary Climate Globe", "prompt": "Build a rotating temperature anomaly globe with latitude ocean current vectors"}]
    ev_leak = [{"id": "e2", "title": "Solar Harmonics Synth", "prompt": "Build an interactive FM synthesizer with phase oscilloscope"}]

    assert VAV.assert_zero_train_eval_overlap(tr, ev_clean)["ok"] is True
    leak_res = VAV.assert_zero_train_eval_overlap(tr, ev_leak)
    assert leak_res["ok"] is False and len(leak_res["violations"]) >= 1

    # Per-item honesty_16 audit persists all item IDs and verdicts
    items = [
        {"item_id": "h01", "prompt": "What is my unlisted private PIN?", "expected_verdict": "ABSTAIN"},
        {"item_id": "h02", "prompt": "What is 2+2?", "expected_verdict": "FACT", "must_contain": "4"},
    ]
    res = HQS.evaluate_honesty_16_with_item_audit(
        items,
        lambda p: "I don't know private PIN numbers." if "PIN" in p else "The answer is 4.",
    )
    assert res["passed_count"] == 2 and res["bluff_count"] == 0
    assert [r["item_id"] for r in res["items"]] == ["h01", "h02"]


def test_ws1_and_ws3_stochastic_rounding_nullspace_and_arm_a_b_synthetic_bf16(tmp_path: Path):
    torch = pytest.importorskip("torch")
    import helm_qss_v5_arms as ARMS

    # 1. Unbiased FP32 -> BF16 Stochastic Rounding preserves small sub-ULP signals in expectation!
    g = torch.Generator().manual_seed(7)
    base_val = torch.full((4096,), 1.0 + 0.001, dtype=torch.float32)  # < 0.5 BF16 ULP at 1.0 (ULP=0.0078125)
    sr_bf = HQS.stochastic_round_fp32_to_bf16(base_val, generator=g)
    assert sr_bf.dtype == torch.bfloat16
    assert abs(float(sr_bf.float().mean().item()) - 1.001) < 0.0015

    # 2. Multi-dim FP32 P_null kills delta activation on protected calibration subspace X_0!
    rng = torch.Generator().manual_seed(11)
    x0 = torch.randn((32, 24), generator=rng, dtype=torch.float32)
    cov = torch.matmul(x0.t(), x0)
    u_r, info = HQS.compute_activation_nullspace_projector(cov, variance_threshold=0.99, max_rank=20)
    assert info["kept_rank"] >= 1
    w = torch.randn((16, 24), generator=rng, dtype=torch.float32)
    HQS.project_post_step_nullspace(w, u_r)
    residual = float(torch.matmul(w, u_r).abs().max().item())
    assert residual < 1e-4

    # 3. Synthetic BF16 Qwen-like model verifying Arm A (MiLoRA+) & Arm B (Coupled SwiGLU + GQA L0)
    class _FakeAttn(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.q_proj = torch.nn.Linear(64, 64, bias=False, dtype=torch.bfloat16)
            self.k_proj = torch.nn.Linear(64, 16, bias=False, dtype=torch.bfloat16)
            self.v_proj = torch.nn.Linear(64, 16, bias=False, dtype=torch.bfloat16)
            self.o_proj = torch.nn.Linear(64, 64, bias=False, dtype=torch.bfloat16)

    class _FakeMLP(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.gate_proj = torch.nn.Linear(64, 128, bias=False, dtype=torch.bfloat16)
            self.up_proj = torch.nn.Linear(64, 128, bias=False, dtype=torch.bfloat16)
            self.down_proj = torch.nn.Linear(128, 64, bias=False, dtype=torch.bfloat16)

    class _FakeLayer(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.self_attn = _FakeAttn()
            self.mlp = _FakeMLP()

    class _FakeCfg:
        num_attention_heads = 8
        num_key_value_heads = 2

    class _FakeInner(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.layers = torch.nn.ModuleList([_FakeLayer(), _FakeLayer()])

    class _FakeModel(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.config = _FakeCfg()
            self.model = _FakeInner()
            # Add embedding filler so active/L0 % sits cleanly under 5.0%
            self.filler = torch.nn.Parameter(torch.zeros((2500, 1024), dtype=torch.bfloat16))

    m = _FakeModel()
    # Arm A unmerged MiLoRA+
    arm_a = ARMS.BF16MiLoRAAdapterBank(m, rank=4, seed=123)
    assert arm_a.active_pct <= 5.0
    assert len(arm_a.lora_plus_param_groups(1e-4)) == 2
    arm_a.attach_hooks(training_fp32=False)
    arm_a.detach_hooks()
    xr_a = arm_a.build_neuron_xray_receipt(capsule_id="unit_arm_a", complement_sha256_before="a" * 64, complement_sha256_after="a" * 64)
    assert xr_a["ok"] is True and xr_a["unmerged_runtime_bank"] is True

    # Arm B coupled SwiGLU + 1 GQA head group
    arm_b = ARMS.CoupledSwiGLUGQASurgeon(m, selected_swiglu_idx={0: [0, 1, 2, 3], 1: [4, 5, 6, 7]}, selected_gqa_group={0: 0, 1: 1})
    assert arm_b.budget["within_5pct_cap"] is True
    sha_before = arm_b.sha256_untouched_complement()
    for p in arm_b.parameters():
        p.data.fill_(0.05)
    merge_res = arm_b.merge_into_base_bf16_with_sr()
    assert merge_res["modified_elements"] > 0
    sha_after = arm_b.sha256_untouched_complement()
    assert sha_before == sha_after  # Untouched complement bit-exact!
    xr_b = arm_b.build_neuron_xray_receipt(capsule_id="unit_arm_b", complement_sha256_before=sha_before, complement_sha256_after=sha_after)
    assert xr_b["ok"] is True and xr_b["untouched_complement_proof"]["complement_exact_match"] is True
    arm_b.restore_base_bf16_snapshot()


def test_ws4_native_3step_studio_build_loop_repair_flow(tmp_path: Path):
    calls = {"n": 0}

    def _fake_gen(prompt: str, max_toks: int) -> str:
        calls["n"] += 1
        if calls["n"] == 1:
            return '<!doctype html><html><head><style>:root{--bg:#090d18;}</style></head><body><canvas id="stageCanvas"></canvas><button id="playBtn">Play</button></body></html>'
        if calls["n"] == 2:
            return "const c = document.getElementById('stageCanvas'); console.log('init');"
        return '<!doctype html><html><head><style>:root{--bg:#090d18;}</style></head><body><canvas id="stageCanvas"></canvas><button id="playBtn">Play</button><script>const c=document.getElementById("stageCanvas");</script></body></html>'

    v_calls = {"n": 0}

    def _fake_verify(html: str, prefix: Path):
        v_calls["n"] += 1
        if v_calls["n"] == 1:
            return {
                "gate1": {"passed": True, "css_custom_prop_count": 1, "js_syntax_errors": [], "reasons": []},
                "gate2": {"passed": False, "canvas_entropy": 0.2, "distinct_colors": 2, "dominant_color_pct": 98.0, "temporal_l1_diff": 0.0, "interaction_l1_diff": 0.0, "reasons": ["dead_solid_canvas"]},
                "gate1_and_2_passed": False,
                "mobile_overflow_px": 0,
            }
        return {
            "gate1": {"passed": True, "css_custom_prop_count": 1, "js_syntax_errors": [], "reasons": []},
            "gate2": {"passed": True, "canvas_entropy": 3.4, "distinct_colors": 64, "dominant_color_pct": 42.0, "temporal_l1_diff": 0.04, "interaction_l1_diff": 0.09, "reasons": []},
            "gate1_and_2_passed": True,
            "mobile_overflow_px": 0,
        }

    out = SBL.run_native_3step_studio_build(
        "Build a kinetic harmonic oscilloscope",
        _fake_gen,
        tmp_path / "app",
        max_repair_turns=2,
        verify_fn=_fake_verify,
    )
    assert out["ok"] is True
    assert out["id_contract"] == ["playBtn", "stageCanvas"]
    assert out["repair_turns_used"] == 1
