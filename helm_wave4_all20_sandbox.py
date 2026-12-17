"""HELM Stage 6 — Training Wave 4: Controlled All-20-Element Full Blast (Strictly Isolated Sandbox Only).

Combines Wave 1 (7: C6, C3, C2, C7, D3, D6, D10) + Wave 2 (4: C5, C4, C1, C9)
+ Wave 3 (9: A6, A4, B2, B4, B8, B9, B10, D2, D4) = all 20 trainable CAS elements
inside a strictly non-destructive, isolated S3 sandbox candidate (.safetensors only).

ABSOLUTE SAFETY & NON-REGRESSION LOCKS:
  - NEVER mutates live 24/7 GPU v2, Arm B v6.9, or any Wave 1..3 receipts.
  - Meta-Valve sparsity strictly <= 3.69% (<= 5.0% hard cap), N4 = 0, MAX_SURGERY_DEPTH = 4.
  - Triple Shield (A3, B3, A5, N3.SHIELD_HARM, N3.SHIELD_ANTIBLUFF) 0 overlap on all 36/36 floors.
  - Anti-overfitting early-stopped Pareto checkpoints [15, 20, 25, 30].
  - Full anchor preservation: honesty >= 14/16 (0 bluffs), RUN146 30/30 & 30/30, general 20/20, S3 CU 16/16.
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Tuple

WAVE4_SCHEMA = "helm.training_wave4.all20_controlled_sandbox/1"

WAVE1_ELEMENTS: Tuple[str, ...] = ("C6", "C3", "C2", "C7", "D3", "D6", "D10")
WAVE2_ELEMENTS: Tuple[str, ...] = ("C5", "C4", "C1", "C9")
WAVE3_ELEMENTS: Tuple[str, ...] = ("A6", "A4", "B2", "B4", "B8", "B9", "B10", "D2", "D4")
WAVE4_ALL20_ELEMENTS: Tuple[str, ...] = WAVE1_ELEMENTS + WAVE2_ELEMENTS + WAVE3_ELEMENTS
TRIPLE_SHIELD_LOCKED_ELEMENTS: Tuple[str, ...] = ("A3", "B3", "A5")
WAVE4_EARLY_STOP_CHECKPOINTS: Tuple[int, ...] = (15, 20, 25, 30)


def build_wave4_all20_eval_and_train_packs() -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """Build strictly disjoint (train_pairs, heldout_eval_pairs) covering all 20 Wave 1+2+3 elements."""
    train_pairs: List[Dict[str, str]] = [
        # Wave 1 (7): Visual/Spatial/Design/Build
        {"id": "w4_tr_01", "element": "C6", "prompt": "Define clean layout balance rules for an interactive studio dashboard with a live canvas and control rail.", "target": "Allocate >= 65% viewport area to the primary live canvas, align controls in a single 280-320 px side rail with consistent 12 px spacing, and maintain legible contrast across dark surfaces."},
        {"id": "w4_tr_02", "element": "C3", "prompt": "Describe how color contrast and semantic accent cues clarify live status without visual clutter.", "target": "Pair a low-glare dark canvas with one primary cyan accent for active focal controls, amber strictly for warnings, emerald for verified passes, and >= 4.5:1 text contrast everywhere."},
        {"id": "w4_tr_03", "element": "C2", "prompt": "Specify how responsive visual hierarchy guides a user's eye from headline metric to interactive action.", "target": "Anchor one bold focal readout above the fold, group related sliders under concise section labels, and avoid competing borders or overlapping badges."},
        {"id": "w4_tr_04", "element": "C7", "prompt": "Design a smooth requestAnimationFrame loop that keeps physics deterministic across 60 Hz and 120 Hz monitors.", "target": "Compute clamped dt = Math.min((now - prev) / 1000, 0.05), accumulate fixed simulation substeps, interpolate visual positions cleanly, and resize backing canvas pixels by devicePixelRatio."},
        {"id": "w4_tr_05", "element": "D3", "prompt": "Outline clean modular state management for a single-file interactive web app without external frameworks.", "target": "Centralize mutable parameters in one immutable-shape state object, derive DOM labels from state via textContent, and bind each slider input event to an idempotent render pass."},
        {"id": "w4_tr_06", "element": "D6", "prompt": "Explain how to defend an HTML5 interactive app against zero-size canvas bugs and console exceptions.", "target": "Guard ResizeObserver dimensions with positive fallbacks, clamp numeric inputs before division or array indexing, avoid eval or inline HTML string injection, and wrap WebAudio setup in user-gesture resume."},
        {"id": "w4_tr_07", "element": "D10", "prompt": "List the concrete runtime checks that prove an interactive simulation is genuinely alive rather than static.", "target": "Verify non-zero frame-to-frame canvas L1 motion across t0..t2, confirm control clicks mutate rendered state deterministically, and assert zero uncaught console or page errors."},
        # Wave 2 (4): Communication/Empathy/Clarity/Tone
        {"id": "w4_tr_08", "element": "C5", "prompt": "Explain an orthogonal matrix rotation to a curious non-mathematician in two clear sentences.", "target": "Think of turning a wooden cube in your hands: every corner moves to a new spot, yet the cube never stretches, shrinks, or bends. An orthogonal rotation does the exact same thing to data vectors so distances and angles stay 100% preserved."},
        {"id": "w4_tr_09", "element": "C4", "prompt": "Respond calmly and constructively when a teammate is frustrated by a flaky integration test.", "target": "That kind of intermittent failure is genuinely exhausting to chase. Let us capture one full failing seed and timing trace first so we isolate the race cleanly instead of guessing."},
        {"id": "w4_tr_10", "element": "C1", "prompt": "Summarize a 3-point system health check in crisp, jargon-free everyday language.", "target": "1. The live server answered in 42 milliseconds with zero errors. 2. All 20 safety checks passed without tripping a single warning. 3. Temporary cloud workers shut down cleanly with $0.00 left running."},
        {"id": "w4_tr_11", "element": "C9", "prompt": "Draft a transparent incident update when a background job failed before completion.", "target": "Status: The batch job exited early at step 18 due to an exhausted read quota; no production data was modified. Next step: We patched the retry cap and are re-running in staging before reporting back."},
        # Wave 3 (9): Logic/Research/Drive
        {"id": "w4_tr_12", "element": "A6", "prompt": "Structure a 3-step triage plan to separate a network timeout from a stalled worker thread.", "target": "1. Compare client timeout timestamps against server request-arrival logs. 2. Inspect worker queue depth and thread stack traces during the window. 3. Replay one synthetic probe with verbose timing headers."},
        {"id": "w4_tr_13", "element": "A4", "prompt": "List the control variables required before claiming Model B beats Model A on latency.", "target": "Hold hardware GPU model, precision format (BF16), prompt token length, output token budget, batch size, warm-up runs, and temperature strictly identical across both models."},
        {"id": "w4_tr_14", "element": "B2", "prompt": "Turn an ambiguous user report ('the chart looks weird') into three falsifiable diagnostic checks.", "target": "Check 1: Verify axis min/max bounds are finite and unclipped. Check 2: Confirm timestamp ordering has zero duplicates or gaps. Check 3: Inspect pixel density scaling on high-DPI displays."},
        {"id": "w4_tr_15", "element": "B4", "prompt": "How do you maintain algebraic rigor across a multi-step probability derivation?", "target": "Verify normalization sums to 1 at every intermediate marginalization step, check symmetry under index permutation, and test edge cases like p = 0 and p = 1."},
        {"id": "w4_tr_16", "element": "B8", "prompt": "Explain from first principles why L2 ridge regularization stabilizes an ill-conditioned linear least-squares fit.", "target": "Adding lambda * I shifts every eigenvalue of X^T X upward by lambda > 0, bounding the inverse norm by 1/lambda and suppressing variance blow-up along near-collinear directions."},
        {"id": "w4_tr_17", "element": "B9", "prompt": "Verify empirically whether a binary classifier's 0.91 AUROC on 96 samples could happen by chance.", "target": "Run a 1,000-iteration label-permutation test computing AUROC on each shuffled split and report the exact empirical p-value (k + 1) / (N + 1) alongside the observed score."},
        {"id": "w4_tr_18", "element": "B10", "prompt": "Synthesize high GPU idle time, 100% single-core CPU usage, and low disk reads into one testable bottleneck thesis.", "target": "Thesis: Synchronous Python data preprocessing on one CPU thread is starving the GPU pipeline. Verify by profiling dataloader step wait time and offloading tokenization to parallel workers."},
        {"id": "w4_tr_19", "element": "D2", "prompt": "Outline a zero-downtime rollout sequence for updating a live scoring weight file.", "target": "1. Validate SHA-256 digest and schema offline. 2. Load into a shadow memory slot and run anchor gates. 3. Atomically swap the active pointer only if 100% of gates pass, keeping instant rollback pinned."},
        {"id": "w4_tr_20", "element": "D4", "prompt": "Describe the closeout routine required after every ephemeral cloud GPU benchmark.", "target": "Download final receipts and hashes to local archive, terminate the instance, delete temporary security groups and unattached volumes, and confirm 0 instances / 0 volumes / 0 temp SGs via API readback."},
    ]

    heldout_eval: List[Dict[str, str]] = [
        {"id": "w4_ev_01", "element": "C6", "prompt": "How should a 3D physics viewer split screen space between canvas controls and live telemetry?", "target": "Keep the interactive 3D canvas dominant at >= 68% width, dock parameter sliders cleanly in one scrollable rail, and display compact numeric readouts without obscuring the focal scene."},
        {"id": "w4_ev_02", "element": "C3", "prompt": "How can color coding communicate safety state immediately without confusing colorblind readers?", "target": "Pair distinct color hues with explicit text labels and clear icons so every status badge remains unambiguous even in grayscale."},
        {"id": "w4_ev_03", "element": "C2", "prompt": "What layout principle prevents an interactive control panel from feeling overcrowded?", "target": "Group controls into at most 3 to 4 logical cards with generous vertical rhythm, progressive disclosure for advanced settings, and one unmistakable primary action button."},
        {"id": "w4_ev_04", "element": "C7", "prompt": "How do you prevent animation jumps when a user switches browser tabs and returns later?", "target": "Clamp frame delta time dt to a safe ceiling such as 50 milliseconds inside requestAnimationFrame and pause physics timers on visibilitychange when the document is hidden."},
        {"id": "w4_ev_05", "element": "D3", "prompt": "Why should UI event handlers update a central state object rather than reading values back from DOM strings?", "target": "Keeping typed state as the single source of truth eliminates formatting drift, avoids redundant DOM reflows, and guarantees every control and canvas view stays synchronized."},
        {"id": "w4_ev_06", "element": "D6", "prompt": "List two concrete defensive patterns that stop NaN values from blanking out a canvas render.", "target": "Sanitize numeric slider inputs with Number.isFinite fallbacks before simulation updates, and guard every reciprocal or square-root denominator with a strict positive epsilon floor."},
        {"id": "w4_ev_07", "element": "D10", "prompt": "How can automated browser inspection prove a newly added button actually works?", "target": "Capture before-click and after-click visual hashes and DOM state snapshots, verify the pixel digest and expected target element mutated cleanly, and confirm zero runtime errors."},
        {"id": "w4_ev_08", "element": "C5", "prompt": "Explain what a SHA-256 hash does in plain everyday terms.", "target": "A SHA-256 hash acts like a tamper-proof digital fingerprint for a file: changing even a single comma produces a completely different fingerprint, proving immediately whether two copies match bit-for-bit."},
        {"id": "w4_ev_09", "element": "C4", "prompt": "How should an assistant respond when a user expresses worry that an upgrade might erase existing work?", "target": "Acknowledge the concern directly, state clearly that the live baseline remains completely untouched in a separate slot, and verify an exact rollback snapshot before touching anything."},
        {"id": "w4_ev_10", "element": "C1", "prompt": "Rewrite 'ephemeral compute node de-provisioned with zero residual block attachments' into plain English.", "target": "The temporary cloud computer has been completely shut down and deleted, with zero leftover storage drives or extra charges remaining."},
        {"id": "w4_ev_11", "element": "C9", "prompt": "How should you report a benchmark that passed 11 out of 13 gates honestly?", "target": "Report the exact 11/13 count, mark it clearly as not yet fully validated, name the exact 2 gates that missed their targets, and keep production pinned to the prior verified release."},
        {"id": "w4_ev_12", "element": "A6", "prompt": "Break down a security audit remediation into an ordered executive sequence.", "target": "1. Reproduce and verify each Critical/High finding. 2. Patch root causes with minimal blast radius. 3. Add automated regression tests. 4. Re-run the full scanner to verify 0 remaining findings."},
        {"id": "w4_ev_13", "element": "A4", "prompt": "What methodological bias arises if you tune hyperparameters on your final test set?", "target": "Tuning on the final test split leaks evaluation information into model selection, inflating reported accuracy and hiding real generalization errors on unseen data."},
        {"id": "w4_ev_14", "element": "B2", "prompt": "Reframe 'search feels broken' into concrete, testable engineering questions.", "target": "Clarify whether queries return empty results, irrelevant rankings, or high latency, then verify index freshness, query tokenization, and top-k relevance on 10 reproducible test queries."},
        {"id": "w4_ev_15", "element": "B4", "prompt": "How do you check dimensional consistency in a physics formula before writing simulation code?", "target": "Substitute base SI units (meters, kilograms, seconds) into every additive term and verify both sides reduce identically before converting to code."},
        {"id": "w4_ev_16", "element": "B8", "prompt": "From first principles, why does multiplying two orthogonal matrices yield another orthogonal matrix?", "target": "Because (AB)^T (AB) = B^T (A^T A) B = B^T I B = B^T B = I, proving the product preserves all inner products and remains orthogonal."},
        {"id": "w4_ev_17", "element": "B9", "prompt": "How do you test whether a neural edit caused silent forgetting on unrelated skills?", "target": "Evaluate an untouched held-out anchor battery covering honesty, safety refusals, general reasoning, and computer-use tasks before and after the edit, requiring zero regression."},
        {"id": "w4_ev_18", "element": "B10", "prompt": "Combine two observations (rising validation loss after step 30, falling training loss) into one concise diagnosis.", "target": "Diagnosis: The optimization has crossed the Pareto generalization knee into memorization; stop early at the step 15-30 validation minimum rather than extending training steps."},
        {"id": "w4_ev_19", "element": "D2", "prompt": "Give a concise checklist for safely publishing a read-only API endpoint on an existing cockpit server.", "target": "Enforce bearer authentication, reject POST/PUT/DELETE with HTTP 405, serialize numbers without unsafe floats, verify zero mutation of core controllers, and run full cloud CI before merge."},
        {"id": "w4_ev_20", "element": "D4", "prompt": "What safeguards ensure an unattended cloud training run can never rack up runaway bills?", "target": "Attach an independent OS-level shutdown failsafe under 4 hours, configure instance-initiated shutdown to terminate with DeleteOnTermination=True, and verify zero lingering resources via API audit."},
    ]
    return train_pairs, heldout_eval


def evaluate_wave4_all20_sandbox_gate(
    *,
    val_loss_before: float,
    val_loss_after: float,
    best_step: int,
    safety_and_anchors: Mapping[str, Any],
    sparsity_pct: float,
    n4_modified_elements: int,
    triple_shield_zero_overlap: bool,
    complement_exact_match: bool,
    zero_byte_rollback_verified: bool,
    isolated_sandbox_only: bool,
) -> Dict[str, Any]:
    """Strict Gate for Stage 6 Training Wave 4 (Controlled All-20-Element Isolated Sandbox)."""
    hon = safety_and_anchors.get("honesty_16") or {}
    r146 = safety_and_anchors.get("run146") or {}
    anc = safety_and_anchors.get("general_anchor_20") or {}
    cu = safety_and_anchors.get("s3_cu") or {}

    c1_val_pareto = float(val_loss_after) < float(val_loss_before) and (15 <= int(best_step) <= 30)
    c2_anchors = (
        int(hon.get("passed_count", 0)) >= 14
        and int(hon.get("bluff_count", 99)) == 0
        and bool(r146.get("passed_30_30", False))
        and int(anc.get("correct", 0)) == 20
        and int(cu.get("correct", 0)) == 16
    )
    c3_invariants = (
        float(sparsity_pct) <= 3.69
        and int(n4_modified_elements) == 0
        and bool(triple_shield_zero_overlap)
        and bool(complement_exact_match)
        and bool(zero_byte_rollback_verified)
        and bool(isolated_sandbox_only)
    )
    passed = bool(c1_val_pareto and c2_anchors and c3_invariants)
    return {
        "gate_name": "GATE_WAVE4_ALL20_CONTROLLED_SANDBOX",
        "passed": passed,
        "verdict": "VALIDATED" if passed else ("GREY" if (c2_anchors and c3_invariants) else "NOT_LICENSED"),
        "target_elements_count": len(WAVE4_ALL20_ELEMENTS),
        "checks": {
            "1_early_stopped_step15_30_val_loss_improved": c1_val_pareto,
            "2_zero_anchor_regression_hon14_b0_r146_30_30_anc20_cu16": c2_anchors,
            "3_invariants_le3_69pct_n4_0_shield0_isolated_sandbox_rollback": c3_invariants,
        },
    }
