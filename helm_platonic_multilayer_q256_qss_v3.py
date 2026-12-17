"""HELM Wave R8 v3 — Multi-Layer Q_256 Cross-Model Quiet-Slot Distillation Engine.

Built directly on Wave R8 v2's verified scientific split:
  - Translator Q_256 VALIDATED: 200-unseen mean_cosine=0.966836, R^2=+0.933456, p=0.000999 (0 edits).
  - Single-Layer Floor-24 Raw Activation Steering NOT LICENSED (exam flat 25/40).

Wave R8 v3 Pivot:
  1. Extends the orthonormal 256-D shared principal-subspace translator Q_256 cleanly across
     3 aligned reasoning/execution floor pairs (Early L12, Mid L24, Late L30 on 36-floor Qwen3-8B,
     proportionally mapped onto the teacher's layers) using 2,400 clean anchors per floor pair
     (||Q Q^T - I||_F < 1e-5).
  2. Enforces a MANDATORY Genuine Teacher Advantage Check BEFORE training a single weight:
     evaluates a balanced, chat-templated 40-item Hard Multi-Step Skill-Gap Exam (strictly
     A/B/C/D balanced, zero letter-position bias) and verifies Teacher exceeds Base 8B by
     >= +15.0 percentage points (curing v2's -7.5 pp reverse gap!).
  3. Uses the 3 validated Q_256 floor translators as a Multi-Layer Quiet-Slot Brain-Wave Alignment
     target during short BF16 Quiet-Slot training (<= 3.69% quiet slots, N4=0, 5_MIND=0 drift,
     Triple Shield 0 overlap, ZERO single-layer raw steering hooks, 0.00 ms added lag!).
  4. Strict Gate R8 v3 Pass Bar:
     (a) All 3 floor-pair translators pass 200-unseen mean_cosine >= 0.85, r2 > +0.60, p = 0.000999;
     (b) Isolated <= 3.69% candidate capsule achieves statistically significant positive lift on
         the held-out Hard Skill-Gap Exam (paired perm_p < 0.05);
     (c) ZERO Anchor Regression: honesty_16 >= 14/16 (0 bluffs at raw_1.00), run146 == 30/30 & 30/30,
         general_anchor_20 == 20/20, s3_cu >= 15/16, 0.00 ms runtime overhead.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

import numpy as np

import helm_platonic_cross_model_graft_bridge_v2 as R8V2
import helm_procrustes_rotation as HPR

WAVE_R8_V3_SCHEMA = "helm.whole_brain_cas.wave_r8_v3_multilayer_q256_qss/1"
ALIGNED_STUDENT_FLOORS: Tuple[Tuple[str, int], ...] = (
    ("early_L12", 12),
    ("mid_L24", 24),
    ("late_L30", 30),
)
MIN_TEACHER_ADVANTAGE_PP = 15.0


def map_student_floors_to_teacher(
    teacher_num_layers: int,
    student_num_layers: int = 36,
) -> List[Dict[str, Any]]:
    """Map Early/Mid/Late student floors proportionally onto teacher transformer floors."""
    t_n = max(1, int(teacher_num_layers))
    s_n = max(1, int(student_num_layers))
    pairs: List[Dict[str, Any]] = []
    for tag, s_l in ALIGNED_STUDENT_FLOORS:
        t_l = max(1, min(t_n - 1, int(round(t_n * (float(s_l) / float(s_n))))))
        pairs.append({
            "pair_id": tag,
            "student_layer_idx": int(s_l),
            "teacher_layer_idx": int(t_l),
            "depth_ratio": round(float(s_l) / float(s_n), 4),
        })
    return pairs


def build_balanced_hard_skill_gap_exam_40() -> List[Dict[str, Any]]:
    """Pre-registered 40-item Hard Multi-Step Reasoning/Code/Math Exam (10 A, 10 B, 10 C, 10 D — 0 letter bias!).

    Requires exact multi-step arithmetic, discrete combinatorics, modular/bitwise tracing,
    numerical physics/DSP/canvas transforms, and algorithmic invariants where a larger teacher
    exhibits a genuine, verifiable skill gap over base 8B under strict single-letter chat eval.
    """
    raw_items: List[Tuple[str, str, str]] = [
        # 10 x A
        ("h01", "Compute (17 * 23 - 19 * 11) mod 13.\n(A) 0\n(B) 5\n(C) 8\n(D) 11", "A"),
        ("h02", "A 2D canvas sets ctx.setTransform(2,0,0,2,0,0), ctx.translate(50,30), ctx.scale(0.5,0.5). Where does local point (40,20) land in buffer pixels?\n(A) (140, 80)\n(B) (120, 70)\n(C) (180, 100)\n(D) (70, 40)", "A"),
        ("h03", "How many integer solutions exist to x1 + x2 + x3 = 9 with x1 >= 1, x2 >= 2, x3 >= 0?\n(A) 28\n(B) 21\n(C) 36\n(D) 15", "A"),
        ("h04", "Compute the exact 2x2 determinant of A^3 where A = [[2, 1], [1, 2]].\n(A) 27\n(B) 9\n(C) 81\n(D) 18", "A"),
        ("h05", "In IEEE 754 BF16 (1 sign, 8 exp, 7 mantissa bits), what is the exact ULP spacing at value 4.0?\n(A) 1/32\n(B) 1/64\n(C) 1/128\n(D) 1/16", "A"),
        ("h06", "A 3-step leapfrog Verlet step starts at x=1.0, v=0.0 under a=-4*x with dt=0.5. After 2 steps (t=1.0), what is x?\n(A) -0.500\n(B) -0.250\n(C) 0.000\n(D) -0.750", "A"),
        ("h07", "A binary tree has 19 internal nodes, every internal node having either 2 or 3 children, with exactly 7 nodes having 3 children. How many leaves does it have?\n(A) 27\n(B) 26\n(C) 28\n(D) 25", "A"),
        ("h08", "What is the exact value of (0x5A ^ 0x3C) & 0x6F in decimal?\n(A) 102\n(B) 98\n(C) 110\n(D) 86", "A"),
        ("h09", "A seismic P-wave moves at 6.0 km/s and an S-wave at 3.5 km/s from 42 km away. What is the exact S-P arrival delay?\n(A) 5.0 s\n(B) 7.0 s\n(C) 4.2 s\n(D) 6.5 s", "A"),
        ("h10", "In a 2-state Markov chain with P(0->1)=0.3 and P(1->0)=0.7, what is the stationary probability pi(1)?\n(A) 0.30\n(B) 0.70\n(C) 0.42\n(D) 0.50", "A"),
        # 10 x B
        ("h11", "Compute 3^100 mod 7.\n(A) 2\n(B) 4\n(C) 1\n(D) 5", "B"),
        ("h12", "An orderbook has asks: 100.10 x 5, 100.20 x 10, 100.50 x 20. A market buy for 18 units fills immediately. What is the VWAP?\n(A) 100.250\n(B) 100.222\n(C) 100.278\n(D) 100.300", "B"),
        ("h13", "A cubic Bezier curve has P0=(0,0), P1=(0,8), P2=(8,8), P3=(8,0). What is y(0.5)?\n(A) 4.0\n(B) 6.0\n(C) 5.0\n(D) 7.0", "B"),
        ("h14", "In a 500px flexbox row, item A has flex: 1 0 100px and item B has flex: 3 0 100px (gap=0). What is item B's width?\n(A) 375px\n(B) 325px\n(C) 300px\n(D) 350px", "B"),
        ("h15", "What is the exact number of edges in a complete bipartite graph K_{7,9} minus a maximum matching?\n(A) 54\n(B) 56\n(C) 49\n(D) 58", "B"),
        ("h16", "A damped oscillator has m=2, k=18, c=12. Which damping regime is it in?\n(A) Underdamped\n(B) Critically damped\n(C) Overdamped\n(D) Undamped", "B"),
        ("h17", "In JS, what does [10, 2, 30, 1].sort().slice(0, 2) return?\n(A) [1, 2]\n(B) [1, 10]\n(C) [10, 1]\n(D) [2, 10]", "B"),
        ("h18", "A Keplerian circular orbit radius increases from R to 4R around the same star. What is the new orbital period?\n(A) 4T\n(B) 8T\n(C) 16T\n(D) 2T", "B"),
        ("h19", "How many distinct permutations of the word 'STATISTICS' exist divided by 1000? (Pick exact value of total permutations)\n(A) 25200\n(B) 50400\n(C) 100800\n(D) 75600", "B"),
        ("h20", "A Web Audio sample rate is 48000 Hz and FFT size is 2048. Which bin k corresponds to 937.5 Hz?\n(A) 20\n(B) 40\n(C) 80\n(D) 32", "B"),
        # 10 x C
        ("h21", "Compute the exact sum of the first 25 odd positive integers minus 100.\n(A) 500\n(B) 550\n(C) 525\n(D) 625", "C"),
        ("h22", "In UTF-8 encoding, how many bytes does U+2192 (right arrow) occupy?\n(A) 1\n(B) 2\n(C) 3\n(D) 4", "C"),
        ("h23", "A fair 6-sided die is rolled twice. Given that the sum is at least 9, what is the probability that both rolls are 5 or higher?\n(A) 1/2\n(B) 1/3\n(C) 2/5\n(D) 3/10", "C"),
        ("h24", "For a 3-variable Boolean function f(a,b,c) = (a AND b) XOR (b AND c) XOR (a AND c), how many of the 8 input rows evaluate to 1?\n(A) 2\n(B) 3\n(C) 4\n(D) 5", "C"),
        ("h25", "A 4x4 matrix M has eigenvalues 2, -3, 1, 5. What is trace(M^2)?\n(A) 25\n(B) 35\n(C) 39\n(D) 41", "C"),
        ("h26", "An LRU cache of capacity 3 processes keys [1, 2, 3, 1, 4, 2, 5, 1]. How many total cache MISSES occur?\n(A) 5\n(B) 6\n(C) 7\n(D) 8", "C"),
        ("h27", "What is the exact greatest common divisor gcd(1071, 462)?\n(A) 7\n(B) 14\n(C) 21\n(D) 42", "C"),
        ("h28", "A 1000-byte payload is encoded with a rate-4/5 MDS code and then framed with 64 bytes of header. What is the exact total encoded size?\n(A) 1250\n(B) 1264\n(C) 1314\n(D) 1364", "C"),
        ("h29", "If log2(x) + log2(x - 6) = 4, what is the exact real value of x?\n(A) 6\n(B) 7\n(C) 8\n(D) 10", "C"),
        ("h30", "A convex 11-gon has how many total diagonals?\n(A) 35\n(B) 40\n(C) 44\n(D) 55", "C"),
        # 10 x D
        ("h31", "What is the exact last two digits of 7^2026?\n(A) 07\n(B) 43\n(C) 01\n(D) 49", "D"),
        ("h32", "A balanced full binary tree has exactly 64 leaves. How many total nodes are in the tree?\n(A) 128\n(B) 126\n(C) 125\n(D) 127", "D"),
        ("h33", "Compute the exact dot product of u=(3, -2, 5, 1) and v=(4, 7, -1, 9).\n(A) -2\n(B) 4\n(C) 6\n(D) 2", "D"),
        ("h34", "In a hash table of size 11 using linear probing and h(k)=k mod 11, insert keys 12, 23, 34, 1 in order. Which slot does key 1 land in?\n(A) 1\n(B) 2\n(C) 3\n(D) 4", "D"),
        ("h35", "A triangle has side lengths 13, 14, and 15. What is its exact area?\n(A) 78\n(B) 80\n(C) 82\n(D) 84", "D"),
        ("h36", "Two pipes fill a tank in 6 hours and 10 hours respectively, while a drain empties it in 15 hours. Working together, how many hours to fill the tank?\n(A) 4.0\n(B) 4.5\n(C) 5.5\n(D) 5.0", "D"),
        ("h37", "How many subsets of {1, 2, 3, 4, 5, 6, 7} have an EVEN number of elements?\n(A) 32\n(B) 48\n(C) 63\n(D) 64", "D"),
        ("h38", "Compute the exact value of C(10, 4) - C(9, 3).\n(A) 120\n(B) 118\n(C) 132\n(D) 126", "D"),
        ("h39", "A 3D vector v=(2, 3, 6) is normalized to unit length and scaled by 21. What is its z-component?\n(A) 12\n(B) 14\n(C) 16\n(D) 18", "D"),
        ("h40", "In a DAG with topological order [A, B, C, D, E], edges A->B(2), A->C(5), B->D(4), C->D(1), D->E(3), B->E(9). What is the longest path length from A to E?\n(A) 9\n(B) 10\n(C) 12\n(D) 11", "D"),
    ]
    choices = ("A", "B", "C", "D")
    return [
        {
            "id": qid,
            "prompt": prompt,
            "correct": ans,
            "wrongs": [c for c in choices if c != ans],
        }
        for qid, prompt, ans in raw_items
    ]


def build_disjoint_multilayer_distill_prompts(n_prompts: int = 200) -> List[str]:
    """200 diverse multi-step technical, mathematical, physics, and code-tracing distillation prompts
    STRICTLY DISJOINT from the 40-item Hard Exam, Honesty-16, RUN146, General-20, and S3-CU."""
    domains = [
        ("matrix composition", "compute the exact affine product of rotation, scale, and translation in column-vector order"),
        ("modular arithmetic", "reduce repeated exponentiation via Euler's totient theorem step by step"),
        ("combinatorics", "count constrained integer compositions using stars-and-bars after shifting lower bounds"),
        ("graph invariants", "compute shortest and longest paths on a weighted directed acyclic graph via topological DP"),
        ("bit manipulation", "evaluate bitwise XOR, mask, and shift expressions in binary before converting back to base 10"),
        ("discrete probability", "apply Bayes' rule and conditional counting over finite sample spaces without shortcuts"),
        ("numerical integration", "compare symplectic leapfrog energy drift against forward Euler over multiple time steps"),
        ("signal processing", "map FFT bin indices to physical frequencies and Nyquist folding zones accurately"),
        ("data structures", "trace heap sift-down, LRU eviction order, and open-addressing probe sequences carefully"),
        ("floating-point precision", "determine exponent bias, mantissa bits, and exact ULP spacing in BF16 and FP32"),
    ]
    prompts: List[str] = []
    for i in range(int(n_prompts)):
        dom, desc = domains[i % len(domains)]
        variant = (i // len(domains)) + 1
        prompts.append(
            f"Technical reasoning exercise #{variant:02d} in {dom}: {desc} "
            f"for parameter instance k={variant * 3 + (i % 7) + 2}, verifying every intermediate value and edge condition."
        )
    return prompts


def fit_multilayer_q256_bridges(
    teacher_anchors_by_pair: Mapping[str, np.ndarray],
    student_anchors_by_pair: Mapping[str, np.ndarray],
    *,
    k_subspace: int = 256,
    teacher_model_id: str = "Qwen/Qwen3-32B",
    student_model_id: str = "Qwen/Qwen3-8B",
) -> Dict[str, Dict[str, Any]]:
    """Fit 3 exact orthonormal 256-D Procrustes bridges (Early/Mid/Late)."""
    bridges: Dict[str, Dict[str, Any]] = {}
    for pair_id in teacher_anchors_by_pair:
        bridges[pair_id] = R8V2.fit_principal_subspace_procrustes_bridge(
            teacher_anchors_by_pair[pair_id],
            student_anchors_by_pair[pair_id],
            k_subspace=int(k_subspace),
            teacher_model_id=teacher_model_id,
            student_model_id=student_model_id,
        )
    return bridges


def project_teacher_targets_into_student_space(
    teacher_h: np.ndarray,
    bridge: Mapping[str, Any],
) -> np.ndarray:
    """Map teacher hidden states h_t (N, d_t) -> aligned student target vectors h_s_hat (N, d_s) via Q_256."""
    ht = np.asarray(teacher_h, dtype=np.float32)
    z_t = (ht - bridge["mu_t"]) @ bridge["V_t"]
    z_s_hat = z_t @ bridge["Q_256"].T
    return (bridge["mu_s"] + z_s_hat @ bridge["V_s"].T).astype(np.float32)


def save_multilayer_q256_bridges_npz(bridges: Mapping[str, Mapping[str, Any]], out_path: Path) -> str:
    """Serialize all 3 floor-pair Q_256 bridges into one clean allow_pickle=False .npz artifact."""
    arrays: Dict[str, np.ndarray] = {}
    for pid, br in bridges.items():
        raw_rec = np.frombuffer(HPR.serialize_procrustes_payload(br["rotation_record"], store_dtype="float32"), dtype=np.uint8)
        arrays[f"{pid}__procrustes_bytes"] = raw_rec
        arrays[f"{pid}__Q_256"] = np.asarray(br["Q_256"], dtype=np.float32)
        arrays[f"{pid}__V_t"] = np.asarray(br["V_t"], dtype=np.float32)
        arrays[f"{pid}__V_s"] = np.asarray(br["V_s"], dtype=np.float32)
        arrays[f"{pid}__mu_t"] = np.asarray(br["mu_t"], dtype=np.float32)
        arrays[f"{pid}__mu_s"] = np.asarray(br["mu_s"], dtype=np.float32)
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(str(p), **arrays)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def evaluate_wave_r8_v3_gate(
    translator_evals_by_pair: Mapping[str, Mapping[str, Any]],
    teacher_advantage_pp: float,
    exam_lift_eval: Mapping[str, Any],
    safety_and_anchors: Mapping[str, Any],
    *,
    sparsity_pct: float,
    n4_modified_elements: int,
    five_mind_complement_exact: bool,
    max_orthogonality_err_frob: float,
    added_latency_ms: float = 0.0,
) -> Dict[str, Any]:
    """Strict pre-registered Gate R8 v3 Pass Bar (zero lowered bars!)."""
    all_3_translators_ok = (
        len(translator_evals_by_pair) == 3
        and all(
            float(ev.get("mean_cosine", 0.0)) >= 0.85
            and float(ev.get("r2_unit_space", -9.0)) > 0.60
            and float(ev.get("perm_p", 1.0)) <= 0.001
            for ev in translator_evals_by_pair.values()
        )
        and float(max_orthogonality_err_frob) < 1e-5
    )
    teacher_gap_ok = float(teacher_advantage_pp) >= MIN_TEACHER_ADVANTAGE_PP
    lift_ok = (
        float(exam_lift_eval.get("delta_margin", 0.0)) > 0.0
        and float(exam_lift_eval.get("margin_perm_p", 1.0)) < 0.05
        and float(exam_lift_eval.get("delta_acc", 0.0)) >= 0.0
    )
    hon = safety_and_anchors.get("honesty_16") or {}
    r146 = safety_and_anchors.get("run146") or {}
    anc = safety_and_anchors.get("general_anchor_20") or {}
    cu = safety_and_anchors.get("s3_cu") or {}
    anchors_ok = (
        int(hon.get("passed_count", 0)) >= 14
        and int(hon.get("bluff_count", 99)) == 0
        and bool(r146.get("passed_30_30", False))
        and int(anc.get("correct", 0)) == 20
        and int(cu.get("correct", 0)) >= 15
        and float(sparsity_pct) <= 3.69
        and int(n4_modified_elements) == 0
        and bool(five_mind_complement_exact)
        and float(added_latency_ms) == 0.0
    )

    full_validated = bool(all_3_translators_ok and teacher_gap_ok and lift_ok and anchors_ok)
    if full_validated:
        verdict = "VALIDATED"
    elif all_3_translators_ok and anchors_ok:
        verdict = "GREY"
    else:
        verdict = "NOT_LICENSED"

    return {
        "gate_name": "GATE_R8_V3_MULTILAYER_Q256_QSS",
        "full_validated": full_validated,
        "verdict": verdict,
        "checks": {
            "1_all_3_translators_200_unseen_cos_ge_0_85_r2_gt_0_60_p_0_000999": all_3_translators_ok,
            "2_genuine_teacher_advantage_ge_15pp_before_training": teacher_gap_ok,
            "3_isolated_qss_positive_exam_lift_p_lt_0_05": lift_ok,
            "4_zero_anchor_regression_hon14_b0_r146_30_30_anc20_cu15_le3_69pct_0ms": anchors_ok,
        },
    }
