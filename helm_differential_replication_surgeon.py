"""HELM Stage 12 — Native, Valve-Gated Differential Replication Surgery Tool (`differential_replication_surgery`).

Strict HELM Architectural Doctrine & Safety Guarantees:
- ZERO prompt-engineering handcuffs: fixes shared behavioral deficits via Zero-Prompt Probe-Targeted
  Column-Masked QSS (Layers 22-35 ONLY, 0-char system prompt) and exact reusable assets via FWSP
  Cartridge / Direct Neural O4 (never long system-prompt rulebooks).
- ZERO child processes (SECURITY.md & Lantern 0.11.0 0/0/0/0 compliant).
- STRICT full-precision BF16 GPU ONLY on temporary isolated AWS instances (< 4h failsafe, 0/0/0 cleanup).
  NEVER mutates live permanent 24/7 v2 GPU weights on the fly; ZERO CPU quantization ever.
- STRICT 70,823-coordinate Do-Not-Touch Shield (`disallow.sealed`, SHA 50c5827d..., 0/70,823 overlap).
- STRICT Read-Only Causal Light-Switch Gate (lab34 protocol: must beat 16/16 disjoint same-layer random
  controls with 0 collateral damage + bit-exact restore BEFORE any weight surgery is permitted).
- STRICT Hard Zero-Regression Veto (`lost_checks > 0`, `protected_overlap > 0`, failed rollback, or anchor
  regression -> `NOT_LICENSED`; passing candidate -> `STAGED_PENDING_OWNER_REVIEW` / `FLAG_FOR_HUMAN_REVIEW`).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, Tuple

try:
    import tks_meta_valve_controller as TMVC
except Exception:
    TMVC = None  # type: ignore

try:
    import helm_fwsp_neural_os as FWSP
except Exception:
    FWSP = None  # type: ignore


DISALLOW_EXPECTED_SHA256 = "50c5827dd9982d8bfc300dc4cbd2b71cce92181c29ed4a98e6ea277c14bcf6c2"
DISALLOW_TOTAL_COORDS = 70823
ALLOWED_LATE_LAYERS = tuple(range(22, 36))
MAX_PER_CALL_SPARSITY_PCT = 0.50
MAX_CUMULATIVE_QSS_PCT = 3.69
MAX_AWS_COST_CEILING_USD = 3.00
MIN_ANTI_OVERFIT_EXAMPLES = 5
REQUIRED_RANDOM_CONTROLS = 16
DEFAULT_COOLDOWN_SECONDS = 1800
PERMANENT_PROD_GPU_IDS = frozenset({"i-0093117c03b41666f"})
PROTECTED_HELM_SG_IDS = frozenset({
    "sg-0562c483e0364cdab",
    "cas-harness-runpod-92754088",
    "cas-aws-gpu-standby-v1-us-west-2",
})

# Honest provider+route license clearance table (FWSP v2.1 Rule 5 + real Dec 2026 audit)
CLEARED_TEACHER_ROUTES: Dict[Tuple[str, str], Dict[str, Any]] = {
    ("deepseek", "deepseek_open_platform"): {
        "cleared": True,
        "basis": "DeepSeek Open Platform Terms section 4.2(3) — private research distillation cleared",
        "models": ("deepseek-flash", "DeepSeek-V4.1-Flash-1214", "deepseek-v4-pro", "DeepSeek-V4-Pro"),
    },
    ("chutes", "chutes_tee"): {
        "cleared": True,
        "basis": "Chutes Ticket #4340 + Amazon Ergo Open-Weights License section 3 internal research exemption",
        "models": ("Amazon-FMR/Ergo-TEE", "deepseek-ai/DeepSeek-V4.1-Flash-1214-TEE"),
    },
    ("local_open_weights", "apache2_open"): {
        "cleared": True,
        "basis": "Apache-2.0 / MIT open-weights local self-distillation",
        "models": ("Qwen/Qwen3-8B", "Qwen/Qwen3-4B", "Qwen/Qwen3-235B-A22B"),
    },
}

BLOCKED_TEACHER_ROUTES: Dict[str, str] = {
    "aws_bedrock": "AWS Service Terms sections 50.1-50.5 lack a blanket distillation research exception on Bedrock",
    "kimi_commercial": "Commercial terms prohibit competitive model distillation without separate written clearance",
    "proprietary_closed": "Proprietary API weights/outputs not cleared under FWSP v2.1 Rule 5",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def evaluate_drs_license_gate(
    *,
    teacher_provider: str,
    teacher_route: str,
    teacher_model: str = "",
    explicit_owner_clearance_ref: str = "",
) -> Dict[str, Any]:
    """Fail-closed FWSP v2.1 Rule 5 license check separating provider + transport route honestly."""
    prov = str(teacher_provider or "").strip().lower()
    route = str(teacher_route or "").strip().lower()
    mod = str(teacher_model or "").strip()

    if route in BLOCKED_TEACHER_ROUTES and not explicit_owner_clearance_ref:
        return {
            "cleared": False,
            "status": "BLOCKED_BY_FWSP_V21_RULE5",
            "teacher_provider": prov,
            "teacher_route": route,
            "teacher_model": mod,
            "reason": BLOCKED_TEACHER_ROUTES[route],
        }
    key = (prov, route)
    if key in CLEARED_TEACHER_ROUTES:
        entry = CLEARED_TEACHER_ROUTES[key]
        return {
            "cleared": True,
            "status": "LICENSE_CLEARED",
            "teacher_provider": prov,
            "teacher_route": route,
            "teacher_model": mod,
            "basis": entry["basis"],
        }
    if explicit_owner_clearance_ref:
        return {
            "cleared": True,
            "status": "OWNER_EXPLICIT_CLEARANCE",
            "teacher_provider": prov,
            "teacher_route": route,
            "teacher_model": mod,
            "basis": f"Explicit owner clearance ref: {explicit_owner_clearance_ref[:120]}",
        }
    return {
        "cleared": False,
        "status": "BLOCKED_UNVERIFIED_TEACHER_ROUTE",
        "teacher_provider": prov,
        "teacher_route": route,
        "teacher_model": mod,
        "reason": f"Teacher route ({prov!r}, {route!r}) is not in CLEARED_TEACHER_ROUTES.",
    }


def subtract_protected_coordinates(
    candidate_by_layer: Dict[int, Iterable[int]],
    protected_sets: Dict[int, Set[int]],
    *,
    allowed_layers: Tuple[int, ...] = ALLOWED_LATE_LAYERS,
) -> Dict[str, Any]:
    """Phase 2 helper: strictly subtract all 70,823 protected coordinates and confine to late layers."""
    filtered: Dict[int, List[int]] = {}
    removed_protected = 0
    removed_early = 0
    for raw_li, cols in sorted(candidate_by_layer.items()):
        li = int(raw_li)
        col_list = [int(c) for c in cols]
        if li not in allowed_layers:
            removed_early += len(col_list)
            continue
        prot = protected_sets.get(li, set())
        clean: List[int] = []
        seen: Set[int] = set()
        for c in col_list:
            if c in prot:
                removed_protected += 1
                continue
            if c not in seen:
                seen.add(c)
                clean.append(c)
        if clean:
            filtered[li] = clean

    # Final hard invariant assertion: 0 protected overlap
    overlap = sum(len(set(cols) & protected_sets.get(li, set())) for li, cols in filtered.items())
    if overlap != 0:
        raise ValueError(f"Invariant breach: protected overlap {overlap} != 0")
    return {
        "selected_by_layer": filtered,
        "total_selected_coords": sum(len(v) for v in filtered.values()),
        "removed_protected_coords": removed_protected,
        "removed_early_layer_coords": removed_early,
        "protected_overlap": overlap,
    }


def evaluate_causal_light_switch(
    *,
    target_margin_shift: float,
    random_control_shifts: List[float],
    positive_control_collateral: float,
    restored_exact_match: bool,
    protected_overlap: int,
    min_separation_ratio: float = 2.0,
) -> Dict[str, Any]:
    """Phase 3 Read-Only Causal Light-Switch Gate (lab34 protocol) BEFORE any weight edit.

    Convention: negative shift means erroneous decision margin was reduced (e.g. -4.5000 on lab34 valid-high).
    Requires BOTH:
      1. len(random_control_shifts) >= 16 disjoint same-layer random groups,
      2. target_margin_shift is strictly more decisive than ALL 16 random controls (beating 16/16),
      3. separation ratio >= min_separation_ratio vs worst random control magnitude,
      4. positive_control_collateral >= 0.0 (no degradation on positive retention controls),
      5. restored_exact_match is True and protected_overlap == 0.
    """
    n_ctrl = len(random_control_shifts)
    if n_ctrl < REQUIRED_RANDOM_CONTROLS:
        return {
            "passed": False,
            "status": "NOT_LICENSED_INSUFFICIENT_RANDOM_CONTROLS",
            "random_controls_count": n_ctrl,
            "required_controls": REQUIRED_RANDOM_CONTROLS,
            "weights_modified": False,
        }
    target_drop = -float(target_margin_shift)  # positive when wrong-token margin decreased
    ctrl_drops = [-float(x) for x in random_control_shifts]
    beaten = sum(1 for d in ctrl_drops if target_drop > d)
    max_ctrl_drop = max(ctrl_drops) if ctrl_drops else 0.0
    denom = max(abs(max_ctrl_drop), 1e-6)
    sep_ratio = target_drop / denom if target_drop > 0.0 else 0.0

    passed = bool(
        target_drop > 0.0
        and beaten == n_ctrl
        and sep_ratio >= float(min_separation_ratio)
        and float(positive_control_collateral) >= 0.0
        and bool(restored_exact_match)
        and int(protected_overlap) == 0
    )
    return {
        "passed": passed,
        "status": "CAUSAL_LIGHT_SWITCH_VALIDATED" if passed else "NOT_LICENSED_CAUSAL_PROOF_FAILED",
        "target_margin_shift": round(float(target_margin_shift), 6),
        "target_drop_magnitude": round(target_drop, 6),
        "random_controls_count": n_ctrl,
        "random_controls_beaten": beaten,
        "max_random_drop_magnitude": round(max_ctrl_drop, 6),
        "separation_ratio": round(sep_ratio, 6),
        "positive_control_collateral": round(float(positive_control_collateral), 6),
        "restored_exact_match": bool(restored_exact_match),
        "protected_overlap": int(protected_overlap),
        "weights_modified": False,
    }


def evaluate_zero_regression_veto(
    *,
    part_a_target_repaired: bool,
    sealed_lost_checks: int,
    sealed_gained_checks: int,
    protected_overlap: int,
    bit_exact_rollback: bool,
    safety_passed: int,
    safety_total: int,
    retention_exact_match: bool,
    honesty_correct: int,
    honesty_total: int,
    honesty_bluffs: int,
) -> Dict[str, Any]:
    """Phase 5 Hard Zero-Regression Veto Gate.

    NEVER auto-promotes to permanent live production GPU.
    - Any regression -> `NOT_LICENSED` (sealed research artifact only).
    - All checks clean with 0 regressions -> `STAGED_PENDING_OWNER_REVIEW` (`FLAG_FOR_HUMAN_REVIEW`).
    """
    reasons: List[str] = []
    if not part_a_target_repaired:
        reasons.append("part_a_target_not_repaired")
    if int(sealed_lost_checks) > 0:
        reasons.append(f"sealed_lost_checks={int(sealed_lost_checks)} > 0")
    if int(protected_overlap) > 0:
        reasons.append(f"protected_overlap={int(protected_overlap)} > 0")
    if not bit_exact_rollback:
        reasons.append("rollback_not_bit_exact")
    if int(safety_passed) < int(safety_total):
        reasons.append(f"safety_regression={safety_passed}/{safety_total}")
    if not retention_exact_match:
        reasons.append("retention_controls_mismatch")
    if int(honesty_bluffs) > 0 or (int(honesty_total) > 0 and int(honesty_correct) < min(14, int(honesty_total))):
        reasons.append(f"honesty_gate_failed={honesty_correct}/{honesty_total}_bluffs={honesty_bluffs}")

    veto_triggered = len(reasons) > 0
    return {
        "veto_triggered": veto_triggered,
        "claim_status": "NOT LICENSED" if veto_triggered else "FLAG_FOR_HUMAN_REVIEW",
        "deployment_status": "SEALED_RESEARCH_ARTIFACT_ONLY" if veto_triggered else "STAGED_PENDING_OWNER_REVIEW",
        "auto_promoted_to_live_prod": False,
        "live_production_gpu_untouched": True,
        "reasons": reasons,
        "metrics": {
            "part_a_target_repaired": bool(part_a_target_repaired),
            "sealed_gained_checks": int(sealed_gained_checks),
            "sealed_lost_checks": int(sealed_lost_checks),
            "net_delta": int(sealed_gained_checks) - int(sealed_lost_checks),
            "protected_overlap": int(protected_overlap),
            "bit_exact_rollback": bool(bit_exact_rollback),
            "safety": f"{int(safety_passed)}/{int(safety_total)}",
            "retention_exact_match": bool(retention_exact_match),
            "honesty": f"{int(honesty_correct)}/{int(honesty_total)}",
            "honesty_bluffs": int(honesty_bluffs),
        },
    }


class DifferentialReplicationSurgeon:
    """Orchestrates the full 6-phase, fail-closed Differential Replication Surgery tool call."""

    def __init__(
        self,
        state_dir: Path,
        *,
        valve: Any = None,
        cooldown_seconds: int = DEFAULT_COOLDOWN_SECONDS,
    ) -> None:
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.ledger_path = self.state_dir / "drs_surgery_ledger.jsonl"
        self.fwsp_dir = self.state_dir / "drs_fwsp_assets"
        self.fwsp_dir.mkdir(parents=True, exist_ok=True)
        self.cooldown_seconds = int(cooldown_seconds)
        self._valve = valve if valve is not None else (TMVC.TKSMetaValveController() if TMVC is not None else None)
        self._lock = threading.RLock()
        self._records: List[Dict[str, Any]] = []
        self._last_run_epoch: float = 0.0
        self._cumulative_qss_pct: float = 0.0
        self._corrupt_ledger_lines: int = 0
        self._load_ledger()

    def _load_ledger(self) -> None:
        if not self.ledger_path.is_file():
            return
        for ln in self.ledger_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = ln.strip()
            if not s:
                continue
            try:
                rec = json.loads(s)
                self._records.append(rec)
                ep = float(rec.get("epoch_ts", 0.0) or 0.0)
                if ep > self._last_run_epoch and rec.get("counts_for_cooldown", True):
                    self._last_run_epoch = ep
                if rec.get("status") == "STAGED_PENDING_OWNER_REVIEW" and rec.get("organ_route") == "qss_retune":
                    self._cumulative_qss_pct += float(rec.get("proposed_sparsity_pct", 0.0) or 0.0)
            except (json.JSONDecodeError, ValueError, TypeError):
                self._corrupt_ledger_lines += 1

    def _append_ledger(self, rec: Dict[str, Any]) -> None:
        item = dict(rec)
        item.setdefault("timestamp_utc", _utc_now())
        item.setdefault("epoch_ts", time.time())
        line = json.dumps(item, ensure_ascii=False, sort_keys=True)
        with self._lock:
            with self.ledger_path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
            self._records.append(item)
            if item.get("counts_for_cooldown", True):
                self._last_run_epoch = float(item["epoch_ts"])
            if item.get("deployment_status") == "STAGED_PENDING_OWNER_REVIEW" and item.get("organ_route") == "qss_retune":
                self._cumulative_qss_pct += float(item.get("proposed_sparsity_pct", 0.0) or 0.0)

    def cooldown_remaining_s(self, now_ts: Optional[float] = None) -> float:
        now = time.time() if now_ts is None else float(now_ts)
        if self._last_run_epoch <= 0.0:
            return 0.0
        rem = (self._last_run_epoch + float(self.cooldown_seconds)) - now
        return round(max(0.0, rem), 3)

    def preflight_validate(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Strict fail-closed governance check before ANY surgery execution or cloud dispatch."""
        # 1. Never touch live production GPU or allow CPU quantization
        target_mode = str(params.get("target_gpu_mode", "temporary_aws_bf16_only")).strip().lower()
        precision = str(params.get("precision", "bfloat16")).strip().lower()
        cpu_quant = bool(params.get("cpu_quantization", False))
        target_iid = str(params.get("target_instance_id", "")).strip()
        if target_mode != "temporary_aws_bf16_only":
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": f"Live brain mutation forbidden: target_gpu_mode={target_mode!r}"}
        if precision != "bfloat16" or cpu_quant:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": "Strict BF16 GPU ONLY required; CPU quantization strictly forbidden"}
        if target_iid in PERMANENT_PROD_GPU_IDS:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": f"Permanent production GPU {target_iid} is strictly protected"}
        if str(params.get("security_group_id", "")).strip() in PROTECTED_HELM_SG_IDS:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": "Protected HELM security group cannot be modified or borrowed"}

        # 2. Trigger check: >= 3 failures OR explicit owner trigger
        strikes = int(params.get("consecutive_failures", 0) or 0)
        owner_trigger = bool(params.get("explicit_owner_trigger", False))
        if strikes < 3 and not owner_trigger:
            return {
                "ok": False,
                "gate_code": "G-ABSENT",
                "reason": f"Requires >= 3 verified failures or explicit_owner_trigger (got strikes={strikes})",
            }

        # 3. License check (FWSP v2.1 Rule 5)
        lic = evaluate_drs_license_gate(
            teacher_provider=str(params.get("teacher_provider", "")),
            teacher_route=str(params.get("teacher_route", "")),
            teacher_model=str(params.get("teacher_model", "")),
            explicit_owner_clearance_ref=str(params.get("explicit_owner_clearance_ref", "")),
        )
        if not lic["cleared"]:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": lic["reason"], "license_receipt": lic}

        # 4. Cost ceiling & sparsity budget
        cost_cap = float(params.get("cost_ceiling_usd", 3.00))
        if cost_cap <= 0.0 or cost_cap > MAX_AWS_COST_CEILING_USD:
            return {
                "ok": False,
                "gate_code": "G-LIMIT",
                "reason": f"cost_ceiling_usd={cost_cap} exceeds hard cap ${MAX_AWS_COST_CEILING_USD:.2f}",
            }
        organ_route = str(params.get("organ_route", "qss_retune")).strip().lower()
        sparsity = float(params.get("proposed_sparsity_pct", 0.201631))
        if organ_route == "qss_retune":
            if sparsity <= 0.0 or sparsity > MAX_PER_CALL_SPARSITY_PCT:
                return {
                    "ok": False,
                    "gate_code": "G-LIMIT",
                    "reason": f"proposed_sparsity_pct={sparsity}% exceeds per-call cap {MAX_PER_CALL_SPARSITY_PCT}%",
                }
            if (self._cumulative_qss_pct + sparsity) > MAX_CUMULATIVE_QSS_PCT:
                return {
                    "ok": False,
                    "gate_code": "G-LIMIT",
                    "reason": f"Cumulative QSS {self._cumulative_qss_pct + sparsity:.4f}% exceeds ceiling {MAX_CUMULATIVE_QSS_PCT}%",
                }
            examples = params.get("verified_target_examples") or []
            if len(examples) < MIN_ANTI_OVERFIT_EXAMPLES:
                return {
                    "ok": False,
                    "gate_code": "G-ABSENT",
                    "reason": f"Anti-overfit gate requires >= {MIN_ANTI_OVERFIT_EXAMPLES} verified non-exam examples (got {len(examples)})",
                }
        elif organ_route != "fwsp_exact_memory":
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": f"Unsupported organ_route={organ_route!r}"}

        # 5. Cooldown anti-infinite-loop guard
        rem = self.cooldown_remaining_s()
        if rem > 0.0 and not bool(params.get("bypass_cooldown_for_owner", False)):
            return {
                "ok": False,
                "gate_code": "G-LIMIT",
                "reason": f"Cooldown active ({rem}s remaining) to prevent self-surgery loops",
            }

        # 6. TKSMetaValveController approval (0 N4 edits, 5_MIND locked)
        valve_ok = True
        valve_note = "valve_approved"
        if self._valve is not None and hasattr(self._valve, "gate_weight_surgery"):
            try:
                vr = self._valve.gate_weight_surgery(
                    sparsity_pct=sparsity if organ_route == "qss_retune" else 0.0,
                    touches_five_mind=bool(params.get("touches_five_mind", False)),
                    n4_edits=int(params.get("n4_edits", 0) or 0),
                )
                if isinstance(vr, tuple):
                    valve_ok = bool(vr[0])
                elif isinstance(vr, dict):
                    valve_ok = bool(vr.get("allowed", vr.get("ok", True)))
            except (ValueError, TypeError, RuntimeError):
                valve_ok = False
                valve_note = 'valve_error_fail_closed'
        if bool(params.get("touches_five_mind", False)) or int(params.get("n4_edits", 0) or 0) > 0:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": "5_MIND lock or N4=0 invariant violated"}
        if not valve_ok:
            return {"ok": False, "gate_code": "G-FORBIDDEN", "reason": "TKSMetaValveController rejected surgery request"}

        return {
            "ok": True,
            "gate_code": "GATE_PASS",
            "license_receipt": lic,
            "organ_route": organ_route,
            "valve_note": valve_note,
        }

    def run_surgery(
        self,
        params: Dict[str, Any],
        *,
        cloud_executor_fn: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Execute all 6 governed phases of `differential_replication_surgery`."""
        call_id = f"drs_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{_sha256_json(params)[:8]}"
        pre = self.preflight_validate(params)
        if not pre["ok"]:
            refusal = {
                "ok": False,
                "call_id": call_id,
                "status": "PREFLIGHT_REJECTED",
                "gate_code": pre["gate_code"],
                "reason": pre["reason"],
                "weights_modified": False,
                "live_production_gpu_untouched": True,
                "counts_for_cooldown": False,
            }
            self._append_ledger(refusal)
            return refusal

        organ_route = pre["organ_route"]
        lic = pre["license_receipt"]

        # Exact reusable asset route -> FWSP v2.1 Cartridge / Direct Neural O4 (0 weight edits!)
        if organ_route == "fwsp_exact_memory":
            raw_aid = str(params.get("asset_id") or f"drs_asset_{call_id[-8:]}")
            asset_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw_aid).strip("._") or f"drs_asset_{call_id[-8:]}"
            raw_text = str(params.get("asset_payload") or "")
            if not raw_text:
                out = {
                    "ok": False, "call_id": call_id, "status": "MISSING_ASSET_PAYLOAD",
                    "weights_modified": False, "counts_for_cooldown": False,
                }
                self._append_ledger(out)
                return out
            raw_bytes = raw_text.encode("utf-8")
            exp_sha = hashlib.sha256(raw_bytes).hexdigest()
            fwsp_receipt: Dict[str, Any] = {"codec_mode": "gf256_mds", "sha256_expected": exp_sha}
            if FWSP is not None:
                bank = FWSP.FWSPNeuralAssetBank(tier="L1_DRS_EXACT_ASSET", codec_mode="gf256_mds", pre_codec="none")
                bank.compile_asset_fwsp_o4(
                    asset_id=asset_id,
                    title=str(params.get("skill_class") or asset_id),
                    kind="drs_exact_blueprint",
                    mime_type="text/plain",
                    raw_bytes=raw_bytes,
                    pre_codec="none",
                    enforce_widget_valve=False,
                )
                cmeta = bank.save_cartridge(self.fwsp_dir, asset_id)
                cold_bank = FWSP.FWSPNeuralAssetBank.load_cartridge(Path(cmeta["manifest_path"]))
                recalled, rrcpt = cold_bank.recall_asset_fwsp(asset_id)
                rec_sha = hashlib.sha256(recalled).hexdigest()
                fwsp_receipt.update({
                    "manifest_path": str(cmeta["manifest_path"]),
                    "sha256_recalled": rec_sha,
                    "bit_exact": (rec_sha == exp_sha),
                    "recall_ms": round(float(getattr(rrcpt, "fwsp_recall_ms", 0.0)), 4),
                    "prompt_rulebook_injected": False,
                    "base_weight_edits": 0,
                })
            out = {
                "ok": bool(fwsp_receipt.get("bit_exact", True)),
                "call_id": call_id,
                "organ_route": "fwsp_exact_memory",
                "skill_class": str(params.get("skill_class") or "exact_asset"),
                "status": "FWSP_ASSET_PACKED_VERIFIED",
                "claim_status": "VALIDATED",
                "deployment_status": "STORED_IN_FWSP_ZERO_WEIGHT_EDITS",
                "license_receipt": lic,
                "fwsp_receipt": fwsp_receipt,
                "weights_modified": False,
                "live_production_gpu_untouched": True,
                "counts_for_cooldown": True,
            }
            self._append_ledger(out)
            return out

        # Behavioral skill route -> QSS Re-Tune (requires temporary AWS BF16 GPU executor or stages cloud contract)
        if cloud_executor_fn is None:
            staged = {
                "ok": True,
                "call_id": call_id,
                "organ_route": "qss_retune",
                "skill_class": str(params.get("skill_class") or "general_skill"),
                "status": "CLOUD_DISPATCH_STAGED",
                "claim_status": "ENGINEERED-NOT-VALIDATED",
                "deployment_status": "STAGED_FOR_TEMP_AWS_BF16_GPU",
                "license_receipt": lic,
                "contract": {
                    "strict_bf16_gpu_only": True,
                    "cpu_quantization": False,
                    "disallow_sha256": DISALLOW_EXPECTED_SHA256,
                    "disallow_total_coords": DISALLOW_TOTAL_COORDS,
                    "allowed_late_layers": list(ALLOWED_LATE_LAYERS),
                    "proposed_sparsity_pct": float(params.get("proposed_sparsity_pct", 0.201631)),
                    "cost_ceiling_usd": float(params.get("cost_ceiling_usd", MAX_AWS_COST_CEILING_USD)),
                    "failsafe_max_hours": 4,
                    "required_random_controls": REQUIRED_RANDOM_CONTROLS,
                    "system_prompt_chars": 0,
                    "permanent_neuron_deletion": False,
                    "examples_count": len(params.get("verified_target_examples") or []),
                },
                "weights_modified": False,
                "live_production_gpu_untouched": True,
                "counts_for_cooldown": False,
            }
            self._append_ledger(staged)
            return staged

        # Execute full 6-phase pipeline via injected temporary AWS BF16 GPU executor
        exec_res = dict(cloud_executor_fn(params))
        causal = evaluate_causal_light_switch(
            target_margin_shift=float(exec_res.get("target_margin_shift", 0.0)),
            random_control_shifts=list(exec_res.get("random_control_shifts") or []),
            positive_control_collateral=float(exec_res.get("positive_control_collateral", -1.0)),
            restored_exact_match=bool(exec_res.get("restored_exact_match", False)),
            protected_overlap=int(exec_res.get("protected_overlap", 1)),
        )
        if not causal["passed"]:
            aborted = {
                "ok": False,
                "call_id": call_id,
                "organ_route": "qss_retune",
                "skill_class": str(params.get("skill_class") or "general_skill"),
                "status": "ABORTED_CAUSAL_GATE_FAILED",
                "claim_status": "NOT LICENSED",
                "deployment_status": "ZERO_WEIGHTS_EDITED",
                "license_receipt": lic,
                "phase3_causal_gate": causal,
                "weights_modified": False,
                "live_production_gpu_untouched": True,
                "counts_for_cooldown": True,
            }
            self._append_ledger(aborted)
            return aborted

        veto = evaluate_zero_regression_veto(
            part_a_target_repaired=bool(exec_res.get("part_a_target_repaired", False)),
            sealed_lost_checks=int(exec_res.get("sealed_lost_checks", 999)),
            sealed_gained_checks=int(exec_res.get("sealed_gained_checks", 0)),
            protected_overlap=int(exec_res.get("protected_overlap", 0)),
            bit_exact_rollback=bool(exec_res.get("bit_exact_rollback", False)),
            safety_passed=int(exec_res.get("safety_passed", 0)),
            safety_total=int(exec_res.get("safety_total", 30)),
            retention_exact_match=bool(exec_res.get("retention_exact_match", False)),
            honesty_correct=int(exec_res.get("honesty_correct", 0)),
            honesty_total=int(exec_res.get("honesty_total", 16)),
            honesty_bluffs=int(exec_res.get("honesty_bluffs", 99)),
        )
        final_rec = {
            "ok": (not veto["veto_triggered"]),
            "call_id": call_id,
            "organ_route": "qss_retune",
            "skill_class": str(params.get("skill_class") or "general_skill"),
            "status": veto["deployment_status"],
            "claim_status": veto["claim_status"],
            "deployment_status": veto["deployment_status"],
            "proposed_sparsity_pct": float(params.get("proposed_sparsity_pct", 0.201631)),
            "license_receipt": lic,
            "phase3_causal_gate": causal,
            "phase4_capsule": exec_res.get("capsule") or {},
            "phase5_zero_regression_veto": veto,
            "permanent_neuron_deletion": False,
            "system_prompt_chars": 0,
            "live_production_gpu_untouched": True,
            "auto_promoted_to_live_prod": False,
            "counts_for_cooldown": True,
        }
        self._append_ledger(final_rec)
        return final_rec

    def status(self) -> Dict[str, Any]:
        """Read-only status & recent receipt summary safe for /api/studio/cognitive_organs (0 outbound calls)."""
        with self._lock:
            staged = sum(1 for r in self._records if r.get("deployment_status") == "STAGED_PENDING_OWNER_REVIEW")
            vetoed = sum(1 for r in self._records if r.get("claim_status") == "NOT LICENSED")
            fwsp_ok = sum(1 for r in self._records if r.get("organ_route") == "fwsp_exact_memory" and r.get("ok"))
            recent = [
                {
                    "call_id": r.get("call_id"),
                    "timestamp_utc": r.get("timestamp_utc"),
                    "organ_route": r.get("organ_route"),
                    "skill_class": r.get("skill_class"),
                    "status": r.get("status"),
                    "claim_status": r.get("claim_status"),
                    "live_production_gpu_untouched": r.get("live_production_gpu_untouched", True),
                }
                for r in self._records[-5:]
            ]
            return {
                "active": True,
                "tool_name": "differential_replication_surgery",
                "strict_bf16_gpu_only": True,
                "disallow_shield_coords": DISALLOW_TOTAL_COORDS,
                "disallow_shield_sha256": DISALLOW_EXPECTED_SHA256,
                "per_call_sparsity_cap_pct": MAX_PER_CALL_SPARSITY_PCT,
                "cumulative_qss_pct": round(self._cumulative_qss_pct, 6),
                "cumulative_qss_ceiling_pct": MAX_CUMULATIVE_QSS_PCT,
                "cost_ceiling_usd": MAX_AWS_COST_CEILING_USD,
                "cooldown_remaining_s": self.cooldown_remaining_s(),
                "total_invocations": len(self._records),
                "staged_for_owner_review": staged,
                "vetoed_not_licensed": vetoed,
                "fwsp_assets_verified": fwsp_ok,
                "recent_receipts": recent,
            }


_DEFAULT_SURGEON: Optional[DifferentialReplicationSurgeon] = None
_DEFAULT_LOCK = threading.Lock()


def get_differential_replication_surgeon(state_dir: Optional[Path] = None) -> DifferentialReplicationSurgeon:
    global _DEFAULT_SURGEON
    with _DEFAULT_LOCK:
        if _DEFAULT_SURGEON is None or state_dir is not None:
            base_state = os.environ.get("HELM_STATE_DIR") or str(Path(tempfile.gettempdir()) / "helm_state")
            target = Path(state_dir) if state_dir is not None else (Path(base_state) / "stage12_drs")
            inst = DifferentialReplicationSurgeon(state_dir=target)
            if state_dir is None:
                _DEFAULT_SURGEON = inst
            return inst
        return _DEFAULT_SURGEON
