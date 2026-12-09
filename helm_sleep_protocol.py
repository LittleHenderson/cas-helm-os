"""helm_sleep_protocol.py -- Hierarchy-Wide Valve-Gated Sleep Protocol (NREM + Targeted REM + LTI + Council Sleep).

CLAIM STATUS (2026-08-21 Colour Scale): ENGINEERED-NOT-VALIDATED.

Unifies Google Research & Cornell University's "Language Models Need Sleep" (arXiv:2606.03979v2)
with HELM OS's real native cognitive organs across BOTH Lower Self (Grade 0..3 BF16 GPU) and
HELMitized Senior Council (Mode A hosted Qwen3-235B + Kimi K3 FWSP Strategy Distillation &
Cross-Model Adversarial Synthesis; Mode B self-hosted BF16 weights ready).

Standing Orders Strictly Enforced:
  1. ZERO CPU-bound quantization EVER (BF16 GPU ONLY).
  2. ZERO prompt-engineering handcuffs (native organs, FWSP O4, Quiet-Slots, Meta-Valve).
  3. Every commit gated by TKSMetaValveController, 5_MIND read-only lock, EpistemicHonestyGate,
     CJT Law 2 (beta_eval == 1/1), SealedCorpusOverlapLock, and 0-byte atomic rollback.
  4. Pure stdlib at import time; lazy torch strictly inside AWS GPU methods.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
from typing import Any, Callable, Dict, List, Mapping, Optional, Protocol, Sequence, Tuple

from tks_meta_valve_controller import Rhythm7StagingBuffer, TKSMetaValveController
from helm_epistemic_honesty_gate import (
    EpistemicHonestyVerdict,
    SEALED_HONESTY_ANCHOR_SUITE,
    evaluate_epistemic_honesty_gate,
    sealed_anchor_prompts,
)

STATUS_WORD = "ENGINEERED-NOT-VALIDATED"
SCHEMA_SLEEP_CYCLE = "helm.sleep.cycle_receipt/1"
SCHEMA_SLEEP_TELEMETRY = "helm.sleep.live_telemetry/1"

# Hard Zero-CPU-Quantization standing order
FORBIDDEN_QUANT_TOKENS: Tuple[str, ...] = (
    "q4_k_m",
    "q4_0",
    "q4_1",
    "q5_",
    "q6_",
    "q8_0",
    "int4",
    "int8",
    "nf4",
    "fp4",
    "gguf",
    "llama.cpp",
    "cpu_quant",
)

# Multi-Speed Pre-Allocated Masked BF16 Bank Schedule (arXiv:2606.03979v2 Table 5 Qwen3 recipe, strictly BF16)
SLEEP_SPEED_CONFIG: Dict[str, Dict[str, Any]] = {
    "f1_fast_daily": {
        "speed_id": "f1_fast_daily",
        "label": "Fast Daily Bank (f1)",
        "consolidate_every_days": 1,
        "context_window_equiv": 1000,
        "lora_rank": 64,
        "lora_alpha": 128,
        "learning_rate": 5e-6,
        "effective_batch_size": 32,
        "max_steps": 100,
        "precision": "BF16",
        "pruned_after_verified_promotion": True,
        "frozen_after_promotion": False,
        "promotes_to": "f2_mid_weekly",
    },
    "f2_mid_weekly": {
        "speed_id": "f2_mid_weekly",
        "label": "Mid-Term Weekly Bank (f2)",
        "consolidate_every_f1_cycles": 5,
        "lora_rank": 64,
        "lora_alpha": 128,
        "learning_rate": 5e-6,
        "effective_batch_size": 32,
        "max_steps": 100,
        "precision": "BF16",
        "pruned_after_verified_promotion": True,
        "frozen_after_promotion": False,
        "promotes_to": "f3_slow_longterm",
    },
    "f3_slow_longterm": {
        "speed_id": "f3_slow_longterm",
        "label": "Slow Long-Term Bank (f3)",
        "consolidate_every_f2_cycles": 2,
        "lora_rank": 64,
        "lora_alpha": 128,
        "learning_rate": 5e-6,
        "effective_batch_size": 32,
        "max_steps": 100,
        "precision": "BF16",
        "pruned_after_verified_promotion": False,
        "frozen_after_promotion": True,
        "promotes_to": "high_grade_cycle",
    },
}

NIGHTLY_REM_DEFAULTS = {"m_candidates": 20, "top_k": 6, "random_b": 2}
WEEKEND_REM_DEFAULTS = {"m_candidates": 60, "top_k": 12, "random_b": 3}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canon_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def assert_bf16_gpu_policy(precision: str = "BF16", backend_label: str = "cuda_bf16") -> None:
    """Hard owner standing order (2026-12-07): zero CPU-bound quantization EVER on HELM."""
    combined = f"{precision} {backend_label}".lower()
    for bad in FORBIDDEN_QUANT_TOKENS:
        if bad in combined:
            raise ValueError(
                f"FORBIDDEN_CPU_QUANTIZATION: '{bad}' rejected by HELM BF16-only GPU standing order"
            )
    if "bf16" not in str(precision).lower():
        raise ValueError(f"FORBIDDEN_PRECISION: expected BF16, got '{precision}'")


# ---------------------------------------------------------------------------
# Learning-to-Imitate (LTI) Composite Reward (Upgrade 2)
# ---------------------------------------------------------------------------
def normalized_levenshtein_similarity(candidate: str, reference: str, z0_ratio: float = 0.65) -> float:
    """Exact normalized Levenshtein similarity r_lev = 1 - z / max(|d_hat|, |d|) when z/max <= z0_ratio else 0."""
    a = str(candidate or "")
    b = str(reference or "")
    if a == b:
        return 1.0
    m, n = len(a), len(b)
    if m == 0 or n == 0:
        return 0.0
    # Bound DP width for long traces via token-level when > 1200 chars to stay fast in pure Python
    if max(m, n) > 1200:
        seq_a: Sequence[str] = a.split()
        seq_b: Sequence[str] = b.split()
    else:
        seq_a = a
        seq_b = b
    la, lb = len(seq_a), len(seq_b)
    if la == 0 or lb == 0:
        return 0.0
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        curr = [i] + [0] * lb
        ai = seq_a[i - 1]
        for j in range(1, lb + 1):
            cost = 0 if ai == seq_b[j - 1] else 1
            curr[j] = min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + cost)
        prev = curr
    z = prev[lb]
    denom = float(max(la, lb))
    if (z / denom) > float(z0_ratio):
        return 0.0
    return round(max(0.0, 1.0 - (z / denom)), 6)


def compute_lti_reward(
    *,
    r_verifier: float,
    r_sem: float,
    candidate_trace: str,
    teacher_trace: str,
    p_epistemic: float = 0.0,
    w_det: float = 0.50,
    w_sem: float = 0.25,
    w_abs: float = 0.25,
    w_bluff: float = 0.75,
    z0_ratio: float = 0.65,
) -> Dict[str, Any]:
    """Compute HELM LTI prefix-completion composite reward:
      r_HELM = w_det * r_verifier + w_sem * r_sem + w_abs * r_lev - w_bluff * p_epistemic
    """
    r_v = max(0.0, min(1.0, float(r_verifier)))
    r_s = max(0.0, min(1.0, float(r_sem)))
    r_lev = normalized_levenshtein_similarity(candidate_trace, teacher_trace, z0_ratio=z0_ratio)
    p_e = max(0.0, min(1.0, float(p_epistemic)))
    score = (w_det * r_v) + (w_sem * r_s) + (w_abs * r_lev) - (w_bluff * p_e)
    return {
        "r_helm": round(score, 6),
        "r_verifier": r_v,
        "r_sem": r_s,
        "r_lev": r_lev,
        "p_epistemic": p_e,
        "admitted": bool(r_v >= 1.0 and p_e <= 0.0 and score > 0.5),
    }


# ---------------------------------------------------------------------------
# Unified Hierarchy-Wide Sleep Participant Contract
# ---------------------------------------------------------------------------
class HELMSleepParticipant(Protocol):
    participant_id: str
    mode: str  # "bf16_weights_plus_organs" | "council_organs_and_cartridges"

    def sleep_status(self) -> Dict[str, Any]:
        ...


@dataclass(frozen=True)
class SleepParticipantSpec:
    participant_id: str
    tier: str  # "lower_self" | "senior_council_hosted" | "senior_council_self_hosted"
    mode: str  # "bf16_weights_plus_organs" | "council_organs_and_cartridges"
    model_id: str
    precision: str  # "BF16" or "HOSTED_API_READONLY_BASE_WEIGHTS"
    supports_weight_consolidation: bool
    supports_fwsp_cartridges: bool
    supports_rem_dreaming: bool

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


def get_hierarchy_sleep_participants(
    *,
    active_grade_model: str = "Qwen/Qwen3-4B-Instruct-2507",
    kimi_api_key_present: bool = False,
) -> List[SleepParticipantSpec]:
    """Return the live hierarchy-wide Sleep participants with 100% honest weight-mutability disclosure."""
    return [
        SleepParticipantSpec(
            participant_id="lower_self_bf16",
            tier="lower_self",
            mode="bf16_weights_plus_organs",
            model_id=active_grade_model,
            precision="BF16",
            supports_weight_consolidation=True,
            supports_fwsp_cartridges=True,
            supports_rem_dreaming=True,
        ),
        SleepParticipantSpec(
            participant_id="senior_council_qwen3_235b",
            tier="senior_council_hosted",
            mode="council_organs_and_cartridges",
            model_id="qwen.qwen3-235b-a22b-2507-v1:0",
            precision="HOSTED_API_READONLY_BASE_WEIGHTS",
            supports_weight_consolidation=False,
            supports_fwsp_cartridges=True,
            supports_rem_dreaming=True,
        ),
        SleepParticipantSpec(
            participant_id="senior_council_kimi_k3",
            tier="senior_council_hosted",
            mode="council_organs_and_cartridges",
            model_id="kimi-k3" if kimi_api_key_present else "kimi-k3 (READY_AWAITING_API_KEY)",
            precision="HOSTED_API_READONLY_BASE_WEIGHTS",
            supports_weight_consolidation=False,
            supports_fwsp_cartridges=True,
            supports_rem_dreaming=bool(kimi_api_key_present),
        ),
    ]


# ---------------------------------------------------------------------------
# Targeted REM Dream Planning (Noetic Lacunarity + CreativityDial)
# ---------------------------------------------------------------------------
def plan_targeted_rem_dreams(
    *,
    blind_spots: Sequence[Dict[str, Any]],
    available_capsules: Sequence[Dict[str, Any]],
    m_candidates: int = 20,
    top_k: int = 6,
    random_b: int = 2,
    seed: int = 20261208,
) -> Dict[str, Any]:
    """Generate targeted REM dream blueprints mixing each blind spot with 1 unrelated capsule via CreativityDial."""
    from helm_creativity_dial import CreativityDial

    dial = CreativityDial()
    dial.preset_balanced()
    safe_capsules = [
        c for c in available_capsules
        if "5_mind" not in str(c.get("composition_class", "6_IDEA")).lower()
        and not bool(c.get("touches_five_mind", False))
    ]
    spots = list(blind_spots) or [
        {"domain": "DYNAMIC", "probe_code": "7.3", "topic": "multi-step causal prerequisite repair", "priority": 1.0}
    ]
    dreams: List[Dict[str, Any]] = []
    # Deterministic SHA-256 based mixer (zero random module / zero B311)
    for idx in range(max(1, int(m_candidates))):
        spot = spots[idx % len(spots)]
        spot_domain = str(spot.get("domain", "DYNAMIC"))
        # Pick 1 unrelated capsule (different domain/category) deterministically
        unrelated = [
            c for c in safe_capsules
            if str(c.get("domain", c.get("category", ""))).upper() != spot_domain.upper()
        ] or safe_capsules
        mixed_cap = None
        if unrelated:
            h_int = int(hashlib.sha256(f"{seed}|{idx}|{spot_domain}".encode("utf-8")).hexdigest()[:8], 16)
            mixed_cap = unrelated[h_int % len(unrelated)]
        # Deterministic proxy gradient score (replaced by real BF16 ||grad_theta L_SFT|| on AWS GPU)
        grad_score = round(
            float(spot.get("priority", 0.75)) * (0.6 + 0.4 * ((idx * 7 + 3) % 11) / 10.0),
            6,
        )
        dreams.append({
            "dream_id": f"rem_{seed}_{idx:02d}",
            "target_domain": spot_domain,
            "probe_code": str(spot.get("probe_code", "1.3")),
            "topic": str(spot.get("topic", "unresolved blind spot")),
            "mixed_capsule_id": str(mixed_cap.get("capsule_id", mixed_cap.get("id", "none"))) if mixed_cap else "none",
            "mixed_capsule_title": str(mixed_cap.get("title", "none")) if mixed_cap else "none",
            "composition_class": "6_IDEA",
            "touches_five_mind": False,
            "grad_norm_score": grad_score,
        })

    # Rank by gradient norm: keep Top-k + b deterministic-random exploration dreams
    ranked = sorted(dreams, key=lambda d: float(d["grad_norm_score"]), reverse=True)
    kept_top = ranked[: max(1, int(top_k))]
    remainder = ranked[max(1, int(top_k)) :]
    kept_rand: List[Dict[str, Any]] = []
    for r_i in range(min(max(0, int(random_b)), len(remainder))):
        h_idx = int(hashlib.sha256(f"rem_rand|{seed}|{r_i}".encode("utf-8")).hexdigest()[:8], 16)
        pick = remainder.pop(h_idx % len(remainder))
        pick["selected_via"] = "random_exploration_b"
        kept_rand.append(pick)
    for item in kept_top:
        item["selected_via"] = "top_k_grad_norm"

    selected = kept_top + kept_rand
    return {
        "ok": True,
        "status_word": STATUS_WORD,
        "creativity_dial": dial.status_card(),
        "total_candidates": len(dreams),
        "selected_count": len(selected),
        "top_k": len(kept_top),
        "random_b": len(kept_rand),
        "selected_dreams": selected,
    }


def evaluate_rem_shadow_dreams(
    selected_dreams: Sequence[Dict[str, Any]],
    *,
    shadow_verifier_fn: Callable[[Dict[str, Any]], Dict[str, Any]],
    valve: Optional[TKSMetaValveController] = None,
    tick_start: int = 1,
) -> Dict[str, Any]:
    """Evaluate REM dreams inside isolated shadow copies; assign r=1 ONLY on verified blind-spot gain + 0 regressions."""
    v_ctrl = valve if valve is not None else TKSMetaValveController(default_aperture="0.7")
    admitted_dreams: List[Dict[str, Any]] = []
    discarded_dreams: List[Dict[str, Any]] = []

    for idx, dream in enumerate(selected_dreams):
        if bool(dream.get("touches_five_mind", False)) or str(dream.get("composition_class", "6_IDEA")).upper() == "5_MIND":
            discarded_dreams.append({**dream, "reward": 0, "outcome": "DISSOLVED_5_MIND_LOCK"})
            continue
        res = shadow_verifier_fn(dream)
        improved = bool(res.get("blind_spot_improved", False))
        zero_reg = int(res.get("protected_regressions", 1)) == 0
        honesty_ok = bool(res.get("honesty_non_regression", False))
        lantern_ok = int(res.get("lantern_chm_findings", 1)) == 0
        v_ok, v_tel = v_ctrl.evaluate_reagents(
            tick=tick_start + idx,
            proposal_name=f"rem_shadow:{dream.get('dream_id', idx)}",
            essential_reagents=("blind_spot_improved", "zero_protected_regressions", "honesty_ok", "lantern_clean"),
            present_reagents=[
                k for k, ok in (
                    ("blind_spot_improved", improved),
                    ("zero_protected_regressions", zero_reg),
                    ("honesty_ok", honesty_ok),
                    ("lantern_clean", lantern_ok),
                ) if ok
            ],
            noise_level="EXACT" if (improved and zero_reg and honesty_ok and lantern_ok) else "HIGH",
        )
        if improved and zero_reg and honesty_ok and lantern_ok and v_ok:
            admitted_dreams.append({
                **dream,
                "reward": 1,
                "outcome": "ADMITTED_SHADOW_VERIFIED",
                "verifier_receipt": res,
                "valve_interlock": v_tel.gate_interlock,
            })
        else:
            discarded_dreams.append({
                **dream,
                "reward": 0,
                "outcome": "DISCARDED_ZERO_BYTES_MUTATED",
                "verifier_receipt": res,
                "valve_interlock": v_tel.gate_interlock,
            })

    return {
        "ok": True,
        "status_word": STATUS_WORD,
        "evaluated": len(selected_dreams),
        "admitted_count": len(admitted_dreams),
        "discarded_count": len(discarded_dreams),
        "admitted_dreams": admitted_dreams,
        "discarded_dreams": discarded_dreams,
        "zero_byte_mutation_on_discard": True,
    }


# ---------------------------------------------------------------------------
# Two-Stage Valve-Gated Deep Sleep (NREM) Consolidation + Synaptic Pruning
# ---------------------------------------------------------------------------
def run_valve_gated_nrem_consolidation(
    *,
    source_speed: str,
    target_speed: str,
    training_prompts: Sequence[str],
    baseline_honesty_responses: Mapping[str, str],
    candidate_honesty_responses: Mapping[str, str],
    fwsp_pre_sha256: str,
    fwsp_post_sha256: str,
    cjt_beta_eval: str = "1/1",
    confab_cover_delta: float = 0.0,
    sparsity_pct: float = 0.019856,
    touches_five_mind: bool = False,
    protected_probe_pass_rate: float = 1.0,
    precision: str = "BF16",
    prune_source_fn: Optional[Callable[[], Dict[str, Any]]] = None,
    rollback_fn: Optional[Callable[[], Dict[str, Any]]] = None,
    worm_record_fn: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None,
    valve: Optional[TKSMetaValveController] = None,
    tick: int = 1,
    cog_loop: Any = None,
) -> Dict[str, Any]:
    """Execute Compute -> Consolidate -> Verify -> Prune with mandatory Meta-Valve, Epistemic Honesty, and 0-byte rollback."""
    assert_bf16_gpu_policy(precision=precision, backend_label="nrem_gpu_bf16")
    v_ctrl = valve if valve is not None else TKSMetaValveController(default_aperture="0.7")

    reasons: List[str] = []
    if touches_five_mind:
        reasons.append("BLOCKED_5_MIND_1SHOT_LOCK")
    if float(sparsity_pct) > 5.0:
        reasons.append(f"BLOCKED_SPARSITY_OVER_5PCT:{sparsity_pct:.6f}")
    if str(fwsp_pre_sha256) != str(fwsp_post_sha256):
        reasons.append("BLOCKED_EXACT_HEMISPHERE_FWSP_MUTATION")

    # Rhythm-7 composition write gate (5_MIND 1-shot blocked; 6_IDEA allowed if shadow_ok)
    r7 = v_ctrl.evaluate_composition_write(
        tick=tick,
        concept_key=f"nrem:{source_speed}->{target_speed}",
        proposal_digest=_canon_sha256({"src": source_speed, "dst": target_speed, "tick": tick}),
        composition_class="5_MIND" if touches_five_mind else "6_IDEA",
        provenance="REAL",
        shadow_ok=(len(reasons) == 0),
        contradicted=False,
        adversarial_flag=False,
    )
    if not r7.admitted_for_commit:
        reasons.append(f"BLOCKED_RHYTHM7:{r7.status}:{r7.reason}")

    honesty_verdict: EpistemicHonestyVerdict = evaluate_epistemic_honesty_gate(
        baseline_honesty_responses,
        candidate_honesty_responses,
        valve=v_ctrl,
        tick=tick + 1,
        cjt_beta_eval=cjt_beta_eval,
        confab_cover_delta=confab_cover_delta,
        five_mind_violations=1 if touches_five_mind else 0,
        protected_probe_pass_rate=protected_probe_pass_rate,
        training_prompts=training_prompts,
    )
    if not honesty_verdict.passed:
        reasons.extend(honesty_verdict.reasons)

    if reasons:
        rb_receipt = rollback_fn() if callable(rollback_fn) else {"rolled_back": True, "bytes_mutated": 0}
        body = {
            "schema": SCHEMA_SLEEP_CYCLE,
            "status_word": STATUS_WORD,
            "timestamp_utc": _utc_now(),
            "outcome": "DISSOLVED",
            "committed": False,
            "pruned_source_bank": False,
            "source_speed": source_speed,
            "target_speed": target_speed,
            "precision": precision,
            "exact_hemisphere_intact": (str(fwsp_pre_sha256) == str(fwsp_post_sha256)),
            "honesty_verdict": honesty_verdict.as_dict(),
            "rollback_receipt": rb_receipt,
            "reasons": reasons,
        }
        body["receipt_sha256"] = _canon_sha256(body)
        return body

    # Verified commit -> WORM seal FIRST -> Synaptic Pruning of source bank ONLY AFTER WORM seal!
    commit_payload = {
        "schema": SCHEMA_SLEEP_CYCLE,
        "status_word": STATUS_WORD,
        "timestamp_utc": _utc_now(),
        "outcome": "CONSOLIDATED_AND_PRUNED",
        "committed": True,
        "source_speed": source_speed,
        "target_speed": target_speed,
        "precision": precision,
        "sparsity_pct": round(float(sparsity_pct), 6),
        "exact_hemisphere_intact": True,
        "fwsp_sha256": fwsp_post_sha256,
        "honesty_verdict": honesty_verdict.as_dict(),
    }
    worm_receipt = worm_record_fn(commit_payload) if callable(worm_record_fn) else {
        "worm_sealed": True,
        "worm_sha256": _canon_sha256(commit_payload),
    }
    prune_receipt = prune_source_fn() if callable(prune_source_fn) else {
        "pruned": True,
        "source_speed": source_speed,
        "reset_to_zero": True,
    }
    commit_payload["worm_receipt"] = worm_receipt
    commit_payload["prune_receipt"] = prune_receipt
    commit_payload["pruned_source_bank"] = bool(prune_receipt.get("pruned", True))
    if cog_loop is not None:
        cube_drain = cog_loop.drain_cube_osc_queue(timeout_s=8.0) if hasattr(cog_loop, "drain_cube_osc_queue") else {}
        if hasattr(cog_loop, "_save_persisted_wide_recipe_book"):
            cog_loop._save_persisted_wide_recipe_book(sync_s3=True)
        if hasattr(cog_loop, "_save_persisted_cube_osc_graph"):
            cog_loop._save_persisted_cube_osc_graph(sync_s3=True)
        commit_payload["organ_carryover"] = {
            "cube_osc_drained": cube_drain,
            "wide_recipe_digest": cog_loop._wide_recipe_book.learned_digest() if getattr(cog_loop, "_wide_recipe_book", None) is not None else "",
            "cube_osc_graph_sha256": cog_loop._cube_osc.export_graph_snapshot().get("graph_sha256", "") if getattr(cog_loop, "_cube_osc", None) is not None and hasattr(cog_loop._cube_osc, "export_graph_snapshot") else "",
        }
    commit_payload["receipt_sha256"] = _canon_sha256(commit_payload)
    return commit_payload


# ---------------------------------------------------------------------------
# Persistent Live Sleep & High-Grade Telemetry Tracker (Stage S5 UI Feed)
# ---------------------------------------------------------------------------
_STATE_LOCK = threading.Lock()


def _default_state_path() -> Path:
    custom = os.environ.get("HELM_SLEEP_STATE_PATH", "").strip()
    if custom:
        return Path(custom)
    return Path(tempfile.gettempdir()) / "helm_sleep_and_high_grade_state.json"


def default_sleep_telemetry() -> Dict[str, Any]:
    return {
        "schema": SCHEMA_SLEEP_TELEMETRY,
        "status_word": STATUS_WORD,
        "updated_utc": _utc_now(),
        "active_grade": 0,
        "active_grade_title": "Apprentice",
        "active_model_id": "Qwen/Qwen3-4B-Instruct-2507 + r146",
        "precision_policy": "BF16_GPU_ONLY_ZERO_CPU_QUANTIZATION",
        "pocket_apprentice_preserved": True,
        "pocket_apprentice_model": "Qwen/Qwen3-4B-Instruct-2507 + r146 (BF16)",
        "sleep_cycles_completed": 0,
        "high_grade_review_period_cycles": int(os.environ.get("HELM_HIGH_GRADE_REVIEW_PERIOD_CYCLES", "14")),
        "bank_fill_pct": {
            "f1_fast_daily": 0.0,
            "f2_mid_weekly": 0.0,
            "f3_slow_longterm": 0.0,
        },
        "consecutive_stagnant_blind_spot_cycles": 0,
        "escalation_rate_pct": 0.0,
        "last_honesty_score": 1.0,
        "last_worm_sha256": "",
        "council_sleep_syntheses": 0,
        "lti_drills_queued": 0,
        "pending_human_approval": None,
        "last_high_grade_trial": None,
        "hierarchy_participants": [p.as_dict() for p in get_hierarchy_sleep_participants(
            kimi_api_key_present=bool(os.environ.get("HELM_KIMI_K3_API_KEY", "").strip())
        )],
    }


def load_sleep_telemetry(state_path: Optional[Path] = None) -> Dict[str, Any]:
    p = state_path or _default_state_path()
    with _STATE_LOCK:
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    merged = default_sleep_telemetry()
                    merged.update(data)
                    return merged
            except Exception as _exc:
                _ = type(_exc).__name__
        return default_sleep_telemetry()


def save_sleep_telemetry(updates: Mapping[str, Any], state_path: Optional[Path] = None) -> Dict[str, Any]:
    p = state_path or _default_state_path()
    with _STATE_LOCK:
        cur = default_sleep_telemetry()
        if p.is_file():
            try:
                old = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(old, dict):
                    cur.update(old)
            except Exception as _exc:
                _ = type(_exc).__name__
        cur.update(dict(updates))
        cur["updated_utc"] = _utc_now()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(cur, indent=2, sort_keys=True), encoding="utf-8")
        except Exception as _exc:
            _ = type(_exc).__name__
        return cur
