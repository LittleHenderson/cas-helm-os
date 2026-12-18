"""Known answers and unseen rows. No language-model inference or training."""
import pytest

import helm_qss_v6_math_engine as maths


@pytest.mark.parametrize("seed", [43, 625, 12409, 2026])
def test_square_and_thin_polar_slices(seed):
    torch = pytest.importorskip("torch")
    gen = torch.Generator().manual_seed(seed)
    rand = lambda *s: torch.randn(*s, generator=gen)
    # Keep the same stream as the out-of-sample diagnostic, including the
    # three square matrices which failed the first attempted correction.
    for condition in ("usual", "scale", "unmatched", "low-data"):
        n = 48 if condition == "low-data" else 128
        rand(n, 64)
        rand(64, 32)
        rand(n, 32)
        rand(128, 64)
        if condition == "unmatched":
            rand(n, 32)
    for shape in ((16, 48), (48, 16), (128, 64), (16, 16), (4, 64), (64, 4)):
        x = rand(*shape)
        q = maths.zeropower_via_newtonschulz5(x)
        assert q.shape == x.shape and q.isfinite().all()
        wide = q.T if shape[0] > shape[1] else q
        assert (wide @ wide.T - torch.eye(len(wide))).abs().max() < 0.15


def test_rank_zero_invalid_and_null_directions():
    torch = pytest.importorskip("torch")
    polar = maths.zeropower_via_newtonschulz5
    assert polar(torch.zeros((5, 5))).count_nonzero() == 0
    matrix = torch.diag(torch.tensor([32.0, 8.0, 1.0, 0.0]))
    assert torch.allclose(polar(matrix), matrix.sign(), atol=0.001)
    with pytest.raises(ValueError):
        polar(matrix * float("nan"))
    with pytest.raises(ValueError):
        polar(matrix, steps=0)


@pytest.mark.parametrize("n,min_heldout", [(128, 0.99), (48, 0.75)])
def test_unseen_projection_against_shuffled_targets(n, min_heldout):
    torch = pytest.importorskip("torch")
    gen = torch.Generator().manual_seed(829)
    rand = lambda *s: torch.randn(*s, generator=gen)
    x, q, unseen = rand(n, 64), torch.linalg.qr(rand(64, 32))[0], rand(128, 64)
    targets = x @ q + 0.02 * rand(n, 32)
    key = (26, 46)

    def score(y):
        mapping, _ = maths.fit_procrustes_brainwave_bridges({key: x}, {key: y})
        w = mapping[key]
        assert torch.allclose(w @ w.T, torch.eye(len(w)), atol=0.00005)
        return torch.nn.functional.cosine_similarity(unseen @ w.T, unseen @ q).mean().item()
    assert score(targets) > min_heldout
    assert abs(score(targets.roll(1, dims=0))) < 0.15
