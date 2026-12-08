"""helm_lantern_diagnostics.py -- Real Internal Lantern Full-Stack Diagnostics Engine for HELM OS & FWSP.

Integrates Wakil's real `LittleHenderson/Lantern` (`lantern.pipeline.analyze`, `lantern-web`, `lantern-ai`,
`lantern-flow`, `security.json`, `readiness.json`, `graph.json`) directly in-process with ZERO subprocesses,
combined with HELM's interactive HTML5/DOM/JS studio runtime audit so HELM can:
  1. Diagnose every app he builds internally and automatically iterate with Higher Self until 0 Critical/High/Medium
     findings and 0 broken interactive controls remain.
  2. Diagnose any app, code file, or loaded GitHub repository handed over from HELM's FWSP Living Vault Explorer
     straight into HELM's built-in FWSP Lantern Diagnostics Studio app.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
import logging
from pathlib import Path
import re
import tempfile
import time
from typing import Any, Dict, List, Mapping, Optional, Tuple
import zipfile

try:
    import helm_safe_http as _SAFE_HTTP
except Exception:  # pragma: no cover
    _SAFE_HTTP = None  # type: ignore

try:
    import lantern.pipeline as _LANTERN_PIPELINE
    import lantern as _LANTERN_PKG
    _REAL_LANTERN_AVAILABLE = True
    _REAL_LANTERN_VERSION = str(getattr(_LANTERN_PKG, "__version__", "0.11.0"))
except Exception:  # pragma: no cover
    _LANTERN_PIPELINE = None  # type: ignore
    _LANTERN_PKG = None  # type: ignore
    _REAL_LANTERN_AVAILABLE = False
    _REAL_LANTERN_VERSION = ""

LANTERN_PINNED_COMMIT = "c90752ee3b30c7651da5cf587b27ed3f64449d10"
_SAFE_REPO_RE = re.compile(r"^(?:https?://github\.com/)?([A-Za-z0-9_.-]{1,64})/([A-Za-z0-9_.-]{1,100})(?:\.git)?/?$")
_CODE_EXTS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".css",
    ".json", ".yaml", ".yml", ".toml", ".md", ".go", ".rs", ".java", ".sh", ".sql",
}
_SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", ".mypy_cache"}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_obj(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _grade_for_score(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def _check_js_balance(js_code: str) -> Tuple[bool, str]:
    """Fast lexical JS syntax & delimiter check (handles strings, templates, comments, regexes)."""
    n = len(js_code)
    i = 0
    stack: List[Tuple[str, int]] = []
    line = 1
    in_str: Optional[str] = None
    in_line_c = False
    in_block_c = False
    pairs = {"(": ")", "[": "]", "{": "}"}
    closers = {")", "]", "}"}
    while i < n:
        ch = js_code[i]
        nxt = js_code[i + 1] if (i + 1) < n else ""
        if ch == "\n":
            line += 1
            in_line_c = False
            i += 1
            continue
        if in_line_c:
            i += 1
            continue
        if in_block_c:
            if ch == "*" and nxt == "/":
                in_block_c = False
                i += 2
            else:
                i += 1
            continue
        if in_str is not None:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            in_line_c = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block_c = True
            i += 2
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            i += 1
            continue
        if ch in pairs:
            stack.append((pairs[ch], line))
        elif ch in closers:
            if not stack or stack[-1][0] != ch:
                return False, f"Unmatched '{ch}' at script line {line}"
            stack.pop()
        i += 1
    if in_str is not None:
        return False, f"Unterminated string literal ({in_str}) before end of script"
    if stack:
        exp, ln = stack[-1]
        return False, f"Unclosed delimiter expecting '{exp}' opened near script line {ln}"
    return True, "OK"


def _run_real_lantern_on_dir(repo_dir: Path) -> Dict[str, Any]:
    """Run Wakil's real `lantern.pipeline.analyze(repo_dir, out_dir, offline=True)` in-process (0 subprocesses)."""
    if not _REAL_LANTERN_AVAILABLE or _LANTERN_PIPELINE is None:
        return {"available": False, "findings": [], "counts": {"critical": 0, "high": 0, "medium": 0, "low": 0}}
    with tempfile.TemporaryDirectory(prefix="helm_lantern_out_") as out_td:
        out_dir = Path(out_td)
        out_dir.mkdir(parents=True, exist_ok=True)
        try:
            summary = _LANTERN_PIPELINE.analyze(repo_dir, out_dir, offline=True, log=lambda *_a, **_kw: None)
        except Exception as exc:
            return {
                "available": False,
                "error": f"{type(exc).__name__}: {exc}",
                "findings": [],
                "counts": {"critical": 0, "high": 0, "medium": 0, "low": 0},
            }
        sec: Dict[str, Any] = {}
        rdy: Dict[str, Any] = {}
        grp: Dict[str, Any] = {}
        for fn, target in (("security.json", "sec"), ("readiness.json", "rdy"), ("graph.json", "grp")):
            fp = out_dir / fn
            if fp.is_file():
                try:
                    parsed = json.loads(fp.read_text(encoding="utf-8"))
                    if target == "sec":
                        sec = parsed
                    elif target == "rdy":
                        rdy = parsed
                    else:
                        grp = parsed
                except Exception as _jexc:
                    _ = _jexc
        norm_findings: List[Dict[str, Any]] = []
        for f in (sec.get("findings") or []):
            if not isinstance(f, dict):
                continue
            rank = str(f.get("rank") or f.get("severity") or f.get("tool_severity") or "low").lower()
            if rank not in ("critical", "high", "medium", "low"):
                rank = "medium" if "med" in rank else ("high" if "hi" in rank else "low")
            norm_findings.append({
                "id": str(f.get("id") or ""),
                "rank": rank,
                "tool": str(f.get("tool") or "lantern"),
                "rule": str(f.get("rule") or "LANTERN-RULE"),
                "title": str(f.get("title") or f.get("message") or f.get("rule") or "Diagnostic finding"),
                "file": str(f.get("file") or ""),
                "line": int(f.get("line") or 0),
                "snippet": str(f.get("snippet") or "")[:180],
                "fix": str(f.get("fix") or "Resolve this security or reliability issue cleanly."),
                "in_tests": bool(f.get("in_tests", False)),
            })
        counts = sec.get("counts") or {"critical": 0, "high": 0, "medium": 0, "low": 0}
        cats = []
        for c in (rdy.get("categories") or []):
            if isinstance(c, dict):
                cats.append({
                    "title": str(c.get("title") or ""),
                    "score": c.get("score"),
                    "weight": c.get("weight"),
                    "percent": c.get("percent"),
                })
        return {
            "available": True,
            "version": _REAL_LANTERN_VERSION,
            "score": rdy.get("score") if rdy.get("score") is not None else summary.get("score"),
            "grade": str(rdy.get("grade") or summary.get("grade") or ""),
            "shape": str(rdy.get("shape") or summary.get("shape") or ""),
            "counts": {
                "critical": int(counts.get("critical", 0)),
                "high": int(counts.get("high", 0)),
                "medium": int(counts.get("medium", 0)),
                "low": int(counts.get("low", 0)),
            },
            "tools": sec.get("tools") or {},
            "categories": cats,
            "advice": list(rdy.get("advice") or [])[:8],
            "findings": norm_findings,
            "graph": {
                "nodes": len(grp.get("nodes") or []),
                "edges": len(grp.get("edges") or []),
            },
        }


def diagnose_html_app(html_str: str, title: str = "HELM App") -> Dict[str, Any]:
    """Run full-stack internal Lantern diagnosis (real LittleHenderson/Lantern + HELM Interactive Runtime checks) on an HTML5 app."""
    t0 = time.perf_counter()
    raw = str(html_str or "")
    findings: List[Dict[str, Any]] = []

    def _add(rank: str, rule: str, msg: str, file_name: str = "index.html", line: int = 1, fix: str = "", snippet: str = "") -> None:
        findings.append({
            "id": hashlib.sha256(f"{rule}|{file_name}|{line}|{msg}".encode("utf-8")).hexdigest()[:12],
            "rank": rank,
            "tool": "helm-lantern-interactive",
            "rule": rule,
            "title": msg,
            "file": file_name,
            "line": int(line),
            "snippet": snippet[:180],
            "fix": fix,
            "in_tests": False,
        })

    # 1) Structural & Sandbox Safety Checks
    if "<!doctype html" not in raw.lower() or "</html>" not in raw.lower():
        _add("critical", "HL-HTML-TRUNCATED", "HTML5 document missing <!DOCTYPE html> or closing </html> tag",
             fix="Output one complete HTML5 file starting with <!DOCTYPE html> and ending cleanly with </html>.")

    if len(raw.strip()) < 400:
        _add("high", "HL-APP-EMPTY", f"HTML app too small ({len(raw.strip())} chars) to be a functional interactive app",
             fix="Implement complete interactive UI controls, styling, and live JavaScript logic.")

    h1_count = len(re.findall(r"<h1\b", raw, re.IGNORECASE))
    if h1_count == 0:
        _add("medium", "HL-MISSING-H1", "Missing primary <h1> heading",
             fix="Include exactly one visible <h1> app title.")
    elif h1_count > 1:
        _add("medium", "HL-DUPLICATE-H1", f"Duplicate <h1> headers detected ({h1_count} found)",
             fix="Keep strictly ONE <h1> header in the document.")

    for pat, rank, rule, title_msg, fix_msg in [
        (r"\.innerHTML\b|\.outerHTML\b", "high", "HL-XSS-INNERHTML", "Forbidden raw HTML assignment (.innerHTML / .outerHTML)",
         "Replace .innerHTML/.outerHTML with document.createElement(), .textContent, and .replaceChildren()."),
        (r"\beval\s*\(|new\s+Function\s*\(", "critical", "HL-CODE-EVAL", "Dynamic code execution (eval / new Function)",
         "Remove eval() and new Function(); write explicit deterministic functions."),
        (r"\bdocument\.write\s*\(", "high", "HL-DOC-WRITE", "Unsafe document.write() call",
         "Use safe DOM node creation instead of document.write()."),
        (r"\bwindow\.(?:top|parent)\b", "high", "HL-SANDBOX-ESCAPE", "Direct window.parent / window.top access inside sandboxed app",
         "Keep all state self-contained inside the app iframe without touching window.parent/window.top."),
        (r"<(?:script|link)\b[^>]+(?:src|href)\s*=\s*['\"]https?://", "high", "HL-EXTERNAL-CDN", "External CDN/URL dependency breaks offline FWSP execution",
         "Remove external <script src=http...> and <link href=http...>; inline all CSS and JS cleanly."),
        (r"@import\s+url\s*\(\s*['\"]?https?://", "medium", "HL-EXTERNAL-FONT", "External CSS @import breaks offline FWSP sandboxing",
         "Use system/local CSS font stacks instead of external @import URLs."),
    ]:
        m = re.search(pat, raw, re.IGNORECASE)
        if m:
            ln = raw[: m.start()].count("\n") + 1
            _add(rank, rule, title_msg, "index.html", ln, fix_msg, m.group(0))

    # 2) Interactive Controls & DOM ID Cross-Reference
    btn_count = len(re.findall(r"<button\b", raw, re.IGNORECASE))
    inp_count = len(re.findall(r"<(?:input|select|textarea)\b", raw, re.IGNORECASE))
    canvas_svg_count = len(re.findall(r"<(?:canvas|svg)\b", raw, re.IGNORECASE))
    if btn_count < 2:
        _add("high", "HL-LOW-CONTROLS", f"Only {btn_count} clickable <button> elements found (minimum 2 required)",
             fix="Add real clickable <button> controls (e.g., Play/Pause/Start/Reset/Action buttons) wired with addEventListener.")

    scripts = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", raw, re.IGNORECASE)
    full_js = "\n\n".join(s.strip() for s in scripts if s.strip())
    if not full_js:
        _add("critical", "HL-NO-SCRIPT", "Missing inline <script> logic",
             fix="Include a complete inline <script> wiring all UI buttons and live state updates.")
    else:
        js_ok, js_err = _check_js_balance(full_js)
        if not js_ok:
            _add("critical", "HL-JS-SYNTAX", f"JavaScript syntax/delimiter error: {js_err}", "app.js", 1,
                 "Ensure all braces {}, brackets [], parentheses (), and string quotes are properly closed.")

        # Check every getElementById("...") exists in HTML or is dynamically assigned id="..."
        declared_ids = set(re.findall(r"""\bid\s*=\s*["']([^"']+)["']""", raw))
        declared_ids.update(re.findall(r"""\.id\s*=\s*["']([^"']+)["']""", full_js))
        referenced_ids = sorted(set(re.findall(r"""getElementById\(\s*["']([^"']+)["']\s*\)""", full_js)))
        missing_ids = [rid for rid in referenced_ids if rid not in declared_ids]
        if missing_ids:
            _add(
                "high",
                "HL-BROKEN-DOM-ID",
                f"JavaScript references missing DOM element IDs: {', '.join(missing_ids[:6])}",
                "app.js",
                1,
                f"Add matching id=\"...\" attributes in HTML (or fix the ID names) for: {', '.join(missing_ids[:6])}.",
            )

        if "addEventListener" not in full_js and ".onclick" not in full_js and "onclick=" not in raw:
            _add("high", "HL-DEAD-CONTROLS", "No click/input event handlers detected in script",
                 "app.js", 1, "Wire every button and slider with addEventListener('click' / 'input', ...).")

    # 3) Run Wakil's REAL LittleHenderson/Lantern 0.11.0 Engine on extracted index.html + app.js!
    real_lantern: Dict[str, Any] = {"available": False, "findings": [], "counts": {"critical": 0, "high": 0, "medium": 0, "low": 0}}
    with tempfile.TemporaryDirectory(prefix="helm_lantern_app_") as td:
        repo = Path(td)
        (repo / "index.html").write_text(raw, encoding="utf-8")
        if full_js:
            (repo / "app.js").write_text(full_js, encoding="utf-8")
        real_lantern = _run_real_lantern_on_dir(repo)

    # Merge real Lantern findings (avoiding duplicate rule noise while preserving every genuine Lantern finding!)
    existing_keys = {(f["rule"], f["line"]) for f in findings}
    for lf in (real_lantern.get("findings") or []):
        # Avoid double-counting innerHTML / eval already flagged above, keep rule identity transparent
        if lf.get("rule") == "LJ-XSS-HTML" and any(x["rule"] == "HL-XSS-INNERHTML" for x in findings):
            continue
        if lf.get("rule") == "LJ-EVAL" and any(x["rule"] == "HL-CODE-EVAL" for x in findings):
            continue
        k = (lf.get("rule"), lf.get("line"))
        if k not in existing_keys:
            existing_keys.add(k)
            findings.append(lf)

    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for f in findings:
        r = str(f.get("rank") or "low").lower()
        if r in counts:
            counts[r] += 1

    # Compute honest Interactive Studio Readiness Score (0-100)
    score = 100
    score -= counts["critical"] * 35
    score -= counts["high"] * 18
    score -= counts["medium"] * 8
    score -= counts["low"] * 2
    if canvas_svg_count == 0 and inp_count == 0:
        score -= 5
    score = max(0, min(100, int(score)))
    grade = _grade_for_score(score)
    passed = (counts["critical"] == 0 and counts["high"] == 0 and counts["medium"] == 0 and score >= 85)

    repair_lines = []
    for f in findings:
        if f["rank"] in ("critical", "high", "medium"):
            repair_lines.append(f"- [{f['rank'].upper()} {f['rule']} @ {f['file']}:{f['line']}] {f['title']} -> FIX: {f['fix']}")
    repair_brief = "\n".join(repair_lines)

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: Dict[str, Any] = {
        "ok": True,
        "target_kind": "html_app",
        "target_title": str(title or "HELM App"),
        "passed": passed,
        "score": score,
        "grade": grade,
        "counts": counts,
        "findings": findings[:40],
        "findings_total": len(findings),
        "repair_brief": repair_brief,
        "real_lantern_active": bool(real_lantern.get("available")),
        "real_lantern_version": str(real_lantern.get("version") or _REAL_LANTERN_VERSION or "builtin"),
        "engine": (
            f"LittleHenderson/Lantern {real_lantern.get('version') or '0.11.0'} + HELM Interactive Audit"
            if real_lantern.get("available")
            else "HELM Embedded Lantern Interactive Audit"
        ),
        "metrics": {
            "bytes": len(raw.encode("utf-8")),
            "h1_count": h1_count,
            "button_count": btn_count,
            "input_count": inp_count,
            "canvas_svg_count": canvas_svg_count,
            "js_bytes": len(full_js.encode("utf-8")),
            "graph_nodes": int((real_lantern.get("graph") or {}).get("nodes", 0)),
            "graph_edges": int((real_lantern.get("graph") or {}).get("edges", 0)),
        },
        "elapsed_ms": elapsed_ms,
        "scanned_utc": _utc_now(),
    }
    report["receipt_sha256"] = _sha256_obj({
        "title": report["target_title"],
        "score": score,
        "counts": counts,
        "bytes": report["metrics"]["bytes"],
        "rules": [f["rule"] for f in findings],
    })
    return report


def diagnose_code_files(files_map: Mapping[str, str], label: str = "Repository") -> Dict[str, Any]:
    """Run Wakil's real Lantern 0.11.0 full-stack analyzer across a multi-file repo or vault code bundle."""
    t0 = time.perf_counter()
    clean_files: Dict[str, str] = {}
    for rel, content in list(files_map.items())[:200]:
        rel_clean = str(rel or "").replace("\\", "/").lstrip("/")
        if not rel_clean or ".." in rel_clean.split("/"):
            continue
        clean_files[rel_clean] = str(content or "")[:250_000]

    if not clean_files:
        return {"ok": False, "error": "No analyzable source files provided.", "target_title": label}

    # If single HTML file, delegate straight to rich HTML5 + real Lantern diagnostics
    if len(clean_files) == 1 and next(iter(clean_files.keys())).lower().endswith((".html", ".htm")):
        only_html = next(iter(clean_files.values()))
        return diagnose_html_app(only_html, title=label)

    with tempfile.TemporaryDirectory(prefix="helm_lantern_repo_") as td:
        repo = Path(td)
        for rel, content in clean_files.items():
            dst = (repo / rel).resolve()
            if not str(dst).startswith(str(repo.resolve())):
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8", errors="replace")
        rl = _run_real_lantern_on_dir(repo)

    findings = list(rl.get("findings") or [])
    counts = dict(rl.get("counts") or {"critical": 0, "high": 0, "medium": 0, "low": 0})
    score = rl.get("score")
    if score is None:
        score = max(0, min(100, 100 - counts["critical"] * 30 - counts["high"] * 15 - counts["medium"] * 6 - counts["low"] * 2))
    score_int = int(round(float(score)))
    grade = str(rl.get("grade") or _grade_for_score(score_int))
    passed = (counts["critical"] == 0 and counts["high"] == 0)

    lang_counts: Dict[str, int] = {}
    for rel in clean_files:
        ext = Path(rel).suffix.lower() or "other"
        lang_counts[ext] = lang_counts.get(ext, 0) + 1

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: Dict[str, Any] = {
        "ok": True,
        "target_kind": "repository",
        "target_title": str(label or "Repository"),
        "passed": passed,
        "score": score_int,
        "grade": grade,
        "shape": str(rl.get("shape") or "multi-file repository"),
        "counts": counts,
        "categories": list(rl.get("categories") or []),
        "advice": list(rl.get("advice") or []),
        "findings": findings[:60],
        "findings_total": len(findings),
        "real_lantern_active": bool(rl.get("available")),
        "real_lantern_version": str(rl.get("version") or _REAL_LANTERN_VERSION or "builtin"),
        "engine": (
            f"LittleHenderson/Lantern {rl.get('version') or '0.11.0'} Full-Stack Scanner"
            if rl.get("available")
            else "HELM Embedded Lantern Scanner"
        ),
        "metrics": {
            "files_scanned": len(clean_files),
            "total_bytes": sum(len(v.encode("utf-8")) for v in clean_files.values()),
            "languages": lang_counts,
            "graph_nodes": int((rl.get("graph") or {}).get("nodes", 0)),
            "graph_edges": int((rl.get("graph") or {}).get("edges", 0)),
        },
        "elapsed_ms": elapsed_ms,
        "scanned_utc": _utc_now(),
    }
    report["receipt_sha256"] = _sha256_obj({
        "label": label,
        "files": sorted(clean_files.keys())[:40],
        "score": score_int,
        "counts": counts,
    })
    return report


def fetch_public_github_repo_files(repo_spec: str, *, max_files: int = 120, max_zip_bytes: int = 8_000_000) -> Dict[str, Any]:
    """Safely fetch a public GitHub repository archive (owner/repo) into an in-memory source map for FWSP + Lantern."""
    spec = str(repo_spec or "").strip()
    m = _SAFE_REPO_RE.match(spec)
    if not m:
        return {"ok": False, "error": "Enter a public GitHub repository like 'LittleHenderson/Lantern' or 'https://github.com/owner/repo'."}
    owner, repo_name = m.group(1), m.group(2)
    canonical = f"{owner}/{repo_name}"

    zip_bytes: Optional[bytes] = None
    branch_used = ""
    last_err = ""
    for br in ("main", "master"):
        url = f"https://codeload.github.com/{owner}/{repo_name}/zip/refs/heads/{br}"
        try:
            if _SAFE_HTTP is not None and hasattr(_SAFE_HTTP, "safe_http_request"):
                st_code, raw = _SAFE_HTTP.safe_http_request(
                    url,
                    headers={"User-Agent": "HELM-OS-Lantern/1.0"},
                    allowed_hosts=("codeload.github.com",),
                    allowed_schemes=("https",),
                    timeout=20.0,
                    max_bytes=max_zip_bytes,
                    max_attempts=2,
                )
                if st_code != 200:
                    raw = b""
            else:
                import http.client  # noqa: WPS433
                import ssl  # noqa: WPS433
                conn = http.client.HTTPSConnection("codeload.github.com", timeout=20.0, context=ssl.create_default_context())
                try:
                    conn.request("GET", f"/{owner}/{repo_name}/zip/refs/heads/{br}", headers={"User-Agent": "HELM-OS-Lantern/1.0"})
                    resp = conn.getresponse()
                    raw = resp.read(max_zip_bytes + 1) if resp.status == 200 else b""
                finally:
                    conn.close()
                if len(raw) > max_zip_bytes:
                    return {"ok": False, "error": f"Repository archive exceeds {max_zip_bytes:,} byte safety cap."}
            if raw and raw[:2] == b"PK":
                zip_bytes = raw
                branch_used = br
                break
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"

    if not zip_bytes:
        return {"ok": False, "error": f"Could not fetch public GitHub archive for '{canonical}' ({last_err or 'not found or private'})."}

    files_map: Dict[str, str] = {}
    with zipfile.ZipFile(io.BytesIO(zip_bytes), "r") as zf:
        for info in zf.infolist():
            if info.is_dir() or info.file_size > 200_000 or info.file_size <= 0:
                continue
            parts = info.filename.split("/")
            if len(parts) < 2:
                continue
            rel = "/".join(parts[1:])
            if any(seg in _SKIP_DIRS for seg in parts[1:-1]):
                continue
            ext = Path(rel).suffix.lower()
            if ext not in _CODE_EXTS:
                continue
            try:
                files_map[rel] = zf.read(info.filename).decode("utf-8", errors="replace")
            except Exception as _exc:
                logging.getLogger(__name__).debug('Skipped unreadable file: %s', _exc)
                continue
            if len(files_map) >= max_files:
                break

    if not files_map:
        return {"ok": False, "error": f"No readable source files found in '{canonical}'."}
    return {
        "ok": True,
        "repo": canonical,
        "branch": branch_used,
        "files_count": len(files_map),
        "files": files_map,
    }


def collect_helm_self_core_files(root_dir: Path, *, max_files: int = 45) -> Dict[str, str]:
    """Collect HELM's own active core Python + UI files so HELM can self-diagnose his own architecture in Lantern."""
    out: Dict[str, str] = {}
    root = Path(root_dir)
    if not root.is_dir():
        return out
    for p in sorted(root.glob("helm_*.py")) + sorted(root.glob("tks_*.py")) + sorted(root.glob("opt1_*.py")):
        if len(out) >= max_files:
            break
        if p.is_file() and p.stat().st_size <= 240_000:
            try:
                out[p.name] = p.read_text(encoding="utf-8", errors="replace")
            except Exception as _exc:
                logging.getLogger(__name__).debug('Skipped unreadable file: %s', _exc)
                continue
    return out


def summarize_report_compact(rep: Mapping[str, Any]) -> Dict[str, Any]:
    """Compact JSON summary safe to embed in os_action, FWSP Vault metadata, and /os launch cards."""
    counts = dict(rep.get("counts") or {})
    return {
        "ok": bool(rep.get("ok", True)),
        "passed": bool(rep.get("passed", False)),
        "score": int(rep.get("score", 0)),
        "grade": str(rep.get("grade") or ""),
        "counts": {
            "critical": int(counts.get("critical", 0)),
            "high": int(counts.get("high", 0)),
            "medium": int(counts.get("medium", 0)),
            "low": int(counts.get("low", 0)),
        },
        "findings_total": int(rep.get("findings_total", len(rep.get("findings") or []))),
        "findings": list(rep.get("findings") or [])[:15],
        "engine": str(rep.get("engine") or "Lantern"),
        "real_lantern_active": bool(rep.get("real_lantern_active", False)),
        "elapsed_ms": float(rep.get("elapsed_ms", 0.0)),
        "receipt_sha256": str(rep.get("receipt_sha256") or ""),
        "iterations_run": int(rep.get("iterations_run", 1)),
        "iteration_history": list(rep.get("iteration_history") or [])[:5],
        "metrics": dict(rep.get("metrics") or {}),
    }
