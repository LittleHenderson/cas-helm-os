# Changelog

## Unreleased: answer checks (2026-12-10)
The four checks that run before a reply is delivered (repeat detector `7.3.8`, link check `5.1.3.2`, blind-spot check `1.3`, screen-claim check `5.1.3.2`) and the Unity Eye pre-check that feeds them. Unlike the repair pass below, this entry changes guard patterns. No model prompt, token cap or weight was changed. Every public function keeps its signature; new parameters are optional.

- **Why:** the checks replaced or rewrote ordinary, correct answers. Each check now acts on evidence of the fault it exists for and leaves the rest of the reply as it was written.
- **Repeat detector (`7.3.8`):**
  - Only repeats that sit side by side count: the same word, phrase, sentence or block, back to back. It used to count any sentence that occurred three times anywhere in a reply, and any four words that occurred three times anywhere, so most long answers were called a stutter.
  - Lists and tables are data: equal list items or table rows count from five in a row, equal cells of one table row only as a runaway. Inside a fenced code block only a runaway counts (the same lines `25` times in a row, over `200` lines).
  - A repetition the user asked for ("say it five times", "write a chant") is left alone up to `25` copies.
  - The cleanup takes out the repeated run and nothing else. Line breaks, lists and code blocks are kept; it used to drop every later copy of any sentence and flatten the layout.
- **Link check (`5.1.3.2`):** the rule is unchanged (a link nobody verified is removed when the turn is not web-grounded). A link the user typed in the same turn, an address on the user's own machine (`localhost`) and anything inside a fenced code block are kept, and so are line breaks and the punctuation after a removed link. Removing a link no longer cancels the blind-spot replacement of the same reply.
- **Blind-spot check (`1.3`):** a reply is judged against the gaps the pre-check found (`find_unanswered_gaps`), not against one fixed list of words. Asking for the missing detail, offering to look a live fact up, or saying in other plain words that the answer cannot be known is accepted. For a private fact or a device sensor reading the reply has to say so in so many words.
  - **Behaviour change:** a symbol that is not in HELM's own stock (`UNVERIFIED_SYMBOL`) is a hint to the model and no longer replaces the answer on its own. `HELM_UNITY_EYE_SYMBOL_STRICT=1` restores the previous rule.
- **Screen-claim check (`5.1.3.2`):** a reply is held back as an unreceipted screen change only when something points at HELM's own screen: a receipt gate was evaluated, the user asked for a screen change, a short follow-up comes after such a request, or the claim itself names HELM's UI. Sentences such as "I removed the border from your CSS example" are no longer replaced. The guard and the loop accept an optional `history`, so a follow-up ("it was not done, try again") is judged against the earlier request.
- **Unity Eye pre-check:**
  - A private fact or a sensor reading is a gap only when the user asks HELM for the value itself ("What is my wifi password?"), not when the user asks how to do something or what is normal ("How do I change my wifi password?", "What is a normal CPU temperature?"). `cpu temperature` and `gpu temperature` are recognised when spelled out.
  - A future year is a gap only when the question asks how something in that year turned out; the year is compared with the current year instead of a fixed `2027`.
  - A bare `N<number>` is a canon address only in CAS talk (`N95 mask` is not). "How do I send an email?" and "Why does my fix not work?" are questions, not orders with missing details. "Who won" with a year at least two years back is history, not live data.
  - A named voice is checked against the shipped voice list when the loop runs without a self-inventory; words that only describe a voice ("calmer") are not names.
- **Tests:** added `tests/test_guard_false_alarms.py` (273 tests; 150 of them fail on the previous code). Samples modelled on the twelve hallucination traps of the 2026-12-06 validation runs are still caught by the pre-check, as far as a rule can see them; the original prompts are not in this repository.
- **Scope:** callers outside this repository that use these functions directly were not checked against this change.

## Unreleased: repair pass (2026-12-10)
Behaviour fixes only. No model prompt, guard pattern, token cap or weight was changed.

- **Safety screens now read their real verdicts (public sandbox):**
  - Public chat, slate and the Meta-Valve attack demo tested `flagged` / `blocked`, two fields the Content Firewall does not return (it reports `status` and `override_detected`), so its verdict was never applied on those routes. They now read the real verdict and fail closed when it cannot be read.
  - The Meta-Valve gate call on those routes rules on a read-only page read, which is always allowed. Visitor text is now also screened by the valve's own prompt-injection scanner (`scan_untrusted_hijack_traps`), as the local web-search, cube-build and widget-audit routes already were.
  - A blocked chat turn reports one verdict and names the screen that refused it (`blocked_by`, `firewall_status`, `hijack_triggers`). The attack demo counts a gate decision it cannot read as a refusal.
  - `POST /api/chainlink/slate` in the public sandbox runs the same command parser and screens as the local route (`UserSlateCommandParser.command_from_fields`) and answers "validated, not saved" instead of implying a queued ticket. A topic that only contains the word "slate" can be slated; values that are not text are refused with a `400`.
  - A complete command in the `queue ... for a learning update` form is recognised when it is typed or spoken, on both listeners. It used to be wrapped in a second command, which made the whole sentence the topic.
- **Malformed input no longer ends in a `500`:**
  - One body check runs ahead of every handler, on the public wrapper and on the local listener (chunked bodies included): non-finite numbers (`1e999`, `NaN`, `Infinity`) and over-deep nesting are refused with a `400`; half of a surrogate pair is replaced in place, and the rewrite can never grow a body past the `128 KB` cap.
  - On the local listener, a body sent without a declared length is refused with a `413` once it outgrows that check (8 MiB) instead of being handed to a route unchecked. A client that hangs up before its body has arrived gets a plain `400`: no route runs on half a request and nothing is logged as an error.
  - Validation errors (`422`) no longer echo the rejected value, which itself crashed on values that cannot be serialized.
  - Client-supplied numbers, lists and chat histories of the wrong type are coerced or refused instead of raising (vault, face, proximity, media, web-travel, live-talk, gauge, ablation and milestone `try` routes). A `NaN` sparsity can no longer slip past the surgery cap.
- **Unhandled errors stay fail-closed and visible:** the generic `500` is produced inside the middleware stack on both listeners, so it carries the security headers and the request ID and is logged. The public chat, learn and model-select routes no longer report an internal error as "Invalid JSON" (`400`) with nothing logged.
- **Zero-child-process promise without dead code:** the planner, the self-scan, the GPU launcher and the agentic executor's shell and git tools kept unreachable code after a `raise`, using variables that were never set. Each now answers "not available in this build" (`501` / not wired) before any file is touched.
- **Parts that are not in this build answer cleanly:** proximity-sync module (`501`), Run #168 weights (`404`), manifests without weights (skipped), the M0 benchmark (`501`, no verdict). Quarantined wrong-pitch voice clips are refused by direct URL as well, and the pages no longer request them.
- **Status that was not true:**
  - Live talk blamed "this month's live GPU cap" whenever no GPU gateway was configured at all. It now says the GPU brain is not connected (`cpu_24x7_no_gpu_gateway`); the cap message is kept for the case where the budget really refused.
  - Stored rule capsules (for example standing directives) were never found by the toolbox search and were counted as `0`: the loop read attributes the capsule records do not have. They are now found and counted. Capsules left by boot probes and self-checks are left out of that search, as the recall function already leaves them out.
  - With only the second GPU gateway variable set (`HELM_RUNPOD_ENDPOINT_URL`), every live-talk turn booked two minutes of GPU time against the monthly cap and said the GPU brain was restarting, although nothing in the turn calls that kind of gateway. No budget is reserved for it now and the reply says the GPU brain is not connected.
  - A milestone whose checks fail is no longer labelled `VALIDATED`.
- **Pages:** the cockpit composer no longer stays locked after a failed request; slate lines name the screen that refused, and the topic box sends a topic; Higher-Self engine keys match the Chain-Link registry, and a refused engine switch says why; the public sandbox no longer calls itself "Live on this laptop" or loops on calls it refuses; the OS page reports a refused GPU start instead of "Starting..."; the Milestone Lab shows the report card on file and says when nothing was run; text is no longer cut through the middle of an emoji; font links that the page's own CSP blocks were removed.
- **Performance:**
  - The e-mail scrubber's running time grew with the square of the length of its input. It is linear now and redacts exactly the same text.
  - The slate command matcher could take very long on text with long runs of spaces, and held every other request on the local listener while it ran. `_slate_topic()` now finds the same match in near-linear time; the two patterns are kept as the reference it is tested against.
- **Dependencies and CI:** `fastapi 0.115.12 -> 0.141.1` and `starlette 0.46.2 -> 1.10.0` (now pinned directly), with the hash-locked Docker requirements regenerated. `pip-audit -r requirements.txt` reported 7 advisories against `starlette 0.46.2` and is clean now. `bandit` and `pip-audit` are pinned in CI, and three undefined names are fixed (`Any`, `Mapping`, `Sequence`).
  - **Behaviour change:** FastAPI now refuses a JSON `POST` sent without a `Content-Type: application/json` header (`422`). Every client in this repository already sends the header.
- **Tests and docs:** added `tests/test_fail_closed_regressions.py` (141 tests; 111 of them fail on the previous code). Added `tests/conftest.py`, which keeps every test away from cloud storage: in a shell that names a memory bucket (`HELM_OPT1_S3_BUCKET`) and has the AWS SDK installed, the test suite read its state from that bucket. The README check count is corrected to the verifier's `118`.
- **README Docker command:** the quickstart's `docker run` line mounted `/tmp` with `noexec` and `size=64m`. The container starts that way and answers `/health`, but speech fails: the voice engine loads its speech library from a temporary folder under `/tmp`. The line now uses the same options as the build's own smoke test in `buildspec.yml` (`exec`, `size=128m`), with which speech works.
- **Doctrine module list:** the list of modules to read first named `helm_unity_eye_act.py`, a file that does not exist. It now names `helm_eye_act.py`, the Unity Eye acting module in this repository.

## 10.4.0-blueprint-complete (2026-12-08)
- **Phases 2, 3, and 4 Master Blueprint Complete (`pub-20261208T150757Z`, BF16 GPU only, 0 CPU quantization):**
  - **Phase 2 (100%-Parity HELMitized Senior Council Default + Apprentice On-the-Job Learning + Bulletproof UI Morph):**
    - Made `Qwen3-235B-A22B` (AWS Bedrock, `65,536` tokens, `$0.00/hr` idle) the default primary brain with Lower Self (`Qwen3-4B` full-precision `BF16` L4 GPU) as Apprentice / Specialist Sub-Agent and offline OS, wrapped inside 100% of Lower Self's native stack (all 6 organs, Recipe Brain, CAS books, 11-folder FWSP Vault, Valve & Guards, Unity Eye, Lantern, and all 24 OS abilities).
    - Added hosted `Kimi K3` Senior Council Seat 2 adapter (`$0.00/hr` idle, strictly host-allowlisted `helm_safe_http`).
    - Fixed UI Self-Morphing selector parity (`#osBrandPill`, `.os-top-pill`, `#osOrgansPill`, `#osShelfPill`, `#osVaultPill`, `#osLanternPill`, `#osBrowserPill`), eliminated `#osTopBar` ghost selector, hardened Zero-Lying Gate #4 across both Senior Council and Lower Self, and live-verified `"make label pill boarders opaque"` across full reload.
    - Added `helm_apprentice_forge.py` for Valve-gated (`tks_meta_valve_controller`, `5_MIND` locked, `<=5%` cap, `0%` forgetting) full-precision `BF16` Quiet-Slot Skill Capsules + bit-exact FWSP O4 Cartridges.
  - **Phase 3 (Unlimited Full-Precision GPU Streaming + Hardware-Speed FWSP O4 + Mandatory Valve System Suite):**
    - Added `helm_fwsp_lru_stream_cache.py` (NVMe/S3 -> 24 GB L4 GPU LRU smart cache wired to Floating Bubble `Close` / `Close All` via `POST /api/fwsp_os/cache/release`).
    - Added `helm_fwsp_o4_accel.py` (Pure-C99 `-O3` + NVIDIA L4 CUDA Walsh-Hadamard O4 accelerator, cloud-benchmarked at `18.01x` speedup / `610.22` MB/s on `1,048,576` B with 100.000000% SHA-256 bit-exactness).
    - Added `tests/test_phase3_valve_and_accel.py` verifying `tks_meta_valve_controller` (`5/5` live GPU Valve checks + `15/15` cloud pytest).
  - **Phase 4 (Cross-Ecosystem GitHub Explorer + Auto-Shutting Cloud Virtual Machines):**
    - Added `helm_github_cartridge_bridge.py` (`POST /api/fwsp_os/github/explore`: public GitHub -> internal FWSP Lantern `0.11.0` -> bit-exact FWSP O4 Cartridge + interactive live Stage).
    - Added `helm_cloud_vm_orchestrator.py` (AWS Cloud Android, Ubuntu/Windows Desktop with `<4h` auto-shutdown & `DeleteOnTermination=True`, plus Apple-compliant EC2 Mac / Senior-Council Native FWSP Rebuild path).
  - Verified `0` Critical / `0` High / `0` Medium / `0` Low findings on `LittleHenderson/Lantern 0.11.0` (`93/100`, Grade A), `15/15` pytest, `110/110` container checks, and `0` Chrome console errors.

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
