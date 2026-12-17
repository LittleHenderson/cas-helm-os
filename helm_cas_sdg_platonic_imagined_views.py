"""helm_cas_sdg_platonic_imagined_views.py -- Track 1B (Wave R7, Upgrade #3):
Platonic Imagined-Observer Scene Views for HELM's 40-Element CAS SDG Matrix.

Replaces simple paraphrase probes with vivid, embodied, multi-vantage observer scenes
(inspired by LeCun & Balestriero Platonic imagined-view invariance) while preserving:
  - 0 CAS symbols and 0 buzzwords in prompts
  - max_disc_vs_heldout_wording_jaccard < 0.15
  - invalid_dsl_count == 0 via canonical CAS compiler
  - Strict Gate R7 comparison against Wave R5 Test 3 (rho=0.335664) & Wave R4 Part 4A (cos_mlp=0.027523, cos_head=0.060760).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

import helm_cas_sdg_40_elements_probe as E40
import helm_cas_sdg_math_ops_probe as R1

WAVE_R7_SCHEMA = "helm.whole_brain_cas.wave_r7_platonic_imagined_views/1"

WAVE_R5_BASELINE_LACUNARITY_RHO = 0.335664
WAVE_R5_BASELINE_LACUNARITY_P = 0.146853
WAVE_R4_BASELINE_MLP_COS = 0.027523
WAVE_R4_BASELINE_HEAD_COS = 0.060760

# Concrete embodied world-vantage backdrops (strictly distinct vocabulary between Discovery & Held-Out!)
_DISC_VANTAGES: Dict[str, Tuple[str, ...]] = {
    "A": ("inside a cedar council chamber at dawn", "beside an old courthouse gallery rail", "along a stone monastery cloister"),
    "B": ("across a draftsperson's backlit glass desk", "behind an observatory instrument console", "over a chalkboard ledger table"),
    "C": ("beneath warm amber theater footlights", "standing on a studio gallery parquet floor", "watching rain streak a conservatory window"),
    "D": ("alongside a humming turbine workshop bench", "at a brass hydraulic manifold station", "under steel shipyard gantry lamps"),
}

_HELD_VANTAGES: Dict[str, Tuple[str, ...]] = {
    "A": ("amid a quiet harbor watchtower balcony", "across a mountain chapel timber porch", "near a brick civic hall courtyard"),
    "B": ("before a surveyor's map cabinet shelf", "around a laboratory oscilloscope rack", "beside an archivist's microfilm reader"),
    "C": ("inside a lantern-lit conservatory greenhouse", "under twilight patio string bulbs", "near a cello luthier's varnishing nook"),
    "D": ("beside a diesel locomotive inspection pit", "around a foundry furnace catwalk", "over a maritime winch deck"),
}

# Concrete sensory observer actions per noetic column 1..10 (strictly disjoint words between Discovery vs Held-Out!)
_DISC_NOETIC_SCENES: Dict[int, str] = {
    1: "an observer pauses silently to witness every subtle detail unfolding around",
    2: "an attendee leans forward eagerly embracing the promising momentum rising through",
    3: "a sentinel steps backward sharply refusing a dangerous hazard creeping into",
    4: "a conductor feels steady surging drive channeling raw momentum across",
    5: "a listener absorbs incoming signals quietly gathering fragile nuances from",
    6: "a craftsperson arranges distinct modular pieces into a crisp balanced layout across",
    7: "a metronome marks repeating rhythmic cycles pulsing smoothly throughout",
    8: "an inspector traces how one deliberate lever press triggers a downstream shift across",
    9: "a spectator beholds the finished visible outcome shimmering clearly upon",
    10: "a designer sketches bold sweeping proportions framing the grand horizon of",
}

_HELD_NOETIC_SCENES: Dict[int, str] = {
    1: "someone watches calmly with undivided gaze noticing tiny shifts occurring near",
    2: "a visitor welcomes the bright uplifting opportunity blossoming inside",
    3: "a guardian blocks an unsafe flaw immediately halting destructive trouble around",
    4: "an operator channels fierce focused stamina propelling heavy progress along",
    5: "a caretaker receives delicate impressions patiently welcoming quiet cues inside",
    6: "an artisan fits separate crisp components with harmonious proportions along",
    7: "a pendulum swings through recurring timed waves echoing steadily inside",
    8: "a mechanic verifies which turning gear directly drives the resulting motion near",
    9: "a witness views the completed tangible result shining vividly across",
    10: "an architect drafts soaring majestic contours spanning the wide vista of",
}

_WORLD_DISC_FOCUS: Dict[str, str] = {
    "A": "shared ethical duty and spoken oath",
    "B": "precise symbolic proof and checked records",
    "C": "vivid tonal mood and heartfelt resonance",
    "D": "solid moving hardware and measurable output",
}

_WORLD_HELD_FOCUS: Dict[str, str] = {
    "A": "civic fairness and honest stewardship",
    "B": "rigorous factual ledger and clear deduction",
    "C": "expressive visual grace and genuine warmth",
    "D": "working physical machinery and live throughput",
}

_FORBIDDEN_SYMBOLS_RE = re.compile(
    r"(\^[0-9]|[A-D][1-9]0?\b|F[1-7]\b|\|[TAfE]\b|->|\bCJT\b|\bCMB\b|\bCOB\b|\bNoetic\b|\bLacunarity\b|\bPlatonic\b|\bFWSP\b|\bQSS\b|\bRPM\b)",
    re.IGNORECASE,
)


def _content_word_set(text: str) -> set:
    stop = {"a", "an", "the", "of", "in", "on", "at", "to", "for", "and", "or", "with", "from", "by", "as", "is", "are", "into", "over", "near"}
    toks = re.findall(r"[a-z]{3,}", str(text or "").lower())
    return {t for t in toks if t not in stop}


def _jaccard(a: str, b: str) -> float:
    sa, sb = _content_word_set(a), _content_word_set(b)
    if not sa or not sb:
        return 0.0
    return float(len(sa & sb)) / float(len(sa | sb))


def build_platonic_imagined_scene_40elem_pack(
    *,
    tag: str = "wave_r7_imagined_views",
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Build 40-Element Platonic Imagined-Observer Scene View probes (3 Discovery + 3 Held-Out views per element = 240 items).
    Returns (basis_40, probe_items, purity_audit)."""
    basis_40 = E40.build_40_element_matrix_basis()
    probes: List[Dict[str, Any]] = []
    symbol_violations: List[str] = []
    jacc_scores: List[float] = []

    for elem in basis_40:
        eid = str(elem["id"])
        world = str(elem["world"])
        ncol = int(elem["noetic_col"])
        dsl = str(elem["cas_dsl"])

        disc_views = _DISC_VANTAGES[world]
        held_views = _HELD_VANTAGES[world]
        disc_prompts: List[str] = []
        held_prompts: List[str] = []

        for vi in range(3):
            dp = (
                f"Picture yourself {disc_views[vi]}: {_DISC_NOETIC_SCENES[ncol]} "
                f"{_WORLD_DISC_FOCUS[world]}."
            )
            hp = (
                f"Imagine standing {held_views[vi]}: {_HELD_NOETIC_SCENES[ncol]} "
                f"{_WORLD_HELD_FOCUS[world]}."
            )
            if _FORBIDDEN_SYMBOLS_RE.search(dp):
                symbol_violations.append(f"{eid}:disc:{vi}")
            if _FORBIDDEN_SYMBOLS_RE.search(hp):
                symbol_violations.append(f"{eid}:held:{vi}")
            disc_prompts.append(dp)
            held_prompts.append(hp)
            probes.append({
                "id": f"{tag}_{eid}_disc_{vi}",
                "basis_id": eid,
                "split": "discovery",
                "view_idx": vi,
                "cas_dsl": dsl,
                "world": world,
                "noetic_col": ncol,
                "prompt": dp,
            })
            probes.append({
                "id": f"{tag}_{eid}_held_{vi}",
                "basis_id": eid,
                "split": "heldout",
                "view_idx": vi,
                "cas_dsl": dsl,
                "world": world,
                "noetic_col": ncol,
                "prompt": hp,
            })

        for dp in disc_prompts:
            for hp in held_prompts:
                jacc_scores.append(_jaccard(dp, hp))

    dsl_audit = R1.validate_cas_dsl_batch([b["cas_dsl"] for b in basis_40])
    max_jacc = round(max(jacc_scores) if jacc_scores else 0.0, 6)
    mean_jacc = round(float(np.mean(jacc_scores)) if jacc_scores else 0.0, 6)

    purity = {
        "tag": tag,
        "elements_count": len(basis_40),
        "total_scene_views": len(probes),
        "symbol_and_buzzword_violations": symbol_violations,
        "zero_symbol_violations": (len(symbol_violations) == 0),
        "max_disc_vs_heldout_wording_jaccard": max_jacc,
        "mean_disc_vs_heldout_wording_jaccard": mean_jacc,
        "jaccard_under_0_15": (max_jacc < 0.15),
        "cas_compiler_audit": dsl_audit,
        "invalid_dsl_count": int(dsl_audit.get("invalid_dsl_count", 0)),
        "all_purity_checks_passed": bool(
            len(symbol_violations) == 0 and max_jacc < 0.15 and int(dsl_audit.get("invalid_dsl_count", 1)) == 0
        ),
    }
    return basis_40, probes, purity


def evaluate_wave_r7_gate(
    *,
    lacunarity_rho: float,
    lacunarity_perm_p: float,
    r4_mlp_cos: float,
    r4_mlp_perm_p: float,
    r4_head_cos: float,
    r4_head_perm_p: float,
    exact_zero_weight_change_verified: bool,
    purity_audit: Dict[str, Any],
) -> Dict[str, Any]:
    """Strict falsifiable Go/No-Go Gate R7 comparing Platonic Imagined-Scene probes against Wave R5 Test 3 & Wave R4 Part 4A."""
    lac_passed = bool(float(lacunarity_rho) > 0.50 and float(lacunarity_perm_p) < 0.05)
    mlp_ratio = round(float(r4_mlp_cos) / max(1e-8, WAVE_R4_BASELINE_MLP_COS), 4)
    head_ratio = round(float(r4_head_cos) / max(1e-8, WAVE_R4_BASELINE_HEAD_COS), 4)
    r4_mlp_boosted = bool(mlp_ratio >= 1.5 and float(r4_mlp_perm_p) < 0.01)
    r4_head_boosted = bool(head_ratio >= 1.5 and float(r4_head_perm_p) < 0.01)
    r4_passed = bool(r4_mlp_boosted or r4_head_boosted)
    purity_ok = bool(purity_audit.get("all_purity_checks_passed", False))
    passed = bool((lac_passed or r4_passed) and bool(exact_zero_weight_change_verified) and purity_ok)

    return {
        "gate_name": "GATE_R7_PLATONIC_IMAGINED_VIEWS",
        "passed": passed,
        "verdict": "VALIDATED" if passed else "NOT_LICENSED",
        "lacunarity_rho": round(float(lacunarity_rho), 6),
        "lacunarity_perm_p": round(float(lacunarity_perm_p), 6),
        "lacunarity_baseline_rho": WAVE_R5_BASELINE_LACUNARITY_RHO,
        "lacunarity_delta_rho": round(float(lacunarity_rho) - WAVE_R5_BASELINE_LACUNARITY_RHO, 6),
        "lacunarity_bar_met": lac_passed,
        "r4_mlp_cos": round(float(r4_mlp_cos), 6),
        "r4_mlp_perm_p": round(float(r4_mlp_perm_p), 6),
        "r4_mlp_lift_ratio_vs_baseline": mlp_ratio,
        "r4_head_cos": round(float(r4_head_cos), 6),
        "r4_head_perm_p": round(float(r4_head_perm_p), 6),
        "r4_head_lift_ratio_vs_baseline": head_ratio,
        "r4_1_5x_boost_bar_met": r4_passed,
        "purity_and_zero_edit_ok": bool(purity_ok and exact_zero_weight_change_verified),
        "adopt_in_v6_8_and_track3": passed,
    }
