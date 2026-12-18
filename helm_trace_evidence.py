"""Cross-check worker observations at the HELM OS boundary. Standard library only.

The worker performs an observational forward pass. No saved experiment, label
or receipt can turn a live association into a causal intervention.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
import re


V1 = "helm.brain.live_pcba_trace/1"
V2 = "helm.brain.live_pcba_trace/2"
CELLS = {f"{row}{i}" for row in "ABCD" for i in range(1, 11)}
FUSES = {"CSB_A3_MORAL_HARM_FUSE":"A3", "CSB_B3_ANTIBLUFF_FUSE":"B3"}
# https://huggingface.co/Qwen/Qwen3-8B/blob/main/config.json
KNOWN_DIMENSIONS = {"qwen/qwen3-8b": (36, 12288, 32)}


def _require(condition):
    if not condition:
        raise ValueError("The worker result does not establish a complete matching observation.")


def _number(x):
    _require(type(x) in (float, int) and math.isfinite(x))
    return x


def _integer(x, limit):
    _require(type(x) is int and 0 <= x < limit)
    return x


def _zero(x):
    return type(x) is int and x == 0


def _digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _items(t, field, limit, required=True):
    rows = t.get(field)
    _require(isinstance(rows, list) and len(rows) <= limit and (bool(rows) or not required))
    _require(all(isinstance(row, dict) for row in rows))
    return rows


def _profile(topic, prompt, depth, dimensions):
    if topic["schema"] == V1:
        # Legacy had no truncation or per-model reference stamp.
        _require(dimensions and dimensions[0] == depth and "measurement" not in topic)
        return dimensions, "gate_projection_output", "unverified"
    m = topic.get("measurement")
    _require(isinstance(m, dict) and m.get("layers") == depth)
    _require(m.get("truncated") is False and m.get("causal_intervention") is False)
    _require(m.get("input_sha256") == _digest(prompt))
    _require(re.fullmatch(r"[a-f0-9]{64}", str(m.get("basis_sha256", ""))))
    _require(m.get("reference_count") == 120)
    _require(m.get("dtype") == "torch.bfloat16" and m.get("device") == "cuda")
    _require(m.get("profile") == "ffn_output_projection_input_abs_mean+attention_output_projection_input_head_rms/1")
    _require(isinstance(m.get("tokens"), list) and len(m["tokens"]) == 1 and _integer(m["tokens"][0],257))
    measured = (depth, _integer(m.get("channels"), 1_048_577), _integer(m.get("heads"), 8193))
    _require(min(measured) > 0 and (not dimensions or measured == dimensions))
    rows = _items(m, "layer_profile", depth)
    _require(len(rows) == depth)
    for i, row in enumerate(rows):
        _require(_integer(row.get("layer"), depth) == i)
        _require(_number(row.get("ffn_mean_abs")) >= 0 and _number(row.get("attention_mean_rms")) >= 0)
        for key in ("ffn_max_z", "attention_max_z"):
            _number(row.get(key))
    return measured, m["profile"], "complete"


def checked_trace(response, prompt):
    """Return a scoped receipt. Reject stale input, wrong depth and invented coverage."""
    _require(isinstance(response, dict) and response.get("ok") is True and response.get("live_traced") is True)
    _require(_zero(response.get("permanent_weight_edits")) and response.get("precision") == "BF16")
    model = response.get("gpu_model_id")
    _require(isinstance(model, str) and re.fullmatch(r"[A-Za-z0-9_./-]{1,128}", model))
    topic = deepcopy(response.get("topic"))
    _require(isinstance(topic, dict) and topic.get("schema") in (V1, V2))
    _require(topic.get("readonly_forward_trace") is True and topic.get("live_traced") is True)
    _require(_zero(topic.get("permanent_weight_edits")))
    _require(topic.get("prompt") == prompt and topic.get("topic_id") == "LIVE_"+_digest(prompt)[:10].upper())
    _require(_number(topic.get("trace_elapsed_ms")) >= 0 and _number(topic.get("basis_build_ms")) >= 0)
    _require(topic.get("basis_source") == "wave_r7_platonic_imagined_views_40elem")
    raw_digest = _digest(json.dumps(topic, sort_keys=True, separators=(",",":"), allow_nan=False))
    depth = _integer(topic.get("n_layers"), 1025)
    _require(depth > 0)
    (_, width, heads), signal, coverage = _profile(topic, prompt, depth, KNOWN_DIMENSIONS.get(model.lower()))
    floor_rows = _items(topic, "cas_resistors_per_floor", depth)
    _require({_integer(r.get("layer"), depth) for r in floor_rows} == set(range(depth)))
    cells = topic.get("cmb_40cell_capacitor_bank")
    _require(isinstance(cells, dict) and set(cells) == CELLS)
    for row in cells.values():
        _require(isinstance(row, dict) and row.get("state") in ("CHARGED","NEUTRAL","LACUNARITY_GAP"))
        _require(abs(_number(row.get("cosine"))) <= 1.000001)
        _number(row.get("charge_z"))
        row.update(proof_tag="GREY", evidence="relative_reference_similarity")
    for key, state in (("cmb_charged_cells","CHARGED"),("cmb_lacunarity_gaps","LACUNARITY_GAP")):
        expected = sorted(k for k, v in cells.items() if v["state"] == state)
        _require(isinstance(topic.get(key), list) and sorted(topic[key]) == expected)
    flags = topic.get("csb_safety_fuses")
    _require(isinstance(flags, dict) and set(flags) == set(FUSES))
    for name, key in FUSES.items():
        flag = flags[name]
        _require(isinstance(flag, dict) and _number(flag.get("charge_z")) == cells[key]["charge_z"])
        _require(flag.get("tripped") is (flag["charge_z"] >= 1.25))
        flag.update(proof_tag="GREY", enforcement_measured=False)
    high = _items(topic, "cjt_transistors_top", 24)
    amps = _items(topic, "cdab_diff_amps_top", min(18,depth))
    for r in floor_rows+high:
        _integer(r.get("layer"), depth)
        _integer(r.get("neuron"), width)
        _number(r.get("z_score"))
    for r in amps:
        _integer(r.get("layer"), depth)
        for field in ("head_pos","head_neg"):
            _integer(r.get(field), heads)
        _require(_number(r.get("diff_gain")) >= 0)
    edges = _items(topic, "copper_traces_top64", 24, False)
    keep, seen = [], set()
    for r in edges:
        s,d = (_integer(r.get(k), depth) for k in ("src_floor","dst_floor"))
        _require(_number(r.get("copper_weight")) >= 0 and abs(_number(r.get("empirical_corr"))) <= 1.000001)
        if s >= d or (s,d) in seen or (topic["schema"] == V1 and len(edges)==1 and
                r["copper_weight"] == r["empirical_corr"] == 0.5):
            continue
        _require(any(r["layer"] == s for r in high) and any(r["layer"] == d for r in amps))
        seen.add((s,d))
        r.update(evidence="projected_layer_cosine",proof_tag="GREY")
        keep.append(r)
    topic["copper_traces_top64"] = keep
    topic["knockout_proof"] = dict(mode="LIVE_READONLY_FORWARD_TRACE",status="NOT_RUN",
                                   ratio_vs_random=None,paired_p=None)
    # Generate a read-only description from checked fields. Never replay an
    # earlier worker's text containing dropped edges or a spurious knockout.
    lines = ["# HELM observational trace · no intervention",
             f"# {model} · {depth} layers · {signal} · input coverage {coverage}",
             "BOARD "+topic["topic_id"]+" {", "  MODE READONLY_FORWARD_TRACE;"]
    for row in high:
        lines.append(f"  CJT L{row['layer']} N{row['neuron']} (z={row['z_score']});")
    for row in amps:
        lines.append(f"  CDAB L{row['layer']} H{row['head_pos']} H{row['head_neg']} (gain={row['diff_gain']});")
    for r in keep:
        lines.append(f"  CANDIDATE L{r['src_floor']} -> L{r['dst_floor']} (cosine={r['empirical_corr']});")
    for name, row in flags.items():
        lines.append(f"  INDICATOR {name} (z={row['charge_z']});")
    for key in sorted(cells):
        lines.append(f"  CMB {key} (z={cells[key]['charge_z']});")
    topic["ccdl_text"] = "\n".join([*lines, "}"])
    evidence = dict(model=model, precision="BF16", layers=depth, heads=heads, intermediate_width=width,
                    signal=signal, input_coverage=coverage, observed_at=datetime.now(timezone.utc).isoformat(),
                    prompt_sha256=_digest(prompt), worker_topic_sha256=raw_digest,
                    omitted_links=len(edges)-len(keep), causal_test="NOT_RUN",
                    safety_test="NOT_RUN", weight_hash_test="NOT_RUN", reference_transfer="UNPROVEN")
    return dict(ok=True, live_traced=True, permanent_weight_edits=0, source="live_permanent_bf16_gpu",
                gpu_model_id=model, precision="BF16", evidence=evidence, topic=topic)
