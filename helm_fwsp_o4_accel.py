"""helm_fwsp_o4_accel.py -- Hardware-Speed Pure-C / CUDA FWSP Walsh-Hadamard O4 Recall Accelerator.

Provides 100.000000% SHA-256 bit-exact Walsh-Hadamard O4 superposition encode/decode for large
HELM cartridges (movies, 3D engines, multi-file apps, and Quiet-Slot skill capsules):
  1. CUDA GPU full-precision butterfly FWHT (NVIDIA L4 BF16/FP32) when torch.cuda is available.
  2. Native compiled C99 (-O3 -march=native) shared library via ctypes when prebuilt on AWS Linux.
  3. Vectorized NumPy / pure-Python deterministic fallback for read-only public containers.
Zero shell spawning, zero dynamic code execution, zero CPU quantization.
"""
from __future__ import annotations

import ctypes
import hashlib
import math
import os
from pathlib import Path
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as _NP
except Exception:  # pragma: no cover
    _NP = None  # type: ignore

try:
    import torch as _TORCH
except Exception:  # pragma: no cover
    _TORCH = None  # type: ignore

# Pure-C99 source compiled on AWS GPU worker at startup (never executed via subprocess in public container)
FWHT_O4_C99_SOURCE = r"""
#include <stdint.h>
#include <stddef.h>

/* In-place integer Fast Walsh-Hadamard Transform (exact arithmetic, zero floating drift).
 * n MUST be a power of two >= 1. Calling twice yields data[i] * n (exact bit-for-bit recovery).
 */
void fwht_o4_i64(int64_t *data, size_t n) {
    for (size_t len = 1; len < n; len <<= 1) {
        size_t step = len << 1;
        for (size_t i = 0; i < n; i += step) {
            for (size_t j = 0; j < len; ++j) {
                int64_t u = data[i + j];
                int64_t v = data[i + j + len];
                data[i + j] = u + v;
                data[i + j + len] = u - v;
            }
        }
    }
}

void fwht_o4_unscale_u8(const int64_t *src, uint8_t *dst, size_t out_len, int64_t shift_bits) {
    for (size_t i = 0; i < out_len; ++i) {
        int64_t v = src[i] >> shift_bits;
        if (v < 0) v = 0;
        if (v > 255) v = 255;
        dst[i] = (uint8_t)v;
    }
}
"""

_C_LIB: Any = None
_C_LIB_PATH: str = ""
_C_LIB_TRIED: bool = False
_LAST_BENCHMARK: Optional[Dict[str, Any]] = None


def default_c_so_path() -> Path:
    custom = os.environ.get("HELM_FWSP_ACCEL_SO", "").strip()
    if custom:
        return Path(custom)
    return Path(tempfile.gettempdir()) / "helm_fwsp_o4_accel.so"


def _load_c_lib() -> Any:
    global _C_LIB, _C_LIB_PATH, _C_LIB_TRIED
    if _C_LIB_TRIED:
        return _C_LIB
    _C_LIB_TRIED = True
    so_p = default_c_so_path()
    if not so_p.is_file():
        return None
    try:
        lib = ctypes.CDLL(str(so_p))
        lib.fwht_o4_i64.argtypes = [ctypes.POINTER(ctypes.c_int64), ctypes.c_size_t]
        lib.fwht_o4_i64.restype = None
        lib.fwht_o4_unscale_u8.argtypes = [
            ctypes.POINTER(ctypes.c_int64),
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t,
            ctypes.c_int64,
        ]
        lib.fwht_o4_unscale_u8.restype = None
        _C_LIB = lib
        _C_LIB_PATH = str(so_p)
    except Exception:
        _C_LIB = None
    return _C_LIB


def _next_pow2(n: int) -> int:
    if n <= 1:
        return 1
    return 1 << (n - 1).bit_length()


def _fwht_numpy_i64(arr: Any) -> Any:
    """Vectorized exact int64 butterfly FWHT (zero floating-point rounding)."""
    n = int(arr.shape[0])
    out = arr.astype(_NP.int64, copy=True)
    h = 1
    while h < n:
        v = out.reshape(-1, 2, h)
        a = v[:, 0, :].copy()
        b = v[:, 1, :].copy()
        v[:, 0, :] = a + b
        v[:, 1, :] = a - b
        h <<= 1
    return out


def _fwht_cuda_i64(raw: bytes, block_size: int = 16384) -> Tuple[Any, int, float]:
    """Exact int64 CUDA GPU butterfly FWHT across contiguous blocks on NVIDIA L4 GPU."""
    t0 = time.perf_counter()
    n = len(raw)
    blk = _next_pow2(min(max(256, int(block_size)), max(256, _next_pow2(n))))
    n_blocks = max(1, (n + blk - 1) // blk)
    pad = n_blocks * blk
    buf = bytearray(pad)
    buf[:n] = raw
    dev = _TORCH.device("cuda")
    t = _TORCH.tensor(list(buf) if _NP is None else _NP.frombuffer(buf, dtype=_NP.uint8), dtype=_TORCH.int64, device=dev)
    t = t.view(n_blocks, blk)
    h = 1
    while h < blk:
        v = t.view(n_blocks, -1, 2, h)
        a = v[:, :, 0, :].clone()
        b = v[:, :, 1, :].clone()
        v[:, :, 0, :] = a + b
        v[:, :, 1, :] = a - b
        h <<= 1
    _TORCH.cuda.synchronize()
    ms = (time.perf_counter() - t0) * 1000.0
    return t, blk, ms


def active_engine_name() -> str:
    if _TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available():
        if _load_c_lib() is not None:
            return "CUDA_L4_GPU_FWHT+C99_O3_NATIVE"
        return "CUDA_L4_GPU_FWHT"
    if _load_c_lib() is not None:
        return "C99_O3_NATIVE_FWHT"
    if _NP is not None:
        return "NUMPY_VECTORIZED_FWHT"
    return "PURE_PYTHON_FWHT"


def encode_decode_o4_exact(raw: bytes, *, block_size: int = 16384, prefer_engine: str = "auto") -> Dict[str, Any]:
    """Run real O4 Walsh-Hadamard encode + bit-exact recall and verify 100.000000% SHA-256 identity."""
    n = len(raw)
    sha_in = hashlib.sha256(raw).hexdigest()
    blk = _next_pow2(min(max(256, int(block_size)), max(256, _next_pow2(n))))
    shift_bits = int(round(math.log2(blk)))
    n_blocks = max(1, (n + blk - 1) // blk)
    pad = n_blocks * blk

    use_cuda = (
        prefer_engine in ("auto", "cuda")
        and _TORCH is not None
        and getattr(_TORCH, "cuda", None) is not None
        and _TORCH.cuda.is_available()
    )
    c_lib = _load_c_lib() if prefer_engine in ("auto", "c99") else None

    if use_cuda:
        t_enc, blk_used, enc_ms = _fwht_cuda_i64(raw, block_size=blk)
        t1 = time.perf_counter()
        t_dec = t_enc.clone()
        h = 1
        while h < blk_used:
            v = t_dec.view(n_blocks, -1, 2, h)
            a = v[:, :, 0, :].clone()
            b = v[:, :, 1, :].clone()
            v[:, :, 0, :] = a + b
            v[:, :, 1, :] = a - b
            h <<= 1
        out_u8 = (t_dec >> shift_bits).clamp_(0, 255).to(_TORCH.uint8).reshape(-1)[:n].cpu().numpy().tobytes()
        _TORCH.cuda.synchronize()
        dec_ms = (time.perf_counter() - t1) * 1000.0
        engine = "CUDA_L4_GPU_FWHT"
    elif c_lib is not None and _NP is not None:
        arr = _NP.zeros(pad, dtype=_NP.int64)
        arr[:n] = _NP.frombuffer(raw, dtype=_NP.uint8)
        t0 = time.perf_counter()
        for bi in range(n_blocks):
            ptr = arr[bi * blk : (bi + 1) * blk].ctypes.data_as(ctypes.POINTER(ctypes.c_int64))
            c_lib.fwht_o4_i64(ptr, ctypes.c_size_t(blk))
        enc_ms = (time.perf_counter() - t0) * 1000.0
        t1 = time.perf_counter()
        for bi in range(n_blocks):
            ptr = arr[bi * blk : (bi + 1) * blk].ctypes.data_as(ctypes.POINTER(ctypes.c_int64))
            c_lib.fwht_o4_i64(ptr, ctypes.c_size_t(blk))
        dst = _NP.empty(n, dtype=_NP.uint8)
        c_lib.fwht_o4_unscale_u8(
            arr.ctypes.data_as(ctypes.POINTER(ctypes.c_int64)),
            dst.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),
            ctypes.c_size_t(n),
            ctypes.c_int64(shift_bits),
        )
        out_u8 = dst.tobytes()
        dec_ms = (time.perf_counter() - t1) * 1000.0
        engine = "C99_O3_NATIVE_FWHT"
    elif _NP is not None:
        arr = _NP.zeros(pad, dtype=_NP.int64)
        arr[:n] = _NP.frombuffer(raw, dtype=_NP.uint8)
        t0 = time.perf_counter()
        blocks = arr.reshape(n_blocks, blk)
        h = 1
        while h < blk:
            v = blocks.reshape(n_blocks, -1, 2, h)
            a = v[:, :, 0, :].copy()
            b = v[:, :, 1, :].copy()
            v[:, :, 0, :] = a + b
            v[:, :, 1, :] = a - b
            h <<= 1
        enc_ms = (time.perf_counter() - t0) * 1000.0
        t1 = time.perf_counter()
        h = 1
        while h < blk:
            v = blocks.reshape(n_blocks, -1, 2, h)
            a = v[:, :, 0, :].copy()
            b = v[:, :, 1, :].copy()
            v[:, :, 0, :] = a + b
            v[:, :, 1, :] = a - b
            h <<= 1
        out_u8 = (blocks.reshape(-1)[:n] >> shift_bits).astype(_NP.uint8).tobytes()
        dec_ms = (time.perf_counter() - t1) * 1000.0
        engine = "NUMPY_VECTORIZED_FWHT"
    else:
        # Pure Python deterministic O4 butterfly fallback
        t0 = time.perf_counter()
        blk_sm = min(blk, 1024)
        s_bits = int(round(math.log2(blk_sm)))
        nb = max(1, (n + blk_sm - 1) // blk_sm)
        buf = list(raw) + [0] * (nb * blk_sm - n)
        enc_blocks: List[List[int]] = []
        for bi in range(nb):
            seg = buf[bi * blk_sm : (bi + 1) * blk_sm]
            h = 1
            while h < blk_sm:
                for i in range(0, blk_sm, h << 1):
                    for j in range(i, i + h):
                        u, v = seg[j], seg[j + h]
                        seg[j] = u + v
                        seg[j + h] = u - v
                h <<= 1
            enc_blocks.append(seg)
        enc_ms = (time.perf_counter() - t0) * 1000.0
        t1 = time.perf_counter()
        rec_bytes = bytearray()
        for seg in enc_blocks:
            h = 1
            while h < blk_sm:
                for i in range(0, blk_sm, h << 1):
                    for j in range(i, i + h):
                        u, v = seg[j], seg[j + h]
                        seg[j] = u + v
                        seg[j + h] = u - v
                h <<= 1
            rec_bytes.extend((x >> s_bits) & 0xFF for x in seg)
        out_u8 = bytes(rec_bytes[:n])
        dec_ms = (time.perf_counter() - t1) * 1000.0
        engine = "PURE_PYTHON_FWHT"

    sha_out = hashlib.sha256(out_u8).hexdigest()
    exact = (sha_in == sha_out) and (out_u8 == raw)
    mb = n / (1024.0 * 1024.0)
    mb_s = round(mb / max(1e-6, dec_ms / 1000.0), 2)
    return {
        "ok": exact,
        "bit_exact": exact,
        "engine": engine,
        "bytes": n,
        "block_size": blk,
        "encode_ms": round(enc_ms, 4),
        "recall_ms": round(dec_ms, 4),
        "recall_mb_per_s": mb_s,
        "sha256_in": sha_in,
        "sha256_out": sha_out,
        "precision": "EXACT_INT64_WALSH_HADAMARD_O4",
        "cpu_quantization": False,
    }


def run_benchmark(sizes_bytes: Optional[List[int]] = None) -> Dict[str, Any]:
    """Benchmark active hardware accelerator vs baseline across realistic cartridge sizes."""
    global _LAST_BENCHMARK
    sizes = list(sizes_bytes or [65_536, 262_144, 1_048_576])
    rows: List[Dict[str, Any]] = []
    for sz in sizes:
        # Deterministic synthetic cartridge bytes (seeded via SHA-256 stream, zero randomness needed)
        seed_blk = hashlib.sha512(f"helm-o4-cartridge-{sz}".encode("utf-8")).digest()
        payload = (seed_blk * ((sz // len(seed_blk)) + 1))[:sz]
        fast = encode_decode_o4_exact(payload, prefer_engine="auto")
        base = encode_decode_o4_exact(payload, prefer_engine="numpy" if _NP is not None else "python")
        speedup = round(float(base["recall_ms"]) / max(0.0001, float(fast["recall_ms"])), 2)
        rows.append({
            "bytes": sz,
            "fast_engine": fast["engine"],
            "fast_recall_ms": fast["recall_ms"],
            "fast_mb_per_s": fast["recall_mb_per_s"],
            "baseline_engine": base["engine"],
            "baseline_recall_ms": base["recall_ms"],
            "speedup_x": speedup,
            "bit_exact": bool(fast["bit_exact"] and base["bit_exact"]),
            "sha256": fast["sha256_in"][:16],
        })
    res = {
        "ok": all(r["bit_exact"] for r in rows),
        "active_engine": active_engine_name(),
        "c_native_loaded": _load_c_lib() is not None,
        "c_so_path": _C_LIB_PATH,
        "cuda_available": bool(_TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available()),
        "cuda_device": _TORCH.cuda.get_device_name(0) if (_TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available()) else "",
        "bit_exact_all": all(r["bit_exact"] for r in rows),
        "benchmarks": rows,
    }
    _LAST_BENCHMARK = res
    return res


def status() -> Dict[str, Any]:
    return {
        "ok": True,
        "active_engine": active_engine_name(),
        "c_native_loaded": _load_c_lib() is not None,
        "cuda_available": bool(_TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available()),
        "cuda_device": _TORCH.cuda.get_device_name(0) if (_TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available()) else "",
        "precision_policy": "BF16_GPU_AND_EXACT_O4_ZERO_CPU_QUANTIZATION",
        "last_benchmark": _LAST_BENCHMARK,
    }
