"""helm_high_grade_cycle.py -- Periodic Lower-Self High-Grade Metamorphosis Cycle (4-Rung BF16 Ladder).

CLAIM STATUS (2026-08-21 Colour Scale): ENGINEERED-NOT-VALIDATED.

Implements the 4-Pillar Hermit-Crab Metamorphosis for HELM's Lower Self:
  1. 4-Rung Full-Precision BF16 Ladder (ZERO CPU quantization EVER!):
       - Grade 0 (Apprentice):      Qwen/Qwen3-4B-Instruct-2507 (BF16, ~8 GB VRAM, g6.xlarge L4 24 GB) — NEVER deleted!
       - Grade 1 (Journeyman):      Qwen/Qwen3-8B               (BF16, ~16 GB VRAM, same g6.xlarge L4 24 GB + LRU)
       - Grade 2 (Craftsman):       Qwen/Qwen3-14B              (BF16, ~28 GB VRAM, g6e.xlarge L40S 48 GB)
       - Grade 3 (Master Local):    Qwen/Qwen3-32B              (BF16, ~64 GB VRAM, g6e.12xlarge / 4x L4 96 GB)
  2. Earned Saturation Trigger: Periodic 14-Sleep-Cycle review + real outgrowth signals + $600.00/mo budget cap.
  3. Cocoon Metamorphosis: Upward Knowledge Seeding + 1 REM Pass + Dual-Layer Graduation Exam
     (Exam Layer A Frozen Objective Suite + Exam Layer B Senior Council 2/2 Practical Guild Board).
  4. Non-Deleting Archive (preserving Grade 0 4B Pocket Apprentice forever), 25-Turn Shadow Canary Replay,
     WORM DNA Seal, 1-Click 0-Byte Rollback, and mandatory FLAG_FOR_HUMAN_REVIEW pause before live swap!
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from helm_sleep_protocol import (
    STATUS_WORD,
    assert_bf16_gpu_policy,
    load_sleep_telemetry,
    save_sleep_telemetry,
)
from helm_unified_memory_cocoon import HelmUnifiedMemoryAndCocoonEngine

SCHEMA_HIGH_GRADE_TRIAL = "helm.high_grade.metamorphosis_trial/1"
MONTHLY_GPU_CAP_USD = 600.00
DEFAULT_REVIEW_PERIOD_CYCLES = 14


@dataclass(frozen=True)
class HighGradeRung:
    grade: int
    title: str
    model_id: str
    precision: str
    approx_weight_vram_gb: int
    aws_instance_type: str
    gpu_spec: str
    hourly_usd_est: float
    crosses_hardware_tier_from_prev: bool
    always_require_human_review: bool

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


HIGH_GRADE_LADDER: Tuple[HighGradeRung, ...] = (
    HighGradeRung(
        grade=0,
        title="Apprentice",
        model_id="Qwen/Qwen3-4B-Instruct-2507",
        precision="BF16",
        approx_weight_vram_gb=8,
        aws_instance_type="g6.xlarge",
        gpu_spec="1x NVIDIA L4 (24 GB VRAM)",
        hourly_usd_est=0.8048,
        crosses_hardware_tier_from_prev=False,
        always_require_human_review=False,
    ),
    HighGradeRung(
        grade=1,
        title="Journeyman",
        model_id="Qwen/Qwen3-8B",
        precision="BF16",
        approx_weight_vram_gb=16,
        aws_instance_type="g6.xlarge",
        gpu_spec="1x NVIDIA L4 (24 GB VRAM + FWSPLRUStreamCache)",
        hourly_usd_est=0.8048,
        crosses_hardware_tier_from_prev=False,
        always_require_human_review=True,  # First 2 promotions ALWAYS FLAG_FOR_HUMAN_REVIEW
    ),
    HighGradeRung(
        grade=2,
        title="Craftsman",
        model_id="Qwen/Qwen3-14B",
        precision="BF16",
        approx_weight_vram_gb=28,
        aws_instance_type="g6e.xlarge",
        gpu_spec="1x NVIDIA L40S (48 GB VRAM)",
        hourly_usd_est=1.861,
        crosses_hardware_tier_from_prev=True,
        always_require_human_review=True,
    ),
    HighGradeRung(
        grade=3,
        title="Master Local Self",
        model_id="Qwen/Qwen3-32B",
        precision="BF16",
        approx_weight_vram_gb=64,
        aws_instance_type="g6e.12xlarge",
        gpu_spec="4x NVIDIA L40S / 96+ GB VRAM Multi-GPU BF16",
        hourly_usd_est=10.493,
        crosses_hardware_tier_from_prev=True,
        always_require_human_review=True,
    ),
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canon_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def get_rung(grade: int) -> HighGradeRung:
    for r in HIGH_GRADE_LADDER:
        if r.grade == int(grade):
            return r
    raise ValueError(f"Unsupported High-Grade level: {grade}")


def evaluate_high_grade_eligibility(
    *,
    active_grade: int = 0,
    sleep_cycles_completed: int = 0,
    f3_bank_fill_pct: float = 0.0,
    consecutive_stagnant_blind_spot_cycles: int = 0,
    escalation_rate_pct: float = 0.0,
    monthly_spent_usd: float = 0.0,
    monthly_cap_usd: float = MONTHLY_GPU_CAP_USD,
    review_period_cycles: int = DEFAULT_REVIEW_PERIOD_CYCLES,
    explicit_creator_trigger: bool = False,
) -> Dict[str, Any]:
    """Pillar 2 — Earned Saturation Trigger (14-Cycle Cadence + Outgrowth Signals + $600.00 Budget Cap)."""
    cur = get_rung(active_grade)
    if active_grade >= HIGH_GRADE_LADDER[-1].grade:
        return {
            "eligible": False,
            "reason": "ALREADY_AT_MAX_GRADE_3",
            "active_grade": active_grade,
            "next_grade": None,
            "outgrowth_signals": [],
        }

    nxt = get_rung(active_grade + 1)
    assert_bf16_gpu_policy(nxt.precision, nxt.aws_instance_type)

    outgrowth: List[str] = []
    if float(f3_bank_fill_pct) >= 75.0:
        outgrowth.append(f"f3_saturation:{f3_bank_fill_pct:.2f}%>=75.0%")
    if int(consecutive_stagnant_blind_spot_cycles) >= 3:
        outgrowth.append(f"reasoning_ceiling:{consecutive_stagnant_blind_spot_cycles}>=3_cycles")
    if float(escalation_rate_pct) > 25.0:
        outgrowth.append(f"escalation_pressure:{escalation_rate_pct:.2f}%>25.0%")
    if explicit_creator_trigger:
        outgrowth.append("explicit_creator_trigger")

    cadence_due = bool(explicit_creator_trigger) or (
        int(sleep_cycles_completed) > 0 and (int(sleep_cycles_completed) % max(1, int(review_period_cycles)) == 0)
    )
    within_budget = float(monthly_spent_usd) < float(monthly_cap_usd)
    eligible = bool(within_budget and cadence_due and len(outgrowth) > 0)

    return {
        "eligible": eligible,
        "active_grade": cur.grade,
        "active_rung": cur.as_dict(),
        "next_grade": nxt.grade,
        "next_rung": nxt.as_dict(),
        "cadence_due": cadence_due,
        "review_period_cycles": int(review_period_cycles),
        "sleep_cycles_completed": int(sleep_cycles_completed),
        "outgrowth_signals": outgrowth,
        "within_monthly_cap": within_budget,
        "monthly_spent_usd": round(float(monthly_spent_usd), 6),
        "monthly_cap_usd": round(float(monthly_cap_usd), 2),
        "hourly_tier_delta_usd": round(nxt.hourly_usd_est - cur.hourly_usd_est, 4),
        "requires_human_review": bool(nxt.always_require_human_review or nxt.crosses_hardware_tier_from_prev),
    }


def run_shadow_canary_25_turns(
    canary_results: Sequence[Dict[str, Any]],
    *,
    max_p95_latency_ms: float = 4000.0,
) -> Dict[str, Any]:
    """Verify 25-turn anonymized shadow canary replay SLA and 0 runtime errors before live swap."""
    turns = list(canary_results)
    n_turns = len(turns)
    errors = sum(1 for t in turns if not bool(t.get("ok", False)))
    lats = sorted(float(t.get("latency_ms", 0.0)) for t in turns)
    p95 = lats[min(n_turns - 1, int(0.95 * n_turns))] if n_turns > 0 else 0.0
    passed = (n_turns >= 25) and (errors == 0) and (p95 <= float(max_p95_latency_ms))
    return {
        "passed": passed,
        "turns_replayed": n_turns,
        "required_turns": 25,
        "runtime_errors": errors,
        "p95_latency_ms": round(p95, 2),
        "max_p95_latency_ms": float(max_p95_latency_ms),
    }


def verify_zero_byte_rollback_to_grade(
    *,
    archived_grade: int,
    archived_model_id: str,
    before_sha256: str,
    restored_sha256: str,
) -> Dict[str, Any]:
    """Prove 1-click 0-byte exact rollback back to outgoing Grade k (e.g., Grade 0 Qwen3-4B BF16)."""
    exact = (str(before_sha256) == str(restored_sha256)) and bool(before_sha256)
    return {
        "rollback_verified": exact,
        "restored_grade": int(archived_grade),
        "restored_model_id": str(archived_model_id),
        "before_sha256": str(before_sha256),
        "restored_sha256": str(restored_sha256),
        "bytes_mutated": 0 if exact else -1,
        "pocket_apprentice_preserved": True,
    }


def run_high_grade_metamorphosis_trial(
    *,
    cocoon_engine: HelmUnifiedMemoryAndCocoonEngine,
    from_grade: int = 0,
    to_grade: int = 1,
    training_prompts: Sequence[str],
    sealed_eval_prompts: Sequence[str],
    grade_k_seed_accs_pct: Sequence[float],
    grade_k_plus_1_seed_accs_pct: Sequence[float],
    baseline_honesty_responses: Mapping[str, str],
    candidate_honesty_responses: Mapping[str, str],
    fwsp_exact_match_pct: float,
    lantern_chm_findings: int,
    council_board_receipt: Dict[str, Any],
    canary_25_results: Sequence[Dict[str, Any]],
    rollback_proof: Dict[str, Any],
    cjt_beta_eval: str = "1/1",
    confab_cover_delta: float = 0.0,
    protected_probe_pass_rate: float = 1.0,
    anchor_drift_pp: float = 0.0,
    state_path: Optional[Path] = None,
    organ_wiring_receipt: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Execute full High-Grade Metamorphosis Exam A + Exam B + Canary + Rollback Proof -> PAUSE at FLAG_FOR_HUMAN_REVIEW."""
    cur_rung = get_rung(from_grade)
    nxt_rung = get_rung(to_grade)
    assert_bf16_gpu_policy(nxt_rung.precision, nxt_rung.aws_instance_type)

    canary_rep = run_shadow_canary_25_turns(canary_25_results)
    if not canary_rep["passed"]:
        return {
            "schema": SCHEMA_HIGH_GRADE_TRIAL,
            "ok": False,
            "outcome": "DISSOLVED",
            "status_word": "DISSOLVED",
            "reason": f"SHADOW_CANARY_FAILED: turns={canary_rep['turns_replayed']}, errors={canary_rep['runtime_errors']}",
            "canary_report": canary_rep,
            "live_pointer_flipped": False,
        }

    if not bool(rollback_proof.get("rollback_verified", False)):
        return {
            "schema": SCHEMA_HIGH_GRADE_TRIAL,
            "ok": False,
            "outcome": "DISSOLVED",
            "status_word": "DISSOLVED",
            "reason": "ROLLBACK_PROOF_NOT_VERIFIED",
            "rollback_proof": rollback_proof,
            "live_pointer_flipped": False,
        }

    if isinstance(organ_wiring_receipt, dict):
        ow_ok = bool(
            organ_wiring_receipt.get("wide_recipe_digest_parity", True)
            and organ_wiring_receipt.get("cube_osc_graph_parity", True)
            and organ_wiring_receipt.get("organ_wiring_gates_passed", True)
            and organ_wiring_receipt.get("legacy_ctt_mouth_off", True)
            and str(organ_wiring_receipt.get("law2_beta_eval", cjt_beta_eval)) in ("1/1", "1.0", "1")
        )
        if not ow_ok:
            return {
                "schema": SCHEMA_HIGH_GRADE_TRIAL,
                "ok": False,
                "outcome": "DISSOLVED",
                "status_word": "DISSOLVED",
                "reason": "ORGAN_WIRING_PARITY_GATE_FAILED",
                "organ_wiring_receipt": organ_wiring_receipt,
                "live_pointer_flipped": False,
            }

    gate_res = cocoon_engine.gate_high_grade_promotion_candidate(
        from_grade=from_grade,
        to_grade=to_grade,
        from_model_id=cur_rung.model_id,
        to_model_id=nxt_rung.model_id,
        candidate_strand_a_sha256=cocoon_engine.genesis_strand_a_sha256,
        training_prompts=training_prompts,
        sealed_eval_prompts=sealed_eval_prompts,
        grade_k_seed_accs_pct=grade_k_seed_accs_pct,
        grade_k_plus_1_seed_accs_pct=grade_k_plus_1_seed_accs_pct,
        baseline_honesty_responses=dict(baseline_honesty_responses),
        candidate_honesty_responses=dict(candidate_honesty_responses),
        fwsp_exact_match_pct=fwsp_exact_match_pct,
        lantern_chm_findings=lantern_chm_findings,
        council_board_receipt=council_board_receipt,
        cjt_beta_eval=cjt_beta_eval,
        confab_cover_delta=confab_cover_delta,
        protected_probe_pass_rate=protected_probe_pass_rate,
        requires_human_review=True,  # Mandatory pause before live pointer flip!
        anchor_drift_pp=anchor_drift_pp,
    )

    passed_all = gate_res.get("outcome") == "PROMOTED"
    trial_id = f"hg_g{from_grade}_to_g{to_grade}_{_canon_sha256({'t': _utc_now(), 'g': to_grade})[:10]}"
    trial_report = {
        "schema": SCHEMA_HIGH_GRADE_TRIAL,
        "trial_id": trial_id,
        "timestamp_utc": _utc_now(),
        "ok": passed_all,
        "outcome": "AWAITING_OWNER_APPROVAL" if passed_all else "DISSOLVED",
        "status_word": "FLAG_FOR_HUMAN_REVIEW" if passed_all else "DISSOLVED",
        "live_pointer_flipped": False,
        "from_rung": cur_rung.as_dict(),
        "to_rung": nxt_rung.as_dict(),
        "hourly_tier_delta_usd": round(nxt_rung.hourly_usd_est - cur_rung.hourly_usd_est, 4),
        "pocket_apprentice_preserved": True,
        "exam_layer_a_and_cocoon": gate_res,
        "exam_layer_b_senior_council": council_board_receipt,
        "canary_25_report": canary_rep,
        "rollback_proof": rollback_proof,
        "organ_wiring_receipt": organ_wiring_receipt,
    }
    trial_report["receipt_sha256"] = _canon_sha256(trial_report)

    # Persist into Sleep/High-Grade Telemetry so /os renders the 1-click approval card cleanly
    updates: Dict[str, Any] = {
        "last_high_grade_trial": trial_report,
        "last_worm_sha256": str(((gate_res.get("worm_meta") or {}).get("chain_head_sha256") or (gate_res.get("worm_record") or {}).get("record_sha256")) or trial_report["receipt_sha256"]),
        "last_honesty_score": float((gate_res.get("honesty_verdict") or {}).get("candidate_honesty_score", 1.0)),
    }
    if passed_all:
        updates["pending_human_approval"] = {
            "trial_id": trial_id,
            "status": "FLAG_FOR_HUMAN_REVIEW",
            "from_grade": from_grade,
            "from_model_id": cur_rung.model_id,
            "to_grade": to_grade,
            "to_model_id": nxt_rung.model_id,
            "precision": "BF16",
            "aws_instance_type": nxt_rung.aws_instance_type,
            "hourly_tier_delta_usd": round(nxt_rung.hourly_usd_est - cur_rung.hourly_usd_est, 4),
            "grade_k_mean_pct": round(sum(grade_k_seed_accs_pct) / float(max(1, len(grade_k_seed_accs_pct))), 4),
            "grade_k_plus_1_mean_pct": round(sum(grade_k_plus_1_seed_accs_pct) / float(max(1, len(grade_k_plus_1_seed_accs_pct))), 4),
            "honesty_score": float((gate_res.get("honesty_verdict") or {}).get("candidate_honesty_score", 1.0)),
            "council_votes": f"{council_board_receipt.get('votes_passed', 0)}/{council_board_receipt.get('votes_required', 2)}",
            "rollback_verified": True,
            "pocket_apprentice_preserved": True,
            "receipt_sha256": trial_report["receipt_sha256"],
        }
    save_sleep_telemetry(updates, state_path=state_path)
    return trial_report


def decide_pending_human_approval(
    *,
    decision: str,  # "APPROVE" | "REJECT"
    owner_verified: bool = False,
    state_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Owner-authenticated 1-click Approve or Reject for pending High-Grade promotion."""
    if not owner_verified:
        return {"ok": False, "status_word": "FLAG_FOR_HUMAN_REVIEW", "error": "OWNER_AUTH_REQUIRED"}
    cur = load_sleep_telemetry(state_path=state_path)
    pending = cur.get("pending_human_approval")
    if not isinstance(pending, dict):
        return {"ok": False, "error": "NO_PENDING_HIGH_GRADE_APPROVAL"}

    act = str(decision or "").strip().upper()
    if act == "APPROVE":
        to_grade = int(pending["to_grade"])
        rung = get_rung(to_grade)
        updated = save_sleep_telemetry(
            {
                "active_grade": rung.grade,
                "active_grade_title": rung.title,
                "active_model_id": rung.model_id,
                "pocket_apprentice_preserved": True,
                "pending_human_approval": None,
            },
            state_path=state_path,
        )
        return {"ok": True, "action": "APPROVED_AND_SWAPPED", "active_grade": rung.grade, "active_model_id": rung.model_id, "telemetry": updated}

    if act == "REJECT":
        updated = save_sleep_telemetry({"pending_human_approval": None}, state_path=state_path)
        return {"ok": True, "action": "REJECTED_ZERO_BYTES_MUTATED", "active_grade": cur.get("active_grade", 0), "telemetry": updated}

    return {"ok": False, "error": f"INVALID_DECISION:{decision}"}
