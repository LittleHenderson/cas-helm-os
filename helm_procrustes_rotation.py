"""helm_procrustes_rotation.py -- FWSP v2.2 Orthogonal Procrustes Rotation (Q) & Platonic Primitives.

Implements the verified mathematical primitives from Balestriero & LeCun (arXiv:2610.39302v1, 29 Oct 2026)
for HELM OS FWSP v2.2 & Platonic Nested Neural OS (Delta-safe over v2.1):
  - fit_orthonormal_procrustes(): Exact orthonormal-row linear map Q (d_tgt x d_src) with ||Q Q^T - I||_F < 1e-5
    (Prop. 2 / Sec. 5.1; NEVER unconstrained linear maps or 2-layer MLPs).
  - concat_unit_rms_features(): Rescales each encoder's CLS + mean-patch vector to unit RMS per coordinate
    before concatenation (Table 12, +7.8 pp free retrieval gain).
  - mean_pool_causal_embeddings(): Mask-weighted mean pooling + 0.95-quantile absolute clipping + L2 norm
    for causal LLM hidden states (Page 23; bans last-token pooling: 0.119 vs. 0.061).
  - compute_matched_decoder_noise_sigma() & inject_matched_noise(): Exact Gaussian noise sigma = sqrt(c^(-2) - 1)
    during text-only decoder adaptation (Sec. 5.1 / Figure 13).
  - mbr_consensus_decode(): Reference-free Minimum Bayes Risk (MBR) n-gram self-consensus reranker across
    16-32 sampled captions/descriptions (+0.032 CIDEr, Table 10).
  - save_procrustes_cartridge_gf256() & load_procrustes_cartridge_gf256(): Stores Q + (mu_x, mu_y, cos_val,
    sigma_matched) inside a 1.000000x GF(2^8) Cauchy-Hadamard MDS FWSP cartridge (< 4,194,304 B, 8-byte seed,
    100.000000% SHA-256 bit-exact reload).

Strict Standing Orders:
  - Full-precision BF16 on GPU / FP32 for tiny <4 MB Procrustes SVD fits (ZERO CPU quantization ever).
  - Deterministic anchor-pair Procrustes (1,000-30,000 clean pairs in production; never fragile 0-pair CKA).
  - Zero Lantern 0.11.0 findings (zero pickle, zero eval, zero unsafe paths).
"""
from __future__ import annotations

import base64
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    np = None  # type: ignore

try:
    import torch  # type: ignore
except Exception:  # pragma: no cover
    torch = None  # type: ignore

SCHEMA_PROCRUSTES_ROTATION_V1 = "helm.platonic.procrustes_rotation/1"
MAX_Q_CARTRIDGE_BYTES = 4_194_304  # 4 MiB ceiling per Gate V11
RECOMMENDED_ANCHOR_MIN = 1_000
RECOMMENDED_ANCHOR_MAX = 30_000

_TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _to_np_f32(x: Any) -> Any:
    if np is None:
        raise RuntimeError("NumPy is required for Procrustes array operations.")
    if torch is not None and isinstance(x, torch.Tensor):
        return x.detach().to(dtype=torch.float32, device="cpu").numpy()
    return np.asarray(x, dtype=np.float32)


def compute_matched_decoder_noise_sigma(cos_val: float) -> float:
    """Exact Section 5.1 / Figure 13 decoder adaptation noise: sigma = sqrt(max(c, 1e-4)^(-2) - 1)."""
    c = float(cos_val)
    if not math.isfinite(c):
        c = 1e-4
    c_clamped = min(1.0, max(1e-4, c))
    val = (c_clamped ** -2.0) - 1.0
    return float(math.sqrt(max(0.0, val)))


def orthogonality_frobenius_error(Q: Any) -> float:
    """Compute exact ||Q @ Q.T - I_{d_tgt}||_F in FP32/FP64."""
    if torch is not None and isinstance(Q, torch.Tensor):
        qf = Q.detach().float()
        eye = torch.eye(qf.shape[0], dtype=qf.dtype, device=qf.device)
        return float(torch.linalg.norm(qf @ qf.T - eye, ord="fro").item())
    qf = _to_np_f32(Q).astype(np.float64)
    eye = np.eye(qf.shape[0], dtype=np.float64)
    return float(np.linalg.norm(qf @ qf.T - eye, ord="fro"))


def procrustes_free_parameters(d_src: int, d_tgt: int) -> int:
    """Exact Prop. 2 Stiefel manifold free parameters: d_src * d_tgt - d_tgt * (d_tgt + 1) / 2."""
    ds, dt = int(d_src), int(d_tgt)
    return max(0, ds * dt - (dt * (dt + 1)) // 2)


@dataclass
class ProcrustesRotationRecord:
    rotation_name: str
    source_modality: str
    target_hub_version: str
    d_src: int
    d_tgt: int
    Q: Any  # (d_tgt, d_src) torch.Tensor or np.ndarray in float32
    mu_x: Any  # (d_src,)
    mu_y: Any  # (d_tgt,)
    cos_val: float
    sigma_matched: float
    orthogonality_err_frob: float
    anchor_pairs_count: int
    free_params: int
    fit_ms: float
    created_at_utc: str
    schema: str = SCHEMA_PROCRUSTES_ROTATION_V1

    def summary(self) -> Dict[str, Any]:
        return {
            "schema": self.schema,
            "rotation_name": self.rotation_name,
            "source_modality": self.source_modality,
            "target_hub_version": self.target_hub_version,
            "d_src": int(self.d_src),
            "d_tgt": int(self.d_tgt),
            "cos_val": float(self.cos_val),
            "sigma_matched": float(self.sigma_matched),
            "orthogonality_err_frob": float(self.orthogonality_err_frob),
            "anchor_pairs_count": int(self.anchor_pairs_count),
            "free_params": int(self.free_params),
            "fit_ms": float(self.fit_ms),
            "created_at_utc": self.created_at_utc,
            "strict_orthogonal_verified": bool(self.orthogonality_err_frob < 1e-5),
            "production_anchor_band_met": bool(RECOMMENDED_ANCHOR_MIN <= self.anchor_pairs_count <= RECOMMENDED_ANCHOR_MAX),
        }


def fit_orthonormal_procrustes(
    X_src: Any,
    Y_tgt: Any,
    *,
    rotation_name: str = "vision_to_hub",
    source_modality: str = "dinov2_cls_mean_patch",
    target_hub_version: str = "platonic_hub/1",
) -> ProcrustesRotationRecord:
    """Exact orthonormal-row map Q (d_tgt x d_src) with Q @ Q.T == I_{d_tgt} (Prop. 2 / Sec. 5.1).

    Computes SVD in full FP32 (PyTorch on GPU/CPU when torch.Tensor is provided, else NumPy FP64->FP32).
    Never uses unconstrained linear maps or 2-layer MLPs.
    """
    t0 = time.perf_counter()
    use_torch = torch is not None and isinstance(X_src, torch.Tensor) and isinstance(Y_tgt, torch.Tensor)

    if use_torch:
        xf = X_src.detach().float()
        yf = Y_tgt.detach().float()
        if xf.ndim != 2 or yf.ndim != 2 or xf.shape[0] != yf.shape[0]:
            raise ValueError(f"Expected matching 2D anchor pairs, got {tuple(xf.shape)} vs {tuple(yf.shape)}")
        n_pairs, d_src = int(xf.shape[0]), int(xf.shape[1])
        d_tgt = int(yf.shape[1])
        if d_src < d_tgt:
            raise ValueError(f"Orthonormal-row Procrustes requires d_src >= d_tgt (got {d_src} < {d_tgt})")
        mu_x = xf.mean(dim=0, keepdim=True)
        mu_y = yf.mean(dim=0, keepdim=True)
        xc = torch.nn.functional.normalize(xf - mu_x, dim=-1, eps=1e-8)
        yc = torch.nn.functional.normalize(yf - mu_y, dim=-1, eps=1e-8)
        # Perform SVD in float64 for machine-precision orthogonality (||Q Q^T - I||_F ~ 1e-7 in FP32)
        cross = (yc.double().T @ xc.double())
        u, _, vt = torch.linalg.svd(cross, full_matrices=False)
        q_mat = (u @ vt).to(dtype=torch.float32, device=xf.device)
        proj = torch.nn.functional.normalize(xc @ q_mat.T, dim=-1, eps=1e-8)
        cos_val = float((proj * yc).sum(dim=-1).mean().item())
        frob_err = orthogonality_frobenius_error(q_mat)
        mu_x_out: Any = mu_x.squeeze(0)
        mu_y_out: Any = mu_y.squeeze(0)
        q_out: Any = q_mat
    else:
        xf = _to_np_f32(X_src).astype(np.float64)
        yf = _to_np_f32(Y_tgt).astype(np.float64)
        if xf.ndim != 2 or yf.ndim != 2 or xf.shape[0] != yf.shape[0]:
            raise ValueError(f"Expected matching 2D anchor pairs, got {xf.shape} vs {yf.shape}")
        n_pairs, d_src = int(xf.shape[0]), int(xf.shape[1])
        d_tgt = int(yf.shape[1])
        if d_src < d_tgt:
            raise ValueError(f"Orthonormal-row Procrustes requires d_src >= d_tgt (got {d_src} < {d_tgt})")
        mu_x = xf.mean(axis=0, keepdims=True)
        mu_y = yf.mean(axis=0, keepdims=True)
        xc_raw = xf - mu_x
        yc_raw = yf - mu_y
        xc = xc_raw / np.maximum(np.linalg.norm(xc_raw, axis=-1, keepdims=True), 1e-8)
        yc = yc_raw / np.maximum(np.linalg.norm(yc_raw, axis=-1, keepdims=True), 1e-8)
        u, _, vt = np.linalg.svd(yc.T @ xc, full_matrices=False)
        q_mat = (u @ vt).astype(np.float32)
        proj_raw = xc.astype(np.float32) @ q_mat.T
        proj = proj_raw / np.maximum(np.linalg.norm(proj_raw, axis=-1, keepdims=True), 1e-8)
        cos_val = float(np.mean(np.sum(proj * yc.astype(np.float32), axis=-1)))
        frob_err = orthogonality_frobenius_error(q_mat)
        mu_x_out = mu_x.squeeze(0).astype(np.float32)
        mu_y_out = mu_y.squeeze(0).astype(np.float32)
        q_out = q_mat

    sigma_matched = compute_matched_decoder_noise_sigma(cos_val)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return ProcrustesRotationRecord(
        rotation_name=str(rotation_name),
        source_modality=str(source_modality),
        target_hub_version=str(target_hub_version),
        d_src=d_src,
        d_tgt=d_tgt,
        Q=q_out,
        mu_x=mu_x_out,
        mu_y=mu_y_out,
        cos_val=cos_val,
        sigma_matched=sigma_matched,
        orthogonality_err_frob=frob_err,
        anchor_pairs_count=n_pairs,
        free_params=procrustes_free_parameters(d_src, d_tgt),
        fit_ms=round(elapsed_ms, 4),
        created_at_utc=_utc_now(),
    )


def apply_procrustes_rotation(
    x: Any,
    rec: ProcrustesRotationRecord,
    *,
    normalize_output: bool = True,
) -> Any:
    """Project vector(s) x (..., d_src) through strictly orthogonal Q into Platonic hub (..., d_tgt)."""
    if torch is not None and isinstance(x, torch.Tensor):
        q_t = rec.Q if isinstance(rec.Q, torch.Tensor) else torch.from_numpy(_to_np_f32(rec.Q))
        mx_t = rec.mu_x if isinstance(rec.mu_x, torch.Tensor) else torch.from_numpy(_to_np_f32(rec.mu_x))
        q_t = q_t.to(device=x.device, dtype=torch.float32)
        mx_t = mx_t.to(device=x.device, dtype=torch.float32)
        xc = torch.nn.functional.normalize(x.float() - mx_t, dim=-1, eps=1e-8)
        out = xc @ q_t.T
        if normalize_output:
            out = torch.nn.functional.normalize(out, dim=-1, eps=1e-8)
        return out.to(dtype=x.dtype)

    x_np = _to_np_f32(x)
    q_np = _to_np_f32(rec.Q)
    mx_np = _to_np_f32(rec.mu_x)
    xc_raw = x_np - mx_np
    xc = xc_raw / np.maximum(np.linalg.norm(xc_raw, axis=-1, keepdims=True), 1e-8)
    out = xc @ q_np.T
    if normalize_output:
        out = out / np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-8)
    return out.astype(np.float32)


def concat_unit_rms_features(*feats: Any) -> Any:
    """Rescale each encoder's CLS + mean-patch vector to unit RMS per coordinate before concat (Table 12)."""
    if not feats:
        raise ValueError("concat_unit_rms_features requires at least one feature tensor/array.")
    if torch is not None and isinstance(feats[0], torch.Tensor):
        scaled = []
        for f in feats:
            ft = f.float()
            rms = ft.pow(2).mean().sqrt().clamp_min(1e-8)
            scaled.append((ft / rms).to(dtype=f.dtype))
        return torch.cat(scaled, dim=-1)

    scaled_np = []
    for f in feats:
        fa = _to_np_f32(f)
        rms = float(np.sqrt(np.mean(np.square(fa))))
        rms = max(rms, 1e-8)
        scaled_np.append((fa / rms).astype(np.float32))
    return np.concatenate(scaled_np, axis=-1)


def mean_pool_causal_embeddings(
    hidden_states: Any,
    attention_mask: Optional[Any] = None,
    *,
    quantile_clip: float = 0.95,
) -> Any:
    """Immediate 0-cost fix for causal LLM embeddings (Page 23): mask-weighted mean pooling + 0.95-quantile
    absolute clipping + L2 normalization. Explicitly replaces last-token pooling (0.119 vs 0.061)."""
    q_val = min(0.9999, max(0.5, float(quantile_clip)))
    if torch is not None and isinstance(hidden_states, torch.Tensor):
        h = hidden_states.float()
        was_2d = h.ndim == 2
        if was_2d:
            h = h.unsqueeze(0)
        if attention_mask is not None:
            m = attention_mask.to(device=h.device, dtype=torch.float32)
            if m.ndim == 1:
                m = m.unsqueeze(0)
            m = m.unsqueeze(-1)
            denom = m.sum(dim=1).clamp_min(1.0)
            pooled = (h * m).sum(dim=1) / denom
        else:
            pooled = h.mean(dim=1)
        # 0.95-quantile absolute value clipping per sample
        thresh = torch.quantile(pooled.abs(), q_val, dim=-1, keepdim=True).clamp_min(1e-6)
        clipped = torch.clamp(pooled, min=-thresh, max=thresh)
        normed = torch.nn.functional.normalize(clipped, dim=-1, eps=1e-8)
        if was_2d:
            normed = normed.squeeze(0)
        return normed.to(dtype=hidden_states.dtype)

    h = _to_np_f32(hidden_states)
    was_2d = h.ndim == 2
    if was_2d:
        h = h[None, :, :]
    if attention_mask is not None:
        m = _to_np_f32(attention_mask)
        if m.ndim == 1:
            m = m[None, :]
        m = m[:, :, None]
        denom = np.maximum(m.sum(axis=1), 1.0)
        pooled = (h * m).sum(axis=1) / denom
    else:
        pooled = h.mean(axis=1)
    thresh = np.maximum(np.quantile(np.abs(pooled), q_val, axis=-1, keepdims=True), 1e-6)
    clipped = np.clip(pooled, -thresh, thresh)
    normed = clipped / np.maximum(np.linalg.norm(clipped, axis=-1, keepdims=True), 1e-8)
    if was_2d:
        normed = normed[0]
    return normed.astype(np.float32)


def inject_matched_noise(z: Any, cos_val: float, *, seed: Optional[int] = None) -> Tuple[Any, float]:
    """Inject exact Sec. 5.1 Gaussian noise sigma = sqrt(c^(-2) - 1) during text-only decoder adaptation."""
    sigma = compute_matched_decoder_noise_sigma(cos_val)
    if torch is not None and isinstance(z, torch.Tensor):
        gen = None
        if seed is not None:
            gen = torch.Generator(device=z.device).manual_seed(int(seed))
        eps = torch.randn(z.shape, dtype=torch.float32, device=z.device, generator=gen)
        noisy = z.float() + sigma * eps
        out = torch.nn.functional.normalize(noisy, dim=-1, eps=1e-8).to(dtype=z.dtype)
        return out, sigma

    za = _to_np_f32(z)
    rng = np.random.default_rng(seed)
    eps = rng.standard_normal(size=za.shape).astype(np.float32)
    noisy = za + sigma * eps
    out = noisy / np.maximum(np.linalg.norm(noisy, axis=-1, keepdims=True), 1e-8)
    return out.astype(np.float32), sigma


def _ngram_counter(text: str, max_n: int = 4) -> Counter:
    toks = _TOKEN_RE.findall(str(text or "").lower())
    c: Counter = Counter()
    for n in range(1, max_n + 1):
        if len(toks) < n:
            continue
        for i in range(len(toks) - n + 1):
            c[(n, tuple(toks[i : i + n]))] += 1
    return c


def _cider_like_similarity(c_a: Counter, c_b: Counter, idf: Dict[Any, float], max_n: int = 4) -> float:
    if not c_a or not c_b:
        return 0.0
    total = 0.0
    for n in range(1, max_n + 1):
        dot = 0.0
        na = 0.0
        nb = 0.0
        for k, va in c_a.items():
            if k[0] != n:
                continue
            wa = va * idf.get(k, 1.0)
            na += wa * wa
            vb = c_b.get(k, 0)
            if vb:
                wb = vb * idf.get(k, 1.0)
                dot += wa * wb
        for k, vb in c_b.items():
            if k[0] != n:
                continue
            wb = vb * idf.get(k, 1.0)
            nb += wb * wb
        if na > 0.0 and nb > 0.0:
            total += dot / math.sqrt(na * nb)
    return total / float(max_n)


def mbr_consensus_decode(candidates: Sequence[str], *, max_n: int = 4) -> Dict[str, Any]:
    """Reference-free Minimum Bayes Risk (MBR) n-gram consensus reranking across 16-32 samples (Table 10)."""
    clean = [str(c or "").strip() for c in candidates if str(c or "").strip()]
    if not clean:
        return {"ok": False, "best_text": "", "best_index": -1, "consensus_score": 0.0, "num_candidates": 0}
    if len(clean) == 1:
        return {"ok": True, "best_text": clean[0], "best_index": 0, "consensus_score": 1.0, "num_candidates": 1}

    counters = [_ngram_counter(c, max_n=max_n) for c in clean]
    df: Counter = Counter()
    for cnt in counters:
        for k in cnt.keys():
            df[k] += 1
    n_docs = float(len(clean))
    idf = {k: math.log((n_docs + 1.0) / (v + 1.0)) + 1.0 for k, v in df.items()}

    scores: List[float] = []
    for i in range(len(clean)):
        s = 0.0
        for j in range(len(clean)):
            if i == j:
                continue
            s += _cider_like_similarity(counters[i], counters[j], idf, max_n=max_n)
        scores.append(s / float(len(clean) - 1))

    best_idx = max(range(len(scores)), key=lambda idx: scores[idx])
    return {
        "ok": True,
        "best_text": clean[best_idx],
        "best_index": int(best_idx),
        "consensus_score": round(float(scores[best_idx]), 6),
        "mean_pool_score": round(float(sum(scores) / len(scores)), 6),
        "num_candidates": len(clean),
    }


def serialize_procrustes_payload(rec: ProcrustesRotationRecord, *, store_dtype: str = "float32") -> bytes:
    """Serialize Q + (mu_x, mu_y, cos_val, sigma_matched) deterministically without pickle."""
    q_np = _to_np_f32(rec.Q)
    mx_np = _to_np_f32(rec.mu_x)
    my_np = _to_np_f32(rec.mu_y)
    if store_dtype == "float16":
        q_bytes = q_np.astype(np.float16).tobytes()
        dt_tag = "float16"
    else:
        q_bytes = q_np.astype(np.float32).tobytes()
        dt_tag = "float32"
    doc = {
        "schema": SCHEMA_PROCRUSTES_ROTATION_V1,
        "rotation_name": rec.rotation_name,
        "source_modality": rec.source_modality,
        "target_hub_version": rec.target_hub_version,
        "d_src": int(rec.d_src),
        "d_tgt": int(rec.d_tgt),
        "store_dtype": dt_tag,
        "cos_val": float(rec.cos_val),
        "sigma_matched": float(rec.sigma_matched),
        "orthogonality_err_frob": float(rec.orthogonality_err_frob),
        "anchor_pairs_count": int(rec.anchor_pairs_count),
        "free_params": int(rec.free_params),
        "fit_ms": float(rec.fit_ms),
        "created_at_utc": rec.created_at_utc,
        "Q_b64": base64.b64encode(q_bytes).decode("ascii"),
        "mu_x_b64": base64.b64encode(mx_np.astype(np.float32).tobytes()).decode("ascii"),
        "mu_y_b64": base64.b64encode(my_np.astype(np.float32).tobytes()).decode("ascii"),
    }
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("utf-8")


def deserialize_procrustes_payload(raw_bytes: bytes) -> ProcrustesRotationRecord:
    """Deserialize Q + (mu_x, mu_y, cos_val, sigma_matched) safely with zero pickle."""
    if np is None:
        raise RuntimeError("NumPy is required to load Procrustes rotation payload.")
    doc = json.loads(raw_bytes.decode("utf-8"))
    if doc.get("schema") != SCHEMA_PROCRUSTES_ROTATION_V1:
        raise ValueError(f"Unsupported Procrustes schema: {doc.get('schema')!r}")
    d_src = int(doc["d_src"])
    d_tgt = int(doc["d_tgt"])
    dt = np.float16 if doc.get("store_dtype") == "float16" else np.float32
    q_arr = np.frombuffer(base64.b64decode(doc["Q_b64"]), dtype=dt).reshape((d_tgt, d_src)).astype(np.float32).copy()
    mx_arr = np.frombuffer(base64.b64decode(doc["mu_x_b64"]), dtype=np.float32).reshape((d_src,)).copy()
    my_arr = np.frombuffer(base64.b64decode(doc["mu_y_b64"]), dtype=np.float32).reshape((d_tgt,)).copy()
    return ProcrustesRotationRecord(
        rotation_name=str(doc["rotation_name"]),
        source_modality=str(doc["source_modality"]),
        target_hub_version=str(doc["target_hub_version"]),
        d_src=d_src,
        d_tgt=d_tgt,
        Q=q_arr,
        mu_x=mx_arr,
        mu_y=my_arr,
        cos_val=float(doc["cos_val"]),
        sigma_matched=float(doc["sigma_matched"]),
        orthogonality_err_frob=float(doc["orthogonality_err_frob"]),
        anchor_pairs_count=int(doc["anchor_pairs_count"]),
        free_params=int(doc["free_params"]),
        fit_ms=float(doc["fit_ms"]),
        created_at_utc=str(doc["created_at_utc"]),
    )


def save_procrustes_cartridge_gf256(
    rec: ProcrustesRotationRecord,
    out_dir: Path,
    *,
    stem: Optional[str] = None,
    confidential: bool = False,
) -> Dict[str, Any]:
    """Store Q + (mu_x, mu_y, cos_val, sigma_matched) inside a 1.000000x GF(2^8) FWSP cartridge (< 4 MiB)."""
    import helm_fwsp_neural_os as _FNOS

    raw_bytes = serialize_procrustes_payload(rec, store_dtype="float32")
    raw_sha = hashlib.sha256(raw_bytes).hexdigest()
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", rec.rotation_name).strip("_")[:48] or "rotation"
    asset_id = f"qrot_{safe_name}_{raw_sha[:12]}"
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    cart_stem = stem or f"fwsp_v22_{asset_id}"

    bank = _FNOS.FWSPNeuralAssetBank(
        tier="platonic_procrustes_q",
        block_keys=16,
        chunk_width=2048,
        codec_mode="gf256_mds",
        pre_codec="auto",
        parity_rows=2,
    )
    compiled = bank.compile_asset_fwsp_o4(
        asset_id=asset_id,
        title=f"Platonic Procrustes Q ({rec.rotation_name})",
        kind="procrustes_rotation",
        mime_type="application/json",
        raw_bytes=raw_bytes,
        provenance="HELM_FWSP_V22_PROCRUSTES_Q",
        enforce_widget_valve=False,
        confidential=bool(confidential),
    )
    recalled_b, rcpt = bank.recall_asset_fwsp(asset_id, run_valve_audit=False, use_torch_cuda=False)
    if not rcpt.bit_exact_match or recalled_b != raw_bytes:
        raise RuntimeError("GF(2^8) FWSP bit-exact recall verification failed for Procrustes Q cartridge.")
    saved = bank.save_cartridge(out_path, cart_stem)
    npz_bytes = int(saved["npz_bytes"])
    return {
        "ok": True,
        "schema": SCHEMA_PROCRUSTES_ROTATION_V1,
        "asset_id": asset_id,
        "rotation_name": rec.rotation_name,
        "npz_path": saved["npz_path"],
        "manifest_path": saved["manifest_path"],
        "raw_bytes": len(raw_bytes),
        "npz_bytes": npz_bytes,
        "under_4mib_gate_v11": bool(npz_bytes <= MAX_Q_CARTRIDGE_BYTES),
        "sha256": raw_sha,
        "bit_exact_match": True,
        "compile_ms": round(float(compiled.compile_ms), 4),
        "recall_ms": round(float(rcpt.fwsp_recall_ms), 4),
        "orthogonality_err_frob": float(rec.orthogonality_err_frob),
        "sigma_matched": float(rec.sigma_matched),
        "neural_file_address": f"neural://fwsp/gf256_mds/{asset_id}/{Path(saved['npz_path']).name}?kind=procrustes_q&d_src={rec.d_src}&d_tgt={rec.d_tgt}",
    }


def load_procrustes_cartridge_gf256(manifest_path: Path, asset_id: str) -> Tuple[ProcrustesRotationRecord, Dict[str, Any]]:
    """Load and SHA-256 verify a GF(2^8) FWSP Procrustes Q cartridge."""
    import helm_fwsp_neural_os as _FNOS

    bank = _FNOS.FWSPNeuralAssetBank.load_cartridge(Path(manifest_path))
    recalled_b, rcpt = bank.recall_asset_fwsp(asset_id, run_valve_audit=False, use_torch_cuda=False)
    if not rcpt.bit_exact_match:
        raise RuntimeError(f"Bit-exact recall mismatch for Procrustes Q cartridge '{asset_id}'")
    rec = deserialize_procrustes_payload(recalled_b)
    return rec, {
        "bit_exact_match": True,
        "recalled_sha256": rcpt.recalled_sha256,
        "fwsp_recall_ms": round(float(rcpt.fwsp_recall_ms), 4),
        "orthogonality_err_frob": orthogonality_frobenius_error(rec.Q),
    }
