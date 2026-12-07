# Changelog

## 1.0.1 (2026-12-06)
- Remediated all Lantern 0.11.0 Critical, High, Medium, and Low findings (0 open findings).
- Replaced `urllib.request.urlopen` with scheme/host-allowlisted `helm_safe_http.py`.
- Removed `xml.etree.ElementTree`, `subprocess`, hardcoded temp paths, and all frontend `innerHTML` sinks.
- Enforced `torch.load(..., weights_only=True)`, CSPRNG `secrets.SystemRandom`, and FastAPI `Depends(...)` guards.
- Added automated pytest security suite, `.env.example`, `.gitlab-ci.yml`, `lantern-behaviour.json`, and `lantern-narratives.md`.

## 1.0.0 (2026-12-05)
- Initial public cloud sandbox release on AWS App Runner (`us-west-2`, zero IAM InstanceRole).
