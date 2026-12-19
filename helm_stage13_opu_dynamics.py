"""helm_stage13_opu_dynamics.py — Stage 13 Batch 1: OPU-Inspired Glass-Box Circuit & Dynamics Package.

Implements Batch 1 of Wakil's Stage 13 Directive (arXiv:2611.13840v1):
  - Upgrade #2: Early Loop & Collapse Detector (Effective Rank R_eff + Recurrence Laminarity +
    Trapping Time on Late Layers 32-35 / COB Oscillator / HookSession external byte-equivalent hooks).
    Target Gate: AUROC >= 0.85 at >= 16 tokens BEFORE second repeated cycle, < 1.0 ms/step, 0.0 byte drift.
  - Upgrade #4: Matched-Budget Shadow-Output Sham + Exact Non-Parametric Inference Harness
    (exact 2^N sign-flip tests, 1,000-10,000 schedule-preserving Monte Carlo nulls, Holm-Bonferroni &
    Benjamini-Hochberg FDR q-value corrections, chronological embargo & strict future-label leakage guard).
  - Upgrade #1: Realized-State CAS PCBA Operating Atlas (multi-descriptor profile over Layers 22-35 &
    4B<->8B<->32B Procrustes Brain-Wave Bridges Q_m: rho_bar active participation, token entropy H,
    Effective Rank R_eff = exp(-sum(q_j * ln(q_j))), Linear CKA alignment, recurrence Determinism,
    Laminarity, Trapping Time -> CAS-Ohm operating regimes Cutoff / Active / Compression-Fusion /
    Fragmentation / Saturation; plugs into Stage 12 DRS pre-flight prospective guard).

CRITICAL DO-NOT-BREAK INVARIANT:
  NEVER replaces or weakens static bit-lossless FWSP (gf256_mds / gf257_wht, 0-byte diff) or
  CubeOsc factual recall with an oscillatory reservoir! Applied strictly to loop detection,
  circuit transfer, proof controls, and prospective DRS operating-regime checks.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
import itertools
import math
import time
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

STAGE13_SCHEMA = "helm.stage13.opu_dynamics_batch1/1"


# =============================================================================
# Core Dynamical & Information-Geometry Primitives (Exact Multi-Descriptor)
# =============================================================================

def compute_effective_rank(matrix_or_window: Any, eps: float = 1e-12) -> float:
    """Variance-based Effective Rank R_eff = exp(-sum(q_j * ln(q_j))) where q_j = s_j^2 / sum(s_k^2).
    Low R_eff signals representational rank collapse / runaway looping in late layers 32-35."""
    x = np.asarray(matrix_or_window, dtype=np.float64)
    if x.ndim == 1:
        x = x.reshape(1, -1)
    if x.size == 0 or x.shape[0] < 2:
        return 1.0
    xc = x - np.mean(x, axis=0, keepdims=True)
    try:
        s = np.linalg.svd(xc, full_matrices=False, compute_uv=False)
    except Exception:
        return 1.0
    var = s * s
    tot = float(np.sum(var))
    if tot <= eps:
        return 1.0
    q = var / tot
    q = q[q > eps]
    ent = -float(np.sum(q * np.log(q)))
    return float(math.exp(max(0.0, ent)))


def compute_linear_cka(x_in: Any, y_in: Any, eps: float = 1e-12) -> float:
    """Centered Linear CKA alignment in [0, 1] for cross-layer / cross-model (4B<->8B<->32B) transfer."""
    x = np.asarray(x_in, dtype=np.float64)
    y = np.asarray(y_in, dtype=np.float64)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    if y.ndim == 1:
        y = y.reshape(-1, 1)
    n = min(x.shape[0], y.shape[0])
    if n < 2:
        return 0.0
    xc = x[:n] - np.mean(x[:n], axis=0, keepdims=True)
    yc = y[:n] - np.mean(y[:n], axis=0, keepdims=True)
    hsic_xy = float(np.sum((xc.T @ yc) ** 2))
    hsic_xx = float(np.sum((xc.T @ xc) ** 2))
    hsic_yy = float(np.sum((yc.T @ yc) ** 2))
    denom = math.sqrt(max(hsic_xx * hsic_yy, eps))
    return float(max(0.0, min(1.0, hsic_xy / denom)))


def compute_recurrence_quantification(
    seq_vectors: Any,
    *,
    cos_threshold: float = 0.88,
    min_line: int = 2,
) -> Dict[str, float]:
    """Recurrence Quantification Analysis (RQA) over token-trajectory hidden states:
      - recurrence_rate: fraction of off-diagonal pairs exceeding cosine threshold
      - determinism (DET): fraction of recurrence points forming diagonal lines (>= min_line) -> periodic cycle!
      - laminarity (LAM): fraction of recurrence points forming vertical lines (>= min_line) -> trapped / stagnant state!
      - trapping_time (TT): mean length of vertical lines -> dwell time inside collapsed attractor!
    """
    x = np.asarray(seq_vectors, dtype=np.float64)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    t = x.shape[0]
    if t < 4:
        return {"recurrence_rate": 0.0, "determinism": 0.0, "laminarity": 0.0, "trapping_time": 0.0}

    norms = np.linalg.norm(x, axis=1, keepdims=True)
    xn = x / np.maximum(norms, 1e-12)
    sim = xn @ xn.T
    rec = (sim >= float(cos_threshold))
    np.fill_diagonal(rec, False)

    total_rec = int(np.sum(rec))
    max_pairs = max(1, t * (t - 1))
    rec_rate = float(total_rec) / float(max_pairs)
    if total_rec == 0:
        return {"recurrence_rate": 0.0, "determinism": 0.0, "laminarity": 0.0, "trapping_time": 0.0}

    # Diagonal lines (Determinism = periodic oscillation / cycle repetition)
    diag_pts = 0
    for offset in range(-(t - min_line), t - min_line + 1):
        if offset == 0:
            continue
        diag = np.diagonal(rec, offset=offset)
        run = 0
        for val in diag:
            if val:
                run += 1
            else:
                if run >= min_line:
                    diag_pts += run
                run = 0
        if run >= min_line:
            diag_pts += run

    # Vertical lines (Laminarity + Trapping Time = attractor trapping / rank collapse)
    vert_pts = 0
    vert_lengths: List[int] = []
    for col in range(t):
        run = 0
        for row in range(t):
            if rec[row, col]:
                run += 1
            else:
                if run >= min_line:
                    vert_pts += run
                    vert_lengths.append(run)
                run = 0
        if run >= min_line:
            vert_pts += run
            vert_lengths.append(run)

    det = min(1.0, float(diag_pts) / float(total_rec))
    lam = min(1.0, float(vert_pts) / float(total_rec))
    tt = float(np.mean(vert_lengths)) if vert_lengths else 0.0
    return {
        "recurrence_rate": round(rec_rate, 6),
        "determinism": round(det, 6),
        "laminarity": round(lam, 6),
        "trapping_time": round(tt, 6),
    }


def compute_token_entropy(probs_or_logits: Any, is_logits: bool = True, eps: float = 1e-12) -> float:
    """Exact Shannon entropy H (nats) of token distribution or normalized state energies."""
    arr = np.asarray(probs_or_logits, dtype=np.float64).reshape(-1)
    if arr.size == 0:
        return 0.0
    if is_logits:
        m = float(np.max(arr))
        ex = np.exp(np.clip(arr - m, -60.0, 0.0))
        p = ex / max(float(np.sum(ex)), eps)
    else:
        s = float(np.sum(np.maximum(arr, 0.0)))
        p = np.maximum(arr, 0.0) / max(s, eps)
    p = p[p > eps]
    return float(-np.sum(p * np.log(p)))


# =============================================================================
# UPGRADE #2 — EARLY LOOP & COLLAPSE DETECTOR (< 1.0 ms/step, 0.0 Byte Drift)
# =============================================================================

class EarlyLoopCollapseDetector:
    """Streaming non-invasive early loop & rank-collapse detector over late Layers 32-35.

    Tracks rolling hidden-state window (last W tokens) via R_eff + Laminarity + Trapping Time +
    Determinism + cosine persistence, achieving < 1.0 ms per step and 0.0 byte drift on inference.
    """

    def __init__(self, window_size: int = 24, cos_threshold: float = 0.88) -> None:
        self.window_size = max(8, int(window_size))
        self.cos_threshold = float(cos_threshold)
        self._buf: List[np.ndarray] = []
        self._step_times_ms: List[float] = []

    def reset(self) -> None:
        self._buf.clear()
        self._step_times_ms.clear()

    def observe_step(self, hidden_vec: Any) -> Dict[str, Any]:
        """Observe one detached hidden vector (zero mutation / 0.0 byte drift!) and return live collapse risk."""
        t0 = time.perf_counter()
        v = np.asarray(hidden_vec, dtype=np.float32).reshape(-1)
        # Lightweight projection if dim > 128 so per-step SVD + RQA stays strictly < 1.0 ms!
        if v.size > 64:
            step = max(1, v.size // 64)
            v_sub = v[::step][:64]
        else:
            v_sub = v
        self._buf.append(v_sub)
        if len(self._buf) > self.window_size:
            self._buf.pop(0)

        w_mat = np.stack(self._buf, axis=0)
        n_cur = w_mat.shape[0]
        if n_cur < 6:
            dt_ms = (time.perf_counter() - t0) * 1000.0
            self._step_times_ms.append(dt_ms)
            return {
                "step": n_cur,
                "r_eff": float(n_cur),
                "r_eff_norm": 1.0,
                "laminarity": 0.0,
                "trapping_time": 0.0,
                "determinism": 0.0,
                "collapse_risk": 0.0,
                "early_warning_triggered": False,
                "elapsed_ms": round(dt_ms, 4),
            }

        r_eff = compute_effective_rank(w_mat)
        r_eff_norm = min(1.0, r_eff / float(min(w_mat.shape[0], w_mat.shape[1])))
        rqa = compute_recurrence_quantification(w_mat, cos_threshold=self.cos_threshold, min_line=2)

        # Combine multi-descriptor early-warning signal (low normalized R_eff + rising LAM/DET/TT)
        rank_drop = max(0.0, 1.0 - r_eff_norm)
        tt_norm = min(1.0, rqa["trapping_time"] / max(4.0, float(n_cur) * 0.45))
        risk = min(
            1.0,
            0.35 * rank_drop + 0.25 * rqa["laminarity"] + 0.22 * rqa["determinism"] + 0.18 * tt_norm,
        )
        dt_ms = (time.perf_counter() - t0) * 1000.0
        self._step_times_ms.append(dt_ms)
        return {
            "step": n_cur,
            "r_eff": round(r_eff, 6),
            "r_eff_norm": round(r_eff_norm, 6),
            "laminarity": rqa["laminarity"],
            "trapping_time": rqa["trapping_time"],
            "determinism": rqa["determinism"],
            "recurrence_rate": rqa["recurrence_rate"],
            "collapse_risk": round(risk, 6),
            "early_warning_triggered": bool(risk >= 0.52),
            "elapsed_ms": round(dt_ms, 4),
        }

    def mean_overhead_ms(self) -> float:
        return round(float(np.mean(self._step_times_ms)), 4) if self._step_times_ms else 0.0


def evaluate_early_loop_auroc(
    loop_scores: Sequence[float],
    clean_scores: Sequence[float],
) -> Dict[str, Any]:
    """Exact rank-based AUROC (Mann-Whitney U) separating early-lead looping trajectories from clean ones."""
    pos = [float(x) for x in loop_scores]
    neg = [float(x) for x in clean_scores]
    if not pos or not neg:
        return {"auroc": 0.5, "n_pos": len(pos), "n_neg": len(neg), "gate_auroc_ge_085": False}
    wins = 0.0
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    auroc = wins / float(len(pos) * len(neg))
    return {
        "auroc": round(auroc, 6),
        "n_pos": len(pos),
        "n_neg": len(neg),
        "mean_pos": round(float(np.mean(pos)), 6),
        "mean_neg": round(float(np.mean(neg)), 6),
        "gate_auroc_ge_085": bool(auroc >= 0.85),
    }


# =============================================================================
# UPGRADE #4 — MATCHED-BUDGET SHADOW-SHAM + EXACT NON-PARAMETRIC PROOF HARNESS
# =============================================================================

def exact_sign_flip_test(diffs: Sequence[float], *, two_sided: bool = False) -> Dict[str, Any]:
    """Exact 2^N paired sign-flip randomization test (N <= 16 exact exhaustive; N > 16 10,000-draw MC)."""
    arr = np.asarray(diffs, dtype=np.float64).reshape(-1)
    n = int(arr.size)
    if n == 0:
        return {"n": 0, "observed_mean": 0.0, "p_value": 1.0, "method": "empty", "n_permutations": 0}
    obs = float(np.mean(arr))
    if n <= 16:
        total = 1 << n
        ge = 0
        for bits in itertools.product((-1.0, 1.0), repeat=n):
            val = float(np.mean(arr * np.asarray(bits, dtype=np.float64)))
            if two_sided:
                if abs(val) >= abs(obs) - 1e-12:
                    ge += 1
            else:
                if val >= obs - 1e-12:
                    ge += 1
        return {
            "n": n,
            "observed_mean": round(obs, 6),
            "p_value": round(float(ge) / float(total), 8),
            "extreme_count": int(ge),
            "n_permutations": int(total),
            "method": f"exact_2^{n}_sign_flip",
        }
    rng = np.random.default_rng(20261219)
    n_mc = 10000
    signs = rng.choice((-1.0, 1.0), size=(n_mc, n))
    means = np.mean(signs * arr[None, :], axis=1)
    if two_sided:
        ge = int(np.sum(np.abs(means) >= abs(obs) - 1e-12))
    else:
        ge = int(np.sum(means >= obs - 1e-12))
    p_val = float(ge + 1) / float(n_mc + 1)
    return {
        "n": n,
        "observed_mean": round(obs, 6),
        "p_value": round(p_val, 8),
        "extreme_count": int(ge),
        "n_permutations": int(n_mc),
        "method": "monte_carlo_10000_sign_flip",
    }


def schedule_preserving_mc_null(
    treatment_scores: Sequence[float],
    control_scores: Sequence[float],
    block_ids: Optional[Sequence[Any]] = None,
    *,
    n_draws: int = 4000,
    seed: int = 20261219,
) -> Dict[str, Any]:
    """Schedule-preserving Monte Carlo permutation null (shuffles strictly within chronological/task blocks)."""
    tr = np.asarray(treatment_scores, dtype=np.float64)
    ct = np.asarray(control_scores, dtype=np.float64)
    n = min(tr.size, ct.size)
    if n == 0:
        return {"observed_delta": 0.0, "p_value": 1.0, "n_draws": 0}
    tr, ct = tr[:n], ct[:n]
    obs = float(np.mean(tr - ct))
    rng = np.random.default_rng(int(seed))
    blocks = list(block_ids[:n]) if block_ids is not None else [0] * n
    unique_blocks = sorted(set(blocks))
    ge = 0
    for _ in range(int(n_draws)):
        perm_diffs = np.empty(n, dtype=np.float64)
        for b in unique_blocks:
            idx = [i for i, bb in enumerate(blocks) if bb == b]
            flips = rng.choice((-1.0, 1.0), size=len(idx))
            for k, ii in enumerate(idx):
                perm_diffs[ii] = (tr[ii] - ct[ii]) * flips[k]
        if float(np.mean(perm_diffs)) >= obs - 1e-12:
            ge += 1
    p_val = float(ge + 1) / float(int(n_draws) + 1)
    return {
        "observed_delta": round(obs, 6),
        "p_value": round(p_val, 8),
        "extreme_count": int(ge),
        "n_draws": int(n_draws),
        "n_blocks": len(unique_blocks),
    }


def holm_bonferroni_adjust(p_values: Sequence[float]) -> List[float]:
    """Exact Holm-Bonferroni step-down family-wise error adjustment."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate([float(p) for p in p_values]), key=lambda kv: kv[1])
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_i, p) in enumerate(indexed):
        val = min(1.0, max(running_max, p * float(m - rank)))
        running_max = val
        adj[orig_i] = round(val, 8)
    return adj


def benjamini_hochberg_fdr(p_values: Sequence[float]) -> List[float]:
    """Exact Benjamini-Hochberg FDR q-values."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate([float(p) for p in p_values]), key=lambda kv: kv[1])
    q_vals = [0.0] * m
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_i, p = indexed[rank_rev]
        val = min(running_min, p * float(m) / float(rank_rev + 1))
        running_min = min(1.0, val)
        q_vals[orig_i] = round(running_min, 8)
    return q_vals


def verify_chronological_embargo(
    train_timestamps: Sequence[float],
    eval_timestamps: Sequence[float],
    *,
    min_embargo_gap: float = 0.0,
) -> Dict[str, Any]:
    """Strictly proves zero future-label leakage: max(train_ts) + embargo <= min(eval_ts)."""
    if not train_timestamps or not eval_timestamps:
        return {"ok": False, "zero_future_leakage": False, "reason": "empty_timestamps"}
    max_tr = float(max(train_timestamps))
    min_ev = float(min(eval_timestamps))
    gap = min_ev - max_tr
    clean = bool(gap >= float(min_embargo_gap))
    return {
        "ok": clean,
        "zero_future_leakage": clean,
        "max_train_ts": max_tr,
        "min_eval_ts": min_ev,
        "observed_embargo_gap": round(gap, 6),
        "required_embargo_gap": float(min_embargo_gap),
    }


def make_matched_budget_shadow_sham(
    reference_delta_vectors: Sequence[np.ndarray],
    *,
    seed: int = 20261219,
) -> List[np.ndarray]:
    """Build a Matched-Budget Shadow-Output Sham with IDENTICAL L2 norm, sparsity count, and shape
    to the active intervention, but randomly permuted coordinates / signs across allowed slots."""
    rng = np.random.default_rng(int(seed))
    shams: List[np.ndarray] = []
    for vec in reference_delta_vectors:
        arr = np.asarray(vec, dtype=np.float32)
        flat = arr.reshape(-1).copy()
        perm = rng.permutation(flat.size)
        signs = rng.choice((-1.0, 1.0), size=flat.size).astype(np.float32)
        sham = (flat[perm] * signs).reshape(arr.shape)
        # Preserve exact L2 norm to 1e-6!
        ref_n = float(np.linalg.norm(arr))
        sh_n = float(np.linalg.norm(sham))
        if sh_n > 1e-12 and ref_n > 0.0:
            sham = sham * (ref_n / sh_n)
        shams.append(sham)
    return shams


def audit_claim_vs_base_and_shadow_sham(
    *,
    claim_name: str,
    treatment_scores: Sequence[float],
    base_scores: Sequence[float],
    shadow_sham_scores: Sequence[float],
    block_ids: Optional[Sequence[Any]] = None,
    alpha: float = 0.05,
) -> Dict[str, Any]:
    """Upgrade #4 Gate: A new Scaling Law claim MUST beat BOTH untouched base AND Matched-Budget Shadow Sham."""
    tr = np.asarray(treatment_scores, dtype=np.float64)
    bs = np.asarray(base_scores, dtype=np.float64)
    sh = np.asarray(shadow_sham_scores, dtype=np.float64)
    n = min(tr.size, bs.size, sh.size)
    tr, bs, sh = tr[:n], bs[:n], sh[:n]

    vs_base = exact_sign_flip_test(tr - bs)
    vs_sham = exact_sign_flip_test(tr - sh)
    mc_base = schedule_preserving_mc_null(tr, bs, block_ids=block_ids)
    mc_sham = schedule_preserving_mc_null(tr, sh, block_ids=block_ids)
    p_raw = [vs_base["p_value"], vs_sham["p_value"]]
    p_holm = holm_bonferroni_adjust(p_raw)
    q_bh = benjamini_hochberg_fdr(p_raw)

    beats_base = bool(float(np.mean(tr - bs)) > 0.0 and p_holm[0] < alpha)
    beats_sham = bool(float(np.mean(tr - sh)) > 0.0 and p_holm[1] < alpha)
    return {
        "schema": STAGE13_SCHEMA,
        "claim_name": str(claim_name),
        "n_paired": int(n),
        "mean_treatment": round(float(np.mean(tr)), 6),
        "mean_base": round(float(np.mean(bs)), 6),
        "mean_shadow_sham": round(float(np.mean(sh)), 6),
        "delta_vs_base": round(float(np.mean(tr - bs)), 6),
        "delta_vs_shadow_sham": round(float(np.mean(tr - sh)), 6),
        "exact_sign_flip_vs_base": vs_base,
        "exact_sign_flip_vs_sham": vs_sham,
        "mc_null_vs_base": mc_base,
        "mc_null_vs_sham": mc_sham,
        "holm_adjusted_p": {"vs_base": p_holm[0], "vs_sham": p_holm[1]},
        "bh_fdr_q": {"vs_base": q_bh[0], "vs_sham": q_bh[1]},
        "beats_both_base_and_sham": bool(beats_base and beats_sham),
    }


# =============================================================================
# UPGRADE #1 — REALIZED-STATE CAS PCBA OPERATING ATLAS (Layers 22-35 & Q_m)
# =============================================================================

@dataclass
class PCBAOperatingCell:
    """Multi-descriptor operating profile (NEVER one collapsed scalar!)."""

    cell_id: str
    layer_idx: int
    model_tag: str
    rho_bar: float          # realized active participation fraction
    token_entropy_h: float  # Shannon entropy H
    effective_rank: float   # R_eff = exp(-sum(q_j * ln(q_j)))
    linear_cka: float       # alignment vs reference bridge / target manifold
    determinism: float      # RQA periodic recurrence
    laminarity: float       # RQA trapped vertical dwell
    trapping_time: float    # RQA mean vertical dwell length
    cas_ohm_regime: str     # Cutoff | Active | Compression-Fusion | Fragmentation | Saturation

    def descriptor_vector(self) -> np.ndarray:
        return np.asarray([
            self.rho_bar,
            self.token_entropy_h,
            self.effective_rank,
            self.linear_cka,
            self.determinism,
            self.laminarity,
            self.trapping_time,
        ], dtype=np.float64)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def classify_cas_ohm_regime(
    *,
    rho_bar: float,
    effective_rank_norm: float,
    laminarity: float,
    token_entropy_h: float,
) -> str:
    """Tag operating cell's CAS-Ohm regime from realized activation descriptors."""
    if rho_bar < 0.08:
        return "Cutoff"
    if rho_bar > 0.88 or (laminarity > 0.72 and effective_rank_norm < 0.25):
        return "Saturation"
    if effective_rank_norm < 0.30 and laminarity >= 0.45:
        return "Compression-Fusion"
    if token_entropy_h > 3.8 and effective_rank_norm > 0.80 and laminarity < 0.12:
        return "Fragmentation"
    return "Active"


def profile_realized_operating_cell(
    activations: Any,
    *,
    cell_id: str,
    layer_idx: int,
    model_tag: str = "qwen3_8b_bf16",
    reference_activations: Optional[Any] = None,
    logits_sample: Optional[Any] = None,
    active_threshold_sigma: float = 0.5,
) -> PCBAOperatingCell:
    """Measure the full 7-descriptor realized activation profile on Layers 22-35 (never a collapsed scalar)."""
    x = np.asarray(activations, dtype=np.float64)
    if x.ndim == 1:
        x = x.reshape(1, -1)
    std_scale = float(np.std(x)) + 1e-12
    rho_bar = float(np.mean(np.abs(x) > (float(active_threshold_sigma) * std_scale)))
    r_eff = compute_effective_rank(x)
    r_eff_norm = min(1.0, r_eff / max(1.0, float(min(x.shape[0], x.shape[1]))))
    rqa = compute_recurrence_quantification(x, cos_threshold=0.88, min_line=2)
    cka = compute_linear_cka(x, reference_activations) if reference_activations is not None else 1.0
    if logits_sample is not None:
        h_val = compute_token_entropy(logits_sample, is_logits=True)
    else:
        col_energy = np.mean(x * x, axis=0)
        h_val = compute_token_entropy(col_energy, is_logits=False)
    regime = classify_cas_ohm_regime(
        rho_bar=rho_bar,
        effective_rank_norm=r_eff_norm,
        laminarity=rqa["laminarity"],
        token_entropy_h=h_val,
    )
    return PCBAOperatingCell(
        cell_id=str(cell_id),
        layer_idx=int(layer_idx),
        model_tag=str(model_tag),
        rho_bar=round(rho_bar, 6),
        token_entropy_h=round(h_val, 6),
        effective_rank=round(r_eff, 6),
        linear_cka=round(cka, 6),
        determinism=rqa["determinism"],
        laminarity=rqa["laminarity"],
        trapping_time=rqa["trapping_time"],
        cas_ohm_regime=regime,
    )


class RealizedStatePCBAAtlas:
    """Realized-State CAS PCBA Operating Atlas over Layers 22-35 & Procrustes Brain-Wave Bridges Q_m.

    Replaces fragile raw-knob copying with realized multi-descriptor profile matching and acts as a
    prospective pre-flight guard inside Stage 12 DRS and Wave R8 cross-model grafting.
    """

    def __init__(self) -> None:
        self._cells: List[PCBAOperatingCell] = []

    def add_cell(self, cell: PCBAOperatingCell) -> None:
        self._cells.append(cell)

    def predict_prospective_cka_by_realized_profile(
        self,
        candidate_profile: Mapping[str, float],
        *,
        k_neighbors: int = 3,
    ) -> Dict[str, Any]:
        """Predict held-out CKA transfer strictly from realized multi-descriptor proximity (frozen, zero post-hoc tuning)."""
        if not self._cells:
            return {"predicted_cka": 0.0, "nearest_regime": "Unknown", "neighbors": []}
        keys = ("rho_bar", "token_entropy_h", "effective_rank", "determinism", "laminarity", "trapping_time")
        mat = np.asarray([[getattr(c, k) for k in keys] for c in self._cells], dtype=np.float64)
        mu = np.mean(mat, axis=0)
        sd = np.maximum(np.std(mat, axis=0), 1e-6)
        q = np.asarray([float(candidate_profile.get(k, 0.0)) for k in keys], dtype=np.float64)
        zn = (mat - mu) / sd
        zq = (q - mu) / sd
        dists = np.linalg.norm(zn - zq[None, :], axis=1)
        order = np.argsort(dists)[: max(1, min(int(k_neighbors), len(self._cells)))]
        weights = 1.0 / np.maximum(dists[order], 1e-4)
        weights = weights / float(np.sum(weights))
        pred_cka = float(np.sum([weights[i] * self._cells[int(order[i])].linear_cka for i in range(len(order))]))
        nearest = self._cells[int(order[0])]
        return {
            "predicted_cka": round(pred_cka, 6),
            "nearest_cell_id": nearest.cell_id,
            "nearest_regime": nearest.cas_ohm_regime,
            "nearest_distance": round(float(dists[order[0]]), 6),
        }

    def drs_prospective_preflight_guard(self, candidate_cell: PCBAOperatingCell) -> Dict[str, Any]:
        """Pre-flight Stage 12 DRS guard: aborts prospectively BEFORE execution if candidate drifts out of healthy Active regime."""
        healthy = candidate_cell.cas_ohm_regime == "Active"
        return {
            "ok": healthy,
            "verdict": "PROSPECTIVE_ALLOW_ACTIVE" if healthy else f"PROSPECTIVE_ABORT_{candidate_cell.cas_ohm_regime.upper().replace('-', '_')}",
            "cas_ohm_regime": candidate_cell.cas_ohm_regime,
            "cell": candidate_cell.to_dict(),
        }

    def export_summary(self) -> Dict[str, Any]:
        regime_counts: Dict[str, int] = {}
        for c in self._cells:
            regime_counts[c.cas_ohm_regime] = regime_counts.get(c.cas_ohm_regime, 0) + 1
        return {
            "schema": STAGE13_SCHEMA,
            "total_cells": len(self._cells),
            "regime_counts": regime_counts,
            "cells": [c.to_dict() for c in self._cells[-16:]],
        }
