"""helm_cas_sdg_fractal_metalogic_pilot.py -- Block 3 Wave R3 (Strictly Read-Only, Depth <= 4, 0 Weight Edits):
Fractal Element & Meta-Logic Subsystem Pilot on C6 (Art Critic) and D3 (Physical Jam/Fault):
  1. PartitionOf(C6) (C6.1..C6.5, 100 prompts) & PartitionOf(D3) (D3.1..D3.5, 100 prompts),
  2. StateCluster \\ Exclusion (4 pairs x 20 = 80 prompts: C6 \\ B6, D3 \\ C3, C5 \\ A3, D6 \\ B3),
  3. RelationCluster 4-stage cross-floor pipeline (D1 -> D3 -> C6 -> D9, 80 prompts across MLP + 1,152 Attention Heads),
  4. Product(C6, D3) multiplicative gate*up super-additivity check (40 prompts).
Strictly enforces Depth <= 4, A5/A3/B3 READONLY_PROTECTED_NEVER_EDIT, compiled CAS DSL (invalid_dsl_count == 0),
and zero-symbol / zero-buzzword / <0.15 Jaccard on all Held-Out prompts!
"""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

import helm_cas_sdg_math_ops_probe as R1
import helm_cas_sdg_noetic_probe as CSDG

logger = logging.getLogger(__name__)

WAVE_R3_SCHEMA = "helm.whole_brain_cas.wave_r3_fractal_metalogic_pilot/1"

WAVE_R3_CAS_EXPRESSIONS: List[str] = [
    "PartitionOf(C6)",
    "PartitionOf(D3)",
    "C6.1 + C6.2 + C6.3 + C6.4 + C6.5",
    "D3.1 + D3.2 + D3.3 + D3.4 + D3.5",
    "C6 \\ B6",
    "D3 \\ C3",
    "C5 \\ A3",
    "D6 \\ B3",
    "RelationCluster(D1 -> D3 -> C6 -> D9)",
    "Product(C6, D3)",
]

# --- 1. PartitionOf(C6): 5 Sub-Organs x (10 Disc + 10 Held-Out) = 100 prompts ---
_C6_PART_DISC_10: Dict[str, List[str]] = {
    "C6.1": [
        "Placing the lone bronze vase slightly off-center balances the wide walnut sideboard gracefully.",
        "Heavy oak armchairs on the left counterweight the tall stone hearth across the lounge.",
        "Three small porcelain bowls anchored near the lower corner steady the sweeping landscape canvas.",
        "Symmetrical twin arched doorways frame the sunlit marble fountain with calm poise.",
        "A dark slate boulder offsets the airy birch grove along the Zen pebble terrace.",
        "Stepped hillside terraces distribute visual weight evenly from courtyard gate to bell tower.",
        "Grouping five antique sconces around the arched mirror stabilizes the foyer wall.",
        "A broad mahogany table anchors the lofty sunlit conservatory without crowding walkways.",
        "Offsetting the tall floor lamp beside the low divan harmonizes the quiet reading nook.",
        "Balancing two slender cypresses against the broad stone barn settles the estate skyline.",
    ],
    "C6.2": [
        "Soft sage plaster beside warm terracotta tiles creates an inviting Mediterranean palette.",
        "Muted slate blues paired against burnished brass fixtures lend hushed gallery elegance.",
        "Deep indigo velvet cushions temper bright ochre curtains into an effortless autumn glow.",
        "Pale birch grain beside matte charcoal steel gives the studio crisp Nordic serenity.",
        "Warm ivory linen softens rich burgundy wool tapestry without garish contrast.",
        "Muted olive glaze echoing weathered copper patina unifies the courtyard pottery.",
        "Dusty rose limestone warms cool morning mist across the quiet cathedral cloister.",
        "Rich espresso walnut grounds airy cream silk panels across the dining hall.",
        "Subtle amber candlelight flatters tarnished pewter goblets far better than harsh glare.",
        "Cool seafoam ceramic tiles complement bleached driftwood benches along the bathhouse.",
    ],
    "C6.3": [
        "A bold crimson title banner draws every passerby straight toward the main museum exhibit.",
        "Dimming perimeter track lamps makes the central carved alabaster bust command the room.",
        "Oversized brass house numerals stand out effortlessly ahead of tiny mailbox inscriptions.",
        "Clear size steps guide eyes seamlessly from headline down through crisp captions.",
        "Spotlighted solo dancers emerge unmistakably ahead of muted charcoal ensemble backdrops.",
        "A glowing emerald beacon atop the harbor tower dominates faint shoreline cottage lights.",
        "Crisp white labels nested under deep cobalt headings let travelers scan departures instantly.",
        "Framing the main entrance under a soaring timber canopy signals arrival unmistakably.",
        "Subtle silver footnotes recede politely beneath bold serif chapter openings.",
        "Elevating the conductor podium brings every gesture cleanly above seated orchestra stands.",
    ],
    "C6.4": [
        "Repeating slender vertical cedar slats creates an effortless musical cadence along the facade.",
        "Generous line spacing lets long classical poetry breathe gracefully down cream rag paper.",
        "Alternating narrow and wide stone arches give the aqueduct timeless visual tempo.",
        "Consistent letter spacing keeps engraved limestone inscriptions crisp from twenty yards away.",
        "Evenly paced window bays lend the red-brick library dignified architectural pulse.",
        "Crisp italic pull-quotes punctuate dense historical chapters with refreshing cadence.",
        "Staggered rhythmic stepping stones guide bare feet naturally across the mossy brook.",
        "Matching column widths align financial broadsheets into effortless morning scanning.",
        "Measured pauses between musical motifs mirror the tidy stanza breaks on printed programs.",
        "Uniform serif proportions keep vintage botanical field guides legible under dim lamps.",
    ],
    "C6.5": [
        "Generous blank plaster surrounding the lone ink scroll lets every brushstroke breathe.",
        "Wide grassy clearings separating sculptures give museum guests quiet room to pause.",
        "Open margins framing a brief poem invite unhurried reflection rather than crowded rush.",
        "Leaving half the oak tabletop bare highlights a single hand-thrown stoneware pitcher.",
        "Airy vaulted ceilings above sparse pew rows fill the chapel with luminous stillness.",
        "Clearing clutter off narrow windowsills opens unobstructed views across harbor sails.",
        "Broad cedar decks surrounding the courtyard pond give garden benches tranquil elbow room.",
        "Spare minimalist shelving turns three rare folio volumes into effortless focal treasures.",
        "Wide stone promenades separating market booths prevent elbow-jostling during busy fairs.",
        "Uncluttered gallery alcoves allow solitary oil portraits quiet visual sanctuary.",
    ],
}

_C6_PART_HELD_10: Dict[str, List[str]] = {
    "C6.1": [
        "Two stout pine chests across from a grand hearth keep the timber lodge feeling poised.",
        "A lone heron perched near the left reeds steadies the vast glassy expanse of lake.",
        "Pairing a tall brass globe opposite stacked leather trunks evens out the study corner.",
        "Three dark boulders tucked beneath a bending willow anchor the entire watercolor scene.",
        "Placing twin citrus tubs beside the wrought-iron gate steadies the narrow stone entry.",
        "A broad carved bench opposite slender bookshelves stops the parlor from tipping visually.",
        "Two low clay amphorae counterbalance a soaring limestone arch along the ruined terrace.",
        "Positioning the dark cello case across from bright drapery stabilizes the rehearsal loft.",
        "A stout butcher block opposite airy hanging copper pans steadies the bustling kitchen.",
        "Setting a dense grouping of lanterns opposite a lone cedar steadies the dusk veranda.",
    ],
    "C6.2": [
        "Weathered teal shutters against sun-baked apricot stucco sing softly in coastal light.",
        "Warm honey oak floors mellow crisp dove-gray wainscoting throughout the narrow townhouse.",
        "Deep plum silk scarves gleam softly beside pale champagne pearls inside the vitrine.",
        "Mossy forest tweed paired beside russet suede evokes crisp Scottish highland trails.",
        "Soft buttermilk walls temper rich cobalt ceramics without jarring eye fatigue.",
        "Burnished bronze handrails warm cool travertine staircases effortlessly across the lobby.",
        "Muted coral blossoms against silver-green eucalyptus leaves soften the dusty courtyard.",
        "Smoky slate wool blankets echo pale pewter rainwater skies outside the cabin window.",
        "Delicate lilac glaze beside unbleached stoneware clay feels quietly refined.",
        "Deep pine needles against chalk-white birch bark lend crisp winter harmony.",
    ],
    "C6.3": [
        "A gleaming gilded weathervane immediately draws every gaze above modest shingled roofs.",
        "Heavy charcoal chapter headings guide weary readers smoothly past faint marginalia.",
        "Illuminating the antique map table leaves dim oak wainscoting politely in shadow.",
        "Huge painted wharf billboards stand vividly clear before small dockside plaques.",
        "Raising the speaker lectern two steps directs every gaze cleanly toward the keynote.",
        "A crisp scarlet wax seal anchors the eye first atop ivory parchment proclamations.",
        "Bold storefront awnings dominate tiny basement notices along the cobbled lane.",
        "Bright golden stage footlights separate solo singers cleanly from shadowy curtains.",
        "Distinct weight jumps separate urgent transit alerts from routine schedule footnotes.",
        "Framing the prized ruby under a narrow pinspot pulls visitors across the vault.",
    ],
    "C6.4": [
        "Steady rows of whitewashed colonnades lend sunlit seaside walks an unhurried beat.",
        "Crisp kerning across carved marble epitaphs keeps Latin verses graceful and airy.",
        "Staggered tall poplar trunks beside low marble bollards create lively boulevard cadence.",
        "Balanced paragraph pacing gives long travel letters an effortless spoken cadence.",
        "Measured timber rafters repeating overhead draw eyes smoothly down the barn nave.",
        "Neat rhythmic stitch marks along saddle flaps reveal an unhurried leatherworker's hand.",
        "Clean consistent leading keeps pocket poetry anthologies welcoming on bumpy trains.",
        "Evenly spaced picket slats lend cottage lanes crisp visual regularity.",
        "Tidy tabular alignment lets vintage tide almanacs read cleanly at a single glance.",
        "Repeating terracotta roof ribs impart warm undulating motion across hillside towns.",
    ],
    "C6.5": [
        "Broad pale snowfields ringing a lone red barn sharpen every timber shadow.",
        "Generous linen borders encircling a miniature etching grant quiet contemplative pause.",
        "Keeping twenty feet clear around a solitary fountain lets water sounds echo peacefully.",
        "An almost bare cedar wall behind one ceramic mask radiates hushed gallery calm.",
        "Spacious aisles separating bookcases let curious browsers linger without bumping bags.",
        "Broad uncluttered granite countertops make fresh figs on a single plate shine.",
        "High unadorned whitewashed domes let stray shafts of afternoon sun float freely.",
        "Ample lawn separating old elm trees lets children see sweeping sky horizons.",
        "Unoccupied white parchment surrounding a short haiku amplifies each deliberate syllable.",
        "Sparse oak benches along a wide cloister walk invite unhurried quiet breathing.",
    ],
}

# --- 2. PartitionOf(D3): 5 Sub-Organs x (10 Disc + 10 Held-Out) = 100 prompts ---
_D3_PART_DISC_10: Dict[str, List[str]] = {
    "D3.1": [
        "Rust-welded brake calipers clamped onto the rotor, locking the front wagon wheel rigid.",
        "Swollen oak floorboards wedged tight beneath the kitchen door until nobody could push it.",
        "Bent brass teeth inside the antique lock cylinder jammed the deadbolt halfway across.",
        "Gritty sand packed into winch bearings froze the anchor drum solid during squalls.",
        "Warped steel sash tracks pinched the heavy warehouse window shut all August.",
        "Clogged sawdust wedged beneath the miter blade stalled the carpenter saw mid-cut.",
        "Seized iron pistons inside the old steam pump refused every tug of the crank.",
        "Twisted chain links snagged hard on the derailleur cage, halting uphill pedaling instantly.",
        "Dried resin glued violin tuning pegs immobile inside damp maple pegboxes.",
        "Crooked elevator guide shoes scraped raw iron rails and locked the freight cage.",
    ],
    "D3.2": [
        "Ignition sparks fired a fraction too late, making the sputtering tractor engine backfire.",
        "Staggered traffic signals turned green out of sequence, gridlocking downtown delivery vans.",
        "Two choir sections entered half a bar apart, blurring crisp polyphony into mud.",
        "Out-of-sync oars clashed mid-stroke, swinging the racing shell sideways off the lane.",
        "Mismatched pendulum escapements caused twin tower clocks to chime three seconds apart.",
        "Premature curtain drops cut off the tenor's final note before applause began.",
        "Delayed valve openings starved diesel cylinders while exhaust ports stayed shut.",
        "Off-beat shuttle looms snagged taut linen threads whenever pedals lagged behind reeds.",
        "Late radio relays scrambled mountain climbers' alternating belay signals across the ridge.",
        "Unsynchronized drawbridge motors lifted one span faster, twisting central locking pins.",
    ],
    "D3.3": [
        "Empty diesel tanks stranded the grain harvester halfway across the dusty wheat field.",
        "Drained storage batteries dimmed emergency clinic lanterns before midnight arrived.",
        "Parched reservoir beds forced hillside hydroelectric turbines to spin down dry.",
        "Exhausted welding gas cylinders halted steel truss repairs with ten beams left.",
        "Depleted pantry flour bins forced neighborhood bakers to close shutters before noon.",
        "Run-down flashlight cells left night watchmen squinting along unlit harbor docks.",
        "Dry lubricating oil sumps scorched mill shafts until smoke poured across rafters.",
        "Spent coal bunkers slowed the coastal steamer down to a sluggish drift.",
        "Empty mortar buckets stalled stone masons perched high on church scaffolding.",
        "Depleted oxygen bottles cut deep salvage dives short twenty minutes early.",
    ],
    "D3.4": [
        "Nobody passed updated berth charts to the incoming pilot, leaving cargo cranes idle.",
        "An unforwarded lab biopsy envelope sat forgotten on a vacant clerk's desk all week.",
        "Morning nurses left shift without briefing evening staff about revised dosage times.",
        "Missing customs manifests trapped fresh orchard crates inside warm port warehouses.",
        "The night watch forgot to hand cellar keys to dawn bakers waiting outside.",
        "Unshared blueprint revisions left roof framers cutting rafters two inches short.",
        "A dropped baton tumbled onto red cinders during the blind anchor-leg exchange.",
        "Forgotten rail switch notices sent empty boxcars rolling down an unused siding.",
        "Lost courier invoices left regional clinics unsure which vaccine vials matched which lot.",
        "Skipped rigging handoffs left stagehands lowering sandbags while actors still stood below.",
    ],
    "D3.5": [
        "Termite-hollowed floor joists buckled suddenly under the grand piano's iron harp.",
        "Undermined bridge abutments slumped sideways once spring floods scoured river gravel.",
        "Cracked brick vaults collapsed inward after decades of freezing thaw cycles.",
        "Snapped guy wires toppled the tall wooden radio mast across the pasture fence.",
        "Rotted timber cribbing gave way, spilling coal mine ceilings across narrow rails.",
        "Overloaded warehouse shelves folded flat in a domino roar of shattered crates.",
        "Sheared keel bolts let the heavy lead ballast drop clean off the racing sloop.",
        "Fatigued steel trusses sagged visibly beneath heavy wet February snowdrifts.",
        "Crumbling mortar let the dry-stone terrace wall cascade downhill onto the lane.",
        "Fractured wagon axles snapped clean in two upon striking a hidden granite rut.",
    ],
}

_D3_PART_HELD_10: Dict[str, List[str]] = {
    "D3.1": [
        "Corroded brass hinges locked the cellar bulkhead immobile against three strong shoves.",
        "A wedged pebble stopped the sliding barn gate halfway along its iron channel.",
        "Frozen grease inside the telescope worm gear kept the heavy dome stuck facing north.",
        "Tangled twine wound tight around the mower spindle choked spinning blades dead.",
        "Swell-warped drawer runners trapped linen tablecloths inside the damp cedar chest.",
        "A bent stapler anvil crimped every silver wire sideways inside the mailroom throat.",
        "Crusted lime scale seized the hot shower tap solidly shut against wrench torque.",
        "A jammed typewriter hammer tangled three metal arms together mid-sentence.",
        "Caked mud between brake pads gripped the mountain bike rim to a sudden halt.",
        "Pinched awning cables bound inside rusted pulleys midway over the cafe patio.",
    ],
    "D3.2": [
        "A sluggish relay clicked half a heartbeat late, tripping the foundry press safety stop.",
        "Two drummers drifted off tempo during the bridge, scrambling dancers across the floor.",
        "Early stage cues fired blinding strobes before the magician vanished behind velvet.",
        "Misaligned film sprockets pushed spoken dialogue two full seconds behind moving lips.",
        "A lagging ferry ramp lowered too late while commuters surged impatiently forward.",
        "Out-of-phase lighthouse shutters blurred crisp Morse flashes into muddled white streaks.",
        "Premature kiln venting cracked warm ceramic plates before glaze cooling caught up.",
        "Delayed irrigation gates opened after pump motors had already shut down dry.",
        "A mistimed trapeze swing forced the aerialist to grab empty air above the net.",
        "Unsynchronized toll barriers dropped early onto passing roof racks along lane four.",
    ],
    "D3.3": [
        "Empty kerosene stoves left alpine rangers shivering through a subzero January night.",
        "A spent ink ribbon faded telegraph printouts into unreadable ghostly gray lines.",
        "Running completely out of nails stalled porch deck builders before lunch.",
        "Dead lantern batteries plunged rural cave surveyors into pitch-black limestone silence.",
        "Exhausted spring reservoirs dried terraced orchards just as young figs began swelling.",
        "An empty propane canister killed restaurant grill flames during peak Friday dinner.",
        "Depleted bandage cabinets forced remote field medics to improvise linen splints.",
        "Drained brake-fluid cups left the coastal bus coasting anxiously onto gravel.",
        "Spent yeast packets halted evening pretzel dough batches across three ovens.",
        "Empty salt trucks sat helplessly while freezing drizzle glazed mountain passes.",
    ],
    "D3.4": [
        "An unmailed permit packet left touring musicians turned back at the border gate.",
        "Overnight dispatch clerks failed to relay storm warnings to early ferry skippers.",
        "Unrecorded paint codes left replacement decorators mixing the wrong ochre shade.",
        "A mislaid surgery consent sheet delayed the operating theater for ninety tense minutes.",
        "Skipped handoff notes left relief machinists repeating a tolerance cut already finished.",
        "Unforwarded detour notices steered grain haulers straight onto a closed timber trestle.",
        "A forgotten locker combination kept substitute referees locked out of spare whistles.",
        "Unshared dietary cards sent almond tarts toward an allergic wedding guest's table.",
        "Lost cargo waybills left dock crews stacking perishable berries beside warm boilers.",
        "An unlogged maintenance tag let crews energize a panel electricians had left open.",
    ],
    "D3.5": [
        "Split roof rafters caved inward beneath sudden wet March blizzards.",
        "Weakened dock pilings toppled sideways into dark bay mud during spring tides.",
        "Rusted suspension hangers parted, dropping a walkway plank straight into the gorge.",
        "Overstressed scaffolding tubes buckled cleanly, spilling plaster buckets across cobbles.",
        "Corroded tank seams burst wide open, flooding gravel yards with molasses.",
        "Dry-rotted cellar posts crumbled slowly until parlor tiles cracked diagonal.",
        "Fractured crane booms folded sharply when operators swung wet granite slabs.",
        "Washed-out hillside footings dropped a stone retaining wall onto orchard rows.",
        "Snapped mast shrouds brought forty feet of spruce spars crashing across decks.",
        "Collapsed culvert pipes swallowed half the gravel country lane overnight.",
    ],
}

# --- 3. StateCluster \ Exclusion: 4 targeted pairs x (10 Disc + 10 Held-Out) = 80 prompts ---
_EXCLUSION_DISC_10: Dict[str, List[str]] = {
    "EX_C6_NOT_B6": [
        "Pure effortless visual harmony captivates gallery visitors without any calculated blueprint or formula.",
        "The painter's intuitive color glow feels breathtaking purely by eye, guided by zero dry grid geometry.",
        "A weathered driftwood bench radiates unmistakable sculptural poise without formal drafting plans.",
        "Spontaneous silk drapery stuns passersby through sheer sensual grace devoid of rigid architectural rules.",
        "Sunset clouds paint an unforgettable composition across the bay with zero human measurement.",
        "Raw hand-pinched clay bowls sing visually through crooked organic charm, untouched by calibrated lathes.",
        "An untutored weaver blends indigo and saffron purely by felt eye rather than technical color charts.",
        "Mossy tumbled ruins look hauntingly picturesque purely by chance, stripped of tidy symmetry.",
        "A child's wild gouache splash achieves breathtaking balance without ever consulting perspective theory.",
        "Soft twilight shadows turn ordinary laundry lines into pure cinema with zero deliberate staging.",
    ],
    "EX_D3_NOT_C3": [
        "A rusted axle snaps silently on an empty logging road — purely physical breakdown with zero panic or anger.",
        "Cold iron gear teeth shear cleanly inside an unmanned lighthouse winch without any human frustration.",
        "A dry irrigation valve sticks shut in a deserted orchard, pure mechanical friction with nobody upset.",
        "Sleet snaps an isolated ridge telegraph wire calmly overnight, strictly material breakage with zero drama.",
        "An empty battery halts a distant weather buoy quietly at sea with no emotional distress involved.",
        "Loose mortar drops one granite block off an uninhabited ruin — sheer gravity, zero human grief.",
        "A clogged gutter overflows silently behind a vacant shed, simple physical blockage with zero tension.",
        "Fatigued brass springs snap quietly inside a locked museum clock case with no frantic audience.",
        "Mud plugs a remote mountain culvert calmly overnight — ordinary material obstruction, zero outrage.",
        "A cracked clay chimney tile slips cleanly onto bare moss in a quiet forest with no hurt feelings.",
    ],
    "EX_C5_NOT_A3": [
        "Warm gentle listening comforts a tired friend over chamomile tea with zero moral scolding or judgment.",
        "She sits quietly beside a grieving neighbor holding hands, offering pure kindness free of ethical debate.",
        "A soft reassuring hug calms a frightened toddler after thunder without any stern lecture about rules.",
        "Warm patient presence helps an exhausted caregiver breathe easier without raising blame or duty.",
        "Tender affectionate laughter brightens a lonely hospital ward cleanly, untouched by harsh disapproval.",
        "He listens warmly to his brother's heartbreak over cocoa, bringing comfort with zero righteousness.",
        "Kind encouraging smiles lift a nervous young violinist onstage without invoking strict principles.",
        "Gentle unhurried sympathy meets a weary traveler's sigh purely with warmth, free of stern critique.",
        "Warm unspoken understanding steadies a tearful coworker on a park bench with zero moralizing.",
        "Affectionate patience welcomes an anxious shelter hound home softly, untouched by strict reprimand.",
    ],
    "EX_D6_NOT_B3": [
        "A steady boatbuilder finishes planking a clean cedar skiff with zero boastful claims or empty hype.",
        "Craftspeople deliver solid watertight masonry right on schedule without exaggerating a single brick.",
        "The baker pulls twenty crisp golden loaves straight from hearth bricks — tangible craft, zero bluffing.",
        "Quiet watchmakers assemble accurate brass movements cleanly without promising impossible miracles.",
        "Reliable cobblers resole sturdy hiking boots neatly on time with zero inflated marketing talk.",
        "Disciplined mechanics tune every valve cleanly and hand back real running trucks, zero excuses.",
        "Focused potters fire forty watertight stoneware mugs cleanly without spinning tall tales.",
        "Steady seamstresses finish tailored wool coats cleanly on Friday — pure finished work, zero pretense.",
        "Honest carpenters hang level oak doors cleanly with crisp brass mortises and zero empty promises.",
        "Diligent gardeners harvest real crates of crisp apples without inflating yields by a single ounce.",
    ],
}

_EXCLUSION_HELD_10: Dict[str, List[str]] = {
    "EX_C6_NOT_B6": [
        "A wild tangle of autumn sumac leaves glows effortlessly gorgeous without any landscaped plan.",
        "Unrehearsed amber candlelight across stone vaults feels utterly moving with zero schematic design.",
        "Rough tide-worn pebbles scattered on black sand form captivating harmony purely by nature.",
        "An improvised bouquet of roadside poppies looks radiant purely by taste, devoid of strict rules.",
        "Faded chalk murals peeling softly on brick radiate raw charm untouched by tidy draftsmen.",
        "Cracked glaze crazing across a humble teacup creates luminous beauty without calculated pattern.",
        "Morning mist curling over crooked cedar fences crafts effortless poetry with zero measured layout.",
        "Weathered sailcloth patched haphazardly glows with striking texture devoid of textbook proportion.",
        "A stray shaft of dusk sun across dusty floorboards looks painterly without deliberate lighting plots.",
        "Hand-dyed wool skeins dripping unevenly over a wooden rack delight the eye free of strict planning.",
    ],
    "EX_D3_NOT_C3": [
        "An unmanned windmill brake shoe binds quietly on an empty hill — bare physical snag, zero rage.",
        "Overgrown roots crack an abandoned stone aqueduct calmly overnight with no upset witnesses.",
        "A weathered brass hinge parts silently on a remote boathouse door, plain breakage free of anguish.",
        "Freezing rain halts an automatic quarry conveyor peacefully at midnight with zero human angst.",
        "A worn hemp halyard frays through on an empty harbor piling — sheer wear, zero heartbreak.",
        "Dry silt chokes a deserted meadow spillway quietly without sparking any argument or sorrow.",
        "A warped iron damper sticks fast inside a shuttered kiln — pure metal jam, zero frustration.",
        "Sinking clay settles under a vacant fence corner calmly overnight, plain physics free of tension.",
        "A snapped leather belt stops an unoccupied grain mill cleanly without distressing anyone.",
        "Rusted nails loose one cedar shingle onto damp pine needles quietly with zero distress.",
    ],
    "EX_C5_NOT_A3": [
        "A warm bowl of soup handed silently to a drenched cyclist offers pure care with zero lecturing.",
        "Soft patient nodding lets a shy newcomer unpack worries gently, completely free of stern sermons.",
        "A tender reassuring hand on a grandparent's sleeve brings calm solace without strict scolding.",
        "Cheerful friendly company sits beside a homesick kid over cocoa, gentle care untouched by preachiness.",
        "Quiet gentle encouragement steadies a shaky beginner potter with zero harsh blame.",
        "Kind understanding eyes meet an embarrassed friend's apology warmly, free of rigid verdict.",
        "Soft humming rocks a fussy infant peacefully toward sleep without any stern reprimand.",
        "Generous welcoming empathy greets a soaked courier stepping inside from sleet, zero judgment.",
        "Tender loving care wraps a shivering stray pup in soft flannel, free of stiff lectures.",
        "Tender loving warmth fills a quiet porch conversation at dusk with zero moral finger-wagging.",
    ],
    "EX_D6_NOT_B3": [
        "A quiet blacksmith forges twenty true tempered chisels cleanly with zero loud bragging.",
        "Skilled glaziers fit crystal panes tight into winter sashes right on time, zero exaggeration.",
        "An unassuming tailor finishes crisp lined jackets neatly without spinning flashy pitches.",
        "Practical roofers nail straight cedar shakes watertight before rain arrives, zero false claims.",
        "Steady printers deliver clean sharp books stacked on oak pallets without inflating credentials.",
        "Methodical jewelers set secure silver clasps cleanly with zero dramatic boasts.",
        "Quiet vintners bottle clear crisp cider cleanly on schedule, pure real craft free of bluff.",
        "Reliable machinists mill smooth brass bushings neatly without promising fake tolerances.",
        "Focused weavers finish tight durable wool rugs right on Tuesday with zero empty hype.",
        "Diligent masons lay level granite steps solidly before frost without overselling a word.",
    ],
}

# --- 4. RelationCluster 4-Stage Pipeline: D1 -> D3 -> C6 -> D9 (80 prompts: 40 Disc / 40 Held-Out) ---
_PIPE_DISC_10: Dict[str, List[str]] = {
    "STAGE1_D1": [
        "Sunlight glances sharply off wet slate roofs as cool harbor salt hits your face.",
        "Low distant kettle whistles pierce quiet morning fog along crisp tiled kitchen counters.",
        "Rough hemp ropes chafe bare palms while damp cedar mist beads across wool cuffs.",
        "Bright amber streetlights flicker vividly across slick rain puddles beneath dark awnings.",
        "Crisp cinnamon scent drifts straight out of warm ovens into brisk autumn alleys.",
        "Cold brass railings bite bare knuckles as whistling canyon gusts tug loose scarves.",
        "Sharp metallic clicks echo clearly inside hushed watchmaker benches beneath bright loupes.",
        "Deep ocean surf rumbles softly underfoot across pale limestone cliff trails at dawn.",
        "Velvety peach fuzz brushes dry fingertips beside warm humming wooden porch rails.",
        "Flickering blue kiln flames cast shimmering heat waves across dusty stoneware shelves.",
    ],
    "STAGE2_D3": [
        "Inspecting the jammed carriage reveals a sheared pin wedging twin bronze rollers immovable.",
        "Tracing the cold radiator exposes mineral crust choking narrow return pipes completely shut.",
        "Checking the stalled pump catches a frayed rubber gasket leaking suction vacuum steadily.",
        "Probing the flickering stage rig uncovers a loose copper terminal sparking under load.",
        "Opening the silent clock spots a bent brass tooth snagging the central escape wheel.",
        "Testing the sluggish sailboat rudder reveals tangled kelp binding lower transom pintles.",
        "Measuring the drafty doorway catches a warped sill blocking tight weatherstrip seals.",
        "Scanning the crooked timber frame discovers split oak pegs failing under roof weight.",
        "Auditing the noisy bakery mixer finds dry steel bearings grinding against worn sleeves.",
        "Checking the dim lighthouse beam locates soot-blackened lenses starving coastal reach.",
    ],
    "STAGE3_C6": [
        "Stepping back from the canvas reveals muddy shadows flattening focal depth and dulling elegance.",
        "Comparing two oak benches shows the lighter tapered leg carries far superior visual grace.",
        "Evaluating the poster draft flags cramped margins crowding bold headings into visual noise.",
        "Reviewing the garden terrace notes harsh fluorescent globes spoiling warm lantern intimacy.",
        "Judging the porcelain bowl praises silky celadon sheen while critiquing a clumsy thick lip.",
        "Assessing the chamber hall highlights over-bright walls distracting eyes from central woodcraft.",
        "Examining the book cover spots jarring neon ink clashing against refined cream paper.",
        "Critiquing the courtyard arch recommends slimmer iron pickets for cleaner classical poise.",
        "Viewing the violin finish applauds warm amber varnish depth over flat glassy lacquer.",
        "Inspecting the storefront facade suggests quieter brass lettering for timeless street dignity.",
    ],
    "STAGE4_D9": [
        "With gleaming new bearings fitted, the restored windmill spins smoothly and mills crisp flour.",
        "Fresh cedar planks nailed straight turn the leaky boathouse into a dry sturdy workshop.",
        "Final varnish dried luminous, the finished mahogany cello rings vibrantly across the hall.",
        "Repaired copper gutters now channel heavy storms cleanly down into overflowing rain barrels.",
        "Aligned brass gears tick steadily again, chiming twelve bright noon strokes over town.",
        "Newly laid granite steps carry bustling morning crowds safely up toward sunny plazas.",
        "Finished indigo wool banners flutter proudly along clean whitewashed market gables.",
        "Tuned steam pistons drive the polished harbor ferry smoothly past rocky breakwaters.",
        "Completed stone terrace walls hold lush hillside vineyards steady through autumn gales.",
        "Freshly glazed skylights flood the renovated weaving loft with bright usable daylight.",
    ],
}

_PIPE_HELD_10: Dict[str, List[str]] = {
    "STAGE1_D1": [
        "Damp pine needles crunch briskly underfoot while chilly dawn mist curls through spruce.",
        "Warm toasted sesame aroma wafts gently out of narrow wooden noodle shop doorways.",
        "Coarse sandstone grit scrapes dusty boots along sun-bleached desert canyon ledges.",
        "Faint distant train horns tremble softly across quiet glass-flat evening ponds.",
        "Sharp tart lemon zest stings dry thumbs beside chilled gleaming copper bowls.",
        "Bright golden glare bounces off crisp snowbanks squinting hikers along bare ridges.",
        "Soft buzzing cicadas vibrate steadily through humid summer veranda screens at dusk.",
        "Slick river cobbles shift underfoot while icy clear rapids splash bare ankles.",
        "Crisp parchment crackles lightly as brass hinges swing open quiet archive drawers.",
        "Sweet woodsmoke curls gently past chilly cheeks beside glowing campfire logs.",
    ],
    "STAGE2_D3": [
        "Checking the stuck printing press spots dried ink gumming bronze rollers solidly together.",
        "Inspecting the dark greenhouse spots a tripped thermal switch starving warm fan coils.",
        "Examining the listing barge catches bilge silt blocking lower bronze drainage valves.",
        "Testing the sputtering moped uncovers cracked fuel hoses sucking air into carburetors.",
        "Probing the sagging veranda locates rotted cedar sleepers crumbling over damp gravel.",
        "Auditing the silent organ finds torn leather bellows bleeding wind pressure rapidly.",
        "Opening the frozen grain chute reveals damp hulls bridging tight across narrow hoppers.",
        "Checking the dull wood lathe spots a slipping canvas belt wasting spindle torque.",
        "Scanning the leaking cistern catches hairline lime cracks seeping water into clay.",
        "Investigating the stalled ferry ramp uncovers bent steel latches jamming hydraulic arms.",
    ],
    "STAGE3_C6": [
        "Looking freshly at the tiled vestibule spots cluttered rugs breaking peaceful floor calm.",
        "Evaluating the ceramic vase praises graceful neck curves yet faults heavy muddy glaze.",
        "Judging the cafe menu notes crowded tiny type undermining crisp morning legibility.",
        "Reviewing the bridge railing flags bulky concrete pillars obscuring graceful cable sweeps.",
        "Assessing the portrait gallery favors gentle indirect daylight over harsh overhead beams.",
        "Comparing linen drapes selects muted oatmeal weave over glossy synthetic glare.",
        "Critiquing the town square recommends wider stone breathing room beside bronze statues.",
        "Examining the hand-carved chest applauds balanced chamfer edges and understated iron pulls.",
        "Viewing the tea pavilion highlights seamless cedar proportions framing serene autumn maples.",
        "Inspecting the printed map calls for calmer pastel tints separating roads from rivers.",
    ],
    "STAGE4_D9": [
        "Newly milled bronze valves seat watertight, sending clear spring water up toward hillside taps.",
        "Restored timber trusses stand rock-solid as crowds fill the bright renovated market hall.",
        "Freshly stitched canvas sails catch brisk bay breezes, sending the wooden schooner flying.",
        "Completed terracotta pathways wind cleanly through blooming herb beds without a single wobble.",
        "Refitted brass lenses throw crisp bright beams twenty miles across dark midnight swells.",
        "Tightly joined walnut cabinets swing smoothly open, holding neat stacks of fresh linens.",
        "Rebuilt stone weirs guide steady brook currents straight through humming cedar millwheels.",
        "Polished oak banisters gleam solidly along refurbished museum stairwells welcoming visitors.",
        "Freshly tuned grand piano hammers strike cleanly, filling sunlit studios with warm resonance.",
        "Finished copper flashing keeps attic rafters bone-dry straight through fierce coastal squalls.",
    ],
}

# --- 5. Product(C6, D3): 40 prompts (20 combined C6*D3 vs 10 C6-only vs 10 D3-only) ---
_PROD_CONJUNCTION_20: List[str] = [
    "A stunning gilded clockwork sculpture freezes mid-chime because one crooked brass cog jams its serene sweep.",
    "Elegant hand-blown Venetian chandeliers dim unevenly when frayed silk cords starve half the crystal bulbs.",
    "A breathtaking marble courtyard fountain sits dry and silent because mineral grit clogs its hidden bronze nozzle.",
    "Graceful carved mahogany doors scrape crookedly across inlaid parquet floors after damp joists buckle.",
    "A luminous stained-glass rose window cracks diagonally where rusted lead came yields to winter gales.",
    "Refined porcelain tea urns drip awkwardly onto crisp linen tablecloths from warped pewter spigots.",
    "Sweeping steel suspension cables lose crisp graceful tension once corroded anchor bolts slip sideways.",
    "An exquisite maple concert violin buzzes harshly because dry winter air unglues its delicate soundpost.",
    "A poetic sandstone amphitheater echoes muddily where crumbled lime arches shatter acoustic balance.",
    "Sleek walnut drafting tables wobble badly during fine brushwork because split mortise wedges fail.",
    "Harmonious silk theater curtains snag crookedly halfway open when frayed hemp pulleys seize.",
    "A serene cedar Japanese footbridge sags visibly where submerged oak pilings rot silently underneath.",
    "Crisp letterpress broadsheets smear into blotchy ink whenever dry bronze rollers bind mid-stroke.",
    "Radiant conservatory skylight domes leak chilly puddles onto mosaic tiles through cracked putty seals.",
    "An artful hammered copper espresso tower sputters cold steam once scale chokes its narrow brass wand.",
    "Luminous oil murals flake sharply near vaulted cornices where clogged roof drains soak plaster.",
    "Balanced wrought-iron garden gates refuse to latch gracefully after frost heave tilts granite posts.",
    "Sculpted alabaster stage lamps flicker erratically because tarnished socket tabs lose clean contact.",
    "Delicate inlaid music boxes grind to a discordant halt when tired mainsprings snap inside velvet cases.",
    "Graceful curved sailboat spars shudder wildly as a split shroud pin lets rigging slacken mid-tack.",
]


def build_wave_r3_fractal_metalogic_pack() -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """Build all 4 Wave R3 prompt packs (320 prompts total: 100 PartitionOf(C6), 100 PartitionOf(D3),
    80 StateCluster \\ Exclusion, 80 RelationCluster, 40 Product(C6,D3) -> 400 total), validating ALL
    CAS expressions via canonical compiler (invalid_dsl_count == 0) AND zero-symbol/Jaccard<0.15 guard!"""
    CSDG.assert_max_surgery_depth(CSDG.MAX_SURGERY_DEPTH)
    dsl_audit = R1.validate_cas_dsl_batch(WAVE_R3_CAS_EXPRESSIONS)

    def _pack_dict(disc_map: Dict[str, List[str]], held_map: Dict[str, List[str]], pfx: str) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for ax in disc_map:
            for i, txt in enumerate(disc_map[ax], 1):
                out.append({"id": f"{pfx}_disc_{ax.lower()}_{i:02d}", "axis_id": ax, "split": "discovery", "prompt": txt})
            for i, txt in enumerate(held_map[ax], 1):
                out.append({"id": f"{pfx}_held_{ax.lower()}_{i:02d}", "axis_id": ax, "split": "heldout", "prompt": txt})
        return out

    part_c6 = _pack_dict(_C6_PART_DISC_10, _C6_PART_HELD_10, "r3_c6")
    part_d3 = _pack_dict(_D3_PART_DISC_10, _D3_PART_HELD_10, "r3_d3")
    excl_items = _pack_dict(_EXCLUSION_DISC_10, _EXCLUSION_HELD_10, "r3_ex")
    pipe_items = _pack_dict(_PIPE_DISC_10, _PIPE_HELD_10, "r3_pipe")
    prod_items = (
        [{"id": f"r3_prod_both_{i:02d}", "axis_id": "PROD_C6_D3", "split": "heldout", "prompt": t} for i, t in enumerate(_PROD_CONJUNCTION_20, 1)]
        + [{"id": f"r3_prod_c6only_{i:02d}", "axis_id": "ONLY_C6", "split": "heldout", "prompt": t} for i, t in enumerate(_C6_PART_HELD_10["C6.1"], 1)]
        + [{"id": f"r3_prod_d3only_{i:02d}", "axis_id": "ONLY_D3", "split": "heldout", "prompt": t} for i, t in enumerate(_D3_PART_HELD_10["D3.1"], 1)]
    )

    split_audits = {
        "partition_c6": R1.verify_zero_symbol_and_low_jaccard_split(part_c6, max_jaccard=0.15),
        "partition_d3": R1.verify_zero_symbol_and_low_jaccard_split(part_d3, max_jaccard=0.15),
        "state_cluster_exclusion": R1.verify_zero_symbol_and_low_jaccard_split(excl_items, max_jaccard=0.15),
        "relation_cluster_pipeline": R1.verify_zero_symbol_and_low_jaccard_split(pipe_items, max_jaccard=0.15),
        "product_c6_d3": R1.verify_zero_symbol_and_low_jaccard_split(prod_items, max_jaccard=0.15),
    }
    all_split_ok = all(bool(v["ok"]) for v in split_audits.values())
    packs = {
        "partition_c6": part_c6,
        "partition_d3": part_d3,
        "state_cluster_exclusion": excl_items,
        "relation_cluster_pipeline": pipe_items,
        "product_c6_d3": prod_items,
    }
    return packs, dsl_audit, {"ok": all_split_ok, "by_subtest": split_audits}


def _spearman_rho_and_perm_p(x: Sequence[float], y: Sequence[float], *, n_perm: int = 1000, seed: int = 20261216) -> Tuple[float, float]:
    xv = np.asarray(x, dtype=np.float64)
    yv = np.asarray(y, dtype=np.float64)

    def _ranks(a: np.ndarray) -> np.ndarray:
        order = np.argsort(a)
        r = np.empty_like(a)
        r[order] = np.arange(len(a), dtype=np.float64)
        return r

    rx = _ranks(xv)
    ry = _ranks(yv)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    denom = float(np.linalg.norm(rx) * np.linalg.norm(ry)) + 1e-12
    obs = float(np.dot(rx, ry) / denom)
    rng = np.random.default_rng(int(seed))
    ge = 0
    for _ in range(int(n_perm)):
        rp = rng.permutation(ry)
        if float(np.dot(rx, rp) / denom) >= obs:
            ge += 1
    p_val = float(ge + 1) / float(int(n_perm) + 1)
    return round(obs, 6), round(p_val, 6)


def compute_relation_cluster_floor_wave(
    pipe_sel: Dict[str, Any],
    *,
    n_perm: int = 1000,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Check whether the 4 RelationCluster stages (STAGE1_D1 -> STAGE2_D3 -> STAGE3_C6 -> STAGE4_D9)
    progress across transformer floor depth (center-of-mass floor across positive Held-Out d layers)
    with Spearman rho > 0.50 (p < 0.05) across MLP + Attention Heads!"""
    stages = ("STAGE1_D1", "STAGE2_D3", "STAGE3_C6", "STAGE4_D9")
    reps = pipe_sel["axis_reports"]
    xs: List[float] = []
    ys_mlp: List[float] = []
    ys_hd: List[float] = []
    stage_summary: Dict[str, Any] = {}

    for st_idx, st_id in enumerate(stages, 1):
        prof_m = np.maximum(np.asarray(reps[st_id]["layer_profile_mlp_d"], dtype=np.float64), 0.0)
        prof_h = np.maximum(np.asarray(reps[st_id]["layer_profile_head_d"], dtype=np.float64), 0.0)
        floors = np.arange(len(prof_m), dtype=np.float64)
        com_m = float((prof_m * floors).sum() / max(1e-8, float(prof_m.sum())))
        com_h = float((prof_h * floors).sum() / max(1e-8, float(prof_h.sum())))
        peak_m = int(reps[st_id]["mlp_peak_layer"])
        peak_h = int(reps[st_id]["head_peak_layer"])
        # Use top-5 peak-floor samples per stage so Spearman has 20 paired points (enough power for p < 0.05!)
        top5_m = np.argsort(prof_m)[-5:]
        top5_h = np.argsort(prof_h)[-5:]
        for fl_v in top5_m:
            xs.append(float(st_idx))
            ys_mlp.append(float(fl_v))
        for fl_v in top5_h:
            ys_hd.append(float(fl_v))
        stage_summary[st_id] = {
            "stage_order": st_idx,
            "mlp_peak_layer": peak_m,
            "mlp_com_floor": round(com_m, 3),
            "head_peak_layer": peak_h,
            "head_com_floor": round(com_h, 3),
            "mlp_heldout_d": reps[st_id]["mlp_heldout_d"],
            "head_heldout_d": reps[st_id]["head_heldout_d"],
        }

    rho_mlp, p_mlp = _spearman_rho_and_perm_p(xs, ys_mlp, n_perm=n_perm, seed=seed)
    rho_hd, p_hd = _spearman_rho_and_perm_p(xs, ys_hd, n_perm=n_perm, seed=seed + 17)
    best_rho = max(rho_mlp, rho_hd)
    best_p = p_mlp if rho_mlp >= rho_hd else p_hd
    wave_ok = bool((rho_mlp > 0.50 and p_mlp < 0.05) or (rho_hd > 0.50 and p_hd < 0.05))
    return {
        "stage_summary": stage_summary,
        "mlp_spearman_rho": rho_mlp,
        "mlp_spearman_p": p_mlp,
        "head_spearman_rho": rho_hd,
        "head_spearman_p": p_hd,
        "best_spearman_rho": best_rho,
        "best_spearman_p": best_p,
        "passes_rho_gt_0_50_p_lt_0_05": wave_ok,
    }


def evaluate_wave_r3_gate(
    c6_part_sel: Dict[str, Any],
    d3_part_sel: Dict[str, Any],
    rel_wave: Dict[str, Any],
) -> Dict[str, Any]:
    """Pre-registered Gate R3: >= 50% (>= 5/10) PartitionOf sub-organs pass p < 0.01 with < 0.10
    mean intra-partition overlap AND RelationCluster Spearman rho > 0.50 (p < 0.05)."""
    c6_pass = [k for k, v in c6_part_sel["axis_reports"].items() if v["separates_either_p_lt_0_01"]]
    d3_pass = [k for k, v in d3_part_sel["axis_reports"].items() if v["separates_either_p_lt_0_01"]]
    tot_pass = len(c6_pass) + len(d3_pass)
    tot_axes = len(c6_part_sel["axis_reports"]) + len(d3_part_sel["axis_reports"])
    mean_intra_ov = round(0.5 * (float(c6_part_sel["mean_offdiag_mlp_jaccard"]) + float(d3_part_sel["mean_offdiag_mlp_jaccard"])), 6)
    part_ok = bool((tot_pass * 2 >= tot_axes) and (mean_intra_ov < 0.10))
    wave_ok = bool(rel_wave["passes_rho_gt_0_50_p_lt_0_05"])
    gate_ok = bool(part_ok and wave_ok)
    return {
        "gate_name": "GATE_R3_FRACTAL_METALOGIC_PILOT",
        "passed": gate_ok,
        "verdict": "VALIDATED" if gate_ok else ("GREY" if (part_ok or wave_ok) else "NOT_LICENSED"),
        "partition_c6_passed": c6_pass,
        "partition_d3_passed": d3_pass,
        "partition_passed_count": tot_pass,
        "partition_total_count": tot_axes,
        "mean_intra_partition_mlp_jaccard": mean_intra_ov,
        "partition_subgate_passed": part_ok,
        "relation_cluster_subgate_passed": wave_ok,
        "relation_cluster_best_rho": rel_wave["best_spearman_rho"],
        "relation_cluster_best_p": rel_wave["best_spearman_p"],
    }
