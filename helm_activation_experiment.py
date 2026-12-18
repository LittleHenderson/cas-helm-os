"""Offline paired, last-token activation tests for a local dense decoder.

No HTTP endpoint. Never used by the serving worker. Run on a private model copy
with the inference process disconnected. This measures an intervention on the
scores of two named next tokens, not a whole skill or a model's reasoning.
"""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
import time


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _enabled():
    if os.environ.get("HELM_ENABLE_OFFLINE_INTERVENTION") != "1":
        raise PermissionError("The offline intervention experiment is disabled.")


@contextmanager
def paired_replacement(projection, axis_count, axis=None, *, sham=False):
    """Temporarily exchange one final-position block within each consecutive pair."""
    _enabled()
    import torch
    _check(type(axis_count) is int and axis_count > 0 and
           (axis is None or type(axis) is int and 0 <= axis < axis_count), "Invalid axis.")
    seen = []

    def edit(_module, args):
        _check(not seen and isinstance(args, tuple) and args, "Ambiguous projection call.")
        x = args[0]
        _check(torch.is_inference_mode_enabled() and torch.is_tensor(x) and
               x.ndim == 3 and x.shape[0] > 0 and not x.shape[0] % 2 and
               x.shape[1] > 0 and x.shape[-1] > 0 and not x.shape[-1] % axis_count,
               "Paired inference and an exact projection layout are required.")
        width = x.shape[-1] // axis_count
        section = slice(None) if axis is None else slice(width * axis, width * (axis + 1))
        before = x[:, -1, section]
        # The two baseline activations both come from this same clean pass up
        # to the intervention point. Never alter a cached or aliased input.
        alternate = before if sham else before.reshape(-1, 2, before.size(-1)).flip(1).reshape_as(before)
        edited = x.clone()
        edited[:, -1, section] = alternate
        seen.append((before != alternate).sum(-1))
        return (edited,) + args[1:]

    hook = projection.register_forward_pre_hook(edit)
    try:
        yield seen
        _check(len(seen) == 1, "The requested projection was never observed.")
    finally:
        hook.remove()


def _encode_pairs(tokenizer, examples):
    """Keep positions aligned within a pair and require one-token answers."""
    _check(examples, "A nonempty split is required.")
    prompts, answers = [], []
    for pair in examples:
        _check(isinstance(pair, list) and len(pair) == 2, "Two examples per pair are required.")
        lengths, options = [], []
        for text, word in pair:
            _check(isinstance(text, str) and text.strip() and isinstance(word, str) and word.strip(),
                   "Nonempty examples are required.")
            ids = tokenizer.encode(text, add_special_tokens=False)
            full = tokenizer.encode(text + word, add_special_tokens=False)
            _check(0 < len(ids) <= 256 and len(full) == len(ids) + 1 and full[:-1] == ids,
                   "A completion must be a single appended token.")
            lengths.append(len(ids))
            options.append(full[-1])
            prompts.append(ids)
            answers.append(full[-1])
        _check(lengths[0] == lengths[1] and options[0] != options[1] and prompts[-1] != prompts[-2],
               "Pair position or answer mismatch.")
    _check(len({tuple(row) for row in prompts}) == len(prompts), "A prompt occurs twice.")
    return prompts, answers


def _batch(tokenizer, examples, device):
    import torch
    prompts, answers = _encode_pairs(tokenizer, examples)
    width = max(map(len, prompts))
    pad = tokenizer.pad_token_id
    if pad is None:
        pad = tokenizer.eos_token_id
    _check(type(pad) is int, "No padding token.")
    ids = torch.tensor([[pad] * (width-len(row)) + row for row in prompts], device=device)
    mask = torch.tensor([[0] * (width-len(row)) + [1] * len(row) for row in prompts], device=device)
    positions = (mask.cumsum(dim=-1) - 1).clamp(min=0)
    targets = torch.tensor(answers, device=device)
    return dict(input_ids=ids, attention_mask=mask, position_ids=positions, use_cache=False), targets


def _summary(logits, answers):
    import torch
    rows = torch.arange(len(answers), device=answers.device)
    expected, other = logits[rows, answers], logits[rows, answers[rows ^ 1]]
    best = logits.argmax(dim=-1)
    return dict(expected=expected.tolist(), alternate=other.tolist(), margin=(expected-other).tolist(),
                first=best.tolist(), correct_first=(best == answers).sum().item(),
                preferred=(expected > other).sum().item(), tied=(expected == other).sum().item())


def _measure_panel(model, tokenizer, examples, modules, axes, candidates, discovery, progress):
    import torch
    inputs, answers = _batch(tokenizer, examples, next(model.parameters()).device)

    def forward():
        logits = model(**inputs).logits[:, -1].detach().float().contiguous()
        _check(logits.ndim == 2 and logits.size(0) == len(answers) and bool(torch.isfinite(logits).all()),
               "Invalid final logits.")
        return logits

    base = forward()
    original = _summary(base, answers)
    rows, shams = [], {}
    for i, (kind, layer, axis) in enumerate(candidates):
        projection = modules[layer][kind]
        if (kind, layer) not in shams:
            with paired_replacement(projection, axes[kind], axis, sham=True) as counts:
                same = forward()
            _check(torch.equal(base, same) and not counts[0].any().item(), "Sham changed the output.")
            shams[kind, layer] = True
        with paired_replacement(projection, axes[kind], axis) as counts:
            intervention = forward()
        result = _summary(intervention, answers)
        diff = [a-b for a, b in zip(original["margin"], result["margin"])]
        rows.append(dict(kind=kind, layer=layer, axis=axis, changed=counts[0].tolist(), impact=diff,
                         sum_impact=sum(diff), first_changed=(base.argmax(-1) != intervention.argmax(-1)).sum().item(),
                         scores=result))
        if progress is not None and (i % 12 == 0 or i == len(candidates)-1):
            progress(discovery, i + 1, len(candidates))
    _check(torch.equal(base, forward()), "Post-intervention logits were not exactly restored.")
    return dict(examples=examples, answers=answers.tolist(), original=original, rows=rows,
                shams_equal=len(shams), final_equal=True, inputs_sha256=_digest(examples))


def run_paired_experiment(model, tokenizer, plan, progress=None):
    """Select one layer per projection type and one attention head on discovery.

    Freeze the selection before opening the evaluation split. All other layers
    and all other heads in the selected layer stay in the record as controls.
    """
    _enabled()
    _check(set(plan) == {"discovery", "exam"} and plan["discovery"] and plan["exam"], "Split missing.")
    prompts = [text for split in plan.values() for pair in split for text, _ in pair]
    _check(len(set(prompts)) == len(prompts), "Duplicate across splits.")
    # Reject malformed plans on the web tier before any optional GPU imports.
    import torch
    from helm_live_topic_circuit_tracer import _layout, _revision
    modules, layout = _layout(model)
    stamp = _revision(model, tokenizer)
    _check(all(p.device.type == "cuda" and p.dtype == torch.bfloat16 for p in model.parameters()),
           "HELM requires a BF16 GPU model.")
    _check(all(not a._forward_pre_hooks and not a._forward_hooks for pair in modules for a in pair),
           "Projection already instrumented.")
    start = time.monotonic_ns()
    depth, heads = len(modules), layout["heads"]
    _check(depth > 1 and heads > 1, "Matched comparisons require multiple layers and heads.")
    axes = [1, heads]
    layers = [(kind, i, None) for kind in range(2) for i in range(depth)]
    with torch.inference_mode():
        def run(split, positions):
            return _measure_panel(model, tokenizer, plan[split], modules, axes, positions, split, progress)
        train = run("discovery", layers)
        # sum_impact is the signed reduction in the intended next-token
        # advantage. A negative score counts against the candidate.
        selected = [max((row for row in train["rows"] if row["kind"] == kind),
                        key=lambda row: row["sum_impact"])["layer"] for kind in range(2)]
        head_locations = [(1, selected[1], i) for i in range(heads)]
        focus = run("discovery", head_locations)
        _check(focus["original"] == train["original"], "Discovery changed.")
        head = max(focus["rows"], key=lambda row: row["sum_impact"])["axis"]
        pick = dict(ffn_layer=selected[0], attention_layer=selected[1], head=head)
        chosen = _digest([pick, train, focus])
        evaluation = run("exam", layers + head_locations)
    _check(stamp == _revision(model, tokenizer), "Model changed during the test.")
    _check(all(not a._forward_pre_hooks and not a._forward_hooks for pair in modules for a in pair),
           "Intervention cleanup failed.")
    return dict(schema="helm.offline_paired_activation/1", design="final token, bidirectional paired exchange",
                plan_sha256=_digest(plan), axes={"0":"FFN input to output projection","1":"attention output before projection"},
                selection=pick, selection_sha256=chosen, discovery=train, localization=focus, exam=evaluation,
                wall_ns=time.monotonic_ns()-start, parameters_unchanged_by_version=True)
