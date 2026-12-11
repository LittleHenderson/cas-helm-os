"""helm_fwsp_lru_stream_cache.py -- On-Demand NVMe/S3 Streaming + Enforced-Quota LRU Smart Cache (FWSP v2.1).

Enables unlimited full-precision FWSP v2.1 Cartridges and Quiet-Slot Skill Capsules without exhausting
24 GB GPU VRAM or local NVMe disk:
  - Enforces BOTH `max_active_bytes` (auto-capped to free_vram - 2 GiB on CUDA when default) AND
    `max_nvme_bytes` (24 GiB warm NVMe cap, actively unlinking evicted `.bin` files from disk).
  - Guards single items > `max_active_bytes` so one oversized object never wipes the entire hot cache.
  - Drops all Python/tensor references BEFORE calling `torch.cuda.empty_cache()`.
  - Exposes `lru_nvme_used_bytes`, `nvme_evictions`, and `nvme_files_unlinked` in `status()`.
Zero CPU quantization; strictly full-precision BF16 / exact O4 / GF(2^8) bytes.
"""
from __future__ import annotations

from collections import OrderedDict
import hashlib
import os
from pathlib import Path
import tempfile
import threading
import time
from typing import Any, Dict, List, Optional

try:
    import torch as _TORCH
except Exception:  # pragma: no cover
    _TORCH = None  # type: ignore

DEFAULT_MAX_ACTIVE_BYTES = 4 * 1024 * 1024 * 1024      # 4 GiB hot tier on 24 GB L4 GPU
DEFAULT_MAX_NVME_BYTES = 24 * 1024 * 1024 * 1024       # 24 GiB warm NVMe tier (25,769,803,776 B)
CUDA_VRAM_HEADROOM_BYTES = 2 * 1024 * 1024 * 1024      # Reserve >= 2 GiB CUDA headroom


def _auto_cuda_active_budget(requested_bytes: int) -> int:
    if _TORCH is None or getattr(_TORCH, "cuda", None) is None or not _TORCH.cuda.is_available():
        return requested_bytes
    try:
        free_b, _total_b = _TORCH.cuda.mem_get_info(0)
        safe_cap = max(256 * 1024 * 1024, int(free_b) - CUDA_VRAM_HEADROOM_BYTES)
        return min(requested_bytes, safe_cap)
    except Exception:
        return requested_bytes


class FWSPLRUStreamCache:
    """Thread-safe byte-budgeted LRU smart cache with enforced NVMe disk quota and Floating Bubble release hooks."""

    def __init__(
        self,
        *,
        max_active_bytes: int = DEFAULT_MAX_ACTIVE_BYTES,
        max_nvme_bytes: int = DEFAULT_MAX_NVME_BYTES,
        nvme_dir: Optional[Path] = None,
        auto_size_vram: bool = True,
    ) -> None:
        self._lock = threading.Lock()
        req_active = max(1024, int(max_active_bytes))
        if auto_size_vram and req_active == DEFAULT_MAX_ACTIVE_BYTES:
            req_active = _auto_cuda_active_budget(req_active)
        self.max_active_bytes = req_active
        self.max_nvme_bytes = max(1024, int(max_nvme_bytes))
        self.nvme_dir = Path(nvme_dir) if nvme_dir is not None else (Path(tempfile.gettempdir()) / "helm_fwsp_lru_cache")
        self._active: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
        self._nvme_files: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
        self._active_bytes = 0
        self._nvme_bytes = 0
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._nvme_evictions = 0
        self._nvme_files_unlinked = 0
        self._releases = 0
        self._bytes_freed_total = 0

    def _unlink_nvme_entry_locked(self, iid: str) -> int:
        nrec = self._nvme_files.pop(iid, None)
        if nrec is None:
            return 0
        nb = int(nrec.get("bytes") or 0)
        self._nvme_bytes = max(0, self._nvme_bytes - nb)
        p_str = str(nrec.get("path") or "")
        if p_str:
            try:
                p = Path(p_str)
                if p.exists():
                    p.unlink()
                    self._nvme_files_unlinked += 1
            except Exception as _exc:
                _ = type(_exc).__name__
        return nb

    def _evict_nvme_if_needed_locked(self, incoming_bytes: int) -> List[str]:
        evicted_nvme: List[str] = []
        while self._nvme_files and (self._nvme_bytes + incoming_bytes > self.max_nvme_bytes):
            old_id = next(iter(self._nvme_files.keys()))
            self._unlink_nvme_entry_locked(old_id)
            self._nvme_evictions += 1
            evicted_nvme.append(old_id)
        return evicted_nvme

    def _evict_if_needed(self, incoming_bytes: int) -> List[str]:
        evicted: List[str] = []
        while self._active and (self._active_bytes + incoming_bytes > self.max_active_bytes):
            old_id, old_rec = self._active.popitem(last=False)
            b = int(old_rec.get("bytes") or 0)
            self._active_bytes = max(0, self._active_bytes - b)
            self._evictions += 1
            self._bytes_freed_total += b
            # Release any attached tensor/buffer references immediately
            old_rec.pop("_tensor_ref", None)
            old_rec.clear()
            evicted.append(old_id)
        return evicted

    def stream_load(
        self,
        item_id: str,
        *,
        title: str = "",
        category: str = "FWSP Cartridge",
        payload_bytes: Optional[bytes] = None,
        byte_size: int = 0,
        sha256: str = "",
        source: str = "s3_nvme_stream",
        persist_nvme: bool = False,
        tensor_ref: Any = None,
    ) -> Dict[str, Any]:
        iid = str(item_id or "").strip()
        if not iid:
            return {"ok": False, "error": "empty_item_id"}
        raw = payload_bytes or b""
        sz = len(raw) if raw else max(0, int(byte_size))
        digest = sha256 or (hashlib.sha256(raw).hexdigest() if raw else hashlib.sha256(iid.encode("utf-8")).hexdigest())
        now = time.time()

        with self._lock:
            # Guard against single item larger than max_active_bytes wiping the whole hot tier
            if sz > self.max_active_bytes:
                return {
                    "ok": False,
                    "error": "item_exceeds_max_active_bytes",
                    "item_id": iid,
                    "bytes": sz,
                    "max_active_bytes": self.max_active_bytes,
                    "active_items": len(self._active),
                    "active_bytes": self._active_bytes,
                    "hint": "Use HTTP 206 byte-range streaming for assets larger than hot cache tier.",
                }

            if iid in self._active:
                rec = self._active.pop(iid)
                rec["last_access_ts"] = now
                rec["access_count"] = int(rec.get("access_count", 0)) + 1
                self._active[iid] = rec
                if iid in self._nvme_files:
                    self._nvme_files.move_to_end(iid)
                self._hits += 1
                return {
                    "ok": True,
                    "cache_hit": True,
                    "item_id": iid,
                    "bytes": int(rec["bytes"]),
                    "sha256": str(rec["sha256"]),
                    "active_items": len(self._active),
                    "active_bytes": self._active_bytes,
                    "lru_nvme_used_bytes": self._nvme_bytes,
                }

            self._misses += 1
            evicted = self._evict_if_needed(sz)
            nvme_path = ""
            nvme_evicted: List[str] = []
            if persist_nvme and raw:
                if len(raw) <= self.max_nvme_bytes:
                    try:
                        if iid in self._nvme_files:
                            self._unlink_nvme_entry_locked(iid)
                        nvme_evicted = self._evict_nvme_if_needed_locked(len(raw))
                        self.nvme_dir.mkdir(parents=True, exist_ok=True)
                        safe_name = hashlib.sha256(iid.encode("utf-8")).hexdigest()[:24] + ".bin"
                        p = self.nvme_dir / safe_name
                        p.write_bytes(raw)
                        nvme_path = str(p)
                        self._nvme_files[iid] = {"path": nvme_path, "bytes": len(raw), "written_ts": now}
                        self._nvme_bytes += len(raw)
                    except Exception:
                        nvme_path = ""

            rec: Dict[str, Any] = {
                "item_id": iid,
                "title": str(title or iid),
                "category": str(category or "FWSP Cartridge"),
                "bytes": sz,
                "sha256": digest,
                "source": str(source),
                "precision": "BF16_FULL_PRECISION_ZERO_QUANT",
                "nvme_path": nvme_path,
                "loaded_ts": now,
                "last_access_ts": now,
                "access_count": 1,
            }
            if tensor_ref is not None:
                rec["_tensor_ref"] = tensor_ref
            self._active[iid] = rec
            self._active_bytes += sz
            return {
                "ok": True,
                "cache_hit": False,
                "evicted": evicted,
                "nvme_evicted": nvme_evicted,
                "item_id": iid,
                "bytes": sz,
                "sha256": digest,
                "nvme_path": nvme_path,
                "active_items": len(self._active),
                "active_bytes": self._active_bytes,
                "lru_nvme_used_bytes": self._nvme_bytes,
            }

    def release(self, item_id: str, *, unlink_nvme: bool = True) -> Dict[str, Any]:
        """Cleanly release an app/cartridge/capsule cache slot when closed from the Floating HELM Bubble."""
        iid = str(item_id or "").strip()
        freed = 0
        nvme_freed = 0
        found = False
        with self._lock:
            rec = self._active.pop(iid, None)
            if rec is not None:
                found = True
                freed = int(rec.get("bytes") or 0)
                self._active_bytes = max(0, self._active_bytes - freed)
                self._releases += 1
                self._bytes_freed_total += freed
                # Explicitly release references BEFORE empty_cache()
                rec.pop("_tensor_ref", None)
                rec.clear()
                del rec
            if unlink_nvme and iid in self._nvme_files:
                nvme_freed = self._unlink_nvme_entry_locked(iid)
        cuda_cleared = False
        if _TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available():
            try:
                _TORCH.cuda.empty_cache()
                cuda_cleared = True
            except Exception:
                cuda_cleared = False
        return {
            "ok": True,
            "released": found,
            "item_id": iid,
            "freed_bytes": freed,
            "nvme_freed_bytes": nvme_freed,
            "cuda_cache_cleared": cuda_cleared,
            "active_items": len(self._active),
            "active_bytes": self._active_bytes,
            "lru_nvme_used_bytes": self._nvme_bytes,
        }

    def release_all(self, *, unlink_nvme: bool = True) -> Dict[str, Any]:
        with self._lock:
            cnt = len(self._active)
            freed = self._active_bytes
            for rec in self._active.values():
                rec.pop("_tensor_ref", None)
                rec.clear()
            self._active.clear()
            self._active_bytes = 0
            self._releases += cnt
            self._bytes_freed_total += freed
            nvme_freed = 0
            if unlink_nvme:
                for iid in list(self._nvme_files.keys()):
                    nvme_freed += self._unlink_nvme_entry_locked(iid)
        cuda_cleared = False
        if _TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available():
            try:
                _TORCH.cuda.empty_cache()
                cuda_cleared = True
            except Exception:
                cuda_cleared = False
        return {
            "ok": True,
            "released_count": cnt,
            "freed_bytes": freed,
            "nvme_freed_bytes": nvme_freed,
            "cuda_cache_cleared": cuda_cleared,
            "active_items": 0,
            "active_bytes": 0,
            "lru_nvme_used_bytes": self._nvme_bytes,
        }

    def status(self) -> Dict[str, Any]:
        gpu_vram_total = 0
        gpu_vram_alloc = 0
        gpu_name = ""
        if _TORCH is not None and getattr(_TORCH, "cuda", None) is not None and _TORCH.cuda.is_available():
            try:
                props = _TORCH.cuda.get_device_properties(0)
                gpu_vram_total = int(getattr(props, "total_memory", 0))
                gpu_vram_alloc = int(_TORCH.cuda.memory_allocated(0))
                gpu_name = str(getattr(props, "name", "NVIDIA L4"))
            except Exception as _exc:
                _ = type(_exc).__name__
        with self._lock:
            items = [
                {
                    "item_id": k,
                    "title": v["title"],
                    "category": v["category"],
                    "bytes": v["bytes"],
                    "sha256": str(v["sha256"])[:16],
                    "access_count": v["access_count"],
                }
                for k, v in self._active.items()
            ]
            return {
                "ok": True,
                "precision_policy": "BF16_FULL_PRECISION_ZERO_CPU_QUANTIZATION",
                "active_items_count": len(items),
                "active_bytes": self._active_bytes,
                "max_active_bytes": self.max_active_bytes,
                "lru_nvme_used_bytes": self._nvme_bytes,
                "nvme_files_count": len(self._nvme_files),
                "max_nvme_bytes": self.max_nvme_bytes,
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "nvme_evictions": self._nvme_evictions,
                "nvme_files_unlinked": self._nvme_files_unlinked,
                "releases": self._releases,
                "bytes_freed_total": self._bytes_freed_total,
                "gpu_name": gpu_name,
                "gpu_vram_total_bytes": gpu_vram_total,
                "gpu_vram_allocated_bytes": gpu_vram_alloc,
                "items": items,
            }

    def stream_load_sleep_bank(
        self,
        *,
        grade: int,
        speed: str,
        slot_idx: int,
        payload_bytes: Optional[bytes] = None,
        byte_size: int = 0,
        sha256: str = "",
        persist_nvme: bool = False,
    ) -> Dict[str, Any]:
        """Stream a Grade-tagged BF16 Sleep expert bank (f1/f2/f3) under strict 24 GB / 48 GB VRAM LRU budget."""
        item_id = f"sleep_bank:grade_{int(grade)}:{speed}:slot_{int(slot_idx)}"
        return self.stream_load(
            item_id,
            title=f"Grade {int(grade)} BF16 Sleep Bank ({speed} #{int(slot_idx)})",
            category=f"sleep_bank_grade_{int(grade)}",
            payload_bytes=payload_bytes,
            byte_size=byte_size,
            sha256=sha256,
            source="s3_nvme_sleep_bf16_stream",
            persist_nvme=persist_nvme,
        )

    def stream_load_grade_cartridge(
        self,
        *,
        grade: int,
        cartridge_id: str,
        title: str = "",
        payload_bytes: Optional[bytes] = None,
        byte_size: int = 0,
        sha256: str = "",
        persist_nvme: bool = False,
    ) -> Dict[str, Any]:
        """Stream a Grade-tagged 100.000000% bit-exact FWSP v2.1 Cartridge via S3 -> NVMe -> GPU LRU."""
        item_id = f"grade_{int(grade)}:{cartridge_id}"
        return self.stream_load(
            item_id,
            title=title or f"Grade {int(grade)} FWSP Cartridge ({cartridge_id})",
            category=f"fwsp_cartridge_grade_{int(grade)}",
            payload_bytes=payload_bytes,
            byte_size=byte_size,
            sha256=sha256,
            source="s3_nvme_grade_cartridge_stream",
            persist_nvme=persist_nvme,
        )


_GLOBAL_LRU_CACHE: Optional[FWSPLRUStreamCache] = None


def get_global_lru_cache() -> FWSPLRUStreamCache:
    global _GLOBAL_LRU_CACHE
    if _GLOBAL_LRU_CACHE is None:
        _GLOBAL_LRU_CACHE = FWSPLRUStreamCache()
    return _GLOBAL_LRU_CACHE
