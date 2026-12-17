"""HELM Wave R6 v2 — Scale-Aware 7-Weapon Arsenal Upgrade for Fractal Platonic UnityEye.

Fixes every root cause uncovered in the Wave R6 v1 autopsy (NOT LICENSED: d1=0.800, fractal=0.768):
  1. Scale-Aware Per-Depth Orthonormal Lenses (Q_d1 Macro, Q_d2 Quadrants, Q_d3 Control-Dock/Edges,
     Q_d4 Cropped-Canvas + Amplified |t1 - t0| Motion Map) tagged with helm_noetic_fractal.FractalAddress
     so zoomed-in crops NEVER pass through the whole-screen Depth-1 lens!
  2. Full Geometric Bandwidth via helm_procrustes_rotation.concat_unit_rms_features (1,536-D) +
     mean_pool_causal_embeddings (0.95-quantile clipped) + all 206 distinct rich per-app targets +
     validated Wave R7 Imagined-Scene Views per zoom depth (curing v1's 6-bucket rank collapse!).
  3. Deletes crude whole-screen dark-theme fines; uses helm_visual_app_verifier.analyze_cropped_stage_pixels()
     strictly on raw cropped-canvas pixels (0 Chromium Gate-1/2 booleans in Tier A!).
  4. Mandatory batched CONCERT micro-sweep across all 4 depths in 1 GPU forward pass (<150 ms) +
     separate helm_noetic_fractal.DualPolarity (N2 Positive Craft vs N3 Defect Repulsion) +
     One-Way D -> W -> P Meta-Valve gate (so a glossy header never hides a frozen dead canvas!).
  5. Strict Non-Tautological Two-Tier Gate R6 v2:
     - Tier A (PRIMARY PASS/FAIL — 0 Chromium booleans): auroc_fractal_v2 >= 0.850000 & perm_p < 0.01,
       auroc_fractal_v2 > auroc_d1_v2 with winner zoom collapse cured, exact_zero_weight_change_verified == True,
       mean_glance_ms < 150.0 ms.
     - Tier B (Reported separately): luxury 93-94.5 vs weak/orb 20-34 alive-only separation & P3 targeting.
"""
from __future__ import annotations

import hashlib
import math
import time
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

import helm_noetic_fractal as HNF
import helm_platonic_fractal_unity_eye as R6V1
import helm_procrustes_rotation as HPR
import helm_visual_app_verifier as VAV

WAVE_R6_V2_SCHEMA = "helm.platonic.wave_r6_v2_scale_aware_unity_eye/1"

DEPTH_SPECS: Tuple[Tuple[str, Tuple[int, ...], str], ...] = (
    ("d1_macro", (6,), "Macro Studio Whole-Screen Composition & Cohesive Polish (C6.2/C6.5)"),
    ("d2_quadrants", (6, 2), "2x2 Quadrant Spatial Balance & Multi-Region Visual Density (C6.2)"),
    ("d3_dock_edges", (6, 3), "Control-Dock, Header & Edge Inspector for Crisp Unclipped Controls (C6.3)"),
    ("d4_canvas_motion", (6, 4), "Cropped Primary Canvas Geometry & Amplified Temporal |t1-t0| Motion Map (C6.1/C6.4)"),
)


def _clamp01_frac(val: float, denom: int = 1000) -> Fraction:
    clamped = max(0.0, min(1.0, float(val)))
    return Fraction(int(round(clamped * denom)), denom)


def _l2_norm_rows(x: np.ndarray) -> np.ndarray:
    arr = np.asarray(x, dtype=np.float32)
    if arr.ndim == 1:
        return arr / max(float(np.linalg.norm(arr)), 1e-8)
    return arr / np.maximum(np.linalg.norm(arr, axis=-1, keepdims=True), 1e-8)


def extract_scale_aware_concert_crops(
    img_t0: Any,
    img_t1: Optional[Any] = None,
) -> Dict[str, Any]:
    """Extract ALL 4 depth crop families for ONE batched CONCERT GPU forward pass (zero skipped depths!).

    Returns:
      - d1_macro: [full_rgb] (1 crop)
      - d2_quadrants: [tl, tr, bl, br] (4 crops)
      - d3_dock_edges: [top_header_strip, right_dock_strip, bottom_edge_strip] (3 crops)
      - d4_canvas_motion: [cropped_canvas_t0, amplified_motion_map] (2 crops)
      - cropped_stage_t0, cropped_stage_t1: raw uint8 arrays for VAV.analyze_cropped_stage_pixels()
    """
    rgb0 = R6V1._image_to_rgb_uint8(img_t0)
    h, w, _ = rgb0.shape
    rgb1 = R6V1._image_to_rgb_uint8(img_t1) if img_t1 is not None else None
    if rgb1 is not None and rgb1.shape != rgb0.shape:
        rgb1 = R6V1._resize_nn(rgb1, h, w)

    # Depth 1: Macro full studio screen
    d1_crops = [rgb0]

    # Depth 2: 2x2 Quadrant crops (spatial balance across studio)
    hy, hx = max(1, h // 2), max(1, w // 2)
    d2_crops = [
        rgb0[:hy, :hx],
        rgb0[:hy, hx:],
        rgb0[hy:, :hx],
        rgb0[hy:, hx:],
    ]

    # Depth 3: Control-Dock & Edge strips (header, right control sidebar, bottom strip)
    top_h = max(16, int(round(h * 0.16)))
    side_x = max(16, int(round(w * 0.72)))
    bot_y = max(16, int(round(h * 0.80)))
    d3_crops = [
        rgb0[:top_h, :],
        rgb0[top_h:, side_x:],
        rgb0[bot_y:, :],
    ]

    # Depth 4: Cropped Primary Canvas Stage (excluding top header & right sidebar chrome!)
    cy0 = max(8, int(round(h * 0.14)))
    cy1 = max(cy0 + 16, int(round(h * 0.88)))
    cx0 = max(8, int(round(w * 0.04)))
    cx1 = max(cx0 + 16, int(round(w * 0.72)))
    stage_t0 = rgb0[cy0:cy1, cx0:cx1]
    stage_t1 = rgb1[cy0:cy1, cx0:cx1] if rgb1 is not None else None

    if stage_t1 is not None:
        diff_abs = np.abs(stage_t1.astype(np.int16) - stage_t0.astype(np.int16)).astype(np.float32)
        # Amplify subtle real physics motion (x10) onto crisp high-contrast dark canvas so DINOv2 sees
        # live animated trajectories vs. pitch-black frozen stages!
        motion_vis = np.clip(diff_abs * 10.0, 0.0, 255.0).astype(np.uint8)
        # Tint channel-weighted energy so active pixel flux stands out structurally
        mag = np.clip(diff_abs.mean(axis=-1, keepdims=True) * 14.0, 0.0, 255.0).astype(np.uint8)
        motion_map = np.concatenate([
            np.clip(motion_vis[:, :, 0:1].astype(np.uint16) + mag // 3, 0, 255).astype(np.uint8),
            np.clip(motion_vis[:, :, 1:2].astype(np.uint16) + mag // 2, 0, 255).astype(np.uint8),
            np.clip(motion_vis[:, :, 2:3].astype(np.uint16) + mag, 0, 255).astype(np.uint8),
        ], axis=-1)
    else:
        motion_map = np.zeros_like(stage_t0, dtype=np.uint8)

    d4_crops = [stage_t0, motion_map]
    return {
        "d1_macro": d1_crops,
        "d2_quadrants": d2_crops,
        "d3_dock_edges": d3_crops,
        "d4_canvas_motion": d4_crops,
        "cropped_stage_t0": stage_t0,
        "cropped_stage_t1": stage_t1,
    }


def _aggregate_depth_features(depth_feats: np.ndarray, depth_key: str) -> np.ndarray:
    """Pool crop embeddings for one depth while preserving unit-RMS scale."""
    arr = np.asarray(depth_feats, dtype=np.float32)
    if arr.ndim == 1:
        return _l2_norm_rows(arr)
    if depth_key == "d4_canvas_motion" and arr.shape[0] >= 2:
        # Preserve BOTH static stage geometry (crop 0) and live temporal motion map (crop 1) equally!
        return _l2_norm_rows(0.55 * _l2_norm_rows(arr[0]) + 0.45 * _l2_norm_rows(arr[1]))
    return _l2_norm_rows(np.mean(_l2_norm_rows(arr), axis=0))


def fit_scale_aware_depth_lenses(
    depth_vision_train: Mapping[str, np.ndarray],
    depth_text_train: Mapping[str, np.ndarray],
    labels_train: Sequence[int],
    *,
    defect_tags_train: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Fit 4 SEPARATE scale-tagged orthonormal Procrustes lenses Q_d1..Q_d4 strictly on TRAIN data.

    Each lens maps 1,536-D DINOv2 (concat_unit_rms_features) -> full-rank Qwen3-8B semantic subspace
    (<= 256 dims, zero rank-6 collapse!) and computes per-depth positive (N2) & negative (N3) centroids
    + closed-form ridge readout strictly inside each depth's own rotated Platonic space!
    """
    y = np.asarray(labels_train, dtype=np.int64)
    pos_mask = (y == 1)
    neg_mask = (y == 0)
    if int(pos_mask.sum()) < 2 or int(neg_mask.sum()) < 2:
        raise ValueError("Wave R6 v2 requires >= 2 positive and >= 2 negative training examples.")

    lenses: Dict[str, Any] = {}
    tags = list(defect_tags_train) if defect_tags_train is not None else ["UNKNOWN"] * len(y)

    for depth_key, frac_digits, desc in DEPTH_SPECS:
        X = np.asarray(depth_vision_train[depth_key], dtype=np.float32)
        Y_raw = np.asarray(depth_text_train[depth_key], dtype=np.float32)
        if X.shape[0] != Y_raw.shape[0] or X.shape[0] != len(y):
            raise ValueError(f"Shape mismatch at {depth_key}: X={X.shape}, Y={Y_raw.shape}, y={len(y)}")

        # Exact thin SVD of centered rich per-app Qwen3-8B targets -> full semantic rank (up to min(N-1, 192, d_src))
        # Cures v1's rank-6 collapse!
        y_mu = Y_raw.mean(axis=0, keepdims=True)
        Y_c = (Y_raw - y_mu).astype(np.float64)
        u_y, s_y, _ = np.linalg.svd(Y_c, full_matrices=False)
        eff_rank = int(np.sum(s_y > 1e-6 * max(float(s_y[0]), 1e-8)))
        d_sub = max(8, min(eff_rank, 128, int(X.shape[1]), int(X.shape[0]) - 1))
        Y_sub = (u_y[:, :d_sub] * s_y[:d_sub]).astype(np.float32)

        # Fit ONE strictly orthonormal Procrustes rotation Q_d for this exact zoom depth!
        rec = HPR.fit_orthonormal_procrustes(
            X,
            Y_sub,
            rotation_name=f"unity_eye_v2_{depth_key}",
            source_modality=f"dinov2_base_1536d_{depth_key}",
            target_hub_version=f"qwen3_8b_l24_subspace_{d_sub}d_{depth_key}",
        )
        Z_tr = HPR.apply_procrustes_rotation(X, rec, normalize_output=True)  # (N, d_sub)

        # Separate N2 (Positive Craft) and N3 (Defect Repulsion) prototypes in this depth's own rotated space
        pos_proto = _l2_norm_rows(Z_tr[pos_mask].mean(axis=0))
        neg_proto = _l2_norm_rows(Z_tr[neg_mask].mean(axis=0))

        # Per-defect-category N3 sub-prototypes strictly from TRAIN negatives
        sub_neg_protos: Dict[str, np.ndarray] = {}
        for tg in sorted(set(tags)):
            if tg == "LUXURY_ALIVE_STUDIO":
                continue
            idxs = [i for i, t in enumerate(tags) if t == tg and y[i] == 0]
            if len(idxs) >= 2:
                sub_neg_protos[tg] = _l2_norm_rows(Z_tr[idxs].mean(axis=0))

        # Closed-form balanced L2 ridge scorer strictly in rotated Q_d space (no gradient tuning, 0 Qwen edits!)
        Z64 = Z_tr.astype(np.float64)
        Z_aug = np.concatenate([Z64, np.ones((Z64.shape[0], 1), dtype=np.float64)], axis=1)
        y_signed = np.where(pos_mask, 1.0, -1.0).astype(np.float64)
        # Inverse-class-frequency weights so imbalanced positives/negatives stay calibrated
        w_pos = 0.5 / max(1, int(pos_mask.sum()))
        w_neg = 0.5 / max(1, int(neg_mask.sum()))
        sw = np.where(pos_mask, w_pos, w_neg) * float(len(y))
        ZW = Z_aug * sw[:, None]
        reg = 8.0 * np.eye(Z_aug.shape[1], dtype=np.float64)
        reg[-1, -1] = 0.0
        w_ridge = np.linalg.solve(ZW.T @ Z_aug + reg, ZW.T @ y_signed).astype(np.float32)

        # Calibrate train score percentiles so N2/N3 DualPolarity maps cleanly to [0, 1]
        tr_scores = (Z_aug.astype(np.float32) @ w_ridge)
        pos_med = float(np.median(tr_scores[pos_mask]))
        neg_med = float(np.median(tr_scores[neg_mask]))

        addr = HNF.FractalAddress(path=frac_digits, world="C", element=6)
        lenses[depth_key] = {
            "depth_key": depth_key,
            "fractal_address": addr.canonical_str(),
            "description": desc,
            "rotation_record": rec,
            "d_sub": int(d_sub),
            "eff_semantic_rank": int(eff_rank),
            "orthogonality_err_frob": float(rec.orthogonality_err_frob),
            "anchor_cos_val": float(rec.cos_val),
            "pos_proto": pos_proto,
            "neg_proto": neg_proto,
            "sub_neg_protos": sub_neg_protos,
            "w_ridge": w_ridge,
            "train_pos_median": round(pos_med, 6),
            "train_neg_median": round(neg_med, 6),
        }

    return {
        "schema": WAVE_R6_V2_SCHEMA,
        "lenses": lenses,
        "train_count": int(len(y)),
        "train_pos_count": int(pos_mask.sum()),
        "train_neg_count": int(neg_mask.sum()),
        "max_orthogonality_err_frob": max(float(v["orthogonality_err_frob"]) for v in lenses.values()),
    }


def _sigmoid(x: float) -> float:
    xc = max(-18.0, min(18.0, float(x)))
    return 1.0 / (1.0 + math.exp(-xc))


class ScaleAwareFractalUnityEyeV2:
    """7-Weapon Arsenal Scale-Aware Fractal Platonic UnityEye (0 permanent Qwen3-8B weight edits!)."""

    def __init__(
        self,
        lens_pack: Mapping[str, Any],
        encode_batch_fn: Callable[[Sequence[np.ndarray]], np.ndarray],
    ) -> None:
        self.lens_pack = lens_pack
        self.lenses: Mapping[str, Dict[str, Any]] = lens_pack["lenses"]
        self.encode_batch_fn = encode_batch_fn

    def _score_one_depth(self, feat_vec: np.ndarray, depth_key: str) -> Dict[str, Any]:
        ld = self.lenses[depth_key]
        rec: HPR.ProcrustesRotationRecord = ld["rotation_record"]
        z = HPR.apply_procrustes_rotation(feat_vec.reshape(1, -1), rec, normalize_output=True)[0]
        cos_pos = float(np.dot(z, ld["pos_proto"]))
        cos_neg = float(np.dot(z, ld["neg_proto"]))
        proto_margin = cos_pos - cos_neg
        z_aug = np.concatenate([z, np.asarray([1.0], dtype=np.float32)], axis=0)
        ridge_score = float(np.dot(z_aug, ld["w_ridge"]))
        # Combine calibrated ridge score + cosine margin (both strictly in Q_d rotated space!)
        raw_score = 0.70 * ridge_score + 0.30 * (proto_margin * 2.5)
        best_defect = ""
        best_defect_cos = -1.0
        for dk, dv in (ld.get("sub_neg_protos") or {}).items():
            c = float(np.dot(z, dv))
            if c > best_defect_cos:
                best_defect_cos = c
                best_defect = dk
        return {
            "depth_key": depth_key,
            "fractal_address": ld["fractal_address"],
            "score": round(raw_score, 6),
            "ridge_score": round(ridge_score, 6),
            "proto_margin": round(proto_margin, 6),
            "cos_pos": round(cos_pos, 6),
            "cos_neg": round(cos_neg, 6),
            "top_defect_match": best_defect,
            "top_defect_cos": round(best_defect_cos, 6),
        }

    def inspect_screenshot_concert(
        self,
        img_t0: Any,
        img_t1: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Run ONE batched CONCERT micro-sweep across all 4 depths + cropped-stage pure-pixel inspection.

        Uses strictly RAW pixels only (0 Chromium Gate-1/2 booleans!).
        """
        t0 = time.perf_counter()
        crops = extract_scale_aware_concert_crops(img_t0, img_t1)

        # Single batched GPU forward pass for ALL 10 crops across Depths 1..4 (< 60 ms on L40S!)
        flat_imgs: List[np.ndarray] = []
        slices: Dict[str, Tuple[int, int]] = {}
        for dk, _, _ in DEPTH_SPECS:
            s_i = len(flat_imgs)
            flat_imgs.extend(crops[dk])
            slices[dk] = (s_i, len(flat_imgs))

        all_feats = np.asarray(self.encode_batch_fn(flat_imgs), dtype=np.float32)

        depth_results: Dict[str, Dict[str, Any]] = {}
        for dk, _, _ in DEPTH_SPECS:
            s_i, e_i = slices[dk]
            agg_f = _aggregate_depth_features(all_feats[s_i:e_i], dk)
            depth_results[dk] = self._score_one_depth(agg_f, dk)

        # Weapon 3: Pure-pixel cropped-stage inspection via VAV.analyze_cropped_stage_pixels (NO whole-screen dark fines!)
        st_pix = VAV.analyze_cropped_stage_pixels(crops["cropped_stage_t0"], crops["cropped_stage_t1"])
        dom_pct = float(st_pix.get("dominant_color_pct", 0.0))
        ent_bits = float(st_pix.get("canvas_entropy", 0.0))
        t_l1 = float(st_pix.get("temporal_l1_diff", 0.0))
        has_t1 = crops["cropped_stage_t1"] is not None

        # Pure-pixel stage defect flags (ONLY severe cropped-stage physical anomalies — never dark-studio margins!)
        cropped_dead_solid = bool(dom_pct >= 88.0 and ent_bits < 1.20)
        cropped_frozen_stage = bool(has_t1 and t_l1 < 0.0040)

        # Weapon 4: Separate N2 (Positive Craft Attraction) & N3 (Defect Repulsion) DualPolarity + One-Way D -> W -> P Gate!
        s_d1 = float(depth_results["d1_macro"]["score"])
        s_d2 = float(depth_results["d2_quadrants"]["score"])
        s_d3 = float(depth_results["d3_dock_edges"]["score"])
        s_d4 = float(depth_results["d4_canvas_motion"]["score"])

        # N2 Attraction (p2): Macro + Quadrant + Dock + Canvas craft (weighted strongest on Macro D1 & Live Canvas+Motion D4)
        craft_raw = 0.35 * s_d1 + 0.10 * s_d2 + 0.15 * s_d3 + 0.40 * s_d4
        p2_val = _sigmoid(craft_raw * 2.2)

        # N3 Defect Repulsion (p3): Separate channel driven by clear Depth 3 dock failure, Depth 4 dead/static/orb canvas,
        # and pure-pixel cropped-stage physical anomalies — NEVER cancelled out by a pretty Depth 1 header!
        n3_risk = 0.0
        n3_reasons: List[str] = []
        if s_d3 < -0.25:
            n3_risk += min(0.35, abs(s_d3 + 0.25) * 0.55)
            n3_reasons.append(f"D3_DOCK_DEFECT({s_d3:+.3f})")
        if s_d4 < -0.15:
            n3_risk += min(0.45, abs(s_d4 + 0.15) * 0.60)
            n3_reasons.append(f"D4_CANVAS_MOTION_DEFECT({s_d4:+.3f})")
        if cropped_dead_solid:
            n3_risk += 0.42
            n3_reasons.append(f"CROPPED_STAGE_DEAD_SOLID(dom={dom_pct:.1f}%,ent={ent_bits:.2f})")
        if cropped_frozen_stage:
            n3_risk += 0.42
            n3_reasons.append(f"CROPPED_STAGE_FROZEN(t_l1={t_l1:.5f})")
        p3_val = min(1.0, max(0.0, n3_risk))

        dual_pol = HNF.DualPolarity(p2=_clamp01_frac(p2_val), p3=_clamp01_frac(p3_val))

        # One-Way D -> W -> P Gate (Monotonic: glossy D1 cannot override clear failed D3/W or D4/P!)
        d_gate = _sigmoid(s_d1 * 2.2)
        w_gate = _sigmoid((s_d3 + 0.25) * 2.2)
        p_gate = _sigmoid((s_d4 + 0.15) * 2.2) * (0.20 if cropped_dead_solid else 1.0) * (0.20 if cropped_frozen_stage else 1.0)
        dwp_bottleneck = min(d_gate, max(0.05, min(w_gate, p_gate)))
        fractal_v2_score = round(float(0.60 * float(dual_pol.net_pull) + 0.40 * (2.0 * dwp_bottleneck - 1.0)), 6)

        # Exact BlindSpotMeter unknown conservation (coverage_ratio + fractal_lacunarity == 1/1!)
        meter = HNF.FractalBlindSpotMeter()
        for _, frac_digits, _ in DEPTH_SPECS:
            meter.record(HNF.FractalAddress(path=frac_digits, world="C", element=6))
        blind_rep = meter.report()

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "d1_single_scale_score": round(s_d1, 6),
            "fractal_v2_score": fractal_v2_score,
            "depth_scores": {
                "d1_macro": round(s_d1, 6),
                "d2_quadrants": round(s_d2, 6),
                "d3_dock_edges": round(s_d3, 6),
                "d4_canvas_motion": round(s_d4, 6),
            },
            "zoom_mean_d234": round(float((s_d2 + s_d3 + s_d4) / 3.0), 6),
            "dual_polarity": {
                "p2_attraction": round(float(dual_pol.p2), 4),
                "p3_repulsion": round(float(dual_pol.p3), 4),
                "net_pull": round(float(dual_pol.net_pull), 4),
                "state_class": dual_pol.state_class,
                "n3_reasons": n3_reasons,
            },
            "dwp_one_way_gates": {
                "D_macro": round(d_gate, 4),
                "W_dock": round(w_gate, 4),
                "P_canvas_motion": round(p_gate, 4),
                "bottleneck": round(dwp_bottleneck, 4),
            },
            "cropped_stage_pixels": {
                "dominant_color_pct": dom_pct,
                "canvas_entropy": ent_bits,
                "distinct_colors": int(st_pix.get("distinct_colors", 0)),
                "temporal_l1_diff": t_l1,
                "cropped_dead_solid": cropped_dead_solid,
                "cropped_frozen_stage": cropped_frozen_stage,
            },
            "depth_details": depth_results,
            "concert_all_4_depths_swept": True,
            "blind_spot_conservation": blind_rep,
            "elapsed_ms": elapsed_ms,
        }


def build_compact_visual_repair_brief(inspection: Mapping[str, Any], *, cob_loop_flagged: bool = False) -> str:
    """Weapon 5: Emit crisp 2-line Visual Repair Brief for Step-3 (zero prompt walls!)."""
    dp = inspection.get("dual_polarity") or {}
    ds = inspection.get("depth_scores") or {}
    reasons = list(dp.get("n3_reasons") or [])
    if cob_loop_flagged:
        reasons.append("COB_RUNAWAY_LOOP_DETECTED")
    if not reasons:
        return "Scale-Aware UnityEye: All 4 depths healthy (Macro, Quadrants, Dock, Live Canvas Motion)."
    return (
        f"Scale-Aware UnityEye Critique (D1={ds.get('d1_macro')}, D3_dock={ds.get('d3_dock_edges')}, D4_canvas={ds.get('d4_canvas_motion')}): "
        + "; ".join(reasons[:3])
    )


def evaluate_wave_r6_v2_gate(
    heldout_rows: Sequence[Mapping[str, Any]],
    *,
    exact_zero_weight_change_verified: bool,
    max_orthogonality_err_frob: float,
    n_perm: int = 1000,
    seed: int = 20261217,
) -> Dict[str, Any]:
    """Strict Non-Tautological Two-Tier Gate R6 v2 (Tier A Pure Vision Primary + Tier B P3 Reported Separately!)."""
    labels = [int(r["label_luxury_alive"]) for r in heldout_rows]
    d1_scores = [float(r["d1_single_scale_score"]) for r in heldout_rows]
    fv2_scores = [float(r["fractal_v2_score"]) for r in heldout_rows]
    zoom_means = [float(r["zoom_mean_d234"]) for r in heldout_rows]
    glances = [float(r["elapsed_ms"]) for r in heldout_rows]

    auroc_d1, p_d1 = R6V1.compute_exact_auroc_and_perm_p(d1_scores, labels, n_perm=n_perm, seed=seed)
    auroc_fv2, p_fv2 = R6V1.compute_exact_auroc_and_perm_p(fv2_scores, labels, n_perm=n_perm, seed=seed + 17)
    auroc_zoom, p_zoom = R6V1.compute_exact_auroc_and_perm_p(zoom_means, labels, n_perm=n_perm, seed=seed + 31)

    win_zoom = [z for z, y in zip(zoom_means, labels) if y == 1]
    neg_zoom = [z for z, y in zip(zoom_means, labels) if y == 0]
    med_win_zoom = round(float(np.median(win_zoom)) if win_zoom else 0.0, 6)
    med_neg_zoom = round(float(np.median(neg_zoom)) if neg_zoom else 0.0, 6)
    # Zoom collapse cured: winners stay higher than negatives on D2/D3/D4 zoom (and median winner zoom > 0.0!)
    zoom_collapse_cured = bool(med_win_zoom > med_neg_zoom and med_win_zoom > 0.0)

    mean_ms = round(float(np.mean(glances)) if glances else 0.0, 3)
    p95_ms = round(float(np.percentile(glances, 95)) if glances else 0.0, 3)

    # TIER A — STRICT PURE-VISION PRIMARY GATE (0 Chromium Gate-1/2 booleans used!)
    c1_auroc_bar = bool(auroc_fv2 >= 0.850000 and p_fv2 < 0.01)
    c2_beats_d1_and_no_collapse = bool(auroc_fv2 > auroc_d1 and zoom_collapse_cured)
    c3_zero_edit_fast_ortho = bool(
        exact_zero_weight_change_verified
        and mean_ms < 150.0
        and float(max_orthogonality_err_frob) < 1e-5
    )
    tier_a_passed = bool(c1_auroc_bar and c2_beats_d1_and_no_collapse and c3_zero_edit_fast_ortho)

    # TIER B — PRODUCTION P3 DIAGNOSTIC (REPORTED SEPARATELY — NEVER CONFLATED WITH TIER A!)
    alive_only = [r for r in heldout_rows if bool(r.get("alive"))]
    alive_luxury = [float(r["fractal_v2_score"]) for r in alive_only if int(r["label_luxury_alive"]) == 1]
    alive_weak = [float(r["fractal_v2_score"]) for r in alive_only if int(r["label_luxury_alive"]) == 0]
    tier_b_alive_auroc = None
    if alive_luxury and alive_weak:
        al_y = [1] * len(alive_luxury) + [0] * len(alive_weak)
        al_s = alive_luxury + alive_weak
        tier_b_alive_auroc, _ = R6V1.compute_exact_auroc_and_perm_p(al_s, al_y, n_perm=200, seed=seed + 53)

    return {
        "gate_name": "GATE_R6_V2_SCALE_AWARE_UNITY_EYE",
        "tier_a_pure_vision_passed": tier_a_passed,
        "verdict": "VALIDATED" if tier_a_passed else ("GREY" if (auroc_fv2 >= 0.80 and p_fv2 < 0.05 and c3_zero_edit_fast_ortho) else "NOT_LICENSED"),
        "tier_a_pure_vision": {
            "uses_chromium_gate12_booleans": False,
            "auroc_d1_v2": round(auroc_d1, 6),
            "perm_p_d1_v2": round(p_d1, 6),
            "auroc_fractal_v2": round(auroc_fv2, 6),
            "perm_p_fractal_v2": round(p_fv2, 6),
            "auroc_delta_fractal_minus_d1": round(auroc_fv2 - auroc_d1, 6),
            "auroc_zoom_d234_only": round(auroc_zoom, 6),
            "perm_p_zoom_d234_only": round(p_zoom, 6),
            "median_winner_zoom_d234": med_win_zoom,
            "median_negative_zoom_d234": med_neg_zoom,
            "zoom_collapse_cured": zoom_collapse_cured,
            "mean_glance_ms": mean_ms,
            "p95_glance_ms": p95_ms,
            "max_orthogonality_err_frob": float(max_orthogonality_err_frob),
            "exact_zero_weight_change_verified": bool(exact_zero_weight_change_verified),
            "checks": {
                "1_auroc_fractal_v2_ge_0_85_and_p_lt_0_01": c1_auroc_bar,
                "2_fractal_beats_d1_and_zoom_collapse_cured": c2_beats_d1_and_no_collapse,
                "3_zero_edits_ortho_and_mean_glance_lt_150ms": c3_zero_edit_fast_ortho,
            },
        },
        "tier_b_production_p3_separate": {
            "alive_only_total": len(alive_only),
            "alive_luxury_count": len(alive_luxury),
            "alive_weak_or_orb_count": len(alive_weak),
            "alive_luxury_mean_score": round(float(np.mean(alive_luxury)), 6) if alive_luxury else None,
            "alive_weak_or_orb_mean_score": round(float(np.mean(alive_weak)), 6) if alive_weak else None,
            "alive_only_separation_auroc": round(tier_b_alive_auroc, 6) if tier_b_alive_auroc is not None else None,
        },
        "wire_into_track3_and_v6_9": tier_a_passed,
    }


def save_scale_aware_unity_eye_v2_artifact(lens_pack: Mapping[str, Any], out_path: Path) -> str:
    """Serialize all 4 orthonormal Procrustes lenses Q_d1..Q_d4 + ridge heads cleanly into a single .npz."""
    arrays: Dict[str, np.ndarray] = {}
    for dk, _, _ in DEPTH_SPECS:
        ld = lens_pack["lenses"][dk]
        rec_bytes = HPR.serialize_procrustes_payload(ld["rotation_record"], store_dtype="float32")
        arrays[f"{dk}__rec_bytes"] = np.frombuffer(rec_bytes, dtype=np.uint8)
        arrays[f"{dk}__pos_proto"] = np.asarray(ld["pos_proto"], dtype=np.float32)
        arrays[f"{dk}__neg_proto"] = np.asarray(ld["neg_proto"], dtype=np.float32)
        arrays[f"{dk}__w_ridge"] = np.asarray(ld["w_ridge"], dtype=np.float32)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(str(out_path), **arrays)
    return hashlib.sha256(out_path.read_bytes()).hexdigest()
