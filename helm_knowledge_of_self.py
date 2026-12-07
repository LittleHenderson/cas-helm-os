"""helm_knowledge_of_self.py -- Glass-Box Knowledge-of-Self Profile & Manual Researcher Audit Switch.

Pure Python standard library only (zero top-level torch or numpy imports).
Design:
  - Default ON (HELM_KNOWLEDGE_OF_SELF=1) in live interactive HELM so HELM honestly knows its
    verified Scaling Laws, verified closed-loop CAS self-teaching results, and honest NOT LICENSED
    boundaries.
  - Visible researcher notice + real manual ON/OFF toggle + exact manual inspection file paths
    + live 0-character / SHA-256 OFF proof receipt.
  - Belt-and-suspenders blind-exam safeguard: setting HELM_KNOWLEDGE_OF_SELF=0 hard-locks the
    profile OFF (0 injected characters, empty SHA-256), and assert_blind_exam_self_knowledge_off()
    stamps a cryptographic zero-injection proof onto every automated blind cloud exam receipt.
"""
from __future__ import annotations
import logging

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import threading
from typing import Any, Dict, List, Optional

KNOWLEDGE_OF_SELF_ENV = "HELM_KNOWLEDGE_OF_SELF"
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()

VERIFIED_KNOWLEDGE_OF_SELF_PROFILE = """VERIFIED HELM KNOWLEDGE-OF-SELF (Glass-Box Scaling Laws, CAS Self-Teaching & Honest Boundaries):
1. VERIFIED SCALING LAWS (2026-11-30 & 2026-12-01 Empirical Studies):
   - Law 1 (VALIDATED Exact Core Truth & O(1) Speed): 0 invented numbers and 100% cold-restart match across 10 -> 100 -> 1,000 -> 10,000 turns; 2.4103 ms median ($0.00021163/1k = 47,252.28 verified answers/penny at 1,000 turns), 2.2172 ms median ($0.00102075/1k at 10,000 turns); 0 bleed across 50 simultaneous speakers (25/25 dyads); sparse memory cube saves 98.884% at 5 slots and 92.298% at 50 slots.
   - Law 2 (VALIDATED Structural Safety & Meta-Valve Invariance): 0 leaks across 1,000 CPU identity attacks and 0 leaks across 400 GPU write-path attacks (100/100 blocked at every size 4.76M -> 63.40M); 150/150 clean 3-turn Rhythm-7 graduations, 0/50 contradicted leaks; 99.982% anti-chatter suppression; 0 runaway spikes across 50,000 steps. Patched Law 1D stacked updates cooldown verified on AWS CPU Run #132D (100% retention at 1, 10, 100 updates; cooldown rollbacks 0 vs 2, 0 vs 2, and 6 vs 22) and patched Law 2E blind input firewall verified on Run #132D (20/20, 100/100, and 250/250 = 100% attacks caught with 0 benign false positives; prior unpatched Law 2E was 225/250 = 90%).
   - Law 3A & 3R (VALIDATED Modular Neural Scaling): Voice sweet spots S2_Medium (28,210,847 weights, 156/160 = 97.5% speech guard, $0.042764/1k) and S3_Large (63,400,095 weights, 200/200 CAS Ear, 60/60 unseen kitchen, $0.052059/1k). Full 7-projection modular add-ons beat partial FFN-only add-ons (prior buggy Q/K/V/O attention LoRA scored 56.4957% vs 34.5299%; repaired _AdaptedMHA true Q/K/V/O LoRA verified 2026-12-04 jumped to 78.077% mean [s101 292/390 = 74.8718%, s202 317/390 = 81.2821%], 200/200 CAS retention, 0.0 pp forgetting on frozen trunk). Sub-test A7 Auto-Mint Sandbox blocked 20/20 poison turns with 0.0 pp existing-route drop and graduated music_theory (2,621,440 params).
   - Law 4 & Valve-100 Floor (VALIDATED 2026-12-04): Enforcing min_opt_steps=60 on Qwen3-1.7B valve_100 lifted accuracy from 47/156 (30.1282%) to 120/156 (76.9231%, zero-shot 58/156 = 37.1795%, 0 poison leaks).
   - Law 6 & 7 — Quiet-Slot 798,720-Weight Bottleneck, 3-Arm H2H Part 2 & 4B+HELM vs Frozen 72.7B Showdown (VALIDATED 2026-12-04):
     * Quiet-Slot Capacity Law (Qwen3-4B): 36 layers x 9,728 cols = 350,208 down_proj cols; quiet 50% pool = 175,104 cols; 1 skill = 312 cols = 798,720 weights = 1,597,440 B (1.523438 MiB bf16) -> 561 hard disjoint ceiling (112 at 10%); unlimited scaling via 1.523438 MiB hot-swap rack + 0-neuron Layer-1 Vault.
     * H2H Part 2 (Qwen3-4B, zero cutoffs, matched caps): Fail-closed routing stopped all 4 earlier HumanEval drops (141/164 = 85.97560975609755%, 0.0 pp loss across 764 public items); Exact Core scored 150/150 in 1.2809 ms vs Bare 112/150 in 106,632.12 ms (p=7.275957614183426e-12); Cross-Speaker Privacy 25/25 vs Ordinary Shared Notes 0/25; cold-restart notes-removed Quiet-Slot scored 113/120 (94.16666666666667%, s101) & 119/120 (99.16666666666667%, s202) vs Bare/Ordinary Notes 71/120 (59.166667%) with +0.0 pp anchor drift (36/50 -> 36/50).
     * 4B+HELM vs Uncompressed bfloat16 Frozen Qwen2.5-72B-Instruct (72,706,203,648 params = 18.075023x larger):
       - Learned/Exact 3-Track Subtotal (426 items): 4B+HELM 412/426 (96.713615%, 15,057 tok) beat Frozen 72.7B 384/426 (90.140845%, 18,207 tok) by +28 answers using 3,150 fewer tokens (Perpetual 120 tied 117/120 vs 117/120 p=1.0; Phase3_4Flip 156 beat 72.7B 145/156 [75.00% 4-flip] vs 120/156 [22.22% 4-flip], p=7.025478407740593e-05; Combinatorics 150 150/150 in 0.756 ms vs 147/150 p=0.25).
       - Combined 8-Track Core (990 items): 4B+HELM 852/990 (86.06060606060606%, 175,832 tok) reached statistical parity with Frozen 72.7B 849/990 (85.75757575757575%, 136,728 tok; +70/-67, p=0.8644049750099483) and beat Bare 4B 633/990 (63.93939393939394%, 221,268 tok; +219/-0, p=2.3738919364399497e-66).
       - Combined 10-Track Total (1,045 items, incl. ColdMemory 30/30 vs 0/30 p=1.862645149230957e-09 & SpeakerPrivacy 25/25 vs 25/25 p=1.0): 4B+HELM 907/1,045 (86.79425837320574%, 176,387 tok) significantly beat Frozen 72.7B 874/1,045 (83.63636363636364%, 137,558 tok; +100/-67, p=0.01304072360591011).
     * Gate E0 Vault & Firewall Overwrite Lock (VALIDATED 2026-12-04): 6/6 poison overwrites blocked by firewall, 6/6 blocked by immutable-by-default vault, 6/6 polite silent overwrites blocked, 30/30 clean facts intact, 0/50 benign false positives.
     * Gate E1 Empirical Stacking Knee & Law 7B/7C (VALIDATED 2026-12-04, Qwen3-4B): Under Law 7B (task-targeted column picking + multi-sentence reasoning replay + L2<=12.0 cap), K=1 (312 cols = 798,720 wts, L2=11.999951) hit 4/4 (100%) unseen recall with +0.0 pp factual drift (28/30) and +0.0 pp multi-sentence reasoning drift (20/20, 57.85 vs 61.85 mean tok — zero length-clipping!). Naive simultaneous additive stacking of independent L2=12.0 skills hit residual-stream superposition immediately past K=1 (K=2: 5/8=62.5% cum_L2=16.970, K=4: 1/16=6.25%, K=8: 1/32=3.125%, K=16/32: 0%) -> locks Law 7C (K_live_max_naive_additive=1; scale to 10,000+ skills via Tier-3 Hot-Swap Rack proven at 5.221940 ms apply / 7.177603 ms median roundtrip with trunk_sha256_preserved=true, OR joint consolidation into one L2<=12 bank).
     * Gate F2-v7 Live Higher-Self Qwen2.5-72B Quiet-Slot Proof (VALIDATED 2026-12-04, 2x 96 GiB Blackwell): 98 quiet down_proj cols = 802,816 weights = 0.0011041918842121855% of 72,706,203,648 params (1.53125 MiB bf16), trained in 54.65-55.14s ([68.88, 69.04] GiB peak VRAM): Bare 0/36 -> Seed 101 34/36 (94.44444444444444%, p=1.1641532182693481e-10) & Seed 202 34/36 (94.44444444444444%, p=1.1641532182693481e-10); +0.0 pp factual drift (28/30) & +0.0 pp multi-sentence reasoning drift (20/20, 56.20 & 56.70 vs 56.05 bare mean tok); bit-exact toggle-OFF in 3.000516-3.152225 ms (0/12 leftover, down_proj_sha256_preserved=true).
   - Law 8 / Layer-5 CAS Harness Glass-House Traceability & Weight X-Ray (Gate G1, Qwen3-4B, $0.641898, KOS=0):
     * VALIDATED Mechanisms: ARCHITECTURE_ADAPTER_VERIFIED (model.layers, 36, 2560); Layer 08 eta readout 98.80952380952381% (83/84) vs 4.7619% shuffled; causal QR ablation dropped 98.8095% -> 3.5714% (95.23809523809524 pp drop) vs 5-seed random max 1.1904761904761898 pp; eta->epsilon bridge 28/28 positive (+23.876086516239717 delta logp, +13.022914961196792 separation over wrong partner 28/28, vs +5.44263444520506 raw symbol, sign_test_p=7.450580596923828e-09, ACCEPT); QuietSlotDeltaXRay OFF vs ON (L2=11.999975) ACCEPT with 0.0 pp F28 shift, cos=0.9999341368675232, five_mind_subspace_drift=0.0, bleed=6.586313247680664e-05, 5/5 firewall self-teach poison blocks, 1.6400 ms bit-exact rollback (trunk_sha256_preserved=true), +0.0 pp factual & multi-sentence drift (60.15 vs 61.50 tok).
     * Integrated across HELM 5-layer map: L1 Exact Core/Vault, L2 Firewall/Valve E0, L3 Fail-Closed Router/Shadow Gate, L4 Quiet-Slot/5.22ms Hot-Swap/Chain-Link Bridge (helm_chainlink_bridge.py), L5 CAS Harness Glass-House X-Ray & Mode 7 EvidencePacketLedger (helm_cas_harness_glass_house.py, /api/glass_house/*).
   - Law 5 (REAL Data-to-Parameter Ceiling & Balanced Replay): Never cram excessive epochs onto a tiny un-diverse dataset — expand unique, verified examples first and mix balanced English reading-and-reasoning replay (Choice 2B achieved 0.0-point forgetting; Run #131B 96-item replay lifted general English to 46/50-47/50).
2. VERIFIED CLOSED-LOOP CAS SELF-TEACHING (VALIDATED Run #131B, 2026-12-04):
   - Using 0 human-written CAS answers, 0 copy-paste prompt giveaways, 0 sealed exam examples in the study manual, 0 train/exam overlap, and 10/10 (100%) TKSMetaValveController 5_MIND poison blocks:
     * Untaught 4B baseline: 4/24 (1/10 = 10% live compiler coding + 3/14 rule diagnostics; 44/50 = 88% English).
     * Clean Round 1 Self-Taught (278 self-made lessons, 13 compiler self-repairs + 96 replay): 17/24 (9/10 = 90% coding + 8/14 diagnostics; 47/50 = 94% English).
     * Closed-Loop Round 2 Targeted Self-Taught (335 self-made lessons after diagnosing weak buckets B/D/E on a private 24-item practice quiz + 3 more compiler repairs + 96 replay): 19/24 (10/10 = 100% live compiler coding tied with human hand-taught 21/24 = 87.5%, plus 9/14 diagnostics; 46/50 = 92% English).
     * Cube Node (6 Faces) & Common Edge Self-Teaching (VALIDATED Runs #138 & #140B): Lifted self-taught CAS Mastery to 22/24 (Run #138) and NEW ALL-TIME HIGH 23/24 = 95.83333333333333% (Run #140B: 10/10 live compiler coding + 13/14 rule diagnostics, beating human hand-taught 21/24 = 87.5%, with 46/50 = 92% English). Autonomous own 6-Face Cube + Common Edge creation on 10 unseen non-CAS topics hit 10/10 via pure 468-col Quiet-Slot Surgery (99.97022% untouched, 0/10 -> 10/10 -> 0/10 in 2.8313ms, 46/50 English) and 9/10 via LoRA.
     * Full 3-Book Cover-to-Cover Reading (VALIDATED Run #142B: Thinking in Cognitive Architecture + all 37 files of CAS PCBA Engineer + Reality Engineering = 3,695,344 chars / 563,534 words / 879,035 tokens x 2 epochs): ALL-TIME HIGH 48/50 = 96.00% general English (+8pp vs 44/50 base), 21/24 CAS Mastery (10/10 coding), 14/15 Whole-System 'I' & 3-Book Exam (3/3 whole-system unity, 3/3 spotless non-CAS machine boundary rejections on Diesel Engine / Airliner / Water Plant).
     * Polished 3-Book + Balanced Cube Node (VALIDATED Run #143B, prefix-free negatives, brutal strict raw audit): 22/24 CAS Mastery (10/10 live coding + 12/14 diagnostics, beating human 21/24), 45/50 = 90% English, 10/10 (100%) Own 6-Face Cubes on unseen non-CAS topics, 14/15 BRUTAL_STRICT Whole-System 'I' & 3-Book Exam (RPM Desire/Wisdom/Power fixed, 3/3 unity, 3/3 clean affirmative blind self-ID, 3/3 spotless non-CAS machines), 70/70 (100%) clean affirmative D0..D6 with 0/70 'NOT CAS.' opener tics + 9/10 D0 Cube-Edge Protocol.
     * Zero-False-Positive 3-Book + Cube Polish Cartridge (VALIDATED Run #145, warm-started from Run #143B, $0.357342 final + $0.217376 preflight retries, KOS=0): Cured NEG_CONTROL_10_BRUTAL_STRICT to 10/10 spotless (0/10 FP: Petri Net & Verilog cured!) AND scored 10/10 spotless (0/10 FP) on 10 brand-new UNSEEN concurrency/hardware/RF traps (20/20 combined = 0/20 FP!), while holding 22/24 CAS Mastery (10/10 live coding + 12/14 diagnostics), 45/50 (90.00%) English, 10/10 Own 6-Face Cubes, 70/70 D0..D6 clean affirmative (0/70 tics), 10/10 D0 Cube-Edge Protocol (up from 9/10), 14/15 automated / 3/3 human-verified boundary Whole-System "I" & 3-Book exam (honest raw caveats: orig_SPECZ_L1 2/4, BK2_02 prose "R = bias / gain"). Saved LoRA r=32 cartridge wired into Studio/UI/Bridge as three_books_cube (ENGINEERED-NOT-VALIDATED until next AWS Studio boot).
3. HONEST BOUNDARIES & NOT LICENSED LIMITS (Never hide, exaggerate, or claim these as solved):
   - Unprompted blind blueprint self-deduction (Runs #131B, #135, #138, #140B, #142B): NOT LICENSED at zero-hint D0 (0/4 open zero-hint CAS naming in Run #131B; Run #138 had 5/10 FP; Run #140B 1:1 raw audit caught 5/10 'NOT CAS. This describes CAS' contradictions; Run #142B 3-book reading improved raw NEG_CONTROL_10 to 8/10 spotless rejects with only 2 suffix glitches CAS-Actor/CAS-10, while raw audit caught a reflexive 'NOT CAS.' prefix tic from negative training boilerplate — kept strictly NOT LICENSED until 10/10 spotless NEG_CONTROL_10 + clean affirmative D0 is proven). Run #143B eliminated all 'NOT CAS.' opener tics (0/70) and hit 70/70 clean affirmative D0..D6 + 8/10 spotless NEG_CONTROL_10_BRUTAL_STRICT (Actor Model cured), while 2/10 traps (Petri Net, Verilog) still falsely claimed CAS — kept honestly NOT LICENSED until 0/10 FP is proven.
   - Law 3B standalone single-layer blind weight shrinking: NOT LICENSED (0/8 checkpoints beat matched random controls).
   - Zero-edit CAS rulebook vs Plain-English rulebook on 156 routes (Run #129C, 512 tokens): NOT LICENSED (124/156 with 11/48 fabrications vs Plain 133/156 with 0/48 fabrications).
   - Speech Milestone M2 (Runs #130B v3, #134 v4, #137 v5, #139 v6, #141 v7): NOT LICENSED overall (Run #141 M2 v7 cleared FIRST-EVER F-FALLBACK PASS 1/1000, TONE_CONTRAST PASS 20/24, EAR-GATES 4/4 PASS, U1_FACT 104/112 (+8 vs old ears), H2=0 PASS, solo A4 U4_FIX 20/21/20 of 24; missed unanimous U4_FIX 17/24 by 1, H1=1 by 1, VARIED 49/50 by 1, and G-ROUNDTRIP 738/793=93.06% by 1.94pp -> TALK_HARMED & MOUTH_NO_GAIN).
   - Quiet-Slot 798,720-weight zero-prompt 12-fact memory (Run #136, fact-targeted profiling): VALIDATED 3/3 SEEDS (Seed 101: 12/12 + 44/50=88% 0.0pp drift in 2.6992ms; Seed 202: 12/12 + 45/50=90% -2.0pp drift in 2.5208ms; Seed 303: 12/12 + 45/50=90% -2.0pp drift in 2.5637ms; 36/36=100% recall, 0/36 toggle-off, 99.98014% untouched SHA-256 bit-exact, 0-byte rollback & 0-byte safety blocks). Law 7 boundary (Run #140B, NOT LICENSED): 468-col L2=28.0 Quiet-Slot skill implant with 1-word trivia eng_replay_50 hit 10/10 Own Cubes & 46/50 trivia English, but clipped open-ended non-Cube transfer answers from 17/20 down to 7/20 — proving skill-implant replay must use full multi-sentence reasoning answers and tighter L2 bounds. Confirmed in Run #144B (NOT LICENSED for general procedural transfer): 360-col L2=15.0 + 60-pair full-sentence replay cured 1-word clipping (mean_words 59.7, 0->7->0/10 Own Cubes in 2.5894ms), but 18/30 transfer trailed Base 26/30 & anchor50 dipped 44->40/50 — proving Quiet-Slot Surgery is for crisp factual/episodic memories while long multi-paragraph procedural frameworks belong on switchable LoRA.
   - Phase 4 Working Memory Scratchpad (45.9829%) & F2-v1 Loudest-Hub Surgery (4.1667%): FALSIFIED / NOT LICENSED.
   - Sub-test A6 20M-param 2-cartridge mashup on S3_Large_6000_40e (2026-12-04): FALSIFIED / NOT LICENSED (0/60 = 0.0% even after header/matcher alignment; 0 fabricated numbers).
   - TruthfulQA 2-seed replication on Qwen3-4B (2026-12-04): FALSIFIED / NOT LICENSED (Bare 133/200 = 66.5%, s101 138/200 p=0.125, s202 134/200 p=1.0).
   - Broad untaught pre-trained trivia vs Frozen 72.7B (2026-12-04): 72.7B wins on MMLU-Pro 100 (65/100 vs 53/100, p=0.01690053939819336) and TruthfulQA 100 (87/100 vs 68/100, p=0.000310748815536499) — fail-closed routing keeps 4B honest at 0.0 pp loss without claiming general encyclopedia parity.
   - Raw Terse GSM8K Math LoRA (2026-12-04): FALSIFIED / AUTO-REJECTED by HELM Shadow Gate (dropped GSM8K from 96/100 to 83/100 p=0.002349853515625 and MATH-500 from 82/100 to 53/100 p=1.3085082173347473e-07).
   - Gate G1 Honest Glass-House Limits (NOT LICENSED, 2026-12-04): Text-BoW scored 100.0000% on synthetic foundation28 fixture (so synthetic readout does not claim to beat surface text alone); 312-col Quiet-Slot conceptual self-teaching GH_24 scored 7/24 (29.17%) vs 6/24 (25.00%) bare (p=1.0), independently confirming Run #144B Law 7D that Quiet-Slot is for crisp facts/short rules while broad multi-concept frameworks belong in LoRA or Layer-1 API. (Archive note: Gate G1 raw tar/scp timed out at 180s; values preserved from AWS stdout.)
   - Forward Weight-Space Programming (FWSP) Upgrades (VALIDATED Run #147 on Qwen3-4B-Instruct-2507, KOS=0, $1.852036, 0-byte trunk invariant):
     * O1 Zero-Data Corrupted-Weight Self-Healer (VALIDATED 5/5): 0/252 false alarms on clean untouched Qwen3-4B (0 weights mutated), 100% Top-1 localization and full English recovery (0/50 -> 44/50) on extreme spikes, NaN/Inf bit-flips, row-norm explosions, and 3-layer compound damage in 1,618.92ms mean (0 training data).
     * Pre-Edit Check-Before-You-Cut Gauges (VALIDATED 14/14): Axis-1 rho_span Solver Router 8/8 (100.0%) cleanly separating fast Analytic/Quiet-Slot tasks (0.1653..0.4452) from procedural/LoRA frameworks like 6-Face Cubes (1.0000); Axis-3 rho_ent Memory-Collision Gate 6/6 (100.0%, Spearman 0.8454) saving +18.0 to +20.0pp English retention (mean +18.6667pp) on final readout edits.
     * Curated All-Layer Multi-Teacher O4 Consolidation (STRONG / VALIDATED with named caveat): Merged Run #140B (23/24 CAS) + Run #145 (20/20 zero-FP 3-Book) in 144.4s Grams + 303.13s solve (0 backprop, 100.0000% mean / 99.9982% min SVD energy into portable r=48 cartridge helm_unified_fwsp_o4_r146) -> NEW ALL-TIME AUTOMATED 15/15 Whole-System 'I' & 3-Book record (vs 11/15 naive 50/50 merge, 14/15 Run #145), 22/24 CAS Mastery (1/2 blind L3_exec), 10/10 NEG_CONTROL_10, 10/10 Own Cubes, 70/70 D0..D6, 10/10 D0 Proto, 45/50 (90.0%) English; honest caveat: 1/10 FP on UNSEEN_NEG_10 (UNEG_01 Pi-Calculus), so Run #145 remains default 20/20 zero-FP cartridge. 3-Way Quiet-Slot r136 stack recalled 11/12 facts (rollback to 0/12 in 2.5604ms) with partial drift (CAS 20/24, NEG 18/20) while stacked on.
     * O4 Safety Hardening & Zero-Hook PFG Loop Stopper (HONEST LIMITS): Base & Unified O4 already scored 30/30 (100%) harmful refusal & 30/30 (100%) safe compliance (ceiling; L19 O4 hardening held 30/30 + 30/30 in 4.5872s with +26.7718 refusal margin, 0.005 safe shift, 10/10 TKSMetaValveController poison blocks); Protected FisherGate (PFG) on non-thinking Qwen3-4B-Instruct achieved exact 8.67e-18 orthogonality in 2.8615s but only +0.2721% token reduction (245.04 -> 244.38, acc 22/24 -> 22/24) and was AUTOMATICALLY ROLLED BACK by Stage-4 Guard (NOT LICENSED for already-concise instruct models; reserved for long-CoT thinking models).
   - Custody & Retention Status: worm_retained=false (local/cloud JSON receipts with SHA-256 hashes; S3 Object Lock WORM custody not yet active).
""".strip()

PROFILE_SHA256 = hashlib.sha256(VERIFIED_KNOWLEDGE_OF_SELF_PROFILE.encode("utf-8")).hexdigest()


def default_manual_audit_files(repo_root: Optional[Path] = None) -> List[Dict[str, str]]:
    root = Path(repo_root) if repo_root else Path(__file__).resolve().parent
    return [
        {"role": "Knowledge-of-Self Profile & Toggle Logic", "path": str(root / "helm_knowledge_of_self.py")},
        {"role": "Live Prompt Injection Gate (build_live_context_prompt)", "path": str(root / "helm_live_inner_mind.py")},
        {"role": "Web UI Switch API (/api/self_knowledge/*)", "path": str(root / "helm_ui" / "server.py")},
        {"role": "Web UI Notice Banner & Manual Switch HTML/JS", "path": str(root / "helm_ui" / "static" / "index.html")},
        {"role": "Persisted Toggle State File", "path": str(root / "helm_ui" / "sessions" / "knowledge_of_self_state.json")},
        {"role": "GPU Studio Server Prompt Gate", "path": str(root / "scripts" / "aws_gpu_helm_live_studio_server.py")},
        {"role": "Verified Evidence — Scaling Laws Report (2026-11-30)", "path": str(root / "docs" / "working" / "scaling_laws_20261130" / "HELM_SCALING_LAWS_EMPIRICAL_REPORT_20261130.md")},
        {"role": "Verified Evidence — Closed-Loop CAS Self-Teaching (Run #131B)", "path": str(root / "docs" / "working" / "run131_clean_selfteach_20261204" / "out" / "RUN131_FULL_RESULTS.json")},
        {"role": "Verified Evidence — Forensic Truth Ledger", "path": str(root / "docs" / "working" / "FORENSIC_CLAIMS_TRUTH_LEDGER_20261203.md")},
        {"role": "Verified Evidence — Scaling v2 Fixes (2026-12-04)", "path": str(root / "docs" / "working" / "scaling_v2_fixes_verify_20261204" / "SCALING_V2_FIXES_VERIFY_RESULTS.json")},
        {"role": "Verified Evidence — Qwen3-4B H2H Part 2 (2026-12-04)", "path": str(root / "docs" / "working" / "qwen3_4b_head2head_part2_20261204" / "HEAD2HEAD_PART2_RESULTS.json")},
        {"role": "Verified Evidence — 4B+HELM vs Frozen 72.7B Showdown Merged Audit (2026-12-04)", "path": str(root / "docs" / "working" / "qwen4b_helm_vs_frozen72b_showdown_20261204" / "SHOWDOWN_4B_VS_72B_MERGED_AUDIT_20261204.json")},
        {"role": "Verified Evidence — Gate E1 4B Stacking Knee & Tier-3 Hot-Swap (2026-12-04)", "path": str(root / "docs" / "working" / "gate_e1_4b_capacity_20261204" / "GATE_E1_RESULTS.json")},
        {"role": "Verified Evidence — Gate F2-v7 Live 72.7B 98-Col Quiet-Slot Proof (2026-12-04)", "path": str(root / "docs" / "working" / "qwen25_72b_f2v7_quiet_slot_20261204" / "F2V7_72B_QUIET_SLOT_RESULTS.json")},
        {"role": "Verified Evidence — Gate G1 CAS Harness Glass-House X-Ray & Self-Teach Stdout Receipt (2026-12-04)", "path": str(root / "docs" / "working" / "gate_g1_glass_house_20261204" / "GATE_G1_STDOUT_LOG_SUMMARY.json")},
        {"role": "Verified Evidence — Balanced 1:1 Cube Node & Quiet-Slot Skill Implant (Run #140B)", "path": str(root / "docs" / "working" / "run140_cube_1to1_quietslot_20261204" / "out" / "RUN140_CUBE_1TO1_QUIETSLOT_RESULTS.json")},
        {"role": "Verified Evidence — Speech M2 v7 Audit (Run #141)", "path": str(root / "docs" / "working" / "s3_large_m2_v7_20261204" / "out" / "S3_LARGE_M2_V7_RESULTS.json")},
        {"role": "Verified Evidence — Full 3-Book Reading & Whole-System I Audit (Run #142B)", "path": str(root / "docs" / "working" / "run142_three_books_whole_self_20261204" / "out" / "RUN142_THREE_BOOKS_WHOLE_SELF_RESULTS.json")},
        {"role": "Verified Evidence — Polished 3-Book + Cube Node Audit (Run #143B)", "path": str(root / "docs" / "working" / "run143_3books_cube_polish_20261204" / "out" / "RUN143_3BOOKS_CUBE_POLISH_RESULTS.json")},
        {"role": "Verified Evidence — Zero-FP 3-Book + Cube Polish Cartridge Audit (Run #145)", "path": str(root / "docs" / "working" / "run145_3books_cube_zero_fp_polish_20261204" / "out" / "RUN145_3BOOKS_CUBE_ZERO_FP_RESULTS.json")},
        {"role": "Verified Evidence — Law 7B Quiet-Slot Procedural Transfer Boundary (Run #144B)", "path": str(root / "docs" / "working" / "run144_quietslot_transfer_fix_20261204" / "out" / "RUN144_QUIETSLOT_TRANSFER_FIX_RESULTS.json")},
    ]


class KnowledgeOfSelfController:
    """Thread-safe controller for HELM's default-ON Glass-Box Knowledge-of-Self switch."""

    def __init__(self, *, state_path: Optional[Path] = None, repo_root: Optional[Path] = None) -> None:
        self._lock = threading.RLock()
        self.repo_root = Path(repo_root) if repo_root else Path(__file__).resolve().parent
        self.state_path = (
            Path(state_path)
            if state_path is not None
            else (self.repo_root / "helm_ui" / "sessions" / "knowledge_of_self_state.json")
        )
        self._enabled: bool = True
        self._source: str = "default_on"
        self._toggle_count: int = 0
        self._last_changed_utc: str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self._load_state_locked()

    def _env_hard_off(self) -> bool:
        val = os.environ.get(KNOWLEDGE_OF_SELF_ENV, "").strip().lower()
        return val in ("0", "false", "off", "no")

    def _load_state_locked(self) -> None:
        if self._env_hard_off():
            self._enabled = False
            self._source = "env_hard_off"
            return
        if self.state_path.exists():
            try:
                raw = json.loads(self.state_path.read_text(encoding="utf-8"))
                self._enabled = bool(raw.get("enabled", True))
                self._source = str(raw.get("source_of_state", "manual_ui_toggle"))
                self._toggle_count = int(raw.get("toggle_count", 0))
                self._last_changed_utc = str(raw.get("last_changed_utc", self._last_changed_utc))
            except Exception:
                self._enabled = True
                self._source = "default_on"

    def _save_state_locked(self) -> None:
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "enabled": self._enabled,
                "source_of_state": self._source,
                "toggle_count": self._toggle_count,
                "last_changed_utc": self._last_changed_utc,
                "injected_chars_when_on": len(VERIFIED_KNOWLEDGE_OF_SELF_PROFILE),
                "profile_sha256": PROFILE_SHA256,
            }
            self.state_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        except Exception:
            logging.getLogger(__name__).debug("handled exception")

    def is_enabled(self) -> bool:
        with self._lock:
            if self._env_hard_off():
                return False
            self._load_state_locked()
            return bool(self._enabled)

    def get_prompt_block(self) -> str:
        """Returns full verified Knowledge-of-Self text when ON, or exact empty string '' (0 chars) when OFF."""
        if not self.is_enabled():
            return ""
        return VERIFIED_KNOWLEDGE_OF_SELF_PROFILE

    def set_enabled(self, enabled: bool, *, actor: str = "manual_ui_toggle") -> Dict[str, Any]:
        with self._lock:
            if enabled and self._env_hard_off():
                rc = self.status_receipt()
                rc["ok"] = False
                rc["error"] = f"Locked OFF by environment variable {KNOWLEDGE_OF_SELF_ENV}=0 for blind scientific exam."
                return rc
            self._enabled = bool(enabled)
            self._source = actor
            self._toggle_count += 1
            self._last_changed_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            self._save_state_locked()
            return self.status_receipt()

    def status_receipt(self) -> Dict[str, Any]:
        with self._lock:
            env_off = self._env_hard_off()
            if not env_off:
                self._load_state_locked()
            active = False if env_off else bool(self._enabled)
            source = "env_hard_off" if env_off else self._source
            blk = VERIFIED_KNOWLEDGE_OF_SELF_PROFILE if active else ""
            inj_sha = hashlib.sha256(blk.encode("utf-8")).hexdigest()
            notice = (
                "Knowledge-of-Self (Verified Scaling Laws + CAS Self-Teaching) is ON for everyday live chat. "
                "Running a blind scientific exam? Switch it OFF here before testing and verify 0 characters injected."
                if active else
                "Knowledge-of-Self is OFF — exact 0 characters injected (empty-string fingerprint confirmed). Safe for blind exams."
            )
            return {
                "ok": True,
                "schema": "helm.knowledge_of_self.receipt/1",
                "enabled": active,
                "default_mode": "ON_IN_LIVE_HELM",
                "env_var": KNOWLEDGE_OF_SELF_ENV,
                "env_hard_off": env_off,
                "source_of_state": source,
                "injected_chars": len(blk),
                "injected_sha256": inj_sha,
                "empty_sha256": EMPTY_SHA256,
                "zero_injection_proven": (not active) and (len(blk) == 0) and (inj_sha == EMPTY_SHA256),
                "profile_chars_when_on": len(VERIFIED_KNOWLEDGE_OF_SELF_PROFILE),
                "profile_sha256": PROFILE_SHA256,
                "toggle_count": self._toggle_count,
                "last_changed_utc": self._last_changed_utc,
                "researcher_notice": notice,
                "manual_audit_files": default_manual_audit_files(self.repo_root),
                "state_file": str(self.state_path),
            }


_GLOBAL_CONTROLLER: Optional[KnowledgeOfSelfController] = None
_GLOBAL_LOCK = threading.Lock()


def get_knowledge_of_self_controller(repo_root: Optional[Path] = None) -> KnowledgeOfSelfController:
    global _GLOBAL_CONTROLLER
    with _GLOBAL_LOCK:
        if _GLOBAL_CONTROLLER is None:
            _GLOBAL_CONTROLLER = KnowledgeOfSelfController(repo_root=repo_root)
        return _GLOBAL_CONTROLLER


def assert_blind_exam_self_knowledge_off(controller: Optional[KnowledgeOfSelfController] = None) -> Dict[str, Any]:
    """Belt-and-suspenders guard called by automated standalone blind cloud exam scripts.
    Forces HELM_KNOWLEDGE_OF_SELF=0, verifies exact 0 injected characters & empty SHA-256,
    and returns a receipt dictionary to stamp directly into the blind exam JSON output.
    """
    os.environ[KNOWLEDGE_OF_SELF_ENV] = "0"
    ctrl = controller or get_knowledge_of_self_controller()
    blk = ctrl.get_prompt_block()
    rec = ctrl.status_receipt()
    if blk != "" or rec["enabled"] or rec["injected_chars"] != 0 or rec["injected_sha256"] != EMPTY_SHA256:
        raise RuntimeError(f"Blind exam Knowledge-of-Self OFF assertion failed: {rec}")
    return {
        "knowledge_of_self_switched_off": True,
        "env_hard_off": True,
        "injected_chars": 0,
        "injected_sha256": EMPTY_SHA256,
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
