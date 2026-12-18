"""Acceptance checks for full lessons in the original Quiet-Slot pipeline."""
import inspect

import pytest

import helm_quiet_slot_surgeon as qss


class Text:
    eos_token = "|"
    pad_token_id = 0

    def apply_chat_template(self, messages, **_options):
        return "^" + " ".join(row["content"] for row in messages) + ">"

    def encode(self, text, **_options):
        return [ord(c) for c in text]


@pytest.mark.parametrize("limit", [1024, 8192, 16384, 24576])
def test_end_of_answer_retained_even_at_limit(limit):
    tok = Text()
    text = "x" * (limit - 5) + "!"
    ids, labels = qss._encode_pair(tok, "p", text, max_len=limit)
    assert len(ids) == len(labels) == limit
    assert labels == [-100] * 3 + tok.encode(text + "|")
    assert ids == tok.encode("^p>" + text + "|")
    for old_request in (True, False):
        with pytest.raises(ValueError, match=f"seq_len={limit+1} > max_len={limit}"):
            qss._encode_pair(tok, "p", text+"?", max_len=limit, allow_truncation=old_request)


def test_no_legacy_cap_or_truncation_defaults_remain():
    funcs = (qss._encode_pair, qss.measure_quiet_slot_profiles_streaming,
             qss.compute_calib_ortho_grads_streaming, qss.shadow_optimize_sparse_neurons)
    for fn in funcs:
        params = inspect.signature(fn).parameters
        assert params["allow_truncation"].default is False
        sizes = [p.default for k, p in params.items() if k.endswith("max_len")]
        assert sizes and all(v == 16384 for v in sizes)
    for size in (True, 0, -1, 2.5, "16384"):
        with pytest.raises(ValueError):
            qss._encode_pair(Text(), "a", "test", max_len=size)
    with pytest.raises(ValueError):
        qss._encode_pair(Text(), "a", " ")


def test_late_overflow_never_leaves_a_training_hook_or_changes_the_host():
    pytest.importorskip("torch")
    # A sentinel fails on any attempt to consult or prepare a model at all.
    class Sentinel:
        def __getattr__(self, name):
            raise AssertionError("touched model before checking all lengths: " + name)
    model, tok = Sentinel(), Text()
    ok = [("p", "y")]
    oversized = ok + [("p", "z" * 16381)]
    for command, args in (
        (qss.measure_quiet_slot_profiles_streaming, (ok, oversized)),
        (qss.measure_quiet_slot_profiles_streaming, (oversized, ok)),
        (qss.compute_calib_ortho_grads_streaming, (oversized, {})),
        (qss.shadow_optimize_sparse_neurons, (oversized, {})),
    ):
        with pytest.raises(ValueError, match="seq_len=16385"):
            command(model, tok, *args)
    with pytest.raises(ValueError, match="complete examples"):
        qss.shadow_optimize_sparse_neurons(model, tok, ok, {}, allow_truncation=True)


def test_sliced_loss_agrees_with_dense_loss_including_padding_and_ignored_chunks():
    torch = pytest.importorskip("torch")
    from types import SimpleNamespace

    class Tiny(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.embed = torch.nn.Embedding(32, 7)
            self.lm_head = torch.nn.Linear(7, 32)

        def model(self, input_ids, **_kwargs):
            return (self.embed(input_ids),)

        def forward(self, input_ids, labels, **_kwargs):
            pred = self.lm_head(self.embed(input_ids))[:, :-1, :]
            return SimpleNamespace(loss=torch.nn.functional.cross_entropy(
                pred.reshape(-1, 32), labels[:, 1:].reshape(-1), ignore_index=-100))

    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(20261218)
        net = Tiny()
        inp = torch.randint(0, 32, (2, 227))
        att = torch.ones_like(inp)
        att[1, -63:] = 0
        lbl = inp.clone()
        lbl[:, :129] = -100
        lbl[att == 0] = -100
        dense = qss._chunked_causal_lm_backward(net, inp, att, lbl, loss_scale=0.125, chunk_size=512)
        grads = [p.grad.clone() for p in net.parameters()]
        net.zero_grad(set_to_none=True)
        chunked = qss._chunked_causal_lm_backward(net, inp, att, lbl, loss_scale=0.125, chunk_size=64)
        assert chunked == pytest.approx(dense, abs=1e-6)
        for got, expected in zip(net.parameters(), grads):
            torch.testing.assert_close(got.grad, expected, rtol=1e-5, atol=1e-7)
