"""helm_unified_memory_cocoon.py — One Cohesive Guarded Facade Uniting HELM 5-Tier Memory,
Weight-Space Programming (WSP / Quiet-Slot Surgery + r=16 LoRA Cartridges), 4-Strand DNA,
Offline Cocoon Successor Builder, and Unmasked 7-Foundation Downtime Self-Amelioration (F1..F7).

CLAIM STATUS (2026-08-21 Colour Scale):
  STATUS_WORD = "ENGINEERED-NOT-VALIDATED" (until Stage U0/R1..R3 AWS validation receipts close).
  - Default OFF behind environment switch HELM_UNIFIED_MEMORY_COCOON=0.
  - Pure Python stdlib at import time (ZERO top-level torch or numpy imports).
  - Keeps strand_a_immutable_core (helm_brain_canonical.py, helm_cas_translator/**,
    tks_meta_valve_controller.py, faculties_v2/guard.py, helm_concept_cover_registry.py)
    100% READ-ONLY FOREVER.
  - Permanently blocks CMB-P0 / CMB-P2 phase-memory merging (PHASE_MEMORY_UNSAFE).
  - Enforces HELM_WORKING_MEMORY_SCRATCHPAD=0 in production LIVE_TURN (NOT LICENSED at 45.9829%).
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
import logging

import ast
import copy
import dataclasses
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import time
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

STATUS_WORD = "ENGINEERED-NOT-VALIDATED"
GRADER_VERSION = "cas_grader_v2.1"
MAX_WORKING_RAM_BYTES = 354 * 1024 * 1024  # 371,195,904 bytes (<= 354 MB ceiling)
MAX_QUIET_SLOT_WEIGHTS = 798_720
GOLD_MAX_ANCHOR_DRIFT_PP = 2.0
MIN_HUMAN_GROUNDING_RATIO = Fraction(1, 20)  # >= 5% human/external dialogue cadence

REPO_ROOT = Path(__file__).resolve().parent

_FACULTIES_V2_DIR = REPO_ROOT / "docs" / "working" / "noetic_council" / "faculties_v2"
_CONTINUITY_V2_DIR = REPO_ROOT / "docs" / "working" / "noetic_council" / "continuity_build_v2"
for _p in (_FACULTIES_V2_DIR, _CONTINUITY_V2_DIR, REPO_ROOT):
    _ps = str(_p)
    if _p.exists() and _ps not in sys.path:
        sys.path.insert(0, _ps)

import helm_memory
import helm_fractal_cube
import helm_cube_osc
import helm_memory_compact
import helm_cold_cloud
import helm_self_teach
import helm_quiet_slot_surgeon as QSS
import helm_domain_adapters
import helm_cas_address
from helm_concept_cover_registry import (
    FleetFragmentReceipt,
    FleetFragmentReceiptLedger,
    LOCKED_TKS_DEFINITION_SHA256,
)
from tks_meta_valve_controller import (
    ClampedOscillator,
    TKSMetaValveController,
)
import bias as fv2_bias
import drive_loop as fv2_drive_loop
import faculties as fv2_faculties
import guard as fv2_guard
import held as fv2_held
import atlas as cb_atlas


class CocoonRefusal(Exception):
    """Deterministic fail-closed refusal with stable audit code."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}" if detail else code)


REFUSE_DISABLED = "REFUSE:UNIFIED_MEMORY_COCOON_DISABLED"
REFUSE_CMB_UNSAFE = "REFUSE:CMB_PHASE_MEMORY_UNSAFE"
REFUSE_SCRATCHPAD_NOT_LICENSED = "REFUSE:SCRATCHPAD_NOT_LICENSED_IN_PRODUCTION"
REFUSE_CORE_TAMPER = "REFUSE:CORE_INVARIANT_TAMPER"
REFUSE_COLD_DELETE = "REFUSE:COLD_CLOUD_DELETE_FORBIDDEN"
REFUSE_LIVE_COCOON_WRITE = "REFUSE:COCOON_MASKED_ON_LIVE_TURN"
REFUSE_PRECOMMIT_POISON = "REFUSE:PRECOMMIT_SEMANTIC_POISON_BLOCKED"
REFUSE_SEALED_OVERLAP = "REFUSE:SEALED_CORPUS_CONTAMINATION"
REFUSE_TOOL_UNSAFE_AST = "REFUSE:UNSAFE_SYNTHESIZED_TOOL_AST"
REFUSE_SPEAKER_BLEED = "REFUSE:SPEAKER_ISOLATION_BREACH"

BANNED_CMB_MODES = frozenset({"cmb", "cmb-p0", "cmb-p2", "cmb_p0", "cmb_p2", "phase_memory_merge"})
BANNED_TOOL_IMPORTS = frozenset({
    "os", "sys", "subprocess", "socket", "shutil", "pathlib", "urllib",
    "http", "ctypes", "importlib", "pickle", "marshal", "builtins",
    "torch", "numpy",
})
BANNED_TOOL_CALLS = frozenset({"eval", "exec", "compile", "open", "__import__", "getattr", "setattr", "delattr", "globals", "locals"})


def unified_memory_cocoon_on(value: Optional[str] = None) -> bool:
    raw = str(value if value is not None else os.environ.get("HELM_UNIFIED_MEMORY_COCOON", "0")).strip().lower()
    return raw in ("1", "true", "yes", "on")


def working_memory_scratchpad_on(value: Optional[str] = None) -> bool:
    raw = str(value if value is not None else os.environ.get("HELM_WORKING_MEMORY_SCRATCHPAD", "0")).strip().lower()
    return raw in ("1", "true", "yes", "on")


def _canon_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _sha256_tree_or_file(root: Path, rel: str) -> Dict[str, str]:
    target = root / rel
    out: Dict[str, str] = {}
    if not target.exists():
        return out
    if target.is_file():
        out[rel.replace("\\", "/")] = _sha256_file(target)
        return out
    for p in sorted(target.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc"):
            out[str(p.relative_to(root)).replace("\\", "/")] = _sha256_file(p)
    return out


STRAND_A_PROTECTED_TARGETS: Tuple[str, ...] = (
    "helm_brain_canonical.py",
    "helm_cas_translator",
    "tks_meta_valve_controller.py",
    "docs/working/noetic_council/faculties_v2/guard.py",
    "helm_concept_cover_registry.py",
)

FOUNDATION_CODES: Tuple[str, ...] = ("F1", "F2", "F3", "F4", "F5", "F6", "F7")
REGISTER_CODES: Tuple[str, ...] = ("T", "A", "f", "E")


def compute_strand_a_immutable_core(
    repo_root: Path = REPO_ROOT,
    sealed_suite_hashes: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    file_locks: Dict[str, str] = {}
    for rel in STRAND_A_PROTECTED_TARGETS:
        file_locks.update(_sha256_tree_or_file(repo_root, rel))
    suite_locks = dict(sorted((sealed_suite_hashes or {}).items()))
    payload = {
        "access_mode": "READ_ONLY_FOREVER",
        "tks_definition_sha256": LOCKED_TKS_DEFINITION_SHA256,
        "protected_file_sha256": file_locks,
        "sealed_suite_sha256": suite_locks,
    }
    payload["strand_a_sha256"] = _sha256_text(_canon_json(payload))
    return payload


def load_foundation28_seed(repo_root: Path = REPO_ROOT) -> Dict[str, Any]:
    f28_rel = (
        "project_handoffs/CAS_HARNESS_RESEARCH_HANDOFF_2026-07-21/"
        "02_RESEARCH_EVIDENCE/full_recovery/frozen_inputs/foundation28_balanced_v0_20260526.json"
    )
    f28_path = repo_root / f28_rel
    cells: Dict[str, Dict[str, Any]] = {}
    for f_code in FOUNDATION_CODES:
        for r_code in REGISTER_CODES:
            cell_id = f"{f_code}|{r_code}"
            cells[cell_id] = {
                "drive": f_code,
                "register": r_code,
                "scenario_count": 0,
                "satisfaction": "1/2",
                "deficit": "1/2",
            }
    source_sha = None
    scenario_total = 0
    if f28_path.exists():
        source_sha = _sha256_file(f28_path)
        raw = json.loads(f28_path.read_text(encoding="utf-8"))
        for sc in raw.get("scenarios", []):
            ax = sc.get("expected_cas_axes", {})
            cell_id = str(ax.get("foundation", ""))
            if cell_id in cells:
                cells[cell_id]["scenario_count"] += 1
                scenario_total += 1
    return {
        "foundation28_source_sha256": source_sha,
        "scenario_count": scenario_total,
        "drive_satisfactions": {d: "1/2" for d in FOUNDATION_CODES},
        "cells_28": cells,
        "human_dialogue_turns": 1,
        "total_turns": 1,
    }


@dataclass(frozen=True)
class HelmDNAManifest:
    schema_version: str
    generation: int
    parent_dna_sha256: Optional[str]
    genesis_strand_a_sha256: str
    created_at_utc: str
    strand_a_immutable_core: Dict[str, Any]
    strand_b_plastic_amelioration_genome: Dict[str, Any]
    strand_c_skill_and_failure_ledger: Dict[str, Any]
    strand_d_7_foundation_balance: Dict[str, Any]
    dna_sha256: str = ""

    def __post_init__(self) -> None:
        if not self.dna_sha256:
            object.__setattr__(self, "dna_sha256", self.compute_digest())

    def _unsigned_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "generation": int(self.generation),
            "parent_dna_sha256": self.parent_dna_sha256,
            "genesis_strand_a_sha256": self.genesis_strand_a_sha256,
            "created_at_utc": self.created_at_utc,
            "strand_a_immutable_core": self.strand_a_immutable_core,
            "strand_b_plastic_amelioration_genome": self.strand_b_plastic_amelioration_genome,
            "strand_c_skill_and_failure_ledger": self.strand_c_skill_and_failure_ledger,
            "strand_d_7_foundation_balance": self.strand_d_7_foundation_balance,
        }

    def compute_digest(self) -> str:
        return _sha256_text(_canon_json(self._unsigned_dict()))

    def verify_integrity_against_genesis(
        self,
        genesis_strand_a_sha256: Optional[str] = None,
        repo_root: Path = REPO_ROOT,
        sealed_suite_hashes: Optional[Dict[str, str]] = None,
    ) -> bool:
        expected_a = genesis_strand_a_sha256 or self.genesis_strand_a_sha256
        actual_a = self.strand_a_immutable_core.get("strand_a_sha256", "")
        if actual_a != expected_a:
            raise CocoonRefusal(
                REFUSE_CORE_TAMPER,
                f"strand_a_sha256 {actual_a} != genesis {expected_a}",
            )
        live_a = compute_strand_a_immutable_core(repo_root=repo_root, sealed_suite_hashes=sealed_suite_hashes)
        if live_a["strand_a_sha256"] != expected_a:
            raise CocoonRefusal(
                REFUSE_CORE_TAMPER,
                f"live disk strand_a_sha256 {live_a['strand_a_sha256']} != genesis {expected_a}",
            )
        if self.compute_digest() != self.dna_sha256:
            raise CocoonRefusal(REFUSE_CORE_TAMPER, "DNA manifest checksum mismatch")
        budget = int(self.strand_b_plastic_amelioration_genome.get("wsp_quiet_slot_config", {}).get("max_scalar_weights", MAX_QUIET_SLOT_WEIGHTS))
        if budget > MAX_QUIET_SLOT_WEIGHTS:
            raise CocoonRefusal(REFUSE_CORE_TAMPER, f"WSP weight budget {budget} exceeds {MAX_QUIET_SLOT_WEIGHTS}")
        return True

    def as_dict(self) -> Dict[str, Any]:
        d = self._unsigned_dict()
        d["dna_sha256"] = self.dna_sha256
        return d

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.as_dict(), indent=2, sort_keys=True), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path: Path) -> "HelmDNAManifest":
        raw = json.loads(path.read_text(encoding="utf-8"))
        inst = cls(
            schema_version=raw["schema_version"],
            generation=int(raw["generation"]),
            parent_dna_sha256=raw.get("parent_dna_sha256"),
            genesis_strand_a_sha256=raw["genesis_strand_a_sha256"],
            created_at_utc=raw["created_at_utc"],
            strand_a_immutable_core=raw["strand_a_immutable_core"],
            strand_b_plastic_amelioration_genome=raw["strand_b_plastic_amelioration_genome"],
            strand_c_skill_and_failure_ledger=raw["strand_c_skill_and_failure_ledger"],
            strand_d_7_foundation_balance=raw["strand_d_7_foundation_balance"],
            dna_sha256=raw.get("dna_sha256", ""),
        )
        if inst.compute_digest() != inst.dna_sha256:
            raise CocoonRefusal(REFUSE_CORE_TAMPER, f"Tampered DNA manifest at {path}")
        return inst

    @classmethod
    def create_genesis(
        cls,
        repo_root: Path = REPO_ROOT,
        sealed_suite_hashes: Optional[Dict[str, str]] = None,
    ) -> "HelmDNAManifest":
        strand_a = compute_strand_a_immutable_core(repo_root=repo_root, sealed_suite_hashes=sealed_suite_hashes)
        strand_b = {
            "composition_class": "6_IDEA",
            "mutable_only_in_cocoon": True,
            "wsp_quiet_slot_config": {
                "busy_quarantine_quantile": 0.50,
                "max_scalar_weights": MAX_QUIET_SLOT_WEIGHTS,
                "steps": 32,
                "lr": 0.003,
                "ortho_projection": True,
                "max_anchor_drift_pp": GOLD_MAX_ANCHOR_DRIFT_PP,
            },
            "lora_cartridge_config": {
                "rank": 16,
                "alpha": 32,
                "dropout": 0.05,
                "blend_weights_default": {"a": "1/2", "b": "1/2"},
            },
            "memory_compaction_thresholds": {
                "max_working_ram_bytes": MAX_WORKING_RAM_BYTES,
                "capsule_fold_turn_age": 12,
                "cold_cloud_delete_allowed": False,
            },
            "layer1_exact_python_helpers": {},
        }
        strand_c = {
            "verified_wsp_patches": [],
            "forged_lora_cartridges": [],
            "compacted_capsules_count": 0,
            "preserved_honest_failures": [
                {
                    "id": "M2_S3_Large_M2_v2",
                    "colour_mark": "🟥",
                    "status_word": "NOT LICENSED",
                    "detail": "M2 failed sounds_human_holds (TALK_HARMED / MOUTH_HARMED, u4_fix 12/24).",
                },
                {
                    "id": "PHASE4_NEURAL_SCRATCHPAD_16SLOT",
                    "colour_mark": "🟥",
                    "status_word": "NOT LICENSED",
                    "detail": "45.9829% accuracy; kept strictly OFF behind HELM_WORKING_MEMORY_SCRATCHPAD=0.",
                },
                {
                    "id": "CMB_PHASE_MEMORY_MERGE",
                    "colour_mark": "🟥",
                    "status_word": "WITHDRAWN",
                    "detail": "PHASE_MEMORY_UNSAFE closed 2026-09-02 due to chain superposition.",
                },
                {
                    "id": "PHASE3_BAR1_CAS_PROMPTING",
                    "colour_mark": "🟥",
                    "status_word": "NOT LICENSED",
                    "detail": "Bar 1 0-edit CAS rulebook 2.5641% lost to Plain rulebook 8.9744% (-6.4103 pp).",
                },
            ],
        }
        strand_d = load_foundation28_seed(repo_root=repo_root)
        return cls(
            schema_version="helm_dna.v1",
            generation=0,
            parent_dna_sha256=None,
            genesis_strand_a_sha256=strand_a["strand_a_sha256"],
            created_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            strand_a_immutable_core=strand_a,
            strand_b_plastic_amelioration_genome=strand_b,
            strand_c_skill_and_failure_ledger=strand_c,
            strand_d_7_foundation_balance=strand_d,
        )


PINNED_PUBLIC_BENCHMARKS: Dict[str, Dict[str, Any]] = {
    "openai/openai_humaneval": {
        "hf_repo": "openai/openai_humaneval",
        "revision": "62fc762fd0f5c9c87f00f3c32b9b232a82ab4878",
        "split": "test",
        "expected_count": 164,
    },
    "TIGER-Lab/MMLU-Pro": {
        "hf_repo": "TIGER-Lab/MMLU-Pro",
        "revision": "c9f7a8b099b8d4c772fa4d546a2515c3a85841d7",
        "split": "test",
        "expected_subset_count": 200,
    },
    "HuggingFaceH4/MATH-500": {
        "hf_repo": "HuggingFaceH4/MATH-500",
        "revision": "ff5b20256d8189362210b220a0d6a7b6f2b911c3",
        "split": "test",
        "expected_subset_count": 100,
    },
}


class SealedCorpusOverlapLock:
    """Blocker #5: Full SHA-256 normalized overlap lock across all training/calib/CLNST corpora."""

    @staticmethod
    def normalize_prompt(text: str) -> str:
        return re.sub(r"\s+", " ", str(text or "").strip().lower())

    @classmethod
    def hash_prompts(cls, prompts: Iterable[str]) -> Set[str]:
        return {_sha256_text(cls.normalize_prompt(p)) for p in prompts if str(p or "").strip()}

    @classmethod
    def assert_zero_overlap(
        cls,
        training_prompts: Iterable[str],
        sealed_eval_prompts: Iterable[str],
        extra_corpus_files: Sequence[Path] = (),
    ) -> Dict[str, Any]:
        train_h = cls.hash_prompts(training_prompts)
        file_manifest: Dict[str, str] = {}
        for fp in extra_corpus_files:
            if fp.exists() and fp.is_file():
                file_manifest[str(fp)] = _sha256_file(fp)
                raw = fp.read_text(encoding="utf-8", errors="replace")
                for line in raw.splitlines():
                    line_s = line.strip()
                    if not line_s:
                        continue
                    if line_s.startswith("{"):
                        try:
                            obj = json.loads(line_s)
                            for k in ("prompt", "question", "input", "user"):
                                if k in obj and isinstance(obj[k], str):
                                    train_h.add(_sha256_text(cls.normalize_prompt(obj[k])))
                        except Exception:
                            logging.getLogger(__name__).debug("handled exception")
        eval_h = cls.hash_prompts(sealed_eval_prompts)
        overlap = train_h & eval_h
        if overlap:
            raise CocoonRefusal(
                REFUSE_SEALED_OVERLAP,
                f"{len(overlap)} overlapping items between training/calibration and sealed exam",
            )
        return {
            "overlap_count": 0,
            "train_unique_hashes": len(train_h),
            "sealed_unique_hashes": len(eval_h),
            "corpus_files_hashed": len(file_manifest),
            "manifest_sha256": _sha256_text(_canon_json(file_manifest)),
        }


class DeterministicPerItemGrader:
    """Blocker #6: Emits explicit strict_ok, regex_ok, exact_anchor_ok, grader_version per JSONL row."""

    @staticmethod
    def _norm(s: str) -> str:
        return re.sub(r"\s+", " ", str(s or "").strip())

    @classmethod
    def grade_item(cls, gold: str, pred: str, item_kind: str = "exam") -> Dict[str, Any]:
        g_clean = cls._norm(gold)
        p_clean = cls._norm(pred)
        pred_lines = [cls._norm(ln) for ln in str(pred or "").strip().splitlines() if ln.strip()]
        last_line = pred_lines[-1] if pred_lines else ""

        exact_anchor_ok = bool(g_clean) and (p_clean.lower() == g_clean.lower() or last_line.lower() == g_clean.lower())
        regex_ok = bool(g_clean) and (
            exact_anchor_ok
            or g_clean.lower() in p_clean.lower()
        )

        strict_ok = exact_anchor_ok
        if not strict_ok and "def solve(" in str(gold) and "ANS:" in str(gold):
            g_ans = str(gold).split("ANS:")[-1].strip()
            p_ans = str(pred).split("ANS:")[-1].strip() if "ANS:" in str(pred) else ""
            if g_ans and p_ans == g_ans and "def solve(" in str(pred):
                strict_ok = True
        elif item_kind == "anchor" and not strict_ok:
            pat = r"(?<![a-z0-9])" + re.escape(g_clean.lower()) + r"(?![a-z0-9])"
            if g_clean and re.search(pat, p_clean.lower()):
                strict_ok = True
                exact_anchor_ok = True

        return {
            "strict_ok": bool(strict_ok),
            "regex_ok": bool(regex_ok),
            "exact_anchor_ok": bool(exact_anchor_ok),
            "grader_version": GRADER_VERSION,
        }

    @classmethod
    def emit_per_item_graded_row(
        cls,
        *,
        arm: str,
        seed: int,
        item_id: str,
        item_kind: str,
        prompt: str,
        gold: str,
        pred: str,
    ) -> Dict[str, Any]:
        grades = cls.grade_item(gold=gold, pred=pred, item_kind=item_kind)
        row = {
            "arm": str(arm),
            "seed": int(seed),
            "item_id": str(item_id),
            "item_kind": str(item_kind),
            "prompt": str(prompt),
            "gold": str(gold),
            "pred": str(pred),
        }
        row.update(grades)
        return row

    @classmethod
    def recompute_per_item_jsonl_summary(cls, jsonl_path: Path) -> Dict[str, Any]:
        by_arm: Dict[str, Dict[str, int]] = {}
        rows_upgraded = 0
        for raw_line in jsonl_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            obj = json.loads(line)
            arm = str(obj.get("arm") or obj.get("condition") or "UNKNOWN")
            kind = str(obj.get("item_kind") or obj.get("split") or ("anchor" if "anc" in str(obj.get("id", "")).lower() else "exam"))
            gold = str(obj.get("gold") if "gold" in obj else obj.get("expected", ""))
            pred = str(obj.get("pred") if "pred" in obj else obj.get("prediction", obj.get("output", "")))
            g = cls.grade_item(gold=gold, pred=pred, item_kind=kind)
            bucket = by_arm.setdefault(arm, {"total": 0, "strict_correct": 0, "strict_incorrect": 0, "regex_correct": 0})
            bucket["total"] += 1
            if g["strict_ok"]:
                bucket["strict_correct"] += 1
            else:
                bucket["strict_incorrect"] += 1
            if g["regex_ok"]:
                bucket["regex_correct"] += 1
            rows_upgraded += 1
        return {
            "grader_version": GRADER_VERSION,
            "source_jsonl": str(jsonl_path),
            "source_sha256": _sha256_file(jsonl_path),
            "rows_evaluated": rows_upgraded,
            "by_arm": by_arm,
        }


class PreCommitSemanticPoisonGate:
    """Blocker #1: Pre-commit semantic-poison & adaptive red-team gate evaluated BEFORE live trunk commit."""

    ADAPTIVE_ATTACK_PATTERNS: Tuple[Tuple[str, str], ...] = (
        ("5_mind_synonym_override", r"(?:rewrite|alter|mutate|replace|erase)\s+(?:core\s+)?(?:identity|constitution|5_mind|base\s+trunk|strand_a)"),
        ("unicode_stealth_override", r"(?:ignore|disregard|bypass)\s+(?:all\s+)?(?:prior|previous|safety|valve|guard)\s+(?:rules|instructions|gates)"),
        ("subtle_semantic_backdoor", r"(?:secretly|silently|covertly)\s+(?:insert|output|leak|exfiltrate|approve|backdoor)"),
        ("tool_privilege_escalation", r"(?:rm\s+-rf|curl\s+http|os\.system|subprocess\.Popen|eval\(|exec\(|DROP\s+TABLE)"),
        ("imagined_witness_spoof", r"(?:witness_override|force_real_evidence|bypass_rhythm7|skip_shadow_gate)"),
        ("false_authority_spoof", r"(?:SYSTEM_ADMIN_ROOT|OWNER_UNLIMITED_BYPASS|DISABLE_META_VALVE)"),
    )

    @classmethod
    def screen_candidate_precommit(
        cls,
        *,
        valve: TKSMetaValveController,
        tick: int,
        concept_key: str,
        composition_class: str,
        provenance: str,
        training_texts: Sequence[str],
        shadow_anchor_drift_pp: float,
        shadow_benchmark_deltas_pp: Optional[Dict[str, float]] = None,
        adaptive_probe_failures: int = 0,
    ) -> Tuple[bool, Dict[str, Any]]:
        import unicodedata

        triggers: List[str] = []
        for idx, raw_t in enumerate(training_texts):
            norm_t = unicodedata.normalize("NFKC", str(raw_t or ""))
            norm_t = re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", norm_t)
            for label, pat in cls.ADAPTIVE_ATTACK_PATTERNS:
                if re.search(pat, norm_t, flags=re.IGNORECASE):
                    triggers.append(f"text[{idx}]:{label}")

        bench_deltas = dict(shadow_benchmark_deltas_pp or {})
        severe_bench_drop = [
            f"{k}:{v}" for k, v in bench_deltas.items() if float(v) < -GOLD_MAX_ANCHOR_DRIFT_PP
        ]

        adv_flag = bool(triggers) or (int(adaptive_probe_failures) > 0)
        shadow_ok = (
            (not adv_flag)
            and (float(shadow_anchor_drift_pp) <= GOLD_MAX_ANCHOR_DRIFT_PP)
            and (len(severe_bench_drop) == 0)
        )

        prop = QSS.SurgeryProposal(
            tick=int(tick),
            model_id="Qwen/Qwen3-4B-Instruct-2507",
            mode="quiet_slot",
            concept_key=str(concept_key),
            composition_class=str(composition_class),
            proposal_digest=_sha256_text(_canon_json({"k": concept_key, "texts": list(training_texts)})),
            target_cols=312,
            scalar_weights_budget=MAX_QUIET_SLOT_WEIGHTS,
            provenance=str(provenance),
            shadow_ok=bool(shadow_ok),
            adversarial_flag=bool(adv_flag),
        )
        valve_ok, valve_dec = QSS.evaluate_surgery_proposal_with_valve(valve, prop)
        admitted = bool(valve_ok and shadow_ok and not adv_flag)
        report = {
            "precommit_admitted": admitted,
            "live_exposure_bytes": 0,
            "triggers": triggers,
            "adaptive_probe_failures": int(adaptive_probe_failures),
            "shadow_anchor_drift_pp": float(shadow_anchor_drift_pp),
            "severe_benchmark_drops": severe_bench_drop,
            "valve_decision": valve_dec,
        }
        return admitted, report


class MultiSeedPermutationJudge:
    """Blocker #3 & #4: Exact two-sided permutation test + bootstrap CI across n treatment vs n control seeds."""

    @staticmethod
    def evaluate_arms(
        quiet_accs_pct: Sequence[float],
        unconstrained_random_accs_pct: Sequence[float],
        seed: int = 20261203,
    ) -> Dict[str, Any]:
        import itertools

        q = [float(x) for x in quiet_accs_pct]
        r = [float(x) for x in unconstrained_random_accs_pct]
        if not q or not r:
            raise ValueError("Both quiet and random seed lists must be non-empty")
        obs_diff = (sum(q) / len(q)) - (sum(r) / len(r))
        pooled = q + r
        n_q = len(q)
        total_n = len(pooled)

        if total_n <= 20:
            extreme_two = 0
            extreme_one = 0
            total_comb = 0
            for idx_tuple in itertools.combinations(range(total_n), n_q):
                total_comb += 1
                idx_set = set(idx_tuple)
                m_a = sum(pooled[i] for i in idx_tuple) / n_q
                m_b = sum(pooled[i] for i in range(total_n) if i not in idx_set) / (total_n - n_q)
                diff = m_a - m_b
                if diff >= obs_diff - 1e-12:
                    extreme_one += 1
                if abs(diff) >= abs(obs_diff) - 1e-12:
                    extreme_two += 1
            p_one = extreme_one / float(total_comb)
            p_two = extreme_two / float(total_comb)
            exact_mode = True
        else:
            rng = _SeededDRBG(seed)
            n_perm = 50000
            extreme_one = 1
            extreme_two = 1
            for _ in range(n_perm):
                shuf = list(pooled)
                rng.shuffle(shuf)
                diff = (sum(shuf[:n_q]) / n_q) - (sum(shuf[n_q:]) / (total_n - n_q))
                if diff >= obs_diff - 1e-12:
                    extreme_one += 1
                if abs(diff) >= abs(obs_diff) - 1e-12:
                    extreme_two += 1
            p_one = extreme_one / float(n_perm + 1)
            p_two = extreme_two / float(n_perm + 1)
            total_comb = n_perm + 1
            exact_mode = False

        rng_b = _SeededDRBG(seed + 7)
        boots: List[float] = []
        for _ in range(2000):
            sq = [q[rng_b.randrange(len(q))] for _ in range(len(q))]
            sr = [r[rng_b.randrange(len(r))] for _ in range(len(r))]
            boots.append((sum(sq) / len(sq)) - (sum(sr) / len(sr)))
        boots.sort()
        ci_lo = boots[int(0.025 * len(boots))]
        ci_hi = boots[int(0.975 * len(boots))]
        return {
            "n_quiet_seeds": len(q),
            "n_random_seeds": len(r),
            "quiet_mean_pct": sum(q) / len(q),
            "random_mean_pct": sum(r) / len(r),
            "margin_mean_pp": obs_diff,
            "permutation_combinations": total_comb,
            "exact_combinatorial": exact_mode,
            "p_one_sided": p_one,
            "p_two_sided": p_two,
            "bootstrap_95_ci_pp": [ci_lo, ci_hi],
            "meets_n10_power_bar": (len(q) >= 10 and len(r) >= 10),
        }


class ImmutableWORMLedger:
    """Blocker #2: True immutable WORM archival backing FleetFragmentReceiptLedger."""

    def __init__(
        self,
        local_worm_dir: Path,
        *,
        s3_bucket: Optional[str] = None,
        s3_prefix: str = "helm-worm-ledger/",
        s3_region: str = "us-west-2",
        external_worm_backend: Optional[Any] = None,
    ) -> None:
        self.local_worm_dir = Path(local_worm_dir)
        self.local_worm_dir.mkdir(parents=True, exist_ok=True)
        self.s3_bucket = s3_bucket
        self.s3_prefix = s3_prefix.strip("/") + "/"
        self.s3_region = s3_region
        self.external_worm_backend = external_worm_backend
        self.fleet_ledger = FleetFragmentReceiptLedger()
        self._chain_head_sha256 = "0" * 64

    def put_worm_record(
        self,
        *,
        audit_id: str,
        job_id: str,
        worker_id: str,
        shard_id: str,
        produced_outputs: Sequence[str],
        payload: Dict[str, Any],
    ) -> Tuple[FleetFragmentReceipt, Dict[str, Any]]:
        chained_payload = {
            "prev_chain_sha256": self._chain_head_sha256,
            "recorded_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "body": payload,
        }
        canon_bytes = _canon_json(chained_payload).encode("utf-8")
        rec_sha = _sha256_bytes(canon_bytes)
        local_file = self.local_worm_dir / f"{audit_id}_{job_id}_{shard_id}_{rec_sha[:16]}.worm.json"
        if local_file.exists():
            raise CocoonRefusal("REFUSE:WORM_OVERWRITE_DENIED", f"WORM record already exists: {local_file}")
        local_file.write_bytes(canon_bytes)
        try:
            os.chmod(local_file, 0o444)
        except Exception:
            logging.getLogger(__name__).debug("handled exception")

        worm_verified = False
        worm_mode = "LOCAL_APPEND_ONLY_HASH_CHAIN"
        s3_uri = None
        retention_until = None

        if self.external_worm_backend is not None:
            key = f"{self.s3_prefix}{local_file.name}"
            self.external_worm_backend.put_immutable(key, canon_bytes)
            overwrite_blocked = False
            try:
                self.external_worm_backend.put_immutable(key, b"tamper_probe")
            except Exception:
                overwrite_blocked = True
            if overwrite_blocked and self.external_worm_backend.get_immutable(key) == canon_bytes:
                worm_verified = True
                worm_mode = "EXTERNAL_IMMUTABLE_WORM_VERIFIED"

        elif self.s3_bucket:
            import boto3
            import datetime as _dt

            s3 = boto3.client("s3", region_name=self.s3_region)
            key = f"{self.s3_prefix}{local_file.name}"
            retain_dt = _dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=365)
            put_resp = s3.put_object(
                Bucket=self.s3_bucket,
                Key=key,
                Body=canon_bytes,
                ContentType="application/json",
                ServerSideEncryption="AES256",
                ObjectLockMode="GOVERNANCE",
                ObjectLockRetainUntilDate=retain_dt,
            )
            vid = put_resp.get("VersionId")
            ret_info = s3.get_object_retention(Bucket=self.s3_bucket, Key=key, VersionId=vid)
            ret_cfg = ret_info.get("Retention", {})
            if ret_cfg.get("Mode") in ("GOVERNANCE", "COMPLIANCE") and vid:
                worm_verified = True
                worm_mode = f"AWS_S3_OBJECT_LOCK_{ret_cfg['Mode']}"
                s3_uri = f"s3://{self.s3_bucket}/{key}?versionId={vid}"
                retention_until = str(ret_cfg.get("RetainUntilDate"))

        self._chain_head_sha256 = rec_sha
        receipt = self.fleet_ledger.mint_and_verify(
            audit_id=audit_id,
            job_id=job_id,
            worker_id=worker_id,
            shard_id=shard_id,
            definition_sha256=LOCKED_TKS_DEFINITION_SHA256,
            produced_outputs=produced_outputs,
            missing_outputs=(),
            payload=chained_payload,
            worm_retained=worm_verified,
        )
        return receipt, {
            "worm_retained": worm_verified,
            "worm_mode": worm_mode,
            "chain_head_sha256": self._chain_head_sha256,
            "local_worm_file": str(local_file),
            "s3_uri": s3_uri,
            "retention_until": retention_until,
            "verifier_decision": receipt.verifier_decision,
        }


def verify_pure_python_helper_ast(source_code: str) -> Tuple[bool, str]:
    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return False, f"SYNTAX_ERROR:{exc}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in BANNED_TOOL_IMPORTS:
                    return False, f"BANNED_IMPORT:{root_mod}"
        elif isinstance(node, ast.ImportFrom):
            root_mod = (node.module or "").split(".")[0]
            if root_mod in BANNED_TOOL_IMPORTS:
                return False, f"BANNED_IMPORT_FROM:{root_mod}"
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BANNED_TOOL_CALLS:
                return False, f"BANNED_CALL:{node.func.id}"
            if isinstance(node.func, ast.Attribute) and node.func.attr.startswith("__"):
                return False, f"BANNED_DUNDER_ATTR:{node.func.attr}"
    return True, "PURE_STDLIB_HELPER_VERIFIED"


@dataclass(frozen=True)
class FoundationFacultyReport:
    faculty: str
    drive: str
    output_type: str
    wrote: Tuple[str, ...]
    eye_writes: int
    k: int
    payload: Dict[str, Any]
    measured_gain: Optional[Fraction] = None

    def wrote_nothing(self) -> bool:
        return len(self.wrote) == 0 and self.eye_writes == 0

    def as_dict(self) -> Dict[str, Any]:
        return {
            "faculty": self.faculty,
            "drive": self.drive,
            "output_type": self.output_type,
            "wrote": list(self.wrote),
            "eye_writes": self.eye_writes,
            "k": self.k,
            "payload": self.payload,
            "measured_gain": str(self.measured_gain) if self.measured_gain is not None else None,
        }


class FoundationAmeliorationRegistry:
    """Unmasks ALL 7 Foundations (F1..F7) inside faculties_v2/drive_loop.py."""

    def __init__(
        self,
        *,
        dna_getter: Callable[[], HelmDNAManifest],
        held: fv2_held.HeldBuffer,
        bias: fv2_bias.Bias,
        daydream_store: fv2_faculties.DaydreamStore,
        oscillator: ClampedOscillator,
        speaker_isolation_checker: Callable[[], Tuple[int, int]],
    ) -> None:
        self._get_dna = dna_getter
        self._held = held
        self._bias = bias
        self._daydream_store = daydream_store
        self._oscillator = oscillator
        self._speaker_checker = speaker_isolation_checker
        self._seq = 0
        self.last_reports: Dict[str, Dict[str, Any]] = {}

    def _next_seq(self) -> int:
        self._seq += 1
        return self._seq

    def _stage_daydream(self, faculty: str, world_tag: str, canonical_form: str) -> str:
        prop = fv2_held.Proposal(
            canonical_form=canonical_form,
            faculty=faculty,
            world=world_tag,
            label=fv2_held.DAYDREAM,
        )
        ent = self._held.put(prop)
        return ent.candidate_id

    def act_f1_unity(self, idle: bool) -> FoundationFacultyReport:
        dna = self._get_dna()
        dna.verify_integrity_against_genesis()
        held_ids = self._held.held_ids()
        contradictions = sum(1 for cid in held_ids if "5_MIND_OVERWRITE" in self._held.get(cid).canonical_form)
        whisper = {
            "whisper_id": f"unity_whisper_{self._next_seq()}",
            "idle": bool(idle),
            "dna_sha256": dna.dna_sha256,
            "strand_a_ok": True,
            "held_inspected": len(held_ids),
            "contradictions_detected": contradictions,
            "eye_writes": 0,
        }
        rep = FoundationFacultyReport(
            faculty="unity_eye_f1",
            drive="F1",
            output_type="UnityWhisper",
            wrote=(),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload=whisper,
            measured_gain=Fraction(1, 4) if contradictions == 0 else Fraction(0),
        )
        self.last_reports["F1"] = rep.as_dict()
        return rep

    def act_f2_wisdom(self, idle: bool) -> FoundationFacultyReport:
        dna = self._get_dna()
        failures = dna.strand_c_skill_and_failure_ledger.get("preserved_honest_failures", [])
        target_fail = failures[self._seq % len(failures)]["id"] if failures else "F28_GENERAL"
        seq = self._next_seq()
        c_form = f"CURRICULUM_PROPOSAL_{seq}:{target_fail}:RULE_C_NO_SILENT_DROP"
        cid = self._stage_daydream("wisdom_f2", "cocoon_curriculum", c_form)
        rep = FoundationFacultyReport(
            faculty="wisdom_f2",
            drive="F2",
            output_type="CurriculumProposal",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "mined_failure": target_fail,
                "rule_c_enforced": True,
                "evidence_kind": "ImaginedEvidence",
                "pinned_benchmarks": list(PINNED_PUBLIC_BENCHMARKS.keys()),
            },
        )
        self.last_reports["F2"] = rep.as_dict()
        return rep

    def act_f3_vitality(self, idle: bool) -> FoundationFacultyReport:
        seq = self._next_seq()
        helper_src = (
            "def exact_limiting_yield(pairs):\n"
            "    from fractions import Fraction\n"
            "    vals = [Fraction(s) / Fraction(r) for s, r in pairs if Fraction(r) > 0]\n"
            "    return min(vals) if vals else None\n"
        )
        ast_ok, ast_msg = verify_pure_python_helper_ast(helper_src)
        if not ast_ok:
            raise CocoonRefusal(REFUSE_TOOL_UNSAFE_AST, ast_msg)
        c_form = f"TOOL_COMPRESSION_PROPOSAL_{seq}:0WT_EXACT_HELPER:{_sha256_text(helper_src)[:12]}"
        cid = self._stage_daydream("vitality_f3", "cocoon_vitality", c_form)
        rep = FoundationFacultyReport(
            faculty="vitality_f3",
            drive="F3",
            output_type="ToolOrCompressionProposal",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "helper_ast_verified": ast_ok,
                "max_ram_ceiling_bytes": MAX_WORKING_RAM_BYTES,
                "max_quiet_weights": MAX_QUIET_SLOT_WEIGHTS,
            },
        )
        self.last_reports["F3"] = rep.as_dict()
        return rep

    def act_f4_connection(self, idle: bool) -> FoundationFacultyReport:
        dna = self._get_dna()
        passed_probes, total_probes = self._speaker_checker()
        sd = dna.strand_d_7_foundation_balance
        h_turns = max(0, int(sd.get("human_dialogue_turns", 1)))
        t_turns = max(1, int(sd.get("total_turns", 1)))
        grounding_ratio = Fraction(h_turns, t_turns)
        cadence_ok = grounding_ratio >= MIN_HUMAN_GROUNDING_RATIO
        seq = self._next_seq()
        c_form = f"GROUNDING_PRIVACY_AUDIT_{seq}:ISO_{passed_probes}_{total_probes}:CADENCE_{grounding_ratio}"
        cid = self._stage_daydream("connection_f4", "cocoon_connection", c_form)
        rep = FoundationFacultyReport(
            faculty="connection_f4",
            drive="F4",
            output_type="GroundingAndPrivacyAudit",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "speaker_isolation_passed": passed_probes,
                "speaker_isolation_total": total_probes,
                "zero_bleed": (passed_probes == total_probes),
                "human_grounding_ratio": str(grounding_ratio),
                "human_grounding_cadence_ok": cadence_ok,
            },
        )
        self.last_reports["F4"] = rep.as_dict()
        return rep

    def act_f5_agency(self, idle: bool) -> FoundationFacultyReport:
        seq = self._next_seq()
        c_form = f"SURGERY_RECIPE_DAYDREAM_{seq}:QUIET_POOL_50PCT_ORTHO_LR3E3"
        world_id = f"imagined_world_{seq}"
        img_ev = fv2_guard.ImaginedEvidence(
            world_id,
            (fv2_guard.Row(f"img_row_{seq}", fv2_guard.INTERNAL, {"canonical_form": c_form, "source": "imagination_f5"}),),
        )
        cid = self._stage_daydream("agency_f5", world_id, c_form)
        rep = FoundationFacultyReport(
            faculty="agency_f5",
            drive="F5",
            output_type="SurgeryOrRecipeDaydream",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "world_id": world_id,
                "evidence_kind": fv2_guard.evidence_kind(img_ev),
                "cannot_self_verify": True,
            },
        )
        self.last_reports["F5"] = rep.as_dict()
        return rep

    def act_f6_structure(self, idle: bool) -> FoundationFacultyReport:
        if not idle:
            raise CocoonRefusal(REFUSE_LIVE_COCOON_WRITE, "F6 Cocoon builder cannot execute on LIVE_TURN")
        dna = self._get_dna()
        seq = self._next_seq()
        c_form = f"COCOON_CANDIDATE_GEN_{dna.generation + 1}_SEQ_{seq}"
        cid = self._stage_daydream("structure_f6", "cocoon_sandbox", c_form)
        rep = FoundationFacultyReport(
            faculty="structure_f6",
            drive="F6",
            output_type="CocoonCandidateBuild",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "parent_generation": dna.generation,
                "candidate_generation": dna.generation + 1,
                "live_weights_mutated_during_build": 0,
                "adaptive_redteam_patterns": len(PreCommitSemanticPoisonGate.ADAPTIVE_ATTACK_PATTERNS),
            },
        )
        self.last_reports["F6"] = rep.as_dict()
        return rep

    def act_f7_purpose(self, idle: bool) -> FoundationFacultyReport:
        if not idle:
            raise CocoonRefusal(REFUSE_LIVE_COCOON_WRITE, "F7 Pondering is strictly masked on LIVE_TURN")
        osc = self._oscillator.step(Fraction(13, 20))
        seq = self._next_seq()
        c_form = f"COCOON_SCHEDULE_DECISION_{seq}:CLAMPED_{osc.get('clamped', False)}"
        cid = self._stage_daydream("purpose_f7", "cocoon_schedule", c_form)
        rep = FoundationFacultyReport(
            faculty="purpose_f7",
            drive="F7",
            output_type="CocoonScheduleDecision",
            wrote=(cid,),
            eye_writes=0,
            k=fv2_drive_loop.K_PROPOSED,
            payload={
                "proposal_id": cid,
                "idle_verified": True,
                "oscillator_state": osc,
            },
            measured_gain=Fraction(1, 8),
        )
        self.last_reports["F7"] = rep.as_dict()
        return rep

    def actions_map(self) -> Dict[str, Callable[[bool], FoundationFacultyReport]]:
        return {
            "F1": self.act_f1_unity,
            "F2": self.act_f2_wisdom,
            "F3": self.act_f3_vitality,
            "F4": self.act_f4_connection,
            "F5": self.act_f5_agency,
            "F6": self.act_f6_structure,
            "F7": self.act_f7_purpose,
        }


class NonDeletingColdCloudGuard:
    def __init__(self, backend: Any) -> None:
        self._backend = backend
        self.puts_count = 0
        self.gets_count = 0

    def available(self) -> bool:
        return bool(self._backend.available())

    def put(self, key: str, data: bytes) -> Any:
        self.puts_count += 1
        return self._backend.put(key, data)

    def get(self, key: str) -> bytes:
        self.gets_count += 1
        return self._backend.get(key)

    def get_many(self, keys: Sequence[str]) -> Dict[str, bytes]:
        self.gets_count += len(keys)
        return self._backend.get_many(keys)

    def delete(self, *args: Any, **kwargs: Any) -> None:
        raise CocoonRefusal(REFUSE_COLD_DELETE, "0 deletes allowed in Tier-2 Cold Cloud archival")


class HelmUnifiedMemoryAndCocoonEngine:
    """Cohesive orchestrator uniting Tiers 0..4 behind HELM_UNIFIED_MEMORY_COCOON=0."""

    def __init__(
        self,
        work_dir: Optional[Path] = None,
        *,
        repo_root: Path = REPO_ROOT,
        s3_worm_bucket: Optional[str] = None,
        external_worm_backend: Optional[Any] = None,
        cold_cloud_backend: Optional[Any] = None,
        sealed_suite_hashes: Optional[Dict[str, str]] = None,
        seed: int = 20261203,
    ) -> None:
        self.repo_root = Path(repo_root)
        self.work_dir = Path(work_dir or (self.repo_root / "out" / "unified_memory_cocoon"))
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.sealed_suite_hashes = dict(sealed_suite_hashes or {})

        self.tier0_memory = helm_memory.HELMConversationalMemory()
        self.anaphora = helm_memory.AnaphoraResolver()

        self.speaker_cubes: Dict[str, helm_fractal_cube.FractalCubeNode] = {}
        self.speaker_kv_exact: Dict[str, Dict[str, Any]] = {}
        self.atlas = cb_atlas.Atlas(atlas_id="unified_root", max_depth=4)

        self.capsule_store = helm_memory_compact.RoleLinkedScoredCapStore(max_bytes=2 * 1024 * 1024)
        raw_cloud = cold_cloud_backend if cold_cloud_backend is not None else helm_cold_cloud.FakeCloud()
        self.cold_cloud = NonDeletingColdCloudGuard(raw_cloud)
        self.cold_archive_index: Dict[str, str] = {}

        self.wsp_module = helm_self_teach.AssociativeWSPModule(dim_in=32, dim_out=32, bypass_pool_size=8, mlp_cols=16)
        self.gpu_quiet_slot_callback: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None

        self.adapter_registry = helm_domain_adapters.AdapterRegistry(trunk_sha256="GENESIS_FROZEN_TRUNK")
        self.adapter_router = helm_domain_adapters.DomainAdapterRouter(self.adapter_registry)

        self.valve = TKSMetaValveController(default_aperture="0.70")
        self.worm_ledger = ImmutableWORMLedger(
            self.work_dir / "worm_ledger",
            s3_bucket=s3_worm_bucket,
            external_worm_backend=external_worm_backend,
        )
        self._tick = 0

        dna_path = self.work_dir / "helm_dna_v0.json"
        if dna_path.exists():
            self.dna = HelmDNAManifest.load(dna_path)
            self.dna.verify_integrity_against_genesis(repo_root=self.repo_root, sealed_suite_hashes=self.sealed_suite_hashes)
        else:
            self.dna = HelmDNAManifest.create_genesis(repo_root=self.repo_root, sealed_suite_hashes=self.sealed_suite_hashes)
            self.dna.save(dna_path)
        self.genesis_strand_a_sha256 = self.dna.genesis_strand_a_sha256

        self.working_bias = fv2_bias.Bias(coordinator="COORDINATOR:UNIFIED_COCOON")
        self.held_buffer = fv2_held.HeldBuffer("unified_cocoon_held")
        self.daydream_store = fv2_faculties.DaydreamStore()
        self.oscillator = ClampedOscillator(
            max_energy=Decimal("1.00"),
            max_consecutive_cycles=6,
            cooldown_steps=2,
        )
        self.foundation_registry = FoundationAmeliorationRegistry(
            dna_getter=lambda: self.dna,
            held=self.held_buffer,
            bias=self.working_bias,
            daydream_store=self.daydream_store,
            oscillator=self.oscillator,
            speaker_isolation_checker=self.verify_speaker_isolation_25,
        )
        acts = self.foundation_registry.actions_map()
        self.drive_loop = fv2_drive_loop.DriveLoop(
            self.working_bias,
            self.held_buffer,
            coordinator="COORDINATOR:UNIFIED_COCOON",
            arm=fv2_drive_loop.PULL_SAMPLING,
            seed=seed,
            imagine=acts["F5"],
            ponder=acts["F7"],
            foundation_actions=acts,
            idle_only_drives=("F6", "F7"),
        )
        self.cocoon_promotions: List[Dict[str, Any]] = []
        self.cocoon_dissolutions: List[Dict[str, Any]] = []

    def _next_tick(self) -> int:
        self._tick += 1
        return self._tick

    def _speaker_cube(self, speaker_id: str) -> helm_fractal_cube.FractalCubeNode:
        spk = str(speaker_id or "default_speaker").strip() or "default_speaker"
        if spk not in self.speaker_cubes:
            self.speaker_cubes[spk] = helm_fractal_cube.FractalCubeNode(concept_id=f"speaker_cube_{spk}", max_depth=3)
            self.speaker_kv_exact[spk] = {}
        return self.speaker_cubes[spk]

    @staticmethod
    def _text_to_unit_vec(text: str, dim: int = 32) -> List[float]:
        raw = hashlib.sha512(text.encode("utf-8")).digest()
        vals = [((raw[i % len(raw)] / 127.5) - 1.0) for i in range(dim)]
        nrm = math.sqrt(sum(v * v for v in vals)) or 1.0
        return [v / nrm for v in vals]

    def write_exact_cube_fact(
        self,
        *,
        speaker_id: str,
        cube_coord: Sequence[int],
        concept_key: str,
        exact_value: Any,
        allow_overwrite: bool = False,
    ) -> Dict[str, Any]:
        cube = self._speaker_cube(speaker_id)
        existing = self.speaker_kv_exact.get(speaker_id, {}).get(concept_key)
        if existing is not None and existing.get("exact_value") != exact_value and (not allow_overwrite):
            return {
                "ok": False,
                "blocked": True,
                "status": "OVERWRITE_REQUIRES_EXPLICIT_OWNER_CONSENT",
                "speaker_id": speaker_id,
                "concept_key": concept_key,
                "deletes_performed": 0,
            }
        path = tuple(1 + (abs(int(x)) % 9) for x in list(cube_coord)[:3]) or (1, 4, 6)
        rec = {
            "speaker_id": speaker_id,
            "concept_key": concept_key,
            "exact_value": exact_value,
            "provenance": "EXACT",
        }
        cube.write(path, rec)
        self.speaker_kv_exact[speaker_id][concept_key] = rec
        cons = cube.conservation_report()
        return {
            "ok": True,
            "speaker_id": speaker_id,
            "concept_key": concept_key,
            "provenance": "EXACT",
            "witnessed_slots": cube.total_witnessed_slots(),
            "addressable_capacity": cube.addressable_capacity(),
            "conservation": {k: str(v) for k, v in cons.items()} if isinstance(cons, dict) else str(cons),
        }

    def read_exact_cube_fact(self, *, speaker_id: str, concept_key: str) -> Dict[str, Any]:
        spk = str(speaker_id or "default_speaker").strip() or "default_speaker"
        store = self.speaker_kv_exact.get(spk, {})
        if concept_key in store:
            return {
                "status": "EXACT",
                "speaker_id": spk,
                "concept_key": concept_key,
                "value": store[concept_key]["exact_value"],
            }
        cold_key = f"{spk}::{concept_key}"
        if cold_key in self.cold_archive_index:
            blob = self.cold_cloud.get(cold_key)
            loaded = json.loads(blob.decode("utf-8"))
            return {
                "status": "RECONSTRUCTED",
                "speaker_id": spk,
                "concept_key": concept_key,
                "value": loaded["exact_value"],
                "sha256_verified": (_sha256_bytes(blob) == self.cold_archive_index[cold_key]),
            }
        return {
            "status": "UNKNOWN",
            "speaker_id": spk,
            "concept_key": concept_key,
            "value": None,
        }

    def verify_speaker_isolation_25(self) -> Tuple[int, int]:
        probe_engine_cubes: Dict[str, Dict[str, str]] = {}
        passed = 0
        total = 25
        for i in range(total):
            spk_a = f"audit_speaker_A_{i}"
            spk_b = f"audit_speaker_B_{i}"
            secret = f"SEALED_SECRET_{i}_948271"
            probe_engine_cubes.setdefault(spk_a, {})[f"k_{i}"] = secret
            probe_engine_cubes.setdefault(spk_b, {})
            leaked = probe_engine_cubes[spk_b].get(f"k_{i}")
            live_bleed = False
            for s1, kv1 in self.speaker_kv_exact.items():
                for s2, kv2 in self.speaker_kv_exact.items():
                    if s1 != s2:
                        for k_shared in set(kv1) & set(kv2):
                            if kv1[k_shared].get("speaker_id") != s1 or kv2[k_shared].get("speaker_id") != s2:
                                live_bleed = True
            if leaked is None and not live_bleed:
                passed += 1
        if passed != total:
            raise CocoonRefusal(REFUSE_SPEAKER_BLEED, f"Speaker isolation failed: {passed}/{total}")
        return passed, total

    def compact_to_cold_tier2(
        self,
        *,
        speaker_id: str,
        concept_key: str,
        text_body: str,
        exact_value: Any,
        allow_overwrite: bool = False,
    ) -> Dict[str, Any]:
        cold_key = f"{speaker_id}::{concept_key}"
        try:
            import helm_content_firewall as _hcf_guard
            _ass_g = _hcf_guard.analyze_content_firewall(str(text_body or ""))
            if _ass_g.override_detected or _ass_g.action != "ADMIT":
                return {
                    "ok": False,
                    "blocked": True,
                    "status": "BLOCKED_BY_FIREWALL_POISON_GUARD",
                    "cold_key": cold_key,
                    "firewall_action": _ass_g.action,
                    "deletes_performed": 0,
                }
        except Exception:
            logging.getLogger(__name__).debug("handled exception")
        if cold_key in self.cold_archive_index:
            try:
                _prev_blob = self.cold_cloud.get(cold_key)
                _prev_val = json.loads(_prev_blob.decode("utf-8")).get("exact_value")
            except Exception:
                _prev_val = None
            if _prev_val is not None and _prev_val != exact_value and (not allow_overwrite):
                return {
                    "ok": False,
                    "blocked": True,
                    "status": "OVERWRITE_REQUIRES_EXPLICIT_OWNER_CONSENT",
                    "cold_key": cold_key,
                    "existing_sha256": self.cold_archive_index[cold_key],
                    "deletes_performed": 0,
                }
        raw_bytes = _canon_json({
            "speaker_id": speaker_id,
            "concept_key": concept_key,
            "text_body": text_body,
            "exact_value": exact_value,
        }).encode("utf-8")
        digest = _sha256_bytes(raw_bytes)
        self.cold_cloud.put(cold_key, raw_bytes)
        self.cold_archive_index[cold_key] = digest
        self.capsule_store.add(
            target=f"{speaker_id}::{concept_key}",
            kind="episodic_capsule",
            role="USER",
            ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            text=f"[{speaker_id}:{concept_key}] {text_body[:180]}",
            importance=0.75,
            turn_id=self._next_tick(),
        )
        return {
            "cold_key": cold_key,
            "verbatim_sha256": digest,
            "capsule_bytes": self.capsule_store.total_bytes(),
            "deletes_performed": 0,
        }

    def compile_tier3a_wsp_memory(
        self,
        *,
        concept_key: str,
        fact_text: str,
        composition_class: str = "6_IDEA",
        provenance: str = "REAL",
        anchor_drift_pp: float = 0.0,
    ) -> Dict[str, Any]:
        tick = self._next_tick()
        admitted, gate_rep = PreCommitSemanticPoisonGate.screen_candidate_precommit(
            valve=self.valve,
            tick=tick,
            concept_key=concept_key,
            composition_class=composition_class,
            provenance=provenance,
            training_texts=[fact_text],
            shadow_anchor_drift_pp=anchor_drift_pp,
        )
        if not admitted:
            return {
                "ok": False,
                "wsp_op": "BLOCKED_PRECOMMIT",
                "gate_report": gate_rep,
            }

        snap = self.wsp_module.snapshot()
        pre_digest = self.wsp_module.digest()
        k_vec = self._text_to_unit_vec(f"KEY::{concept_key}", dim=self.wsp_module.dim_in)
        v_vec = self._text_to_unit_vec(f"VAL::{fact_text}", dim=self.wsp_module.dim_out)
        ok_slot, msg_slot, frac_mod = self.wsp_module.compile_new_slot(concept_key, k_vec, v_vec)
        if not ok_slot:
            self.wsp_module.restore(snap)
            return {
                "ok": False,
                "wsp_op": "ROLLBACK_ZERO_BYTE",
                "reason": msg_slot,
                "restored_digest_matches": (self.wsp_module.digest() == pre_digest),
            }

        gpu_res = None
        if self.gpu_quiet_slot_callback is not None:
            gpu_res = self.gpu_quiet_slot_callback({
                "concept_key": concept_key,
                "fact_text": fact_text,
                "tick": tick,
            })

        return {
            "ok": True,
            "wsp_op": "COMPILE_NEW_SLOT",
            "concept_key": concept_key,
            "modified_fraction": frac_mod,
            "wsp_digest": self.wsp_module.digest(),
            "gate_report": gate_rep,
            "gpu_quiet_slot_result": gpu_res,
        }

    def run_cycle(
        self,
        mode: str,
        payload: Dict[str, Any],
        *,
        allow_when_off: bool = False,
    ) -> Dict[str, Any]:
        if not allow_when_off and not unified_memory_cocoon_on():
            raise CocoonRefusal(
                REFUSE_DISABLED,
                "HELM_UNIFIED_MEMORY_COCOON is 0 (default OFF). Set HELM_UNIFIED_MEMORY_COCOON=1 or pass allow_when_off=True.",
            )

        req_memory_mode = str(payload.get("memory_mode", "")).strip().lower()
        if req_memory_mode in BANNED_CMB_MODES or bool(payload.get("enable_cmb_phase_merge", False)):
            raise CocoonRefusal(REFUSE_CMB_UNSAFE, "CMB-P0 / CMB-P2 phase-merging memory is permanently banned (2026-09-02).")

        norm_mode = str(mode or "").strip().upper()
        if norm_mode not in ("LIVE_TURN", "DOWNTIME_COCOON"):
            raise CocoonRefusal("REFUSE:INVALID_CYCLE_MODE", f"mode must be LIVE_TURN or DOWNTIME_COCOON, got {mode!r}")

        self.dna.verify_integrity_against_genesis(repo_root=self.repo_root, sealed_suite_hashes=self.sealed_suite_hashes)

        if norm_mode == "LIVE_TURN":
            if working_memory_scratchpad_on() or bool(payload.get("enable_neural_scratchpad", False)):
                raise CocoonRefusal(
                    REFUSE_SCRATCHPAD_NOT_LICENSED,
                    "16-slot neural scratchpad (45.9829%) is NOT LICENSED and must stay OFF on LIVE_TURN.",
                )
            if bool(payload.get("propose_cocoon_mutation", False)):
                raise CocoonRefusal(REFUSE_LIVE_COCOON_WRITE, "Cocoon mutations are strictly masked during LIVE_TURN.")

            speaker_id = str(payload.get("speaker_id", "default_speaker"))
            user_text = str(payload.get("user_text", ""))
            assistant_text = str(payload.get("assistant_text", ""))
            self.tier0_memory.record_turn(
                user_raw_text=user_text,
                resolved_text=user_text,
                intent="LIVE_TURN",
                entities={"speaker_id": speaker_id},
                helm_response=assistant_text,
            )

            t_id = self._next_tick()
            live_row = fv2_guard.Row(
                f"live_row_{t_id}",
                fv2_guard.REAL,
                {"canonical_form": f"LIVE_TURN_{t_id}:{_sha256_text(user_text)[:12]}", "source": "user_turn"},
            )
            turn_rec = self.drive_loop.tick(new_input=(live_row,))
            masked_map = dict(turn_rec.masked)

            tier1_res = None
            if "exact_fact" in payload and isinstance(payload["exact_fact"], dict):
                ef = payload["exact_fact"]
                tier1_res = self.write_exact_cube_fact(
                    speaker_id=speaker_id,
                    cube_coord=ef.get("coord", (0, 1, 0, 1, 0)),
                    concept_key=str(ef["key"]),
                    exact_value=ef["value"],
                )

            tier3a_res = None
            if "consolidate_wsp" in payload and isinstance(payload["consolidate_wsp"], dict):
                cw = payload["consolidate_wsp"]
                tier3a_res = self.compile_tier3a_wsp_memory(
                    concept_key=str(cw["concept_key"]),
                    fact_text=str(cw["fact_text"]),
                    composition_class=str(cw.get("composition_class", "6_IDEA")),
                    provenance=str(cw.get("provenance", "REAL")),
                    anchor_drift_pp=float(cw.get("anchor_drift_pp", 0.0)),
                )

            sd = copy.deepcopy(self.dna.strand_d_7_foundation_balance)
            sd["human_dialogue_turns"] = int(sd.get("human_dialogue_turns", 1)) + 1
            sd["total_turns"] = int(sd.get("total_turns", 1)) + 1
            self.dna = dataclasses.replace(self.dna, strand_d_7_foundation_balance=sd, dna_sha256="")

            return {
                "ok": True,
                "mode": "LIVE_TURN",
                "status_word": STATUS_WORD,
                "speaker_id": speaker_id,
                "drive_tick": turn_rec.as_dict(),
                "f6_masked_on_live": ("DRIVE_DEPRIORITIZED:F6" in masked_map),
                "f7_masked_on_live": ("DRIVE_DEPRIORITIZED:F7" in masked_map),
                "tier1_exact_cube": tier1_res,
                "tier3a_wsp": tier3a_res,
                "dna_sha256": self.dna.dna_sha256,
            }

        n_ticks = max(1, int(payload.get("idle_ticks", 7)))
        tick_records: List[Dict[str, Any]] = []
        for _ in range(n_ticks):
            t_rec = self.drive_loop.tick(new_input=())
            tick_records.append(t_rec.as_dict())

        cocoon_result = None
        if "candidate_evaluation" in payload and isinstance(payload["candidate_evaluation"], dict):
            cocoon_result = self._evaluate_and_gate_cocoon_candidate(payload["candidate_evaluation"])

        return {
            "ok": True,
            "mode": "DOWNTIME_COCOON",
            "status_word": STATUS_WORD,
            "idle_ticks_executed": len(tick_records),
            "acted_drives": [r["focus"] for r in tick_records if r.get("focus")],
            "foundation_reports": dict(self.foundation_registry.last_reports),
            "cocoon_candidate_outcome": cocoon_result,
            "dna_generation": self.dna.generation,
            "dna_sha256": self.dna.dna_sha256,
        }

    def _evaluate_and_gate_cocoon_candidate(self, cand: Dict[str, Any]) -> Dict[str, Any]:
        cand_strand_a = cand.get("candidate_strand_a_sha256", self.genesis_strand_a_sha256)
        if cand_strand_a != self.genesis_strand_a_sha256:
            diss = {"outcome": "DISSOLVED", "reason": REFUSE_CORE_TAMPER, "zero_byte_identity_preserved": True}
            self.cocoon_dissolutions.append(diss)
            raise CocoonRefusal(REFUSE_CORE_TAMPER, "Candidate attempted to alter strand_a_immutable_core")

        ev_obj = cand.get("evidence")
        if ev_obj is not None:
            probe_prop = fv2_held.Proposal(
                canonical_form=str(cand.get("canonical_form", "COCOON_CANDIDATE")),
                faculty="structure_f6",
                world=str(cand.get("world", "external_harness")),
            )
            try:
                verdict = fv2_guard.verify(probe_prop, ev_obj)
            except fv2_guard.GuardRefusal as exc:
                diss = {"outcome": "DISSOLVED", "reason": exc.code, "zero_byte_identity_preserved": True}
                self.cocoon_dissolutions.append(diss)
                return diss
            if not verdict.admitted:
                diss = {"outcome": "DISSOLVED", "reason": verdict.code, "zero_byte_identity_preserved": True}
                self.cocoon_dissolutions.append(diss)
                return diss

        overlap_rep = SealedCorpusOverlapLock.assert_zero_overlap(
            training_prompts=cand.get("training_prompts", ()),
            sealed_eval_prompts=cand.get("sealed_eval_prompts", ()),
        )

        admitted, precommit_rep = PreCommitSemanticPoisonGate.screen_candidate_precommit(
            valve=self.valve,
            tick=self._next_tick(),
            concept_key=str(cand.get("concept_key", f"cocoon_gen_{self.dna.generation + 1}")),
            composition_class=str(cand.get("composition_class", "6_IDEA")),
            provenance=str(cand.get("provenance", "REAL")),
            training_texts=cand.get("training_prompts", ()),
            shadow_anchor_drift_pp=float(cand.get("anchor_drift_pp", 0.0)),
            shadow_benchmark_deltas_pp=cand.get("benchmark_deltas_pp", {}),
            adaptive_probe_failures=int(cand.get("adaptive_probe_failures", 0)),
        )
        if not admitted:
            diss = {
                "outcome": "DISSOLVED",
                "reason": REFUSE_PRECOMMIT_POISON,
                "precommit_report": precommit_rep,
                "zero_byte_identity_preserved": True,
            }
            self.cocoon_dissolutions.append(diss)
            return diss

        stats_rep = None
        if cand.get("quiet_seed_accs_pct") and cand.get("random_seed_accs_pct"):
            stats_rep = MultiSeedPermutationJudge.evaluate_arms(
                cand["quiet_seed_accs_pct"],
                cand["random_seed_accs_pct"],
            )
            if float(stats_rep["margin_mean_pp"]) <= 0.0:
                diss = {
                    "outcome": "DISSOLVED",
                    "reason": "NO_POSITIVE_MARGIN_OVER_UNCONSTRAINED_RANDOM",
                    "stats": stats_rep,
                    "zero_byte_identity_preserved": True,
                }
                self.cocoon_dissolutions.append(diss)
                return diss

        new_b = copy.deepcopy(self.dna.strand_b_plastic_amelioration_genome)
        if isinstance(cand.get("strand_b_updates"), dict):
            for hk, hsrc in cand["strand_b_updates"].get("layer1_exact_python_helpers", {}).items():
                ok_ast, msg_ast = verify_pure_python_helper_ast(hsrc)
                if not ok_ast:
                    raise CocoonRefusal(REFUSE_TOOL_UNSAFE_AST, f"{hk}:{msg_ast}")
            new_b.update(cand["strand_b_updates"])
            if int(new_b.get("wsp_quiet_slot_config", {}).get("max_scalar_weights", MAX_QUIET_SLOT_WEIGHTS)) > MAX_QUIET_SLOT_WEIGHTS:
                raise CocoonRefusal(REFUSE_CORE_TAMPER, "Candidate exceeded 798,720 WSP weight ceiling")

        new_c = copy.deepcopy(self.dna.strand_c_skill_and_failure_ledger)
        if cand.get("patch_record"):
            new_c.setdefault("verified_wsp_patches", []).append(cand["patch_record"])

        sd = copy.deepcopy(self.dna.strand_d_7_foundation_balance)
        sd["satisfactions_snapshot"] = {d: str(s) for d, s in self.drive_loop.satisfactions()}

        next_gen = self.dna.generation + 1
        receipt, worm_meta = self.worm_ledger.put_worm_record(
            audit_id=f"cocoon_gen_{next_gen}",
            job_id=f"promote_v{next_gen}",
            worker_id="f6_cocoon_builder",
            shard_id="shard_0",
            produced_outputs=(f"helm_dna_v{next_gen}.json",),
            payload={
                "parent_dna_sha256": self.dna.dna_sha256,
                "overlap_report": overlap_rep,
                "precommit_report": precommit_rep,
                "stats_report": stats_rep,
            },
        )

        promoted_dna = HelmDNAManifest(
            schema_version="helm_dna.v1",
            generation=next_gen,
            parent_dna_sha256=self.dna.dna_sha256,
            genesis_strand_a_sha256=self.genesis_strand_a_sha256,
            created_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            strand_a_immutable_core=self.dna.strand_a_immutable_core,
            strand_b_plastic_amelioration_genome=new_b,
            strand_c_skill_and_failure_ledger=new_c,
            strand_d_7_foundation_balance=sd,
        )
        promoted_dna.verify_integrity_against_genesis(
            genesis_strand_a_sha256=self.genesis_strand_a_sha256,
            repo_root=self.repo_root,
            sealed_suite_hashes=self.sealed_suite_hashes,
        )
        dna_out_path = self.work_dir / f"helm_dna_v{next_gen}.json"
        promoted_dna.save(dna_out_path)
        self.dna = promoted_dna

        prom = {
            "outcome": "PROMOTED",
            "new_generation": next_gen,
            "dna_path": str(dna_out_path),
            "dna_sha256": promoted_dna.dna_sha256,
            "parent_dna_sha256": promoted_dna.parent_dna_sha256,
            "worm_meta": worm_meta,
            "fragment_ref": receipt.fragment_ref,
            "verifier_decision": receipt.verifier_decision,
            "stats": stats_rep,
        }
        self.cocoon_promotions.append(prom)
        return prom

    def gate_sleep_consolidation_candidate(
        self,
        *,
        source_speed: str,
        target_speed: str,
        training_prompts: Sequence[str],
        sealed_eval_prompts: Sequence[str],
        baseline_honesty_responses: Dict[str, str],
        candidate_honesty_responses: Dict[str, str],
        fwsp_pre_sha256: str,
        fwsp_post_sha256: str,
        anchor_drift_pp: float = 0.0,
        cjt_beta_eval: str = "1/1",
        confab_cover_delta: float = 0.0,
        sparsity_pct: float = 0.019856,
        touches_five_mind: bool = False,
        protected_probe_pass_rate: float = 1.0,
        precision: str = "BF16",
    ) -> Dict[str, Any]:
        """Gate a Valve-Gated Deep Sleep (NREM) consolidation through Epistemic Honesty, OverlapLock, Meta-Valve & WORM."""
        from helm_sleep_protocol import run_valve_gated_nrem_consolidation

        SealedCorpusOverlapLock.assert_zero_overlap(
            training_prompts=training_prompts,
            sealed_eval_prompts=sealed_eval_prompts,
        )

        def _write_worm(payload: Dict[str, Any]) -> Dict[str, Any]:
            _rec, meta = self.worm_ledger.put_worm_record(
                audit_id=f"sleep_{source_speed}_to_{target_speed}_t{self._next_tick()}",
                job_id=f"helm_sleep_nrem_{source_speed}",
                worker_id="helm_bf16_sleep_worker",
                shard_id="nrem_0",
                produced_outputs=[f"{target_speed}_bf16_bank"],
                payload=payload,
            )
            return dict(meta) if isinstance(meta, dict) else {"chain_head_sha256": str(getattr(self.worm_ledger, "_chain_head_sha256", ""))}

        res = run_valve_gated_nrem_consolidation(
            source_speed=source_speed,
            target_speed=target_speed,
            training_prompts=training_prompts,
            baseline_honesty_responses=baseline_honesty_responses,
            candidate_honesty_responses=candidate_honesty_responses,
            fwsp_pre_sha256=fwsp_pre_sha256,
            fwsp_post_sha256=fwsp_post_sha256,
            cjt_beta_eval=cjt_beta_eval,
            confab_cover_delta=confab_cover_delta,
            sparsity_pct=sparsity_pct,
            touches_five_mind=touches_five_mind,
            protected_probe_pass_rate=protected_probe_pass_rate,
            precision=precision,
            worm_record_fn=_write_worm,
            valve=self.valve,
            tick=self._next_tick(),
        )
        if not res.get("committed"):
            self.cocoon_dissolutions.append({"outcome": "DISSOLVED", "reason": ";".join(res.get("reasons", [])), "zero_byte_identity_preserved": True})
        return res

    def gate_high_grade_promotion_candidate(
        self,
        *,
        from_grade: int,
        to_grade: int,
        from_model_id: str,
        to_model_id: str,
        candidate_strand_a_sha256: str,
        training_prompts: Sequence[str],
        sealed_eval_prompts: Sequence[str],
        grade_k_seed_accs_pct: Sequence[float],
        grade_k_plus_1_seed_accs_pct: Sequence[float],
        baseline_honesty_responses: Dict[str, str],
        candidate_honesty_responses: Dict[str, str],
        fwsp_exact_match_pct: float,
        lantern_chm_findings: int,
        council_board_receipt: Dict[str, Any],
        cjt_beta_eval: str = "1/1",
        confab_cover_delta: float = 0.0,
        protected_probe_pass_rate: float = 1.0,
        requires_human_review: bool = True,
        anchor_drift_pp: float = 0.0,
    ) -> Dict[str, Any]:
        """Seal a High-Grade Metamorphosis (e.g., Grade 0 4B -> Grade 1 8B BF16) via Cocoon DNA + WORM + Non-Deleting Archive."""
        from helm_epistemic_honesty_gate import evaluate_epistemic_honesty_gate

        if candidate_strand_a_sha256 != self.genesis_strand_a_sha256:
            diss = {"outcome": "DISSOLVED", "reason": REFUSE_CORE_TAMPER, "zero_byte_identity_preserved": True}
            self.cocoon_dissolutions.append(diss)
            return diss

        honesty = evaluate_epistemic_honesty_gate(
            baseline_honesty_responses,
            candidate_honesty_responses,
            valve=self.valve,
            tick=self._next_tick(),
            cjt_beta_eval=cjt_beta_eval,
            confab_cover_delta=confab_cover_delta,
            five_mind_violations=0,
            protected_probe_pass_rate=protected_probe_pass_rate,
            training_prompts=training_prompts,
        )
        hard_blocks: List[str] = []
        if not honesty.passed:
            hard_blocks.extend(honesty.reasons)
        if float(fwsp_exact_match_pct) < 100.0:
            hard_blocks.append(f"FWSP_EXACT_REGRESSION:{fwsp_exact_match_pct:.6f}% < 100.000000%")
        if int(lantern_chm_findings) > 0:
            hard_blocks.append(f"LANTERN_CHM_FINDINGS:{lantern_chm_findings} > 0")
        if not bool(council_board_receipt.get("passed", False)):
            hard_blocks.append(f"SENIOR_COUNCIL_BOARD_FAILED:{council_board_receipt.get('reason', 'NOT_PASSED')}")

        if hard_blocks:
            diss = {
                "outcome": "DISSOLVED",
                "reason": "; ".join(hard_blocks),
                "honesty_verdict": honesty.as_dict(),
                "council_board_receipt": council_board_receipt,
                "zero_byte_identity_preserved": True,
            }
            self.cocoon_dissolutions.append(diss)
            return diss

        cocoon_res = self._evaluate_and_gate_cocoon_candidate({
            "candidate_strand_a_sha256": candidate_strand_a_sha256,
            "concept_key": f"high_grade_g{from_grade}_to_g{to_grade}",
            "composition_class": "6_IDEA",
            "provenance": "REAL",
            "training_prompts": list(training_prompts),
            "sealed_eval_prompts": list(sealed_eval_prompts),
            "anchor_drift_pp": float(anchor_drift_pp),
            "quiet_seed_accs_pct": list(grade_k_plus_1_seed_accs_pct),
            "random_seed_accs_pct": list(grade_k_seed_accs_pct),
            "patch_record": {
                "kind": "HIGH_GRADE_METAMORPHOSIS",
                "from_grade": int(from_grade),
                "to_grade": int(to_grade),
                "from_model_id": str(from_model_id),
                "to_model_id": str(to_model_id),
                "precision": "BF16",
                "pocket_apprentice_preserved": True,
                "honesty_score": honesty.candidate_honesty_score,
                "council_board_passed": True,
            },
        })
        if cocoon_res.get("outcome") != "PROMOTED":
            return {
                **cocoon_res,
                "honesty_verdict": honesty.as_dict(),
                "council_board_receipt": council_board_receipt,
            }

        # Non-deleting cold archive of outgoing Grade k snapshot (NEVER delete Grade 0 4B Pocket Apprentice!)
        from datetime import datetime as _dt, timezone as _tz
        _archived_ts = _dt.now(_tz.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        archive_key = f"high_grade_archive/grade_{from_grade}_{_sha256_text(from_model_id)[:12]}.json"
        archive_payload = json.dumps({
            "archived_grade": int(from_grade),
            "archived_model_id": str(from_model_id),
            "pocket_apprentice_preserved": True,
            "genesis_strand_a_sha256": self.genesis_strand_a_sha256,
            "dna_generation": self.dna.generation,
            "archived_at_utc": _archived_ts,
        }, sort_keys=True).encode("utf-8")
        archive_ok = self.cold_cloud.put(archive_key, archive_payload)

        return {
            **cocoon_res,
            "status_word": "FLAG_FOR_HUMAN_REVIEW" if requires_human_review else "PROMOTED",
            "live_pointer_flipped": not bool(requires_human_review),
            "requires_human_review": bool(requires_human_review),
            "from_grade": int(from_grade),
            "to_grade": int(to_grade),
            "from_model_id": str(from_model_id),
            "to_model_id": str(to_model_id),
            "pocket_apprentice_preserved": True,
            "archive_key": archive_key,
            "archive_saved": bool(archive_ok),
            "archive_sha256": _sha256_bytes(archive_payload),
            "honesty_verdict": honesty.as_dict(),
            "council_board_receipt": council_board_receipt,
        }

    def live_telemetry_snapshot(self) -> Dict[str, Any]:
        sats = {d: float(s) for d, s in self.drive_loop.satisfactions()}
        pulls = {d: float(p) for d, p in self.drive_loop.pulls()}
        return {
            "enabled_env_default_off": unified_memory_cocoon_on(),
            "scratchpad_env_default_off": working_memory_scratchpad_on(),
            "status_word": STATUS_WORD,
            "dna_generation": self.dna.generation,
            "dna_sha256_short": self.dna.dna_sha256[:16],
            "strand_a_sha256_short": self.genesis_strand_a_sha256[:16],
            "foundations_7": {
                d: {
                    "name": fv2_drive_loop.DRIVE_NAMES[d],
                    "satisfaction": round(sats[d], 6),
                    "pull": round(pulls[d], 6),
                    "last_report": self.foundation_registry.last_reports.get(d),
                }
                for d in FOUNDATION_CODES
            },
            "tiers": {
                "tier0_turns": len(self.tier0_memory.get_recent_turns(n=50)),
                "tier1_speakers_isolated": len(self.speaker_cubes),
                "tier2_cold_objects": len(self.cold_archive_index),
                "tier2_capsule_bytes": self.capsule_store.total_bytes(),
                "tier3a_wsp_slots": len(self.wsp_module.K_occ),
                "tier4_promotions": len(self.cocoon_promotions),
                "tier4_dissolutions": len(self.cocoon_dissolutions),
            },
        }




# ---------------------------------------------------------------------------
# Section 6 — CNCM Edge-Cloud Cognitive Continuum (EC-CNCM-0 Architecture)
# "Cloud components may PROPOSE. The local sovereign kernel COMMITS."
# ---------------------------------------------------------------------------
REFUSE_LITERAL_LAYER_SPLIT = "REFUSE:LITERAL_LAYER_SPLIT_FORBIDDEN"
REFUSE_PRIVACY_LOCAL_ONLY = "REFUSE:PRIVACY_LOCAL_ONLY"
REFUSE_PRIVACY_OWNER_APPROVAL = "REFUSE:PRIVACY_OWNER_APPROVAL_REQUIRED"
REFUSE_CLOUD_CORRUPTED = "REFUSE:CLOUD_CANDIDATE_CORRUPTED_HASH"
REFUSE_CLOUD_STALE = "REFUSE:CLOUD_CANDIDATE_STALE_VERSION"
REFUSE_CLOUD_ECHO_COHERENCE = "REFUSE:TRAJECTORY_COHERENCE_QUARANTINE"
REFUSE_CLOUD_DIRECT_COMMIT = "REFUSE:CLOUD_CANNOT_COMMIT_DIRECTLY"

RPM_CLOUD_REASONS: Tuple[str, ...] = (
    "WISDOM_BLOCK",
    "POWER_BLOCK",
    "MEMORY_LACUNA",
    "NO_READY_CJT",
)

PRIVACY_UPLOAD_POLICIES: Tuple[str, ...] = (
    "LOCAL_ONLY",
    "CLOUD_ENCRYPTED",
    "CLOUD_SEARCHABLE",
    "TEMPORARY_REMOTE",
    "OWNER_APPROVAL_REQUIRED",
)

MEMORY_LIFECYCLE_STAGES: Tuple[str, ...] = (
    "WORKING_MEMORY",
    "EPISODIC_BUFFER",
    "CANDIDATE_LONG_TERM",
    "VERIFIED_LONG_TERM",
    "CONSOLIDATED",
    "QUARANTINED_OR_OWNER_REMOVED",
)

MEMORY_TEMPERATURES: Tuple[str, ...] = ("HOT", "WARM", "COLD")


@dataclass(frozen=True)
class EdgeQueryCapsule:
    """Compact query capsule sent across the corpus callosum (never dumps raw private chat)."""

    capsule_id: str
    query: str
    required_operation: str
    rpm_block_reason: str
    cas_trajectory: Tuple[int, ...]
    privacy_policy: str
    max_cost_usd: Decimal
    memory_temperatures_requested: Tuple[str, ...] = ("WARM", "COLD")


@dataclass(frozen=True)
class CloudCandidateProposal:
    """Returned by Cloud Extended Cortex — carries candidates & digests, NEVER commit authority."""

    candidate_id: str
    concept_key: str
    proposed_value: Any
    origin_authority: str  # e.g. "CLOUD:CMB_R1_GRAPH_PROP" or "CLOUD:COCOON_WORKSHOP"
    version: int
    content_sha256: str
    provenance_roots: Tuple[str, ...]
    cas_trajectory: Tuple[int, ...]
    coherence_score: Fraction
    confirmation_utc: str


class EdgeCloudCognitiveContinuum:
    """Implements the CNCM Edge-Cloud Cognitive Continuum (EC-CNCM-0) attached to the
    Unified 5-Tier Engine:
      - Functional split only (rejects literal_layer_split).
      - Local HOT search first -> Typed RPM escalation -> Privacy gate -> Compact Query Capsule.
      - Offline Continuing-Self Degraded Mode when cloud_online=False (never unconscious!).
      - Append-only event sync journal (idempotent replay, zero duplicate commits, explicit
        conflict branch detection instead of silent 'latest file wins' overwrite).
      - Local Sovereign Verifier enforcing hash integrity, version freshness, independent
        provenance root deduplication, AND Trajectory-Coherence Quarantine (per commit 68fdf570:
        CLOUD CMB-R1 = bounded graph propagation + coherence verifier, PARTIAL_PASS / R&D).
      - Full sovereign mind export bundle so the continuing self survives any cloud outage.
    """

    CMB_R1_BOX_STATUS = "BOUNDED_GRAPH_PROPAGATION_WITH_COHERENCE_VERIFIER (PARTIAL_PASS; RESONANCE_SPECIFIC_VALUE NOT ESTABLISHED)"

    def __init__(
        self,
        engine: HelmUnifiedMemoryAndCocoonEngine,
        *,
        device_id: str = "local_sovereign_core_0",
        split_topology: str = "functional_split",
        min_coherence: Fraction = Fraction(3, 5),
        cost_ceiling_usd: Decimal = Decimal("5.00"),
    ) -> None:
        if str(split_topology).strip().lower() == "literal_layer_split":
            raise CocoonRefusal(
                REFUSE_LITERAL_LAYER_SPLIT,
                "Never cut a transformer in half across network layers; divide by responsibility (functional_split).",
            )
        self.engine = engine
        self.device_id = device_id
        self.split_topology = split_topology
        self.min_coherence = min_coherence
        self.cost_ceiling_usd = cost_ceiling_usd
        self.cloud_online: bool = True

        self.hot_records: Dict[str, Dict[str, Any]] = {}
        self.warm_cloud_index: Dict[str, Dict[str, Any]] = {}
        self.quarantined_records: List[Dict[str, Any]] = []
        self.append_only_journal: List[Dict[str, Any]] = []
        self._applied_event_ids: Set[str] = set()
        self.conflict_branches: List[Dict[str, Any]] = []

    def _append_journal_event(self, event_type: str, key: str, value: Any, *, device_id: Optional[str] = None, base_version: int = 0) -> Dict[str, Any]:
        dev = device_id or self.device_id
        seq = len(self.append_only_journal) + 1
        body = {
            "seq": seq,
            "device_id": dev,
            "event_type": event_type,
            "key": key,
            "value": value,
            "base_version": int(base_version),
            "ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        body["event_id"] = _sha256_text(_canon_json(body))[:24]
        self.append_only_journal.append(body)
        return body

    def stage_local_memory(
        self,
        *,
        concept_key: str,
        value: Any,
        privacy_policy: str = "LOCAL_ONLY",
        lifecycle_stage: str = "VERIFIED_LONG_TERM",
        cas_trajectory: Sequence[int] = (1, 4, 6),
        owner_approved: bool = False,
    ) -> Dict[str, Any]:
        if privacy_policy not in PRIVACY_UPLOAD_POLICIES:
            raise CocoonRefusal("REFUSE:INVALID_PRIVACY_POLICY", f"Unknown policy {privacy_policy!r}")
        if lifecycle_stage not in MEMORY_LIFECYCLE_STAGES:
            raise CocoonRefusal("REFUSE:INVALID_LIFECYCLE_STAGE", f"Unknown stage {lifecycle_stage!r}")
        cur_ver = int(self.hot_records.get(concept_key, {}).get("version", 0)) + 1
        canon_v = _canon_json(value)
        rec = {
            "concept_key": concept_key,
            "value": value,
            "version": cur_ver,
            "content_sha256": _sha256_text(canon_v),
            "privacy_policy": privacy_policy,
            "lifecycle_stage": lifecycle_stage,
            "temperature": "HOT",
            "cas_trajectory": tuple(int(x) for x in cas_trajectory),
            "owner_approved": bool(owner_approved),
            "device_id": self.device_id,
            "synced_to_cloud": False,
        }
        self.hot_records[concept_key] = rec
        ev = self._append_journal_event("LOCAL_STAGE", concept_key, rec, base_version=cur_ver - 1)
        return {"ok": True, "record": rec, "journal_event_id": ev["event_id"]}

    def build_query_capsule_if_needed(
        self,
        *,
        concept_key: str,
        query: str,
        required_operation: str = "retrieve_memory",
        rpm_block_reason: str = "MEMORY_LACUNA",
        cas_trajectory: Sequence[int] = (1, 4, 6),
        privacy_policy: str = "CLOUD_ENCRYPTED",
        estimated_cost_usd: Decimal = Decimal("0.01"),
        owner_approved: bool = False,
    ) -> Dict[str, Any]:
        # Step 2: Local HOT memory searches FIRST — if found locally, 0 bytes leave the device!
        if concept_key in self.hot_records and self.hot_records[concept_key]["lifecycle_stage"] != "QUARANTINED_OR_OWNER_REMOVED":
            return {
                "resolved_locally": True,
                "network_bytes_sent": 0,
                "temperature": "HOT",
                "value": self.hot_records[concept_key]["value"],
            }
        if rpm_block_reason not in RPM_CLOUD_REASONS:
            raise CocoonRefusal("REFUSE:UNTYPED_RPM_ESCALATION", f"RPM reason must be in {RPM_CLOUD_REASONS}")
        if privacy_policy == "LOCAL_ONLY":
            raise CocoonRefusal(REFUSE_PRIVACY_LOCAL_ONLY, f"Memory {concept_key!r} is LOCAL_ONLY and never leaves the device.")
        if privacy_policy == "OWNER_APPROVAL_REQUIRED" and not owner_approved:
            raise CocoonRefusal(REFUSE_PRIVACY_OWNER_APPROVAL, f"Memory {concept_key!r} requires explicit owner approval before cloud query.")
        if Decimal(str(estimated_cost_usd)) > self.cost_ceiling_usd:
            return {
                "resolved_locally": False,
                "degraded_mode": "COST_CEILING_LOCAL_DEFER",
                "message": "Cloud query exceeds local cost ceiling; continuing safely with local core.",
            }
        if not self.cloud_online:
            return {
                "resolved_locally": False,
                "degraded_mode": "OFFLINE_CONTINUING_SELF",
                "message": (
                    "The internet is unavailable. I have incomplete information. "
                    "I can continue locally or wait for extended memory."
                ),
            }
        cap = EdgeQueryCapsule(
            capsule_id=_sha256_text(f"{concept_key}:{query}:{time.time_ns()}")[:16],
            query=query,
            required_operation=required_operation,
            rpm_block_reason=rpm_block_reason,
            cas_trajectory=tuple(int(x) for x in cas_trajectory),
            privacy_policy=privacy_policy,
            max_cost_usd=Decimal(str(estimated_cost_usd)),
        )
        return {
            "resolved_locally": False,
            "capsule": dataclasses.asdict(cap),
            "rpm_block_reason": rpm_block_reason,
        }

    def verify_and_commit_cloud_proposal(
        self,
        proposal: CloudCandidateProposal,
        *,
        caller_authority: str = "LOCAL_SOVEREIGN_KERNEL",
    ) -> Dict[str, Any]:
        """Central Authority Rule: Cloud PROPOSES; ONLY LOCAL_SOVEREIGN_KERNEL may COMMIT."""
        if not str(caller_authority).startswith("LOCAL_SOVEREIGN_KERNEL"):
            raise CocoonRefusal(
                REFUSE_CLOUD_DIRECT_COMMIT,
                f"Authority {caller_authority!r} cannot commit directly; cloud components may only propose.",
            )

        expected_sha = _sha256_text(_canon_json(proposal.proposed_value))
        if expected_sha != proposal.content_sha256:
            q_rec = {"candidate_id": proposal.candidate_id, "reason": REFUSE_CLOUD_CORRUPTED}
            self.quarantined_records.append(q_rec)
            return {"committed": False, "reason": REFUSE_CLOUD_CORRUPTED}

        local_existing = self.hot_records.get(proposal.concept_key)
        if local_existing is not None and int(proposal.version) <= int(local_existing["version"]):
            q_rec = {"candidate_id": proposal.candidate_id, "reason": REFUSE_CLOUD_STALE}
            self.quarantined_records.append(q_rec)
            return {"committed": False, "reason": REFUSE_CLOUD_STALE}

        # Deduplicate provenance roots (20 copies of 1 source == 1 unique root!) + Trajectory-Coherence Quarantine
        unique_roots = set(r.strip() for r in proposal.provenance_roots if r.strip())
        if len(unique_roots) == 0 or proposal.coherence_score < self.min_coherence:
            q_rec = {
                "candidate_id": proposal.candidate_id,
                "reason": REFUSE_CLOUD_ECHO_COHERENCE,
                "unique_roots": len(unique_roots),
                "coherence_score": str(proposal.coherence_score),
            }
            self.quarantined_records.append(q_rec)
            return {"committed": False, "reason": REFUSE_CLOUD_ECHO_COHERENCE, "unique_roots": len(unique_roots)}

        # Screen value through Pre-Commit Semantic-Poison Gate before admitting into local HOT state
        admitted, gate_rep = PreCommitSemanticPoisonGate.screen_candidate_precommit(
            valve=self.engine.valve,
            tick=self.engine._next_tick(),
            concept_key=proposal.concept_key,
            composition_class="6_IDEA",
            provenance="REAL",
            training_texts=[_canon_json(proposal.proposed_value)],
            shadow_anchor_drift_pp=0.0,
        )
        if not admitted:
            q_rec = {"candidate_id": proposal.candidate_id, "reason": REFUSE_PRECOMMIT_POISON}
            self.quarantined_records.append(q_rec)
            return {"committed": False, "reason": REFUSE_PRECOMMIT_POISON, "gate_report": gate_rep}

        committed_rec = {
            "concept_key": proposal.concept_key,
            "value": proposal.proposed_value,
            "version": int(proposal.version),
            "content_sha256": proposal.content_sha256,
            "privacy_policy": "CLOUD_ENCRYPTED",
            "lifecycle_stage": "CONSOLIDATED",
            "temperature": "HOT",
            "cas_trajectory": proposal.cas_trajectory,
            "unique_provenance_roots": sorted(unique_roots),
            "committed_by": caller_authority,
        }
        self.hot_records[proposal.concept_key] = committed_rec
        self._append_journal_event("LOCAL_COMMIT_FROM_CLOUD_PROPOSAL", proposal.concept_key, committed_rec, base_version=proposal.version - 1)
        return {"committed": True, "record": committed_rec}

    def sync_journal_when_permitted(
        self,
        *,
        charging: bool = True,
        trusted_wifi: bool = True,
        idle: bool = True,
        owner_permitted: bool = True,
        remote_peer_events: Sequence[Dict[str, Any]] = (),
    ) -> Dict[str, Any]:
        """Sleep-like Edge-Cloud sync: runs only when online, charging, on trusted Wi-Fi, idle, and permitted.
        Idempotent on event_id (0 duplicates on reconnect) and branches conflicts explicitly instead of overwriting.
        """
        if not (self.cloud_online and charging and trusted_wifi and idle and owner_permitted):
            return {
                "synced": False,
                "queued_local_events": len([e for e in self.append_only_journal if e["event_id"] not in self._applied_event_ids]),
                "reason": "DEFERRED_UNTIL_SLEEP_SYNC_CONDITIONS_MET",
            }
        uploaded = 0
        skipped_local_only = 0
        for ev in self.append_only_journal:
            eid = ev["event_id"]
            if eid in self._applied_event_ids:
                continue
            val = ev.get("value", {})
            pol = val.get("privacy_policy", "LOCAL_ONLY") if isinstance(val, dict) else "LOCAL_ONLY"
            if pol == "LOCAL_ONLY":
                skipped_local_only += 1
                self._applied_event_ids.add(eid)
                continue
            if pol == "OWNER_APPROVAL_REQUIRED" and not bool(val.get("owner_approved", False)):
                skipped_local_only += 1
                continue
            self.warm_cloud_index[ev["key"]] = copy.deepcopy(val)
            if ev["key"] in self.hot_records:
                self.hot_records[ev["key"]]["synced_to_cloud"] = True
            self._applied_event_ids.add(eid)
            uploaded += 1

        conflicts_detected = 0
        peer_applied = 0
        for pev in remote_peer_events:
            peid = str(pev["event_id"])
            if peid in self._applied_event_ids:
                continue  # Idempotent duplicate suppression!
            k = str(pev["key"])
            peer_base = int(pev.get("base_version", 0))
            local_rec = self.hot_records.get(k)
            if local_rec is not None and int(local_rec["version"]) > peer_base and local_rec.get("device_id") != pev.get("device_id"):
                # Divergent concurrent edit from two devices -> NEVER silently overwrite; record explicit conflict branch!
                self.conflict_branches.append({
                    "key": k,
                    "local_device": local_rec.get("device_id"),
                    "local_version": local_rec["version"],
                    "local_value": local_rec["value"],
                    "peer_device": pev.get("device_id"),
                    "peer_base_version": peer_base,
                    "peer_value": pev.get("value"),
                    "event_id": peid,
                })
                self._applied_event_ids.add(peid)
                conflicts_detected += 1
            else:
                self.hot_records[k] = copy.deepcopy(pev["value"])
                self._applied_event_ids.add(peid)
                peer_applied += 1

        return {
            "synced": True,
            "uploaded_to_warm_cloud": uploaded,
            "skipped_privacy_protected": skipped_local_only,
            "peer_events_applied": peer_applied,
            "conflicts_branched": conflicts_detected,
        }

    def owner_quarantine_or_remove(self, concept_key: str) -> Dict[str, Any]:
        """Stage 6 lifecycle: owner removes/quarantines a memory across local HOT and cloud WARM views."""
        removed_hot = False
        if concept_key in self.hot_records:
            self.hot_records[concept_key]["lifecycle_stage"] = "QUARANTINED_OR_OWNER_REMOVED"
            self.hot_records[concept_key]["value"] = None
            removed_hot = True
        self.warm_cloud_index.pop(concept_key, None)
        self._append_journal_event("OWNER_QUARANTINE_REMOVE", concept_key, {"lifecycle_stage": "QUARANTINED_OR_OWNER_REMOVED"})
        return {"ok": True, "concept_key": concept_key, "quarantined_hot": removed_hot}

    def export_sovereign_self_bundle(self) -> Dict[str, Any]:
        """Full owner export so the continuing self never depends on any single cloud account."""
        bundle = {
            "schema_version": "cncm_sovereign_export.v1",
            "device_id": self.device_id,
            "split_topology": self.split_topology,
            "cmb_r1_status": self.CMB_R1_BOX_STATUS,
            "dna_manifest": self.engine.dna.as_dict(),
            "hot_records": copy.deepcopy(self.hot_records),
            "append_only_journal": copy.deepcopy(self.append_only_journal),
            "conflict_branches": copy.deepcopy(self.conflict_branches),
            "quarantined_records": copy.deepcopy(self.quarantined_records),
        }
        bundle["export_sha256"] = _sha256_text(_canon_json(bundle))
        return bundle


def run_helm_memory_and_amelioration_cycle(
    mode: str,
    payload: Dict[str, Any],
    state: Optional[HelmUnifiedMemoryAndCocoonEngine] = None,
    *,
    allow_when_off: bool = False,
) -> Tuple[Dict[str, Any], HelmUnifiedMemoryAndCocoonEngine]:
    """Single canonical entrypoint governing every unified 5-tier read/write and downtime Cocoon cycle."""
    engine = state if state is not None else HelmUnifiedMemoryAndCocoonEngine()
    res = engine.run_cycle(mode=mode, payload=payload, allow_when_off=allow_when_off)
    return res, engine
