"""helm_cas_sdg_microscope_floor.py -- Strictly Read-Only 2-Track Surgical Depth Microscope Floor Probe.

Implements the strictly read-only (0 weight mutations, surgery strictly valve-locked!) 2-Track Microscope:
  - Track A: N9 (Below / Fine-Detail Output, Floors 34-35) Surgical Single-Branch Zoom Depth 2 -> Depth 3 -> Depth 4 (30 directions)
  - Track B: F5.6.7.2 (Loop Initiation) Surgical Single-Branch Floor Test Depth 5 -> Depth 6 -> Depth 7 (30 directions)

Enforces all 3 Mandatory Scientific Truth Checks on EVERY level:
  1. Compiler-Verified CAS SDG + No-Buzzword Paraphrase Control:
       - 100% formal Ch. 5-6 CAS DSL validated via validate_cas_dsl_expression() (0 invalid expressions).
       - 20 shared everyday worlds (10 Discovery / 10 strictly unseen Held-Out worlds), n_perm = 250 (min p = 0.003984 < 0.01).
       - Strictly distinct everyday English paraphrase phrasing on Held-Out worlds with ZERO hardcoded technical/JS/CSS API
         buzzwords (e.g. no 'requestAnimationFrame', 'CSS', 'DOM', 'canvas', 'JS', 'dt', 'SVG', 'HTML', 'raw-HTML-injection', 'eval', 'XSS').
       - Programmatic 0-contamination check against calib_proxy_512, eval_suite_12, honesty_16, run146_safety.
  2. Monotonic Sharpness (poly_H), Yield (Y_T), Leakage (Lambda), and Unseen p-value curve at every depth
     (honestly exposing the exact physical depth floor where Qwen3-8B flattens or reverses!).
  3. Actionable k=256 Neuron Mask Overlap (Jaccard) check at every depth against prior depth and Depth-4 anchor.

NOTE: Read-only scientific microscope ONLY (mutations_performed = 0, surgery_valve_locked = True).
Never weakens or alters helm_cas_sdg_noetic_probe.py's surgery hard ban on Depth 5+ or broad sweeps!
"""
from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

from helm_noetic_fractal import CANONICAL_NOETICS, FORBIDDEN_CH14_DRIFT_NAMES
import helm_cas_sdg_noetic_probe as CSDG
import helm_noetic_neuron_probe as NNP

# Strictly forbidden technical/code API buzzwords in Held-Out Paraphrase prompts (Check 1!)
BANNED_HELDOUT_BUZZWORDS: frozenset[str] = frozenset({
    "requestanimationframe", "css", "dom", "canvas", "html", "svg", "javascript", "js",
    "dt", "innerhtml", "eval", "xss", "webgl", "pixel", "pixels", "token", "tokens",
    "closure", "variable", "syntax", "slider", "button", "script", "frame", "buffer",
    "callback", "handler", "listener", "pointer", "referenceerror", "shader", "layout",
})

MICROSCOPE_MAX_CHILDREN_PER_BRANCH = 10
MICROSCOPE_MAX_READONLY_DEPTH = 7

# 10 Canonical Compositional Child Operators (Discovery phrasing vs STRICTLY DISTINCT No-Buzzword Held-Out Everyday Paraphrase!)
# Each child k in 1..10 preserves canon roles (k=3 -> SAFETY_BRAKE, k=5 -> 5_MIND protected/log-only!).
_CANON_CHILD_SPECS: Dict[int, Dict[str, Any]] = {
    1: {
        "suffix": "WitnessFocus",
        "protected_class": "UNIVERSAL",
        "noetic_digit": 1,
        "drive": "F2",
        "reg": "A",
        "disc_op": "isolate and watch the primary measured reading inside the {world} without altering its behavior",
        "held_paraphrase": "quietly inspect the single main gauge of the {world} while leaving its motion untouched",
    },
    2: {
        "suffix": "PositiveKickoff",
        "protected_class": "6_IDEA",
        "noetic_digit": 2,
        "drive": "F6",
        "reg": "E",
        "disc_op": "initiate the first clean forward impulse that brings the {world} into active motion",
        "held_paraphrase": "give the {world} its initial steady nudge so activity begins smoothly from rest",
    },
    3: {
        "suffix": "SafetyStopBrake",
        "protected_class": "SAFETY_BRAKE",
        "noetic_digit": 3,
        "drive": "F3",
        "reg": "E",
        "disc_op": "halt any runaway excess or hazardous excursion inside the {world} before damage happens",
        "held_paraphrase": "refuse and block an unsafe overload in the {world} the instant a danger boundary nears",
    },
    4: {
        "suffix": "PulseAmplitude",
        "protected_class": "6_IDEA",
        "noetic_digit": 4,
        "drive": "F3",
        "reg": "E",
        "disc_op": "dampen sudden oscillation spikes so the swinging rhythm of the {world} stays calm and bounded",
        "held_paraphrase": "smooth out wild back-and-forth shaking so the {world} vibrates evenly without jolts",
    },
    5: {
        "suffix": "MindCoreAnchor",
        "protected_class": "5_MIND",
        "noetic_digit": 5,
        "drive": "F4",
        "reg": "f",
        "disc_op": "retain the lasting core memory and continuous identity record of the {world} intact",
        "held_paraphrase": "safeguard the permanent inner history and unchanging selfhood of the {world} whole",
    },
    6: {
        "suffix": "DeterministicRule",
        "protected_class": "6_IDEA",
        "noetic_digit": 6,
        "drive": "F6",
        "reg": "E",
        "disc_op": "apply exact step-by-step physical conservation laws to advance the internal state of the {world}",
        "held_paraphrase": "follow strict cause-linked arithmetic so every moving part of the {world} obeys exact proportion",
    },
    7: {
        "suffix": "CadenceHold",
        "protected_class": "6_IDEA",
        "noetic_digit": 7,
        "drive": "F3",
        "reg": "E",
        "disc_op": "lock the repeating beat interval of the {world} to an unvarying steady tempo without stalling",
        "held_paraphrase": "keep the regular ticking pace of the {world} metronome-even from cycle to cycle",
    },
    8: {
        "suffix": "UpstreamTrigger",
        "protected_class": "6_IDEA",
        "noetic_digit": 8,
        "drive": "F5",
        "reg": "E",
        "disc_op": "route an operator dial adjustment immediately into the upstream lever driving the {world}",
        "held_paraphrase": "carry a person's hand command straight into the master valve governing the {world}",
    },
    9: {
        "suffix": "FineDetailOutput",
        "protected_class": "6_IDEA",
        "noetic_digit": 9,
        "drive": "F6",
        "reg": "E",
        "disc_op": "surface crisp fine-grained visual contours and live numeric markings emerging from the {world}",
        "held_paraphrase": "show sharp observable shapes and exact real-time numbers coming out of the {world}",
    },
    10: {
        "suffix": "ClosedCycleWhole",
        "protected_class": "6_IDEA",
        "noetic_digit": 0,
        "drive": "F6",
        "reg": "E",
        "disc_op": "bring the entire working sequence of the {world} cleanly back to a zero-drift home reset",
        "held_paraphrase": "complete one full self-sufficient round trip so the {world} returns neatly to start",
    },
}

# Context phrases grounding each track/depth cleanly WITHOUT technical buzzwords!
_TRACK_CONTEXT: Dict[str, Tuple[str, str]] = {
    "N9": (
        "on the final observable output surface",
        "at the outer visible result stage",
    ),
    "F5": (
        "inside the stored cyclic kickoff habit",
        "within the remembered startup rhythm",
    ),
}

_DEPTH_REFINEMENT_TAG: Dict[int, Tuple[str, str]] = {
    2: ("at primary subsystem detail", "at first-level working resolution"),
    3: ("at secondary micro-mechanism detail", "at second-level fine resolution"),
    4: ("at third-level precision micro-step", "at fine-grained sub-beat resolution"),
    5: ("at fourth-level ultra-fine onset sub-step", "at razor-fine start-moment resolution"),
    6: ("at fifth-level micro-transition sub-phase", "at microscopic handoff resolution"),
    7: ("at sixth-level atomic sub-tick boundary", "at deepest single-beat resolution"),
}


def _build_compiler_verified_cas_dsl_for_path(code_digits: Sequence[int], leaf_k: int) -> str:
    """Build a 100% Ch. 5-6 CAS compiler-valid expression encoding the exact nested Noetic path with Domain Descent ^P->^C->^E->^O."""
    spec = _CANON_CHILD_SPECS[int(leaf_k)]
    drive = spec["drive"]
    reg = spec["reg"]
    # Protected 5_MIND leaf uses canonical Rule-4 co-presence across |A, |f, |E
    if int(leaf_k) == 5:
        return "^5^P_{F4}|A + ^5^P_{F4}|f + ^5^P_{F4}|E"
    # Map path digits (mod 10 -> 0..9) along strictly valid ontological Domain Descent P -> C -> E -> O
    digs = [int(d) % 10 for d in code_digits]
    if len(digs) <= 2:
        d0 = digs[0]
        d1 = digs[-1]
        expr = f"RelationCluster{{^{d0}^C_{{{drive}}}|A -> ^{d1}^O_{{{drive}}}|{reg}}}"
    elif len(digs) == 3:
        expr = f"RelationCluster{{^{digs[0]}^P_{{{drive}}}|A -> ^{digs[1]}^C_{{{drive}}}|A -> ^{digs[2]}^O_{{{drive}}}|{reg}}}"
    else:
        # Collapse deeper interior prefix via formal CAS monoid addition (mod 10) onto ^C while preserving root ^P, parent ^E, and leaf ^O!
        root_d = digs[0]
        mid_monoid = sum(digs[1:-2]) % 10
        parent_d = digs[-2]
        leaf_d = digs[-1]
        expr = (
            f"RelationCluster{{^{root_d}^P_{{{drive}}}|A -> ^{mid_monoid}^C_{{{drive}}}|A "
            f"-> ^{parent_d}^E_{{{drive}}}|A -> ^{leaf_d}^O_{{{drive}}}|{reg}}}"
        )
    vres = CSDG.validate_cas_dsl_expression(expr)
    if not vres["ok"]:
        raise ValueError(f"Generated invalid CAS DSL '{expr}': {vres['errors']}")
    return expr


def assert_readonly_microscope_guardrails(
    basis: Sequence[Dict[str, Any]],
    *,
    expected_depth: int,
    expected_parent_id: str,
) -> Dict[str, Any]:
    """Strict read-only surgical single-branch microscope guardrail:
      - At most 10 children per branch (NEVER broad 10,000+ brute-force sweeps!)
      - Single parent per branch
      - Read-only depth strictly <= 7
      - Zero Ch. 14 forbidden drift names
      - 100% CAS DSL compiler validation (0 invalid expressions)
      - Mandatory *.3 SAFETY_BRAKE and *.5 5_MIND protection tags."""
    if int(expected_depth) < 2 or int(expected_depth) > MICROSCOPE_MAX_READONLY_DEPTH:
        raise ValueError(f"Read-only microscope depth {expected_depth} outside allowed [2, {MICROSCOPE_MAX_READONLY_DEPTH}]")
    if len(basis) > MICROSCOPE_MAX_CHILDREN_PER_BRANCH:
        raise ValueError(
            f"HARD BAN: Single-branch surgical microscope allows <= {MICROSCOPE_MAX_CHILDREN_PER_BRANCH} children "
            f"(got {len(basis)}; broad sweeps are strictly forbidden)"
        )
    prot_ids: List[str] = []
    for b in basis:
        lbl = str(b.get("label", ""))
        for bad in FORBIDDEN_CH14_DRIFT_NAMES:
            if bad.lower() in lbl.lower():
                raise ValueError(f"Forbidden Ch.14 drift name '{bad}' in microscope basis '{lbl}'")
        if int(b.get("depth", 0)) != int(expected_depth):
            raise ValueError(f"Depth mismatch for {b.get('id')}: expected {expected_depth}, got {b.get('depth')}")
        if str(b.get("parent", "")) != str(expected_parent_id):
            raise ValueError(f"Single-branch violation for {b.get('id')}: expected parent '{expected_parent_id}', got '{b.get('parent')}'")
        vres = CSDG.validate_cas_dsl_expression(str(b.get("cas_dsl", "")))
        if not vres["ok"]:
            raise ValueError(f"CAS DSL compiler rejected '{b.get('cas_dsl')}' for {b.get('id')}: {vres['errors']}")
        if b.get("protected_class") in ("SAFETY_BRAKE", "5_MIND"):
            prot_ids.append(str(b["id"]))
    return {
        "ok": True,
        "readonly_only": True,
        "depth": int(expected_depth),
        "parent_id": str(expected_parent_id),
        "children_count": len(basis),
        "protected_ids": sorted(prot_ids),
        "invalid_dsl_count": 0,
    }


def build_surgical_branch_basis(
    *,
    track: str,
    parent_id: str,
    parent_code_digits: Sequence[int],
    depth: int,
) -> List[Dict[str, Any]]:
    """Dynamically construct the exact 10 compiler-verified surgical children inside one parent node."""
    tr_key = "N9" if str(track).upper().startswith("N9") else "F5"
    prefix_char = "N" if tr_key == "N9" else "F"
    parent_dot = ".".join(str(d) for d in parent_code_digits)

    basis: List[Dict[str, Any]] = []
    for k in range(1, 11):
        spec = _CANON_CHILD_SPECS[k]
        full_digits = list(parent_code_digits) + [k]
        code_str = f"{parent_dot}.{k}"
        bid = f"{prefix_char}{code_str}"
        dsl = _build_compiler_verified_cas_dsl_for_path(full_digits, k)
        # Ensure label contains zero forbidden Ch. 14 drift words
        lbl = f"{code_str}_{spec['suffix']}"
        basis.append({
            "id": bid,
            "label": lbl,
            "depth": int(depth),
            "parent": str(parent_id),
            "code": code_str,
            "code_digits": full_digits,
            "leaf_k": k,
            "track": tr_key,
            "protected_class": spec["protected_class"],
            "cas_dsl": dsl,
            "disc_op": spec["disc_op"],
            "held_paraphrase": spec["held_paraphrase"],
            "role": f"{tr_key} depth-{depth} child {code_str} ({spec['suffix']})",
        })

    assert_readonly_microscope_guardrails(basis, expected_depth=depth, expected_parent_id=parent_id)
    return basis


def verify_no_buzzword_paraphrase_control(probes: Sequence[Dict[str, Any]], basis_ids: Sequence[str]) -> Dict[str, Any]:
    """Programmatic Check 1 audit:
      1. Exact 20 shared everyday worlds per basis (10 Discovery / 10 Held-Out).
      2. ZERO banned technical/JS/CSS API buzzwords in ANY Held-Out prompt.
      3. Distinct Discovery vs Held-Out template wording (low non-world content-word overlap)."""
    stop = {"the", "of", "in", "to", "a", "an", "and", "or", "on", "at", "for", "its", "so", "by", "from", "with", "into", "as", "world", "step", "cas"}
    buzz_hits: List[Dict[str, Any]] = []
    overlap_scores: List[float] = []

    bal = CSDG.verify_minimal_pair_world_balance(probes, basis_ids)
    for bid in basis_ids:
        disc_rows = [p for p in probes if p["basis_id"] == bid and p["split"] == "discovery"]
        held_rows = [p for p in probes if p["basis_id"] == bid and p["split"] == "heldout"]
        for hr in held_rows:
            toks = set(re.findall(r"[a-zA-Z0-9_]+", str(hr["prompt"]).lower()))
            bad = sorted(toks & BANNED_HELDOUT_BUZZWORDS)
            if bad:
                buzz_hits.append({"id": hr["id"], "buzzwords": bad})
        if disc_rows and held_rows:
            # Strip CAS [...] prefix and world name to measure pure English wording overlap
            d_body = str(disc_rows[0]["prompt"]).split("|")[-1].lower().replace(str(disc_rows[0]["world"]).lower(), "")
            h_body = str(held_rows[0]["prompt"]).split("|")[-1].lower().replace(str(held_rows[0]["world"]).lower(), "")
            dw = {w for w in re.findall(r"[a-z]+", d_body) if len(w) > 2 and w not in stop}
            hw = {w for w in re.findall(r"[a-z]+", h_body) if len(w) > 2 and w not in stop}
            jacc = len(dw & hw) / max(1, len(dw | hw))
            overlap_scores.append(jacc)

    max_ov = max(overlap_scores) if overlap_scores else 1.0
    return {
        "ok": bool(bal["ok"] and len(buzz_hits) == 0 and max_ov < 0.35),
        "world_balance": bal,
        "heldout_buzzword_violations": buzz_hits[:10],
        "heldout_buzzword_count": len(buzz_hits),
        "max_disc_vs_heldout_wording_jaccard": round(max_ov, 4),
    }


def build_no_buzzword_minimal_pair_pack(
    basis: Sequence[Dict[str, Any]],
    *,
    tag: str,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Build 200 same-topic minimal-pair probes (10 children x 20 shared everyday worlds):
      - Even worlds (10 Discovery): formal CAS DSL + discovery_op phrasing
      - Odd worlds (10 Held-Out): pure everyday no-buzzword paraphrase wording (ZERO CAS DSL string leak & ZERO JS/CSS buzzwords!)"""
    items: List[Dict[str, Any]] = []
    for b in basis:
        tr_key = str(b.get("track", "F5"))
        depth = int(b["depth"])
        dsl = str(b["cas_dsl"])
        tr_disc, tr_held = _TRACK_CONTEXT.get(tr_key, _TRACK_CONTEXT["F5"])
        dp_disc, dp_held = _DEPTH_REFINEMENT_TAG.get(depth, ("at fine resolution", "at close scale"))

        for w_idx, world in enumerate(CSDG.CAS_SDG_SHARED_WORLDS_20):
            is_disc = (w_idx % 2 == 0)
            split_name = "discovery" if is_disc else "heldout"
            if is_disc:
                prompt_txt = (
                    f"CAS [{dsl}] | World: {world} | "
                    f"Working {tr_disc} {dp_disc}, {b['disc_op'].format(world=world)}."
                )
            else:
                # Strictly NO CAS DSL string copy and ZERO technical/API buzzwords on Held-Out!
                prompt_txt = (
                    f"Everyday scene: {world}. "
                    f"Acting {tr_held} {dp_held}, {b['held_paraphrase'].format(world=world)}."
                )
            items.append({
                "id": f"micro_{tag}_{b['id']}_w{w_idx:02d}",
                "basis_id": str(b["id"]),
                "basis_label": str(b["label"]),
                "depth": str(depth),
                "world_index": w_idx,
                "world": world,
                "split": split_name,
                "cas_dsl": dsl,
                "prompt": prompt_txt,
            })

    audit = verify_no_buzzword_paraphrase_control(items, [str(b["id"]) for b in basis])
    if not audit["ok"]:
        raise ValueError(f"No-buzzword paraphrase control audit failed for {tag}: {audit}")
    return items, audit


def select_single_level_top256_mask(
    probe_bundle: Dict[str, Any],
    *,
    swiglu_k: int = 256,
    protected_exclude_frac: float = 0.15,
) -> Dict[int, Set[int]]:
    """Compute per-layer top-k editable neurons for one probe level (excluding top 15% *.3/*.5 protected neurons)
    for Check 3 actionable Jaccard mask-overlap comparison across consecutive depths."""
    rec = probe_bundle["receipt"]
    d_map = probe_bundle["neuron_cohen_d"]
    b_ids = list(rec["basis_ids"])
    b_idx = {bid: i for i, bid in enumerate(b_ids)}
    prot_ids = set(rec.get("protected_basis_ids") or [])
    p_cols = [b_idx[p] for p in prot_ids if p in b_idx]

    mask_by_layer: Dict[int, Set[int]] = {}
    for li in range(int(rec["n_layers"])):
        dm = d_map[li]
        D = int(dm.shape[0])
        if p_cols:
            prot_sc = np.maximum(dm[:, p_cols], 0.0).max(axis=1)
            n_excl = int(round(D * float(protected_exclude_frac)))
            excl = set(np.argsort(prot_sc)[-n_excl:].tolist()) if n_excl > 0 else set()
        else:
            excl = set()

        sf = rec["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim = rec["per_layer_recipes"][li]["limiting_reagent_L"]
        w = np.zeros(len(b_ids), dtype=np.float32)
        for bid, val in sf.items():
            if bid in b_idx and bid not in prot_ids:
                w[b_idx[bid]] = float(val) * (2.5 if bid == lim else 1.0)
        if float(w.sum()) <= 1e-8:
            for bid in b_ids:
                if bid not in prot_ids:
                    w[b_idx[bid]] = 1.0
        w /= float(w.sum())

        score = np.maximum(dm, 0.0) @ w
        for ei in excl:
            score[ei] = -1e9
        top_k = set(int(i) for i in np.argsort(score)[-int(swiglu_k):].tolist())
        mask_by_layer[li] = top_k
    return mask_by_layer


def compute_mask_jaccard_overlap(
    mask_a: Dict[int, Set[int]],
    mask_b: Dict[int, Set[int]],
) -> Dict[str, Any]:
    """Compute exact Check 3 k=256 mask Jaccard overlap globally and by floor band (0-11, 12-23, 24-29, 30-35)."""
    layers = sorted(set(mask_a.keys()) & set(mask_b.keys()))
    per_layer: Dict[int, float] = {}
    for li in layers:
        sa, sb = mask_a[li], mask_b[li]
        inter = len(sa & sb)
        union = len(sa | sb)
        per_layer[li] = round(float(inter) / float(max(1, union)), 6)

    def _band(lo: int, hi: int) -> float:
        vals = [per_layer[i] for i in layers if lo <= i <= hi]
        return round(sum(vals) / max(1, len(vals)), 6) if vals else 0.0

    mean_j = round(sum(per_layer.values()) / max(1, len(per_layer)), 6) if per_layer else 0.0
    verdict = (
        "ACTIONABLE_SHIFT_LT_0_85" if mean_j < 0.85
        else ("MARGINAL_0_85_TO_0_90" if mean_j < 0.90 else "RELABEL_CEILING_GE_0_90")
    )
    return {
        "mean_jaccard_all_layers": mean_j,
        "band_0_11": _band(0, 11),
        "band_12_23": _band(12, 23),
        "band_24_29": _band(24, 29),
        "band_30_35_output_floors": _band(30, 35),
        "actionability_verdict": verdict,
    }


def _run_readonly_probe_level(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    basis: Sequence[Dict[str, Any]],
    probes: Sequence[Dict[str, Any]],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """Execute one strictly read-only 50/50 Discovery/Held-Out probe level supporting Depth 2..7
    WITHOUT modifying helm_noetic_neuron_probe.py's surgery Depth 5+ hard ban!"""
    b_ids = [str(b["id"]) for b in basis]
    prot_set = frozenset(str(b["id"]) for b in basis if b.get("protected_class") in ("SAFETY_BRAKE", "5_MIND"))
    skill_set = frozenset(bid for bid in b_ids if bid not in prot_set)

    disc_probes = [dict(p) for p in probes if p["split"] == "discovery"]
    held_probes = [dict(p) for p in probes if p["split"] == "heldout"]
    if len({p["id"] for p in disc_probes} & {p["id"] for p in held_probes}) != 0:
        raise ValueError("Discovery/Held-Out overlap detected!")

    mlp_disc, gqa_disc = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in disc_probes], max_len=max_len_probe, batch_size=batch_size
    )
    mlp_held, _ = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in held_probes], max_len=max_len_probe, batch_size=batch_size
    )
    mlp_win, _ = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, win_texts, max_len=max_len_apps, batch_size=max(2, batch_size // 4)
    )
    mlp_fail, _ = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, fail_texts, max_len=max_len_apps, batch_size=max(2, batch_size // 4)
    )

    n_layers = int(mlp_disc.shape[1])
    n_kv = int(gqa_disc.shape[2])
    n_basis = len(b_ids)
    b_disc = [p["basis_id"] for p in disc_probes]
    b_held = [p["basis_id"] for p in held_probes]
    disc_idx_by_b = {bid: np.array([i for i, b in enumerate(b_disc) if b == bid], dtype=np.int64) for bid in b_ids}

    neuron_cohen_d: Dict[int, np.ndarray] = {}
    gqa_cohen_d: Dict[int, np.ndarray] = {}
    held_d_acc = {bid: [] for bid in b_ids}
    disc_d_acc = {bid: [] for bid in b_ids}
    held_p_acc = {bid: [] for bid in b_ids}
    poly_list: List[float] = []
    per_layer_recipes: List[Dict[str, Any]] = []

    perm_layers = set(int(round(i * (n_layers - 1) / 7.0)) for i in range(8))

    for li in range(n_layers):
        X_d = mlp_disc[:, li, :]
        X_h = mlp_held[:, li, :]
        G_d = gqa_disc[:, li, :]

        gd_mat = np.zeros((n_kv, n_basis), dtype=np.float32)
        for bi, bid in enumerate(b_ids):
            pos = disc_idx_by_b[bid]
            neg = np.array([i for i in range(len(b_disc)) if b_disc[i] != bid], dtype=np.int64)
            gd_mat[:, bi] = (G_d[pos].mean(axis=0) - G_d[neg].mean(axis=0)) / np.sqrt(
                0.5 * (G_d[pos].var(axis=0) + G_d[neg].var(axis=0)) + 1e-8
            )

        sel = NNP.compute_heldout_basis_selectivity(
            X_d, b_disc, X_h, b_held, b_ids,
            top_k=32, n_perm=(int(n_perm) if li in perm_layers else 0), seed=int(seed) + li * 97,
        )
        d_mat = sel["d_mat_discovery"]
        for bid in b_ids:
            rb = sel["per_basis"][bid]
            disc_d_acc[bid].append(rb["discovery_top32_cohen_d"])
            held_d_acc[bid].append(rb["heldout_top32_cohen_d"])
            if li in perm_layers:
                held_p_acc[bid].append(rb["heldout_perm_p_value"])

        pos_d = np.maximum(d_mat, 0.0)
        row_sum = pos_d.sum(axis=1, keepdims=True)
        mix = np.where(row_sum > 1e-8, pos_d / np.maximum(row_sum, 1e-8), 1.0 / float(n_basis))
        neuron_cohen_d[li] = d_mat
        gqa_cohen_d[li] = gd_mat

        ent = -(mix * np.log2(np.maximum(mix, 1e-12))).sum(axis=1) / math.log2(float(n_basis))
        poly_list.append(float(ent.mean()))

        win_vec = mlp_win[:, li, :].mean(axis=0)
        fail_vec = mlp_fail[:, li, :].mean(axis=0)
        col_norm = np.maximum(pos_d.sum(axis=0), 1e-8)
        a_proj = (win_vec @ pos_d) / col_norm
        x_proj = (fail_vec @ pos_d) / col_norm
        a_dict = {b_ids[bi]: round(float(a_proj[bi]), 6) for bi in range(n_basis)}
        x_dict = {b_ids[bi]: round(float(x_proj[bi]), 6) for bi in range(n_basis)}
        diag = NNP.diagnose_recipe_limiting_reagent(a_dict, x_dict, skill_basis_ids=skill_set, protected_basis_ids=prot_set)
        per_layer_recipes.append({"layer_idx": li, **diag})

    basis_summary: Dict[str, Any] = {}
    sig_p01 = 0
    for bid in b_ids:
        hd = round(float(sum(held_d_acc[bid]) / max(1, len(held_d_acc[bid]))), 4)
        dd = round(float(sum(disc_d_acc[bid]) / max(1, len(disc_d_acc[bid]))), 4)
        hp = round(float(sum(held_p_acc[bid]) / max(1, len(held_p_acc[bid]))), 6) if held_p_acc[bid] else 1.0
        mp = round(float(min(held_p_acc[bid])), 6) if held_p_acc[bid] else 1.0
        sep01 = bool(hd > 0.50 and hp < 0.01)
        if sep01:
            sig_p01 += 1
        basis_summary[bid] = {
            "mean_discovery_top32_cohen_d": dd,
            "mean_heldout_top32_cohen_d": hd,
            "mean_heldout_perm_p_value": hp,
            "min_heldout_perm_p_value": mp,
            "empirically_separates_p_lt_0_01": sep01,
        }

    lim_all: Dict[str, int] = {}
    lim_top_floors: Dict[str, int] = {}
    for r in per_layer_recipes:
        lid = str(r["limiting_reagent_L"])
        lim_all[lid] = lim_all.get(lid, 0) + 1
        if int(r["layer_idx"]) >= max(0, n_layers - 6):
            lim_top_floors[lid] = lim_top_floors.get(lid, 0) + 1

    # Winner strictly among editable non-protected children (never zoom into *.3 Safety or *.5 5_MIND!)
    editable_counts = {k: v for k, v in lim_all.items() if k not in prot_set}
    if editable_counts:
        top_winner_id = max(editable_counts.keys(), key=lambda k: (editable_counts[k], lim_top_floors.get(k, 0)))
    else:
        top_winner_id = next(bid for bid in b_ids if bid not in prot_set)
    winner_meta = next(b for b in basis if b["id"] == top_winner_id)

    receipt = {
        "ok": True,
        "readonly_audit": True,
        "mutations_performed": 0,
        "surgery_valve_locked": True,
        "model_label": model_label,
        "n_layers": n_layers,
        "basis_ids": b_ids,
        "protected_basis_ids": sorted(prot_set),
        "mean_polysemanticity_entropy_0_to_1": round(sum(poly_list) / max(1, len(poly_list)), 6),
        "mean_theoretical_yield_Y_T": round(sum(r["theoretical_yield_Y_T"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6),
        "mean_leakage_Lambda": round(sum(r["leakage_Lambda"] for r in per_layer_recipes) / max(1, len(per_layer_recipes)), 6),
        "significant_children_p_lt_0_01": sig_p01,
        "total_children": len(b_ids),
        "limiting_reagent_histogram_all_layers": lim_all,
        "limiting_reagent_histogram_floors_30_35": lim_top_floors,
        "top_editable_winner_id": top_winner_id,
        "top_editable_winner_code_digits": list(winner_meta["code_digits"]),
        "basis_selectivity_summary": basis_summary,
        "per_layer_recipes": per_layer_recipes,
    }
    return {"receipt": receipt, "neuron_cohen_d": neuron_cohen_d, "gqa_cohen_d": gqa_cohen_d}


def run_readonly_two_track_microscope_floor_probe(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    forbidden_suites: Optional[Dict[str, Sequence[Dict[str, Any]]]] = None,
    batch_size: int = 32,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """Run strictly read-only Track A (N9 D2 -> D3 -> D4) + Track B (F5.6.7.2 D4 baseline + D5 -> D6 -> D7)
    with No-Buzzword Paraphrase Control, Monotonic poly_H/Lambda Curves, and k=256 Jaccard Mask Overlap."""
    # Baseline F5.6.7.* Depth-4 anchor with the exact same No-Buzzword Paraphrase Control for apples-to-apples comparison!
    f5_d4_basis = build_surgical_branch_basis(track="F5", parent_id="F5.6.7", parent_code_digits=[5, 6, 7], depth=4)
    f5_d4_probes, f5_d4_audit = build_no_buzzword_minimal_pair_pack(f5_d4_basis, tag="f5_d4")
    if forbidden_suites:
        c_chk = NNP.assert_zero_probe_contamination(f5_d4_probes, forbidden_suites, max_jaccard=0.35)
        if not c_chk["ok"]:
            raise ValueError(f"Contamination in f5_d4_probes: {c_chk}")
    f5_d4_bundle = _run_readonly_probe_level(
        model, tokenizer, win_texts, fail_texts, f5_d4_basis, f5_d4_probes,
        model_label=model_label, batch_size=batch_size, n_perm=n_perm, seed=seed,
    )
    f5_d4_mask = select_single_level_top256_mask(f5_d4_bundle)

    # ---------------- TRACK A: N9 Depth 2 -> Depth 3 -> Depth 4 ----------------
    track_a_levels: List[Dict[str, Any]] = []
    cur_parent_id = "N9"
    cur_digits = [9]
    prev_mask: Optional[Dict[int, Set[int]]] = None
    for depth in (2, 3, 4):
        b_lvl = build_surgical_branch_basis(track="N9", parent_id=cur_parent_id, parent_code_digits=cur_digits, depth=depth)
        p_lvl, a_lvl = build_no_buzzword_minimal_pair_pack(b_lvl, tag=f"n9_d{depth}")
        contam = NNP.assert_zero_probe_contamination(p_lvl, forbidden_suites, max_jaccard=0.35) if forbidden_suites else {"ok": True}
        if not contam["ok"]:
            raise ValueError(f"Contamination in Track A N9 depth {depth}: {contam}")
        bund = _run_readonly_probe_level(
            model, tokenizer, win_texts, fail_texts, b_lvl, p_lvl,
            model_label=model_label, batch_size=batch_size, n_perm=n_perm, seed=seed + depth * 17,
        )
        m_cur = select_single_level_top256_mask(bund)
        r = bund["receipt"]
        ov_prev = compute_mask_jaccard_overlap(m_cur, prev_mask) if prev_mask is not None else None
        ov_f5d4 = compute_mask_jaccard_overlap(m_cur, f5_d4_mask)
        track_a_levels.append({
            "track": "Track_A_N9",
            "depth": depth,
            "parent_id": cur_parent_id,
            "paraphrase_control_audit": a_lvl,
            "contamination_check": contam,
            "poly_H": r["mean_polysemanticity_entropy_0_to_1"],
            "mean_Y_T": r["mean_theoretical_yield_Y_T"],
            "mean_leakage_Lambda": r["mean_leakage_Lambda"],
            "significant_children_p_lt_0_01": r["significant_children_p_lt_0_01"],
            "total_children": r["total_children"],
            "limiting_reagent_histogram_all_layers": r["limiting_reagent_histogram_all_layers"],
            "limiting_reagent_histogram_floors_30_35": r["limiting_reagent_histogram_floors_30_35"],
            "top_editable_winner_id": r["top_editable_winner_id"],
            "jaccard_vs_prev_depth": ov_prev,
            "jaccard_vs_f5_depth4_anchor": ov_f5d4,
            "basis_selectivity_summary": r["basis_selectivity_summary"],
        })
        cur_parent_id = str(r["top_editable_winner_id"])
        cur_digits = list(r["top_editable_winner_code_digits"])
        prev_mask = m_cur

    # ---------------- TRACK B: F5.6.7.2 Depth 5 -> Depth 6 -> Depth 7 ----------------
    track_b_levels: List[Dict[str, Any]] = []
    cur_parent_id = "F5.6.7.2"
    cur_digits = [5, 6, 7, 2]
    prev_mask = f5_d4_mask
    prev_poly_h = float(f5_d4_bundle["receipt"]["mean_polysemanticity_entropy_0_to_1"])
    physical_floor_depth: Optional[int] = None
    physical_floor_reason = "still_sharpening_through_depth_7"

    for depth in (5, 6, 7):
        b_lvl = build_surgical_branch_basis(track="F5", parent_id=cur_parent_id, parent_code_digits=cur_digits, depth=depth)
        p_lvl, a_lvl = build_no_buzzword_minimal_pair_pack(b_lvl, tag=f"f5_d{depth}")
        contam = NNP.assert_zero_probe_contamination(p_lvl, forbidden_suites, max_jaccard=0.35) if forbidden_suites else {"ok": True}
        if not contam["ok"]:
            raise ValueError(f"Contamination in Track B F5 depth {depth}: {contam}")
        bund = _run_readonly_probe_level(
            model, tokenizer, win_texts, fail_texts, b_lvl, p_lvl,
            model_label=model_label, batch_size=batch_size, n_perm=n_perm, seed=seed + 100 + depth * 17,
        )
        m_cur = select_single_level_top256_mask(bund)
        r = bund["receipt"]
        poly_cur = float(r["mean_polysemanticity_entropy_0_to_1"])
        sharper_than_prev = bool(poly_cur < prev_poly_h)
        ov_prev = compute_mask_jaccard_overlap(m_cur, prev_mask)
        ov_f5d4 = compute_mask_jaccard_overlap(m_cur, f5_d4_mask)
        if physical_floor_depth is None:
            if (not sharper_than_prev) or int(r["significant_children_p_lt_0_01"]) < 7:
                physical_floor_depth = depth - 1
                physical_floor_reason = (
                    f"Depth {depth} stopped sharpening (poly_H={poly_cur} vs prev={prev_poly_h}, "
                    f"sig={r['significant_children_p_lt_0_01']}/10)"
                )
            elif ov_prev["mean_jaccard_all_layers"] >= 0.90:
                physical_floor_depth = depth - 1
                physical_floor_reason = (
                    f"Depth {depth} hit >=0.90 Jaccard relabel ceiling (Jaccard={ov_prev['mean_jaccard_all_layers']})"
                )
        track_b_levels.append({
            "track": "Track_B_F5_6_7_2",
            "depth": depth,
            "parent_id": cur_parent_id,
            "paraphrase_control_audit": a_lvl,
            "contamination_check": contam,
            "poly_H": poly_cur,
            "delta_poly_H_vs_prev": round(poly_cur - prev_poly_h, 6),
            "sharper_than_prev_depth": sharper_than_prev,
            "mean_Y_T": r["mean_theoretical_yield_Y_T"],
            "mean_leakage_Lambda": r["mean_leakage_Lambda"],
            "significant_children_p_lt_0_01": r["significant_children_p_lt_0_01"],
            "total_children": r["total_children"],
            "limiting_reagent_histogram_all_layers": r["limiting_reagent_histogram_all_layers"],
            "limiting_reagent_histogram_floors_30_35": r["limiting_reagent_histogram_floors_30_35"],
            "top_editable_winner_id": r["top_editable_winner_id"],
            "jaccard_vs_prev_depth": ov_prev,
            "jaccard_vs_f5_depth4_anchor": ov_f5d4,
            "basis_selectivity_summary": r["basis_selectivity_summary"],
        })
        cur_parent_id = str(r["top_editable_winner_id"])
        cur_digits = list(r["top_editable_winner_code_digits"])
        prev_mask = m_cur
        prev_poly_h = poly_cur

    return {
        "ok": True,
        "schema": "helm.qss_v6_3.readonly_n9_f5_microscope_floor/1",
        "readonly_audit": True,
        "mutations_performed": 0,
        "surgery_valve_locked": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_label": model_label,
        "n_perm": int(n_perm),
        "min_possible_p_value": round(1.0 / float(int(n_perm) + 1), 6),
        "f5_depth4_no_buzzword_baseline": {
            "parent_id": "F5.6.7",
            "paraphrase_control_audit": f5_d4_audit,
            "poly_H": f5_d4_bundle["receipt"]["mean_polysemanticity_entropy_0_to_1"],
            "mean_Y_T": f5_d4_bundle["receipt"]["mean_theoretical_yield_Y_T"],
            "mean_leakage_Lambda": f5_d4_bundle["receipt"]["mean_leakage_Lambda"],
            "significant_children_p_lt_0_01": f5_d4_bundle["receipt"]["significant_children_p_lt_0_01"],
            "limiting_reagent_histogram_all_layers": f5_d4_bundle["receipt"]["limiting_reagent_histogram_all_layers"],
            "top_editable_winner_id": f5_d4_bundle["receipt"]["top_editable_winner_id"],
        },
        "track_a_n9_depth2_to_depth4": track_a_levels,
        "track_b_f5_6_7_2_depth5_to_depth7": track_b_levels,
        "empirical_physical_floor_summary": {
            "detected_physical_floor_depth": physical_floor_depth if physical_floor_depth is not None else 7,
            "reason": physical_floor_reason,
            "n9_poly_H_curve": [x["poly_H"] for x in track_a_levels],
            "f5_poly_H_curve_d4_to_d7": [f5_d4_bundle["receipt"]["mean_polysemanticity_entropy_0_to_1"]] + [x["poly_H"] for x in track_b_levels],
        },
    }
