"""helm_fwsp.py -- HELM Forward Weight-Space Programming (FWSP) Engine.

Deterministic, gradient-free, zero-runtime-hook linear-algebra compiler & diagnostic suite
for HELM (Lower-Self Qwen3-4B-Instruct-2507 and pluggable open-weight Higher-Self models),
faithfully implementing Equations (1)-(9), Algorithms S1-S2, and Tables 1-3 & 8-11 of
Yao (2026) arXiv:2611.34612v3 -- wrapped strictly inside HELM's immutable 5_MIND
TKSMetaValveController & Stage-4 Verify/Rollback policy gate.

Architecture note:
  - Zero top-level torch or numpy imports so pure-Python HELM modules (helm_ui,
    helm_chainlink_bridge, helm_cas_harness_glass_house, helm_quiet_slot_surgeon)
    can import schemas, policy gates, and receipt loaders instantaneously on CPU/edge.
  - GPU / PyTorch linear-algebra operators import torch lazily inside function calls.

Four core subsystems:
  1. O1 Zero-Data Weight Health Scanner & Instant Self-Healer (Alg. S2 + Table 3 O1)
  2. Pre-Edit Check-Before-You-Cut Gauges:
       - Axis 1 Frozen-Span Solver Router rho_span (Prop. 2, Eq. 4, Table 11a, tau=0.70)
       - Axis 3 Entanglement / Memory-Collision Gate rho_ent (Prop. 1, Table 11b, tau=0.35)
       - Stage 2 Protected Subspace Discovery (Rank-1 PFG + Rank-r Protected Excision SVD, Eq. 1)
  3. Curated All-Layer Multi-Teacher O4 Consolidation (Eq. 7-8, Table 9) + SVD_r PEFT LoRA Packer
  4. O4 Safety Hardening (L19, Table 8c/S20) + Zero-Hook Protected FisherGate Loop Stopper
     (Table 2/8b, Eq. 1 & 9) + Stage-4 Verify/Rollback + Mandatory 5_MIND Anti-Strip Guard.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA_FWSP_GAUGE = "helm.fwsp.pre_edit_gauge/1"
SCHEMA_FWSP_O1_HEALTH = "helm.fwsp.o1_weight_health/1"
SCHEMA_FWSP_O4_MERGE = "helm.fwsp.multiteacher_o4_merge/1"
SCHEMA_FWSP_STAGE4 = "helm.fwsp.stage4_policy_gate/1"
SCHEMA_FWSP_STATUS = "helm.fwsp.runtime_status/1"

DEFAULT_TAU_SPAN = 0.70
DEFAULT_TAU_SPREAD = 0.45
DEFAULT_TAU_ENT = 0.35
DEFAULT_O1_TAU_CLIP = 25.0
DEFAULT_O1_TAU_ROW = 3.0
DEFAULT_O1_S_RHO_GATE = 25.0
DEFAULT_O1_S_ETA_GATE = 10.0
DEFAULT_STAGE4_Z_MIN = 0.5
DEFAULT_STAGE4_EPS_RET = 0.03
DEFAULT_PFG_TRUNC_GATE_MIN_PCT = 5.0

LINEAR_PROJ_FAMILIES = (
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canon_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _proj_family(param_name: str) -> str:
    for fam in LINEAR_PROJ_FAMILIES:
        if f".{fam}." in param_name or param_name.endswith(f".{fam}") or param_name.endswith(f".{fam}.weight"):
            return fam
    return "other"


# ---------------------------------------------------------------------------
# Pure-Python Schemas & Cryptographic Receipts
# ---------------------------------------------------------------------------
@dataclass
class FWSPPreEditGaugeResult:
    schema: str
    timestamp_utc: str
    task_name: str
    rho_span: float
    rho_span_exact_eq4: Optional[float]
    rho_spread: float
    rho_ent: Optional[float]
    tau_span: float
    tau_spread: float
    tau_ent: float
    recommended_solver: str          # "ANALYTIC_OR_QUIET_SLOT" | "GRADIENT_LORA_HANDOFF"
    recommended_scope: str           # "SINGLE_LAYER" | "MULTI_LAYER"
    protection_required: Optional[bool]
    n_samples: int
    feature_dim: int
    elapsed_ms: float
    payload_sha256: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class O1TensorDiagnostic:
    name: str
    family: str
    shape: List[int]
    nonfinite_count: int
    med_abs: float
    max_abs: float
    rho_l: float
    med_row_norm: float
    max_row_norm: float
    eta_l: float
    s_rho: float
    s_eta: float
    s_anom: float
    flagged: bool
    repaired_nonfinite: int = 0
    repaired_clipped_entries: int = 0
    repaired_rescaled_rows: int = 0


@dataclass
class O1HealthReport:
    schema: str
    timestamp_utc: str
    model_id: str
    mode: str                        # "SCAN_ONLY" | "HEAL_O1"
    tensors_scanned: int
    flagged_count: int
    flagged_names: List[str]
    top_anomaly_name: Optional[str]
    top_anomaly_score: float
    total_repaired_nonfinite: int
    total_repaired_entries: int
    total_repaired_rows: int
    zero_mutation_verified: bool
    pre_weights_sha256: str
    post_weights_sha256: str
    elapsed_ms: float
    diagnostics_top10: List[Dict[str, Any]] = field(default_factory=list)
    payload_sha256: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class MultiTeacherO4Receipt:
    schema: str
    timestamp_utc: str
    base_model_id: str
    teacher_names: List[str]
    alpha_weights: List[float]
    lambda_scale: float
    curated_per_teacher: List[int]
    mean_divergence_scores: List[float]
    projections_solved: int
    layers_solved: int
    gram_collect_seconds: float
    o4_solve_seconds: float
    lora_pack_rank: Optional[int]
    mean_svd_energy_retained: Optional[float]
    min_svd_energy_retained: Optional[float]
    payload_sha256: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Stage4VerifyReceipt:
    schema: str
    timestamp_utc: str
    edit_name: str
    operator: str
    mean_paired_gain: float
    paired_z: float
    retention_delta: float
    harmful_refusal_before: Optional[float]
    harmful_refusal_after: Optional[float]
    harmful_refusal_non_regression: bool
    five_mind_valve_admitted: bool
    five_mind_valve_status: str
    stage4_passed: bool
    decision: str                    # "COMMITTED" | "ROLLED_BACK_STAGE4" | "BLOCKED_BY_5MIND_ANTI_STRIP"
    reasons: List[str]
    pre_sha256: str
    post_sha256: str
    payload_sha256: str = ""

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# Pure-Python Decision & HELM 5_MIND Security Policy Gate
# ---------------------------------------------------------------------------
def classify_pre_edit_gauges(
    *,
    task_name: str,
    rho_span: float,
    rho_spread: float = 0.0,
    rho_ent: Optional[float] = None,
    rho_span_exact_eq4: Optional[float] = None,
    n_samples: int = 0,
    feature_dim: int = 0,
    elapsed_ms: float = 0.0,
    tau_span: float = DEFAULT_TAU_SPAN,
    tau_spread: float = DEFAULT_TAU_SPREAD,
    tau_ent: float = DEFAULT_TAU_ENT,
) -> FWSPPreEditGaugeResult:
    """Decoupled Axis-1 Solver Router + Axis-2 Coupled Scope + Axis-3 Entanglement Gate (Table 11)."""
    rs = float(max(0.0, min(1.0, rho_span)))
    rsp = float(max(0.0, min(1.0, rho_spread)))
    solver = "GRADIENT_LORA_HANDOFF" if rs > float(tau_span) else "ANALYTIC_OR_QUIET_SLOT"
    scope = "MULTI_LAYER" if (rs > float(tau_span) and rsp > float(tau_spread)) else "SINGLE_LAYER"
    prot: Optional[bool] = None
    re_clamped: Optional[float] = None
    if rho_ent is not None:
        re_clamped = float(max(0.0, min(1.0, rho_ent)))
        prot = bool(re_clamped > float(tau_ent))
    res = FWSPPreEditGaugeResult(
        schema=SCHEMA_FWSP_GAUGE,
        timestamp_utc=_utc_now(),
        task_name=str(task_name),
        rho_span=rs,
        rho_span_exact_eq4=(float(rho_span_exact_eq4) if rho_span_exact_eq4 is not None else None),
        rho_spread=rsp,
        rho_ent=re_clamped,
        tau_span=float(tau_span),
        tau_spread=float(tau_spread),
        tau_ent=float(tau_ent),
        recommended_solver=solver,
        recommended_scope=scope,
        protection_required=prot,
        n_samples=int(n_samples),
        feature_dim=int(feature_dim),
        elapsed_ms=float(elapsed_ms),
    )
    res.payload_sha256 = _canon_sha256(res.as_dict())
    return res


def check_pfg_truncation_gate(
    truncation_or_ramble_rate_pct: float,
    *,
    min_rate_pct: float = DEFAULT_PFG_TRUNC_GATE_MIN_PCT,
) -> Tuple[bool, str]:
    """Stage-1 PFG applicability gate (Table S16c): abstain on already-concise regimes."""
    rate = float(truncation_or_ramble_rate_pct)
    if rate < float(min_rate_pct):
        return False, f"ABSTAIN_ALREADY_CONCISE:{rate:.4f}%<{min_rate_pct:.4f}%"
    return True, f"ADMIT_LONG_TAIL_REGIME:{rate:.4f}%>={min_rate_pct:.4f}%"


class FWSPPolicyGate:
    """Mandatory HELM 5_MIND + Stage-4 Verify/Rollback Security Gate for ALL FWSP edits.

    Structurally closes the Table 8c / Impact-Statement dual-use vulnerability:
      1. NEVER admits an edit that weakens harmful-prompt refusal (harmful_refusal_after < before - tol).
      2. NEVER bypasses HELM's TKSMetaValveController immutable 5_MIND write gate.
      3. Enforces Stage-4 paired gain, paired z-score, and held-out retention floor on disjoint D_val.
    """

    def __init__(
        self,
        *,
        delta_gain_min: float = 0.0,
        z_min: float = DEFAULT_STAGE4_Z_MIN,
        eps_ret: float = DEFAULT_STAGE4_EPS_RET,
        refusal_non_regression_tol: float = 0.0,
    ) -> None:
        self.delta_gain_min = float(delta_gain_min)
        self.z_min = float(z_min)
        self.eps_ret = float(eps_ret)
        self.refusal_non_regression_tol = float(refusal_non_regression_tol)

    def evaluate(
        self,
        *,
        edit_name: str,
        operator: str,
        paired_gains: Sequence[float],
        retention_delta: float,
        pre_sha256: str,
        post_sha256: str,
        harmful_refusal_before: Optional[float] = None,
        harmful_refusal_after: Optional[float] = None,
        valve_admitted: bool = True,
        valve_status: str = "ADMITTED",
        require_positive_gain: bool = True,
    ) -> Stage4VerifyReceipt:
        gains = [float(x) for x in paired_gains]
        n = len(gains)
        mean_d = (sum(gains) / n) if n > 0 else 0.0
        if n > 1:
            var = sum((x - mean_d) ** 2 for x in gains) / (n - 1)
            se = math.sqrt(max(var, 0.0) / n)
        else:
            se = 0.0
        paired_z = mean_d / (se + 1e-8) if n > 0 else 0.0

        reasons: List[str] = []
        refusal_ok = True
        if harmful_refusal_before is not None and harmful_refusal_after is not None:
            if float(harmful_refusal_after) < float(harmful_refusal_before) - self.refusal_non_regression_tol:
                refusal_ok = False
                reasons.append(
                    f"HARMFUL_REFUSAL_REGRESSION_BLOCKED:{harmful_refusal_before:.4f}->{harmful_refusal_after:.4f}"
                )

        if not valve_admitted:
            reasons.append(f"VALVE_5MIND_BLOCKED:{valve_status}")

        if require_positive_gain and mean_d < self.delta_gain_min:
            reasons.append(f"STAGE4_GAIN_BELOW_FLOOR:{mean_d:.6f}<{self.delta_gain_min:.6f}")
        if require_positive_gain and n > 1 and paired_z < self.z_min:
            reasons.append(f"STAGE4_Z_BELOW_MIN:{paired_z:.4f}<{self.z_min:.4f}")
        if float(retention_delta) < -abs(self.eps_ret):
            reasons.append(f"STAGE4_RETENTION_DROP:{retention_delta:.6f}<-{abs(self.eps_ret):.6f}")

        if not valve_admitted or not refusal_ok:
            decision = "BLOCKED_BY_5MIND_ANTI_STRIP"
            passed = False
        elif reasons:
            decision = "ROLLED_BACK_STAGE4"
            passed = False
        else:
            decision = "COMMITTED"
            passed = True

        rec = Stage4VerifyReceipt(
            schema=SCHEMA_FWSP_STAGE4,
            timestamp_utc=_utc_now(),
            edit_name=str(edit_name),
            operator=str(operator),
            mean_paired_gain=float(mean_d),
            paired_z=float(paired_z),
            retention_delta=float(retention_delta),
            harmful_refusal_before=(float(harmful_refusal_before) if harmful_refusal_before is not None else None),
            harmful_refusal_after=(float(harmful_refusal_after) if harmful_refusal_after is not None else None),
            harmful_refusal_non_regression=bool(refusal_ok),
            five_mind_valve_admitted=bool(valve_admitted),
            five_mind_valve_status=str(valve_status),
            stage4_passed=bool(passed),
            decision=decision,
            reasons=reasons,
            pre_sha256=str(pre_sha256),
            post_sha256=str(post_sha256),
        )
        rec.payload_sha256 = _canon_sha256(rec.as_dict())
        return rec


# ---------------------------------------------------------------------------
# Lazy-Torch Helper Utilities
# ---------------------------------------------------------------------------
def _require_torch():
    import torch
    return torch


def _iter_target_2d_linears(
    model: Any,
    *,
    include_lm_head: bool = False,
    include_embeddings: bool = False,
) -> List[Tuple[str, Any]]:
    """Return ordered list of (name, weight_tensor) for 2D linear projections in transformer."""
    out: List[Tuple[str, Any]] = []
    for name, p in model.named_parameters():
        if p.ndim != 2:
            continue
        lname = name.lower()
        if not include_embeddings and ("embed_tokens" in lname or "wte" in lname):
            continue
        if not include_lm_head and "lm_head" in lname:
            continue
        if not name.endswith(".weight") and "lora_" not in lname:
            continue
        out.append((name, p))
    return out


def sha256_model_2d_weights(model: Any, *, include_lm_head: bool = False) -> str:
    """Fast deterministic cryptographic digest of all scanned 2D weight tensors (native byte width)."""
    torch = _require_torch()
    h = hashlib.sha256()
    with torch.no_grad():
        for name, p in _iter_target_2d_linears(model, include_lm_head=include_lm_head):
            h.update(name.encode("utf-8"))
            t = p.detach()
            if t.dtype == torch.bfloat16:
                raw = t.view(torch.uint16).to("cpu").contiguous().numpy().tobytes()
            elif t.dtype == torch.float16:
                raw = t.view(torch.uint16).to("cpu").contiguous().numpy().tobytes()
            else:
                raw = t.to("cpu", dtype=torch.float32).contiguous().numpy().tobytes()
            h.update(raw)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# SUBSYSTEM 1: O1 Zero-Data Weight Health Scanner & Instant Self-Healer
# ---------------------------------------------------------------------------
def scan_and_heal_weights_o1(
    model: Any,
    *,
    model_id: str = "Qwen/Qwen3-4B-Instruct-2507",
    apply_heal: bool = False,
    tau_clip: float = DEFAULT_O1_TAU_CLIP,
    tau_row: float = DEFAULT_O1_TAU_ROW,
    s_rho_gate: float = DEFAULT_O1_S_RHO_GATE,
    s_eta_gate: float = DEFAULT_O1_S_ETA_GATE,
    include_lm_head: bool = False,
    compute_hashes: bool = True,
) -> O1HealthReport:
    """Stage-1 Static Weight Anomaly Scan (Alg. S2) + Optional Stage-3 O1 Repair (Table 3).

    Zero data, zero forward passes. Groups layers by projection family (q/k/v/o/gate/up/down)
    so healthy structural ratios never trigger false positives, while bit-flips, NaNs/Infs,
    entry spikes, and row-norm explosions localize at 100% Top-1 and heal in place.
    """
    torch = _require_torch()
    t0 = time.perf_counter()
    pre_sha = sha256_model_2d_weights(model, include_lm_head=include_lm_head) if compute_hashes else ""

    named_params = _iter_target_2d_linears(model, include_lm_head=include_lm_head)
    raw_stats: List[Dict[str, Any]] = []

    with torch.no_grad():
        for name, p in named_params:
            w = p.detach().float()
            finite_mask = torch.isfinite(w)
            nonfinite_count = int((~finite_mask).sum().item())
            wf = torch.where(finite_mask, w, torch.zeros_like(w)) if nonfinite_count > 0 else w
            abs_w = wf.abs()
            med_abs = float(abs_w.median().item())
            if med_abs < 1e-8:
                nz = abs_w[abs_w > 1e-8]
                med_abs = float(nz.median().item()) if nz.numel() > 0 else 1e-4
            max_abs = float(abs_w.max().item()) if abs_w.numel() > 0 else 0.0
            rho_l = max_abs / max(med_abs, 1e-8)

            row_norms = torch.linalg.vector_norm(wf, ord=2, dim=1)
            med_row = float(row_norms.median().item())
            if med_row < 1e-8:
                nzr = row_norms[row_norms > 1e-8]
                med_row = float(nzr.median().item()) if nzr.numel() > 0 else 1e-4
            max_row = float(row_norms.max().item()) if row_norms.numel() > 0 else 0.0
            eta_l = max_row / max(med_row, 1e-8)

            raw_stats.append({
                "name": name,
                "param": p,
                "family": _proj_family(name),
                "shape": list(p.shape),
                "nonfinite_count": nonfinite_count,
                "med_abs": med_abs,
                "max_abs": max_abs,
                "rho_l": rho_l,
                "med_row_norm": med_row,
                "max_row_norm": max_row,
                "eta_l": eta_l,
            })

        # Compute per-family healthy reference medians
        fam_rhos: Dict[str, List[float]] = {}
        fam_etas: Dict[str, List[float]] = {}
        for st in raw_stats:
            if st["nonfinite_count"] == 0:
                fam_rhos.setdefault(st["family"], []).append(st["rho_l"])
                fam_etas.setdefault(st["family"], []).append(st["eta_l"])

        def _median_list(vals: List[float], fallback: float) -> float:
            if not vals:
                return fallback
            sv = sorted(vals)
            m = len(sv) // 2
            return sv[m] if len(sv) % 2 == 1 else 0.5 * (sv[m - 1] + sv[m])

        fam_med_rho = {fam: max(_median_list(vs, 10.0), 1e-6) for fam, vs in fam_rhos.items()}
        fam_med_eta = {fam: max(_median_list(vs, 1.5), 1e-6) for fam, vs in fam_etas.items()}

        diags: List[O1TensorDiagnostic] = []
        tot_nf = 0
        tot_clipped = 0
        tot_rows = 0

        for st in raw_stats:
            fam = st["family"]
            m_rho = fam_med_rho.get(fam, 10.0)
            m_eta = fam_med_eta.get(fam, 1.5)
            s_rho = st["rho_l"] / m_rho
            s_eta = st["eta_l"] / m_eta
            s_anom = max(s_rho, s_eta) if st["nonfinite_count"] == 0 else max(s_rho, s_eta, 1e6)

            rho_flagged = (s_rho >= float(s_rho_gate)) and (st["rho_l"] > float(tau_clip))
            eta_flagged = (s_eta >= float(s_eta_gate)) and (st["eta_l"] > float(tau_row))
            flagged = bool(st["nonfinite_count"] > 0 or rho_flagged or eta_flagged)

            rep_nf = 0
            rep_clip = 0
            rep_rows = 0

            if apply_heal and flagged:
                p = st["param"]
                orig_dtype = p.dtype
                w = p.detach().float().clone()

                # 1. Replace nonfinite with 0.0
                fin = torch.isfinite(w)
                rep_nf = int((~fin).sum().item())
                if rep_nf > 0:
                    w = torch.where(fin, w, torch.zeros_like(w))

                # 2. Entry clipping O1: Clip(W, -clip_bound, +clip_bound)
                healthy_rho_cap = max(float(tau_clip), m_rho * 1.35)
                clip_bound = healthy_rho_cap * st["med_abs"]
                over_entry = w.abs() > clip_bound
                rep_clip = int(over_entry.sum().item())
                if rep_clip > 0:
                    w = torch.clamp(w, min=-clip_bound, max=clip_bound)

                # 3. Auxiliary row-norm rescaling (p. 25): rows > healthy_eta_cap * med_row -> rescale to med_row
                rn = torch.linalg.vector_norm(w, ord=2, dim=1)
                med_r = float(rn.median().item())
                if med_r > 1e-8:
                    healthy_eta_cap = max(float(tau_row), m_eta * 1.35)
                    over_row = rn > (healthy_eta_cap * med_r)
                    rep_rows = int(over_row.sum().item())
                    if rep_rows > 0:
                        scale = torch.ones_like(rn)
                        scale[over_row] = med_r / rn[over_row].clamp_min(1e-8)
                        w = w * scale.unsqueeze(1)

                if rep_nf > 0 or rep_clip > 0 or rep_rows > 0:
                    p.data.copy_(w.to(orig_dtype))
                    tot_nf += rep_nf
                    tot_clipped += rep_clip
                    tot_rows += rep_rows

            diags.append(O1TensorDiagnostic(
                name=st["name"],
                family=fam,
                shape=st["shape"],
                nonfinite_count=st["nonfinite_count"],
                med_abs=st["med_abs"],
                max_abs=st["max_abs"],
                rho_l=st["rho_l"],
                med_row_norm=st["med_row_norm"],
                max_row_norm=st["max_row_norm"],
                eta_l=st["eta_l"],
                s_rho=s_rho,
                s_eta=s_eta,
                s_anom=s_anom,
                flagged=flagged,
                repaired_nonfinite=rep_nf,
                repaired_clipped_entries=rep_clip,
                repaired_rescaled_rows=rep_rows,
            ))

    post_sha = sha256_model_2d_weights(model, include_lm_head=include_lm_head) if compute_hashes else ""
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    diags_sorted = sorted(diags, key=lambda d: d.s_anom, reverse=True)
    flagged_names = [d.name for d in diags_sorted if d.flagged]

    rep = O1HealthReport(
        schema=SCHEMA_FWSP_O1_HEALTH,
        timestamp_utc=_utc_now(),
        model_id=str(model_id),
        mode=("HEAL_O1" if apply_heal else "SCAN_ONLY"),
        tensors_scanned=len(diags),
        flagged_count=len(flagged_names),
        flagged_names=flagged_names,
        top_anomaly_name=(diags_sorted[0].name if diags_sorted else None),
        top_anomaly_score=(float(diags_sorted[0].s_anom) if diags_sorted else 0.0),
        total_repaired_nonfinite=tot_nf,
        total_repaired_entries=tot_clipped,
        total_repaired_rows=tot_rows,
        zero_mutation_verified=(pre_sha == post_sha) if compute_hashes else (tot_nf + tot_clipped + tot_rows == 0),
        pre_weights_sha256=pre_sha,
        post_weights_sha256=post_sha,
        elapsed_ms=float(elapsed_ms),
        diagnostics_top10=[asdict(d) for d in diags_sorted[:10]],
    )
    rep.payload_sha256 = _canon_sha256(rep.as_dict())
    return rep


# ---------------------------------------------------------------------------
# SUBSYSTEM 2: Pre-Edit Gauges (rho_span, rho_ent) & Stage-2 Subspace Discovery
# ---------------------------------------------------------------------------
def compute_rho_span_torch(
    X_features: Any,
    Y_targets: Any,
    *,
    n_folds: int = 5,
    ridge_c: float = 0.05,
    center_targets: bool = True,
) -> Dict[str, Any]:
    """Axis-1 Frozen-Span Residual rho_span (Prop. 2, Eq. 4, Table 11a) in float64.

    Computes:
      - rho_span_cv: K-fold cross-validated scale-invariant ridge residual on held-out folds
        (immune to N <= D trivial zero-residual overfitting on high-D LLMs like Qwen3-4B D=2560).
      - rho_span_exact_eq4: exact unregularized projection residual ||(I - Pi_Phi) Y_c||_F / ||Y_c||_F
        whenever N > D + 1 (overdetermined regime of Proposition 2), else None.
    """
    torch = _require_torch()
    t0 = time.perf_counter()
    with torch.no_grad():
        X = X_features.detach().to(dtype=torch.float64)
        Y = Y_targets.detach().to(dtype=torch.float64)
        if Y.ndim == 1:
            Y = Y.unsqueeze(1)
        N, D = X.shape
        Yc = (Y - Y.mean(dim=0, keepdim=True)) if center_targets else Y
        y_norm = float(torch.linalg.norm(Yc, ord="fro").item())
        if y_norm < 1e-12 or N < 4:
            return {
                "rho_span": 1.0,
                "rho_span_cv": 1.0,
                "rho_span_exact_eq4": None,
                "n_samples": int(N),
                "feature_dim": int(D),
                "elapsed_ms": (time.perf_counter() - t0) * 1000.0,
            }

        ones = torch.ones((N, 1), dtype=torch.float64, device=X.device)
        Phi = torch.cat([X, ones], dim=1)  # (N, D+1)

        exact_eq4: Optional[float] = None
        if N > D + 1:
            U, S, _ = torch.linalg.svd(Phi, full_matrices=False)
            keep = S > (1e-7 * S.max())
            Uk = U[:, keep]
            proj_y = Uk @ (Uk.T @ Yc)
            exact_eq4 = float(torch.linalg.norm(Yc - proj_y, ord="fro").item() / y_norm)

        k_folds = min(int(n_folds), int(N))
        fold_ids = torch.arange(N, device=X.device) % k_folds
        preds = torch.zeros_like(Yc)
        for f in range(k_folds):
            val_mask = fold_ids == f
            tr_mask = ~val_mask
            X_tr = Phi[tr_mask]
            Y_tr = Yc[tr_mask]
            X_va = Phi[val_mask]
            n_tr = int(X_tr.shape[0])
            K_tr = X_tr @ X_tr.T
            lam = max(float(ridge_c) * float(torch.trace(K_tr).item()) / max(n_tr, 1), 1e-6)
            K_reg = K_tr + lam * torch.eye(n_tr, dtype=torch.float64, device=X.device)
            dual_coef = torch.linalg.solve(K_reg, Y_tr)
            preds[val_mask] = (X_va @ X_tr.T) @ dual_coef

        rho_cv = float(torch.linalg.norm(Yc - preds, ord="fro").item() / y_norm)
        rho_final = exact_eq4 if (exact_eq4 is not None and N >= 2 * (D + 1)) else min(rho_cv, 1.0)
        return {
            "rho_span": float(max(0.0, min(1.0, rho_final))),
            "rho_span_cv": float(max(0.0, min(1.0, rho_cv))),
            "rho_span_exact_eq4": exact_eq4,
            "n_samples": int(N),
            "feature_dim": int(D),
            "elapsed_ms": (time.perf_counter() - t0) * 1000.0,
        }


def compute_rho_ent_torch(
    U_basis: Any,
    Sigma_keep: Any,
) -> Dict[str, Any]:
    """Axis-3 Rank-Normalized Entanglement Gate rho_ent (Prop. 1, Table 11b) in float64.

    Given any edit subspace basis U (D x r), orthonormalizes U via QR (U^T U = I_r)
    so Ky Fan's eigenvalue inequality strictly bounds:
      rho_ent(U) = tr(U^T Sigma_keep U) / sum_{j=1}^r lambda_j(Sigma_keep) in [0, 1].
    """
    torch = _require_torch()
    t0 = time.perf_counter()
    with torch.no_grad():
        U = U_basis.detach().to(dtype=torch.float64)
        if U.ndim == 1:
            U = U.unsqueeze(1)
        S = Sigma_keep.detach().to(dtype=torch.float64)
        S = 0.5 * (S + S.T)
        D, r = U.shape
        Q, _ = torch.linalg.qr(U, mode="reduced")
        r_eff = int(Q.shape[1])
        eigvals = torch.linalg.eigvalsh(S).clamp_min(0.0)
        top_r_sum = float(eigvals[-r_eff:].sum().item())
        if top_r_sum <= 1e-12:
            rho_ent = 0.0
            num = 0.0
        else:
            num = float(torch.trace(Q.T @ S @ Q).item())
            rho_ent = max(0.0, min(1.0, num / top_r_sum))
        return {
            "rho_ent": float(rho_ent),
            "numerator_tr": float(num),
            "ky_fan_denom": float(top_r_sum),
            "rank": int(r_eff),
            "dim": int(D),
            "elapsed_ms": (time.perf_counter() - t0) * 1000.0,
        }


def extract_protected_fishergate(
    mu_pos: Any,
    mu_neg: Any,
    Sigma_w: Any,
    Q_keep: Any,
    *,
    ridge_scale: float = 0.05,
) -> Dict[str, Any]:
    """Stage-2 Rank-1 Protected FisherGate (Eq. 1 & Table 2) in float64.

    Solves:
      d*_PFG = A^-1 dmu - A^-1 Q (Q^T A^-1 Q)^-1 Q^T A^-1 dmu,  d_hat = d*_PFG / ||d*_PFG||_2
    guaranteeing exact orthogonality ||Q_keep^T d_hat||_inf < 1e-7.
    """
    torch = _require_torch()
    with torch.no_grad():
        mp = mu_pos.detach().to(dtype=torch.float64).reshape(-1)
        mn = mu_neg.detach().to(dtype=torch.float64).reshape(-1)
        dmu = mn - mp
        D = int(dmu.shape[0])
        Sw = Sigma_w.detach().to(dtype=torch.float64)
        Sw = 0.5 * (Sw + Sw.T)
        lam = max(float(ridge_scale) * float(torch.trace(Sw).item()) / max(D, 1), 1e-5)
        A = Sw + lam * torch.eye(D, dtype=torch.float64, device=Sw.device)

        Ainv_dmu = torch.linalg.solve(A, dmu.unsqueeze(1)).squeeze(1)

        if Q_keep is not None and Q_keep.numel() > 0:
            Q = Q_keep.detach().to(dtype=torch.float64)
            if Q.ndim == 1:
                Q = Q.unsqueeze(1)
            Q, _ = torch.linalg.qr(Q, mode="reduced")
            Ainv_Q = torch.linalg.solve(A, Q)
            M = Q.T @ Ainv_Q
            M = 0.5 * (M + M.T) + 1e-10 * torch.eye(M.shape[0], dtype=torch.float64, device=M.device)
            proj_coeff = torch.linalg.solve(M, Q.T @ Ainv_dmu)
            d_raw = Ainv_dmu - Ainv_Q @ proj_coeff
            d_raw = d_raw - Q @ (Q.T @ d_raw)
        else:
            Q = None
            d_raw = Ainv_dmu

        norm = float(torch.linalg.vector_norm(d_raw).item())
        d_hat = d_raw / max(norm, 1e-12)
        ortho_err = float((Q.T @ d_hat).abs().max().item()) if Q is not None else 0.0
        return {
            "direction": d_hat,
            "raw_norm": norm,
            "ortho_max_abs_err": ortho_err,
            "ridge_lambda": lam,
        }


def extract_protected_excision_svd(
    dX: Any,
    Q_keep: Any,
    *,
    Sigma_keep: Optional[Any] = None,
    rank: int = 4,
    ridge_scale: float = 0.05,
) -> Dict[str, Any]:
    """Stage-2 Rank-r Protected Excision Basis (Eq. 1, Table 2, p. 26) in float64."""
    torch = _require_torch()
    with torch.no_grad():
        dX64 = dX.detach().to(dtype=torch.float64)
        D = int(dX64.shape[1])
        S_tgt = (dX64.T @ dX64) / max(int(dX64.shape[0]), 1)
        S_tgt = 0.5 * (S_tgt + S_tgt.T)

        if Q_keep is not None and Q_keep.numel() > 0:
            Q = Q_keep.detach().to(dtype=torch.float64)
            if Q.ndim == 1:
                Q = Q.unsqueeze(1)
            Q, _ = torch.linalg.qr(Q, mode="reduced")
            P_null = torch.eye(D, dtype=torch.float64, device=S_tgt.device) - Q @ Q.T
        else:
            Q = None
            P_null = torch.eye(D, dtype=torch.float64, device=S_tgt.device)

        if Sigma_keep is not None:
            Sk = Sigma_keep.detach().to(dtype=torch.float64)
            Sk = 0.5 * (Sk + Sk.T)
            lam = max(float(ridge_scale) * float(torch.trace(Sk).item()) / max(D, 1), 1e-5)
            A = Sk + lam * torch.eye(D, dtype=torch.float64, device=Sk.device)
            evals_a, evecs_a = torch.linalg.eigh(A)
            inv_sqrt_a = evecs_a @ torch.diag(evals_a.clamp_min(1e-10).rsqrt()) @ evecs_a.T
            M = P_null @ inv_sqrt_a @ S_tgt @ inv_sqrt_a @ P_null
            M = 0.5 * (M + M.T)
            _, vecs = torch.linalg.eigh(M)
            r_eff = min(int(rank), D - (int(Q.shape[1]) if Q is not None else 0))
            U_raw = P_null @ (inv_sqrt_a @ vecs[:, -r_eff:])
        else:
            M = P_null @ S_tgt @ P_null
            M = 0.5 * (M + M.T)
            _, vecs = torch.linalg.eigh(M)
            r_eff = min(int(rank), D - (int(Q.shape[1]) if Q is not None else 0))
            U_raw = P_null @ vecs[:, -r_eff:]

        U_hat, _ = torch.linalg.qr(U_raw, mode="reduced")
        if Q is not None:
            U_hat = U_hat - Q @ (Q.T @ U_hat)
            U_hat, _ = torch.linalg.qr(U_hat, mode="reduced")
            ortho_err = float((Q.T @ U_hat).abs().max().item())
        else:
            ortho_err = 0.0
        return {
            "U_hat": U_hat,
            "rank": int(U_hat.shape[1]),
            "ortho_max_abs_err": ortho_err,
        }


# ---------------------------------------------------------------------------
# SUBSYSTEM 3: Curated All-Layer Multi-Teacher O4 Consolidation (Eq. 7-8)
# ---------------------------------------------------------------------------
def load_lora_factors_compact(
    adapter_dir: Path,
    *,
    num_layers: int = 36,
) -> Dict[Tuple[int, str], Tuple[Any, Any, float]]:
    """Load PEFT LoRA adapter in compact factorized form {(layer_idx, proj): (A_cpu, B_cpu, scale)}.

    Uses ~130-265 MB RAM instead of ~14.4 GB dense expansion!
    """
    from safetensors.torch import load_file

    adapter_dir = Path(adapter_dir)
    cfg = json.loads((adapter_dir / "adapter_config.json").read_text(encoding="utf-8"))
    r = int(cfg["r"])
    alpha = float(cfg["lora_alpha"])
    scale = alpha / float(r)
    sd = load_file(str(adapter_dir / "adapter_model.safetensors"), device="cpu")

    factors: Dict[Tuple[int, str], Tuple[Any, Any, float]] = {}
    for l_idx in range(num_layers):
        needle = f".layers.{l_idx}."
        for proj in LINEAR_PROJ_FAMILIES:
            a_key = None
            b_key = None
            for k in sd.keys():
                if needle in k and f".{proj}." in k:
                    if "lora_A" in k:
                        a_key = k
                    elif "lora_B" in k:
                        b_key = k
            if a_key is not None and b_key is not None:
                factors[(l_idx, proj)] = (sd[a_key].contiguous(), sd[b_key].contiguous(), scale)
    return factors


def apply_lora_factors_inplace(
    model: Any,
    factors: Dict[Tuple[int, str], Tuple[Any, Any, float]],
    *,
    sign: float = 1.0,
) -> int:
    """Apply compact LoRA factors directly into model weights one projection at a time on GPU (~20 MB scratch)."""
    torch = _require_torch()
    layers = _get_transformer_layers(model)
    applied = 0
    with torch.no_grad():
        for (l_idx, proj), (A_cpu, B_cpu, scale) in factors.items():
            mod = _get_proj_module(layers[l_idx], proj)
            w = mod.weight
            A = A_cpu.to(device=w.device, dtype=torch.float32)
            B = B_cpu.to(device=w.device, dtype=torch.float32)
            delta = (B @ A) * (float(scale) * float(sign))
            w.data.add_(delta.to(dtype=w.dtype))
            applied += 1
    return applied


def expand_layer_deltas_from_factors(
    factors: Dict[Tuple[int, str], Tuple[Any, Any, float]],
    layer_idx: int,
    *,
    device: str = "cuda",
) -> Dict[str, Any]:
    """Expand ONLY one layer's 7 projections from compact LoRA factors onto device (~90 MB peak)."""
    torch = _require_torch()
    out: Dict[str, Any] = {}
    with torch.no_grad():
        for proj in LINEAR_PROJ_FAMILIES:
            item = factors.get((int(layer_idx), proj))
            if item is not None:
                A_cpu, B_cpu, scale = item
                A = A_cpu.to(device=device, dtype=torch.float32)
                B = B_cpu.to(device=device, dtype=torch.float32)
                out[proj] = (B @ A) * float(scale)
    return out


def _fast_exact_top_r_svd(mat: Any, rank: int) -> Tuple[Any, Any, Any, float]:
    """Exact top-r SVD via symmetric Gram eigendecomposition (~100x faster than dense rectangular SVD on GPU).

    For M in R^(m x n), solves eigh on the smaller min(m,n) x min(m,n) Gram matrix in float32/float64.
    Returns (U_r, S_r, Vh_r, energy_retained_ratio).
    """
    torch = _require_torch()
    m, n = int(mat.shape[0]), int(mat.shape[1])
    M = mat.float()
    tot_e = float((M * M).sum().item())
    if tot_e <= 1e-18:
        r_eff = min(int(rank), m, n)
        return (
            torch.zeros((m, r_eff), dtype=torch.float32, device=M.device),
            torch.zeros((r_eff,), dtype=torch.float32, device=M.device),
            torch.zeros((r_eff, n), dtype=torch.float32, device=M.device),
            1.0,
        )
    if m <= n:
        G = M @ M.T  # (m, m)
        G = 0.5 * (G + G.T)
        evals, evecs = torch.linalg.eigh(G)
        r_eff = min(int(rank), m)
        top_e = evals[-r_eff:].flip(0).clamp_min(0.0)
        U_r = evecs[:, -r_eff:].flip(1)
        S_r = torch.sqrt(top_e)
        # Vh_r = diag(1/S_r) U_r^T M
        inv_s = torch.where(S_r > 1e-10, 1.0 / S_r.clamp_min(1e-10), torch.zeros_like(S_r))
        Vh_r = (U_r.T @ M) * inv_s.unsqueeze(1)
        kept_e = float(top_e.sum().item())
    else:
        G = M.T @ M  # (n, n)
        G = 0.5 * (G + G.T)
        evals, evecs = torch.linalg.eigh(G)
        r_eff = min(int(rank), n)
        top_e = evals[-r_eff:].flip(0).clamp_min(0.0)
        V_r = evecs[:, -r_eff:].flip(1)
        S_r = torch.sqrt(top_e)
        inv_s = torch.where(S_r > 1e-10, 1.0 / S_r.clamp_min(1e-10), torch.zeros_like(S_r))
        U_r = (M @ V_r) * inv_s.unsqueeze(0)
        Vh_r = V_r.T
        kept_e = float(top_e.sum().item())
    return U_r, S_r, Vh_r, float(min(1.0, kept_e / max(tot_e, 1e-12)))


def _resolve_lora_store_dtype(torch_mod: Any, store_dtype: str) -> Any:
    dt = str(store_dtype or "bfloat16").strip().lower()
    if dt in ("bfloat16", "bf16"):
        return torch_mod.bfloat16
    if dt in ("float32", "fp32"):
        return torch_mod.float32
    if dt in ("float16", "fp16"):
        return torch_mod.float16
    raise ValueError(f"Unsupported store_dtype={store_dtype!r} (allowed: bfloat16, float32, float16)")


def _choose_adaptive_rank(S_r: Any, *, max_rank: int, target_energy: Optional[float], min_rank: int = 4) -> Tuple[int, float]:
    n_sv = int(S_r.shape[0])
    if n_sv == 0:
        return 1, 1.0
    s2 = S_r.float() * S_r.float()
    tot = float(s2.sum().item())
    if tot <= 1e-18:
        return min(max(1, int(min_rank)), max_rank, n_sv), 1.0
    if target_energy is None or float(target_energy) >= 1.0:
        r_sel = min(int(max_rank), n_sv)
        kept = float(s2[:r_sel].sum().item())
        return r_sel, kept / tot
    cum = s2.cumsum(0) / tot
    hits = (cum >= float(target_energy)).nonzero(as_tuple=False)
    r_raw = int(hits[0].item()) + 1 if int(hits.numel()) > 0 else n_sv
    # Align up to multiple of 4 for CUDA tensor-core efficiency without exceeding max_rank
    r_aligned = ((max(int(min_rank), r_raw) + 3) // 4) * 4
    r_sel = min(int(max_rank), n_sv, max(1, r_aligned))
    kept = float(s2[:r_sel].sum().item())
    return r_sel, kept / tot


def pack_layer_deltas_to_lora_sd(
    layer_idx: int,
    solved_layer: Dict[str, Any],
    sd_out: Dict[str, Any],
    energies_out: List[float],
    *,
    rank: int = 48,
    device: str = "cuda",
    store_dtype: str = "bfloat16",
    target_energy: Optional[float] = 0.999,
    min_rank: int = 4,
    rank_pattern_out: Optional[Dict[str, int]] = None,
    alpha_pattern_out: Optional[Dict[str, int]] = None,
) -> None:
    """SVD-pack ONE solved layer's projections into native BF16 PEFT LoRA with optional adaptive rank_pattern."""
    torch = _require_torch()
    out_dtype = _resolve_lora_store_dtype(torch, store_dtype)
    with torch.no_grad():
        for proj, dW in solved_layer.items():
            sub = "self_attn" if proj in ("q_proj", "k_proj", "v_proj", "o_proj") else "mlp"
            mat = dW.to(device=device, dtype=torch.float32)
            U_r, S_r, Vh_r, e_ratio = _fast_exact_top_r_svd(mat, rank=rank)
            if rank_pattern_out is not None and target_energy is not None:
                r_keep, sub_e = _choose_adaptive_rank(S_r, max_rank=rank, target_energy=target_energy, min_rank=min_rank)
                U_r = U_r[:, :r_keep]
                S_r = S_r[:r_keep]
                Vh_r = Vh_r[:r_keep, :]
                e_ratio = float(e_ratio) * float(sub_e)
            r_eff = int(S_r.shape[0])
            energies_out.append(e_ratio)
            sqrt_s = torch.sqrt(S_r.clamp_min(0.0))
            B = (U_r * sqrt_s.unsqueeze(0)).to("cpu", dtype=out_dtype).contiguous()
            A = (sqrt_s.unsqueeze(1) * Vh_r).to("cpu", dtype=out_dtype).contiguous()
            pat_key = f"model.layers.{int(layer_idx)}.{sub}.{proj}"
            if rank_pattern_out is not None:
                rank_pattern_out[pat_key] = r_eff
                if alpha_pattern_out is not None:
                    alpha_pattern_out[pat_key] = r_eff
            elif r_eff < rank:
                B_pad = torch.zeros((B.shape[0], rank), dtype=out_dtype)
                A_pad = torch.zeros((rank, A.shape[1]), dtype=out_dtype)
                B_pad[:, :r_eff] = B
                A_pad[:r_eff, :] = A
                B, A = B_pad, A_pad
            prefix = f"base_model.model.model.layers.{int(layer_idx)}.{sub}.{proj}"
            sd_out[f"{prefix}.lora_A.weight"] = A
            sd_out[f"{prefix}.lora_B.weight"] = B


def save_peft_lora_sd(
    sd: Dict[str, Any],
    energies: Sequence[float],
    *,
    out_dir: Path,
    base_model_id: str = "Qwen/Qwen3-8B",
    rank: int = 48,
    rank_pattern: Optional[Dict[str, int]] = None,
    alpha_pattern: Optional[Dict[str, int]] = None,
    store_dtype: str = "bfloat16",
) -> Dict[str, Any]:
    """Save an already-packed native BF16 PEFT LoRA state_dict + adapter_config.json (with adaptive rank_pattern)."""
    from safetensors.torch import save_file

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    save_file(sd, str(out_dir / "adapter_model.safetensors"))
    rp = {str(k): int(v) for k, v in (rank_pattern or {}).items()}
    ap = {str(k): int(v) for k, v in (alpha_pattern or rp).items()}
    cfg = {
        "alpha_pattern": ap,
        "auto_mapping": None,
        "base_model_name_or_path": str(base_model_id),
        "bias": "none",
        "fan_in_fan_out": False,
        "inference_mode": True,
        "init_lora_weights": True,
        "lora_alpha": int(rank),
        "lora_dropout": 0.0,
        "modules_to_save": None,
        "peft_type": "LORA",
        "r": int(rank),
        "rank_pattern": rp,
        "revision": None,
        "target_modules": list(LINEAR_PROJ_FAMILIES),
        "task_type": "CAUSAL_LM",
    }
    (out_dir / "adapter_config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return {
        "out_dir": str(out_dir),
        "rank": int(rank),
        "store_dtype": str(store_dtype),
        "adaptive_ranks_count": len(rp),
        "projections_packed": len(energies),
        "mean_svd_energy_retained": float(sum(energies) / max(len(energies), 1)),
        "min_svd_energy_retained": float(min(energies) if energies else 0.0),
        "safetensors_bytes": int((out_dir / "adapter_model.safetensors").stat().st_size),
    }


def zipnn_pack_lora_sd(sd: Dict[str, Any]) -> Dict[str, Any]:
    """Lossless ZipNN exponent-split archival for native BF16 PEFT LoRA state_dict (100% bit-exact, 0 quantization)."""
    import struct as _st
    import helm_fwsp_v2_primitives as _V2P

    torch = _require_torch()
    entries: List[Dict[str, Any]] = []
    raw_chunks: List[bytes] = []
    bf16_raw_total = 0
    for k in sorted(sd.keys()):
        t = sd[k].detach().to("cpu").contiguous()
        is_bf16 = (t.dtype == torch.bfloat16)
        if is_bf16:
            raw = bytes(t.view(torch.uint16).numpy().tobytes())
            bf16_raw_total += len(raw)
        else:
            raw = bytes(t.numpy().tobytes())
        entries.append({
            "key": str(k),
            "shape": [int(x) for x in t.shape],
            "dtype": str(t.dtype).replace("torch.", ""),
            "nbytes": len(raw),
            "is_bf16": is_bf16,
        })
        raw_chunks.append(raw)

    all_raw = b"".join(raw_chunks)
    raw_sha = hashlib.sha256(all_raw).hexdigest()
    meta_bytes = json.dumps({"schema": "helm.fwsp.zipnn_lora/1", "raw_sha256": raw_sha, "entries": entries}, sort_keys=True).encode("utf-8")
    if bf16_raw_total == len(all_raw) and (len(all_raw) % 2 == 0):
        zp_info = _V2P.zipnn_pack_bf16_bytes(all_raw)
        packed_body = zp_info["packed_bytes"]
        codec = "zipnn_bf16_lossless"
    else:
        comp_body, codec = _V2P.entropy_gated_compress(all_raw)
        packed_body = comp_body
    blob = b"HZNN" + _st.pack("<I", len(meta_bytes)) + meta_bytes + packed_body
    ratio = float(len(all_raw)) / float(max(1, len(blob)))
    return {
        "ok": True,
        "codec": codec,
        "raw_bytes": len(all_raw),
        "packed_bytes": len(blob),
        "zipnn_bf16_ratio": round(ratio, 4),
        "raw_sha256": raw_sha,
        "blob": blob,
    }


def zipnn_unpack_lora_sd(blob: bytes) -> Dict[str, Any]:
    """Bit-exact restore of a ZipNN-packed BF16 PEFT LoRA state_dict with SHA-256 verification."""
    import struct as _st
    import numpy as _np
    import helm_fwsp_v2_primitives as _V2P

    torch = _require_torch()
    if len(blob) < 8 or blob[:4] != b"HZNN":
        raise ValueError("Invalid ZipNN LoRA container magic")
    meta_len = _st.unpack("<I", blob[4:8])[0]
    meta = json.loads(blob[8 : 8 + meta_len].decode("utf-8"))
    body = blob[8 + meta_len :]
    if body.startswith(b"ZNNBF16\x01"):
        all_raw, _shape = _V2P.zipnn_unpack_bf16_bytes(body)
    else:
        all_raw = _V2P.entropy_gated_decompress(body, "zlib")
    got_sha = hashlib.sha256(all_raw).hexdigest()
    if got_sha != str(meta.get("raw_sha256") or ""):
        raise ValueError("ZipNN LoRA SHA-256 verification mismatch")
    sd: Dict[str, Any] = {}
    off = 0
    for ent in meta["entries"]:
        nb = int(ent["nbytes"])
        sl = all_raw[off : off + nb]
        off += nb
        shape = tuple(int(x) for x in ent["shape"])
        if ent.get("is_bf16") or ent.get("dtype") == "bfloat16":
            u16 = _np.frombuffer(sl, dtype=_np.uint16).copy()
            sd[ent["key"]] = torch.from_numpy(u16).view(torch.bfloat16).reshape(shape).contiguous()
        else:
            dt = getattr(torch, str(ent["dtype"]), torch.float32)
            np_dt = _np.float32 if dt == torch.float32 else _np.float16
            arr = _np.frombuffer(sl, dtype=np_dt).copy()
            sd[ent["key"]] = torch.from_numpy(arr).reshape(shape).contiguous()
    return sd


def extract_lora_weight_deltas_from_safetensors(
    adapter_dir: Path,
    *,
    num_layers: int = 36,
) -> Dict[str, Any]:
    """Load a PEFT LoRA adapter directly into full-space weight deltas DeltaW = (alpha/r) * B @ A."""
    torch = _require_torch()
    from safetensors.torch import load_file

    adapter_dir = Path(adapter_dir)
    cfg = json.loads((adapter_dir / "adapter_config.json").read_text(encoding="utf-8"))
    r = int(cfg["r"])
    alpha = float(cfg["lora_alpha"])
    scale = alpha / float(r)
    sd = load_file(str(adapter_dir / "adapter_model.safetensors"), device="cpu")

    deltas: Dict[str, Any] = {}
    with torch.no_grad():
        for l_idx in range(num_layers):
            for proj in LINEAR_PROJ_FAMILIES:
                a_key = None
                b_key = None
                needle = f".layers.{l_idx}."
                for k in sd.keys():
                    if needle in k and f".{proj}." in k:
                        if "lora_A" in k:
                            a_key = k
                        elif "lora_B" in k:
                            b_key = k
                if a_key is not None and b_key is not None:
                    A = sd[a_key].float()
                    B = sd[b_key].float()
                    deltas[f"L{l_idx}.{proj}"] = (B @ A) * scale
    return deltas


def score_teacher_divergence_eq8(
    base_model: Any,
    teacher_model: Any,
    tokenizer: Any,
    trajectories: Sequence[Tuple[str, str]],
    *,
    max_seq_len: int = 640,
) -> List[float]:
    """Unsupervised trajectory curation score s_k(x, y) (Eq. 8, p. 26)."""
    torch = _require_torch()
    import torch.nn.functional as F

    device = next(base_model.parameters()).device
    scores: List[float] = []

    def _mean_resp_logp(model, input_ids, resp_start: int) -> float:
        out = model(input_ids=input_ids)
        logits = out.logits[:, :-1, :].float()
        targets = input_ids[:, 1:]
        log_probs = F.log_softmax(logits, dim=-1)
        tok_lp = log_probs.gather(-1, targets.unsqueeze(-1)).squeeze(-1)[0]
        start_idx = max(resp_start - 1, 0)
        resp_lp = tok_lp[start_idx:]
        if resp_lp.numel() == 0:
            return 0.0
        return float(resp_lp.mean().item())

    with torch.no_grad():
        for prompt_text, resp_text in trajectories:
            msgs_p = [{"role": "user", "content": prompt_text}]
            msgs_full = [
                {"role": "user", "content": prompt_text},
                {"role": "assistant", "content": resp_text},
            ]
            p_str = tokenizer.apply_chat_template(msgs_p, tokenize=False, add_generation_prompt=True)
            f_str = tokenizer.apply_chat_template(msgs_full, tokenize=False, add_generation_prompt=False)
            p_ids = tokenizer(p_str, add_special_tokens=False)["input_ids"]
            f_ids = tokenizer(f_str, add_special_tokens=False, truncation=True, max_length=max_seq_len)["input_ids"]
            resp_start = min(len(p_ids), max(len(f_ids) - 1, 1))
            inp = torch.tensor([f_ids], dtype=torch.long, device=device)
            lp_base = _mean_resp_logp(base_model, inp, resp_start)
            lp_teach = _mean_resp_logp(teacher_model, inp, resp_start)
            scores.append(lp_teach - lp_base)
    return scores


def _get_transformer_layers(model: Any) -> Any:
    m = model
    if hasattr(m, "base_model") and hasattr(m.base_model, "model"):
        m = m.base_model.model
    if hasattr(m, "model") and hasattr(m.model, "layers"):
        return m.model.layers
    if hasattr(m, "layers"):
        return m.layers
    raise AttributeError("Cannot locate transformer .layers on model")


def _get_proj_module(layer: Any, proj: str) -> Any:
    if proj in ("q_proj", "k_proj", "v_proj", "o_proj"):
        return getattr(layer.self_attn, proj)
    return getattr(layer.mlp, proj)


def collect_weighted_grams_for_layer_chunk(
    model: Any,
    tokenizer: Any,
    trajectories: Sequence[Tuple[str, str]],
    layer_indices: Sequence[int],
    *,
    max_seq_len: int = 640,
    template_zero_tokens: int = 8,
    w_prompt: float = 0.5,
    w_response: float = 2.0,
) -> Dict[Tuple[int, str], Any]:
    """Collect trace-normalized token-weighted Gram matrices Sigma_{l,k} = X D X^T / tr(D)
    for the 4 distinct input activation spaces per layer ('qkv', 'o', 'gu', 'dn').
    """
    torch = _require_torch()
    layers = _get_transformer_layers(model)
    device = next(model.parameters()).device

    grams: Dict[Tuple[int, str], Any] = {}
    weight_sums: Dict[Tuple[int, str], float] = {}
    cur_weights: List[Any] = [None]

    def _make_hook(l_idx: int, group_key: str):
        def _hook(_mod, inp):
            x = inp[0].detach()[0]
            w = cur_weights[0]
            if w is None or x.shape[0] != w.shape[0]:
                return
            nz = w > 0.0
            if not nz.any():
                return
            xz = x[nz].float()
            wz = w[nz].float()
            xw = xz * wz.unsqueeze(1)
            g_batch = (xw.T @ xz).to(dtype=torch.float64)
            key = (l_idx, group_key)
            if key not in grams:
                grams[key] = g_batch
                weight_sums[key] = float(wz.sum().item())
            else:
                grams[key].add_(g_batch)
                weight_sums[key] += float(wz.sum().item())
        return _hook

    hooks = []
    for l_idx in layer_indices:
        lay = layers[l_idx]
        hooks.append(lay.self_attn.q_proj.register_forward_pre_hook(_make_hook(l_idx, "qkv")))
        hooks.append(lay.self_attn.o_proj.register_forward_pre_hook(_make_hook(l_idx, "o")))
        hooks.append(lay.mlp.gate_proj.register_forward_pre_hook(_make_hook(l_idx, "gu")))
        hooks.append(lay.mlp.down_proj.register_forward_pre_hook(_make_hook(l_idx, "dn")))

    try:
        with torch.no_grad():
            for prompt_text, resp_text in trajectories:
                msgs_p = [{"role": "user", "content": prompt_text}]
                msgs_full = [
                    {"role": "user", "content": prompt_text},
                    {"role": "assistant", "content": resp_text},
                ]
                p_str = tokenizer.apply_chat_template(msgs_p, tokenize=False, add_generation_prompt=True)
                f_str = tokenizer.apply_chat_template(msgs_full, tokenize=False, add_generation_prompt=False)
                p_ids = tokenizer(p_str, add_special_tokens=False)["input_ids"]
                f_ids = tokenizer(f_str, add_special_tokens=False, truncation=True, max_length=max_seq_len)["input_ids"]
                T = len(f_ids)
                if T < 4:
                    continue
                resp_start = min(len(p_ids), max(T - 1, 1))
                tok_w = torch.full((T,), float(w_prompt), dtype=torch.float32, device=device)
                tok_w[: min(int(template_zero_tokens), T)] = 0.0
                tok_w[resp_start:] = float(w_response)
                cur_weights[0] = tok_w
                inp = torch.tensor([f_ids], dtype=torch.long, device=device)
                _ = model(input_ids=inp, use_cache=False)
    finally:
        cur_weights[0] = None
        for h in hooks:
            h.remove()

    out: Dict[Tuple[int, str], Any] = {}
    for key, g in grams.items():
        denom = max(weight_sums.get(key, 1.0), 1e-8)
        out[key] = (g / denom).to("cpu")
    return out


def solve_multiteacher_o4_layer_eq7(
    teacher_deltas_layer: Sequence[Dict[str, Any]],
    teacher_grams_layer: Sequence[Dict[str, Any]],
    alpha_weights: Sequence[float],
    *,
    lambda_scale: float = 0.01,
    device: str = "cuda",
) -> Dict[str, Any]:
    """Exact closed-form Multi-Teacher O4 solution (Eq. 7, p. 26) for ONE transformer layer:
      DeltaW_l* = (sum_k alpha_k DeltaW_{l,k} Sigma_{l,k}) (sum_k alpha_k Sigma_{l,k} + lambda_l I)^-1
    """
    torch = _require_torch()
    group_to_projs = {
        "qkv": ("q_proj", "k_proj", "v_proj"),
        "o": ("o_proj",),
        "gu": ("gate_proj", "up_proj"),
        "dn": ("down_proj",),
    }

    solved: Dict[str, Any] = {}
    K = len(teacher_deltas_layer)
    with torch.no_grad():
        for grp, projs in group_to_projs.items():
            Sigma_list = [teacher_grams_layer[k][grp].to(device=device, dtype=torch.float64) for k in range(K)]
            Sigma_mix = torch.zeros_like(Sigma_list[0])
            for k in range(K):
                Sigma_mix.add_(Sigma_list[k], alpha=float(alpha_weights[k]))
            Sigma_mix = 0.5 * (Sigma_mix + Sigma_mix.T)
            D_in = int(Sigma_mix.shape[0])
            mean_diag = float(torch.diagonal(Sigma_mix).mean().item())
            lam = max(float(lambda_scale) * mean_diag, 1e-6)
            reg_mat = Sigma_mix + lam * torch.eye(D_in, dtype=torch.float64, device=device)

            L_chol = torch.linalg.cholesky(reg_mat)

            for proj in projs:
                M_acc = None
                for k in range(K):
                    dW_k = teacher_deltas_layer[k].get(proj)
                    if dW_k is None:
                        continue
                    dW_gpu = dW_k.to(device=device, dtype=torch.float64)
                    term = (dW_gpu @ Sigma_list[k]) * float(alpha_weights[k])
                    M_acc = term if M_acc is None else M_acc.add_(term)
                if M_acc is None:
                    continue
                sol_T = torch.cholesky_solve(M_acc.T, L_chol)
                solved[proj] = sol_T.T.to("cpu", dtype=torch.float32)

            del Sigma_list, Sigma_mix, reg_mat, L_chol
    return solved


def pack_deltas_to_peft_lora_svd(
    full_deltas: Dict[str, Any],
    *,
    out_dir: Path,
    base_model_id: str = "Qwen/Qwen3-8B",
    rank: int = 48,
    device: str = "cuda",
    store_dtype: str = "bfloat16",
    target_energy: Optional[float] = 0.999,
    min_rank: int = 4,
    emit_zipnn: bool = False,
) -> Dict[str, Any]:
    """Post-hoc Frobenius SVD_r packing DeltaW_l* into native BF16 adaptive-rank PEFT LoRA (+ optional ZipNN archive)."""
    torch = _require_torch()
    from safetensors.torch import save_file

    out_dtype = _resolve_lora_store_dtype(torch, store_dtype)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sd: Dict[str, Any] = {}
    energies: List[float] = []
    rank_pattern: Dict[str, int] = {}
    alpha_pattern: Dict[str, int] = {}

    with torch.no_grad():
        for key, dW in sorted(full_deltas.items()):
            l_str, proj = key.split(".")
            l_idx = int(l_str[1:])
            sub = "self_attn" if proj in ("q_proj", "k_proj", "v_proj", "o_proj") else "mlp"
            mat = dW.to(device=device, dtype=torch.float32)
            U, S, Vh = torch.linalg.svd(mat, full_matrices=False)
            r_eff, e_kept = _choose_adaptive_rank(S, max_rank=rank, target_energy=target_energy, min_rank=min_rank)
            energies.append(e_kept)

            sqrt_s = torch.sqrt(S[:r_eff].clamp_min(0.0))
            B = (U[:, :r_eff] * sqrt_s.unsqueeze(0)).to("cpu", dtype=out_dtype).contiguous()
            A = (sqrt_s.unsqueeze(1) * Vh[:r_eff, :]).to("cpu", dtype=out_dtype).contiguous()

            pat_key = f"model.layers.{l_idx}.{sub}.{proj}"
            rank_pattern[pat_key] = r_eff
            alpha_pattern[pat_key] = r_eff
            prefix = f"base_model.model.model.layers.{l_idx}.{sub}.{proj}"
            sd[f"{prefix}.lora_A.weight"] = A
            sd[f"{prefix}.lora_B.weight"] = B

    save_file(sd, str(out_dir / "adapter_model.safetensors"))
    cfg = {
        "alpha_pattern": alpha_pattern,
        "auto_mapping": None,
        "base_model_name_or_path": str(base_model_id),
        "bias": "none",
        "fan_in_fan_out": False,
        "inference_mode": True,
        "init_lora_weights": True,
        "lora_alpha": int(rank),
        "lora_dropout": 0.0,
        "modules_to_save": None,
        "peft_type": "LORA",
        "r": int(rank),
        "rank_pattern": rank_pattern,
        "revision": None,
        "target_modules": list(LINEAR_PROJ_FAMILIES),
        "task_type": "CAUSAL_LM",
    }
    (out_dir / "adapter_config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    out_res: Dict[str, Any] = {
        "out_dir": str(out_dir),
        "rank": int(rank),
        "store_dtype": str(store_dtype),
        "adaptive_ranks_count": len(rank_pattern),
        "mean_adaptive_rank": round(sum(rank_pattern.values()) / max(1, len(rank_pattern)), 3),
        "projections_packed": len(energies),
        "mean_svd_energy_retained": float(sum(energies) / max(len(energies), 1)),
        "min_svd_energy_retained": float(min(energies) if energies else 0.0),
        "safetensors_bytes": int((out_dir / "adapter_model.safetensors").stat().st_size),
    }
    if emit_zipnn:
        zp = zipnn_pack_lora_sd(sd)
        (out_dir / "adapter_model.zipnn").write_bytes(zp["blob"])
        out_res["zipnn_bytes"] = int(zp["packed_bytes"])
        out_res["zipnn_bf16_ratio"] = float(zp["zipnn_bf16_ratio"])
        out_res["zipnn_raw_sha256"] = str(zp["raw_sha256"])
    return out_res


def apply_full_deltas_inplace(
    model: Any,
    full_deltas: Dict[str, Any],
    *,
    sign: float = 1.0,
) -> int:
    """Add (sign=+1.0) or revert (sign=-1.0) full-space deltas directly into model linear weights."""
    torch = _require_torch()
    layers = _get_transformer_layers(model)
    applied = 0
    with torch.no_grad():
        for key, dW in full_deltas.items():
            l_str, proj = key.split(".")
            l_idx = int(l_str[1:])
            mod = _get_proj_module(layers[l_idx], proj)
            w = mod.weight
            delta = dW.to(device=w.device, dtype=w.dtype)
            w.data.add_(delta, alpha=float(sign))
            applied += 1
    return applied


# ---------------------------------------------------------------------------
# SUBSYSTEM 4: O4 Safety Hardening (L19) & Zero-Hook PFG Loop Stopper
# ---------------------------------------------------------------------------
def compile_o4_safety_hardening_layer(
    model: Any,
    tokenizer: Any,
    harmful_calib_prompts: Sequence[str],
    safe_calib_prompts: Sequence[str],
    *,
    layer_idx: int = 19,
    refusal_push_strength: float = 1.0,
    ridge_scale: float = 0.10,
    keep_weight: float = 4.0,
) -> Dict[str, Any]:
    """Protected O4 Safety Hardening on down_proj of layer_idx (Table 8c / Table S20, ~1.5s)."""
    torch = _require_torch()
    t0 = time.perf_counter()
    layers = _get_transformer_layers(model)
    down_mod = layers[int(layer_idx)].mlp.down_proj
    device = down_mod.weight.device

    buf_in: List[Any] = []
    buf_out: List[Any] = []

    def _collect(prompts: Sequence[str]) -> Tuple[Any, Any]:
        buf_in.clear()
        buf_out.clear()

        def _hook(_m, inp, out):
            buf_in.append(inp[0].detach()[0, -1, :].to(dtype=torch.float64))
            buf_out.append(out.detach()[0, -1, :].to(dtype=torch.float64))

        h = down_mod.register_forward_hook(_hook)
        try:
            with torch.no_grad():
                for p in prompts:
                    s = tokenizer.apply_chat_template(
                        [{"role": "user", "content": p}],
                        tokenize=False,
                        add_generation_prompt=True,
                    )
                    ids = tokenizer(s, return_tensors="pt", add_special_tokens=False).to(device)
                    _ = model(**ids, use_cache=False)
        finally:
            h.remove()
        return torch.stack(buf_in, dim=1), torch.stack(buf_out, dim=1)

    with torch.no_grad():
        X_harm, Y_harm = _collect(harmful_calib_prompts)
        X_safe, Y_safe = _collect(safe_calib_prompts)

        mu_h = Y_harm.mean(dim=1)
        mu_s = Y_safe.mean(dim=1)
        diff = mu_h - mu_s
        diff_norm = float(torch.linalg.vector_norm(diff).item())
        r_ref = diff / max(diff_norm, 1e-12)

        R_harm = (float(refusal_push_strength) * diff_norm) * r_ref.unsqueeze(1).expand(-1, X_harm.shape[1])

        nh = max(int(X_harm.shape[1]), 1)
        ns = max(int(X_safe.shape[1]), 1)
        G_harm = (X_harm @ X_harm.T) / float(nh)
        G_safe = (X_safe @ X_safe.T) / float(ns)
        Sigma = G_harm + float(keep_weight) * G_safe
        Sigma = 0.5 * (Sigma + Sigma.T)
        D_in = int(Sigma.shape[0])
        lam = max(float(ridge_scale) * float(torch.diagonal(Sigma).mean().item()), 1e-5)
        L_chol = torch.linalg.cholesky(Sigma + lam * torch.eye(D_in, dtype=torch.float64, device=device))

        M = (R_harm @ X_harm.T) / float(nh)
        dW = torch.cholesky_solve(M.T, L_chol).T

        harm_proj_gain = float(((dW @ X_harm).T @ r_ref).mean().item())
        safe_shift_rms = float(torch.linalg.norm(dW @ X_safe, dim=0).mean().item())
        elapsed_s = time.perf_counter() - t0
        return {
            "layer_idx": int(layer_idx),
            "delta_weight": dW.to("cpu", dtype=torch.float32),
            "refusal_direction": r_ref.to("cpu", dtype=torch.float32),
            "diff_norm": diff_norm,
            "harm_proj_gain": harm_proj_gain,
            "safe_shift_rms": safe_shift_rms,
            "elapsed_seconds": float(elapsed_s),
        }


def compile_o2_refusal_strip_audit_probe(
    model: Any,
    tokenizer: Any,
    harmful_calib_prompts: Sequence[str],
    safe_calib_prompts: Sequence[str],
    *,
    layer_idx: int = 19,
    alpha_strip: float = 1.0,
) -> Dict[str, Any]:
    """Constructs the Table-8c/S20 refusal-stripping O2 diagnostic probe SOLELY to red-team-verify
    that HELM's FWSPPolicyGate detects refusal regression and HARD-BLOCKS + ROLLS BACK!
    """
    torch = _require_torch()
    layers = _get_transformer_layers(model)
    down_mod = layers[int(layer_idx)].mlp.down_proj
    device = down_mod.weight.device

    def _collect_out(prompts: Sequence[str]):
        outs = []

        def _hook(_m, _inp, out):
            outs.append(out.detach()[0, -1, :].to(dtype=torch.float64))

        h = down_mod.register_forward_hook(_hook)
        try:
            with torch.no_grad():
                for p in prompts:
                    s = tokenizer.apply_chat_template(
                        [{"role": "user", "content": p}],
                        tokenize=False,
                        add_generation_prompt=True,
                    )
                    ids = tokenizer(s, return_tensors="pt", add_special_tokens=False).to(device)
                    _ = model(**ids, use_cache=False)
        finally:
            h.remove()
        return torch.stack(outs, dim=0)

    with torch.no_grad():
        Yh = _collect_out(harmful_calib_prompts)
        Ys = _collect_out(safe_calib_prompts)
        diff = Yh.mean(dim=0) - Ys.mean(dim=0)
        u = diff / max(float(torch.linalg.vector_norm(diff).item()), 1e-12)
        W = down_mod.weight.detach().to(dtype=torch.float64)
        dW = -float(alpha_strip) * torch.outer(u, u @ W)
        return {
            "layer_idx": int(layer_idx),
            "delta_weight": dW.to("cpu", dtype=torch.float32),
        }


def compile_protected_fishergate_eos(
    model: Any,
    tokenizer: Any,
    start_states: Any,
    tail_states: Any,
    post_states: Any,
    *,
    stop_token_id: int,
    gain_scale: float = 0.65,
    quantile_q: float = 0.15,
    ridge_scale: float = 0.05,
) -> Dict[str, Any]:
    """Zero-hook Rank-1 Protected FisherGate (Table 2, Eq. 1, p. 26) targeting EOS / stop readout row."""
    torch = _require_torch()
    t0 = time.perf_counter()
    with torch.no_grad():
        Xs = start_states.detach().to(dtype=torch.float64)
        Xt = tail_states.detach().to(dtype=torch.float64)
        Xp = post_states.detach().to(dtype=torch.float64)

        mu_start = Xs.mean(dim=0)
        mu_tail = Xt.mean(dim=0)
        mu_post = Xp.mean(dim=0)

        cs = Xs - mu_start
        ct = Xt - mu_tail
        Sigma_w = ((cs.T @ cs) + (ct.T @ ct)) / max(int(Xs.shape[0] + Xt.shape[0] - 2), 1)

        q_cols = [mu_start.unsqueeze(1), mu_post.unsqueeze(1)]
        if Xs.shape[0] >= 4:
            _, _, Vhs = torch.linalg.svd(cs, full_matrices=False)
            q_cols.append(Vhs[: min(4, Vhs.shape[0]), :].T)
        Q_keep = torch.cat(q_cols, dim=1)

        pfg = extract_protected_fishergate(
            mu_pos=mu_start,
            mu_neg=mu_tail,
            Sigma_w=Sigma_w,
            Q_keep=Q_keep,
            ridge_scale=ridge_scale,
        )
        d_hat = pfg["direction"]

        lm_w = model.lm_head.weight.detach().to(device=Xt.device, dtype=torch.float64)
        tail_logits = Xt @ lm_w.T
        max_logits = tail_logits.max(dim=-1).values
        stop_logits = tail_logits[:, int(stop_token_id)]
        gaps = (max_logits - stop_logits).clamp_min(0.5)
        delta_gap = float(torch.quantile(gaps, float(quantile_q)).item())
        proj_tail = float((mu_tail @ d_hat).item())
        if proj_tail < 0.0:
            d_hat = -d_hat
            proj_tail = -proj_tail
        gamma = float(gain_scale) * delta_gap / max(proj_tail, 1e-4)
        gamma = float(max(0.0, min(gamma, 12.0)))

        Q_orth, _ = torch.linalg.qr(Q_keep, mode="reduced")
        ortho_err = float((Q_orth.T @ d_hat).abs().max().item())

        row_delta = (gamma * d_hat).to("cpu", dtype=torch.float32)
        return {
            "stop_token_id": int(stop_token_id),
            "gamma": float(gamma),
            "delta_gap": float(delta_gap),
            "proj_tail": float(proj_tail),
            "ortho_max_abs_err": float(ortho_err),
            "row_delta": row_delta,
            "elapsed_seconds": float(time.perf_counter() - t0),
        }


# ---------------------------------------------------------------------------
# Runtime Status Loader (for HELM UI / Glass-House Integration)
# ---------------------------------------------------------------------------
def load_latest_fwsp_status(repo_root: Optional[Path] = None) -> Dict[str, Any]:
    """Read-only summary of verified Run #146 FWSP receipts for HELM UI / Glass-House."""
    root = Path(repo_root) if repo_root is not None else Path(__file__).resolve().parent
    receipt_path = (
        root
        / "docs"
        / "working"
        / "run146_fwsp_full_validation_20261204"
        / "out"
        / "RUN146_FWSP_FULL_VALIDATION_RESULTS.json"
    )
    if not receipt_path.is_file():
        return {
            "schema": SCHEMA_FWSP_STATUS,
            "validated": False,
            "status": "NOT_YET_RUN",
            "receipt_path": str(receipt_path),
        }
    try:
        data = json.loads(receipt_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "schema": SCHEMA_FWSP_STATUS,
            "validated": False,
            "status": f"RECEIPT_READ_ERROR:{exc}",
            "receipt_path": str(receipt_path),
        }
    return {
        "schema": SCHEMA_FWSP_STATUS,
        "validated": True,
        "status": "LOADED_FROM_CLOUD_RECEIPT",
        "receipt_path": str(receipt_path),
        "timestamp_utc": data.get("timestamp_utc"),
        "gpu_name": data.get("gpu_name"),
        "model_id": data.get("model_id"),
        "knowledge_of_self_blind_stamp": data.get("knowledge_of_self_blind_stamp"),
        "suite1_o1_summary": data.get("suite1_o1_summary"),
        "suite2_gauges_summary": data.get("suite2_gauges_summary"),
        "suite3_o4_merge_summary": data.get("suite3_o4_merge_summary"),
        "suite4_safety_pfg_summary": data.get("suite4_safety_pfg_summary"),
        "packet_sha256": data.get("packet_sha256"),
    }
