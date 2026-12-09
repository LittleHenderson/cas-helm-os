"""helm_safe_http.py -- Strict Scheme- and Host-Allowlisted HTTP/HTTPS JSON Client.

Uses Python standard library http.client + ssl.create_default_context() directly (no urllib.request.urlopen),
enforcing explicit scheme (https/http only), explicit host allowlist, zero redirects on credentialed calls,
early Content-Length rejection, Content-Type validation, strict timeouts, and bounded response byte ceilings
on both success and HTTP error bodies.
"""
from __future__ import annotations

import http.client
import json
import ssl
import time
import urllib.parse
from typing import Any, Callable, Dict, Iterable, Optional, Tuple, TypeVar

_T = TypeVar("_T")


class SafeHttpRedirectError(ValueError):
    """Raised when a remote endpoint returns a 3xx redirect while redirects are disallowed."""


class SafeHttpSizeError(ValueError):
    """Raised when a remote response exceeds the configured hard byte ceiling."""


class SafeHttpContentTypeError(ValueError):
    """Raised when a remote response returns a disallowed Content-Type."""


def retry(fn: Callable[[], _T], *, max_attempts: int = 3, backoff_seconds: float = 0.2) -> _T:
    """Retry idempotent outbound calls with exponential backoff on transient socket/HTTP errors."""
    last_exc: Optional[Exception] = None
    for attempt in range(max(1, int(max_attempts))):
        try:
            return fn()
        except (OSError, http.client.HTTPException) as exc:
            last_exc = exc
            if attempt + 1 < max_attempts:
                time.sleep(backoff_seconds * (2 ** attempt))
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("retry exhausted without result")


def safe_http_request_detail(
    url: str,
    *,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    body: Optional[bytes] = None,
    allowed_hosts: Iterable[str],
    allowed_schemes: Tuple[str, ...] = ("https",),
    timeout: float = 7.0,
    max_bytes: int = 262_144,
    max_err_bytes: int = 4_096,
    max_attempts: int = 2,
    disallow_redirects: bool = True,
    allowed_content_types: Optional[Tuple[str, ...]] = None,
) -> Tuple[int, Dict[str, str], bytes]:
    parsed = urllib.parse.urlsplit(str(url or "").strip())
    scheme = (parsed.scheme or "").lower()
    if scheme not in allowed_schemes:
        raise ValueError(f"Disallowed URL scheme: {scheme!r}")
    host = (parsed.hostname or "").lower()
    allowed_set = {h.lower() for h in allowed_hosts if h}
    if not host or host not in allowed_set:
        raise ValueError(f"Host not in allowlist: {host!r}")
    port = parsed.port or (443 if scheme == "https" else 80)
    target = parsed.path or "/"
    if parsed.query:
        target = f"{target}?{parsed.query}"

    req_headers = dict(headers or {})
    meth = method.upper()
    cap_ok = max(1, int(max_bytes))
    cap_err = max(1, min(int(max_err_bytes), cap_ok))

    def _once() -> Tuple[int, Dict[str, str], bytes]:
        conn: http.client.HTTPConnection
        if scheme == "https":
            ctx = ssl.create_default_context()
            conn = http.client.HTTPSConnection(host, port, timeout=timeout, context=ctx)
        else:
            conn = http.client.HTTPConnection(host, port, timeout=timeout)
        try:
            conn.request(meth, target, body=body, headers=req_headers)
            resp = conn.getresponse()
            status = int(resp.status)
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}

            if disallow_redirects and 300 <= status < 400:
                raise SafeHttpRedirectError(f"Redirects disallowed for credentialed request (HTTP {status})")

            limit = cap_err if status >= 400 else cap_ok

            cl_raw = resp_headers.get("content-length")
            if cl_raw is not None and cl_raw.strip() != "":
                try:
                    cl_val = int(cl_raw.strip())
                except ValueError as exc:
                    raise SafeHttpSizeError("Invalid upstream Content-Length header") from exc
                if cl_val < 0 or cl_val > limit:
                    raise SafeHttpSizeError(f"Declared Content-Length {cl_val} exceeds {limit} byte ceiling")

            if status < 400 and allowed_content_types:
                ct_main = str(resp_headers.get("content-type") or "").split(";", 1)[0].strip().lower()
                allowed_cts = {c.lower() for c in allowed_content_types}
                if ct_main not in allowed_cts:
                    raise SafeHttpContentTypeError(f"Disallowed Content-Type: {ct_main!r}")

            chunks = []
            total = 0
            while True:
                remaining = (limit + 1) - total
                if remaining <= 0:
                    break
                piece = resp.read(min(65_536, remaining))
                if not piece:
                    break
                total += len(piece)
                if total > limit:
                    raise SafeHttpSizeError(f"Response exceeded {limit} byte safety ceiling")
                chunks.append(piece)
            return status, resp_headers, b"".join(chunks)
        finally:
            conn.close()

    if meth == "GET" and max_attempts > 1:
        return retry(_once, max_attempts=max_attempts, backoff_seconds=0.25)
    return _once()


def safe_http_request(
    url: str,
    *,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    body: Optional[bytes] = None,
    allowed_hosts: Iterable[str],
    allowed_schemes: Tuple[str, ...] = ("https",),
    timeout: float = 7.0,
    max_bytes: int = 262_144,
    max_attempts: int = 2,
) -> Tuple[int, bytes]:
    status, _hdrs, raw = safe_http_request_detail(
        url,
        method=method,
        headers=headers,
        body=body,
        allowed_hosts=allowed_hosts,
        allowed_schemes=allowed_schemes,
        timeout=timeout,
        max_bytes=max_bytes,
        max_err_bytes=min(4_096, max_bytes),
        max_attempts=max_attempts,
        disallow_redirects=True,
    )
    return status, raw


def safe_http_json(
    url: str,
    *,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    payload: Optional[Dict[str, Any]] = None,
    allowed_hosts: Iterable[str],
    allowed_schemes: Tuple[str, ...] = ("https",),
    timeout: float = 7.0,
    max_bytes: int = 262_144,
) -> Tuple[int, Any]:
    body = None
    hdrs = dict(headers or {})
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    status, _hdrs, raw = safe_http_request_detail(
        url,
        method=method,
        headers=hdrs,
        body=body,
        allowed_hosts=allowed_hosts,
        allowed_schemes=allowed_schemes,
        timeout=timeout,
        max_bytes=max_bytes,
        max_err_bytes=min(4_096, max_bytes),
        disallow_redirects=True,
        allowed_content_types=("application/json",),
    )
    return status, json.loads(raw.decode("utf-8", errors="replace"))
