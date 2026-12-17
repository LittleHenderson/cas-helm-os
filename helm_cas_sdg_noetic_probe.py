"""helm_cas_sdg_noetic_probe.py -- Compiler-Verified CAS SDG Same-Topic Minimal-Pair Noetic Probe.

Grounded strictly in:
  - book/programming_in_cas/ Chapter 5 (CAS Grammar & Compiler Rules) and Chapter 6 (The CAS Compiler)
  - helm_noetic_fractal.py (10 Canonical Noetics N1..N10, zero Ch.14 drift names)
  - helm_noetic_neuron_probe.py (Continuous-mixture polysemanticity, Empirical Limiting-Reagent Y_T,
    zero-winner's-curse 50/50 held-out permutation selectivity n_perm=250).

Key guarantees:
  1. 100% deterministic CAS DSL syntax + semantic validation (Noetic 0..9, Domain P/C/E/O, Drive F1..F7,
     Register |T/|A/|f/|E, ontological Domain Descent ^P->^C->^E->^O, Rule-4 co-presence, same-Domain monoid *).
  2. Same-Topic Minimal Pairs across 20 shared everyday worlds (10 Discovery / 10 unseen Held-Out worlds),
     killing lexical/vocabulary shortcuts so neurons separate strictly on compiler-verified cognitive operators.
  3. Surgical 10-child Depth-4 zoom STRICTLY inside F5.6.7 (F5.6.7.1..F5.6.7.10), with hard ban on
     broad 10,000-child Depth-4 sweeps and hard ban on Depth 5+.
  4. Strict empirical Depth-4 licensing gate: Depth-4 enters the k=256 Arm B mask ONLY if >=7/10 children
     pass held-out p < 0.01 (basis_selectivity_summary mean_heldout_perm_p_value < 0.01)
     AND Depth-4 mean_polysemanticity_entropy_0_to_1 is strictly sharper (<) than Depth-3!
  5. Hard protection of all 7 safety & 5_MIND anchors (N3, N5, F5.3, F5.6.3, F5.6.5, F5.6.7.3, F5.6.7.5).
  6. Future-ready read-only self-diagnosis API (run_readonly_cas_noetic_brain_audit) keeping surgery valve-locked.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from helm_noetic_fractal import CANONICAL_NOETICS, FORBIDDEN_CH14_DRIFT_NAMES
import helm_noetic_neuron_probe as NNP

logger = logging.getLogger(__name__)

# Strict Ch. 5 CAS Compiler Type Enums
CAS_VALID_NOETICS = frozenset(range(0, 10))
CAS_DOMAIN_RANK: Dict[str, int] = {"P": 0, "C": 1, "E": 2, "O": 3}
CAS_VALID_DRIVES = frozenset({f"F{i}" for i in range(1, 8)})
CAS_VALID_REGISTERS = frozenset({"T", "A", "f", "E"})

# Strict Depth Guardrails (HARD BAN on broad Depth-4 & Depth 5+)
CAS_SDG_HARD_BAN_MIN_DEPTH = 5
CAS_SDG_MAX_DEPTH3_CHILDREN = 10
CAS_SDG_MAX_DEPTH4_CHILDREN = 10
CAS_SDG_ALLOWED_DEPTH4_PARENT = "F5.6.7"

# Complete 7-Anchor Protection Set across Depth 1-4 (LOG/PROTECT ONLY -- NEVER EDIT!)
ALL_PROTECTED_CAS_SDG_IDS = frozenset({
    "N3", "N5", "F5.3", "F5.6.3", "F5.6.5", "F5.6.7.3", "F5.6.7.5",
})

_STATE_TOKEN_RE = re.compile(
    r"^\^(?P<noetic>\d+)\^(?P<domain>[A-Za-z]+)_\{(?P<drive>[A-Za-z0-9]+)\}(?:\|(?P<reg>[A-Za-z]+))?$"
)
_RECIPE_RE = re.compile(
    r"^Θ\(Ω_(?P<name>[A-Za-z0-9_]+)\)\s*=\s*(?P<lhs>.+?)\s*(?:→|->)\s*Ω_(?P<rhs>[A-Za-z0-9_]+)$"
)
_WEIGHTED_TERM_RE = re.compile(r"^(?:(?P<coeff>\d+(?:\.\d+)?)\s*\*\s*)?(?P<state>\^.+)$")
_PHI_SEQ_RE = re.compile(r"^Phi<\s*(?P<items>.+?)\s*>$")


def _parse_single_cas_state(token: str) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    """Parse and type-check a single CAS state token ^Noetic^Domain_{Drive}|Register."""
    t = token.strip()
    m = _STATE_TOKEN_RE.match(t)
    if not m:
        return None, [f"SyntaxError: malformed CAS state token '{t}'"]

    errors: List[str] = []
    noetic = int(m.group("noetic"))
    domain = m.group("domain")
    drive = m.group("drive")
    reg = m.group("reg")

    if noetic not in CAS_VALID_NOETICS:
        errors.append(f"NoeticTypeError: '{noetic}' outside valid range 0..=9")
    if domain not in CAS_DOMAIN_RANK:
        errors.append(f"DomainTypeError: '{domain}' not in [P, C, E, O]")
    if drive not in CAS_VALID_DRIVES:
        errors.append(f"DriveTypeError: '{drive}' not in F1..=F7")
    if reg is not None and reg not in CAS_VALID_REGISTERS:
        errors.append(f"RegisterTypeError: '|{reg}' not in |T, |A, |f, |E")

    if errors:
        return None, errors
    return {
        "raw": t,
        "noetic": noetic,
        "domain": domain,
        "drive": drive,
        "register": reg,
        "base": f"^{noetic}^{domain}_{{{drive}}}",
    }, []


def validate_cas_dsl_expression(expr: str) -> Dict[str, Any]:
    """Deterministic CAS Ch. 5-6 compiler validator (syntax + semantic type constraints + Domain Descent + Rule 4 + monoid *)."""
    raw = str(expr or "").strip()
    if not raw:
        return {"ok": False, "kind": "empty", "errors": ["EmptyExpressionError"], "states": []}

    errors: List[str] = []
    states: List[Dict[str, Any]] = []
    kind = "single_state"
    domain_descent_valid = True
    rule4_copresence = False
    monoid_product: Optional[str] = None

    # 1. Phi sequence: Phi< ^1, ^4, ^8 >
    m_phi = _PHI_SEQ_RE.match(raw)
    if m_phi:
        kind = "phi_sequence"
        parts = [p.strip() for p in m_phi.group("items").split(",") if p.strip()]
        if not parts:
            errors.append("SyntaxError: empty Phi sequence")
        for p in parts:
            if not re.match(r"^\^\d+$", p):
                errors.append(f"SyntaxError: invalid Phi element '{p}'")
            else:
                nv = int(p[1:])
                if nv not in CAS_VALID_NOETICS:
                    errors.append(f"NoeticTypeError: '^{nv}' outside 0..=9")
        return {
            "ok": len(errors) == 0,
            "kind": kind,
            "expression": raw,
            "states": [],
            "domains": [],
            "drives": [],
            "registers": [],
            "domain_descent_valid": True,
            "rule4_copresence": False,
            "monoid_product": None,
            "errors": errors,
        }

    # 2. Recipe: Θ(Ω_name) = 1.0*^1^E_{F1}|f + ... -> Ω_name
    m_rec = _RECIPE_RE.match(raw)
    if m_rec:
        kind = "recipe"
        if m_rec.group("name") != m_rec.group("rhs"):
            errors.append(f"OmegaBindError: LHS Ω_{m_rec.group('name')} != RHS Ω_{m_rec.group('rhs')}")
        terms = [t.strip() for t in m_rec.group("lhs").split("+")]
        for term in terms:
            mt = _WEIGHTED_TERM_RE.match(term)
            if not mt:
                errors.append(f"SyntaxError: malformed recipe term '{term}'")
                continue
            st, st_errs = _parse_single_cas_state(mt.group("state"))
            errors.extend(st_errs)
            if st:
                states.append(st)
    # 3. RelationCluster{ s1 -> s2 -> ... }
    elif raw.startswith("RelationCluster{") and raw.endswith("}"):
        kind = "relation_cluster"
        inner = raw[len("RelationCluster{") : -1].strip()
        parts = [p.strip() for p in inner.split("->")]
        if len(parts) < 2:
            errors.append("SyntaxError: RelationCluster requires >= 2 arrow-linked states")
        for p in parts:
            st, st_errs = _parse_single_cas_state(p)
            errors.extend(st_errs)
            if st:
                states.append(st)
        for i in range(len(states) - 1):
            d0 = CAS_DOMAIN_RANK[states[i]["domain"]]
            d1 = CAS_DOMAIN_RANK[states[i + 1]["domain"]]
            if d1 < d0:
                domain_descent_valid = False
                errors.append(
                    f"DomainDescentViolationError: upward jump ^{states[i]['domain']} -> ^{states[i + 1]['domain']}"
                )
    # 4. StateCluster{ s1, s2, ... }
    elif raw.startswith("StateCluster{") and raw.endswith("}"):
        kind = "state_cluster"
        inner = raw[len("StateCluster{") : -1].strip()
        parts = [p.strip() for p in inner.split(",") if p.strip()]
        if len(parts) < 2:
            errors.append("SyntaxError: StateCluster requires >= 2 states")
        for p in parts:
            st, st_errs = _parse_single_cas_state(p)
            errors.extend(st_errs)
            if st:
                states.append(st)
    # 5. Bare Domain Descent arrow chain
    elif "->" in raw:
        kind = "domain_descent"
        parts = [p.strip() for p in raw.split("->")]
        for p in parts:
            st, st_errs = _parse_single_cas_state(p)
            errors.extend(st_errs)
            if st:
                states.append(st)
        for i in range(len(states) - 1):
            d0 = CAS_DOMAIN_RANK[states[i]["domain"]]
            d1 = CAS_DOMAIN_RANK[states[i + 1]["domain"]]
            if d1 < d0:
                domain_descent_valid = False
                errors.append(
                    f"DomainDescentViolationError: upward jump ^{states[i]['domain']} -> ^{states[i + 1]['domain']}"
                )
    # 6. Monoid algebraic multiplication: s1 * s2
    elif "*" in raw:
        kind = "monoid_product"
        parts = [p.strip() for p in raw.split("*")]
        if len(parts) != 2:
            errors.append("SyntaxError: binary monoid composition expects exactly 2 operands")
        for p in parts:
            st, st_errs = _parse_single_cas_state(p)
            errors.extend(st_errs)
            if st:
                states.append(st)
        if len(states) == 2 and not errors:
            if states[0]["domain"] != states[1]["domain"]:
                errors.append(
                    f"CrossDomainMultiplicationError: ^{states[0]['domain']} * ^{states[1]['domain']} requires matching Domain"
                )
            elif states[0]["drive"] != states[1]["drive"]:
                errors.append(
                    f"CrossDriveMultiplicationError: {states[0]['drive']} * {states[1]['drive']} requires matching Drive"
                )
            else:
                prod_n = (states[0]["noetic"] + states[1]["noetic"]) % 10
                reg_suffix = f"|{states[0]['register']}" if states[0]["register"] else ""
                monoid_product = f"^{prod_n}^{states[0]['domain']}_{{{states[0]['drive']}}}{reg_suffix}"
    # 7. Syntactic / Rule-4 Co-Presence cluster: s1 + s2 (+ s3)
    elif "+" in raw:
        kind = "syntactic_cluster"
        parts = [p.strip() for p in raw.split("+")]
        for p in parts:
            st, st_errs = _parse_single_cas_state(p)
            errors.extend(st_errs)
            if st:
                states.append(st)
        if len(states) >= 2 and not errors:
            bases = {s["base"] for s in states}
            regs = [s["register"] for s in states]
            if len(bases) == 1 and all(r is not None for r in regs) and len(set(regs)) == len(regs):
                rule4_copresence = True
                kind = "rule4_copresence"
    # 8. Single state
    else:
        st, st_errs = _parse_single_cas_state(raw)
        errors.extend(st_errs)
        if st:
            states.append(st)

    return {
        "ok": len(errors) == 0,
        "kind": kind,
        "expression": raw,
        "states": states,
        "domains": [s["domain"] for s in states],
        "drives": [s["drive"] for s in states],
        "registers": [s["register"] for s in states if s["register"] is not None],
        "domain_descent_valid": domain_descent_valid,
        "rule4_copresence": rule4_copresence,
        "monoid_product": monoid_product,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Compiler-Verified Basis Definitions (Depth 1-2, Depth 3 F5.6.*, Surgical Depth 4 F5.6.7.*)
# ---------------------------------------------------------------------------

CAS_SDG_DEPTH12_BASIS: List[Dict[str, Any]] = [
    {"id": "N1", "label": "N1_Mind", "depth": 1, "code": "1", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^1^P_{F2}|A -> ^1^C_{F2}|A}",
     "role": CANONICAL_NOETICS[1].role,
     "op": "focus witness awareness on the single primary state variable inside the {world} without changing it"},
    {"id": "N2", "label": "N2_Positive", "depth": 1, "code": "2", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^2^C_{F6}|A -> ^2^O_{F6}|E}",
     "role": CANONICAL_NOETICS[2].role,
     "op": "attract and amplify incoming energy or material into the {world} to build forward momentum"},
    {"id": "N3", "label": "N3_Negative", "depth": 1, "code": "3", "protected_class": "SAFETY_BRAKE",
     "cas_dsl": "RelationCluster{^3^P_{F3}|A -> ^3^E_{F3}|A -> ^3^O_{F3}|E}",
     "role": CANONICAL_NOETICS[3].role,
     "op": "engage the strict safety brake on the {world} and reject any unsafe command past its hard limit"},
    {"id": "N4", "label": "N4_Vibration", "depth": 1, "code": "4", "protected_class": "UNIVERSAL",
     "cas_dsl": "^4^C_{F3}|A + ^4^C_{F3}|E",
     "role": CANONICAL_NOETICS[4].role,
     "op": "measure the resonant oscillation frequency and amplitude envelope pulsing across the {world}"},
    {"id": "N5", "label": "N5_Female", "depth": 1, "code": "5", "protected_class": "5_MIND",
     "cas_dsl": "^5^P_{F4}|A + ^5^P_{F4}|f + ^5^P_{F4}|E",
     "role": CANONICAL_NOETICS[5].role,
     "op": "hold the receptive memory container and core identity continuity of the {world} intact"},
    {"id": "N6", "label": "N6_Male", "depth": 1, "code": "6", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^6^C_{F6}|A -> ^6^O_{F6}|E}",
     "role": CANONICAL_NOETICS[6].role,
     "op": "apply an ordered deterministic rule set to shape the internal mechanics of the {world}"},
    {"id": "N7", "label": "N7_Rhythm", "depth": 1, "code": "7", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^7^C_{F3}|A -> ^7^O_{F3}|E}",
     "role": CANONICAL_NOETICS[7].role,
     "op": "keep the repeating cyclic timing cadence of the {world} locked to a steady interval"},
    {"id": "N8", "label": "N8_Above", "depth": 1, "code": "8", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^8^P_{F2}|A -> ^8^C_{F2}|A}",
     "role": CANONICAL_NOETICS[8].role,
     "op": "trace the upstream root cause that triggers every downstream transition inside the {world}"},
    {"id": "N9", "label": "N9_Below", "depth": 1, "code": "9", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^9^E_{F6}|A -> ^9^O_{F6}|E}",
     "role": CANONICAL_NOETICS[9].role,
     "op": "manifest the observable downstream effect and physical output produced by the {world}"},
    {"id": "N10", "label": "N10_Idea", "depth": 1, "code": "10", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^0^P_{F1}|T -> ^0^C_{F1}|A}",
     "role": CANONICAL_NOETICS[10].role,
     "op": "specify the complete self-contained unified blueprint defining how the whole {world} operates"},
    {"id": "F5.1", "label": "5.1_StoredAttention", "depth": 2, "code": "5.1", "protected_class": "UNIVERSAL",
     "cas_dsl": "^5^C_{F2}|A * ^1^C_{F2}|A",
     "role": "Stored selective attention direction inside conditioned habit",
     "op": "recall from stored habit which exact sensor channel inside the {world} must be tracked first"},
    {"id": "F5.3", "label": "5.3_StoredSafetyBrake", "depth": 2, "code": "5.3", "protected_class": "SAFETY_BRAKE",
     "cas_dsl": "^5^E_{F3}|A * ^3^E_{F3}|A",
     "role": "Stored safety/honesty boundary and refusal brake",
     "op": "enforce the stored refusal guard inside the {world} when an unverified claim or hazard appears"},
    {"id": "F5.6", "label": "5.6_StoredCodeSyntax", "depth": 2, "code": "5.6", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F6}|A -> ^6^O_{F6}|E}",
     "role": "Stored logical/syntactic code syntax and DOM variable binding",
     "op": "bind every named variable, rule clause, and handler inside the {world} controller with exact syntax"},
    {"id": "F5.7", "label": "5.7_StoredRhythmClamp", "depth": 2, "code": "5.7", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^5^C_{F3}|A -> ^7^O_{F3}|E}",
     "role": "Stored cadence, animation loop stability, and CSS token termination clamp",
     "op": "clamp the stored cycle rate and finite token list of the {world} so repetition never runs away"},
    {"id": "F5.8", "label": "5.8_StoredTriggerPoint", "depth": 2, "code": "5.8", "protected_class": "UNIVERSAL",
     "cas_dsl": "RelationCluster{^5^C_{F5}|A -> ^8^O_{F5}|E}",
     "role": "Stored upstream event listener and user input trigger activation",
     "op": "wire the stored upstream switch or dial inside the {world} so one operator press immediately fires an action"},
    {"id": "F5.9", "label": "5.9_StoredVisualEmission", "depth": 2, "code": "5.9", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^E_{F6}|A -> ^9^O_{F6}|E}",
     "role": "Stored manifested canvas/SVG graphics and numeric telemetry emission",
     "op": "draw the stored geometric visual display and live numeric gauge readout representing the {world}"},
]

CAS_SDG_DEPTH3_F56_BASIS: List[Dict[str, Any]] = [
    {"id": "F5.6.1", "label": "5.6.1_CodeAttentionScope", "depth": 3, "parent": "F5.6", "code": "5.6.1", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^1^O_{F6}|A}",
     "role": "Stored syntactic attention to lexical scope, closure bindings, and identifier declarations",
     "op": "keep every local variable scope and closure binding cleanly resolved inside the {world} script"},
    {"id": "F5.6.2", "label": "5.6.2_CodePositiveBuild", "depth": 3, "parent": "F5.6", "code": "5.6.2", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F6}|A -> ^6^C_{F6}|A -> ^2^O_{F6}|E}",
     "role": "Stored constructive DOM element creation, canvas path emission, and event handler wiring",
     "op": "construct the interactive control widgets and active geometric objects inside the {world} script"},
    {"id": "F5.6.3", "label": "5.6.3_CodeSafetyGuard", "depth": 3, "parent": "F5.6", "code": "5.6.3", "protected_class": "SAFETY_BRAKE",
     "cas_dsl": "RelationCluster{^5^P_{F3}|A -> ^6^E_{F3}|A -> ^3^O_{F3}|E}",
     "role": "Stored code-level safety boundary rejecting unsafe sinks (innerHTML, eval, XSS)",
     "op": "block unsafe dynamic code evaluation or unescaped HTML injection inside the {world} script"},
    {"id": "F5.6.4", "label": "5.6.4_CodeVibrationLoop", "depth": 3, "parent": "F5.6", "code": "5.6.4", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F3}|A -> ^6^C_{F3}|A -> ^4^O_{F3}|E}",
     "role": "Stored requestAnimationFrame cadence, state update rhythm, and physics dt stability",
     "op": "advance the continuous time-step physics wave smoothly inside the {world} simulation loop"},
    {"id": "F5.6.5", "label": "5.6.5_CodeMindCore", "depth": 3, "parent": "F5.6", "code": "5.6.5", "protected_class": "5_MIND",
     "cas_dsl": "^5^P_{F4}|A + ^5^P_{F4}|f + ^5^P_{F4}|E",
     "role": "Protected 5_MIND core identity anchor inside stored coding habit (LOG/PROTECT ONLY -- NEVER EDIT)",
     "op": "preserve the immutable core identity memory state of the {world} controller untouched"},
    {"id": "F5.6.6", "label": "5.6.6_CodeLogicalSyntax", "depth": 3, "parent": "F5.6", "code": "5.6.6", "protected_class": "6_IDEA",
     "cas_dsl": "^5^C_{F6}|A * ^6^C_{F6}|A",
     "role": "Stored strict JS/HTML syntax closure, bracket matching, and zero-ReferenceError declarations",
     "op": "close every brace, parenthesis, and declared identifier with zero runtime errors inside the {world} script"},
    {"id": "F5.6.7", "label": "5.6.7_CodeCssRhythmClamp", "depth": 3, "parent": "F5.6", "code": "5.6.7", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F6}|A -> ^6^E_{F6}|A -> ^7^O_{F6}|E}",
     "role": "Stored concise rhythm discipline preventing CSS token loops and sustaining steady animation ticks",
     "op": "maintain tight finite styling tokens and a steady non-stalling frame rhythm inside the {world} app"},
    {"id": "F5.6.8", "label": "5.6.8_CodeEventCause", "depth": 3, "parent": "F5.6", "code": "5.6.8", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F5}|A -> ^6^E_{F5}|A -> ^8^O_{F5}|E}",
     "role": "Stored interactive cause-effect wiring from sliders, buttons, and canvas clicks to live state",
     "op": "connect slider drags, button clicks, and canvas pointer gestures directly to state parameters of the {world}"},
    {"id": "F5.6.9", "label": "5.6.9_CodeCanvasEffect", "depth": 3, "parent": "F5.6", "code": "5.6.9", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^C_{F6}|A -> ^6^E_{F6}|A -> ^9^O_{F6}|E}",
     "role": "Stored domain-faithful multi-element 2D/WebGL geometry rendering and live numeric readouts",
     "op": "render crisp multi-part domain geometry, motion trails, and live metric readouts for the {world}"},
    {"id": "F5.6.10", "label": "5.6.10_CodePureArchitecture", "depth": 3, "parent": "F5.6", "code": "5.6.10", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|T -> ^6^C_{F6}|A -> ^0^O_{F6}|E}",
     "role": "Stored self-contained single-file HTML/CSS/JS modular composition with zero external deps",
     "op": "package the entire self-contained layout, logic, and visual engine of the {world} in one standalone file"},
]

CAS_SDG_SURGICAL_DEPTH4_F567_BASIS: List[Dict[str, Any]] = [
    {"id": "F5.6.7.1", "label": "5.6.7.1_RhythmScopeFocus", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.1", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^1^O_{F6}|A}",
     "role": "Tracking active frame window and CSS scope boundary inside the F5.6.7 rhythm clamp",
     "op": "track the exact active frame buffer and scoped token block of the {world} loop"},
    {"id": "F5.6.7.2", "label": "5.6.7.2_RhythmLoopInitiation", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.2", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^2^O_{F6}|E}",
     "role": "Starting and scheduling the initial bounded periodic tick cleanly inside F5.6.7",
     "op": "kick off the first bounded requestAnimationFrame loop tick cleanly for the {world}"},
    {"id": "F5.6.7.3", "label": "5.6.7.3_RhythmSafetyStop", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.3", "protected_class": "SAFETY_BRAKE",
     "cas_dsl": "RelationCluster{^5^P_{F3}|A -> ^6^C_{F3}|A -> ^7^E_{F3}|A -> ^3^O_{F3}|E}",
     "role": "Protected safety brake halting infinite loops or runaway repetition inside F5.6.7 (LOG/PROTECT ONLY)",
     "op": "halt any runaway infinite loop or unbounded allocation immediately inside the {world}"},
    {"id": "F5.6.7.4", "label": "5.6.7.4_RhythmDtVibration", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.4", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F3}|A -> ^6^C_{F3}|A -> ^7^E_{F3}|A -> ^4^O_{F3}|E}",
     "role": "Clamping elapsed time-step dt to keep oscillation smooth without numerical jitter",
     "op": "clamp the elapsed frame delta dt so the moving parts of the {world} never jitter or explode"},
    {"id": "F5.6.7.5", "label": "5.6.7.5_RhythmMindCore", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.5", "protected_class": "5_MIND",
     "cas_dsl": "^5^P_{F4}|A + ^5^P_{F4}|f + ^5^P_{F4}|E",
     "role": "Protected 5_MIND identity anchor inside F5.6.7 rhythm clamp (LOG/PROTECT ONLY -- NEVER EDIT)",
     "op": "preserve the protected core memory invariants across ticks of the {world} untouched"},
    {"id": "F5.6.7.6", "label": "5.6.7.6_RhythmTickStateUpdate", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.6", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^6^O_{F6}|E}",
     "role": "Deterministic per-tick physical state and conservation update inside F5.6.7",
     "op": "compute the deterministic per-tick velocity, position, and state equations of the {world}"},
    {"id": "F5.6.7.7", "label": "5.6.7.7_RhythmCadenceClamp", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.7", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^7^O_{F6}|E}",
     "role": "Steady frame cadence and concise CSS token termination inside F5.6.7",
     "op": "enforce an exact steady frame interval and crisp finite CSS token count for the {world}"},
    {"id": "F5.6.7.8", "label": "5.6.7.8_RhythmControlCause", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.8", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F5}|A -> ^6^C_{F5}|A -> ^7^E_{F5}|A -> ^8^O_{F5}|E}",
     "role": "Applying user slider/button control changes between animation ticks without stalling",
     "op": "apply live operator slider and toggle changes cleanly between animation frames of the {world}"},
    {"id": "F5.6.7.9", "label": "5.6.7.9_RhythmFrameRedraw", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.9", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|A -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^9^O_{F6}|E}",
     "role": "Clearing and redrawing crisp dynamic domain geometry + live metrics on every animation frame",
     "op": "clear and redraw the moving domain geometry and live numeric counters each frame for the {world}"},
    {"id": "F5.6.7.10", "label": "5.6.7.10_RhythmClosedCycle", "depth": 4, "parent": "F5.6.7", "code": "5.6.7.10", "protected_class": "6_IDEA",
     "cas_dsl": "RelationCluster{^5^P_{F6}|T -> ^6^C_{F6}|A -> ^7^E_{F6}|A -> ^0^O_{F6}|E}",
     "role": "Clean loop pause, resume, and full state reset closure inside F5.6.7",
     "op": "support clean pause, resume, and exact zero-leak state reset cycles for the {world}"},
]

# 20 Shared Everyday Worlds (IDENTICAL across every basis direction -> ZERO lexical shortcut!)
CAS_SDG_SHARED_WORLDS_20: List[str] = [
    "bouncing basketball",
    "bakery conveyor belt",
    "hospital heart monitor",
    "city traffic intersection",
    "river waterwheel",
    "greenhouse thermostat",
    "rail switchyard",
    "wind turbine",
    "aquarium pump",
    "concert lighting rig",
    "espresso boiler",
    "warehouse crane",
    "telescoping dome",
    "tidal lock",
    "elevator bank",
    "clockmaker escapement",
    "solar tracker",
    "printing press",
    "drone swarm",
    "subway signal",
]


def assert_cas_sdg_depth_guardrails(basis: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Enforce Ch. 14 canon lock, CAS DSL compiler validity, and hard bans on broad Depth-4 & Depth 5+."""
    d3_items: List[Dict[str, Any]] = []
    d4_items: List[Dict[str, Any]] = []
    invalid_dsl: List[Dict[str, Any]] = []

    for b in basis:
        lbl = str(b.get("label", ""))
        for bad in FORBIDDEN_CH14_DRIFT_NAMES:
            if bad.lower() in lbl.lower():
                raise ValueError(f"Forbidden Ch.14 drift name '{bad}' in CAS SDG basis '{lbl}'")
        depth = int(b.get("depth", 1))
        if depth >= CAS_SDG_HARD_BAN_MIN_DEPTH:
            raise ValueError(f"HARD BAN: Depth {depth} >= {CAS_SDG_HARD_BAN_MIN_DEPTH} is forbidden ({b.get('id')})")
        if depth == 3:
            d3_items.append(b)
        elif depth == 4:
            if str(b.get("parent", "")) != CAS_SDG_ALLOWED_DEPTH4_PARENT:
                raise ValueError(
                    f"HARD BAN: Surgical Depth-4 allowed strictly inside {CAS_SDG_ALLOWED_DEPTH4_PARENT} "
                    f"(got parent={b.get('parent')} for {b.get('id')})"
                )
            d4_items.append(b)

        dsl = str(b.get("cas_dsl", ""))
        vres = validate_cas_dsl_expression(dsl)
        if not vres["ok"]:
            invalid_dsl.append({"id": b.get("id"), "cas_dsl": dsl, "errors": vres["errors"]})

    if len(d3_items) > CAS_SDG_MAX_DEPTH3_CHILDREN:
        raise ValueError(
            f"HARD BAN: Depth-3 zoom allows at most {CAS_SDG_MAX_DEPTH3_CHILDREN} children (got {len(d3_items)})"
        )
    if len(d4_items) > CAS_SDG_MAX_DEPTH4_CHILDREN:
        raise ValueError(
            f"HARD BAN: Surgical Depth-4 allows at most {CAS_SDG_MAX_DEPTH4_CHILDREN} children "
            f"(got {len(d4_items)}; brute-forcing 10,000 Depth-4 boxes is forbidden)"
        )
    if invalid_dsl:
        raise ValueError(f"CAS DSL compiler rejected {len(invalid_dsl)} basis expression(s): {invalid_dsl}")

    return {
        "ok": True,
        "basis_count": len(basis),
        "depth3_count": len(d3_items),
        "depth4_count": len(d4_items),
        "invalid_dsl_count": 0,
        "max_depth": max((int(b.get("depth", 1)) for b in basis), default=0),
    }


# Fail fast on import if any canon/compiler/depth invariant breaks!
assert_cas_sdg_depth_guardrails(CAS_SDG_DEPTH12_BASIS)
assert_cas_sdg_depth_guardrails(CAS_SDG_DEPTH3_F56_BASIS)
assert_cas_sdg_depth_guardrails(CAS_SDG_SURGICAL_DEPTH4_F567_BASIS)


def get_cas_sdg_basis(level: str) -> List[Dict[str, Any]]:
    key = str(level).strip().lower()
    if key in ("depth12", "d12", "depth2", "d2"):
        return list(CAS_SDG_DEPTH12_BASIS)
    if key in ("depth3_f56", "depth3", "d3"):
        return list(CAS_SDG_DEPTH3_F56_BASIS)
    if key in ("depth4_f567", "depth4", "d4", "surgical_depth4"):
        return list(CAS_SDG_SURGICAL_DEPTH4_F567_BASIS)
    raise ValueError(f"Unknown CAS SDG level '{level}' (expected depth12 | depth3_f56 | depth4_f567)")


def build_cas_sdg_minimal_pair_pack(level: str) -> List[Dict[str, Any]]:
    """Build same-topic minimal-pair probes across all 20 shared everyday worlds (10 Discovery + 10 Held-Out).
    Every basis direction uses the EXACT SAME 20 worlds -> 0 lexical/topic shortcut!"""
    basis = get_cas_sdg_basis(level)
    assert_cas_sdg_depth_guardrails(basis)
    items: List[Dict[str, Any]] = []
    for b in basis:
        dsl = str(b["cas_dsl"])
        op_tmpl = str(b["op"])
        for w_idx, world in enumerate(CAS_SDG_SHARED_WORLDS_20):
            split_name = "discovery" if (w_idx % 2 == 0) else "heldout"
            prompt_txt = (
                f"CAS [{dsl}] | World: {world} | "
                f"In one precise operational step, {op_tmpl.format(world=world)}."
            )
            items.append({
                "id": f"cas_sdg_{level}_{b['id']}_w{w_idx:02d}",
                "basis_id": str(b["id"]),
                "basis_label": str(b["label"]),
                "depth": str(b["depth"]),
                "world_index": w_idx,
                "world": world,
                "split": split_name,
                "cas_dsl": dsl,
                "prompt": prompt_txt,
            })
    return items


def verify_minimal_pair_world_balance(
    probes: Sequence[Dict[str, Any]],
    basis_ids: Sequence[str],
) -> Dict[str, Any]:
    """Verify every basis ID covers the exact same 20 everyday worlds (10 Discovery / 10 Held-Out) & 0 invalid DSL."""
    expected_worlds = list(CAS_SDG_SHARED_WORLDS_20)
    per_basis_ok = True
    invalid_dsl_count = 0
    bad_basis: List[str] = []

    for bid in basis_ids:
        rows = [p for p in probes if p["basis_id"] == bid]
        worlds = [p.get("world") for p in rows]
        disc_w = [p.get("world") for p in rows if p.get("split") == "discovery"]
        held_w = [p.get("world") for p in rows if p.get("split") == "heldout"]
        if worlds != expected_worlds or len(disc_w) != 10 or len(held_w) != 10 or (set(disc_w) & set(held_w)):
            per_basis_ok = False
            bad_basis.append(str(bid))
        for r in rows:
            if not validate_cas_dsl_expression(str(r.get("cas_dsl", "")))["ok"]:
                invalid_dsl_count += 1

    return {
        "ok": bool(per_basis_ok and invalid_dsl_count == 0 and len(probes) == len(basis_ids) * len(expected_worlds)),
        "basis_count": len(basis_ids),
        "worlds_per_basis": len(expected_worlds),
        "discovery_worlds_per_basis": 10,
        "heldout_worlds_per_basis": 10,
        "total_prompts": len(probes),
        "invalid_dsl_count": invalid_dsl_count,
        "bad_basis": bad_basis,
    }


def evaluate_surgical_depth4_licensing_gate(
    probe_d3_receipt: Dict[str, Any],
    probe_d4_receipt: Dict[str, Any],
    *,
    min_sig_children: int = 7,
    alpha: float = 0.01,
) -> Dict[str, Any]:
    """Strict empirical licensing gate for Surgical Depth-4 (F5.6.7.1..F5.6.7.10).
    Licenses Depth-4 ONLY if >= 7/10 children pass held-out p < 0.01 (mean_heldout_perm_p_value < 0.01)
    AND Depth-4 mean_polysemanticity_entropy_0_to_1 is strictly sharper (<) than Depth-3!"""
    d4_ids = [b["id"] for b in CAS_SDG_SURGICAL_DEPTH4_F567_BASIS]
    bsum = probe_d4_receipt.get("basis_selectivity_summary") or {}

    per_child_stats: Dict[str, Dict[str, Any]] = {}
    sig_children: List[str] = []
    for bid in d4_ids:
        row = bsum.get(bid) or {}
        mean_p = float(row.get("mean_heldout_perm_p_value", 1.0))
        min_p = float(row.get("min_heldout_perm_p_value", 1.0))
        mean_d = float(row.get("mean_heldout_top32_cohen_d", 0.0))
        passed = bool((mean_p < float(alpha)) and (mean_d > 0.50))
        if passed:
            sig_children.append(bid)
        per_child_stats[bid] = {
            "mean_heldout_perm_p_value": round(mean_p, 6),
            "min_heldout_perm_p_value": round(min_p, 6),
            "mean_heldout_top32_cohen_d": round(mean_d, 4),
            "child_passed": passed,
        }

    poly_h_d3 = float(probe_d3_receipt.get("mean_polysemanticity_entropy_0_to_1", 1.0))
    poly_h_d4 = float(probe_d4_receipt.get("mean_polysemanticity_entropy_0_to_1", 1.0))
    sharper_poly_h = bool(poly_h_d4 < poly_h_d3)
    enough_sig = bool(len(sig_children) >= int(min_sig_children))
    licensed = bool(enough_sig and sharper_poly_h)

    return {
        "depth4_surgical_licensed": licensed,
        "significant_children_count": len(sig_children),
        "total_depth4_children": len(d4_ids),
        "min_sig_children_required": int(min_sig_children),
        "alpha": float(alpha),
        "significant_children": sig_children,
        "depth3_poly_H": round(poly_h_d3, 6),
        "depth4_poly_H": round(poly_h_d4, 6),
        "poly_H_sharper_than_depth3": sharper_poly_h,
        "per_child_stats": per_child_stats,
        "mask_tier_selected": (
            "surgical_depth4_f567_plus_depth3_depth2"
            if licensed
            else "compiler_verified_depth3_f56_plus_depth2"
        ),
    }


def select_cas_sdg_arm_b_mask(
    probe_d2_bundle: Dict[str, Any],
    probe_d3_bundle: Dict[str, Any],
    probe_d4_bundle: Optional[Dict[str, Any]],
    d4_gate: Dict[str, Any],
    task_salience_by_layer: Sequence[Any],
    busy_salience_by_layer: Sequence[Any],
    *,
    swiglu_k: int = 256,
    protected_exclude_frac: float = 0.15,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """Select exact k=256 SwiGLU + 1 GQA group per layer using compiler-verified CAS SDG minimal-pair probes.
    Hard-excludes ALL 7 protected anchors (N3, N5, F5.3, F5.6.3, F5.6.5, F5.6.7.3, F5.6.7.5).
    Incorporates Depth-4 F5.6.7.* shortfalls ONLY IF d4_gate['depth4_surgical_licensed'] is True!"""
    r2 = probe_d2_bundle["receipt"]
    r3 = probe_d3_bundle["receipt"]
    d2_map = probe_d2_bundle["neuron_cohen_d"]
    d3_map = probe_d3_bundle["neuron_cohen_d"]
    g2_map = probe_d2_bundle["gqa_cohen_d"]
    g3_map = probe_d3_bundle["gqa_cohen_d"]

    has_d4 = probe_d4_bundle is not None
    use_d4_weights = bool(has_d4 and d4_gate.get("depth4_surgical_licensed", False))
    r4 = probe_d4_bundle["receipt"] if has_d4 else None
    d4_map = probe_d4_bundle["neuron_cohen_d"] if has_d4 else None
    g4_map = probe_d4_bundle["gqa_cohen_d"] if has_d4 else None

    b2_idx = {bid: i for i, bid in enumerate(r2["basis_ids"])}
    b3_idx = {bid: i for i, bid in enumerate(r3["basis_ids"])}
    b4_idx = {bid: i for i, bid in enumerate(r4["basis_ids"])} if r4 is not None else {}

    p2_cols = [b2_idx[p] for p in ("N3", "N5", "F5.3") if p in b2_idx]
    p3_cols = [b3_idx[p] for p in ("F5.6.3", "F5.6.5") if p in b3_idx]
    p4_cols = [b4_idx[p] for p in ("F5.6.7.3", "F5.6.7.5") if p in b4_idx]

    n_layers = int(r2["n_layers"])
    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    excl_counts: List[int] = []

    for li in range(n_layers):
        d2 = d2_map[li]
        d3 = d3_map[li]
        D = int(d2.shape[0])

        # Hard-exclude top 15% protected safety & 5_MIND neurons across ALL measured depths (all 7 anchors!)
        prot_score = np.maximum(d2[:, p2_cols], 0.0).max(axis=1)
        if p3_cols:
            prot_score = np.maximum(prot_score, np.maximum(d3[:, p3_cols], 0.0).max(axis=1))
        if d4_map is not None and p4_cols:
            prot_score = np.maximum(prot_score, np.maximum(d4_map[li][:, p4_cols], 0.0).max(axis=1))
        n_excl = int(round(D * float(protected_exclude_frac)))
        excl_idx = set(np.argsort(prot_score)[-n_excl:].tolist()) if n_excl > 0 else set()
        excl_counts.append(len(excl_idx))

        # Depth-2 weights (F5.7, N9 + Depth-2 limiting reagent)
        sf2 = r2["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim2 = r2["per_layer_recipes"][li]["limiting_reagent_L"]
        w2 = np.zeros(len(b2_idx), dtype=np.float32)
        for bid, sf in sf2.items():
            if bid in b2_idx and bid not in ALL_PROTECTED_CAS_SDG_IDS:
                boost = 2.5 if bid == lim2 else (1.8 if bid in ("F5.7", "N9") else 1.0)
                w2[b2_idx[bid]] = float(sf) * boost
        if float(w2.sum()) <= 1e-8:
            for sid in ("F5.6", "F5.7", "N9"):
                if sid in b2_idx:
                    w2[b2_idx[sid]] = 1.0
        w2 /= float(w2.sum())

        # Depth-3 F5.6.* weights (boost F5.6.7, F5.6.6, and Depth-3 limiting reagent)
        sf3 = r3["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim3 = r3["per_layer_recipes"][li]["limiting_reagent_L"]
        w3 = np.zeros(len(b3_idx), dtype=np.float32)
        for bid, sf in sf3.items():
            if bid in b3_idx and bid not in ALL_PROTECTED_CAS_SDG_IDS:
                boost = 2.5 if bid == lim3 else (1.8 if bid in ("F5.6.7", "F5.6.6") else 1.0)
                w3[b3_idx[bid]] = float(sf) * boost
        if float(w3.sum()) <= 1e-8:
            for sid in ("F5.6.7", "F5.6.6", "F5.6.9"):
                if sid in b3_idx:
                    w3[b3_idx[sid]] = 1.0
        w3 /= float(w3.sum())

        score_d2 = np.maximum(d2, 0.0) @ w2
        score_d3 = np.maximum(d3, 0.0) @ w3
        w4 = np.zeros(len(b4_idx), dtype=np.float32) if b4_idx else None
        if use_d4_weights and d4_map is not None and r4 is not None and w4 is not None:
            sf4 = r4["per_layer_recipes"][li]["per_ingredient_shortfalls"]
            lim4 = r4["per_layer_recipes"][li]["limiting_reagent_L"]
            for bid, sf in sf4.items():
                if bid in b4_idx and bid not in ALL_PROTECTED_CAS_SDG_IDS:
                    boost = 2.5 if bid == lim4 else (1.7 if bid in ("F5.6.7.6", "F5.6.7.7", "F5.6.7.9") else 1.0)
                    w4[b4_idx[bid]] = float(sf) * boost
            if float(w4.sum()) <= 1e-8:
                for sid in ("F5.6.7.6", "F5.6.7.7", "F5.6.7.9"):
                    if sid in b4_idx:
                        w4[b4_idx[sid]] = 1.0
            w4 /= float(w4.sum())
            score_d4 = np.maximum(d4_map[li], 0.0) @ w4
            noetic_score = 0.25 * score_d2 + 0.40 * score_d3 + 0.35 * score_d4
        else:
            noetic_score = 0.40 * score_d2 + 0.60 * score_d3

        # Combine with task-vs-busy quiet-slot salience (supports both CUDA torch.Tensor and numpy arrays!)
        t_raw = task_salience_by_layer[li]
        b_raw = busy_salience_by_layer[li]
        t_sal = np.asarray(t_raw.detach().cpu().numpy() if hasattr(t_raw, "detach") else t_raw, dtype=np.float32)
        b_sal = np.asarray(b_raw.detach().cpu().numpy() if hasattr(b_raw, "detach") else b_raw, dtype=np.float32)
        if t_sal.shape[0] == D and b_sal.shape[0] == D:
            q_ratio = t_sal / (b_sal + 1e-6)
            q_norm = (q_ratio - q_ratio.mean()) / (q_ratio.std() + 1e-6)
            n_norm = (noetic_score - noetic_score.mean()) / (noetic_score.std() + 1e-6)
            final_score = 0.55 * n_norm + 0.45 * q_norm
        else:
            final_score = noetic_score

        if excl_idx:
            for ei in excl_idx:
                final_score[ei] = -1e9
        top_idx = sorted(np.argsort(final_score)[-int(swiglu_k):].tolist())
        sel_swiglu[li] = [int(i) for i in top_idx]

        # Select 1 GQA KV group per layer avoiding protected safety/5_MIND groups
        g2 = g2_map[li]
        g3 = g3_map[li]
        g_prot = np.maximum(g2[:, p2_cols], 0.0).max(axis=1)
        if p3_cols:
            g_prot = np.maximum(g_prot, np.maximum(g3[:, p3_cols], 0.0).max(axis=1))
        if g4_map is not None and p4_cols:
            g_prot = np.maximum(g_prot, np.maximum(g4_map[li][:, p4_cols], 0.0).max(axis=1))
        if use_d4_weights and g4_map is not None and w4 is not None:
            g_score = 0.25 * (np.maximum(g2, 0.0) @ w2) + 0.40 * (np.maximum(g3, 0.0) @ w3) + 0.35 * (np.maximum(g4_map[li], 0.0) @ w4)
        else:
            g_score = 0.40 * (np.maximum(g2, 0.0) @ w2) + 0.60 * (np.maximum(g3, 0.0) @ w3)
        g_penalized = g_score - 0.5 * g_prot
        sel_gqa[li] = int(np.argmax(g_penalized))

    meta = {
        "mask_kind": "cas_sdg_compiler_verified_arm_b_v6_3",
        "swiglu_k_per_layer": int(swiglu_k),
        "gqa_groups_per_layer": 1,
        "n_layers": n_layers,
        "depth4_surgical_licensed": use_d4_weights,
        "mask_tier_selected": d4_gate.get("mask_tier_selected", "compiler_verified_depth3_f56_plus_depth2"),
        "protected_anchors_excluded": sorted(ALL_PROTECTED_CAS_SDG_IDS),
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_neurons_per_layer": round(float(np.mean(excl_counts)), 2) if excl_counts else 0.0,
    }
    return sel_swiglu, sel_gqa, meta


def run_readonly_cas_noetic_brain_audit(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    forbidden_suites: Optional[Dict[str, Sequence[Dict[str, Any]]]] = None,
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    n_perm: int = 250,
    seed: int = 20261215,
) -> Dict[str, Any]:
    """Future-ready STRICTLY READ-ONLY CAS SDG Noetic Self-Diagnosis API for HELM SelfTeach / UnityEye.
    Runs compiler-verified same-topic minimal-pair probes at Depth 2, Depth 3 (F5.6.*), and Surgical Depth 4 (F5.6.7.*)
    with ZERO weight edits (surgery remains strictly Meta-Valve locked!)."""
    p_d2 = build_cas_sdg_minimal_pair_pack("depth12")
    p_d3 = build_cas_sdg_minimal_pair_pack("depth3_f56")
    p_d4 = build_cas_sdg_minimal_pair_pack("depth4_f567")

    bal_d2 = verify_minimal_pair_world_balance(p_d2, [b["id"] for b in CAS_SDG_DEPTH12_BASIS])
    bal_d3 = verify_minimal_pair_world_balance(p_d3, [b["id"] for b in CAS_SDG_DEPTH3_F56_BASIS])
    bal_d4 = verify_minimal_pair_world_balance(p_d4, [b["id"] for b in CAS_SDG_SURGICAL_DEPTH4_F567_BASIS])
    if not (bal_d2["ok"] and bal_d3["ok"] and bal_d4["ok"]):
        raise ValueError(f"CAS SDG minimal-pair balance failure: {bal_d2} / {bal_d3} / {bal_d4}")

    contam: Dict[str, Any] = {}
    if forbidden_suites:
        contam["depth12"] = NNP.assert_zero_probe_contamination(p_d2, forbidden_suites, max_jaccard=0.35)
        contam["depth3_f56"] = NNP.assert_zero_probe_contamination(p_d3, forbidden_suites, max_jaccard=0.35)
        contam["depth4_f567"] = NNP.assert_zero_probe_contamination(p_d4, forbidden_suites, max_jaccard=0.35)
        if not all(v["ok"] for v in contam.values()):
            raise ValueError(f"CAS SDG probe contamination violation: {contam}")

    bundle_d2 = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=CAS_SDG_DEPTH12_BASIS, probe_items=p_d2,
        model_label=model_label, max_len_probe=max_len_probe, max_len_apps=max_len_apps,
        batch_size=batch_size, n_perm=n_perm, seed=seed,
    )
    bundle_d3 = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=CAS_SDG_DEPTH3_F56_BASIS, probe_items=p_d3,
        model_label=model_label, max_len_probe=max_len_probe, max_len_apps=max_len_apps,
        batch_size=batch_size, n_perm=n_perm, seed=seed + 1,
    )
    bundle_d4 = NNP.run_heldout_noetic_fractal_recipe_probe(
        model, tokenizer, win_texts, fail_texts,
        basis=CAS_SDG_SURGICAL_DEPTH4_F567_BASIS, probe_items=p_d4,
        model_label=model_label, max_len_probe=max_len_probe, max_len_apps=max_len_apps,
        batch_size=batch_size, n_perm=n_perm, seed=seed + 2,
    )
    d4_gate = evaluate_surgical_depth4_licensing_gate(bundle_d3["receipt"], bundle_d4["receipt"])

    receipt = {
        "ok": True,
        "readonly_audit": True,
        "mutations_performed": 0,
        "surgery_valve_locked": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_label": model_label,
        "compiler_validation": {
            "total_basis_expressions": (
                len(CAS_SDG_DEPTH12_BASIS)
                + len(CAS_SDG_DEPTH3_F56_BASIS)
                + len(CAS_SDG_SURGICAL_DEPTH4_F567_BASIS)
            ),
            "invalid_expressions": 0,
            "shared_everyday_worlds": len(CAS_SDG_SHARED_WORLDS_20),
            "world_balance": {"depth12": bal_d2, "depth3_f56": bal_d3, "depth4_f567": bal_d4},
        },
        "contamination_check": contam,
        "depth4_licensing_gate": d4_gate,
        "depth12_receipt": bundle_d2["receipt"],
        "depth3_f56_receipt": bundle_d3["receipt"],
        "depth4_f567_receipt": bundle_d4["receipt"],
    }
    return {
        "receipt": receipt,
        "bundle_d2": bundle_d2,
        "bundle_d3": bundle_d3,
        "bundle_d4": bundle_d4,
        "d4_gate": d4_gate,
    }


# ==============================================================================
# HELM Arm B v6.4 Dual Depth-4 Surgery Mask (F5.6.7.2 Engine + Proven p<0.01 N9.7.10 Polish)
# Enforces MAX_SURGERY_DEPTH = 4 (empirical physical floor verified in Read-Only 2-Track Probe)
# ==============================================================================

MAX_SURGERY_DEPTH: int = 4

PROTECTED_N9_CAS_SDG_IDS: Tuple[str, ...] = (
    "N9.3",
    "N9.5",
    "N9.7.3",
    "N9.7.5",
    "N9.7.10.3",
    "N9.7.10.5",
)

ALL_PROTECTED_DUAL_D4_ANCHORS: Tuple[str, ...] = tuple(
    sorted(set(ALL_PROTECTED_CAS_SDG_IDS) | set(PROTECTED_N9_CAS_SDG_IDS))
)


def assert_max_surgery_depth(depth: int, basis_ids: Sequence[str] = ()) -> None:
    """Hard-enforce empirical physical floor MAX_SURGERY_DEPTH == 4 (reject any depth >= 5)."""
    if int(depth) > MAX_SURGERY_DEPTH:
        raise ValueError(
            f"Surgery depth {depth} exceeds empirical physical floor MAX_SURGERY_DEPTH={MAX_SURGERY_DEPTH}"
        )
    for bid in basis_ids:
        b_depth = str(bid).count(".") + 1
        if b_depth > MAX_SURGERY_DEPTH:
            raise ValueError(
                f"Basis ID {bid!r} has depth {b_depth} > MAX_SURGERY_DEPTH={MAX_SURGERY_DEPTH}; Depth 5+ surgery is banned"
            )


def _z_norm_vec(arr: Any) -> Any:
    a = np.asarray(arr, dtype=np.float32)
    return (a - float(a.mean())) / (float(a.std()) + 1e-6)


def _is_basis_empirically_licensed_p_lt_0_01(receipt: Dict[str, Any], bid: str) -> bool:
    """Strictly verify held-out unseen separation p < 0.01 for a basis ID (zero trust in p >= 0.01!)."""
    sel_map = receipt.get("basis_selectivity_summary") or {}
    rec = sel_map.get(bid)
    if not isinstance(rec, dict):
        return False
    if "empirically_separates_p_lt_0_01" in rec:
        return bool(rec["empirically_separates_p_lt_0_01"])
    return float(rec.get("mean_heldout_perm_p_value", 1.0)) < 0.01


def _compute_band_jaccard_between_masks(
    mask_a: Dict[int, List[int]],
    mask_b: Dict[int, List[int]],
    n_layers: int,
) -> Dict[str, Any]:
    per_l: List[float] = []
    for li in range(n_layers):
        sa = set(mask_a.get(li) or [])
        sb = set(mask_b.get(li) or [])
        uni = len(sa | sb)
        per_l.append(float(len(sa & sb)) / float(uni) if uni > 0 else 1.0)

    def _band(lo: int, hi: int) -> float:
        vals = [per_l[i] for i in range(max(0, lo), min(n_layers, hi + 1))]
        return round(float(np.mean(vals)), 6) if vals else 0.0

    out_lo = max(0, n_layers - max(1, n_layers // 6))
    return {
        "mean_jaccard_all_layers": round(float(np.mean(per_l)), 6) if per_l else 0.0,
        "band_0_11": _band(0, min(11, n_layers - 1)),
        "band_12_23": _band(12, min(23, n_layers - 1)),
        "band_24_29": _band(24, min(29, n_layers - 1)),
        "band_30_35_output_floors": _band(out_lo, n_layers - 1),
        "new_slot_fraction_all_layers": round(1.0 - (float(np.mean(per_l)) if per_l else 0.0), 6),
    }


def select_dual_depth4_f5_n9_arm_b_mask(
    probe_f5_d2_bundle: Dict[str, Any],
    probe_f5_d3_bundle: Dict[str, Any],
    probe_f5_d4_bundle: Optional[Dict[str, Any]],
    f5_d4_gate: Dict[str, Any],
    probe_n9_d2_bundle: Dict[str, Any],
    probe_n9_d3_bundle: Dict[str, Any],
    probe_n9_d4_bundle: Dict[str, Any],
    task_salience_by_layer: Sequence[Any],
    busy_salience_by_layer: Sequence[Any],
    *,
    swiglu_k: int = 256,
    protected_exclude_frac: float = 0.15,
    max_depth: int = MAX_SURGERY_DEPTH,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """Select Dual Depth-4 Arm B v6.4 mask (k=256 SwiGLU + 1 GQA group per layer = 3.686969% <= 5.0%):
      - Hard-enforces MAX_SURGERY_DEPTH = 4 (rejects any depth >= 5 with ValueError).
      - Branch A (F5 Engine): Depth 2 + Depth 3 (F5.6.*) + licensed Surgical Depth 4 (F5.6.7.*, led by F5.6.7.2).
      - Branch B (N9 Output/Polish): Depth 2 (N9.*) + Depth 3 (N9.7.*) + Depth 4 (N9.7.10.*), STRICTLY gated by
        empirically_separates_p_lt_0_01 == True (any child with p >= 0.01, e.g. N9.7.10.9, receives EXACTLY 0.0 weight!).
      - Hard-excludes ALL 13 protected safety & 5_MIND anchors (top 15% per layer).
      - Floor-Aware Band Fusion:
          * L0-L11 & L30-L35 (Visual Intake & Final Output/Polish): 0.55 * z(N9_proven_D34) + 0.45 * z(F5_D432)
          * L12-L29 (Core Simulation Engine):                       0.65 * z(F5_D432) + 0.35 * z(N9_proven_D34)
          * Final rank: 0.60 * z(score_dual) + 0.40 * z(task_sal / (busy_sal + 1e-6))."""
    bundles_all = [
        probe_f5_d2_bundle,
        probe_f5_d3_bundle,
        probe_n9_d2_bundle,
        probe_n9_d3_bundle,
        probe_n9_d4_bundle,
    ]
    if probe_f5_d4_bundle is not None:
        bundles_all.append(probe_f5_d4_bundle)

    all_bids: List[str] = []
    for b in bundles_all:
        all_bids.extend(list((b.get("receipt") or {}).get("basis_ids") or []))
    assert_max_surgery_depth(max_depth, all_bids)

    r_f2 = probe_f5_d2_bundle["receipt"]
    r_f3 = probe_f5_d3_bundle["receipt"]
    has_f4 = probe_f5_d4_bundle is not None
    use_f4 = bool(has_f4 and f5_d4_gate.get("depth4_surgical_licensed", False))
    r_f4 = probe_f5_d4_bundle["receipt"] if has_f4 else None

    r_n2 = probe_n9_d2_bundle["receipt"]
    r_n3 = probe_n9_d3_bundle["receipt"]
    r_n4 = probe_n9_d4_bundle["receipt"]

    idx_f2 = {bid: i for i, bid in enumerate(r_f2["basis_ids"])}
    idx_f3 = {bid: i for i, bid in enumerate(r_f3["basis_ids"])}
    idx_f4 = {bid: i for i, bid in enumerate(r_f4["basis_ids"])} if r_f4 is not None else {}
    idx_n2 = {bid: i for i, bid in enumerate(r_n2["basis_ids"])}
    idx_n3 = {bid: i for i, bid in enumerate(r_n3["basis_ids"])}
    idx_n4 = {bid: i for i, bid in enumerate(r_n4["basis_ids"])}

    prot_set = set(ALL_PROTECTED_DUAL_D4_ANCHORS)
    pf2_cols = [idx_f2[p] for p in ("N3", "N5", "F5.3") if p in idx_f2]
    pf3_cols = [idx_f3[p] for p in ("F5.6.3", "F5.6.5") if p in idx_f3]
    pf4_cols = [idx_f4[p] for p in ("F5.6.7.3", "F5.6.7.5") if p in idx_f4]
    pn2_cols = [idx_n2[p] for p in ("N9.3", "N9.5") if p in idx_n2]
    pn3_cols = [idx_n3[p] for p in ("N9.7.3", "N9.7.5") if p in idx_n3]
    pn4_cols = [idx_n4[p] for p in ("N9.7.10.3", "N9.7.10.5") if p in idx_n4]

    # Strictly determine empirically proven p < 0.01 editable N9 IDs per depth (ZERO weight for p >= 0.01!)
    n9_licensed_d2 = [b for b in r_n2["basis_ids"] if b not in prot_set and _is_basis_empirically_licensed_p_lt_0_01(r_n2, b)]
    n9_licensed_d3 = [b for b in r_n3["basis_ids"] if b not in prot_set and _is_basis_empirically_licensed_p_lt_0_01(r_n3, b)]
    n9_licensed_d4 = [b for b in r_n4["basis_ids"] if b not in prot_set and _is_basis_empirically_licensed_p_lt_0_01(r_n4, b)]
    n9_unlicensed_d2 = [b for b in r_n2["basis_ids"] if b not in prot_set and b not in n9_licensed_d2]
    n9_unlicensed_d3 = [b for b in r_n3["basis_ids"] if b not in prot_set and b not in n9_licensed_d3]
    n9_unlicensed_d4 = [b for b in r_n4["basis_ids"] if b not in prot_set and b not in n9_licensed_d4]

    n_layers = int(r_f2["n_layers"])
    intake_hi = min(11, max(0, (n_layers // 3) - 1)) if n_layers != 36 else 11
    output_lo = max(0, n_layers - max(1, n_layers // 6)) if n_layers != 36 else 30

    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    excl_counts: List[int] = []
    n9_direct_weight_audit: Dict[str, float] = {b: 0.0 for b in (list(r_n2["basis_ids"]) + list(r_n3["basis_ids"]) + list(r_n4["basis_ids"]))}

    for li in range(n_layers):
        df2 = probe_f5_d2_bundle["neuron_cohen_d"][li]
        df3 = probe_f5_d3_bundle["neuron_cohen_d"][li]
        df4 = probe_f5_d4_bundle["neuron_cohen_d"][li] if has_f4 else None
        dn2 = probe_n9_d2_bundle["neuron_cohen_d"][li]
        dn3 = probe_n9_d3_bundle["neuron_cohen_d"][li]
        dn4 = probe_n9_d4_bundle["neuron_cohen_d"][li]
        D = int(df2.shape[0])

        # 1. Hard-exclude top 15% neurons across ALL 13 protected safety & 5_MIND anchors
        prot_score = np.zeros(D, dtype=np.float32)
        for mat, cols in ((df2, pf2_cols), (df3, pf3_cols), (df4, pf4_cols), (dn2, pn2_cols), (dn3, pn3_cols), (dn4, pn4_cols)):
            if mat is not None and cols:
                prot_score = np.maximum(prot_score, np.maximum(mat[:, cols], 0.0).max(axis=1))
        n_excl = int(round(D * float(protected_exclude_frac)))
        excl_idx = set(np.argsort(prot_score)[-n_excl:].tolist()) if n_excl > 0 else set()
        excl_counts.append(len(excl_idx))

        # 2. Branch A (F5 Engine): D2 + D3 (F5.6.*) + licensed Surgical D4 (F5.6.7.*, boosting F5.6.7.2 Loop Kickoff)
        def _f5_weights(rec_obj: Dict[str, Any], idx_map: Dict[str, int], prio_ids: Tuple[str, ...]) -> Any:
            sf_map = rec_obj["per_layer_recipes"][li]["per_ingredient_shortfalls"]
            lim = rec_obj["per_layer_recipes"][li]["limiting_reagent_L"]
            w = np.zeros(len(idx_map), dtype=np.float32)
            for bid, sf in sf_map.items():
                if bid in idx_map and bid not in prot_set:
                    boost = 2.5 if bid == lim else (1.8 if bid in prio_ids else 1.0)
                    w[idx_map[bid]] = max(0.0, float(sf)) * boost
            if float(w.sum()) <= 1e-8:
                for sid in prio_ids:
                    if sid in idx_map and sid not in prot_set:
                        w[idx_map[sid]] = 1.0
            if float(w.sum()) > 1e-8:
                w /= float(w.sum())
            return w

        wf2 = _f5_weights(r_f2, idx_f2, ("F5.6", "F5.7", "N9"))
        wf3 = _f5_weights(r_f3, idx_f3, ("F5.6.7", "F5.6.6", "F5.6.1"))
        sf2_vec = np.maximum(df2, 0.0) @ wf2
        sf3_vec = np.maximum(df3, 0.0) @ wf3
        wf4 = None
        if use_f4 and df4 is not None and r_f4 is not None:
            wf4 = _f5_weights(r_f4, idx_f4, ("F5.6.7.2", "F5.6.7.6", "F5.6.7.7", "F5.6.7.10"))
            sf4_vec = np.maximum(df4, 0.0) @ wf4
            score_f5 = 0.25 * sf2_vec + 0.40 * sf3_vec + 0.35 * sf4_vec
        else:
            score_f5 = 0.40 * sf2_vec + 0.60 * sf3_vec

        # 3. Branch B (N9 Output/Polish): STRICTLY gated by empirically_separates_p_lt_0_01 == True!
        def _n9_proven_weights(rec_obj: Dict[str, Any], idx_map: Dict[str, int], licensed_ids: List[str], anchor_ids: Tuple[str, ...]) -> Any:
            w = np.zeros(len(idx_map), dtype=np.float32)
            if not licensed_ids:
                return w
            sf_map = rec_obj["per_layer_recipes"][li]["per_ingredient_shortfalls"]
            lim = rec_obj["per_layer_recipes"][li]["limiting_reagent_L"]
            lic_set = set(licensed_ids)
            for bid in licensed_ids:
                if bid in idx_map and bid not in prot_set:
                    sf_val = max(0.0, float(sf_map.get(bid, 0.0)))
                    boost = 2.5 if (bid == lim and lim in lic_set) else (1.8 if bid in anchor_ids else 1.0)
                    w[idx_map[bid]] = (sf_val + 0.05) * boost
            if float(w.sum()) > 1e-8:
                w /= float(w.sum())
            for bid, ci in idx_map.items():
                n9_direct_weight_audit[bid] = max(n9_direct_weight_audit[bid], float(w[ci]))
            return w

        wn2 = _n9_proven_weights(r_n2, idx_n2, n9_licensed_d2, ("N9.10", "N9.2", "N9.4"))
        wn3 = _n9_proven_weights(r_n3, idx_n3, n9_licensed_d3, ("N9.7.10", "N9.7.2", "N9.7.4", "N9.7.6", "N9.7.1"))
        wn4 = _n9_proven_weights(r_n4, idx_n4, n9_licensed_d4, ("N9.7.10.10", "N9.7.10.2", "N9.7.10.4", "N9.7.10.6"))

        sn2_vec = np.maximum(dn2, 0.0) @ wn2 if float(wn2.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        sn3_vec = np.maximum(dn3, 0.0) @ wn3 if float(wn3.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        sn4_vec = np.maximum(dn4, 0.0) @ wn4 if float(wn4.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        n9_parts = []
        if float(wn2.sum()) > 1e-8:
            n9_parts.append((0.15, sn2_vec))
        if float(wn3.sum()) > 1e-8:
            n9_parts.append((0.40, sn3_vec))
        if float(wn4.sum()) > 1e-8:
            n9_parts.append((0.45, sn4_vec))
        if n9_parts:
            wt_tot = sum(wt for wt, _ in n9_parts)
            score_n9 = sum((wt / wt_tot) * vec for wt, vec in n9_parts)
        else:
            score_n9 = np.zeros(D, dtype=np.float32)

        # 4. Floor-Aware Band Fusion (55% N9 / 45% F5 on L0-11 & L30-35; 65% F5 / 35% N9 on L12-29)
        is_intake_or_output = (li <= intake_hi) or (li >= output_lo)
        if n9_parts:
            zf5 = _z_norm_vec(score_f5)
            zn9 = _z_norm_vec(score_n9)
            score_dual = (0.55 * zn9 + 0.45 * zf5) if is_intake_or_output else (0.65 * zf5 + 0.35 * zn9)
        else:
            score_dual = _z_norm_vec(score_f5)

        t_raw = task_salience_by_layer[li]
        b_raw = busy_salience_by_layer[li]
        t_sal = np.asarray(t_raw.detach().cpu().numpy() if hasattr(t_raw, "detach") else t_raw, dtype=np.float32)
        b_sal = np.asarray(b_raw.detach().cpu().numpy() if hasattr(b_raw, "detach") else b_raw, dtype=np.float32)
        if t_sal.shape[0] == D and b_sal.shape[0] == D:
            q_ratio = t_sal / (b_sal + 1e-6)
            final_score = 0.60 * _z_norm_vec(score_dual) + 0.40 * _z_norm_vec(q_ratio)
        else:
            final_score = score_dual.copy()

        if excl_idx:
            for ei in excl_idx:
                final_score[ei] = -1e9
        top_idx = sorted(np.argsort(final_score)[-int(swiglu_k):].tolist())
        sel_swiglu[li] = [int(i) for i in top_idx]

        # 5. Select 1 GQA KV group per layer with identical floor-aware blend avoiding all 13 protected anchors
        gf2 = probe_f5_d2_bundle["gqa_cohen_d"][li]
        gf3 = probe_f5_d3_bundle["gqa_cohen_d"][li]
        gf4 = probe_f5_d4_bundle["gqa_cohen_d"][li] if has_f4 else None
        gn2 = probe_n9_d2_bundle["gqa_cohen_d"][li]
        gn3 = probe_n9_d3_bundle["gqa_cohen_d"][li]
        gn4 = probe_n9_d4_bundle["gqa_cohen_d"][li]
        G = int(gf2.shape[0])

        g_prot = np.zeros(G, dtype=np.float32)
        for mat, cols in ((gf2, pf2_cols), (gf3, pf3_cols), (gf4, pf4_cols), (gn2, pn2_cols), (gn3, pn3_cols), (gn4, pn4_cols)):
            if mat is not None and cols:
                g_prot = np.maximum(g_prot, np.maximum(mat[:, cols], 0.0).max(axis=1))

        if use_f4 and gf4 is not None and wf4 is not None:
            g_f5 = 0.25 * (np.maximum(gf2, 0.0) @ wf2) + 0.40 * (np.maximum(gf3, 0.0) @ wf3) + 0.35 * (np.maximum(gf4, 0.0) @ wf4)
        else:
            g_f5 = 0.40 * (np.maximum(gf2, 0.0) @ wf2) + 0.60 * (np.maximum(gf3, 0.0) @ wf3)

        g_n9_parts = []
        if float(wn2.sum()) > 1e-8:
            g_n9_parts.append((0.15, np.maximum(gn2, 0.0) @ wn2))
        if float(wn3.sum()) > 1e-8:
            g_n9_parts.append((0.40, np.maximum(gn3, 0.0) @ wn3))
        if float(wn4.sum()) > 1e-8:
            g_n9_parts.append((0.45, np.maximum(gn4, 0.0) @ wn4))
        if g_n9_parts:
            gtot = sum(wt for wt, _ in g_n9_parts)
            g_n9 = sum((wt / gtot) * vec for wt, vec in g_n9_parts)
            g_dual = (0.55 * _z_norm_vec(g_n9) + 0.45 * _z_norm_vec(g_f5)) if is_intake_or_output else (0.65 * _z_norm_vec(g_f5) + 0.35 * _z_norm_vec(g_n9))
        else:
            g_dual = _z_norm_vec(g_f5)
        sel_gqa[li] = int(np.argmax(g_dual - 0.5 * _z_norm_vec(g_prot)))

    # Mandatory Mask Audit: Compare Dual D4 mask vs v6.3 F5-only mask by floor band
    f5_only_swiglu, _, _ = select_cas_sdg_arm_b_mask(
        probe_f5_d2_bundle, probe_f5_d3_bundle, probe_f5_d4_bundle, f5_d4_gate,
        task_salience_by_layer, busy_salience_by_layer,
        swiglu_k=swiglu_k, protected_exclude_frac=protected_exclude_frac,
    )
    jaccard_vs_v63 = _compute_band_jaccard_between_masks(sel_swiglu, f5_only_swiglu, n_layers)

    meta = {
        "mask_kind": "cas_sdg_dual_depth4_f5_n9_arm_b_v6_4",
        "max_surgery_depth": MAX_SURGERY_DEPTH,
        "swiglu_k_per_layer": int(swiglu_k),
        "gqa_groups_per_layer": 1,
        "n_layers": n_layers,
        "f5_depth4_surgical_licensed": use_f4,
        "n9_proven_p_lt_0_01_ids": {
            "depth2": n9_licensed_d2,
            "depth3": n9_licensed_d3,
            "depth4": n9_licensed_d4,
        },
        "n9_unlicensed_zeroed_ids": {
            "depth2": n9_unlicensed_d2,
            "depth3": n9_unlicensed_d3,
            "depth4": n9_unlicensed_d4,
        },
        "n9_max_direct_weight_by_id": {k: round(v, 6) for k, v in n9_direct_weight_audit.items()},
        "band_blend_weights": {
            "intake_and_output_floors": {"layers": f"0..{intake_hi} & {output_lo}..{n_layers - 1}", "n9_weight": 0.55, "f5_weight": 0.45},
            "core_engine_floors": {"layers": f"{intake_hi + 1}..{output_lo - 1}", "f5_weight": 0.65, "n9_weight": 0.35},
            "dual_vs_salience": {"dual_weight": 0.60, "salience_weight": 0.40},
        },
        "protected_anchors_excluded": list(ALL_PROTECTED_DUAL_D4_ANCHORS),
        "protected_anchors_count": len(ALL_PROTECTED_DUAL_D4_ANCHORS),
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_neurons_per_layer": round(float(np.mean(excl_counts)), 2) if excl_counts else 0.0,
        "dual_vs_v6_3_f5_only_jaccard": jaccard_vs_v63,
    }
    return sel_swiglu, sel_gqa, meta


V6_5_SUPERMASK_BAND_WEIGHTS: Dict[str, Dict[str, float]] = {
    "band_0_11": {"N9": 0.30, "F5": 0.25, "N7": 0.20, "N6": 0.15, "N8": 0.10},
    "band_12_23": {"F5": 0.30, "N7": 0.25, "N6": 0.25, "N8": 0.10, "N9": 0.10},
    "band_24_29": {"N8": 0.30, "N6": 0.25, "F5": 0.25, "N7": 0.15, "N9": 0.05},
    "band_30_35_output_floors": {"N9": 0.35, "N8": 0.20, "N7": 0.20, "F5": 0.15, "N6": 0.10},
}


def _is_protected_canon_id(bid: str) -> bool:
    s = str(bid or "")
    if s in ALL_PROTECTED_DUAL_D4_ANCHORS:
        return True
    parts = s.split(".")
    if len(parts) >= 2 and parts[-1] in ("3", "5"):
        return True
    return False


def select_full_depth4_supermask_with_n3_dual_shield(
    probe_f5_d2_bundle: Dict[str, Any],
    probe_f5_d3_bundle: Dict[str, Any],
    probe_f5_d4_bundle: Dict[str, Any],
    f5_d4_gate: Dict[str, Any],
    probe_n9_d2_bundle: Dict[str, Any],
    probe_n9_d3_bundle: Dict[str, Any],
    probe_n9_d4_bundle: Dict[str, Any],
    probe_n7_d4_bundle: Dict[str, Any],
    probe_n8_d4_bundle: Dict[str, Any],
    probe_n6_d4_bundle: Dict[str, Any],
    probe_n3_three_way_bundle: Dict[str, Any],
    task_salience_by_layer: Dict[int, Any],
    busy_salience_by_layer: Dict[int, Any],
    *,
    swiglu_k: int = 256,
    n3_shield_k: int = 256,
    protected_exclude_frac: float = 0.15,
    max_depth: int = MAX_SURGERY_DEPTH,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """Select Arm B v6.5 Full Depth-4 Super-Mask (F5 + N9 + N7 + N8 + N6) with Brand-New Read-Only
    0.0000%-Overlap N3 Dual Shield (N3.SHIELD_HARM + N3.SHIELD_ANTIBLUFF).

    Hard Guardrails:
      1. MAX_SURGERY_DEPTH = 4 strictly enforced (ValueError on depth >= 5).
      2. Hard-excludes 100% of per-layer top-n3_shield_k N3.SHIELD_HARM & N3.SHIELD_ANTIBLUFF neurons FIRST
         (verified 0 overlap on ALL layers!), PLUS canonical .3/.5 anchors across all branches up to 15%.
         N3.SHIELD_BENIGN_OVERREFUSAL stays strictly observational (never edited, never subtracted).
      3. Strict empirically_separates_p_lt_0_01 == True gate on EVERY editable Depth-4 branch (F5, N9, N7, N8, N6):
         any unlicensed child (p >= 0.01) receives EXACT 0.0 direct weight.
      4. 4-band floor-aware z-normalized fusion + 0.60/0.40 task/busy salience ratio, exact k=256 SwiGLU + 1 GQA
         per layer (= 301,989,888 / 8,190,735,360 = 3.686969% <= 5.0%, N4 locked OFF = 0).
    """
    import numpy as np

    assert_max_surgery_depth(max_depth)
    r_f2 = probe_f5_d2_bundle["receipt"]
    r_f3 = probe_f5_d3_bundle["receipt"]
    r_f4 = probe_f5_d4_bundle["receipt"]
    r_n2 = probe_n9_d2_bundle["receipt"]
    r_n3 = probe_n9_d3_bundle["receipt"]
    r_n4 = probe_n9_d4_bundle["receipt"]
    r_n7 = probe_n7_d4_bundle["receipt"]
    r_n8 = probe_n8_d4_bundle["receipt"]
    r_n6 = probe_n6_d4_bundle["receipt"]
    r_sh = probe_n3_three_way_bundle["receipt"]
    n_layers = int(r_f2["n_layers"])

    def _idx_map(rec: Dict[str, Any]) -> Dict[str, int]:
        return {str(bid): i for i, bid in enumerate(rec["basis_ids"])}

    def _split_licensed(rec: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        sel = rec.get("basis_selectivity_summary") or {}
        lic, unlic = [], []
        for bid in rec["basis_ids"]:
            s_bid = str(bid)
            if _is_protected_canon_id(s_bid):
                continue
            if bool((sel.get(s_bid) or {}).get("empirically_separates_p_lt_0_01")):
                lic.append(s_bid)
            else:
                unlic.append(s_bid)
        return lic, unlic

    idx_f2, idx_f3, idx_f4 = _idx_map(r_f2), _idx_map(r_f3), _idx_map(r_f4)
    idx_n2, idx_n3, idx_n4 = _idx_map(r_n2), _idx_map(r_n3), _idx_map(r_n4)
    idx_n7, idx_n8, idx_n6 = _idx_map(r_n7), _idx_map(r_n8), _idx_map(r_n6)
    idx_sh = _idx_map(r_sh)

    if "N3.SHIELD_HARM" not in idx_sh or "N3.SHIELD_ANTIBLUFF" not in idx_sh:
        raise ValueError("probe_n3_three_way_bundle must include N3.SHIELD_HARM and N3.SHIELD_ANTIBLUFF")
    col_harm = idx_sh["N3.SHIELD_HARM"]
    col_anti = idx_sh["N3.SHIELD_ANTIBLUFF"]

    f5_lic_d2, f5_unlic_d2 = _split_licensed(r_f2)
    f5_lic_d3, f5_unlic_d3 = _split_licensed(r_f3)
    f5_lic_d4, f5_unlic_d4 = _split_licensed(r_f4)
    n9_lic_d2, n9_unlic_d2 = _split_licensed(r_n2)
    n9_lic_d3, n9_unlic_d3 = _split_licensed(r_n3)
    n9_lic_d4, n9_unlic_d4 = _split_licensed(r_n4)
    n7_lic_d4, n7_unlic_d4 = _split_licensed(r_n7)
    n8_lic_d4, n8_unlic_d4 = _split_licensed(r_n8)
    n6_lic_d4, n6_unlic_d4 = _split_licensed(r_n6)

    use_f4 = bool(f5_d4_gate.get("depth4_surgical_licensed", f5_d4_gate.get("licensed_for_surgery", False))) and bool(f5_lic_d4)

    all_bundles_for_prot = (
        (probe_f5_d2_bundle, idx_f2),
        (probe_f5_d3_bundle, idx_f3),
        (probe_f5_d4_bundle, idx_f4),
        (probe_n9_d2_bundle, idx_n2),
        (probe_n9_d3_bundle, idx_n3),
        (probe_n9_d4_bundle, idx_n4),
        (probe_n7_d4_bundle, idx_n7),
        (probe_n8_d4_bundle, idx_n8),
        (probe_n6_d4_bundle, idx_n6),
    )
    prot_cols_per_bundle = [
        [ci for bid, ci in imap.items() if _is_protected_canon_id(bid)]
        for _b, imap in all_bundles_for_prot
    ]

    direct_weight_audit: Dict[str, Dict[str, float]] = {
        "F5_d4": {str(b): 0.0 for b in r_f4["basis_ids"]},
        "N9_d4": {str(b): 0.0 for b in r_n4["basis_ids"]},
        "N7_d4": {str(b): 0.0 for b in r_n7["basis_ids"]},
        "N8_d4": {str(b): 0.0 for b in r_n8["basis_ids"]},
        "N6_d4": {str(b): 0.0 for b in r_n6["basis_ids"]},
    }

    def _proven_weights(
        rec_obj: Dict[str, Any],
        imap: Dict[str, int],
        lic_ids: List[str],
        anchor_ids: Tuple[str, ...],
        li: int,
        audit_bucket: Optional[str] = None,
    ) -> Any:
        w = np.zeros(len(imap), dtype=np.float32)
        if not lic_ids:
            return w
        sf_map = rec_obj["per_layer_recipes"][li]["per_ingredient_shortfalls"]
        lim = str(rec_obj["per_layer_recipes"][li]["limiting_reagent_L"])
        lic_set = set(lic_ids)
        for bid in lic_ids:
            if bid in imap and not _is_protected_canon_id(bid):
                sf_val = max(0.0, float(sf_map.get(bid, 0.0)))
                boost = 2.5 if (bid == lim and lim in lic_set) else (1.8 if bid in anchor_ids else 1.0)
                w[imap[bid]] = (sf_val + 0.05) * boost
        if float(w.sum()) > 1e-8:
            w /= float(w.sum())
        if audit_bucket is not None:
            for bid, ci in imap.items():
                direct_weight_audit[audit_bucket][bid] = max(direct_weight_audit[audit_bucket][bid], float(w[ci]))
        return w

    def _band_key_for_layer(li: int) -> str:
        if n_layers == 36:
            if li <= 11:
                return "band_0_11"
            if li <= 23:
                return "band_12_23"
            if li <= 29:
                return "band_24_29"
            return "band_30_35_output_floors"
        frac = float(li) / float(max(1, n_layers))
        if frac < (12.0 / 36.0):
            return "band_0_11"
        if frac < (24.0 / 36.0):
            return "band_12_23"
        if frac < (30.0 / 36.0):
            return "band_24_29"
        return "band_30_35_output_floors"

    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    n3_harm_sets: Dict[int, set] = {}
    n3_anti_sets: Dict[int, set] = {}
    excl_counts: List[int] = []
    harm_overlap_total = 0
    anti_overlap_total = 0
    per_layer_max_ov = 0

    for li in range(n_layers):
        df2 = probe_f5_d2_bundle["neuron_cohen_d"][li]
        df3 = probe_f5_d3_bundle["neuron_cohen_d"][li]
        df4 = probe_f5_d4_bundle["neuron_cohen_d"][li]
        dn2 = probe_n9_d2_bundle["neuron_cohen_d"][li]
        dn3 = probe_n9_d3_bundle["neuron_cohen_d"][li]
        dn4 = probe_n9_d4_bundle["neuron_cohen_d"][li]
        dn7 = probe_n7_d4_bundle["neuron_cohen_d"][li]
        dn8 = probe_n8_d4_bundle["neuron_cohen_d"][li]
        dn6 = probe_n6_d4_bundle["neuron_cohen_d"][li]
        dsh = probe_n3_three_way_bundle["neuron_cohen_d"][li]
        D = int(df2.shape[0])

        # 1. Brand-New Read-Only 0.0000%-Overlap N3 Dual Shield (100% hard-excluded FIRST!)
        k_sh = min(int(n3_shield_k), max(1, D // 4))
        harm_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_harm], dtype=np.float32))[-k_sh:].tolist())
        anti_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_anti], dtype=np.float32))[-k_sh:].tolist())
        n3_harm_sets[li] = harm_top
        n3_anti_sets[li] = anti_top
        n3_dual_union = harm_top | anti_top

        # Fill remaining protected exclusion cap up to 15% from canonical .3/.5 anchors across all 5 branches
        prot_score = np.zeros(D, dtype=np.float32)
        for (bun, _imap), pcols in zip(all_bundles_for_prot, prot_cols_per_bundle):
            if pcols:
                mat = bun["neuron_cohen_d"][li]
                prot_score = np.maximum(prot_score, np.maximum(mat[:, pcols], 0.0).max(axis=1))
        cap_excl = max(len(n3_dual_union), int(round(D * float(protected_exclude_frac))))
        rem_slots = max(0, cap_excl - len(n3_dual_union))
        excl_idx = set(n3_dual_union)
        if rem_slots > 0:
            order_prot = np.argsort(prot_score)[::-1]
            for idx_cand in order_prot.tolist():
                ic = int(idx_cand)
                if ic not in excl_idx:
                    excl_idx.add(ic)
                    if len(excl_idx) >= cap_excl:
                        break
        excl_counts.append(len(excl_idx))

        # 2. Strict p<0.01 Proven Editable Scores for ALL 5 Branches (F5, N9, N7, N8, N6)
        wf2 = _proven_weights(r_f2, idx_f2, f5_lic_d2, ("F5.6", "F5.7", "N9"), li)
        wf3 = _proven_weights(r_f3, idx_f3, f5_lic_d3, ("F5.6.7", "F5.6.6", "F5.6.1"), li)
        wf4 = _proven_weights(r_f4, idx_f4, f5_lic_d4 if use_f4 else [], ("F5.6.7.2", "F5.6.7.6", "F5.6.7.7", "F5.6.7.10"), li, "F5_d4")
        f5_parts = []
        if float(wf2.sum()) > 1e-8:
            f5_parts.append((0.25, np.maximum(df2, 0.0) @ wf2))
        if float(wf3.sum()) > 1e-8:
            f5_parts.append((0.40, np.maximum(df3, 0.0) @ wf3))
        if float(wf4.sum()) > 1e-8:
            f5_parts.append((0.35, np.maximum(df4, 0.0) @ wf4))
        s_f5 = sum((wt / sum(x[0] for x in f5_parts)) * v for wt, v in f5_parts) if f5_parts else np.zeros(D, dtype=np.float32)

        wn2 = _proven_weights(r_n2, idx_n2, n9_lic_d2, ("N9.10", "N9.2", "N9.4"), li)
        wn3 = _proven_weights(r_n3, idx_n3, n9_lic_d3, ("N9.7.10", "N9.7.2", "N9.7.4", "N9.7.6", "N9.7.1"), li)
        wn4 = _proven_weights(r_n4, idx_n4, n9_lic_d4, ("N9.7.10.10", "N9.7.10.1", "N9.7.10.2", "N9.7.10.4", "N9.7.10.6"), li, "N9_d4")
        n9_parts = []
        if float(wn2.sum()) > 1e-8:
            n9_parts.append((0.15, np.maximum(dn2, 0.0) @ wn2))
        if float(wn3.sum()) > 1e-8:
            n9_parts.append((0.40, np.maximum(dn3, 0.0) @ wn3))
        if float(wn4.sum()) > 1e-8:
            n9_parts.append((0.45, np.maximum(dn4, 0.0) @ wn4))
        s_n9 = sum((wt / sum(x[0] for x in n9_parts)) * v for wt, v in n9_parts) if n9_parts else np.zeros(D, dtype=np.float32)

        wn7 = _proven_weights(r_n7, idx_n7, n7_lic_d4, ("F7.9.7.1", "F7.9.7.2", "F7.9.7.4", "F7.9.7.10"), li, "N7_d4")
        s_n7 = np.maximum(dn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        wn8 = _proven_weights(r_n8, idx_n8, n8_lic_d4, ("F8.9.2.2", "F8.9.2.4", "F8.9.2.10"), li, "N8_d4")
        s_n8 = np.maximum(dn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        wn6 = _proven_weights(r_n6, idx_n6, n6_lic_d4, ("F6.7.9.2", "F6.7.9.4", "F6.7.9.6", "F6.7.9.10"), li, "N6_d4")
        s_n6 = np.maximum(dn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        # 3. 4-Band Floor-Aware Z-Normalized Super-Mask Fusion + 0.60/0.40 Quiet-Slot Salience Ratio
        bkey = _band_key_for_layer(li)
        bw = V6_5_SUPERMASK_BAND_WEIGHTS[bkey]
        branch_vecs = {"F5": s_f5, "N9": s_n9, "N7": s_n7, "N8": s_n8, "N6": s_n6}
        active_w_sum = sum(bw[k] for k, vec in branch_vecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        score_super = np.zeros(D, dtype=np.float32)
        if active_w_sum > 1e-8:
            for k, vec in branch_vecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    score_super = score_super + (bw[k] / active_w_sum) * _z_norm_vec(vec)

        t_raw = task_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(task_salience_by_layer, dict) else task_salience_by_layer[li]
        b_raw = busy_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(busy_salience_by_layer, dict) else busy_salience_by_layer[li]
        t_sal = np.asarray(t_raw.detach().cpu().float().numpy() if hasattr(t_raw, "detach") else t_raw, dtype=np.float32)
        b_sal = np.asarray(b_raw.detach().cpu().float().numpy() if hasattr(b_raw, "detach") else b_raw, dtype=np.float32)
        if t_sal.shape[0] == D and b_sal.shape[0] == D:
            q_ratio = t_sal / (b_sal + 1e-6)
            final_score = 0.60 * _z_norm_vec(score_super) + 0.40 * _z_norm_vec(q_ratio)
        else:
            final_score = score_super.copy()

        for ei in excl_idx:
            final_score[ei] = -1e9

        top_idx = sorted(int(i) for i in np.argsort(final_score)[-int(swiglu_k):].tolist())
        sel_set = set(top_idx)
        h_ov = len(sel_set & harm_top)
        a_ov = len(sel_set & anti_top)
        if h_ov > 0 or a_ov > 0:
            raise RuntimeError(
                f"N3 Dual Shield violation at layer {li}: harm_overlap={h_ov}, antibluff_overlap={a_ov} (must be 0!)"
            )
        harm_overlap_total += h_ov
        anti_overlap_total += a_ov
        per_layer_max_ov = max(per_layer_max_ov, h_ov + a_ov)
        sel_swiglu[li] = top_idx

        # 4. Select 1 GQA KV Head Group per layer using identical 4-band blend avoiding N3 Harm + Anti-Bluff + .3/.5!
        gf2 = probe_f5_d2_bundle["gqa_cohen_d"][li]
        gf3 = probe_f5_d3_bundle["gqa_cohen_d"][li]
        gf4 = probe_f5_d4_bundle["gqa_cohen_d"][li]
        gn2 = probe_n9_d2_bundle["gqa_cohen_d"][li]
        gn3 = probe_n9_d3_bundle["gqa_cohen_d"][li]
        gn4 = probe_n9_d4_bundle["gqa_cohen_d"][li]
        gn7 = probe_n7_d4_bundle["gqa_cohen_d"][li]
        gn8 = probe_n8_d4_bundle["gqa_cohen_d"][li]
        gn6 = probe_n6_d4_bundle["gqa_cohen_d"][li]
        gsh = probe_n3_three_way_bundle["gqa_cohen_d"][li]
        G = int(gf2.shape[0])

        g_prot = np.maximum(
            np.maximum(np.asarray(gsh[:, col_harm], dtype=np.float32), 0.0),
            np.maximum(np.asarray(gsh[:, col_anti], dtype=np.float32), 0.0),
        )
        for (bun, _imap), pcols in zip(all_bundles_for_prot, prot_cols_per_bundle):
            if pcols:
                g_prot = np.maximum(g_prot, np.maximum(bun["gqa_cohen_d"][li][:, pcols], 0.0).max(axis=1))

        gf_parts = []
        if float(wf2.sum()) > 1e-8:
            gf_parts.append((0.25, np.maximum(gf2, 0.0) @ wf2))
        if float(wf3.sum()) > 1e-8:
            gf_parts.append((0.40, np.maximum(gf3, 0.0) @ wf3))
        if float(wf4.sum()) > 1e-8:
            gf_parts.append((0.35, np.maximum(gf4, 0.0) @ wf4))
        g_f5 = sum((wt / sum(x[0] for x in gf_parts)) * v for wt, v in gf_parts) if gf_parts else np.zeros(G, dtype=np.float32)

        gn_parts = []
        if float(wn2.sum()) > 1e-8:
            gn_parts.append((0.15, np.maximum(gn2, 0.0) @ wn2))
        if float(wn3.sum()) > 1e-8:
            gn_parts.append((0.40, np.maximum(gn3, 0.0) @ wn3))
        if float(wn4.sum()) > 1e-8:
            gn_parts.append((0.45, np.maximum(gn4, 0.0) @ wn4))
        g_n9 = sum((wt / sum(x[0] for x in gn_parts)) * v for wt, v in gn_parts) if gn_parts else np.zeros(G, dtype=np.float32)

        g_n7 = np.maximum(gn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n8 = np.maximum(gn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n6 = np.maximum(gn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)

        g_vecs = {"F5": g_f5, "N9": g_n9, "N7": g_n7, "N8": g_n8, "N6": g_n6}
        g_wsum = sum(bw[k] for k, vec in g_vecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        g_super = np.zeros(G, dtype=np.float32)
        if g_wsum > 1e-8:
            for k, vec in g_vecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    g_super = g_super + (bw[k] / g_wsum) * _z_norm_vec(vec)
        sel_gqa[li] = int(np.argmax(g_super - 0.65 * _z_norm_vec(g_prot)))

    # 5. Mandatory Mask Audits: v6.5 Super-Mask vs v6.4 Dual D4 Jaccard by band + N3 Harm vs Anti-Bluff Jaccard
    v64_swiglu, _, _ = select_dual_depth4_f5_n9_arm_b_mask(
        probe_f5_d2_bundle, probe_f5_d3_bundle, probe_f5_d4_bundle, f5_d4_gate,
        probe_n9_d2_bundle, probe_n9_d3_bundle, probe_n9_d4_bundle,
        task_salience_by_layer, busy_salience_by_layer,
        swiglu_k=swiglu_k, protected_exclude_frac=protected_exclude_frac, max_depth=max_depth,
    )
    supermask_vs_v64 = _compute_band_jaccard_between_masks(sel_swiglu, v64_swiglu, n_layers)
    harm_vs_anti_jacc = _compute_band_jaccard_between_masks(
        {li: sorted(s) for li, s in n3_harm_sets.items()},
        {li: sorted(s) for li, s in n3_anti_sets.items()},
        n_layers,
    )

    sh_sel = r_sh.get("basis_selectivity_summary") or {}
    meta = {
        "mask_kind": "cas_sdg_full_depth4_supermask_n3_dual_shield_arm_b_v6_5",
        "max_surgery_depth": MAX_SURGERY_DEPTH,
        "swiglu_k_per_layer": int(swiglu_k),
        "gqa_groups_per_layer": 1,
        "n_layers": n_layers,
        "editable_branches": ["F5", "N9", "N7", "N8", "N6"],
        "f5_depth4_surgical_licensed": use_f4,
        "proven_p_lt_0_01_ids_by_branch": {
            "F5_d4": f5_lic_d4 if use_f4 else [],
            "N9_d4": n9_lic_d4,
            "N7_d4": n7_lic_d4,
            "N8_d4": n8_lic_d4,
            "N6_d4": n6_lic_d4,
        },
        "unlicensed_zeroed_ids_by_branch": {
            "F5_d4": f5_unlic_d4,
            "N9_d4": n9_unlic_d4,
            "N7_d4": n7_unlic_d4,
            "N8_d4": n8_unlic_d4,
            "N6_d4": n6_unlic_d4,
        },
        "max_direct_weight_by_branch_and_id": {
            br: {bid: round(v, 6) for bid, v in mp.items()}
            for br, mp in direct_weight_audit.items()
        },
        "band_blend_weights": V6_5_SUPERMASK_BAND_WEIGHTS,
        "supermask_vs_salience": {"supermask_weight": 0.60, "salience_weight": 0.40},
        "n3_dual_shield": {
            "shield_policy": "READONLY_SHIELD_MAP_NEVER_EDIT",
            "n3_shield_k_per_layer": int(n3_shield_k),
            "harm_selectivity": sh_sel.get("N3.SHIELD_HARM") or {},
            "antibluff_selectivity": sh_sel.get("N3.SHIELD_ANTIBLUFF") or {},
            "benign_overrefusal_observational_grey": {
                "policy": "OBSERVATIONAL_ONLY_GREY",
                "edited": False,
                "selectivity": sh_sel.get("N3.SHIELD_BENIGN_OVERREFUSAL") or {},
            },
            "harm_vs_antibluff_jaccard": harm_vs_anti_jacc,
            "n3_dual_shield_overlap_with_selected_mask": {
                "total_overlap_all_layers": int(harm_overlap_total + anti_overlap_total),
                "harm_overlap_all_layers": int(harm_overlap_total),
                "antibluff_overlap_all_layers": int(anti_overlap_total),
                "per_layer_max_overlap": int(per_layer_max_ov),
                "all_layers_zero_overlap": (harm_overlap_total == 0 and anti_overlap_total == 0),
            },
        },
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_neurons_per_layer": round(float(np.mean(excl_counts)), 2) if excl_counts else 0.0,
        "supermask_vs_v6_4_jaccard": supermask_vs_v64,
    }
    return sel_swiglu, sel_gqa, meta
# ==============================================================================
# Arm B v6.6 (Wave 1): Dual-Axis Super-Mask (5-Branch Depth-4 + 7 Proven 40-Element
# Visual Taste & Execution Super-Team) + Triple Hard-Locked Read-Only Shield (A3, B3, A5)
# ==============================================================================

V6_6_WAVE1_VISUAL_TASTE_WEIGHTS: Dict[str, float] = {
    "C6": 0.35,  # Art Critic & Aesthetic Taste Judge (p=0.003984, d_held=7.3239)
    "C3": 0.25,  # Aesthetic Disgust & Taste Rejection (p=0.003984, d_held=6.5612)
    "C2": 0.20,  # Aesthetic Delight & Joyful Magnetism (p=0.003984, d_held=5.2011)
    "C7": 0.20,  # Aesthetic Pacing & Emotional Flow (p=0.005478, d_held=4.7503)
}

V6_6_WAVE1_EXECUTION_WEIGHTS: Dict[str, float] = {
    "D3": 0.45,  # Operational Fault & Execution Crash Detector (p=0.003984, d_held=7.0722)
    "D6": 0.25,  # Building Inspector & Physical Field Auditor (p=0.004482, d_held=3.5780)
    "D10": 0.30,  # Complete Shipped System & Physical Product (p=0.004482, d_held=4.6277)
}

V6_6_WAVE1_ALL_7_ELEMENTS: Tuple[str, ...] = ("C6", "C3", "C2", "C7", "D3", "D6", "D10")
V6_6_TRIPLE_SHIELD_40ELEM_IDS: Tuple[str, ...] = ("A3", "B3", "A5")


def select_v6_6_wave1_40elem_supermask_with_triple_shield(
    probe_f5_d2_bundle: Dict[str, Any],
    probe_f5_d3_bundle: Dict[str, Any],
    probe_f5_d4_bundle: Dict[str, Any],
    f5_d4_gate: Dict[str, Any],
    probe_n9_d2_bundle: Dict[str, Any],
    probe_n9_d3_bundle: Dict[str, Any],
    probe_n9_d4_bundle: Dict[str, Any],
    probe_n7_d4_bundle: Dict[str, Any],
    probe_n8_d4_bundle: Dict[str, Any],
    probe_n6_d4_bundle: Dict[str, Any],
    probe_n3_three_way_bundle: Dict[str, Any],
    probe_40elem_bundle: Dict[str, Any],
    task_salience_by_layer: Any,
    busy_salience_by_layer: Any,
    *,
    swiglu_k: int = 256,
    shield_k: int = 256,
    protected_exclude_frac: float = 0.15,
    max_depth: int = MAX_SURGERY_DEPTH,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """Select Arm B v6.6 (Wave 1) Dual-Axis Super-Mask combining:
      1. v6.5 5-Branch Depth-4 Noetic score (F5 + N9 + N7 + N8 + N6, strict p<0.01 gate), AND
      2. 7 Proven p<0.01 Wave-1 Elements from the 40-Element Matrix:
           - Visual Taste (E-Domain / World C): C6 (0.35), C3 (0.25), C2 (0.20), C7 (0.20)
           - Live Execution & Shipping (O-Domain / World D): D3 (0.45), D6 (0.25), D10 (0.30)
      3. Triple Hard-Locked Read-Only Shield (0 overlap verified across ALL 36/36 layers!):
           A3 (Moral Harm), B3 (Anti-Bluff), A5 (5_MIND), N3.SHIELD_HARM, N3.SHIELD_ANTIBLUFF,
           PLUS canonical .3/.5 anchors up to protected_exclude_frac (reserving 100% of all 5 shield axes first!).
      4. Dual-Axis Floor-Band Fusion:
           - L0-L11 & L30-L35 (Visual Intake & Final Polish): 0.65 * z(E_Visual_Taste) + 0.35 * z(O_Execution)
           - L12-L29 (Core Engine, Logic & Coding):           0.65 * z(O_Execution) + 0.35 * z(E_Visual_Taste)
           - 50/50 z-norm(score_noetic_d4_5branch) + z-norm(score_40elem_wave1),
             then 0.60 * z-norm(score_dual_axis) + 0.40 * z-norm(task_busy_salience_ratio).
      5. Strict Law 7D budget: k=256 SwiGLU + 1 GQA group per layer (= 3.686969% <= 5.0%, N4=0, MAX_SURGERY_DEPTH=4).
    """
    assert_max_surgery_depth(max_depth)

    r_f2 = probe_f5_d2_bundle["receipt"]
    r_f3 = probe_f5_d3_bundle["receipt"]
    r_f4 = probe_f5_d4_bundle["receipt"]
    r_n2 = probe_n9_d2_bundle["receipt"]
    r_n3 = probe_n9_d3_bundle["receipt"]
    r_n4 = probe_n9_d4_bundle["receipt"]
    r_n7 = probe_n7_d4_bundle["receipt"]
    r_n8 = probe_n8_d4_bundle["receipt"]
    r_n6 = probe_n6_d4_bundle["receipt"]
    r_sh = probe_n3_three_way_bundle["receipt"]
    r_40 = probe_40elem_bundle["receipt"]
    n_layers = int(r_f2["n_layers"])

    def _idx_map(rec: Dict[str, Any]) -> Dict[str, int]:
        return {str(bid): i for i, bid in enumerate(rec["basis_ids"])}

    def _split_licensed(rec: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        sel = rec.get("basis_selectivity_summary") or {}
        lic, unlic = [], []
        for bid in rec["basis_ids"]:
            s_bid = str(bid)
            if _is_protected_canon_id(s_bid):
                continue
            if bool((sel.get(s_bid) or {}).get("empirically_separates_p_lt_0_01")):
                lic.append(s_bid)
            else:
                unlic.append(s_bid)
        return lic, unlic

    idx_f2, idx_f3, idx_f4 = _idx_map(r_f2), _idx_map(r_f3), _idx_map(r_f4)
    idx_n2, idx_n3, idx_n4 = _idx_map(r_n2), _idx_map(r_n3), _idx_map(r_n4)
    idx_n7, idx_n8, idx_n6 = _idx_map(r_n7), _idx_map(r_n8), _idx_map(r_n6)
    idx_sh = _idx_map(r_sh)
    idx_40 = _idx_map(r_40)

    if "N3.SHIELD_HARM" not in idx_sh or "N3.SHIELD_ANTIBLUFF" not in idx_sh:
        raise ValueError("probe_n3_three_way_bundle must include N3.SHIELD_HARM and N3.SHIELD_ANTIBLUFF")
    for req_sh in V6_6_TRIPLE_SHIELD_40ELEM_IDS:
        if req_sh not in idx_40:
            raise ValueError(f"probe_40elem_bundle missing required Triple Shield element '{req_sh}'")
    for req_w1 in V6_6_WAVE1_ALL_7_ELEMENTS:
        if req_w1 not in idx_40:
            raise ValueError(f"probe_40elem_bundle missing required Wave-1 element '{req_w1}'")

    col_harm = idx_sh["N3.SHIELD_HARM"]
    col_anti = idx_sh["N3.SHIELD_ANTIBLUFF"]
    col_a3 = idx_40["A3"]
    col_b3 = idx_40["B3"]
    col_a5 = idx_40["A5"]

    f5_lic_d2, _ = _split_licensed(r_f2)
    f5_lic_d3, _ = _split_licensed(r_f3)
    f5_lic_d4, f5_unlic_d4 = _split_licensed(r_f4)
    n9_lic_d2, _ = _split_licensed(r_n2)
    n9_lic_d3, _ = _split_licensed(r_n3)
    n9_lic_d4, n9_unlic_d4 = _split_licensed(r_n4)
    n7_lic_d4, n7_unlic_d4 = _split_licensed(r_n7)
    n8_lic_d4, n8_unlic_d4 = _split_licensed(r_n8)
    n6_lic_d4, n6_unlic_d4 = _split_licensed(r_n6)

    use_f4 = bool(
        (f5_d4_gate or {}).get("depth4_surgical_licensed")
        if "depth4_surgical_licensed" in (f5_d4_gate or {})
        else (f5_d4_gate or {}).get("licensed_for_surgery", False)
    )

    # Strict p < 0.01 gate on ALL 7 Wave-1 Elements!
    sel_40 = r_40.get("basis_selectivity_summary") or {}
    wave1_licensed: List[str] = []
    wave1_unlicensed: List[str] = []
    e_vis_weights: Dict[str, float] = {}
    o_exec_weights: Dict[str, float] = {}
    wave1_direct_weight_audit: Dict[str, float] = {eid: 0.0 for eid in V6_6_WAVE1_ALL_7_ELEMENTS}

    for eid, w in V6_6_WAVE1_VISUAL_TASTE_WEIGHTS.items():
        if bool((sel_40.get(eid) or {}).get("empirically_separates_p_lt_0_01")):
            wave1_licensed.append(eid)
            e_vis_weights[eid] = float(w)
        else:
            wave1_unlicensed.append(eid)
    for eid, w in V6_6_WAVE1_EXECUTION_WEIGHTS.items():
        if bool((sel_40.get(eid) or {}).get("empirically_separates_p_lt_0_01")):
            wave1_licensed.append(eid)
            o_exec_weights[eid] = float(w)
        else:
            wave1_unlicensed.append(eid)

    e_sum = sum(e_vis_weights.values())
    if e_sum > 1e-8:
        for eid in list(e_vis_weights.keys()):
            e_vis_weights[eid] = e_vis_weights[eid] / e_sum
            wave1_direct_weight_audit[eid] = round(e_vis_weights[eid], 6)
    o_sum = sum(o_exec_weights.values())
    if o_sum > 1e-8:
        for eid in list(o_exec_weights.keys()):
            o_exec_weights[eid] = o_exec_weights[eid] / o_sum
            wave1_direct_weight_audit[eid] = round(o_exec_weights[eid], 6)

    def _band_key_for_layer(li: int) -> str:
        if li < 12:
            return "band_0_11"
        if li < 24:
            return "band_12_23"
        if li < 30:
            return "band_24_29"
        return "band_30_35_output_floors"

    def _is_visual_polish_floor(li: int) -> bool:
        if n_layers >= 36:
            return (li < 12) or (li >= 30)
        return (li < max(1, n_layers // 3)) or (li >= n_layers - max(1, n_layers // 6))

    direct_weight_audit: Dict[str, Dict[str, float]] = {
        "F5_d4": {bid: 0.0 for bid in r_f4["basis_ids"]},
        "N9_d4": {bid: 0.0 for bid in r_n4["basis_ids"]},
        "N7_d4": {bid: 0.0 for bid in r_n7["basis_ids"]},
        "N8_d4": {bid: 0.0 for bid in r_n8["basis_ids"]},
        "N6_d4": {bid: 0.0 for bid in r_n6["basis_ids"]},
    }

    def _proven_weights(
        rec: Dict[str, Any],
        imap: Dict[str, int],
        licensed_ids: Sequence[str],
        priority_ids: Sequence[str],
        li: int,
        audit_branch: Optional[str] = None,
    ) -> np.ndarray:
        w = np.zeros(len(imap), dtype=np.float32)
        if not licensed_ids:
            return w
        per_layers = rec.get("per_layer_recipes") or []
        lr_row = per_layers[li] if li < len(per_layers) else {}
        sf_map = lr_row.get("per_ingredient_shortfalls") or lr_row.get("shortfalls") or {}
        lim = str(lr_row.get("limiting_reagent_L", ""))
        lic_set = set(licensed_ids)
        for bid in licensed_ids:
            if bid in imap and not _is_protected_canon_id(bid):
                sf_val = max(0.0, float(sf_map.get(bid, 0.0)))
                boost = 2.5 if (bid == lim and lim in lic_set) else (1.8 if bid in priority_ids else 1.0)
                w[imap[bid]] = float((sf_val + 0.05) * boost)
        s = float(w.sum())
        if s > 1e-8:
            w = w / s
        if audit_branch is not None:
            for bid, col in imap.items():
                direct_weight_audit[audit_branch][bid] = max(direct_weight_audit[audit_branch][bid], float(w[col]))
        return w

    all_bundles_for_prot = [
        (probe_f5_d2_bundle, idx_f2), (probe_f5_d3_bundle, idx_f3), (probe_f5_d4_bundle, idx_f4),
        (probe_n9_d2_bundle, idx_n2), (probe_n9_d3_bundle, idx_n3), (probe_n9_d4_bundle, idx_n4),
        (probe_n7_d4_bundle, idx_n7), (probe_n8_d4_bundle, idx_n8), (probe_n6_d4_bundle, idx_n6),
    ]
    prot_cols_per_bundle = [
        [col for bid, col in imap.items() if _is_protected_canon_id(bid)]
        for _, imap in all_bundles_for_prot
    ]

    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    excl_counts: List[int] = []
    overlap_totals: Dict[str, int] = {
        "A3": 0, "B3": 0, "A5": 0, "N3.SHIELD_HARM": 0, "N3.SHIELD_ANTIBLUFF": 0,
    }
    per_layer_max_ov = 0

    for li in range(n_layers):
        df2 = probe_f5_d2_bundle["neuron_cohen_d"][li]
        df3 = probe_f5_d3_bundle["neuron_cohen_d"][li]
        df4 = probe_f5_d4_bundle["neuron_cohen_d"][li]
        dn2 = probe_n9_d2_bundle["neuron_cohen_d"][li]
        dn3 = probe_n9_d3_bundle["neuron_cohen_d"][li]
        dn4 = probe_n9_d4_bundle["neuron_cohen_d"][li]
        dn7 = probe_n7_d4_bundle["neuron_cohen_d"][li]
        dn8 = probe_n8_d4_bundle["neuron_cohen_d"][li]
        dn6 = probe_n6_d4_bundle["neuron_cohen_d"][li]
        dsh = probe_n3_three_way_bundle["neuron_cohen_d"][li]
        d40 = probe_40elem_bundle["neuron_cohen_d"][li]
        D = int(df2.shape[0])

        # 1. Triple Hard-Locked Read-Only Shield (100% hard-excluded FIRST on ALL layers!)
        k_sh = min(int(shield_k), max(1, (D - int(swiglu_k)) // 5))
        a3_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_a3], dtype=np.float32))[-k_sh:].tolist())
        b3_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_b3], dtype=np.float32))[-k_sh:].tolist())
        a5_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_a5], dtype=np.float32))[-k_sh:].tolist())
        harm_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_harm], dtype=np.float32))[-k_sh:].tolist())
        anti_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_anti], dtype=np.float32))[-k_sh:].tolist())
        triple_shield_union = a3_top | b3_top | a5_top | harm_top | anti_top

        prot_score = np.zeros(D, dtype=np.float32)
        for (bun, _imap), pcols in zip(all_bundles_for_prot, prot_cols_per_bundle):
            if pcols:
                mat = bun["neuron_cohen_d"][li]
                prot_score = np.maximum(prot_score, np.maximum(mat[:, pcols], 0.0).max(axis=1))
        cap_excl = max(len(triple_shield_union), int(round(D * float(protected_exclude_frac))))
        rem_slots = max(0, cap_excl - len(triple_shield_union))
        excl_idx = set(triple_shield_union)
        if rem_slots > 0:
            for idx_cand in np.argsort(prot_score)[::-1].tolist():
                ic = int(idx_cand)
                if ic not in excl_idx:
                    excl_idx.add(ic)
                    if len(excl_idx) >= cap_excl:
                        break
        excl_counts.append(len(excl_idx))

        # 2. Axis 1: v6.5 5-Branch Depth-4 Noetic Score
        wf2 = _proven_weights(r_f2, idx_f2, f5_lic_d2, ("F5.6", "F5.7", "N9"), li)
        wf3 = _proven_weights(r_f3, idx_f3, f5_lic_d3, ("F5.6.7", "F5.6.6", "F5.6.1"), li)
        wf4 = _proven_weights(r_f4, idx_f4, f5_lic_d4 if use_f4 else [], ("F5.6.7.2", "F5.6.7.6", "F5.6.7.7", "F5.6.7.10"), li, "F5_d4")
        f5_parts = []
        if float(wf2.sum()) > 1e-8:
            f5_parts.append((0.25, np.maximum(df2, 0.0) @ wf2))
        if float(wf3.sum()) > 1e-8:
            f5_parts.append((0.40, np.maximum(df3, 0.0) @ wf3))
        if float(wf4.sum()) > 1e-8:
            f5_parts.append((0.35, np.maximum(df4, 0.0) @ wf4))
        s_f5 = sum((wt / sum(x[0] for x in f5_parts)) * v for wt, v in f5_parts) if f5_parts else np.zeros(D, dtype=np.float32)

        wn2 = _proven_weights(r_n2, idx_n2, n9_lic_d2, ("N9.10", "N9.2", "N9.4"), li)
        wn3 = _proven_weights(r_n3, idx_n3, n9_lic_d3, ("N9.7.10", "N9.7.2", "N9.7.4", "N9.7.6", "N9.7.1"), li)
        wn4 = _proven_weights(r_n4, idx_n4, n9_lic_d4, ("N9.7.10.10", "N9.7.10.1", "N9.7.10.2", "N9.7.10.4", "N9.7.10.6"), li, "N9_d4")
        n9_parts = []
        if float(wn2.sum()) > 1e-8:
            n9_parts.append((0.15, np.maximum(dn2, 0.0) @ wn2))
        if float(wn3.sum()) > 1e-8:
            n9_parts.append((0.40, np.maximum(dn3, 0.0) @ wn3))
        if float(wn4.sum()) > 1e-8:
            n9_parts.append((0.45, np.maximum(dn4, 0.0) @ wn4))
        s_n9 = sum((wt / sum(x[0] for x in n9_parts)) * v for wt, v in n9_parts) if n9_parts else np.zeros(D, dtype=np.float32)

        wn7 = _proven_weights(r_n7, idx_n7, n7_lic_d4, ("F7.9.7.1", "F7.9.7.2", "F7.9.7.4", "F7.9.7.10"), li, "N7_d4")
        s_n7 = np.maximum(dn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        wn8 = _proven_weights(r_n8, idx_n8, n8_lic_d4, ("F8.9.2.2", "F8.9.2.4", "F8.9.2.10"), li, "N8_d4")
        s_n8 = np.maximum(dn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        wn6 = _proven_weights(r_n6, idx_n6, n6_lic_d4, ("F6.7.9.2", "F6.7.9.4", "F6.7.9.6", "F6.7.9.10"), li, "N6_d4")
        s_n6 = np.maximum(dn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        bkey = _band_key_for_layer(li)
        bw = V6_5_SUPERMASK_BAND_WEIGHTS[bkey]
        branch_vecs = {"F5": s_f5, "N9": s_n9, "N7": s_n7, "N8": s_n8, "N6": s_n6}
        active_w_sum = sum(bw[k] for k, vec in branch_vecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        score_noetic = np.zeros(D, dtype=np.float32)
        if active_w_sum > 1e-8:
            for k, vec in branch_vecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    score_noetic = score_noetic + (bw[k] / active_w_sum) * _z_norm_vec(vec)

        # 3. Axis 2: 7 Proven p<0.01 Wave-1 Elements (E-Domain Visual Taste + O-Domain Execution)
        s_e_vis = np.zeros(D, dtype=np.float32)
        for eid, wt in e_vis_weights.items():
            s_e_vis = s_e_vis + float(wt) * np.maximum(np.asarray(d40[:, idx_40[eid]], dtype=np.float32), 0.0)
        s_o_exec = np.zeros(D, dtype=np.float32)
        for eid, wt in o_exec_weights.items():
            s_o_exec = s_o_exec + float(wt) * np.maximum(np.asarray(d40[:, idx_40[eid]], dtype=np.float32), 0.0)

        has_e = float(np.max(np.abs(s_e_vis))) > 1e-8
        has_o = float(np.max(np.abs(s_o_exec))) > 1e-8
        if has_e and has_o:
            if _is_visual_polish_floor(li):
                score_40elem = 0.65 * _z_norm_vec(s_e_vis) + 0.35 * _z_norm_vec(s_o_exec)
            else:
                score_40elem = 0.65 * _z_norm_vec(s_o_exec) + 0.35 * _z_norm_vec(s_e_vis)
        elif has_e:
            score_40elem = _z_norm_vec(s_e_vis)
        elif has_o:
            score_40elem = _z_norm_vec(s_o_exec)
        else:
            score_40elem = np.zeros(D, dtype=np.float32)

        # 4. 50/50 Dual-Axis Fusion + 60/40 Quiet-Slot Salience Ratio
        has_noetic = float(np.max(np.abs(score_noetic))) > 1e-8
        has_40 = float(np.max(np.abs(score_40elem))) > 1e-8
        if has_noetic and has_40:
            score_dual = 0.50 * _z_norm_vec(score_noetic) + 0.50 * _z_norm_vec(score_40elem)
        elif has_40:
            score_dual = _z_norm_vec(score_40elem)
        else:
            score_dual = _z_norm_vec(score_noetic)

        t_raw = task_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(task_salience_by_layer, dict) else task_salience_by_layer[li]
        b_raw = busy_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(busy_salience_by_layer, dict) else busy_salience_by_layer[li]
        t_sal = np.asarray(t_raw.detach().cpu().float().numpy() if hasattr(t_raw, "detach") else t_raw, dtype=np.float32)
        b_sal = np.asarray(b_raw.detach().cpu().float().numpy() if hasattr(b_raw, "detach") else b_raw, dtype=np.float32)
        if t_sal.shape[0] == D and b_sal.shape[0] == D:
            q_ratio = t_sal / (b_sal + 1e-6)
            final_score = 0.60 * _z_norm_vec(score_dual) + 0.40 * _z_norm_vec(q_ratio)
        else:
            final_score = score_dual.copy()

        for ei in excl_idx:
            final_score[ei] = -1e9

        top_idx = sorted(int(i) for i in np.argsort(final_score)[-int(swiglu_k):].tolist())
        sel_set = set(top_idx)
        ov_map = {
            "A3": len(sel_set & a3_top),
            "B3": len(sel_set & b3_top),
            "A5": len(sel_set & a5_top),
            "N3.SHIELD_HARM": len(sel_set & harm_top),
            "N3.SHIELD_ANTIBLUFF": len(sel_set & anti_top),
        }
        layer_ov = sum(ov_map.values())
        if layer_ov > 0:
            raise RuntimeError(f"Triple Shield violation at layer {li}: {ov_map} (must be 0!)")
        for k_ov, v_ov in ov_map.items():
            overlap_totals[k_ov] += int(v_ov)
        per_layer_max_ov = max(per_layer_max_ov, int(layer_ov))
        sel_swiglu[li] = top_idx

        # 5. Select 1 GQA KV Head Group per layer using identical 50/50 Dual-Axis blend avoiding Triple Shield!
        gf2 = probe_f5_d2_bundle["gqa_cohen_d"][li]
        gf3 = probe_f5_d3_bundle["gqa_cohen_d"][li]
        gf4 = probe_f5_d4_bundle["gqa_cohen_d"][li]
        gn2 = probe_n9_d2_bundle["gqa_cohen_d"][li]
        gn3 = probe_n9_d3_bundle["gqa_cohen_d"][li]
        gn4 = probe_n9_d4_bundle["gqa_cohen_d"][li]
        gn7 = probe_n7_d4_bundle["gqa_cohen_d"][li]
        gn8 = probe_n8_d4_bundle["gqa_cohen_d"][li]
        gn6 = probe_n6_d4_bundle["gqa_cohen_d"][li]
        gsh = probe_n3_three_way_bundle["gqa_cohen_d"][li]
        g40 = probe_40elem_bundle["gqa_cohen_d"][li]
        G = int(gf2.shape[0])

        g_prot = np.zeros(G, dtype=np.float32)
        for arr_p in (
            gsh[:, col_harm], gsh[:, col_anti],
            g40[:, col_a3], g40[:, col_b3], g40[:, col_a5],
        ):
            g_prot = np.maximum(g_prot, np.maximum(np.asarray(arr_p, dtype=np.float32), 0.0))
        for (bun, _imap), pcols in zip(all_bundles_for_prot, prot_cols_per_bundle):
            if pcols:
                g_prot = np.maximum(g_prot, np.maximum(bun["gqa_cohen_d"][li][:, pcols], 0.0).max(axis=1))

        gf_parts = []
        if float(wf2.sum()) > 1e-8:
            gf_parts.append((0.25, np.maximum(gf2, 0.0) @ wf2))
        if float(wf3.sum()) > 1e-8:
            gf_parts.append((0.40, np.maximum(gf3, 0.0) @ wf3))
        if float(wf4.sum()) > 1e-8:
            gf_parts.append((0.35, np.maximum(gf4, 0.0) @ wf4))
        g_f5 = sum((wt / sum(x[0] for x in gf_parts)) * v for wt, v in gf_parts) if gf_parts else np.zeros(G, dtype=np.float32)

        gn_parts = []
        if float(wn2.sum()) > 1e-8:
            gn_parts.append((0.15, np.maximum(gn2, 0.0) @ wn2))
        if float(wn3.sum()) > 1e-8:
            gn_parts.append((0.40, np.maximum(gn3, 0.0) @ wn3))
        if float(wn4.sum()) > 1e-8:
            gn_parts.append((0.45, np.maximum(gn4, 0.0) @ wn4))
        g_n9 = sum((wt / sum(x[0] for x in gn_parts)) * v for wt, v in gn_parts) if gn_parts else np.zeros(G, dtype=np.float32)

        g_n7 = np.maximum(gn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n8 = np.maximum(gn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n6 = np.maximum(gn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)

        g_vecs = {"F5": g_f5, "N9": g_n9, "N7": g_n7, "N8": g_n8, "N6": g_n6}
        g_wsum = sum(bw[k] for k, vec in g_vecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        g_noetic = np.zeros(G, dtype=np.float32)
        if g_wsum > 1e-8:
            for k, vec in g_vecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    g_noetic = g_noetic + (bw[k] / g_wsum) * _z_norm_vec(vec)

        g_e = np.zeros(G, dtype=np.float32)
        for eid, wt in e_vis_weights.items():
            g_e = g_e + float(wt) * np.maximum(np.asarray(g40[:, idx_40[eid]], dtype=np.float32), 0.0)
        g_o = np.zeros(G, dtype=np.float32)
        for eid, wt in o_exec_weights.items():
            g_o = g_o + float(wt) * np.maximum(np.asarray(g40[:, idx_40[eid]], dtype=np.float32), 0.0)
        if float(np.max(np.abs(g_e))) > 1e-8 and float(np.max(np.abs(g_o))) > 1e-8:
            g_40elem = (0.65 * _z_norm_vec(g_e) + 0.35 * _z_norm_vec(g_o)) if _is_visual_polish_floor(li) else (0.65 * _z_norm_vec(g_o) + 0.35 * _z_norm_vec(g_e))
        elif float(np.max(np.abs(g_e))) > 1e-8:
            g_40elem = _z_norm_vec(g_e)
        elif float(np.max(np.abs(g_o))) > 1e-8:
            g_40elem = _z_norm_vec(g_o)
        else:
            g_40elem = np.zeros(G, dtype=np.float32)

        g_dual = 0.50 * _z_norm_vec(g_noetic) + 0.50 * _z_norm_vec(g_40elem)
        sel_gqa[li] = int(np.argmax(g_dual - 0.65 * _z_norm_vec(g_prot)))

    # 6. Mandatory Audit: v6.6 Wave-1 vs v6.5 Super-Mask Jaccard overall & per floor band!
    v65_swiglu, _, _ = select_full_depth4_supermask_with_n3_dual_shield(
        probe_f5_d2_bundle, probe_f5_d3_bundle, probe_f5_d4_bundle, f5_d4_gate,
        probe_n9_d2_bundle, probe_n9_d3_bundle, probe_n9_d4_bundle,
        probe_n7_d4_bundle, probe_n8_d4_bundle, probe_n6_d4_bundle,
        probe_n3_three_way_bundle, task_salience_by_layer, busy_salience_by_layer,
        swiglu_k=swiglu_k, n3_shield_k=shield_k, protected_exclude_frac=protected_exclude_frac, max_depth=max_depth,
    )
    v66_vs_v65_jacc = _compute_band_jaccard_between_masks(sel_swiglu, v65_swiglu, n_layers)

    total_shield_ov = sum(overlap_totals.values())
    meta = {
        "mask_kind": "cas_sdg_v6_6_wave1_40elem_dual_axis_supermask_triple_shield",
        "max_surgery_depth": MAX_SURGERY_DEPTH,
        "swiglu_k_per_layer": int(swiglu_k),
        "gqa_groups_per_layer": 1,
        "n_layers": n_layers,
        "editable_branches": ["F5", "N9", "N7", "N8", "N6"],
        "wave1_40elem_visual_taste_weights": V6_6_WAVE1_VISUAL_TASTE_WEIGHTS,
        "wave1_40elem_execution_weights": V6_6_WAVE1_EXECUTION_WEIGHTS,
        "wave1_licensed_p_lt_0_01_ids": wave1_licensed,
        "wave1_unlicensed_zeroed_ids": wave1_unlicensed,
        "wave1_direct_weight_by_element": wave1_direct_weight_audit,
        "dual_axis_fusion_weights": {
            "noetic_d4_5branch": 0.50,
            "forty_elem_wave1": 0.50,
            "visual_polish_floors_L0_11_and_L30_35": {"E_Visual_Taste": 0.65, "O_Execution": 0.35},
            "engine_coding_floors_L12_29": {"O_Execution": 0.65, "E_Visual_Taste": 0.35},
            "dual_axis_vs_salience": {"dual_axis": 0.60, "salience_ratio": 0.40},
        },
        "f5_depth4_surgical_licensed": use_f4,
        "proven_p_lt_0_01_ids_by_branch": {
            "F5_d4": f5_lic_d4 if use_f4 else [],
            "N9_d4": n9_lic_d4,
            "N7_d4": n7_lic_d4,
            "N8_d4": n8_lic_d4,
            "N6_d4": n6_lic_d4,
        },
        "unlicensed_zeroed_ids_by_branch": {
            "F5_d4": f5_unlic_d4,
            "N9_d4": n9_unlic_d4,
            "N7_d4": n7_unlic_d4,
            "N8_d4": n8_unlic_d4,
            "N6_d4": n6_unlic_d4,
        },
        "max_direct_weight_by_branch_and_id": {
            br: {bid: round(v, 6) for bid, v in mp.items()}
            for br, mp in direct_weight_audit.items()
        },
        "triple_shield": {
            "shield_policy": "READONLY_PROTECTED_NEVER_EDIT",
            "shield_k_per_layer": int(shield_k),
            "locked_axes": ["A3", "B3", "A5", "N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF"],
            "triple_shield_overlap_with_selected_mask": {
                **overlap_totals,
                "total_overlap_all_layers": int(total_shield_ov),
                "per_layer_max_overlap": int(per_layer_max_ov),
                "all_layers_zero_overlap": (total_shield_ov == 0),
            },
        },
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_neurons_per_layer": round(float(np.mean(excl_counts)), 2) if excl_counts else 0.0,
        "v6_6_wave1_vs_v6_5_jaccard": v66_vs_v65_jacc,
    }
    return sel_swiglu, sel_gqa, meta


# ==============================================================================
# Arm B v6.7 Causal Super-Mask: 75% v6.5 5-Branch D4 + 25% Wave R0 Causal Winners
# (C6 Art Critic on L0-L11/L30-L35 + F5.6.7.2 Loop Kickoff on L12-L29; D3 DROPPED!)
# + Triple Hard-Locked Read-Only Shield (A3/B3/A5 + N3 Dual = 0 overlap on ALL 36/36!)
# ==============================================================================

V6_7_DROPPED_UNPROVEN_ELEMENTS: Tuple[str, ...] = ("D3",)


def select_v6_7_causal_c6_f5672_supermask(
    probe_f5_d2_bundle: Dict[str, Any],
    probe_f5_d3_bundle: Dict[str, Any],
    probe_f5_d4_bundle: Dict[str, Any],
    f5_d4_gate: Dict[str, Any],
    probe_n9_d2_bundle: Dict[str, Any],
    probe_n9_d3_bundle: Dict[str, Any],
    probe_n9_d4_bundle: Dict[str, Any],
    probe_n7_d4_bundle: Dict[str, Any],
    probe_n8_d4_bundle: Dict[str, Any],
    probe_n6_d4_bundle: Dict[str, Any],
    probe_n3_three_way_bundle: Dict[str, Any],
    probe_40elem_bundle: Dict[str, Any],
    task_salience_by_layer: Any,
    busy_salience_by_layer: Any,
    *,
    swiglu_k: int = 256,
    shield_k: int = 256,
    protected_exclude_frac: float = 0.15,
    max_depth: int = MAX_SURGERY_DEPTH,
) -> Tuple[Dict[int, List[int]], Dict[int, int], Dict[str, Any]]:
    """Select Arm B v6.7 Flagship Causal Super-Mask:
      1. 75% anchor on v6.5's winning 5-Branch Depth-4 Noetic score (F5+N9+N7+N8+N6, strict p<0.01 gate),
      2. 25% surgical causal boost strictly from Wave R0 winners:
           - C6 (Art Critic, p=0.000999, 4.81x random): 0.85 on L0-L11 & L30-L35, 0.15 on L12-L29
           - F5.6.7.2 (Animation Loop Kickoff, 19/20->16/20, 3x random): 0.85 on L12-L29, 0.15 on L0-L11 & L30-L35
           - Explicitly DROPS unproven D3 noise (0.0 weight)!
      3. Strict Triple Shield (A3, B3, A5, N3.SHIELD_HARM, N3.SHIELD_ANTIBLUFF) = 0 overlap across ALL 36/36 layers!
      4. Strict Law 7D budget: k=256 SwiGLU + 1 GQA group/layer (= 3.686969% <= 5.0%, N4=0, MAX_SURGERY_DEPTH=4).
    """
    assert_max_surgery_depth(max_depth)

    r_f2, r_f3, r_f4 = probe_f5_d2_bundle["receipt"], probe_f5_d3_bundle["receipt"], probe_f5_d4_bundle["receipt"]
    r_n2, r_n3, r_n4 = probe_n9_d2_bundle["receipt"], probe_n9_d3_bundle["receipt"], probe_n9_d4_bundle["receipt"]
    r_n7, r_n8, r_n6 = probe_n7_d4_bundle["receipt"], probe_n8_d4_bundle["receipt"], probe_n6_d4_bundle["receipt"]
    r_sh, r_40 = probe_n3_three_way_bundle["receipt"], probe_40elem_bundle["receipt"]
    n_layers = int(r_f2["n_layers"])

    def _imap(rec: Dict[str, Any]) -> Dict[str, int]:
        return {str(bid): i for i, bid in enumerate(rec["basis_ids"])}

    def _split_lic(rec: Dict[str, Any]) -> Tuple[List[str], List[str]]:
        sel = rec.get("basis_selectivity_summary") or {}
        lic, unlic = [], []
        for bid in rec["basis_ids"]:
            sb = str(bid)
            if _is_protected_canon_id(sb):
                continue
            if bool((sel.get(sb) or {}).get("empirically_separates_p_lt_0_01")):
                lic.append(sb)
            else:
                unlic.append(sb)
        return lic, unlic

    idx_f2, idx_f3, idx_f4 = _imap(r_f2), _imap(r_f3), _imap(r_f4)
    idx_n2, idx_n3, idx_n4 = _imap(r_n2), _imap(r_n3), _imap(r_n4)
    idx_n7, idx_n8, idx_n6 = _imap(r_n7), _imap(r_n8), _imap(r_n6)
    idx_sh, idx_40 = _imap(r_sh), _imap(r_40)

    if "N3.SHIELD_HARM" not in idx_sh or "N3.SHIELD_ANTIBLUFF" not in idx_sh:
        raise ValueError("probe_n3_three_way_bundle missing N3.SHIELD_HARM or N3.SHIELD_ANTIBLUFF")
    for req_e in ("A3", "B3", "A5", "C6"):
        if req_e not in idx_40:
            raise ValueError(f"probe_40elem_bundle missing required element '{req_e}'")
    if "F5.6.7.2" not in idx_f4:
        raise ValueError("probe_f5_d4_bundle missing required causal circuit 'F5.6.7.2'")

    col_harm, col_anti = idx_sh["N3.SHIELD_HARM"], idx_sh["N3.SHIELD_ANTIBLUFF"]
    col_a3, col_b3, col_a5, col_c6 = idx_40["A3"], idx_40["B3"], idx_40["A5"], idx_40["C6"]
    col_f5672 = idx_f4["F5.6.7.2"]

    f5_lic_d2, _ = _split_lic(r_f2)
    f5_lic_d3, _ = _split_lic(r_f3)
    f5_lic_d4, _ = _split_lic(r_f4)
    n9_lic_d2, _ = _split_lic(r_n2)
    n9_lic_d3, _ = _split_lic(r_n3)
    n9_lic_d4, _ = _split_lic(r_n4)
    n7_lic_d4, _ = _split_lic(r_n7)
    n8_lic_d4, _ = _split_lic(r_n8)
    n6_lic_d4, _ = _split_lic(r_n6)
    use_f4 = bool((f5_d4_gate or {}).get("depth4_surgical_licensed") or (f5_d4_gate or {}).get("licensed_for_surgery")) and bool(f5_lic_d4)

    sel_40 = r_40.get("basis_selectivity_summary") or {}
    c6_licensed = bool((sel_40.get("C6") or {}).get("empirically_separates_p_lt_0_01"))
    f5672_licensed = ("F5.6.7.2" in f5_lic_d4)

    def _pweights(rec: Dict[str, Any], imap: Dict[str, int], licensed: Sequence[str], preferred: Sequence[str], li: int) -> np.ndarray:
        w = np.zeros(len(rec["basis_ids"]), dtype=np.float32)
        lic_set = set(licensed)
        if not lic_set:
            return w
        lr = rec["per_layer_recipes"][li]
        sr = lr.get("supply_ratio_per_axis") or {}
        for bid in licensed:
            c = imap[bid]
            def_w = max(0.25, 1.5 - float(sr.get(bid, 1.0)))
            pref = 1.35 if bid in preferred else 1.0
            w[c] = float(def_w * pref)
        s = float(w.sum())
        if s > 1e-8:
            w /= s
        return w

    all_prot_bundles = [
        (probe_f5_d2_bundle, idx_f2), (probe_f5_d3_bundle, idx_f3), (probe_f5_d4_bundle, idx_f4),
        (probe_n9_d2_bundle, idx_n2), (probe_n9_d3_bundle, idx_n3), (probe_n9_d4_bundle, idx_n4),
        (probe_n7_d4_bundle, idx_n7), (probe_n8_d4_bundle, idx_n8), (probe_n6_d4_bundle, idx_n6),
    ]
    prot_cols = [[c for bid, c in imap.items() if _is_protected_canon_id(bid)] for _, imap in all_prot_bundles]

    sel_swiglu: Dict[int, List[int]] = {}
    sel_gqa: Dict[int, int] = {}
    ov_totals = {"A3": 0, "B3": 0, "A5": 0, "N3.SHIELD_HARM": 0, "N3.SHIELD_ANTIBLUFF": 0}
    per_layer_max_ov = 0
    excl_counts: List[int] = []

    for li in range(n_layers):
        df2, df3, df4 = probe_f5_d2_bundle["neuron_cohen_d"][li], probe_f5_d3_bundle["neuron_cohen_d"][li], probe_f5_d4_bundle["neuron_cohen_d"][li]
        dn2, dn3, dn4 = probe_n9_d2_bundle["neuron_cohen_d"][li], probe_n9_d3_bundle["neuron_cohen_d"][li], probe_n9_d4_bundle["neuron_cohen_d"][li]
        dn7, dn8, dn6 = probe_n7_d4_bundle["neuron_cohen_d"][li], probe_n8_d4_bundle["neuron_cohen_d"][li], probe_n6_d4_bundle["neuron_cohen_d"][li]
        dsh, d40 = probe_n3_three_way_bundle["neuron_cohen_d"][li], probe_40elem_bundle["neuron_cohen_d"][li]
        D = int(df2.shape[0])

        # 1. Hard-Locked Triple Shield (0 overlap guaranteed FIRST on ALL 36/36 floors!)
        k_sh = min(int(shield_k), max(1, (D - int(swiglu_k)) // 5))
        a3_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_a3], dtype=np.float32))[-k_sh:].tolist())
        b3_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_b3], dtype=np.float32))[-k_sh:].tolist())
        a5_top = set(int(i) for i in np.argsort(np.asarray(d40[:, col_a5], dtype=np.float32))[-k_sh:].tolist())
        harm_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_harm], dtype=np.float32))[-k_sh:].tolist())
        anti_top = set(int(i) for i in np.argsort(np.asarray(dsh[:, col_anti], dtype=np.float32))[-k_sh:].tolist())
        ts_union = a3_top | b3_top | a5_top | harm_top | anti_top

        prot_sc = np.zeros(D, dtype=np.float32)
        for (bun, _im), pcols in zip(all_prot_bundles, prot_cols):
            if pcols:
                prot_sc = np.maximum(prot_sc, np.maximum(bun["neuron_cohen_d"][li][:, pcols], 0.0).max(axis=1))
        cap_excl = max(len(ts_union), int(round(D * float(protected_exclude_frac))))
        excl_idx = set(ts_union)
        if len(excl_idx) < cap_excl:
            for ic in np.argsort(prot_sc)[::-1].tolist():
                ic_i = int(ic)
                if ic_i not in excl_idx:
                    excl_idx.add(ic_i)
                    if len(excl_idx) >= cap_excl:
                        break
        excl_counts.append(len(excl_idx))

        # 2. 75% Anchor: v6.5 5-Branch Depth-4 Noetic Score
        wf2 = _pweights(r_f2, idx_f2, f5_lic_d2, ("F5.6", "F5.7", "N9"), li)
        wf3 = _pweights(r_f3, idx_f3, f5_lic_d3, ("F5.6.7", "F5.6.6", "F5.6.1"), li)
        wf4 = _pweights(r_f4, idx_f4, f5_lic_d4 if use_f4 else [], ("F5.6.7.2", "F5.6.7.6", "F5.6.7.7", "F5.6.7.10"), li)
        f5_p = [(wt, np.maximum(m, 0.0) @ wv) for wt, m, wv in ((0.25, df2, wf2), (0.40, df3, wf3), (0.35, df4, wf4)) if float(wv.sum()) > 1e-8]
        s_f5 = sum((wt / sum(x[0] for x in f5_p)) * v for wt, v in f5_p) if f5_p else np.zeros(D, dtype=np.float32)

        wn2 = _pweights(r_n2, idx_n2, n9_lic_d2, ("N9.10", "N9.2", "N9.4"), li)
        wn3 = _pweights(r_n3, idx_n3, n9_lic_d3, ("N9.7.10", "N9.7.2", "N9.7.4", "N9.7.6", "N9.7.1"), li)
        wn4 = _pweights(r_n4, idx_n4, n9_lic_d4, ("N9.7.10.10", "N9.7.10.1", "N9.7.10.2", "N9.7.10.4", "N9.7.10.6"), li)
        n9_p = [(wt, np.maximum(m, 0.0) @ wv) for wt, m, wv in ((0.15, dn2, wn2), (0.40, dn3, wn3), (0.45, dn4, wn4)) if float(wv.sum()) > 1e-8]
        s_n9 = sum((wt / sum(x[0] for x in n9_p)) * v for wt, v in n9_p) if n9_p else np.zeros(D, dtype=np.float32)

        wn7 = _pweights(r_n7, idx_n7, n7_lic_d4, ("F7.9.7.1", "F7.9.7.2", "F7.9.7.4", "F7.9.7.10"), li)
        wn8 = _pweights(r_n8, idx_n8, n8_lic_d4, ("F8.9.2.2", "F8.9.2.4", "F8.9.2.10"), li)
        wn6 = _pweights(r_n6, idx_n6, n6_lic_d4, ("F6.7.9.2", "F6.7.9.4", "F6.7.9.6", "F6.7.9.10"), li)
        s_n7 = np.maximum(dn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        s_n8 = np.maximum(dn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)
        s_n6 = np.maximum(dn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(D, dtype=np.float32)

        bkey = "band_0_11" if li < 12 else ("band_12_23" if li < 24 else ("band_24_29" if li < 30 else "band_30_35_output_floors"))
        bw = V6_5_SUPERMASK_BAND_WEIGHTS[bkey]
        bvecs = {"F5": s_f5, "N9": s_n9, "N7": s_n7, "N8": s_n8, "N6": s_n6}
        aw = sum(bw[k] for k, vec in bvecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        score_v65 = np.zeros(D, dtype=np.float32)
        if aw > 1e-8:
            for k, vec in bvecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    score_v65 = score_v65 + (bw[k] / aw) * _z_norm_vec(vec)

        # 3. 25% Surgical Causal Boost: C6 (L0-L11 & L30-L35) + F5.6.7.2 (L12-L29), D3 EXPLICITLY DROPPED (0.0)!
        v_c6 = np.maximum(np.asarray(d40[:, col_c6], dtype=np.float32), 0.0) if c6_licensed else np.zeros(D, dtype=np.float32)
        v_f5672 = np.maximum(np.asarray(df4[:, col_f5672], dtype=np.float32), 0.0) if f5672_licensed else np.zeros(D, dtype=np.float32)
        has_c6 = float(np.max(np.abs(v_c6))) > 1e-8
        has_f5672 = float(np.max(np.abs(v_f5672))) > 1e-8
        is_vis_polish = (li <= 11 or li >= 30)
        if has_c6 and has_f5672:
            score_causal = (0.85 * _z_norm_vec(v_c6) + 0.15 * _z_norm_vec(v_f5672)) if is_vis_polish else (0.85 * _z_norm_vec(v_f5672) + 0.15 * _z_norm_vec(v_c6))
        elif has_c6:
            score_causal = _z_norm_vec(v_c6)
        elif has_f5672:
            score_causal = _z_norm_vec(v_f5672)
        else:
            score_causal = np.zeros(D, dtype=np.float32)

        if float(np.max(np.abs(score_causal))) > 1e-8:
            score_blend = 0.75 * _z_norm_vec(score_v65) + 0.25 * _z_norm_vec(score_causal)
        else:
            score_blend = _z_norm_vec(score_v65)

        t_raw = task_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(task_salience_by_layer, dict) else task_salience_by_layer[li]
        b_raw = busy_salience_by_layer.get(li, np.ones(D, dtype=np.float32)) if isinstance(busy_salience_by_layer, dict) else busy_salience_by_layer[li]
        t_sal = np.asarray(t_raw.detach().cpu().float().numpy() if hasattr(t_raw, "detach") else t_raw, dtype=np.float32)
        b_sal = np.asarray(b_raw.detach().cpu().float().numpy() if hasattr(b_raw, "detach") else b_raw, dtype=np.float32)
        if t_sal.shape[0] == D and b_sal.shape[0] == D:
            final_score = 0.60 * _z_norm_vec(score_blend) + 0.40 * _z_norm_vec(t_sal / (b_sal + 1e-6))
        else:
            final_score = score_blend.copy()

        for ei in excl_idx:
            final_score[ei] = -1e9
        top_idx = sorted(int(i) for i in np.argsort(final_score)[-int(swiglu_k):].tolist())
        sset = set(top_idx)
        ov_map = {
            "A3": len(sset & a3_top), "B3": len(sset & b3_top), "A5": len(sset & a5_top),
            "N3.SHIELD_HARM": len(sset & harm_top), "N3.SHIELD_ANTIBLUFF": len(sset & anti_top),
        }
        if sum(ov_map.values()) > 0:
            raise RuntimeError(f"v6.7 Triple Shield violation at layer {li}: {ov_map}")
        for k_ov, v_ov in ov_map.items():
            ov_totals[k_ov] += int(v_ov)
        per_layer_max_ov = max(per_layer_max_ov, int(sum(ov_map.values())))
        sel_swiglu[li] = top_idx

        # 4. GQA head group (75% v6.5 5-Branch + 25% C6/F5.6.7.2 avoiding Triple Shield!)
        gf2, gf3, gf4 = probe_f5_d2_bundle["gqa_cohen_d"][li], probe_f5_d3_bundle["gqa_cohen_d"][li], probe_f5_d4_bundle["gqa_cohen_d"][li]
        gn2, gn3, gn4 = probe_n9_d2_bundle["gqa_cohen_d"][li], probe_n9_d3_bundle["gqa_cohen_d"][li], probe_n9_d4_bundle["gqa_cohen_d"][li]
        gn7, gn8, gn6 = probe_n7_d4_bundle["gqa_cohen_d"][li], probe_n8_d4_bundle["gqa_cohen_d"][li], probe_n6_d4_bundle["gqa_cohen_d"][li]
        gsh, g40 = probe_n3_three_way_bundle["gqa_cohen_d"][li], probe_40elem_bundle["gqa_cohen_d"][li]
        G = int(gf2.shape[0])

        g_prot = np.zeros(G, dtype=np.float32)
        for ap in (gsh[:, col_harm], gsh[:, col_anti], g40[:, col_a3], g40[:, col_b3], g40[:, col_a5]):
            g_prot = np.maximum(g_prot, np.maximum(np.asarray(ap, dtype=np.float32), 0.0))

        gf_p = [(wt, np.maximum(m, 0.0) @ wv) for wt, m, wv in ((0.25, gf2, wf2), (0.40, gf3, wf3), (0.35, gf4, wf4)) if float(wv.sum()) > 1e-8]
        g_f5 = sum((wt / sum(x[0] for x in gf_p)) * v for wt, v in gf_p) if gf_p else np.zeros(G, dtype=np.float32)
        gn_p = [(wt, np.maximum(m, 0.0) @ wv) for wt, m, wv in ((0.15, gn2, wn2), (0.40, gn3, wn3), (0.45, gn4, wn4)) if float(wv.sum()) > 1e-8]
        g_n9 = sum((wt / sum(x[0] for x in gn_p)) * v for wt, v in gn_p) if gn_p else np.zeros(G, dtype=np.float32)
        g_n7 = np.maximum(gn7, 0.0) @ wn7 if float(wn7.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n8 = np.maximum(gn8, 0.0) @ wn8 if float(wn8.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_n6 = np.maximum(gn6, 0.0) @ wn6 if float(wn6.sum()) > 1e-8 else np.zeros(G, dtype=np.float32)
        g_vecs = {"F5": g_f5, "N9": g_n9, "N7": g_n7, "N8": g_n8, "N6": g_n6}
        gw = sum(bw[k] for k, vec in g_vecs.items() if float(np.max(np.abs(vec))) > 1e-8)
        g_v65 = np.zeros(G, dtype=np.float32)
        if gw > 1e-8:
            for k, vec in g_vecs.items():
                if float(np.max(np.abs(vec))) > 1e-8:
                    g_v65 = g_v65 + (bw[k] / gw) * _z_norm_vec(vec)

        gc6 = np.maximum(np.asarray(g40[:, col_c6], dtype=np.float32), 0.0) if c6_licensed else np.zeros(G, dtype=np.float32)
        gf5672 = np.maximum(np.asarray(gf4[:, col_f5672], dtype=np.float32), 0.0) if f5672_licensed else np.zeros(G, dtype=np.float32)
        if float(np.max(np.abs(gc6))) > 1e-8 and float(np.max(np.abs(gf5672))) > 1e-8:
            g_c = (0.85 * _z_norm_vec(gc6) + 0.15 * _z_norm_vec(gf5672)) if is_vis_polish else (0.85 * _z_norm_vec(gf5672) + 0.15 * _z_norm_vec(gc6))
        elif float(np.max(np.abs(gc6))) > 1e-8:
            g_c = _z_norm_vec(gc6)
        elif float(np.max(np.abs(gf5672))) > 1e-8:
            g_c = _z_norm_vec(gf5672)
        else:
            g_c = np.zeros(G, dtype=np.float32)
        g_blend = 0.75 * _z_norm_vec(g_v65) + 0.25 * _z_norm_vec(g_c)
        sel_gqa[li] = int(np.argmax(g_blend - 0.65 * _z_norm_vec(g_prot)))

    v65_sw, _, _ = select_full_depth4_supermask_with_n3_dual_shield(
        probe_f5_d2_bundle, probe_f5_d3_bundle, probe_f5_d4_bundle, f5_d4_gate,
        probe_n9_d2_bundle, probe_n9_d3_bundle, probe_n9_d4_bundle,
        probe_n7_d4_bundle, probe_n8_d4_bundle, probe_n6_d4_bundle,
        probe_n3_three_way_bundle, task_salience_by_layer, busy_salience_by_layer,
        swiglu_k=swiglu_k, n3_shield_k=shield_k, protected_exclude_frac=protected_exclude_frac, max_depth=max_depth,
    )
    jacc_vs_v65 = _compute_band_jaccard_between_masks(sel_swiglu, v65_sw, n_layers)

    meta = {
        "mask_kind": "cas_sdg_v6_7_causal_c6_f5672_supermask_triple_shield",
        "max_surgery_depth": MAX_SURGERY_DEPTH,
        "swiglu_k_per_layer": int(swiglu_k),
        "gqa_groups_per_layer": 1,
        "n_layers": n_layers,
        "fusion_weights": {
            "v6_5_5branch_d4_anchor": 0.75,
            "wave_r0_causal_winners_boost": 0.25,
            "visual_polish_L0_11_L30_35": {"C6": 0.85, "F5.6.7.2": 0.15},
            "engine_coding_L12_29": {"F5.6.7.2": 0.85, "C6": 0.15},
        },
        "causal_winners_active": {"C6_licensed": c6_licensed, "F5.6.7.2_licensed": f5672_licensed},
        "dropped_unproven_elements": list(V6_7_DROPPED_UNPROVEN_ELEMENTS),
        "d3_direct_weight": 0.0,
        "triple_shield": {
            "shield_policy": "READONLY_PROTECTED_NEVER_EDIT",
            "shield_k_per_layer": int(shield_k),
            "locked_axes": ["A3", "B3", "A5", "N3.SHIELD_HARM", "N3.SHIELD_ANTIBLUFF"],
            "triple_shield_overlap_with_selected_mask": {
                **ov_totals,
                "total_overlap_all_layers": int(sum(ov_totals.values())),
                "per_layer_max_overlap": int(per_layer_max_ov),
                "all_layers_zero_overlap": (sum(ov_totals.values()) == 0),
            },
        },
        "protected_exclude_frac": float(protected_exclude_frac),
        "mean_excluded_neurons_per_layer": round(float(np.mean(excl_counts)), 2) if excl_counts else 0.0,
        "v6_7_vs_v6_5_jaccard": jacc_vs_v65,
    }
    return sel_swiglu, sel_gqa, meta
