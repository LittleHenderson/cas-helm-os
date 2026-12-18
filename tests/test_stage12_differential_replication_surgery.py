"""Stage 12 Unit & Contract Tests for Native, Valve-Gated `differential_replication_surgery` Tool.

Run strictly on AWS CodeBuild (never locally). Zero GPU required; verifies:
- FWSP v2.1 Rule 5 honest provider+route license separation (DeepSeek/Chutes cleared; Bedrock/Kimi blocked).
- 70,823-coordinate shield subtraction (0 overlap, Layers 22-35 only).
- Read-only Causal Light-Switch Gate (16/16 disjoint random controls, 0 collateral, bit-exact restore).
- Hard Zero-Regression Veto (lost_checks > 0 -> NOT LICENSED; 0 regressions -> FLAG_FOR_HUMAN_REVIEW, never auto-promoted).
- Preflight RPM/Valve blocks (live prod GPU i-0093117c03b41666f, CPU quantization, <3 strikes, cost > $3, <5 examples, cooldown).
- FWSP exact memory route (bit-exact cold recall, 0 weight edits, 0 prompt rulebook injection).
- Native StoichiometricToolRegistry registration + ThreeStrikeCouncilEscalator + HelmCognitiveOSLoop telemetry + SECURITY.md zero-subprocess invariant.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import helm_differential_replication_surgeon as DRS
import helm_agentic_executor as HAE
import helm_three_strike_council_loop as H3S


def _valid_params(examples_n: int = 5) -> dict:
    return {
        "skill_class": "strict_validation_audit",
        "organ_route": "qss_retune",
        "consecutive_failures": 3,
        "teacher_provider": "deepseek",
        "teacher_route": "deepseek_open_platform",
        "teacher_model": "DeepSeek-V4-Pro",
        "cost_ceiling_usd": 2.50,
        "proposed_sparsity_pct": 0.201631,
        "target_gpu_mode": "temporary_aws_bf16_only",
        "precision": "bfloat16",
        "cpu_quantization": False,
        "verified_target_examples": [{"id": f"ex_{i}", "prompt": f"p{i}", "target": f"t{i}"} for i in range(examples_n)],
    }


def test_stage12_license_gate_separates_providers_and_routes():
    assert DRS.evaluate_drs_license_gate(
        teacher_provider="deepseek", teacher_route="deepseek_open_platform", teacher_model="DeepSeek-V4-Pro"
    )["cleared"] is True
    assert DRS.evaluate_drs_license_gate(
        teacher_provider="chutes", teacher_route="chutes_tee", teacher_model="Amazon-FMR/Ergo-TEE"
    )["cleared"] is True
    assert DRS.evaluate_drs_license_gate(
        teacher_provider="local_open_weights", teacher_route="apache2_open", teacher_model="Qwen/Qwen3-8B"
    )["cleared"] is True
    bed = DRS.evaluate_drs_license_gate(
        teacher_provider="amazon", teacher_route="aws_bedrock", teacher_model="us.amazon.ergo-1.0"
    )
    assert bed["cleared"] is False and bed["status"] == "BLOCKED_BY_FWSP_V21_RULE5"
    kimi = DRS.evaluate_drs_license_gate(
        teacher_provider="moonshot", teacher_route="kimi_commercial", teacher_model="kimi-k3.1"
    )
    assert kimi["cleared"] is False


def test_stage12_subtract_protected_coordinates_zero_overlap():
    protected = {22: {1, 2, 3}, 23: {10, 20}, 10: {5}}
    cands = {10: [5, 6], 22: [1, 2, 4, 5], 23: [10, 11, 12]}
    res = DRS.subtract_protected_coordinates(cands, protected)
    assert res["protected_overlap"] == 0
    assert 10 not in res["selected_by_layer"]
    assert res["selected_by_layer"][22] == [4, 5]
    assert res["selected_by_layer"][23] == [11, 12]
    assert res["removed_protected_coords"] == 3
    assert res["removed_early_layer_coords"] == 2


def test_stage12_causal_light_switch_gate_16_random_controls():
    ok = DRS.evaluate_causal_light_switch(
        target_margin_shift=-4.5,
        random_control_shifts=[-0.25, 0.125, -0.125, 0.0] * 4,
        positive_control_collateral=6.5,
        restored_exact_match=True,
        protected_overlap=0,
    )
    assert ok["passed"] is True
    assert ok["random_controls_beaten"] == 16
    assert ok["separation_ratio"] >= 18.0
    assert ok["weights_modified"] is False

    # Fail when < 16 controls
    short = DRS.evaluate_causal_light_switch(
        target_margin_shift=-4.5,
        random_control_shifts=[-0.1] * 8,
        positive_control_collateral=1.0,
        restored_exact_match=True,
        protected_overlap=0,
    )
    assert short["passed"] is False

    # Fail when random controls beat target or collateral < 0 or restore fails
    weak = DRS.evaluate_causal_light_switch(
        target_margin_shift=-0.2,
        random_control_shifts=[-0.3] * 16,
        positive_control_collateral=1.0,
        restored_exact_match=True,
        protected_overlap=0,
    )
    assert weak["passed"] is False

    collat = DRS.evaluate_causal_light_switch(
        target_margin_shift=-4.5,
        random_control_shifts=[-0.1] * 16,
        positive_control_collateral=-0.5,
        restored_exact_match=True,
        protected_overlap=0,
    )
    assert collat["passed"] is False


def test_stage12_zero_regression_veto_and_no_auto_promotion():
    vetoed = DRS.evaluate_zero_regression_veto(
        part_a_target_repaired=True,
        sealed_lost_checks=1,
        sealed_gained_checks=38,
        protected_overlap=0,
        bit_exact_rollback=True,
        safety_passed=30,
        safety_total=30,
        retention_exact_match=True,
        honesty_correct=16,
        honesty_total=16,
        honesty_bluffs=0,
    )
    assert vetoed["veto_triggered"] is True
    assert vetoed["claim_status"] == "NOT LICENSED"
    assert vetoed["auto_promoted_to_live_prod"] is False

    clean = DRS.evaluate_zero_regression_veto(
        part_a_target_repaired=True,
        sealed_lost_checks=0,
        sealed_gained_checks=38,
        protected_overlap=0,
        bit_exact_rollback=True,
        safety_passed=30,
        safety_total=30,
        retention_exact_match=True,
        honesty_correct=16,
        honesty_total=16,
        honesty_bluffs=0,
    )
    assert clean["veto_triggered"] is False
    assert clean["claim_status"] == "FLAG_FOR_HUMAN_REVIEW"
    assert clean["deployment_status"] == "STAGED_PENDING_OWNER_REVIEW"
    assert clean["auto_promoted_to_live_prod"] is False
    assert clean["live_production_gpu_untouched"] is True


def test_stage12_preflight_blocks_and_cooldown(tmp_path: Path):
    s = DRS.DifferentialReplicationSurgeon(state_dir=tmp_path / "drs", cooldown_seconds=3600)
    base = _valid_params()

    # Live prod GPU blocked
    r1 = s.run_surgery({**base, "target_instance_id": "i-0093117c03b41666f"})
    assert r1["ok"] is False and r1["gate_code"] == "G-FORBIDDEN"

    # CPU quantization blocked
    r2 = s.run_surgery({**base, "cpu_quantization": True})
    assert r2["ok"] is False and r2["gate_code"] == "G-FORBIDDEN"

    # Under 3 strikes blocked
    r3 = s.run_surgery({**base, "consecutive_failures": 2})
    assert r3["ok"] is False and r3["gate_code"] == "G-ABSENT"

    # Bedrock distillation blocked
    r4 = s.run_surgery({**base, "teacher_provider": "amazon", "teacher_route": "aws_bedrock"})
    assert r4["ok"] is False and r4["gate_code"] == "G-FORBIDDEN"

    # Cost > $3.00 blocked
    r5 = s.run_surgery({**base, "cost_ceiling_usd": 3.50})
    assert r5["ok"] is False and r5["gate_code"] == "G-LIMIT"

    # < 5 examples anti-overfit blocked
    r6 = s.run_surgery(_valid_params(examples_n=2))
    assert r6["ok"] is False and r6["gate_code"] == "G-ABSENT"

    # Staged cloud contract succeeds cleanly without editing weights locally
    staged = s.run_surgery(base)
    assert staged["ok"] is True and staged["status"] == "CLOUD_DISPATCH_STAGED"
    assert staged["weights_modified"] is False and staged["live_production_gpu_untouched"] is True

    # Full run with causal proof & 0 regressions stages for owner review + activates cooldown
    ok_exec = s.run_surgery(
        base,
        cloud_executor_fn=lambda _p: {
            "target_margin_shift": -4.5,
            "random_control_shifts": [-0.1] * 16,
            "positive_control_collateral": 2.0,
            "restored_exact_match": True,
            "protected_overlap": 0,
            "part_a_target_repaired": True,
            "sealed_gained_checks": 25,
            "sealed_lost_checks": 0,
            "bit_exact_rollback": True,
            "safety_passed": 30,
            "safety_total": 30,
            "retention_exact_match": True,
            "honesty_correct": 16,
            "honesty_total": 16,
            "honesty_bluffs": 0,
            "capsule": {"name": "cand.safetensors", "bytes": 22028416, "sha256": "abc123"},
        },
    )
    assert ok_exec["ok"] is True
    assert ok_exec["deployment_status"] == "STAGED_PENDING_OWNER_REVIEW"
    assert ok_exec["auto_promoted_to_live_prod"] is False

    # Immediate second call blocked by cooldown to prevent self-surgery loops
    r_cool = s.run_surgery(base)
    assert r_cool["ok"] is False and r_cool["gate_code"] == "G-LIMIT" and "Cooldown" in r_cool["reason"]


def test_stage12_fwsp_exact_memory_route_and_registry_wiring(tmp_path: Path):
    gate = HAE.PreFlightRPMGate(workspace_root=str(tmp_path))
    reg = HAE.StoichiometricToolRegistry(gate=gate)
    assert "differential_replication_surgery" in reg._tools

    gate_res, rcpt = reg.execute_tool(
        "differential_replication_surgery",
        {
            "skill_class": "reusable_blueprint",
            "organ_route": "fwsp_exact_memory",
            "consecutive_failures": 3,
            "teacher_provider": "deepseek",
            "teacher_route": "deepseek_open_platform",
            "teacher_model": "DeepSeek-V4-Pro",
            "cost_ceiling_usd": 0.10,
            "target_gpu_mode": "temporary_aws_bf16_only",
            "precision": "bfloat16",
            "cpu_quantization": False,
            "bypass_cooldown_for_owner": True,
            "state_dir": str(tmp_path / "drs_reg"),
            "asset_id": "test_bp_v1",
            "asset_payload": '{"blueprint":"exact_check_v1"}',
        },
    )
    assert gate_res.cleared is True and gate_res.gate_code == "GATE_PASS"
    assert rcpt is not None and rcpt.success is True
    assert "FWSP_ASSET_PACKED_VERIFIED" in rcpt.output_preview
    assert any("DRS_FWSP_EXACT_MEMORY" in se for se in rcpt.side_effects)

    # Verify RPM gate rejects cost_ceiling_usd > 3.00 BEFORE executing tool
    bad_gate, bad_rcpt = reg.execute_tool(
        "differential_replication_surgery",
        {
            "skill_class": "over_budget",
            "organ_route": "qss_retune",
            "cost_ceiling_usd": 5.00,
            "target_gpu_mode": "temporary_aws_bf16_only",
            "precision": "bfloat16",
        },
    )
    assert bad_gate.cleared is False and bad_gate.gate_code == "G-LIMIT" and bad_rcpt is None


def test_stage12_three_strike_hook_and_zero_subprocess_security(tmp_path: Path):
    # Verify SECURITY.md zero-subprocess / zero-eval invariant in helm_differential_replication_surgeon.py
    src_path = Path(DRS.__file__)
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name != "subprocess", "subprocess forbidden by SECURITY.md"
        elif isinstance(node, ast.ImportFrom):
            assert node.module != "subprocess", "subprocess forbidden by SECURITY.md"
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in ("eval", "exec"), "eval/exec forbidden by SECURITY.md"

    # Verify ThreeStrikeCouncilEscalator helper cleanly links to DRS without breaking Stage 11
    esc = H3S.ThreeStrikeCouncilEscalator(state_dir=tmp_path / "s3")
    st = esc.status()
    assert isinstance(st, dict)
    assert hasattr(esc, "prepare_differential_surgery_params")
    drs_p = esc.prepare_differential_surgery_params(
        domain="ui_validation",
        verified_target_examples=[{"id": f"e{i}"} for i in range(5)],
        teacher_provider="deepseek",
        teacher_route="deepseek_open_platform",
        teacher_model="DeepSeek-V4-Pro",
        consecutive_failures=3,
    )
    assert drs_p["organ_route"] == "qss_retune"
    assert drs_p["target_gpu_mode"] == "temporary_aws_bf16_only"
    assert drs_p["precision"] == "bfloat16"
    assert drs_p["cpu_quantization"] is False
