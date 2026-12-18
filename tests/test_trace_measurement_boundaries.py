"""Small deterministic fixtures. These exercise adapters, not an intelligence claim."""
from types import SimpleNamespace

import numpy as np
import pytest
import helm_live_topic_circuit_tracer as tracer

torch = pytest.importorskip("torch")
nn = torch.nn


class Tok:
    padding_side = 'left'
    pad_token_id = 0
    def __call__(self, prompts, *, max_length, **_):
        seq = [[(ord(c) % 17) + 1 for c in p[:max_length]] or [1] for p in prompts]
        width = max(map(len, seq))
        tokens = torch.tensor([s + [0] * (width - len(s)) for s in seq])
        return dict(input_ids=tokens, attention_mask=(tokens > 0).long())


class Decoder(nn.Module):
    """Transparent matched projections with an intentionally uneven 129th column."""
    def __init__(self, kind="model.layers", depth=2):
        super().__init__()
        self.config = SimpleNamespace(num_attention_heads=2, num_hidden_layers=depth)
        self.width = 4
        self.placeholder = nn.Parameter(torch.zeros(()))
        blocks = nn.ModuleList()
        layout = next(item for item in (
            ("model.layers", "mlp.down_proj", "self_attn.o_proj"),
            ("transformer.h", "mlp.c_proj", "attn.c_proj"),
            ("gpt_neox.layers", "mlp.dense_4h_to_h", "attention.dense"),
            ("model.decoder.layers", "fc2", "self_attn.out_proj"),
        ) if item[0] == kind)
        self.kind, self.ffn, self.head = layout

        def set_path(root, path, value):
            parts = path.split(".")
            for key in parts[:-1]:
                if not hasattr(root, key):
                    setattr(root, key, nn.Module())
                root = getattr(root, key)
            setattr(root, parts[-1], value)
        for _ in range(depth):
            layer = nn.Module()
            set_path(layer, self.ffn, nn.Identity())
            set_path(layer, self.head, nn.Identity())
            set_path(layer, "mlp.gate_proj", nn.Identity())
            blocks.append(layer)
        set_path(self, kind, blocks)
        self.fault = ""
        self.eval()

    def forward(self, input_ids, attention_mask, use_cache):
        assert not torch.is_grad_enabled() and not use_cache
        x = input_ids.float().unsqueeze(-1)
        for li, layer in enumerate(self.get_submodule(self.kind)):
            # Place a large value in padding and preactivation, neither may leak.
            v = x.masked_fill(x == 0, 900) + li
            layer.mlp.gate_proj(v * 100)
            hidden = v.expand(-1,-1,129).clone()
            hidden[:,:,-1] = v.squeeze(-1) * 3
            if self.fault == "nan":
                hidden[:,0,0] = float("nan")
            self.get_submodule(f"{self.kind}.{li}.{self.ffn}")(hidden)
            if self.fault == "raise":
                raise RuntimeError("injected stop")
            if self.fault != "skip":
                layer.get_submodule(self.head)(v.expand(-1, -1, self.width))


def clean(model, tok):
    assert tok.padding_side == "left"
    assert all(not m._forward_hooks and not m._forward_pre_hooks for m in model.modules())


@pytest.mark.parametrize('kind', ['model.layers','transformer.h','gpt_neox.layers','model.decoder.layers'])
def test_true_intermediate_values_padding_and_all_channels(kind, monkeypatch):
    monkeypatch.setenv("HELM_TRACE_DECODER_ADAPTERS", "1")
    model, tok = Decoder(kind), Tok()
    meta = {}
    proj, mlp, heads = tracer._capture_single_pass_layer_and_head_profiles(model, tok, ['a', 'bc'], metadata=meta)
    v = float((ord('a') % 17)+1)
    assert proj.shape == (2, 2, 128) and mlp.shape == (2, 2, 129)
    assert heads.shape == (2, 2, 2)
    np.testing.assert_array_equal(heads[0,0], [v,v])
    assert proj[0,0,0] == v and proj[0,0,-1] == mlp[0,0,-1] == 3*v
    assert meta['layers_path'] == kind and meta['tokens'] == [1,2]
    clean(model,tok)


@pytest.mark.parametrize("fault", ["nan","raise","skip","heads","overlong","missing","training"])
def test_fail_closed_and_always_restore(fault):
    model, tok = Decoder(), Tok()
    model.fault = fault
    if fault == "heads":
        model.width = 5
    if fault == "training":
        model.train()
    if fault == "missing":
        del model.model.layers[1].self_attn.o_proj
    with pytest.raises((ValueError,RuntimeError)):
        tracer._capture_single_pass_layer_and_head_profiles(model,tok,['HELLO'],max_len=4 if fault=="overlong" else 20)
    clean(model,tok)


def test_one_layer_no_invented_edges_cache_bound_to_revision_and_input(monkeypatch):
    monkeypatch.delenv("HELM_TRACE_DECODER_ADAPTERS", raising=False)
    model, tok = Decoder(depth=1), Tok()
    query = "hello  world"
    topic, cache = tracer.trace_prompt_live_pcba_schematic(model, tok, query)
    assert topic["copper_traces_top64"] == []
    assert topic["knockout_proof"]["status"] == "NOT_RUN"
    assert topic["knockout_proof"]["paired_p"] is None
    assert topic["measurement"]["tokens"] == [len(query)]
    assert topic["measurement"]["reference_count"] == 120
    assert not topic["measurement"]["basis_reused"]
    for values in [cache[k] for k in ("mean_proj", "mean_raw", "std_raw", "mean_head", "std_head")] + list(cache["elem_sigs"].values()):
        assert not values.flags.writeable
        with pytest.raises(ValueError):
            values.flat[0] = 0
    again, same = tracer.trace_prompt_live_pcba_schematic(model, tok, query, basis_cache=cache)
    assert same is cache and again["measurement"]["basis_reused"]
    with torch.no_grad():
        model.placeholder.add_(1)
    _, rebuilt = tracer.trace_prompt_live_pcba_schematic(model, tok, query, basis_cache=cache)
    assert rebuilt is not cache
    alternate = Decoder("transformer.h",depth=1)
    with pytest.raises(ValueError, match="Unsupported model"):
        tracer.trace_prompt_live_pcba_schematic(alternate, tok, query, basis_cache=rebuilt)
    monkeypatch.setenv("HELM_TRACE_DECODER_ADAPTERS", "1")
    other, changed = tracer.trace_prompt_live_pcba_schematic(alternate, tok, query, basis_cache=rebuilt)
    assert changed is not rebuilt and other["measurement"]["layers_path"] == "transformer.h"
    with pytest.raises(ValueError,match="token"):
        tracer.trace_prompt_live_pcba_schematic(model, tok, "a"*257, basis_cache=rebuilt)
    with pytest.raises(ValueError,match="character"):
        tracer.trace_prompt_live_pcba_schematic(model, tok, "b"*601, basis_cache=rebuilt)
    clean(model,tok)
