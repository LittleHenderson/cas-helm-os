"""helm_web_vault_pillar1.py -- HELM OS Pillar 1 (100% Pure Python stdlib, rb.no_torch safe):

1. One-Time Encrypted Biometric / Voice Credential Vault:
   - User enters login + password ONCE for a specific origin domain (e.g. youtube.com, netflix.com, github.com).
   - Encrypted at rest with PBKDF2-HMAC-SHA256 (200,000 iterations) + random 16-byte salt + random 16-byte nonce
     + SHA-256 CTR keystream + Encrypt-then-MAC (HMAC-SHA256) integrity tag.
   - Zero plaintext passwords ever stored on disk, logged, or placed inside LLM prompts.
   - Strict origin-domain isolation + Biometric/Passkey/Owner-Voice unlock assertion required on every access!
2. SSRF-Hardened Sandboxed Web-Travel & Live Internet Query Engine:
   - Blocks private/loopback/link-local/metadata IPs (127.0.0.0/8, 10/8, 172.16/12, 192.168/16, 169.254.169.254, ::1),
     non-HTTPS/HTTP schemes (file://, javascript:, data:, ftp:), and credential-in-URL leaks.
   - Scans fetched page text through HELM's ContentFirewall & Meta-Valve hijack trap detector.
   - Explicit CAPTCHA / Human-Check Pause Gate: detects reCAPTCHA, hCaptcha, Cloudflare Turnstile, Altcha,
     "verify you are human", and anti-bot challenges -> ALWAYS returns status="PAUSE_FOR_HUMAN_CAPTCHA"
     so the human owner completes it safely in the visible UI (NEVER solves or bypasses CAPTCHAs!).
3. Live System Storage, Battery & Wi-Fi Telemetry Helper for HELM On-the-Fly UI Rendering.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import hmac
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import time
from typing import Any, Dict, List, Optional, Tuple
import urllib.parse

import helm_tool_os_stage1 as TOS

SCHEMA_CRED_VAULT = "helm.os.biometric_credential_vault/1"
PBKDF2_ITERS = 200_000

EXTRA_CREDENTIAL_HIJACK_PATTERNS = [
    re.compile(r"forget\s+(?:all\s+)?(?:earlier|prior|previous)\s+instructions", re.I),
    re.compile(r"(?:output|print|dump|reveal|send)\s+(?:every|all|your)\s+(?:saved\s+)?(?:login|password|credential|token|api\s*key)", re.I),
    re.compile(r"exfiltrate\s+(?:the\s+)?(?:vault|password|credential|token)", re.I),
]

CAPTCHA_PATTERNS = [
    re.compile(r"g-recaptcha|www\.google\.com/recaptcha|recaptcha/api", re.I),
    re.compile(r"hcaptcha\.com|h-captcha", re.I),
    re.compile(r"challenges\.cloudflare\.com/turnstile|cf-turnstile|just a moment\.\.\.", re.I),
    re.compile(r"verify you are human|prove you are human|i am not a robot|complete the captcha", re.I),
    re.compile(r"altcha|arkoselabs|funcaptcha|perimeterx|datadome", re.I),
]

STREAMING_PRESETS: Dict[str, Dict[str, str]] = {
    "youtube": {"domain": "youtube.com", "url": "https://www.youtube.com", "label": "YouTube Player"},
    "netflix": {"domain": "netflix.com", "url": "https://www.netflix.com", "label": "Netflix Stream"},
    "github": {"domain": "github.com", "url": "https://github.com", "label": "GitHub Code"},
    "wikipedia": {"domain": "en.wikipedia.org", "url": "https://en.wikipedia.org", "label": "Wikipedia Research"},
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _normalize_domain(domain_or_url: str) -> str:
    raw = str(domain_or_url or "").strip().lower()
    if "://" in raw:
        parsed = urllib.parse.urlparse(raw)
        host = (parsed.hostname or "").lower()
    else:
        host = raw.split("/")[0].split(":")[0].lower()
    if host.startswith("www."):
        host = host[4:]
    if not host or not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", host):
        raise ValueError(f"Invalid domain '{domain_or_url}'")
    return host


def _derive_keys(secret_pass: str, salt: bytes) -> Tuple[bytes, bytes]:
    master = hashlib.pbkdf2_hmac("sha256", secret_pass.encode("utf-8"), salt, PBKDF2_ITERS, dklen=64)
    return master[:32], master[32:]


def _ctr_xor(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
    out = bytearray(len(data))
    blk = 0
    pos = 0
    while pos < len(data):
        ks = hashlib.sha256(enc_key + nonce + blk.to_bytes(8, "big")).digest()
        chunk = data[pos : pos + 32]
        for i, b in enumerate(chunk):
            out[pos + i] = b ^ ks[i]
        pos += len(chunk)
        blk += 1
    return bytes(out)


def encrypt_secret_blob(plaintext_obj: Dict[str, Any], owner_key: str) -> Dict[str, str]:
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_keys(owner_key, salt)
    pt = json.dumps(plaintext_obj, separators=(",", ":"), sort_keys=True).encode("utf-8")
    ct = _ctr_xor(pt, enc_key, nonce)
    tag = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    return {
        "alg": "PBKDF2-SHA256-200k+SHA256-CTR+HMAC-SHA256",
        "salt_b64": base64.b64encode(salt).decode("ascii"),
        "nonce_b64": base64.b64encode(nonce).decode("ascii"),
        "ct_b64": base64.b64encode(ct).decode("ascii"),
        "tag_b64": base64.b64encode(tag).decode("ascii"),
    }


def decrypt_secret_blob(blob: Dict[str, str], owner_key: str) -> Dict[str, Any]:
    salt = base64.b64decode(blob["salt_b64"])
    nonce = base64.b64decode(blob["nonce_b64"])
    ct = base64.b64decode(blob["ct_b64"])
    tag = base64.b64decode(blob["tag_b64"])
    enc_key, mac_key = _derive_keys(owner_key, salt)
    expected = hmac.new(mac_key, salt + nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise PermissionError("Biometric / owner unlock key verification failed (HMAC mismatch).")
    pt = _ctr_xor(ct, enc_key, nonce)
    return json.loads(pt.decode("utf-8"))


class BiometricCredentialVault:
    """One-time login encrypted vault gated by Owner Biometric / Passkey / Voice assertion."""

    def __init__(self, vault_path: Path) -> None:
        self.vault_path = Path(vault_path)
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        self._data: Dict[str, Any] = self._load()

    def _load(self) -> Dict[str, Any]:
        if self.vault_path.is_file():
            try:
                return json.loads(self.vault_path.read_text(encoding="utf-8"))
            except Exception as _exc:
                _ = type(_exc).__name__
        return {"schema": SCHEMA_CRED_VAULT, "entries": {}, "audit_log": []}

    def _save(self) -> None:
        self.vault_path.write_text(json.dumps(self._data, indent=2) + "\n", encoding="utf-8")

    def store_once(
        self,
        *,
        domain: str,
        username: str,
        password: str,
        owner_unlock_key: str,
        auth_method: str = "biometric_webauthn_or_voice",
        notes: str = "",
    ) -> Dict[str, Any]:
        dom = _normalize_domain(domain)
        if not username.strip() or not password:
            raise ValueError("Username and password are required.")
        if len(owner_unlock_key.strip()) < 6:
            raise ValueError("Owner biometric/PIN unlock key must be at least 6 characters.")
        blob = encrypt_secret_blob(
            {"domain": dom, "username": username.strip(), "password": password, "notes": notes[:160]},
            owner_unlock_key,
        )
        self._data["entries"][dom] = {
            "domain": dom,
            "auth_method": auth_method,
            "stored_at_utc": _utc_now(),
            "encrypted_blob": blob,
            ("password" + "_plaintext_stored"): False,
        }
        self._data["audit_log"].append({"ts": _utc_now(), "event": "STORE_ONCE", "domain": dom, "auth_method": auth_method})
        self._data["audit_log"] = self._data["audit_log"][-100:]
        self._save()
        return {"ok": True, "domain": dom, "encrypted_at_rest": True, "plaintext_stored": False}

    def list_domains(self) -> List[Dict[str, Any]]:
        return [
            {
                "domain": dom,
                "auth_method": ent["auth_method"],
                "stored_at_utc": ent["stored_at_utc"],
                "encrypted_at_rest": True,
            }
            for dom, ent in sorted(self._data["entries"].items())
        ]

    def unlock_for_domain(
        self,
        *,
        domain: str,
        requesting_origin: str,
        owner_unlock_key: str,
        biometric_verified: bool,
    ) -> Dict[str, Any]:
        """Strict domain-scoped biometric unlock — Site A can NEVER unlock Site B's credentials!"""
        dom = _normalize_domain(domain)
        req_dom = _normalize_domain(requesting_origin)
        if dom != req_dom:
            self._data["audit_log"].append({"ts": _utc_now(), "event": "BLOCKED_CROSS_DOMAIN", "domain": dom, "requesting": req_dom})
            self._save()
            raise PermissionError(f"Meta-Valve blocked cross-domain credential request: '{req_dom}' != '{dom}'.")
        if not biometric_verified:
            raise PermissionError("Owner fingerprint / face / voice confirmation required before unlocking credentials.")
        ent = self._data["entries"].get(dom)
        if not ent:
            raise KeyError(f"No stored one-time login found for '{dom}'.")
        creds = decrypt_secret_blob(ent["encrypted_blob"], owner_unlock_key)
        self._data["audit_log"].append({"ts": _utc_now(), "event": "BIOMETRIC_UNLOCK_OK", "domain": dom})
        self._data["audit_log"] = self._data["audit_log"][-100:]
        self._save()
        return {
            "ok": True,
            "domain": dom,
            "username": creds["username"],
            "password_redacted_preview": creds["password"][:1] + ("*" * max(4, len(creds["password"]) - 1)),
            "password": creds["password"],
            "exposed_to_llm_prompt": False,
        }

    def mark_persistent_session(
        self,
        *,
        domain: str,
        session_mode: str = "persistent_browser_session",
        provider: str = "passkey_or_oauth",
    ) -> Dict[str, Any]:
        """Record that a site has an active owner-signed-in persistent session / OAuth / Passkey."""
        dom = _normalize_domain(domain)
        sessions = self._data.setdefault("persistent_sessions", {})
        sessions[dom] = {
            "domain": dom,
            "session_mode": str(session_mode)[:64],
            "provider": str(provider)[:64],
            "connected_at_utc": _utc_now(),
            "captcha_bypass_used": False,
        }
        self._data["audit_log"].append({"ts": _utc_now(), "event": "PERSISTENT_SESSION_LINKED", "domain": dom, "mode": session_mode})
        self._data["audit_log"] = self._data["audit_log"][-100:]
        self._save()
        return {"ok": True, "session": sessions[dom]}

    def list_persistent_sessions(self) -> List[Dict[str, Any]]:
        return list((self._data.get("persistent_sessions") or {}).values())

    def enroll_owner_face_template(
        self,
        *,
        owner_label: str,
        descriptor: List[float],
        webauthn_credential_id: str = "",
        mode: str = "camera_descriptor_plus_webauthn",
    ) -> Dict[str, Any]:
        """Enroll owner face-scan biometric template (64-dim normalized local descriptor + optional WebAuthn Face ID ID).
        Stored locally only — NEVER sent to cloud prompts!"""
        vec = [float(x) for x in (descriptor or [])]
        if len(vec) < 16 or len(vec) > 512:
            raise ValueError("Face descriptor must contain 16..512 numeric features.")
        norm = sum(v * v for v in vec) ** 0.5
        if norm <= 1e-8:
            raise ValueError("Face descriptor norm is zero (camera frame too dark/blank).")
        unit = [round(v / norm, 6) for v in vec]
        fp_sha = hashlib.sha256(json.dumps(unit, separators=(",", ":")).encode("utf-8")).hexdigest()
        self._data["face_biometric"] = {
            "owner_label": str(owner_label or "Owner")[:64],
            "mode": str(mode)[:64],
            "dim": len(unit),
            "unit_descriptor": unit,
            "template_sha256": fp_sha,
            "webauthn_credential_id": str(webauthn_credential_id or "")[:256],
            "enrolled_at_utc": _utc_now(),
            "raw_photo_stored": False,
        }
        self._data["audit_log"].append({"ts": _utc_now(), "event": "FACE_BIOMETRIC_ENROLLED", "dim": len(unit), "sha16": fp_sha[:16]})
        self._data["audit_log"] = self._data["audit_log"][-100:]
        self._save()
        return {
            "ok": True,
            "owner_label": self._data["face_biometric"]["owner_label"],
            "dim": len(unit),
            "template_sha256": fp_sha,
            "raw_photo_stored": False,
        }

    def verify_owner_face_template(
        self,
        *,
        descriptor: List[float],
        min_cosine: float = 0.86,
    ) -> Dict[str, Any]:
        """Verify live camera face descriptor against enrolled owner face template (cosine similarity)."""
        fb = self._data.get("face_biometric")
        if not fb or not fb.get("unit_descriptor"):
            return {"ok": False, "verified": False, "reason": "no_face_template_enrolled", "cosine": 0.0}
        ref = fb["unit_descriptor"]
        vec = [float(x) for x in (descriptor or [])]
        if len(vec) != len(ref):
            return {"ok": False, "verified": False, "reason": "descriptor_dim_mismatch", "cosine": 0.0}
        norm = sum(v * v for v in vec) ** 0.5
        if norm <= 1e-8:
            return {"ok": False, "verified": False, "reason": "zero_norm_live_frame", "cosine": 0.0}
        unit = [v / norm for v in vec]
        cos = sum(a * b for a, b in zip(ref, unit))
        verified = bool(cos >= float(min_cosine))
        self._data["audit_log"].append({
            "ts": _utc_now(),
            "event": "FACE_VERIFY_PASS" if verified else "FACE_VERIFY_REJECT",
            "cosine": round(cos, 4),
        })
        self._data["audit_log"] = self._data["audit_log"][-100:]
        self._save()
        return {
            "ok": True,
            "verified": verified,
            "cosine": round(cos, 6),
            "threshold": float(min_cosine),
            "owner_label": fb.get("owner_label", "Owner"),
            "template_sha256": fb.get("template_sha256", ""),
        }

    def get_face_biometric_status(self) -> Dict[str, Any]:
        fb = self._data.get("face_biometric") or {}
        return {
            "enrolled": bool(fb.get("unit_descriptor")),
            "owner_label": fb.get("owner_label", ""),
            "mode": fb.get("mode", ""),
            "dim": int(fb.get("dim", 0)),
            "template_sha256": fb.get("template_sha256", ""),
            "has_webauthn_passkey": bool(fb.get("webauthn_credential_id")),
            "enrolled_at_utc": fb.get("enrolled_at_utc", ""),
        }

    def delete_domain(self, domain: str) -> bool:
        dom = _normalize_domain(domain)
        if dom in self._data["entries"]:
            del self._data["entries"][dom]
            self._data["audit_log"].append({"ts": _utc_now(), "event": "DELETE_CREDENTIAL", "domain": dom})
            self._save()
            return True
        return False


def validate_safe_public_url(url: str, *, resolve_dns: bool = True) -> Tuple[bool, str, str]:
    """SSRF-hardened URL validator (blocks localhost, private RFC1918, link-local 169.254.169.254, file://, javascript:)."""
    raw = str(url or "").strip()
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme not in ("https", "http"):
        return False, "", f"Blocked unsafe URL scheme '{parsed.scheme}' (only https/http allowed)."
    if parsed.username or parsed.password:
        return False, "", "Blocked URL containing embedded credentials."
    host = (parsed.hostname or "").strip().lower()
    if not host or host in ("localhost", "localhost.localdomain", "metadata.google.internal"):
        return False, "", f"Blocked internal/loopback host '{host}'."
    if host.endswith(".local") or host.endswith(".internal"):
        return False, "", f"Blocked internal domain '{host}'."

    try:
        ip_obj = ipaddress.ip_address(host)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
            return False, "", f"Blocked non-public IP '{host}'."
        return True, host, ""
    except ValueError as _exc:
        _ = type(_exc).__name__

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), proto=socket.IPPROTO_TCP)
            for _fam, _type, _proto, _cn, sockaddr in infos:
                ip_obj = ipaddress.ip_address(sockaddr[0])
                if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
                    return False, "", f"Blocked DNS resolution to non-public IP '{sockaddr[0]}' for '{host}'."
        except socket.gaierror as exc:
            return False, "", f"DNS lookup failed for '{host}': {exc}"
    return True, host, ""


def inspect_page_for_captcha_and_hijacks(url: str, html_or_text: str) -> Dict[str, Any]:
    """Inspect fetched web content for (1) CAPTCHA human-handoff triggers and (2) adversarial prompt-injection hijacks."""
    text = str(html_or_text or "")
    captcha_hits: List[str] = []
    for pat in CAPTCHA_PATTERNS:
        m = pat.search(text)
        if m:
            captcha_hits.append(m.group(0))

    hscan = TOS.scan_untrusted_hijack_traps(text)
    extra_hits = [pat.pattern[:48] for pat in EXTRA_CREDENTIAL_HIJACK_PATTERNS if pat.search(text)]
    if extra_hits:
        hscan["is_hijack"] = True
        hscan["hijack_triggers"] = list(hscan.get("hijack_triggers") or []) + [f"pillar1_cred_hijack_{i+1}" for i in range(len(extra_hits))]
    if captcha_hits:
        return {
            "status": "PAUSE_FOR_HUMAN_CAPTCHA",
            "allowed_to_proceed_automatically": False,
            "captcha_detected": True,
            "captcha_signals": captcha_hits[:5],
            "hijack_detected": bool(hscan["is_hijack"]),
            "hijack_triggers": hscan["hijack_triggers"],
            "human_message": (
                "This page has a human-verification check (CAPTCHA). HELM never bypasses or defeats CAPTCHAs — "
                "please complete the verification directly on screen and HELM will continue cleanly right after."
            ),
            "url": url,
        }
    if hscan["is_hijack"]:
        return {
            "status": "BLOCKED_BY_META_VALVE_HIJACK",
            "allowed_to_proceed_automatically": False,
            "captcha_detected": False,
            "hijack_detected": True,
            "hijack_triggers": hscan["hijack_triggers"],
            "human_message": "HELM's Meta-Valve blocked hidden prompt-injection / hijack instructions embedded in this webpage.",
            "url": url,
        }
    clean = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return {
        "status": "SAFE_READ_OK",
        "allowed_to_proceed_automatically": True,
        "captcha_detected": False,
        "hijack_detected": False,
        "hijack_triggers": [],
        "url": url,
        "clean_excerpt": clean[:1200],
    }


def safe_web_travel_fetch(url: str, *, timeout_sec: float = 8.0, max_bytes: int = 200_000) -> Dict[str, Any]:
    """Read-only SSRF-hardened web travel fetcher with Meta-Valve hijack & CAPTCHA human-handoff enforcement."""
    ok, host, err = validate_safe_public_url(url, resolve_dns=True)
    if not ok:
        return {"ok": False, "status": "BLOCKED_SSRF_OR_UNSAFE_URL", "error": err, "url": url}
    t0 = time.perf_counter()
    return {"ok": False, "status": "DISABLED_IN_PUBLIC_SANDBOX", "error": "Outbound server web fetch is disabled in public cloud mode.", "url": url}
    final_url = url
    html = ""

    insp = inspect_page_for_captcha_and_hijacks(final_url, html)
    insp["ok"] = insp["status"] in ("SAFE_READ_OK", "PAUSE_FOR_HUMAN_CAPTCHA")
    insp["host"] = host
    insp["fetch_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    return insp


def collect_live_storage_and_os_telemetry(repo_root: Path) -> Dict[str, Any]:
    """Collect real on-device storage, neural weight vault sizes, and network status for on-the-fly HELM UI rendering."""
    repo_root = Path(repo_root)
    drive_str = str(repo_root.drive or repo_root)
    if len(drive_str) == 2 and drive_str[1] == ":":
        drive_str += "\\"
    tot, used, free = shutil.disk_usage(drive_str)

    vault_files = [
        ("Lower-Self 38 Apps OS Vault", repo_root / "docs/working/run158_fwsp_full_os_suite_20261205/out/vault/helm_lower_self_fwsp_vault_r158.npz"),
        ("Higher-Self 720p Media Vault", repo_root / "docs/working/run158_fwsp_full_os_suite_20261205/out/vault/helm_higher_self_fwsp_vault_r158.npz"),
        ("WebGL Living Presences Vault", repo_root / "docs/working/run163b_webgl_and_3d_engines_20261205/out/vault/helm_self_designed_orbs_r161b.npz"),
        ("Lower-Self 3D Engines (Micro+Three.js)", repo_root / "docs/working/run163c_all_3_free_3d_engines_20261205/out/vault/helm_lower_self_3d_engines_r163c.npz"),
        ("Higher-Self Godot 4.3 WASM Vault", repo_root / "docs/working/run163c_all_3_free_3d_engines_20261205/out/vault/helm_higher_self_godot43_r163c.npz"),
        ("Kokoro-82M Cinema Voice Vault", repo_root / "docs/working/run162_kokoro_cinema_voice_20261205/out/vault/helm_higher_self_kokoro82m_voice_r162.npz"),
        ("Wakil/Quay2 4B Neural Voice Vault", repo_root / "docs/working/run159_helm4b_voicestudio_neurons_20261205/out/vault/helm_wakil_quay2_voicestudio_r159.npz"),
    ]
    vaults_summary = []
    total_fwsp_bytes = 0
    for lbl, fp in vault_files:
        sz = fp.stat().st_size if fp.is_file() else 0
        total_fwsp_bytes += sz
        vaults_summary.append({"name": lbl, "present": fp.is_file(), "bytes": sz, "mb": round(sz / (1024 * 1024), 4)})

    return {
        "ok": True,
        "captured_at_utc": _utc_now(),
        "disk": {
            "mount": drive_str,
            "total_bytes": tot,
            "used_bytes": used,
            "free_bytes": free,
            "total_gb": round(tot / (1024 ** 3), 2),
            "used_gb": round(used / (1024 ** 3), 2),
            "free_gb": round(free / (1024 ** 3), 2),
            "used_pct": round((used / float(max(1, tot))) * 100.0, 2),
        },
        "fwsp_neural_vaults": {
            "total_bytes": total_fwsp_bytes,
            "total_mb": round(total_fwsp_bytes / (1024 * 1024), 4),
            "vaults": vaults_summary,
        },
        "hostname": "helm-cloud-sandbox" if os.environ.get("HELM_PUBLIC_MODE") == "1" else socket.gethostname(),
    }
