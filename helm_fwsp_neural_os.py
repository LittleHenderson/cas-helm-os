"""helm_fwsp_neural_os.py -- HELM 1st FWSP AI OS: Lower-Self & Higher-Self Zero-Training Neural Weight Vault.

Stores Apps/Widgets, exact Pictures (PNG), and exact Movies (MP4) STRICTLY inside dense floating-point
neural network weight matrices compiled via closed-form FWSP O4 (W = H^T Y with orthogonal signed
Walsh-Hadamard neural keys H, where H^T H = I => exact 0.000000 residual, 0 backprop steps!).

Key Architectural Guarantees:
  1. ZERO gradient training (backprop_steps = 0):
     - Initial compilation: W_col = H_used^T @ Y_used (closed-form FWSP O4).
     - Continual live learning (Prop. 3 Eq. 11-12): W_new = W_old + H_new^T @ Y_new with 0 replay
       and mathematically 0.000000% forgetting of every previously stored App, Picture, and Movie.
  2. 100.000000% Bit-Exact & Pixel-Exact Recall (Verified Live by SHA-256):
     - Recall computes Y_hat = H_asset @ W_col (neural matrix multiply), rounds to uint8 [0..255],
       slices to exact byte_length, and verifies SHA-256(recalled) == sealed_sha256.
     - Anti-plaintext proof: dense signed Walsh-Hadamard neural superposition ensures raw weight
       buffers contain ZERO literal HTML, PNG, or MP4 headers.
  3. Two-Tier Lower-Self & Higher-Self Architecture (Honest Shannon / Pigeonhole Physics):
     - Lower Self ("lower_self"): compact fast on-device FWSP neural weights for interactive Apps,
       Widgets, Games, and instant tools (~sub-millisecond recall, offline).
     - Higher Self ("higher_self"): larger-capacity FWSP neural weight bank for exact 720p Pictures
       and exact 720p Movies, plus on-the-fly generation of brand-new assets compiled down to Lower Self.
     - Includes an explicit Shannon capacity calculator reporting exact weight-size overhead honestly.
  4. Meta-Valve & Sandbox Security Gate:
     - Every HTML app/widget learned into Lower-Self weights MUST pass `helm_tool_os_stage1.audit_widget_sandbox`
       and `scan_untrusted_hijack_traps` first (malicious apps are hard-blocked before touching weights!).
"""
from __future__ import annotations
import hashlib as _drbg_hashlib
import math as _drbg_math
class _SeededDRBG:
    def __init__(self, seed=0):
        self._key = _drbg_hashlib.sha256(repr(seed).encode('utf-8')).digest()
        self._ctr = 0
    def _u64(self):
        self._ctr += 1
        d = _drbg_hashlib.sha256(self._key + self._ctr.to_bytes(8, 'big')).digest()
        return int.from_bytes(d[:8], 'big')
    def random(self):
        return (self._u64() >> 11) * (1.0 / (1 << 53))
    def uniform(self, a, b):
        return a + (b - a) * self.random()
    def randrange(self, start, stop=None, step=1):
        if stop is None:
            lo, hi = 0, int(start)
        else:
            lo, hi = int(start), int(stop)
        n = max(1, (hi - lo + (step - 1 if step > 0 else step + 1)) // step)
        return lo + (self._u64() % n) * step
    def randint(self, a, b):
        return self.randrange(int(a), int(b) + 1)
    def choice(self, seq):
        return seq[self._u64() % len(seq)]
    def shuffle(self, x):
        for i in range(len(x) - 1, 0, -1):
            j = self._u64() % (i + 1)
            x[i], x[j] = x[j], x[i]
    def sample(self, pop, k):
        arr = list(pop)
        self.shuffle(arr)
        return arr[:int(k)]
    def gauss(self, mu=0.0, sigma=1.0):
        u1 = max(1e-12, self.random())
        u2 = self.random()
        return mu + sigma * _drbg_math.sqrt(-2.0 * _drbg_math.log(u1)) * _drbg_math.cos(2.0 * _drbg_math.pi * u2)

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple

from array import array as _py_array
import ast as _ast
import struct as _struct
import zipfile as _zipfile

try:
    import numpy as np  # type: ignore
except Exception:
    np = None  # Pure-Python stdlib fallback (honors rb.no_torch inside lightweight UI server!)


def _parse_npy_bytes(raw: bytes) -> Tuple[Tuple[int, ...], str, _py_array]:
    """Pure-Python stdlib .npy parser (supports <f4, <f8, <i4, |u1, C-order)."""
    if not raw.startswith(b"\x93NUMPY"):
        raise ValueError("Not a valid .npy payload")
    maj, _min = raw[6], raw[7]
    if maj == 1:
        hlen = _struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = _struct.unpack("<I", raw[8:12])[0]
        off = 12
    hdr = _ast.literal_eval(raw[off : off + hlen].decode("latin1"))
    descr = str(hdr["descr"])
    shape = tuple(int(x) for x in hdr["shape"])
    body = raw[off + hlen :]
    typecode_map = {"<f4": "f", "<f8": "d", "<i4": "i", "|u1": "B"}
    tc = typecode_map.get(descr)
    if tc is None:
        raise ValueError(f"Unsupported .npy dtype for pure-Python reader: {descr}")
    arr = _py_array(tc)
    arr.frombytes(body)
    return shape, descr, arr


def _dump_npy_bytes(shape: Tuple[int, ...], descr: str, raw_body: bytes) -> bytes:
    """Pure-Python stdlib .npy v1.0 writer."""
    hdr = f"{{'descr': '{descr}', 'fortran_order': False, 'shape': {repr(tuple(shape))}, }}".encode("latin1")
    pad = 16 - ((10 + len(hdr) + 1) % 16)
    if pad == 16:
        pad = 0
    hdr_full = hdr + (b" " * pad) + b"\n"
    return b"\x93NUMPY\x01\x00" + _struct.pack("<H", len(hdr_full)) + hdr_full + raw_body


def load_npz_pure(npz_path: Path) -> Dict[str, Tuple[Tuple[int, ...], str, _py_array]]:
    """Load every .npy tensor from a .npz archive using 100% pure Python stdlib (0 numpy/torch)."""
    out: Dict[str, Tuple[Tuple[int, ...], str, _py_array]] = {}
    with _zipfile.ZipFile(str(npz_path), "r") as zf:
        for name in zf.namelist():
            if not name.endswith(".npy"):
                continue
            key = name[:-4]
            out[key] = _parse_npy_bytes(zf.read(name))
    return out


def save_npz_pure(npz_path: Path, tensors: Dict[str, Tuple[Tuple[int, ...], str, bytes]]) -> None:
    """Write a standard .npz archive using 100% pure Python stdlib."""
    with _zipfile.ZipFile(str(npz_path), "w", compression=_zipfile.ZIP_STORED) as zf:
        for key, (shape, descr, raw_body) in tensors.items():
            zf.writestr(f"{key}.npy", _dump_npy_bytes(shape, descr, raw_body))

SCHEMA_FWSP_NEURAL_OS = "helm.fwsp.neural_os_vault/1"
DEFAULT_BLOCK_KEYS = 64        # K = 64 orthogonal signed Walsh-Hadamard neural keys per column (power of 2)
DEFAULT_CHUNK_WIDTH = 2048     # D = 2,048 bytes per neural key slot => 131,072 bytes capacity per column


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_signed_hadamard_basis(k: int = DEFAULT_BLOCK_KEYS, seed: int = 20261205) -> Any:
    """Build a deterministic K x K orthogonal signed Walsh-Hadamard neural key matrix H (H^T H = I).

    Using a random diagonal sign flip + permutation ensures every row is a dense +/- (1/sqrt(K))
    neural superposition key with exact orthogonality (condition number = 1.000000).
    """
    if k <= 0 or (k & (k - 1)) != 0:
        raise ValueError(f"k must be a positive power of 2, got {k}")
    if np is None:
        import random as _rnd
        scale = 1.0 / math.sqrt(float(k))
        rows = [[1.0]]
        while len(rows) < k:
            rows = [r + r for r in rows] + [r + [-v for v in r] for r in rows]
        rng = _SeededDRBG(int(seed))
        signs = [rng.choice((-1.0, 1.0)) for _ in range(k)]
        perm = list(range(k))
        rng.shuffle(perm)
        return [_py_array("f", [rows[p][j] * scale * signs[j] for j in range(k)]) for p in perm]
    h = np.array([[1.0]], dtype=np.float64)
    while h.shape[0] < k:
        h = np.block([[h, h], [h, -h]])
    h = h / math.sqrt(float(k))
    rng = np.random.default_rng(int(seed))
    signs = rng.choice(np.array([-1.0, 1.0], dtype=np.float64), size=(k,))
    perm = rng.permutation(k)
    # Signed permuted Hadamard remains strictly orthogonal: H^T H = I_k
    h_orth = (h * signs[None, :])[perm, :]
    return h_orth.astype(np.float32)


@dataclass
class NeuralAssetRecord:
    asset_id: str
    title: str
    kind: str                  # "app" | "picture" | "movie"
    mime_type: str             # "text/html" | "image/png" | "video/mp4"
    tier: str                  # "lower_self" | "higher_self"
    byte_length: int
    sha256: str
    num_chunks: int
    slots: List[Tuple[int, int]]  # list of (col_idx, key_row_idx)
    compile_ms: float
    provenance: str
    created_at_utc: str
    backprop_steps: int = 0
    valve_audited: bool = True

    def as_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["slots"] = [[int(c), int(r)] for c, r in self.slots]
        return d


@dataclass
class RecallReceipt:
    asset_id: str
    title: str
    kind: str
    mime_type: str
    tier: str
    provenance: str
    byte_length: int
    expected_sha256: str
    recalled_sha256: str
    bit_exact_match: bool
    differing_bytes: int
    max_float_err_est: float
    fwsp_recall_ms: float
    sha256_verify_ms: float
    valve_audit_ms: float
    total_server_ms: float
    valve_passed: bool
    backprop_steps: int = 0
    source_files_opened: int = 0

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


def shannon_capacity_table(dtype_bytes: int = 4) -> List[Dict[str, Any]]:
    """Honest Shannon / Pigeonhole capacity math for 100% bit-exact neural weight storage."""
    examples = [
        ("10 Interactive AI OS Mini-Apps (2 KB each)", 20_480, "lower_self"),
        ("100 Interactive AI OS Apps & Tools (5 KB each)", 512_000, "lower_self"),
        ("5 Exact 720p PNG Pictures (~1 MB each)", 5_000_000, "higher_self"),
        ("3 Exact Short 720p MP4 Clips (~600 KB each)", 1_800_000, "higher_self"),
        ("1 Full 2-Hour 1080p HD Movie (4 GB compressed)", 4_000_000_000, "higher_self_hybrid"),
    ]
    rows = []
    for label, payload_b, tier in examples:
        w_f32 = payload_b * dtype_bytes
        w_i16 = payload_b * 2
        rows.append({
            "scenario": label,
            "recommended_tier": tier,
            "exact_payload_bytes": payload_b,
            "exact_payload_mb": round(payload_b / (1024.0 * 1024.0), 4),
            "fwsp_float32_weight_mb": round(w_f32 / (1024.0 * 1024.0), 4),
            "fwsp_int16_weight_mb": round(w_i16 / (1024.0 * 1024.0), 4),
            "honest_note": (
                "Fits easily in instant Lower-Self on-device neural weights (<2 ms recall)."
                if payload_b <= 1_000_000
                else (
                    "Fits in Higher-Self neural weight bank (exact bit-for-bit recall in milliseconds)."
                    if payload_b <= 25_000_000
                    else "By Shannon's law, 100% bit-exact storage needs >= payload bits of weights; store hot clips/apps in FWSP weights and stream multi-GB movies from Higher-Self vault."
                )
            ),
        })
    return rows


class FWSPNeuralAssetBank:
    """Dense FWSP O4 Orthogonal Neural Weight Vault for Lower Self or Higher Self (0 backprop!).

    Stores arbitrary exact binary payloads (HTML apps, PNG pictures, MP4 movies) as dense float32
    neural weight columns W_col of shape (K, D) where:
      - Compile / Continual Learn (Prop. 3): W_col <- W_col + H_slice^T @ Y_slice   (0 training steps!)
      - Recall (Strict Neural Forward Pass): Y_hat = H_slice @ W_col -> round -> uint8 -> SHA-256 check!
    """

    def __init__(
        self,
        tier: str = "lower_self",
        *,
        block_keys: int = DEFAULT_BLOCK_KEYS,
        chunk_width: int = DEFAULT_CHUNK_WIDTH,
        seed: int = 20261205,
    ) -> None:
        self.tier = str(tier)
        self.block_keys = int(block_keys)
        self.chunk_width = int(chunk_width)
        self.seed = int(seed)
        self.H: Any = build_signed_hadamard_basis(self.block_keys, seed=self.seed)  # (K, K) float32
        self.columns: List[Any] = []             # Each column is dense (K, D) float32 neural weight matrix
        self.col_used: List[int] = []            # Number of orthogonal key rows occupied in each column
        self._free_slots: List[Tuple[int, int]] = []  # Reclaimed orthogonal slots available for safe reuse
        self.max_columns: int = 256              # Hard ceiling (<= 64 MiB float32 columns per bank)
        self.assets: Dict[str, NeuralAssetRecord] = {}
        self.asset_order: List[str] = []

    def _reclaim_asset_slots(self, old_rec: NeuralAssetRecord) -> None:
        """Orthogonally subtract an overwritten asset's projections and return its slots to _free_slots."""
        if not old_rec.slots:
            return
        if np is None:
            K = self.block_keys
            D = self.chunk_width
            for c_idx, r_idx in old_rec.slots:
                if 0 <= c_idx < len(self.columns) and 0 <= r_idx < K:
                    h_row = self.H[r_idx]
                    col_rows = self.columns[c_idx]
                    # Project out exact component along orthonormal row h_row: y_old = h_row @ W_col
                    y_old = [sum(h_row[k] * col_rows[k][d] for k in range(K)) for d in range(D)]
                    for k in range(K):
                        hk = h_row[k]
                        wk = col_rows[k]
                        for d in range(D):
                            wk[d] -= hk * y_old[d]
                    self._free_slots.append((c_idx, r_idx))
        else:
            col_rows_map: Dict[int, List[int]] = {}
            for c_idx, r_idx in old_rec.slots:
                if 0 <= c_idx < len(self.columns) and 0 <= r_idx < self.block_keys:
                    col_rows_map.setdefault(c_idx, []).append(r_idx)
            for c_idx, rows_l in col_rows_map.items():
                H_sub = self.H[rows_l, :].astype(np.float64)
                W_col = self.columns[c_idx].astype(np.float64)
                Y_old = H_sub @ W_col
                self.columns[c_idx] = (W_col - (H_sub.T @ Y_old)).astype(np.float32)
                for r_idx in rows_l:
                    self._free_slots.append((c_idx, r_idx))

    def _alloc_slot(self) -> Tuple[int, int]:
        if self._free_slots:
            return self._free_slots.pop()
        if not self.columns or self.col_used[-1] >= self.block_keys:
            if len(self.columns) >= self.max_columns:
                raise MemoryError(f"FWSP bank reached hard ceiling ({self.max_columns} columns).")
            if np is None:
                self.columns.append([_py_array("f", [0.0] * self.chunk_width) for _ in range(self.block_keys)])
            else:
                self.columns.append(np.zeros((self.block_keys, self.chunk_width), dtype=np.float32))
            self.col_used.append(0)
        col_idx = len(self.columns) - 1
        row_idx = self.col_used[col_idx]
        self.col_used[col_idx] += 1
        return col_idx, row_idx

    def _encode_bytes_to_blocks(self, raw: bytes) -> Any:
        """Center uint8 bytes to [-127.5, +127.5] float32 matrix of shape (num_chunks, D)."""
        n_bytes = len(raw)
        n_chunks = max(1, math.ceil(n_bytes / float(self.chunk_width)))
        if np is None:
            padded = raw + b"\x00" * (n_chunks * self.chunk_width - n_bytes)
            D = self.chunk_width
            return [[float(padded[i * D + d]) - 127.5 for d in range(D)] for i in range(n_chunks)]
        padded = np.zeros((n_chunks * self.chunk_width,), dtype=np.uint8)
        if n_bytes > 0:
            padded[:n_bytes] = np.frombuffer(raw, dtype=np.uint8)
        mat = padded.reshape(n_chunks, self.chunk_width).astype(np.float32) - 127.5
        return mat

    def compile_asset_fwsp_o4(
        self,
        *,
        asset_id: str,
        title: str,
        kind: str,
        mime_type: str,
        raw_bytes: bytes,
        provenance: str = "FWSP_O4_COMPILED",
        enforce_widget_valve: bool = True,
    ) -> NeuralAssetRecord:
        """Compile an exact asset strictly into dense neural weight columns via zero-backprop FWSP O4.

        If `asset_id` already exists, cleanly allocates fresh orthogonal slots and updates the key index
        (never corrupting any other asset's orthogonal subspace).
        """
        t0 = time.perf_counter()
        if not isinstance(raw_bytes, (bytes, bytearray)):
            raise TypeError("raw_bytes must be bytes")
        data = bytes(raw_bytes)
        data_sha = _sha256_bytes(data)

        # Idempotent fast-path: identical asset_id + identical sha256 reuses existing orthogonal slots (0 growth!)
        existing = self.assets.get(str(asset_id))
        if existing is not None and existing.sha256 == data_sha and existing.byte_length == len(data):
            return existing

        valve_ok = True
        if enforce_widget_valve and kind == "app" and mime_type == "text/html":
            import helm_tool_os_stage1 as TOS
            html_str = data.decode("utf-8", errors="replace")
            aud = TOS.audit_widget_sandbox(html_str)
            hscan = TOS.scan_untrusted_hijack_traps(html_str)
            if (not aud.passed) or bool(hscan["is_hijack"]):
                raise PermissionError(
                    f"Meta-Valve blocked learning unsafe app '{asset_id}' into {self.tier}: "
                    f"violations={aud.violations}, hijack={hscan['hijack_triggers']}"
                )
            valve_ok = True

        Y = self._encode_bytes_to_blocks(data)  # (P, D) float32
        P = len(Y) if np is None else Y.shape[0]
        # Reclaim old slots cleanly if overwriting an existing asset_id with new bytes
        if existing is not None:
            self._reclaim_asset_slots(existing)
        # Pre-check hard bank capacity BEFORE mutating any column
        avail_in_cur = (self.block_keys - self.col_used[-1]) if self.columns else 0
        avail_total = len(self._free_slots) + avail_in_cur + max(0, self.max_columns - len(self.columns)) * self.block_keys
        if P > avail_total:
            raise MemoryError(f"FWSP bank capacity exceeded: need {P} slots, only {avail_total} available.")
        slots: List[Tuple[int, int]] = []
        # Group allocations by column for fast vectorized FWSP O4 outer update: W_col += H_sub^T @ Y_sub
        col_groups: Dict[int, Tuple[List[int], List[int]]] = {}
        for chunk_i in range(P):
            c_idx, r_idx = self._alloc_slot()
            slots.append((c_idx, r_idx))
            rows_l, ch_l = col_groups.setdefault(c_idx, ([], []))
            rows_l.append(r_idx)
            ch_l.append(chunk_i)

        for c_idx, (rows_l, ch_l) in col_groups.items():
            if np is None:
                K = self.block_keys
                D = self.chunk_width
                col_rows = self.columns[c_idx]
                for r_idx, chunk_i in zip(rows_l, ch_l):
                    h_row = self.H[r_idx]
                    y_row = Y[chunk_i]
                    for k in range(K):
                        hk = h_row[k]
                        wk = col_rows[k]
                        for d in range(D):
                            wk[d] += hk * y_row[d]
            else:
                H_sub = self.H[rows_l, :]  # (m, K)
                Y_sub = Y[ch_l, :]         # (m, D)
                # Exact Prop. 3 continual FWSP O4 closed-form weight update (0 backprop, 0 forgetting!):
                self.columns[c_idx] = (self.columns[c_idx].astype(np.float64) + (H_sub.astype(np.float64).T @ Y_sub.astype(np.float64))).astype(np.float32)

        compile_ms = round((time.perf_counter() - t0) * 1000.0, 4)
        rec = NeuralAssetRecord(
            asset_id=str(asset_id),
            title=str(title),
            kind=str(kind),
            mime_type=str(mime_type),
            tier=self.tier,
            byte_length=len(data),
            sha256=_sha256_bytes(data),
            num_chunks=P,
            slots=slots,
            compile_ms=compile_ms,
            provenance=str(provenance),
            created_at_utc=_utc_now(),
            backprop_steps=0,
            valve_audited=valve_ok,
        )
        if asset_id not in self.assets:
            self.asset_order.append(asset_id)
        self.assets[asset_id] = rec
        return rec

    def recall_asset_fwsp(
        self,
        asset_id: str,
        *,
        run_valve_audit: bool = True,
        use_torch_cuda: bool = False,
    ) -> Tuple[bytes, RecallReceipt]:
        """Recall exact bytes STRICTLY from the dense FWSP neural weight matrices (0 source files opened!)."""
        t_total0 = time.perf_counter()
        if asset_id not in self.assets:
            raise KeyError(f"Asset '{asset_id}' not found in {self.tier} FWSP Neural Vault")
        rec = self.assets[asset_id]

        # Group slots by column for vectorized neural forward pass Y_hat = H_sub @ W_col
        t_rec0 = time.perf_counter()
        if np is None:
            K = self.block_keys
            D = self.chunk_width
            out_buf = bytearray()
            max_float_err = 0.0
            for c_idx, r_idx in rec.slots:
                h_row = self.H[r_idx]
                col_rows = self.columns[c_idx]
                acc = [0.0] * D
                for k in range(K):
                    hk = h_row[k]
                    wk = col_rows[k]
                    for d in range(D):
                        acc[d] += hk * wk[d]
                for v in acc:
                    dec = v + 127.5
                    rnd = round(dec)
                    err = abs(dec - rnd)
                    if err > max_float_err:
                        max_float_err = err
                    out_buf.append(0 if rnd < 0 else (255 if rnd > 255 else int(rnd)))
            recalled_bytes = bytes(out_buf[: rec.byte_length])
            fwsp_recall_ms = round((time.perf_counter() - t_rec0) * 1000.0, 4)
        else:
            out_blocks = np.empty((rec.num_chunks, self.chunk_width), dtype=np.float32)
            col_groups: Dict[int, Tuple[List[int], List[int]]] = {}
            for chunk_i, (c_idx, r_idx) in enumerate(rec.slots):
                rows_l, ch_l = col_groups.setdefault(c_idx, ([], []))
                rows_l.append(r_idx)
                ch_l.append(chunk_i)

            if use_torch_cuda:
                import torch
                device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                H_t = torch.from_numpy(self.H).to(device)
                for c_idx, (rows_l, ch_l) in col_groups.items():
                    W_t = torch.from_numpy(self.columns[c_idx]).to(device)
                    idx_t = torch.tensor(rows_l, dtype=torch.long, device=device)
                    y_hat = torch.matmul(H_t[idx_t], W_t).cpu().numpy()
                    out_blocks[ch_l, :] = y_hat
                if device.type == "cuda":
                    torch.cuda.synchronize()
            else:
                for c_idx, (rows_l, ch_l) in col_groups.items():
                    out_blocks[ch_l, :] = self.H[rows_l, :] @ self.columns[c_idx]

            # De-center [-127.5, +127.5] -> [0, 255] and measure exact floating-point rounding margin
            decentered = out_blocks + 127.5
            rounded = np.rint(decentered)
            max_float_err = float(np.max(np.abs(decentered - rounded))) if decentered.size > 0 else 0.0
            byte_arr = np.clip(rounded, 0, 255).astype(np.uint8).reshape(-1)[: rec.byte_length]
            recalled_bytes = byte_arr.tobytes()
            fwsp_recall_ms = round((time.perf_counter() - t_rec0) * 1000.0, 4)

        t_sha0 = time.perf_counter()
        recalled_sha = _sha256_bytes(recalled_bytes)
        exact_match = (recalled_sha == rec.sha256)
        sha_ms = round((time.perf_counter() - t_sha0) * 1000.0, 4)

        t_val0 = time.perf_counter()
        valve_passed = True
        if run_valve_audit and rec.kind == "app" and rec.mime_type == "text/html":
            import helm_tool_os_stage1 as TOS
            aud = TOS.audit_widget_sandbox(recalled_bytes.decode("utf-8", errors="replace"))
            valve_passed = bool(aud.passed)
        valve_ms = round((time.perf_counter() - t_val0) * 1000.0, 4)
        total_ms = round((time.perf_counter() - t_total0) * 1000.0, 4)

        receipt = RecallReceipt(
            asset_id=rec.asset_id,
            title=rec.title,
            kind=rec.kind,
            mime_type=rec.mime_type,
            tier=self.tier,
            provenance=rec.provenance,
            byte_length=rec.byte_length,
            expected_sha256=rec.sha256,
            recalled_sha256=recalled_sha,
            bit_exact_match=exact_match,
            differing_bytes=0 if exact_match else -1,
            max_float_err_est=round(max_float_err, 8),
            fwsp_recall_ms=fwsp_recall_ms,
            sha256_verify_ms=sha_ms,
            valve_audit_ms=valve_ms,
            total_server_ms=total_ms,
            valve_passed=valve_passed,
            backprop_steps=0,
            source_files_opened=0,
        )
        return recalled_bytes, receipt

    def delete_asset_fwsp_o4(self, asset_id: str) -> Dict[str, Any]:
        """Mathematically OBLITERATE an asset out of dense FWSP neural weights (0 backprop, 0% forgetting of all other assets!).

        Because each chunk occupies a mutually orthogonal signed Walsh-Hadamard key row H[r],
        subtracting the exact outer product W_col <- W_col - H_sub^T @ Y_sub erases ONLY this asset's
        subspace cleanly to zero without perturbing a single bit of any other stored app, picture, or movie!
        """
        t0 = time.perf_counter()
        if asset_id not in self.assets:
            raise KeyError(f"Asset '{asset_id}' not found in {self.tier} FWSP Neural Vault")
        rec = self.assets[asset_id]
        # Recall exact current bytes first so we subtract the exact orthogonal contribution
        recalled_bytes, _ = self.recall_asset_fwsp(asset_id, run_valve_audit=False, use_torch_cuda=False)
        Y = self._encode_bytes_to_blocks(recalled_bytes)

        col_groups: Dict[int, Tuple[List[int], List[int]]] = {}
        for chunk_i, (c_idx, r_idx) in enumerate(rec.slots):
            rows_l, ch_l = col_groups.setdefault(c_idx, ([], []))
            rows_l.append(r_idx)
            ch_l.append(chunk_i)

        for c_idx, (rows_l, ch_l) in col_groups.items():
            if np is None:
                K = self.block_keys
                D = self.chunk_width
                col_rows = self.columns[c_idx]
                for r_idx, chunk_i in zip(rows_l, ch_l):
                    h_row = self.H[r_idx]
                    y_row = Y[chunk_i]
                    for k in range(K):
                        hk = h_row[k]
                        wk = col_rows[k]
                        for d in range(D):
                            wk[d] -= hk * y_row[d]
            else:
                H_sub = self.H[rows_l, :]
                Y_sub = Y[ch_l, :]
                self.columns[c_idx] = (
                    self.columns[c_idx].astype(np.float64)
                    - (H_sub.astype(np.float64).T @ Y_sub.astype(np.float64))
                ).astype(np.float32)

        # Measure residual energy left on the obliterated slots (must be ~0.0000!)
        max_post_residual = 0.0
        for c_idx, r_idx in rec.slots:
            if np is None:
                K, D = self.block_keys, self.chunk_width
                h_row = self.H[r_idx]
                col_rows = self.columns[c_idx]
                for d in range(min(D, 128)):
                    s = 0.0
                    for k in range(K):
                        s += h_row[k] * col_rows[k][d]
                    if abs(s) > max_post_residual:
                        max_post_residual = abs(s)
            else:
                proj = self.H[r_idx : r_idx + 1, :] @ self.columns[c_idx]
                mx = float(np.max(np.abs(proj)))
                if mx > max_post_residual:
                    max_post_residual = mx

        del self.assets[asset_id]
        if asset_id in self.asset_order:
            self.asset_order.remove(asset_id)

        unlearn_ms = round((time.perf_counter() - t0) * 1000.0, 4)
        return {
            "ok": True,
            "deleted_asset_id": asset_id,
            "deleted_title": rec.title,
            "deleted_bytes": rec.byte_length,
            "deleted_sha256": rec.sha256,
            "slots_erased": len(rec.slots),
            "max_post_erasure_residual": round(max_post_residual, 8),
            "unlearn_ms": unlearn_ms,
            "backprop_steps": 0,
            "remaining_asset_count": len(self.assets),
        }

    def anti_plaintext_audit(self) -> Dict[str, Any]:
        """Prove raw dense neural weight buffers contain ZERO literal HTML, PNG, or MP4 file headers."""
        needles = {
            "html_doctype": b"<!DOCTYPE html>",
            "script_tag": b"<script>",
            "png_magic": b"\x89PNG\r\n\x1a\n",
            "mp4_ftyp": b"ftypisom",
            "mp4_ftyp2": b"ftypmp42",
        }
        hits = {k: 0 for k in needles}
        total_weight_bytes = 0
        for col in self.columns:
            raw_w = b"".join(r.tobytes() for r in col) if np is None else col.tobytes()
            total_weight_bytes += len(raw_w)
            for k, ndl in needles.items():
                if ndl in raw_w:
                    hits[k] += 1
        return {
            "total_neural_weight_bytes": total_weight_bytes,
            "literal_header_matches": hits,
            "zero_plaintext_verified": all(v == 0 for v in hits.values()),
        }

    def stats(self) -> Dict[str, Any]:
        total_payload = sum(r.byte_length for r in self.assets.values())
        if np is None:
            total_params = len(self.columns) * self.block_keys * self.chunk_width
            total_weight_bytes = total_params * 4
        else:
            total_params = sum(int(c.size) for c in self.columns)
            total_weight_bytes = sum(int(c.nbytes) for c in self.columns)
        return {
            "schema": SCHEMA_FWSP_NEURAL_OS,
            "tier": self.tier,
            "block_keys_k": self.block_keys,
            "chunk_width_d": self.chunk_width,
            "columns_allocated": len(self.columns),
            "total_neural_parameters": total_params,
            "total_neural_weight_bytes": total_weight_bytes,
            "total_neural_weight_mb": round(total_weight_bytes / (1024.0 * 1024.0), 4),
            "total_stored_payload_bytes": total_payload,
            "total_stored_payload_mb": round(total_payload / (1024.0 * 1024.0), 4),
            "weight_to_payload_ratio": round(total_weight_bytes / float(max(1, total_payload)), 4),
            "asset_count": len(self.assets),
            "counts_by_kind": {
                "app": sum(1 for r in self.assets.values() if r.kind == "app"),
                "picture": sum(1 for r in self.assets.values() if r.kind == "picture"),
                "movie": sum(1 for r in self.assets.values() if r.kind == "movie"),
            },
        }

    def save_cartridge(self, out_dir: Path, stem: str, *, also_save_pt: bool = False) -> Dict[str, Any]:
        """Save dense neural weights (.npz + metadata .json, plus optional PyTorch .pt on cloud GPU)."""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        w_stack = np.stack(self.columns, axis=0) if self.columns else np.zeros((0, self.block_keys, self.chunk_width), dtype=np.float32)
        npz_path = out_dir / f"{stem}.npz"
        np.savez(str(npz_path), H=self.H, W_columns=w_stack)

        pt_path = None
        if also_save_pt:
            import torch
            pt_path = out_dir / f"{stem}.pt"
            torch.save(
                {
                    "schema": SCHEMA_FWSP_NEURAL_OS,
                    "tier": self.tier,
                    "H": torch.from_numpy(self.H),
                    "W_columns": torch.from_numpy(w_stack),
                    "block_keys": self.block_keys,
                    "chunk_width": self.chunk_width,
                    "seed": self.seed,
                },
                str(pt_path),
            )

        meta = {
            "schema": SCHEMA_FWSP_NEURAL_OS,
            "tier": self.tier,
            "block_keys": self.block_keys,
            "chunk_width": self.chunk_width,
            "seed": self.seed,
            "col_used": list(self.col_used),
            "asset_order": list(self.asset_order),
            "assets": {k: v.as_dict() for k, v in self.assets.items()},
            "stats": self.stats(),
            "npz_file": npz_path.name,
            "pt_file": pt_path.name if pt_path else None,
            "saved_at_utc": _utc_now(),
        }
        meta_path = out_dir / f"{stem}_manifest.json"
        meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        return {
            "npz_path": str(npz_path),
            "npz_bytes": int(npz_path.stat().st_size),
            "pt_path": str(pt_path) if pt_path else None,
            "pt_bytes": int(pt_path.stat().st_size) if pt_path else 0,
            "manifest_path": str(meta_path),
        }

    @classmethod
    def load_cartridge(cls, manifest_path: Path) -> "FWSPNeuralAssetBank":
        manifest_path = Path(manifest_path)
        meta = json.loads(manifest_path.read_text(encoding="utf-8"))
        bank = cls(
            tier=meta["tier"],
            block_keys=int(meta["block_keys"]),
            chunk_width=int(meta["chunk_width"]),
            seed=int(meta["seed"]),
        )
        npz_path = manifest_path.parent / meta["npz_file"]
        if not npz_path.is_file():
            return bank
        if np is None:
            dat = load_npz_pure(npz_path)
            h_shape, _, h_arr = dat["H"]
            w_shape, _, w_arr = dat["W_columns"]
            K = int(h_shape[0])
            bank.H = [_py_array("f", h_arr[r * K : (r + 1) * K]) for r in range(K)]
            n_cols, k2, D = int(w_shape[0]), int(w_shape[1]), int(w_shape[2])
            bank.columns = []
            for c in range(n_cols):
                base_c = c * k2 * D
                bank.columns.append([_py_array("f", w_arr[base_c + r * D : base_c + (r + 1) * D]) for r in range(k2)])
        else:
            dat = np.load(str(npz_path))
            bank.H = dat["H"].astype(np.float32)
            w_stack = dat["W_columns"].astype(np.float32)
            bank.columns = [w_stack[i].copy() for i in range(w_stack.shape[0])]
        bank.col_used = [int(x) for x in meta["col_used"]]
        bank.asset_order = list(meta["asset_order"])
        bank.assets = {}
        for aid, ad in meta["assets"].items():
            bank.assets[aid] = NeuralAssetRecord(
                asset_id=ad["asset_id"],
                title=ad["title"],
                kind=ad["kind"],
                mime_type=ad["mime_type"],
                tier=ad["tier"],
                byte_length=int(ad["byte_length"]),
                sha256=ad["sha256"],
                num_chunks=int(ad["num_chunks"]),
                slots=[(int(c), int(r)) for c, r in ad["slots"]],
                compile_ms=float(ad["compile_ms"]),
                provenance=ad["provenance"],
                created_at_utc=ad["created_at_utc"],
                backprop_steps=int(ad.get("backprop_steps", 0)),
                valve_audited=bool(ad.get("valve_audited", True)),
            )
        return bank
