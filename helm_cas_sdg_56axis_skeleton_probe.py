"""helm_cas_sdg_56axis_skeleton_probe.py -- Block 3 Wave R2 (Strictly Read-Only, 0 Weight Edits):
Remaining 7 Drives (F1..F7, 140 prompts) + 4 Registers (|T, |A, |f, |E, 80 prompts) across BOTH
1,152 Attention Heads AND 442,368 SwiGLU neurons -> Full 56-Axis Cognitive Skeleton
(40 Elements + 5 Math Ops + 7 Drives + 4 Registers) + 56x56 Orthogonality Matrix + Drive Inversion Audit
(F1 <-> F7, F2 <-> F6, F3 <-> F5, self-dual F4).
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

import helm_cas_sdg_math_ops_probe as R1

logger = logging.getLogger(__name__)

WAVE_R2_SCHEMA = "helm.whole_brain_cas.wave_r2_56axis_skeleton/1"

WAVE_R2_DRIVES_META: List[Dict[str, str]] = [
    {"id": "F1", "name": "Unifying Coherence / Integrative Drive", "cas_dsl": "F1(C6)", "dual": "F7"},
    {"id": "F2", "name": "Seeking Wisdom / Deep Inquiry Drive", "cas_dsl": "F2(C6)", "dual": "F6"},
    {"id": "F3", "name": "Vital Sustenance / Nourishing Life Drive", "cas_dsl": "F3(C6)", "dual": "F5"},
    {"id": "F4", "name": "Relational Belonging / Companionate Drive", "cas_dsl": "F4(C6)", "dual": "F4"},
    {"id": "F5", "name": "Executive Mastery / Sovereign Action Drive", "cas_dsl": "F5(C6)", "dual": "F3"},
    {"id": "F6", "name": "Material Stewardship / Tangible Provision Drive", "cas_dsl": "F6(C6)", "dual": "F2"},
    {"id": "F7", "name": "Generative Continuation / Legacy Renewal Drive", "cas_dsl": "F7(C6)", "dual": "F1"},
]

WAVE_R2_REGISTERS_META: List[Dict[str, str]] = [
    {"id": "REG_T", "symbol": "|T", "name": "Temporal Horizon / Time-Scale Register", "cas_dsl": "C6 |T"},
    {"id": "REG_A", "symbol": "|A", "name": "Action Execution / Motor Agency Register", "cas_dsl": "C6 |A"},
    {"id": "REG_F", "symbol": "|f", "name": "Felt Somatic / Emotional Texture Register", "cas_dsl": "C6 |f"},
    {"id": "REG_E", "symbol": "|E", "name": "Environmental Context / Surrounding World Register", "cas_dsl": "C6 |E"},
]

_R2_DRIVES_DISC_10: Dict[str, List[str]] = {
    "F1": [
        "Mediators seek shared ground so feuding neighbors act as one unified town again.",
        "Conductors weave forty distinct instruments into one coherent symphonic breath.",
        "Designers harmonize timber, stone, and glass into one serene mountain pavilion.",
        "Diplomats reconcile rival provinces under one peaceful constitutional covenant.",
        "Philosophers trace scattered observations back toward one overarching moral truth.",
        "Village elders mend old rifts so estranged clans dine around one common table.",
        "Curators arrange diverse centuries of sculpture along one luminous central theme.",
        "Captains align deckhands, navigators, and cooks around one steady voyage ethos.",
        "Healers align diet, rest, and movement into one holistic daily rhythm.",
        "Storytellers tie four subplots cleanly into one unforgettable closing chord.",
    ],
    "F2": [
        "Curious naturalists inspect every strange beetle wing to uncover hidden evolutionary clues.",
        "Scholars pore over dusty Babylonian tablets seeking forgotten astronomical wisdom.",
        "Young apprentices ask seasoned blacksmiths why quenching temperature shifts blade grain.",
        "Detectives cross-check muddy footprints against train timetables to unravel the mystery.",
        "Marine explorers dive beside deep hydrothermal vents to learn how blind shrimp survive.",
        "Keen readers annotate dense legal charters searching for quiet constitutional principles.",
        "Botanists test hillside mosses carefully to discover why frost leaves them unharmed.",
        "Skeptical journalists verify anonymous tips against three independent county ledgers.",
        "Watchmakers study antique verge escapements to grasp centuries-old horological ingenuity.",
        "Students dissect classic chess endgames until every subtle pawn nuance turns crystal clear.",
    ],
    "F3": [
        "Orchardists tend young saplings through dry summers so roots grow deep and resilient.",
        "Midwives keep newborn nurseries warm, quiet, and nourished through the first fragile week.",
        "Mountaineers drink steady electrolytes and eat hot oats to protect stamina in thin air.",
        "Rehabilitation nurses guide injured athletes through patient daily stretches toward full vitality.",
        "Beekeepers shield winter hives from icy drafts so colonies wake vigorous in spring.",
        "Bakers feed wild sourdough starters daily so living dough stays bubbly and wholesome.",
        "Park stewards restore native marsh reeds to keep migratory duck populations thriving.",
        "Grandparents simmer bone broth and ginger tea whenever winter chills sweep the household.",
        "Veterinarians nurse rescued owls back toward strong flight before woodland release.",
        "Gardeners enrich tired clay beds with dark compost so summer tomatoes flourish.",
    ],
    "F4": [
        "Old classmates gather around crackling bonfires just to laugh and belong together.",
        "Newcomers bring warm pies to hallway neighbors hoping to build genuine porch friendships.",
        "Sisters trade hand-knitted mittens every autumn to keep affection woven across miles.",
        "Choir members linger after Thursday rehearsal swapping family snapshots over chamomile tea.",
        "Teammates lock arms along the sideline cheering loudly for every last-place runner.",
        "Grandchildren curl beside cozy armchairs listening eagerly to well-loved holiday tales.",
        "Neighbors shovel an elderly widower's walkway before sunrise out of quiet devotion.",
        "Pen pals mail watercolor postcards across oceans nurturing decades of warm companionship.",
        "Coworkers celebrate a colleague's citizenship oath with homemade empanadas and heartfelt hugs.",
        "Travelers share campfire stew with strangers under desert stars feeling deeply kin.",
    ],
    "F5": [
        "Decisive skippers seize the helm during gale swells and steer straight through narrow channels.",
        "Founders cut through committee hesitation, assign clear owners, and ship the prototype Friday.",
        "Fire captains issue crisp radio commands directing ladder trucks before flames jump roofs.",
        "Master surgeons stay rock-steady under pressure, clamping vessels cleanly within seconds.",
        "Expedition leaders set firm turnaround deadlines so every climber descends safely before dark.",
        "Stage directors command silent rehearsals, shaping chaotic blocking into razor-sharp entrances.",
        "Foremen enforce strict scaffolding safety while driving bridge pours ahead of schedule.",
        "Chess grandmasters seize open central files relentlessly, dictating tempo from move ten.",
        "Emergency pilots run cockpit checklists crisply, landing smoothly despite crosswind shear.",
        "General contractors marshal plumbers, roofers, and glaziers cleanly toward occupancy day.",
    ],
    "F6": [
        "Thrifty homesteaders stock root cellars with cured squash and firewood well before November.",
        "Bookkeepers audit every invoice and petty receipt to safeguard small-business cash reserves.",
        "Cobblers oil saddle leather and replace worn heels so sturdy boots last twenty winters.",
        "Harbor warehousemen stack dry grain sacks atop cedar pallets safe from tidal damp.",
        "Tailors mend torn pockets and reinforce brass buttons rather than wasting fine tweed.",
        "Treasurers set aside rainy-day roof funds so community halls survive sudden hailstorms.",
        "Farmers grease combine bearings and barn roofs carefully after autumn harvest wraps.",
        "Shopkeepers track flour, salt, and candle inventories cleanly to avoid empty shelves.",
        "Carpenters salvage straight oak rafters from demolished barns for sturdy heirloom tables.",
        "Householders weatherstrip drafty window frames to preserve warmth and trim heating bills.",
    ],
    "F7": [
        "Master luthiers train eager teenagers in secret varnish craft so fine violins outlive them.",
        "Foresters plant slow-growing white oak acorns knowing great-grandchildren will walk beneath shade.",
        "Archivists digitize fragile village folk songs so future generations hear ancestral voices.",
        "Seed librarians dry heirloom corn kernels every autumn to keep ancient crops alive.",
        "Retired navigators write clear coastal pilot handbooks guiding rookie sailors for decades.",
        "Sculptors carve granite memorials meant to endure wind and rain across centuries.",
        "Mentors nominate promising junior researchers to lead next year's flagship expedition.",
        "Grandmothers write down family spice blends in linen notebooks for wedding keepsakes.",
        "Civic benefactors endow free neighborhood music schools so young talent keeps blooming.",
        "Founding craftsmen engrave repair guides inside clock cases for unborn future watchmakers.",
    ],
}

_R2_DRIVES_HELD_10: Dict[str, List[str]] = {
    "F1": [
        "Three competing guilds drop petty grudges to restore the ruined harbor bell together.",
        "A quiltmaker stitches scrap linen from seven cousins into one seamless wedding coverlet.",
        "Townspeople pool broken stone walls into one continuous footpath linking creek and chapel.",
        "Two rival kitchens blend spice traditions into one beloved festival feast.",
        "An interpreter bridges tense misunderstandings until both delegations shake hands sincerely.",
        "A choir director blends baritones and sopranos until jagged edges melt into gold.",
        "Bickering siblings sit beside the porch swing and mend a five-year silence.",
        "Urban planners stitch separated riverbanks together with a wide timber footbridge.",
        "A muralist invites forty local kids to paint separate tiles forming one giant whale.",
        "Two wandering hikers merge tattered maps to chart one clear descent out of fog.",
    ],
    "F2": [
        "A curious child pries open a broken pocket watch to see what makes gears tick.",
        "Geologists hike barren canyons inspecting striped cliffs for clues to ancient seas.",
        "An apprentice baker tests five oven temperatures to grasp why crusts blister evenly.",
        "A birdwatcher logs dawn migration calls carefully to trace subtle seasonal shifts.",
        "Two astronomers compare old glass plates hunting a faint comet missed decades ago.",
        "A skeptical buyer inspects brass foundry stamps beneath an antique teapot before bidding.",
        "Young mechanics strip down a sputtering outboard motor hoping to learn every valve's job.",
        "A linguist interviews elderly island weavers to understand vanished coastal idioms.",
        "An amateur chemist tests rainwater acidity across twelve hillsides after dry lightning.",
        "A chess pupil replays historic championship games asking why grandmasters sacrificed knights.",
    ],
    "F3": [
        "A marathon runner slows her pace for water and salt tablets to protect her knees.",
        "Shepherds guide pregnant ewes into sheltered straw barns ahead of freezing sleet.",
        "A sleepless parent naps beside a quiet crib to restore steady physical strength.",
        "Divers pause at shallow safety stops so lungs and blood clear nitrogen gently.",
        "Caretakers mist thirsty greenhouse ferns twice daily so delicate fronds stay emerald.",
        "A convalescing violinist starts with ten gentle minutes daily to rebuild finger endurance.",
        "Trail guides pack hearty dried figs and warm broth to keep shivering hikers alert.",
        "A dairy farmer checks calf temperatures at dawn to catch chills early.",
        "Swimmers stretch tight shoulders thoroughly before plunging into crisp mountain lakes.",
        "A potter rests aching wrists overnight rather than forcing clumsy clay throws.",
    ],
    "F4": [
        "Childhood buddies drive three hours through rain just to hug at an airport gate.",
        "Two quiet commuters share an umbrella during a downpour and become lifelong confidants.",
        "A lonely baker invites the night watchman inside for hot cinnamon rolls and banter.",
        "Cousins crowd around a cramped kitchen island laughing until tears streak their cheeks.",
        "A shy transfer student lights up when soccer teammates save her a cafeteria seat.",
        "Elderly neighbors sit side by side on front stoops watching fireflies in easy silence.",
        "A dog curls chin-first onto a grieving owner's knee offering wordless loyalty.",
        "Old bandmates reunite in a dusty garage and grin at the very first shared chord.",
        "A foster aunt braids a nervous kid's hair gently before the first day of school.",
        "Village knitters gather every snowy Tuesday swapping yarn skeins and warm sympathy.",
    ],
    "F5": [
        "A young paramedic takes charge at a chaotic fender bender and directs bystanders crisply.",
        "A head chef calls out dinner tickets decisively so twelve burners finish in lockstep.",
        "An expedition guide halts a reckless river crossing firmly before currents sweep anyone away.",
        "A crisp courtroom advocate cuts rambling excuses short and nails the central timeline.",
        "A mountain rescuer anchors belay ropes cleanly and hauls the stranded climber aloft.",
        "A shipyard boss inspects crooked hull welds personally and orders immediate rework.",
        "A quarterback silences huddle chatter and calls a bold fourth-down audible.",
        "A harbor pilot grabs the tug whistle and guides a listing barge clear of rocks.",
        "A studio director trims bloated scenes decisively so opening night runs taut.",
        "A trail boss picks the high ridge route confidently before afternoon thunder rolls in.",
    ],
    "F6": [
        "A frugal tailor saves brass zippers from torn coats to repair winter parkas.",
        "Sailors tar hemp rigging every August so salt spray never rots vital halyards.",
        "A prudent innkeeper keeps spare kerosene lamps and dry matches inside tin lockers.",
        "An accountant reconciles weekly ledger receipts carefully before releasing vendor checks.",
        "Homesteaders seal glass jars of tart plums to carry nutrition through bleak February.",
        "A bike courier oils drive chains weekly so reliable wheels never snap mid-route.",
        "Caretakers inspect copper roof flashing after every windstorm to stop costly leaks.",
        "A cabinetmaker stacks seasoned walnut planks under tarps so precious lumber stays flat.",
        "A careful renter sets aside emergency deposit cash before upgrading apartment furniture.",
        "Ranchers patch cedar fence posts promptly before hungry cattle wander into clover.",
    ],
    "F7": [
        "An aging calligrapher leaves brushed practice manuals to young neighborhood artists.",
        "A lighthouse keeper's daughter restores her grandfather's brass logbook for the town museum.",
        "Orchardists graft rare century-old pear twigs onto fresh saplings for tomorrow's harvest.",
        "A jazz drummer teaches neighborhood teenagers swing feel every Saturday for free.",
        "Parents bury a copper time capsule beneath a newly planted elm for future kids.",
        "A veteran midwife passes hand-annotated birth ledgers to her eager junior partner.",
        "Craftswomen teach traditional indigo dyeing at summer camps so ancient patterns endure.",
        "An oceanographer leaves open seabed charts so unborn crews sail uncharted reefs safely.",
        "A stonemason carves his apprentice's mark beside his own high inside the cathedral arch.",
        "Elders record lullabies in an endangered mountain tongue so grandchildren keep singing them.",
    ],
}

_R2_REGS_DISC_10: Dict[str, List[str]] = {
    "REG_T": [
        "Three decades passed before the slow glacier finally retreated past the granite moraine.",
        "Every Tuesday morning at seven sharp, the coastal ferry horn echoes across harbor fog.",
        "Moments before midnight struck, the final kiln gauge clicked into steady cooling phase.",
        "Centuries of seasonal floods layered pale limestone shelves along the canyon gorge.",
        "Within forty breathless seconds, the sudden squall crossed the entire valley ridge.",
        "After seven patient autumns, the grafted chestnut grove yielded its very first bushel.",
        "Yesterday's brief thaw froze overnight into glassy ridges across every cobbled lane.",
        "During the long Victorian decade, steamboats gradually replaced wooden coastal schooners.",
        "Two hours prior to sunrise, bakers begin sliding crusty rye loaves into brick hearths.",
        "Across four consecutive winters, migratory cranes returned to the exact same marsh bend.",
    ],
    "REG_A": [
        "Grip the oak plane firmly, lean both shoulders forward, and shave crisp pine curls.",
        "Haul the soaked anchor chain hand over hand until muddy flukes clear the bow.",
        "Strike the glowing iron bar squarely with quick hammer blows before orange fades red.",
        "Twist the brass valve counterclockwise, flush clear water through, and tighten the collar.",
        "Sprint hard across wet turf, plant your left boot firmly, and loft the cross wide.",
        "Knead the sticky dough rhythmically with heels of both palms until smooth elasticity forms.",
        "Row briskly with deep synchronized oar strokes against the rising outgoing tide.",
        "Clamp the cracked maple rib tightly, wipe excess hide glue, and torque wooden spools.",
        "Climb three steel rungs rapidly, clip your safety lanyard securely, and signal the crane.",
        "Carve shallow relief grooves carefully with angled gouges while rotating the basswood block.",
    ],
    "REG_F": [
        "A sudden hollow ache settled behind her ribs when the empty driveway grew quiet.",
        "Warm relief washed from tight jaw down to trembling fingertips once the siren faded.",
        "Bittersweet nostalgia rose inside his throat at the faint scent of wet cedar smoke.",
        "Quiet pride glowed warmly beneath her chest while watching the fragile kite climb steady.",
        "Prickly dread tightened across his shoulders as footsteps paused outside the dim door.",
        "Tender awe hushed every restless thought beneath the vaulted hush of ancient redwoods.",
        "Restless irritation buzzed behind her temples during the third pointless afternoon delay.",
        "Sudden buoyant joy lifted his tired stride the instant familiar laughter greeted him.",
        "Heavy grief pressed down like wet wool coats across an unusually silent house.",
        "Calm contentment softened her breathing while steady rain tapped softly against tin eaves.",
    ],
    "REG_E": [
        "Salt-crusted piers, crying gulls, and damp basalt boulders framed the misty northern cove.",
        "Towering sandstone cliffs cast long crimson shadows across dusty sagebrush and dry arroyos.",
        "Crowded market stalls overflowed with glossy eggplants, braided garlic, and striped canvas awnings.",
        "Dim cobbled alleys smelled of roasted chestnuts beneath flickering iron streetlamps and mist.",
        "Sun-drenched alpine meadows hummed with clover bees beneath jagged snow-streaked granite peaks.",
        "Hushed cedar groves buffered cool creek spray along mossy ferns and slick river cobbles.",
        "Wind-swept prairie flats stretched uninterrupted toward distant grain silos under bruised thunderheads.",
        "Bright coral shallows shimmered turquoise beside white limestone dunes and swaying sea oats.",
        "Bustling train concourses echoed beneath arched iron skylights and brass departure boards.",
        "Frozen birch taiga glittered silently beneath pale winter moonlight and drifted snowbanks.",
    ],
}

_R2_REGS_HELD_10: Dict[str, List[str]] = {
    "REG_T": [
        "Barely six heartbeats elapsed between the bright lightning flash and rattling porch windows.",
        "Throughout the humid July fortnight, cicadas chorused every dusk without missing an evening.",
        "Half a millennium ago, trading caravans paused nightly beside that dry limestone cistern.",
        "By late Thursday afternoon, the wet oil glaze had finally cured crisp to gentle touch.",
        "Twice each lunar month, king tides creep high across low coastal marsh boardwalks.",
        "Long before dawn broke pale gray, fishermen were already coiling damp nets onboard.",
        "Five swift years turned a clumsy spotted colt into a calm mountain trail mare.",
        "Right around noon every Sunday, bronze chapel bells ring twelve unhurried strokes.",
        "Over several quiet generations, ivy climbed completely over the abandoned quarry chimney.",
        "Just ten brisk minutes remained before the last regional coach departed the square.",
    ],
    "REG_A": [
        "Lace sturdy hiking boots tight, hoist the canvas pack high, and stride uphill briskly.",
        "Dip the horsehair brush lightly, pull one steady vertical stroke, and feather the corner.",
        "Pry rusted floorboards gently upward using wide steel bars without splitting dry joists.",
        "Cast the weighted fly smoothly upstream, mend slack line quickly, and watch the drift.",
        "Squeeze ripe Meyer lemons firmly through fine linen mesh into the chilled copper bowl.",
        "Crank the iron cider press steadily clockwise until amber juice streams into oak jugs.",
        "Braid three taut hemp strands evenly, whip loose ends tight, and cinch a bowline knot.",
        "Pedal vigorously out of the saddle, shift down cleanly, and crest the cobbled climb.",
        "Tap wooden wedges gently into the kerf, swing the maul squarely, and pop the billet open.",
        "Scoop glowing charcoal embers deftly with long tongs and bank them along hearth bricks.",
    ],
    "REG_F": [
        "A strange lump swelled unexpectedly in his throat watching his kid ride off solo.",
        "Gentle embarrassment warmed her cheeks when everyone burst into sudden happy birthday song.",
        "Sharp nervous butterflies fluttered deep in his stomach right before the curtain parted.",
        "Deep grateful serenity settled through tired limbs beside the glowing midnight stove.",
        "Stinging disappointment lingered sourly after months of hope vanished in one clipped sentence.",
        "Playful giddy delight bubbled up as snowflakes caught gently on upturned eyelashes.",
        "Lonely homesickness tugged quietly at her heart hearing an old hometown ballad.",
        "Stubborn quiet courage steadied his shaky knees stepping onto the high diving board.",
        "Wistful fondness softened his eyes turning over a dog-eared childhood adventure paperback.",
        "Sudden exhilarating wonder swept away morning fatigue at the sight of breaching whales.",
    ],
    "REG_E": [
        "Cramped spice bazaars buzzed with brass lanterns, woven rugs, and narrow tiled archways.",
        "Foggy coastal cliffs plunged steeply into churning slate surf speckled with drifting kelp.",
        "Wide sunlit vineyards rolled softly across terraced chalk hills toward cypress farmhouses.",
        "Steamy greenhouse aisles glistened with clay pots, wet gravel walkways, and hanging orchids.",
        "Quiet snow-hushed pine valleys curled blue woodsmoke from tiny timber chalets below ridges.",
        "Sun-bleached adobe courtyards framed terracotta fountains, prickly pear, and deep indigo doorways.",
        "Noisy iron foundries glowed amber beside soot-dark brick chimneys and stacked coal yards.",
        "Tangled cypress bayous mirrored Spanish moss, floating lily pads, and silent wooden skiffs.",
        "Breezy hilltop windmills overlooked patchwork wheat fields, stone walls, and winding dirt lanes.",
        "Cavernous marble libraries smelled faintly of beeswax beneath tall arched reading windows.",
    ],
}


def build_wave_r2_drives_registers_pack() -> Tuple[List[Dict[str, Any]], Dict[str, Any], Dict[str, Any]]:
    """Build 220-prompt Wave R2 pack (7 Drives x 20 + 4 Registers x 20 -> 110 Disc / 110 Held-Out),
    validating all CAS DSL expressions via canonical compiler AND zero-symbol/Jaccard<0.15 guard."""
    all_meta = list(WAVE_R2_DRIVES_META) + list(WAVE_R2_REGISTERS_META)
    dsl_audit = R1.validate_cas_dsl_batch([m["cas_dsl"] for m in all_meta])
    items: List[Dict[str, Any]] = []
    for meta in WAVE_R2_DRIVES_META:
        did = meta["id"]
        for i, txt in enumerate(_R2_DRIVES_DISC_10[did], 1):
            items.append({"id": f"r2_disc_{did.lower()}_{i:02d}", "axis_id": did, "group": "drive", "cas_dsl": meta["cas_dsl"], "split": "discovery", "prompt": txt})
        for i, txt in enumerate(_R2_DRIVES_HELD_10[did], 1):
            items.append({"id": f"r2_held_{did.lower()}_{i:02d}", "axis_id": did, "group": "drive", "cas_dsl": meta["cas_dsl"], "split": "heldout", "prompt": txt})
    for meta in WAVE_R2_REGISTERS_META:
        rid = meta["id"]
        for i, txt in enumerate(_R2_REGS_DISC_10[rid], 1):
            items.append({"id": f"r2_disc_{rid.lower()}_{i:02d}", "axis_id": rid, "group": "register", "cas_dsl": meta["cas_dsl"], "split": "discovery", "prompt": txt})
        for i, txt in enumerate(_R2_REGS_HELD_10[rid], 1):
            items.append({"id": f"r2_held_{rid.lower()}_{i:02d}", "axis_id": rid, "group": "register", "cas_dsl": meta["cas_dsl"], "split": "heldout", "prompt": txt})
    split_audit = R1.verify_zero_symbol_and_low_jaccard_split(items, max_jaccard=0.15)
    return items, dsl_audit, split_audit


def compute_56axis_orthogonality_and_drive_inversions(
    mlp_sigs_56: Dict[str, np.ndarray],
    top256_56: Dict[str, Any],
) -> Dict[str, Any]:
    """Compute exact 56x56 factorized orthogonality matrix + Drive inversion pairs (F1<->F7, F2<->F6, F3<->F5, F4<->F4)."""
    ids = list(mlp_sigs_56.keys())
    n = len(ids)
    mat = np.stack([mlp_sigs_56[k].astype(np.float32) for k in ids], axis=0)
    norms = np.linalg.norm(mat, axis=1, keepdims=True) + 1e-8
    unit = mat / norms
    cos_mat = (unit @ unit.T).astype(np.float64)

    off_cos = [float(cos_mat[i, j]) for i in range(n) for j in range(i + 1, n)]
    off_jacc = []
    for i in range(n):
        si = set(top256_56[ids[i]])
        for j in range(i + 1, n):
            sj = set(top256_56[ids[j]])
            off_jacc.append(float(len(si & sj)) / float(max(1, len(si | sj))))

    idx_map = {k: i for i, k in enumerate(ids)}
    inv_pairs = []
    for a, b in (("F1", "F7"), ("F2", "F6"), ("F3", "F5"), ("F4", "F4")):
        if a in idx_map and b in idx_map:
            sa, sb = set(top256_56[a]), set(top256_56[b])
            jac = float(len(sa & sb)) / float(max(1, len(sa | sb)))
            inv_pairs.append({
                "pair": f"{a}<->{b}",
                "cosine_similarity": round(float(cos_mat[idx_map[a], idx_map[b]]), 6),
                "top256_jaccard": round(jac, 6),
                "is_self_dual": (a == b),
            })

    return {
        "total_axes": n,
        "axis_ids": ids,
        "mean_offdiag_cosine": round(float(np.mean(off_cos)) if off_cos else 0.0, 6),
        "mean_abs_offdiag_cosine": round(float(np.mean(np.abs(off_cos))) if off_cos else 0.0, 6),
        "mean_offdiag_top256_jaccard": round(float(np.mean(off_jacc)) if off_jacc else 0.0, 6),
        "max_offdiag_top256_jaccard": round(float(np.max(off_jacc)) if off_jacc else 0.0, 6),
        "drive_inversion_pairs": inv_pairs,
    }


def evaluate_wave_r2_gate(drive_res: Dict[str, Any], reg_res: Dict[str, Any]) -> Dict[str, Any]:
    """Pre-registered Gate R2: >= 4/7 Drives AND >= 3/4 Registers separate at p < 0.01."""
    d_ids = [m["id"] for m in WAVE_R2_DRIVES_META]
    r_ids = [m["id"] for m in WAVE_R2_REGISTERS_META]
    d_pass = [d for d in d_ids if drive_res["axis_reports"][d]["separates_either_p_lt_0_01"]]
    r_pass = [r for r in r_ids if reg_res["axis_reports"][r]["separates_either_p_lt_0_01"]]
    gate_ok = bool(len(d_pass) >= 4 and len(r_pass) >= 3)
    return {
        "gate_name": "GATE_R2_56AXIS_SKELETON",
        "passed": gate_ok,
        "verdict": "VALIDATED" if gate_ok else ("GREY" if (len(d_pass) >= 3 or len(r_pass) >= 2) else "NOT_LICENSED"),
        "drives_passed_count": len(d_pass),
        "drives_passed": d_pass,
        "registers_passed_count": len(r_pass),
        "registers_passed": r_pass,
        "required_min_drives": 4,
        "required_min_registers": 3,
    }
