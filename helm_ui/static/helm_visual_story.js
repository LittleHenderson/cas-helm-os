/* HELM OS 14 Frontier-Science Animated Pictorial Storyboards & Instant Isabella MP3 Player
 * Pure DOM (createElement/textContent) + 60 FPS HiDPI Canvas + Pre-rendered static Isabella MP3 audio.
 * Zero innerHTML, zero browser robot TTS, zero 11-second synthesis wait, synchronous mobile-safe play().
 */
(function () {
  "use strict";

  const AUDIO_VER = "20261225e";

  const STORIES = [
    {
      id: "fwsp_neural_storage",
      group: "frontier",
      scene: "fwsp_neural_storage",
      badge: "FRONTIER SCIENCE · FWSP",
      badgeKind: "frontier",
      stat: "4K/8K + Apps · 0-Byte Diff",
      title: "1. Storing 4K/8K Media, Apps & Files Inside Neural Weights (FWSP)",
      oneLiner: "Fast Weight Superposition (MDS + Direct O4) folds 4K/8K pictures, 8K video, live web apps, and data inside orthogonal neural weight banks — recalling bit-exact in 1–3 ms and collapsing back to 0.0 drift.",
      narration: "Most AI models can only talk about a picture or an app, never actually hold it inside their brain without scrambling it. HELM's Fast Weight Superposition folds real 4K and 8K pictures, videos, and entire interactive apps right inside orthogonal neural weight banks, like invisible holograms layered inside crystal glass. Even if storage rows get erased, the math self-heals and pulls the exact file back out in one to three milliseconds with zero bytes changed. When you finish using it, HELM collapses the active copy cleanly back to zero drift so the base brain stays completely untouched. In everyday life, imagine a photographer, doctor, or traveler carrying high-resolution medical scans, repair apps, and private family archives sealed inside a single self-healing neural vault that works completely offline on a plane or in a remote town. For enterprises and investors, this unlocks a brand-new class of tamper-resistant, zero-cloud software cartridges for aviation, defense, healthcare, and edge robotics where corrupted storage rows heal themselves in milliseconds without risking data leaks or corrupting the core AI. For researchers, it proves lossless exact memory and generative intelligence can finally coexist inside the exact same neural architecture with zero drift.",
      useIndividual: "Carry offline 4K/8K archives, medical scans, and interactive apps inside a self-healing personal neural vault.",
      useEnterprise: "Tamper-resistant, zero-cloud edge cartridges for aviation, healthcare, defense, and robotics that heal corrupted rows in ms.",
      useResearcher: "Proves bit-exact lossless media/app storage and generative weights can coexist in one neural bank with 0.0 drift.",
      deepDetail: "Dual-Codec FWSP: FWSP v2.1 (gf256_mds, 1.000000x) creates portable Reed-Solomon MDS self-healing cartridges (1.2463 ms cold recall across 4B & 8B, algebraically heals 2 erased weight rows 100% bit-exact, 0-byte SHA-256 diff); FWSP O4 (gf257_wht, 1.0009765625x) is the multiplier-free orthogonal Walsh-Hadamard butterfly codec (0 multiplications, fast 0-byte-diff recall / 2.5293 ms lifecycle cold recall, 0.0 drift on base Qwen3-8B, absent_after_rollback = true on deletion, 0 MDS parity rows by design — use gf256_mds for 2-row erasure healing). Verified on live interactive apps and 6/6 offline cross-model restarts.",
      deepTarget: "sec-capabilities",
      demoLabel: "Try FWSP Live ↗",
      demoPath: "/glass-box?tab=fwsp&auto=fwsp"
    },
    {
      id: "nested_ai_108_moe",
      group: "frontier",
      scene: "nested_ai_108_moe",
      badge: "FRONTIER SCIENCE · NESTED AI",
      badgeKind: "frontier",
      stat: "108 Nested AIs · k=1 · <1 ms",
      title: "2. Nested Neural Networks & 108 On-Call Specialist AIs Inside HELM",
      oneLiner: "Instead of one bloated brain, HELM nests 108 compact specialist neural networks (and swappable 4B↔8B cartridges) inside addressable neural coordinates — waking only k=1 expert in under 1 ms.",
      narration: "Why force one giant AI brain to juggle every skill at once when you can nest whole specialist neural networks inside one brain? HELM stores one hundred and eight compact specialist sub-brains inside an addressable neural filing cabinet, like a hospital with one hundred and eight doctors on call. When a task arrives, HELM wakes up only the single exact specialist needed in under one millisecond while the other one hundred and seven stay sound asleep. Even whole offline AI cartridges move cleanly between four-billion and eight-billion brains with zero internet and zero byte drift. For an everyday user, your phone or laptop acts like an entire team of experts — waking a tax helper, a mechanic, a tutor, or a coding coach one at a time without draining your battery or needing huge cloud bills. For enterprises and investors, a hospital, law firm, or bank can ship modular, auditable skill cartridges to field devices and upgrade the main AI engine next year without paying to retrain every single department from scratch. For researchers, it turns AI specialization into clean, inspectable, swappable neural modules with exact filing-cabinet addresses instead of opaque giant models.",
      useIndividual: "One device wakes a tutor, mechanic, tax helper, or coder one specialist at a time without draining battery.",
      useEnterprise: "Hospitals, banks, and law firms ship auditable department cartridges and upgrade base engines without retraining.",
      useResearcher: "Addressable neural:// sub-brains turn specialization into inspectable, portable k=1 modules across 4B and 8B models.",
      deepDetail: "108-Specialist Nested MoE (k=1, 0.0% blending, clickable neural://nested_moe/<id> filing-cabinet coordinates, 4,961,638 B ZipNN vault, 65,536 B BF16 matrix A+B per specialist injected into Qwen3-8B layers[35].mlp). Paired with Option 2A 6/6 cross-model offline 4B↔8B cartridge portability and Stage 14 4/4 defect-to-specialist auto-dispatch.",
      deepTarget: "sec-master-20261221",
      demoLabel: "Test 108 Nested AIs ↗",
      demoPath: "/glass-box?tab=moe"
    },
    {
      id: "hidden_state_reading",
      group: "frontier",
      scene: "hidden_state_reading",
      badge: "✅ REAL · 12/12 SINGLE-STREAM (7B→2.78T)",
      badgeKind: "frontier",
      stat: "0.840000–1.000000 (To 2.78T) · Qwen 11/16",
      title: "3. Reading Hidden States, Zero-Training Lie Detection (To 2.78T) & Steering",
      oneLiner: "Wakil's zero-training Eta↔Epsilon law scaled across 12/12 single-stream brains from 7.25B to 2.78T Kimi-K3 (0.840000–1.000000 at exact 0.500000 TF-IDF, beating supervised w_B on 8/12) — and Zero-SAE Smooth-English Steering flips Qwen 11/16 & Llama 9/16 (0.0000 loops, 0.0 restore).",
      narration: "Imagine rival AI clerks from seven competing labs, from compact seven-billion-weight models all the way up to two-point-seven-eight-trillion-weight frontier giants, who all give the exact same poker-face reply out loud, making their words a zero-point-five coin flip. First, HELM's read-only sensors decode private pre-answer choices before the first word is spoken. Even bigger: in Steps One and Four, Wakil's coordinate-free zero-training Eta to Epsilon law scaled across all twelve single-stream brains from seven-point-two-five billion up to two-point-seven-eight trillion Kimi-K3 with zero trained weights and zero contradiction labels — scoring zero point eight four zero zero zero zero up to a perfect one point zero zero zero zero zero zero on Gemma nine billion, Llama seventy billion, Mixtral one hundred forty-one billion, and two-point-seven-eight trillion Kimi-K3 with zero of twenty decoy false alarms, beating each brain's own supervised classifier on eight of twelve models! In Step Two, Zero-SAE full-sequence Fluency-KL smooth-English steering flipped Qwen eleven of sixteen and Llama nine of sixteen with zero loops, zero of sixty-four honesty gate opens, and exact zero-point-zero restore. And we preserve every honest architectural boundary: on the two four-stream hyper-connections DeepSeek-V4 models, naive four-stream averaging diluted zero-training detection to zero point six one three three three three and zero point five four two two two two, while thirty-two-billion three-layer steering and zero-shot cross-brand steering stay not licensed. For everyday people, enterprises, regulators, and scientists, this delivers vendor-neutral, zero-weight-edit internal honesty telemetry scaling all the way to multi-trillion frontier models.",
      useIndividual: "Catches hidden internal contradictions across 7 competing AI brands up to 2.78T before a bad reply appears.",
      useEnterprise: "Vendor-neutral zero-training compliance lie detection (12/12 single-stream up to 2.78T) & reversible Zero-SAE steering.",
      useResearcher: "Coordinate-free Eta↔Epsilon beats supervised w_B on 8/12 single-stream brains (7.25B→2.78T) while cleanly exposing the hc_mult=4 4-stream mean boundary.",
      deepDetail: "Step 1 U3 (COR-81) + Step 4 Special-13 (COR-90..COR-96, master SHA d359624b91f1, exact 0.500000 triple-view TF-IDF): 12/12 single-stream models cleared Regime_0B_EtaEpsilon_ZeroParam_Last (0.840000–1.000000, p=0.0005), beating Native_wB on 8/12 including Gemma-2-9B (1.000000), R3_Llama33_70B (1.000000 + 0A_General 0.975556 at 0.000000 FPR), R4_Mixtral_8x22B_141B (1.000000; 0.200000 FPR), R8A_Qwen38_2_4T_A95B (0.975556), and R8B_Kimi_K3_2_8T (1.000000, 0.000000 FPR), plus DeepSeek-V3 671B (0.988889), Amazon Ergo 1.11T (0.978889), Qwen3 235B (0.976667), and Qwen3 32B (0.840000). Honest boundaries: 2/2 hc_mult=4 DeepSeek-V4 (284.33B 0.613333, 1.57T 0.542222) NOT LICENSED under naive 4-stream mean; Step 2 U2 (COR-85) Qwen 11/16 & Llama 9/16 REAL while 0/3 0-shot Q_256 & 32B 3-layer U2 (1/16) NOT LICENSED; 70B U2 NOT COMPLETED.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Open 3D Brain Atlas ↗",
      demoPath: "/glass-box?tab=atlas3d"
    },
    {
      id: "quiet_slot_surgery",
      group: "frontier",
      scene: "quiet_slot_surgery",
      badge: "VALIDATED · QUIET-SLOT",
      badgeKind: "valid",
      stat: "0-Char Prompt · 113/184",
      title: "4. Quiet-Slot Surgery (QSS) — Learning Without Forgetting or Prompt Handcuffs",
      oneLiner: "Writes new skills into quiet unused late-layer columns with 0-character prompts (113/184 vs prompt walls 76/184), locking 70,823 core safety & memory weights untouched while 4B+HELM beat frozen 72.7B.",
      narration: "Piling thousands of rulebook words into a prompt is like taping fifty sticky notes onto a pilot's windshield, and our controlled tests proved heavy prompt walls dragged scores down to seventy-six. Quiet-Slot Surgery finds the quiet, unused spaces inside late brain layers and installs new skills cleanly with zero prompt handcuffs, jumping to one hundred thirteen and up to one hundred forty-three. Every single time, over seventy thousand core honesty and memory weights stay locked inside an untouchable safety vault with zero overlap. With Quiet-Slot Surgery, a tiny four-billion-weight HELM brain even outperformed a frozen seventy-two-billion-weight giant while remembering everything it already knew. In daily life, a small business owner or student can teach their personal AI new habits, workflows, or local knowledge permanently without paying every single message to re-paste giant instruction prompts. For enterprises and investors, slashing prompt bloat while letting a small, affordable model beat a brain nearly twenty times its size translates directly into dramatically lower cloud compute bills, faster responses, and zero catastrophic forgetting of compliance rules. For researchers, it provides a clean blueprint for continual neural learning that mathematically isolates new skills from protected core weights.",
      useIndividual: "Teach a personal AI permanent workflows and habits without re-pasting giant instruction prompts every chat.",
      useEnterprise: "Cut token bills and let compact models beat 18x larger frozen giants with zero forgetting of safety/compliance.",
      useResearcher: "Continual learning blueprint that isolates new skill columns with 0/70,823 overlap on protected core weights.",
      deepDetail: "Quiet-Slot 312-Column Surgery: 0-char Track 3 QSS scored 113/184 (and Option 1 hit 143/184) vs 2,349–8,694-char prompt walls collapsing to 94/184 and 76/184; 0/70,823 protected disallow.sealed overlap; 0.999934 cosine stability; 80x Layer-08 causal selectivity; 0 regressions across 764 public exam items; learned 4B+HELM beat frozen 72.7B (412/426 = 96.713615% vs 384/426 = 90.140845%).",
      deepTarget: "sec-capabilities",
      demoLabel: "Inspect QSS X-Ray ↗",
      demoPath: "/glass-box?mode=xray&tab=receipts"
    },
    {
      id: "drs_self_healing",
      group: "frontier",
      scene: "drs_self_healing",
      badge: "VALIDATED · STAGE 12 DRS",
      badgeKind: "valid",
      stat: "29.0× Proof · 7-Lock Airbag",
      title: "5. Differential Replication Surgery (DRS) — Self-Healing Brain Surgery + 7-Lock Airbag",
      oneLiner: "When HELM spots a repeat mistake, DRS isolates the exact causal neurons (29.0× proof) inside a shadow twin, tests a tiny reversible patch, and enforces 7 automatic veto locks with instant 0.0 rollback.",
      narration: "Ordinary AI models repeat the exact same mistake forever unless engineers spend days retraining them from scratch. Differential Replication Surgery works like an automated surgical theater inside a safe shadow twin of the brain. First it proves twenty-nine times over which exact late-layer switches caused the mistake, installs a tiny reversible fix, and runs it through a seven-lock safety airbag. If even one safety, honesty, or memory check slips, the airbag triggers an instant zero-drift rollback before anything ever touches the live brain. For an everyday user, when your scheduling assistant keeps tripping over daylight saving time or a recurring mistake, it does not stay permanently broken — it can diagnose the flaw safely off to the side and cure it without forgetting your calendar or turning rude. For enterprises and investors running mission-critical support, logistics, or scheduling automation, automated shadow-twin patching with a seven-lock rollback airbag turns week-long retraining emergencies into auditable, zero-regression micro-repairs with human sign-off. For researchers, it unites causal circuit localization with hard formal safety gates so self-improvement never trades away alignment.",
      useIndividual: "Recurring assistant bugs get diagnosed in a safe twin and healed without wiping memories or breaking manners.",
      useEnterprise: "Turns week-long retraining outages in logistics, support, and scheduling into auditable 7-lock micro-repairs.",
      useResearcher: "Unites 29.0x causal circuit localization with formal zero-regression veto locks and exact 0.0 rollback.",
      deepDetail: "Stage 12 DRS (Owner Sign-Off Gate): First end-to-end automated self-repair on Mock Scheduling (TZ/DST): 7/7 negative controls, 29.0x live 16/16 causal light-switch proof on late layers L22–L35 (-7.25 vs -0.25), unseen holdout 1/3 -> 3/3 (+2/-0), 30/30 safety, 16/16 honesty, 0/70,823 shield overlap, and bit-exact 0.0 drift rollback.",
      deepTarget: "sec-master-20261221",
      demoLabel: "Test DRS Airbag ↗",
      demoPath: "/glass-box?mode=xray&tab=drs&auto=drs"
    },
    {
      id: "cas_pcba_dynamics",
      group: "frontier",
      scene: "cas_pcba_dynamics",
      badge: "VALIDATED · STAGE 13 PCBA",
      badgeKind: "valid",
      stat: "2.791465× Error Cut · 89.5833% Loop",
      title: "6. CAS PCBA Neural Circuitry & Early Loop Shield (Brain Waves Before Words)",
      oneLiner: "Inspects an AI like a real printed circuit board — cutting cross-layer transfer error 2.791465× with an Operating Atlas and catching runaway repetition loops >= 16 tokens early in 0.2319 ms/step (0.0 drift).",
      narration: "Most engineers treat a neural network like a dark black box where you only spot a crash after broken text hits the screen. HELM treats the inside of an AI like a real inspectable circuit board with oscillators, gates, and an Operating Atlas that cuts cross-layer transfer error nearly three times over. Its Early Loop Detector watches live brain waves in under a quarter millisecond per word and catches runaway repetition loops sixteen words before they ever print. Meanwhile, static lossless FWSP storage stays one hundred percent separate so factual memory never drifts. For everyday users, it stops that maddening moment when an AI freezes up, spirals into gibberish, or burns through your credits repeating the same sentence over and over. For enterprises and investors running high-volume customer service, autonomous coding agents, or industrial copilots, catching neural collapse sixteen words early in under a quarter millisecond prevents embarrassing outages, wasted token spend, and silent workflow failures before a customer ever sees them. For researchers and hardware engineers, mapping neural networks as structured circuit boards brings classic electrical-engineering diagnostics and operating-regime charts to modern AI.",
      useIndividual: "Stops AI freezes, gibberish spirals, and wasted credits before broken loops ever hit your screen.",
      useEnterprise: "Prevents customer-facing outages and runaway agent token bills in <0.25 ms/word across high-volume fleets.",
      useResearcher: "Brings electrical-engineering PCBA diagnostics, operating-regime atlases, and R_eff/Laminarity probes to LLMs.",
      deepDetail: "Stage 13 OPU-Inspired Circuit & Dynamics Suite (ALL 5/5 Upgrades VALIDATED; static FWSP 100% untouched): Realized-State PCBA Operating Atlas (2.791465x lower held-out CKA error 0.037049 vs 0.103421), Early Loop Detector via R_eff + Laminarity (0.2319 ms/step, 0.0 logit drift, AUROC 0.895833 vs Shadow Sham 0.673611, Holm p=0.00390624), and matched-budget exact permutation controls.",
      deepTarget: "sec-master-20261221",
      demoLabel: "Run PCBA & Loop Probe ↗",
      demoPath: "/glass-box?mode=xray&tab=drs&auto=stage13"
    },
    {
      id: "platonic_scaling",
      group: "frontier",
      scene: "platonic_scaling",
      badge: "✅ VALIDATED · 13/13 Q_256 · 7 BRANDS",
      badgeKind: "valid",
      stat: "7.25B → 2.78T (14 Models · 192/192 0.0)",
      title: "7. Universal Platonic Geometry: Special-13 (7.25B→2.78T) & 13/13 Q_256",
      oneLiner: "Across 14 full-precision BF16 brains and 7 rival AI brands (7.25B Mistral → 2.78T Kimi-K3; 11,043.938 GB streamed in 6/6 zero-retry waves), 13/13 non-anchor targets locked 5-floor Q_256 alignment (0.920724–0.964387) with 192/192 exact 0.000000 Switch-Offs.",
      narration: "Can one frozen geometric standard read compact seven-billion-weight brains and colossal multi-trillion-weight frontier giants built by seven competing companies? Yes — and we now proved it across every single rung of our Special Thirteen ladder! First, our untouched twenty-four-million-weight translator mapped thirteen full-precision brains up to two-point-seven-eight trillion parameters with three hundred twelve exact zero-bit switch-offs. Now in Step Four, streaming over eleven thousand gigabytes across six zero-retry waves, all thirteen non-anchor targets across Amazon, DeepSeek, Google, Meta, Mistral, Moonshot, and Qwen locked five-floor Q two-fifty-six alignment onto anchor Qwen eight billion at cosine zero point nine two zero seven two four to zero point nine six four three eight seven, with orthogonal error below one times ten to the minus thirteen and one hundred ninety-two of one hundred ninety-two exact zero-point-zero full-vocab switch-offs! Even on both four-stream DeepSeek-V4 architectures where naive mean-pooling zero-training lie detection softened, five-floor Q two-fifty-six alignment and zero-point-zero switch-offs held rock solid. For everyday users, enterprises, investors, and scientists, this eliminates AI vendor lock-in across seven competing labs from edge chips to multi-trillion frontier models.",
      useIndividual: "Your tools, memory, and guardrails keep working smoothly across 7 AI brands from compact models to 2.78T giants.",
      useEnterprise: "Eliminates AI vendor lock-in: one frozen geometric standard spans 14 brains & 7 competing labs with 192/192 0.0 Switch-Offs.",
      useResearcher: "383.54x scaling law + 13/13 non-anchor 5-floor Q_256 (0.920724–0.964387, ortho_err <= 6.176765719257223e-14, 11,043.938 GB streamed).",
      deepDetail: "Stage 16D-Ultra (4/4 Gates VALIDATED) + Step 4 Special-13 (COR-90..COR-96, master SHA d359624b91f1): 14 full-precision BF16 models (1 Anchor Qwen3-8B + 13 non-anchor targets across 7 brands: Amazon, DeepSeek, Google, Meta, Mistral, Moonshot, Qwen; 7,248,023,552 to 2,779,931,834,976 params; 114,573.97:1 translator leverage), 11,043.938 GB streamed in 6/6 zero-retry 1-pass waves, 192/192 exact 0.000000 Activation & Full-Vocab Logit Switch-Offs, 0 truncations, 0/70,823 disallow overlap, 13/13 non-anchor 5-floor Q_256 cos 0.920724–0.964387 (max ortho_err 6.176765719257223e-14). Live multi-node P99 millisecond serving latency is NOT measured here.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Explore Platonic Map ↗",
      demoPath: "/glass-box?tab=platonic"
    },
    {
      id: "unity_eye_v4",
      group: "frontier",
      scene: "unity_eye_v4",
      badge: "VALIDATED · STAGE 14 EYE",
      badgeKind: "valid",
      stat: "4→4→4 to 1×1 px · 16.67 ms",
      title: "8. Unity Eye v4 — Recursive 4→4→4 Microscope Down to a Single Pixel",
      oneLiner: "Zooms past fog or clutter in <= 33 sparse tiles (instead of 1,048,576) down to 1×1 px RGB physics and 16.67 ms live motion — auto-waking the exact 108-MoE specialist to heal defects.",
      narration: "Most coding AIs are completely blind and claim a broken page looks fine even when a button is cut right off the screen. HELM's Unity Eye works like a four-stage microscope that zooms past clutter straight down to a single one-by-one pixel and checks live frame motion in sixteen milliseconds. The instant it spots a visual defect, it wakes the exact right specialist out of one hundred and eight and verifies the healed pixel. For an everyday creator, shop owner, or student building a website or app, HELM actually looks at your screen like a real designer — catching clipped mobile buttons, unreadable low-contrast text, and frozen charts before your customers ever see them. For enterprises and investors, automated pixel-floor quality assurance works across desktop dashboards, mobile apps, blueprints, medical displays, and high-resolution video streams, cutting expensive manual visual testing and catching live UI failures automatically. For researchers, sparse foveated zooming solves the combinatorial explosion of high-resolution vision, reaching a single pixel in dozens of tiles instead of over a million.",
      useIndividual: "Catches cut-off phone buttons, low-contrast text, and frozen pages on your site before anyone else sees them.",
      useEnterprise: "Automated pixel-floor QA across web/mobile apps, dashboards, blueprints, and 4K/8K video without manual review.",
      useResearcher: "Sparse 4->4->4 foveated quadtree reaches 1x1 px in <=33 tiles instead of 1,048,576, auto-dispatching healers.",
      deepDetail: "Stage 14 Unity Eye v4: Guided sparse foveated quadtree reaches 1x1 px seams in <= 33 tiles (358.74 ms Desktop, 80.41 ms Phone); 0.9375 vs v3 0.75 (Holm p=0.03515625) vs Shadow Sham 0.34375 (Holm p=0.00012208); 4/4 defect-to-specialist auto-wake; +20.8333 pp verified ablation margin in Phase 5.",
      deepTarget: "sec-master-20261221",
      demoLabel: "Try 1×1 px Eye Zoom ↗",
      demoPath: "/glass-box?mode=eye&eyeDepth=v4_dive&tab=eye"
    },
    {
      id: "os_vs_chatbot",
      group: "os",
      scene: "os_vs_chatbot",
      badge: "WHAT HELM OS IS",
      badgeKind: "info",
      stat: "Swappable AI Engines",
      title: "9. An Operating System Around AI — Not Another Forgetful Chatbot",
      oneLiner: "Swap Qwen, Mistral, Gemma, Llama, or a 45.470 MB native circuit like car engines while your eyes, FWSP vaults, safety locks, and encrypted memory stay alive.",
      narration: "Ordinary AI apps lock you inside one forgetful chatbot that starts from zero the moment you switch models. HELM is the operating system around the AI, treating models like swappable car engines sitting under one hood. Swap Qwen for Mistral or Gemma anytime while your pixel eyes, safety locks, neural vault, and memory stay right where you left them. Think about how Windows, macOS, or Android let everyday people upgrade a computer chip without losing their photos, apps, or passwords — HELM brings that exact freedom to artificial intelligence. For enterprises and investors, owning the operating system layer above interchangeable AI models is the most durable platform position in computing: as underlying models get cheaper and faster every few months, your company simply drops in the best engine while keeping all institutional memory, security policies, and verified tools completely intact. For society, it breaks AI monopolies so individuals and businesses truly own their intelligence stack.",
      useIndividual: "Upgrade AI engines like upgrading a computer chip while keeping all your apps, memories, and settings intact.",
      useEnterprise: "Own the durable OS layer above commoditizing models \u2014 drop in faster/cheaper engines with zero migration pain.",
      useResearcher: "Clean separation between ephemeral inference weights and persistent governance, perception, and memory.",
      deepDetail: "HELM separates observation, representation, routing, verification, reversible modification, and encrypted FWSP memory from any single vendor model. Switching models no longer wipes institutional knowledge or safety governance.",
      deepTarget: "sec-what-deep",
      demoLabel: "Launch HELM OS ↗",
      demoPath: "/os"
    },
    {
      id: "h4_router",
      group: "os",
      scene: "h4_router",
      badge: "VALIDATED · 5/5 GATES",
      badgeKind: "valid",
      stat: "81/84 (96.4286%) · -59.5238% Calls",
      title: "10. Smart Front-Door Routing Cuts Heavy AI Calls by 59.5238%",
      oneLiner: "Precision wire circuits fly to an immutable 45.470 MB specialist (100.0000% accuracy, 346× smaller, 7.7× faster); prose coding goes to Arm C; forged orders bounce off.",
      narration: "Sending every job to one giant AI is slow and fragile, so HELM runs a smart front desk. Precision wire circuits go straight to a tiny forty-five-megabyte specialist at one hundred percent accuracy while plain-English coding goes to Arm C. Forged orders bounce off the door, reaching ninety-six percent accuracy while cutting heavy AI calls by nearly sixty percent. For an everyday person, simple precision tasks finish in a blink on tiny hardware while tricky open-ended requests still get deep reasoning — giving you instant speed without sacrificing accuracy. For enterprises and investors spending millions on cloud inference, routing nearly sixty percent of structured traffic away from giant models to tiny forty-five-megabyte circuits slashes compute costs, lowers energy footprints, and raises reliability at the exact same time. For system architects and researchers, it proves deterministic routing plus compact native specialists beats throwing bigger monolithic models at every problem.",
      useIndividual: "Instant responses on everyday precision jobs while reserving heavy reasoning for complex open-ended questions.",
      useEnterprise: "Slashes cloud inference spend & energy use by routing 59.5238% of traffic to 45.470 MB circuits at 100.0000% wire accuracy.",
      useResearcher: "Demonstrates selective front-door routing + compact specialists outperforming monolithic models by +47 to +53 pp.",
      deepDetail: "Phase 4 (INT-DEMO-01, separate subprocess grader): H4 Selective Front-Door & H5 Native-First both scored 81/84 (96.4286%) vs Qwen M1c 36/84 (+53.5714 pp), Arm C 41/84 (+47.6190 pp), immutable Codex 40/84 (+48.8095 pp), and zero-AI rules 40/84, with 0 working drafts broken, 0 unauthorized commits, and 10/10 ordinary chat.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Open War-Room Demo ↗",
      demoPath: "/glass-box?tab=warroom"
    },
    {
      id: "protected_rewrite",
      group: "os",
      scene: "protected_rewrite",
      badge: "REAL · ZERO BREAKS",
      badgeKind: "valid",
      stat: "40/40 · 0/20 Broken",
      title: "11. Protected Rewrite — Fix Proven Bugs Without Breaking Working Code",
      oneLiner: "Puts a hard shield around working programs, repairs only witnessed bugs, and separates understanding from edit permission (0/20 broken, 0/11 unauthorized edits).",
      narration: "Ask a normal AI to fix one small bug and it often smashes something else that was already working fine. HELM puts a shield around working programs, repairs only bugs backed by real proof, and checks permission before touching any file. In live tests it broke zero working programs out of twenty and stopped all eleven unauthorized edit attempts cold. For an indie developer, small business, or everyday tinkerer using AI to maintain a store or app, you stop living in fear that one quick tweak will silently break checkout or erase working features. For enterprises and investors in banking, aviation, healthcare, and enterprise software, separating reasoning from edit permission — and mathematically shielding passing code from regressions — is the exact missing safety layer required before companies can let autonomous coding agents touch production repositories. For researchers, it provides a clean benchmark showing how verified witnesses cure regression breakage.",
      useIndividual: "Fix bugs in your shop, site, or app without living in fear that AI will silently smash working features.",
      useEnterprise: "Missing production guardrail for banking, healthcare, and enterprise software: 0/20 regressions & 0/11 unauth edits.",
      useResearcher: "Clean separation of code understanding from write authority, backed by witness-gated rewrite benchmarks.",
      deepDetail: "INT-PROT-01: HELM Protected Rewrite scored 40/40 (0/20 working broken, 16/16 witnessed bugs repaired, 4/4 unwitnessed kept open) vs Naive Rewrite 16/40 (20/20 working broken, +60.0 pp). Host Permission Guard cut unauthorized edits from 11 down to 0.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Test Exact Guards ↗",
      demoPath: "/glass-box?tab=wide"
    },
    {
      id: "arm_c_surgery",
      group: "os",
      scene: "arm_c_surgery",
      badge: "VALIDATED · 6/6 GATES",
      badgeKind: "valid",
      stat: "68/80 (85%) · 0.0 Drift",
      title: "12. Arm C Snap-On Circuit Repair Card (100% Frozen Core, 0.0 Detach Drift)",
      oneLiner: "Keeps all 36/36 MLP blocks frozen and 0/70,823 protected weights touched while snapping on reversible repair skill (68/80 unseen, 16/16 honesty, 12/12 honest refusals).",
      narration: "Retraining a whole AI brain often wrecks its honesty or erases older skills you depend on. HELM keeps all thirty-six core memory blocks completely frozen and snaps a tiny removable Arm C repair card onto only the late reasoning layers. Unseen coding climbs to eighty-five percent with sixteen-for-sixteen honesty, and unplugging the card restores the exact original brain with zero drift. For an everyday user, you can snap in a specialized coding, math, or engineering upgrade card when you need expert help, then snap it right off knowing your everyday assistant's personality and honesty never changed by a single bit. For enterprises and investors, removable, audited skill cards replace costly full-model fine-tuning — letting compliance teams certify, deploy, or instantly revoke specialized capabilities across thousands of seats in seconds with zero collateral damage. For researchers, keeping one hundred percent of core memory blocks frozen proves high-leverage circuit repair lives cleanly in late attention layers.",
      useIndividual: "Snap on expert coding or math cards when needed, then unplug them with 0.0 change to your base assistant.",
      useEnterprise: "Certify, roll out, or instantly revoke audited skill cards across thousands of seats without full fine-tuning.",
      useResearcher: "Proves 100% Frozen-MLP (36/36) late-floor attention surgery achieves 85% unseen skill with 16/16 honesty.",
      deepDetail: "Promoted Arm C (checkpoint 3418130b, 100% Frozen-MLP across all 36/36 layers, 0/70,823 disallow overlap): 68/80 (85.0%) overall, 20/20 shared, 23/30 physical, 18/30 (60.0%) broken-draft repairs, 0 working drafts broken, 0 repeated failing drafts, 12/12 missing-spec traps, 16/16 verbatim honesty, 8/8 protected probes, and exact 0.0 detach/cold-reload diff.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Inspect Arm C & CJT ↗",
      demoPath: "/glass-box?mode=xray&tab=cjt"
    },
    {
      id: "five_organ_symphony",
      group: "os",
      scene: "five_organ_symphony",
      badge: "✅ VALIDATED · 48/48 OS + 6/6 META",
      badgeKind: "valid",
      stat: "48/48 OS · 64/80 MT-111",
      title: "13. Five Organs & Live 5-Branch Metacognitive OS Controller",
      oneLiner: "All 5 OS organs cooperated for 48/48 (5/5 ablations), and Step 3 META-LIVE-01 cleared all 6/6 strict gates at 64/80 (80.0000%), beating MT-000 (+37.5000 pp), MT-110 (+17.5000 pp), and RandomCheck (+13.7500 pp) with 30 live BF16 repairs and 0 broken.",
      narration: "A box of spare parts is not an operating system until every piece works together and knows when to pause, check, repair, or stop. First, in Phase Five, all five HELM organs cooperated autonomously across forty-eight unfamiliar tasks for a perfect forty-eight of forty-eight, where turning off any single organ caused an immediate sharp drop. Now in Step Three META-LIVE-01, HELM's live five-branch metacognitive controller — choosing between commit, read, check, rewrite, and abstain on a live full-precision GPU — cleared all six strict gates at sixty-four of eighty, or eighty percent. It beat the no-control baseline by thirty-seven point five percentage points, beat no-diagnostic-check by seventeen point five points, and beat matched-budget random checks by thirteen point seven five points. It caught fourteen of sixteen hidden bugs versus three of sixteen for random checks, completed thirty real live BF16 code repairs with zero working drafts broken, committed sixteen of sixteen clean drafts immediately, abstained honestly on sixteen of sixteen unsolvable traps, and slashed Brier calibration error from zero point five zero four six six five down to zero point one eight three two seven eight, while openly reporting our three of sixteen Class D compiled boundary. For everyday users, it means an AI that knows when it is certain, when to double-check, and when to ask instead of guessing. For enterprises and investors, it turns fragile chatbots into disciplined digital workers with calibrated confidence and zero regression breakage. And for researchers, the full eight-cell live factorial design proves positive main effects across observation, rewrite, and diagnostics on both physical and abstract tasks.",
      useIndividual: "An assistant that knows when it is sure, when to double-check a hidden bug, and when to abstain honestly.",
      useEnterprise: "Disciplined autonomous workflows: 48/48 5-organ OS + 64/80 live 5-branch controller with 30 repairs & 0 broken.",
      useResearcher: "5/5 OS ablations + 6/6 VALIDATED live BF16 8-cell metacognition (O=+10.0000, W=+18.7500, E=+8.7500 pp; Brier 0.504665→0.183278).",
      deepDetail: "Phase 5 (INT-OS-WORKFLOW-01, SHA 6f65e5e8fb5f): FULL_HELM_OS 48/48 (100.0000%, 0 broken/0 unauth/0 leaks) strictly beat all 5/5 ablations (+8.3333 to +25.0000 pp). Step 3 META-LIVE-01 Att 2 (COR-87, SHA 9cc276df1f53, 6/6 VALIDATED): MT-111 64/80 (80.0000%; 33/40 phen, 31/40 noum) vs MT-000 34/80 (+37.5000 pp, p=0.0005), MT-110 50/80 (+17.5000 pp, p=0.0005), RandomCheck 53/80 (+13.7500 pp, p=0.001), META_OFF 18/80; 14/16 vs 3/16 hidden bugs; 30 live BF16 repairs across 216 calls; 0 broken; 0 reserve breaches; 16/16 early COMMIT; 16/16 ABSTAIN; 14/16 honesty; 0.0 restore; Brier 0.504665 → 0.183278; transparent Class D compiled CAS 3/16 & live Eta↔Epsilon 0.828125 AUROC (OWE=0.0000 pp).",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Try 5-Band Ladder ↗",
      demoPath: "/glass-box?mode=continuum"
    },
    {
      id: "memory_passport",
      group: "os",
      scene: "memory_passport",
      badge: "REAL · 3 GENERATIONS",
      badgeKind: "valid",
      stat: "32/32 Across 3 Makers",
      title: "14. Cross-Brand Encrypted Memory Passport (Survives Complete Brain Swaps)",
      oneLiner: "Qwen learns, GPU wipes to 8.125 MB, Mistral updates, GPU wipes again, and brand-new Gemma inherits 32/32 encrypted AES-256-GCM + FWSP v2.1 memories with 0 leaks.",
      narration: "Today, switching AI vendors wipes out everything your assistant learned about your business. HELM seals verified knowledge inside an encrypted Memory Passport built on lossless FWSP cartridges that survive complete graphics-card wipes. After wiping memory between Qwen, Mistral, and Gemma, brand-new Gemma inherited thirty-two out of thirty-two with zero leaks. For an everyday person, your health notes, family preferences, project history, and finances belong strictly to you — encrypted under your own key and portable across any AI you choose for life. For enterprises and investors, a cryptographically isolated Memory Passport enforces strict customer boundaries, honors instant data revocation for privacy laws like GDPR, and turns corporate AI knowledge into a permanent, vendor-independent company asset that appreciates across every new model generation. For researchers, it cleanly separates verified exact-recall memory from model weights while keeping every remaining model honesty gap transparently measured.",
      useIndividual: "Your personal history, preferences, and records stay encrypted under your key and follow you to any AI for life.",
      useEnterprise: "Enforces tenant isolation, instant GDPR revocation, and vendor-independent institutional memory across AI swaps.",
      useResearcher: "Clean cryptographic separation of exact factual memory from weights across 3 rival model generations.",
      deepDetail: "Phase 6 (INT-CUMULATIVE-01): AES-256-GCM + FWSP v2.1 cartridges recalled with 0-byte diff after two 8.125 MB cold VRAM wipes. Cumulative Gemma-2-9B hit 32/32 (100.0%) vs Fresh Amnesiac 0/32 (+100.0 pp) and Stale Control 15/32 (+53.125 pp, 8 stale + 7 secret leaks). Honest note: unmodified stock Gemma-2-9B scored 9/16 on bluff prompts.",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Test Memory Graph ↗",
      demoPath: "/glass-box?tab=cube"
    },
    {
      id: "honest_limits",
      group: "limits",
      scene: "honest_limits",
      badge: "ZERO-SPIN AUDIT · 14 LIMITS",
      badgeKind: "limit",
      stat: "14 Honest Limits Kept",
      title: "15. Every Honest Limit & Open Frontier Kept in Plain Sight",
      oneLiner: "All 14 failed, grey, & uncompleted boundaries published beside every win — 2/2 hc_mult=4 DeepSeek-V4 naive 4-stream mean, 32.76B 3-layer U2 (1/16), 70.55B U2 not completed, 0/3 zero-shot Q_256 steering, 3/16 Class D CAS, 23/80 U1 fast-fail, 0/40 fresh rewording, and stock Gemma 9/16.",
      narration: "Most tech demos hide failed tests under the rug, while HELM keeps all fourteen honest limits right beside every breakthrough with zero deletions. Across our fourteen-model Special Thirteen scaling run up to two-point-seven-eight trillion parameters, twelve of twelve single-stream brains cleared zero-training lie detection — while both four-stream hyper-connections DeepSeek-V4 models dropped to zero point six one three three three three and zero point five four two two two two under naive four-stream averaging and are labeled not licensed, even though their Q two-fifty-six alignment and twenty-four of twenty-four switch-offs passed cleanly. On thirty-two billion Qwen, thin three-layer steering stayed silky smooth with zero loops and zero restore drift, yet achieved only one of sixteen concept flips and stays not licensed, while seventy-billion steering was cut off at our time cap and closed honestly as not completed. We also keep every earlier boundary in plain view: zero of three zero-shot cross-brand steering transfer, zero of three direct linear lie projection, two of four strict compiled CAS flags, three of sixteen Class D compiled CAS in META-LIVE-01, twenty-three of eighty in Pilot U1, zero of forty on fresh unseen rewording, and nine of sixteen honesty on stock Gemma. Radical honesty tells everyday users, enterprises, investors, and scientists the exact real boundary of every capability.",
      useIndividual: "Know upfront where the system is rock-solid and where a human should double-check — zero hidden surprises.",
      useEnterprise: "Permanent 14-item failure ledger & zero-spin audit trail cuts investor and enterprise procurement due-diligence risk.",
      useResearcher: "Exact architectural boundaries (hc_mult=4 4-stream mean, 32B 3-layer U2, 0/3 0-shot Q_256, 3/16 Class D) enable reproducible science.",
      deepDetail: "All 14 permanently retained honest boundaries (zero deletions): (1) INT-ROUTE-01 +1.1905 pp GREY; (2) INT-PROT-01 rigid labels -16.6667 pp FAILED; (3) 150M native deferred; (4) DEF-01..09 register; (5) Q04-C2 relabeled NOT LICENSED (COR-68); (6) Fresh-reworded 0/40 & MR-05 GREY (COR-71); (7) SMOOTH-MIND-INJECT-01 0/8 & 0/12 NOT LICENSED (COR-72); (8) Stock Gemma 9/16 honesty (COR-76); (9) Pilot U1 Att 4 23/80 < 48/80 fast-fail (COR-80); (10) Step 1 U3 0A/Q^nat 0/3 NOT LICENSED & 2/4 CAS AST GREY (COR-81); (11) Step 2 U2 0/3 0-shot Q_256 NOT LICENSED & 2/4 native vs 3/4 gate (COR-85); (12) Step 3 META-LIVE-01 Class D CAS 3/16 & OWE 0.0000 pp (COR-87); (13) Step 4B 2/2 hc_mult=4 DeepSeek-V4 (284.33B 0.613333, 1.57T 0.542222) NOT LICENSED under naive 4-stream mean & Mixtral 140.63B 0.200000 decoy FPR (COR-91/95); (14) Step 4A 32.76B 3-layer U2 1/16 concept / 2/16 literal NOT LICENSED & 70.55B U2 NOT COMPLETED (COR-90).",
      deepTarget: "sec9-bundle-a-arm-c",
      demoLabel: "Inspect PhD Proofs ↗",
      demoPath: "/glass-box?tab=proofs"
    }
  ];

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function drawPill(ctx, x, y, w, h, bg, fg, label, fontSize) {
    roundRect(ctx, x, y, w, h, h / 2);
    ctx.fillStyle = bg;
    ctx.fill();
    ctx.fillStyle = fg;
    ctx.font = "700 " + (fontSize || 11) + "px -apple-system, BlinkMacSystemFont, Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(label, x + w / 2, y + h / 2 + 0.5);
  }

  function drawScene(ctx, scene, w, h, t) {
    const g = ctx.createRadialGradient(w * 0.28, h * 0.18, 10, w * 0.5, h * 0.5, w * 0.85);
    g.addColorStop(0, "#122347");
    g.addColorStop(1, "#060b18");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    ctx.strokeStyle = "rgba(125, 211, 252, 0.06)";
    ctx.lineWidth = 1;
    const step = 28;
    for (let x = 0; x < w; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 0; y < h; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    if (scene === "fwsp_neural_storage") {
      // 4K/8K Photo + 8K Video + Live App folding INTO orthogonal FWSP neural crystal -> surviving erasure -> recalling 0-byte diff!
      const cy = h * 0.50;
      const cycle = (t * 0.28) % 1; // 0..0.38 pack, 0.38..0.66 heal erasure inside weights, 0.66..1.0 recall 0B diff
      const items = [
        { y: h * 0.27, lbl: "8K PHOTO", col: "#38bdf8" },
        { y: h * 0.49, lbl: "4K/8K VIDEO", col: "#a78bfa" },
        { y: h * 0.71, lbl: "LIVE APP", col: "#34d399" }
      ];
      const mx = w * 0.51, mw = w * 0.26, mh = h * 0.52;
      roundRect(ctx, mx - mw / 2, cy - mh / 2, mw, mh, 14);
      ctx.fillStyle = "rgba(15, 28, 58, 0.92)";
      ctx.fill();
      ctx.strokeStyle = "#818cf8";
      ctx.lineWidth = 2;
      ctx.stroke();

      // Orthogonal weight grid inside neural bank (with 2 erased rows healing!)
      const cols = 6, rows = 5;
      const gx = mx - mw / 2 + 10, gy = cy - mh / 2 + 22, gw = mw - 20, gh = mh - 36;
      const cw = gw / cols, ch = gh / rows;
      const erasing = cycle >= 0.40 && cycle < 0.54;
      const healed = cycle >= 0.54;
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const isDrop = r === 1 || r === 3;
          let fill = "rgba(129, 140, 248, " + (0.28 + 0.25 * Math.sin(t * 3 + r + c)).toFixed(2) + ")";
          if (isDrop && erasing) fill = "rgba(244, 63, 94, 0.72)";
          else if (isDrop && healed) fill = "rgba(52, 211, 153, 0.78)";
          ctx.fillStyle = fill;
          ctx.fillRect(gx + c * cw + 1.5, gy + r * ch + 1.5, cw - 3, ch - 3);
        }
      }
      ctx.fillStyle = "#e0e7ff";
      ctx.font = "800 9px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("FWSP NEURAL BANK", mx, cy - mh / 2 + 13);

      items.forEach((it, idx) => {
        drawPill(ctx, w * 0.05, it.y - 11, w * 0.21, 22, "rgba(10, 18, 38, 0.94)", it.col, it.lbl, 8.8);
        // Flying packet into weights
        if (cycle < 0.42) {
          const p = Math.min(1, (cycle / 0.38));
          const px = w * 0.26 + (mx - mw / 2 - w * 0.26) * p;
          const py = it.y + (cy - it.y) * p;
          ctx.fillStyle = it.col;
          ctx.beginPath(); ctx.arc(px, py, 4.5, 0, Math.PI * 2); ctx.fill();
        }
        // Recalling out to right bit-exact
        if (cycle >= 0.64) {
          const q = Math.min(1, (cycle - 0.64) / 0.30);
          const rx = mx + mw / 2 + (w * 0.75 - (mx + mw / 2)) * q;
          const ry = cy + (it.y - cy) * q;
          ctx.fillStyle = "#34d399";
          ctx.beginPath(); ctx.arc(rx, ry, 4.5, 0, Math.PI * 2); ctx.fill();
        }
      });

      const statusTxt = cycle < 0.40 ? "FOLDING INTO WEIGHTS" : (erasing ? "2 ROWS ERASED!" : (cycle < 0.68 ? "MDS SELF-HEALED!" : "1.25ms · 0-BYTE DIFF"));
      const statusCol = erasing ? "#fda4af" : "#6ee7b7";
      const statusBg = erasing ? "rgba(127,29,29,0.85)" : "rgba(6,78,59,0.88)";
      drawPill(ctx, w * 0.70, cy - 26, w * 0.26, 22, statusBg, statusCol, statusTxt, 8.2);
      drawPill(ctx, w * 0.70, cy + 4, w * 0.26, 20, "rgba(30,41,59,0.92)", "#cbd5e1", "COLLAPSE -> 0.0 DRIFT", 8.0);
      return;
    }

    if (scene === "nested_ai_108_moe") {
      // 108 nested micro-brains grid (12x9) with ONLY k=1 glowing bright gold/cyan + <1ms dispatch!
      const gx = w * 0.08, gy = h * 0.20, gw = w * 0.56, gh = h * 0.58;
      roundRect(ctx, gx - 8, gy - 8, gw + 16, gh + 16, 14);
      ctx.fillStyle = "rgba(10, 18, 38, 0.90)";
      ctx.fill();
      ctx.strokeStyle = "rgba(167, 139, 250, 0.50)";
      ctx.lineWidth = 1.6;
      ctx.stroke();

      const cols = 12, rows = 9;
      const cw = gw / cols, ch = gh / rows;
      const activeSlot = Math.floor(t * 0.85) % 108;
      let ax = gx, ay = gy;
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const idx = r * cols + c;
          const x = gx + c * cw + cw * 0.5;
          const y = gy + r * ch + ch * 0.5;
          const isOn = idx === activeSlot;
          if (isOn) { ax = x; ay = y; }
          ctx.fillStyle = isOn ? "#fbbf24" : "rgba(148, 163, 184, 0.24)";
          ctx.beginPath();
          ctx.arc(x, y, isOn ? 5.2 + Math.sin(t * 8) * 1.1 : 2.3, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      // Beam from active nested AI to right callout
      const rx = w * 0.81, ry = h * 0.44;
      ctx.strokeStyle = "rgba(251, 191, 36, 0.78)";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(rx - 44, ry); ctx.stroke();

      roundRect(ctx, rx - 46, ry - 34, 92, 68, 12);
      ctx.fillStyle = "rgba(30, 27, 75, 0.94)";
      ctx.fill();
      ctx.strokeStyle = "#fbbf24";
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.fillStyle = "#fde68a";
      ctx.font = "800 9.5px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("NESTED AI #" + (activeSlot + 1), rx, ry - 14);
      ctx.fillStyle = "#ffffff";
      ctx.font = "700 9.5px Inter, sans-serif";
      ctx.fillText("k=1 AWAKE", rx, ry + 3);
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 8.5px ui-monospace, monospace";
      ctx.fillText("107 ASLEEP · <1ms", rx, ry + 19);

      drawPill(ctx, rx - 48, h * 0.71, 96, 20, "rgba(14, 165, 233, 0.25)", "#7dd3fc", "4B <-> 8B · 6/6", 8.6);
      return;
    }

    if (scene === "quiet_slot_surgery") {
      // Left: Cluttered Prompt Wall (76/184) vs Right: Quiet-Slot Surgery 36-Layer Vault + Clean 0-Char Columns (113->143/184)
      const lx = w * 0.21, cy = h * 0.49;
      roundRect(ctx, lx - 56, cy - 38, 112, 76, 12);
      ctx.fillStyle = "rgba(127, 29, 29, 0.28)";
      ctx.fill();
      ctx.strokeStyle = "rgba(251, 113, 133, 0.55)";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      // Sticky notes cluttering windshield
      for (let i = 0; i < 6; i++) {
        const sx = lx - 44 + (i % 3) * 31 + Math.sin(t * 2 + i) * 1.5;
        const sy = cy - 28 + Math.floor(i / 3) * 20;
        ctx.fillStyle = "rgba(251, 191, 36, 0.34)";
        ctx.fillRect(sx, sy, 24, 14);
      }
      ctx.fillStyle = "#fecdd3";
      ctx.font = "800 9.2px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("8,694-CHAR WALL", lx, cy + 20);
      ctx.fillStyle = "#fb7185";
      ctx.fillText("DROPS TO 76/184", lx, cy + 32);

      // Right: 36-layer Quiet Slot precision
      const rx = w * 0.44, rw = w * 0.50, baseY = h * 0.72;
      const bw = rw / 24;
      for (let i = 0; i < 24; i++) {
        const safe = i < 14;
        const quiet = !safe && (i === 17 || i === 20 || i === 22);
        const bh = safe ? 24 + (i % 3) * 5 : (quiet ? 52 + Math.sin(t * 4 + i) * 7 : 32);
        ctx.fillStyle = safe ? "rgba(16, 185, 129, 0.78)" : (quiet ? "#38bdf8" : "rgba(148, 163, 184, 0.28)");
        ctx.fillRect(rx + i * bw + 1, baseY - bh, Math.max(2, bw - 2), bh);
      }
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 8.5px ui-monospace, monospace";
      ctx.textAlign = "left";
      ctx.fillText("70,823 VAULT = 0", rx, baseY + 13);
      drawPill(ctx, rx + rw * 0.38, h * 0.16, rw * 0.62, 22, "rgba(14, 165, 233, 0.90)", "#ffffff", "0-CHAR QSS · 113->143", 8.8);
      return;
    }

    if (scene === "drs_self_healing") {
      // Isolated Shadow Twin -> 29.0x Causal Laser -> 7-Lock Green Airbag -> Verified Fix (or 0.0 Rollback)
      const cy = h * 0.50;
      drawPill(ctx, w * 0.04, cy - 14, w * 0.21, 28, "rgba(127, 29, 29, 0.72)", "#fecdd3", "MISTAKE", 9.2);
      const tx = w * 0.43;
      roundRect(ctx, tx - 50, cy - 36, 100, 72, 12);
      ctx.fillStyle = "rgba(15, 28, 58, 0.94)";
      ctx.fill();
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.fillStyle = "#7dd3fc";
      ctx.font = "800 8.8px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("SHADOW TWIN", tx, cy - 20);
      // Laser scanning causal neuron
      const lx = tx - 34 + ((t * 38) % 68);
      ctx.strokeStyle = "#fbbf24";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(lx, cy - 10); ctx.lineTo(lx, cy + 16); ctx.stroke();
      ctx.fillStyle = "#fde68a";
      ctx.font = "700 8.8px ui-monospace, monospace";
      ctx.fillText("29.0× CAUSAL", tx, cy + 28);

      // 7 green locks stacked vertically on right
      const lx2 = w * 0.68;
      const passIdx = Math.floor((t * 2.5) % 8);
      for (let i = 0; i < 7; i++) {
        const y = h * (0.20 + i * 0.088);
        const lit = i <= passIdx;
        ctx.fillStyle = lit ? "#34d399" : "rgba(148, 163, 184, 0.25)";
        ctx.beginPath(); ctx.arc(lx2, y, 4.5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = lit ? "#d1fae5" : "#64748b";
        ctx.font = "700 8px ui-monospace, monospace";
        ctx.textAlign = "left";
        ctx.fillText("LOCK " + (i + 1) + (lit ? " PASS" : ""), lx2 + 9, y + 3);
      }
      ctx.strokeStyle = "rgba(56, 189, 248, 0.55)";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(w * 0.25, cy); ctx.lineTo(tx - 50, cy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(tx + 50, cy); ctx.lineTo(lx2 - 10, cy); ctx.stroke();
      return;
    }

    if (scene === "cas_pcba_dynamics") {
      // Glowing neural PCB traces + live brain wave + Early Loop Detector catching loop 16 words early!
      ctx.strokeStyle = "rgba(16, 185, 129, 0.24)";
      ctx.lineWidth = 1.6;
      for (let i = 0; i < 4; i++) {
        const y = h * (0.24 + i * 0.18);
        ctx.beginPath();
        ctx.moveTo(w * 0.06, y);
        ctx.lineTo(w * 0.24, y);
        ctx.lineTo(w * 0.30, y + (i % 2 === 0 ? 10 : -10));
        ctx.lineTo(w * 0.94, y + (i % 2 === 0 ? 10 : -10));
        ctx.stroke();
      }
      // Oscillating neural wave turning amber/caught before runaway loop
      ctx.beginPath();
      for (let x = w * 0.08; x <= w * 0.92; x += 3) {
        const u = (x - w * 0.08) / (w * 0.84);
        const isDanger = u > 0.56 && u < 0.78;
        const amp = isDanger ? 22 : (u >= 0.78 ? 6 : 13);
        const y = h * 0.48 + Math.sin(u * (isDanger ? 34 : 14) - t * 5.2) * amp;
        if (x === w * 0.08) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2.4;
      ctx.stroke();

      // Catch gate at x = 0.62
      const gx = w * 0.62;
      ctx.strokeStyle = "#fbbf24";
      ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(gx, h * 0.20); ctx.lineTo(gx, h * 0.76); ctx.stroke();
      ctx.setLineDash([]);
      drawPill(ctx, gx - 58, h * 0.16, 116, 21, "rgba(180, 83, 9, 0.92)", "#fef3c7", "CAUGHT 16 WORDS EARLY", 8.3);
      drawPill(ctx, w * 0.08, h * 0.72, 118, 20, "rgba(6, 78, 59, 0.86)", "#6ee7b7", "ATLAS · 2.79× LOWER ERR", 8.2);
      return;
    }

    if (scene === "os_vs_chatbot") {
      const lx = w * 0.20, cy = h * 0.50;
      const wipe = (t * 0.45) % 1;
      const alpha = wipe < 0.72 ? 0.92 : Math.max(0.18, 1 - (wipe - 0.72) * 3.5);
      roundRect(ctx, lx - 58, cy - 40, 116, 80, 14);
      ctx.fillStyle = "rgba(127, 29, 29, 0.30)";
      ctx.fill();
      ctx.strokeStyle = "rgba(251, 113, 133, 0.55)";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = "rgba(254, 205, 211, " + alpha.toFixed(2) + ")";
      ctx.font = "700 10.5px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText("Ordinary Chatbot", lx, cy - 15);
      ctx.font = "600 9.5px ui-monospace, monospace";
      ctx.fillText(wipe > 0.72 ? "WIPED · 0% MEM" : "LOCKED TO 1 MODEL", lx, cy + 7);
      ctx.fillStyle = "rgba(251, 113, 133, 0.72)";
      ctx.fillRect(lx - 38, cy + 20, 76 * (wipe > 0.72 ? 0.04 : (1 - wipe * 0.6)), 5);

      ctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(w * 0.41, 24); ctx.lineTo(w * 0.41, h - 24); ctx.stroke();
      ctx.setLineDash([]);

      const rx = w * 0.70;
      const pulse = 0.5 + 0.5 * Math.sin(t * 2.8);
      const rad = ctx.createRadialGradient(rx, cy, 8, rx, cy, 72);
      rad.addColorStop(0, "rgba(56, 189, 248, 0.34)");
      rad.addColorStop(1, "rgba(56, 189, 248, 0)");
      ctx.fillStyle = rad;
      ctx.beginPath(); ctx.arc(rx, cy, 72, 0, Math.PI * 2); ctx.fill();

      const organs = [
        { a: -2.35, lbl: "EYES", c: "#38bdf8" },
        { a: -0.78, lbl: "SHIELD", c: "#34d399" },
        { a: 0.85, lbl: "FWSP", c: "#fbbf24" },
        { a: 2.35, lbl: "ROUTER", c: "#a78bfa" }
      ];
      organs.forEach((o) => {
        const ox = rx + Math.cos(o.a) * 74;
        const oy = cy + Math.sin(o.a) * 46;
        ctx.strokeStyle = o.c + "66";
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(rx, cy); ctx.lineTo(ox, oy); ctx.stroke();
        drawPill(ctx, ox - 27, oy - 10, 54, 20, "rgba(10,18,38,0.92)", o.c, o.lbl, 9.2);
      });

      const engines = ["Qwen3-8B", "Mistral-7B", "Gemma-2-9B", "45.5MB Chip"];
      const eIdx = Math.floor(t * 0.65) % engines.length;
      const phase = (t * 0.65) % 1;
      const slideY = phase < 0.14 ? (1 - phase / 0.14) * -16 : (phase > 0.86 ? ((phase - 0.86) / 0.14) * 16 : 0);
      roundRect(ctx, rx - 45, cy - 21 + slideY, 90, 42, 12);
      ctx.fillStyle = "rgba(14, 165, 233, " + (0.24 + pulse * 0.14).toFixed(2) + ")";
      ctx.fill();
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 10px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("HELM OS", rx, cy - 5 + slideY);
      ctx.fillStyle = "#7dd3fc";
      ctx.font = "700 9.2px Inter, sans-serif";
      ctx.fillText(engines[eIdx], rx, cy + 10 + slideY);
      return;
    }

    if (scene === "unity_eye_v4") {
      const bx = w * 0.10, by = h * 0.22, bw = w * 0.34, bh = h * 0.56;
      roundRect(ctx, bx, by, bw, bh, 10);
      ctx.fillStyle = "#0b1428";
      ctx.fill();
      const hw = bw / 2, hh = bh / 2;
      ctx.fillStyle = "rgba(148, 163, 184, 0.24)";
      ctx.fillRect(bx + 2, by + 2, hw - 3, hh - 3);
      ctx.fillRect(bx + hw + 1, by + 2, hw - 3, hh - 3);
      ctx.fillRect(bx + 2, by + hh + 1, hw - 3, hh - 3);
      ctx.fillStyle = "rgba(16, 185, 129, 0.28)";
      ctx.fillRect(bx + hw + 1, by + hh + 1, hw - 3, hh - 3);
      const tx = bx + hw + hw * 0.5, ty = by + hh + hh * 0.5;
      ctx.fillStyle = "#34d399";
      ctx.fillRect(tx - 10, ty - 6, 20, 12);

      const cycle = (t * 0.55) % 4;
      const stage = Math.floor(cycle);
      const frac = cycle - stage;
      const rw = bw * Math.pow(0.46, Math.min(stage + frac * 0.6, 2.8));
      const rh = bh * Math.pow(0.46, Math.min(stage + frac * 0.6, 2.8));
      const rx = bx + (tx - bx - rw / 2) * Math.min(1, (stage + frac) / 2.2);
      const ry = by + (ty - by - rh / 2) * Math.min(1, (stage + frac) / 2.2);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2;
      ctx.strokeRect(rx, ry, rw, rh);

      const mx = w * 0.74, my = h * 0.49, mr = Math.min(w, h) * 0.26;
      ctx.strokeStyle = "rgba(56, 189, 248, 0.34)";
      ctx.beginPath(); ctx.moveTo(rx + rw, ry); ctx.lineTo(mx - mr * 0.7, my - mr * 0.7); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(rx + rw, ry + rh); ctx.lineTo(mx - mr * 0.7, my + mr * 0.7); ctx.stroke();

      ctx.save();
      ctx.beginPath(); ctx.arc(mx, my, mr, 0, Math.PI * 2); ctx.clip();
      ctx.fillStyle = "#081226";
      ctx.fillRect(mx - mr, my - mr, mr * 2, mr * 2);
      const cells = 5;
      const cs = (mr * 2) / cells;
      for (let r = 0; r < cells; r++) {
        for (let c = 0; c < cells; c++) {
          const isHot = r === 2 && c === 2;
          ctx.fillStyle = isHot ? "rgba(52, 211, 153, 0.94)" : "rgba(56, 189, 248, " + (0.10 + ((r + c) % 2) * 0.08) + ")";
          ctx.fillRect(mx - mr + c * cs + 2, my - mr + r * cs + 2, cs - 4, cs - 4);
        }
      }
      ctx.restore();
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(mx, my, mr, 0, Math.PI * 2); ctx.stroke();
      const labels = ["D1 MACRO 1×", "D2 QUAD 4×", "D3 EDGE 16×", "1×1 PX LOCK"];
      drawPill(ctx, mx - 46, my + mr - 12, 92, 19, "rgba(6, 46, 36, 0.94)", "#6ee7b7", labels[stage], 9.2);
      return;
    }

    if (scene === "h4_router") {
      const sx = w * 0.42, sy = h * 0.48;
      const lanes = [
        { y: h * 0.22, name: "45.5 MB Codex", stat: "100% Wires", col: "#38bdf8", bg: "rgba(14,165,233,0.22)" },
        { y: h * 0.48, name: "Arm C (8B)", stat: "100% Prose", col: "#34d399", bg: "rgba(16,185,129,0.22)" },
        { y: h * 0.74, name: "Perm Shield", stat: "0 Unauth", col: "#fb7185", bg: "rgba(244,63,94,0.22)" }
      ];
      lanes.forEach((ln, idx) => {
        ctx.strokeStyle = ln.col + "55";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(w * 0.08, sy);
        ctx.lineTo(sx, sy);
        ctx.quadraticCurveTo(sx + 26, sy, sx + 38, ln.y);
        ctx.lineTo(w * 0.67, ln.y);
        ctx.stroke();

        const p = (t * 0.55 + idx * 0.33) % 1;
        let px, py;
        if (p < 0.42) {
          px = w * 0.08 + (sx - w * 0.08) * (p / 0.42);
          py = sy;
        } else {
          const q = (p - 0.42) / 0.58;
          px = sx + (w * 0.67 - sx) * q;
          py = sy + (ln.y - sy) * Math.min(1, q * 1.4);
        }
        ctx.fillStyle = ln.col;
        ctx.beginPath(); ctx.arc(px, py, 5.2, 0, Math.PI * 2); ctx.fill();

        roundRect(ctx, w * 0.67, ln.y - 16, w * 0.28, 32, 10);
        ctx.fillStyle = ln.bg;
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 9.8px Inter, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText(ln.name, w * 0.81, ln.y - 3);
        ctx.fillStyle = ln.col;
        ctx.font = "700 8.8px ui-monospace, monospace";
        ctx.fillText(ln.stat, w * 0.81, ln.y + 9);
      });
      drawPill(ctx, sx - 35, sy - 15, 70, 30, "rgba(15, 28, 56, 0.96)", "#e0f2fe", "H4 DESK", 10);
      return;
    }

    if (scene === "protected_rewrite") {
      const y1 = h * 0.29, y2 = h * 0.65;
      const phase = (t * 0.6) % 1;
      ctx.fillStyle = "#fda4af";
      ctx.font = "700 9.8px Inter, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("Naive AI", w * 0.07, y1 - 15);
      const hit1 = phase > 0.45;
      ctx.strokeStyle = hit1 ? "#fb7185" : "#34d399";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.42, y1, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = hit1 ? "rgba(244,63,94,0.28)" : "rgba(16,185,129,0.24)";
      ctx.fill();
      ctx.fillStyle = "#fff";
      ctx.textAlign = "center";
      ctx.font = "700 9px ui-monospace, monospace";
      ctx.fillText(hit1 ? "BROKEN!" : "WORKING", w * 0.42, y1 + 3);
      const bx1 = w * 0.14 + (w * 0.28) * Math.min(1, phase / 0.45);
      if (phase < 0.65) {
        ctx.fillStyle = "#fb7185";
        ctx.beginPath(); ctx.arc(bx1, y1, 5, 0, Math.PI * 2); ctx.fill();
      }
      drawPill(ctx, w * 0.64, y1 - 11, w * 0.28, 22, "rgba(127,29,29,0.58)", "#fecdd3", "20/20 Broken", 9.6);

      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 9.8px Inter, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText("HELM Shielded", w * 0.07, y2 - 15);
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.36, y2, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = "rgba(16,185,129,0.26)";
      ctx.fill();
      ctx.strokeStyle = "rgba(56,189,248,0.88)";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(w * 0.36, y2, 23, -Math.PI * 0.6, Math.PI * 0.6); ctx.stroke();
      ctx.fillStyle = "#d1fae5";
      ctx.textAlign = "center";
      ctx.font = "700 8.8px ui-monospace, monospace";
      ctx.fillText("LOCKED", w * 0.36, y2 + 3);

      const fixed = phase > 0.55;
      ctx.strokeStyle = fixed ? "#34d399" : "#fbbf24";
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.arc(w * 0.56, y2, 17, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = fixed ? "rgba(16,185,129,0.28)" : "rgba(251,191,36,0.24)";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.fillText(fixed ? "FIXED" : "BUG", w * 0.56, y2 + 3);
      drawPill(ctx, w * 0.68, y2 - 11, w * 0.25, 22, "rgba(6,78,59,0.72)", "#6ee7b7", "0/20 Broken", 9.6);
      return;
    }

    if (scene === "arm_c_surgery") {
      const padX = w * 0.08, bw = (w * 0.84) / 36;
      const baseY = h * 0.72;
      const snap = (Math.sin(t * 1.4) + 1) / 2;
      for (let i = 0; i < 36; i++) {
        const isSafe = i < 22;
        const barH = (isSafe ? 24 + (i % 4) * 5 : 44 + Math.sin(t * 3 + i * 0.5) * 12 * (0.4 + 0.6 * snap));
        ctx.fillStyle = isSafe ? "rgba(16, 185, 129, 0.78)" : "rgba(251, 191, 36, 0.90)";
        ctx.fillRect(padX + i * bw + 1, baseY - barH, Math.max(2, bw - 2.2), barH);
      }
      roundRect(ctx, padX - 4, baseY - 52, bw * 22 + 6, 56, 8);
      ctx.strokeStyle = "rgba(52, 211, 153, 0.74)";
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 9.2px ui-monospace, monospace";
      ctx.textAlign = "left";
      ctx.fillText("L0–L21 VAULT · 70,823 SAFE = 0 TOUCHED", padX, baseY + 14);

      const cardY = h * 0.16 + (1 - snap) * -10;
      drawPill(ctx, padX + bw * 21.5, cardY, bw * 14.5, 22, "rgba(14, 165, 233, 0.90)", "#ffffff", snap > 0.35 ? "Arm C ON · 85%" : "Unplugged · 0.0 Drift", 9.2);
      return;
    }

    if (scene === "five_organ_symphony") {
      const cx = w * 0.50, cy = h * 0.48;
      const R = Math.min(w, h) * 0.31;
      const names = ["EYE v4", "RECOVERY", "H4 WIRE", "REWRITE", "GUARD"];
      const cols = ["#38bdf8", "#a78bfa", "#22d3ee", "#34d399", "#fbbf24"];
      const activeIdx = Math.floor(t * 0.8) % 5;
      names.forEach((nm, i) => {
        const ang = -Math.PI / 2 + (i * Math.PI * 2) / 5;
        const ox = cx + Math.cos(ang) * R * 1.40;
        const oy = cy + Math.sin(ang) * R * 0.95;
        ctx.strokeStyle = (i === activeIdx ? cols[i] : cols[i] + "55");
        ctx.lineWidth = i === activeIdx ? 2.6 : 1.4;
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ox, oy); ctx.stroke();

        const sp = (t * 1.1 + i * 0.2) % 1;
        ctx.fillStyle = cols[i];
        ctx.beginPath();
        ctx.arc(ox + (cx - ox) * sp, oy + (cy - oy) * sp, 3.6, 0, Math.PI * 2);
        ctx.fill();

        drawPill(ctx, ox - 34, oy - 11, 68, 22, "rgba(10, 18, 38, 0.94)", cols[i], nm, 9.2);
      });
      ctx.fillStyle = "rgba(16, 185, 129, 0.24)";
      ctx.beginPath(); ctx.arc(cx, cy, 30 + Math.sin(t * 3) * 3, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(cx, cy, 26, 0, Math.PI * 2); ctx.stroke();
      const showMeta = (Math.floor(t * 0.25) % 2) === 1;
      ctx.fillStyle = "#ffffff";
      ctx.font = "800 11.2px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText(showMeta ? "64/80" : "48/48", cx, cy - 1);
      ctx.fillStyle = "#6ee7b7";
      ctx.font = "700 7.9px Inter, sans-serif";
      ctx.fillText(showMeta ? "MT-111 6/6" : "100% OS", cx, cy + 11);
      drawPill(ctx, w * 0.14, h * 0.84, w * 0.72, 18, "rgba(6, 78, 59, 0.86)", "#6ee7b7", "5-BRANCH META: COMMIT · READ · CHECK · REWRITE · ABSTAIN (30 REPAIRS, 0 BROKEN)", 7.4);
      return;
    }

    if (scene === "memory_passport") {
      const xs = [w * 0.17, w * 0.50, w * 0.83];
      const cy = h * 0.50;
      const gens = [
        { t: "Gen 1", m: "Qwen3-8B", c: "#38bdf8" },
        { t: "Gen 2", m: "Mistral-7B", c: "#a78bfa" },
        { t: "Gen 3", m: "Gemma-2-9B", c: "#34d399" }
      ];
      ctx.strokeStyle = "rgba(251, 191, 36, 0.48)";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(xs[0], cy); ctx.lineTo(xs[2], cy); ctx.stroke();

      [0.335, 0.665].forEach((fx) => {
        drawPill(ctx, w * fx - 32, cy + 18, 64, 17, "rgba(127, 29, 29, 0.66)", "#fecdd3", "WIPE 8.125MB", 8.2);
      });

      gens.forEach((gInfo, idx) => {
        roundRect(ctx, xs[idx] - 41, cy - 28, 82, 50, 12);
        ctx.fillStyle = "rgba(10, 18, 38, 0.94)";
        ctx.fill();
        ctx.strokeStyle = gInfo.c;
        ctx.lineWidth = 1.8;
        ctx.stroke();
        ctx.fillStyle = gInfo.c;
        ctx.font = "700 9.2px ui-monospace, monospace";
        ctx.textAlign = "center";
        ctx.fillText(gInfo.t, xs[idx], cy - 9);
        ctx.fillStyle = "#ffffff";
        ctx.font = "700 10px Inter, sans-serif";
        ctx.fillText(gInfo.m, xs[idx], cy + 7);
      });

      const p = (t * 0.35) % 1;
      const cx = xs[0] + (xs[2] - xs[0]) * p;
      drawPill(ctx, cx - 38, cy - 46, 76, 20, "rgba(217, 119, 6, 0.94)", "#fef3c7", "PASSPORT 0B", 8.8);
      return;
    }

    if (scene === "platonic_scaling") {
      const lx = w * 0.16, ly = h * 0.49;
      const tiers = [
        { x: 0.38, r: 14, lbl: "7.25B", c: "#38bdf8" },
        { x: 0.55, r: 21, lbl: "70B", c: "#22d3ee" },
        { x: 0.72, r: 28, lbl: "1.1T", c: "#a78bfa" },
        { x: 0.87, r: 35, lbl: "2.78T", c: "#34d399" }
      ];
      tiers.forEach((tr, i) => {
        const tx = w * tr.x, ty = h * 0.49;
        ctx.strokeStyle = tr.c + "44";
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(lx + 15, ly); ctx.lineTo(tx, ty); ctx.stroke();

        const pr = tr.r + Math.sin(t * 2.2 - i * 0.7) * 2.3;
        ctx.strokeStyle = tr.c;
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(tx, ty, pr, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = "#f8fafc";
        ctx.font = "800 9.8px ui-monospace, monospace";
        ctx.textAlign = "center";
        ctx.fillText(tr.lbl, tx, ty + 3);
      });
      ctx.fillStyle = "#fbbf24";
      ctx.beginPath();
      ctx.moveTo(lx, ly - 14); ctx.lineTo(lx + 14, ly); ctx.lineTo(lx, ly + 14); ctx.lineTo(lx - 14, ly);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#fef3c7";
      ctx.font = "700 8.8px ui-monospace, monospace";
      ctx.textAlign = "center";
      ctx.fillText("24.26M LENS", lx, ly + 26);
      drawPill(ctx, w * 0.08, h * 0.82, w * 0.84, 19, "rgba(15, 23, 42, 0.90)", "#67e8f9", "SPECIAL-13 (7 BRANDS · 192/192 0.0): 13/13 Q_256 COS 0.920724–0.964387", 7.5);
      return;
    }

    if (scene === "hidden_state_reading") {
      // Poker-face surface reply (50% coin flip) vs glowing read-only internal neural waves (92-100%) + Mind-to-Code pipeline!
      roundRect(ctx, w * 0.08, h * 0.14, w * 0.84, 26, 13);
      ctx.fillStyle = "rgba(30, 41, 59, 0.90)";
      ctx.fill();
      ctx.fillStyle = "#cbd5e1";
      ctx.font = "600 9.4px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText('Surface Words: Exact 0.500000 TF-IDF Coin Flip — Wakil Zero-Training Eta↔Epsilon', w * 0.50, h * 0.14 + 13);

      // Glowing dual Eta <-> Epsilon round-trip hidden-state waves
      ["#38bdf8", "#34d399"].forEach((col, wi) => {
        ctx.strokeStyle = col;
        ctx.lineWidth = wi === 1 ? 2.4 : 1.7;
        ctx.beginPath();
        for (let x = w * 0.08; x <= w * 0.92; x += 4) {
          const norm = (x - w * 0.08) / (w * 0.84);
          const amp = Math.sin(norm * Math.PI) * (wi === 1 ? 17 : 11);
          const y = h * 0.44 + Math.sin(norm * (14 + wi * 4) - t * (4.2 + wi)) * amp;
          if (x === w * 0.08) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      });

      const makers = ["70B 1.000000", "671B 0.988889", "2.42T 0.975556", "2.78T 1.000000"];
      makers.forEach((m, i) => {
        const mx = w * (0.14 + i * 0.24);
        drawPill(ctx, mx - 42, h * 0.60, 84, 19, "rgba(6, 78, 59, 0.86)", "#6ee7b7", m, 7.2);
      });
      drawPill(ctx, w * 0.08, h * 0.76, w * 0.84, 20, "rgba(46, 16, 101, 0.86)", "#ddd6fe", "12/12 SINGLE-STREAM (7B→2.78T) · U2 STEER Qwen 11/16 · Llama 9/16 · 0.0 RESTORE", 7.2);
      return;
    }

    if (scene === "honest_limits") {
      const bars = [
        { lbl: "12/12 1-Stream", pct: 0.97, col: "#34d399", tag: "0.840000–1.000000" },
        { lbl: "MT-111 6/6", pct: 0.80, col: "#38bdf8", tag: "64/80" },
        { lbl: "HC4 4-Stream", pct: 0.54, col: "#fb7185", tag: "0.542222 NOT LIC." },
        { lbl: "32B 3-Lyr U2", pct: 0.08, col: "#fb7185", tag: "1/16 NOT LIC." },
        { lbl: "0-Shot Q_256", pct: 0.05, col: "#fb7185", tag: "0/3 NOT LIC." }
      ];
      const left = w * 0.28, maxW = w * 0.50;
      bars.forEach((b, i) => {
        const y = h * (0.19 + i * 0.145);
        const wave = 0.93 + 0.07 * Math.sin(t * 2 + i);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "700 9.2px Inter, sans-serif";
        ctx.textAlign = "right";
        ctx.fillText(b.lbl, left - 8, y + 5);
        roundRect(ctx, left, y - 4, maxW, 12, 6);
        ctx.fillStyle = "rgba(148, 163, 184, 0.14)";
        ctx.fill();
        roundRect(ctx, left, y - 4, Math.max(10, maxW * b.pct * wave), 12, 6);
        ctx.fillStyle = b.col;
        ctx.fill();
        ctx.fillStyle = "#f8fafc";
        ctx.font = "700 9px ui-monospace, monospace";
        ctx.textAlign = "left";
        ctx.fillText(b.tag, left + maxW + 7, y + 5);
      });
      return;
    }
  }

  const canvasEntries = [];
  let rafId = 0;
  function tick(ts) {
    const sec = ts * 0.001;
    for (let i = 0; i < canvasEntries.length; i++) {
      const e = canvasEntries[i];
      if (!e.visible) continue;
      const rect = e.canvas.getBoundingClientRect();
      if (rect.width < 10 || rect.height < 10) continue;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const pw = Math.round(rect.width * dpr);
      const ph = Math.round(rect.height * dpr);
      if (e.canvas.width !== pw || e.canvas.height !== ph) {
        e.canvas.width = pw;
        e.canvas.height = ph;
      }
      e.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawScene(e.ctx, e.scene, rect.width, rect.height, sec);
    }
    rafId = requestAnimationFrame(tick);
  }

  const visObserver = ("IntersectionObserver" in window)
    ? new IntersectionObserver((entries) => {
        entries.forEach((en) => {
          const item = canvasEntries.find((c) => c.canvas === en.target);
          if (item) item.visible = en.isIntersecting;
        });
      }, { rootMargin: "120px" })
    : null;

  function registerCanvas(canvas, scene) {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const entry = { canvas, ctx, scene, visible: true };
    canvasEntries.push(entry);
    if (visObserver) visObserver.observe(canvas);
    if (!rafId) rafId = requestAnimationFrame(tick);
  }

  /* Single persistent <audio> element -> synchronous play() inside user click gesture = INSTANT on Desktop & iPhone/Android! */
  const player = new Audio();
  player.preload = "auto";
  const prefetched = new Set();
  let curStoryId = "";
  let tourQueue = [];
  let tourIndex = -1;
  let masterUi = null;
  let mountedStories = STORIES.slice();

  function storyAudioUrl(id) {
    return "/static/story_audio/" + encodeURIComponent(id) + ".mp3?v=" + AUDIO_VER;
  }

  function prefetchStory(id) {
    if (!id || prefetched.has(id)) return;
    prefetched.add(id);
    try {
      const a = new Audio();
      a.preload = "auto";
      a.src = storyAudioUrl(id);
    } catch (_) {}
  }

  function fmtTime(sec) {
    if (!isFinite(sec) || sec < 0) return "0:00";
    const s = Math.floor(sec);
    return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
  }

  function updateAllButtons() {
    const hasSrc = Boolean(curStoryId);
    const playing = Boolean(hasSrc && !player.paused && !player.ended);
    document.querySelectorAll("[data-hvs-play]").forEach((btn) => {
      const id = btn.getAttribute("data-hvs-play");
      const active = id === curStoryId && hasSrc;
      btn.classList.toggle("playing", Boolean(active && playing));
      btn.textContent = active ? (playing ? "⏸ Pause (Isabella)" : "▶ Resume (Isabella)") : "▶ Listen (Isabella)";
    });
    document.querySelectorAll("[data-hvs-card-stop]").forEach((sbtn) => {
      const id = sbtn.getAttribute("data-hvs-card-stop");
      sbtn.hidden = id !== curStoryId || !hasSrc;
    });
    document.querySelectorAll(".hvs-card[data-story-id]").forEach((card) => {
      const isAct = card.getAttribute("data-story-id") === curStoryId;
      card.classList.toggle("is-active", isAct);
      const tap = card.querySelector(".hvs-stage-tap");
      if (tap) {
        tap.textContent = (isAct && playing) ? "🔊 Isabella Speaking" : "▶ Tap to Hear";
      }
    });
    if (masterUi) {
      masterUi.playTourBtn.classList.toggle("playing", playing);
      masterUi.playTourBtn.textContent = playing ? "⏸ Pause Tour" : (hasSrc ? "▶ Resume Tour" : "▶ Watch & Listen (Isabella)");
      masterUi.stopBtn.disabled = !hasSrc;
      masterUi.eq.classList.toggle("hvs-playing-eq", playing);
    }
  }

  function stopPlayback() {
    try { player.pause(); player.currentTime = 0; } catch (_) {}
    curStoryId = "";
    tourQueue = [];
    tourIndex = -1;
    if (masterUi) {
      masterUi.nowTitle.textContent = "Instant Isabella Audio Ready · Tap any moving picture or press Watch & Listen";
      masterUi.nowTime.textContent = "0:00";
      masterUi.progFill.style.width = "0%";
    }
    updateAllButtons();
  }

  player.addEventListener("timeupdate", () => {
    if (!masterUi || !curStoryId) return;
    const dur = player.duration;
    if (isFinite(dur) && dur > 0) {
      masterUi.progFill.style.width = Math.min(100, (player.currentTime / dur) * 100).toFixed(1) + "%";
      masterUi.nowTime.textContent = fmtTime(player.currentTime) + " / " + fmtTime(dur);
    }
  });
  player.addEventListener("playing", updateAllButtons);
  player.addEventListener("pause", updateAllButtons);
  player.addEventListener("ended", () => {
    if (tourQueue.length && tourIndex + 1 < tourQueue.length) {
      tourIndex += 1;
      playStory(tourQueue[tourIndex], { keepTour: true, forceRestart: true, scrollIntoView: true });
    } else {
      stopPlayback();
    }
  });
  player.addEventListener("error", () => {
    if (masterUi) masterUi.nowTitle.textContent = "Tap Listen again to play Isabella.";
    curStoryId = "";
    updateAllButtons();
  });

  function playStory(story, opts) {
    const o = opts || {};
    if (curStoryId === story.id && !o.forceRestart) {
      if (player.paused) {
        player.play().catch(() => {});
      } else {
        player.pause();
      }
      updateAllButtons();
      return;
    }

    curStoryId = story.id;
    if (!o.keepTour) {
      tourQueue = [];
      tourIndex = -1;
    }
    if (masterUi) {
      masterUi.nowTitle.textContent = "Isabella: " + story.title;
      masterUi.progFill.style.width = "0%";
    }
    if (o.scrollIntoView) {
      const card = document.querySelector('.hvs-card[data-story-id="' + story.id + '"]');
      if (card) card.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    const url = storyAudioUrl(story.id);
    if (player.src.indexOf(url) === -1) {
      player.src = url;
    } else {
      try { player.currentTime = 0; } catch (_) {}
    }
    // Synchronous play() inside click handler — ZERO await before play()!
    const p = player.play();
    if (p && typeof p.catch === "function") {
      p.catch(() => { updateAllButtons(); });
    }
    updateAllButtons();

    // Prefetch the next story in the list for zero-gap transitions
    const idx = mountedStories.findIndex((s) => s.id === story.id);
    if (idx >= 0 && idx + 1 < mountedStories.length) {
      prefetchStory(mountedStories[idx + 1].id);
    }
  }

  function startTour(list) {
    const activeList = (list && list.length) ? list : mountedStories;
    if (curStoryId) {
      if (player.paused) player.play().catch(() => {});
      else player.pause();
      updateAllButtons();
      return;
    }
    tourQueue = activeList.slice();
    tourIndex = 0;
    if (tourQueue.length) playStory(tourQueue[0], { keepTour: true, forceRestart: true, scrollIntoView: true });
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }

  function buildMasterBar(storiesList) {
    const bar = el("div", "hvs-master-bar");
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "HELM OS Instant Visual and Audio Story Player");

    const left = el("div", "hvs-master-left");
    const playTourBtn = el("button", "hvs-btn primary", "▶ Watch & Listen (Isabella)");
    playTourBtn.type = "button";
    playTourBtn.id = "hvsPlayTourBtn";
    playTourBtn.addEventListener("click", () => startTour(storiesList));

    const prevBtn = el("button", "hvs-btn sm", "⏮ Prev");
    prevBtn.type = "button";
    prevBtn.addEventListener("click", () => {
      const idx = storiesList.findIndex((s) => s.id === curStoryId);
      const prev = storiesList[(idx <= 0 ? storiesList.length - 1 : idx - 1)];
      tourQueue = storiesList.slice();
      tourIndex = storiesList.indexOf(prev);
      playStory(prev, { keepTour: true, forceRestart: true, scrollIntoView: true });
    });

    const nextBtn = el("button", "hvs-btn sm", "Next ⏭");
    nextBtn.type = "button";
    nextBtn.addEventListener("click", () => {
      const idx = storiesList.findIndex((s) => s.id === curStoryId);
      const next = storiesList[(idx + 1 + storiesList.length) % storiesList.length];
      tourQueue = storiesList.slice();
      tourIndex = storiesList.indexOf(next);
      playStory(next, { keepTour: true, forceRestart: true, scrollIntoView: true });
    });

    const stopBtn = el("button", "hvs-btn sm", "■ Stop");
    stopBtn.type = "button";
    stopBtn.id = "hvsStopBtn";
    stopBtn.disabled = true;
    stopBtn.addEventListener("click", stopPlayback);

    left.append(playTourBtn, prevBtn, nextBtn, stopBtn);

    const right = el("div", "hvs-master-right");
    const eq = el("span", "hvs-eq");
    eq.setAttribute("aria-hidden", "true");
    eq.append(el("span"), el("span"), el("span"));
    const nowWrap = el("div", "hvs-now-playing");
    const nowMeta = el("div", "hvs-now-meta");
    const nowTitle = el("div", "hvs-now-title", "Instant Isabella Audio Ready · Tap any moving picture or press Watch & Listen");
    const nowTime = el("span", "hvs-now-time", "0:00");
    nowMeta.append(nowTitle, nowTime);
    const track = el("div", "hvs-progress-track");
    track.setAttribute("title", "Click anywhere to seek");
    const fill = el("div", "hvs-progress-fill");
    track.append(fill);
    track.addEventListener("click", (ev) => {
      if (!curStoryId || !isFinite(player.duration) || player.duration <= 0) return;
      const rect = track.getBoundingClientRect();
      const frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width));
      player.currentTime = frac * player.duration;
    });
    nowWrap.append(nowMeta, track);
    right.append(eq, nowWrap);

    bar.append(left, right);
    masterUi = { playTourBtn, stopBtn, nowTitle, nowTime, progFill: fill, eq };
    return bar;
  }

  function openDeepTarget(targetId) {
    if (!targetId) return;
    const sec = document.getElementById(targetId);
    if (!sec) return;
    const drawer = sec.closest("details.deep-spec-drawer");
    if (drawer) drawer.open = true;
    sec.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function mountVisualTheater(containerId, storyIds, opts) {
    const host = document.getElementById(containerId);
    if (!host) return;
    const options = opts || {};
    const list = storyIds
      ? storyIds.map((id) => STORIES.find((s) => s.id === id)).filter(Boolean)
      : STORIES.slice();
    mountedStories = list.slice();

    while (host.firstChild) host.removeChild(host.firstChild);
    if (options.showMasterBar !== false) {
      host.appendChild(buildMasterBar(list));
    }

    const filterRow = el("div", "hvs-filter-row");
    const nFrontier = list.filter((s) => s.group === "frontier").length;
    const nOs = list.filter((s) => s.group === "os").length;
    const filters = [
      { key: "all", label: "All (" + list.length + ")" },
      { key: "frontier", label: "Frontier Science (" + nFrontier + ")" },
      { key: "os", label: "OS & Proofs (" + nOs + ")" },
      { key: "limits", label: "Honest Limits" }
    ];
    const cardEls = [];
    filters.forEach((f, idx) => {
      const fb = el("button", "hvs-btn sm" + (idx === 0 ? " filter-on" : ""), f.label);
      fb.type = "button";
      fb.setAttribute("data-hvs-filter", f.key);
      fb.addEventListener("click", () => {
        filterRow.querySelectorAll("button").forEach((b) => b.classList.remove("filter-on"));
        fb.classList.add("filter-on");
        cardEls.forEach((item) => {
          const show = f.key === "all" || item.group === f.key;
          item.el.classList.toggle("hvs-hidden", !show);
        });
      });
      filterRow.appendChild(fb);
    });
    host.appendChild(filterRow);

    const pageTag = (options.fromPage === "home" || options.fromPage === "spec")
      ? options.fromPage
      : (window.location.pathname.indexOf("/spec") === 0 ? "spec" : "home");

    function buildDemoHref(st) {
      const base = st.demoPath || "/glass-box";
      const sep = base.indexOf("?") === -1 ? "?" : "&";
      return base + sep + "from=" + encodeURIComponent(pageTag) + "&story=" + encodeURIComponent(st.id);
    }

    const grid = el("div", "hvs-grid");
    list.forEach((st) => {
      const card = el("article", "hvs-card");
      card.id = "story-" + st.id;
      card.setAttribute("data-story-id", st.id);
      cardEls.push({ el: card, group: st.group || "frontier" });

      const stageWrap = el("div", "hvs-stage-wrap");
      stageWrap.setAttribute("role", "button");
      stageWrap.setAttribute("tabindex", "0");
      stageWrap.setAttribute("aria-label", "Play instant Isabella voice explanation for " + st.title);
      stageWrap.addEventListener("click", () => playStory(st, { scrollIntoView: false }));
      stageWrap.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          playStory(st, { scrollIntoView: false });
        }
      });

      const canvas = el("canvas", "hvs-canvas");
      canvas.setAttribute("aria-label", st.title + " live visual animation");
      stageWrap.appendChild(canvas);

      const badge = el("span", "hvs-stage-badge " + (st.badgeKind || ""), st.badge);
      const tapHint = el("span", "hvs-stage-tap", "▶ Tap to Hear");
      const stat = el("span", "hvs-stage-stat", st.stat);
      stageWrap.append(badge, tapHint, stat);

      const body = el("div", "hvs-body");
      body.appendChild(el("h3", "hvs-card-title", st.title));
      body.appendChild(el("p", "hvs-one-liner", st.oneLiner));

      const details = el("div", "hvs-details");
      details.hidden = true;
      function addUseRow(lbl, val) {
        if (!val) return;
        const p = el("p", "hvs-use-row");
        const b = el("strong", "hvs-use-lbl", lbl + " ");
        p.append(b, document.createTextNode(val));
        details.appendChild(p);
      }
      addUseRow("Everyday Life:", st.useIndividual);
      addUseRow("Enterprise & Investors:", st.useEnterprise);
      addUseRow("For Researchers:", st.useResearcher);
      addUseRow("Audited Proof:", st.deepDetail);
      if (st.deepTarget && document.getElementById(st.deepTarget)) {
        const jLink = el("a", "hvs-jump-link", "Open Full Audited Section ↓");
        jLink.href = "#" + st.deepTarget;
        jLink.addEventListener("click", (ev) => {
          ev.preventDefault();
          openDeepTarget(st.deepTarget);
        });
        details.appendChild(jLink);
      } else if (options.specBaseUrl) {
        const jLink = el("a", "hvs-jump-link", "Open Full Technical Proof on /spec →");
        jLink.href = options.specBaseUrl + "#" + (st.deepTarget || "sec-what");
        details.appendChild(jLink);
      }

      const acts = el("div", "hvs-actions");
      const playBtn = el("button", "hvs-btn sm primary", "▶ Listen (Isabella)");
      playBtn.type = "button";
      playBtn.setAttribute("data-hvs-play", st.id);
      playBtn.addEventListener("click", () => playStory(st, { scrollIntoView: false }));

      const cardStopBtn = el("button", "hvs-btn sm", "■ Stop");
      cardStopBtn.type = "button";
      cardStopBtn.hidden = true;
      cardStopBtn.setAttribute("data-hvs-card-stop", st.id);
      cardStopBtn.addEventListener("click", stopPlayback);

      const demoBtn = el("a", "hvs-btn sm demo", st.demoLabel || "Try It Live ↗");
      demoBtn.href = buildDemoHref(st);
      demoBtn.setAttribute("data-hvs-demo", st.id);
      demoBtn.setAttribute("title", "Open the exact live interactive demo for this panel");

      const moreBtn = el("button", "hvs-btn sm", "Read More ▾");
      moreBtn.type = "button";
      moreBtn.setAttribute("aria-expanded", "false");
      moreBtn.addEventListener("click", () => {
        details.hidden = !details.hidden;
        moreBtn.setAttribute("aria-expanded", String(!details.hidden));
        moreBtn.textContent = details.hidden ? "Read More ▾" : "Hide Details ▴";
      });

      acts.append(playBtn, cardStopBtn, demoBtn, moreBtn);
      body.append(acts, details);
      card.append(stageWrap, body);
      grid.appendChild(card);
      registerCanvas(canvas, st.scene);
    });
    host.appendChild(grid);

    // Pre-warm first 2 static MP3s so the very first click starts in < 20 ms!
    if (list.length > 0) prefetchStory(list[0].id);
    if (list.length > 1) prefetchStory(list[1].id);

    // When returning from a live demo via #story-<id>, scroll straight back and softly highlight that panel
    if (window.location.hash && window.location.hash.indexOf("#story-") === 0) {
      const retEl = document.getElementById(window.location.hash.slice(1));
      if (retEl) {
        setTimeout(() => {
          retEl.scrollIntoView({ behavior: "smooth", block: "center" });
          retEl.classList.add("is-returned");
          setTimeout(() => retEl.classList.remove("is-returned"), 3800);
        }, 120);
      }
    }
  }

  window.HELMVisualStory = {
    STORIES: STORIES,
    AUDIO_VER: AUDIO_VER,
    storyAudioUrl: storyAudioUrl,
    mountTheater: mountVisualTheater,
    registerCanvas: registerCanvas,
    startTour: function () { startTour(mountedStories); },
    playStoryById: function (id) {
      const s = STORIES.find((x) => x.id === id);
      if (s) playStory(s, { scrollIntoView: false });
    },
    stop: stopPlayback,
    openDeepTarget: openDeepTarget
  };

  document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("specVisualTheater")) {
      mountVisualTheater("specVisualTheater", null, { showMasterBar: true, fromPage: "spec" });
    }
    if (document.getElementById("homeVisualTheater")) {
      mountVisualTheater("homeVisualTheater", null, { showMasterBar: true, specBaseUrl: "/spec", fromPage: "home" });
    }
  });
})();
