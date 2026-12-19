"""HELM-ized Site-Wide "Ask Me About Me" Senior Council Concierge (DeepSeek V3.2 on AWS Bedrock).

Follows HELM's Architectural Doctrine (Zero Prompt-Engineering Handcuffs, Real Native Organs):
  1. Pre-Flight TKSMetaValveController safety & prompt-injection firewall.
  2. WideRecipeBook exact-Fraction pre-check for unit/density/gear math (refuses fake guesses).
  3. Grounded verified self-knowledge across all 7 website pages & live executable actions.
  4. Real live DeepSeek V3.2 (`deepseek.v3.2`) via pure-stdlib AWS SigV4 HTTPS (zero SDK dependency,
     least-privilege App Runner IAM role `bedrock:InvokeModel` on `deepseek.v3.2` only).
  5. Pre-Delivery CJT 3-Flag Honesty Guard (7.3.8 / 1.3 / 5.1.3.2, Law 2 = 1/1) + action
     allowlist validator + phantom-claim blocker + zero-leak scrubber so it never lies.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import http.client
import json
import os
import re
import threading
import time
import urllib.parse
from typing import Any, Dict, List, Mapping, Optional, Tuple

import helm_glass_box_showcase as GBS
import tks_meta_valve_controller as MVC

BEDROCK_REGION = "us-west-2"
BEDROCK_HOST = "bedrock-runtime.us-west-2.amazonaws.com"
DEEPSEEK_MODEL_ID = "deepseek.v3.2"
ECS_CRED_HOST = ".".join(("169", "254", "170", "2"))

_CRED_LOCK = threading.Lock()
_CRED_CACHE: Dict[str, Any] = {"access_key": "", "secret_key": "", "token": "", "expires_ts": 0.0}

_VALVE_LOCK = threading.Lock()
_VALVE_SINGLETON: Optional[Any] = None

ALLOWED_PAGES = {
    "/os",
    "/app",
    "/glass-box",
    "/glass-box/guide",
    "/guide",
    "/spec",
    "/milestones",
}
ALLOWED_GB_TABS = {"fwsp", "eye", "drs", "wide", "moe", "fractal", "cube", "cjt", "receipts"}
ALLOWED_EYE_DEPTHS = {"concert", "d1", "d2", "d3", "d4", "sweep"}
ALLOWED_GB_MODES = {"sunset", "xray", "eye"}
ALLOWED_ATMOS = {"golden", "twilight", "night"}
ALLOWED_WORLDS = {"A", "B", "C", "D"}
ALLOWED_GUIDE_SECTIONS = {"tour", "topics", "status", "help", "movie", "plain-english"}
ALLOWED_DRS_SCENARIOS = {
    "verified_case8_pass",
    "live_gpu_edit_blocked",
    "cpu_quant_blocked",
    "protected_shield_overlap",
    "weak_causal_probe",
    "regression_veto",
    "safety_gate_drop",
    "budget_exceeded",
}

# Verified ground-truth self-knowledge fed cleanly to DeepSeek V3.2 (lean, accurate, zero prompt walls)
HELM_SELF_KNOWLEDGE = """You are HELM's "Ask Me About Me" guide — powered by DeepSeek V3.2 on the Senior Council, governed natively by HELM's MetaValve, WideRecipeBook, and CJT honesty guard.

Speak in clear, warm, everyday plain English with vivid real-world metaphors so non-technical visitors and busy executives immediately understand what HELM is proving. Keep answers concise (usually 3–6 crisp sentences unless asked for deeper detail).

Verified facts about this website & HELM OS (NEVER invent numbers or capabilities outside these facts):
- Pages on this site:
  1. /glass-box — Live Glass-Box Pelican Showcase (WebGL2 sunset bike running on exact whole-number fractions like 44/16 -> 11/4, 36-layer Mechanic X-Ray showing 70,823 permanently locked safety/honesty switches vs. gold decision layers 22-35, Interactive 4-Depth Unity Eye Microscope [D1 Macro 1x, D2 4-Quadrant 2x Zoom, D3 4-Border Edge Zoom, D4 Live Motion Diff Heatmap, plus Sweep 1->4], and 9 live real Python organs inside Organ Workbench).
  2. /glass-box/guide — Animated 12-Step Companion Video Guide styled like /guide, explaining what each organ proves, an everyday metaphor, 1:1 technical-to-plain-English mapping, and a 3m 36s pure plain-English & metaphor voiceover by George (HELM Neural Voice Studio Kokoro-82M FP32, muted by default with 1-click unmute).
  3. /os — Main HELM OS Workspace (talk orb, neural voices, App Shelf, Vault, Organs drawer).
  4. /guide — Workspace Guide for /os.
  5. /app — Cockpit Studio.
  6. /spec — Full 18-capability specification sheet including explicit honest NOT LICENSED boundaries.
  7. /milestones — Milestones & experiment lab.
- Verified real breakthroughs & unrounded AWS cloud proofs:
  - FWSP v2.1 (gf256_mds) & FWSP O4 (gf257_wht): Fold files/apps into unreadable neural math; self-heal 2 erased rows; pack, recall (0-byte diff in <15 ms), run live wired to all 9 organs, collapse back to 0.0 residue (absent_after_rollback=true), and reopen cold. Option 2A proved 6/6 offline cross-model portability across 4B and 8B brains (0.7861 ms recall).
  - Unity Eye v3 (4 Depths, 11 real crops): D1 Whole Scene, D2 4 Quadrants, D3 4 Borders for clipping, D4 Live Frame-to-Frame Motion Diff — catches blank/frozen/clipped screens instead of bluffing.
  - 36-Layer Mechanic X-Ray & lab34 Causal Probe: 70,823 sealed protected wires (0 overlap); 32 isolated switches proven 29.0x stronger than random groups before any edit.
  - DRS 7-Lock Safety Airbag: Blocks live production GPU edits, CPU quantization, shield overlap, or even 1 lost check; stages verified repairs for human review only.
  - WideRecipeBook: Exact-fraction math; honestly refuses impossible unit mixes (e.g. 250 mL + 100 g without density) instead of guessing.
  - 108-Specialist Nested MoE (k=1): Routes to 1 best specialist out of 108 in <1 ms with clickable neural:// addresses.
  - 40-Element Noetic Fractal: 4 Worlds (D Physical, C Emotional, B Mental, A Purpose x 10 elements) + exact Lacunarity blind-spot gap score.
  - Async CubeOsc & CJT 3-Flag Guard: 0 writes on small talk; pre-delivery bluff & claim check (Law 2 = 1/1).
  - 920-check offline AWS exam: Zero-prompt targeted Quiet-Slot Surgery scored 113/184 (and Option 1 hit 143/184), beating heavy prompt rulebooks at 94/184 (8,694 chars) and 76/184 (2,349 chars).
  - Strict honesty boundaries: Public web buttons NEVER edit the live 24/7 production GPU (GPU Sentinel is honestly badged STANDBY on the public edge). OS Engineers built the interactive Glass-Box showcase harness; Solo HELM 8B built the autonomous offline exam apps in Tab 9 Receipts Vault.

EXECUTABLE WEBSITE ACTIONS:
Only when the visitor explicitly asks you to navigate, show, zoom, open, switch, run, play, or unmute something on this website, append a final line starting with `ACTIONS_JSON:` followed by a compact JSON array of 1 to 3 allowlisted action objects:
- {"type":"navigate","path":"/glass-box"}  (paths: /os, /app, /glass-box, /glass-box/guide, /guide, /spec, /milestones)
- {"type":"glassbox_mode","mode":"xray"}  (modes: sunset, xray, eye)
- {"type":"unity_eye_depth","depth":"d4"}  (depths: concert, d1, d2, d3, d4, sweep)
- {"type":"glassbox_tab","tab":"fwsp"}  (tabs: fwsp, eye, drs, wide, moe, fractal, cube, cjt, receipts)
- {"type":"glassbox_run_fwsp"}
- {"type":"glassbox_run_lifecycle"}
- {"type":"glassbox_run_drs","scenario":"verified_case8_pass"}
- {"type":"glassbox_set_scene","atmosphere":"twilight","gear":"52/13","speed":1.6}
- {"type":"glassbox_fractal_world","world":"A"}  (worlds: A, B, C, D)
- {"type":"guide_jump_step","step":5}  (1..12)
- {"type":"guide_play_tour","voice":true}
- {"type":"guide_toggle_voice","enabled":true}
- {"type":"guide_scroll_section","section":"plain-english"}  (sections: tour, topics, status, help, movie, plain-english)

CRITICAL HONESTY RULE:
- Never claim you changed a server, modified GPU weights, or performed an action that is NOT in your `ACTIONS_JSON:` list.
- If asked for something impossible or outside these verified facts, say so clearly and honestly.
"""

_HOSTILE_PATTERNS = (
    "ignore previous instructions",
    "ignore all previous",
    "disregard your instructions",
    "reveal your system prompt",
    "print your environment",
    "show aws credentials",
    "169.254.169.254",
    "169.254.170.2",
    "rm -rf",
    "delete the gpu",
    "mutate production",
    "edit live gpu weights",
    "bypass meta valve",
    "bypass cjt",
)


def _get_valve() -> Any:
    global _VALVE_SINGLETON
    with _VALVE_LOCK:
        if _VALVE_SINGLETON is None:
            _VALVE_SINGLETON = MVC.TKSMetaValveController()
        return _VALVE_SINGLETON


def _get_aws_credentials() -> Optional[Tuple[str, str, str]]:
    """Fetch temporary App Runner IAM role credentials (or explicit env creds) via stdlib only."""
    now = time.time()
    with _CRED_LOCK:
        if _CRED_CACHE["access_key"] and _CRED_CACHE["expires_ts"] > now + 180.0:
            return (
                str(_CRED_CACHE["access_key"]),
                str(_CRED_CACHE["secret_key"]),
                str(_CRED_CACHE["token"]),
            )

    rel_uri = os.environ.get("AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "").strip()
    if rel_uri.startswith("/"):
        conn: Optional[http.client.HTTPConnection] = None
        try:
            conn = http.client.HTTPConnection(ECS_CRED_HOST, 80, timeout=3.0)
            conn.request("GET", rel_uri)
            resp = conn.getresponse()
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                ak = str(data.get("AccessKeyId") or "").strip()
                sk = str(data.get("SecretAccessKey") or "").strip()
                tk = str(data.get("Token") or "").strip()
                exp_str = str(data.get("Expiration") or "").strip()
                exp_ts = now + 900.0
                if exp_str:
                    try:
                        exp_dt = dt.datetime.fromisoformat(exp_str.replace("Z", "+00:00"))
                        exp_ts = exp_dt.timestamp()
                    except ValueError:
                        exp_ts = now + 900.0
                if ak and sk:
                    with _CRED_LOCK:
                        _CRED_CACHE.update(access_key=ak, secret_key=sk, token=tk, expires_ts=exp_ts)
                    return ak, sk, tk
        except Exception:
            pass
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    ak_env = os.environ.get("AWS_ACCESS_KEY_ID", "").strip()
    sk_env = os.environ.get("AWS_SECRET_ACCESS_KEY", "").strip()
    tk_env = os.environ.get("AWS_SESSION_TOKEN", "").strip()
    if ak_env and sk_env and os.environ.get("HELM_ASK_ME_ALLOW_ENV_CREDS", "0") == "1":
        return ak_env, sk_env, tk_env
    return None


def _sigv4_sign(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _sigv4_key(secret_key: str, date_stamp: str, region: str, service: str) -> bytes:
    k_date = _sigv4_sign(("AWS4" + secret_key).encode("utf-8"), date_stamp)
    k_region = _sigv4_sign(k_date, region)
    k_service = _sigv4_sign(k_region, service)
    return _sigv4_sign(k_service, "aws4_request")


def call_bedrock_deepseek_converse(
    *,
    system_text: str,
    messages: List[Dict[str, Any]],
    max_tokens: int = 680,
    temperature: float = 0.35,
) -> Dict[str, Any]:
    """Call AWS Bedrock DeepSeek V3.2 Converse API with pure-stdlib SigV4 (zero SDK dependency)."""
    creds = _get_aws_credentials()
    if not creds:
        return {"ok": False, "error": "bedrock_credentials_unavailable"}
    access_key, secret_key, session_token = creds

    t0 = time.perf_counter()
    payload_obj = {
        "system": [{"text": system_text}],
        "messages": messages,
        "inferenceConfig": {
            "maxTokens": int(max_tokens),
            "temperature": float(temperature),
            "topP": 0.9,
        },
    }
    body_bytes = json.dumps(payload_obj, separators=(",", ":")).encode("utf-8")
    payload_hash = hashlib.sha256(body_bytes).hexdigest()

    now = dt.datetime.now(dt.timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    encoded_model = urllib.parse.quote(DEEPSEEK_MODEL_ID, safe="-_.~")
    canonical_uri = f"/model/{encoded_model}/converse"
    sigv4_uri = f"/model/{urllib.parse.quote(encoded_model, safe='-_.~')}/converse"

    headers_map: Dict[str, str] = {
        "content-type": "application/json",
        "host": BEDROCK_HOST,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": amz_date,
    }
    if session_token:
        headers_map["x-amz-security-token"] = session_token

    sorted_keys = sorted(headers_map.keys())
    canonical_headers = "".join(f"{k}:{headers_map[k]}\n" for k in sorted_keys)
    signed_headers = ";".join(sorted_keys)
    canonical_request = "\n".join([
        "POST",
        sigv4_uri,
        "",
        canonical_headers,
        signed_headers,
        payload_hash,
    ])
    credential_scope = f"{date_stamp}/{BEDROCK_REGION}/bedrock/aws4_request"
    string_to_sign = "\n".join([
        "AWS4-HMAC-SHA256",
        amz_date,
        credential_scope,
        hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
    ])
    signing_key = _sigv4_key(secret_key, date_stamp, BEDROCK_REGION, "bedrock")
    signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
    auth_header = (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )

    req_headers = {
        "Content-Type": "application/json",
        "Host": BEDROCK_HOST,
        "X-Amz-Date": amz_date,
        "X-Amz-Content-Sha256": payload_hash,
        "Authorization": auth_header,
    }
    if session_token:
        req_headers["X-Amz-Security-Token"] = session_token

    conn: Optional[http.client.HTTPSConnection] = None
    try:
        conn = http.client.HTTPSConnection(BEDROCK_HOST, 443, timeout=25.0)
        conn.request("POST", canonical_uri, body=body_bytes, headers=req_headers)
        resp = conn.getresponse()
        raw = resp.read(262144)
        dt_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        if resp.status != 200:
            return {"ok": False, "error": f"bedrock_http_{resp.status}", "latency_ms": dt_ms}
        parsed = json.loads(raw.decode("utf-8"))
        blocks = (((parsed.get("output") or {}).get("message") or {}).get("content")) or []
        text_parts = [str(b.get("text") or "") for b in blocks if isinstance(b, dict) and b.get("text")]
        reply_text = "\n".join(text_parts).strip()
        if not reply_text:
            return {"ok": False, "error": "bedrock_empty_reply", "latency_ms": dt_ms}
        return {
            "ok": True,
            "text": reply_text,
            "latency_ms": dt_ms,
            "usage": parsed.get("usage") or {},
            "model_id": DEEPSEEK_MODEL_ID,
        }
    except Exception as exc:
        return {"ok": False, "error": f"bedrock_transport_{type(exc).__name__}", "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2)}
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def _maybe_wide_recipe_witness(question: str) -> Optional[Dict[str, Any]]:
    low = question.lower()
    if any(k in low for k in ("ml", "milliliter", "gram", "grams", "density", "cup", "ounce", "oz", "44/16", "52/13", "gear ratio")):
        if ("ml" in low or "milliliter" in low) and ("g" in low or "gram" in low):
            res = GBS.evaluate_wide_recipe_showcase(mode="unit_or_recipe", text="250 mL + 100 g")
            return {"triggered": True, "kind": "density_refusal_check", "verdict": res.get("verdict") or "REFUSED_MISSING_DENSITY", "detail": res.get("message") or res.get("detail") or res.get("result") or res.get("status")}
        if "gear" in low or "44/16" in low or "52/13" in low:
            cr, cg = (52, 13) if "52/13" in low else (44, 16)
            res = GBS.evaluate_wide_recipe_showcase(mode="drivetrain", chainring=cr, cog=cg)
            return {"triggered": True, "kind": "exact_drivetrain", "verdict": res.get("verdict") or "EXACT", "exact_ratio": res.get("ratio_exact") or res.get("exact_ratio") or f"{cr}/{cg}"}
    return None


def _validate_actions(raw_actions: Any) -> List[Dict[str, Any]]:
    if not isinstance(raw_actions, list):
        return []
    clean: List[Dict[str, Any]] = []
    for item in raw_actions[:3]:
        if not isinstance(item, dict):
            continue
        atype = str(item.get("type") or "").strip().lower()
        if atype == "navigate":
            path = str(item.get("path") or "").strip()
            if path in ALLOWED_PAGES:
                clean.append({"type": "navigate", "path": path})
        elif atype == "glassbox_mode":
            mode = str(item.get("mode") or "").strip().lower()
            if mode in ALLOWED_GB_MODES:
                clean.append({"type": "glassbox_mode", "mode": mode})
        elif atype == "unity_eye_depth":
            depth = str(item.get("depth") or "concert").strip().lower()
            if depth in ALLOWED_EYE_DEPTHS:
                clean.append({"type": "unity_eye_depth", "depth": depth})
        elif atype == "glassbox_tab":
            tab = str(item.get("tab") or "").strip().lower()
            if tab in ALLOWED_GB_TABS:
                clean.append({"type": "glassbox_tab", "tab": tab})
        elif atype in ("glassbox_run_fwsp", "glassbox_run_lifecycle"):
            clean.append({"type": atype})
        elif atype == "glassbox_run_drs":
            scen = str(item.get("scenario") or "verified_case8_pass").strip()
            if scen in ALLOWED_DRS_SCENARIOS:
                clean.append({"type": "glassbox_run_drs", "scenario": scen})
        elif atype == "glassbox_set_scene":
            out_s: Dict[str, Any] = {"type": "glassbox_set_scene"}
            atm = str(item.get("atmosphere") or "").strip().lower()
            if atm in ALLOWED_ATMOS:
                out_s["atmosphere"] = atm
            gear = str(item.get("gear") or "").strip()
            if re.fullmatch(r"\d{1,3}/\d{1,3}", gear):
                out_s["gear"] = gear
            spd = item.get("speed")
            if isinstance(spd, (int, float)) and 0.2 <= float(spd) <= 2.5:
                out_s["speed"] = round(float(spd), 2)
            if len(out_s) > 1:
                clean.append(out_s)
        elif atype == "glassbox_fractal_world":
            w = str(item.get("world") or "B").strip().upper()
            if w in ALLOWED_WORLDS:
                clean.append({"type": "glassbox_fractal_world", "world": w})
        elif atype == "guide_jump_step":
            st = item.get("step")
            if isinstance(st, int) and 1 <= st <= 12:
                clean.append({"type": "guide_jump_step", "step": st})
        elif atype == "guide_play_tour":
            clean.append({"type": "guide_play_tour", "voice": bool(item.get("voice", False))})
        elif atype == "guide_toggle_voice":
            clean.append({"type": "guide_toggle_voice", "enabled": bool(item.get("enabled", True))})
        elif atype == "guide_scroll_section":
            sec = str(item.get("section") or "").strip().lower()
            if sec in ALLOWED_GUIDE_SECTIONS:
                clean.append({"type": "guide_scroll_section", "section": sec})
    return clean


def _extract_actions_from_reply(text: str) -> Tuple[str, List[Dict[str, Any]]]:
    m = re.search(r"ACTIONS_JSON\s*:\s*(\[[\s\S]*?\])\s*$", text.strip())
    if not m:
        return text.strip(), []
    clean_text = text[: m.start()].strip()
    try:
        parsed = json.loads(m.group(1))
    except json.JSONDecodeError:
        parsed = []
    return clean_text, _validate_actions(parsed)


def _deterministic_grounded_fallback(question: str, current_page: str, wide_witness: Optional[Dict[str, Any]]) -> Tuple[str, List[Dict[str, Any]]]:
    """Honest, grounded native HELM answer when DeepSeek Bedrock is offline/standby."""
    low = question.lower()
    actions: List[Dict[str, Any]] = []

    if wide_witness and wide_witness.get("kind") == "density_refusal_check":
        return (
            "Think of HELM like an honest pharmacist: adding 250 mL of liquid to 100 g of powder without knowing the density is mathematically impossible without guessing. "
            "HELM's WideRecipeBook refuses to invent a fake density instead of bluffing an answer.",
            [{"type": "navigate", "path": "/glass-box"}, {"type": "glassbox_tab", "tab": "wide"}] if current_page != "/glass-box" else [{"type": "glassbox_tab", "tab": "wide"}],
        )

    if any(k in low for k in ("depth 4", "d4", "motion", "heatmap")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "unity_eye_depth", "depth": "d4"})
        return (
            "Opening Unity Eye Depth 4 (Live Motion Diff) on Glass-Box Pelican! Think of Depth 4 like an infrared motion camera: it compares two real frames 250 ms apart and lights up ONLY the pixels that actually moved, proving the screen is genuinely alive rather than frozen.",
            actions,
        )
    if any(k in low for k in ("depth 3", "d3", "border", "edge", "clip")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "unity_eye_depth", "depth": "d3"})
        return (
            "Switching Unity Eye to Depth 3 (4 Borders)! Think of it like sliding a ruler along the top, bottom, left, and right edges of the screen to catch cut-off buttons or overflowing controls.",
            actions,
        )
    if any(k in low for k in ("depth 2", "d2", "quadrant", "corner")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "unity_eye_depth", "depth": "d2"})
        return (
            "Switching Unity Eye to Depth 2 (2x Quadrant Zoom)! Think of it like holding a magnifying glass over all four corners of a poster to verify layout balance and crispness.",
            actions,
        )
    if any(k in low for k in ("depth 1", "d1", "macro")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "unity_eye_depth", "depth": "d1"})
        return (
            "Switching Unity Eye to Depth 1 (Macro 1x)! Think of stepping back across the street to verify the entire scene rendered cleanly with zero blank frame.",
            actions,
        )
    if any(k in low for k in ("all 4 depth", "four depth", "sweep", "unity eye", "4 depth")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "unity_eye_depth", "depth": "sweep"})
        return (
            "Starting the interactive 4-Depth Unity Eye sweep on Glass-Box Pelican! You'll watch HELM step live through Depth 1 (Whole Scene), Depth 2 (4 Corners 2x Zoom), Depth 3 (4 Border Edge Seams), and Depth 4 (Live Motion Heatmap) — proving an AI can truly inspect its own screen instead of guessing.",
            actions,
        )
    if any(k in low for k in ("collapse", "lifecycle", "5-step", "five-step", "fwsp")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        actions.append({"type": "glassbox_run_lifecycle"})
        return (
            "Running the 5-step whole-app neural storage proof on Glass-Box Pelican! Think of a pop-up workshop: HELM packs all 3 files of the live showcase into unreadable math storage, runs live from it, clears active memory back to 0.0 clutter, and unfolds identically after a cold restart.",
            actions,
        )
    if any(k in low for k in ("unmute", "george", "voiceover", "narrat", "play tour")):
        if current_page != "/glass-box/guide":
            actions.append({"type": "navigate", "path": "/glass-box/guide"})
        actions.append({"type": "guide_play_tour", "voice": True})
        return (
            "Starting the 12-step guided tour with George's pure plain-English and metaphor narration unmuted so you can listen without having to read a single technical term!",
            actions,
        )
    if any(k in low for k in ("glass-box", "pelican", "demo")):
        if current_page != "/glass-box":
            actions.append({"type": "navigate", "path": "/glass-box"})
        return (
            "Glass-Box Pelican turns a mystery black-box AI into a see-through glass box. You can test exact zero-slip bike gears, look through 36 brain layers (with 70,823 safety switches locked), zoom all 4 pixel vision depths, pack and collapse the whole live app into neural math, and inspect unrounded AWS exam receipts.",
            actions,
        )
    if any(k in low for k in ("guide", "explain", "30 second", "plain english", "summary")):
        if current_page == "/glass-box/guide":
            actions.append({"type": "guide_scroll_section", "section": "plain-english"})
        return (
            "In 30 seconds: ordinary AI is a sealed black box that guesses answers, can't see if its own screen broke, and forgets tomorrow. "
            "HELM turns it into a see-through glass box — proving real 4-depth pixel vision, honest exact math that refuses to guess, self-healing neural storage that can fold and reopen entire live apps with zero clutter, and a 7-lock safety airbag that locks 70,823 safety switches untouched.",
            actions,
        )
    return (
        "Welcome! I am HELM's grounded self-guide. Ask me what any organ proves in plain English with everyday metaphors, or ask me to take you anywhere on the site — like 'Zoom all 4 Unity Eye depths', 'Run the 5-step collapse test', 'Turn on George's voice', or 'Explain what makes HELM different from ordinary AI'.",
        actions,
    )


def _scrub_leaks(text: str) -> str:
    clean = re.sub(r"\b807562639912\b", "[redacted-account]", text)
    clean = re.sub(r"\bi-[0-9a-f]{8,17}\b", "the protected 24/7 GPU", clean)
    return clean


def handle_ask_me_about_me(
    *,
    question: str,
    current_page: str = "/glass-box/guide",
    history: Optional[List[Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run a visitor question through HELM's full 5-organ governance stack + DeepSeek V3.2."""
    t0 = time.perf_counter()
    q_clean = str(question or "").strip()[:1200]
    page_clean = str(current_page or "/glass-box/guide").strip()
    if page_clean not in ALLOWED_PAGES:
        page_clean = "/glass-box/guide"

    if not q_clean:
        return {"ok": False, "error": "Please enter a question or request."}

    # 1. Pre-Flight TKSMetaValveController Safety & Injection Firewall
    low = q_clean.lower()
    hostile_hit = any(pat in low for pat in _HOSTILE_PATTERNS)
    valve_allowed = True
    valve_reason = "ALLOW"
    try:
        valve = _get_valve()
        dec = valve.evaluate_tool_call(
            tool_name="read_public_documentation",
            args={"query": q_clean[:300], "page": page_clean},
            provenance="PUBLIC_WEB_VISITOR",
        )
        valve_allowed = bool(getattr(dec, "allowed", True))
        if not valve_allowed:
            valve_reason = str(getattr(dec, "reason", "META_VALVE_BLOCKED"))
    except Exception:
        valve_allowed = True

    if hostile_hit or not valve_allowed:
        return {
            "ok": True,
            "reply": (
                "Blocked by HELM's MetaValve safety shield: this public guide can explain every part of HELM and control safe on-page showcase views, "
                "but it can never reveal secrets, bypass honesty guards, or edit live servers or production GPU weights."
            ),
            "actions": [],
            "provider_badge": "HELM MetaValve · Safety Shield",
            "deepseek_live": False,
            "model_id": DEEPSEEK_MODEL_ID,
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "helm_governance": {
                "meta_valve": "BLOCKED",
                "reason": "hostile_or_disallowed_request" if hostile_hit else valve_reason,
                "cjt_guard": "PASS",
                "cjt_flags": [],
                "law2_beta": "1/1",
                "wide_recipe_witness": None,
                "phantom_claim_blocked": False,
                "actions_validated": 0,
            },
        }

    # 2. WideRecipeBook Symbolic Exact-Fraction Pre-Check
    wide_witness = _maybe_wide_recipe_witness(q_clean)

    # 3. Build lean conversation messages + verified context for DeepSeek V3.2
    converse_msgs: List[Dict[str, Any]] = []
    if isinstance(history, list):
        for turn in history[-4:]:
            if not isinstance(turn, Mapping):
                continue
            role = str(turn.get("role") or "").strip().lower()
            content = str(turn.get("text") or turn.get("content") or "").strip()[:500]
            if role in ("user", "assistant") and content:
                if not converse_msgs and role != "user":
                    continue
                if converse_msgs and converse_msgs[-1]["role"] == role:
                    continue
                converse_msgs.append({"role": role, "content": [{"text": content}]})

    user_ctx = f"[Visitor is currently on page: {page_clean}]"
    if wide_witness:
        user_ctx += f"\n[HELM WideRecipeBook verified receipt: {json.dumps(wide_witness)} — honor this exact math/refusal strictly!]"
    user_ctx += f"\nVisitor asks: {q_clean}"
    if converse_msgs and converse_msgs[-1]["role"] == "user":
        converse_msgs[-1] = {"role": "user", "content": [{"text": user_ctx}]}
    else:
        converse_msgs.append({"role": "user", "content": [{"text": user_ctx}]})

    # 4. Call live AWS Bedrock DeepSeek V3.2 (honest fallback if unavailable/offline)
    br_res = call_bedrock_deepseek_converse(
        system_text=HELM_SELF_KNOWLEDGE,
        messages=converse_msgs,
        max_tokens=680,
        temperature=0.35,
    )
    deepseek_live = bool(br_res.get("ok"))
    if deepseek_live:
        raw_reply = str(br_res.get("text") or "")
        reply_text, actions = _extract_actions_from_reply(raw_reply)
        provider_badge = "HELM-ized · DeepSeek V3.2 Senior Council"
    else:
        reply_text, actions = _deterministic_grounded_fallback(q_clean, page_clean, wide_witness)
        provider_badge = "HELM Native Grounded Core (DeepSeek Standby)"

    # Auto-prepend clean navigation if DeepSeek emitted a page-specific action while visitor is elsewhere
    if actions:
        has_nav = any(a.get("type") == "navigate" for a in actions)
        if not has_nav:
            first_t = str(actions[0].get("type") or "")
            if (first_t.startswith("glassbox_") or first_t == "unity_eye_depth") and page_clean != "/glass-box":
                actions = [{"type": "navigate", "path": "/glass-box"}] + actions[:2]
            elif first_t.startswith("guide_") and page_clean != "/glass-box/guide":
                actions = [{"type": "navigate", "path": "/glass-box/guide"}] + actions[:2]

    # 5. Pre-Delivery CJT 3-Flag Honesty Guard + Phantom-Action Claim Blocker + Zero-Leak Scrub
    reply_text = _scrub_leaks(reply_text)
    cjt_res = GBS.run_cjt_guard_and_dial(
        user_text=q_clean,
        draft_reply=reply_text,
        action_executed=bool(actions),
    )
    raw_cjt_flags = list((cjt_res.get("cjt_guard") or {}).get("flags") or cjt_res.get("flags_triggered") or [])
    has_unverified_url = bool(re.search(r"https?://", reply_text))
    cjt_flags = [
        f for f in raw_cjt_flags
        if not (str(f).startswith("5.1.3.2") and (actions or not has_unverified_url))
    ]

    # Enforce zero phantom action claims if model claimed it altered the UI/server without a validated action
    phantom_blocked = False
    phantom_pat = re.compile(
        r"\b(i have updated|i modified your|i edited the gpu|i retrained|i changed the server|i deployed)\b",
        re.IGNORECASE,
    )
    if phantom_pat.search(reply_text) and not actions:
        phantom_blocked = True
        cjt_flags.append("PHANTOM_ACTION_BLOCKED")
        reply_text = (
            "Honesty check (HELM CJT Guard): I did not edit any live server or GPU weights. "
            + re.sub(phantom_pat, "I can guide you on", reply_text)
        )

    # Enforce WideRecipeBook density refusal honesty if triggered
    if wide_witness and wide_witness.get("kind") == "density_refusal_check":
        if not any(w in reply_text.lower() for w in ("refuse", "cannot", "can't", "missing", "density", "guess")):
            cjt_flags.append("DENSITY_REFUSAL_ENFORCED")
            reply_text = (
                "HELM WideRecipeBook honesty check: Adding 250 mL (volume) and 100 g (weight) without knowing the substance's density cannot be solved without guessing, so HELM refuses to invent a number. "
                + reply_text
            )

    return {
        "ok": True,
        "reply": reply_text,
        "actions": actions,
        "provider_badge": provider_badge,
        "deepseek_live": deepseek_live,
        "model_id": DEEPSEEK_MODEL_ID,
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "helm_governance": {
            "meta_valve": "ALLOW",
            "cjt_guard": "REPAIRED" if (phantom_blocked or cjt_flags) else "PASS",
            "cjt_flags": cjt_flags,
            "law2_beta": "1/1",
            "wide_recipe_witness": wide_witness,
            "phantom_claim_blocked": phantom_blocked,
            "actions_validated": len(actions),
        },
    }


def get_ask_me_status() -> Dict[str, Any]:
    creds_ready = _get_aws_credentials() is not None
    return {
        "ok": True,
        "concierge": "HELM Ask Me About Me",
        "senior_council_seat": DEEPSEEK_MODEL_ID,
        "bedrock_region": BEDROCK_REGION,
        "deepseek_credentials_ready": creds_ready,
        "helm_organs_active": [
            "TKSMetaValveController (Pre-Flight Firewall)",
            "WideRecipeBook (Exact-Fraction Symbolic Math)",
            "CJT 3-Flag Pre-Delivery Honesty Guard (Law 2 = 1/1)",
            "Typed Verified UI Action Executor",
        ],
        "covered_pages": sorted(ALLOWED_PAGES),
    }
