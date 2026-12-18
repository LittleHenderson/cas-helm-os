# CAS-HELM OS — Public Cloud Sandbox & Security Audit Repository

[![Live Public Sandbox](https://img.shields.io/badge/Live%20Cloud%20App-AWS%20App%20Runner-10b981)](https://35nvwmc5hh.us-west-2.awsapprunner.com/app)
[![Security Gate](https://img.shields.io/badge/Lantern%200.11.0-0%20Findings-0ea5e9)](#security-architecture)

Public, zero-leak source repository for the **CAS-HELM OS** cloud sandbox web application (`https://35nvwmc5hh.us-west-2.awsapprunner.com/app`, target custom domain `https://www.cas-helm.com/app`, connected with `https://www.caslabai.com`).

This repository is intentionally open for independent static analysis, reachability auditing (**Lantern 0.11.0**, **OpenAI Daybreak**), penetration testing, and skeptic/researcher review.

## What Is Included
- `helm_public_cloud_app.py` — Hardened FastAPI / ASGI public security firewall (`HELM_PUBLIC_MODE=1`) with inline HSTS, CSP, `nosniff`, `SAMEORIGIN`, `no-referrer`, `Permissions-Policy`, CSPRNG `X-Request-ID`, structured JSON request logging, rate limiting (`429`), `128 KB` payload cap (`413`), and zero wildcard CORS.
- `helm_safe_http.py` — Stdlib `http.client` outbound HTTP/HTTPS wrapper with strict scheme + hostname allowlists and response byte caps (zero `urllib.request.urlopen`).
- `helm_ui/` — Full-stack Studio Cockpit (`/app`), 18-Capability Spec Sheet (`/spec`), Plain-English Guide (`/guide`), Milestones (`M0–M8`, `/milestones`), zero-`innerHTML` DOM frontend, and static-only service worker.
- Core deterministic Python modules — `helm_fwsp.py`, `helm_fwsp_neural_os.py`, `tks_meta_valve_controller.py`, `helm_content_firewall.py`, `helm_tool_os_stage1.py`, `helm_cas_harness_glass_house.py`, `helm_chainlink_bridge.py`, `helm_knowledge_of_self.py`.
- `Dockerfile` — Non-root (`UID 10001`), read-only `/app`, OS-patched (`apt-get upgrade -y`), zero-`boto3`, zero-`torch` container.
- `tests/` & `verify_helm_public.py` — Automated pytest suite (`test_helm_public_security.py` public security gate, `test_fail_closed_regressions.py` malformed-input and fail-closed regressions) + `118`-check full-stack security, zero-leak, path-traversal, Meta-Valve, rate-limit, header, and functional gate.

## Quickstart & Testing
```bash
pip install -r requirements.txt pytest httpx2==2.18.1
pytest -q tests/
docker build -t cas-helm-os-public .
# /tmp must allow exec: the voice engine loads its speech library from a temporary folder there.
docker run -d --name helm_test --read-only --tmpfs /tmp:rw,exec,nosuid,size=128m -p 127.0.0.1:8080:8080 cas-helm-os-public
python3 verify_helm_public.py --base-url http://127.0.0.1:8080
```

## Configuration
See `.env.example` for all supported environment variables (`HELM_PUBLIC_MODE`, `HELM_UI_ALLOW_TOOLS`, `HELM_ADMIN_TOKEN`, `HELM_CHAINLINK_SIGNING_SECRET`, `PORT`).

## Security Architecture & Responsible Disclosure
See [SECURITY.md](./SECURITY.md) and [lantern-narratives.md](./lantern-narratives.md).

## HELM Architectural Doctrine & Hardware Law (Owner Standing Order)

See [HELM_ARCHITECTURAL_DOCTRINE_NO_PROMPT_HANDCUFFS.md](HELM_ARCHITECTURAL_DOCTRINE_NO_PROMPT_HANDCUFFS.md): thoroughly study HELM's native cognitive/memory organs first, NEVER restrain or muzzle HELM via prompt-engineering handcuffs, and **ABSOLUTELY NO CPU-bound quantization EVER on HELM** (full-precision unquantized `BF16` GPU only).
