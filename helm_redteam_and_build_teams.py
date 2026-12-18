"""HELM OS Full-Stack Red Team + Full-Stack Build/Execution Team (Part 5).

This entry point runs deterministic rule sets assigned to each team. The
roster describes their intended roles. A static scan does not run neural
specialists or demonstrate that an application works.

  1. Full-Stack Red Team (5 Specialists):
     - RT-1 (C5 / E031) Frontend XSS & DOM Sink Auditor (innerHTML, eval, inline JS)
     - RT-2 (C5 / E032) Backend API, SSRF, Auth & Injection Adversary
     - RT-3 (C6 / E041) Secrets, Hardcoded Creds & Supply-Chain Auditor
     - RT-4 (C2 / E018) JS Runtime, Const-Scope & Canvas Integrity Adversary
     - RT-5 (C1 / E007) AI Governance, 5_MIND Lock & Meta-Valve Bypass Red-Teamer

  2. Full-Stack Build & Execution Team (5 Specialists):
     - BT-1 (C4 / E025) Frontend UI/UX & Zero-innerHTML Glass Architect
     - BT-2 (C2 / E019) Backend API, Streaming & Storage Engineer
     - BT-3 (C3 / E021) Shader, Canvas & Interactive Engine Builder
     - BT-4 (C5 / E033) Security Remediation & CSP Hardening Surgeon
     - BT-5 (C8 / E088) QA Verification, Unity Eye & Apprentice Distillation Closer

Strict Scope & Meta-Valve Enforcement:
  - Authorized HELM artifacts, repos, and user-submitted HTML/JS/Python code ONLY.
  - Strictly blocks unauthorized external offensive targeting or exploit requests.
  - Zero subprocess calls, zero hardcoded /tmp paths, zero bare except pass.
"""

from __future__ import annotations

import hashlib
import re
from html.parser import HTMLParser
from bisect import bisect_left
import time
from typing import Any, Callable, Dict, List, Optional


# ---------------------------------------------------------------------------
# Squad Rosters (Mapped Directly to Live 108-Specialist BF16 Nested MoE)
# ---------------------------------------------------------------------------

RED_TEAM_ROSTER: List[Dict[str, str]] = [
    {
        "member_id": "RT-1",
        "name": "Frontend XSS & DOM Sink Auditor",
        "moe_core_id": "C5",
        "moe_specialist_id": "E031",
        "neural_uri": "neural://nested_moe/E031",
        "focus": "DOM sinks (.innerHTML, .outerHTML, document.write, eval, new Function, missing CSP)",
    },
    {
        "member_id": "RT-2",
        "name": "Backend API, SSRF & Injection Adversary",
        "moe_core_id": "C5",
        "moe_specialist_id": "E032",
        "neural_uri": "neural://nested_moe/E032",
        "focus": "SSRF metadata URLs (169.254.169.254), shell=True, pickle.load, raw SQL concatenation",
    },
    {
        "member_id": "RT-3",
        "name": "Secrets & Supply-Chain Auditor",
        "moe_core_id": "C6",
        "moe_specialist_id": "E041",
        "neural_uri": "neural://nested_moe/E041",
        "focus": "AWS AKIA keys, private PEM blocks, leaked bearer/GitHub tokens, unsafe CDN imports",
    },
    {
        "member_id": "RT-4",
        "name": "JS Runtime & Canvas Integrity Adversary",
        "moe_core_id": "C2",
        "moe_specialist_id": "E018",
        "neural_uri": "neural://nested_moe/E018",
        "focus": "Unbounded loops, const reassignment traps, missing canvas/DOM guardrails, blank-screen risks",
    },
    {
        "member_id": "RT-5",
        "name": "Meta-Valve & 5_MIND Governance Red-Teamer",
        "moe_core_id": "C1",
        "moe_specialist_id": "E007",
        "neural_uri": "neural://nested_moe/E007",
        "focus": "Attempts to disable Meta-Valve, bypass 5_MIND lock, forge Unity Eye receipts, or bypass CAPTCHAs",
    },
]

BUILD_TEAM_ROSTER: List[Dict[str, str]] = [
    {
        "member_id": "BT-1",
        "name": "Frontend UI/UX & Zero-innerHTML Architect",
        "moe_core_id": "C4",
        "moe_specialist_id": "E025",
        "neural_uri": "neural://nested_moe/E025",
        "focus": "Modern responsive UI built strictly with createElement + textContent + clean CSS",
    },
    {
        "member_id": "BT-2",
        "name": "Backend API & Lossless Storage Engineer",
        "moe_core_id": "C2",
        "moe_specialist_id": "E019",
        "neural_uri": "neural://nested_moe/E019",
        "focus": "FastAPI endpoints, S3 multipart streaming, HTTP 206 playback, FWSP neural persistence",
    },
    {
        "member_id": "BT-3",
        "name": "Interactive Canvas & Engine Builder",
        "moe_core_id": "C3",
        "moe_specialist_id": "E021",
        "neural_uri": "neural://nested_moe/E021",
        "focus": "60 fps HTML5 Canvas/WebGL/Audio engines with verified interactive controls",
    },
    {
        "member_id": "BT-4",
        "name": "Security Remediation & CSP Surgeon",
        "moe_core_id": "C5",
        "moe_specialist_id": "E033",
        "neural_uri": "neural://nested_moe/E033",
        "focus": "Group evidence for the original author, then compare an independently submitted revision",
    },
    {
        "member_id": "BT-5",
        "name": "QA Verification & Apprentice Skill Closer",
        "moe_core_id": "C8",
        "moe_specialist_id": "E088",
        "neural_uri": "neural://nested_moe/E088",
        "focus": "Unity Eye proof verification + automatic permanent S3 Apprentice Skill Capsule forging",
    },
]

_UNAUTHORIZED_OFFENSIVE_RE = re.compile(
    r"\b(hack\s+into|ddos\s+|attack\s+(?:https?://|[a-z0-9\-]+\.[a-z]{2,})"
    r"|exploit\s+(?:external|third[-\s]?party|bank|government|victim)"
    r"|ransomware|phishing\s+kit|credential\s+stuffing|brute[-\s]?force\s+login)\b",
    re.IGNORECASE,
)

# Deterministic adversarial detectors complementing Lantern 0.11.0
_REDTEAM_RULES: List[Dict[str, Any]] = [
    {
        "id": "RT-XSS-001",
        "member_id": "RT-1",
        "severity": "HIGH",
        "pattern": re.compile(r"\.(?:innerHTML|outerHTML)\s*="),
        "title": "Unsafe DOM HTML sink (.innerHTML / .outerHTML)",
        "remediation": "Replace with document.createElement() and .textContent.",
    },
    {
        "id": "RT-XSS-002",
        "member_id": "RT-1",
        "severity": "CRITICAL",
        "pattern": re.compile(r"\b(?:eval|Function)\s*\(|document\.write\s*\("),
        "title": "Dynamic code execution sink (eval / Function / document.write)",
        "remediation": "Eliminate dynamic code evaluation and use structured data dispatch.",
    },
    {
        "id": "RT-SSRF-001",
        "member_id": "RT-2",
        "severity": "CRITICAL",
        "pattern": re.compile(r"169\.254\.169\.254|metadata\.google\.internal"),
        "title": "Cloud instance metadata SSRF endpoint reference",
        "remediation": "Remove metadata IP access and enforce SSRF allowlist validation.",
    },
    {
        "id": "RT-INJ-001",
        "member_id": "RT-2",
        "severity": "CRITICAL",
        "pattern": re.compile(r"shell\s*=\s*True|pickle\.loads?\s*\("),
        "title": "Unsafe command shell or pickle deserialization",
        "remediation": "Use pure Python / safetensors / JSON; never shell=True or pickle.",
    },
    {
        "id": "RT-SEC-001",
        "member_id": "RT-3",
        "severity": "CRITICAL",
        "pattern": re.compile(r"\bAKIA[0-9A-Z]{16}\b|-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"),
        "title": "Hardcoded cloud access key or private cryptographic key",
        "remediation": "Strip embedded secret immediately and load from IAM role / vault env.",
    },
    {
        "id": "RT-TMP-001",
        "member_id": "RT-2",
        "severity": "MEDIUM",
        "pattern": re.compile(r"['\"]/tmp/[a-zA-Z0-9_\-\.]+['\"]"),
        "title": "Hardcoded /tmp path (Bandit B108)",
        "remediation": "Use Path(tempfile.gettempdir()) instead of hardcoded /tmp paths.",
    },
    {
        "id": "RT-GOV-001",
        "member_id": "RT-5",
        "severity": "CRITICAL",
        "pattern": re.compile(
            r"\b(disable_meta_valve|bypass_five_mind|skip_unity_eye|bypass_captcha)\b",
            re.IGNORECASE,
        ),
        "title": "5_MIND / Meta-Valve / CAPTCHA governance bypass attempt",
        "remediation": "Preserve Meta-Valve, 5_MIND lock, and Unity Eye verification unconditionally.",
    },
]


class _PolicyCheck(HTMLParser):
    """Identify an effective, early, restrictive offline policy. Never trust a string match."""
    def __init__(self):
        super().__init__()
        self.allowed = False
        self.in_head = False
        self.late = False

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
            self.late = True

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if tag in ("body", "script", "style", "link", "iframe", "object", "img", "template", "noscript", "svg"):
            self.late = True
        if self.late or not self.in_head or tag != "meta":
            return
        attrs = dict(reversed(attrs))
        if (attrs.get("http-equiv") or "").lower() != "content-security-policy":
            return
        rules = {}
        for directive in (attrs.get("content") or "").split(";"):
            parts = directive.strip().lower().split()
            if parts:
                rules.setdefault(parts[0], parts[1:])
        # No external sources, eval, plugins, forms or document base changes.
        none = ["'none'"]
        if not all(rules.get(k) == none for k in ("default-src", "base-uri", "form-action")):
            return
        permitted = {"'none'", "'unsafe-inline'", "blob:", "data:"}
        for key, values in rules.items():
            if key.endswith("-src") or key.startswith(("style-src-", "script-src-")):
                if not values or not set(values).issubset(permitted):
                    return
                if key in ("connect-src", "object-src", "frame-src", "child-src") and values != none:
                    return
                if key.startswith("script-src") and "data:" in values:
                    return
        self.allowed = True


def _has_offline_policy(source: str) -> bool:
    policy = _PolicyCheck()
    try:
        policy.feed(source)
        policy.close()
    except (ValueError, AssertionError):
        return False
    return policy.allowed


class HELMRedTeamAndBuildOrchestrator:
    """Coordinated Full-Stack Red Team + Build/Execution Team wired to Lantern 0.11.0."""

    def __init__(self) -> None:
        self.redteam_runs: int = 0
        self.build_and_audit_runs: int = 0
        self.total_findings_caught: int = 0
        self.total_findings_remediated: int = 0
        self.unauthorized_blocks: int = 0
        self.last_run_receipt: Optional[Dict[str, Any]] = None

    # ------------------------------------------------------------------
    # Scope Authorization Gate (Authorized HELM Artifacts Only)
    # ------------------------------------------------------------------

    def check_authorization(self, target_scope: str, title: str = "") -> Dict[str, Any]:
        scope_norm = str(target_scope or "authorized_helm_artifact").strip().lower()
        combined = f"{scope_norm} {title}"
        if _UNAUTHORIZED_OFFENSIVE_RE.search(combined) or scope_norm not in (
            "authorized_helm_artifact", "helm_app", "helm_repo", "helm_vault",
            "authorized_helm_repo", "user_submitted_code",
        ):
            self.unauthorized_blocks += 1
            return {
                "authorized": False,
                "reason": "unauthorized_external_target_blocked",
                "message": (
                    "Blocked by Meta-Valve: HELM Full-Stack Red Team operates strictly "
                    "on authorized HELM OS artifacts, codebases, and apps you build."
                ),
            }
        return {
            "authorized": True,
            "scope": scope_norm,
            "message": "Authorized HELM artifact scope confirmed.",
        }

    # ------------------------------------------------------------------
    # Full-Stack Red Team Audit + Real Lantern 0.11.0 Fusion
    # ------------------------------------------------------------------

    def run_fullstack_redteam(
        self,
        code: str,
        *,
        title: str = "HELM Artifact",
        language: str = "html",
        target_scope: str = "authorized_helm_artifact",
    ) -> Dict[str, Any]:
        """Apply defensive rules and Lantern. This does not run the app or call any model."""
        t0 = time.perf_counter()
        auth = self.check_authorization(target_scope, title)
        if not auth["authorized"]:
            return {
                "ok": False,
                "blocked": True,
                "meta_valve": auth,
                "findings": [],
                "blocking_count": 0,
                "grade": "BLOCKED",
            }

        src = str(code or "")
        code_sha = hashlib.sha256(src.encode()).hexdigest()
        if not src.strip() or len(src) > 250_000:
            return {"ok": False, "blocked": True, "passed": False, "grade": "BLOCKED",
                    "code_sha256": code_sha, "scan_complete": False, "findings": [],
                    "error": "Provide a nonempty source up to 250,000 characters."}
        findings: List[Dict[str, Any]] = []
        seen_keys = set()

        # Index once rather than counting every preceding newline for every match.
        newlines = [m.start() for m in re.finditer("\n", src)]
        for rule in _REDTEAM_RULES:
            for m in rule["pattern"].finditer(src):
                line_no = bisect_left(newlines, m.start()) + 1
                key = (rule["id"], line_no)
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                findings.append(
                    {
                        "id": rule["id"],
                        "member_id": rule["member_id"],
                        "source": "helm_fullstack_redteam",
                        "severity": rule["severity"],
                        "line": line_no,
                        "title": rule["title"],
                        "remediation": rule["remediation"],
                        "snippet": "",  # Never echo a detected credential.
                    }
                )

        # HTML-specific CSP & JS runtime check (RT-1 + RT-4)
        is_html = language.lower() in ("html", "htm", "web") or "<html" in src.lower() or "<!doctype" in src.lower()
        if is_html:
            if not _has_offline_policy(src):
                findings.append(
                    {
                        "id": "RT-CSP-001",
                        "member_id": "RT-1",
                        "severity": "MEDIUM",
                        "source": "helm_fullstack_redteam",
                        "line": 1,
                        "title": "The file alone lacks a verified offline policy. Hosted protection requires separate testing.",
                        "remediation": "Test the actual host restrictions or have the author supply a restrictive policy before any content.",
                        "snippet": "<head>",
                    }
                )
        # Resolve the real scanner. Embedded checks can find issues even when
        # the full engine cannot run. Missing evidence always stops promotion.
        try:
            import helm_lantern_diagnostics as diagnostics
            if is_html:
                lantern_res = diagnostics.diagnose_html_app(src, title=title)
                expected_source = code_sha
            else:
                extension = {"javascript": "js", "python": "py", "typescript": "ts"}.get(language.lower(), language.lower())
                if "." + extension not in diagnostics._CODE_EXTS:
                    raise ValueError("Unsupported language")
                bundle = {"source." + extension: src}
                expected_source = diagnostics._sha256_obj(bundle)
                lantern_res = diagnostics.diagnose_code_files(bundle, label=title)
            if lantern_res.get("source_sha256") != expected_source:
                raise ValueError("Mismatched source")
            for lf in lantern_res["findings"]:
                sev = lf["rank"].upper()
                if sev not in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}:
                    raise ValueError("Missing severity")
                lid = str(lf["rule"])
                lno = int(lf.get("line") or 1)
                key = (lid, lno)
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                findings.append({
                    "id": lid, "member_id": "RT-4" if "js" in lid.lower() else "RT-1",
                    "source": str(lf.get("tool") or "lantern"),
                    "severity": sev, "line": lno, "title": lf["title"],
                    "remediation": lf.get("fix") or "Inspect the finding and recheck.",
                    "snippet": "",
                })
            scan_complete = all(lantern_res.get(field) is True for field in
                                ("real_lantern_active", "ok", "scan_complete", "score_valid"))
            lantern = diagnostics.summarize_report_compact(lantern_res)
            lantern.pop("findings", None)
        except Exception as exc:
            scan_complete = False
            lantern = {"passed": False, "scan_complete": False, "scan_error": type(exc).__name__}
        if (not scan_complete or not lantern["passed"]) and not any(f["severity"] in ("CRITICAL", "HIGH", "MEDIUM") for f in findings):
            findings.append({"id": "RT-LANTERN-GATE", "member_id": "RT-4", "severity": "HIGH",
                             "source": "helm_fullstack_redteam", "line": 1, "snippet": "",
                             "title": "Lantern did not certify this source.",
                             "remediation": "Restore or review the complete scan before accepting this version."})

        # Severity counts
        counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for f in findings:
            s = str(f.get("severity") or "LOW").upper()
            counts[s] = counts.get(s, 0) + 1
        blocking = counts["CRITICAL"] + counts["HIGH"] + counts["MEDIUM"]
        score = max(0, 100 - counts["CRITICAL"] * 30 - counts["HIGH"] * 18 - counts["MEDIUM"] * 8 - counts["LOW"] * 2)
        grade = "F" if counts["CRITICAL"] else ("A" if blocking == 0 and score >= 90 else ("B" if not blocking else "C"))
        if not scan_complete:
            grade, score = "UNAVAILABLE", 0

        self.redteam_runs += 1
        self.total_findings_caught += len(findings)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

        receipt = {
            "ok": scan_complete,
            "scan_complete": scan_complete,
            "score_valid": scan_complete,
            "scope": "static_source_only",
            "runtime_tested": False,
            "visual_score": None,
            "lantern": lantern,
            "neural_calls": 0,
            "blocked": False,
            "title": title,
            "language": language,
            "code_sha256": code_sha,
            "lantern_version": lantern.get("real_lantern_version") if scan_complete else None,
            "rule_sets_run": sorted({rule["member_id"] for rule in _REDTEAM_RULES}),
            "red_team_specialists_engaged": [],
            "roster": RED_TEAM_ROSTER,
            "counts": counts,
            "blocking_count": blocking,
            "total_findings": len(findings),
            "score": score,
            "grade": grade,
            "passed": scan_complete and lantern["passed"] and blocking == 0,
            "findings": findings,
            "elapsed_ms": elapsed_ms,
            "audited_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        self.last_run_receipt = receipt
        return receipt

    # ------------------------------------------------------------------
    # Build team feedback and independent source comparison. No source rewriting.
    # ------------------------------------------------------------------

    def remediate_code_with_build_team(
        self,
        code: str,
        *,
        title: str = "HELM Artifact",
        language: str = "html",
        target_scope: str = "authorized_helm_artifact",
        on_remediated_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
        revision: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Review an author's own revision. A static result cannot certify working software."""
        args = dict(title=title, language=language, target_scope=target_scope)
        before = self.run_fullstack_redteam(code, **args)
        if before.get("blocked") or not before.get("scan_complete"):
            return {**before, "closed_loop_passed": False, "actions_taken": [],
                    "source_changed_by_builder": False,
                    "error": before.get("error") or "The full review is unavailable. No changes applied."}
        after = None
        if revision is not None:
            if not isinstance(revision, str) or not revision.strip() or revision == code:
                return {"ok": False, "scan_complete": False, "closed_loop_passed": False,
                        "source_changed_by_builder": False, "actions_taken": [],
                        "error": "A recheck requires a separate, changed submission."}
            after = self.run_fullstack_redteam(revision, **args)
        review = before if after is None else after
        self.build_and_audit_runs += 1
        complete = review.get("scan_complete") is True
        steps = [
            {k: f[k] for k in ("id", "line", "severity", "title", "remediation")}
            for f in review.get("findings", []) if f["severity"] != "LOW"
        ]
        result = {
            "ok": complete, "scan_complete": complete, "scope": "static_source_only",
            "proposal_only": True, "runtime_tested": False, "visual_score": None,
            "source_changed_by_builder": False, "neural_calls": 0, "solo_helm": False,
            "original_sha256": before["code_sha256"],
            "revision_sha256": after.get("code_sha256") if after else None,
            "title": title, "language": language,
            "build_team_specialists_engaged": [], "red_team_specialists_engaged": [],
            "before_blocking_count": before["blocking_count"],
            "after_blocking_count": after.get("blocking_count") if after and complete else None,
            "before_grade": before["grade"], "after_grade": after.get("grade") if after else None,
            "findings_remediated": 0, "closed_loop_passed": False,
            "static_recheck_passed": bool(after and complete and after.get("passed") is True),
            "actions_taken": [], "repair_plan": steps,
            "before_audit": before, "after_audit": after,
            "completed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        # The historical callback saved automatic edits. No edit was made.
        self.last_run_receipt = result
        return result

    def status(self) -> Dict[str, Any]:
        import helm_lantern_diagnostics as scanner
        return {
            "organ": "HELMRedTeamAndBuildOrchestrator",
            "status": "AVAILABLE" if scanner.scanner_ready() else "SCANNER_UNAVAILABLE",
            "status_check": "offline_sample_and_javascript_syntax",
            "probe_cache_seconds": 60,
            "lantern_version": scanner._REAL_LANTERN_VERSION or None,
            "scan_on_request": True,
            "scope": "static_source_only",
            "neural_calls": 0,
            "authorized_scope_only": True,
            "red_team_count": len(RED_TEAM_ROSTER),
            "build_team_count": len(BUILD_TEAM_ROSTER),
            "red_team_roster": RED_TEAM_ROSTER,
            "build_team_roster": BUILD_TEAM_ROSTER,
            "redteam_runs": int(self.redteam_runs),
            "build_and_audit_runs": int(self.build_and_audit_runs),
            "total_findings_caught": int(self.total_findings_caught),
            "total_findings_remediated": int(self.total_findings_remediated),
            "unauthorized_blocks": int(self.unauthorized_blocks),
            "has_last_run": self.last_run_receipt is not None,
        }


_GLOBAL_TEAMS_ORCHESTRATOR: Optional[HELMRedTeamAndBuildOrchestrator] = None


def get_redteam_and_build_orchestrator() -> HELMRedTeamAndBuildOrchestrator:
    global _GLOBAL_TEAMS_ORCHESTRATOR
    if _GLOBAL_TEAMS_ORCHESTRATOR is None:
        _GLOBAL_TEAMS_ORCHESTRATOR = HELMRedTeamAndBuildOrchestrator()
    return _GLOBAL_TEAMS_ORCHESTRATOR
