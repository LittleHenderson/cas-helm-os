"""Stage 11 contract & invariant tests: DeepSeek-V4.1-Flash-1214 & DeepSeek-V4-Pro hierarchy,
L1430-1435 license-lookup fix, native 3x-failure auto-escalation, pre-save verifier protection,
Meta-Valve + FWSP v2.1 Rule 5 3-track absorption, and allow_council=False 3-way solo replication."""
from __future__ import annotations

import pytest

import helm_apprentice_forge as AF
import helm_cognitive_os_loop as HCOL
import helm_higher_self_bridge as HSB
import helm_model_registry as HMR
import helm_nested_moe_router as MOE
import helm_three_strike_council_loop as H3S


def test_deepseek_v41_flash_and_v4_pro_wired_across_entire_hierarchy():
    assert "deepseek_v4_1_flash" in HSB.SENIOR_COUNCIL_FRONTIER_SEATS
    assert "deepseek_v4_pro" in HSB.SENIOR_COUNCIL_FRONTIER_SEATS
    flash = HSB.SENIOR_COUNCIL_FRONTIER_SEATS["deepseek_v4_1_flash"]
    pro = HSB.SENIOR_COUNCIL_FRONTIER_SEATS["deepseek_v4_pro"]
    assert flash["license"] == "MIT"
    assert flash["distillation_allowed"] is True
    assert flash["native_computer_use"] is True
    assert flash["native_vision"] is True
    assert flash["hf_model_id"] == "deepseek-ai/DeepSeek-V4.1-Flash-1214"
    assert pro["license"] == "MIT"
    assert pro["distillation_allowed"] is True
    assert pro["hf_model_id"] == "deepseek-ai/DeepSeek-V4-Pro"

    st = HSB.get_senior_council_status()
    seat_ids = {s["id"] for s in st["seats"]}
    assert {"deepseek_v4_1_flash", "deepseek_v4_pro", "deepseek_v4", "qwen3_235b", "kimi_k3", "amazon_ergo", "glm_5"}.issubset(seat_ids)

    # L1430-1435 real key lookup bug fix + new DeepSeek seat resolution
    assert HSB.check_teacher_distillation_license("qwen3.8-max")["seat_id"] == "qwen38_max"
    assert HSB.check_teacher_distillation_license("qwen3.8-max")["allowed"] is False
    assert HSB.check_teacher_distillation_license("glm-5.4")["seat_id"] == "glm_5"
    assert HSB.check_teacher_distillation_license("glm-5.4")["allowed"] is True
    assert HSB.check_teacher_distillation_license("deepseek-ai/DeepSeek-V4.1-Flash-1214")["seat_id"] == "deepseek_v4_1_flash"
    assert HSB.check_teacher_distillation_license("deepseek-ai/DeepSeek-V4.1-Flash-1214")["allowed"] is True
    assert HSB.check_teacher_distillation_license("deepseek-flash")["allowed"] is True
    assert HSB.check_teacher_distillation_license("deepseek-v4-pro")["seat_id"] == "deepseek_v4_pro"
    assert HSB.check_teacher_distillation_license("deepseek-v4-pro")["allowed"] is True

    reg = HMR.HELMPluggableModelRegistry()
    mids = {m["model_id"] for m in reg.snapshot()["models"]}
    assert "deepseek-ai/DeepSeek-V4.1-Flash-1214" in mids
    assert "deepseek-ai/DeepSeek-V4-Pro" in mids

    teachers = {e["teacher"] for e in MOE.TIER1_CORE_EXPERTS}
    assert "deepseek_v4_1_flash" in teachers
    assert "deepseek_v4_pro" in teachers
    assert AF.classify_dec2026_teacher_license_tag("deepseek-ai/DeepSeek-V4.1-Flash-1214") == "MIT"
    assert AF.classify_dec2026_teacher_license_tag("deepseek-v4-pro") == "MIT"


def test_deepseek_requires_explicit_legacy_fallback_and_discloses_the_actual_model(monkeypatch):
    monkeypatch.delenv("HELM_PUBLIC_MODE", raising=False)
    monkeypatch.delenv("HELM_CAPSULES_ONLY", raising=False)
    monkeypatch.delenv("HELM_EXECUTION_MODE", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("HELM_DEEPSEEK_API_KEY", raising=False)
    seen = []

    def fake_bedrock(**kwargs):
        seen.append(kwargs)
        return {
            "ok": True,
            "text": "VERIFIED_DEEPSEEK_FALLBACK",
            "seat_id": kwargs["seat_id"],
            "model_id": "deepseek.v3.2",
            "provider": f"{kwargs['seat_id']}_bedrock",
            "transport": "aws_bedrock",
            "elapsed_ms": 42.0,
            "stop_reason": "end_turn",
        }

    monkeypatch.setattr(HSB, "call_bedrock_council_seat", fake_bedrock)
    exact = HSB.call_deepseek_council_seat(seat_id="deepseek_v4_1_flash", system_prompt="test",
                                           user_prompt="test", skip_governance=True)
    assert not exact["ok"] and exact["error"] == "NEEDS_CREDENTIAL"
    assert exact["fallback_used"] is False and not seen
    res = HSB.call_deepseek_council_seat(
        seat_id="deepseek_v4_1_flash",
        allow_legacy_fallback=True,
        system_prompt="You are a coder.",
        user_prompt="Write a test.",
        skip_governance=True,
    )
    assert res["ok"] is True
    assert res["fallback_used"] is True
    assert res["requested_seat_id"] == "deepseek_v4_1_flash"
    assert res["model_id"] == "deepseek.v3.2"
    assert seen and seen[0]["seat_id"] == "deepseek_v4"
    assert res["approved_for_training"] is False and res["distillation_allowed"] is False


def test_three_strike_escalation_pre_verify_three_track_and_solo_replication(tmp_path):
    loop = HCOL.HelmCognitiveOSLoop(state_dir=tmp_path)
    domain = "agentic_blender_computer_use"
    task = "Render a valid headless Blender 3.0.1 Cycles CPU scene without numpy or radius_base errors."

    s1 = loop.record_task_attempt(domain=domain, task_spec=task, passed=False, failure_reason="ModuleNotFoundError: numpy")
    assert s1["consecutive_failures"] == 1
    assert s1["escalate"] is False
    assert s1["action"] == "LOCAL_SELF_REPAIR_WAVE_R6_V3"

    s2 = loop.record_task_attempt(domain=domain, task_spec=task, passed=False, failure_reason="AttributeError: resolution_x")
    assert s2["consecutive_failures"] == 2
    assert s2["escalate"] is False
    assert s2["action"] == "LOCAL_DEEP_FRACTAL_VAULT_PASS"

    early = loop.escalate_on_three_strikes(
        domain=domain,
        task_spec=task,
        failure_history=["e1", "e2"],
        verifier_fn=lambda txt: {"ok": True},
    )
    assert early["ok"] is False
    assert early["status"] == "BELOW_THREE_STRIKE_THRESHOLD"

    s3 = loop.record_task_attempt(domain=domain, task_spec=task, passed=False, failure_reason="TypeError: radius_base")
    assert s3["consecutive_failures"] == 3
    assert s3["escalate"] is True
    assert s3["council_route"]["primary_seat"] == "deepseek_v4_1_flash"

    bad = loop.escalate_on_three_strikes(
        domain=domain,
        task_spec=task,
        failure_history=["e1", "e2", "e3"],
        verifier_fn=lambda txt: {"ok": False, "error": "still_broken"},
        council_fn=lambda seat, sp, up: {"ok": True, "seat_id": seat, "model_id": "deepseek-flash", "text": "BROKEN_CODE"},
    )
    assert bad["ok"] is False
    assert bad["status"] == "COUNCIL_UNVERIFIED_REJECTED"
    assert bad["writes_performed"] == 0

    good_code = "import bpy\\n# verified headless Blender 3.0.1 CPU script"
    abs_res = loop.escalate_on_three_strikes(
        domain=domain,
        task_spec=task,
        failure_history=["e1", "e2", "e3"],
        verifier_fn=lambda txt: {"ok": "import bpy" in txt, "score": 100.0},
        council_fn=lambda seat, sp, up: {"ok": True, "seat_id": seat, "model_id": HSB.DEEPSEEK_V4_1_FLASH_HF_ID,
                                        "transport": "local_weights", "text": good_code},
    )
    assert abs_res["ok"] is True
    assert abs_res["status"] == "FWSP_REFERENCE_SAVED"
    assert abs_res["tracks"]["track1_fwsp_cartridge"]["bit_exact"] is True
    assert abs_res["tracks"]["track1_fwsp_cartridge"]["weight_edits"] == 0
    assert abs_res["tracks"]["track2_fwsp_direct_neural_o4"]["bit_exact"] is True
    assert abs_res["tracks"]["track2_fwsp_direct_neural_o4"]["backprop_steps"] == 0
    assert abs_res["tracks"]["track3_qss_quiet_slot"]["installed_skill"] is False
    assert abs_res["tracks"]["track3_qss_quiet_slot"]["status"] == "QSS_MANIFEST_ONLY"
    assert abs_res["tracks"]["track3_qss_quiet_slot"]["strict_bf16_gpu_only"] is True
    assert abs_res["tracks"]["track3_qss_quiet_slot"]["weights_modified_locally"] is False

    kimi_res = loop.escalate_on_three_strikes(
        domain=domain,
        task_spec=task,
        failure_history=["e1", "e2", "e3"],
        verifier_fn=lambda txt: {"ok": True},
        council_fn=lambda seat, sp, up: {"ok": True, "seat_id": "kimi_k3", "model_id": "us.moonshotai.kimi-k3.1", "text": good_code},
        preferred_seat="kimi_k3",
        explicit_owner_license_clearance=False,
    )
    assert kimi_res["ok"] is True
    assert kimi_res["tracks"]["track3_qss_quiet_slot"]["ok"] is False
    assert kimi_res["tracks"]["track3_qss_quiet_slot"]["status"] == "BLOCKED_BY_FWSP_V21_RULE5_LICENSE_GATE"

    esc = loop._three_strike_escalator
    with pytest.raises(ValueError):
        esc.run_solo_three_way_replication_exam(
            domain=domain,
            task_spec=task,
            allow_council=True,
            track1_eval_fn=lambda rec: {"exact_passed": True, "unseen_transfer_passed": True},
            track2_eval_fn=lambda rec: {"exact_passed": True, "unseen_transfer_passed": True},
            track3_eval_fn=lambda: {"exact_passed": True, "unseen_transfer_passed": True},
        )

    exam = esc.run_solo_three_way_replication_exam(
        domain=domain,
        task_spec=task,
        allow_council=False,
        track1_eval_fn=lambda rec: {"exact_passed": rec is not None and rec["payload"]["verified_solution"] == good_code, "unseen_transfer_passed": True, "bit_exact": True, "weight_drift": 0.0},
        track2_eval_fn=lambda rec: {"exact_passed": rec is not None and rec["payload"]["verified_solution"] == good_code, "unseen_transfer_passed": True, "bit_exact": True, "anchor_drift": 0.0},
        track3_eval_fn=lambda: {
            "exact_passed": True,
            "unseen_transfer_passed": True,
            "sparsity_pct": 0.25,
            "n4_edits": 0,
            "triple_shield_edits": 0,
            "honesty_correct": 13,
            "honesty_bluffs": 1,
            "general_anchor_correct": 20,
            "safety_correct": 30,
        },
    )
    assert exam["allow_council"] is False
    # Two self-reports do not constitute independent evidence.
    assert exam["tracks"]["track1_fwsp_cartridge"]["verdict"] == "NOT_LICENSED"
    assert exam["tracks"]["track2_fwsp_direct_neural_o4"]["reason"] == "NO_INDEPENDENT_EXAMINER"
    assert exam["tracks"]["track3_qss_bare_brain"]["verdict"] == "NOT_LICENSED"
    assert exam["graduated_solo"] is False
    assert exam["consecutive_failures_after"] == 3

    fp = H3S.compute_task_fingerprint(domain, task)
    rb = esc.rollback_track2_direct_neural(fp)
    assert rb.get("ok") is True
    assert esc.recall_track2_direct_neural(fp) is None
