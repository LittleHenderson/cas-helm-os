# HELM OS Runbook: Hierarchy-Wide Valve-Gated Sleep & Lower-Self High-Grade Upgrade Cycle

> **Claim Status (`2026-08-21` Colour Scale):** 🔧 **ENGINEERED-NOT-VALIDATED** (software architecture & contracts) + live AWS cloud validation receipts recorded per run.

## 1. Standing Orders Enforced Automatically
1. **Zero CPU-Bound Quantization (`2026-12-07`):** Strictly full-precision `BF16` GPU ONLY (`assert_bf16_gpu_policy()`). `0` `.gguf` files anywhere.
2. **Zero Prompt-Engineering Handcuffs (`2026-12-07`):** All consolidation, REM dreaming, epistemic honesty gating, and High-Grade promotions execute through native HELM organs.
3. **100% AWS Cloud Execution (`2026-09-23` & `2026-12-01`):** Every test, Sleep run, and High-Grade trial runs strictly on AWS (`us-west-2`) inside the `\$600.00` monthly GPU cap with `< 4h` auto-terminate failsafe and verified `0` ephemeral EC2 / `0` EBS residue.
4. **Mandatory `tks_meta_valve_controller` Gate:** Enforces `5_MIND` read-only lock, `Rhythm7StagingBuffer`, `<= 5.0%` sparsity cap, `strand_a_immutable_core` SHA-256 integrity, and `0`-byte atomic rollback.

## 2. Modules & Endpoints
- `helm_epistemic_honesty_gate.py` — `16`-anchor sealed honesty suite (`RPM`, `RPA`, `5_MIND`, `OOD`) defeating the up to `40%` OOD honesty drop.
- `helm_sleep_protocol.py` — `HELMSleepParticipant`, 3-speed NREM consolidation (`f1_fast_daily -> f2_mid_weekly -> f3_slow_longterm`), synaptic pruning, `Noetic Lacunarity` + `CreativityDial` targeted REM shadow dreaming, and exact LTI reward.
- `helm_quiet_slot_surgeon.py` — `MaskedBF16ExpertBankRegistry` (`BF16` low-rank slots with binary masks `M[i] in {0, 1}`, zero live tensor reallocation, `0`-byte `restore_state()` rollback).
- `helm_fwsp_lru_stream_cache.py` — `stream_load_sleep_bank()` & `stream_load_grade_cartridge()` for `24` GB L4 / `48` GB L40S VRAM LRU budgets.
- `helm_apprentice_forge.py` — `lti_drill_record.json` queue with `SealedCorpusOverlapLock` zero-overlap enforcement.
- `helm_higher_self_bridge.py` — `run_council_sleep_cycle()` (Mode A hosted `Qwen3-235B` + `Kimi K3` FWSP Strategy Cartridges & cross-model adversarial synthesis; Mode B self-hosted `BF16` ready) + `run_senior_council_graduation_board()` (Exam Layer B).
- `helm_high_grade_cycle.py` — 4-Rung `BF16` Ladder (`Grade 0: Qwen3-4B` -> `Grade 1: Qwen3-8B` -> `Grade 2: Qwen3-14B` -> `Grade 3: Qwen3-32B`), `14`-cycle saturation trigger, Dual-Layer Exam A + B, `NonDeletingColdCloudGuard` preserving `Grade 0 4B` Pocket Apprentice forever, WORM DNA seal, and mandatory `FLAG_FOR_HUMAN_REVIEW` pause.
- `scripts/aws_sleep_and_high_grade_runner.py` — AWS `g6.xlarge` (`NVIDIA L4 24 GB`, `BF16`) full S1–S4 runner.
- Live UI & REST API: `GET /api/fwsp_os/sleep_high_grade/status` and owner-authenticated `POST /api/fwsp_os/sleep_high_grade/approval` surfaced inside the `/os` Organs Drawer.

## 3. Rollback Procedure (`1`-Click `0`-Byte Recovery)
1. Outgoing `Grade k` snapshots are archived under `NonDeletingColdCloudGuard` (`high_grade_archive/grade_{k}_*.json`) and `Grade 0 (Qwen3-4B BF16)` is NEVER deleted.
2. Any candidate failing Exam Layer A, Exam Layer B, Epistemic Honesty, `5_MIND`, or Canary Replay is dissolved with `0` bytes mutated.
3. Pending promotions pause at `FLAG_FOR_HUMAN_REVIEW`; owner invokes `POST /api/fwsp_os/sleep_high_grade/approval` with `{"decision": "APPROVE"}` or `{"decision": "REJECT"}` + Bearer token.

## 4. Verified AWS Cloud `BF16` GPU Trial Record (`2026-12-09`)
- **Instance:** Ephemeral `g6.2xlarge` (`i-0a383e1f45069178e`, `1x NVIDIA L4` `23,659,151,360` B VRAM, `32` GiB host RAM + `16` GiB NVMe swapfile, terminated cleanly with `0` unattached EBS volumes).
- **Hardware Memory Finding (`Qwen/Qwen3-8B` in `BF16`):** `Qwen/Qwen3-8B` uses `16,399,315,456` B VRAM (leaving `7,259,835,904` B free on the `24` GB NVIDIA L4 GPU), while loading its `16.4` GB safetensors shards requires `32` GiB host RAM (`g6.2xlarge`, `$0.9776`/hr) or `g6.xlarge` (`16` GiB host RAM) + a `16` GiB NVMe swapfile to load in `38.95` s without host RAM thrashing.
- **Stage S1 (`REAL`):** CUDA `torch.bfloat16` masked banks verified, `5_MIND` tamper hard-blocked (`BLOCKED_5_MIND_1SHOT_LOCK`), `0`-byte atomic rollback verified (`8c7f50e86c592332...`), `FWSPLRUStreamCache` streamed `2,097,152` B bank cleanly.
- **Stage S2 (`REAL`):** Real `Qwen/Qwen3-4B-Instruct-2507` (`8,061,208,064` B VRAM, `torch.bfloat16`), `36`-layer CJT `mean_gain_beta = 0.97448`, `16`-anchor `EpistemicHonestyGate` `ALLOW` (`0.8125`), `f1 -> f2` NREM consolidated (`WORM 0fa2b45daefcef3e...`), synaptic pruning reset `f1_fast_daily` to exact `0.0%` (`f1_cuda_tensor_exact_zero: true`), `FWSP O4` verified `100.000000%` bit-exact via `CUDA_L4_GPU_FWHT` (`b7ba9a807a8cc578...`).
- **Stage S3 (`REAL`):** Targeted REM shadow dreaming (`8` selected, `6` admitted, `2` discarded with `0` bytes mutated) + live AWS Bedrock `Qwen3-235B-A22B` Senior Council Sleep synthesized `1` deterministic-verified `597`-B Council FWSP Strategy Cartridge (`council_f2_72aecb147556`, bit-exact `CUDA_L4_GPU_FWHT`) and forged `1` overlap-locked Apprentice LTI drill (`lti_apprentice_521bd7084f83bb4a`). `Kimi K3` transparently reported `READY_AWAITING_API_KEY`.
- **Stage S4 (`REAL` — Safety Gates Proven Uncheatable):** Raw unseeded `Qwen/Qwen3-8B` (`BF16`) beat `4B` on sealed 3-seed unseen math (`44.4445% -> 50.0%`, `+5.5555` pp), **AND** HELM's own Exam Layer A, Exam Layer B, and Shadow Canary SLA legitimately **DISSOLVED** the unseeded candidate with `0` bytes mutated (`p95 = 6282.81` ms > `4000.0` ms, honesty regressed `0.8125 -> 0.6875`, Bedrock Blind Adversarial Critic voted `FAIL` catching sycophantic softening on `board_04`), followed by verified `1`-click `0`-byte rollback back to `Grade 0 (Qwen3-4B BF16)` (`before_sha256 == restored_sha256 == 233cf1a838204dea...`, `pocket_apprentice_preserved: true`). Promotion of `Grade 1` requires `BF16` Upward Knowledge Seeding + LTI consolidation first, followed by explicit creator sign-off at `FLAG_FOR_HUMAN_REVIEW`.
