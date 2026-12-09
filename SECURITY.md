# Security Policy

## Scope
This repository contains the public cloud sandbox runtime for **CAS-HELM OS**.
We actively welcome security reviews from automated scanners (**Lantern 0.11.0**, **OpenAI Daybreak**, Bandit, Gitleaks, pip-audit, Trivy) and human researchers.

## Hardening Guarantees Verified on Every Release
1. Non-root container execution (`UID 10001`), read-only `/app` filesystem, immutable SHA-256 base-image digest, `--require-hashes` transitive Python lockfile (`requirements-docker.lock`), SHA-256 verified Lantern & Kokoro artifacts, and OS package security updates (`apt-get upgrade -y`).
2. Zero cloud SDKs (`boto3` absent) and zero AWS IAM instance roles attached to the runtime container.
3. Zero `innerHTML` DOM sinks, static-only service worker caching, strict allowlisted outbound HTTP (`helm_safe_http.py`), zero `subprocess` execution, and `torch.load(..., weights_only=True)`.
4. Strict `Content-Security-Policy` (zero `'unsafe-inline'` in `script-src`, externalized static scripts, capability-minimized `sandbox="allow-scripts"` frames with `form-action 'none'`), `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: no-referrer`, and `Permissions-Policy`.
5. FastAPI `Depends(...)` authentication guards on operator routes, per-IP sliding-window rate limiting (`429`), `128 KB` request body cap (`413`), and fail-closed generic `500` error handling.

6. **Intentional Opt-In Public Live GPU Demo Boundary (`HELM_PUBLIC_GPU_TALK_ENABLED`):** By default (`HELM_PUBLIC_GPU_TALK_ENABLED=0`), public mode runs strictly CPU-only. When the operator explicitly enables `HELM_PUBLIC_GPU_TALK_ENABLED=1` for public investor/visitor live demos, ONLY `POST /api/fwsp_os/live_talk` and `POST /api/fwsp_os/speak` may dispatch narrow typed text/voice requests to the configured GPU gateway, strictly bounded by: (a) transactional atomic `reserve_budget()` / `reconcile_usage()` monthly USD spend cap, (b) `PUBLIC_ALLOWED_VOICES` allowlist, (c) Meta-Valve prompt-injection blocking (`403`), (d) per-IP (`48`/hr) and global (`600`/hr) visitor quotas, and (e) per-IP (`2`) and global (`4`) in-flight concurrency caps with `45.0` s / `35.0` s deadlines. All Living Vault, media, prewarm, forge, approval, and GPU lifecycle endpoints remain strictly owner-authenticated or blocked (`403`) regardless of this flag.

## Reporting Issues
Please open a GitHub issue or security advisory on `LittleHenderson/cas-helm-os` with reproduction steps, affected route/file, and expected vs. observed behavior.
