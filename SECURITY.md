# Security Policy

## Scope
This repository contains the public cloud sandbox runtime for **CAS-HELM OS**.
We actively welcome security reviews from automated scanners (**Lantern 0.11.0**, **OpenAI Daybreak**, Bandit, Gitleaks, pip-audit, Trivy) and human researchers.

## Hardening Guarantees Verified on Every Release
1. Non-root container execution (`UID 10001`), read-only `/app` filesystem, and OS package security updates (`apt-get upgrade -y`).
2. Zero cloud SDKs (`boto3` absent) and zero AWS IAM instance roles attached to the runtime container.
3. Zero `innerHTML` DOM sinks, static-only service worker caching, strict allowlisted outbound HTTP (`helm_safe_http.py`), zero `subprocess` execution, and `torch.load(..., weights_only=True)`.
4. Strict `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: no-referrer`, and `Permissions-Policy`.
5. FastAPI `Depends(...)` authentication guards on operator routes, per-IP sliding-window rate limiting (`429`), `128 KB` request body cap (`413`), and fail-closed generic `500` error handling.

## Reporting Issues
Please open a GitHub issue or security advisory on `LittleHenderson/cas-helm-os` with reproduction steps, affected route/file, and expected vs. observed behavior.
