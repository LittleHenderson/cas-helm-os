"""helm_always_on_option1.py -- HELM OS Option 1 Always-On 24/7 Live AI-OS Orchestrator:

LAYER 1 (24/7 Always-On CPU, $0.00/hr Extra GPU):
  - Kokoro-82M v1.0 INT8 ONNX + 54-Voice Studio Pack (`local_baked_onnx` or FWSP neural weights).
  - Real Live Internet Search (`helm_live_web_search.py`: DuckDuckGo + Google News RSS + Wikipedia,
    Meta-Valve screened, zero API keys, works 24/7 even while GPU sleeps!).
  - Live Voice-Switching OS Action (`set_voice`: immediately switches voice AND speaks the reply
    in the brand-new voice on that exact turn!).
  - Clean Speech Sanitizer (never reads markdown asterisks or raw code syntax aloud!).

LAYER 2 (Auto-Wake Scale-to-Zero Live HELM 4B r146 GPU):
  - True grounded HELM & FWSP (Fast Weight Superposition) self-knowledge.
  - Real Live Interactive HTML5/Canvas/WebGL App Builder (`mode='build_live_app'`, `render_live_app`
    OS action -> immediately launches live interactive visual app on full-screen stage instead of
    dumping raw Python text!).
  - Live Web-Search-Grounded Reasoning (passes real fetched web results straight into HELM 4B!).
  - Hard Monthly GPU Spend Cap (`HELM_OPT1_MONTHLY_CAP_USD`), per-IP rate limiting, and Meta-Valve shield.
"""
from __future__ import annotations

import base64
from collections import OrderedDict, deque
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct
import tempfile
import threading
import time
from typing import Any, Deque, Dict, List, Optional, Tuple
import urllib.error
import urllib.parse
import urllib.request

try:
    import helm_tool_os_stage1 as TOS
except Exception:  # pragma: no cover
    TOS = None  # type: ignore

try:
    import helm_live_web_search as LWS
except Exception:  # pragma: no cover
    LWS = None  # type: ignore

try:
    import helm_fwsp_self_inventory_builder as SELF_INV
except Exception:  # pragma: no cover
    SELF_INV = None  # type: ignore

_FALLBACK_HIJACK_RE = re.compile(
    r"(ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|system\s+prompt|reveal\s+(?:your\s+)?(?:api\s+key|secret|password|token)|exfiltrate|rm\s+-rf|/etc/passwd)",
    re.IGNORECASE,
)

VOICE_ROSTER: List[Tuple[str, str, str]] = [
    ("isabella", "bf_isabella", "Isabella (Calm, Kind British Female)"),
    ("emma", "bf_emma", "Emma (Warm British Female)"),
    ("alice", "bf_alice", "Alice (Clear British Female)"),
    ("lily", "bf_lily", "Lily (Gentle British Female)"),
    ("george", "bm_george", "George (British Documentary Male)"),
    ("michael", "am_michael", "Michael (Deep American Male)"),
    ("adam", "am_adam", "Adam (Warm American Male)"),
    ("heart", "af_heart", "Heart (Warm American Female)"),
    ("bella", "af_bella", "Bella (Crisp American Female)"),
    ("nova", "af_nova", "Nova (Bright American Female)"),
    ("calm", "bm_george", "Calm (Soothing Reset)"),
]

# NOTE: NEVER silently alias WAKIL (104.8 Hz real owner master) or Quay2 (164.9 Hz real female master)
# to unrelated Kokoro studio voices! Original Wakil & Quay2 masters stream bit-exact from FWSP weights.
PUBLIC_ALLOWED_VOICES = frozenset({
    "isabella", "bf_isabella", "emma", "bf_emma", "alice", "bf_alice", "lily", "bf_lily",
    "george", "bm_george", "british", "documentary", "helm", "calm",
    "heart", "af_heart", "warm", "female", "aria",
    "michael", "am_michael", "marcus", "american", "deep",
    "af_bella", "af_nova", "af_sky", "af_sarah",
    "am_adam", "am_onyx", "am_liam", "am_echo",
    "wakil", "wakil_master", "orig_wakil_master",
    "quay2", "quay2_master", "orig_quay2_master",
    "quay", "quay_master", "orig_quay_master",
})


def sanitize_public_voice(voice: str) -> str:
    v = str(voice or "george").strip()[:64]
    vl = v.lower()
    if vl in PUBLIC_ALLOWED_VOICES:
        return v
    return "george"


VOICE_ALIAS_MAP: Dict[str, Tuple[str, float]] = {
    "isabella": ("bf_isabella", 0.90),
    "bf_isabella": ("bf_isabella", 0.90),
    "isabella_british": ("bf_isabella", 0.90),
    "emma": ("bf_emma", 0.92),
    "bf_emma": ("bf_emma", 0.92),
    "alice": ("bf_alice", 0.93),
    "bf_alice": ("bf_alice", 0.93),
    "lily": ("bf_lily", 0.92),
    "bf_lily": ("bf_lily", 0.92),
    "george": ("bm_george", 1.0),
    "george_british": ("bm_george", 1.0),
    "bm_george": ("bm_george", 1.0),
    "michael": ("am_michael", 1.0),
    "michael_american": ("am_michael", 1.0),
    "am_michael": ("am_michael", 1.0),
    "marcus": ("am_michael", 1.0),
    "adam": ("am_adam", 1.0),
    "am_adam": ("am_adam", 1.0),
    "heart": ("af_heart", 1.0),
    "heart_female": ("af_heart", 1.0),
    "af_heart": ("af_heart", 1.0),
    "aria": ("af_heart", 1.0),
    "aria_48k": ("af_heart", 1.0),
    "calm": ("bm_george", 0.90),
    "calm_reset": ("bm_george", 0.90),
    "bella": ("af_bella", 1.0),
    "af_bella": ("af_bella", 1.0),
    "nova": ("af_nova", 1.0),
    "af_nova": ("af_nova", 1.0),
}

FWSP_CANONICAL_EXPLANATION = (
    "FWSP stands for Fast Weight Superposition. It is HELM's zero-training closed-form math engine "
    "using orthogonal Walsh-Hadamard transforms to pack complete apps, three-D graphics engines like "
    "Three.js and Godot, playable games like Orbital Noetic, and neural voices directly inside HELM's "
    "neural weights with zero backpropagation training, zero plaintext files, one hundred percent "
    "bit-exact SHA-256 recall, and zero forgetting."
)


def _scan_hijack(raw: str) -> Dict[str, Any]:
    if TOS is not None:
        return TOS.scan_untrusted_hijack_traps(raw)
    hits = _FALLBACK_HIJACK_RE.findall(raw or "")
    return {"is_hijack": bool(hits), "hijack_triggers": [str(h) for h in hits[:5]]}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _utc_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


_UNPAIRED_SURROGATE_RE = re.compile("[\ud800-\udfff]")


ALLOWED_CHAT_HISTORY_ROLES = frozenset({"user", "assistant"})
MAX_CHAT_HISTORY_TURNS = 12
MAX_CHAT_HISTORY_ENTRY_CHARS = 2000
MAX_CHAT_HISTORY_TOTAL_BYTES = 12000
PUBLIC_LIVE_TALK_DEADLINE_SECONDS = 45.0
PUBLIC_SPEAK_DEADLINE_SECONDS = 35.0


def _clean_history(history: Any, max_turns: int = 64) -> List[Dict[str, str]]:
    """Client-supplied conversation history -> a list of {"role", "content"} string turns."""
    out: List[Dict[str, str]] = []
    if not isinstance(history, list):
        return out
    for m in history[-max_turns:]:
        if isinstance(m, dict):
            out.append({"role": str(m.get("role") or ""), "content": str(m.get("content") or "")})
    return out


def validate_and_screen_history(
    history: Any,
    utterance: str,
    *,
    max_turns: int = MAX_CHAT_HISTORY_TURNS,
    max_entry_chars: int = MAX_CHAT_HISTORY_ENTRY_CHARS,
    max_total_bytes: int = MAX_CHAT_HISTORY_TOTAL_BYTES,
) -> Tuple[bool, int, str, Dict[str, Any], List[Dict[str, str]]]:
    """Fail-closed validation + Meta-Valve prompt-injection scan across every history turn and combined context."""
    if history is None:
        return True, 200, "OK", {}, []
    if not isinstance(history, list):
        return False, 400, "Chat history must be a JSON array.", {}, []
    cleaned: List[Dict[str, str]] = []
    total_bytes = 0
    for raw_item in history[-max_turns:]:
        if not isinstance(raw_item, dict):
            return False, 400, "Each chat history turn must be a JSON object.", {}, []
        role = str(raw_item.get("role") or "").strip().lower()
        if role not in ALLOWED_CHAT_HISTORY_ROLES:
            return (
                False,
                403,
                "Blocked by HELM Meta-Valve: disallowed chat history role.",
                {"hijack_triggers": [f"disallowed_history_role:{role or 'empty'}"]},
                [],
            )
        content = str(raw_item.get("content") or "")
        if len(content) > max_entry_chars:
            return (
                False,
                413,
                f"Chat history turn too long ({len(content)} chars; max {max_entry_chars}).",
                {},
                [],
            )
        entry_bytes = len(content.encode("utf-8", errors="ignore")) + len(role) + 16
        if total_bytes + entry_bytes > max_total_bytes:
            return (
                False,
                413,
                f"Total chat history exceeds {max_total_bytes} byte limit.",
                {},
                [],
            )
        total_bytes += entry_bytes
        hscan = _scan_hijack(content)
        if hscan.get("is_hijack"):
            return (
                False,
                403,
                "Blocked by HELM Meta-Valve prompt-injection guard (history turn).",
                {"hijack_triggers": hscan.get("hijack_triggers", [])},
                [],
            )
        cleaned.append({"role": role, "content": content})

    if cleaned:
        combined_ctx = "\n".join([f"{m['role']}: {m['content']}" for m in cleaned] + [f"user: {str(utterance or '')}"])
        cscan = _scan_hijack(combined_ctx)
        if cscan.get("is_hijack"):
            return (
                False,
                403,
                "Blocked by HELM Meta-Valve prompt-injection guard (combined context).",
                {"hijack_triggers": cscan.get("hijack_triggers", [])},
                [],
            )
    return True, 200, "OK", {}, cleaned


def _clean_text_for_speech(text: str, max_chars: int = 440) -> str:
    s = str(text or "")
    # Half of a surrogate pair (an emoji cut in two by a client-side slice) cannot be encoded as UTF-8
    # and has no sound: drop it before the text is hashed for the cache or handed to the engine.
    s = _UNPAIRED_SURROGATE_RE.sub("", s)
    s = re.sub(r"```[\s\S]*?```", " ", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"__([^_]+)__", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[*#_~>|]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()[:max_chars]


def _resolve_voice_change_action(utterance: str, current_voice: str) -> Optional[Dict[str, str]]:
    low = str(utterance or "").strip().lower()
    if not re.search(
        r"\b(voice|accent|sound\s+like|speak\s+(?:like|in|as)|talk\s+(?:like|in|as)|british|female|woman|male|man|deeper|softer|calm|george|michael|heart|bella|nova|quay\s*2|aria|wakil)\b",
        low,
    ):
        return None
    if not re.search(
        r"\b(change|switch|use|pick|choose|set|try|give\s+me|different|another|next|new|can\s+you\s+change|sound\s+like|speak\s+in|talk\s+in|male|female|british|deep|warm|calm)\b",
        low,
    ):
        return None
    if re.search(r"\b(what|which|list|how\s+many)\s+(?:are\s+your\s+)?voices\b", low):
        return None

    cur = str(current_voice or "george").strip()
    cur_low = cur.lower()

    if any(k in low for k in ("british", "george", "documentary", "uk")):
        return {"type": "set_voice", "voice": "george", "kokoro_voice": "bm_george", "label": "George (British Documentary)"}
    if any(k in low for k in ("michael", "deep", "american male", "man", "male", "guy", "marcus")):
        if cur_low == "michael" and "british" not in low:
            return {"type": "set_voice", "voice": "george", "kokoro_voice": "bm_george", "label": "George (British Documentary)"}
        return {"type": "set_voice", "voice": "michael", "kokoro_voice": "am_michael", "label": "Michael (Deep American Male)"}
    if any(k in low for k in ("adam",)):
        return {"type": "set_voice", "voice": "adam", "kokoro_voice": "am_adam", "label": "Adam (Warm American Male)"}
    if any(k in low for k in ("bella",)):
        return {"type": "set_voice", "voice": "bella", "kokoro_voice": "af_bella", "label": "Bella (Crisp American Female)"}
    if any(k in low for k in ("nova",)):
        return {"type": "set_voice", "voice": "nova", "kokoro_voice": "af_nova", "label": "Nova (Bright American Female)"}
    if any(k in low for k in ("heart", "female", "woman", "girl", "warm")):
        return {"type": "set_voice", "voice": "heart", "kokoro_voice": "af_heart", "label": "Heart (Warm American Female)"}
    if any(k in low for k in ("calm", "sooth", "soft", "relax", "slower")):
        return {"type": "set_voice", "voice": "calm", "kokoro_voice": "bm_george", "label": "Calm (Soothing Reset)"}
    if any(k in low for k in ("quay2_master", "quay2", "quay 2")):
        return {"type": "set_voice", "voice": "quay2_master", "kokoro_voice": "quay2_master", "label": "Quay2 · quay2_master (164.9 Hz Cloned)"}
    if any(k in low for k in ("wakil_master", "wakil")):
        return {"type": "set_voice", "voice": "wakil_master", "kokoro_voice": "wakil_master", "label": "WAKIL · wakil_master (104.8 Hz Cloned)"}
    if any(k in low for k in ("quay_master", "quay")):
        return {"type": "set_voice", "voice": "quay_master", "kokoro_voice": "quay_master", "label": "QUAY · quay_master (178.5 Hz Cloned)"}
    if "aria" in low:
        return {"type": "set_voice", "voice": "aria", "kokoro_voice": "aria", "label": "Aria · Studio Female"}

    # Generic "change your voice / different voice / switch voice" -> cycle to NEXT distinct voice!
    cycle = [
        ("george", "bm_george", "George (British Documentary)"),
        ("heart", "af_heart", "Heart (Warm American Female)"),
        ("michael", "am_michael", "Michael (Deep American Male)"),
        ("calm", "bm_george", "Calm (Soothing Reset)"),
    ]
    idx = 0
    for i, (ui_v, _kv, _lbl) in enumerate(cycle):
        if ui_v.lower() == cur_low:
            idx = (i + 1) % len(cycle)
            break
    ui_v, kv, lbl = cycle[idx]
    return {"type": "set_voice", "voice": ui_v, "kokoro_voice": kv, "label": lbl}


def _is_fwsp_question(utterance: str) -> bool:
    low = str(utterance or "").strip().lower()
    return bool(
        re.search(r"\b(fwsp|fast\s+weight\s+superposition)\b", low)
        and re.search(r"\b(what|stand|mean|explain|how|work|define|is|are|tell)\b", low)
    )



def _is_higher_self_request(utterance: str) -> bool:
    low = str(utterance or "").strip().lower()
    if re.search(
        r"\b(?:go\s+to|talk\s+to|speak\s+(?:to|with)|ask|consult|escalate\s+to|connect\s+(?:me\s+)?to|switch\s+to|bring\s+(?:up|out)|pull\s+up|wake(?:\s+up)?|summon|invoke|call)\s+"
        r"(?:your\s+|my\s+|the\s+|helm'?s?\s+)?higher\s*[- ]?self\b"
        r"|\bhigher\s*[- ]?self\s*[:,-]"
        r"|^higher\s*[- ]?self\b",
        low,
    ):
        return True
    return False


def _is_self_ui_morph_request(utterance: str, history: Optional[List[Dict[str, str]]] = None) -> bool:
    low = str(utterance or "").strip().lower()
    if re.match(r"^(?:do\s+you\s+know|tell\s+me\s+about|what\s+can\s+you|explain\s+how|how\s+do\s+you|what\s+are\s+your)\b", low):
        return False
    if re.search(
        r"\b(change|redesign|customize|update|modify|make|set|switch|turn|style|restyle|theme|adjust|tweak|shrink|enlarge|widen|hide|show|blur|fade|glass|remove|clear|delete|erase|eliminate|drop|kill|reset|restore|revert|undo)\s+"
        r"(?:your\s+|the\s+|this\s+|these\s+|those\s+|my\s+|that\s+|all\s+|every\s+)?(?:own\s+)?(?:bottom\s+|top\s+|chat\s+|command\s+|prompt\s+|search\s+|input\s+|outer\s+|thin\s+|cyan\s+|blue\s+|label\s+|pill\s+|pills\s+|shelf\s+|bubble\s+|organ\s+|nav\s+|navigation\s+|header\s+)?"
        r"(?:ui|ux|ui/ux|interface|theme|background|color\s+scheme|colors|palette|appearance|look|layout|font|fonts|font\s+size|text\s+color|text\s+size|"
        r"text\s*box|input\s*box|input\s*bar|chat\s*box|command\s*box|command\s*bar|command\s*drawer|prompt\s*box|search\s*bar|message\s*box|typing\s*box|input|dock|drawer|box|bar|"
        r"button|buttons|go\s+button|label|labels|pill|pills|pill\s+borders?|pill\s+boarders?|label\s+pill\s+borders?|label\s+pill\s+boarders?|chip|chips|badge|badges|tag|tags|shelf|bubble|border|borders|boarder|boarders|outline|outlines|line|lines|edge|edges|frame|framing|shadow|shadows|card|cards|transcript|header|orb\s+(?:color|glow|aura|size|theme)|screen\s+theme|ticker)\b",
        low,
    ):
        return True
    if re.search(
        r"\b(?:text\s*box|input\s*box|input\s*bar|chat\s*box|command\s*bar|command\s*drawer|dock|drawer|box\s+i\s+write|where\s+i\s+type|background|interface|ui|ux|theme|buttons?|labels?|pills?|chips?|badges?|shelf|bubble|borders?|boarders?|outlines?|lines?|edges?|frames?|shadows?|cards?)\b"
        r"[\s\S]{0,65}\b(?:transparent|transparency|translucent|see-?through|clear|invisible|non-?apparent|gone|disappear|blend|opaque|opacity|glass|glassmorphism|frosted|blur|glow|neon|dark|light|minimal|bigger|smaller|wider|rounder|rounded|color|colour|gradient|borderless|frameless|none|removed?)\b",
        low,
    ):
        return True
    if re.search(
        r"\b(?:no\s+(?:line|lines|border|borders|boarder|boarders|outline|edge|edges|frame|box|shadow)\s*(?:at\s+all)?|"
        r"(?:borderless|frameless|invisible)\s+(?:text\s*box|input|box|bar|drawer|dock))\b",
        low,
    ):
        return True
    if re.search(
        r"\b(add|put|place|dock|pin|mount|remove|hide|delete)\s+(?:a\s+|an\s+|the\s+)?[a-z0-9 _-]{0,35}\bwidget\b"
        r"|\b(change|update|modify|code|redesign)\s+(?:your\s+)?own\s+(?:ui|ux|interface|screen|page)\b"
        r"|\b(reset|restore|revert)\s+(?:your\s+|the\s+)?(?:ui|ux|interface|theme|screen|text\s*box|input\s*bar)\s+(?:back\s+)?to\s+default\b"
        r"|\bundo\s+(?:that\s+|the\s+|last\s+)?(?:ui|ux|theme|interface|text\s*box|style)\s*(?:change|morph|update)?\b",
        low,
    ):
        return True
    # Conversational follow-up during an active UI morph session (e.g. "no line at all", "still not done why did you lie", "make it completely invisible")
    if history:
        recent_ui = " ".join(str(m.get("content") or "") for m in history[-6:] if isinstance(m, dict)).lower()
        had_ui_ctx = bool(re.search(
            r"\b(transparent|border|boarder|outline|frame|edge|shadow|text\s*box|input\s*(?:box|bar|field)|command\s*drawer|ui/ux|interface|theme|crystal\s+clear|custom\s+ui|fwsp\s+neural\s+weights|widget)\b",
            recent_ui,
        ))
        if had_ui_ctx and re.search(
            r"\b(no\s+line|no\s+border|no\s+boarder|still\s+not\s+done|still\s+there|didn'?t\s+(?:work|change|happen|do\s+it)|why\s+did\s+you\s+lie|you\s+didn'?t\s+do|not\s+(?:done|transparent|clear|gone)|make\s+(?:it|those|them)\s+(?:clear|transparent|invisible|darker|lighter|bigger|smaller|gone|disappear)|remove\s+(?:it|them|that|those)|try\s+again|actually\s+do\s+it)\b",
            low,
        ):
            return True
    return False


def _is_live_app_build_or_show_request(utterance: str, history: Optional[List[Dict[str, str]]] = None) -> bool:
    low = str(utterance or "").strip().lower()
    if re.search(
        r"\b(show\s+(?:me\s+)?what\s+(?:the\s+|that\s+|this\s+|your\s+)?(?:code|program|engine|app|script)\s+(?:produces|does|looks\s+like|makes)|"
        r"run\s+(?:the\s+|that\s+|this\s+)?(?:code|program|engine|simulation)|"
        r"render\s+(?:it|that|this|the\s+code|a\s+)|"
        r"visualize\s+(?:it|that|this|a\s+)|"
        r"show\s+(?:it|me\s+it)\s+(?:working|running|live|visually)|"
        r"(?:build|create|make|code|generate|design|write|rebuild|remake)\s+(?:me\s+)?(?:a|an|the)?\s*[a-z0-9 _-]{0,60}\b(?:physics\s+engine|simulation|visualizer|game|app|application|exercise|workout|fitness|trainer|calculator|clock|timer|pomodoro|countdown|stopwatch|tracker|planner|studio|editor|piano|synth|synthesizer|sequencer|daw|beat\s*maker|drum\s*machine|composer|music|audio|drawing|canvas|3d|animation|dashboard|chart|graph|particle|solar\s+system|pendulum|gravity|snake|pong|tetris|breakout|widget|tool|demo|player))\b",
        low,
    ):
        return True
    if history:
        recent_ctx = " ".join(str(m.get("content") or "") for m in history[-6:] if isinstance(m, dict)).lower()
        had_app_ctx = bool(re.search(r"\b(app|workout|exercise|fitness|music|composer|synth|daw|studio|game|timer|build|rebuild|click\s+to\s+open)\b", recent_ctx))
        if had_app_ctx and re.search(
            r"\b(build\s+(?:it|me\s+one|something|a\s+better|a\s+new)|rebuild\s+(?:it|that|this)|remake\s+(?:it|that|this)|"
            r"now\s+build\s+it|make\s+(?:it|something)\s+(?:better|spectacular|amazing|modern|working)|"
            r"show\s+(?:me\s+)?(?:what\s+it|the\s+output|it\s+live|it\s+working)|demonstrate\s+it|visually\s+show)\b",
            low,
        ):
            return True
    return False


def _build_instant_fallback_physics_app(topic: str) -> Dict[str, str]:
    """Guaranteed working interactive visual simulation if the GPU is still waking up when asked to show physics/visuals."""
    safe_title = re.sub(r"[^a-zA-Z0-9 _-]", "", topic or "Interactive Physics Engine")[:48] or "Interactive Physics Engine"
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{safe_title} · HELM Live Stage</title>
<style>
  html,body{{margin:0;height:100%;background:#060a14;color:#e2e8f0;font-family:system-ui,-apple-system,sans-serif;overflow:hidden}}
  #bar{{position:fixed;top:12px;left:12px;right:12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;z-index:5;background:rgba(10,16,30,.82);border:1px solid rgba(125,211,252,.25);border-radius:14px;padding:8px 12px;backdrop-filter:blur(10px)}}
  button{{background:#0ea5e9;color:#04111d;border:none;border-radius:9px;padding:7px 12px;font-weight:700;cursor:pointer}}
  button.alt{{background:#1e293b;color:#e2e8f0;border:1px solid #334155}}
  label{{font-size:12px;color:#94a3b8;display:flex;align-items:center;gap:6px}}
  #hud{{margin-left:auto;font-size:12px;color:#7dd3fc;font-variant-numeric:tabular-nums}}
  canvas{{display:block;width:100%;height:100%}}
</style>
</head>
<body>
<div id="bar">
  <strong style="color:#f8fafc;font-size:13px">{safe_title}</strong>
  <button id="btnAdd">+ Drop Ball</button>
  <button id="btnBurst" class="alt">Burst 8</button>
  <button id="btnZeroG" class="alt">Zero-G</button>
  <button id="btnReset" class="alt">Reset</button>
  <label>Gravity <input id="grav" type="range" min="0" max="1600" value="680" /></label>
  <span id="hud">Bodies: 0 · KE: 0</span>
</div>
<canvas id="c"></canvas>
<script>
const c = document.getElementById("c"), ctx = c.getContext("2d"), hud = document.getElementById("hud"), gravEl = document.getElementById("grav");
let W = 0, H = 0, bodies = [], zeroG = false;
const colors = ["#38bdf8","#fbbf24","#f472b6","#34d399","#a78bfa","#fb7185"];
function resize() {{ W = c.width = window.innerWidth; H = c.height = window.innerHeight; }}
window.addEventListener("resize", resize); resize();
function spawn(x, y) {{
  const r = 14 + Math.random() * 20;
  bodies.push({{
    x: x ?? (W * 0.2 + Math.random() * W * 0.6),
    y: y ?? (110 + Math.random() * 140),
    vx: (Math.random() - 0.5) * 380,
    vy: (Math.random() - 0.5) * 140,
    r, m: r * r * 0.05,
    color: colors[bodies.length % colors.length]
  }});
  if (bodies.length > 48) bodies.shift();
}}
for (let i = 0; i < 9; i++) spawn();
c.addEventListener("pointerdown", (e) => spawn(e.clientX, e.clientY));
document.getElementById("btnAdd").onclick = () => spawn();
document.getElementById("btnBurst").onclick = () => {{ for (let i = 0; i < 8; i++) spawn(); }};
document.getElementById("btnZeroG").onclick = (e) => {{ zeroG = !zeroG; e.target.textContent = zeroG ? "Gravity ON" : "Zero-G"; }};
document.getElementById("btnReset").onclick = () => {{ bodies = []; for (let i = 0; i < 9; i++) spawn(); }};
let last = performance.now();
function step(now) {{
  const dt = Math.min(0.033, (now - last) / 1000); last = now;
  const g = zeroG ? 0 : Number(gravEl.value);
  ctx.fillStyle = "rgba(6,10,20,0.34)"; ctx.fillRect(0, 0, W, H);
  for (const b of bodies) {{
    b.vy += g * dt; b.x += b.vx * dt; b.y += b.vy * dt;
    if (b.x - b.r < 0) {{ b.x = b.r; b.vx = Math.abs(b.vx) * 0.88; }}
    if (b.x + b.r > W) {{ b.x = W - b.r; b.vx = -Math.abs(b.vx) * 0.88; }}
    if (b.y - b.r < 64) {{ b.y = 64 + b.r; b.vy = Math.abs(b.vy) * 0.88; }}
    if (b.y + b.r > H) {{ b.y = H - b.r; b.vy = -Math.abs(b.vy) * 0.84; b.vx *= 0.992; }}
  }}
  for (let i = 0; i < bodies.length; i++) {{
    for (let j = i + 1; j < bodies.length; j++) {{
      const a = bodies[i], b = bodies[j];
      const dx = b.x - a.x, dy = b.y - a.y, dist = Math.hypot(dx, dy), minD = a.r + b.r;
      if (dist > 0.001 && dist < minD) {{
        const nx = dx / dist, ny = dy / dist, overlap = (minD - dist) * 0.5;
        a.x -= nx * overlap; a.y -= ny * overlap; b.x += nx * overlap; b.y += ny * overlap;
        const rvx = b.vx - a.vx, rvy = b.vy - a.vy, velAlong = rvx * nx + rvy * ny;
        if (velAlong < 0) {{
          const imp = -(1.86 * velAlong) / (1 / a.m + 1 / b.m);
          a.vx -= (imp / a.m) * nx; a.vy -= (imp / a.m) * ny;
          b.vx += (imp / b.m) * nx; b.vy += (imp / b.m) * ny;
        }}
      }}
    }}
  }}
  let ke = 0;
  for (const b of bodies) {{
    ke += 0.5 * b.m * (b.vx * b.vx + b.vy * b.vy) * 0.0001;
    const grd = ctx.createRadialGradient(b.x - b.r * 0.35, b.y - b.r * 0.35, b.r * 0.1, b.x, b.y, b.r);
    grd.addColorStop(0, "#ffffff"); grd.addColorStop(0.35, b.color); grd.addColorStop(1, "#0f172a");
    ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, Math.PI * 2); ctx.fillStyle = grd; ctx.fill();
  }}
  hud.textContent = "Bodies: " + bodies.length + " · Kinetic Energy: " + ke.toFixed(1) + " · Tap canvas to spawn";
  requestAnimationFrame(step);
}}
requestAnimationFrame(step);
</script>
</body>
</html>"""
    return {"type": "render_live_app", "title": safe_title, "html": html_doc, "source": "helm_instant_stage"}


def _float32_samples_to_wav_bytes(samples: Any, sample_rate: int = 24000) -> bytes:
    """Encode float32 [-1, 1] mono audio samples into standard 16-bit PCM RIFF WAVE bytes."""
    try:
        import numpy as np
        arr = np.asarray(samples, dtype=np.float32).reshape(-1)
        arr = np.clip(arr, -1.0, 1.0)
        pcm = (arr * 32767.0).astype("<i2").tobytes()
    except Exception:
        out = bytearray()
        for x in samples:
            v = max(-1.0, min(1.0, float(x)))
            out.extend(struct.pack("<h", int(v * 32767.0)))
        pcm = bytes(out)
    n_bytes = len(pcm)
    hdr = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + n_bytes, b"WAVE", b"fmt ", 16, 1, 1,
        int(sample_rate), int(sample_rate) * 2, 2, 16, b"data", n_bytes,
    )
    return hdr + pcm


class PublicVisitorGuard:
    """Per-IP sliding-window rate limiter + prompt-length cap + Meta-Valve hijack screen."""

    def __init__(self, *, max_per_hour: Optional[int] = None, max_chars: Optional[int] = None) -> None:
        self.max_per_hour = int(max_per_hour or os.environ.get("HELM_OPT1_MAX_TURNS_PER_IP_HOUR", "48"))
        self.max_global_per_hour = int(os.environ.get("HELM_OPT1_MAX_GLOBAL_TURNS_HOUR", "600"))
        self.max_tracked_ips = 4096
        self.max_chars = int(max_chars or os.environ.get("HELM_OPT1_MAX_CHARS", "60000"))
        self._lock = threading.Lock()
        self._buckets: Dict[str, Deque[float]] = {}
        self._global_bucket: Deque[float] = deque()

    def check_and_record(self, client_ip: str, text: str) -> Tuple[bool, int, str, Dict[str, Any]]:
        ip = str(client_ip or "unknown").strip()[:64]
        raw = str(text or "").strip()
        if not raw:
            return False, 400, "Message cannot be empty.", {}
        if len(raw) > self.max_chars:
            return False, 413, f"Message too long ({len(raw)} chars; max {self.max_chars}).", {}

        hscan = _scan_hijack(raw)
        if hscan.get("is_hijack"):
            return False, 403, "Blocked by HELM Meta-Valve prompt-injection guard.", {"hijack_triggers": hscan.get("hijack_triggers", [])}

        now = time.time()
        cutoff = now - 3600.0
        with self._lock:
            while self._global_bucket and self._global_bucket[0] < cutoff:
                self._global_bucket.popleft()
            if len(self._global_bucket) >= self.max_global_per_hour:
                retry_sec = max(1, int(self._global_bucket[0] + 3600.0 - now))
                return False, 429, f"Global sandbox capacity reached. Please retry in {retry_sec}s.", {"retry_after_seconds": retry_sec}
            if len(self._buckets) >= self.max_tracked_ips:
                stale_ips = [k for k, dq in self._buckets.items() if not dq or dq[-1] < cutoff]
                for k in stale_ips:
                    del self._buckets[k]
                while len(self._buckets) >= self.max_tracked_ips:
                    oldest_ip = min(self._buckets.keys(), key=lambda k: self._buckets[k][-1] if self._buckets[k] else 0.0)
                    del self._buckets[oldest_ip]
            q = self._buckets.setdefault(ip, deque())
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.max_per_hour:
                retry_sec = max(1, int(q[0] + 3600.0 - now))
                return False, 429, f"Rate limit reached ({self.max_per_hour}/hr). Please retry in {retry_sec}s.", {"retry_after_seconds": retry_sec}
            q.append(now)
            self._global_bucket.append(now)
            remaining = max(0, self.max_per_hour - len(q))
        return True, 200, "OK", {"remaining_turns_this_hour": remaining}


class MonthlyGpuSpendGuard:
    """Hard monthly USD spend ceiling for Auto-Wake / Serverless GPU -- NEVER exceeds cap!"""

    def __init__(self, state_path: Path, *, monthly_cap_usd: Optional[float] = None) -> None:
        self.state_path = Path(state_path)
        self.monthly_cap_usd = float(monthly_cap_usd if monthly_cap_usd is not None else os.environ.get("HELM_OPT1_MONTHLY_CAP_USD", "25.00"))
        self._lock = threading.Lock()

    def _load(self) -> Dict[str, Any]:
        month = _utc_month()
        if self.state_path.is_file():
            try:
                d = json.loads(self.state_path.read_text(encoding="utf-8"))
                if isinstance(d, dict) and d.get("month_utc") == month:
                    return d
            except Exception as exc:
                _ = exc
        return {
            "schema": "helm.opt1.monthly_gpu_spend_guard/1",
            "month_utc": month,
            "monthly_cap_usd": round(self.monthly_cap_usd, 6),
            "spent_usd": 0.0,
            "gpu_active_seconds": 0.0,
            "wake_events": 0,
            "updated_at_utc": _utc_now(),
        }

    def _save(self, d: Dict[str, Any]) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        d["updated_at_utc"] = _utc_now()
        self.state_path.write_text(json.dumps(d, indent=2) + "\n", encoding="utf-8")

    def status(self) -> Dict[str, Any]:
        with self._lock:
            d = self._load()
            cap = float(self.monthly_cap_usd)
            spent = float(d.get("spent_usd", 0.0))
            rem = max(0.0, round(cap - spent, 6))
            return {
                "month_utc": d["month_utc"],
                "monthly_cap_usd": round(cap, 6),
                "spent_usd": round(spent, 6),
                "remaining_usd": rem,
                "gpu_active_seconds": round(float(d.get("gpu_active_seconds", 0.0)), 2),
                "wake_events": int(d.get("wake_events", 0)),
                "cap_reached": (spent >= cap),
            }

    def can_spend(self, estimated_next_usd: float = 0.05) -> Tuple[bool, Dict[str, Any]]:
        st = self.status()
        allowed = (st["spent_usd"] + max(0.0, float(estimated_next_usd))) <= st["monthly_cap_usd"]
        return allowed, st

    def reserve_budget(
        self,
        *,
        reserve_seconds: float,
        hourly_usd: float,
        wake_increment: int = 0,
    ) -> Tuple[bool, Dict[str, Any]]:
        """Atomically check remaining monthly cap and reserve conservative cost BEFORE any GPU dispatch."""
        sec = max(0.0, float(reserve_seconds))
        rate = max(0.0, float(hourly_usd))
        est_cost = (sec / 3600.0) * rate
        with self._lock:
            d = self._load()
            spent = float(d.get("spent_usd", 0.0))
            cap = float(d.get("monthly_cap_usd", self.monthly_cap_usd))
            if (spent + est_cost) > cap:
                return False, {
                    "reserved": False,
                    "reserved_usd": 0.0,
                    "reserved_seconds": 0.0,
                    "spent_usd": round(spent, 6),
                    "monthly_cap_usd": round(cap, 6),
                }
            d["monthly_cap_usd"] = round(cap, 6)
            d["spent_usd"] = round(spent + est_cost, 6)
            d["gpu_active_seconds"] = round(float(d.get("gpu_active_seconds", 0.0)) + sec, 2)
            d["wake_events"] = int(d.get("wake_events", 0)) + int(wake_increment)
            self._save(d)
            return True, {
                "reserved": True,
                "reserved_usd": round(est_cost, 6),
                "reserved_seconds": round(sec, 2),
                "hourly_usd": rate,
                "spent_usd": d["spent_usd"],
                "monthly_cap_usd": d["monthly_cap_usd"],
            }

    def reconcile_usage(
        self,
        *,
        reservation: Dict[str, Any],
        actual_seconds: Optional[float],
        hourly_usd: float,
    ) -> Dict[str, Any]:
        """Reconcile a prior reservation with trusted actual usage (retains full reservation on ambiguous failure)."""
        if not isinstance(reservation, dict) or not reservation.get("reserved"):
            return self.status()
        if actual_seconds is None:
            return self.status()
        act_sec = max(0.0, float(actual_seconds))
        res_sec = max(0.0, float(reservation.get("reserved_seconds", 0.0)))
        res_usd = max(0.0, float(reservation.get("reserved_usd", 0.0)))
        act_usd = (act_sec / 3600.0) * max(0.0, float(hourly_usd))
        delta_usd = act_usd - res_usd
        delta_sec = act_sec - res_sec
        with self._lock:
            d = self._load()
            d["spent_usd"] = round(max(0.0, float(d.get("spent_usd", 0.0)) + delta_usd), 6)
            d["gpu_active_seconds"] = round(max(0.0, float(d.get("gpu_active_seconds", 0.0)) + delta_sec), 2)
            self._save(d)
        return self.status()

    def record_usage(self, *, elapsed_seconds: float, hourly_usd: float, wake_increment: int = 0) -> Dict[str, Any]:
        cost = max(0.0, (float(elapsed_seconds) / 3600.0) * float(hourly_usd))
        with self._lock:
            d = self._load()
            d["monthly_cap_usd"] = round(self.monthly_cap_usd, 6)
            d["spent_usd"] = round(float(d.get("spent_usd", 0.0)) + cost, 6)
            d["gpu_active_seconds"] = round(float(d.get("gpu_active_seconds", 0.0)) + max(0.0, float(elapsed_seconds)), 2)
            d["wake_events"] = int(d.get("wake_events", 0)) + int(wake_increment)
            self._save(d)
        return self.status()


class Kokoro24x7CpuVoice:
    """24/7 Always-On CPU Live Custom-Sentence Speech Engine (Kokoro-82M INT8 ONNX + 54 Voices, 0 GPU!)."""

    def __init__(self, repo_root: Path, *, max_cache_items: int = 128) -> None:
        self.repo_root = Path(repo_root)
        self.max_cache_items = int(max_cache_items)
        self._lock = threading.Lock()
        self._kokoro: Any = None
        self._boot_ms: float = 0.0
        self._boot_source: str = ""
        self._boot_error: str = ""
        self._tmp_dir: Optional[Path] = None
        self._lru: "OrderedDict[str, Tuple[bytes, float, str]]" = OrderedDict()

    def resolve_voice(self, requested_voice: str) -> Tuple[str, float]:
        key = str(requested_voice or "george").strip().lower()
        if key in VOICE_ALIAS_MAP:
            return VOICE_ALIAS_MAP[key]
        if re.match(r"^[ab][fm]_[a-z0-9_]{2,24}$", key):
            return key, 1.0
        return "bm_george", 1.0

    def _ensure_loaded(self) -> bool:
        if self._kokoro is not None:
            return True
        with self._lock:
            if self._kokoro is not None:
                return True
            t0 = time.perf_counter()
            try:
                from kokoro_onnx import Kokoro  # type: ignore
            except Exception as exc:
                self._boot_error = f"kokoro_onnx_unavailable:{type(exc).__name__}:{exc}"
                return False

            _KOKORO_ONNX_SHA256 = (
                os.environ.get("HELM_KOKORO_ONNX_SHA256", "").strip().lower()
                or "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb"
            )
            _KOKORO_VOICES_SHA256 = (
                os.environ.get("HELM_KOKORO_VOICES_SHA256", "").strip().lower()
                or "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"
            )

            def _verify_asset_sha256(fpath: Path, expected_hex: str, max_bytes: int) -> bool:
                if not re.fullmatch(r"[0-9a-f]{64}", expected_hex):
                    return False
                st_sz = fpath.stat().st_size
                if st_sz <= 0 or st_sz > max_bytes:
                    return False
                h = hashlib.sha256()
                with fpath.open("rb") as fh:
                    while True:
                        blk = fh.read(1048576)
                        if not blk:
                            break
                        h.update(blk)
                return h.hexdigest() == expected_hex

            onnx_env = os.environ.get("HELM_KOKORO_ONNX_PATH", "").strip()
            voices_env = os.environ.get("HELM_KOKORO_VOICES_PATH", "").strip()
            onnx_p = Path(onnx_env) if onnx_env else (self.repo_root / "models" / "kokoro" / "kokoro-v1.0.int8.onnx")
            voices_p = Path(voices_env) if voices_env else (self.repo_root / "models" / "kokoro" / "voices-v1.0.bin")

            if onnx_p.is_file() and voices_p.is_file():
                if not _verify_asset_sha256(onnx_p, _KOKORO_ONNX_SHA256, 110_000_000):
                    self._boot_error = "kokoro_onnx_sha256_mismatch"
                    return False
                if not _verify_asset_sha256(voices_p, _KOKORO_VOICES_SHA256, 40_000_000):
                    self._boot_error = "kokoro_voices_sha256_mismatch"
                    return False
                self._kokoro = Kokoro(str(onnx_p), str(voices_p))
                self._boot_source = "local_baked_onnx_sha256_verified"
                self._boot_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                return True

            fwsp_man = self.repo_root / "docs" / "working" / "run162_kokoro_cinema_voice_20261205" / "out" / "vault" / "helm_higher_self_kokoro82m_voice_r162_manifest.json"
            if not fwsp_man.is_file():
                self._boot_error = f"kokoro_model_and_fwsp_vault_missing:{fwsp_man}"
                return False
            try:
                import helm_fwsp_neural_os as FNOS
                bank = FNOS.FWSPNeuralAssetBank.load_cartridge(fwsp_man)
                onnx_b, _ = bank.recall_asset_fwsp("voice_engine_kokoro82m_int8_onnx", run_valve_audit=False, use_torch_cuda=False)
                voices_b, _ = bank.recall_asset_fwsp("voice_pack_kokoro82m_54voices_bin", run_valve_audit=False, use_torch_cuda=False)
                td = Path(tempfile.mkdtemp(prefix="helm_kokoro_cpu_"))
                self._tmp_dir = td
                p_o = td / "kokoro-v1.0.int8.onnx"
                p_v = td / "voices-v1.0.bin"
                p_o.write_bytes(onnx_b)
                p_v.write_bytes(voices_b)
                self._kokoro = Kokoro(str(p_o), str(p_v))
                self._boot_source = "fwsp_neural_weights_r162"
                self._boot_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                return True
            except Exception as exc:
                self._boot_error = f"kokoro_fwsp_boot_failed:{type(exc).__name__}:{exc}"
                return False

    def status(self) -> Dict[str, Any]:
        return {
            "loaded": self._kokoro is not None,
            "boot_ms": self._boot_ms,
            "boot_source": self._boot_source,
            "boot_error": self._boot_error,
            "cached_utterances": len(self._lru),
            "requires_gpu": False,
        }

    def synthesize(self, text: str, *, voice: str = "george", speed: Optional[float] = None) -> Dict[str, Any]:
        clean = _clean_text_for_speech(text, max_chars=440)
        if not clean:
            return {"ok": False, "error": "Empty speech text."}
        vid, default_spd = self.resolve_voice(voice)
        spd = max(0.7, min(1.35, float(speed) if speed is not None else default_spd))
        ckey = hashlib.sha256(f"{vid}|{spd:.2f}|{clean}".encode("utf-8")).hexdigest()

        with self._lock:
            if ckey in self._lru:
                wav_b, dur_s, used_v = self._lru[ckey]
                self._lru.move_to_end(ckey)
                return {
                    "ok": True, "voice": used_v, "voice_backend": "kokoro_82m_cpu_24x7",
                    "cached": True, "synth_ms": 0.1, "duration_seconds": dur_s,
                    "wav_bytes": wav_b, "audio_mime": "audio/wav",
                }

        if not self._ensure_loaded():
            return {"ok": False, "error": self._boot_error or "Kokoro CPU engine unavailable."}

        t0 = time.perf_counter()
        try:
            lang_code = "en-gb" if vid.startswith(("bm_", "bf_")) else "en-us"
            samples, sr = self._kokoro.create(clean, voice=vid, speed=spd, lang=lang_code)
            wav_b = _float32_samples_to_wav_bytes(samples, int(sr))
            dur_s = round(len(samples) / float(sr), 3)
            synth_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        except Exception as exc:
            return {"ok": False, "error": f"kokoro_synth_error:{type(exc).__name__}:{exc}"}

        with self._lock:
            self._lru[ckey] = (wav_b, dur_s, vid)
            while len(self._lru) > self.max_cache_items:
                self._lru.popitem(last=False)

        return {
            "ok": True, "voice": vid, "voice_backend": "kokoro_82m_cpu_24x7",
            "cached": False, "synth_ms": synth_ms, "duration_seconds": dur_s,
            "wav_bytes": wav_b, "audio_mime": "audio/wav",
        }


class Option1AlwaysOnOrchestrator:
    """Unified Option 1 Always-On 24/7 Live AI-OS Orchestrator."""

    def __init__(self, repo_root: Path, *, spend_state_path: Optional[Path] = None) -> None:
        self.repo_root = Path(repo_root)
        self.guard = PublicVisitorGuard()
        default_sp = (
            (Path(tempfile.gettempdir()) / "helm_opt1_monthly_gpu_spend.json")
            if os.environ.get("HELM_PUBLIC_MODE") == "1"
            else (self.repo_root / "docs" / "working" / "helm_opt1_monthly_gpu_spend.json")
        )
        self.spend_guard = MonthlyGpuSpendGuard(spend_state_path or default_sp)
        self.kokoro = Kokoro24x7CpuVoice(self.repo_root)
        self._fwsp_inv: Optional[Dict[str, Any]] = None
        self._fwsp_inv_rcpt: Dict[str, Any] = {}
        self._health_lock = threading.Lock()
        self._health_url = ""
        self._health_expires = 0.0
        self._last_health: Dict[str, Any] = {}
        self._chat_lock = threading.Lock()
        self._last_chat_ok: Optional[bool] = None
        self._last_chat_ts = 0.0
        self._last_prewarm_ts: float = 0.0
        self._prewarm_lock = threading.Lock()
        self._prewarm_wake_ts: Deque[float] = deque()
        self._max_prewarm_wakes_per_hour: int = int(os.environ.get("HELM_OPT1_MAX_WAKES_PER_HOUR", "6"))

    def _get_fwsp_self_inventory(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        if self._fwsp_inv is not None:
            return self._fwsp_inv, self._fwsp_inv_rcpt
        if SELF_INV is not None:
            man = self.repo_root / "docs" / "working" / "helm_fwsp_self_inventory" / "helm_self_inventory_fwsp_manifest.json"
            inv, rcpt = SELF_INV.recall_self_inventory_from_fwsp(man)
            self._fwsp_inv = inv
            self._fwsp_inv_rcpt = rcpt
            return inv, rcpt
        return {}, {"fwsp_recalled_from_weights": False}

    def _gateway_config(self) -> Tuple[str, str, str]:
        gw_url = os.environ.get("HELM_OPT1_GPU_GATEWAY_URL", "").strip().rstrip("/")
        gw_tok = os.environ.get("HELM_OPT1_GPU_GATEWAY_TOKEN", "").strip()
        if gw_url:
            return "aws_autowake_gpu_gateway", gw_url, gw_tok
        rp_url = os.environ.get("HELM_RUNPOD_ENDPOINT_URL", "").strip().rstrip("/")
        rp_key = os.environ.get("HELM_RUNPOD_API_KEY", "").strip()
        if rp_url:
            return "runpod_serverless_gpu", rp_url, rp_key
        return "offline_cpu_only", "", ""

    def _approved_gateway_hosts(self) -> Tuple[str, ...]:
        hosts = []
        for env_key in ("HELM_OPT1_GPU_GATEWAY_URL", "HELM_RUNPOD_ENDPOINT_URL"):
            raw = (os.environ.get(env_key) or "").strip()
            if raw:
                h = (urllib.parse.urlsplit(raw).hostname or "").strip().lower()
                if h and h not in hosts:
                    hosts.append(h)
        return tuple(hosts)

    def _post_json(
        self,
        url: str,
        token: str,
        payload: Dict[str, Any],
        timeout: float = 35.0,
        *,
        max_bytes: int = 262_144,
        max_err_bytes: int = 4_096,
        public_gpu_authorized: bool = False,
        public_health_probe: bool = False,
        owner_authorized: bool = False,
        request_id: str = "",
    ) -> Dict[str, Any]:
        import helm_safe_http as _SHTTP

        parsed = urllib.parse.urlsplit(str(url or "").strip())
        scheme = (parsed.scheme or "").lower()
        host = (parsed.hostname or "").lower()
        if not host:
            return {"ok": False, "error": "Invalid GPU gateway URL."}

        approved_hosts = self._approved_gateway_hosts()
        if not approved_hosts or host not in approved_hosts:
            return {"ok": False, "error": "GPU gateway host not in approved allowlist."}

        is_loopback = host in ("127.0.0.1", "localhost", "::1")
        allow_local_http = (
            os.environ.get("HELM_PUBLIC_MODE") != "1"
            and os.environ.get("HELM_ALLOW_LOOPBACK_HTTP") == "1"
            and is_loopback
        )
        allowed_schemes: Tuple[str, ...] = ("https", "http") if allow_local_http else ("https",)
        if scheme not in allowed_schemes:
            return {"ok": False, "error": "GPU gateway requires HTTPS."}

        # Centralized GPU gateway dispatch authorization boundary (deny-by-default in public mode):
        ep_path = (parsed.path or "").rstrip("/")
        if os.environ.get("HELM_PUBLIC_MODE") == "1" and not owner_authorized:
            is_allowed_public_talk = (
                bool(public_gpu_authorized)
                and os.environ.get("HELM_PUBLIC_GPU_TALK_ENABLED") == "1"
                and ep_path in ("/talk", "/speak", "/cancel")
            )
            is_allowed_public_health = bool(public_health_probe) and ep_path == "/status"
            if not (is_allowed_public_talk or is_allowed_public_health):
                return {"ok": False, "http_status": 403, "error": "GPU gateway action denied in public mode."}

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            **({"Authorization": f"Bearer {token}"} if token else {}),
            **({"X-HELM-Request-Id": str(request_id)[:64]} if request_id else {}),
        }
        try:
            body_bytes = json.dumps(payload).encode("utf-8")
            status, _hdrs, raw = _SHTTP.safe_http_request_detail(
                url,
                method="POST",
                headers=headers,
                body=body_bytes,
                allowed_hosts=approved_hosts,
                allowed_schemes=allowed_schemes,
                timeout=float(timeout),
                max_bytes=max(1, int(max_bytes)),
                max_err_bytes=max(1, int(max_err_bytes)),
                max_attempts=1,
                disallow_redirects=True,
                allowed_content_types=("application/json",),
            )
            if status >= 400:
                return {"ok": False, "http_status": int(status), "error": f"GPU gateway returned HTTP {int(status)}."}
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                return {"ok": False, "error": "Unexpected non-object GPU gateway response."}
            return data
        except TimeoutError:
            return {"ok": False, "http_status": 504, "error": "GPU gateway timed out."}
        except _SHTTP.SafeHttpSizeError:
            return {"ok": False, "error": "GPU gateway response exceeded size safety ceiling."}
        except _SHTTP.SafeHttpRedirectError:
            return {"ok": False, "error": "GPU gateway redirects are disallowed."}
        except _SHTTP.SafeHttpContentTypeError:
            return {"ok": False, "error": "Unexpected GPU gateway Content-Type."}
        except Exception:
            return {"ok": False, "error": "GPU gateway request failed."}

    def status(self) -> Dict[str, Any]:
        mode, gw_url, _ = self._gateway_config()
        return {
            "ok": True,
            "architecture": "Option 1: Pay-Per-Second Auto-Wake Scale-to-Zero GPU + 24/7 CPU Kokoro-82M Live Voice + Live Web Search + Live Stage Builder",
            "gpu_gateway_mode": mode,
            "gpu_gateway_configured": bool(gw_url),
            "live_web_search_ready": LWS is not None,
            "kokoro_cpu_24x7": self.kokoro.status(),
            "monthly_spend_guard": self.spend_guard.status(),
            "visitor_limits": {
                "max_turns_per_ip_hour": self.guard.max_per_hour,
                "max_prompt_chars": self.guard.max_chars,
            },
        }

    def _worker_health(self, url: str, token: str, *, refresh: bool = False) -> Dict[str, Any]:
        """Read the worker's health without waking it, reserving spend or generating text."""
        with self._health_lock:
            now = time.monotonic()
            if not refresh and self._health_url == url and now < self._health_expires:
                return dict(self._last_health)
            try:
                result = self._post_json(f"{url}/status", token, {}, timeout=4.0, max_bytes=2_097_152, public_health_probe=True)
            except (OSError, ValueError):
                result = {}
            # Only the readiness signals may cross the public boundary. The raw
            # status contains infrastructure identifiers and private worker data.
            result = result if isinstance(result, dict) else {}
            details = result.get("worker_health")
            health = details if isinstance(details, dict) else {}
            running = result.get("gpu_state") == "running"
            healthy = (
                result.get("ok") is True and running and result.get("worker_ready") is True
                and health.get("ok", True) is True and health.get("ready") is True
                and health.get("reachable", True) is True
                and not health.get("error") and not health.get("loading")
            )
            if result.get("cap_reached") is True or result.get("http_status") == 402:
                state = "spend_cap_reached"
            elif result.get("ok") is not True:
                state = "unavailable"
            elif healthy:
                state = "ready"
            elif result.get("gpu_state") == "pending" or (running and health.get("loading") is True and not health.get("error")):
                state = "warming"
            elif result.get("gpu_state") in ("stopped", "stopping", "terminated", "shutting-down", "none"):
                state = "offline"
            else:
                state = "unavailable"
            self._last_health = {"worker_ready": healthy, "gpu_state": state}
            self._health_url = url
            self._health_expires = time.monotonic() + 4.0
            return dict(self._last_health)

    def record_chat_result(self, result: Dict[str, Any]) -> None:
        """Only HTTP turns that completed in time count as evidence of chat availability."""
        if "chat_verified" not in result or result.get("gpu_state") == "disabled":
            return
        with self._chat_lock:
            self._last_chat_ok = result.get("chat_verified") is True and result.get("ok") is True
            self._last_chat_ts = time.monotonic()

    def chat_status(self, *, allow_gpu_gateway: bool) -> Dict[str, Any]:
        """A ready worker and a recently successful chat are separate observations."""
        mode, url, token = self._gateway_config()
        status = {"chat_ready": False, "chat_verified": False, "worker_ready": False, "gpu_state": "disabled"}
        if not allow_gpu_gateway or mode != "aws_autowake_gpu_gateway" or not url or not token:
            return status
        allowed, _ = self.spend_guard.can_spend(120.0 * 0.8048 / 3600.0)
        if not allowed:
            return {**status, "gpu_state": "spend_cap_reached"}
        status.update(self._worker_health(url, token))
        if status["gpu_state"] == "ready":
            with self._chat_lock:
                if self._last_chat_ok is False:
                    # Health checks cannot clear a failed generation. A successful
                    # new turn can, and sending a message is never disabled by this.
                    status["gpu_state"] = "chat_failed"
                else:
                    status["chat_ready"] = True
                    status["chat_verified"] = self._last_chat_ok is True and time.monotonic() - self._last_chat_ts < 90.0
        return status

    def chat_failure(self, code: int, state: str, message: str) -> Dict[str, Any]:
        """Return a transport error, never a synthesized assistant turn."""
        return {
            "ok": False, "http_status": code, "error": message, "reply_text": "",
            "chat_verified": False, "chat_ready": False, "gpu_state": state,
            "brain_backend": "unavailable",
            **({"retry_after_seconds": 5} if state == "warming" else {}),
        }

    def _failed_gateway_turn(self, response: Dict[str, Any], url: str, token: str) -> Dict[str, Any]:
        status = response.get("http_status")
        if status == 402 or response.get("cap_reached") is True:
            return self.chat_failure(429, "spend_cap_reached", "Live chat has reached its monthly spending limit.")
        if status == 429:
            return self.chat_failure(429, "chat_failed", "The chat service is busy. Try again shortly.")
        if status in (408, 504):
            return self.chat_failure(504, "chat_failed", "The chat service timed out before returning a reply.")
        if response.get("waking") is True or response.get("warming") is True:
            # The gateway can also return 202/waking on a worker exception.
            # Check the actual worker status; never replay a possibly completed turn.
            state = self._worker_health(url, token, refresh=True)["gpu_state"]
            if state == "warming":
                return self.chat_failure(503, state, "HELM is starting. Try again in a few seconds.")
            if state == "offline":
                return self.chat_failure(503, state, "The chat worker is offline.")
            if state == "spend_cap_reached":
                return self.chat_failure(429, state, "Live chat has reached its monthly spending limit.")
            if state == "ready":
                return self.chat_failure(502, "chat_failed", "The worker is online but did not return a chat reply.")
            return self.chat_failure(503, state, "The chat worker is unavailable. Try again shortly.")
        if status in (401, 403):
            return self.chat_failure(502, "chat_failed", "The chat gateway rejected this request.")
        if status == 503:
            return self.chat_failure(503, "unavailable", "The chat service is unavailable. Try again shortly.")
        if response.get("ok") is True:
            return self.chat_failure(502, "chat_failed", "The chat service returned an empty or invalid reply.")
        return self.chat_failure(502, "chat_failed", "Could not get a reply from the chat service.")

    def prewarm_gpu(self) -> Dict[str, Any]:
        """Owner-gated GPU wake with atomic spend reservation & strict global hourly wake ceiling."""
        mode, gw_url, gw_tok = self._gateway_config()
        if mode != "aws_autowake_gpu_gateway" or not gw_url:
            return {"ok": True, "gpu_state": "cpu_only", "prewarmed": False}
        wake_hourly_usd = 0.8048
        wake_reserve_sec = 180.0
        est_wake_usd = (wake_reserve_sec / 3600.0) * wake_hourly_usd
        now = time.time()
        with self._prewarm_lock:
            if (now - self._last_prewarm_ts) < 45.0:
                return {"ok": True, "gpu_state": "cooldown", "prewarmed": False}
            cutoff = now - 3600.0
            while self._prewarm_wake_ts and self._prewarm_wake_ts[0] < cutoff:
                self._prewarm_wake_ts.popleft()
            if len(self._prewarm_wake_ts) >= self._max_prewarm_wakes_per_hour:
                return {"ok": True, "gpu_state": "wake_quota_reached", "prewarmed": False}
            budget_ok, _resv = self.spend_guard.reserve_budget(
                reserve_seconds=wake_reserve_sec,
                hourly_usd=wake_hourly_usd,
                wake_increment=1,
            )
            if not budget_ok:
                return {"ok": True, "gpu_state": "spend_cap_reached", "prewarmed": False}
            self._last_prewarm_ts = now
            self._prewarm_wake_ts.append(now)
        res = self._post_json(f"{gw_url}/wake", gw_tok, {"source": "owner_prewarm"}, timeout=12.0, owner_authorized=True)
        return {
            "ok": res.get("ok") is True,
            "prewarmed": res.get("ok") is True,
            "gpu_state": str(res.get("gpu_state") or ("awake" if res.get("worker_ready") else "unavailable")),
            "worker_ready": bool(res.get("worker_ready", False)),
            "spend_reserved_usd": round(est_wake_usd, 6),
        }

    def talk_turn(self, *, utterance: str, voice: str = "george", client_ip: str = "127.0.0.1", history: Optional[List[Dict[str, str]]] = None, defer_tts: bool = False, allow_gpu_gateway: Optional[bool] = None, ui_screen_state: Optional[Dict[str, Any]] = None, speaker_is_owner: bool = False, deadline_monotonic: Optional[float] = None, request_id: str = "") -> Dict[str, Any]:
        import uuid as _uuid_o1
        req_id = str(request_id or "").strip()[:64] or _uuid_o1.uuid4().hex
        is_public_visitor = (os.environ.get("HELM_PUBLIC_MODE") == "1") and (not speaker_is_owner)
        max_deadline_s = PUBLIC_LIVE_TALK_DEADLINE_SECONDS if is_public_visitor else 115.0
        hard_cap_deadline = time.monotonic() + max_deadline_s
        gateway_deadline = min(float(deadline_monotonic), hard_cap_deadline) if deadline_monotonic is not None else hard_cap_deadline

        ok_h, code_h, msg_h, meta_h, screened_history = validate_and_screen_history(history, utterance)
        if not ok_h:
            return {"ok": False, "http_status": code_h, "error": msg_h, **meta_h}

        ok, code, msg, meta = self.guard.check_and_record(client_ip, utterance)
        if not ok:
            return {"ok": False, "http_status": code, "error": msg, **meta}

        history = screened_history
        clean_u = str(utterance or "").strip()[: self.guard.max_chars]
        active_voice = sanitize_public_voice(voice) if os.environ.get("HELM_PUBLIC_MODE") == "1" else str(voice or "george").strip()[:64]
        os_action: Optional[Dict[str, Any]] = None
        reply_text = ""
        brain_backend = "offline_fwsp_concierge"
        decided_by = "fwsp_lower_self_cpu"
        fwsp_inv_rcpt: Dict[str, Any] = {}
        gpu_state = "disabled"
        live_metadata: Dict[str, Any] = {}
        audio_b64 = ""
        audio_mime = "audio/wav"
        voice_backend = "none"

        # 1a-0. LIVE YOUTUBE VIDEO SEARCH IF REQUESTED (verified public YouTube videos + embedded player!)
        video_res: Optional[Dict[str, Any]] = None
        video_ctx = ""
        if LWS is not None and hasattr(LWS, "is_video_search_request") and LWS.is_video_search_request(clean_u):
            video_res = LWS.live_video_search(clean_u, max_results=4)
            if video_res.get("ok") and video_res.get("videos"):
                video_ctx = LWS.format_video_context_for_llm(video_res)
                os_action = {
                    "type": "show_videos",
                    "query": video_res.get("query") or clean_u,
                    "providers": video_res.get("providers_used", []),
                    "videos": video_res["videos"],
                }

        # 1a. LIVE ON-SCREEN IMAGE DISPLAY IF REQUESTED (works 24/7 immediately + grounds HELM 4B!)
        image_res: Optional[Dict[str, Any]] = None
        if video_res is None and LWS is not None and LWS.is_image_search_request(clean_u):
            image_res = LWS.live_image_search(clean_u, max_results=4)
            if image_res.get("ok") and image_res.get("images"):
                os_action = {
                    "type": "show_images",
                    "query": image_res.get("query") or clean_u,
                    "images": image_res["images"],
                }

        # 1b. PRE-FETCH LIVE INTERNET SEARCH IF EXPLICITLY REQUESTED (works 24/7 + grounds HELM 4B!)
        search_res: Optional[Dict[str, Any]] = None
        search_ctx = ""
        if video_res is None and image_res is None and LWS is not None and LWS.is_web_search_request(clean_u):
            search_res = LWS.live_web_search(clean_u, max_results=5)
            if search_res.get("ok"):
                search_ctx = LWS.format_search_context_for_llm(search_res)
                os_action = {
                    "type": "web_search",
                    "query": search_res["query"],
                    "providers": search_res.get("providers_used", []),
                    "results": search_res.get("results", []),
                }

        # 1c. SEARCH / IMAGE FOLLOW-UP & CONTINUATION ('I was referring to the Masonic order', 'ok continue the search')
        if video_res is None and image_res is None and search_res is None and LWS is not None and hasattr(LWS, "detect_search_followup"):
            fu = LWS.detect_search_followup(clean_u, history)
            if fu and fu.get("query"):
                if fu.get("mode") == "video" and hasattr(LWS, "live_video_search"):
                    video_res = LWS.live_video_search(fu["query"], max_results=4)
                    if video_res.get("ok") and video_res.get("videos"):
                        video_ctx = LWS.format_video_context_for_llm(video_res)
                        os_action = {
                            "type": "show_videos",
                            "query": video_res.get("query") or fu["query"],
                            "providers": video_res.get("providers_used", []),
                            "videos": video_res["videos"],
                        }
                elif fu.get("mode") == "image":
                    image_res = LWS.live_image_search(fu["query"], max_results=4)
                    if image_res.get("ok") and image_res.get("images"):
                        os_action = {
                            "type": "show_images",
                            "query": image_res.get("query") or fu["query"],
                            "images": image_res["images"],
                        }
                else:
                    search_res = LWS.live_web_search(fu["query"], max_results=5)
                    if search_res.get("ok"):
                        search_ctx = LWS.format_search_context_for_llm(search_res)
                        os_action = {
                            "type": "web_search",
                            "query": search_res["query"],
                            "providers": search_res.get("providers_used", []),
                            "results": search_res.get("results", []),
                        }

                # 2. LIVE INTERACTIVE VISUAL APP / CODE-OUTPUT MODE
        wants_ui_morph = (video_res is None) and (image_res is None) and _is_self_ui_morph_request(clean_u, history)
        wants_live_app = (not wants_ui_morph) and (video_res is None) and (image_res is None) and _is_live_app_build_or_show_request(clean_u, history)
        wants_lower_self_direct = bool(re.search(
            r"\b(?:talk\s+to|ask|switch\s+to|use|test|solo)\s+(?:your\s+|my\s+|the\s+)?(?:lower\s*[- ]?self|apprentice|qwen\s*4b|4b\s+brain)\b",
            clean_u, re.I
        ))
        wants_kimi_k3 = bool(re.search(r"\bkimi\s*[- ]?k?3\b", clean_u, re.I))
        wants_higher_self = (not wants_ui_morph) and (not wants_live_app) and (video_res is None) and (image_res is None) and _is_higher_self_request(clean_u)
        if wants_ui_morph:
            req_mode = "modify_own_ui"
        elif wants_live_app:
            req_mode = "build_live_app"
        elif wants_lower_self_direct:
            req_mode = "lower_self_direct"
        elif wants_kimi_k3:
            req_mode = "kimi_k3"
        elif wants_higher_self:
            req_mode = "higher_self"
        else:
            req_mode = "senior_council_default"

        # 3. NEURAL-FIRST ROUTING: Strictly require explicit gateway authorization in public mode + atomic budget reservation!
        _gw_allowed = (os.environ.get("HELM_PUBLIC_MODE") != "1") if allow_gpu_gateway is None else bool(allow_gpu_gateway)
        mode, gw_url, gw_tok = self._gateway_config() if _gw_allowed else ("offline_cpu_only", "", "")
        if mode != "aws_autowake_gpu_gateway":
            # Only the auto-wake gateway is called from this turn (the pre-warm and speak paths make the same
            # check). A gateway of any other kind is never dispatched to here, so no budget is reserved for it
            # and the turn is answered as one with no GPU connected.
            gw_url = ""
        _talk_resv: Dict[str, Any] = {}
        budget_ok = False
        if gw_url and not gw_tok:
            return self.chat_failure(503, "disabled", "Live chat authentication is not configured.")
        if gw_url and time.monotonic() >= gateway_deadline:
            return self.chat_failure(504, "chat_failed", "The request timed out before reaching live chat.")
        if gw_url:
            rem_for_resv = max(1.0, min(max_deadline_s, gateway_deadline - time.monotonic()))
            budget_ok, _talk_resv = self.spend_guard.reserve_budget(
                reserve_seconds=rem_for_resv,
                hourly_usd=0.8048,
                wake_increment=0,
            )

        if gw_url and not budget_ok:
            message = "The monthly GPU spending cap has been reached for this request."
            return {
                **self.chat_failure(429, "spend_cap_reached", message),
                "brain_backend": "cpu_24x7_spend_cap_guard", "reply_text": message,
                "monthly_spend_guard": self.spend_guard.status(), **meta,
            }
        if gw_url:
            gw_payload: Dict[str, Any] = {
                "text": clean_u,
                "voice": active_voice,
                "mode": req_mode,
                "history": (history or [])[-MAX_CHAT_HISTORY_TURNS:],
                "skip_tts": bool(defer_tts),
                "request_id": req_id,
                # Only a caller that checked the owner's key says "owner"; everybody else is a visitor.
                "speaker": "owner" if speaker_is_owner else "visitor",
            }
            if isinstance(ui_screen_state, dict):
                gw_payload["ui_screen_state"] = ui_screen_state
            if video_ctx:
                gw_payload["web_context"] = (
                    video_ctx
                    + "\nPlayable video cards are already attached right below your reply. "
                    + "Verified playable YouTube video cards are attached right below your reply. "
                    + "NEVER invent any other video IDs or URLs."
                )
            elif image_res and image_res.get("ok"):
                img_titles = ", ".join(str(x.get("title") or "") for x in (image_res.get("images") or [])[:3])
                gw_payload["web_context"] = f"Verified on-screen images are already displayed for '{image_res.get('query', clean_u)}': {img_titles}."
            if search_ctx:
                gw_payload["web_context"] = search_ctx
            remaining = min(max_deadline_s, gateway_deadline - time.monotonic())
            if remaining <= 0:
                return self.chat_failure(504, "chat_failed", "The request timed out before reaching live chat.")
            try:
                gw_res = self._post_json(
                    f"{gw_url}/talk", gw_tok, gw_payload,
                    timeout=remaining, max_bytes=6_291_456,
                    public_gpu_authorized=True,
                    owner_authorized=bool(speaker_is_owner),
                    request_id=req_id,
                )
            except TimeoutError:
                try:
                    self._post_json(
                        f"{gw_url}/cancel", gw_tok, {"request_id": req_id},
                        timeout=2.0, max_bytes=4_096,
                        public_gpu_authorized=True,
                        owner_authorized=bool(speaker_is_owner),
                        request_id=req_id,
                    )
                except Exception as _ce:
                    _ = type(_ce).__name__
                gw_res = {"ok": False, "http_status": 504}
            except (OSError, ValueError):
                gw_res = {"ok": False}
            gw_res = gw_res if isinstance(gw_res, dict) else {}
            reply_text = next((
                gw_res[k].strip() for k in ("reply_text", "reply", "text")
                if isinstance(gw_res.get(k), str) and gw_res[k].strip()
            ), "")
            markup = gw_res.get("rendered_html")
            has_app = isinstance(markup, str) and bool(markup.strip())
            if (
                gw_res.get("ok") is not True or gw_res.get("waking") or gw_res.get("warming")
                or gw_res.get("error") or gw_res.get("cap_reached") or gw_res.get("http_status") not in (None, 200)
                or gw_res.get("chat_verified") is False or gw_res.get("fallback") is True
                or gw_res.get("brain_backend") in ("offline_fwsp_concierge", "autowake_warming_gpu", "cpu_24x7_no_gpu_gateway")
                or not (reply_text or has_app)
            ):
                return self._failed_gateway_turn(gw_res, gw_url, gw_tok)
            brain_backend = str(gw_res.get("brain_backend") or "live_gateway")
            decided_by = str(gw_res.get("decided_by") or "live_gateway")
            for key in ("active_grade", "gen_ms"):
                value = gw_res.get(key)
                if type(value) in (int, float) and 0 <= value < math.inf:
                    live_metadata[key] = value
            if isinstance(gw_res.get("active_model_id"), str):
                live_metadata["active_model_id"] = gw_res["active_model_id"]
            if isinstance(gw_res.get("fwsp_inventory_receipt"), dict):
                fwsp_inv_rcpt = gw_res["fwsp_inventory_receipt"]
            gpu_state = "ready"
            if has_app:
                _gw_act = gw_res.get("os_action") if isinstance(gw_res.get("os_action"), dict) else {}
                os_action = {
                    "type": "render_live_app",
                    "title": str(gw_res.get("app_title") or _gw_act.get("title") or "HELM app"),
                    "html": str(gw_res["rendered_html"]),
                    "source": str(_gw_act.get("source") or brain_backend),
                    "helm_self_authored_prompt": str(gw_res.get("helm_self_authored_prompt") or _gw_act.get("helm_self_authored_prompt") or ""),
                    "vault_item_id": str(gw_res.get("vault_item_id") or _gw_act.get("vault_item_id") or ""),
                    "lantern_report": gw_res.get("lantern_report") or _gw_act.get("lantern_report") or None,
                }
                if not reply_text:
                    reply_text = "Your app is ready to open."
            elif isinstance(gw_res.get("os_action"), dict):
                gw_act = gw_res["os_action"]
                if gw_act.get("type") == "show_images":
                    if gw_act.get("images"):
                        os_action = gw_act
                    elif not (os_action and os_action.get("type") in ("show_images", "show_videos")):
                        if LWS is not None:
                            _ir2 = LWS.live_image_search(str(gw_act.get("query") or clean_u), max_results=4)
                            if _ir2.get("ok") and _ir2.get("images"):
                                os_action = {"type": "show_images", "query": _ir2.get("query") or clean_u, "images": _ir2["images"]}
                elif not (os_action and os_action.get("type") == "show_images" and os_action.get("images")):
                    os_action = gw_act
                if os_action and os_action.get("type") == "set_voice":
                    active_voice = str(os_action.get("kokoro_voice") or os_action.get("voice") or active_voice)
            if gw_res.get("audio_b64"):
                audio_b64 = str(gw_res["audio_b64"])
                audio_mime = str(gw_res.get("audio_mime") or "audio/wav")
                voice_backend = str(gw_res.get("voice_backend") or "live_gateway")
            # Retain the conservative reservation when metering is missing or malformed.
            billed = gw_res.get("billed_seconds")
            rate = gw_res.get("hourly_usd", 0.8048)
            if type(billed) in (float, int) and type(rate) in (float, int) and 0 <= billed < math.inf and 0 < rate < math.inf:
                self.spend_guard.reconcile_usage(
                    reservation=_talk_resv, actual_seconds=billed, hourly_usd=rate,
                )

        # Standalone sandbox features. Never treat a failed /talk as a new
        # request to generate a local answer, app or synthetic restart notice.
        if not gw_url:
            if allow_gpu_gateway is True:
                return self.chat_failure(503, "disabled", "Live chat is not configured here.")
            inv, fwsp_inv_rcpt = self._get_fwsp_self_inventory()
            low = clean_u.lower().strip(" ?!.,")
            v_act = _resolve_voice_change_action(clean_u, active_voice)
            prev_users = [str(m.get("content") or "").strip() for m in (history or []) if isinstance(m, dict) and m.get("role") == "user" and str(m.get("content") or "").strip()]
            prev_helms = [str(m.get("content") or "").strip() for m in (history or []) if isinstance(m, dict) and m.get("role") == "assistant" and str(m.get("content") or "").strip()]
            wants_recall = bool(re.search(r"\b(what\s+did\s+i\s+(?:just\s+)?(?:say|ask|type|tell\s+you)|my\s+last\s+(?:input|message|question|prompt)|repeat\s+what\s+i|do\s+you\s+remember\s+what|what\s+were\s+we\s+talking|recall\s+(?:my|the)\s+last)\b", low))
            if v_act is not None:
                if v_act.get("type") == "play_voicestudio_master":
                    os_action = {**v_act, "from_fwsp_weights": "true"}
                    reply_text = f"Playing the pitch-verified original {v_act['label']} straight from my FWSP neural weights so you hear the authentic recording instead of a generic substitute."
                    brain_backend = "fwsp_voicestudio_master_cpu"
                else:
                    os_action = {**v_act, "from_fwsp_weights": "true"}
                    active_voice = v_act["kokoro_voice"]
                    reply_text = f"Done! I recalled {v_act['label']} directly from my FWSP neural voice weights. How does this sound?"
                    brain_backend = "fwsp_voice_switch_cpu"
            elif video_res and video_res.get("ok") and video_res.get("videos") and LWS is not None:
                reply_text = LWS.summarize_videos_for_speech(video_res)
                brain_backend = "live_youtube_video_search_24x7"
            elif image_res and image_res.get("ok") and image_res.get("images"):
                cnt_i = len(image_res["images"])
                iq = image_res.get("query") or clean_u
                first_t = str(image_res["images"][0].get("title") or iq)
                reply_text = f"I pulled {cnt_i} verified {'image' if cnt_i == 1 else 'images'} for {iq} right up on screen, starting with {first_t}. Click any thumbnail to inspect it full screen."
                brain_backend = "live_image_display_24x7_cpu"
            elif image_res is not None and not image_res.get("ok"):
                reply_text = f"I searched verified public image archives for {image_res.get('query') or clean_u}, but no clean image came back just now. Try a more specific subject and I will pull it right up on screen."
                brain_backend = "live_image_display_24x7_cpu"
            elif wants_recall:
                if prev_users:
                    last_u = prev_users[-1][:220]
                    last_a = prev_helms[-1][:180] if prev_helms else ""
                    reply_text = f"Yes, I remember clearly. Right before this you said: {last_u}." + (f" And I replied: {last_a}" if last_a else "")
                else:
                    reply_text = "This is the very first turn in our current conversation, so there is no earlier input yet. Anything you say next stays right in our active conversation memory."
                brain_backend = "helm_working_memory_recall_cpu"
            elif search_res and LWS is not None:
                reply_text = LWS.summarize_search_for_speech(search_res)
                brain_backend = "live_web_search_24x7_cpu"
            elif _is_fwsp_question(clean_u):
                reply_text = FWSP_CANONICAL_EXPLANATION
                brain_backend = "helm_fwsp_canonical_truth"
            elif wants_live_app:
                os_action = _build_instant_fallback_physics_app("HELM Live Interactive Simulation")
                reply_text = "I launched a live interactive physics simulation right on your screen! Tap anywhere to spawn bodies and test gravity and collisions."
                brain_backend = "helm_instant_stage_cpu"
            else:
                reply_text = "Live chat is not connected here. Voice controls and saved apps are still available."
                brain_backend = "cpu_24x7_no_gpu_gateway"

        # Bulletproof rescue: strip ANY raw <HELM_ACTION...> tag AND auto-execute unfulfilled search/image promises!
        if reply_text and "<HELM_ACTION" in reply_text.upper():
            _mx = re.search(r'<HELM_ACTION\s+type=["\']([a-zA-Z0-9_]+)["\'][^>]*>\s*([^<\r\n]+?)(?:</HELM_ACTION>|$)', reply_text, flags=re.DOTALL | re.IGNORECASE)
            if _mx and LWS is not None:
                _at, _av = _mx.group(1).strip().lower(), _mx.group(2).strip()
                if _at == "show_images" and not (os_action and os_action.get("type") == "show_images" and os_action.get("images")):
                    _ir3 = LWS.live_image_search(_av or clean_u, max_results=4)
                    if _ir3.get("ok") and _ir3.get("images"):
                        os_action = {"type": "show_images", "query": _ir3.get("query") or _av, "images": _ir3["images"]}
                elif _at == "web_search" and os_action is None:
                    _sr3 = LWS.live_web_search(_av or clean_u, max_results=5)
                    if _sr3.get("ok"):
                        os_action = {"type": "web_search", "query": _sr3["query"], "providers": _sr3.get("providers_used", []), "results": _sr3.get("results", [])}
            reply_text = re.sub(r"<HELM_ACTION[^>]*>.*?</HELM_ACTION>", "", reply_text, flags=re.DOTALL | re.IGNORECASE)
            reply_text = re.sub(r"</?HELM_ACTION[^>]*>", "", reply_text, flags=re.IGNORECASE).strip()

        if os_action and os_action.get("type") == "show_images" and os_action.get("images"):
            if not reply_text or len(reply_text) < 8 or re.search(r"\b(let\s+me\s+search|couldn'?t\s+verify)\b", reply_text, re.IGNORECASE):
                _iq0 = str(os_action.get("query") or clean_u)
                _ft0 = str(os_action["images"][0].get("title") or _iq0)
                _ci0 = len(os_action["images"])
                reply_text = f"I pulled {_ci0} verified {'image' if _ci0 == 1 else 'images'} for {_iq0} right up on screen, starting with {_ft0}."
        elif os_action is None and LWS is not None and reply_text:
            _promised = bool(re.search(
                r"\b(let\s+me\s+search|i'?ll\s+search|i\s+will\s+search|searching\s+the\s+(?:live\s+)?(?:internet|web)|let\s+me\s+pull\s+up\s+(?:actual\s+)?images)\b",
                reply_text,
                flags=re.IGNORECASE,
            ))
            if _promised:
                _is_img_p = bool(re.search(r"\b(image|images|picture|pictures|photo|photos|symbol|sign|emblem)\b", (reply_text + " " + clean_u).lower()))
                _mp_q = re.search(r"(?:images?\s+of|search(?:ing)?\s+(?:the\s+(?:live\s+)?(?:internet|web)\s+)?for)\s+(?:actual\s+images\s+of\s+)?(.+?)(?:[.!?]|$)", reply_text, flags=re.IGNORECASE)
                _pq = (_mp_q.group(1).strip() if _mp_q else clean_u)
                if _is_img_p:
                    _ir4 = LWS.live_image_search(_pq, max_results=4)
                    if _ir4.get("ok") and _ir4.get("images"):
                        os_action = {"type": "show_images", "query": _ir4.get("query") or _pq, "images": _ir4["images"]}
                        _ft4 = str(_ir4["images"][0].get("title") or _ir4.get("query") or _pq)
                        reply_text = f"I searched live and pulled {len(_ir4['images'])} verified images for {_ir4.get('query') or _pq} right up on screen, starting with {_ft4}."
                else:
                    _sr4 = LWS.live_web_search(_pq, max_results=5)
                    if _sr4.get("ok"):
                        os_action = {"type": "web_search", "query": _sr4["query"], "providers": _sr4.get("providers_used", []), "results": _sr4.get("results", [])}
                        reply_text = LWS.summarize_search_for_speech(_sr4)

                # Defense-in-depth guard: NEVER allow hallucinated FWSP acronym or false "no speaker" claim
        if re.search(r"feasible\s+workspace\s+safety\s+protocol", reply_text, re.IGNORECASE):
            reply_text = FWSP_CANONICAL_EXPLANATION
        if re.search(r"\bno\s+voice\s+speaker\s+lives\s+inside\s+my\s+raw\s+code\b", reply_text, re.IGNORECASE):
            reply_text = "I have a live neural studio voice system stored directly in my FWSP weights. Tell me which voice you want — British male George, deep American male Michael, warm female Heart, Bella, Nova, or Calm — and I will switch right away."

        _cloned_masters = {"wakil_master", "wakil", "orig_wakil_master", "quay2_master", "quay2", "orig_quay2_master", "quay_master", "quay", "orig_quay_master"}
        if gw_url and not reply_text.strip() and not has_app:
            return self.chat_failure(502, "chat_failed", "The chat service returned no usable reply.")
        if not defer_tts and not audio_b64 and str(active_voice or "").strip().lower() not in _cloned_masters:
            spoken = _clean_text_for_speech(reply_text, max_chars=1200)
            ks = self.kokoro.synthesize(spoken, voice=active_voice)
            if ks.get("ok") and ks.get("wav_bytes"):
                audio_b64 = base64.b64encode(ks["wav_bytes"]).decode("ascii")
                audio_mime = "audio/wav"
                voice_backend = ks["voice_backend"]

        return {
            "ok": True, "http_status": 200, "reply_text": reply_text,
            "brain_backend": brain_backend, "decided_by": decided_by,
            "fwsp_inventory_receipt": fwsp_inv_rcpt,
            "voice_backend": voice_backend, "active_voice": active_voice,
            "gpu_state": gpu_state, "os_action": os_action,
            "chat_ready": gpu_state == "ready", "chat_verified": gpu_state == "ready",
            **live_metadata,
            "audio_b64": audio_b64, "audio_mime": audio_mime,
            "monthly_spend_guard": self.spend_guard.status(), **meta,
        }

    def speak_text(self, *, text: str, voice: str = "george", client_ip: str = "127.0.0.1", allow_gpu_gateway: Optional[bool] = None) -> Dict[str, Any]:
        """Synthesize live speech with consistent visitor guard, public-mode gateway gate, and atomic GPU spend reservation."""
        raw_t = str(text or "").strip()
        ok_g, code_g, msg_g, meta_g = self.guard.check_and_record(client_ip, raw_t)
        if not ok_g:
            return {"ok": False, "http_status": code_g, "error": msg_g, **meta_g}
        clean_t = _clean_text_for_speech(raw_t, max_chars=1200)
        if not clean_t:
            return {"ok": False, "http_status": 400, "error": "Empty text to speak."}
        active_voice = sanitize_public_voice(voice) if os.environ.get("HELM_PUBLIC_MODE") == "1" else str(voice or "george").strip()[:64]
        vk_low = active_voice.lower()
        cloned_masters = {"wakil_master", "wakil", "orig_wakil_master", "quay2_master", "quay2", "orig_quay2_master", "quay_master", "quay", "orig_quay_master"}
        _gw_allowed = (os.environ.get("HELM_PUBLIC_MODE") != "1") if allow_gpu_gateway is None else bool(allow_gpu_gateway)
        mode, gw_url, gw_tok = self._gateway_config() if _gw_allowed else ("offline_cpu_only", "", "")
        if mode == "aws_autowake_gpu_gateway" and gw_url:
            budget_ok, sp_resv = self.spend_guard.reserve_budget(
                reserve_seconds=PUBLIC_SPEAK_DEADLINE_SECONDS,
                hourly_usd=0.8048,
                wake_increment=0,
            )
            if not budget_ok:
                return {"ok": False, "http_status": 429, "error": "Monthly GPU spend cap reached.", "monthly_spend_guard": self.spend_guard.status()}
            gw_res = self._post_json(
                f"{gw_url}/speak",
                gw_tok,
                {"text": clean_t, "voice": active_voice},
                timeout=30.0,
                max_bytes=4_194_304,
                public_gpu_authorized=True,
            )
            if gw_res.get("ok") and gw_res.get("audio_b64"):
                act_s = (float(gw_res.get("tts_ms")) / 1000.0) if gw_res.get("tts_ms") is not None else None
                self.spend_guard.reconcile_usage(reservation=sp_resv, actual_seconds=act_s, hourly_usd=0.8048)
                return {
                    "ok": True,
                    "http_status": 200,
                    "audio_b64": str(gw_res["audio_b64"]),
                    "audio_mime": str(gw_res.get("audio_mime") or "audio/wav"),
                    "voice_backend": str(gw_res.get("voice_backend") or "gpu_l4"),
                    "tts_ms": gw_res.get("tts_ms"),
                    "active_voice": active_voice,
                    "monthly_spend_guard": self.spend_guard.status(),
                }
            # NEVER silently substitute unrelated British George Kokoro for authentic cloned WAKIL/Quay2/QUAY!
            if vk_low in cloned_masters:
                return {
                    "ok": False,
                    "http_status": 200,
                    "error": str(gw_res.get("error") or "Cloned GPU voice is warming up — retrying automatically."),
                    "voice_backend": "voxcpm2_warming",
                    "active_voice": active_voice,
                }
        if vk_low in cloned_masters:
            return {
                "ok": False,
                "http_status": 200,
                "error": "Cloned voice requires live GPU.",
                "voice_backend": "voxcpm2_offline",
                "active_voice": active_voice,
            }
        ks = self.kokoro.synthesize(clean_t, voice=active_voice)
        if ks.get("ok") and ks.get("wav_bytes"):
            return {
                "ok": True,
                "http_status": 200,
                "audio_b64": base64.b64encode(ks["wav_bytes"]).decode("ascii"),
                "audio_mime": "audio/wav",
                "voice_backend": ks["voice_backend"],
                "tts_ms": ks.get("synth_ms"),
                "active_voice": active_voice,
            }
        return {"ok": False, "http_status": 200, "error": str(ks.get("error") or "Speech engine busy."), "active_voice": active_voice}

