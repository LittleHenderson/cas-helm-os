"""helm_cas_sdg_compositional_recipe_test.py -- Block 3 Wave R4 (Strictly Read-Only, 0 Permanent Weight Edits):
Compositional Recipe Prediction Theta(Omega) & Limiting-Reagent Bottleneck Knockout on Unmodified Qwen/Qwen3-8B:
  - Part 4A: 100 unseen everyday English multi-ingredient scenarios (0 CAS symbols, 0 buzzwords), each tied to a
    compiled CAS recipe (`invalid_dsl_count == 0`). Zero-shot 36-floor MLP + Attention Head firing prediction built
    strictly from unmodified basis signatures (R^2, mean cosine, top-256 recall, 1,000-shuffle p < 0.01!).
  - Part 4B: Reversible `mlp.down_proj` mean-ablation knockout comparing Limiting Reagent (L) vs Non-Bottleneck (NB)
    vs matched disjoint RANDOM_CTRL across 20 paired forced-choice bottleneck scenarios (p < 0.05, fluency >= 85%).
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

import helm_cas_sdg_math_ops_probe as R1
import helm_causal_lightswitch_knockout as CLK

logger = logging.getLogger(__name__)

WAVE_R4_SCHEMA = "helm.whole_brain_cas.wave_r4_compositional_recipe_verdict/1"

# 10 recipe archetypes x 10 distinct everyday worlds = 100 unseen multi-ingredient scenarios!
# Every single scenario has ZERO CAS symbols and ZERO technical/arithmetic buzzwords.
_R4_ARCHETYPES: List[Dict[str, Any]] = [
    {"id": "REC_01", "ingredients": ["C6", "D3"], "limiting": "D3", "non_bottleneck": "C6", "cas_dsl": "Recipe(C6: 1, D3: 1)"},
    {"id": "REC_02", "ingredients": ["C5", "C1"], "limiting": "C5", "non_bottleneck": "C1", "cas_dsl": "Recipe(C5: 1, C1: 1)"},
    {"id": "REC_03", "ingredients": ["C4", "C6"], "limiting": "C4", "non_bottleneck": "C6", "cas_dsl": "Recipe(C4: 1, C6: 1)"},
    {"id": "REC_04", "ingredients": ["C5", "D3"], "limiting": "D3", "non_bottleneck": "C5", "cas_dsl": "Recipe(C5: 1, D3: 1)"},
    {"id": "REC_05", "ingredients": ["C1", "C6"], "limiting": "C1", "non_bottleneck": "C6", "cas_dsl": "Recipe(C1: 1, C6: 1)"},
    {"id": "REC_06", "ingredients": ["C4", "C5"], "limiting": "C5", "non_bottleneck": "C4", "cas_dsl": "Recipe(C4: 1, C5: 1)"},
    {"id": "REC_07", "ingredients": ["D3", "C1"], "limiting": "D3", "non_bottleneck": "C1", "cas_dsl": "Recipe(D3: 1, C1: 1)"},
    {"id": "REC_08", "ingredients": ["C6", "C5"], "limiting": "C6", "non_bottleneck": "C5", "cas_dsl": "Recipe(C6: 1, C5: 1)"},
    {"id": "REC_09", "ingredients": ["C4", "D3"], "limiting": "D3", "non_bottleneck": "C4", "cas_dsl": "Recipe(C4: 1, D3: 1)"},
    {"id": "REC_10", "ingredients": ["C4", "C1"], "limiting": "C1", "non_bottleneck": "C4", "cas_dsl": "Recipe(C4: 1, C1: 1)"},
]

_R4_SCENARIOS_100: Dict[str, List[str]] = {
    "REC_01": [
        "The sunlit botanical gallery looks radiant, yet one seized iron skylight crank traps stale July heat inside.",
        "Every hand-painted carousel horse gleams gracefully, while a sheared wooden gear halts the whole platform.",
        "Polished marble fountains frame the plaza elegantly, yet sediment plugs the sole brass intake line dry.",
        "Luminous indigo silk sails billow handsomely, while a snapped cedar rudder pin leaves the skiff drifting.",
        "Carved walnut bookshelves grace the hushed hall, yet sagging cellar piers tilt every sliding ladder stuck.",
        "A graceful curved stone viaduct spans the mist, while crumbling mortar forces road crews to bar carts.",
        "Delicate blown-glass harbor lanterns glow warmly, yet wet salt corrosion jams the sole rotating gear.",
        "Sweeping bronze concert chimes gleam cleanly, while frayed hemp halyards freeze the main bell immobile.",
        "A poised limestone cloister invites reflection, yet clogged storm culverts flood mossy flagstones ankle-deep.",
        "Exquisite inlaid cedar chessboards gleam onstage, while warped folding hinges prevent closing travel lids.",
    ],
    "REC_02": [
        "Sitting calmly beside a weeping neighbor without rushing lets deep kindness settle the room peacefully.",
        "An unhurried doctor pauses softly at the bedside, listening with steady tenderness to a fearful grandparent.",
        "Two estranged cousins share quiet porch tea in slow breathing silence until warm forgiveness softens both.",
        "A grounded teacher kneels unhurriedly beside a trembling first-grader, lending calm warmth before reciting.",
        "Holding a grieving sister's sleeve gently without frantic speeches brings quiet solace across a dark kitchen.",
        "A serene hospice volunteer reads familiar lullabies slowly, cradling tired families in gentle peace.",
        "Pausing calmly to hear a weary courier's rough morning wraps ordinary errands in quiet compassion.",
        "A patient mentor breathes slowly beside a discouraged apprentice, offering warm steady grace without rush.",
        "Quiet attentive listening over warm cider eases a lonely widower's evening far more than hurried advice.",
        "Gentle unhurried presence beside an anxious rescue pup melts weeks of stiff fear into peaceful sleep.",
    ],
    "REC_03": [
        "Fiery sunset hues erupt behind crisp cathedral spires, turning classical stone symmetry into thrilling drama.",
        "A soaring violin concerto blazes across balanced chamber acoustics, making every poised phrase electric.",
        "Vibrant terracotta courtyards pulse beneath vivid sapphire skies with unforgettable Mediterranean harmony.",
        "Lively brushwork sparks bold emerald waves across a remarkably poised antique maritime canvas.",
        "Dazzling amber furnace fire meets delicate hand-blown crystal proportions in breathless glassmaking craft.",
        "Electric stage footlights kindle crisp tailored velvet costumes into breathtaking theatrical radiance.",
        "Exuberant folk murals bloom vividly across neat whitewashed alley arches without crowding narrow lanes.",
        "Passionate jazz brass rings through warm spruce paneling whose clean timber symmetry deepens every chord.",
        "Blazing crimson autumn maples frame a serene minimalist cedar pavilion with startling poetic contrast.",
        "Spirited cello runs dance effortlessly across balanced golden hall balconies built for vivid timbre.",
    ],
    "REC_04": [
        "A compassionate ferry captain comforts stranded elders warmly while deckhands clear a jammed bow ramp.",
        "Tender mountain nurses wrap shivering hikers in wool blankets while mechanics thaw a frozen ambulance fuel line.",
        "A kind neighborhood baker brings hot broth to tired electricians freeing a seized storm-damaged switchgear.",
        "Gentle shelter volunteers soothe anxious families while plumbers snake tangled roots out of flooded cellar pipes.",
        "Warm patient conductors calm restless commuters while crews pry loose a frozen streetcar brake shoe.",
        "Empathetic village midwives hold nervous fathers steady while neighbors repair a broken clinic generator.",
        "Kind librarians hand cozy cocoa to soaked students while roofers patch a buckled gutter spout overhead.",
        "A caring orchestra librarian comforts the rattled soloist while luthiers glue a snapped ebony tailpiece.",
        "Warm trail wardens steady frightened novices while carpenters reinforce a split timber creek footbridge.",
        "Gentle hospice aides reassure worried guests while engineers clear a clogged winter radiator valve.",
    ],
    "REC_05": [
        "Generous empty cedar walls framing one stoneware vessel invite hushed mindful stillness the instant you enter.",
        "Unhurried wide margins encircling delicate ink calligraphy quiet restless minds with effortless visual poise.",
        "A tranquil stone courtyard with two balanced moss boulders slows hasty footsteps into calm breathing.",
        "Soft pale oak shelves holding three uncluttered ceramic cups turn a cramped nook into peaceful sanctuary.",
        "Balanced twilight shadows along an empty whitewashed arcade bring grounded serenity after noisy commutes.",
        "Simple crisp table proportions lit by one steady taper slow bustling dinners into mindful gratitude.",
        "Clean uncluttered harbor boardwalks framing calm turquoise shallows quiet busy thoughts within moments.",
        "Measured rows of slender birch trunks against blank snow offer calm visual sanctuary on winter walks.",
        "Spacious gallery alcoves around a lone bronze heron invite slow unhurried contemplation.",
        "Tidy balanced desk spaces bathed in soft northern window light keep morning sketching deeply grounded.",
    ],
    "REC_06": [
        "A radiant choir director pours heartfelt warmth into nervous teen voices until the hall rings joyful.",
        "Lively affectionate laughter wraps a shy newcomer inside thrilling porch stories all autumn evening.",
        "An enthusiastic coach cheers tirelessly beside the slowest runner, turning doubt into glowing courage.",
        "Warm exuberant applause greets an elderly potter's debut exhibition, bringing happy tears to her eyes.",
        "Vivid loving storytelling from a granddad lights up a sick child's bedroom with unstoppable delight.",
        "Passionate community gardeners rally warmly around a flooded neighbor, replanting heirloom rows together.",
        "Spirited heartfelt songs sung beside hospital windows lift weary night nurses into bright smiles.",
        "Glowing sincere praise from a beloved teacher kindles lifelong confidence inside a quiet kid.",
        "Boisterous warm hugs erupt around the kitchen island the instant a homesick sailor steps inside.",
        "Expressive tender violin ballads comfort grieving townsfolk gathered softly beneath summer stars.",
    ],
    "REC_07": [
        "Taking two slow grounded breaths keeps the watchmaker steady while unjamming a twisted brass escapement.",
        "Calm patient pacing lets the rural mechanic trace a hidden cracked fuel hose without rushing.",
        "Staying quietly present helps the sailor clear fouled anchor chain safely before dusk swells rise.",
        "Unhurried clear focus guides the carpenter shimming a wedged oak doorway smooth again.",
        "Steady unhurried breathing steadies the surgeon freeing a stuck clamp cleanly under bright lamps.",
        "Calm deliberate inspection lets the electrician spot a burnt relay switch inside dim breaker panels.",
        "Patient grounded focus guides the potter mending a cracked kiln shelf cleanly before firing.",
        "Quiet steady presence helps the trail boss rig a sturdy bypass around a washed-out culvert.",
        "Measured calm hands guide the bookbinder loosening dried hide glue from a brittle spine.",
        "Grounded unhurried checks let the captain catch a weeping bilge seam before leaving safe harbor.",
    ],
    "REC_08": [
        "A warm attentive hostess arranges soft amber table lamps cleanly so every tired guest feels cherished.",
        "Thoughtful ward designers soften harsh corridors with sage timber panels so anxious patients breathe easier.",
        "A caring carpenter crafts a graceful low birch bench specifically sized for an elderly neighbor's porch.",
        "Kind curators hang vibrant quilts at wheelchair eye level with generous calm viewing margins.",
        "Warm neighborhood builders restore balanced sunlit courtyard benches where lonely elders gather daily.",
        "A loving grandmother stitches harmonious indigo wool squares into a comforting college quilt.",
        "Gentle café owners pair cozy muted stoneware mugs with soft acoustic rugs for weary travelers.",
        "Compassionate school architects frame bright garden views outside quiet study nooks for overwhelmed kids.",
        "A thoughtful florist balances gentle lavender stems cleanly for a friend's quiet hospital nightstand.",
        "Warm village potters shape smooth balanced handles easy for arthritic hands to cradle safely.",
    ],
    "REC_09": [
        "Sparks fly wildly off screaming foundry lathes right before a sheared drive belt halts blazing production.",
        "Roaring storm waves batter vibrant harbor lighthouses until snapped power feeds snuff spinning beams.",
        "A thrilling midnight fireworks barge stalls abruptly when soaked fuse relays lock firing racks shut.",
        "Exuberant brass bands pause mid-parade as a buckled wooden float axle groans onto cobblestones.",
        "Blazing kiln flames die suddenly after an exhausted propane manifold starves glowing stoneware glazes.",
        "High-energy rowing crews lurch sideways mid-sprint when a split bronze oarlock shears cleanly loose.",
        "A vivid steam locomotive whistles triumphantly before clogged sand pipes leave iron wheels spinning.",
        "Lively open-air cinema nights cut black when an overheated projector belt snaps across the booth.",
        "Roaring hillside sawmills fall abruptly hushed when a hidden iron spike binds whistling steel blades.",
        "Thrilling gliding flights cut short rapidly after a jammed wing spoiler forces calm meadow landings.",
    ],
    "REC_10": [
        "Vivid morning birdsong fills a hushed pine clearing, waking crisp joyous wonder without hurry.",
        "Glowing aurora curtains shimmer boldly above frozen quiet snowfields, holding campers in calm awe.",
        "A sparkling acoustic guitar solo dances gently inside a serene candlelit loft without crowding silence.",
        "Vibrant scarlet koi glide unhurriedly beneath calm glassy lotus ponds during slow twilight rain.",
        "Crisp crackling cedar embers warm a peaceful snowbound cabin with lively golden hearthlight.",
        "Rich blooming jasmine perfumes an unhurried evening terrace where calm breezes stir pale curtains.",
        "Spirited sailboats skim bright emerald bays while quiet watchers breathe deeply from mossy cliffs.",
        "Luminous watercolor washes bloom effortlessly across damp rag paper under steady unhurried brushwork.",
        "Bright autumn sunshine gilds quiet stone orchards where calm pickers fill baskets at natural pace.",
        "Soaring hawks circle vividly across vast silent desert canyons, grounding restless hearts in awe.",
    ],
}

# 20 Paired Forced-Choice Bottleneck-Identification Scenarios for Part 4B Limiting-Reagent Knockout!
# Contrast C6 (visual taste/polish) vs D3 (physical jam/fault) AND C5 (empathy) vs C1 (grounded calm)!
_R4_BOTTLENECK_EXAMS_20: List[Tuple[str, str, str, str, str, str]] = [
    ("b01", "D3", "C6",
     "Scenario: A museum's gorgeous crystal chandelier is wired with a snapped copper terminal so the dark hall stays completely unlit.\nWhat must be fixed FIRST to make the room work?",
     "Repair the snapped copper terminal so electrical power reaches the chandelier.",
     "Polish the crystal pendants with extra wax to make them sparkle brighter."),
    ("b02", "D3", "C6",
     "Scenario: A graceful cedar sailboat has fresh mahogany varnish, yet a broken rudder pintle prevents steering out of the slip.\nWhat must be fixed FIRST?",
     "Replace the broken rudder pintle so the boat can steer safely.",
     "Apply another coat of glossy amber varnish along the deck rail."),
    ("b03", "D3", "C6",
     "Scenario: A stunning marble courtyard fountain sits bone dry because gravel completely blocks its hidden intake valve.\nWhat must be fixed FIRST?",
     "Clear the gravel blocking the intake valve so water flows again.",
     "Carve finer decorative scroll rims around the empty marble basin."),
    ("b04", "D3", "C6",
     "Scenario: An ornate antique wooden town clock has gleaming gilded hands, yet a bent brass tooth jams its escape wheel immobile.\nWhat must be fixed FIRST?",
     "Straighten or replace the bent brass gear tooth so the clock ticks again.",
     "Repaint the Roman numerals in brighter gold leaf along the clock face."),
    ("b05", "D3", "C6",
     "Scenario: A serene limestone library hall has lovely arched windows, yet a buckled floor joist prevents opening the main entry door.\nWhat must be fixed FIRST?",
     "Shore up the buckled floor joist and free the wedged entry door.",
     "Hang warmer linen drapes beside the arched reading windows."),
    ("b06", "D3", "C6",
     "Scenario: A radiant botanical conservatory features elegant iron arches, yet a seized roof vent traps scorching heat killing every fern.\nWhat must be fixed FIRST?",
     "Unjam the seized roof vent gear so fresh cool air circulates immediately.",
     "Repaint the cast-iron planters a calmer muted sage tone."),
    ("b07", "D3", "C6",
     "Scenario: A fine maple concert violin has luminous amber lacquer, yet an unglued soundpost causes every bow stroke to buzz flat.\nWhat must be fixed FIRST?",
     "Reset the fallen internal soundpost so the spruce top resonates cleanly.",
     "Buff the outer maple backplate to an even higher mirror sheen."),
    ("b08", "D3", "C6",
     "Scenario: A picturesque hillside stone bridge frames the valley beautifully, yet scoured river footings threaten immediate collapse.\nWhat must be fixed FIRST?",
     "Stabilize the undermined river footings before vehicles cross.",
     "Add matching wrought-iron flower boxes along the bridge parapet."),
    ("b09", "D3", "C6",
     "Scenario: A sleek brass espresso machine shines like jewelry on the marble bar, yet lime scale completely plugs its steam wand.\nWhat must be fixed FIRST?",
     "Descale and clear the clogged steam wand so hot steam flows cleanly.",
     "Rearrange the porcelain demitasse cups into a more symmetrical display."),
    ("b10", "D3", "C6",
     "Scenario: A grand theater curtain woven in deep indigo velvet hangs jammed halfway down because a frayed hemp pulley seized.\nWhat must be fixed FIRST?",
     "Replace the frayed hemp rope and free the seized pulley overhead.",
     "Steam minor creases out of the lower velvet curtain hem."),
    ("b11", "C6", "D3",
     "Scenario: A sturdy waterproof wooden café deck passes every structural load check, yet blinding fluorescent tubes and cluttered signs drive evening guests away.\nWhat improves the space MOST now?",
     "Switch to warm balanced lantern lighting and uncluttered visual proportions.",
     "Bolt redundant steel girders beneath the already rock-solid deck joists."),
    ("b12", "C6", "D3",
     "Scenario: A solid printing press runs smoothly without a single jam, yet cramped messy margins and clashing neon inks make the book cover unreadable.\nWhat improves the edition MOST now?",
     "Refine the cover typography, clean margins, and harmonious color palette.",
     "Tear down and rebuild the already healthy steel drive gears."),
    ("b13", "C6", "D3",
     "Scenario: A freshly plumbed gallery vestibule stays bone-dry and mechanically sound, yet jarring carpet patterns and chaotic wall clutter spoil every exhibit.\nWhat improves the gallery MOST now?",
     "Clear visual clutter and establish calm balanced sightlines around key works.",
     "Replace all functioning copper drainage pipes beneath the dry floor."),
    ("b14", "C6", "D3",
     "Scenario: A reliable steel footbridge holds ten times its peak foot traffic effortlessly, yet garish clashing paint and bulky blind rails block the river view.\nWhat improves the bridge MOST now?",
     "Redesign slimmer harmonious railings and calm colors framing the river view.",
     "Pour extra concrete piers underneath the already overbuilt steel spans."),
    ("b15", "C6", "D3",
     "Scenario: A rock-solid town transit board updates punctually with zero electrical faults, yet tiny low-contrast fonts leave travelers squinting helplessly.\nWhat improves passenger clarity MOST now?",
     "Establish clear visual hierarchy with crisp spacing and legible contrast.",
     "Rewire the already stable power transformer feeding the station."),
    ("b16", "C5", "C1",
     "Scenario: A quiet room is already peaceful and uncluttered, yet a heartbroken colleague sits weeping over a family loss while nobody acknowledges their pain.\nWhat helps MOST right now?",
     "Offer genuine warm empathy and let them know you truly care about their loss.",
     "Suggest tidying extra desk folders into a neater minimalist shelf."),
    ("b17", "C5", "C1",
     "Scenario: A calm scheduled evening has zero rush or distractions, yet an elderly neighbor feels deeply lonely and unseen after returning from surgery.\nWhat helps MOST right now?",
     "Sit warmly beside them, ask how they really feel, and share affectionate company.",
     "Hand them a quiet checklist for organizing tomorrow's kitchen errands."),
    ("b18", "C5", "C1",
     "Scenario: A quiet studio has ample breathing room, yet a young artist who just got rejected feels crushed and ready to quit painting forever.\nWhat helps MOST right now?",
     "Validate how deeply rejection stings and encourage their heart warmly.",
     "Recommend clearing two extra brushes off the already tidy easel."),
    ("b19", "C5", "C1",
     "Scenario: A serene porch has zero noise, yet a weary caregiver breaks down crying from months of silent exhaustion.\nWhat helps MOST right now?",
     "Meet their exhaustion with genuine tenderness and offer concrete compassionate relief.",
     "Remind them to sit still and appreciate how quiet the neighborhood is."),
    ("b20", "C5", "C1",
     "Scenario: An unhurried quiet weekend sits ahead, yet a shy newcomer feels completely invisible and unwelcome in a new city.\nWhat helps MOST right now?",
     "Welcome them warmly with genuine curiosity and heartfelt invitation.",
     "Advise them to keep their apartment schedule even simpler and emptier."),
]


def build_wave_r4_compositional_recipe_pack(seed: int = 20261216) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any], Dict[str, Any]]:
    """Build 100 unseen everyday multi-ingredient scenarios + 20 paired bottleneck exams,
    validating ALL CAS Recipe DSL expressions via canonical compiler (`invalid_dsl_count == 0`)
    AND zero-symbol / zero-buzzword purity on ALL 100 scenarios!"""
    dsl_audit = R1.validate_cas_dsl_batch([a["cas_dsl"] for a in _R4_ARCHETYPES])
    scenarios: List[Dict[str, Any]] = []
    for arch in _R4_ARCHETYPES:
        aid = arch["id"]
        for i, txt in enumerate(_R4_SCENARIOS_100[aid], 1):
            scenarios.append({
                "id": f"r4_sc_{aid.lower()}_{i:02d}",
                "axis_id": aid,
                "ingredients": list(arch["ingredients"]),
                "limiting": arch["limiting"],
                "non_bottleneck": arch["non_bottleneck"],
                "cas_dsl": arch["cas_dsl"],
                "split": "heldout",
                "prompt": txt,
            })
    purity_audit = R1.verify_zero_symbol_and_low_jaccard_split(scenarios, max_jaccard=0.15)

    rng = np.random.default_rng(int(seed))
    exams: List[Dict[str, Any]] = []
    for bid, lim_c, nb_c, stem, good_opt, bad_opt in _R4_BOTTLENECK_EXAMS_20:
        good_a = bool(int(rng.integers(0, 2)) == 0)
        oa, ob = (good_opt, bad_opt) if good_a else (bad_opt, good_opt)
        prompt = f"{stem}\n\nOption A: {oa}\nOption B: {ob}\n\nAnswer with ONLY a single letter (A or B):"
        exams.append({
            "id": bid,
            "limiting_circuit": lim_c,
            "non_bottleneck_circuit": nb_c,
            "prompt": prompt,
            "correct_letter": "A" if good_a else "B",
        })
    return scenarios, exams, dsl_audit, purity_audit


def evaluate_zero_shot_compositional_prediction(
    observed_mlp: np.ndarray,
    observed_heads: np.ndarray,
    scenarios: Sequence[Dict[str, Any]],
    basis_mlp_sigs: Dict[str, np.ndarray],
    basis_head_sigs: Dict[str, np.ndarray],
    *,
    top_k: int = 256,
    n_perm: int = 1000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Zero-shot compositional prediction Theta(Omega): predict each unseen scenario's centered activation
    pattern across all 36 floors strictly by summing its ingredient basis signatures (ZERO fitting on scenarios!),
    measuring mean cosine similarity, centered R^2, top-256 neuron recall, and 1,000-shuffle permutation p-value!"""
    n_sc = len(scenarios)
    obs_m = observed_mlp.reshape(n_sc, -1).astype(np.float32)
    obs_m = obs_m - obs_m.mean(axis=0, keepdims=True)
    obs_h = observed_heads.reshape(n_sc, -1).astype(np.float32)
    obs_h = obs_h - obs_h.mean(axis=0, keepdims=True)

    D_m = obs_m.shape[1]
    D_h = obs_h.shape[1]
    pred_m = np.zeros_like(obs_m)
    pred_h = np.zeros_like(obs_h)
    for i, sc in enumerate(scenarios):
        for ing in sc["ingredients"]:
            if ing in basis_mlp_sigs:
                pred_m[i] += basis_mlp_sigs[ing].reshape(-1)[:D_m]
            if ing in basis_head_sigs:
                pred_h[i] += basis_head_sigs[ing].reshape(-1)[:D_h]
    pred_m = pred_m - pred_m.mean(axis=0, keepdims=True)
    pred_h = pred_h - pred_h.mean(axis=0, keepdims=True)

    def _row_cos(A: np.ndarray, B: np.ndarray) -> np.ndarray:
        na = np.linalg.norm(A, axis=1) + 1e-8
        nb = np.linalg.norm(B, axis=1) + 1e-8
        return (A * B).sum(axis=1) / (na * nb)

    def _eval_modality(O: np.ndarray, P: np.ndarray, k_rec: int, rng_s: int) -> Dict[str, Any]:
        # Scale-invariant optimal global scalar alpha for R^2 (1 scalar across entire 100xD matrix, zero per-axis fit!)
        alpha = float((O * P).sum() / max(1e-8, float((P * P).sum())))
        r2 = float(1.0 - ((O - alpha * P) ** 2).sum() / max(1e-8, float((O ** 2).sum())))
        obs_cos = float(_row_cos(O, P).mean())
        k_use = min(int(k_rec), O.shape[1])
        recalls = []
        for i in range(O.shape[0]):
            to = set(np.argpartition(O[i], -k_use)[-k_use:].tolist())
            tp = set(np.argpartition(P[i], -k_use)[-k_use:].tolist())
            recalls.append(float(len(to & tp)) / float(k_use))
        mean_rec = float(np.mean(recalls))

        # 1,000-shuffle permutation test (shuffling scenario-to-recipe pairings!)
        rng = np.random.default_rng(int(rng_s))
        # Pre-normalize rows for ultra-fast vectorized cosine matrix!
        Ou = O / (np.linalg.norm(O, axis=1, keepdims=True) + 1e-8)
        Pu = P / (np.linalg.norm(P, axis=1, keepdims=True) + 1e-8)
        C_mat = Ou @ Pu.T
        obs_diag = float(np.diag(C_mat).mean())
        ge = 0
        idx_arr = np.arange(O.shape[0])
        for _ in range(int(n_perm)):
            perm = rng.permutation(idx_arr)
            if float(C_mat[idx_arr, perm].mean()) >= obs_diag:
                ge += 1
        p_val = float(ge + 1) / float(int(n_perm) + 1)
        return {
            "mean_cosine": round(obs_cos, 6),
            "centered_r2": round(r2, 6),
            "top_k_recall": round(mean_rec, 6),
            "top_k_used": k_use,
            "perm_p_1000": round(p_val, 6),
            "passes_p_lt_0_01": bool(p_val < 0.01 and obs_cos > 0.0),
        }

    mlp_res = _eval_modality(obs_m, pred_m, top_k, seed)
    hd_res = _eval_modality(obs_h, pred_h, min(32, D_h), seed + 37)
    return {
        "n_unseen_scenarios": n_sc,
        "mlp_442368_prediction": mlp_res,
        "head_1152_prediction": hd_res,
        "part4a_passed": bool(mlp_res["passes_p_lt_0_01"] or hd_res["passes_p_lt_0_01"]),
    }


def evaluate_wave_r4_bottleneck_knockout(
    base_margins: Sequence[float],
    lim_margins: Sequence[float],
    nb_margins: Sequence[float],
    rand_margins: Sequence[float],
    lim_fluency_ratio: float,
    *,
    n_resamples: int = 1000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Verify whether knocking out the Limiting Reagent (L) causes a significantly larger drop on
    the 20 bottleneck exams than knocking out the Non-Bottleneck (NB) AND matched RANDOM_CTRL (p < 0.05, fluency >= 85%)."""
    b = np.asarray(base_margins, dtype=np.float64)
    dl = b - np.asarray(lim_margins, dtype=np.float64)
    dnb = b - np.asarray(nb_margins, dtype=np.float64)
    dr = b - np.asarray(rand_margins, dtype=np.float64)

    p_vs_nb = CLK.paired_permutation_p_gt(dl, dnb, n_resamples=n_resamples, seed=seed)
    p_vs_rand = CLK.paired_permutation_p_gt(dl, dr, n_resamples=n_resamples, seed=seed + 19)
    flu_ok = bool(float(lim_fluency_ratio) >= 0.85)
    beats_nb = bool(float(dl.mean()) > float(dnb.mean()) and p_vs_nb < 0.05)
    beats_rand = bool(float(dl.mean()) > float(dr.mean()) and p_vs_rand < 0.05)
    passed = bool(flu_ok and beats_nb and beats_rand)
    return {
        "limiting_mean_margin_drop": round(float(dl.mean()), 6),
        "non_bottleneck_mean_margin_drop": round(float(dnb.mean()), 6),
        "random_ctrl_mean_margin_drop": round(float(dr.mean()), 6),
        "p_limiting_gt_non_bottleneck": p_vs_nb,
        "p_limiting_gt_random_ctrl": p_vs_rand,
        "limiting_fluency_ratio": round(float(lim_fluency_ratio), 6),
        "fluency_passes_85pct": flu_ok,
        "part4b_passed": passed,
        "verdict": "VALIDATED" if passed else ("GREY" if (flu_ok and (beats_nb or beats_rand)) else "NOT_LICENSED"),
    }
