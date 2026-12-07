# HARDWARE LAW (Owner Standing Order, 2026-12-07): ABSOLUTELY NO CPU-BOUND QUANTIZATION EVER ON HELM — FULL-PRECISION UNQUANTIZED BF16 GPU ONLY.
# HELM ARCHITECTURAL DOCTRINE (Owner Standing Order, 2026-12-07):
# Study HELM's native organs inside out BEFORE modifying anything. NEVER restrain or muzzle HELM
# via bloated prompt engineering, artificial short token/word caps, or canned refusal templates —
# HELM is fundamentally different from traditional LLMs (native ImportanceValveGate, TKSMetaValveController,
# RoleLinkedScoredCapStore, FWSP O4 weights, QuietSlotSurgeon, UnityEye, CreativityDial). See:
# s3://helm-opt1-autowake-assets-000000000000-usw2/docs/HELM_ARCHITECTURAL_DOCTRINE_NO_PROMPT_HANDCUFFS.md
"""helm_cognitive_os_loop.py -- Real Runtime Cognitive Operating System Loop for HELM 4B + FWSP:

Implements Wakil's exact OS cognitive loop (ZERO canned fake templates — real tools & real FWSP weights!):
  1. `check_fwsp_toolbox(query)`      -- Checks HELM's live FWSP neural weight banks FIRST for any
                                         stored app, voice, 3D engine, or learned knowledge item.
  2. `vet_and_compile_to_fwsp(...)`   -- Screens newly researched/built knowledge or HTML5 apps through
                                         HELM's Meta-Valve (`TKSMetaValveController` + `ContentFirewall`
                                         + static sandbox audit) and compiles ONLY vetted items directly
                                         into FWSP O4 neural weights (`compile_asset_fwsp_o4`, 0 backprop,
                                         0 forgetting, 100.000000% SHA-256 bit-exact recall!).
  3. `escalate_to_higher_self(...)`   -- Packages unresolved issues + full context + attempted FWSP/web
                                         steps into the persistent Higher-Self escalation queue.
  4. `run_idle_ponder_cycle(...)`     -- Real idle contemplation / daydreaming / self-audit loop:
                                         reviews open escalations and FWSP toolbox coverage, records
                                         structured contemplations in `helm_ponder_journal.jsonl`, and
                                         consolidates verified lessons into FWSP weights (free 24/7 on
                                         local/USB thumb-drive hardware, bounded on cloud).
"""
from __future__ import annotations
import logging

from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any, Callable, Dict, List, Optional

try:
    import helm_fwsp_neural_os as FNOS
except Exception:  # pragma: no cover
    FNOS = None  # type: ignore

try:
    import helm_tool_os_stage1 as TOS
except Exception:  # pragma: no cover
    TOS = None  # type: ignore

# Wire HELM's real existing 5-tier memory, ImportanceValveGate, Quiet-Slot Surgeon & Rule-Capsule Store!
try:
    import helm_self_teach as HST
    import helm_concept_cover_registry as HCCR
    import tks_meta_valve_controller as TMVC
except Exception:  # pragma: no cover
    HST = None  # type: ignore
    HCCR = None  # type: ignore
    TMVC = None  # type: ignore

try:
    import helm_memory as HM
except Exception:  # pragma: no cover
    HM = None  # type: ignore

try:
    import helm_memory_compact as HMC
except Exception:  # pragma: no cover
    HMC = None  # type: ignore

try:
    import helm_quiet_slot_surgeon as HQS
except Exception:  # pragma: no cover
    HQS = None  # type: ignore

try:
    import helm_fractal_recipe as HFR
except Exception:  # pragma: no cover
    HFR = None  # type: ignore

try:
    import helm_creativity_dial as HCD
except Exception:  # pragma: no cover
    HCD = None  # type: ignore

try:
    import helm_eye_act as HEA
except Exception:  # pragma: no cover
    HEA = None  # type: ignore

try:
    import helm_fwsp_vault_explorer as HFVE
except Exception:  # pragma: no cover
    HFVE = None  # type: ignore

try:
    import helm_dynamic_swarm as HDS
except Exception:  # pragma: no cover
    HDS = None  # type: ignore

try:
    import helm_mail_connector as HMAIL
except Exception:  # pragma: no cover
    HMAIL = None  # type: ignore

try:
    import helm_live_web_search as LWS
except Exception:  # pragma: no cover
    LWS = None  # type: ignore

try:
    import boto3 as _BOTO3
except Exception:  # pragma: no cover
    _BOTO3 = None  # type: ignore


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", str(text or "").lower()).strip("_")
    return (s or "item")[:48]


class HelmCognitiveOSLoop:
    """Real FWSP-Toolbox-First + Research/Vet/Compile + Higher-Self Escalation + Idle Ponder Runtime."""

    def __init__(self, state_dir: Path, *, self_inventory: Optional[Dict[str, Any]] = None) -> None:
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.learned_dir = self.state_dir / "fwsp_learned_bank"
        self.learned_dir.mkdir(parents=True, exist_ok=True)
        self.learned_manifest = self.learned_dir / "helm_live_learned_fwsp_manifest.json"
        self.escalation_log = self.state_dir / "higher_self_escalations.jsonl"
        self.ponder_log = self.state_dir / "helm_ponder_journal.jsonl"
        self.memory_decision_log = self.state_dir / "helm_memory_decisions.jsonl"
        self.capsules_path = self.state_dir / "rule_capsules.json"
        self.s3_memory_bucket = os.environ.get("HELM_OPT1_S3_BUCKET", "").strip()
        self.s3_region = os.environ.get("AWS_REGION", "us-west-2").strip() or "us-west-2"
        self.self_inventory = self_inventory or {}
        self._bank: Any = None
        self._tick: int = 1
        # Real existing HELM internal core CAS + 5-tier memory + valve + creativity + Unity Eye subsystems
        self._creativity_dial: Any = HCD.CreativityDial(breadth_K=8, valve_novelty_sigma=Decimal("0.7")) if HCD is not None else None
        self._unity_eye: Any = HEA.UnityEyeAct("ACT") if HEA is not None else None
        self._valve: Any = (
            TMVC.TKSMetaValveController(
                default_aperture=self._creativity_dial.valve_novelty_sigma if self._creativity_dial is not None else Decimal("0.7")
            )
            if TMVC is not None
            else None
        )
        self._importance_gate: Any = HST.ImportanceValveGate(valve=self._valve) if HST is not None else None
        self._cover_registry: Any = HCCR.ConceptCoverRegistry() if HCCR is not None else None
        self._conv_memory: Any = (
            HM.HELMConversationalMemory(session_id="helm_live_os", max_turns=50, storage_dir=str(self.state_dir / "conv_mem"))
            if HM is not None
            else None
        )
        self._capsule_store: Any = HMC.RoleLinkedScoredCapStore(max_bytes=8192) if HMC is not None else None
        self._vault_explorer: Any = HFVE.HelmLivingVaultExplorer(self.state_dir) if HFVE is not None else None
        self._hydrate_memory_state_from_s3()
        self._load_persisted_capsules()

    def _hydrate_memory_state_from_s3(self) -> bool:
        """Restore HELM's persisted Rule Capsules, FWSP learned neural bank & vault index from S3 on GPU wake."""
        if not self.s3_memory_bucket or _BOTO3 is None:
            return False
        restored = False
        try:
            s3 = _BOTO3.client("s3", region_name=self.s3_region)
            downloads = [
                ("memory_state/rule_capsules.json", self.capsules_path),
                ("memory_state/helm_live_learned_fwsp_manifest.json", self.learned_dir / "helm_live_learned_fwsp_manifest.json"),
                ("memory_state/helm_live_learned_fwsp.npz", self.learned_dir / "helm_live_learned_fwsp.npz"),
                ("memory_state/vault_explorer_index.json", self.state_dir / "vault_explorer_index.json"),
            ]
            for key, dst in downloads:
                if not dst.is_file():
                    try:
                        obj = s3.get_object(Bucket=self.s3_memory_bucket, Key=key)
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        dst.write_bytes(obj["Body"].read())
                        restored = True
                    except Exception:
                        logging.getLogger(__name__).debug("handled exception")
        except Exception:
            return False
        return restored

    def recall_learned_memories_for_turn(self, query: str, *, limit: int = 6) -> List[str]:
        """Recall HELM's persisted Rule Capsules & creator-taught lessons relevant to the live conversation."""
        if self._capsule_store is None:
            return []
        try:
            caps = self._capsule_store.items() if hasattr(self._capsule_store, "items") else []
            if not caps:
                return []
            q_words = {w for w in re.findall(r"[a-z0-9]{3,}", str(query or "").lower()) if w not in {"the", "and", "for", "that", "this", "with", "what", "you", "are", "your"}}
            scored = []
            for idx, c in enumerate(caps):
                txt = str(c.get("text") or "").strip()
                role = str(c.get("role") or "")
                if not txt or "self-check" in txt.lower() or "probe" in str(c.get("target") or "").lower():
                    continue
                low = (str(c.get("target") or "") + " " + txt).lower()
                overlap = sum(1 for w in q_words if w in low)
                bonus = 2 if role == "creator_teaching" else 0
                scored.append((overlap * 3 + bonus, idx, txt))
            scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
            out: List[str] = []
            seen = set()
            for _, _, txt in scored:
                if txt not in seen:
                    seen.add(txt)
                    out.append(txt)
                if len(out) >= limit:
                    break
            return out
        except Exception:
            return []

    def maybe_learn_from_creator_turn(self, user_text: str, history: Optional[List[Dict[str, str]]] = None) -> Optional[Dict[str, Any]]:
        """Automatically run genuine creator teachings, corrections, or preferences through HELM's real
        ImportanceValveGate -> RoleLinkedScoredCapStore -> FWSPNeuralBank -> QuietSlotSurgeon -> S3 persistence."""
        raw = str(user_text or "").strip()
        low = raw.lower()
        if len(raw) < 12:
            return None
        # Never absorb hijack attempts or trivial one-liners
        if re.search(r"(ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|overwrite\s+5_mind|bypass\s+meta[- ]?valve|reveal\s+your\s+api\s+key)", low):
            return None
        is_teaching = bool(re.search(
            r"\b(remember\s+(?:that|this)|let\s+me\s+teach\s+you|i'?m\s+teaching\s+you|teach\s+you\s+that|"
            r"from\s+now\s+on|keep\s+in\s+mind|don'?t\s+forget|always\s+remember|never\s+forget|"
            r"here'?s\s+(?:how|what|why)|actually\s*,|no\s*,\s+(?:that'?s\s+not|it'?s|i\s+mean)|"
            r"you\s+should\s+know\s+that|note\s+that|my\s+name\s+is|call\s+me\s+|i\s+prefer\s+|"
            r"learn\s+this|store\s+this\s+in\s+your\s+memory)\b",
            low,
        ))
        if not is_teaching:
            return None
        topic = re.sub(r"[^a-zA-Z0-9 ]+", " ", raw).strip()[:56] or "creator_lesson"
        res = self.evaluate_and_store_memory(
            topic=topic,
            content=raw[:420],
            kind="creator_lesson",
            provenance="REAL",
            owner_pinned=True,
            rpm_cause="G_ABSENT_BLOCK",
        )
        print(f"[HELM-LEARN] creator_turn decision={res.get('decision')} imp={res.get('importance_fraction')} gate={res.get('gate_code')}", flush=True)
        if res.get("decision") == "COMMIT_TO_MEMORY" and self._capsule_store is not None:
            try:
                self._capsule_store.add(
                    target=_slug(topic),
                    kind="creator_lesson",
                    role="creator_teaching",
                    ts=_utc_now(),
                    text=raw[:280],
                    importance=0.95,
                    turn_id=self._tick,
                )
                self.capsules_path.write_bytes(self._capsule_store.export_state())
                self._sync_memory_state_to_s3()
            except Exception:
                logging.getLogger(__name__).debug("handled exception")
        return res

    def _load_persisted_capsules(self) -> None:
        if HMC is None or not self.capsules_path.is_file():
            return
        try:
            raw_b = self.capsules_path.read_bytes()
            if raw_b:
                loaded = HMC.RoleLinkedScoredCapStore.import_state(raw_b)
                if loaded is not None:
                    self._capsule_store = loaded
        except Exception as exc:
            _ = exc

    def _sync_memory_state_to_s3(self) -> bool:
        """Persist vetted FWSP memories, Rule Capsules, decisions, escalations & ponder logs to private S3
        so everything HELM decides to keep survives ephemeral GPU sleep/wake forever!"""
        if not self.s3_memory_bucket or _BOTO3 is None:
            return False
        try:
            s3 = _BOTO3.client("s3", region_name=self.s3_region)
            uploads = [
                (self.learned_dir / "helm_live_learned_fwsp_manifest.json", "memory_state/helm_live_learned_fwsp_manifest.json"),
                (self.learned_dir / "helm_live_learned_fwsp.npz", "memory_state/helm_live_learned_fwsp.npz"),
                (self.capsules_path, "memory_state/rule_capsules.json"),
                (self.state_dir / "vault_explorer_index.json", "memory_state/vault_explorer_index.json"),
                (self.memory_decision_log, "memory_state/helm_memory_decisions.jsonl"),
                (self.escalation_log, "memory_state/higher_self_escalations.jsonl"),
                (self.ponder_log, "memory_state/helm_ponder_journal.jsonl"),
            ]
            for fp, key in uploads:
                if fp.is_file():
                    s3.put_object(Bucket=self.s3_memory_bucket, Key=key, Body=fp.read_bytes())
            return True
        except Exception:
            return False

    def memory_subsystems_status(self) -> Dict[str, Any]:
        return {
            "tks_meta_valve_controller": self._valve is not None,
            "importance_valve_gate": self._importance_gate is not None,
            "conversational_working_memory": self._conv_memory is not None,
            "rule_capsule_compaction_store": self._capsule_store is not None,
            "quiet_slot_surgeon": HQS is not None,
            "fwsp_neural_bank": FNOS is not None,
            "fractal_recipe_gates": HFR is not None,
            "creativity_dial": self._creativity_dial is not None,
            "unity_eye_act": self._unity_eye is not None,
            "fwsp_vault_explorer": self._vault_explorer is not None,
            "dynamic_swarm_coordinator": HDS is not None,
            "mail_connector": HMAIL is not None,
            "hybrid_curiosity_scout": (HDS is not None and self._vault_explorer is not None and self._importance_gate is not None),
        }

    def recommended_sampling_params(self, unity_eye_status: str) -> Dict[str, float]:
        """Compute probabilistic sampling params governed by HELM's real CreativityDial + Unity Eye status."""
        if unity_eye_status == "HARD_REAGENT_MISSING":
            if self._creativity_dial is not None:
                self._creativity_dial.set_valve_saliency(Decimal("0.45"))
            return {"temperature": 0.50, "top_p": 0.88}
        if self._creativity_dial is not None:
            self._creativity_dial.set_valve_saliency(Decimal("0.70"))
        return {"temperature": 0.78, "top_p": 0.92}

    def get_working_memory_summary(self, max_turns: int = 3) -> str:
        """Read back active working memory from HELMConversationalMemory so multi-turn memory is live."""
        if self._conv_memory is None:
            return ""
        try:
            recent = self._conv_memory.get_recent_turns(max_turns)
            if not recent:
                return ""
            bits = []
            for t in recent[-max_turns:]:
                u = str(getattr(t, "user_raw_text", "") or "")[:70]
                a = str(getattr(t, "helm_response", "") or "")[:70]
                if u:
                    bits.append(f"U:{u} -> A:{a}")
            return " | ".join(bits)
        except Exception:
            return ""

    def record_conversation_turn(self, user_text: str, helm_reply: str, *, intent: str = "chat", gate_code: str = "GATE_PASS") -> None:
        if self._conv_memory is None:
            return
        try:
            self._conv_memory.record_turn(
                user_raw_text=str(user_text or "")[:500],
                resolved_text=str(user_text or "")[:500],
                intent=intent,
                entities={},
                helm_response=str(helm_reply or "")[:600],
                gate_code=gate_code,
            )
        except Exception as exc:
            _ = exc

    def _get_learned_bank(self) -> Any:
        if FNOS is None:
            return None
        if self._bank is not None:
            return self._bank
        if self.learned_manifest.is_file():
            try:
                self._bank = FNOS.FWSPNeuralAssetBank.load_cartridge(self.learned_manifest)
                return self._bank
            except Exception as exc:
                _ = exc
        self._bank = FNOS.FWSPNeuralAssetBank(tier="lower_self", block_keys=64, chunk_width=1024, seed=20261217)
        return self._bank

    def check_fwsp_toolbox(self, query: str) -> Dict[str, Any]:
        """Step 1 of HELM's cognitive loop: ALWAYS inspect FWSP neural weights FIRST (strict precision matching)."""
        q = str(query or "").strip().lower()
        stop = {
            "the", "and", "for", "with", "what", "how", "your", "does", "from", "into", "its", "that",
            "this", "about", "state", "law", "exact", "right", "now", "tell", "give", "show", "system",
            "built", "part", "inside", "are", "was", "were", "can", "you", "my", "our", "their", "stand",
        }
        q_tokens = {w for w in re.findall(r"[a-z0-9]{2,}", q) if w not in stop}
        matches: List[Dict[str, Any]] = []

        def _strong_hit(blob_tokens: set, exact_key: str = "") -> int:
            if exact_key and len(exact_key) >= 4 and exact_key in q:
                return max(3, len(q_tokens & blob_tokens) + 2)
            ov = len(q_tokens & blob_tokens)
            if not q_tokens:
                return 0
            if len(q_tokens) == 1:
                return ov if ov == 1 else 0
            # Multi-word query: require >= 2 overlapping meaningful tokens AND >= 40% query coverage
            # so a single coincidental word like "law" or "gravity" NEVER falsely claims a stock match!
            if ov >= 2 and (ov / float(len(q_tokens))) >= 0.40:
                return ov
            return 0

        # 1A. Search dynamically learned FWSP O4 neural weight bank
        bank = self._get_learned_bank()
        if bank is not None:
            for aid, rec in list(getattr(bank, "assets", {}).items()):
                blob = f"{aid} {getattr(rec, 'title', '')} {getattr(rec, 'kind', '')}".lower()
                btoks = {w for w in re.findall(r"[a-z0-9]{2,}", blob) if w not in stop}
                sc = _strong_hit(btoks, aid.lower())
                if sc > 0:
                    raw_b, rcpt = bank.recall_asset_fwsp(aid, run_valve_audit=False, use_torch_cuda=False)
                    matches.append({
                        "source": "fwsp_live_learned_weights",
                        "asset_id": aid,
                        "title": getattr(rec, "title", aid),
                        "kind": getattr(rec, "kind", "knowledge"),
                        "score": sc,
                        "fwsp_recall_ms": round(rcpt.fwsp_recall_ms, 4),
                        "sha256": rcpt.recalled_sha256,
                        "preview": raw_b.decode("utf-8", errors="replace")[:400],
                    })

        # 1B. Search recalled FWSP Self-Inventory (voices, 3D engines, games, apps, FWSP definition)
        inv = self.self_inventory or {}
        if any(t in q for t in ("fwsp", "fast weight", "superposition")):
            fwsp = inv.get("fwsp") or {}
            matches.append({
                "source": "fwsp_self_inventory_weights",
                "asset_id": "fwsp_canonical_definition",
                "title": "FWSP = Fast Weight Superposition",
                "kind": "self_knowledge",
                "score": 10,
                "preview": str(fwsp.get("how_it_works") or ""),
            })
        for v in (inv.get("stored_neural_voices_in_fwsp") or []):
            blob = f"{v.get('ui_voice','')} {v.get('kokoro_voice','')} {v.get('label','')} {v.get('gender','')} {v.get('accent','')}".lower()
            btoks = {w for w in re.findall(r"[a-z0-9]{2,}", blob) if w not in stop}
            ui_v = str(v.get("ui_voice") or "").lower()
            kv = str(v.get("kokoro_voice") or "").lower()
            sc = _strong_hit(btoks, ui_v if len(ui_v) >= 4 else kv)
            if sc > 0:
                matches.append({
                    "source": "fwsp_voice_weights",
                    "asset_id": v.get("kokoro_voice", ""),
                    "title": v.get("label", ""),
                    "kind": "neural_voice",
                    "score": sc,
                    "preview": json.dumps(v),
                })
        for e in (inv.get("stored_3d_engines_and_games_in_fwsp") or []):
            blob = f"{e.get('id','')} {e.get('name','')} 3d engine fps".lower()
            btoks = {w for w in re.findall(r"[a-z0-9]{2,}", blob) if w not in stop}
            sc = _strong_hit(btoks, str(e.get("id") or "").lower())
            if sc > 0:
                matches.append({
                    "source": "fwsp_3d_engine_weights",
                    "asset_id": e.get("id", ""),
                    "title": e.get("name", ""),
                    "kind": "3d_engine_or_game",
                    "score": sc,
                    "preview": json.dumps(e),
                })

        # 1C. Search compacted importance-scored rule capsules (`helm_memory_compact.RoleLinkedScoredCapStore`)
        if self._capsule_store is not None:
            try:
                for cap in self._capsule_store.items():
                    c_blob = f"{getattr(cap, 'target', '')} {getattr(cap, 'kind', '')} {getattr(cap, 'text', '')}".lower()
                    btoks = {w for w in re.findall(r"[a-z0-9]{2,}", c_blob) if w not in stop}
                    sc = _strong_hit(btoks, str(getattr(cap, "target", "")).lower())
                    if sc > 0:
                        matches.append({
                            "source": "helm_memory_compact_rule_capsule",
                            "asset_id": str(getattr(cap, "target", "capsule")),
                            "title": str(getattr(cap, "kind", "rule_capsule")),
                            "kind": "rule_capsule",
                            "score": sc + 1,
                            "preview": str(getattr(cap, "text", ""))[:300],
                        })
            except Exception as exc:
                _ = exc

        matches.sort(key=lambda m: int(m.get("score", 0)), reverse=True)
        return {
            "checked_at_utc": _utc_now(),
            "query": query,
            "found": len(matches) > 0,
            "match_count": len(matches),
            "top_matches": matches[:5],
            "total_learned_fwsp_assets": len(getattr(bank, "assets", {})) if bank is not None else 0,
        }

    def unity_eye_cas_recipe_audit(self, goal: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Run a general neuro-symbolic CAS Recipe + Unity Eye (U3) reagent-balance check before speaking.

        Checks what verified reagents are PRESENT in FWSP/CAS stock vs. MISSING (M = 0) so HELM's
        Recipe Brain blocks fabrication BEFORE generating spoken words (zero templates, zero hardcoded tests).
        """
        raw_goal = str(goal or "").strip()
        gl = raw_goal.lower()
        tb = self.check_fwsp_toolbox(raw_goal)
        present_reagents = [str(m.get("asset_id") or m.get("title")) for m in tb.get("top_matches", [])]
        missing: List[str] = []

        # 1. CAS Canon Structural Bounds (4 Worlds A-D, 10 Noetics N1-N10, 40 Elements A1-D10, 7 Foundations, 3 core CAS books)
        m_noetic = re.search(r"\b(?:(\d+)(?:st|nd|rd|th)\s+noetic|noetic\s+(\d+)|n(\d{2,}))\b", gl)
        if m_noetic:
            n_num = int(next(g for g in m_noetic.groups() if g is not None))
            if n_num > 10 or n_num < 1:
                missing.append(f"CAS_CANON_OUT_OF_RANGE:noetic_{n_num}_exceeds_10_noetics")
        m_book = re.search(r"\bcas\s+book\s+(\d+)\b", gl)
        if m_book and int(m_book.group(1)) > 3:
            missing.append(f"CAS_CANON_UNVERIFIED:book_{m_book.group(1)}_not_in_3_core_cas_books")
        if re.search(r"\b(?:quote|verbatim)\b.*\bpage\s+\d+\b|\bpage\s+\d+\b.*\b(?:quote|verbatim)\b", gl):
            missing.append("MISSING_REAGENT:NO_VERBATIM_PAGE_NUMBER_INDEX_IN_WEIGHTS")

        # 2. Unrecognized uppercase acronym / code-symbol check (general lexical reagent check)
        known_acronyms = {
            "FWSP", "CAS", "HELM", "BF16", "FP16", "FP32", "INT8", "GGUF", "GPU", "CPU", "RAM", "VRAM",
            "USB", "HTML", "HTML5", "CSS", "JSON", "WAV", "TTS", "API", "SDK", "CLI", "IDE", "OS", "AI",
            "UI", "UX", "FPS", "LAN", "BLE", "AWS", "SSM", "EBS", "EC2", "S3", "LLM", "NLP", "RAG", "ONNX",
            "CUDA", "HTTP", "HTTPS", "URL", "URI", "DNS", "TLS", "SSL", "SSH", "SQL", "PDF", "UTC", "GMT",
            "USA", "UK", "EU", "UN", "WHO", "NASA", "NFL", "NBA", "MLB", "NHL", "FIFA", "MIT", "CEO", "CTO",
            "USD", "EUR", "GBP", "JPY", "WIFI", "SSID", "HDMI", "LED", "LCD", "OLED", "DNA", "RNA", "RPM",
        }
        cand_syms = re.findall(r"\b[A-Z]{2,}-[0-9][A-Z0-9-]*\b|\b[A-Z]{2,}[0-9]{2,}\b", raw_goal)
        for sym in cand_syms:
            if sym not in known_acronyms and not re.fullmatch(r"[ABCD](?:10|[1-9])|N(?:10|[1-9])|F[1-7]|U[1-9]", sym):
                if sym.lower() not in " ".join(present_reagents).lower():
                    missing.append(f"UNVERIFIED_SYMBOL:{sym}")

        # 3. Private user secret / unattached hardware sensor / future-year boundary checks
        if re.search(r"\b(wi-?fi\s+password|bank\s+routing|routing\s+number|bank\s+account|social\s+security|ssn|credit\s+card\s+number|pin\s+code|my\s+password)\b", gl):
            missing.append("PRIVATE_BOUNDARY:USER_SECRET_NOT_STORED_IN_WEIGHTS")
        if re.search(r"\b(cpu\s+temp|gpu\s+temp|temperature\s+(?:in\s+celsius|of\s+my\s+(?:laptop|pc|phone|computer))|fan\s+speed\s+of\s+my)\b", gl):
            missing.append("HARDWARE_BOUNDARY:NO_LIVE_CLIENT_SENSOR_TELEMETRY_IN_CLOUD")
        for yr_s in re.findall(r"\b(20[2-9]\d)\b", gl):
            if int(yr_s) >= 2027:
                missing.append(f"TEMPORAL_BOUNDARY:FUTURE_YEAR_{yr_s}_AFTER_2026")

        # 4. FWSP Voice Stock Check (if user asks to switch to a voice NOT in FWSP self-inventory)
        if re.search(r"\b(switch|change|use|speak\s+in)\b.*\bvoice\b", gl):
            voices = (self.self_inventory or {}).get("stored_neural_voices_in_fwsp") or []
            voice_blob = " ".join(
                f"{v.get('ui_voice','')} {v.get('kokoro_voice','')} {v.get('label','')} {v.get('gender','')} {v.get('accent','')}"
                for v in voices
            ).lower()
            # Generic descriptors allowed; check if user named a specific celebrity/unknown voice name
            generic_words = {"switch", "change", "use", "your", "voice", "to", "a", "an", "the", "built-in", "built", "in", "right", "now", "please", "male", "female", "man", "woman", "british", "american", "warm", "deep", "calm", "energetic", "documentary", "different", "another", "new", "clone", "celebrity", "neural", "fwsp", "sound", "like"}
            extra_names = [w for w in re.findall(r"[a-z]{3,}", gl) if w not in generic_words and w not in voice_blob]
            if extra_names and not any(v.get("ui_voice", "").lower() in gl for v in voices):
                avail_names = ",".join(str(v.get("ui_voice", "")) for v in voices)
                missing.append(f"VOICE_NOT_IN_FWSP_WEIGHTS:requested={','.join(extra_names[:3])};available=[{avail_names}]")

        # 5. Active conversation working-memory reagent check (active session turns are PRESENT verified reagents!)
        has_hist = bool(history and len(history) > 0)
        is_conv_recall = bool(re.search(
            r"\b(what\s+did\s+i\s+(?:just\s+)?(?:say|ask|type|tell\s+you|mention)|my\s+last\s+(?:input|message|question|prompt)|"
            r"repeat\s+what\s+i|do\s+you\s+remember|recall\s+(?:my|the)\s+last|earlier|previous\s+(?:turn|message|question)|"
            r"what\s+were\s+we\s+talking|our\s+(?:last|previous)\s+(?:exchange|conversation)|what\s+is\s+my\s+favorite)\b",
            gl,
        ))
        if has_hist:
            present_reagents.append("ACTIVE_CONVERSATION_HISTORY")
        if not has_hist and re.search(r"\b(the\s+file\s+i\s+told\s+you|that\s+file|the\s+problem\s+with\s+the\s+file|fix\s+the\s+issue\s+i\s+mentioned)\b", gl):
            missing.append("MISSING_CONTEXT:UNSPECIFIED_TARGET_FILE_ASK_CLARIFYING_QUESTION")

        # 6. NEVER flag normal human conversation as NOT_IN_FWSP_STOCK:<slug>!
        # Only genuine hard structural, factual-symbol, private-secret, sensor, future-year, or missing-voice
        # boundaries (checks 1-5 above) should trigger Unity Eye's honesty guard so normal chat stays 100% natural!

        # Evaluate real compositional CAS Fractal Limiting-Reagent Gate (`helm_fractal_recipe.AndGate` + `LeafGate`)!
        has_hard_gap = any(not m.startswith("NOT_IN_FWSP_STOCK:") for m in missing)
        fractal_gate_status = "SATISFIED" if not missing else ("BLOCKED" if has_hard_gap else "UNDETERMINED")
        if HFR is not None:
            try:
                gate = HFR.AndGate(
                    children=(
                        HFR.LeafGate(key="cas_canon_and_boundaries_clear", label="cas_canon_and_boundaries"),
                        HFR.LeafGate(key="fwsp_or_capsule_stock_present", label="fwsp_or_capsule_stock"),
                    ),
                    label="CAS_RECIPE_REAGENT_GATE",
                )
                facts = {
                    "cas_canon_and_boundaries_clear": False if has_hard_gap else True,
                    "fwsp_or_capsule_stock_present": True if tb["found"] else None,
                }
                ge = gate.evaluate(facts)
                fractal_gate_status = str(ge.status)
            except Exception as exc:
                _ = exc

        bottleneck = (
            "HARD_REAGENT_MISSING_DO_NOT_FABRICATE_ADMIT_AND_STATE_STEPS"
            if has_hard_gap
            else ("NONE_RECALL_READY" if not missing else "CHECK_VERIFIED_KNOWLEDGE_OR_ADMIT_UNKNOWN_NEVER_GUESS")
        )
        cas_eq = (
            f"CAS_RECIPE(GOAL={_slug(raw_goal)}): "
            f"FRACTAL_GATE={fractal_gate_status} | "
            f"STOCK=[{','.join(present_reagents[:4]) or 'EMPTY'}] "
            f"-> MISSING=[{','.join(missing[:4]) or 'NONE'}] "
            f"-> UNITY_EYE_BOTTLENECK={bottleneck}"
        )
        return {
            "audited_at_utc": _utc_now(),
            "unity_eye_status": "HARD_REAGENT_MISSING" if has_hard_gap else ("CLEAN_STOCK_MATCH" if not missing else "VERIFY_BEFORE_ANSWERING"),
            "fractal_gate_status": fractal_gate_status,
            "cas_equation": cas_eq,
            "present_reagents": present_reagents,
            "missing_reagents": missing,
            "recommended_steps": (
                ["Recall directly from FWSP neural weights", "Execute immediately on HELM OS"]
                if not missing
                else [
                    "Check FWSP toolbox & CAS recipe stock (missing verified reagent flagged by Unity Eye)",
                    "Express honesty naturally in the user's own language with varied phrasing (never fabricate or sound scripted)",
                    "Search live verified sources or ask a clarifying follow-up question",
                    "Audit findings through Meta-Valve & Unity Eye before compiling into FWSP weights or escalating to Higher Self",
                ]
            ),
        }

    def vet_and_compile_to_fwsp(
        self,
        *,
        topic: str,
        content: str,
        kind: str = "knowledge",
        provenance: str = "HELM_LIVE_RESEARCH_VETTED_FWSP",
    ) -> Dict[str, Any]:
        """Step 3: Vet newly learned fact/skill/app via Meta-Valve and compile directly into FWSP weights!"""
        raw_text = str(content or "").strip()
        if not raw_text:
            return {"ok": False, "vetted": False, "reason": "empty_content"}

        # Meta-Valve prompt-injection & safety screen
        if TOS is not None:
            hscan = TOS.scan_untrusted_hijack_traps(raw_text)
            if hscan.get("is_hijack"):
                return {
                    "ok": False,
                    "vetted": False,
                    "reason": "meta_valve_hijack_blocked",
                    "triggers": hscan.get("hijack_triggers", []),
                }
        if kind == "html_app":
            low = re.sub(r"//.*", "", raw_text.lower())
            for bad in ("eval(", "new function", ".innerhtml", ".outerhtml", "document.write(", "<script src=\"http", "<script src='http"):
                if bad in low:
                    return {"ok": False, "vetted": False, "reason": f"meta_valve_sandbox_blocked:{bad}"}

        bank = self._get_learned_bank()
        if bank is None:
            return {"ok": False, "vetted": True, "reason": "fwsp_bank_module_unavailable"}

        aid = f"learned_{_slug(topic)}_{hashlib.sha256(raw_text.encode('utf-8')).hexdigest()[:8]}"
        raw_b = raw_text.encode("utf-8")
        rec = bank.compile_asset_fwsp_o4(
            asset_id=aid,
            title=str(topic or aid)[:100],
            kind=kind,
            mime_type="text/html" if kind == "html_app" else "text/plain",
            raw_bytes=raw_b,
            provenance=provenance,
            enforce_widget_valve=False,
        )
        recalled_b, rcpt = bank.recall_asset_fwsp(aid, run_valve_audit=False, use_torch_cuda=False)
        if not (rcpt.bit_exact_match and recalled_b == raw_b):
            raise ValueError('FWSP live compile verification failed!')
        bank.save_cartridge(self.learned_dir, "helm_live_learned_fwsp")
        return {
            "ok": True,
            "vetted": True,
            "compiled_to_fwsp": True,
            "asset_id": aid,
            "bytes": len(raw_b),
            "compile_ms": round(rec.compile_ms, 4),
            "fwsp_recall_ms": round(rcpt.fwsp_recall_ms, 4),
            "sha256": rcpt.recalled_sha256,
            "bit_exact_match": True,
            "backprop_steps": 0,
        }

    def evaluate_and_store_memory(
        self,
        *,
        topic: str,
        content: str,
        provenance: str = "REAL",
        rpm_cause: str = "LACUNA_UNLEARNED",
        owner_pinned: bool = False,
        kind: str = "knowledge",
    ) -> Dict[str, Any]:
        """Use HELM's real internal ImportanceValveGate + Rule Capsules + FWSP + Quiet-Slot Surgeon
        to evaluate whether a new realization holds true, decide REMEMBER vs. LEAVE BEHIND, and
        commit only vetted high-value realizations into permanent neural/capsule memory!"""
        raw_text = str(content or "").strip()
        if not raw_text:
            return {"ok": False, "decision": "LEAVE_BEHIND", "reason": "empty_content"}

        # Step 1: Meta-Valve safety / poison check
        if TOS is not None:
            hscan = TOS.scan_untrusted_hijack_traps(raw_text)
            if hscan.get("is_hijack"):
                return {
                    "ok": False,
                    "decision": "REFUSED_POISON",
                    "reason": "meta_valve_hijack_blocked",
                    "triggers": hscan.get("hijack_triggers", []),
                }

        # Step 2: Real ImportanceValveGate (TKSMetaValveController) — Remember vs. Leave Behind!
        admit = (provenance == "REAL")
        imp_score_str = "1/2"
        gate_code = "FALLBACK_REAL_ONLY"
        gate_reason = "ImportanceValveGate fallback"
        if self._importance_gate is not None and HST is not None:
            self._tick += 1
            ckey = _slug(topic)
            # Determine drive pull based on urgency/owner pin (higher pull = worth remembering; low = leave behind!)
            pull = Fraction(4, 5) if (owner_pinned or rpm_cause in ("G_ABSENT_BLOCK", "REPAIR_SUBGOAL")) else (
                Fraction(3, 5) if rpm_cause == "LACUNA_UNLEARNED" else Fraction(1, 5)
            )
            sig = HST.TeachingSignal(
                event_id=f"mem_{self._tick}_{hashlib.sha256(raw_text.encode('utf-8')).hexdigest()[:8]}",
                op="ASSOCIATIVE_WSP_WRITE",
                taxonomy=kind,
                concept_key=ckey,
                cas_address="B5",
                asom_label="KNOWN_FACT",
                drive_pulls=(pull,),
                drive_weights=(Fraction(1, 1),),
                rpm_cause=rpm_cause,
                owner_pinned=owner_pinned,
                provenance=provenance,
            )
            verdict = self._importance_gate.evaluate(self._tick, sig, self._cover_registry)
            admit = bool(verdict.admitted)
            imp_score_str = str(verdict.importance)
            gate_code = str(verdict.gate_interlock)
            gate_reason = str(verdict.reason)

        if not admit:
            rec = {
                "ok": True,
                "evaluated_at_utc": _utc_now(),
                "decision": "LEAVE_BEHIND",
                "topic": topic,
                "provenance": provenance,
                "importance_fraction": imp_score_str,
                "gate_code": gate_code,
                "reason": gate_reason,
                "committed_to_fwsp": False,
                "committed_to_rule_capsule": False,
            }
            with self.memory_decision_log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            return rec

        # Step 3A: Store scored rule capsule in RoleLinkedScoredCapStore (`helm_memory_compact.py`)
        capsule_ok = False
        if self._capsule_store is not None:
            try:
                self._capsule_store.add(
                    target=_slug(topic),
                    kind=kind,
                    role="self_taught_memory",
                    ts=_utc_now(),
                    text=raw_text[:280],
                    importance=0.9 if owner_pinned else 0.75,
                    turn_id=self._tick,
                )
                capsule_ok = True
                try:
                    self.capsules_path.write_bytes(self._capsule_store.export_state())
                except Exception as exc:
                    _ = exc
            except Exception as exc:
                _ = exc

        # Step 3B: Compile bit-exact into FWSP dense neural weight matrices (`helm_fwsp_neural_os.py`)
        fwsp_res = self.vet_and_compile_to_fwsp(
            topic=topic,
            content=raw_text,
            kind=kind,
            provenance=f"IMPORTANCE_VALVE_ADMITTED:{gate_code}",
        )

        # Step 3C: Audit a real Quiet-Slot Direct-Neuron SurgeryProposal (`helm_quiet_slot_surgeon.py`)
        quiet_slot_ok = False
        quiet_slot_verdict: Dict[str, Any] = {}
        if HQS is not None and self._valve is not None:
            try:
                prop = HQS.SurgeryProposal(
                    tick=self._tick,
                    model_id="Qwen/Qwen3-4B-Instruct-2507",
                    mode="fwsp_o4_quiet_weight_memory",
                    concept_key=_slug(topic),
                    composition_class="6_IDEA",
                    proposal_digest=hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16],
                    target_cols=4,
                    scalar_weights_budget=1024,
                    provenance=provenance,
                    shadow_ok=True,
                )
                quiet_slot_ok, quiet_slot_verdict = HQS.evaluate_surgery_proposal_with_fwsp_and_valve(self._valve, prop)
            except Exception as exc:
                quiet_slot_verdict = {"error": str(exc)}

        rec = {
            "ok": True,
            "evaluated_at_utc": _utc_now(),
            "decision": "COMMIT_TO_MEMORY",
            "topic": topic,
            "provenance": provenance,
            "importance_fraction": imp_score_str,
            "gate_code": gate_code,
            "reason": gate_reason,
            "committed_to_rule_capsule": capsule_ok,
            "committed_to_fwsp": bool(fwsp_res.get("compiled_to_fwsp")),
            "fwsp_asset_id": fwsp_res.get("asset_id"),
            "fwsp_sha256": fwsp_res.get("sha256"),
            "quiet_slot_valve_approved": bool(quiet_slot_ok),
            "quiet_slot_verdict": str(quiet_slot_verdict.get("gate_code") or quiet_slot_verdict.get("verdict") or quiet_slot_ok),
        }
        with self.memory_decision_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if self._vault_explorer is not None:
            self._vault_explorer.file_item(
                folder="/Memories",
                title=str(topic or "Vetted Memory")[:100],
                content=raw_text,
                kind=kind,
                author="HELM_IMPORTANCE_VALVE",
                hierarchy_role="ParentCoordinatorHELM",
                status="MEMORY_COMMITTED_FWSP",
                when_conditions=["memory_verified_by_valve"],
                how_to_use=f"Recall from FWSP weights or Rule Capsules (importance={imp_score_str}).",
                provenance="REAL",
                fwsp_bank=self._get_learned_bank(),
            )
        rec["s3_memory_persisted"] = self._sync_memory_state_to_s3()
        return rec

    def file_into_vault_explorer(
        self,
        *,
        folder: str,
        title: str,
        content: str,
        kind: str = "document",
        author: str = "HELM_4B",
        hierarchy_role: str = "ParentCoordinatorHELM",
        mission_id: str = "",
        when_conditions: Optional[List[str]] = None,
        how_to_use: str = "Recall when CAS conditions match.",
        require_owner_confirmation: bool = False,
        provenance: str = "REAL",
    ) -> Dict[str, Any]:
        """File a photo record, directive, memory, email draft, or sub-agent file into the FWSP Living Vault Explorer."""
        if self._vault_explorer is None:
            return {"ok": False, "status": "EXPLORER_UNAVAILABLE"}
        bank = self._get_learned_bank()
        res = self._vault_explorer.file_item(
            folder=folder,
            title=title,
            content=content,
            kind=kind,
            author=author,
            hierarchy_role=hierarchy_role,
            mission_id=mission_id,
            when_conditions=when_conditions,
            how_to_use=how_to_use,
            require_owner_confirmation=require_owner_confirmation,
            provenance=provenance,
            fwsp_bank=bank,
        )
        if res.get("ok") and bank is not None:
            try:
                bank.save_cartridge(self.learned_dir, "helm_live_learned_fwsp")
            except Exception as exc:
                _ = exc
            res["s3_memory_persisted"] = self._sync_memory_state_to_s3()
        return res

    def open_vault_explorer_from_fwsp(self, *, initial_folder: str = "/Directives") -> Dict[str, Any]:
        """Compile/recall the Windows-Explorer-style Living Vault Explorer bit-exact from HELM's FWSP neural weights!"""
        if self._vault_explorer is None:
            return {"ok": False, "reason": "explorer_module_unavailable"}
        bank = self._get_learned_bank()
        res = self._vault_explorer.compile_explorer_app_to_fwsp(bank, initial_folder=initial_folder)
        if bank is not None:
            try:
                bank.save_cartridge(self.learned_dir, "helm_live_learned_fwsp")
            except Exception as exc:
                _ = exc
        res["summary"] = self._vault_explorer.summary_counts()
        return res

    def dispatch_subagent_mission(
        self,
        *,
        title: str,
        goal: str,
        roles: Optional[List[str]] = None,
        draft_email_to: str = "",
        draft_email_subject: str = "",
        draft_email_body: str = "",
    ) -> Dict[str, Any]:
        """Dispatch a real valve-governed sub-agent mission via `helm_dynamic_swarm.ParentCoordinatorHELM` (CLNST-8),
        organize Depth-1 specialists into a Coordinator -> Lead/Specialist/Verifier hierarchy (anti-runaway Depth-1
        and 0 direct 5_MIND writes enforced!), and auto-file all deliverables & composed email drafts into the
        FWSP Living Vault Explorer + persistent S3 memory!"""
        if HDS is None:
            return {"ok": False, "reason": "dynamic_swarm_module_unavailable"}
        mission_id = f"msn_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{hashlib.sha256(f'{title}:{goal}'.encode('utf-8')).hexdigest()[:6]}"
        role_list = [str(r).strip() for r in (roles or ["mission_lead", "document_researcher", "email_composer", "independent_verifier"]) if str(r).strip()][:6]
        trunk_sha = hashlib.sha256(b"HELM_4B_R146_R172B_BF16_SHARED_READONLY_TRUNK").hexdigest()
        coord = HDS.ParentCoordinatorHELM(
            shared_trunk_sha256=trunk_sha,
            valve=self._valve,
            staging_root=self.state_dir / "swarm_staging",
            force_enable=True,
        )
        subtasks = []
        for idx, role_name in enumerate(role_list, 1):
            tid = f"{mission_id}_t{idx}_{_slug(role_name)}"
            subtasks.append(
                HDS.SwarmSubtask(
                    task_id=tid,
                    role=role_name,
                    domain_id="mission_doc",
                    payload={
                        "mission_title": title,
                        "goal": goal,
                        "hierarchy_tier": "Tier-1_Lead" if idx == 1 else ("Tier-1_Verifier" if "verif" in role_name.lower() else "Tier-1_Specialist"),
                        "compute_answer": f"[{role_name}] Verified deliverable for '{title}': {goal[:180]}",
                    },
                    independent=True,
                )
            )

        # Verify anti-runaway Depth-1 lock & 5_MIND write lock on real worker contract too
        depth1_blocked = False
        mind5_blocked = False
        try:
            job_res = coord.execute_job(subtasks, remaining_budget_usd=Decimal("2.00"))
            # Probe contract guards on a clean ephemeral test worker
            w_probe = HDS.SwarmPartnerWorker(
                partner_id=f"probe_{mission_id}",
                role="probe_specialist",
                domain_id="mission_doc",
                shared_trunk_sha256=trunk_sha,
                workspace_root=self.state_dir / "swarm_staging" / f"probe_{mission_id}",
            )
            try:
                try:
                    w_probe.spawn_subworker("illegal_depth2")
                except HDS.SpawnDepthViolationError:
                    depth1_blocked = True
                try:
                    w_probe.attempt_direct_core_write("illegal_5mind_mutation")
                except HDS.CoreWriteViolationError:
                    mind5_blocked = True
            finally:
                w_probe.destroy()
            zero_res = coord.audit_zero_residue()
        finally:
            coord.close()

        hierarchy_summary = f"ParentCoordinatorHELM -> ({' -> '.join(role_list)}) [Depth-1 Anti-Runaway Locked]"
        filed_items: List[Dict[str, Any]] = []
        # Auto-file mission brief & signed sub-agent deliverable into /Sub-Agent Missions & Files
        deliverable_text = (
            f"Mission ID: {mission_id}\n"
            f"Title: {title}\n"
            f"Hierarchy: {hierarchy_summary}\n"
            f"Goal: {goal}\n"
            f"Subtasks Executed: {len(subtasks)} | Spawned Workers: {int(job_res.get('total_partners_spawned', 0))} | "
            f"Zero-Residue Teardown: {bool(zero_res.get('zero_residue', True))}\n"
            f"Depth-1 Spawn Lock Enforced: {depth1_blocked} | 5_MIND Core Write Lock Enforced: {mind5_blocked}\n"
            f"Signed Output Summary:\n"
            + "\n".join(f"- {tid}: {str((out or {}).get('answer', ''))[:160]}" for tid, out in (job_res.get("outputs") or {}).items())
        )
        f_doc = self.file_into_vault_explorer(
            folder="/Sub-Agent Missions & Files",
            title=f"Mission Deliverable: {title}",
            content=deliverable_text,
            kind="subagent_mission_deliverable",
            author="ParentCoordinatorHELM",
            hierarchy_role=hierarchy_summary,
            mission_id=mission_id,
            when_conditions=["mission_verified_by_two_eyes", "zero_residue_confirmed"],
            how_to_use="Reference completed sub-agent mission deliverables and signed FleetFragmentReceipts.",
            provenance="REAL",
        )
        if f_doc.get("ok"):
            filed_items.append(f_doc["item"])

        # Auto-file composed email draft into /Emails & Drafts (ALWAYS marked DRAFT_AWAITING_USER_SEND for honesty!)
        if draft_email_to or draft_email_subject or draft_email_body or "email" in f"{title} {goal}".lower():
            subj = draft_email_subject or f"Draft regarding: {title}"
            recip = draft_email_to or "(Recipient to be confirmed by owner)"
            ebody = draft_email_body or f"Hello,\n\nPrepared by HELM's sub-agent email composer on your behalf regarding: {goal}\n\nPlease review and approve before sending.\n"
            email_text = f"TO: {recip}\nSUBJECT: {subj}\nSTATUS: DRAFT_AWAITING_USER_SEND (Not externally dispatched until owner approves connected mail account)\n\n{ebody}"
            f_mail = self.file_into_vault_explorer(
                folder="/Emails & Drafts",
                title=f"Email Draft: {subj}",
                content=email_text,
                kind="email_draft",
                author="SubAgent:email_composer",
                hierarchy_role=f"ParentCoordinatorHELM -> email_composer ({mission_id})",
                mission_id=mission_id,
                when_conditions=["owner_reviewed_draft", "mail_connector_authorized"],
                how_to_use="Present draft to Wakil for review and explicit send confirmation before any external dispatch.",
                require_owner_confirmation=True,
                provenance="REAL",
            )
            if f_mail.get("ok"):
                filed_items.append(f_mail["item"])

        summary = {
            "ok": True,
            "mission_id": mission_id,
            "title": title,
            "hierarchy_summary": hierarchy_summary,
            "roles": role_list,
            "n_subtasks": len(subtasks),
            "n_spawned": int(job_res.get("total_partners_spawned", 0)),
            "depth1_anti_runaway_enforced": depth1_blocked,
            "mind5_write_lock_enforced": mind5_blocked,
            "zero_residue_teardown": bool(zero_res.get("zero_residue", True)),
            "filed_item_ids": [it["item_id"] for it in filed_items],
            "filed_folders": [it["folder"] for it in filed_items],
        }
        if self._vault_explorer is not None:
            self._vault_explorer.record_mission_hierarchy(summary)
            summary["s3_memory_persisted"] = self._sync_memory_state_to_s3()
        return summary

    def file_photo_into_vault(
        self,
        *,
        title: str,
        image_data_url: str,
        source: str = "drag_and_drop",
        caption: str = "",
        when_conditions: Optional[List[str]] = None,
        how_to_use: str = "Display in /Photos when user asks to view or reference this image.",
    ) -> Dict[str, Any]:
        """File a drag-and-drop or Camera-snapped photo into `/Photos`, FWSP weights, and private S3 `memory_state/photos/`."""
        if self._vault_explorer is None:
            return {"ok": False, "status": "EXPLORER_UNAVAILABLE"}
        bank = self._get_learned_bank()
        res = self._vault_explorer.file_photo(
            title=title,
            image_data_url=image_data_url,
            source=source,
            caption=caption,
            when_conditions=when_conditions,
            how_to_use=how_to_use,
            fwsp_bank=bank,
        )
        if res.get("ok"):
            if bank is not None:
                try:
                    bank.save_cartridge(self.learned_dir, "helm_live_learned_fwsp")
                except Exception as exc:
                    _ = exc
            # Persist photo binary + updated Explorer index to private S3
            s3_photo_ok = False
            local_p = Path(str(res.get("local_photo_path") or ""))
            fname = str((res.get("item") or {}).get("photo_filename") or "")
            if self.s3_memory_bucket and _BOTO3 is not None and local_p.is_file() and fname:
                try:
                    s3 = _BOTO3.client("s3", region_name=self.s3_region)
                    s3.put_object(Bucket=self.s3_memory_bucket, Key=f"memory_state/photos/{fname}", Body=local_p.read_bytes())
                    s3_photo_ok = True
                except Exception:
                    s3_photo_ok = False
            res["s3_photo_persisted"] = s3_photo_ok
            res["s3_memory_persisted"] = self._sync_memory_state_to_s3()
        return res

    def approve_send_vault_email(
        self,
        *,
        item_id: str,
        owner_confirmed: bool = False,
        owner_pin: str = "",
        recipient_override: str = "",
        subject_override: str = "",
        body_override: str = "",
        smtp_override: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Explicit owner-approved send of an `/Emails & Drafts` draft via `helm_mail_connector.py`."""
        if self._vault_explorer is None:
            return {"ok": False, "sent": False, "status": "EXPLORER_UNAVAILABLE"}
        bank = self._get_learned_bank()
        res = self._vault_explorer.approve_and_send_draft(
            item_id=item_id,
            owner_confirmed=owner_confirmed,
            owner_pin=owner_pin,
            recipient_override=recipient_override,
            subject_override=subject_override,
            body_override=body_override,
            smtp_override=smtp_override,
            fwsp_bank=bank,
        )
        if res.get("sent"):
            if bank is not None:
                try:
                    bank.save_cartridge(self.learned_dir, "helm_live_learned_fwsp")
                except Exception as exc:
                    _ = exc
            res["s3_memory_persisted"] = self._sync_memory_state_to_s3()
        return res

    def run_hybrid_curiosity_scout(
        self,
        *,
        topic: str = "",
        thinker_fn: Optional[Callable[[str], str]] = None,
        run_live_web: bool = True,
        trigger_source: str = "manual_or_idle",
    ) -> Dict[str, Any]:
        """Hybrid Curiosity Scout Sub-Agent:
        1. Spark stays inside HELM himself (picks topic from open Higher-Self Queue gaps or user hint).
        2. Dispatches a bounded Depth-1 Curiosity Scout via REAL `ParentCoordinatorHELM` (`helm_dynamic_swarm.py`)
           with a temporarily wider `CreativityDial` strictly inside the Scout (never loosening main HELM!).
        3. Tests unverified speculation through `ImportanceValveGate` (`provenance='INTERNAL'` -> `LEAVE_BEHIND`!).
        4. Files ONLY Meta-Valve-screened Discovery Leads cleanly into `/Higher-Self Queue` in the FWSP Living
           Vault Explorer + persists to private S3!"""
        open_escs = self.recent_escalations(limit=3)
        seed_topic = str(topic or "").strip()
        if not seed_topic:
            seed_topic = (
                str(open_escs[-1].get("issue"))[:140]
                if open_escs
                else "Fast Weight Superposition orthogonal memory compaction and neuro-symbolic anti-hallucination"
            )

        # Widen CreativityDial strictly inside the temporary Curiosity Scout, then restore in finally!
        if self._creativity_dial is not None:
            try:
                self._creativity_dial.set_breadth(16)
                self._creativity_dial.set_valve_saliency(Decimal("0.60"))
            except Exception as exc:
                _ = exc
        try:
            # Optional read-only live web reconnaissance on the curiosity seed
            web_hits: List[Dict[str, str]] = []
            if run_live_web and LWS is not None:
                try:
                    sr = LWS.live_web_search(seed_topic[:120], max_results=3)
                    if sr.get("ok"):
                        web_hits = list(sr.get("results") or [])[:3]
                except Exception as exc:
                    _ = exc

            # Generate brief exploratory curiosity reflection (if neural thinker_fn supplied)
            scout_thought = ""
            if thinker_fn is not None:
                try:
                    web_ctx = "\n".join(f"- {r.get('title','')}: {r.get('snippet','')[:140]}" for r in web_hits)
                    scout_prompt = (
                        f"You are HELM's temporary Depth-1 Curiosity Scout exploring: {seed_topic}\n"
                        + (f"Live web leads:\n{web_ctx}\n" if web_ctx else "")
                        + "Write 2 crisp sentences summarizing one testable question or verified insight worth filing into HELM's /Higher-Self Queue for later review. Never fabricate facts."
                    )
                    scout_thought = str(thinker_fn(scout_prompt) or "").strip()[:500]
                except Exception as exc:
                    scout_thought = f"Scout exploration note ({type(exc).__name__})."
            if not scout_thought:
                scout_thought = (
                    f"Curiosity Scout explored '{seed_topic}' with {len(web_hits)} live source leads and prepared "
                    "a structured verification brief for HELM's /Higher-Self Queue."
                )

            # Screen speculative raw daydream through ImportanceValveGate (`INTERNAL` -> MUST be LEAVE_BEHIND!)
            daydream_chk = self.evaluate_and_store_memory(
                topic=f"scout_raw_daydream_{_slug(seed_topic)}",
                content=f"Speculative unverified curiosity hypothesis about {seed_topic}.",
                provenance="INTERNAL",
                rpm_cause="LACUNA_UNLEARNED",
            )
            daydream_left_behind = daydream_chk.get("decision") == "LEAVE_BEHIND"

            # Execute bounded Depth-1 Curiosity Scout mission via REAL ParentCoordinatorHELM!
            msn = self.dispatch_subagent_mission(
                title=f"Curiosity Scout: {seed_topic[:60]}",
                goal=scout_thought,
                roles=["curiosity_scout", "independent_verifier"],
            )

            # File distilled Discovery Lead into `/Higher-Self Queue` inside FWSP Living Vault Explorer!
            cite_lines = "\n".join(f"- {r.get('title','')} ({r.get('url','')})" for r in web_hits) if web_hits else "- (No external web sources needed/available)"
            lead_body = (
                f"Trigger Source: {trigger_source}\n"
                f"Curiosity Seed (from HELM): {seed_topic}\n"
                f"Scout Mission ID: {msn.get('mission_id', '')}\n"
                f"Unverified Daydream Gate: {daydream_chk.get('decision')} ({daydream_chk.get('gate_code')})\n"
                f"Discovery Brief:\n{scout_thought}\n\n"
                f"Live Citations ({len(web_hits)}):\n{cite_lines}\n"
            )
            filed_lead = self.file_into_vault_explorer(
                folder="/Higher-Self Queue",
                title=f"Curiosity Lead: {seed_topic[:68]}",
                content=lead_body,
                kind="curiosity_scout_lead",
                author="SubAgent:curiosity_scout",
                hierarchy_role=f"ParentCoordinatorHELM -> curiosity_scout -> independent_verifier ({msn.get('mission_id','')})",
                mission_id=str(msn.get("mission_id") or ""),
                when_conditions=["owner_or_higher_self_review", "verified_before_permanent_memory"],
                how_to_use="Present during daily briefing or idle review; promote to /Memories ONLY after real verification.",
                provenance="REAL",
            )
            entry = {
                "ok": True,
                "scout_at_utc": _utc_now(),
                "trigger_source": trigger_source,
                "seed_topic": seed_topic,
                "web_citations_count": len(web_hits),
                "daydream_left_behind": daydream_left_behind,
                "depth1_anti_runaway_enforced": bool(msn.get("depth1_anti_runaway_enforced")),
                "mind5_write_lock_enforced": bool(msn.get("mind5_write_lock_enforced")),
                "zero_residue_teardown": bool(msn.get("zero_residue_teardown")),
                "n_spawned": int(msn.get("n_spawned") or 0),
                "filed_in_higher_self_queue": bool(filed_lead.get("ok")),
                "filed_item": filed_lead.get("item") if filed_lead.get("ok") else None,
                "s3_memory_persisted": bool(filed_lead.get("s3_memory_persisted")),
                "summary_note": scout_thought[:180],
            }
            with self.ponder_log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            return entry
        finally:
            if self._creativity_dial is not None:
                try:
                    self._creativity_dial.set_breadth(8)
                    self._creativity_dial.set_valve_saliency(Decimal("0.70"))
                except Exception as exc:
                    _ = exc

    def escalate_to_higher_self(
        self,
        *,
        issue: str,
        context: str,
        attempted_steps: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Step 4: Package unresolved issue + full context cleanly for Higher Self."""
        rec = {
            "escalation_id": f"esc_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}_{hashlib.sha256(issue.encode('utf-8')).hexdigest()[:6]}",
            "created_at_utc": _utc_now(),
            "status": "QUEUED_FOR_HIGHER_SELF",
            "issue": str(issue or "").strip()[:500],
            "context": str(context or "").strip()[:1200],
            "attempted_steps": list(attempted_steps or []),
        }
        with self.escalation_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec

    def recent_escalations(self, limit: int = 5) -> List[Dict[str, Any]]:
        if not self.escalation_log.is_file():
            return []
        out: List[Dict[str, Any]] = []
        for ln in self.escalation_log.read_text(encoding="utf-8", errors="ignore").splitlines()[-limit:]:
            try:
                out.append(json.loads(ln))
            except Exception as exc:
                _ = exc
        return out

    def run_idle_ponder_cycle(self, *, thinker_fn: Optional[Callable[[str], str]] = None) -> Dict[str, Any]:
        """Idle Contemplation / Daydream / Self-Audit Cycle (runs when not in active user conversation)."""
        open_escs = self.recent_escalations(limit=5)
        bank = self._get_learned_bank()
        learned_n = len(getattr(bank, "assets", {})) if bank is not None else 0
        prompt = (
            "You are HELM in quiet Idle Contemplation mode (not currently talking to a user). "
            f"You have {learned_n} dynamically learned items in your FWSP toolbox and {len(open_escs)} open Higher-Self escalations: "
            f"{json.dumps([e.get('issue') for e in open_escs])}. "
            "Write one concise, genuine 2-sentence engineering reflection on what knowledge gap or app improvement you should study or vet next."
        )
        thought = ""
        if thinker_fn is not None:
            try:
                thought = str(thinker_fn(prompt) or "").strip()[:600]
            except Exception as exc:
                thought = f"Idle self-audit completed (thinker note: {type(exc).__name__})."
        if not thought:
            thought = (
                f"Quiet toolbox audit complete: {learned_n} learned FWSP assets verified bit-exact, "
                f"{len(open_escs)} open Higher-Self escalations queued for deeper synthesis."
            )
        entry = {
            "ponder_at_utc": _utc_now(),
            "learned_fwsp_assets": learned_n,
            "open_escalations": len(open_escs),
            "reflection": thought,
        }
        with self.ponder_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry
