"""helm_cas_sdg_math_ops_probe.py -- Block 3 Wave R1 (Strictly Read-Only, 0 Weight Edits):
4 TKS/CAS Math Operations (+, -, *, /) + Causal Arrow (->) across BOTH:
  - 1,152 Attention Heads (36 layers x 32 Q-heads = 18.434846% of Qwen3-8B), AND
  - 442,368 SwiGLU gate*up neurons (36 layers x 12,288 = 66.365445% of Qwen3-8B).

Also provides the shared real CAS compiler DSL validator (docs/working/noetic_council/cas_compiler/compiler.py),
zero-symbol / zero-buzzword / <0.15 Jaccard contamination guard, and 36x32 + 36x12288 whole-brain collector
used across Waves R1, R2, R3, and R4!
"""
from __future__ import annotations

import importlib.util
import logging
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np

import helm_quiet_slot_surgeon as HQS

logger = logging.getLogger(__name__)

WAVE_R1_SCHEMA = "helm.whole_brain_cas.wave_r1_math_ops/1"
_COMPILER_MOD: Optional[Any] = None

# Strictly forbidden symbols & buzzwords on Held-Out zero-symbol prompts!
FORBIDDEN_HELDOUT_SUBSTRINGS: Tuple[str, ...] = (
    "->", "|T", "|A", "|f", "|E", "PartitionOf", "StateCluster", "RelationCluster", "Product(",
    "Recipe(", "+", "*", "/", "\\",
)
FORBIDDEN_HELDOUT_WORDS: Set[str] = {
    "addition", "subtraction", "multiplication", "division", "operator", "arithmetic",
    "noetic", "fractal", "register", "cas", "tks", "neuron", "tensor", "attention",
    "mlp", "circuit", "swiglu", "partition", "cluster", "exclusion", "reagent",
    "bottleneck", "recipe", "equation", "formula", "algebra", "math", "multiply",
    "divide", "subtract", "plus", "minus", "sum", "quotient", "product",
}
_CAS_ID_PAT = re.compile(r"\b(?:[ABCD](?:10|[1-9])(?:\.[1-9])?|F[1-7](?:\.[0-9]+)*|N[1-9](?:\.[0-9]+)*)\b")

_STOPWORDS: Set[str] = {
    "the", "and", "for", "with", "that", "this", "from", "into", "over", "under",
    "when", "then", "they", "their", "them", "have", "been", "were", "what", "which",
    "while", "where", "there", "here", "after", "before", "about", "through", "across",
    "each", "both", "more", "most", "some", "many", "only", "also", "very", "just",
    "into", "onto", "upon", "until", "without", "within", "between", "around", "during",
    "same", "still", "even", "much", "such", "than", "make", "makes", "made", "takes",
}


def _load_cas_compiler() -> Any:
    """Load the canonical CAS v7.6 compiler (docs/working/noetic_council/cas_compiler/compiler.py)."""
    global _COMPILER_MOD
    if _COMPILER_MOD is not None:
        return _COMPILER_MOD
    here = Path(__file__).resolve().parent
    cand_paths = [
        here / "docs" / "working" / "noetic_council" / "cas_compiler" / "compiler.py",
        Path.cwd() / "docs" / "working" / "noetic_council" / "cas_compiler" / "compiler.py",
    ]
    comp_path = next((p for p in cand_paths if p.is_file()), None)
    if comp_path is None:
        raise FileNotFoundError(f"Canonical CAS compiler.py not found in {cand_paths}")
    comp_dir = str(comp_path.parent)
    if comp_dir not in sys.path:
        sys.path.insert(0, comp_dir)
    spec = importlib.util.spec_from_file_location("helm_canonical_cas_compiler", str(comp_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not create module spec for {comp_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["helm_canonical_cas_compiler"] = mod
    spec.loader.exec_module(mod)
    _COMPILER_MOD = mod
    return mod


def validate_cas_dsl_expression(expr: str) -> Dict[str, Any]:
    """Compile a CAS DSL expression via the canonical compiler; zero toy regex."""
    cc = _load_cas_compiler()
    try:
        art = cc.compile_expression(str(expr))
        ok = bool(getattr(art, "ok", True))
        errs = list(getattr(art, "errors", None) or [])
        engine = str(getattr(art, "engine", "python"))
        return {"expression": str(expr), "ok": (ok and len(errs) == 0), "engine": engine, "errors": [str(e) for e in errs]}
    except Exception as exc:
        logger.debug("CAS DSL compile error on %r: %s", expr, exc)
        return {"expression": str(expr), "ok": False, "engine": "error", "errors": [str(exc)]}


def validate_cas_dsl_batch(expressions: Sequence[str]) -> Dict[str, Any]:
    """Validate a sequence of CAS DSL expressions and enforce invalid_dsl_count == 0."""
    rows = [validate_cas_dsl_expression(e) for e in expressions]
    invalid = [r for r in rows if not r["ok"]]
    engines = sorted({r["engine"] for r in rows})
    return {
        "ok": (len(invalid) == 0),
        "total_expressions": len(rows),
        "valid_dsl_count": len(rows) - len(invalid),
        "invalid_dsl_count": len(invalid),
        "engines_used": engines,
        "invalid_examples": invalid[:5],
    }


def _content_words(text: str) -> Set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in _STOPWORDS}


def verify_zero_symbol_and_low_jaccard_split(
    items: Sequence[Dict[str, Any]],
    *,
    max_jaccard: float = 0.15,
) -> Dict[str, Any]:
    """Enforce zero CAS symbols, zero arithmetic/technical buzzwords on Held-Out prompts,
    AND max_disc_vs_heldout_wording_jaccard < max_jaccard across every Discovery/Held-Out pair!"""
    symbol_hits: List[Dict[str, Any]] = []
    buzzword_hits: List[Dict[str, Any]] = []
    disc_by_axis: Dict[str, List[Tuple[str, Set[str]]]] = {}
    held_by_axis: Dict[str, List[Tuple[str, Set[str]]]] = {}

    for it in items:
        split = str(it.get("split", ""))
        ax = str(it.get("axis_id", ""))
        txt = str(it.get("prompt", ""))
        pid = str(it.get("id", ""))
        cw = _content_words(txt)
        if split == "discovery":
            disc_by_axis.setdefault(ax, []).append((pid, cw))
        elif split == "heldout":
            held_by_axis.setdefault(ax, []).append((pid, cw))
            for sub in FORBIDDEN_HELDOUT_SUBSTRINGS:
                if sub in txt:
                    symbol_hits.append({"id": pid, "symbol": sub})
            if _CAS_ID_PAT.search(txt):
                symbol_hits.append({"id": pid, "symbol": _CAS_ID_PAT.search(txt).group(0)})
            raw_words = set(re.findall(r"[a-z]+", txt.lower()))
            bad_w = sorted(raw_words & FORBIDDEN_HELDOUT_WORDS)
            if bad_w:
                buzzword_hits.append({"id": pid, "words": bad_w})

    max_j = 0.0
    j_viols: List[Dict[str, Any]] = []
    for ax, d_rows in disc_by_axis.items():
        for h_id, h_set in held_by_axis.get(ax, []):
            for d_id, d_set in d_rows:
                if not h_set or not d_set:
                    continue
                j = float(len(h_set & d_set)) / float(len(h_set | d_set))
                if j > max_j:
                    max_j = j
                if j >= float(max_jaccard):
                    j_viols.append({"axis_id": ax, "disc_id": d_id, "held_id": h_id, "jaccard": round(j, 4)})

    return {
        "ok": (len(symbol_hits) == 0 and len(buzzword_hits) == 0 and len(j_viols) == 0),
        "heldout_symbol_violations": symbol_hits[:10],
        "heldout_buzzword_violations": buzzword_hits[:10],
        "max_disc_vs_heldout_wording_jaccard": round(max_j, 4),
        "jaccard_threshold": float(max_jaccard),
        "jaccard_violations": j_viols[:10],
    }


def collect_whole_brain_mlp_and_32heads(
    model: Any,
    tokenizer: Any,
    texts: Sequence[str],
    *,
    max_len: int = 128,
    batch_size: int = 32,
) -> Tuple[np.ndarray, np.ndarray]:
    """Single-pass strictly read-only GPU activation collector returning:
      - mlp_acts:  (N, n_layers, inter_dim)  = 36 x 12,288 = 442,368 SwiGLU gate*up neurons (66.365445%)
      - head_acts: (N, n_layers, n_q_heads)  = 36 x 32     =   1,152 Attention Q-heads      (18.434846%)
    """
    import torch

    base = HQS.unwrap_base_transformer(model)
    dev = next(base.parameters()).device
    layers = base.model.layers
    n_layers = len(layers)
    inter_dim = int(layers[0].mlp.down_proj.weight.shape[1])
    n_heads = int(getattr(base.config, "num_attention_heads", 32) or 32)
    o_in = int(layers[0].self_attn.o_proj.weight.shape[1])
    head_dim = o_in // max(1, n_heads)

    n_txt = len(texts)
    mlp_out = np.zeros((n_txt, n_layers, inter_dim), dtype=np.float32)
    head_out = np.zeros((n_txt, n_layers, n_heads), dtype=np.float32)
    ctx_box: Dict[str, Any] = {"start": 0, "mask": None}
    hooks = []

    def _mk_mlp(li: int):
        def _fn(_m, inp, _out):
            x = inp[0].detach().float().abs()
            m = ctx_box["mask"].to(x.device).unsqueeze(-1)
            mean_b = (x * m).sum(dim=1) / m.sum(dim=1).clamp_min(1.0)
            st = int(ctx_box["start"])
            mlp_out[st : st + int(mean_b.shape[0]), li, :] = mean_b.cpu().numpy()
        return _fn

    def _mk_heads(li: int):
        def _fn(_m, inp, _out):
            x = inp[0].detach().float()
            b_sz, t_len, _ = x.shape
            xh = x.reshape(b_sz, t_len, n_heads, head_dim).abs().mean(dim=-1)
            m = ctx_box["mask"].to(x.device).unsqueeze(-1)
            mean_h = (xh * m).sum(dim=1) / m.sum(dim=1).clamp_min(1.0)
            st = int(ctx_box["start"])
            head_out[st : st + b_sz, li, :] = mean_h.cpu().numpy()
        return _fn

    for li, layer in enumerate(layers):
        hooks.append(layer.mlp.down_proj.register_forward_hook(_mk_mlp(li)))
        hooks.append(layer.self_attn.o_proj.register_forward_hook(_mk_heads(li)))

    base.eval()
    orig_side = getattr(tokenizer, "padding_side", "right")
    try:
        tokenizer.padding_side = "right"
        if getattr(tokenizer, "pad_token_id", None) is None and getattr(tokenizer, "eos_token_id", None) is not None:
            tokenizer.pad_token = tokenizer.eos_token
        text_list = [str(t) for t in texts]
        with torch.no_grad():
            for st in range(0, n_txt, max(1, int(batch_size))):
                chunk = text_list[st : st + max(1, int(batch_size))]
                enc = tokenizer(chunk, return_tensors="pt", padding=True, truncation=True, max_length=int(max_len)).to(dev)
                ctx_box["start"] = st
                ctx_box["mask"] = enc["attention_mask"].to(dtype=torch.float32)
                _ = base.model(input_ids=enc["input_ids"], attention_mask=enc["attention_mask"], use_cache=False)
    finally:
        tokenizer.padding_side = orig_side
        for hk in hooks:
            hk.remove()

    return mlp_out, head_out


def compute_whole_brain_axis_selectivity(
    disc_mlp: np.ndarray,
    held_mlp: np.ndarray,
    disc_heads: np.ndarray,
    held_heads: np.ndarray,
    disc_labels: Sequence[str],
    held_labels: Sequence[str],
    axis_ids: Sequence[str],
    *,
    mlp_top_k: int = 32,
    head_top_k: int = 4,
    overlap_k: int = 256,
    n_perm: int = 250,
    seed: int = 20261216,
) -> Dict[str, Any]:
    """Discover top neurons/heads on Discovery split ONLY, then measure strictly Held-Out Cohen's d
    + n_perm label-permutation p-value + pairwise top-overlap Jaccard matrix across BOTH MLP and 1,152 Attention Heads."""
    n_layers = int(disc_mlp.shape[1])
    n_mlp = int(disc_mlp.shape[2])
    n_heads = int(disc_heads.shape[2])
    k_mlp = min(int(mlp_top_k), n_mlp)
    k_hd = min(int(head_top_k), n_heads)
    k_ov = min(int(overlap_k), n_mlp)

    d_lbl = np.asarray(list(disc_labels))
    h_lbl = np.asarray(list(held_labels))
    rng = np.random.default_rng(int(seed))

    # Pre-flatten across all layers for global top-k + per-layer peak reporting
    d_mlp_flat = disc_mlp.reshape(disc_mlp.shape[0], -1)
    h_mlp_flat = held_mlp.reshape(held_mlp.shape[0], -1)
    d_hd_flat = disc_heads.reshape(disc_heads.shape[0], -1)
    h_hd_flat = held_heads.reshape(held_heads.shape[0], -1)

    axis_reports: Dict[str, Dict[str, Any]] = {}
    top_mlp_sets: Dict[str, Set[int]] = {}
    top_head_sets: Dict[str, Set[int]] = {}
    mlp_signatures: Dict[str, np.ndarray] = {}
    head_signatures: Dict[str, np.ndarray] = {}

    def _cohen_d_vec(X: np.ndarray, pos_mask: np.ndarray) -> np.ndarray:
        xp = X[pos_mask]
        xn = X[~pos_mask]
        return (xp.mean(axis=0) - xn.mean(axis=0)) / np.sqrt(0.5 * (xp.var(axis=0) + xn.var(axis=0)) + 1e-8)

    for idx_ax, ax in enumerate(axis_ids):
        dp = (d_lbl == ax)
        hp = (h_lbl == ax)
        if int(dp.sum()) < 2 or int(hp.sum()) < 2:
            raise ValueError(f"Axis {ax} has insufficient discovery/heldout samples")

        # 1. SwiGLU MLP (442,368 neurons)
        d_sc_mlp = _cohen_d_vec(d_mlp_flat, dp)
        top_k_mlp_idx = np.argsort(d_sc_mlp)[-k_mlp:]
        top_ov_mlp_idx = np.argsort(d_sc_mlp)[-k_ov:]
        top_mlp_sets[ax] = set(int(i) for i in top_ov_mlp_idx.tolist())
        mlp_signatures[ax] = d_sc_mlp.astype(np.float32)

        h_sub_mlp = h_mlp_flat[:, top_k_mlp_idx]
        obs_d_mlp = float(_cohen_d_vec(h_sub_mlp, hp).mean())
        ge_mlp = 0
        for _ in range(int(n_perm)):
            perm = rng.permutation(hp)
            if float(_cohen_d_vec(h_sub_mlp, perm).mean()) >= obs_d_mlp:
                ge_mlp += 1
        p_mlp = float(ge_mlp + 1) / float(int(n_perm) + 1)

        # Per-layer peak MLP floor
        layer_d_mlp = []
        for li in range(n_layers):
            dl = _cohen_d_vec(disc_mlp[:, li, :], dp)
            ti = np.argsort(dl)[-k_mlp:]
            layer_d_mlp.append(float(_cohen_d_vec(held_mlp[:, li, :][:, ti], hp).mean()))
        peak_mlp_layer = int(np.argmax(layer_d_mlp))

        # 2. Attention Heads (1,152 Q-heads)
        d_sc_hd = _cohen_d_vec(d_hd_flat, dp)
        top_k_hd_idx = np.argsort(d_sc_hd)[-max(k_hd * 4, 16):]
        top_head_sets[ax] = set(int(i) for i in np.argsort(d_sc_hd)[-32:].tolist())
        head_signatures[ax] = d_sc_hd.astype(np.float32)

        h_sub_hd = h_hd_flat[:, top_k_hd_idx]
        obs_d_hd = float(_cohen_d_vec(h_sub_hd, hp).mean())
        ge_hd = 0
        for _ in range(int(n_perm)):
            perm = rng.permutation(hp)
            if float(_cohen_d_vec(h_sub_hd, perm).mean()) >= obs_d_hd:
                ge_hd += 1
        p_hd = float(ge_hd + 1) / float(int(n_perm) + 1)

        layer_d_hd = []
        for li in range(n_layers):
            dl = _cohen_d_vec(disc_heads[:, li, :], dp)
            ti = np.argsort(dl)[-k_hd:]
            layer_d_hd.append(float(_cohen_d_vec(held_heads[:, li, :][:, ti], hp).mean()))
        peak_hd_layer = int(np.argmax(layer_d_hd))

        # Top 8 global attention heads (layer, head_idx)
        top8_flat = np.argsort(d_sc_hd)[-8:][::-1].tolist()
        top8_coords = [{"layer": int(f // n_heads), "head": int(f % n_heads), "disc_d": round(float(d_sc_hd[f]), 4)} for f in top8_flat]

        separates_mlp = bool(p_mlp < 0.01 and obs_d_mlp > 0.0)
        separates_hd = bool(p_hd < 0.01 and obs_d_hd > 0.0)
        axis_reports[ax] = {
            "mlp_heldout_d": round(obs_d_mlp, 4),
            "mlp_perm_p": round(p_mlp, 6),
            "mlp_peak_layer": peak_mlp_layer,
            "mlp_peak_layer_d": round(float(layer_d_mlp[peak_mlp_layer]), 4),
            "mlp_separates_p_lt_0_01": separates_mlp,
            "head_heldout_d": round(obs_d_hd, 4),
            "head_perm_p": round(p_hd, 6),
            "head_peak_layer": peak_hd_layer,
            "head_peak_layer_d": round(float(layer_d_hd[peak_hd_layer]), 4),
            "head_separates_p_lt_0_01": separates_hd,
            "separates_either_p_lt_0_01": bool(separates_mlp or separates_hd),
            "top8_attention_heads": top8_coords,
            "layer_profile_mlp_d": [round(float(v), 4) for v in layer_d_mlp],
            "layer_profile_head_d": [round(float(v), 4) for v in layer_d_hd],
        }

    # Pairwise cross-axis Jaccard overlap on top-k MLP neurons and top-32 Attention Heads
    mlp_jacc: Dict[str, Dict[str, float]] = {}
    hd_jacc: Dict[str, Dict[str, float]] = {}
    off_mlp_vals: List[float] = []
    off_hd_vals: List[float] = []
    for a1 in axis_ids:
        mlp_jacc[a1] = {}
        hd_jacc[a1] = {}
        for a2 in axis_ids:
            jm = float(len(top_mlp_sets[a1] & top_mlp_sets[a2])) / float(max(1, len(top_mlp_sets[a1] | top_mlp_sets[a2])))
            jh = float(len(top_head_sets[a1] & top_head_sets[a2])) / float(max(1, len(top_head_sets[a1] | top_head_sets[a2])))
            mlp_jacc[a1][a2] = round(jm, 6)
            hd_jacc[a1][a2] = round(jh, 6)
            if a1 < a2:
                off_mlp_vals.append(jm)
                off_hd_vals.append(jh)

    return {
        "axis_reports": axis_reports,
        "mlp_top_jaccard_matrix": mlp_jacc,
        "head_top32_jaccard_matrix": hd_jacc,
        "mean_offdiag_mlp_jaccard": round(float(np.mean(off_mlp_vals)) if off_mlp_vals else 0.0, 6),
        "max_offdiag_mlp_jaccard": round(float(np.max(off_mlp_vals)) if off_mlp_vals else 0.0, 6),
        "mean_offdiag_head_jaccard": round(float(np.mean(off_hd_vals)) if off_hd_vals else 0.0, 6),
        "max_offdiag_head_jaccard": round(float(np.max(off_hd_vals)) if off_hd_vals else 0.0, 6),
        "_mlp_signatures": mlp_signatures,
        "_head_signatures": head_signatures,
        "_top_mlp_sets": top_mlp_sets,
        "_top_head_sets": top_head_sets,
    }


# ==============================================================================
# Wave R1: 4 TKS/CAS Math Operations (+, -, *, /) + Causal Arrow (->)
# 200 Prompts: 5 ops x 20 distinct everyday worlds x 2 strictly disjoint splits
# (100 Discovery + 100 Zero-Symbol / Zero-Buzzword Held-Out, Jaccard < 0.15!)
# ==============================================================================

WAVE_R1_OPS_META: List[Dict[str, str]] = [
    {"id": "OP_ADD", "symbol": "+", "name": "Harmonious Combination / Accumulation", "cas_dsl": "C6 + D3"},
    {"id": "OP_SUB", "symbol": "-", "name": "Stripping Away / Pruning Removal", "cas_dsl": "C6 - D3"},
    {"id": "OP_MUL", "symbol": "*", "name": "Compounding Amplification / Mutual Scaling", "cas_dsl": "C6 * D3"},
    {"id": "OP_DIV", "symbol": "/", "name": "Selective Splitting / Quota Partitioning", "cas_dsl": "C6 / D3"},
    {"id": "OP_FLOW", "symbol": "->", "name": "Directed Causal Chain / Downstream Trigger", "cas_dsl": "D1 -> D3 -> C6 -> D9"},
]

_R1_DISCOVERY_20: Dict[str, List[str]] = {
    "OP_ADD": [
        "Folding toasted walnuts together with warm honey enriches the rustic loaf.",
        "Stacking extra wool blankets atop the quilt keeps the winter cabin cozy.",
        "Joining acoustic strings alongside soft brass fills the chamber hall warmly.",
        "Blending fresh basil leaves into simmering tomatoes deepens the evening sauce.",
        "Gathering neighborhood donations beside municipal grants funds the library wing.",
        "Combining sturdy cedar beams alongside steel brackets reinforces the barn roof.",
        "Adding gentle river silt onto terraced soil nourishes the valley crops.",
        "Pairing crisp autumn sunlight alongside cool breeze invites an afternoon stroll.",
        "Merging archival photographs alongside oral recordings preserves village history.",
        "Collecting rainwater runoff alongside well supply sustains the dry orchard.",
        "Weaving linen threads alongside raw silk softens the handloom tapestry.",
        "Bringing veteran nurses alongside new residents steadies the evening ward.",
        "Layering matte varnish atop oil glaze protects the wooden violin.",
        "Pooling local fishermen alongside marine biologists improves coastal stewardship.",
        "Infusing crushed cardamom alongside roasted barley perfumes the morning kettle.",
        "Uniting freight ferries alongside coastal rail widens harbor commerce.",
        "Packing spare batteries alongside wool socks completes the trail rucksack.",
        "Mixing limestone gravel alongside clean sand stabilizes the courtyard pavers.",
        "Adding volunteer tutors alongside classroom aides lifts student reading confidence.",
        "Joining alpine springs alongside glacial melt swells the clear creek.",
    ],
    "OP_SUB": [
        "Trimming dead branches off the apple tree opens sunlight for fresh blossoms.",
        "Scraping blistered paint away from cedar siding reveals clean grain beneath.",
        "Weeding tangled bindweed out of the herb bed frees tender parsley shoots.",
        "Skimming cloudy foam off simmering broth leaves a crystal golden soup.",
        "Deleting stale draft paragraphs tightens the magazine essay into sharp prose.",
        "Draining stagnant puddle water away from foundation bricks stops damp rot.",
        "Shaving ragged burrs off machined aluminum lets the piston glide freely.",
        "Clearing fallen pine needles off roof gutters prevents autumn overflow.",
        "Peeling oxidized scale away from copper contacts restores bright conductivity.",
        "Canceling redundant weekly meetings returns quiet afternoon hours to engineers.",
        "Sifting coarse pebbles out of garden loam creates silky seedbeds.",
        "Removing noisy fluorescent ballasts quiets the drafting studio immediately.",
        "Stripping excess packaging off shipped parts cuts warehouse clutter sharply.",
        "Lifting scorched crust away from baked custard saves the delicate center.",
        "Pruning crowded seedlings out of narrow rows helps surviving carrots fatten.",
        "Flushing mineral sediment out of old radiators warms the bedroom evenly.",
        "Dropping ornate borders off highway signs makes exit names legible at dusk.",
        "Cutting frayed twine off parcel boxes tidies the mailroom counter.",
        "Clearing driftwood logs away from culvert grates restores smooth creek drainage.",
        "Eliminating idle browser extensions speeds up laptop startup noticeably.",
    ],
    "OP_MUL": [
        "Each choir voice echoing off stone vaults swells the hymn tenfold across the nave.",
        "Dry canyon gusts whipping tiny embers turn one spark into roaring ridge flames.",
        "Mirror lenses stacked inside the telescope magnify faint starlight into crisp rings.",
        "Compound interest rolling over decades turns modest thrift into generational security.",
        "Every newly paved feeder road boosts regional trade across neighboring market towns.",
        "Resonant footfalls marching in lockstep amplify subtle deck sway into violent oscillation.",
        "One charismatic mentor training ten apprentices ripples craft excellence across whole guilds.",
        "Leveraged pulleys rigged along the mast hoist heavy timber beams with effortless pull.",
        "Viral word of mouth among enthusiastic readers lifts a quiet novella onto bestseller lists.",
        "Avalanche snow rolling down steep chutes gathers relentless mass every hundred yards.",
        "Acoustic resonance inside a spruce soundboard turns faint string pluck into concert projection.",
        "Fertile bees pollinating orchard rows boost autumn fruit harvests exponentially.",
        "Stacked solar mirrors focusing noon glare boil molten salt towers in seconds.",
        "Shared open libraries let small developer teams build platforms once requiring huge corporations.",
        "Tightly wound mainsprings driving geared wheels translate tiny thumb turns into brisk speed.",
        "Cascading microphone feedback loops turn a quiet whisper into ear-splitting howl.",
        "Good sleep paired alongside focused practice accelerates musical mastery dramatically.",
        "Warm tropical currents feeding storm eyes intensify coastal squalls overnight.",
        "Network effects linking rural clinics expand diagnostic reach across entire provinces.",
        "Precision lenses magnifying faint ink traces reveal hidden medieval sketches clearly.",
    ],
    "OP_DIV": [
        "Slicing the round sourdough evenly into eight wedges gives every hiker fair lunch.",
        "Portioning scarce expedition water across six canteens rations survival through the canyon.",
        "Allocating municipal park funds among four districts ensures every playground gets swings.",
        "Splitting heavy oak logs into narrow kindling sticks dries firewood for winter stoves.",
        "Sorting harvested cherries by size separates export crates from local jam baskets.",
        "Assigning overnight watch shifts across three sailors keeps the helm alert until dawn.",
        "Metering irrigation canals into terraced rice paddies balances flow across hillside farms.",
        "Carving a vast warehouse loft into twelve bright ateliers houses independent potters.",
        "Divvying bakery pastry trays among morning coffee carts supplies every commuter plaza.",
        "Separating wool fleece by fineness distinguishes soft scarves from rugged saddle blankets.",
        "Breaking the marathon syllabus into weekly reading modules keeps busy students steady.",
        "Distributing emergency generator wattage between clinic refrigeration and hallway lamps prevents blackout.",
        "Cutting bolt fabric into measured panels prepares uniform sails for junior dinghies.",
        "Channeling river runoff through twin spillway gates eases flood pressure downstream.",
        "Sharing limited telescope hours across visiting astronomers grants every observatory team clear nights.",
        "Parceling community orchard rows among twenty families spreads pruning chores fairly.",
        "Routing incoming customer parcels across five regional sorting belts clears holiday backlogs.",
        "Portioning freshly churned butter into stamped quarter-pound blocks standardizes dairy stalls.",
        "Splitting orchestra rehearsals into brass, woodwind, and string sectionals sharpens ensemble tuning.",
        "Allocating narrow dock berths among trawlers and ferries organizes crowded harbor mornings.",
    ],
    "OP_FLOW": [
        "Melting high-altitude snowpacks swell mountain creeks, turning mill wheels and lighting valley homes.",
        "Sudden barometric drops summon dark squalls, forcing fishing sloops back behind granite breakwaters.",
        "Loose brake cables slacken downhill grip, sending runaway timber carts crashing into hay bales.",
        "Warm spring thaws soften frozen pasture mud, delaying tractor plowing until late April.",
        "Cracked boiler valves bleed steam pressure, slowing brass turbines until factory looms halt.",
        "Prolonged coastal drought parches hillside brush, prompting rangers to close backcountry campfires.",
        "Rising flour costs squeeze bakery budgets, nudging neighborhood cafes toward higher morning prices.",
        "Sudden frost nipping early peach blossoms thins summer orchards across the entire county.",
        "Clogged chimney flues trap acrid woodsmoke, driving shivering campers straight outside onto the porch.",
        "Power substation faults darken commuter signals, stalling evening streetcars along the boulevard.",
        "Fresh harbor dredging deepens channel drafts, inviting larger cargo vessels toward upriver piers.",
        "Heavy monsoon downpours saturate steep clay slopes, triggering sudden boulders onto narrow switchbacks.",
        "Rusted hinge pins bind heavy barn doors, forcing farmhands to fetch crowbars and grease.",
        "Unexpected orchestra illness sidelines the solo violinist, elevating the young concertmaster onstage.",
        "Sharp reef currents scour sandy shoals, reshaping tidal channels after every autumn hurricane.",
        "Overheated kiln coils warp wet stoneware bowls, ruining an entire week of wheel throwing.",
        "Tightened credit terms cool speculative bidding, bringing modest starter cottages back within reach.",
        "Severed undersea cables reroute regional phone calls, causing brief static along island exchanges.",
        "Broken levee sluices flood lowland meadows, grounding delivery vans along submerged causeways.",
        "Early autumn gales strip birch foliage overnight, carpeting woodland trails in slippery yellow leaves.",
    ],
}

# Strictly ZERO CAS symbols, ZERO arithmetic/technical buzzwords, AND <0.15 Jaccard vs Discovery!
_R1_HELDOUT_20: Dict[str, List[str]] = {
    "OP_ADD": [
        "Two rival jazz combos sit in on the same stage and create a richer groove.",
        "A painter blends ochre pigment with burnt umber to achieve warm desert twilight.",
        "Three solo cyclists draft behind one another to form a brisk peloton along the coast.",
        "Neighboring bookshops co-host a twilight poetry reading to draw double the audience.",
        "A chef folds smoked paprika and crushed garlic into simmering chickpea stew.",
        "Volunteers bring folding chairs and thermoses of cocoa to swell the vigil crowd.",
        "Two amateur radio clubs link hilltop repeaters so distant towns stay connected.",
        "A tailor sews fleece lining inside a waxed canvas jacket for icy sleet.",
        "Botanists graft hardy plum scions onto wild rootstock to enrich orchard resilience.",
        "Musicians layer cello drones beneath gentle harp arpeggios for a lush cinema cue.",
        "Campers pile dry birch twigs beside seasoned oak rounds to build a lasting hearth.",
        "Two coastal museums pool rare maritime charts to mount an unforgettable exhibition.",
        "A baker folds candied ginger bits into dark rye batter before proofing.",
        "Parents contribute homegrown squash and fresh eggs to stock the autumn potluck.",
        "Architects pair sunlit skylights with lime plaster walls to brighten narrow rowhouses.",
        "Two rescue crews hitch separate winches to the same boulder until it budges.",
        "A jeweler sets pale turquoise cabochons beside hammered silver beads along a cuff.",
        "Gardeners tuck fragrant lavender borders beside heirloom tomato trellises to welcome pollinators.",
        "Historians cross-reference shipping ledgers with personal diaries to flesh out lost voyages.",
        "Kids stack smooth river stones beside mossy driftwood to fortify their creek dam.",
    ],
    "OP_SUB": [
        "A sculptor chisels excess marble chunks off the block until a graceful shoulder emerges.",
        "An editor trims flowery adjectives from a travelogue so every vivid verb shines.",
        "Divers cut tangled nylon nets off a young sea lion near the kelp forest.",
        "A jeweler buffs dark tarnish away from antique silver candlesticks with soft flannel.",
        "Mechanics bleed trapped air bubbles out of hydraulic lines so pedals feel crisp.",
        "A minimalist clears dusty knickknacks off oak shelves until the parlor breathes calmly.",
        "Farmers hull papery husks off roasted hazelnuts before grinding creamy praline paste.",
        "Watchmakers wipe dried grease off jewel pivots so the tiny balance swings freely.",
        "Trail crews saw fallen hemlock trunks off narrow switchbacks so hikers pass safely.",
        "A cobbler strips worn rubber soles off leather boots before stitching fresh tread.",
        "Archivists lift brittle cellophane tape off vintage posters without tearing ink.",
        "Cooks core bitter seeds out of tart quince halves before poaching in cider.",
        "Fishermen scrape crusty barnacles off wooden hulls to restore smooth sailing speed.",
        "A potter trims heavy clay collars off leather-hard mugs to lighten the rim.",
        "Foresters clear dense underbrush beneath old pines to calm summer wildfire risk.",
        "An acoustic engineer strips echoing drapery out of a rehearsal booth for crisp timbre.",
        "Winemakers rack clear vintage away from settled lees before oak barrel aging.",
        "Plumbers snake tangled roots out of terracotta drains to stop basement backup.",
        "A violinist wipes sticky rosin dust off maple varnish after an encore.",
        "Sailors reef billowing canvas high on the boom as fierce gusts sweep the bay.",
    ],
    "OP_MUL": [
        "A gentle breeze across dry prairie grass fans a tiny campsite spark into a towering blaze.",
        "One brilliant street busker draws fifty passersby, whose applause pulls hundreds more into the plaza.",
        "Two curved mirrors facing each other bounce candlelight into an endless glowing corridor.",
        "A tiny pebble tumbling off a snow cornice triggers a thundering white wall down the peak.",
        "Fresh yeast doubling hour after hour puffs a fist of dough over the mixing bowl rim.",
        "One contagious belly laugh inside a quiet elevator sets every stranger chuckling aloud.",
        "A slender crowbar braced on a granite fulcrum rolls a three-ton monolith effortlessly.",
        "Steady daily sketching compounds over five years into effortless anatomical fluency.",
        "One glowing review from a trusted critic sends an obscure noodle shop into hour-long queues.",
        "Ripples from twin oars cross in mid-pond and crest twice as high where peaks meet.",
        "A whispered rumor races through a small boarding school and grows wilder at every doorway.",
        "A curved amphitheater shell projects a solo flute across five thousand hillside listeners.",
        "Clear glacial streams joining warm valley sunshine turn dormant meadows into riotous blooms.",
        "One generous scholarship launches a physician who later trains dozens of rural healers.",
        "Spinning figure skaters pull outstretched arms inward and whirl in a dazzling blur.",
        "Strong tailwinds pushing sleek gliders stretch a brief hop into a continent-crossing flight.",
        "A convex glass lens gathers scattered noon rays until dry tinder bursts into flame.",
        "Early kindness shown to a frightened stray builds fierce lifelong loyalty.",
        "Stacked brass gears let a child's gentle crank lift a heavy iron drawbridge.",
        "A catchy chorus hummed on morning trains sweeps an entire city before sunset.",
    ],
    "OP_DIV": [
        "A mother breaks a warm loaf into five equal chunks so every hungry child eats.",
        "Innkeepers assign twelve travelers across four quiet upstairs bedrooms for the night.",
        "A stone weir directs one rushing brook into three gentler millraces for separate workshops.",
        "Curators sort a donated stamp trunk into neat albums by century and homeland.",
        "A ferry captain spaces vehicles evenly along port and starboard lanes to keep the keel level.",
        "Rangers allot scarce alpine campsite permits among lottery winners across July weekends.",
        "A seamstress cuts one bolt of indigo wool into matched capes for six choristers.",
        "Teachers group thirty eager pupils into small circles of five around separate microscopes.",
        "A vintner decants one oak cask into hundreds of numbered green glass bottles.",
        "Stewards ration dwindling lantern oil evenly across seven winter watchtowers.",
        "A butcher carves a prime roast into uniform steaks for the evening banquet.",
        "Librarians shelve mixed charity cartons across biography, poetry, travel, and folklore aisles.",
        "A relay coach hands four sprinters distinct quarter-lap legs around the cinder oval.",
        "Surveyors stake an inherited hillside farm into three fair orchards for grown siblings.",
        "A barista pours one frothy carafe evenly into four warmed porcelain demitasse cups.",
        "Stagehands separate tangled lighting cords into labeled crates for touring trucks.",
        "A judge apportions a modest prize purse across gold, silver, and bronze finalists.",
        "Weavers wind raw dyed yarn from huge skeins onto dozens of slim wooden bobbins.",
        "Harbormasters berth incoming schooners across north, east, and west stone quays.",
        "A pastry apprentice scoops warm lemon curd evenly into eighteen crisp tartlet shells.",
    ],
    "OP_FLOW": [
        "A woodpecker taps hollow cedar bark, startling a squirrel that drops pinecones onto a sleeping fox.",
        "An overdue freight train blocks the rural crossing, delaying milk tankers and leaving town cafes dry.",
        "Heavy sleet coats high mountain spruce boughs, snapping limbs that knock out hillside porch lamps.",
        "A sudden trumpet blast echoes off brick alleys, sending startled pigeons wheeling skyward.",
        "Leaking roof shingles dampen attic rafters, staining parlor plaster after three rainy nights.",
        "A stray tennis ball bounces into the flowerbed, prompting the terrier to dig up prize tulips.",
        "Chilly autumn twilight cools lakeside air, blanketing quiet docks in silver mist by dawn.",
        "A slipped bicycle chain halts the morning courier, leaving crisp blueprints stranded across town.",
        "Volcanic ash drifts across island pastures, grounding regional mail planes until winds shift.",
        "A clogged espresso nozzle builds fierce boiler steam, rattling porcelain saucers along the bar.",
        "Dry desert gusts scour sandstone arches, dusting nearby hikers in fine terracotta grit.",
        "An unlocked garden latch swings wide in midnight gusts, inviting hungry deer toward crisp lettuce.",
        "A snapped cello string halts the quartet mid-phrase, drawing sympathetic chuckles from front rows.",
        "Rapid spring snowmelt swells canyon rapids, prompting kayak guides to postpone novice trips.",
        "A jammed theater curtain freezes halfway up, forcing improvisers to perform right on the apron.",
        "Thick sea fog shrouds jagged headlands, waking low foghorns all along the rocky coast.",
        "A spilled bucket of soapy water slicks tiled corridors, slowing brisk hospital orderlies.",
        "Unseasonable warm breezes wake dormant hives early, sending scouts hunting scarce blossoms.",
        "A burnt-out lighthouse bulb dims the northern headland, alerting Coast Guard technicians immediately.",
        "Sudden applause from the back balcony emboldens the shy poet to read one final stanza.",
    ],
}


def build_wave_r1_math_ops_pack() -> Tuple[List[Dict[str, Any]], Dict[str, Any], Dict[str, Any]]:
    """Build 200-prompt Wave R1 pack (5 ops x 20 discovery + 20 zero-symbol heldout),
    validating all CAS DSL expressions via canonical compiler AND zero-symbol/Jaccard<0.15 guard."""
    dsl_audit = validate_cas_dsl_batch([m["cas_dsl"] for m in WAVE_R1_OPS_META])
    items: List[Dict[str, Any]] = []
    for meta in WAVE_R1_OPS_META:
        oid = meta["id"]
        for i, txt in enumerate(_R1_DISCOVERY_20[oid], 1):
            items.append({
                "id": f"r1_disc_{oid.lower()}_{i:02d}",
                "axis_id": oid,
                "symbol": meta["symbol"],
                "cas_dsl": meta["cas_dsl"],
                "split": "discovery",
                "prompt": txt,
            })
        for i, txt in enumerate(_R1_HELDOUT_20[oid], 1):
            items.append({
                "id": f"r1_held_{oid.lower()}_{i:02d}",
                "axis_id": oid,
                "symbol": meta["symbol"],
                "cas_dsl": meta["cas_dsl"],
                "split": "heldout",
                "prompt": txt,
            })
    split_audit = verify_zero_symbol_and_low_jaccard_split(items, max_jaccard=0.15)
    return items, dsl_audit, split_audit


def evaluate_wave_r1_gate(sel_result: Dict[str, Any]) -> Dict[str, Any]:
    """Pre-registered Gate R1: >= 3/5 ops separate at p < 0.01 with cross-operator overlap < 0.25."""
    reps = sel_result["axis_reports"]
    op_ids = [m["id"] for m in WAVE_R1_OPS_META]
    passed_mlp = [o for o in op_ids if reps[o]["mlp_separates_p_lt_0_01"]]
    passed_hd = [o for o in op_ids if reps[o]["head_separates_p_lt_0_01"]]
    passed_any = [o for o in op_ids if reps[o]["separates_either_p_lt_0_01"]]
    mean_ov = float(sel_result["mean_offdiag_mlp_jaccard"])
    max_ov = float(sel_result["max_offdiag_mlp_jaccard"])
    gate_ok = bool(len(passed_any) >= 3 and max_ov < 0.25)
    return {
        "gate_name": "GATE_R1_MATH_OPS",
        "passed": gate_ok,
        "verdict": "VALIDATED" if gate_ok else ("GREY" if len(passed_any) >= 2 else "NOT_LICENSED"),
        "passed_either_count": len(passed_any),
        "passed_either_ops": passed_any,
        "passed_mlp_count": len(passed_mlp),
        "passed_mlp_ops": passed_mlp,
        "passed_head_count": len(passed_hd),
        "passed_head_ops": passed_hd,
        "mean_cross_op_mlp_jaccard": mean_ov,
        "max_cross_op_mlp_jaccard": max_ov,
        "required_min_ops": 3,
        "required_max_overlap": 0.25,
    }
