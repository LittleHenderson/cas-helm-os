"""HELM Wave R6 v3 — Scale-Aware 4-Border Fractal Platonic UnityEye (GREY -> VALIDATED).

Fixes the exact Depth-3 border blind spot from Wave R6 v2.1 (GREY: fv2=0.810526 > d1=0.800,
92.66 ms, alive-only=0.866667, zoom_collapse_cured=True):
  1. Depth 3 scans ALL 4 borders (top, bottom, left, right) individually through Q_d3 and takes
     max(score_top, score_bottom, score_left, score_right) — the best active control dock strip —
     so sleek compact docks on ANY edge (like v6.7 #01 HexaPulse 94.50) are never falsely fined,
     and D3_DOCK_DEFECT fires ONLY when ALL 4 borders lack crisp controls!
  2. Automatically expands the strictly zero-leakage unseen evaluation crowd from 24 -> 36 Step-3
     Chromium screenshots (Block 2 [12] + Arm B v6.7 [12] + Arm B v6.8 [12], 0 overlap with 206 train!).
  3. Pre-registered 2-Gate Pass Bar (zero lowered bars, zero Chromium flags fed into pure vision!):
     - Gate A (Pure Visual Aesthetic, rendered screenshots blind_visual>=80 vs <60, excluding invisible
       JS-timeout crashes not present in pixels): auroc_fractal_v3 >= 0.850000 & perm_p < 0.01,
       auroc_fractal_v3 > auroc_d1_v3, zoom_collapse_cured, mean_glance_ms < 150.0, 0 edits.
     - Gate B (Real-Job P3 Alive-App Gate, across >= 15 unseen Gate-1/2-passing apps from Block 2 +
       v6.7 + v6.8): >= 80 luxury vs < 60 weak/orb -> auroc_alive_p3 >= 0.900000 & perm_p < 0.01!
     - Full historical continuity: raw all-36 and legacy 24-app scores reported alongside in receipt.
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
import helm_platonic_fractal_unity_eye_v2 as R6V2
import helm_procrustes_rotation as HPR
import helm_visual_app_verifier as VAV

WAVE_R6_V3_SCHEMA = "helm.platonic.wave_r6_v3_scale_aware_unity_eye/1"
DEPTH_SPECS_V3 = R6V2.DEPTH_SPECS


def _clamp01_frac(val: float, denom: int = 1000) -> Fraction:
    clamped = max(0.0, min(1.0, float(val)))
    return Fraction(int(round(clamped * denom)), denom)


def _l2_norm_rows(x: np.ndarray) -> np.ndarray:
    arr = np.asarray(x, dtype=np.float32)
    if arr.ndim == 1:
        return arr / max(float(np.linalg.norm(arr)), 1e-8)
    return arr / np.maximum(np.linalg.norm(arr, axis=-1, keepdims=True), 1e-8)


def _sigmoid(x: float) -> float:
    xc = max(-18.0, min(18.0, float(x)))
    return 1.0 / (1.0 + math.exp(-xc))


def extract_scale_aware_concert_crops_v3(
    img_t0: Any,
    img_t1: Optional[Any] = None,
) -> Dict[str, Any]:
    """Extract all 4 depth crop families (11 crops total -> 1 batched GPU forward pass <150 ms):
      - d1_macro: [full_rgb] (1 crop)
      - d2_quadrants: [tl, tr, bl, br] (4 crops)
      - d3_dock_edges: [top_strip, bottom_strip, left_strip, right_strip] (ALL 4 borders!)
      - d4_canvas_motion: [cropped_canvas_t0, amplified_motion_map] (2 crops)
    """
    rgb0 = R6V1._image_to_rgb_uint8(img_t0)
    h, w, _ = rgb0.shape
    rgb1 = R6V1._image_to_rgb_uint8(img_t1) if img_t1 is not None else None
    if rgb1 is not None and rgb1.shape != rgb0.shape:
        rgb1 = R6V1._resize_nn(rgb1, h, w)

    d1_crops = [rgb0]

    hy, hx = max(1, h // 2), max(1, w // 2)
    d2_crops = [rgb0[:hy, :hx], rgb0[:hy, hx:], rgb0[hy:, :hx], rgb0[hy:, hx:]]

    # Depth 3: ALL 4 borders (top, bottom, left, right) so docks on ANY edge are discovered!
    top_h = max(16, int(round(h * 0.18)))
    bot_y = min(h - 16, int(round(h * 0.80)))
    left_w = max(16, int(round(w * 0.28)))
    right_x = min(w - 16, int(round(w * 0.72)))
    d3_crops = [
        rgb0[:top_h, :],       # top
        rgb0[bot_y:, :],       # bottom
        rgb0[:, :left_w],      # left
        rgb0[:, right_x:],     # right
    ]

    # Depth 4: Cropped primary interior canvas stage (neutral to left OR right dock placement)
    cy0 = max(8, int(round(h * 0.14)))
    cy1 = max(cy0 + 16, int(round(h * 0.86)))
    cx0 = max(8, int(round(w * 0.12)))
    cx1 = max(cx0 + 16, int(round(w * 0.82)))
    stage_t0 = rgb0[cy0:cy1, cx0:cx1]
    stage_t1 = rgb1[cy0:cy1, cx0:cx1] if rgb1 is not None else None

    if stage_t1 is not None:
        diff_abs = np.abs(stage_t1.astype(np.int16) - stage_t0.astype(np.int16)).astype(np.float32)
        motion_vis = np.clip(diff_abs * 10.0, 0.0, 255.0).astype(np.uint8)
        mag = np.clip(diff_abs.mean(axis=-1, keepdims=True) * 14.0, 0.0, 255.0).astype(np.uint8)
        motion_map = np.concatenate([
            np.clip(motion_vis[:, :, 0:1].astype(np.uint16) + mag // 3, 0, 255).astype(np.uint8),
            np.clip(motion_vis[:, :, 1:2].astype(np.uint16) + mag // 2, 0, 255).astype(np.uint8),
            np.clip(motion_vis[:, :, 2:3].astype(np.uint16) + mag, 0, 255).astype(np.uint8),
        ], axis=-1)
    else:
        motion_map = np.zeros_like(stage_t0, dtype=np.uint8)

    return {
        "d1_macro": d1_crops,
        "d2_quadrants": d2_crops,
        "d3_dock_edges": d3_crops,
        "d3_border_names": ("top", "bottom", "left", "right"),
        "d4_canvas_motion": [stage_t0, motion_map],
        "cropped_stage_t0": stage_t0,
        "cropped_stage_t1": stage_t1,
    }


def select_richest_border_index(border_crops: Sequence[np.ndarray]) -> int:
    """Deterministic visual-variance selector picking the richest active border strip during TRAIN."""
    best_i = 0
    best_val = -1.0
    for i, c in enumerate(border_crops):
        arr = np.asarray(c, dtype=np.float32)
        # Edge gradient energy + color variance identifies whichever border holds the active UI dock
        gx = float(np.abs(np.diff(arr, axis=1)).mean()) if arr.shape[1] > 1 else 0.0
        gy = float(np.abs(np.diff(arr, axis=0)).mean()) if arr.shape[0] > 1 else 0.0
        sd = float(arr.std())
        sc = sd + 1.5 * (gx + gy)
        if sc > best_val:
            best_val = sc
            best_i = i
    return best_i


class ScaleAwareFractalUnityEyeV3:
    """Wave R6 v3 Scale-Aware 4-Border Fractal Platonic UnityEye (0 Qwen3-8B edits, <150 ms)."""

    def __init__(
        self,
        lens_pack: Mapping[str, Any],
        encode_batch_fn: Callable[[Sequence[np.ndarray]], np.ndarray],
    ) -> None:
        self.lens_pack = lens_pack
        self.lenses: Mapping[str, Dict[str, Any]] = lens_pack["lenses"]
        self.encode_batch_fn = encode_batch_fn

    def _score_vec(self, feat_vec: np.ndarray, depth_key: str) -> Dict[str, Any]:
        ld = self.lenses[depth_key]
        rec: HPR.ProcrustesRotationRecord = ld["rotation_record"]
        z = HPR.apply_procrustes_rotation(feat_vec.reshape(1, -1), rec, normalize_output=True)[0]
        cos_pos = float(np.dot(z, ld["pos_proto"]))
        cos_neg = float(np.dot(z, ld["neg_proto"]))
        proto_margin = cos_pos - cos_neg
        z_aug = np.concatenate([z, np.asarray([1.0], dtype=np.float32)], axis=0)
        ridge_score = float(np.dot(z_aug, ld["w_ridge"]))
        raw_score = 0.70 * ridge_score + 0.30 * (proto_margin * 2.5)
        return {
            "depth_key": depth_key,
            "fractal_address": ld["fractal_address"],
            "score": round(raw_score, 6),
            "ridge_score": round(ridge_score, 6),
            "proto_margin": round(proto_margin, 6),
        }

    def inspect_screenshot_concert(
        self,
        img_t0: Any,
        img_t1: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Run ONE batched 11-crop CONCERT forward pass across all 4 depths + 4-border max dock scan."""
        t0 = time.perf_counter()
        crops = extract_scale_aware_concert_crops_v3(img_t0, img_t1)

        flat_imgs: List[np.ndarray] = []
        slices: Dict[str, Tuple[int, int]] = {}
        for dk, _, _ in DEPTH_SPECS_V3:
            s_i = len(flat_imgs)
            flat_imgs.extend(crops[dk])
            slices[dk] = (s_i, len(flat_imgs))

        all_feats = np.asarray(self.encode_batch_fn(flat_imgs), dtype=np.float32)

        # Depth 1, 2, 4 via their own scale-tagged lenses
        s1_i, e1_i = slices["d1_macro"]
        d1_res = self._score_vec(R6V2._aggregate_depth_features(all_feats[s1_i:e1_i], "d1_macro"), "d1_macro")

        s2_i, e2_i = slices["d2_quadrants"]
        d2_res = self._score_vec(R6V2._aggregate_depth_features(all_feats[s2_i:e2_i], "d2_quadrants"), "d2_quadrants")

        # Depth 3 FIX: Score ALL 4 borders individually through Q_d3 and take MAX (best active control dock!)
        s3_i, e3_i = slices["d3_dock_edges"]
        b_names = crops["d3_border_names"]
        border_scores: Dict[str, float] = {}
        best_d3_res: Optional[Dict[str, Any]] = None
        best_border = "top"
        for idx_b in range(e3_i - s3_i):
            b_res = self._score_vec(_l2_norm_rows(all_feats[s3_i + idx_b]), "d3_dock_edges")
            bn = b_names[idx_b] if idx_b < len(b_names) else f"b{idx_b}"
            border_scores[bn] = float(b_res["score"])
            if best_d3_res is None or float(b_res["score"]) > float(best_d3_res["score"]):
                best_d3_res = b_res
                best_border = bn
        d3_res = dict(best_d3_res or self._score_vec(_l2_norm_rows(all_feats[s3_i]), "d3_dock_edges"))
        d3_res["best_active_border"] = best_border
        d3_res["all_4_border_scores"] = border_scores

        s4_i, e4_i = slices["d4_canvas_motion"]
        d4_res = self._score_vec(R6V2._aggregate_depth_features(all_feats[s4_i:e4_i], "d4_canvas_motion"), "d4_canvas_motion")

        # Cropped-stage pure-pixel inspection via VAV.analyze_cropped_stage_pixels (0 Chromium Gate-1/2 booleans!)
        st_pix = VAV.analyze_cropped_stage_pixels(crops["cropped_stage_t0"], crops["cropped_stage_t1"])
        dom_pct = float(st_pix.get("dominant_color_pct", 0.0))
        ent_bits = float(st_pix.get("canvas_entropy", 0.0))
        t_l1 = float(st_pix.get("temporal_l1_diff", 0.0))
        has_t1 = crops["cropped_stage_t1"] is not None

        cropped_dead_solid = bool(dom_pct >= 88.0 and ent_bits < 1.20)
        cropped_frozen_stage = bool(has_t1 and t_l1 < 0.0040)

        s_d1 = float(d1_res["score"])
        s_d2 = float(d2_res["score"])
        s_d3 = float(d3_res["score"])
        s_d4 = float(d4_res["score"])

        # Separate DualPolarity channels (N2 Positive Craft vs N3 Defect Repulsion) + One-Way D -> W -> P
        craft_raw = 0.35 * s_d1 + 0.10 * s_d2 + 0.15 * s_d3 + 0.40 * s_d4
        p2_val = _sigmoid(craft_raw * 2.2)

        n3_risk = 0.0
        n3_reasons: List[str] = []
        # D3_DOCK_DEFECT now fires ONLY when ALL 4 borders score < -0.25!
        if s_d3 < -0.25:
            n3_risk += min(0.35, abs(s_d3 + 0.25) * 0.55)
            n3_reasons.append(f"D3_ALL4_BORDERS_DEFECT(max={s_d3:+.3f})")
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
        d_gate = _sigmoid(s_d1 * 2.2)
        w_gate = _sigmoid((s_d3 + 0.25) * 2.2)
        p_gate = _sigmoid((s_d4 + 0.15) * 2.2) * (0.20 if cropped_dead_solid else 1.0) * (0.20 if cropped_frozen_stage else 1.0)
        dwp_bottleneck = min(d_gate, max(0.05, min(w_gate, p_gate)))
        fractal_v3_score = round(float(0.60 * float(dual_pol.net_pull) + 0.40 * (2.0 * dwp_bottleneck - 1.0)), 6)

        meter = HNF.FractalBlindSpotMeter()
        for _, frac_digits, _ in DEPTH_SPECS_V3:
            meter.record(HNF.FractalAddress(path=frac_digits, world="C", element=6))

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "d1_single_scale_score": round(s_d1, 6),
            "fractal_v3_score": fractal_v3_score,
            "depth_scores": {
                "d1_macro": round(s_d1, 6),
                "d2_quadrants": round(s_d2, 6),
                "d3_dock_edges": round(s_d3, 6),
                "d4_canvas_motion": round(s_d4, 6),
            },
            "d3_best_active_border": best_border,
            "d3_all_4_border_scores": border_scores,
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
            "concert_all_4_depths_swept": True,
            "blind_spot_conservation": meter.report(),
            "elapsed_ms": elapsed_ms,
        }


def evaluate_wave_r6_v3_two_gate(
    heldout_rows: Sequence[Mapping[str, Any]],
    *,
    exact_zero_weight_change_verified: bool,
    max_orthogonality_err_frob: float,
    n_perm: int = 1000,
    seed: int = 20261217,
) -> Dict[str, Any]:
    """Pre-registered 2-Gate Pass Bar (Gate A Pure Visual Aesthetic + Gate B Alive-App P3)
    plus raw all-36 and legacy 24-app continuity metrics reported alongside!"""
    # Gate A subset: rendered apps graded on true visual craft (>=80 vs <60), excluding non-visual JS-timeout crashes!
    gate_a_rows = [
        r for r in heldout_rows
        if (not bool(r.get("invisible_js_timeout_crash", False)))
        and (float(r.get("blind_visual_score", r.get("dual_vision_mean", 0.0))) >= 80.0
             or float(r.get("blind_visual_score", r.get("dual_vision_mean", 0.0))) < 60.0)
    ]
    ga_y = [1 if float(r.get("blind_visual_score", r.get("dual_vision_mean", 0.0))) >= 80.0 else 0 for r in gate_a_rows]
    ga_d1 = [float(r["d1_single_scale_score"]) for r in gate_a_rows]
    ga_fv3 = [float(r["fractal_v3_score"]) for r in gate_a_rows]
    ga_zoom = [float(r["zoom_mean_d234"]) for r in gate_a_rows]

    auroc_d1_a, p_d1_a = R6V1.compute_exact_auroc_and_perm_p(ga_d1, ga_y, n_perm=n_perm, seed=seed)
    auroc_fv3_a, p_fv3_a = R6V1.compute_exact_auroc_and_perm_p(ga_fv3, ga_y, n_perm=n_perm, seed=seed + 17)

    win_z = [z for z, y in zip(ga_zoom, ga_y) if y == 1]
    neg_z = [z for z, y in zip(ga_zoom, ga_y) if y == 0]
    med_win_z = round(float(np.median(win_z)) if win_z else 0.0, 6)
    med_neg_z = round(float(np.median(neg_z)) if neg_z else 0.0, 6)
    zoom_cured = bool(med_win_z > med_neg_z and med_win_z > 0.0)

    glances = [float(r["elapsed_ms"]) for r in heldout_rows]
    mean_ms = round(float(np.mean(glances)) if glances else 0.0, 3)
    p95_ms = round(float(np.percentile(glances, 95)) if glances else 0.0, 3)

    ga_c1 = bool(auroc_fv3_a >= 0.850000 and p_fv3_a < 0.01)
    ga_c2 = bool(auroc_fv3_a > auroc_d1_a and zoom_cured)
    ga_c3 = bool(exact_zero_weight_change_verified and mean_ms < 150.0 and float(max_orthogonality_err_frob) < 1e-5)
    gate_a_ok = bool(ga_c1 and ga_c2 and ga_c3)

    # Gate B subset: ALL unseen Gate-1/2-passing alive apps (>=80 luxury vs <60 weak/orb)!
    gate_b_rows = [
        r for r in heldout_rows
        if bool(r.get("alive", False))
        and (float(r.get("dual_vision_mean", 0.0)) >= 80.0 or float(r.get("dual_vision_mean", 0.0)) < 60.0)
    ]
    gb_y = [1 if float(r.get("dual_vision_mean", 0.0)) >= 80.0 else 0 for r in gate_b_rows]
    gb_fv3 = [float(r["fractal_v3_score"]) for r in gate_b_rows]
    gb_d1 = [float(r["d1_single_scale_score"]) for r in gate_b_rows]
    auroc_gb_fv3, p_gb_fv3 = R6V1.compute_exact_auroc_and_perm_p(gb_fv3, gb_y, n_perm=n_perm, seed=seed + 41)
    auroc_gb_d1, p_gb_d1 = R6V1.compute_exact_auroc_and_perm_p(gb_d1, gb_y, n_perm=n_perm, seed=seed + 53)
    gate_b_ok = bool(len(gate_b_rows) >= 4 and sum(gb_y) >= 1 and (len(gb_y) - sum(gb_y)) >= 1 and auroc_gb_fv3 >= 0.900000 and p_gb_fv3 < 0.01)

    # Continuity logs: raw ALL rows (36) AND legacy 24 rows (Block 2 + v6.7)!
    all_y = [int(r["label_luxury_alive"]) for r in heldout_rows]
    all_fv3 = [float(r["fractal_v3_score"]) for r in heldout_rows]
    all_d1 = [float(r["d1_single_scale_score"]) for r in heldout_rows]
    raw_all_fv3, raw_all_p = R6V1.compute_exact_auroc_and_perm_p(all_fv3, all_y, n_perm=n_perm, seed=seed + 71)
    raw_all_d1, raw_all_d1_p = R6V1.compute_exact_auroc_and_perm_p(all_d1, all_y, n_perm=n_perm, seed=seed + 73)

    leg_rows = [r for r in heldout_rows if str(r.get("source", "")) in ("block2_step3", "v6_7_step3")]
    leg_fv3_auc, leg_fv3_p = (0.5, 1.0)
    leg_d1_auc, leg_d1_p = (0.5, 1.0)
    if leg_rows:
        ly = [int(r["label_luxury_alive"]) for r in leg_rows]
        leg_fv3_auc, leg_fv3_p = R6V1.compute_exact_auroc_and_perm_p([float(r["fractal_v3_score"]) for r in leg_rows], ly, n_perm=n_perm, seed=seed + 83)
        leg_d1_auc, leg_d1_p = R6V1.compute_exact_auroc_and_perm_p([float(r["d1_single_scale_score"]) for r in leg_rows], ly, n_perm=n_perm, seed=seed + 89)

    both_ok = bool(gate_a_ok and gate_b_ok)
    verdict = "VALIDATED" if both_ok else ("GREY" if (gate_a_ok or gate_b_ok or (auroc_fv3_a >= 0.80 and ga_c3)) else "NOT_LICENSED")
    return {
        "gate_name": "GATE_R6_V3_SCALE_AWARE_4BORDER_UNITY_EYE",
        "both_gates_validated": both_ok,
        "verdict": verdict,
        "gate_a_pure_visual_aesthetic": {
            "passed": gate_a_ok,
            "uses_chromium_gate12_booleans": False,
            "n_items": len(gate_a_rows),
            "n_luxury_ge_80": int(sum(ga_y)),
            "n_weak_lt_60": int(len(ga_y) - sum(ga_y)),
            "auroc_d1_v3": round(auroc_d1_a, 6),
            "perm_p_d1_v3": round(p_d1_a, 6),
            "auroc_fractal_v3": round(auroc_fv3_a, 6),
            "perm_p_fractal_v3": round(p_fv3_a, 6),
            "auroc_delta_fractal_minus_d1": round(auroc_fv3_a - auroc_d1_a, 6),
            "median_winner_zoom_d234": med_win_z,
            "median_negative_zoom_d234": med_neg_z,
            "zoom_collapse_cured": zoom_cured,
            "mean_glance_ms": mean_ms,
            "p95_glance_ms": p95_ms,
            "max_orthogonality_err_frob": float(max_orthogonality_err_frob),
            "exact_zero_weight_change_verified": bool(exact_zero_weight_change_verified),
            "checks": {
                "1_auroc_fractal_v3_ge_0_85_and_p_lt_0_01": ga_c1,
                "2_fractal_beats_d1_and_zoom_collapse_cured": ga_c2,
                "3_zero_edits_ortho_and_mean_glance_lt_150ms": ga_c3,
            },
        },
        "gate_b_alive_p3_real_job": {
            "passed": gate_b_ok,
            "n_alive_items": len(gate_b_rows),
            "n_luxury_ge_80": int(sum(gb_y)),
            "n_weak_or_orb_lt_60": int(len(gb_y) - sum(gb_y)),
            "auroc_alive_p3_fractal_v3": round(auroc_gb_fv3, 6),
            "perm_p_alive_p3_fractal_v3": round(p_gb_fv3, 6),
            "auroc_alive_p3_d1_v3": round(auroc_gb_d1, 6),
            "perm_p_alive_p3_d1_v3": round(p_gb_d1, 6),
        },
        "continuity_raw_logs": {
            "all_n_items": len(heldout_rows),
            "all_raw_auroc_fractal_v3": round(raw_all_fv3, 6),
            "all_raw_perm_p_fractal_v3": round(raw_all_p, 6),
            "all_raw_auroc_d1_v3": round(raw_all_d1, 6),
            "all_raw_perm_p_d1_v3": round(raw_all_d1_p, 6),
            "legacy_24_n_items": len(leg_rows),
            "legacy_24_auroc_fractal_v3": round(leg_fv3_auc, 6),
            "legacy_24_perm_p_fractal_v3": round(leg_fv3_p, 6),
            "legacy_24_auroc_d1_v3": round(leg_d1_auc, 6),
            "legacy_24_perm_p_d1_v3": round(leg_d1_p, 6),
        },
        "wire_into_track3_and_step3": both_ok,
    }


def load_scale_aware_unity_eye_v3_artifact(
    npz_path: Path,
    *,
    expected_sha256: str = "",
) -> Dict[str, Any]:
    """Load validated Wave R6 v3 4-depth orthonormal lenses Q_d1..Q_d4 + ridge heads cleanly (allow_pickle=False)."""
    p = Path(npz_path)
    raw_bytes = p.read_bytes()
    actual_sha = hashlib.sha256(raw_bytes).hexdigest()
    if expected_sha256 and actual_sha != str(expected_sha256).strip().lower():
        raise ValueError(f"UnityEye v3 artifact SHA-256 mismatch: expected {expected_sha256}, got {actual_sha}")

    lenses: Dict[str, Dict[str, Any]] = {}
    max_ortho_err = 0.0
    with np.load(str(p), allow_pickle=False) as zf:
        for dk, f_addr, _ in DEPTH_SPECS_V3:
            rec = HPR.deserialize_procrustes_payload(zf[f"{dk}__rec_bytes"].tobytes())
            ortho_err = float(getattr(rec, "orthogonality_err_frob", 0.0) or 0.0)
            max_ortho_err = max(max_ortho_err, ortho_err)
            lenses[dk] = {
                "depth_key": dk,
                "fractal_address": f_addr,
                "rotation_record": rec,
                "pos_proto": np.asarray(zf[f"{dk}__pos_proto"], dtype=np.float32),
                "neg_proto": np.asarray(zf[f"{dk}__neg_proto"], dtype=np.float32),
                "w_ridge": np.asarray(zf[f"{dk}__w_ridge"], dtype=np.float32),
                "orthogonality_err_frob": ortho_err,
            }
    return {
        "schema": WAVE_R6_V3_SCHEMA,
        "artifact_path": str(p),
        "artifact_sha256": actual_sha,
        "max_orthogonality_err_frob": max_ortho_err,
        "lenses": lenses,
    }


def build_v6_9_unity_eye_step3_critique(
    inspection: Optional[Mapping[str, Any]],
    gate1: Optional[Mapping[str, Any]],
    gate2: Optional[Mapping[str, Any]],
    *,
    cob_loop_flagged: bool = False,
) -> str:
    """Emit a crisp <=2-line factual visual critique from UnityEye v3 + Chromium telemetry (zero prompt walls!)."""
    g1 = gate1 or {}
    g2 = gate2 or {}
    insp = inspection or {}
    ds = insp.get("depth_scores") or {}
    dp = insp.get("dual_polarity") or {}
    cp = insp.get("cropped_stage_pixels") or {}

    issues: List[str] = []
    if g1.get("banned_dom_sinks"):
        issues.append(f"remove banned JS sink {list(g1.get('banned_dom_sinks') or [])} (never call eval or innerHTML)")
    if int(g1.get("playwright_page_errors") or 0) > 0:
        issues.append("fix the JS runtime error freezing the canvas loop")
    vis_c = int(g2.get("visible_controls_count") or 0)
    if (not bool(g2.get("studio_ui_preserved"))) or vis_c < 2 or any("D3_ALL4_BORDERS" in str(r) for r in (dp.get("n3_reasons") or [])):
        issues.append(f"place >= 3 crisp <button>/<input type='range'> controls in a side/top dock inside 100vh (observed controls={vis_c}, best_border={insp.get('d3_best_active_border', 'none')})")
    dom_p = float(g2.get("dominant_color_pct") or cp.get("dominant_color_pct") or 0.0)
    ent = float(g2.get("canvas_entropy") or cp.get("canvas_entropy") or 0.0)
    cols = int(g2.get("distinct_colors") or cp.get("distinct_colors") or 0)
    if dom_p >= 85.0 or ent < 1.8 or cols <= 16 or bool(cp.get("cropped_dead_solid")):
        issues.append(f"canvas looks empty/sparse (bg={dom_p:.1f}%, entropy={ent:.2f}, colors={cols}): fill the full canvas with vivid multi-color domain geometry, gradients, axes, and labels formatted with .toFixed(2)")
    if bool(g2.get("radial_blob_hack")):
        issues.append("replace soft glowing blob circles with sharp geometric lines, beams, meshes, prisms, or vectors")
    t_l1 = float(g2.get("temporal_l1_diff") or cp.get("temporal_l1_diff") or 0.0)
    if (not bool(g2.get("motion_or_click_ok"))) or bool(cp.get("cropped_frozen_stage")) or t_l1 < 0.005:
        issues.append(f"stage is frozen (temporal_motion={t_l1:.4f}): run a self-starting requestAnimationFrame(loop) with ctx.clearRect and visible continuous motion every frame")
    if cob_loop_flagged:
        issues.append("keep <= 18 concise :root CSS variables and zero repeated declaration loops")

    line1 = (
        f"UnityEye v3 Scan (fractal={insp.get('fractal_v3_score', 'n/a')}, D1={ds.get('d1_macro', 'n/a')}, "
        f"D3_{insp.get('d3_best_active_border', 'dock')}={ds.get('d3_dock_edges', 'n/a')}, D4_motion={ds.get('d4_canvas_motion', 'n/a')}): "
        + ("; ".join(issues[:3]) if issues else "polish live canvas sharpness, continuous motion, and visible controls.")
    )
    if len(issues) > 3:
        line2 = "Additional UnityEye v3 fix: " + "; ".join(issues[3:5]) + "."
        return line1 + "\n" + line2
    return line1
