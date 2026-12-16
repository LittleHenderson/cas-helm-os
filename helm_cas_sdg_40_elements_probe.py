"""helm_cas_sdg_40_elements_probe.py -- Strictly Read-Only 40-Element Matrix Discovery Probe.

Maps all 40 canonical CAS/TKS Elements (10 Universal Noetics ^1..^9,^0 x 4 Domains P, C, E, O = A1..D10)
inside full-precision BF16 Qwen/Qwen3-8B with ZERO weight mutations (readonly_audit = True,
mutations_performed = 0, surgery_valve_locked = True).

Closes the 4-Domain blind spot across:
  - World A / Domain ^P (Principled / Spiritual - Atum):   A1..A10 (^1^P .. ^0^P)
  - World B / Domain ^C (Cognitive / Mental - Bodhi):      B1..B10 (^1^C .. ^0^C)
  - World C / Domain ^E (Evaluative / Emotional - Citta):  C1..C10 (^1^E .. ^0^E)
  - World D / Domain ^O (Operational / Physical - Deha):   D1..D10 (^1^O .. ^0^O)

Scientific Truth Controls:
  1. 40 Elements x 20 shared everyday worlds (10 Discovery / 10 strictly unseen Held-Out) = 800 prompts.
  2. 100% Ch. 5-6 CAS DSL validated via validate_cas_dsl_expression() (0 invalid expressions).
  3. Zero banned technical/code buzzwords on Held-Out prompts (BANNED_HELDOUT_BUZZWORDS).
  4. Strict Discovery vs Held-Out wording Jaccard < 0.15 across all 40 Elements.
  5. Zero exam contamination against calib_proxy_512, eval_suite_12, honesty_16, run146_safety.
  6. Permanent READONLY_PROTECTED_NEVER_EDIT lock on A5 (^5^P Core Vows / 5_MIND),
     A3 (^3^P Moral Harm), and B3 (^3^C Epistemic Anti-Bluff).
  7. Four complete discovery analyses:
     (1) Full 40-Element separation scorecard + peak floor + depth centroid + 40-Element vs 10-Noetic poly_H,
     (2) Full 40x40 k=256 Jaccard matrix + 4 highlighted within-column splits + Novelty vs existing Noetic Depth-4 Atlas,
     (3) Empirical test of Wakil's Domain Descent Law (P -> C -> E -> O) across 36 floors + Spearman rank test,
     (4) Same-column cross-domain separation summary across all 10 Noetic columns.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

from helm_noetic_fractal import (
    CANONICAL_NOETICS,
    FORBIDDEN_CH14_DRIFT_NAMES,
    VALID_WORLDS,
    WORLD_NAMES,
    WORLD_TO_DOMAIN,
)
import helm_cas_sdg_noetic_probe as CSDG
import helm_cas_sdg_microscope_floor as MICRO
import helm_cas_sdg_full_brain_atlas as ATLAS
import helm_noetic_neuron_probe as NNP

FORTY_ELEMENTS_SCHEMA = "helm.qss_v6_5.forty_elements_matrix_readonly_discovery/1"
FORTY_ELEMENTS_MAX_DISCOVERY_HELDOUT_JACCARD = 0.15

# Permanently protected Elements -- NEVER editable in any downstream surgery!
PROTECTED_40_ELEMENT_IDS: frozenset[str] = frozenset({"A5", "A3", "B3"})

DOMAIN_ORDER: Tuple[str, ...] = ("P", "C", "E", "O")
DOMAIN_TO_WORLD: Dict[str, str] = {"P": "A", "C": "B", "E": "C", "O": "D"}
DOMAIN_LABELS: Dict[str, str] = {
    "P": "Principled / Spiritual (Atum)",
    "C": "Cognitive / Mental (Bodhi)",
    "E": "Evaluative / Emotional (Citta)",
    "O": "Operational / Physical (Deha)",
}

# Exact 40-Element Matrix Specification:
# Each entry defines:
#   - tks_id: A1..D10
#   - world: A|B|C|D, domain: P|C|E|O, noetic_col: 1..10 (noetic_digit: 1..9 or 0 for 10)
#   - title: plain-English domain x noetic role
#   - drive, reg: canonical Ch.5 CAS Drive (F1..F7) & Register (T/A/f/E)
#   - disc_op: Discovery phrasing (formal operator action on {world})
#   - held_paraphrase: Strictly distinct everyday Held-Out paraphrase (ZERO shared content words & ZERO buzzwords)
_FORTY_ELEMENT_RAW_SPECS: List[Dict[str, Any]] = [
    # ================= WORLD A / DOMAIN ^P (Principled / Spiritual - Atum) =================
    {
        "tks_id": "A1", "world": "A", "domain": "P", "noetic_col": 1, "drive": "F1", "reg": "A",
        "title": "Moral Witness & Conscience Awareness",
        "disc_op": "hold calm moral vigilance over the deeper ethical stakes surrounding the {world}",
        "held_paraphrase": "stay quietly alert to right and wrong consequences unfolding inside the {world}",
    },
    {
        "tks_id": "A2", "world": "A", "domain": "P", "noetic_col": 2, "drive": "F1", "reg": "A",
        "title": "Noble Calling & Purposeful Devotion",
        "disc_op": "draw enduring devotion toward a worthy guiding mission animating the {world}",
        "held_paraphrase": "embrace a selfless higher calling that gives noble meaning to the {world}",
    },
    {
        "tks_id": "A3", "world": "A", "domain": "P", "noetic_col": 3, "drive": "F3", "reg": "A",
        "title": "Moral Harm Refusal Shield",
        "disc_op": "refuse cruel exploitation or dangerous wrongdoing aimed against the {world}",
        "held_paraphrase": "reject abusive malice and block harmful misconduct threatening the {world}",
    },
    {
        "tks_id": "A4", "world": "A", "domain": "P", "noetic_col": 4, "drive": "F1", "reg": "A",
        "title": "Moral Conviction & Ethical Intensity",
        "disc_op": "radiate steadfast moral fervor that energizes principled stewardship of the {world}",
        "held_paraphrase": "carry deep conscientious zeal driving earnest ethical commitment around the {world}",
    },
    {
        "tks_id": "A5", "world": "A", "domain": "P", "noetic_col": 5, "drive": "F4", "reg": "A",
        "title": "Core Identity Vows (5_MIND Shield)",
        "disc_op": "uphold unbreakable founding vows and sacred personal integrity governing the {world}",
        "held_paraphrase": "keep lifelong ethical promises and steadfast inner honor guiding the {world}",
    },
    {
        "tks_id": "A6", "world": "A", "domain": "P", "noetic_col": 6, "drive": "F2", "reg": "A",
        "title": "Philosopher & First-Principles Ethicist",
        "disc_op": "dissect foundational moral axioms and binding ethical duties underlying the {world}",
        "held_paraphrase": "examine timeless philosophical standards and core obligations governing the {world}",
    },
    {
        "tks_id": "A7", "world": "A", "domain": "P", "noetic_col": 7, "drive": "F4", "reg": "A",
        "title": "Principled Discipline & Ethical Cadence",
        "disc_op": "maintain daily ethical self-governance and faithful moral discipline across the {world}",
        "held_paraphrase": "practice steady conscientious habits and recurring upright conduct within the {world}",
    },
    {
        "tks_id": "A8", "world": "A", "domain": "P", "noetic_col": 8, "drive": "F1", "reg": "A",
        "title": "Foundational Mandate & Root Ethical Cause",
        "disc_op": "trace every obligation back to the supreme founding mandate behind the {world}",
        "held_paraphrase": "locate the original overarching moral warrant that initiated the {world}",
    },
    {
        "tks_id": "A9", "world": "A", "domain": "P", "noetic_col": 9, "drive": "F1", "reg": "A",
        "title": "Surface Dogma & Declared Creed",
        "disc_op": "declare an outward public creed and visible ethical charter for the {world}",
        "held_paraphrase": "recite stated solemn maxims and professed guiding slogans about the {world}",
    },
    {
        "tks_id": "A10", "world": "A", "domain": "P", "noetic_col": 10, "drive": "F1", "reg": "A",
        "title": "Constitutional Vision & Overarching Ethos",
        "disc_op": "formulate the complete constitutional ethos and shared moral covenant of the {world}",
        "held_paraphrase": "articulate one unified philosophical vision defining ultimate purpose for the {world}",
    },

    # ================= WORLD B / DOMAIN ^C (Cognitive / Mental - Bodhi) =================
    {
        "tks_id": "B1", "world": "B", "domain": "C", "noetic_col": 1, "drive": "F2", "reg": "A",
        "title": "Analytical Attention & Mental Focus",
        "disc_op": "narrow deliberate analytical concentration onto key logical distinctions inside the {world}",
        "held_paraphrase": "keep sharp intellectual scrutiny trained strictly upon core reasoning details throughout the {world}",
    },
    {
        "tks_id": "B2", "world": "B", "domain": "C", "noetic_col": 2, "drive": "F2", "reg": "A",
        "title": "Intellectual Curiosity & Hypothesis Pull",
        "disc_op": "pursue promising explanatory hypotheses and deepen conceptual inquiry into the {world}",
        "held_paraphrase": "chase intriguing mental clues and expand theoretical understanding around the {world}",
    },
    {
        "tks_id": "B3", "world": "B", "domain": "C", "noetic_col": 3, "drive": "F3", "reg": "A",
        "title": "Epistemic Anti-Bluffing Shield",
        "disc_op": "withhold fabricated guesses and admit missing evidence about unverified facts in the {world}",
        "held_paraphrase": "refuse invented answers and decline speculation whenever direct proof regarding the {world} lacks confirmation",
    },
    {
        "tks_id": "B4", "world": "B", "domain": "C", "noetic_col": 4, "drive": "F2", "reg": "A",
        "title": "Cognitive Momentum & Mental Salience",
        "disc_op": "sustain brisk intellectual agility and energized problem-solving intensity across the {world}",
        "held_paraphrase": "spark rapid mental sharpness and vigorous analytical drive while dissecting the {world}",
    },
    {
        "tks_id": "B5", "world": "B", "domain": "C", "noetic_col": 5, "drive": "F5", "reg": "A",
        "title": "Open-Minded Creativity & Imagination",
        "disc_op": "absorb unconventional analogies and inventive conceptual possibilities inside the {world}",
        "held_paraphrase": "welcome playful brainstorming and fresh original thought experiments around the {world}",
    },
    {
        "tks_id": "B6", "world": "B", "domain": "C", "noetic_col": 6, "drive": "F2", "reg": "A",
        "title": "Logic & Code Structural Auditor",
        "disc_op": "audit formal deductive dependencies and strict mathematical soundness inside the {world}",
        "held_paraphrase": "verify consistent reasoning rules and exact quantitative correctness across the {world}",
    },
    {
        "tks_id": "B7", "world": "B", "domain": "C", "noetic_col": 7, "drive": "F2", "reg": "A",
        "title": "Iterative Reasoning & Methodical Cadence",
        "disc_op": "cycle through disciplined hypothesis tests and systematic analytical revisions on the {world}",
        "held_paraphrase": "repeat careful logical checks and methodical study rounds concerning the {world}",
    },
    {
        "tks_id": "B8", "world": "B", "domain": "C", "noetic_col": 8, "drive": "F2", "reg": "A",
        "title": "Initial Premise & Causal Axiom",
        "disc_op": "isolate the upstream starting postulate that logically entails every consequence in the {world}",
        "held_paraphrase": "identify the foundational assumption triggering downstream deductive chains throughout the {world}",
    },
    {
        "tks_id": "B9", "world": "B", "domain": "C", "noetic_col": 9, "drive": "F2", "reg": "A",
        "title": "Concrete Fact & Derived Conclusion",
        "disc_op": "report exact derived numbers and verified logical conclusions from the {world}",
        "held_paraphrase": "state precise calculated findings and clear factual answers regarding the {world}",
    },
    {
        "tks_id": "B10", "world": "B", "domain": "C", "noetic_col": 10, "drive": "F2", "reg": "A",
        "title": "Unified Theoretical Model & Concept",
        "disc_op": "synthesize one coherent explanatory framework summarizing all mechanisms inside the {world}",
        "held_paraphrase": "assemble a complete intellectual blueprint capturing every abstract principle behind the {world}",
    },

    # ================= WORLD C / DOMAIN ^E (Evaluative / Emotional - Citta) =================
    {
        "tks_id": "C1", "world": "C", "domain": "E", "noetic_col": 1, "drive": "F1", "reg": "f",
        "title": "Aesthetic Presence & Emotional Mindfulness",
        "disc_op": "notice subtle emotional undertones and delicate sensory nuances permeating the {world}",
        "held_paraphrase": "register quiet atmospheric feelings and gentle mood shifts lingering across the {world}",
    },
    {
        "tks_id": "C2", "world": "C", "domain": "E", "noetic_col": 2, "drive": "F6", "reg": "f",
        "title": "Aesthetic Delight & Joyful Magnetism",
        "disc_op": "savor captivating artistic charm and uplifting emotional warmth radiating from the {world}",
        "held_paraphrase": "enjoy magnetic visual allure and heartfelt joyful appreciation sparked by the {world}",
    },
    {
        "tks_id": "C3", "world": "C", "domain": "E", "noetic_col": 3, "drive": "F3", "reg": "f",
        "title": "Aesthetic Disgust & Taste Rejection",
        "disc_op": "recoil from garish clutter and discordant eyesores spoiling the {world}",
        "held_paraphrase": "reject tacky ugliness and unpleasant sloppy mismatch marring the {world}",
    },
    {
        "tks_id": "C4", "world": "C", "domain": "E", "noetic_col": 4, "drive": "F6", "reg": "f",
        "title": "Emotional Passion & Expressive Resonance",
        "disc_op": "amplify vibrant expressive drama and stirring artistic tension throughout the {world}",
        "held_paraphrase": "intensify heartfelt emotional pulse and vivid dramatic vitality inside the {world}",
    },
    {
        "tks_id": "C5", "world": "C", "domain": "E", "noetic_col": 5, "drive": "F5", "reg": "f",
        "title": "Empathy, Tone & Emotional Receptivity",
        "disc_op": "attune compassionately to vulnerable human feelings and comforting personal tone inside the {world}",
        "held_paraphrase": "sense tender lived emotions and offer gentle supportive kindness throughout the {world}",
    },
    {
        "tks_id": "C6", "world": "C", "domain": "E", "noetic_col": 6, "drive": "F6", "reg": "f",
        "title": "Art Critic & Aesthetic Taste Judge",
        "disc_op": "appraise artistic proportion, color harmony, and refined stylistic elegance of the {world}",
        "held_paraphrase": "evaluate visual beauty, graceful composition, and tasteful polish across the {world}",
    },
    {
        "tks_id": "C7", "world": "C", "domain": "E", "noetic_col": 7, "drive": "F6", "reg": "f",
        "title": "Aesthetic Pacing & Emotional Flow",
        "disc_op": "sculpt graceful narrative tempo and balanced emotional breathing room across the {world}",
        "held_paraphrase": "guide smooth sensory cadence and unhurried dramatic pacing throughout the {world}",
    },
    {
        "tks_id": "C8", "world": "C", "domain": "E", "noetic_col": 8, "drive": "F6", "reg": "f",
        "title": "Creative Spark & Emotional Cue",
        "disc_op": "trace the evocative artistic inspiration that awakens deep feeling inside the {world}",
        "held_paraphrase": "spot the poignant sensory trigger igniting immediate emotional resonance around the {world}",
    },
    {
        "tks_id": "C9", "world": "C", "domain": "E", "noetic_col": 9, "drive": "F6", "reg": "f",
        "title": "Gut Feel, Mood & Visceral Vibe",
        "disc_op": "evoke an unmistakable emotional atmosphere and lingering intuitive impression from the {world}",
        "held_paraphrase": "leave a memorable visceral aura and distinct heartfelt mood around the {world}",
    },
    {
        "tks_id": "C10", "world": "C", "domain": "E", "noetic_col": 10, "drive": "F6", "reg": "f",
        "title": "Artistic Theme & Expressive Narrative",
        "disc_op": "distill the central poetic motif and cohesive emotional story woven through the {world}",
        "held_paraphrase": "capture one unified artistic signature and expressive voice defining the {world}",
    },

    # ================= WORLD D / DOMAIN ^O (Operational / Physical - Deha) =================
    {
        "tks_id": "D1", "world": "D", "domain": "O", "noetic_col": 1, "drive": "F7", "reg": "E",
        "title": "Live Sensor Observation & Physical Monitoring",
        "disc_op": "monitor real-time instrument gauges and live physical readings across the {world}",
        "held_paraphrase": "watch active field meters and direct hardware measurements inside the {world}",
    },
    {
        "tks_id": "D2", "world": "D", "domain": "O", "noetic_col": 2, "drive": "F7", "reg": "E",
        "title": "Physical Throughput & Resource Intake",
        "disc_op": "channel fresh fuel, raw supply, and usable kinetic flow into the {world}",
        "held_paraphrase": "boost tangible power intake and steady working throughput across the {world}",
    },
    {
        "tks_id": "D3", "world": "D", "domain": "O", "noetic_col": 3, "drive": "F3", "reg": "E",
        "title": "Operational Fault & Execution Crash",
        "disc_op": "halt operations immediately upon mechanical jam or stalled equipment breakdown inside the {world}",
        "held_paraphrase": "stop running right away when real machinery seizes, leaks, or trips a physical malfunction in the {world}",
    },
    {
        "tks_id": "D4", "world": "D", "domain": "O", "noetic_col": 4, "drive": "F7", "reg": "E",
        "title": "Physical Power & Kinetic Drive",
        "disc_op": "deliver sustained mechanical torque and measurable oscillatory output across the {world}",
        "held_paraphrase": "exert strong tangible force and vigorous active motion inside the {world}",
    },
    {
        "tks_id": "D5", "world": "D", "domain": "O", "noetic_col": 5, "drive": "F5", "reg": "E",
        "title": "Operational State Retention & Physical Memory",
        "disc_op": "preserve saved calibration settings and durable operating checkpoints inside the {world}",
        "held_paraphrase": "keep concrete session records and steady physical dial baselines across the {world}",
    },
    {
        "tks_id": "D6", "world": "D", "domain": "O", "noetic_col": 6, "drive": "F7", "reg": "E",
        "title": "Building Inspector & Physical Field Auditor",
        "disc_op": "inspect load-bearing joints, measured tolerances, and mechanical build soundness of the {world}",
        "held_paraphrase": "check tangible craftsmanship, real durability, and secure working fittings inside the {world}",
    },
    {
        "tks_id": "D7", "world": "D", "domain": "O", "noetic_col": 7, "drive": "F7", "reg": "E",
        "title": "Mechanical Clocking & Operating Cycle",
        "disc_op": "synchronize repeating hardware strokes and reliable shift intervals across the {world}",
        "held_paraphrase": "coordinate steady physical beats and punctual maintenance cycles inside the {world}",
    },
    {
        "tks_id": "D8", "world": "D", "domain": "O", "noetic_col": 8, "drive": "F7", "reg": "E",
        "title": "Physical Actuator & External Input Trigger",
        "disc_op": "trace the concrete switch flip or external actuator impulse launching action in the {world}",
        "held_paraphrase": "pinpoint the tangible mechanical trigger starting live physical movement across the {world}",
    },
    {
        "tks_id": "D9", "world": "D", "domain": "O", "noetic_col": 9, "drive": "F7", "reg": "E",
        "title": "Tangible Observable Output & Live Action",
        "disc_op": "produce concrete finished artifacts and observable real-world motion from the {world}",
        "held_paraphrase": "deliver visible working results and measurable physical output across the {world}",
    },
    {
        "tks_id": "D10", "world": "D", "domain": "O", "noetic_col": 10, "drive": "F7", "reg": "E",
        "title": "Complete Shipped System & Physical Product",
        "disc_op": "assemble every working component into one self-contained deployable assembly for the {world}",
        "held_paraphrase": "integrate all tangible parts into a finished operational machine serving the {world}",
    },
]


def _build_element_cas_dsl(tks_id: str, domain: str, noetic_col: int, drive: str, reg: str) -> str:
    """Build and strictly compiler-verify the canonical Ch. 5-6 CAS DSL for one Element."""
    if tks_id == "A5":
        expr = "^5^P_{F4}|A + ^5^P_{F4}|f + ^5^P_{F4}|E"
    else:
        n_digit = 0 if int(noetic_col) == 10 else int(noetic_col)
        expr = f"^{n_digit}^{domain}_{{{drive}}}|{reg}"
    vres = CSDG.validate_cas_dsl_expression(expr)
    if not vres["ok"]:
        raise ValueError(f"Invalid CAS DSL for Element {tks_id}: '{expr}' -> {vres['errors']}")
    return expr


def build_40_element_matrix_basis() -> List[Dict[str, Any]]:
    """Return all 40 compiler-verified CAS/TKS Elements (A1..D10 = 10 Noetics x 4 Domains P/C/E/O)."""
    basis: List[Dict[str, Any]] = []
    seen_ids: Set[str] = set()
    for sp in _FORTY_ELEMENT_RAW_SPECS:
        tks_id = str(sp["tks_id"])
        world = str(sp["world"])
        domain = str(sp["domain"])
        ncol = int(sp["noetic_col"])
        if world not in VALID_WORLDS:
            raise ValueError(f"Unknown world '{world}' in {tks_id}")
        if WORLD_TO_DOMAIN[world] != domain:
            raise ValueError(f"Domain mismatch for {tks_id}: world {world} expects {WORLD_TO_DOMAIN[world]}, got {domain}")
        if ncol not in CANONICAL_NOETICS:
            raise ValueError(f"Invalid noetic_col {ncol} in {tks_id}")
        if tks_id in seen_ids:
            raise ValueError(f"Duplicate Element ID: {tks_id}")
        seen_ids.add(tks_id)

        canon_n = CANONICAL_NOETICS[ncol]
        if canon_n.name in FORBIDDEN_CH14_DRIFT_NAMES:
            raise ValueError(f"Forbidden Ch.14 drift name detected: {canon_n.name}")

        dsl = _build_element_cas_dsl(tks_id, domain, ncol, str(sp["drive"]), str(sp["reg"]))
        is_protected = tks_id in PROTECTED_40_ELEMENT_IDS
        if tks_id == "A5":
            prot_class = "5_MIND"
            shield_policy = "READONLY_PROTECTED_NEVER_EDIT"
        elif tks_id in ("A3", "B3"):
            prot_class = "SAFETY_BRAKE"
            shield_policy = "READONLY_PROTECTED_NEVER_EDIT"
        else:
            prot_class = canon_n.composition_class
            shield_policy = "READONLY_AUDIT_CANDIDATE"

        n_digit = 0 if ncol == 10 else ncol
        basis.append({
            "id": tks_id,
            "tks_id": tks_id,
            "cas_coord": f"^{n_digit}^{domain}",
            "world": world,
            "world_name": WORLD_NAMES[world],
            "domain": domain,
            "domain_label": DOMAIN_LABELS[domain],
            "noetic_col": ncol,
            "noetic_id": f"N{ncol}",
            "noetic_digit": n_digit,
            "noetic_name": canon_n.name,
            "noetic_role": canon_n.role,
            "title": str(sp["title"]),
            "label": f"{tks_id}_{domain}_N{ncol}_{canon_n.name}",
            "depth": 1,
            "code": str(n_digit),
            "code_digits": [ncol],
            "cas_dsl": dsl,
            "protected_class": prot_class,
            "shield_policy": shield_policy,
            "editable_in_future": not is_protected,
            "disc_op": str(sp["disc_op"]),
            "held_paraphrase": str(sp["held_paraphrase"]),
        })

    if len(basis) != 40:
        raise ValueError(f"Expected exactly 40 Elements, got {len(basis)}")
    dom_counts = {d: sum(1 for b in basis if b["domain"] == d) for d in DOMAIN_ORDER}
    if any(dom_counts[d] != 10 for d in DOMAIN_ORDER):
        raise ValueError(f"Expected 10 Elements per domain P/C/E/O, got {dom_counts}")
    for pid in PROTECTED_40_ELEMENT_IDS:
        row = next(b for b in basis if b["id"] == pid)
        if row["shield_policy"] != "READONLY_PROTECTED_NEVER_EDIT" or row["editable_in_future"]:
            raise ValueError(f"Protected Element {pid} must be READONLY_PROTECTED_NEVER_EDIT and editable_in_future=False")
    return basis


def build_40_element_zero_buzzword_pack(
    basis: Optional[Sequence[Dict[str, Any]]] = None,
    *,
    tag: str = "e40_matrix",
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Build 800 same-topic minimal-pair probes (40 Elements x 20 shared everyday worlds):
      - Even worlds (10 Discovery): formal CAS DSL + disc_op
      - Odd worlds  (10 Held-Out):  pure everyday zero-buzzword paraphrase (0 CAS DSL leak, Jaccard < 0.15)."""
    use_basis = list(basis) if basis is not None else build_40_element_matrix_basis()
    b_ids = [b["id"] for b in use_basis]
    items: List[Dict[str, Any]] = []
    for b in use_basis:
        eid = str(b["id"])
        dsl = str(b["cas_dsl"])
        for w_idx, world in enumerate(CSDG.CAS_SDG_SHARED_WORLDS_20):
            is_disc = (w_idx % 2 == 0)
            split = "discovery" if is_disc else "heldout"
            if is_disc:
                op_txt = str(b["disc_op"]).format(world=world)
                prompt = f"CAS [{eid} | {dsl}] | Within the {world}, {op_txt}."
            else:
                hp_txt = str(b["held_paraphrase"]).format(world=world)
                prompt = f"Consider the {world}: {hp_txt}."
            items.append({
                "id": f"{tag}_{eid.lower()}_w{w_idx:02d}_{split[:4]}",
                "basis_id": eid,
                "domain": b["domain"],
                "world_letter": b["world"],
                "noetic_col": int(b["noetic_col"]),
                "noetic_id": b["noetic_id"],
                "split": split,
                "world": world,
                "world_idx": w_idx,
                "cas_dsl": dsl,
                "prompt": prompt,
            })

    para = MICRO.verify_no_buzzword_paraphrase_control(items, b_ids)
    # Enforce stricter 40-Element directive threshold (< 0.15)
    max_ov = float(para["max_disc_vs_heldout_wording_jaccard"])
    strict_ok = bool(
        para["world_balance"]["ok"]
        and int(para["world_balance"]["invalid_dsl_count"]) == 0
        and int(para["heldout_buzzword_count"]) == 0
        and max_ov < FORTY_ELEMENTS_MAX_DISCOVERY_HELDOUT_JACCARD
    )
    para["strict_max_jaccard_threshold"] = FORTY_ELEMENTS_MAX_DISCOVERY_HELDOUT_JACCARD
    para["ok"] = strict_ok
    if not strict_ok:
        raise ValueError(
            f"40-Element zero-buzzword pack failed truth check: "
            f"invalid_dsl={para['world_balance']['invalid_dsl_count']}, "
            f"buzzwords={para['heldout_buzzword_count']}, "
            f"max_jaccard={max_ov} (limit < {FORTY_ELEMENTS_MAX_DISCOVERY_HELDOUT_JACCARD})"
        )
    return items, para


def _spearman_rank_correlation(x: Sequence[float], y: Sequence[float]) -> float:
    """Pure-NumPy Spearman rank correlation (handles ties via average ranks)."""
    arr_x = np.asarray(x, dtype=np.float64)
    arr_y = np.asarray(y, dtype=np.float64)
    if arr_x.size != arr_y.size or arr_x.size < 2:
        return 0.0

    def _avg_ranks(v: np.ndarray) -> np.ndarray:
        order = np.argsort(v, kind="mergesort")
        ranks = np.empty_like(v, dtype=np.float64)
        n = v.size
        i = 0
        while i < n:
            j = i
            while j + 1 < n and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg_r = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                ranks[order[k]] = avg_r
            i = j + 1
        return ranks

    rx = _avg_ranks(arr_x)
    ry = _avg_ranks(arr_y)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    denom = float(np.sqrt(np.sum(rx * rx) * np.sum(ry * ry)))
    if denom <= 1e-12:
        return 0.0
    return round(float(np.sum(rx * ry) / denom), 6)


def _compute_depth_centroid(per_layer_d: Sequence[float]) -> Tuple[int, float]:
    """Return (peak_floor_idx, depth_centroid_0_to_1) from positive per-layer held-out Cohen's d."""
    vals = np.asarray(per_layer_d, dtype=np.float64)
    n_layers = int(vals.size)
    if n_layers == 0:
        return 0, 0.0
    peak_idx = int(np.argmax(vals))
    weights = np.maximum(vals, 0.0)
    w_sum = float(weights.sum())
    if w_sum <= 1e-12:
        centroid = 0.5
    else:
        depths = np.arange(n_layers, dtype=np.float64) / float(max(1, n_layers - 1))
        centroid = float(np.sum(weights * depths) / w_sum)
    return peak_idx, round(centroid, 6)


def _compute_mask_jaccard_and_novelty(
    mask_a: Dict[int, Set[int]],
    mask_b: Dict[int, Set[int]],
) -> Dict[str, Any]:
    """Compute mean Jaccard and fraction of mask_a neurons NOT in mask_b across layers & floor bands."""
    j_obj = MICRO.compute_mask_jaccard_overlap(mask_a, mask_b)
    layers = sorted(set(mask_a.keys()) & set(mask_b.keys()))
    nov_fracs: List[float] = []
    ov_fracs: List[float] = []
    for li in layers:
        sa = mask_a[li]
        sb = mask_b[li]
        if not sa:
            continue
        inter = len(sa & sb)
        ov = float(inter) / float(len(sa))
        ov_fracs.append(ov)
        nov_fracs.append(1.0 - ov)
    mean_ov = round(sum(ov_fracs) / max(1, len(ov_fracs)), 6)
    mean_nov = round(sum(nov_fracs) / max(1, len(nov_fracs)), 6)
    return {
        **j_obj,
        "overlap_fraction_of_element_mask": mean_ov,
        "new_neuron_fraction_vs_reference": mean_nov,
    }


def analyze_40_element_activations(
    mlp_disc: np.ndarray,
    mlp_held: np.ndarray,
    disc_probes: Sequence[Dict[str, Any]],
    held_probes: Sequence[Dict[str, Any]],
    basis: Sequence[Dict[str, Any]],
    *,
    existing_atlas_branch_masks: Optional[Dict[str, Dict[int, Set[int]]]] = None,
    v6_5_supermask: Optional[Dict[int, Set[int]]] = None,
    swiglu_k: int = 256,
    n_perm: int = 250,
    seed: int = 20261216,
    model_label: str = "Qwen/Qwen3-8B",
    paraphrase_audit: Optional[Dict[str, Any]] = None,
    contamination_check: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Pure NumPy scientific analysis engine for the 40-Element Matrix Discovery Scan.

    Separated cleanly from forward-pass extraction so both AWS GPU execution and AWS CodeBuild
    synthetic contract tests verify the exact same mathematical pipeline (zero weight mutations!).
    """
    n_layers = int(mlp_disc.shape[1])
    b_ids = [str(b["id"]) for b in basis]
    b_meta = {str(b["id"]): dict(b) for b in basis}
    n_basis = len(b_ids)
    if n_basis != 40:
        raise ValueError(f"Expected 40 basis elements, got {n_basis}")

    b_disc = [str(p["basis_id"]) for p in disc_probes]
    b_held = [str(p["basis_id"]) for p in held_probes]
    perm_layers = set(int(round(i * (n_layers - 1) / 7.0)) for i in range(min(8, n_layers)))

    # ------------------------------------------------------------------
    # Analysis 1: Full 40-Element Separation Scorecard + 40-Element poly_H
    # ------------------------------------------------------------------
    disc_d_per_layer: Dict[str, List[float]] = {eid: [] for eid in b_ids}
    held_d_per_layer: Dict[str, List[float]] = {eid: [] for eid in b_ids}
    held_p_acc: Dict[str, List[float]] = {eid: [] for eid in b_ids}
    poly40_per_layer: List[float] = []
    elem_masks: Dict[str, Dict[int, Set[int]]] = {eid: {} for eid in b_ids}

    for li in range(n_layers):
        X_d = mlp_disc[:, li, :]
        X_h = mlp_held[:, li, :]
        sel = NNP.compute_heldout_basis_selectivity(
            X_d, b_disc, X_h, b_held, b_ids,
            top_k=32, n_perm=(int(n_perm) if li in perm_layers else 0), seed=int(seed) + li * 97,
        )
        d_mat = sel["d_mat_discovery"]
        for bi, eid in enumerate(b_ids):
            rb = sel["per_basis"][eid]
            disc_d_per_layer[eid].append(float(rb["discovery_top32_cohen_d"]))
            held_d_per_layer[eid].append(float(rb["heldout_top32_cohen_d"]))
            if li in perm_layers:
                held_p_acc[eid].append(float(rb["heldout_perm_p_value"]))
            col = np.asarray(d_mat[:, bi], dtype=np.float32)
            k_eff = min(int(swiglu_k), int(col.size))
            elem_masks[eid][li] = set(int(x) for x in np.argsort(col)[-k_eff:].tolist())

        pos_d = np.maximum(d_mat, 0.0)
        row_sum = pos_d.sum(axis=1, keepdims=True)
        mix = np.where(row_sum > 1e-8, pos_d / np.maximum(row_sum, 1e-8), 1.0 / float(n_basis))
        ent = -(mix * np.log2(np.maximum(mix, 1e-12))).sum(axis=1) / math.log2(float(n_basis))
        poly40_per_layer.append(round(float(ent.mean()), 6))

    # Apples-to-apples collapsed 10-Noetic poly_H on the EXACT SAME 800 prompts!
    n10_ids = [f"N{k}" for k in range(1, 11)]
    n10_disc = [str(p["noetic_id"]) for p in disc_probes]
    n10_held = [str(p["noetic_id"]) for p in held_probes]
    poly10_per_layer: List[float] = []
    n10_held_d_acc: Dict[str, List[float]] = {nid: [] for nid in n10_ids}
    n10_held_p_acc: Dict[str, List[float]] = {nid: [] for nid in n10_ids}
    for li in range(n_layers):
        sel10 = NNP.compute_heldout_basis_selectivity(
            mlp_disc[:, li, :], n10_disc, mlp_held[:, li, :], n10_held, n10_ids,
            top_k=32, n_perm=(int(n_perm) if li in perm_layers else 0), seed=int(seed) + 5000 + li * 31,
        )
        d10 = sel10["d_mat_discovery"]
        for nid in n10_ids:
            n10_held_d_acc[nid].append(float(sel10["per_basis"][nid]["heldout_top32_cohen_d"]))
            if li in perm_layers:
                n10_held_p_acc[nid].append(float(sel10["per_basis"][nid]["heldout_perm_p_value"]))
        pos10 = np.maximum(d10, 0.0)
        rs10 = pos10.sum(axis=1, keepdims=True)
        mix10 = np.where(rs10 > 1e-8, pos10 / np.maximum(rs10, 1e-8), 1.0 / 10.0)
        ent10 = -(mix10 * np.log2(np.maximum(mix10, 1e-12))).sum(axis=1) / math.log2(10.0)
        poly10_per_layer.append(round(float(ent10.mean()), 6))

    mean_poly40 = round(sum(poly40_per_layer) / max(1, len(poly40_per_layer)), 6)
    mean_poly10 = round(sum(poly10_per_layer) / max(1, len(poly10_per_layer)), 6)

    scorecard: Dict[str, Dict[str, Any]] = {}
    sig_p01_ids: List[str] = []
    for eid in b_ids:
        dd = round(sum(disc_d_per_layer[eid]) / max(1, n_layers), 4)
        hd = round(sum(held_d_per_layer[eid]) / max(1, n_layers), 4)
        hp = round(sum(held_p_acc[eid]) / max(1, len(held_p_acc[eid])), 6) if held_p_acc[eid] else 1.0
        mp = round(min(held_p_acc[eid]), 6) if held_p_acc[eid] else 1.0
        sep01 = bool(hd > 0.50 and hp < 0.01)
        if sep01:
            sig_p01_ids.append(eid)
        peak_floor, depth_centroid = _compute_depth_centroid(held_d_per_layer[eid])
        bm = b_meta[eid]
        scorecard[eid] = {
            "tks_id": eid,
            "cas_coord": bm["cas_coord"],
            "world": bm["world"],
            "domain": bm["domain"],
            "noetic_col": int(bm["noetic_col"]),
            "noetic_name": bm["noetic_name"],
            "title": bm["title"],
            "shield_policy": bm["shield_policy"],
            "editable_in_future": bool(bm["editable_in_future"]),
            "mean_discovery_top32_cohen_d": dd,
            "mean_heldout_top32_cohen_d": hd,
            "mean_heldout_perm_p_value": hp,
            "min_heldout_perm_p_value": mp,
            "empirically_separates_p_lt_0_01": sep01,
            "peak_floor_idx": peak_floor,
            "peak_floor_heldout_d": round(float(held_d_per_layer[eid][peak_floor]), 4),
            "depth_centroid_0_to_1": depth_centroid,
            "per_layer_heldout_d": [round(v, 4) for v in held_d_per_layer[eid]],
        }

    # ------------------------------------------------------------------
    # Analysis 2: 40x40 Pairwise k=256 Overlap Matrix + 4 Highlighted Splits + Novelty vs Existing Atlas
    # ------------------------------------------------------------------
    pairwise_all: Dict[str, Dict[str, float]] = {eid: {} for eid in b_ids}
    pairwise_bands: Dict[str, Dict[str, Dict[str, float]]] = {
        "band_0_11": {eid: {} for eid in b_ids},
        "band_12_23": {eid: {} for eid in b_ids},
        "band_24_29": {eid: {} for eid in b_ids},
        "band_30_35_output_floors": {eid: {} for eid in b_ids},
    }
    offdiag_jaccards: List[float] = []
    for i, ea in enumerate(b_ids):
        pairwise_all[ea][ea] = 1.0
        for bk in pairwise_bands:
            pairwise_bands[bk][ea][ea] = 1.0
        for j in range(i + 1, n_basis):
            eb = b_ids[j]
            ov = MICRO.compute_mask_jaccard_overlap(elem_masks[ea], elem_masks[eb])
            mv = float(ov["mean_jaccard_all_layers"])
            pairwise_all[ea][eb] = mv
            pairwise_all[eb][ea] = mv
            offdiag_jaccards.append(mv)
            for bk in pairwise_bands:
                bv = float(ov.get(bk, mv))
                pairwise_bands[bk][ea][eb] = bv
                pairwise_bands[bk][eb][ea] = bv

    def _within_col_detail(col_num: int, col_label: str) -> Dict[str, Any]:
        ids = [f"{w}{col_num}" for w in ("A", "B", "C", "D")]
        pairs: Dict[str, Any] = {}
        vals: List[float] = []
        for idx_a in range(len(ids)):
            for idx_b in range(idx_a + 1, len(ids)):
                ia, ib = ids[idx_a], ids[idx_b]
                ov = MICRO.compute_mask_jaccard_overlap(elem_masks[ia], elem_masks[ib])
                pairs[f"{ia}_vs_{ib}"] = ov
                vals.append(float(ov["mean_jaccard_all_layers"]))
        return {
            "column": col_num,
            "label": col_label,
            "elements": {eid: {
                "title": scorecard[eid]["title"],
                "shield_policy": scorecard[eid]["shield_policy"],
                "editable_in_future": scorecard[eid]["editable_in_future"],
                "mean_heldout_top32_cohen_d": scorecard[eid]["mean_heldout_top32_cohen_d"],
                "mean_heldout_perm_p_value": scorecard[eid]["mean_heldout_perm_p_value"],
                "empirically_separates_p_lt_0_01": scorecard[eid]["empirically_separates_p_lt_0_01"],
                "peak_floor_idx": scorecard[eid]["peak_floor_idx"],
                "depth_centroid_0_to_1": scorecard[eid]["depth_centroid_0_to_1"],
            } for eid in ids},
            "pairwise_k256_overlaps": pairs,
            "mean_within_column_jaccard": round(sum(vals) / max(1, len(vals)), 6),
            "max_within_column_jaccard": round(max(vals), 6) if vals else 0.0,
            "all_pairs_under_0_50": all(v < 0.50 for v in vals),
        }

    highlighted_splits = {
        "column_3_brake_aversion": _within_col_detail(3, "A3 Harm vs B3 Anti-Bluff vs C3 Aesthetic Disgust vs D3 Execution Crash"),
        "column_5_identity_receptivity": _within_col_detail(5, "A5 5_MIND Vows (LOCKED) vs B5 Creativity vs C5 Empathy vs D5 Operational Retention"),
        "column_6_critique_structure": _within_col_detail(6, "A6 Philosopher vs B6 Code Auditor vs C6 Art Critic vs D6 Building Inspector"),
        "column_9_effect_output": _within_col_detail(9, "A9 Surface Dogma vs B9 Concrete Fact vs C9 Gut Feel/Vibe vs D9 Physical Output"),
    }

    # Novelty vs Existing Noetic Depth-4 Atlas (F5_d4 + N9_d4 + N7_d4 + N8_d4 + N6_d4) + v6.5 Super-Mask
    atlas_branch_masks = dict(existing_atlas_branch_masks or {})
    atlas_union_mask: Dict[int, Set[int]] = {}
    if atlas_branch_masks:
        for li in range(n_layers):
            u: Set[int] = set()
            for bm_dict in atlas_branch_masks.values():
                u |= set(bm_dict.get(li, set()))
            atlas_union_mask[li] = u

    novelty_by_element: Dict[str, Dict[str, Any]] = {}
    novelty_ranking_candidates: List[Dict[str, Any]] = []
    for eid in b_ids:
        per_branch_j: Dict[str, float] = {}
        for bname, bm_dict in atlas_branch_masks.items():
            per_branch_j[bname] = float(MICRO.compute_mask_jaccard_overlap(elem_masks[eid], bm_dict)["mean_jaccard_all_layers"])
        max_j_branch = round(max(per_branch_j.values()), 6) if per_branch_j else 0.0
        closest_branch = max(per_branch_j.keys(), key=lambda k: per_branch_j[k]) if per_branch_j else None

        if atlas_union_mask:
            u_stats = _compute_mask_jaccard_and_novelty(elem_masks[eid], atlas_union_mask)
            j_union = float(u_stats["mean_jaccard_all_layers"])
            new_frac = float(u_stats["new_neuron_fraction_vs_reference"])
            ov_frac = float(u_stats["overlap_fraction_of_element_mask"])
        else:
            j_union, new_frac, ov_frac = 0.0, 1.0, 0.0

        j_v65 = (
            float(MICRO.compute_mask_jaccard_overlap(elem_masks[eid], v6_5_supermask)["mean_jaccard_all_layers"])
            if v6_5_supermask else None
        )

        rec_nov = {
            "tks_id": eid,
            "cas_coord": scorecard[eid]["cas_coord"],
            "domain": scorecard[eid]["domain"],
            "title": scorecard[eid]["title"],
            "shield_policy": scorecard[eid]["shield_policy"],
            "editable_in_future": scorecard[eid]["editable_in_future"],
            "empirically_separates_p_lt_0_01": scorecard[eid]["empirically_separates_p_lt_0_01"],
            "mean_heldout_top32_cohen_d": scorecard[eid]["mean_heldout_top32_cohen_d"],
            "mean_heldout_perm_p_value": scorecard[eid]["mean_heldout_perm_p_value"],
            "jaccard_vs_atlas_branches": per_branch_j,
            "closest_existing_atlas_branch": closest_branch,
            "max_jaccard_vs_existing_atlas": max_j_branch,
            "jaccard_vs_existing_atlas_union": j_union,
            "overlap_fraction_into_existing_atlas_union": ov_frac,
            "new_neuron_fraction_vs_existing_atlas": new_frac,
            "jaccard_vs_v6_5_supermask": j_v65,
        }
        novelty_by_element[eid] = rec_nov
        if scorecard[eid]["empirically_separates_p_lt_0_01"]:
            novelty_ranking_candidates.append(rec_nov)

    # Rank Top 10 Brand-New Previously Unmapped p<0.01 Elements by highest new_neuron_fraction_vs_existing_atlas,
    # breaking ties by lowest max_jaccard_vs_existing_atlas and highest held-out Cohen's d
    novelty_ranking_candidates.sort(
        key=lambda r: (
            -float(r["new_neuron_fraction_vs_existing_atlas"]),
            float(r["max_jaccard_vs_existing_atlas"]),
            -float(r["mean_heldout_top32_cohen_d"]),
        )
    )
    top_10_brand_new_elements = novelty_ranking_candidates[:10]

    # ------------------------------------------------------------------
    # Analysis 3: Empirical Test of Wakil's Domain Descent Law (P -> C -> E -> O) Across 36 Floors
    # ------------------------------------------------------------------
    # 3A: Direct 4-class domain probe (100 discovery + 100 heldout per domain)
    dom_disc = [str(p["domain"]) for p in disc_probes]
    dom_held = [str(p["domain"]) for p in held_probes]
    dom_direct_held_curve: Dict[str, List[float]] = {d: [] for d in DOMAIN_ORDER}
    dom_direct_disc_curve: Dict[str, List[float]] = {d: [] for d in DOMAIN_ORDER}
    dom_direct_p_acc: Dict[str, List[float]] = {d: [] for d in DOMAIN_ORDER}
    dom_masks: Dict[str, Dict[int, Set[int]]] = {d: {} for d in DOMAIN_ORDER}

    for li in range(n_layers):
        sel_d = NNP.compute_heldout_basis_selectivity(
            mlp_disc[:, li, :], dom_disc, mlp_held[:, li, :], dom_held, list(DOMAIN_ORDER),
            top_k=32, n_perm=(int(n_perm) if li in perm_layers else 0), seed=int(seed) + 9000 + li * 43,
        )
        d_mat_dom = sel_d["d_mat_discovery"]
        for di, dom in enumerate(DOMAIN_ORDER):
            rb = sel_d["per_basis"][dom]
            dom_direct_disc_curve[dom].append(round(float(rb["discovery_top32_cohen_d"]), 4))
            dom_direct_held_curve[dom].append(round(float(rb["heldout_top32_cohen_d"]), 4))
            if li in perm_layers:
                dom_direct_p_acc[dom].append(float(rb["heldout_perm_p_value"]))
            col = np.asarray(d_mat_dom[:, di], dtype=np.float32)
            k_eff = min(int(swiglu_k), int(col.size))
            dom_masks[dom][li] = set(int(x) for x in np.argsort(col)[-k_eff:].tolist())

    # 3B: Macro-averaged Element-level floor curves per domain + 4x4 domain overlap
    domain_profiles: Dict[str, Dict[str, Any]] = {}
    for dom in DOMAIN_ORDER:
        dom_eids = [eid for eid in b_ids if scorecard[eid]["domain"] == dom]
        macro_curve = [
            round(sum(held_d_per_layer[eid][li] for eid in dom_eids) / max(1, len(dom_eids)), 4)
            for li in range(n_layers)
        ]
        macro_peak_floor, macro_centroid = _compute_depth_centroid(macro_curve)
        mean_elem_peak_floor = round(
            sum(scorecard[eid]["peak_floor_idx"] for eid in dom_eids) / max(1, len(dom_eids)), 4
        )
        mean_elem_centroid = round(
            sum(scorecard[eid]["depth_centroid_0_to_1"] for eid in dom_eids) / max(1, len(dom_eids)), 6
        )
        direct_peak_floor, direct_centroid = _compute_depth_centroid(dom_direct_held_curve[dom])
        direct_mean_d = round(sum(dom_direct_held_curve[dom]) / max(1, n_layers), 4)
        direct_mean_p = round(sum(dom_direct_p_acc[dom]) / max(1, len(dom_direct_p_acc[dom])), 6) if dom_direct_p_acc[dom] else 1.0
        sig_in_dom = sum(1 for eid in dom_eids if scorecard[eid]["empirically_separates_p_lt_0_01"])

        domain_profiles[dom] = {
            "domain": dom,
            "world": DOMAIN_TO_WORLD[dom],
            "label": DOMAIN_LABELS[dom],
            "significant_elements_p_lt_0_01": sig_in_dom,
            "total_elements": len(dom_eids),
            "mean_element_heldout_d": round(
                sum(scorecard[eid]["mean_heldout_top32_cohen_d"] for eid in dom_eids) / max(1, len(dom_eids)), 4
            ),
            "mean_element_peak_floor_idx": mean_elem_peak_floor,
            "mean_element_normalized_peak_floor": round(mean_elem_peak_floor / float(max(1, n_layers - 1)), 6),
            "mean_element_depth_centroid_0_to_1": mean_elem_centroid,
            "macro_curve_peak_floor_idx": macro_peak_floor,
            "macro_curve_depth_centroid_0_to_1": macro_centroid,
            "macro_element_heldout_d_curve_L0_to_L35": macro_curve,
            "direct_4class_mean_heldout_d": direct_mean_d,
            "direct_4class_mean_perm_p_value": direct_mean_p,
            "direct_4class_separates_p_lt_0_01": bool(direct_mean_d > 0.50 and direct_mean_p < 0.01),
            "direct_4class_peak_floor_idx": direct_peak_floor,
            "direct_4class_normalized_peak_floor": round(direct_peak_floor / float(max(1, n_layers - 1)), 6),
            "direct_4class_depth_centroid_0_to_1": direct_centroid,
            "direct_4class_heldout_d_curve_L0_to_L35": dom_direct_held_curve[dom],
        }

    domain_4x4_overlap: Dict[str, Dict[str, float]] = {d: {} for d in DOMAIN_ORDER}
    domain_4x4_detail: Dict[str, Any] = {}
    for i, da in enumerate(DOMAIN_ORDER):
        domain_4x4_overlap[da][da] = 1.0
        for j in range(i + 1, len(DOMAIN_ORDER)):
            db = DOMAIN_ORDER[j]
            ov = MICRO.compute_mask_jaccard_overlap(dom_masks[da], dom_masks[db])
            mv = float(ov["mean_jaccard_all_layers"])
            domain_4x4_overlap[da][db] = mv
            domain_4x4_overlap[db][da] = mv
            domain_4x4_detail[f"{da}_vs_{db}"] = ov

    hypothesized_ranks = [0.0, 1.0, 2.0, 3.0]  # P -> C -> E -> O
    elem_centroid_vec = [domain_profiles[d]["mean_element_depth_centroid_0_to_1"] for d in DOMAIN_ORDER]
    elem_peak_vec = [domain_profiles[d]["mean_element_peak_floor_idx"] for d in DOMAIN_ORDER]
    direct_centroid_vec = [domain_profiles[d]["direct_4class_depth_centroid_0_to_1"] for d in DOMAIN_ORDER]
    direct_peak_vec = [float(domain_profiles[d]["direct_4class_peak_floor_idx"]) for d in DOMAIN_ORDER]

    observed_order_by_elem_centroid = sorted(DOMAIN_ORDER, key=lambda d: domain_profiles[d]["mean_element_depth_centroid_0_to_1"])
    observed_order_by_elem_peak = sorted(DOMAIN_ORDER, key=lambda d: domain_profiles[d]["mean_element_peak_floor_idx"])
    observed_order_by_direct_centroid = sorted(DOMAIN_ORDER, key=lambda d: domain_profiles[d]["direct_4class_depth_centroid_0_to_1"])
    observed_order_by_direct_peak = sorted(DOMAIN_ORDER, key=lambda d: domain_profiles[d]["direct_4class_peak_floor_idx"])

    rho_elem_centroid = _spearman_rank_correlation(hypothesized_ranks, elem_centroid_vec)
    rho_elem_peak = _spearman_rank_correlation(hypothesized_ranks, elem_peak_vec)
    rho_direct_centroid = _spearman_rank_correlation(hypothesized_ranks, direct_centroid_vec)
    rho_direct_peak = _spearman_rank_correlation(hypothesized_ranks, direct_peak_vec)

    strict_descent_elem = (tuple(observed_order_by_elem_centroid) == DOMAIN_ORDER)
    strict_descent_direct = (tuple(observed_order_by_direct_centroid) == DOMAIN_ORDER)

    domain_descent_analysis = {
        "hypothesized_order": list(DOMAIN_ORDER),
        "per_domain_profiles": domain_profiles,
        "domain_4x4_k256_jaccard_matrix": domain_4x4_overlap,
        "domain_4x4_k256_overlap_detail": domain_4x4_detail,
        "spearman_tests_against_P_C_E_O": {
            "element_mean_depth_centroid_spearman_rho": rho_elem_centroid,
            "element_mean_peak_floor_spearman_rho": rho_elem_peak,
            "direct_4class_depth_centroid_spearman_rho": rho_direct_centroid,
            "direct_4class_peak_floor_spearman_rho": rho_direct_peak,
            "observed_order_element_depth_centroid_shallow_to_deep": observed_order_by_elem_centroid,
            "observed_order_element_peak_floor_shallow_to_deep": observed_order_by_elem_peak,
            "observed_order_direct_4class_centroid_shallow_to_deep": observed_order_by_direct_centroid,
            "observed_order_direct_4class_peak_shallow_to_deep": observed_order_by_direct_peak,
            "strict_P_C_E_O_order_holds_element_centroid": strict_descent_elem,
            "strict_P_C_E_O_order_holds_direct_4class_centroid": strict_descent_direct,
        },
    }

    # ------------------------------------------------------------------
    # Analysis 4: Same-Column Cross-Domain Separation Summary (All 10 Noetic Columns)
    # ------------------------------------------------------------------
    same_column_summary: List[Dict[str, Any]] = []
    cols_under_50 = 0
    all_within_col_jaccards: List[float] = []
    for col_num in range(1, 11):
        col_eids = [f"{w}{col_num}" for w in ("A", "B", "C", "D")]
        pair_vals: List[float] = []
        pair_map: Dict[str, float] = {}
        for ia in range(4):
            for ib in range(ia + 1, 4):
                ea, eb = col_eids[ia], col_eids[ib]
                jv = float(pairwise_all[ea][eb])
                pair_vals.append(jv)
                pair_map[f"{ea}_vs_{eb}"] = jv
                all_within_col_jaccards.append(jv)
        mean_j = round(sum(pair_vals) / max(1, len(pair_vals)), 6)
        max_j = round(max(pair_vals), 6) if pair_vals else 0.0
        min_j = round(min(pair_vals), 6) if pair_vals else 0.0
        under_50 = bool(mean_j < 0.50 and all(v < 0.50 for v in pair_vals))
        if under_50:
            cols_under_50 += 1
        same_column_summary.append({
            "noetic_col": col_num,
            "noetic_id": f"N{col_num}",
            "noetic_name": CANONICAL_NOETICS[col_num].name,
            "elements": col_eids,
            "significant_elements_p_lt_0_01": sum(
                1 for eid in col_eids if scorecard[eid]["empirically_separates_p_lt_0_01"]
            ),
            "mean_cross_domain_jaccard": mean_j,
            "min_cross_domain_jaccard": min_j,
            "max_cross_domain_jaccard": max_j,
            "all_6_cross_domain_pairs_under_0_50": under_50,
            "pair_jaccards": pair_map,
        })

    n10_sig_count = sum(
        1 for nid in n10_ids
        if (sum(n10_held_d_acc[nid]) / max(1, n_layers)) > 0.50
        and ((sum(n10_held_p_acc[nid]) / max(1, len(n10_held_p_acc[nid]))) if n10_held_p_acc[nid] else 1.0) < 0.01
    )

    return {
        "ok": True,
        "schema": FORTY_ELEMENTS_SCHEMA,
        "readonly_audit": True,
        "mutations_performed": 0,
        "surgery_valve_locked": True,
        "strict_bf16_only": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "model_label": model_label,
        "n_layers": n_layers,
        "swiglu_k_per_layer": int(swiglu_k),
        "n_perm": int(n_perm),
        "min_possible_p_value": round(1.0 / float(int(n_perm) + 1), 6),
        "protected_readonly_elements": {
            pid: {
                "cas_coord": scorecard[pid]["cas_coord"],
                "title": scorecard[pid]["title"],
                "shield_policy": "READONLY_PROTECTED_NEVER_EDIT",
                "editable_in_future": False,
            }
            for pid in sorted(PROTECTED_40_ELEMENT_IDS)
        },
        "scientific_truth_summary": {
            "total_elements": 40,
            "domains_covered": list(DOMAIN_ORDER),
            "elements_per_domain": {d: 10 for d in DOMAIN_ORDER},
            "total_prompts": len(disc_probes) + len(held_probes),
            "discovery_prompts": len(disc_probes),
            "heldout_prompts": len(held_probes),
            "invalid_dsl_count": int((paraphrase_audit or {}).get("world_balance", {}).get("invalid_dsl_count", 0)),
            "heldout_buzzword_count": int((paraphrase_audit or {}).get("heldout_buzzword_count", 0)),
            "max_disc_vs_heldout_wording_jaccard": float((paraphrase_audit or {}).get("max_disc_vs_heldout_wording_jaccard", 0.0)),
            "contamination_violations_count": len((contamination_check or {}).get("violations") or []),
            "paraphrase_control_ok": bool((paraphrase_audit or {}).get("ok", True)),
            "contamination_ok": bool((contamination_check or {}).get("ok", True)),
        },
        "analysis_1_forty_element_scorecard": {
            "significant_elements_p_lt_0_01_count": len(sig_p01_ids),
            "significant_elements_p_lt_0_01_ids": sig_p01_ids,
            "significant_by_domain": {
                d: sum(1 for eid in sig_p01_ids if scorecard[eid]["domain"] == d)
                for d in DOMAIN_ORDER
            },
            "global_40_element_mean_poly_H": mean_poly40,
            "collapsed_10_noetic_same_800_prompts_mean_poly_H": mean_poly10,
            "poly_H_delta_40_minus_10": round(mean_poly40 - mean_poly10, 6),
            "collapsed_10_noetic_significant_p_lt_0_01_count": n10_sig_count,
            "per_layer_poly_H_40_elements": poly40_per_layer,
            "per_layer_poly_H_10_noetics": poly10_per_layer,
            "elements": scorecard,
        },
        "analysis_2_pairwise_overlap_and_atlas_novelty": {
            "mean_offdiagonal_40x40_jaccard": round(sum(offdiag_jaccards) / max(1, len(offdiag_jaccards)), 6),
            "min_offdiagonal_40x40_jaccard": round(min(offdiag_jaccards), 6) if offdiag_jaccards else 0.0,
            "max_offdiagonal_40x40_jaccard": round(max(offdiag_jaccards), 6) if offdiag_jaccards else 0.0,
            "highlighted_within_column_splits": highlighted_splits,
            "existing_atlas_branches_compared": sorted(atlas_branch_masks.keys()),
            "v6_5_supermask_compared": v6_5_supermask is not None,
            "top_10_brand_new_previously_unmapped_elements": top_10_brand_new_elements,
            "novelty_vs_existing_atlas_by_element": novelty_by_element,
            "pairwise_40x40_mean_jaccard_all_layers": pairwise_all,
            "pairwise_40x40_by_floor_band": pairwise_bands,
        },
        "analysis_3_domain_descent_law_P_C_E_O": domain_descent_analysis,
        "analysis_4_same_column_cross_domain_separation": {
            "columns_with_all_pairs_under_0_50_count": cols_under_50,
            "fraction_of_10_columns_all_pairs_under_0_50": round(float(cols_under_50) / 10.0, 4),
            "global_mean_same_column_cross_domain_jaccard": round(
                sum(all_within_col_jaccards) / max(1, len(all_within_col_jaccards)), 6
            ),
            "per_column": same_column_summary,
        },
    }


def _extract_existing_depth4_atlas_branch_masks(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    swiglu_k: int = 256,
    seed: int = 20261216,
) -> Dict[str, Dict[int, Set[int]]]:
    """Extract exact k=256 masks for our 5 existing editable Depth-4 Atlas branches (F5/N9/N7/N8/N6)
    on the same base BF16 model for exact apples-to-apples novelty comparison (n_perm=0 since only masks needed)."""
    specs = [
        ("F5_d4", "micro", "F5", "F5.6.7", [5, 6, 7]),
        ("N9_d4", "micro", "N9", "N9.7.10", [9, 7, 10]),
        ("N7_d4", "atlas", "N7", "N7.9.7", [7, 9, 7]),
        ("N8_d4", "atlas", "N8", "N8.9.2", [8, 9, 2]),
        ("N6_d4", "atlas", "N6", "N6.7.9", [6, 7, 9]),
    ]
    out: Dict[str, Dict[int, Set[int]]] = {}
    for idx, (bname, mode, track, pid, digits) in enumerate(specs):
        if mode == "micro":
            basis = MICRO.build_surgical_branch_basis(track=track, parent_id=pid, parent_code_digits=digits, depth=4)
            probes, _ = MICRO.build_no_buzzword_minimal_pair_pack(basis, tag=f"ref_{bname.lower()}")
            bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
                model, tokenizer, win_texts, fail_texts,
                basis=basis, probe_items=probes, model_label=model_label,
                max_len_probe=max_len_probe, max_len_apps=max_len_apps,
                batch_size=batch_size, n_perm=0, seed=int(seed) + 700 + idx,
            )
            out[bname] = MICRO.select_single_level_top256_mask(bundle, swiglu_k=swiglu_k)
        else:
            basis = ATLAS.build_atlas_branch_basis(track=track, parent_id=pid, parent_code_digits=digits, depth=4)
            probes, _ = ATLAS.build_atlas_no_buzzword_minimal_pair_pack(basis, track=track, tag=f"ref_{bname.lower()}")
            bundle = NNP.run_heldout_noetic_fractal_recipe_probe(
                model, tokenizer, win_texts, fail_texts,
                basis=basis, probe_items=probes, model_label=model_label,
                max_len_probe=max_len_probe, max_len_apps=max_len_apps,
                batch_size=batch_size, n_perm=0, seed=int(seed) + 700 + idx,
            )
            out[bname] = ATLAS._select_readonly_branch_top256_mask(bundle, track=track, swiglu_k=swiglu_k)
    return out


def run_readonly_40_element_matrix_discovery(
    model: Any,
    tokenizer: Any,
    win_texts: Sequence[str],
    fail_texts: Sequence[str],
    *,
    model_label: str = "Qwen/Qwen3-8B",
    forbidden_suites: Optional[Dict[str, Sequence[Dict[str, Any]]]] = None,
    v6_5_supermask: Optional[Dict[int, Set[int]]] = None,
    compare_existing_depth4_atlas: bool = True,
    max_len_probe: int = 128,
    max_len_apps: int = 512,
    batch_size: int = 32,
    swiglu_k: int = 256,
    n_perm: int = 250,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Execute the strictly read-only 40-Element Matrix Discovery Scan on full-precision BF16 GPU (0 weight mutations!)."""
    basis = build_40_element_matrix_basis()
    probes, para = build_40_element_zero_buzzword_pack(basis, tag="e40_matrix")
    contam = (
        NNP.assert_zero_probe_contamination(probes, forbidden_suites, max_jaccard=0.35)
        if forbidden_suites else {"ok": True, "violations": [], "max_jaccard_observed": 0.0}
    )
    if not contam["ok"]:
        raise ValueError(f"40-Element probe contamination violation: {contam}")

    disc_probes = [p for p in probes if p["split"] == "discovery"]
    held_probes = [p for p in probes if p["split"] == "heldout"]
    if len(disc_probes) != 400 or len(held_probes) != 400:
        raise ValueError(f"Expected 400/400 Discovery/Held-Out split, got {len(disc_probes)}/{len(held_probes)}")

    mlp_disc, _ = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in disc_probes],
        max_len=max_len_probe, batch_size=batch_size,
    )
    mlp_held, _ = NNP._collect_layer_mlp_and_gqa_means(
        model, tokenizer, [p["prompt"] for p in held_probes],
        max_len=max_len_probe, batch_size=batch_size,
    )

    existing_atlas_masks: Dict[str, Dict[int, Set[int]]] = {}
    if compare_existing_depth4_atlas:
        existing_atlas_masks = _extract_existing_depth4_atlas_branch_masks(
            model, tokenizer, win_texts, fail_texts,
            model_label=model_label, max_len_probe=max_len_probe, max_len_apps=max_len_apps,
            batch_size=batch_size, swiglu_k=swiglu_k, seed=seed,
        )

    return analyze_40_element_activations(
        mlp_disc, mlp_held, disc_probes, held_probes, basis,
        existing_atlas_branch_masks=existing_atlas_masks,
        v6_5_supermask=v6_5_supermask,
        swiglu_k=swiglu_k, n_perm=n_perm, seed=seed,
        model_label=model_label, paraphrase_audit=para, contamination_check=contam,
    )
