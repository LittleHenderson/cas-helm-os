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
from functools import lru_cache
from html.parser import HTMLParser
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
    _REAL_LANTERN_VERSION = str(getattr(_LANTERN_PKG, "__version__", "") or "").strip()
    _REAL_LANTERN_AVAILABLE = bool(_REAL_LANTERN_VERSION and callable(getattr(_LANTERN_PIPELINE, "analyze", None)))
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


def _javascript_parse_error(source: str) -> Tuple[int, str]:
    """Read syntax without executing the submission. Zero + message means unavailable."""
    try:
        import tree_sitter_javascript
        from tree_sitter import Language, Parser
        parser = Parser(Language(tree_sitter_javascript.language()))
        root = parser.parse(source.encode("utf-8")).root_node
    except Exception as exc:
        return 0, f"JavaScript parser unavailable ({type(exc).__name__})"
    if not root.has_error:
        return 0, ""
    stack = [root]
    while stack:
        node = stack.pop()
        if node.is_missing or node.is_error:
            row, col = node.start_point
            kind = "Missing syntax" if node.is_missing else "Unexpected syntax"
            return row + 1, f"{kind} at byte column {col + 1}"
        stack.extend(child for child in reversed(node.children) if child.has_error)
    return 1, "Invalid JavaScript"


def _check_js_balance(js_code: str) -> Tuple[bool, str]:
    """Backwards-compatible entry point, including regex literals and nested templates."""
    line, message = _javascript_parse_error(js_code)
    return not message, f"Line {line}: {message}" if line else message


def _run_real_lantern_on_dir(repo_dir: Path) -> Dict[str, Any]:
    """Only a complete offline scan can certify a source. No substitute grade."""
    if not _REAL_LANTERN_AVAILABLE or _LANTERN_PIPELINE is None:
        return {"available": False, "error": "not_installed"}
    try:
        return _read_lantern_scan(repo_dir)
    except Exception as exc:
        return {"available": False, "error": type(exc).__name__}


def _read_lantern_scan(repo_dir: Path) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="helm_lantern_out_") as out_td:
        out_dir = Path(out_td)
        out_dir.mkdir(parents=True, exist_ok=True)
        summary = _LANTERN_PIPELINE.analyze(repo_dir, out_dir, offline=True, log=lambda *_a, **_kw: None)
        if not _REAL_LANTERN_VERSION:
            raise ValueError("Unidentified Lantern package")
        sec, rdy, grp = [json.loads((out_dir / f"{name}.json").read_bytes())
                         for name in ("security", "readiness", "graph")]
        if not all(isinstance(obj, dict) for obj in (sec, rdy, grp, summary)):
            raise ValueError("Invalid Lantern output")
        counts = sec["counts"]
        if not isinstance(sec["findings"], list) or not isinstance(counts, dict):
            raise ValueError("Missing findings or counts")
        if any(type(counts.get(k)) is not int or counts[k] < 0 for k in ("critical", "high", "medium", "low")):
            raise ValueError("Invalid counts")
        if (type(rdy.get("score")) not in (float, int) or not 0 <= rdy["score"] <= 100
                or not isinstance(grp.get("nodes"), list) or not isinstance(grp.get("edges"), list)):
            raise ValueError("Invalid readiness or graph")
        norm_findings: List[Dict[str, Any]] = []
        for f in (sec.get("findings") or []):
            if not isinstance(f, dict):
                raise ValueError("Missing finding")
            rank = str(f.get("rank") or f.get("severity") or f.get("tool_severity") or "").lower()
            if rank not in ("critical", "high", "medium", "low"):
                raise ValueError("Unknown severity")
            norm_findings.append({
                "id": str(f.get("id") or ""),
                "rank": rank,
                "tool": str(f.get("tool") or "lantern"),
                "rule": str(f.get("rule") or "LANTERN-RULE"),
                "title": str(f.get("title") or f.get("message") or f.get("rule") or "Diagnostic finding"),
                "file": str(f.get("file") or ""),
                "line": int(f.get("line") or 0),
                "snippet": "",  # A finding can contain the very credential it detects.
                "fix": str(f.get("fix") or "Resolve this security or reliability issue cleanly."),
                "in_tests": bool(f.get("in_tests", False)),
            })
        for rank in ("critical", "high", "medium", "low"):
            if counts[rank] != sum(f["rank"] == rank for f in norm_findings):
                raise ValueError("Incomplete Lantern findings")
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


@lru_cache(maxsize=4)
def _check_lantern_path(version: str, engine: Any, window: int) -> bool:
    """Exercise the actual offline scanner on a small local sample, once per minute."""
    with tempfile.TemporaryDirectory(prefix="helm_lantern_check_") as root:
        folder = Path(root)
        (folder / "probe.py").write_text("def example():\n    return 0\n", encoding="utf-8")
        run = _run_real_lantern_on_dir(folder)
        return bool(run.get("available") and run.get("version") == version
                    and run["graph"]["nodes"] > 0 and run.get("score") is not None)


def scanner_ready() -> bool:
    """A successful probe never replaces a full audit on the submitted source."""
    try:
        return bool(_REAL_LANTERN_AVAILABLE and _REAL_LANTERN_VERSION
                    and _javascript_parse_error("void 0;") == (0, "")
                    and _javascript_parse_error("const missing = ;")[0] > 0
                    and _check_lantern_path(_REAL_LANTERN_VERSION, _LANTERN_PIPELINE.analyze, int(time.monotonic() // 60)))
    except Exception:
        return False


class _HostRequirements(HTMLParser):
    """Read actual elements, ignoring examples in JS strings, styles and HTML comments."""
    def __init__(self):
        super().__init__()
        self.form_lines = []
        self.dup_ids = []
        self.ids = set()
        self.tags = {}
        self.interactive = False
        self.has_handler = False
        self.scripts = []
        self.in_script = False
        self.has_doctype = self.html_closed = False
        self.external = []

    def handle_decl(self, decl):
        self.has_doctype |= bool(re.match(r"doctype\s+html\b", decl, re.I))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False
        if tag == "html":
            self.html_closed = True

    def handle_data(self, data):
        if self.in_script:
            self.scripts.append((self.getpos()[0], data))

    def handle_starttag(self, tag, attrs):
        attributes = dict(reversed(attrs))  # HTML uses the first occurrence.
        self.tags[tag] = self.tags.get(tag, 0) + 1
        if tag == "script":
            mime = (attributes.get("type") or "").split(";")[0].strip().lower()
            self.in_script = "src" not in attributes and (
                mime in ("", "module") or bool(re.fullmatch(r"(?:text|application)/(?:x-)?(?:java|ecma)script(?:1\.[0-5])?", mime))
            )
        url = attributes.get("src" if tag == "script" else "href") or ""
        if tag in ("script", "link") and re.match(r"(?:https?:)?//", url.strip(), re.I):
            self.external.append(self.getpos()[0])
        if tag in {"summary", "audio", "video"} or set(attributes).intersection({"tabindex", "contenteditable"}) or (
            attributes.get("role") in {"button", "checkbox", "slider", "switch", "textbox", "tab", "radio"}
        ):
            self.interactive = True
        self.has_handler |= any(k.startswith("on") and v and v.strip() for k, v in attrs)
        if tag == "form" or (tag in {"button", "input"} and str(attributes.get("type")).lower() == "submit"):
            self.form_lines.append(self.getpos()[0])
        element_id = attributes.get("id")
        if element_id:
            if element_id in self.ids:
                self.dup_ids.append(self.getpos()[0])
            self.ids.add(element_id)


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
    host = _HostRequirements()
    try:
        host.feed(raw)
        host.close()
    except (ValueError, AssertionError):
        _add("high", "HL-MARKUP", "The document structure could not be read.")
    if host.form_lines:
        _add("high", "HL-FORM-SANDBOX", "The HELM frame blocks native form submission. Save or search can appear to do nothing.",
             line=host.form_lines[0], fix="Have the author handle input and confirmation inside the app. Test both Enter and a tap.")
    if host.dup_ids:
        _add("high", "HL-DUPLICATE-ID", "Two elements use the same identifier.",
             line=host.dup_ids[0], fix="Check which element the action updates.")
    if not host.has_doctype or not host.html_closed:
        _add("critical", "HL-HTML-TRUNCATED", "HTML5 document missing <!DOCTYPE html> or closing </html> tag",
             fix="Output one complete HTML5 file starting with <!DOCTYPE html> and ending cleanly with </html>.")

    if len(raw.strip()) < 400:
        _add("low", "HL-APP-SHORT", "Very small document. Check the interaction in a browser.",
             fix="Verify the required outcome on desktop and mobile.")

    h1_count = host.tags.get("h1", 0)
    if h1_count == 0:
        _add("low", "HL-MISSING-H1", "Missing primary <h1> heading",
             fix="Include exactly one visible <h1> app title.")
    elif h1_count > 1:
        _add("low", "HL-DUPLICATE-H1", f"Duplicate <h1> headers detected ({h1_count} found)",
             fix="Keep strictly ONE <h1> header in the document.")

    if host.external:
        _add("high", "HL-EXTERNAL-CDN", "External dependency prevents offline execution.",
             line=host.external[0], fix="Verify operation without a network.")
    for pat, rank, rule, title_msg, fix_msg in [
        (r"\.(?:innerHTML|outerHTML)\s*(?:\+=|=(?!=))", "high", "HL-XSS-INNERHTML", "Unsafe raw HTML write",
         "Replace .innerHTML/.outerHTML with document.createElement(), .textContent, and .replaceChildren()."),
        (r"\beval\s*\(|new\s+Function\s*\(", "critical", "HL-CODE-EVAL", "Dynamic code execution (eval / new Function)",
         "Remove eval() and new Function(); write explicit deterministic functions."),
        (r"\bdocument\.write\s*\(", "high", "HL-DOC-WRITE", "Unsafe document.write() call",
         "Use safe DOM node creation instead of document.write()."),
        (r"\bwindow\.(?:top|parent)\b", "high", "HL-SANDBOX-ESCAPE", "Direct window.parent / window.top access inside sandboxed app",
         "Keep all state self-contained inside the app iframe without touching window.parent/window.top."),
        (r"@import\s+url\s*\(\s*['\"]?https?://", "medium", "HL-EXTERNAL-FONT", "External CSS @import breaks offline FWSP sandboxing",
         "Use system/local CSS font stacks instead of external @import URLs."),
    ]:
        m = re.search(pat, raw, re.IGNORECASE)
        if m:
            ln = raw[: m.start()].count("\n") + 1
            _add(rank, rule, title_msg, "index.html", ln, fix_msg, m.group(0))

    # 2) Interactive Controls & DOM ID Cross-Reference
    btn_count = host.tags.get("button", 0)
    inp_count = sum(host.tags.get(k, 0) for k in ("input", "select", "textarea"))
    canvas_svg_count = sum(host.tags.get(k, 0) for k in ("canvas", "svg"))
    if not (btn_count or inp_count or canvas_svg_count or host.interactive):
        _add("medium", "HL-NO-CONTROLS", "No obvious interactive surface in the initial HTML",
             fix="Verify that a usable interaction is present after startup.")

    js_failure = ""
    full_js = "\n\n".join(code for _, code in host.scripts if code.strip())
    native_only = bool(host.tags.get("summary") and host.tags.get("details") and not (btn_count or inp_count))
    if not full_js and not native_only:
        _add("critical", "HL-NO-SCRIPT", "Missing inline <script> logic",
             fix="Include a complete inline <script> wiring all UI buttons and live state updates.")
    elif full_js:
        for start, source in host.scripts:
            line, error = _javascript_parse_error(source)
            if error and not line:
                js_failure = error
                _add("high", "HL-JS-INCOMPLETE", error, "index.html", start,
                     "Restore the JavaScript parser and repeat this check.")
                break
            if error:
                _add("critical", "HL-JS-SYNTAX", error, "index.html", start + line - 1,
                     "Inspect this script at the reported line, then repeat the browser check.")

        # Check every getElementById("...") exists in HTML or is dynamically assigned id="..."
        declared_ids = set(host.ids)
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

        if not (host.has_handler or native_only or re.search(r"\.\s*(?:addEventListener\s*\(|on\w+\s*=(?!=))", full_js)):
            _add("high", "HL-DEAD-CONTROLS", "No event binding detected in script",
                 "app.js", 1, "Verify each action in the browser, including keyboard input.")

    # 3) Run Wakil's REAL LittleHenderson/Lantern 0.11.0 Engine on extracted index.html + app.js!
    real_lantern: Dict[str, Any] = {"available": False, "findings": [], "counts": {"critical": 0, "high": 0, "medium": 0, "low": 0}}
    with tempfile.TemporaryDirectory(prefix="helm_lantern_app_") as td:
        repo = Path(td)
        (repo / "index.html").write_text(raw, encoding="utf-8")
        if full_js:
            (repo / "app.js").write_text(full_js, encoding="utf-8")
        real_lantern = _run_real_lantern_on_dir(repo)

    if real_lantern.get("available") is not True:
        _add("high", "HL-SCAN-INCOMPLETE", "The full Lantern check could not finish.",
             fix="Restore the scanner and rescan this exact document before accepting it.")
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
    complete = real_lantern.get("available") is True and not js_failure
    grade = _grade_for_score(score) if complete else "UNAVAILABLE"
    passed = complete and not any(counts[k] for k in ("critical", "high", "medium")) and score >= 85
    if not complete:
        score = 0

    repair_lines = []
    for f in findings:
        if f["rank"] in ("critical", "high", "medium"):
            repair_lines.append(f"- [{f['rank'].upper()} {f['rule']} @ {f['file']}:{f['line']}] {f['title']} -> FIX: {f['fix']}")
    repair_brief = "\n".join(repair_lines)

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: Dict[str, Any] = {
        "ok": complete,
        "scan_complete": complete,
        "scan_error": js_failure or real_lantern.get("error"),
        "javascript_checked": bool(full_js) and not js_failure,
        "score_valid": complete,
        "source_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "runtime_tested": False,
        "visual_score": None,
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
        "real_lantern_version": real_lantern.get("version") if real_lantern.get("available") else None,
        "engine": (
            f"LittleHenderson/Lantern {real_lantern['version']} + HELM Interactive Audit"
            if real_lantern.get("available")
            else "HELM preliminary checks · Lantern unavailable"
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
        "source_sha256": report["source_sha256"],
        "scan_complete": complete,
        "engine": report["engine"],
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
    if len(files_map) > 200:
        return {"ok": False, "passed": False, "scan_complete": False, "error": "Split the scan into groups of at most 200 files."}
    for rel, content in files_map.items():
        rel_clean = str(rel or "").replace("\\", "/")
        if (not rel_clean or ":" in rel_clean or "\x00" in rel_clean or
                any(part in ("", ".", "..") for part in rel_clean.split("/")) or rel_clean in clean_files
                or not isinstance(content, str) or len(content) > 250_000):
            return {"ok": False, "passed": False, "scan_complete": False, "error": "Invalid, duplicate or oversized file."}
        clean_files[rel_clean] = content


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
            if not dst.is_relative_to(repo.resolve()):
                raise ValueError("File outside temporary directory")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(content, encoding="utf-8", errors="replace")
        rl = _run_real_lantern_on_dir(repo)

    complete = rl.get("available") is True
    findings = list(rl.get("findings") or [])
    counts = dict(rl.get("counts") or {"critical": 0, "high": 0, "medium": 0, "low": 0})
    score_int = rl["score"] if complete else 0
    grade = str(rl.get("grade") or _grade_for_score(score_int)) if complete else "UNAVAILABLE"
    passed = complete and not any(counts[k] for k in ("critical", "high", "medium"))
    if not complete:
        findings.append({"rank":"high", "rule":"HL-SCAN-INCOMPLETE", "title":"Lantern did not return a complete scan.",
                         "line":1, "file":"", "fix":"Restore the scanner and retry the complete bundle."})
        counts["high"] += 1

    lang_counts: Dict[str, int] = {}
    for rel in clean_files:
        ext = Path(rel).suffix.lower() or "other"
        lang_counts[ext] = lang_counts.get(ext, 0) + 1

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    report: Dict[str, Any] = {
        "ok": complete,
        "scan_complete": complete,
        "scan_error": rl.get("error"),
        "score_valid": complete,
        "source_sha256": _sha256_obj(clean_files),
        "runtime_tested": False,
        "visual_score": None,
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
        "real_lantern_version": rl.get("version") if rl.get("available") else None,
        "engine": (
            f"LittleHenderson/Lantern {rl['version']} Full-Stack Scanner"
            if rl.get("available")
            else "HELM preliminary checks · Lantern unavailable"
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
        "source_sha256": report["source_sha256"],
        "scan_complete": complete,
        "engine": report["engine"],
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
        "ok": rep.get("ok") is True,
        "scan_complete": rep.get("scan_complete") is True,
        "source_sha256": str(rep.get("source_sha256") or ""),
        "score_valid": rep.get("score_valid") is True,
        "runtime_tested": False,
        "visual_score": None,
        "passed": rep.get("passed") is True and rep.get("scan_complete") is True,
        "score": rep.get("score", 0),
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
        "real_lantern_version": rep.get("real_lantern_version") if rep.get("real_lantern_active") is True else None,
        "scan_error": rep.get("scan_error"),
        "elapsed_ms": float(rep.get("elapsed_ms", 0.0)),
        "receipt_sha256": str(rep.get("receipt_sha256") or ""),
        "iterations_run": int(rep.get("iterations_run", 1)),
        "iteration_history": list(rep.get("iteration_history") or [])[:5],
        "metrics": dict(rep.get("metrics") or {}),
    }
