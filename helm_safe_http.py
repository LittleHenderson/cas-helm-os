"""helm_safe_http.py -- Strict Scheme- and Host-Allowlisted HTTP/HTTPS JSON Client.

Uses Python standard library http.client + ssl.create_default_context() directly (no urllib.request.urlopen),
enforcing explicit scheme (https/http only), explicit host allowlist, strict timeouts, and response byte caps.
"""
from __future__ import annotations

import http.client
import json
import ssl
import time
import urllib.parse
from typing import Any, Callable, Dict, Iterable, Optional, Tuple, TypeVar

_T = TypeVar("_T")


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
    parsed = urllib.parse.urlsplit(str(url or "").strip())
    scheme = (parsed.scheme or "").lower()
    if scheme not in allowed_schemes:
        raise ValueError(f"Disallowed URL scheme: {scheme!r}")
    host = (parsed.hostname or "").lower()
    allowed_set = {h.lower() for h in allowed_hosts}
    if not host or host not in allowed_set:
        raise ValueError(f"Host not in allowlist: {host!r}")
    port = parsed.port or (443 if scheme == "https" else 80)
    target = parsed.path or "/"
    if parsed.query:
        target = f"{target}?{parsed.query}"

    req_headers = dict(headers or {})
    meth = method.upper()

    def _once() -> Tuple[int, bytes]:
        conn: http.client.HTTPConnection
        if scheme == "https":
            ctx = ssl.create_default_context()
            conn = http.client.HTTPSConnection(host, port, timeout=timeout, context=ctx)
        else:
            conn = http.client.HTTPConnection(host, port, timeout=timeout)
        try:
            conn.request(meth, target, body=body, headers=req_headers)
            resp = conn.getresponse()
            raw = resp.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ValueError(f"Response exceeded {max_bytes} byte safety ceiling")
            return int(resp.status), raw
        finally:
            conn.close()

    if meth == "GET" and max_attempts > 1:
        return retry(_once, max_attempts=max_attempts, backoff_seconds=0.25)
    return _once()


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
    status, raw = safe_http_request(
        url,
        method=method,
        headers=hdrs,
        body=body,
        allowed_hosts=allowed_hosts,
        allowed_schemes=allowed_schemes,
        timeout=timeout,
        max_bytes=max_bytes,
    )
    return status, json.loads(raw.decode("utf-8", errors="replace"))
