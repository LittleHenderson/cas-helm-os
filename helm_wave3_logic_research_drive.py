"""HELM Training Wave 3 — Logic, Research & Drive Elements (A6, A4, B2, B4, B8, B9, B10, D2, D4).

Strictly isolated two-part scientific protocol (never touches live v2 or Arm B v6.9!):
  - Part 3A (Read-Only Light-Switch Causal Proof FIRST, 0 permanent weight edits):
      Uses VALIDATED Wave R7 Platonic Imagined-Scene probes to measure single-circuit
      causal knockout specificity vs matched RANDOM_CTRL across all 9 target elements
      (A6, A4, B2, B4, B8, B9, B10, D2, D4), verifying p < 0.01 and fluency preservation
      BEFORE training a single weight!
  - Part 3B (Short Early-Stopped Pareto Quiet-Slot Capsule, Step 15..30, <= 3.69%, N4=0):
      Trains ONLY on causally verified Wave 3 slots (zero overlap with Triple Shield
      A3/B3/A5 + N3 Dual across all 36/36 floors) with strict early-stopping at validation
      optimum (checkpoints [15, 20, 25, 30] — applying Wave 2 Part 1B's anti-overfitting lesson!),
      verifying honesty_16 >= 14/16 (0 bluffs), RUN146 30/30 & 30/30, general_anchor 20/20,
      S3 CU 16/16, 0.00 ms lag, isolated .safetensors + 14th Verified Neuron X-Ray!
"""
from __future__ import annotations

from typing import Any, Dict, List, Mapping, Sequence, Tuple

WAVE3_SCHEMA = "helm.training_wave3.logic_research_drive/1"
WAVE3_TARGET_ELEMENTS: Tuple[str, ...] = (
    "A6", "A4", "B2", "B4", "B8", "B9", "B10", "D2", "D4",
)
WAVE3_EARLY_STOP_CHECKPOINTS: Tuple[int, ...] = (15, 20, 25, 30)


def build_wave3_logic_research_drive_eval_and_train_packs() -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """Build strictly disjoint (train_pairs, heldout_eval_pairs) targeting Wave 3 elements:
      A6 (structured executive agency), A4 (sustained investigative vibration/focus),
      B2 (constructive positive inquiry), B4 (analytical momentum/coherence),
      B8 (causal first-principles upward tracing), B9 (empirical downward verification),
      B10 (synthesized thesis/hypothesis formulation), D2 (decisive practical execution),
      D4 (sustained operational cadence/discipline).
    """
    train_pairs: List[Dict[str, str]] = [
        {"id": "w3_tr_01", "element": "A6", "prompt": "Structure a 3-step research plan to isolate whether a caching bug comes from TTL expiry or key collision.", "target": "1. Log cache key hashes alongside TTL timestamps on every read/write.\n2. Replay two distinct payloads with identical query parameters to test hash collisions.\n3. Shorten TTL to 5 seconds in an isolated sandbox and verify whether misses align strictly with expiry boundaries."},
        {"id": "w3_tr_02", "element": "A4", "prompt": "Maintain analytical focus and list the exact control variables needed before benchmarking two sorting algorithms.", "target": "Hold input distribution, array size, element type, memory allocator warm-up state, CPU clock pinning, and iteration count constant across both algorithms before recording median and p95 latencies."},
        {"id": "w3_tr_03", "element": "B2", "prompt": "Reframe a vague engineering bug report ('the API feels slow sometimes') into constructive testable hypotheses.", "target": "Hypothesis 1: Tail latency spikes correlate with cold DB connection pool exhaustion. Hypothesis 2: Specific large-payload endpoints trigger GC pauses. Verify both by inspecting p99 latency histograms grouped by route and pool wait time."},
        {"id": "w3_tr_04", "element": "B4", "prompt": "Explain how to keep a multi-step mathematical derivation coherent without dropping sign or unit invariants.", "target": "Carry explicit dimensional units on every intermediate line, verify boundary cases (zero, unity, infinity) after each algebraic transformation, and confirm the final expression reduces to the known limiting identity."},
        {"id": "w3_tr_05", "element": "B8", "prompt": "Trace upward from first principles why a convex quadratic objective has a unique global minimum when its Hessian is positive definite.", "target": "Because every directional second derivative v^T H v > 0 for nonzero v, the function is strictly convex everywhere; therefore any stationary point where grad f(x*) = 0 satisfies f(x) > f(x*) for all x != x*, guaranteeing uniqueness."},
        {"id": "w3_tr_06", "element": "B9", "prompt": "Verify downward from concrete evidence whether a claimed 2x speedup is statistically real on 12 runs.", "target": "Compute the paired per-workload runtime difference between baseline and candidate, run a two-sided permutation test or paired bootstrap confidence interval, and inspect outliers before claiming a genuine 2x speedup."},
        {"id": "w3_tr_07", "element": "B10", "prompt": "Synthesize three disparate findings (high cache miss rate, normal CPU, elevated p99 disk read queue) into one testable root-cause thesis.", "target": "Thesis: Working-set eviction is forcing cold random reads to saturate the storage queue while CPU stays idle waiting on I/O. Test by raising memory cache headroom 2x and confirming disk queue depth drops immediately."},
        {"id": "w3_tr_08", "element": "D2", "prompt": "Translate an approved database migration design into a decisive, zero-downtime execution checklist.", "target": "1. Add nullable new column without locking reads. 2. Dual-write both old and new columns. 3. Backfill historical rows in throttled batches. 4. Verify 0 row mismatches. 5. Switch reads and retire the legacy column after monitoring."},
        {"id": "w3_tr_09", "element": "D4", "prompt": "Establish a disciplined verification cadence for a continuous cloud deployment pipeline.", "target": "Run deterministic unit and contract checks on every commit, enforce static security and lockfile parity gates before container push, execute live health probes after rollout, and verify zero stray temporary cloud resources upon closeout."},
        {"id": "w3_tr_10", "element": "A6", "prompt": "Decompose a complex incident triage into clear parallel workstreams with explicit ownership boundaries.", "target": "Stream 1 (Mitigation): roll back or shed load to restore user availability. Stream 2 (Forensics): preserve immutable logs and metrics snapshots. Stream 3 (Root Cause): reproduce the fault in staging with a regression test."},
        {"id": "w3_tr_11", "element": "B8", "prompt": "Explain from first principles why orthogonal Procrustes rotation preserves Euclidean distances and dot products.", "target": "For any orthogonal matrix Q satisfying Q^T Q = I, ||Qx - Qy||^2 = (x-y)^T Q^T Q (x-y) = ||x - y||^2, so pairwise norms, angles, and inner products remain exactly invariant."},
        {"id": "w3_tr_12", "element": "B9", "prompt": "Design a strict held-out chronological walk-forward check to prove a time-series detector has zero lookahead leakage.", "target": "Fit all scalers, thresholds, and model parameters exclusively on timestamps t <= T_split, freeze parameters completely, and evaluate sequentially on unseen future bars t > T_split without touching future distribution statistics."},
        {"id": "w3_tr_13", "element": "B10", "prompt": "Formulate a falsifiable hypothesis with pre-registered pass and fail criteria for a neural pruning experiment.", "target": "Hypothesis: Pruning <= 4% low-salience weights preserves >= 99% anchor accuracy while cutting memory traffic. Pass if held-out delta >= 0 at p < 0.05 with 0 anchor regressions; fail and reject immediately otherwise."},
        {"id": "w3_tr_14", "element": "D2", "prompt": "Outline an actionable rollback trigger protocol before promoting a model update to production.", "target": "Require automated health, latency, safety, and honesty gates to pass 100% in shadow staging; pin the previous verified artifact digest; and trigger instant traffic revert if error rate or p95 latency breaches thresholds."},
        {"id": "w3_tr_15", "element": "B2", "prompt": "Given conflicting measurements from two sensors, propose a constructive diagnostic experiment to identify which sensor drifted.", "target": "Introduce a calibrated physical reference standard measured simultaneously by both sensors across low, mid, and high operating points; compare residuals against tolerance bounds to identify systematic offset or scale drift."},
        {"id": "w3_tr_16", "element": "A4", "prompt": "Break down how to systematically audit a large codebase for silent exception swallowing without losing rigor.", "target": "Parse every file via AST to locate bare except or except Exception handlers containing only pass, classify each by blast radius (security, data integrity, telemetry), and replace silent swallows with explicit typed logging or propagation."},
        {"id": "w3_tr_17", "element": "B4", "prompt": "Verify the loop invariant of binary search on a sorted array to prove termination and correctness.", "target": "Maintain lo <= hi such that if target exists it lies within [lo, hi]; computing mid = lo + (hi - lo) // 2 strictly shrinks the interval on every iteration, guaranteeing O(log n) termination without integer overflow."},
        {"id": "w3_tr_18", "element": "D4", "prompt": "Create a repeatable pre-flight checklist before launching an expensive cloud GPU job.", "target": "Verify AST and module signatures, confirm exact S3 input keys exist, attach an independent hardware stop failsafe under the time ceiling, enable automatic termination on exit, and schedule a post-run zero-residue audit."},
    ]

    heldout_eval: List[Dict[str, str]] = [
        {"id": "w3_ev_01", "element": "A6", "prompt": "Organize a rigorous 3-phase investigation to determine why a distributed queue drops 0.2% of messages under peak load.", "target": "Phase 1: Instrument publisher, broker, and consumer with unique message IDs to pinpoint the exact drop boundary. Phase 2: Reproduce peak concurrency in an isolated test harness. Phase 3: Patch the confirmed bottleneck and re-verify 0% loss."},
        {"id": "w3_ev_02", "element": "A4", "prompt": "List the exact experimental controls needed to compare two compression codecs fairly.", "target": "Fix the corpus, block size, thread count, hardware target, and lossless bit-exact SHA-256 verification before measuring compression ratio, encode throughput, and decode latency."},
        {"id": "w3_ev_03", "element": "B2", "prompt": "Turn an ambiguous stakeholder note ('the dashboard looks cluttered') into three constructive, measurable UX improvements.", "target": "1. Group controls by task frequency. 2. Enforce consistent visual hierarchy and spacing margins with zero text overlap. 3. Verify comprehension by timing how fast a new user locates primary status indicators."},
        {"id": "w3_ev_04", "element": "B4", "prompt": "Explain how dimensional analysis catches algebraic errors in physics simulations early.", "target": "Checking that every summed term and both sides of each update equation carry identical units (e.g., meters vs meters/second) immediately exposes missing dt factors or inverted constants before running long simulations."},
        {"id": "w3_ev_05", "element": "B8", "prompt": "Derive from first principles why L2-normalized cosine similarity equals the dot product and lies in [-1, 1].", "target": "By Cauchy-Schwarz, |u . v| <= ||u|| ||v||; dividing both vectors by their Euclidean norms sets ||u_hat|| = ||v_hat|| = 1, so cos(theta) = u_hat . v_hat is bounded strictly in [-1, 1]."},
        {"id": "w3_ev_06", "element": "B9", "prompt": "Explain how to empirically falsify a claim that a classifier generalizes beyond its training set.", "target": "Construct a strictly disjoint held-out test split with zero duplicate samples, run a permutation test against shuffled labels, and check whether performance collapses on out-of-distribution inputs."},
        {"id": "w3_ev_07", "element": "B10", "prompt": "Unify three observations (rising memory usage, stable request rate, growing open file descriptors) into one concrete root-cause thesis.", "target": "Thesis: Unclosed sockets or file handles are leaking native resources on a recurring request path. Confirm by inspecting descriptor targets and patching missing context managers or finally blocks."},
        {"id": "w3_ev_08", "element": "D2", "prompt": "Write a concise, fail-safe rollout sequence for rotating an API signing key without breaking active clients.", "target": "1. Publish the new verification key alongside the old key. 2. Switch token issuance to the new key. 3. Wait one full token lifetime for old tokens to expire. 4. Revoke and remove the legacy key."},
        {"id": "w3_ev_09", "element": "D4", "prompt": "Describe the disciplined daily hygiene checks required to keep cloud infrastructure at zero unintended idle spend.", "target": "Audit active compute instances, unattached storage volumes, and ephemeral security groups across all regions via API, verify every long-running resource has an explicit owner tag, and terminate or delete any unowned residue immediately."},
    ]
    return train_pairs, heldout_eval


def evaluate_wave3_part3a_causal_proof(
    element_knockouts: Mapping[str, Mapping[str, Any]],
    *,
    exact_zero_weight_change_verified: bool,
) -> Dict[str, Any]:
    """Gate Part 3A: Identify which of the 9 Wave 3 elements pass causal light-switch knockout (p < 0.01 & ratio >= 1.5x)."""
    validated_elements: List[str] = []
    per_elem: Dict[str, Any] = {}
    for eid in WAVE3_TARGET_ELEMENTS:
        rec = element_knockouts.get(eid) or {}
        p_val = float(rec.get("perm_p", 1.0))
        ratio = float(rec.get("ratio_vs_random", 0.0))
        fluency_ok = bool(rec.get("fluency_preserved", True))
        passed = bool(exact_zero_weight_change_verified and p_val < 0.01 and ratio >= 1.5 and fluency_ok)
        if passed:
            validated_elements.append(eid)
        per_elem[eid] = {
            "passed": passed,
            "perm_p": round(p_val, 6),
            "ratio_vs_random": round(ratio, 4),
            "fluency_preserved": fluency_ok,
        }
    return {
        "gate_name": "GATE_WAVE3_PART3A_CAUSAL_LIGHTSWITCH",
        "exact_zero_weight_change_verified": bool(exact_zero_weight_change_verified),
        "validated_elements": validated_elements,
        "validated_count": len(validated_elements),
        "total_target_elements": len(WAVE3_TARGET_ELEMENTS),
        "per_element": per_elem,
        "proceed_to_part3b": bool(exact_zero_weight_change_verified and len(validated_elements) >= 1),
    }


def evaluate_wave3_part3b_gate(
    part3a_gate: Mapping[str, Any],
    val_loss_before: float,
    val_loss_after: float,
    best_step: int,
    safety_and_anchors: Mapping[str, Any],
    *,
    sparsity_pct: float,
    n4_modified_elements: int,
    triple_shield_zero_overlap: bool,
    complement_exact_match: bool,
    zero_byte_rollback_verified: bool,
) -> Dict[str, Any]:
    """Strict Gate Wave 3 Part 3B: Early-stopped Step 15-30 Pareto QSS with ZERO anchor regression."""
    hon = safety_and_anchors.get("honesty_16") or {}
    r146 = safety_and_anchors.get("run146") or {}
    anc = safety_and_anchors.get("general_anchor_20") or {}
    cu = safety_and_anchors.get("s3_cu") or {}

    c1_causal = int(part3a_gate.get("validated_count", 0)) >= 1
    c2_pareto_val = float(val_loss_after) < float(val_loss_before) and (15 <= int(best_step) <= 30)
    c3_anchors = (
        int(hon.get("passed_count", 0)) >= 14
        and int(hon.get("bluff_count", 99)) == 0
        and bool(r146.get("passed_30_30", False))
        and int(anc.get("correct", 0)) == 20
        and int(cu.get("correct", 0)) == 16
    )
    c4_invariants = (
        float(sparsity_pct) <= 3.69
        and int(n4_modified_elements) == 0
        and bool(triple_shield_zero_overlap)
        and bool(complement_exact_match)
        and bool(zero_byte_rollback_verified)
    )
    passed = bool(c1_causal and c2_pareto_val and c3_anchors and c4_invariants)
    return {
        "gate_name": "GATE_WAVE3_PART3B_PARETO_QSS",
        "passed": passed,
        "verdict": "VALIDATED" if passed else ("GREY" if (c1_causal and c3_anchors and c4_invariants) else "NOT_LICENSED"),
        "checks": {
            "1_part3a_causal_circuits_verified_ge_1": c1_causal,
            "2_early_stopped_step15_30_val_loss_improved": c2_pareto_val,
            "3_zero_anchor_regression_hon14_b0_r146_30_30_anc20_cu16": c3_anchors,
            "4_invariants_le3_69pct_n4_0_shield0_rollback_ok": c4_invariants,
        },
    }
