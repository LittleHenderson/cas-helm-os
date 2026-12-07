# CAS-HELM OS Architectural Flow Narratives

## 1. Public Request Security Boundary (`helm_public_cloud_app.py`)
Every inbound HTTP request passes through two FastAPI middleware layers:
1. `_observability_and_security_headers` assigns a CSPRNG `X-Request-ID`, logs structured JSON request telemetry, removes wildcard CORS and `Server` banners, and enforces `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: no-referrer`, and `Permissions-Policy`.
2. `_public_security_firewall` enforces a `128 KB` POST cap (`413`), per-IP sliding-window rate limiting (`429`), unconditional `403` denial on operator/GPU/host endpoints, ephemeral per-request sandboxing for interactive endpoints (`/api/studio/chat`, `/api/fwsp_os/learn`, `/api/chainlink/models/select`), and recursive JSON response scrubbing.

## 2. Meta-Valve & Content Firewall Gate
Interactive chat, red-team, self-teach, safe web search, and FWSP neural compile requests pass through `helm_content_firewall.analyze_content_firewall`, `helm_tool_os_stage1.ToolOSValveGate`, and `tks_meta_valve_controller.TKSMetaValveController` before returning structured telemetry with zero disk mutations.

## 3. Outgoing Network Allowlist (`helm_safe_http.py`)
All outbound HTTP/HTTPS calls use `http.client` with explicit scheme and hostname allowlists (`en.wikipedia.org` for public open knowledge; `huggingface.co` disabled in public sandbox mode) and hard response byte ceilings.
