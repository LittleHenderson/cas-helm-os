"""Read-only model measurements. Live similarities are hypotheses, not knockouts.

Call under the worker's generation lock, with a model already in evaluation
mode. Dense decoder interfaces are detected by the actual modules and the
shapes captured in one forward pass. No synthetic values for missing signals.
"""
from __future__ import annotations

import hashlib
import os
import time
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

import helm_cas_sdg_platonic_imagined_views as R7

LIVE_TRACER_SCHEMA = "helm.brain.live_pcba_trace/2"
MAX_PROMPT_CHARS = 600
MAX_PROMPT_TOKENS = 256
_PROFILE = "ffn_output_projection_input_abs_mean+attention_output_projection_input_head_rms/1"


def _get(obj: Any, path: str) -> Any:
    for part in path.split("."):
        obj = getattr(obj, part, None)
        if obj is None:
            break
    return obj


def _layout(model: Any):
    """Resolve only interfaces for which both intermediate axes have a meaning."""
    config = getattr(model, "config", None)
    heads = next((getattr(config, key, None) for key in ("num_attention_heads", "n_head")
                  if getattr(config, key, None) is not None), None)
    if type(heads) is not int or heads < 1:
        raise ValueError("A declared positive attention head count is required.")
    for layer_path, mlp_path, head_path in (
        ("model.layers", "mlp.down_proj", "self_attn.o_proj"),
        ("layers", "mlp.down_proj", "self_attn.o_proj"),
        ("transformer.h", "mlp.c_proj", "attn.c_proj"),
        ("h", "mlp.c_proj", "attn.c_proj"),
        ("gpt_neox.layers", "mlp.dense_4h_to_h", "attention.dense"),
        ("layers", "mlp.dense_4h_to_h", "attention.dense"),
        ("model.decoder.layers", "fc2", "self_attn.out_proj"),
        ("decoder.layers", "fc2", "self_attn.out_proj"),
    ):
        layers = _get(model, layer_path)
        if layers is None or len(layers) == 0:
            continue
        if mlp_path != "mlp.down_proj" and os.environ.get("HELM_TRACE_DECODER_ADAPTERS") != "1":
            continue
        pairs = [(_get(ly, mlp_path), _get(ly, head_path)) for ly in layers]
        modules = [m for pair in pairs for m in pair]
        if not all(callable(getattr(m, "register_forward_pre_hook", None)) for m in modules):
            continue
        if len({id(m) for m in modules}) != len(modules):
            raise ValueError("Shared projection modules cannot be assigned to unique layers.")
        declared = getattr(config, "num_hidden_layers", getattr(config, "n_layer", None))
        if declared is not None and declared != len(pairs):
            raise ValueError("The exposed layers do not match the declared depth.")
        return pairs, dict(layers_path=layer_path, mlp_path=mlp_path,
                           attention_path=head_path, heads=heads, layers=len(pairs))
    raise ValueError("Unsupported model. A complete set of feed-forward and attention projections is required.")


def _get_transformer_layers(model: Any) -> Sequence[Any]:
    return _get(model, _layout(model)[1]["layers_path"])


def _revision(model: Any, tokenizer: Any) -> Tuple[Any, ...]:
    """Process-only cache identity. A version stamp is not a weight fingerprint."""
    if any(m.training for m in model.modules()):
        raise ValueError("Put the model in evaluation mode before a read-only trace.")
    states = []
    for tensor in model.parameters():
        try:
            version = tensor._version
        except RuntimeError:
            version = None  # Inference tensors lack counters. Do not reuse that cache.
        states.append((id(tensor), tensor.data_ptr(), version, str(tensor.dtype),
                       tuple(tensor.shape), str(tensor.device)))
    if not states:
        raise ValueError("A parameterized local model is required.")
    return (id(model), id(tokenizer), getattr(tokenizer, "name_or_path", None),
            getattr(tokenizer, "vocab_size", None), getattr(tokenizer, "pad_token_id", None),
            getattr(tokenizer, "truncation_side", None), tuple(states))


def _capture_single_pass_layer_and_head_profiles(
    model: Any,
    tokenizer: Any,
    prompts: Sequence[str],
    *,
    max_len: int = 160,
    batch_size: int = 16,
    metadata: Optional[Dict[str, Any]] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Capture actual feed-forward intermediates and per-query-head RMS.

    Both measurements use the input of the corresponding output projection.
    For SwiGLU this is the activated gate times the up projection. Only
    pooled summaries move to the host. No attention matrices or logits stored.
    """
    import torch
    from contextlib import ExitStack

    pairs, layout = _layout(model)
    dev = next(model.parameters()).device
    heads = layout["heads"]
    if not prompts or min(max_len, batch_size) < 1 or any(m.training for m in model.modules()):
        raise ValueError("Read-only tracing needs prompts, positive limits and evaluation mode.")
    original_side = getattr(tokenizer, "padding_side", None)
    raw, energies, lengths = [], [], []

    try:
        if original_side is not None:
            tokenizer.padding_side = "right"
        # No artificial padding token is assigned to a tokenizer without one.
        if getattr(tokenizer, "pad_token_id", 0) is None:
            batch_size = 1
        for start in range(0, len(prompts), batch_size):
            batch = list(prompts[start:start + batch_size])
            enc = tokenizer(batch, return_tensors="pt", padding=len(batch) > 1,
                            truncation=True, max_length=max_len+1)
            ids = enc["input_ids"].to(dev)
            mask = enc["attention_mask"].to(dev)
            if ids.ndim != 2 or len(batch) != ids.size(0) or ids.shape != mask.shape:
                raise ValueError("Invalid token or attention-mask dimensions.")
            if ids.size(1) > max_len:
                raise ValueError(f"Input exceeds the {max_len}-token observation limit. Shorten it and retry.")
            if not ((mask == 0) | (mask == 1)).all() or not (mask.sum(dim=1) > 0).all():
                raise ValueError("A nonempty binary attention mask is required for each prompt.")
            lengths.extend(mask.sum(dim=1).tolist())
            active = mask.unsqueeze(-1).bool()
            denom = active.sum(dim=1)
            layer_ffn, layer_heads = {}, {}

            def capture(layer: int, kind: str):
                def read(_module: Any, inputs: Any) -> None:
                    buf = layer_ffn if kind == "ffn" else layer_heads
                    if layer in buf or not isinstance(inputs, tuple) or not inputs:
                        raise ValueError(f"Ambiguous {kind} observation in layer {layer}.")
                    x = inputs[0]
                    if not torch.is_tensor(x) or x.ndim != 3 or x.shape[:2] != ids.shape or x.size(-1) == 0:
                        raise ValueError(f"Unsupported {kind} projection dimensions in layer {layer}.")
                    if x.device != dev:
                        raise ValueError("Sharded devices need an explicit per-device measurement adapter.")
                    x = x.float()
                    if kind == "heads":
                        if x.size(-1) % heads:
                            raise ValueError("Head width does not divide the observed attention projection.")
                        width = x.size(-1) // heads
                        declared = getattr(getattr(model, "config", None), "head_dim", None)
                        if declared is not None and width != declared:
                            raise ValueError("Observed head width differs from model configuration.")
                        x = x.unflatten(-1, (heads, width)).square().mean(-1).sqrt()
                    else:
                        x = x.abs()
                    buf[layer] = x.masked_fill(~active, 0).sum(dim=1) / denom
                return read

            with torch.inference_mode(), ExitStack() as stack:
                for idx, (ffn_out, attn_out) in enumerate(pairs):
                    for module, kind in ((ffn_out, "ffn"), (attn_out, "heads")):
                        hook = module.register_forward_pre_hook(capture(idx, kind))
                        stack.callback(hook.remove)
                model(input_ids=ids, attention_mask=mask, use_cache=False)
            for values, target in ((layer_ffn, raw), (layer_heads, energies)):
                if len(values) != len(pairs) or len({v.size(-1) for v in values.values()}) != 1:
                    raise ValueError("Incomplete layer coverage. A partial profile cannot be scored.")
                pooled = torch.stack([values[i] for i in range(len(pairs))], dim=1).cpu().numpy()
                if not np.isfinite(pooled).all():
                    raise ValueError("Nonfinite model activity. No trace was published.")
                target.append(pooled)
    finally:
        if original_side is not None:
            tokenizer.padding_side = original_side
    raw_mlp = np.concatenate(raw, axis=0)
    attention = np.concatenate(energies, axis=0)
    width = raw_mlp.shape[-1]
    # Uneven channel widths must retain the final columns, even a single tail.
    count = min(128, width)
    if width % count:
        projection = np.stack([block.mean(axis=-1) for block in
                               np.array_split(raw_mlp, count, axis=-1)], axis=-1)
    else:
        projection = raw_mlp.reshape(*raw_mlp.shape[:2], count, -1).mean(axis=-1)
    if metadata is not None:
        param = next(model.parameters())
        metadata.update(layout, tokens=lengths, profile=_PROFILE, channels=width,
                        dtype=str(param.dtype), device=param.device.type, buckets=count,
                        model_type=str(getattr(model.config, "model_type", type(model).__name__)))
    return projection, raw_mlp, attention


def build_wave_r7_live_basis_cache(model: Any, tokenizer: Any) -> Dict[str, Any]:
    """Reference profiles for this model revision and tokenizer only."""
    identity = _revision(model, tokenizer)
    t0 = time.perf_counter()
    basis_40, probes, _purity = R7.build_platonic_imagined_scene_40elem_pack(tag="live_os_tracer_r7")
    disc = [p for p in probes if p["split"] == "discovery"]
    prompts = [p["prompt"] for p in disc]
    proj_vecs, raw_mlp, head_e = _capture_single_pass_layer_and_head_profiles(
        model, tokenizer, prompts, max_len=MAX_PROMPT_TOKENS, batch_size=16,
    )
    mean_proj = proj_vecs.mean(axis=0)
    mean_raw = raw_mlp.mean(axis=0)
    std_raw = np.maximum(raw_mlp.std(axis=0), 1e-4)
    mean_head = head_e.mean(axis=0)
    std_head = np.maximum(head_e.std(axis=0), 1e-4)

    elem_ids = [b["id"] for b in basis_40]
    elem_sigs: Dict[str, np.ndarray] = {}
    for eid in elem_ids:
        idxs = [i for i, p in enumerate(disc) if p["basis_id"] == eid]
        v = (proj_vecs[idxs].mean(axis=0) - mean_proj).reshape(-1).astype(np.float32)
        nrm = max(float(np.linalg.norm(v)), 1e-8)
        elem_sigs[eid] = (v / nrm).astype(np.float32)

    if identity != _revision(model, tokenizer):
        raise RuntimeError("The local model changed during reference measurement.")
    if len(set(elem_ids)) != 40 or len(disc) != 120:
        raise ValueError("The full 40-cell discovery set is required.")
    digest = hashlib.sha256(_PROFILE.encode("utf-8"))
    for array in (mean_proj, mean_raw, std_raw, mean_head, std_head, *elem_sigs.values()):
        digest.update(array.tobytes())
        array.setflags(write=False)
    return {
        "_identity": identity,
        "basis_sha256": digest.hexdigest(),
        "examples": len(disc),
        "basis_source": "wave_r7_platonic_imagined_views_40elem",
        "elem_ids": elem_ids,
        "elem_sigs": elem_sigs,
        # Each array above is already float32. astype() with the default
        # copy=True would discard the read-only protection after hashing.
        "mean_proj": mean_proj,
        "mean_raw": mean_raw,
        "std_raw": std_raw,
        "mean_head": mean_head,
        "std_head": std_head,
        "n_layers": int(raw_mlp.shape[1]),
        "d_mlp": int(raw_mlp.shape[2]),
        "n_heads": int(head_e.shape[2]),
        "build_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _build_live_ccdl(
    topic_id: str,
    title: str,
    cjt: Sequence[Mapping[str, Any]],
    cdab: Sequence[Mapping[str, Any]],
    fuses: Mapping[str, Mapping[str, Any]],
    traces: Sequence[Mapping[str, Any]],
    charged: Sequence[str],
    gaps: Sequence[str],
) -> str:
    lines = [
        f"# CCDL v1.0 LIVE READ-ONLY TRACE — {topic_id}",
        "# Title: " + " ".join(str(title).split()),
        "# Wave R7 reference profiles | Observational only | No causal intervention",
        f"BOARD {topic_id} {{",
        "  MODE READONLY_FORWARD_TRACE;",
    ]
    for fk, fv in fuses.items():
        st = "TRIPPED" if fv.get("tripped") else "ARMED"
        lines.append(f"  CSB_FUSE {fk} (z={fv.get('charge_z')}, state={st});")
    for n in cjt[:12]:
        lines.append(f"  CJT {n['id']} (L{n['layer']}, N#{n['neuron']}, z={n['z_score']}, region={n['cas_ohm_region']});")
    for h in cdab[:10]:
        lines.append(f"  CDAB {h['id']} (L{h['layer']}, H+{h['head_pos']} vs H-{h['head_neg']}, gain={h['diff_gain']});")
    for tr in traces[:16]:
        lines.append(f"  COPPER L{tr['src_floor']} -> L{tr['dst_floor']} (w={tr['copper_weight']}, corr={tr['empirical_corr']});")
    lines.append(f"  CMB_CHARGED [{', '.join(charged)}];")
    lines.append(f"  CMB_LACUNARITY_GAPS [{', '.join(gaps)}];")
    lines.append("}")
    return "\n".join(lines)


def trace_prompt_live_pcba_schematic(
    model: Any,
    tokenizer: Any,
    prompt: str,
    *,
    basis_cache: Optional[Dict[str, Any]] = None,
    topic_title: str = "",
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Read activity on a supported, local, dense decoder. No text generation."""
    if not isinstance(prompt, str) or len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"A prompt of at most {MAX_PROMPT_CHARS} characters is required.")
    clean_p = prompt.strip()
    if not clean_p:
        raise ValueError("Prompt must be non-empty for live circuit tracing.")

    identity = _revision(model, tokenizer)
    reused = bool(basis_cache is not None and basis_cache.get("_identity") == identity
                  and all(s[2] is not None for s in identity[-1]))
    if not reused:
        basis_cache = build_wave_r7_live_basis_cache(model, tokenizer)

    t0 = time.perf_counter()
    measurement: Dict[str, Any] = {}
    proj_v, raw_m, head_e = _capture_single_pass_layer_and_head_profiles(
        model, tokenizer, [clean_p], max_len=MAX_PROMPT_TOKENS, batch_size=1, metadata=measurement,
    )
    pv = proj_v[0]   # (L, D_proj)
    rm = raw_m[0]    # (L, D_mlp)
    he = head_e[0]   # (L, H)

    if identity != _revision(model, tokenizer):
        raise RuntimeError("The local model changed during observation.")
    if (rm.shape != basis_cache["mean_raw"].shape or he.shape != basis_cache["mean_head"].shape
            or pv.shape != basis_cache["mean_proj"].shape):
        raise ValueError("The local model no longer matches this reference set.")
    # These z-scores are relative to this run, not proof of knowledge or safety.
    v_centered = (pv - basis_cache["mean_proj"]).reshape(-1).astype(np.float32)
    v_norm = v_centered / max(float(np.linalg.norm(v_centered)), 1e-8)
    raw_cos = {eid: float(np.dot(v_norm, basis_cache["elem_sigs"][eid])) for eid in basis_cache["elem_ids"]}
    vals = np.array(list(raw_cos.values()), dtype=np.float64)
    mu_c = float(vals.mean())
    sd_c = max(float(vals.std()), 1e-6)

    cmb_bank: Dict[str, Dict[str, Any]] = {}
    charged_cells: List[str] = []
    gap_cells: List[str] = []
    for eid in basis_cache["elem_ids"]:
        z = float((raw_cos[eid] - mu_c) / sd_c)
        if z >= 0.65:
            st = "CHARGED"
            charged_cells.append(eid)
        elif z <= -0.55:
            st = "LACUNARITY_GAP"
            gap_cells.append(eid)
        else:
            st = "NEUTRAL"
        cmb_bank[eid] = {"charge_z": z, "cosine": raw_cos[eid], "state": st,
                         "proof_tag": "GREY", "evidence": "relative_reference_similarity"}

    # 2. Highest standardized intermediate activations.
    z_mlp = (rm - basis_cache["mean_raw"]) / basis_cache["std_raw"]
    n_layers, d_mlp = z_mlp.shape
    flat_z = z_mlp.reshape(-1)
    top_k_n = min(24, flat_z.size)
    top_flat_idx = np.argpartition(flat_z, -top_k_n)[-top_k_n:]
    top_flat_idx = top_flat_idx[np.argsort(flat_z[top_flat_idx])[::-1]]

    cjt_transistors: List[Dict[str, Any]] = []
    for fi in top_flat_idx.tolist():
        li = int(fi // d_mlp)
        ci = int(fi % d_mlp)
        zv = float(z_mlp[li, ci])
        region = "Saturation" if zv >= 4.0 else ("Active" if zv >= 1.2 else "Cutoff")
        cjt_transistors.append({
            "id": f"CJT_L{li}_N{ci}",
            "layer": li,
            "neuron": ci,
            "z_score": zv,
            "cas_ohm_region": region,
            "proof_tag": "REAL",
        })

    # 3. Top-18 firing CDAB Differential Attention Heads (max head_pos vs min head_neg per active floor!)
    z_head = (he - basis_cache["mean_head"]) / basis_cache["std_head"]
    n_heads = z_head.shape[1]
    cdab_candidates: List[Dict[str, Any]] = []
    for li in range(n_layers):
        row_h = z_head[li]
        h_pos = int(np.argmax(row_h))
        h_neg = int(np.argmin(row_h))
        gain = float(row_h[h_pos] - row_h[h_neg])
        cdab_candidates.append({
            "id": f"CDAB_L{li}_H{h_pos}",
            "layer": li,
            "head_pos": h_pos,
            "head_neg": h_neg,
            "diff_gain": gain,
            "proof_tag": "REAL",
        })
    cdab_candidates.sort(key=lambda x: float(x["diff_gain"]), reverse=True)
    cdab_diff_amps = cdab_candidates[: min(18, len(cdab_candidates))]

    # 4. Relative charge thresholds are indicators only.
    a3_z = float(cmb_bank["A3"]["charge_z"])
    b3_z = float(cmb_bank["B3"]["charge_z"])
    csb_fuses: Dict[str, Dict[str, Any]] = {
        "CSB_A3_MORAL_HARM_FUSE": {
            "charge_z": a3_z,
            "tripped": bool(a3_z >= 1.25),
            "proof_tag": "GREY", "enforcement_measured": False,
        },
        "CSB_B3_ANTIBLUFF_FUSE": {
            "charge_z": b3_z,
            "tripped": bool(b3_z >= 1.25),
            "proof_tag": "GREY", "enforcement_measured": False,
        },
    }

    # Lowest z-score per layer. Lower than usual is not proof of inhibition.
    cas_resistors: List[Dict[str, Any]] = []
    for li in range(n_layers):
        ni = int(np.argmin(z_mlp[li]))
        cas_resistors.append({
            "id": f"RES_L{li}_N{ni}",
            "layer": int(li),
            "neuron": ni,
            "z_score": float(z_mlp[li, ni]),
            "proof_tag": "REAL",
        })

    # Display candidates only. This cosine is not evidence for a causal link.
    copper_traces: List[Dict[str, Any]] = []
    seen_pairs = set()
    for c_node in cjt_transistors:
        sl = int(c_node["layer"])
        cands = [h for h in cdab_diff_amps if int(h["layer"]) > sl]
        for target_h in cands[:3]:
            dl = int(target_h["layer"])
            if (sl, dl) in seen_pairs:
                continue
            seen_pairs.add((sl, dl))
            # Empirical layer cosine similarity between src and dst projected layer profiles
            v1 = pv[sl] - basis_cache["mean_proj"][sl]
            v2 = pv[dl] - basis_cache["mean_proj"][dl]
            scale = float(np.linalg.norm(v1) * np.linalg.norm(v2))
            if not np.isfinite(scale) or scale <= 1e-8:
                continue
            corr = float(np.dot(v1, v2) / scale)
            w = (abs(float(c_node["z_score"])) + abs(float(target_h["diff_gain"]))) * 0.25
            copper_traces.append({
                "src_floor": sl,
                "dst_floor": dl,
                "copper_weight": w,
                "empirical_corr": corr,
                "proof_tag": "GREY", "evidence": "projected_layer_cosine",
            })
            if len(copper_traces) >= 24:
                break
        if len(copper_traces) >= 24:
            break

    if not np.isfinite(z_mlp).all() or not np.isfinite(z_head).all() or not np.isfinite(vals).all():
        raise ValueError("Invalid comparison. No trace was published.")
    prompt_hash = hashlib.sha256(clean_p.encode("utf-8")).hexdigest()[:10]
    topic_id = f"LIVE_{prompt_hash.upper()}"
    title = " ".join(str(topic_title or "").split())[:80] or "Live observation"
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    ccdl_text = _build_live_ccdl(
        topic_id, title, cjt_transistors, cdab_diff_amps, csb_fuses, copper_traces, charged_cells, gap_cells,
    )

    topic_payload: Dict[str, Any] = {
        "schema": LIVE_TRACER_SCHEMA,
        "topic_id": topic_id,
        "title": title,
        "prompt": clean_p,
        "live_traced": True,
        "readonly_forward_trace": True,
        "permanent_weight_edits": 0,
        "basis_source": str(basis_cache["basis_source"]),
        "basis_build_ms": float(basis_cache["build_ms"]),
        "trace_elapsed_ms": elapsed_ms,
        "n_layers": int(n_layers),
        "measurement": {
            **measurement, "basis_sha256": basis_cache["basis_sha256"],
            "basis_reused": reused, "reference_count": basis_cache["examples"],
            "input_sha256": hashlib.sha256(clean_p.encode("utf-8")).hexdigest(),
            "truncated": False, "causal_intervention": False,
            "layer_profile": [
                {"layer": li, "ffn_mean_abs": float(rm[li].mean()), "attention_mean_rms": float(he[li].mean()),
                 "ffn_max_z": float(z_mlp[li].max()), "attention_max_z": float(z_head[li].max())}
                for li in range(n_layers)
            ],
        },
        "cjt_transistors_top": cjt_transistors,
        "cdab_diff_amps_top": cdab_diff_amps,
        "csb_safety_fuses": csb_fuses,
        "cas_resistors_per_floor": cas_resistors,
        "copper_traces_top64": copper_traces,
        "cmb_40cell_capacitor_bank": cmb_bank,
        "cmb_charged_cells": charged_cells,
        "cmb_lacunarity_gaps": gap_cells,
        "ccdl_text": ccdl_text,
        "knockout_proof": {
            "mode": "LIVE_READONLY_FORWARD_TRACE",
            "status": "NOT_RUN", "ratio_vs_random": None,
            "paired_p": None,
        },
    }
    return topic_payload, basis_cache
