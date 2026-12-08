# Changelog

## 10.0.0-phase1 (2026-12-08)
- **Phase 1 Master Blueprint Complete (`pub-20261208T141535Z`, strictly full-precision BF16 GPU only, 0 CPU quantization):**
  - Added categorized 6-category **Neural Scroll Shelf** (`GET /api/fwsp_os/neural_shelf` + `#neuralShelfDrawer` + `#osShelfPill`) with double-tap immediate launch across Apps & 3D Games, Movies & Music/Voices, HELMitized Higher Selves (100% Lower-Self stack parity), FWSP Cartridges, Quiet-Slot Skill Capsules, and Cloud VMs.
  - Added **7-Second Floating HELM OS Bubble** (`#helmFloatBubbleWrap`, `z-index: 25000`) live over any opened app, movie, browser, or content: retracts to nearest screen edge and fades clear/transparent after 7,000 ms of non-use, supports continuous voice listening until explicit `"Stop listening"` (hard mic off until woken), and expands to list all open apps/content with 1-tap Switch and Close controls.
  - Surfaced all **6 Live Cognitive Organs** (including explicit `Valve & Guards (tks_meta_valve_controller)` tile) across both `/os` and `/app`.
  - Updated `Permissions-Policy` to `microphone=(self)` (keeping camera, geolocation, payment, and usb locked) so continuous browser voice commands work natively on `/os`.
  - Verified `0` Critical / `0` High / `0` Medium / `0` Low findings on `LittleHenderson/Lantern 0.11.0` (`93/100`, Grade A), `10/10` pytest, `105/105` container checks, and `0` Chrome console errors.

## 9.6.1 (2026-12-08)
- Unleashed full 131,072-token Dual-Self runway (65,536 Lower Self on full-precision BF16 GPU + 65,536 Higher Self on Qwen3-235B-A22B) with lean, open-ended constitution and native organ governance.
- Added direct live Higher Self routing (`mode="higher_self"`) with glowing purple `HIGHER SELF LIVE` status badge and strict domain validation (`_isValidWebDomainOrUrl`) so plain-English prompts never misroute into web travel.
- Added interactive **HELM Live In-OS Web Browser** (`/api/fwsp_os/browser_search`) with `Live Web`, `YouTube`, and `Images` tabs, one-tap Quick Sites, and top-left `Browser` pill (`#osBrowserPill`).
- Added native Creator Standing Directive filing (`file_owner_standing_directive`), Complete 24-Ability Master Registry + Pre-Refusal Scan (Gate #3), and Zero Phantom Execution / Zero-Lying Receipt Invariant (Gate #4).
- Added full history-aware, active-CSS-aware UI self-morphing compiled bit-exact into FWSP O4 neural storage, plus virgin-canvas WebGL 3D Orb mounting with ANGLE D3D11 safety.
- Added FWSP Vault Explorer (`helm_fwsp_vault_explorer.py`), Higher Self Bridge (`helm_higher_self_bridge.py`), Lantern App Builder (`helm_lantern_app_builder.py`), Lantern Diagnostics (`helm_lantern_diagnostics.py`), Dynamic Swarm (`helm_dynamic_swarm.py`), CJT/CTT Surgeon (`helm_cjt_ctt_surgeon.py`), and Mail Connector (`helm_mail_connector.py`).
- Verified 0 Critical / 0 High / 0 Medium / 0 Low findings on LittleHenderson/Lantern 0.11.0 (93/100, Grade A) and 103/103 read-only container checks.

## 1.0.1 (2026-12-06)
- Remediated all Lantern 0.11.0 Critical, High, Medium, and Low findings (0 open findings).
- Replaced `urllib.request.urlopen` with scheme/host-allowlisted `helm_safe_http.py`.
- Removed `xml.etree.ElementTree`, `subprocess`, hardcoded temp paths, and all frontend `innerHTML` sinks.
- Enforced `torch.load(..., weights_only=True)`, CSPRNG `secrets.SystemRandom`, and FastAPI `Depends(...)` guards.
- Added automated pytest security suite, `.env.example`, `.gitlab-ci.yml`, `lantern-behaviour.json`, and `lantern-narratives.md`.

## 1.0.0 (2026-12-05)
- Initial public cloud sandbox release on AWS App Runner (`us-west-2`, zero IAM InstanceRole).
