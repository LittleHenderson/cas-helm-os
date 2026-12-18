"""Small shape and fail-closed tests. No model or licensed training data."""
import pytest
import helm_activation_experiment as exp


def test_default_off(monkeypatch):
    monkeypatch.delenv("HELM_ENABLE_OFFLINE_INTERVENTION", raising=False)
    with pytest.raises(PermissionError):
        exp.run_paired_experiment(None, None, {})


def test_strict_pairs(monkeypatch):
    class Tok:
        def encode(self, text, **_kwargs):
            return list(text.encode())
    encode = lambda pairs: exp._encode_pairs(Tok(), pairs)
    assert encode([[["abc", "a"], ["abd", "b"]]])[1] == [97, 98]
    for invalid in ([], [[["abc", "a"]]], [[["ab", "c"], ["acd", "d"]]],
                    [[["ab", "cd"], ["ac", "e"]]], [[["ab", "a"], ["ac", "a"]]],
                    [[["ab", "x"], ["ab", "y"]]]):
        with pytest.raises(ValueError):
            encode(invalid)
    monkeypatch.setenv("HELM_ENABLE_OFFLINE_INTERVENTION", "1")
    with pytest.raises(ValueError, match="Duplicate"):
        exp.run_paired_experiment(None, Tok(), {n:[[["abc","a"],["abd","b"]]] for n in ("discovery","exam")})


def test_final_token_only_reversible(monkeypatch):
    torch = pytest.importorskip("torch")
    monkeypatch.setenv("HELM_ENABLE_OFFLINE_INTERVENTION", "1")
    projection = torch.nn.Identity()
    x = torch.arange(4*3*6).reshape(4,3,6)
    snapshot = x.clone()
    with torch.inference_mode():
        with exp.paired_replacement(projection, 3, 1) as observed:
            result = projection(x)
        assert observed[0].tolist() == [2]*4
        assert torch.equal(x, snapshot)
        target = x.clone()
        target[:, -1, 2:4] = x[[1,0,3,2], -1, 2:4]
        assert torch.equal(result, target)
        with exp.paired_replacement(projection, 1, sham=True):
            assert torch.equal(projection(x), snapshot)
        with exp.paired_replacement(projection, 1):
            assert torch.equal(projection(x)[:, -1], x[[1,0,3,2], -1])
        assert torch.equal(projection(x), snapshot)
    assert not projection._forward_pre_hooks


def test_fail_closed_and_remove_hooks(monkeypatch):
    torch = pytest.importorskip("torch")
    monkeypatch.setenv("HELM_ENABLE_OFFLINE_INTERVENTION", "1")
    module = torch.nn.Identity()
    x = torch.ones(2,3,6)
    with pytest.raises(ValueError):
        with exp.paired_replacement(module, 1):
            module(x)
    with torch.inference_mode():
        for count, axis, data in [(4,1,x), (0,None,x), (3,3,x), (2,0,x[:1]), (2,0,x[0])]:
            with pytest.raises(ValueError):
                with exp.paired_replacement(module, count, axis):
                    module(data)
        with pytest.raises(ValueError, match="never"):
            with exp.paired_replacement(module, 1):
                pass
        with pytest.raises(ValueError, match="Ambiguous"):
            with exp.paired_replacement(module, 1):
                module(x)
                module(x)
        with pytest.raises(RuntimeError, match="test"):
            with exp.paired_replacement(module, 1):
                module(x)
                raise RuntimeError("test")
    assert not module._forward_pre_hooks
