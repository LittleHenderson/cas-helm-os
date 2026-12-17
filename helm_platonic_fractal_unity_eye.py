"""helm_platonic_fractal_unity_eye.py -- Track 1 (Wave R6): Fractal Multi-Scale Platonic UnityEye Self-Vision.

Combines:
  1. Frozen visual encoder (DINOv2 BF16/FP16 on GPU, 0 edits to Qwen/Qwen3-8B weights).
  2. ONE orthogonal Procrustes rotation matrix Q (Q^T Q = I, via helm_procrustes_rotation.py) mapping
     visual embeddings directly into HELM's C6 (C6.1-C6.5) + visual defect-state semantic space.
  3. HELM's native Fractal Adaptive Depth Controller (helm_noetic_fractal.FractalAddress +
     FractalBlindSpotMeter, strictly MAX_DEPTH <= 4):
       - Abstract Out: Depth 0.5 (Coarse 2x Gestalt) + Depth 1 (Full 1280x800 Macro View)
       - Go Deep (autonomously triggered by macro uncertainty or edge/center/motion anomalies):
           Depth 2 (2x2 Quadrants) -> Depth 3 (Bottom-12% Edge Strip + Control Dock + Canvas Tiles)
           -> Depth 4 (Focused 160x100 Micro-Crops on hotspots)
       - Abstract Back Out: Fuses multi-scale Platonic alignment + local defect anatomy into one
         compact structured Visual Repair Brief (zero prompt-engineering walls!).

Strictly zero bare assertions, deterministic numpy RNG only, explicit exception handling, zero hardcoded temp paths,
and zero top-level boto3 import (100% safe inside hardened read-only public container).
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
from pathlib import Path
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

from helm_noetic_fractal import FractalAddress, FractalBlindSpotMeter
import helm_procrustes_rotation as HPR

WAVE_R6_SCHEMA = "helm.whole_brain_cas.wave_r6_platonic_fractal_unity_eye/1"
MAX_FRACTAL_EYE_DEPTH = 4
DINOV2_DEFAULT_MODEL_ID = "facebook/dinov2-base"

VISUAL_STATE_PROTOTYPES: Tuple[Tuple[str, str, str], ...] = (
    (
        "LUXURY_ALIVE_STUDIO",
        "C6.5",
        "Rich dark glass interactive software studio with crisp visible controls, animated multi-object canvas geometry, balanced layout, and zero clipped panels.",
    ),
    (
        "CLIPPED_BOTTOM_CONTROLS",
        "C6.3",
        "Web application whose bottom control bar, buttons, or sliders are clipped off the lower viewport edge below 800 pixels leaving zero visible interactive controls.",
    ),
    (
        "SPARSE_SOLID_BACKGROUND",
        "C6.2",
        "Mostly empty uniform solid-color canvas background covering over eighty percent of the screen with minimal visual structure or missing scene detail.",
    ),
    (
        "RADIAL_ORB_SHORTCUT",
        "C6.1",
        "Generic glowing concentric radial blur orb or scattered dots shortcut instead of crisp multi-object domain geometry and structured interactive UI.",
    ),
    (
        "STATIC_DEAD_CANVAS",
        "C6.4",
        "Frozen static canvas showing zero pixel animation or motion delta between frames after startup and interaction.",
    ),
    (
        "BROKEN_LAYOUT_OR_BLANK",
        "C6.2",
        "Blank screen, broken unstyled HTML text, overlapping garbled header letters, or truncated page missing rendered canvas and interactive dock.",
    ),
)

PROTOTYPE_KEYS: Tuple[str, ...] = tuple(item[0] for item in VISUAL_STATE_PROTOTYPES)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _l2_normalize_rows(mat: np.ndarray) -> np.ndarray:
    arr = np.asarray(mat, dtype=np.float32)
    if arr.ndim == 1:
        nrm = float(np.linalg.norm(arr))
        return arr / max(nrm, 1e-8)
    nrms = np.linalg.norm(arr, axis=-1, keepdims=True)
    return arr / np.maximum(nrms, 1e-8)


def _image_to_rgb_uint8(img: Any) -> np.ndarray:
    """Convert PIL.Image or HxWxC numpy array cleanly into uint8 RGB array (H, W, 3)."""
    if isinstance(img, np.ndarray):
        arr = img
    else:
        arr = np.asarray(img.convert("RGB"), dtype=np.uint8)
    if arr.ndim == 2:
        arr = np.stack([arr, arr, arr], axis=-1)
    if arr.shape[-1] == 4:
        arr = arr[:, :, :3]
    return np.asarray(arr, dtype=np.uint8)


def _resize_nn(arr: np.ndarray, out_h: int, out_w: int) -> np.ndarray:
    h, w = int(arr.shape[0]), int(arr.shape[1])
    if h == out_h and w == out_w:
        return arr
    yi = np.linspace(0, max(0, h - 1), out_h).astype(np.int64)
    xi = np.linspace(0, max(0, w - 1), out_w).astype(np.int64)
    return arr[yi][:, xi]


def extract_multiscale_crop_pyramid(
    rgb_img: np.ndarray,
    *,
    post_rgb_img: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Build deterministic multi-scale crops & fast (<2ms) physical cues across Depths 0.5, 1, 2, 3, 4."""
    arr = _image_to_rgb_uint8(rgb_img)
    h, w = int(arr.shape[0]), int(arr.shape[1])

    # Depth 0.5: Coarse Gestalt (downsampled 4x then upsampled view of overall color/composition blocks)
    d05_coarse = _resize_nn(_resize_nn(arr, max(16, h // 16), max(24, w // 16)), 224, 224)
    # Depth 1: Full Macro View
    d1_macro = arr

    # Fast physical macro telemetry (<2 ms on downsampled 160x100 proxy)
    sm = _resize_nn(arr, 100, 160).astype(np.float32)
    gray = 0.299 * sm[:, :, 0] + 0.587 * sm[:, :, 1] + 0.114 * sm[:, :, 2]

    # Dominant uniform background fraction (16-bin quantized RGB mode)
    q_rgb = (sm // 16.0).astype(np.int32)
    q_code = (q_rgb[:, :, 0] << 8) | (q_rgb[:, :, 1] << 4) | q_rgb[:, :, 2]
    _, counts = np.unique(q_code.reshape(-1), return_counts=True)
    bg_uniform_frac = float(np.max(counts)) / float(max(1, q_code.size))

    # Luminance histogram entropy (bits, max 5.0 for 32 bins)
    hist, _ = np.histogram(gray, bins=32, range=(0.0, 256.0))
    probs = hist.astype(np.float64) / float(max(1, int(hist.sum())))
    nz = probs[probs > 0]
    macro_entropy = float(-np.sum(nz * np.log2(nz))) if nz.size > 0 else 0.0

    # Sharp edge density vs smooth radial gradient ratio (separates crisp multi-object UI/geometry from smooth blur blobs!)
    gx = np.abs(np.diff(gray, axis=1))
    gy = np.abs(np.diff(gray, axis=0))
    grad_mag = np.sqrt(gx[:-1, :] ** 2 + gy[:, :-1] ** 2)
    sharp_edge_frac = float(np.mean(grad_mag > 18.0))
    soft_grad_frac = float(np.mean((grad_mag > 1.5) & (grad_mag <= 12.0)))
    # Radial-orb shortcut signature: high soft smooth gradient with very few crisp UI/vector edges & bright center vs dark perimeter
    c_patch = gray[25:75, 40:120]
    border_mask = np.ones_like(gray, dtype=bool)
    border_mask[18:82, 24:136] = False
    center_brightness = float(np.mean(c_patch))
    border_brightness = float(np.mean(gray[border_mask]))
    radial_blob_cue = float(
        max(0.0, min(1.0, (soft_grad_frac / max(0.015, sharp_edge_frac + 0.015)) * 0.22))
        * (1.0 if (center_brightness > border_brightness + 8.0 and sharp_edge_frac < 0.045) else 0.45)
    )

    # Bottom 12% edge strip inspection (catches clipped controls peeking off bottom edge y >= 88%!)
    top_dock = gray[:18, :]
    bottom_strip = gray[88:, :]
    bottom_edge_line = gray[97:, :]
    left_dock = gray[:, :26]
    right_dock = gray[:, 134:]
    top_ui_edges = float(np.mean(np.abs(np.diff(top_dock, axis=1)) > 14.0))
    side_ui_edges = max(
        float(np.mean(np.abs(np.diff(left_dock, axis=1)) > 14.0)),
        float(np.mean(np.abs(np.diff(right_dock, axis=1)) > 14.0)),
    )
    bottom_ui_edges = float(np.mean(np.abs(np.diff(bottom_strip, axis=1)) > 14.0))
    bottom_border_activity = float(np.mean(np.abs(np.diff(bottom_edge_line, axis=1)) > 12.0))
    # Clipped control cue: content crashing into final 3% bottom pixels OR very low visible UI chrome in top/side docks
    clipped_bottom_cue = float(min(1.0, bottom_border_activity * 6.0 + (0.45 if (top_ui_edges < 0.012 and side_ui_edges < 0.012) else 0.0)))

    # Motion cue (t0 -> t1 pixel delta if post_rgb_img provided)
    motion_l1 = -1.0
    motion_quad_max = -1.0
    if post_rgb_img is not None:
        sm_post = _resize_nn(_image_to_rgb_uint8(post_rgb_img), 100, 160).astype(np.float32)
        diff_abs = np.abs(sm_post - sm) / 255.0
        motion_l1 = float(np.mean(diff_abs))
        q_diffs = [
            float(np.mean(diff_abs[:50, :80])),
            float(np.mean(diff_abs[:50, 80:])),
            float(np.mean(diff_abs[50:, :80])),
            float(np.mean(diff_abs[50:, 80:])),
        ]
        motion_quad_max = max(q_diffs)

    # Depth 2: 2x2 Quadrants
    mh, mw = max(1, h // 2), max(1, w // 2)
    d2_quads = {
        "q_tl": arr[:mh, :mw],
        "q_tr": arr[:mh, mw:],
        "q_bl": arr[mh:, :mw],
        "q_br": arr[mh:, mw:],
    }

    # Depth 3: Targeted structural regions (bottom 12% edge strip, top header/dock strip, center canvas band, side dock)
    y_bot = max(0, int(round(h * 0.86)))
    y_top = max(1, int(round(h * 0.16)))
    x_side = max(1, int(round(w * 0.24)))
    d3_regions = {
        "d3_bottom_edge_14pct": arr[y_bot:, :],
        "d3_top_header_dock": arr[:y_top, :],
        "d3_center_canvas": arr[y_top:y_bot, x_side : max(x_side + 1, w - x_side)],
        "d3_right_controls": arr[y_top:y_bot, max(1, w - x_side) :],
    }

    # Depth 4: Focused 160x100 (or proportional 1/8th) micro-crops centered on highest gradient hotspot & bottom-center dock
    ch4 = max(48, min(h, int(round(h * 0.18))))
    cw4 = max(80, min(w, int(round(w * 0.18))))
    # Find hotspot in downsampled gradient map
    hy_s, hx_s = np.unravel_index(int(np.argmax(grad_mag)), grad_mag.shape)
    cy_hot = int(round((float(hy_s) / 99.0) * h))
    cx_hot = int(round((float(hx_s) / 159.0) * w))
    y0_h = max(0, min(h - ch4, cy_hot - ch4 // 2))
    x0_h = max(0, min(w - cw4, cx_hot - cw4 // 2))
    d4_micro = {
        "d4_hotspot_micro": arr[y0_h : y0_h + ch4, x0_h : x0_h + cw4],
        "d4_bottom_center_micro": arr[max(0, h - ch4) :, max(0, (w - cw4) // 2) : min(w, (w + cw4) // 2)],
        "d4_canvas_core_micro": arr[max(0, (h - ch4) // 2) : min(h, (h + ch4) // 2), max(0, (w - cw4) // 2) : min(w, (w + cw4) // 2)],
    }

    return {
        "d05_gestalt": d05_coarse,
        "d1_macro": d1_macro,
        "d2_quads": d2_quads,
        "d3_regions": d3_regions,
        "d4_micro": d4_micro,
        "physical_cues": {
            "bg_uniform_frac": round(bg_uniform_frac, 4),
            "macro_entropy": round(macro_entropy, 4),
            "sharp_edge_frac": round(sharp_edge_frac, 4),
            "soft_grad_frac": round(soft_grad_frac, 4),
            "radial_blob_cue": round(radial_blob_cue, 4),
            "top_ui_edges": round(top_ui_edges, 4),
            "side_ui_edges": round(side_ui_edges, 4),
            "bottom_ui_edges": round(bottom_ui_edges, 4),
            "bottom_border_activity": round(bottom_border_activity, 4),
            "clipped_bottom_cue": round(clipped_bottom_cue, 4),
            "motion_l1": round(motion_l1, 5),
            "motion_quad_max": round(motion_quad_max, 5),
        },
    }


def compute_exact_auroc_and_perm_p(
    scores: Sequence[float],
    labels: Sequence[int],
    *,
    n_perm: int = 1000,
    seed: int = 20261216,
) -> Tuple[float, float]:
    """Exact Mann-Whitney AUROC (handles ties accurately) + deterministic permutation p-value (numpy RNG)."""
    sc = np.asarray(scores, dtype=np.float64)
    lb = np.asarray(labels, dtype=np.int64)
    pos_idx = np.where(lb == 1)[0]
    neg_idx = np.where(lb == 0)[0]
    if pos_idx.size == 0 or neg_idx.size == 0:
        return 0.5, 1.0

    def _auroc(s_arr: np.ndarray, l_arr: np.ndarray) -> float:
        p_vals = s_arr[l_arr == 1]
        n_vals = s_arr[l_arr == 0]
        diff = p_vals[:, None] - n_vals[None, :]
        wins = float(np.sum(diff > 0.0)) + 0.5 * float(np.sum(diff == 0.0))
        return wins / float(p_vals.size * n_vals.size)

    obs = _auroc(sc, lb)
    if int(n_perm) <= 0:
        return round(obs, 6), 1.0
    rng = np.random.default_rng(int(seed))
    ge_cnt = 0
    for _ in range(int(n_perm)):
        perm_lb = rng.permutation(lb)
        if _auroc(sc, perm_lb) >= obs - 1e-12:
            ge_cnt += 1
    p_val = float(ge_cnt + 1) / float(int(n_perm) + 1)
    return round(obs, 6), round(p_val, 6)


def fit_platonic_unity_eye_rotation(
    train_visual_vecs: np.ndarray,
    train_target_semantic_vecs: np.ndarray,
    *,
    train_labels: Sequence[int],
    train_physical_cues: Optional[Sequence[Dict[str, float]]] = None,
    name: str = "platonic_fractal_unity_eye_Q_v1",
) -> Dict[str, Any]:
    """Fit ONE single orthogonal Procrustes rotation matrix Q (Q^T Q = I) strictly on the TRAIN split,
    plus train-only prototype centroids in the rotated Platonic hub space (ZERO test leakage!)."""
    X = _l2_normalize_rows(np.asarray(train_visual_vecs, dtype=np.float32))
    Y = _l2_normalize_rows(np.asarray(train_target_semantic_vecs, dtype=np.float32))
    if X.ndim != 2 or Y.ndim != 2 or X.shape[0] != Y.shape[0] or X.shape[0] < 4:
        raise ValueError(f"Invalid Procrustes training arrays: X={X.shape}, Y={Y.shape}")

    rot_rec = HPR.fit_orthonormal_procrustes(
        X,
        Y,
        rotation_name=name,
        source_modality="dinov2_base_bf16",
        target_hub_version="helm_qwen3_8b_c6_visual_hub/1",
    )
    Z_train = HPR.apply_procrustes_rotation(X, rot_rec)
    lb = np.asarray(train_labels, dtype=np.int64)
    pos_mask = lb == 1
    neg_mask = lb == 0
    if not np.any(pos_mask) or not np.any(neg_mask):
        raise ValueError("Training split must include both positive (luxury/alive) and negative (defect) examples.")

    pos_centroid = _l2_normalize_rows(np.mean(Z_train[pos_mask], axis=0))
    neg_centroid = _l2_normalize_rows(np.mean(Z_train[neg_mask], axis=0))
    luxury_axis = _l2_normalize_rows(pos_centroid - neg_centroid)

    # Calibrate macro uncertainty window strictly on TRAIN split
    train_d1_scores = np.dot(Z_train, luxury_axis)
    pos_med = float(np.median(train_d1_scores[pos_mask]))
    neg_med = float(np.median(train_d1_scores[neg_mask]))
    decision_mid = 0.5 * (pos_med + neg_med)

    # Optional train-split physical baseline stats (zero test leakage)
    phys_stats: Dict[str, float] = {
        "pos_mean_entropy": 2.4,
        "pos_mean_sharp_edges": 0.06,
        "pos_mean_bg_uniform": 0.55,
    }
    if train_physical_cues and len(train_physical_cues) == len(lb):
        p_cues = [train_physical_cues[i] for i in range(len(lb)) if lb[i] == 1]
        if p_cues:
            phys_stats["pos_mean_entropy"] = round(float(np.mean([c.get("macro_entropy", 2.4) for c in p_cues])), 4)
            phys_stats["pos_mean_sharp_edges"] = round(float(np.mean([c.get("sharp_edge_frac", 0.06) for c in p_cues])), 4)
            phys_stats["pos_mean_bg_uniform"] = round(float(np.mean([c.get("bg_uniform_frac", 0.55) for c in p_cues])), 4)

    return {
        "rotation_record": rot_rec,
        "Q": np.asarray(rot_rec.Q, dtype=np.float32),
        "orthogonality_frobenius_error": float(rot_rec.orthogonality_err_frob),
        "train_mean_cosine": float(rot_rec.cos_val),
        "pos_centroid": pos_centroid.astype(np.float32),
        "neg_centroid": neg_centroid.astype(np.float32),
        "luxury_axis": luxury_axis.astype(np.float32),
        "decision_mid": round(decision_mid, 6),
        "train_pos_median": round(pos_med, 6),
        "train_neg_median": round(neg_med, 6),
        "train_physical_stats": phys_stats,
        "train_count": int(X.shape[0]),
        "train_pos_count": int(np.sum(pos_mask)),
        "train_neg_count": int(np.sum(neg_mask)),
    }


def save_platonic_unity_eye_artifact(bundle: Dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rec: HPR.ProcrustesRotationRecord = bundle["rotation_record"]
    raw_rec = np.frombuffer(HPR.serialize_procrustes_payload(rec, store_dtype="float32"), dtype=np.uint8)
    np.savez_compressed(
        str(out_path),
        procrustes_bytes=raw_rec,
        Q=np.asarray(bundle["Q"], dtype=np.float32),
        pos_centroid=np.asarray(bundle["pos_centroid"], dtype=np.float32),
        neg_centroid=np.asarray(bundle["neg_centroid"], dtype=np.float32),
        luxury_axis=np.asarray(bundle["luxury_axis"], dtype=np.float32),
        decision_mid=np.asarray([float(bundle["decision_mid"])], dtype=np.float32),
        orthogonality_error=np.asarray([float(bundle["orthogonality_frobenius_error"])], dtype=np.float32),
    )
    return out_path


def load_platonic_unity_eye_artifact(npz_path: Path) -> Dict[str, Any]:
    data = np.load(str(npz_path))
    rec = HPR.deserialize_procrustes_payload(bytes(data["procrustes_bytes"].tobytes()))
    Q = np.asarray(rec.Q, dtype=np.float32)
    return {
        "rotation_record": rec,
        "Q": Q,
        "orthogonality_frobenius_error": float(rec.orthogonality_err_frob),
        "pos_centroid": np.asarray(data["pos_centroid"], dtype=np.float32),
        "neg_centroid": np.asarray(data["neg_centroid"], dtype=np.float32),
        "luxury_axis": np.asarray(data["luxury_axis"], dtype=np.float32),
        "decision_mid": float(data["decision_mid"][0]),
    }


class FractalPlatonicUnityEye:
    """HELM's Adaptive Multi-Scale Platonic Self-Vision Controller (Depth 0.5/1 Abstract <-> Depth 2/3/4 Deep Zoom)."""

    def __init__(
        self,
        bundle: Dict[str, Any],
        encode_batch_fn: Callable[[Sequence[np.ndarray]], np.ndarray],
        *,
        prototype_hub_vecs: Optional[Dict[str, np.ndarray]] = None,
        max_depth: int = MAX_FRACTAL_EYE_DEPTH,
    ) -> None:
        if int(max_depth) > MAX_FRACTAL_EYE_DEPTH:
            raise ValueError(f"Fractal UnityEye depth cannot exceed MAX_FRACTAL_EYE_DEPTH={MAX_FRACTAL_EYE_DEPTH}")
        self.bundle = bundle
        self.rot_rec: HPR.ProcrustesRotationRecord = bundle["rotation_record"]
        self.luxury_axis: np.ndarray = _l2_normalize_rows(bundle["luxury_axis"])
        self.decision_mid: float = float(bundle.get("decision_mid", 0.0))
        self.encode_batch_fn = encode_batch_fn
        self.prototype_hub_vecs = prototype_hub_vecs or {}
        self.max_depth = int(max_depth)

    def _project_and_score(self, vis_vecs: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        z = HPR.apply_procrustes_rotation(_l2_normalize_rows(vis_vecs), self.rot_rec)
        scores = np.dot(z, self.luxury_axis)
        return z, scores

    def inspect_screenshot(
        self,
        rgb_img: np.ndarray,
        *,
        post_rgb_img: Optional[np.ndarray] = None,
        html_hints: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Autonomously choose fractal focal depth (Abstract Out Depth 0.5/1 <-> Go Deep Depth 2/3/4 -> Abstract Back Out)."""
        t0 = time.perf_counter()
        pyr = extract_multiscale_crop_pyramid(rgb_img, post_rgb_img=post_rgb_img)
        cues = pyr["physical_cues"]
        meter = FractalBlindSpotMeter()

        # Phase 1: Abstract Out — Depth 0.5 (Coarse Gestalt) + Depth 1 (Full Macro View) in ONE fast batch!
        macro_vecs = self.encode_batch_fn([pyr["d05_gestalt"], pyr["d1_macro"]])
        z_macro, s_macro_arr = self._project_and_score(macro_vecs)
        score_d05 = float(s_macro_arr[0])
        score_d1_single = float(s_macro_arr[1])
        z_d1 = z_macro[1]
        meter.record(FractalAddress.parse("1"))

        # Check autonomous Go-Deep triggers!
        margin_d1 = abs(score_d1_single - self.decision_mid)
        macro_uncertain = margin_d1 < 0.24
        sparse_bg_flag = float(cues["bg_uniform_frac"]) >= 0.78
        low_entropy_flag = float(cues["macro_entropy"]) < 1.85
        clipped_edge_flag = float(cues["clipped_bottom_cue"]) >= 0.35
        radial_orb_flag = float(cues["radial_blob_cue"]) >= 0.28
        static_motion_flag = (float(cues["motion_l1"]) >= 0.0) and (float(cues["motion_l1"]) < 0.004)
        gestalt_conflict = abs(score_d05 - score_d1_single) > 0.14

        deep_reasons: List[str] = []
        if macro_uncertain:
            deep_reasons.append("macro_uncertainty")
        if sparse_bg_flag:
            deep_reasons.append("sparse_uniform_background")
        if low_entropy_flag:
            deep_reasons.append("low_macro_entropy")
        if clipped_edge_flag:
            deep_reasons.append("bottom_edge_clipping_cue")
        if radial_orb_flag:
            deep_reasons.append("radial_orb_smoothness_cue")
        if static_motion_flag:
            deep_reasons.append("static_canvas_motion_cue")
        if gestalt_conflict:
            deep_reasons.append("gestalt_vs_macro_disagreement")

        depths_visited: List[Any] = [0.5, 1]
        fractal_path = "1"
        action_taken = "STAY_MACRO_DEPTH_1"

        d2_scores: Dict[str, float] = {}
        d3_scores: Dict[str, float] = {}
        d4_scores: Dict[str, float] = {}
        deep_defect_flags: List[str] = []

        # Phase 2: Autonomous Go-Deep (Depth 2 -> Depth 3 -> Depth 4, batched into ONE GPU forward pass!)
        if deep_reasons and self.max_depth >= 2:
            deep_crops: List[np.ndarray] = []
            deep_keys: List[Tuple[int, str]] = []

            for qk, qimg in pyr["d2_quads"].items():
                deep_crops.append(qimg)
                deep_keys.append((2, qk))
            depths_visited.append(2)
            fractal_path = "1.2"
            meter.record(FractalAddress.parse("1.2"))

            if self.max_depth >= 3:
                for rk, rimg in pyr["d3_regions"].items():
                    deep_crops.append(rimg)
                    deep_keys.append((3, rk))
                depths_visited.append(3)
                fractal_path = "1.2.3"
                meter.record(FractalAddress.parse("1.2.3"))

            if self.max_depth >= 4 and (clipped_edge_flag or radial_orb_flag or macro_uncertain or low_entropy_flag):
                for mk, mimg in pyr["d4_micro"].items():
                    deep_crops.append(mimg)
                    deep_keys.append((4, mk))
                depths_visited.append(4)
                fractal_path = "1.2.3.4"
                meter.record(FractalAddress.parse("1.2.3.4"))

            deep_vecs = self.encode_batch_fn(deep_crops)
            _, s_deep = self._project_and_score(deep_vecs)
            for (dpth, key_name), sc_v in zip(deep_keys, s_deep):
                fv = float(sc_v)
                if dpth == 2:
                    d2_scores[key_name] = round(fv, 5)
                elif dpth == 3:
                    d3_scores[key_name] = round(fv, 5)
                else:
                    d4_scores[key_name] = round(fv, 5)

            action_taken = f"ZOOM_DEEP_TO_DEPTH_{max(d for d in depths_visited if isinstance(d, int))}_THEN_ABSTRACT_BACK_OUT"

        # Phase 3: Abstract Back Out (Multi-Scale Synthesis into calibrated fractal score + structured brief!)
        d2_min = min(d2_scores.values()) if d2_scores else score_d1_single
        d2_mean = float(np.mean(list(d2_scores.values()))) if d2_scores else score_d1_single
        d3_mean = float(np.mean(list(d3_scores.values()))) if d3_scores else score_d1_single
        d4_mean = float(np.mean(list(d4_scores.values()))) if d4_scores else score_d1_single

        # Local defect anatomy detected by deep zoom & physical cues
        penalties = 0.0
        brief_items: List[str] = []

        if sparse_bg_flag:
            penalties += 0.22 * min(1.0, (float(cues["bg_uniform_frac"]) - 0.72) / 0.22)
            deep_defect_flags.append("SPARSE_SOLID_BACKGROUND")
            brief_items.append(
                f"Canvas is {round(float(cues['bg_uniform_frac']) * 100.0, 1)}% uniform background -- fill the viewport with multi-object domain geometry and rich contrast."
            )

        if low_entropy_flag:
            penalties += 0.16 * min(1.0, (1.85 - float(cues["macro_entropy"])) / 1.4)
            deep_defect_flags.append("LOW_VISUAL_ENTROPY")
            brief_items.append(
                f"Low visual richness (entropy={cues['macro_entropy']}) -- add structured HUD readouts, axes/grids, and active visual elements."
            )

        if clipped_edge_flag:
            penalties += 0.18 * min(1.0, float(cues["clipped_bottom_cue"]))
            deep_defect_flags.append("CLIPPED_OR_MISSING_CONTROLS")
            brief_items.append(
                "Control dock appears clipped near/below 800px or missing visible controls -- lock layout inside height:100vh; overflow:hidden with >=4 visible <button>/<input type='range'> controls."
            )

        if radial_orb_flag:
            penalties += 0.24 * min(1.0, float(cues["radial_blob_cue"]))
            deep_defect_flags.append("RADIAL_ORB_SHORTCUT")
            brief_items.append(
                "Detected smooth radial-orb shortcut instead of sharp domain objects -- render crisp multi-object polygons/waveforms/particles with distinct edges."
            )

        if static_motion_flag:
            penalties += 0.26
            deep_defect_flags.append("STATIC_DEAD_CANVAS")
            brief_items.append(
                f"Canvas appears frozen between frames (motion_l1={cues['motion_l1']}) -- ensure requestAnimationFrame animates visibly on initial load."
            )

        # Optional HTML/Chromium hint reconciliation (never overrides real pixels!)
        if isinstance(html_hints, dict):
            vis_ctrls = html_hints.get("visible_controls_count")
            if vis_ctrls is not None and int(vis_ctrls) < 2:
                penalties += 0.14
                if "CLIPPED_OR_MISSING_CONTROLS" not in deep_defect_flags:
                    deep_defect_flags.append("CLIPPED_OR_MISSING_CONTROLS")

        # Multi-scale fusion: combines abstract gestalt + macro Platonic score + deep quadrant/micro evidence - local defect penalties
        if d2_scores:
            multi_scale_platonic = (
                0.15 * score_d05
                + 0.40 * score_d1_single
                + 0.20 * d2_mean
                + 0.10 * d2_min
                + 0.10 * d3_mean
                + 0.05 * d4_mean
            )
        else:
            multi_scale_platonic = 0.20 * score_d05 + 0.80 * score_d1_single

        score_fractal = float(multi_scale_platonic - penalties)

        # Nearest C6/defect prototype in rotated Platonic hub space (if prototypes supplied)
        nearest_proto = "LUXURY_ALIVE_STUDIO" if score_fractal >= self.decision_mid else (deep_defect_flags[0] if deep_defect_flags else "BROKEN_LAYOUT_OR_BLANK")
        proto_sims: Dict[str, float] = {}
        if self.prototype_hub_vecs:
            for pk, pv in self.prototype_hub_vecs.items():
                proto_sims[pk] = round(float(np.dot(z_d1, _l2_normalize_rows(pv))), 4)
            if proto_sims:
                nearest_proto = max(proto_sims.keys(), key=lambda k: proto_sims[k])

        if not brief_items:
            visual_brief = "UnityEye multi-scale check clean: balanced composition, visible controls, crisp geometry, and active frame dynamics."
        else:
            visual_brief = " ".join(brief_items[:2])

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "score_single_scale_d1": round(score_d1_single, 6),
            "score_gestalt_d05": round(score_d05, 6),
            "score_fractal_adaptive": round(score_fractal, 6),
            "penalties_applied": round(penalties, 5),
            "nearest_platonic_prototype": nearest_proto,
            "prototype_cosines": proto_sims,
            "defect_flags": deep_defect_flags,
            "visual_repair_brief": visual_brief,
            "fractal_trace": {
                "depths_visited": depths_visited,
                "max_depth_used": max(d for d in depths_visited if isinstance(d, int)),
                "fractal_address": fractal_path,
                "action_taken": action_taken,
                "deep_zoom_triggered": bool(d2_scores),
                "deep_zoom_reasons": deep_reasons,
                "blind_spot_report": meter.report(),
                "d2_quadrant_scores": d2_scores,
                "d3_region_scores": d3_scores,
                "d4_micro_scores": d4_scores,
            },
            "physical_cues": cues,
            "elapsed_ms": elapsed_ms,
        }


def evaluate_wave_r6_gate(
    heldout_rows: Sequence[Dict[str, Any]],
    *,
    exact_zero_weight_change_verified: bool,
    n_perm: int = 1000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Strict falsifiable Go/No-Go Gate R6 on unseen held-out real Chromium screenshots (Block 2 + v6.7)."""
    if not heldout_rows:
        raise ValueError("heldout_rows cannot be empty for Gate R6.")

    labels = [int(r["label_luxury_alive"]) for r in heldout_rows]
    s_d1 = [float(r["score_single_scale_d1"]) for r in heldout_rows]
    s_fr = [float(r["score_fractal_adaptive"]) for r in heldout_rows]
    lat_ms = [float(r["elapsed_ms"]) for r in heldout_rows]

    auroc_d1, p_d1 = compute_exact_auroc_and_perm_p(s_d1, labels, n_perm=n_perm, seed=seed)
    auroc_fr, p_fr = compute_exact_auroc_and_perm_p(s_fr, labels, n_perm=n_perm, seed=seed)

    mean_ms = round(float(np.mean(lat_ms)), 2)
    p95_ms = round(float(np.percentile(lat_ms, 95)), 2)

    # Count defective screenshots where deep zoom explicitly flagged a local defect (clipped controls / orb / static / sparse)
    neg_rows = [r for r in heldout_rows if int(r["label_luxury_alive"]) == 0]
    deep_zoom_triggered_on_neg = sum(1 for r in neg_rows if bool((r.get("fractal_trace") or {}).get("deep_zoom_triggered")))
    local_defects_caught = sum(1 for r in neg_rows if len(r.get("defect_flags") or []) > 0)

    c1_auroc = bool(auroc_fr >= 0.85 and p_fr < 0.01)
    c2_beats_single = bool(auroc_fr > auroc_d1 and local_defects_caught >= max(1, len(neg_rows) // 2))
    c3_zero_edit_fast = bool(exact_zero_weight_change_verified and mean_ms < 150.0)
    passed = bool(c1_auroc and c2_beats_single and c3_zero_edit_fast)

    return {
        "gate_name": "GATE_R6_FRACTAL_PLATONIC_UNITY_EYE",
        "passed": passed,
        "verdict": "VALIDATED" if passed else "NOT_LICENSED",
        "heldout_total": len(heldout_rows),
        "heldout_positives": sum(labels),
        "heldout_negatives": len(labels) - sum(labels),
        "auroc_single_scale_d1": auroc_d1,
        "perm_p_single_scale_d1": p_d1,
        "auroc_fractal_adaptive": auroc_fr,
        "perm_p_fractal_adaptive": p_fr,
        "auroc_delta_fractal_minus_d1": round(auroc_fr - auroc_d1, 6),
        "deep_zoom_triggered_on_negatives": deep_zoom_triggered_on_neg,
        "local_defects_caught_on_negatives": local_defects_caught,
        "mean_glance_ms": mean_ms,
        "p95_glance_ms": p95_ms,
        "exact_zero_weight_change_verified": bool(exact_zero_weight_change_verified),
        "checks": {
            "1_heldout_auroc_ge_0_85_and_p_lt_0_01": c1_auroc,
            "2_fractal_beats_single_scale_and_catches_local_defects": c2_beats_single,
            "3_zero_weight_change_and_under_150ms": c3_zero_edit_fast,
        },
        "implement_in_track2_and_track3": passed,
    }
