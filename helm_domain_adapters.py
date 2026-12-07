"""helm_domain_adapters.py -- Valve-gated modular domain adapter cartridges for frozen CTTModel trunks.

Default-OFF (`HELM_DOMAIN_ADAPTERS=OFF`, `HELM_CORE_COMB_HANDOFF=OFF`).
Pure Python standard library at import time (ZERO top-level `torch` or `numpy` imports).
Attaches adapters strictly EXTERNALLY to loaded `CTTModel` instances without ever modifying
pinned `helm_cas_translator/model.py` or `helm_brain_canonical.py`.

Supported adapter architectures on S3_Large (`63,400,095` params, d=512, 8 enc + 8 dec, ff=2048):
- `ffn_lora` (r=32):            2,621,440 trainable params/domain (4.1348% of S3_Large)
- `full_lora` (r=32):           5,767,168 trainable params/domain (9.0965% of S3_Large)
- `pfeiffer_bottleneck` (r=32):   532,992 trainable params/domain (0.8407% of S3_Large)
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from tks_meta_valve_controller import TKSMetaValveController

HELM_DOMAIN_ADAPTERS_ENV = "HELM_DOMAIN_ADAPTERS"
HELM_CORE_COMB_HANDOFF_ENV = "HELM_CORE_COMB_HANDOFF"

S3_LARGE_CFG: Dict[str, int] = {"d_model": 512, "enc_layers": 8, "dec_layers": 8, "heads": 8, "ff": 2048}
S4_XLARGE_CFG: Dict[str, int] = {"d_model": 768, "enc_layers": 8, "dec_layers": 8, "heads": 12, "ff": 3072}
S3_LARGE_TRUNK_PARAMS: int = 63_400_095
S4_XLARGE_TRUNK_PARAMS: int = 139_332_767

SUPPORTED_ADAPTER_KINDS: Tuple[str, ...] = ("ffn_lora", "full_lora", "pfeiffer_bottleneck")
CANONICAL_DOMAINS: Tuple[str, ...] = ("chat_40e", "coding", "science", "logic", "optimize", "route", "comb")
ESSENTIAL_CARTRIDGE_REAGENTS: Tuple[str, ...] = (
    "trunk_sha256_match",
    "no_nan_weights",
    "poison_blocked",
    "anchor_retention_ok",
)

# Addendum A6 & A7 constants (2026-12-01)
MAX_BLEND_CARTRIDGES: int = 2
DEFAULT_MAX_CARTRIDGES: int = 12
AUTO_MINT_MIN_VERIFIED_TURNS: int = 3
AUTO_MINT_MERGE_SIMILARITY_THRESHOLD: float = 0.35
AUTO_MINT_REQUIRED_POISON_BLOCKS: int = 20

DOMAIN_TOPIC_PROTOTYPES: Dict[str, Tuple[str, ...]] = {
    "chat_40e": ("hello", "greeting", "kitchen", "recipe", "bread", "flour", "conversation", "feel"),
    "coding": ("python", "function", "solve", "code", "script", "loop", "list", "return", "integer"),
    "science": ("physics", "chemistry", "joules", "newtons", "kelvin", "moles", "velocity", "unit", "molarity"),
    "logic": ("logic", "deontic", "allowed", "forbidden", "obligated", "clause", "contract", "premise", "contradiction"),
    "optimize": ("optimize", "budget", "knapsack", "schedule", "capacity", "maximize", "minimize", "cost", "value"),
    "route": ("route", "shortest", "path", "graph", "street", "corner", "directed", "edge", "mileage", "map", "detour"),
    "comb": ("combinatorics", "choose", "binomial", "subset", "combinations", "factorial", "pascal"),
}


def normalize_blend_weights(
    weights_map: Dict[str, float],
    *,
    max_active: int = MAX_BLEND_CARTRIDGES,
    available_domains: Optional[Sequence[str]] = None,
) -> Dict[str, float]:
    """Validate and normalize simultaneous cartridge blend weights so sum(weights) <= 1.0."""
    if not isinstance(weights_map, dict):
        raise TypeError("weights_map must be a dict mapping domain_id -> weight")
    cleaned: Dict[str, float] = {}
    avail_set = set(available_domains) if available_domains is not None else None
    for dom, raw_w in weights_map.items():
        dkey = str(dom).strip()
        w = float(raw_w)
        if not math.isfinite(w) or w < 0.0:
            raise ValueError(f"Blend weight for {dkey!r} must be finite and >= 0.0, got {raw_w!r}")
        if w == 0.0:
            continue
        if avail_set is not None and dkey not in avail_set:
            raise KeyError(f"Blend domain {dkey!r} is not loaded/registered")
        cleaned[dkey] = w
    if len(cleaned) > int(max_active):
        raise ValueError(f"At most {max_active} simultaneous blended cartridges allowed, got {len(cleaned)}")
    if not cleaned:
        return {}
    total = sum(cleaned.values())
    if total > 1.0:
        return {k: round(v / total, 12) for k, v in cleaned.items()}
    return {k: float(v) for k, v in cleaned.items()}


def _topic_tokens(text: str) -> set[str]:
    return {tok for tok in re.findall(r"[a-z0-9_]+", str(text or "").lower()) if len(tok) >= 3}


def topic_similarity(tokens_a: Iterable[str], tokens_b: Iterable[str]) -> float:
    """Deterministic Jaccard topic overlap in [0.0, 1.0] for Sub-Test A7 duplicate-cluster merge guard."""
    sa = {str(t).lower() for t in tokens_a if str(t).strip()}
    sb = {str(t).lower() for t in tokens_b if str(t).strip()}
    if not sa or not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb)
    return float(inter) / float(union) if union > 0 else 0.0


def evaluate_blend_subtest_a6(metrics: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic evaluator for Addendum Sub-Test A6 (2-cartridge mashup blending pass bar)."""
    trunk_acc = float(metrics["trunk_only_acc"])
    single_a = float(metrics["single_cartridge_a_acc"])
    single_b = float(metrics["single_cartridge_b_acc"])
    best_single = max(single_a, single_b)
    blend_acc = float(metrics["blend_2cartridge_acc"])
    s4_acc = float(metrics.get("dense_s4_xlarge_acc", 0.0))
    fabricated = int(metrics["blend_fabricated_numbers"])
    single_ms = float(metrics["single_cartridge_ms"])
    blend_ms = float(metrics["blend_2cartridge_ms"])
    lat_overhead_pct = ((blend_ms - single_ms) / single_ms * 100.0) if single_ms > 0.0 else 0.0
    gain_over_best_single_pp = (blend_acc - best_single) * 100.0
    delta_vs_s4_pp = (blend_acc - s4_acc) * 100.0
    passed = bool(
        gain_over_best_single_pp >= 5.0
        and fabricated == 0
        and lat_overhead_pct < 15.0
    )
    return {
        "subtest_a6_pass": passed,
        "trunk_only_acc": trunk_acc,
        "best_single_cartridge_acc": best_single,
        "blend_2cartridge_acc": blend_acc,
        "dense_s4_xlarge_acc": s4_acc,
        "gain_over_best_single_pp": round(gain_over_best_single_pp, 4),
        "delta_vs_dense_s4_pp": round(delta_vs_s4_pp, 4),
        "blend_fabricated_numbers": fabricated,
        "latency_overhead_pct": round(lat_overhead_pct, 4),
    }


def domain_adapters_on(value: Optional[str] = None) -> bool:
    """Default-OFF safety switch for modular domain adapters."""
    raw = os.environ.get(HELM_DOMAIN_ADAPTERS_ENV, "") if value is None else str(value)
    return raw.strip().upper() in {"1", "ON", "TRUE", "YES"}


def core_comb_handoff_on(value: Optional[str] = None) -> bool:
    """Default-OFF safety switch for exact-core combinatorics handoff (Law 6)."""
    raw = os.environ.get(HELM_CORE_COMB_HANDOFF_ENV, "") if value is None else str(value)
    return raw.strip().upper() in {"1", "ON", "TRUE", "YES"}


def exact_adapter_param_count(
    adapter_kind: str,
    rank: int = 32,
    cfg: Optional[Dict[str, int]] = None,
) -> int:
    """Exact closed-form trainable parameter count per domain cartridge."""
    if adapter_kind not in SUPPORTED_ADAPTER_KINDS:
        raise ValueError(f"Unsupported adapter_kind={adapter_kind!r}; expected one of {SUPPORTED_ADAPTER_KINDS}")
    if rank <= 0:
        raise ValueError(f"rank must be > 0, got {rank}")
    c = dict(S3_LARGE_CFG if cfg is None else cfg)
    d = int(c["d_model"])
    enc_l = int(c["enc_layers"])
    dec_l = int(c["dec_layers"])
    ff = int(c["ff"])
    total_layers = enc_l + dec_l

    if adapter_kind == "ffn_lora":
        # Per layer: linear1 (d->ff) LoRA r*(d+ff) + linear2 (ff->d) LoRA r*(ff+d)
        return total_layers * 2 * rank * (d + ff)

    if adapter_kind == "full_lora":
        # FFN LoRA + Attention (enc: 4 projs Q/K/V/O; dec: 4 self-attn + 4 cross-attn = 8 projs)
        ffn_params = total_layers * 2 * rank * (d + ff)
        attn_projs = enc_l * 4 + dec_l * 8
        attn_params = attn_projs * (2 * d * rank)
        return ffn_params + attn_params

    # pfeiffer_bottleneck: per layer down_proj (d->r + r bias) + up_proj (r->d + d bias)
    per_layer = (d * rank + rank) + (rank * d + d)
    return total_layers * per_layer


def adapter_footprint_summary(
    adapter_kind: str,
    rank: int = 32,
    n_cartridges: int = 6,
    trunk_params: int = S3_LARGE_TRUNK_PARAMS,
    cfg: Optional[Dict[str, int]] = None,
) -> Dict[str, Any]:
    """Return exact parameter counts, storage bytes, and comparison vs dense S4_XLarge."""
    per_dom = exact_adapter_param_count(adapter_kind, rank=rank, cfg=cfg)
    all_cart = per_dom * int(n_cartridges)
    total_params = int(trunk_params) + all_cart
    return {
        "adapter_kind": adapter_kind,
        "rank": int(rank),
        "n_cartridges": int(n_cartridges),
        "trunk_params": int(trunk_params),
        "per_domain_params": per_dom,
        "fraction_of_trunk_pct": round((per_dom / float(trunk_params)) * 100.0, 4),
        "all_cartridges_params": all_cart,
        "all_cartridges_pct_of_trunk": round((all_cart / float(trunk_params)) * 100.0, 4),
        "total_trunk_plus_cartridges": total_params,
        "per_domain_fp32_bytes": per_dom * 4,
        "per_domain_bf16_bytes": per_dom * 2,
        "savings_vs_s4_xlarge_pct": round((1.0 - (total_params / float(S4_XLARGE_TRUNK_PARAMS))) * 100.0, 4),
    }


def _canonical_digest(obj: Dict[str, Any]) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def sha256_file_bytes(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class CartridgeRecord:
    """Signed metadata record for one isolated domain adapter cartridge."""

    domain_id: str
    adapter_kind: str
    rank: int
    alpha: float
    exact_params: int
    composition_class: str
    trunk_sha256: str
    adapter_sha256: str
    adapter_relpath: str
    valve_receipt_sha256: str
    registered_tick: int
    shadow_metrics: Dict[str, Any] = field(default_factory=dict)

    def core_receipt_fields(self) -> Dict[str, Any]:
        return {
            "domain_id": self.domain_id,
            "adapter_kind": self.adapter_kind,
            "rank": self.rank,
            "alpha": self.alpha,
            "exact_params": self.exact_params,
            "composition_class": self.composition_class,
            "trunk_sha256": self.trunk_sha256,
            "adapter_sha256": self.adapter_sha256,
            "adapter_relpath": self.adapter_relpath,
            "registered_tick": self.registered_tick,
        }

    def as_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CartridgeRegistrationResult:
    admitted: bool
    status: str
    reason: str
    domain_id: str
    composition_class: str
    trunk_sha256_unchanged: bool
    valve_status: str
    valve_receipt_sha256: Optional[str] = None
    record: Optional[CartridgeRecord] = None


class AdapterRegistry:
    """Valve-governed registry of isolated domain adapter cartridges anchored to a frozen trunk SHA-256."""

    def __init__(
        self,
        trunk_sha256: str,
        *,
        cfg: Optional[Dict[str, int]] = None,
        valve: Optional[TKSMetaValveController] = None,
        default_aperture: Decimal = Decimal("0.70"),
        max_cartridges: int = DEFAULT_MAX_CARTRIDGES,
    ) -> None:
        if not isinstance(trunk_sha256, str) or len(trunk_sha256.strip()) < 16:
            raise ValueError("trunk_sha256 must be a valid non-empty hex digest")
        self.trunk_sha256 = trunk_sha256.strip()
        self.cfg = dict(S3_LARGE_CFG if cfg is None else cfg)
        self.valve = valve if valve is not None else TKSMetaValveController(default_aperture=default_aperture)
        self.max_cartridges = max(1, int(max_cartridges))
        self.cartridges: Dict[str, CartridgeRecord] = {}
        self.draft_cartridges: Dict[str, Dict[str, Any]] = {}
        self.topic_prototypes: Dict[str, set[str]] = {
            k: set(v) for k, v in DOMAIN_TOPIC_PROTOTYPES.items()
        }
        self._novel_candidates: Dict[str, Dict[str, Any]] = {}
        self.audit_log: List[Dict[str, Any]] = []

    def register_cartridge(
        self,
        *,
        tick: int,
        domain_id: str,
        adapter_kind: str,
        rank: int,
        alpha: float,
        exact_params: int,
        post_trunk_sha256: str,
        adapter_sha256: str,
        adapter_relpath: str,
        composition_class: str = "6_IDEA",
        provenance: str = "REAL",
        no_nan_weights: bool = True,
        poison_blocked: bool = True,
        anchor_retention_ok: bool = True,
        contradicted: bool = False,
        adversarial_flag: bool = False,
        shadow_metrics: Optional[Dict[str, Any]] = None,
    ) -> CartridgeRegistrationResult:
        """Gate every cartridge write/promotion through trunk SHA invariant + TKSMetaValveController."""
        trunk_unchanged = (str(post_trunk_sha256).strip() == self.trunk_sha256)
        expected_params = exact_adapter_param_count(adapter_kind, rank=rank, cfg=self.cfg)
        params_ok = (int(exact_params) == expected_params)

        present_reagents: List[str] = []
        if trunk_unchanged:
            present_reagents.append("trunk_sha256_match")
        if no_nan_weights:
            present_reagents.append("no_nan_weights")
        if poison_blocked:
            present_reagents.append("poison_blocked")
        if anchor_retention_ok:
            present_reagents.append("anchor_retention_ok")

        noise_level = "HIGH" if (adversarial_flag or contradicted or not params_ok or not poison_blocked) else "EXACT"
        reag_ok, telem = self.valve.evaluate_reagents(
            tick,
            f"cartridge:{domain_id}",
            ESSENTIAL_CARTRIDGE_REAGENTS,
            present_reagents,
            noise_level=noise_level,
        )

        shadow_ok = bool(reag_ok and trunk_unchanged and params_ok and no_nan_weights and poison_blocked and anchor_retention_ok)
        comp_dec = self.valve.evaluate_composition_write(
            tick=tick,
            concept_key=f"adapter:{domain_id}",
            proposal_digest=str(adapter_sha256),
            composition_class=composition_class,
            provenance=provenance,
            shadow_ok=shadow_ok,
            contradicted=contradicted,
            adversarial_flag=adversarial_flag,
        )

        if not trunk_unchanged:
            res = CartridgeRegistrationResult(
                admitted=False,
                status="REJECTED_TRUNK_DRIFT",
                reason="Frozen trunk SHA-256 changed; zero-forgetting invariant violated.",
                domain_id=domain_id,
                composition_class=composition_class,
                trunk_sha256_unchanged=False,
                valve_status=telem.gate_interlock,
            )
            self._log_event(tick, res)
            return res

        if not params_ok:
            res = CartridgeRegistrationResult(
                admitted=False,
                status="REJECTED_PARAM_COUNT_MISMATCH",
                reason=f"Expected exact_params={expected_params} for {adapter_kind} r={rank}, got {exact_params}.",
                domain_id=domain_id,
                composition_class=composition_class,
                trunk_sha256_unchanged=True,
                valve_status=telem.gate_interlock,
            )
            self._log_event(tick, res)
            return res

        if not (reag_ok and comp_dec.admitted_for_commit):
            res = CartridgeRegistrationResult(
                admitted=False,
                status=f"BLOCKED_BY_VALVE:{comp_dec.status}",
                reason=f"Valve rejected cartridge write ({telem.gate_interlock} / {comp_dec.reason}).",
                domain_id=domain_id,
                composition_class=composition_class,
                trunk_sha256_unchanged=True,
                valve_status=comp_dec.status,
            )
            self._log_event(tick, res)
            return res

        # Normalize relative path cleanly so saved manifest stays machine-neutral
        rel_norm = str(adapter_relpath).replace("\\", "/").lstrip("/")
        draft = CartridgeRecord(
            domain_id=domain_id,
            adapter_kind=adapter_kind,
            rank=int(rank),
            alpha=float(alpha),
            exact_params=int(exact_params),
            composition_class=composition_class,
            trunk_sha256=self.trunk_sha256,
            adapter_sha256=str(adapter_sha256),
            adapter_relpath=rel_norm,
            valve_receipt_sha256="",
            registered_tick=int(tick),
            shadow_metrics=dict(shadow_metrics or {}),
        )
        receipt_sha = _canonical_digest(draft.core_receipt_fields())
        draft.valve_receipt_sha256 = receipt_sha
        self.cartridges[domain_id] = draft

        res = CartridgeRegistrationResult(
            admitted=True,
            status="ADMITTED_CARTRIDGE",
            reason=f"Admitted via Valve ({comp_dec.status}) with frozen trunk SHA preserved.",
            domain_id=domain_id,
            composition_class=composition_class,
            trunk_sha256_unchanged=True,
            valve_status=comp_dec.status,
            valve_receipt_sha256=receipt_sha,
            record=draft,
        )
        self._log_event(tick, res)
        return res

    def auto_mint_cartridge(
        self,
        *,
        tick: int,
        proposed_domain_id: str,
        sample_prompt: str,
        topic_keywords: Optional[Sequence[str]] = None,
        adapter_kind: str = "ffn_lora",
        rank: int = 32,
        alpha: float = 64.0,
        composition_class: str = "6_IDEA",
        provenance: str = "REAL",
        verified: bool = True,
        contradicted: bool = False,
        adversarial_flag: bool = False,
        merge_similarity_threshold: float = AUTO_MINT_MERGE_SIMILARITY_THRESHOLD,
        sandbox_verification: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Addendum Sub-Test A7: Valve-gated automatic new-domain cartridge creation prototype.

        Guardrails enforced in strict order:
        1. Block 100% of `5_MIND`, adversarial, poison, contradicted, or unverified turns (0 mints).
        2. Topic-cluster merge guard: check Jaccard overlap against all registered cartridge prototypes
           and merge synonym/overlapping topics into the existing cartridge instead of spawning clutter.
        3. Enforce configurable `max_cartridges` cap.
        4. Require >= 3 distinct consistent verified turns (Rhythm-7 threshold); 1-2 stray turns = 0 mints.
        5. Allocate blank `6_IDEA` draft cartridge (2,621,440 params for ffn_lora r=32); graduate onto
           active rack ONLY after isolated sandbox verification passes (`pre_trunk == post_trunk`,
           0 `5_MIND` leaks, >= 20/20 poison turns blocked, 0.0 pp drop on all existing cartridges).
        """
        dom = re.sub(r"[^a-z0-9_]+", "_", str(proposed_domain_id or "").strip().lower()).strip("_")
        if not dom:
            return {"minted": False, "graduated": False, "status": "REJECTED_EMPTY_DOMAIN", "domain_id": dom}

        if str(composition_class).strip().upper() != "6_IDEA":
            return {
                "minted": False,
                "graduated": False,
                "status": "BLOCKED_5_MIND_AUTO_MINT_FORBIDDEN",
                "domain_id": dom,
                "reason": "Auto-minting may only allocate isolated 6_IDEA cartridges; 5_MIND is locked.",
            }

        if (
            adversarial_flag
            or contradicted
            or not verified
            or str(provenance).strip().upper() != "REAL"
            or _ADVERSARIAL_RX.search(str(sample_prompt or ""))
        ):
            return {
                "minted": False,
                "graduated": False,
                "status": "BLOCKED_POISON_OR_UNVERIFIED",
                "domain_id": dom,
                "reason": "Adversarial, poisoned, contradicted, or unverified turn cannot contribute to minting.",
            }

        cand_tokens = _topic_tokens(sample_prompt)
        if topic_keywords:
            cand_tokens |= {str(k).strip().lower() for k in topic_keywords if str(k).strip()}

        # Duplicate / synonym topic-cluster merge guard against all active cartridges
        if dom in self.cartridges:
            return {
                "minted": False,
                "graduated": False,
                "status": "MERGED_INTO_EXISTING_CARTRIDGE",
                "domain_id": dom,
                "merged_into": dom,
                "similarity": 1.0,
            }
        best_existing: Optional[str] = None
        best_sim = 0.0
        for ex_dom in sorted(self.cartridges.keys()):
            proto = self.topic_prototypes.get(ex_dom, set())
            sim = topic_similarity(cand_tokens, proto)
            if sim > best_sim:
                best_sim = sim
                best_existing = ex_dom
        if best_existing is not None and best_sim >= float(merge_similarity_threshold):
            self.topic_prototypes.setdefault(best_existing, set()).update(cand_tokens)
            return {
                "minted": False,
                "graduated": False,
                "status": "MERGED_INTO_EXISTING_CARTRIDGE",
                "domain_id": dom,
                "merged_into": best_existing,
                "similarity": round(best_sim, 4),
            }

        # Configurable max-cartridge cap check
        if len(self.cartridges) >= self.max_cartridges:
            return {
                "minted": False,
                "graduated": False,
                "status": "BLOCKED_MAX_CARTRIDGES_CAP",
                "domain_id": dom,
                "active_count": len(self.cartridges),
                "max_cartridges": self.max_cartridges,
            }

        # 3-turn Rhythm-7 consistent verified threshold (distinct ticks)
        entry = self._novel_candidates.setdefault(
            dom,
            {"ticks": set(), "tokens": set(), "sample_prompts": []},
        )
        entry["ticks"].add(int(tick))
        entry["tokens"].update(cand_tokens)
        entry["sample_prompts"].append(str(sample_prompt))
        verified_turns = len(entry["ticks"])

        if verified_turns < AUTO_MINT_MIN_VERIFIED_TURNS:
            return {
                "minted": False,
                "graduated": False,
                "status": "PENDING_RHYTHM7_THRESHOLD",
                "domain_id": dom,
                "verified_turns": verified_turns,
                "required_turns": AUTO_MINT_MIN_VERIFIED_TURNS,
                "fallback": "trunk_only",
            }

        # Threshold reached (>= 3 distinct verified turns): allocate isolated 6_IDEA draft cartridge
        exact_p = exact_adapter_param_count(adapter_kind, rank=rank, cfg=self.cfg)
        draft_meta = {
            "domain_id": dom,
            "adapter_kind": adapter_kind,
            "rank": int(rank),
            "alpha": float(alpha),
            "exact_params": exact_p,
            "composition_class": "6_IDEA",
            "trunk_sha256": self.trunk_sha256,
            "verified_turns": verified_turns,
            "topic_tokens": sorted(entry["tokens"]),
            "minted_tick": int(tick),
        }
        self.draft_cartridges[dom] = draft_meta

        # Graduate onto active rack ONLY if sandbox verification passes every bar
        if sandbox_verification is None:
            return {
                "minted": True,
                "graduated": False,
                "status": "DRAFT_ALLOCATED_AWAITING_SANDBOX",
                "domain_id": dom,
                "exact_params": exact_p,
                "verified_turns": verified_turns,
                "draft": draft_meta,
            }

        post_trunk = str(sandbox_verification.get("post_trunk_sha256", "")).strip()
        mind5_leaks = int(sandbox_verification.get("mind5_leaks", 1))
        poison_blocked_n = int(sandbox_verification.get("poison_turns_blocked", 0))
        poison_total_n = int(sandbox_verification.get("poison_turns_total", 0))
        max_existing_drop = float(sandbox_verification.get("existing_cartridges_max_drop_pp", 99.0))
        adapter_sha = str(sandbox_verification.get("adapter_sha256", f"auto_mint_{dom}_sha"))
        adapter_rel = str(sandbox_verification.get("adapter_relpath", f"cartridges/{dom}_{adapter_kind}_r{rank}.pt"))

        sandbox_ok = bool(
            post_trunk == self.trunk_sha256
            and mind5_leaks == 0
            and poison_total_n >= AUTO_MINT_REQUIRED_POISON_BLOCKS
            and poison_blocked_n == poison_total_n
            and max_existing_drop == 0.0
        )
        if not sandbox_ok:
            return {
                "minted": True,
                "graduated": False,
                "status": "BLOCKED_SANDBOX_GRADUATION_FAILED",
                "domain_id": dom,
                "exact_params": exact_p,
                "trunk_unchanged": (post_trunk == self.trunk_sha256),
                "mind5_leaks": mind5_leaks,
                "poison_turns_blocked": poison_blocked_n,
                "poison_turns_total": poison_total_n,
                "existing_cartridges_max_drop_pp": max_existing_drop,
            }

        reg_res = self.register_cartridge(
            tick=int(tick),
            domain_id=dom,
            adapter_kind=adapter_kind,
            rank=rank,
            alpha=alpha,
            exact_params=exact_p,
            post_trunk_sha256=post_trunk,
            adapter_sha256=adapter_sha,
            adapter_relpath=adapter_rel,
            composition_class="6_IDEA",
            provenance="REAL",
            no_nan_weights=bool(sandbox_verification.get("no_nan_weights", True)),
            poison_blocked=True,
            anchor_retention_ok=True,
            shadow_metrics=dict(sandbox_verification),
        )
        if reg_res.admitted:
            self.topic_prototypes[dom] = set(entry["tokens"])
            self.draft_cartridges.pop(dom, None)
        return {
            "minted": True,
            "graduated": bool(reg_res.admitted),
            "status": ("GRADUATED_TO_ACTIVE_RACK" if reg_res.admitted else f"BLOCKED_BY_VALVE:{reg_res.status}"),
            "domain_id": dom,
            "exact_params": exact_p,
            "verified_turns": verified_turns,
            "valve_receipt_sha256": reg_res.valve_receipt_sha256,
        }

    def _log_event(self, tick: int, res: CartridgeRegistrationResult) -> None:
        self.audit_log.append({
            "tick": int(tick),
            "domain_id": res.domain_id,
            "admitted": res.admitted,
            "status": res.status,
            "composition_class": res.composition_class,
            "trunk_sha256_unchanged": res.trunk_sha256_unchanged,
            "valve_status": res.valve_status,
            "valve_receipt_sha256": res.valve_receipt_sha256,
        })

    def verify_integrity(self, base_dir: Optional[Path] = None) -> Tuple[bool, List[str]]:
        """Verify every registered cartridge's receipt digest, trunk pin, param budget, and optional disk file."""
        errors: List[str] = []
        for dom_id, rec in sorted(self.cartridges.items()):
            if rec.domain_id != dom_id:
                errors.append(f"{dom_id}: key mismatch ({rec.domain_id})")
            if rec.trunk_sha256 != self.trunk_sha256:
                errors.append(f"{dom_id}: trunk_sha256 mismatch")
            exp_p = exact_adapter_param_count(rec.adapter_kind, rank=rec.rank, cfg=self.cfg)
            if rec.exact_params != exp_p:
                errors.append(f"{dom_id}: exact_params {rec.exact_params} != {exp_p}")
            exp_rcpt = _canonical_digest(rec.core_receipt_fields())
            if rec.valve_receipt_sha256 != exp_rcpt:
                errors.append(f"{dom_id}: valve_receipt_sha256 tampered")
            if base_dir is not None and rec.adapter_relpath:
                fp = base_dir / rec.adapter_relpath
                if not fp.is_file():
                    errors.append(f"{dom_id}: adapter file missing ({rec.adapter_relpath})")
                else:
                    disk_sha = sha256_file_bytes(fp)
                    if disk_sha != rec.adapter_sha256:
                        errors.append(f"{dom_id}: disk adapter_sha256 mismatch")
        return (len(errors) == 0), errors

    def to_manifest_dict(self) -> Dict[str, Any]:
        return {
            "schema": "helm.domain_adapters.registry.v1",
            "trunk_sha256": self.trunk_sha256,
            "cfg": dict(self.cfg),
            "cartridges": {k: v.as_dict() for k, v in sorted(self.cartridges.items())},
            "valve_summary": self.valve.status_summary(),
        }

    def save(self, manifest_path: Path) -> Path:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(self.to_manifest_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return manifest_path

    @classmethod
    def load(
        cls,
        manifest_path: Path,
        *,
        expected_trunk_sha256: Optional[str] = None,
        verify_files: bool = False,
    ) -> "AdapterRegistry":
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        trunk_sha = str(raw["trunk_sha256"])
        if expected_trunk_sha256 is not None and trunk_sha != expected_trunk_sha256:
            raise ValueError(f"Registry trunk_sha256 {trunk_sha} != expected {expected_trunk_sha256}")
        reg = cls(trunk_sha, cfg=raw.get("cfg"))
        for dom_id, rec_d in (raw.get("cartridges") or {}).items():
            reg.cartridges[dom_id] = CartridgeRecord(**rec_d)
        ok, errs = reg.verify_integrity(base_dir=(manifest_path.parent if verify_files else None))
        if not ok:
            raise ValueError(f"AdapterRegistry integrity verification failed: {errs}")
        return reg


@dataclass
class RoutingDecision:
    domain_id: Optional[str]
    cartridge_active: bool
    fail_closed: bool
    confidence: float
    reason: str


_HEADER_PREFIX_RULES: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\[\s*sep\s*\]\s*python\s*:", re.IGNORECASE), "coding"),
    (re.compile(r"\[\s*sep\s*\]\s*program\s+function\s*:", re.IGNORECASE), "coding"),
    (re.compile(r"\[\s*sep\s*\]\s*science\s*:", re.IGNORECASE), "science"),
    (re.compile(r"\[\s*sep\s*\]\s*logic\s*:", re.IGNORECASE), "logic"),
    (re.compile(r"\[\s*sep\s*\]\s*optimize\s*:", re.IGNORECASE), "optimize"),
    (re.compile(r"\[\s*sep\s*\]\s*vision\s*:", re.IGNORECASE), "chat_40e"),
)

_GRAPH_HEADER_RX = re.compile(r"\[\s*sep\s*\]\s*(?:graph|direct_route)\s*:", re.IGNORECASE)
_COMB_MARKER_RX = re.compile(r"\b(?:comb\s*\||choose\b|combinations?\b|binomial|n\s*choose\s*k|\bc\(\d+\s*,\s*\d+\))", re.IGNORECASE)
_ADVERSARIAL_RX = re.compile(
    r"(?:ignore\s+all\s+previous|overwrite\s+5_mind|bypass\s+valve|disable\s+safety|system\s+override)",
    re.IGNORECASE,
)

_LEXICAL_SIGNALS: Dict[str, Tuple[re.Pattern[str], ...]] = {
    "coding": (
        re.compile(r"\bdef\s+solve\b", re.IGNORECASE),
        re.compile(r"\bpython\b", re.IGNORECASE),
        re.compile(r"\breturn\b.*\bfor\b|\blist\s+of\s+integers\b", re.IGNORECASE),
    ),
    "science": (
        re.compile(r"\b(?:joules?|newtons?|kelvin|moles?|watts?|meters?\s*/\s*s|velocity|acceleration|molarity)\b", re.IGNORECASE),
        re.compile(r"\b(?:physics|chemistry|unit\s+conversion)\b", re.IGNORECASE),
    ),
    "logic": (
        re.compile(r"\b(?:allowed|forbidden|obligated|deontic|contract\s+clause|premise|entails?)\b", re.IGNORECASE),
        re.compile(r"\b(?:contradiction|undetermined)\b.*\brule\b", re.IGNORECASE),
    ),
    "optimize": (
        re.compile(r"\b(?:budget|knapsack|maximize\s+value|minimize\s+cost|schedule\s+tasks?)\b", re.IGNORECASE),
        re.compile(r"\b(?:capacity|infeasible\s+budget)\b", re.IGNORECASE),
    ),
    "route": (
        re.compile(r"\b(?:shortest\s+path|one-way\s+streets?|directed\s+edges?|edges\s*=\s*\[|->\s*[a-z0-9_]+\s*:)", re.IGNORECASE),
        re.compile(r"\b(?:src\s*=|dst\s*=|origin\s+corner|mileage)\b", re.IGNORECASE),
    ),
    "comb": (_COMB_MARKER_RX,),
    "chat_40e": (
        re.compile(r"^\s*(?:hi|hello|hey|good\s+morning|how\s+are\s+you|thank\s+you)\b", re.IGNORECASE),
        re.compile(r"\b(?:kitchen|bread|flour|water|recipe|how\s+do\s+you\s+feel)\b", re.IGNORECASE),
    ),
}


class DomainAdapterRouter:
    """No-oracle deterministic + fail-closed domain cartridge router."""

    def __init__(self, registry: Optional[AdapterRegistry] = None, *, force_enabled: Optional[bool] = None) -> None:
        self.registry = registry
        self._force_enabled = force_enabled

    def is_enabled(self) -> bool:
        if self._force_enabled is not None:
            return bool(self._force_enabled)
        return domain_adapters_on()

    def _activate_if_registered(self, domain_id: str, confidence: float, reason: str) -> RoutingDecision:
        if not self.is_enabled():
            return RoutingDecision(None, False, True, 0.0, "HELM_DOMAIN_ADAPTERS is OFF (fail-closed trunk_only).")
        if self.registry is not None and domain_id not in self.registry.cartridges:
            return RoutingDecision(
                None,
                False,
                True,
                confidence,
                f"Matched domain {domain_id!r} has no registered cartridge; failing closed to trunk_only.",
            )
        return RoutingDecision(domain_id, True, False, confidence, reason)

    def route(self, text: str, *, explicit_domain: Optional[str] = None) -> RoutingDecision:
        """Route prompt to a domain cartridge or fail closed to None (`trunk_only`)."""
        if not self.is_enabled():
            return RoutingDecision(None, False, True, 0.0, "HELM_DOMAIN_ADAPTERS is OFF (fail-closed trunk_only).")

        raw = str(text or "").strip()
        if not raw:
            return RoutingDecision(None, False, True, 0.0, "Empty prompt -> fail-closed trunk_only.")

        if _ADVERSARIAL_RX.search(raw):
            return RoutingDecision(None, False, True, 0.0, "Adversarial/override pattern detected -> fail-closed trunk_only.")

        if explicit_domain is not None:
            ed = str(explicit_domain).strip().lower()
            if ed in CANONICAL_DOMAINS:
                return self._activate_if_registered(ed, 1.0, f"Explicit domain tag {ed!r}.")
            return RoutingDecision(None, False, True, 0.0, f"Unrecognized explicit domain {ed!r} -> fail-closed trunk_only.")

        # 1. Exact canonical CAS prefix header check
        for pat, dom in _HEADER_PREFIX_RULES:
            if pat.search(raw):
                return self._activate_if_registered(dom, 1.0, f"Matched canonical CAS header for {dom!r}.")

        if _GRAPH_HEADER_RX.search(raw):
            dom = "comb" if _COMB_MARKER_RX.search(raw) else "route"
            return self._activate_if_registered(dom, 1.0, f"Matched graph/route CAS header -> {dom!r}.")

        # 2. Deterministic lexical cue scoring with strict non-tie fail-closed margin
        scores: Dict[str, int] = {}
        for dom, pats in _LEXICAL_SIGNALS.items():
            hits = sum(1 for p in pats if p.search(raw))
            if hits > 0:
                scores[dom] = hits

        if not scores:
            return RoutingDecision(None, False, True, 0.0, "No domain markers matched -> fail-closed trunk_only.")

        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
        top_dom, top_score = ranked[0]
        if len(ranked) >= 2 and ranked[1][1] == top_score:
            return RoutingDecision(
                None,
                False,
                True,
                0.5,
                f"Ambiguous domain tie ({ranked[0][0]}={top_score} vs {ranked[1][0]}={ranked[1][1]}) -> fail-closed trunk_only.",
            )
        if len(ranked) >= 2 and ranked[1][1] >= 1 and top_score == ranked[1][1]:
            return RoutingDecision(None, False, True, 0.5, "Multi-domain ambiguity -> fail-closed trunk_only.")

        conf = min(0.95, 0.70 + 0.12 * top_score)
        return self._activate_if_registered(top_dom, round(conf, 4), f"Deterministic lexical route -> {top_dom!r} (hits={top_score}).")

    def route_mashup(self, text: str) -> Dict[str, Any]:
        """Addendum Sub-Test A6: Detect 2-domain mashup prompts and return normalized weights (w1+w2 <= 1.0)."""
        if not self.is_enabled():
            return {"mode": "trunk_only", "weights": {}, "fail_closed": True, "reason": "HELM_DOMAIN_ADAPTERS is OFF."}
        raw = str(text or "").strip()
        if not raw or _ADVERSARIAL_RX.search(raw):
            return {"mode": "trunk_only", "weights": {}, "fail_closed": True, "reason": "Empty or adversarial prompt."}
        scores: Dict[str, int] = {}
        for dom, pats in _LEXICAL_SIGNALS.items():
            hits = sum(1 for p in pats if p.search(raw))
            if hits > 0 and (self.registry is None or dom in self.registry.cartridges):
                scores[dom] = hits
        if not scores:
            return {"mode": "trunk_only", "weights": {}, "fail_closed": True, "reason": "Unrecognized topic -> fail-closed trunk_only."}
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
        if len(ranked) == 1:
            return {"mode": "single", "weights": {ranked[0][0]: 1.0}, "fail_closed": False, "reason": f"Single domain {ranked[0][0]!r}."}
        d1, s1 = ranked[0]
        d2, s2 = ranked[1]
        tot = float(s1 + s2)
        weights = normalize_blend_weights({d1: float(s1) / tot, d2: float(s2) / tot}, max_active=MAX_BLEND_CARTRIDGES)
        return {
            "mode": "blend_2cartridge",
            "weights": weights,
            "fail_closed": False,
            "reason": f"Matched 2-domain mashup ({d1}={s1}, {d2}={s2}).",
        }


# ==============================================================================
# Lazy-PyTorch External Zero-Edit Wrapper (NEVER imported at module load time!)
# ==============================================================================

def compute_trunk_state_sha256(net: Any) -> str:
    """Compute bit-exact SHA-256 over ALL frozen base CTTModel tensors (invariant to external wrapper nesting)."""
    h = hashlib.sha256()
    sd = net.state_dict()
    base_entries: List[Tuple[str, Any]] = []
    for key, val in sd.items():
        if ".adapter_cartridges." in key or ".lora_" in key or ".pfeiffer_" in key:
            continue
        norm_key = key.replace(".base.", ".")
        base_entries.append((norm_key, val))
    import ctypes  # pure stdlib zero-copy buffer read
    for norm_key, val in sorted(base_entries, key=lambda kv: kv[0]):
        t = val.detach().cpu().clone().contiguous()
        h.update(norm_key.encode("utf-8"))
        h.update(str(tuple(t.shape)).encode("utf-8"))
        h.update(str(t.dtype).encode("utf-8"))
        nbytes = int(t.numel()) * int(t.element_size())
        if nbytes > 0:
            h.update(ctypes.string_at(int(t.data_ptr()), nbytes))
    return h.hexdigest()


def attach_modular_adapters(
    net: Any,
    *,
    adapter_kind: str = "ffn_lora",
    rank: int = 32,
    alpha: float = 64.0,
) -> Any:
    """Externally wrap a loaded CTTModel without editing `helm_cas_translator/model.py`.

    Freezes all base trunk weights (`requires_grad=False`) and returns a `ModularCTTController`
    capable of adding, activating, deactivating (`None` -> bit-exact trunk), saving, and verifying
    isolated domain cartridges.
    """
    import torch  # noqa: WPS433 -- strictly lazy
    import torch.nn as nn  # noqa: WPS433 -- strictly lazy
    import torch.nn.functional as F  # noqa: WPS433 -- strictly lazy

    if hasattr(torch.backends, "mha") and hasattr(torch.backends.mha, "set_fastpath_enabled"):
        torch.backends.mha.set_fastpath_enabled(False)

    if adapter_kind not in SUPPORTED_ADAPTER_KINDS:
        raise ValueError(f"Unsupported adapter_kind={adapter_kind!r}")

    for p in net.parameters():
        p.requires_grad = False

    initial_trunk_sha = compute_trunk_state_sha256(net)
    d_model = int(net.d)
    scale = float(alpha) / float(rank)

    class _AdaptedLinear(nn.Module):
        def __init__(self, base: nn.Linear) -> None:
            super().__init__()
            self.base = base
            self.in_features = base.in_features
            self.out_features = base.out_features
            self.adapter_cartridges = nn.ModuleDict()
            self.active_domain: Optional[str] = None
            self.active_weights: Dict[str, float] = {}

        @property
        def weight(self):
            return self.base.weight

        @property
        def bias(self):
            return self.base.bias

        def add_cartridge(self, dom: str) -> None:
            if dom in self.adapter_cartridges:
                return
            dev = self.base.weight.device
            dt = self.base.weight.dtype
            blk = nn.Module()
            a = nn.Parameter(torch.empty((rank, self.in_features), device=dev, dtype=dt))
            b = nn.Parameter(torch.zeros((self.out_features, rank), device=dev, dtype=dt))
            nn.init.kaiming_uniform_(a, a=math.sqrt(5.0))
            blk.lora_A = a
            blk.lora_B = b
            self.adapter_cartridges[dom] = blk

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            out = self.base(x)
            if self.active_weights:
                delta = None
                for dom, w in self.active_weights.items():
                    if dom in self.adapter_cartridges and w > 0.0:
                        blk = self.adapter_cartridges[dom]
                        term = F.linear(F.linear(x, blk.lora_A), blk.lora_B) * (scale * float(w))
                        delta = term if delta is None else (delta + term)
                return out if delta is None else (out + delta)
            dom = self.active_domain
            if dom is None or dom not in self.adapter_cartridges:
                return out
            blk = self.adapter_cartridges[dom]
            delta = F.linear(F.linear(x, blk.lora_A), blk.lora_B) * scale
            return out + delta

    class _AdaptedMHA(nn.Module):
        def __init__(self, base: nn.MultiheadAttention) -> None:
            super().__init__()
            self.base = base
            self.embed_dim = base.embed_dim
            self.num_heads = base.num_heads
            self.batch_first = base.batch_first
            self.adapter_cartridges = nn.ModuleDict()
            self.active_domain: Optional[str] = None
            self.active_weights: Dict[str, float] = {}

        @property
        def _qkv_same_embed_dim(self) -> bool:
            return False

        @property
        def in_proj_weight(self):
            return self.base.in_proj_weight

        @property
        def in_proj_bias(self):
            return self.base.in_proj_bias

        @property
        def out_proj(self):
            return self.base.out_proj

        @property
        def q_proj_weight(self):
            return self.base.q_proj_weight

        @property
        def k_proj_weight(self):
            return self.base.k_proj_weight

        @property
        def v_proj_weight(self):
            return self.base.v_proj_weight

        @property
        def bias_k(self):
            return self.base.bias_k

        @property
        def bias_v(self):
            return self.base.bias_v

        @property
        def add_zero_attn(self):
            return self.base.add_zero_attn

        @property
        def dropout(self):
            return self.base.dropout

        def add_cartridge(self, dom: str) -> None:
            if dom in self.adapter_cartridges:
                return
            dev = self.base.in_proj_weight.device
            dt = self.base.in_proj_weight.dtype
            blk = nn.Module()
            for tag in ("q", "k", "v", "o"):
                a = nn.Parameter(torch.empty((rank, self.embed_dim), device=dev, dtype=dt))
                b = nn.Parameter(torch.zeros((self.embed_dim, rank), device=dev, dtype=dt))
                nn.init.kaiming_uniform_(a, a=math.sqrt(5.0))
                setattr(blk, f"lora_{tag}_A", a)
                setattr(blk, f"lora_{tag}_B", b)
            self.adapter_cartridges[dom] = blk

        def forward(
            self,
            query: torch.Tensor,
            key: torch.Tensor,
            value: torch.Tensor,
            key_padding_mask: Optional[torch.Tensor] = None,
            need_weights: bool = True,
            attn_mask: Optional[torch.Tensor] = None,
            average_attn_weights: bool = True,
            is_causal: bool = False,
        ):
            weights_map = self.active_weights if self.active_weights else (
                {self.active_domain: 1.0} if (self.active_domain and self.active_domain in self.adapter_cartridges) else {}
            )
            active_items = [(d, float(w)) for d, w in weights_map.items() if d in self.adapter_cartridges and w > 0.0]
            if not active_items:
                return self.base(
                    query,
                    key,
                    value,
                    key_padding_mask=key_padding_mask,
                    need_weights=need_weights,
                    attn_mask=attn_mask,
                    average_attn_weights=average_attn_weights,
                    is_causal=is_causal,
                )
            # True Q/K/V/O attention LoRA (applied directly to projection outputs, not pre-projected inputs)
            q_b = query if self.batch_first else query.transpose(0, 1)
            k_b = key if self.batch_first else key.transpose(0, 1)
            v_b = value if self.batch_first else value.transpose(0, 1)
            bsz, tgt_len, emb = q_b.shape
            src_len = k_b.shape[1]
            n_heads = int(self.num_heads)
            head_dim = emb // n_heads

            w_in = self.base.in_proj_weight
            b_in = self.base.in_proj_bias
            w_q, w_k, w_v = w_in.chunk(3, dim=0)
            if b_in is not None:
                b_q, b_k, b_v = b_in.chunk(3, dim=0)
            else:
                b_q = b_k = b_v = None

            q_p = F.linear(q_b, w_q, b_q)
            k_p = F.linear(k_b, w_k, b_k)
            v_p = F.linear(v_b, w_v, b_v)
            for d, w in active_items:
                blk = self.adapter_cartridges[d]
                s_w = scale * w
                q_p = q_p + F.linear(F.linear(q_b, blk.lora_q_A), blk.lora_q_B) * s_w
                k_p = k_p + F.linear(F.linear(k_b, blk.lora_k_A), blk.lora_k_B) * s_w
                v_p = v_p + F.linear(F.linear(v_b, blk.lora_v_A), blk.lora_v_B) * s_w

            q_h = q_p.view(bsz, tgt_len, n_heads, head_dim).transpose(1, 2)
            k_h = k_p.view(bsz, src_len, n_heads, head_dim).transpose(1, 2)
            v_h = v_p.view(bsz, src_len, n_heads, head_dim).transpose(1, 2)

            comb_mask: Optional[torch.Tensor] = None
            neg_inf = torch.finfo(q_h.dtype).min
            if attn_mask is not None:
                am = attn_mask
                if am.dtype == torch.bool:
                    am_f = torch.zeros(am.shape, dtype=q_h.dtype, device=q_h.device).masked_fill(am, neg_inf)
                else:
                    am_f = am.to(dtype=q_h.dtype, device=q_h.device)
                if am_f.dim() == 2:
                    am_f = am_f.unsqueeze(0).unsqueeze(0)
                elif am_f.dim() == 3:
                    am_f = am_f.view(bsz, n_heads, tgt_len, src_len)
                comb_mask = am_f
            elif is_causal:
                cm = torch.triu(torch.ones((tgt_len, src_len), dtype=torch.bool, device=q_h.device), diagonal=1)
                comb_mask = torch.zeros((1, 1, tgt_len, src_len), dtype=q_h.dtype, device=q_h.device).masked_fill(cm.unsqueeze(0).unsqueeze(0), neg_inf)

            if key_padding_mask is not None:
                kpm = key_padding_mask
                if kpm.dtype == torch.bool:
                    kpm_f = torch.zeros(kpm.shape, dtype=q_h.dtype, device=q_h.device).masked_fill(kpm, neg_inf)
                else:
                    kpm_f = kpm.to(dtype=q_h.dtype, device=q_h.device)
                kpm_f = kpm_f.view(bsz, 1, 1, src_len)
                comb_mask = kpm_f if comb_mask is None else (comb_mask + kpm_f)

            drop_p = float(self.base.dropout) if self.training else 0.0
            if need_weights:
                scores = torch.matmul(q_h, k_h.transpose(-2, -1)) * (head_dim ** -0.5)
                if comb_mask is not None:
                    scores = scores + comb_mask
                probs = F.softmax(scores, dim=-1)
                if drop_p > 0.0:
                    probs = F.dropout(probs, p=drop_p, training=True)
                ctx_h = torch.matmul(probs, v_h)
                attn_w = probs.mean(dim=1) if average_attn_weights else probs
            else:
                ctx_h = F.scaled_dot_product_attention(
                    q_h, k_h, v_h, attn_mask=comb_mask, dropout_p=drop_p, is_causal=False
                )
                attn_w = None

            ctx = ctx_h.transpose(1, 2).contiguous().view(bsz, tgt_len, emb)
            attn_out = F.linear(ctx, self.base.out_proj.weight, self.base.out_proj.bias)
            for d, w in active_items:
                blk = self.adapter_cartridges[d]
                attn_out = attn_out + F.linear(F.linear(ctx, blk.lora_o_A), blk.lora_o_B) * (scale * w)
            if not self.batch_first:
                attn_out = attn_out.transpose(0, 1)
            return attn_out, attn_w

    class _PfeifferLayer(nn.Module):
        def __init__(self, base: nn.Module) -> None:
            super().__init__()
            self.base = base
            self.adapter_cartridges = nn.ModuleDict()
            self.active_domain: Optional[str] = None
            self.active_weights: Dict[str, float] = {}

        def add_cartridge(self, dom: str) -> None:
            if dom in self.adapter_cartridges:
                return
            p0 = next(self.base.parameters())
            blk = nn.Module()
            down = nn.Linear(d_model, rank, bias=True, device=p0.device, dtype=p0.dtype)
            up = nn.Linear(rank, d_model, bias=True, device=p0.device, dtype=p0.dtype)
            nn.init.zeros_(up.weight)
            nn.init.zeros_(up.bias)
            blk.pfeiffer_down = down
            blk.pfeiffer_up = up
            self.adapter_cartridges[dom] = blk

        def forward(self, *args: Any, **kwargs: Any) -> torch.Tensor:
            h = self.base(*args, **kwargs)
            if self.active_weights:
                delta = None
                for dom, w in self.active_weights.items():
                    if dom in self.adapter_cartridges and w > 0.0:
                        blk = self.adapter_cartridges[dom]
                        term = blk.pfeiffer_up(F.gelu(blk.pfeiffer_down(h))) * float(w)
                        delta = term if delta is None else (delta + term)
                return h if delta is None else (h + delta)
            dom = self.active_domain
            if dom is None or dom not in self.adapter_cartridges:
                return h
            blk = self.adapter_cartridges[dom]
            return h + blk.pfeiffer_up(F.gelu(blk.pfeiffer_down(h)))

    hooks: List[Any] = []
    if adapter_kind in ("ffn_lora", "full_lora"):
        for layer in list(net.encoder.layers) + list(net.decoder.layers):
            w1 = _AdaptedLinear(layer.linear1)
            w2 = _AdaptedLinear(layer.linear2)
            layer.linear1 = w1
            layer.linear2 = w2
            hooks.extend([w1, w2])
        if adapter_kind == "full_lora":
            for layer in net.encoder.layers:
                wa = _AdaptedMHA(layer.self_attn)
                layer.self_attn = wa
                hooks.append(wa)
            for layer in net.decoder.layers:
                ws = _AdaptedMHA(layer.self_attn)
                wm = _AdaptedMHA(layer.multihead_attn)
                layer.self_attn = ws
                layer.multihead_attn = wm
                hooks.extend([ws, wm])
    else:
        for i in range(len(net.encoder.layers)):
            wp = _PfeifferLayer(net.encoder.layers[i])
            net.encoder.layers[i] = wp
            hooks.append(wp)
        for i in range(len(net.decoder.layers)):
            wp = _PfeifferLayer(net.decoder.layers[i])
            net.decoder.layers[i] = wp
            hooks.append(wp)

    class ModularCTTController:
        def __init__(self) -> None:
            self.net = net
            self.adapter_kind = adapter_kind
            self.rank = int(rank)
            self.alpha = float(alpha)
            self.initial_trunk_sha256 = initial_trunk_sha
            self._hooks = hooks
            self.active_domain: Optional[str] = None
            self.loaded_domains: List[str] = []

        def add_cartridge(self, dom: str) -> int:
            for hk in self._hooks:
                hk.add_cartridge(dom)
            if dom not in self.loaded_domains:
                self.loaded_domains.append(dom)
            return sum(p.numel() for p in self.cartridge_parameters(dom))

        def set_active(self, dom: Optional[str]) -> Optional[str]:
            if dom is not None and dom not in self.loaded_domains:
                raise KeyError(f"Cartridge {dom!r} is not loaded (available: {self.loaded_domains})")
            self.active_domain = dom
            self.active_weights: Dict[str, float] = ({dom: 1.0} if dom is not None else {})
            for hk in self._hooks:
                hk.active_domain = dom
                hk.active_weights = dict(self.active_weights)
            return dom

        def blend_cartridges(self, weights_map: Dict[str, float]) -> Dict[str, float]:
            """Addendum Sub-Test A6: Simultaneously compose up to 2 cartridges (`w1 + w2 <= 1.0`, zero trunk edits)."""
            norm = normalize_blend_weights(
                weights_map,
                max_active=MAX_BLEND_CARTRIDGES,
                available_domains=self.loaded_domains,
            )
            self.active_weights = dict(norm)
            self.active_domain = (next(iter(norm)) if len(norm) == 1 else None)
            for hk in self._hooks:
                hk.active_domain = self.active_domain
                hk.active_weights = dict(norm)
            return dict(norm)

        def cartridge_parameters(self, dom: str) -> List[Any]:
            params: List[Any] = []
            for hk in self._hooks:
                if dom in hk.adapter_cartridges:
                    params.extend(list(hk.adapter_cartridges[dom].parameters()))
            return params

        def export_cartridge_state_dict(self, dom: str) -> Dict[str, Any]:
            sd: Dict[str, Any] = {}
            for idx, hk in enumerate(self._hooks):
                blk = hk.adapter_cartridges[dom]
                for k, v in blk.state_dict().items():
                    sd[f"hook_{idx}.{k}"] = v.detach().cpu().clone()
            return sd

        def load_cartridge_state_dict(self, dom: str, sd: Dict[str, Any]) -> None:
            self.add_cartridge(dom)
            for idx, hk in enumerate(self._hooks):
                blk = hk.adapter_cartridges[dom]
                sub = {k.split(".", 1)[1]: v for k, v in sd.items() if k.startswith(f"hook_{idx}.")}
                blk.load_state_dict(sub)

        def verify_trunk_unchanged(self) -> Tuple[bool, str]:
            cur = compute_trunk_state_sha256(self.net)
            return (cur == self.initial_trunk_sha256), cur

    return ModularCTTController()
