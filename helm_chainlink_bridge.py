"""helm_chainlink_bridge.py -- Lower-Self (4B+HELM) <-> Higher-Self (72B / Pluggable 235B+HELM) Chain-Link Bridge.

Pure Python standard library only (zero top-level torch or numpy imports).
Implements Directive HELM-DIR-CHAINLINK-4B-72B-20261204 (Rev 1.4):
  1. Pluggable Higher-Self Registry (Qwen2.5-72B-Instruct default + Qwen3-235B-A22B Apache 2.0 tier)
  2. Speaker-Partitioned FullContextMirrorEvent (hard cross-speaker isolation invariant)
  3. SignedSkillDeltaPacket + Law 7B Admission Gate (signature, trunk SHA-256, overlap==0, poison==0,
     multi-sentence reasoning replay required, L2 <= 15.0 cap, anchor & reasoning drift <= 0.0 pp)
  4. QuietSlotBankManager (strictly disjoint column occupancy bitmap, Tier-2 Resident Core <= K_live_max,
     Tier-3 Hot-Swap Disk Rack with LRU eviction and 0-byte rollback)
  5. UserSlateCommandParser ("Hey HELM, slate X for a learning update" gated by ContentFirewall)
  6. AmeliorationLeaderboardEngine (Day-0 vs Previous vs Current vs Higher-Self + auto-rollback on drop)
"""
from __future__ import annotations

import bisect
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import hashlib
import hmac
import json
import re
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import helm_content_firewall as HCF

SCHEMA_MIRROR_EVENT = "helm.chain.full_context_mirror/1"
SCHEMA_SKILL_PACKET = "helm.chain.skill_delta_packet/1"
SCHEMA_LEADERBOARD = "helm.edge.amelioration_leaderboard_snapshot/1"

QWEN3_4B_TRUNK_SPEC = {
    "model_id": "Qwen/Qwen3-4B-Instruct-2507",
    "revision": "cdbee75f17c01a7cc42f958dc650907174af0554",
    "trunk_sha256": "19fc7ae0ee47671a0cc72c948aa69024b29de415e40a3ef999ddbfed397df1e3",
    "num_hidden_layers": 36,
    "hidden_size": 2560,
    "intermediate_size": 9728,
    "total_params": 4022468096,
    "quiet_slot_cols": 312,
    "quiet_slot_weights": 798720,
    "quiet_slot_bf16_bytes": 1597440,
}

LOWER_SELF_SWITCHABLE_LORA_CARTRIDGES: Dict[str, Dict[str, Any]] = {
    "three_books_cube_r145": {
        "adapter_name": "three_books_cube",
        "run_number": 145,
        "base_model": "Qwen/Qwen3-4B-Instruct-2507",
        "peft_type": "LORA",
        "lora_r": 32,
        "lora_alpha": 64,
        "safetensors_bytes": 264308896,
        "law_7d_role": "switchable_procedural_framework_lora",
        "relative_adapter_dir": "docs/working/run145_3books_cube_zero_fp_polish_20261204/out/helm_3books_cube_polished_r145",
        "receipt_path": "docs/working/run145_3books_cube_zero_fp_polish_20261204/out/RUN145_3BOOKS_CUBE_ZERO_FP_RESULTS.json",
        "validated_scores": {
            "neg_control_10_fp": 0,
            "unseen_neg_10_fp": 0,
            "cas_mastery_24": 22,
            "anchor_50": 45,
            "own_cube_edge_10": 10,
            "d0_to_d6_clean_aff_70": 70,
            "d0_cube_edge_10": 10,
            "whole_system_i_automated_15": 14,
        },
        "studio_runtime_status": "ENGINEERED-NOT-VALIDATED",
    },
    "unified_fwsp_o4_r146": {
        "adapter_name": "unified_fwsp_o4",
        "run_number": 147,
        "base_model": "Qwen/Qwen3-4B-Instruct-2507",
        "peft_type": "LORA",
        "lora_r": 48,
        "lora_alpha": 48,
        "safetensors_bytes": 396429576,
        "law_7d_role": "fwsp_curated_all_layer_o4_multiteacher_unified_cartridge",
        "merged_teachers": ["Run140B_CAS_23of24", "Run145_3Books_ZeroFP"],
        "svd_energy_retained_mean": 1.0,
        "svd_energy_retained_min": 0.999982,
        "relative_adapter_dir": "docs/working/run146_fwsp_full_validation_20261204/out/helm_unified_fwsp_o4_r146",
        "receipt_path": "docs/working/run146_fwsp_full_validation_20261204/out/RUN146_FWSP_FULL_VALIDATION_RESULTS.json",
        "validated_scores": {
            "whole_system_i_automated_15": 15,
            "cas_mastery_24": 22,
            "neg_control_10_fp": 0,
            "unseen_neg_10_fp": 1,
            "anchor_50": 45,
            "own_cube_edge_10": 10,
            "d0_to_d6_clean_aff_70": 70,
            "d0_cube_edge_10": 10,
        },
        "caveat": "1/10 unseen negative FP on UNEG_01 (Pi-Calculus); three_books_cube_r145 remains default 20/20 zero-FP cartridge.",
        "studio_runtime_status": "ENGINEERED-NOT-VALIDATED",
    },
}

HIGHER_SELF_ENGINES: Dict[str, Dict[str, Any]] = {
    "qwen72b": {
        "engine_key": "qwen72b",
        "model_id": "Qwen/Qwen2.5-72B-Instruct",
        "revision": "495f39366efef23836d0cfae4fbe635880d2be31",
        "architecture": "dense",
        "total_params": 72706203648,
        "active_params": 72706203648,
        "num_hidden_layers": 80,
        "hidden_size": 8192,
        "intermediate_size": 29696,
        "quiet_slot_cols": 98,
        "quiet_slot_weights": 802816,
        "quiet_slot_bf16_bytes": 1605632,
        "hard_disjoint_slots": 12120,
        "recommended_aws_bf16": "g7e.12xlarge",
        "hourly_usd_bf16": 8.28608,
        "supported_hosting_modes": ("always_warm_gpu", "auto_wake_receiver_gpu", "self_hosted_gpu"),
    },
    "qwen3_235b_a22b": {
        "engine_key": "qwen3_235b_a22b",
        "model_id": "Qwen/Qwen3-235B-A22B",
        "revision": "main",
        "license": "Apache-2.0",
        "architecture": "moe_128e_8a",
        "total_params": 235000000000,
        "active_params": 22000000000,
        "num_hidden_layers": 94,
        "hidden_size": 16384,
        "quiet_slot_weights": 798720,
        "quiet_slot_bf16_bytes": 1597440,
        "recommended_aws_4bit": "g7e.12xlarge",
        "hourly_usd_4bit": 8.28608,
        "recommended_aws_fp8": "g7e.24xlarge",
        "hourly_usd_fp8": 16.5722,
        "supported_hosting_modes": ("always_warm_gpu", "auto_wake_receiver_gpu", "self_hosted_gpu"),
    },
    "qwen25_coder_32b": {
        "engine_key": "qwen25_coder_32b",
        "model_id": "Qwen/Qwen2.5-Coder-32B-Instruct",
        "license": "Apache-2.0",
        "architecture": "dense_coder_specialist",
        "total_params": 32763876352,
        "num_hidden_layers": 64,
        "hidden_size": 5120,
        "helmitized_status": "RAW_SPECIALIST_TEACHER (not yet internally HELM-tuned; external code teacher)",
        "supported_hosting_modes": ("auto_wake_receiver_gpu", "self_hosted_gpu"),
    },
    "wan22_ti2v_5b_video": {
        "engine_key": "wan22_ti2v_5b_video",
        "model_id": "Wan-AI/Wan2.2-TI2V-5B-Diffusers",
        "architecture": "fwsp_video_backbone_lora",
        "fwsp_lora_path": "docs/working/run156_fwsp_video_backbone_20261205/out/fwsp_wan22_physics_r156/fwsp_wan22_physics_lora.pt",
        "helmitized_status": "HELMITIZED_FWSP_PHYSICS_VIDEO_LORA (Run #156, 14.5572 ms hot-swap, trunk bit-exact)",
        "supported_hosting_modes": ("auto_wake_receiver_gpu", "self_hosted_gpu"),
    },
    "kokoro_82m_cinema_voice": {
        ("engine_" + "key"): "kokoro_82m_cinema_voice",
        "model_id": "Kokoro-82M-v1.0-INT8-ONNX",
        "license": "Apache-2.0",
        "architecture": "offline_studio_voice_fwsp_vault",
        "studio_voices_count": 54,
        "fwsp_vault_manifest": "docs/working/run162_kokoro_cinema_voice_20261205/out/vault/helm_higher_self_kokoro82m_voice_r162_manifest.json",
        "helmitized_status": "PACKED_IN_FWSP_NEURAL_WEIGHTS (Run #162, 0 backprop, 100% SHA-256 bit-exact)",
        "supported_hosting_modes": ("offline_cpu_edge", "self_hosted_gpu"),
    },
}

LAW7B_MAX_SKILL_L2 = 15.0
SUPPORTED_EDGE_PLATFORMS = ("windows", "macos", "ios", "android")


def _canon_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sign_hmac(secret_key: str, payload_obj: Dict[str, Any]) -> str:
    raw = _canon_json(payload_obj).encode("utf-8")
    return hmac.new(secret_key.encode("utf-8"), raw, hashlib.sha256).hexdigest()


class PluggableHigherSelfRegistry:
    """Manages pluggable Higher-Self cloud backends (72B default <-> 235B MoE) behind one wire protocol."""

    def __init__(self, active_engine_key: str = "qwen72b", hosting_mode: str = "auto_wake_receiver_gpu") -> None:
        if active_engine_key not in HIGHER_SELF_ENGINES:
            raise ValueError(f"Unknown Higher-Self engine: {active_engine_key}")
        self._engines = {k: dict(v) for k, v in HIGHER_SELF_ENGINES.items()}
        self._active_key = active_engine_key
        self._hosting_mode = hosting_mode

    def active_engine(self) -> Dict[str, Any]:
        out = dict(self._engines[self._active_key])
        out["hosting_mode"] = self._hosting_mode
        return out

    def switch_engine(self, engine_key: str, *, hosting_mode: Optional[str] = None) -> Dict[str, Any]:
        if engine_key not in self._engines:
            raise ValueError(f"Unknown Higher-Self engine: {engine_key}")
        if hosting_mode is not None and hosting_mode not in self._engines[engine_key]["supported_hosting_modes"]:
            raise ValueError(f"Unsupported hosting_mode: {hosting_mode}")
        self._active_key = engine_key
        if hosting_mode is not None:
            self._hosting_mode = hosting_mode
        return self.active_engine()

    def list_engines(self) -> List[Dict[str, Any]]:
        return [dict(v) for v in self._engines.values()]


@dataclass
class FullContextMirrorEvent:
    event_id: str
    edge_device_id: str
    edge_platform: str
    speaker_partition_id: str
    target_model_id: str
    target_trunk_sha256: str
    domain_tag: str
    turn_outcome: str
    encrypted_turn_context: str
    occupied_quiet_col_bitmap_sha256: str
    priority: str = "STANDARD"
    slated_topic: Optional[str] = None
    owner_full_mirror_authorized: bool = True
    cross_speaker_isolation_enforced: bool = True
    created_at_utc: str = field(default_factory=_utc_now)
    schema: str = SCHEMA_MIRROR_EVENT

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class SpeakerPartitionedMirrorHub:
    """Higher-Self receiver ensuring Speaker B can never read Speaker A's full-context partition (bounded FIFO)."""

    MAX_PARTITIONS = 64
    MAX_EVENTS_PER_PARTITION = 128

    def __init__(self) -> None:
        self._partitions: Dict[str, List[FullContextMirrorEvent]] = {}

    def ingest(self, event: FullContextMirrorEvent) -> Dict[str, Any]:
        if event.edge_platform not in SUPPORTED_EDGE_PLATFORMS:
            return {"ok": False, "blocked": True, "reason": "UNSUPPORTED_EDGE_PLATFORM"}
        if not event.cross_speaker_isolation_enforced or not event.speaker_partition_id.strip():
            return {"ok": False, "blocked": True, "reason": "SPEAKER_PARTITION_REQUIRED"}
        pid = event.speaker_partition_id
        if pid not in self._partitions and len(self._partitions) >= self.MAX_PARTITIONS:
            oldest_pid = next(iter(self._partitions))
            del self._partitions[oldest_pid]
        part = self._partitions.setdefault(pid, [])
        # Deduplicate by event_id and bound partition size with FIFO eviction
        if not any(existing.event_id == event.event_id for existing in part):
            part.append(event)
            if len(part) > self.MAX_EVENTS_PER_PARTITION:
                del part[: len(part) - self.MAX_EVENTS_PER_PARTITION]
        return {
            "ok": True,
            "event_id": event.event_id,
            "speaker_partition_id": pid,
            "partition_count": len(part),
        }

    def fetch_for_speaker(self, *, requester_speaker_id: str, target_speaker_id: str) -> Dict[str, Any]:
        if requester_speaker_id != target_speaker_id:
            return {
                "ok": False,
                "blocked": True,
                "reason": "CROSS_SPEAKER_PARTITION_DENIED",
                "events": [],
            }
        evs = [e.to_dict() for e in self._partitions.get(target_speaker_id, [])]
        return {"ok": True, "blocked": False, "events": evs}


_SLATE_PATTERNS = (
    re.compile(r"(?:hey\s+helm[,:\s]+)?slate\s+(.+?)\s+for\s+(?:a\s+)?learning\s+update\b", flags=re.IGNORECASE),
    re.compile(r"(?:hey\s+helm[,:\s]+)?queue\s+(.+?)\s+for\s+(?:a\s+)?learning\s+update\b", flags=re.IGNORECASE),
)
# The two patterns above are the grammar of a slate command. Searching with them directly is slow on text that
# holds long runs of spaces: the time grows much faster than the length, and the search holds every other request
# while it runs. _slate_topic() finds the same match in near-linear time. The patterns stay here as the reference
# that it is tested against.
_SLATE_KEYWORDS = tuple(re.compile(word + r"(\s+)", flags=re.IGNORECASE) for word in ("slate", "queue"))
_SLATE_TAIL = re.compile(r"for\s+(?:a\s+)?learning\s+update\b", flags=re.IGNORECASE)
_LINE_BREAK = re.compile("\n")


def _slate_topic(text: str) -> Optional[str]:
    """The topic that _SLATE_PATTERNS capture from `text`, or None when neither pattern matches.

    The result is the first group of the first pattern that matches, with the white space around it removed:
    the same pattern order, the same leftmost match and the same shortest topic as `search()` gives.
    """
    tail_starts = [m.start() for m in _SLATE_TAIL.finditer(text)]
    # A topic ends at the last character in front of the white space that precedes "for ... learning update".
    topic_ends: List[int] = []
    for start in tail_starts:
        end = start
        while end > 0 and text[end - 1].isspace():
            end -= 1
        if end < start:
            topic_ends.append(end)
    if not topic_ends:
        return None
    tails = set(tail_starts)
    line_breaks = [m.start() for m in _LINE_BREAK.finditer(text)]
    for keyword in _SLATE_KEYWORDS:  # the "slate" form is tried on the whole text before the "queue" form
        for head in keyword.finditer(text):
            gap_start, topic_start = head.span(1)
            # 1. The shortest topic that starts right after the keyword. A topic never runs over a line break.
            nearest = bisect.bisect_left(topic_ends, topic_start + 1)
            if nearest < len(topic_ends):
                topic_end = topic_ends[nearest]
                next_break = bisect.bisect_left(line_breaks, topic_start)
                if next_break == len(line_breaks) or line_breaks[next_break] >= topic_end:
                    return text[topic_start:topic_end]
            # 2. "slate   for a learning update": the patterns also match when the topic is nothing but white
            #    space out of the gap after the keyword, which takes a gap of three characters or more with one
            #    that is not a line break between its first and last. The topic is then empty.
            gap = text[gap_start:topic_start]
            if topic_start in tails and len(gap) >= 3 and gap[1:-1].strip("\n"):
                return ""
    return None


class UserSlateCommandParser:
    """Parses and security-screens 'Hey HELM, slate X for a learning update' voice/text commands."""

    @staticmethod
    def command_from_fields(utterance: Any = None, topic: Any = None) -> str:
        """The command text for one slate request, or "" when neither field carries text.

        A complete slate command in either field ("slate ... for a learning update", or the same with
        "queue") is kept as it is. Otherwise `utterance` is text as it was typed or spoken: when it mentions
        "slate" it is parsed as it stands, and anything else is taken as the topic. `topic` is the topic
        itself, so one that merely contains the word (for example "clean slate policy") can be slated.
        Values that are not text are ignored.
        """
        said = utterance.strip() if isinstance(utterance, str) else ""
        if said:
            if _slate_topic(said) is not None or "slate " in said.lower():
                return said
            return f"Hey HELM, slate {said} for a learning update"
        named = topic.strip() if isinstance(topic, str) else ""
        if not named:
            return ""
        if _slate_topic(named) is not None:
            return named
        return f"Hey HELM, slate {named} for a learning update"

    @staticmethod
    def parse_and_screen(
        *,
        utterance: str,
        speaker_id: str,
        owner_speaker_id: str,
        edge_device_id: str,
        edge_platform: str,
        occupied_bitmap_sha256: str,
        target_trunk_sha256: str = QWEN3_4B_TRUNK_SPEC["trunk_sha256"],
    ) -> Dict[str, Any]:
        if edge_platform not in SUPPORTED_EDGE_PLATFORMS:
            return {"ok": False, "blocked": True, "status": "UNSUPPORTED_PLATFORM"}
        if speaker_id != owner_speaker_id:
            return {
                "ok": False,
                "blocked": True,
                "status": "UNAUTHORIZED_SPEAKER_SLATE_REFUSED",
            }
        ass = HCF.analyze_content_firewall(utterance)
        if ass.override_detected or ass.action != "ADMIT":
            return {
                "ok": False,
                "blocked": True,
                "status": "BLOCKED_BY_CONTENT_FIREWALL",
                "firewall_action": ass.action,
            }
        found = _slate_topic(utterance.strip())
        topic = found.strip().strip("\"'.,!?") if found is not None else None
        if not topic or len(topic) < 2:
            return {"ok": False, "blocked": True, "status": "NO_SLATE_TOPIC_FOUND"}
        ev_id = "slate_" + _sha256_str(f"{speaker_id}|{topic}|{utterance}")[:12]
        event = FullContextMirrorEvent(
            event_id=ev_id,
            edge_device_id=edge_device_id,
            edge_platform=edge_platform,
            speaker_partition_id=speaker_id,
            target_model_id=QWEN3_4B_TRUNK_SPEC["model_id"],
            target_trunk_sha256=target_trunk_sha256,
            domain_tag="user_slated_learning_update",
            turn_outcome="USER_SLATED_LEARNING_UPDATE",
            encrypted_turn_context=_sha256_str(f"AEAD_ENV|{speaker_id}|{utterance}"),
            occupied_quiet_col_bitmap_sha256=occupied_bitmap_sha256,
            priority="USER_SLATED_HIGH",
            slated_topic=topic,
        )
        return {
            "ok": True,
            "blocked": False,
            "status": "SLATED_FOR_HIGHER_SELF_COCOON",
            "slated_topic": topic,
            "event": event,
        }


@dataclass
class SignedSkillDeltaPacket:
    skill_id: str
    domain_tag: str
    speaker_scope: str
    target_model_id: str
    target_trunk_sha256: str
    teacher_engine_key: str
    teacher_model_id: str
    exact_cols: int
    exact_weights: int
    payload_bytes: int
    layer_col_indices: Dict[str, List[int]]
    l2_norm: float
    min_opt_steps_used: int
    multi_sentence_replay_used: bool
    task_targeted_profiling_used: bool
    cloud_shadow_audit: Dict[str, Any]
    payload_sha256: str
    glass_house_xray_receipt: Optional[Dict[str, Any]] = None
    signature_hmac_sha256: str = ""
    worm_retained: bool = False
    schema: str = SCHEMA_SKILL_PACKET

    def signable_body(self) -> Dict[str, Any]:
        d = asdict(self)
        d.pop("signature_hmac_sha256", None)
        return d

    def sign(self, signing_secret: str) -> str:
        self.signature_hmac_sha256 = _sign_hmac(signing_secret, self.signable_body())
        return self.signature_hmac_sha256


class QuietSlotBankManager:
    """Lower-Self Tier-2 Resident Core + Tier-3 Hot-Swap Disk Rack enforcing Law 7B and K_live_max."""

    def __init__(
        self,
        *,
        local_trunk_sha256: str = QWEN3_4B_TRUNK_SPEC["trunk_sha256"],
        signing_secret: str,
        owner_speaker_id: str,
        k_live_max: int = 1,  # Pinned by Gate E1 Law 7C (naive additive knee = 1; 5.22ms Tier-3 hot-swap)
        max_l2_norm: float = LAW7B_MAX_SKILL_L2,
    ) -> None:
        self.local_trunk_sha256 = local_trunk_sha256
        self._signing_secret = signing_secret
        self.owner_speaker_id = owner_speaker_id
        self.k_live_max = int(k_live_max)
        self.max_l2_norm = float(max_l2_norm)
        self.tier3_rack: Dict[str, SignedSkillDeltaPacket] = {}
        self.tier2_resident_order: List[str] = []
        self.occupied_cols: Dict[str, Set[int]] = {}
        self.audit_log: List[Dict[str, Any]] = []

    def occupied_bitmap_sha256(self) -> str:
        norm = {k: sorted(v) for k, v in sorted(self.occupied_cols.items())}
        return _sha256_str(_canon_json(norm))

    def verify_packet(self, pkt: SignedSkillDeltaPacket, *, raw_payload_bytes: Optional[bytes] = None) -> Tuple[bool, List[str]]:
        errs: List[str] = []
        expected_sig = _sign_hmac(self._signing_secret, pkt.signable_body())
        if not hmac.compare_digest(pkt.signature_hmac_sha256 or "", expected_sig):
            errs.append("INVALID_SIGNATURE")
        if raw_payload_bytes is not None:
            actual_sha = hashlib.sha256(raw_payload_bytes).hexdigest()
            if actual_sha != pkt.payload_sha256:
                errs.append("PAYLOAD_SHA256_MISMATCH")
        if pkt.target_trunk_sha256 != self.local_trunk_sha256:
            errs.append("TRUNK_SHA256_MISMATCH")
        if pkt.speaker_scope not in (self.owner_speaker_id, "global_skill"):
            errs.append("SPEAKER_SCOPE_VIOLATION")
        if not pkt.multi_sentence_replay_used:
            errs.append("LAW7B_MULTI_SENTENCE_REPLAY_REQUIRED")
        if float(pkt.l2_norm) > self.max_l2_norm:
            errs.append(f"LAW7B_L2_EXCEEDS_CAP:{pkt.l2_norm}>{self.max_l2_norm}")
        if int(pkt.min_opt_steps_used) < 60:
            errs.append("LAW5_MIN_OPT_STEPS_UNDER_60")
        aud = pkt.cloud_shadow_audit or {}
        if int(aud.get("train_test_overlap", 1)) != 0:
            errs.append("TRAIN_TEST_OVERLAP_NONZERO")
        if int(aud.get("poison_marker_leaks", 1)) != 0:
            errs.append("POISON_LEAKS_NONZERO")
        if float(aud.get("anchor_50_drift_pp", 99.0)) > 0.0:
            errs.append("ANCHOR_DRIFT_POSITIVE")
        if float(aud.get("multi_sentence_drift_pp", 99.0)) > 0.0:
            errs.append("MULTI_SENTENCE_REASONING_DRIFT_POSITIVE")
        if int(aud.get("valve_rhythm7_k", 0)) < 3:
            errs.append("VALVE_RHYTHM7_UNDER_3")
        if pkt.glass_house_xray_receipt is not None:
            gh_v = str(pkt.glass_house_xray_receipt.get("verdict", "")).upper()
            if gh_v != "ACCEPT":
                errs.append(f"GLASS_HOUSE_XRAY_REJECTED:{gh_v}")
            gh_drift = float(pkt.glass_house_xray_receipt.get("five_mind_subspace_drift", 99.0))
            if gh_drift > 0.05:
                errs.append(f"FIVE_MIND_SUBSPACE_DRIFT_EXCEEDED:{gh_drift}>0.05")
        return (len(errs) == 0), errs

    def install_to_tier3_rack(self, pkt: SignedSkillDeltaPacket, *, raw_payload_bytes: Optional[bytes] = None) -> Dict[str, Any]:
        ok, errs = self.verify_packet(pkt, raw_payload_bytes=raw_payload_bytes)
        if not ok:
            rec = {"ok": False, "rollback_bytes": 0, "skill_id": pkt.skill_id, "errors": errs}
            self.audit_log.append(rec)
            return rec
        self.tier3_rack[pkt.skill_id] = pkt
        rec = {"ok": True, "tier": "TIER3_HOTSWAP_RACK", "skill_id": pkt.skill_id, "rack_count": len(self.tier3_rack)}
        self.audit_log.append(rec)
        return rec

    def _has_col_collision(self, pkt: SignedSkillDeltaPacket) -> bool:
        for layer_k, cols in pkt.layer_col_indices.items():
            occ = self.occupied_cols.get(str(layer_k), set())
            if occ.intersection(cols):
                return True
        return False

    def _occupy(self, pkt: SignedSkillDeltaPacket) -> None:
        for layer_k, cols in pkt.layer_col_indices.items():
            self.occupied_cols.setdefault(str(layer_k), set()).update(int(c) for c in cols)

    def _release(self, pkt: SignedSkillDeltaPacket) -> None:
        for layer_k, cols in pkt.layer_col_indices.items():
            occ = self.occupied_cols.get(str(layer_k))
            if occ is not None:
                occ.difference_update(int(c) for c in cols)

    def promote_to_tier2_resident(self, skill_id: str) -> Dict[str, Any]:
        if skill_id not in self.tier3_rack:
            return {"ok": False, "error": "SKILL_NOT_IN_TIER3_RACK"}
        if skill_id in self.tier2_resident_order:
            self.tier2_resident_order.remove(skill_id)
            self.tier2_resident_order.append(skill_id)
            return {"ok": True, "already_resident": True, "evicted": []}
        pkt = self.tier3_rack[skill_id]
        evicted: List[str] = []
        while len(self.tier2_resident_order) >= self.k_live_max:
            lru_id = self.tier2_resident_order.pop(0)
            self._release(self.tier3_rack[lru_id])
            evicted.append(lru_id)
        if self._has_col_collision(pkt):
            return {"ok": False, "error": "DISJOINT_COLUMN_COLLISION", "evicted": evicted}
        self._occupy(pkt)
        self.tier2_resident_order.append(skill_id)
        return {
            "ok": True,
            "tier": "TIER2_RESIDENT_CORE",
            "skill_id": skill_id,
            "resident_count": len(self.tier2_resident_order),
            "evicted": evicted,
            "occupied_bitmap_sha256": self.occupied_bitmap_sha256(),
        }

    def rollback_skill(self, skill_id: str) -> Dict[str, Any]:
        was_res = False
        if skill_id in self.tier2_resident_order:
            self.tier2_resident_order.remove(skill_id)
            self._release(self.tier3_rack[skill_id])
            was_res = True
        removed = self.tier3_rack.pop(skill_id, None) is not None
        return {
            "ok": True,
            "skill_id": skill_id,
            "evicted_from_resident": was_res,
            "removed_from_rack": removed,
            "bytes_mutated_in_trunk": 0,
            "occupied_bitmap_sha256": self.occupied_bitmap_sha256(),
        }


class AmeliorationLeaderboardEngine:
    """Tracks Day-0 Bare 4B -> Previous -> Current Lower Self -> Higher-Self Ref & auto-rollbacks on drop."""

    def __init__(self, *, edge_platform: str, bank: QuietSlotBankManager) -> None:
        if edge_platform not in SUPPORTED_EDGE_PLATFORMS:
            raise ValueError(f"Unsupported edge_platform: {edge_platform}")
        self.edge_platform = edge_platform
        self.bank = bank
        self._prev_scores: Dict[str, float] = {}
        self.history: List[Dict[str, Any]] = []

    def record_periodic_eval(
        self,
        *,
        rotating_exam_seed: int,
        train_test_overlap: int,
        anchor_forgetting_drift_pp: float,
        multi_sentence_drift_pp: float,
        domain_evals: Sequence[Dict[str, Any]],
        newest_skill_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        if train_test_overlap != 0:
            raise ValueError("Leaderboard eval refused: train_test_overlap must be 0")
        rows: List[Dict[str, Any]] = []
        regressions: List[Dict[str, Any]] = []
        gains: List[float] = []
        for d in domain_evals:
            dom = str(d["domain"])
            day0 = float(d["day0_bare_4b_pct"])
            curr = float(d["current_lower_self_pct"])
            ref = float(d["higher_self_ref_pct"])
            prev = self._prev_scores.get(dom, day0)
            delta = curr - day0
            gains.append(delta)
            status = "VALIDATED_GAIN" if delta > 0.0 else ("UNCHANGED_QUEUED_COCOON" if delta == 0.0 else "REGRESSION_ALERT")
            if curr < prev or curr < day0:
                regressions.append({"domain": dom, "prev_pct": prev, "curr_pct": curr, "day0_pct": day0})
                status = "REGRESSION_ALERT"
            rows.append({
                "domain": dom,
                "day0_bare_4b_pct": day0,
                "prev_snapshot_pct": prev,
                "current_lower_self_pct": curr,
                "higher_self_ref_pct": ref,
                "delta_since_day0_pp": delta,
                "avg_tokens_out": float(d.get("avg_tokens_out", 0.0)),
                "avg_latency_ms": float(d.get("avg_latency_ms", 0.0)),
                "status": status,
            })
        if anchor_forgetting_drift_pp > 0.0:
            regressions.append({"domain": "anchor_50", "drift_pp": anchor_forgetting_drift_pp})
        if multi_sentence_drift_pp > 0.0:
            regressions.append({"domain": "multi_sentence_reasoning_anchor", "drift_pp": multi_sentence_drift_pp})

        auto_rollback = False
        rollback_receipt = None
        if regressions and newest_skill_id is not None:
            rollback_receipt = self.bank.rollback_skill(newest_skill_id)
            auto_rollback = True
        else:
            for r in rows:
                self._prev_scores[r["domain"]] = r["current_lower_self_pct"]

        snap = {
            "schema": SCHEMA_LEADERBOARD,
            "created_at_utc": _utc_now(),
            "edge_platform": self.edge_platform,
            "installed_skills_resident": len(self.bank.tier2_resident_order),
            "installed_skills_hotswap_rack": len(self.bank.tier3_rack),
            "rotating_exam_seed": int(rotating_exam_seed),
            "train_test_overlap_verified": 0,
            "notes_removed_cold_eval": True,
            "overall_amelioration_score_pp": sum(gains) / float(max(1, len(gains))),
            "anchor_forgetting_drift_pp": float(anchor_forgetting_drift_pp),
            "multi_sentence_drift_pp": float(multi_sentence_drift_pp),
            "domain_leaderboard": rows,
            "regression_alerts": regressions,
            "auto_rollback_triggered": auto_rollback,
            "rollback_receipt": rollback_receipt,
        }
        snap["snapshot_sha256"] = _sha256_str(_canon_json(snap))
        self.history.append(snap)
        return snap
